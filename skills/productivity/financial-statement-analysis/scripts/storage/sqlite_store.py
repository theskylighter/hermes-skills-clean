"""
SQLite Storage Layer

Persistent storage for transactions, statements metadata, and pipeline state.
Replaces JSON file storage with proper relational model.
"""

import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
from contextlib import contextmanager
import threading

from scripts.cards import canonical_card_id, load_registry
from scripts.reconciliation import reconcile


# Database schema
SCHEMA = """
-- Transactions table
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    hash TEXT UNIQUE NOT NULL,           -- Deduplication hash
    date TEXT NOT NULL,                  -- ISO format YYYY-MM-DD
    merchant TEXT NOT NULL,              -- Normalized merchant
    raw_merchant TEXT,                   -- Original merchant string
    amount REAL NOT NULL,                -- Always positive; see txn_type
    category TEXT,                       -- Assigned category
    card TEXT NOT NULL,                  -- Card identifier
    txn_type TEXT NOT NULL,              -- 'debit' or 'credit'
    bank TEXT,                           -- Bank name (sbi, icici, etc.)
    statement_id INTEGER,                -- FK to statements table
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Statements metadata
CREATE TABLE IF NOT EXISTS statements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    file_hash TEXT UNIQUE NOT NULL,      -- SHA256 of PDF file
    file_name TEXT NOT NULL,
    file_path TEXT,
    bank TEXT NOT NULL,                  -- Detected bank
    statement_date TEXT,                 -- Statement date from PDF
    period_start TEXT,                   -- Billing period start
    period_end TEXT,                     -- Billing period end
    total_due REAL,                      -- Total amount due
    min_due REAL,                        -- Minimum amount due
    credit_limit REAL,                   -- Credit limit
    available_credit REAL,               -- Available credit
    transaction_count INTEGER DEFAULT 0,
    processed_at TEXT DEFAULT CURRENT_TIMESTAMP,
    parser_version TEXT                  -- Parser version used
);

-- Pipeline state tracking
CREATE TABLE IF NOT EXISTS pipeline_state (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- User cards registry
CREATE TABLE IF NOT EXISTS user_cards (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_nickname TEXT UNIQUE NOT NULL,  -- e.g., "SBI Cashback"
    bank TEXT NOT NULL,
    card_type TEXT,                      -- e.g., "Cashback", "Elite", "Amazon Pay"
    last4 TEXT,                          -- Last 4 digits
    card_network TEXT,                   -- Visa/Mastercard/RuPay
    is_active INTEGER DEFAULT 1,
    added_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Card benefits database (for optimization)
CREATE TABLE IF NOT EXISTS card_benefits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    card_nickname TEXT NOT NULL,
    category TEXT NOT NULL,              -- e.g., "Shopping", "Food Delivery"
    reward_rate REAL NOT NULL,           -- Percentage (e.g., 5.0 for 5%)
    reward_type TEXT,                    -- 'cashback', 'points', 'miles'
    conditions TEXT,                     -- JSON conditions (min spend, max cap, etc.)
    is_active INTEGER DEFAULT 1,
    source TEXT,                         -- Source of data
    FOREIGN KEY (card_nickname) REFERENCES user_cards(card_nickname)
);

-- Extraction log for debugging
CREATE TABLE IF NOT EXISTS extraction_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    statement_id INTEGER,
    stage TEXT NOT NULL,                 -- 'unlock', 'extract', 'parse', 'categorize'
    status TEXT NOT NULL,                -- 'success', 'warning', 'error'
    message TEXT,
    details TEXT,                        -- JSON details
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_transactions_hash ON transactions(hash);
CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(date);
CREATE INDEX IF NOT EXISTS idx_transactions_card ON transactions(card);
CREATE INDEX IF NOT EXISTS idx_transactions_bank ON transactions(bank);
CREATE INDEX IF NOT EXISTS idx_transactions_statement ON transactions(statement_id);
CREATE INDEX IF NOT EXISTS idx_statements_file_hash ON statements(file_hash);
CREATE INDEX IF NOT EXISTS idx_statements_bank ON statements(bank);
CREATE INDEX IF NOT EXISTS idx_statements_date ON statements(statement_date);
CREATE INDEX IF NOT EXISTS idx_user_cards_nickname ON user_cards(card_nickname);
CREATE INDEX IF NOT EXISTS idx_card_benefits_card ON card_benefits(card_nickname);

CREATE TABLE IF NOT EXISTS cards (
    card_id TEXT PRIMARY KEY,
    nickname TEXT NOT NULL,
    bank TEXT NOT NULL,
    last4 TEXT,
    card_network TEXT,
    is_active INTEGER DEFAULT 1,
    closed_on TEXT,
    added_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS statement_meta (
    file_hash TEXT PRIMARY KEY,
    card_id TEXT,
    statement_date TEXT,
    total_due REAL,
    min_due REAL,
    credit_limit REAL,
    available_credit REAL,
    parsed_debits REAL DEFAULT 0,
    stated_debits REAL DEFAULT 0,
    status TEXT DEFAULT 'unverified',
    processed_at TEXT,
    FOREIGN KEY(card_id) REFERENCES cards(card_id)
);

-- Rollups are derived data, rebuilt on every run. year/month name the BILLING CYCLE
-- (the month the statement closes), not the calendar month of the transaction.
-- total_spend is gross purchases; refunds and bill payments are kept separate.
DROP TABLE IF EXISTS monthly_rollups;
DROP TABLE IF EXISTS category_rollups;
DROP TABLE IF EXISTS merchant_rollups;
CREATE TABLE monthly_rollups (
    card_id TEXT NOT NULL, year INTEGER NOT NULL, month INTEGER NOT NULL,
    total_spend REAL DEFAULT 0, total_credits REAL DEFAULT 0,
    total_refunds REAL DEFAULT 0, total_payments REAL DEFAULT 0,
    txn_count INTEGER DEFAULT 0, first_txn TEXT, last_txn TEXT,
    PRIMARY KEY(card_id, year, month)
);
CREATE TABLE category_rollups (
    card_id TEXT NOT NULL, year INTEGER NOT NULL, month INTEGER NOT NULL, category TEXT NOT NULL,
    total_spend REAL DEFAULT 0, total_refunds REAL DEFAULT 0, txn_count INTEGER DEFAULT 0,
    PRIMARY KEY(card_id, year, month, category)
);
CREATE TABLE merchant_rollups (
    card_id TEXT NOT NULL, year INTEGER NOT NULL, month INTEGER NOT NULL, merchant TEXT NOT NULL,
    total_spend REAL DEFAULT 0, total_refunds REAL DEFAULT 0, txn_count INTEGER DEFAULT 0,
    PRIMARY KEY(card_id, year, month, merchant)
);
"""

# Columns added after the first release: table -> {column: type}
ADDED_COLUMNS = {
    "transactions": {"statement_month": "TEXT", "kind": "TEXT", "txn_ref": "TEXT"},
    "statements": {"card_id": "TEXT", "due_date": "TEXT", "previous_balance": "REAL",
                   "stated_purchases": "REAL", "stated_credits": "REAL", "fees": "REAL",
                   "source": "TEXT", "stated_debits": "REAL DEFAULT 0",
                   "status": "TEXT DEFAULT 'unverified'"},
    "statement_meta": {"due_date": "TEXT", "previous_balance": "REAL", "parsed_credits": "REAL DEFAULT 0",
                       "computed_due": "REAL", "difference": "REAL", "note": "TEXT"},
}


@contextmanager
def get_db_connection(db_path: Path):
    """Context manager for database connections with row factory."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class TransactionStore:
    """SQLite-backed transaction storage with thread safety."""
    
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        with get_db_connection(self.db_path) as conn:
            conn.executescript(SCHEMA)
            for table, columns in ADDED_COLUMNS.items():
                have = {r["name"] for r in conn.execute(f"PRAGMA table_info({table})")}
                for col, ctype in columns.items():
                    if col not in have:
                        conn.execute(f"ALTER TABLE {table} ADD COLUMN {col} {ctype}")
            self._unify_cards(conn)
        self.update_rollups()

    @staticmethod
    def _unify_cards(conn):
        """Register known cards and rewrite any alias card ID to the canonical one."""
        registry = load_registry()
        for cid, card in registry.items():
            conn.execute("INSERT OR IGNORE INTO cards (card_id, nickname, bank, last4) VALUES (?,?,?,?)",
                         (cid, card["name"], card["bank"], card["last4"]))
        for row in conn.execute("SELECT card_id FROM cards").fetchall():
            old, new = row["card_id"], canonical_card_id(row["card_id"], registry)
            if old != new:
                conn.execute("UPDATE transactions SET card = ? WHERE card = ?", (new, old))
                conn.execute("UPDATE statement_meta SET card_id = ? WHERE card_id = ?", (new, old))
                conn.execute("DELETE FROM cards WHERE card_id = ?", (old,))
        conn.execute("""UPDATE statements SET card_id =
                        (SELECT card FROM transactions t WHERE t.statement_id = statements.id LIMIT 1)
                        WHERE card_id IS NULL""")
    
    # --- Transaction operations ---
    
    def insert_transaction(self, txn: Dict[str, Any]) -> int:
        """Insert a transaction, return row ID."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT OR IGNORE INTO transactions
                    (hash, date, merchant, raw_merchant, amount, category, card, txn_type, bank, statement_id, statement_month, kind, txn_ref)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    txn.get("hash"),
                    txn.get("date"),
                    txn.get("merchant"),
                    txn.get("raw_merchant"),
                    txn.get("amount"),
                    txn.get("category"),
                    txn.get("card"),
                    txn.get("type"),
                    txn.get("bank"),
                    txn.get("statement_id"),
                    txn.get("statement_month"),
                    txn.get("kind"),
                    txn.get("txn_ref") or None
                ))
                return cursor.lastrowid
    
    def insert_transactions_batch(self, transactions: List[Dict[str, Any]]) -> int:
        """Batch insert transactions, return count inserted."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.executemany("""
                    INSERT OR IGNORE INTO transactions
                    (hash, date, merchant, raw_merchant, amount, category, card, txn_type, bank, statement_id, statement_month, kind, txn_ref)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, [
                    (
                        t.get("hash"),
                        t.get("date"),
                        t.get("merchant"),
                        t.get("raw_merchant"),
                        t.get("amount"),
                        t.get("category"),
                        t.get("card"),
                        t.get("type"),
                        t.get("bank"),
                        t.get("statement_id"),
                        t.get("statement_month"),
                        t.get("kind"),
                        t.get("txn_ref") or None
                    )
                    for t in transactions
                ])
                return cursor.rowcount
    
    def get_transactions(
        self,
        card: Optional[str] = None,
        bank: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        category: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Query transactions with filters."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM transactions WHERE 1=1"
            params = []
            
            if card:
                query += " AND card = ?"
                params.append(card)
            if bank:
                query += " AND bank = ?"
                params.append(bank)
            if start_date:
                query += " AND date >= ?"
                params.append(start_date)
            if end_date:
                query += " AND date <= ?"
                params.append(end_date)
            if category:
                query += " AND category = ?"
                params.append(category)
            
            query += " ORDER BY date DESC"
            
            if limit:
                query += " LIMIT ?"
                params.append(limit)
            
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_transaction_by_hash(self, txn_hash: str) -> Optional[Dict[str, Any]]:
        """Get transaction by deduplication hash."""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM transactions WHERE hash = ?", (txn_hash,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_spending_summary(
        self,
        card: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get aggregated spending metrics."""
        with get_db_connection(self.db_path) as conn:
            where = "WHERE txn_type = 'debit'"
            params = []
            
            if card:
                where += " AND card = ?"
                params.append(card)
            if start_date:
                where += " AND date >= ?"
                params.append(start_date)
            if end_date:
                where += " AND date <= ?"
                params.append(end_date)
            
            # Total spend
            cursor = conn.execute(f"""
                SELECT 
                    SUM(amount) as total_spend,
                    COUNT(*) as txn_count,
                    AVG(amount) as avg_txn,
                    MIN(date) as first_date,
                    MAX(date) as last_date
                FROM transactions {where}
            """, params)
            summary = dict(cursor.fetchone())
            
            # By category
            cursor = conn.execute(f"""
                SELECT category, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY category
                ORDER BY total DESC
            """, params)
            summary["by_category"] = [dict(row) for row in cursor.fetchall()]
            
            # By merchant (top 20)
            cursor = conn.execute(f"""
                SELECT merchant, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY merchant
                ORDER BY total DESC
                LIMIT 20
            """, params)
            summary["top_merchants"] = [dict(row) for row in cursor.fetchall()]
            
            # By card
            cursor = conn.execute(f"""
                SELECT card, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY card
                ORDER BY total DESC
            """, params)
            summary["by_card"] = [dict(row) for row in cursor.fetchall()]
            
            # Monthly trend
            cursor = conn.execute(f"""
                SELECT strftime('%Y-%m', date) as month, SUM(amount) as total, COUNT(*) as count
                FROM transactions {where}
                GROUP BY month
                ORDER BY month
            """, params)
            summary["monthly_trend"] = [dict(row) for row in cursor.fetchall()]
            
            return summary
    
    # --- Statement operations ---
    
    STATEMENT_COLUMNS = ("file_hash", "file_name", "file_path", "bank", "card_id", "statement_date",
                         "period_start", "period_end", "due_date", "total_due", "min_due", "credit_limit",
                         "available_credit", "previous_balance", "stated_purchases", "stated_credits",
                         "fees", "source", "transaction_count", "parser_version")

    def save_statement(self, stmt: Dict[str, Any], transactions: List[Dict[str, Any]],
                       replace_ids: Optional[List[int]] = None) -> int:
        """Store a statement with its transactions in one database transaction.

        Rows of any statement in replace_ids are removed first, so a re-parse can
        never leave a cycle half-written or counted twice.
        """
        with self._lock, get_db_connection(self.db_path) as conn:
            for sid in replace_ids or []:
                self._delete_statement(conn, sid)
            conn.execute("INSERT OR IGNORE INTO cards (card_id, nickname, bank) VALUES (?,?,?)",
                         (stmt["card_id"], stmt["card_id"], stmt["bank"]))
            cols = self.STATEMENT_COLUMNS
            cur = conn.execute(f"INSERT INTO statements ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                               [stmt.get(c) for c in cols])
            sid = cur.lastrowid
            month = (stmt.get("period_end") or "")[:7] or None
            for t in transactions:
                conn.execute("""INSERT INTO transactions (hash, date, merchant, raw_merchant, amount, category,
                                card, txn_type, bank, statement_id, statement_month, kind, txn_ref)
                                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                             (t["hash"], t["date"], t["merchant"], t["raw_merchant"], abs(t["amount"]), t["category"],
                              stmt["card_id"], t["type"], stmt["bank"], sid, month, t["kind"], t.get("txn_ref") or None))
        self.reconcile_statement(sid)
        return sid

    @staticmethod
    def _delete_statement(conn, sid: int):
        conn.execute("DELETE FROM transactions WHERE statement_id = ?", (sid,))
        conn.execute("DELETE FROM statement_meta WHERE file_hash = "
                     "(SELECT file_hash FROM statements WHERE id = ?)", (sid,))
        conn.execute("DELETE FROM statements WHERE id = ?", (sid,))

    def drop_statement(self, statement_id: int):
        with self._lock, get_db_connection(self.db_path) as conn:
            self._delete_statement(conn, statement_id)

    def reconcile_statement(self, statement_id: int) -> Dict[str, Any]:
        """Recompute parsed totals from stored rows and compare with the printed ones."""
        with self._lock, get_db_connection(self.db_path) as conn:
            st = dict(conn.execute("SELECT * FROM statements WHERE id = ?", (statement_id,)).fetchone())
            sums = conn.execute("""SELECT COALESCE(SUM(CASE WHEN txn_type='debit' THEN amount END),0) d,
                                          COALESCE(SUM(CASE WHEN txn_type='credit' THEN amount END),0) c
                                   FROM transactions WHERE statement_id = ?""", (statement_id,)).fetchone()
            debits, credits = round(sums["d"], 2), round(sums["c"], 2)
            result = reconcile(debits, credits, st)
            conn.execute("UPDATE statements SET status = ?, stated_debits = ? WHERE id = ?",
                         (result["status"], st["stated_purchases"], statement_id))
            conn.execute("""INSERT OR REPLACE INTO statement_meta
                            (file_hash, card_id, statement_date, due_date, total_due, min_due, credit_limit,
                             available_credit, previous_balance, parsed_debits, parsed_credits, stated_debits,
                             computed_due, difference, status, note, processed_at)
                            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                         (st["file_hash"], st["card_id"], st["statement_date"], st["due_date"], st["total_due"],
                          st["min_due"], st["credit_limit"], st["available_credit"], st["previous_balance"],
                          debits, credits, st["stated_purchases"], result["computed_due"], result["difference"],
                          result["status"], result["note"], datetime.now().isoformat()))
            return {**result, "parsed_debits": debits, "parsed_credits": credits}

    def find_cycle_statements(self, card_id: str, period_end: str) -> List[Dict[str, Any]]:
        """Statements already stored for this card and billing cycle."""
        with get_db_connection(self.db_path) as conn:
            return [dict(r) for r in conn.execute(
                "SELECT * FROM statements WHERE card_id = ? AND substr(period_end,1,7) = ?",
                (card_id, period_end[:7]))]

    def transaction_hashes(self, exclude_statements: Optional[List[int]] = None) -> set:
        skip = set(exclude_statements or [])
        with get_db_connection(self.db_path) as conn:
            return {r["hash"] for r in conn.execute("SELECT hash, statement_id FROM transactions")
                    if r["statement_id"] not in skip}

    def set_statement_period(self, statement_id: int, period_start: str, period_end: str):
        """Assign a billing cycle to a statement stored before cycles were tracked."""
        with self._lock, get_db_connection(self.db_path) as conn:
            conn.execute("UPDATE statements SET period_start=?, period_end=?, statement_date=? WHERE id=?",
                         (period_start, period_end, period_end, statement_id))
            conn.execute("UPDATE transactions SET statement_month=? WHERE statement_id=?",
                         (period_end[:7], statement_id))

    def update_statement_txn_count(self, statement_id: int, count: int):
        """Update transaction count for a statement."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                conn.execute(
                    "UPDATE statements SET transaction_count = ? WHERE id = ?",
                    (count, statement_id)
                )
    
    def get_statement_by_hash(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """Get statement by file hash."""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM statements WHERE file_hash = ?", (file_hash,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_statements(self, bank: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all statements, optionally filtered by bank."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM statements"
            params = []
            if bank:
                query += " WHERE bank = ?"
                params.append(bank)
            query += " ORDER BY statement_date DESC"
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    # --- Pipeline state ---
    
    def set_state(self, key: str, value: Any):
        """Set pipeline state value."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                conn.execute("""
                    INSERT OR REPLACE INTO pipeline_state (key, value, updated_at)
                    VALUES (?, ?, ?)
                """, (key, json.dumps(value), datetime.now().isoformat()))
    
    def get_state(self, key: str, default: Any = None) -> Any:
        """Get pipeline state value."""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.execute("SELECT value FROM pipeline_state WHERE key = ?", (key,))
            row = cursor.fetchone()
            if row:
                try:
                    return json.loads(row["value"])
                except json.JSONDecodeError:
                    return row["value"]
            return default
    
    # --- User cards ---
    
    def add_user_card(self, card: Dict[str, Any]) -> int:
        """Add user card to registry."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT OR REPLACE INTO user_cards
                    (card_nickname, bank, card_type, last4, card_network, is_active)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    card.get("card_nickname"),
                    card.get("bank"),
                    card.get("card_type"),
                    card.get("last4"),
                    card.get("card_network"),
                    card.get("is_active", 1)
                ))
                return cursor.lastrowid
    
    def get_user_cards(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get all registered user cards."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM user_cards"
            if active_only:
                query += " WHERE is_active = 1"
            query += " ORDER BY card_nickname"
            cursor = conn.execute(query)
            return [dict(row) for row in cursor.fetchall()]
    
    # --- Card benefits ---
    
    def add_card_benefit(self, benefit: Dict[str, Any]) -> int:
        """Add card benefit rule."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                cursor = conn.execute("""
                    INSERT INTO card_benefits
                    (card_nickname, category, reward_rate, reward_type, conditions, is_active, source)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    benefit.get("card_nickname"),
                    benefit.get("category"),
                    benefit.get("reward_rate"),
                    benefit.get("reward_type"),
                    json.dumps(benefit.get("conditions", {})),
                    benefit.get("is_active", 1),
                    benefit.get("source")
                ))
                return cursor.lastrowid
    
    def get_card_benefits(self, card_nickname: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get card benefits, optionally filtered by card."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM card_benefits WHERE is_active = 1"
            params = []
            if card_nickname:
                query += " AND card_nickname = ?"
                params.append(card_nickname)
            query += " ORDER BY reward_rate DESC"
            cursor = conn.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            # Parse conditions JSON
            for row in rows:
                if row["conditions"]:
                    try:
                        row["conditions"] = json.loads(row["conditions"])
                    except json.JSONDecodeError:
                        row["conditions"] = {}
            return rows
    
    # --- Extraction log ---
    
    def log_extraction(self, log_entry: Dict[str, Any]):
        """Log extraction stage result."""
        with self._lock:
            with get_db_connection(self.db_path) as conn:
                conn.execute("""
                    INSERT INTO extraction_log
                    (statement_id, stage, status, message, details)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    log_entry.get("statement_id"),
                    log_entry.get("stage"),
                    log_entry.get("status"),
                    log_entry.get("message"),
                    json.dumps(log_entry.get("details", {}))
                ))

    def get_statement_meta(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """Get statement meta by file hash."""
        with get_db_connection(self.db_path) as conn:
            cursor = conn.execute("SELECT * FROM statement_meta WHERE file_hash = ?", (file_hash,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_rollups(self):
        """Rebuild all rollups from transactions, keyed by billing cycle."""
        key = """CAST(substr(statement_month,1,4) AS INTEGER), CAST(substr(statement_month,6,2) AS INTEGER)"""
        debit = "ROUND(COALESCE(SUM(CASE WHEN txn_type='debit' THEN amount END),0),2)"
        credit = "ROUND(COALESCE(SUM(CASE WHEN txn_type='credit' THEN amount END),0),2)"
        refund = "ROUND(COALESCE(SUM(CASE WHEN kind='refund' THEN amount END),0),2)"
        paid = "ROUND(COALESCE(SUM(CASE WHEN kind='payment' THEN amount END),0),2)"
        with self._lock, get_db_connection(self.db_path) as conn:
            conn.execute("UPDATE transactions SET kind = CASE WHEN txn_type='debit' THEN 'purchase' "
                         "WHEN merchant='BILL_PAYMENT' THEN 'payment' ELSE 'refund' END WHERE kind IS NULL")
            for table in ("monthly_rollups", "category_rollups", "merchant_rollups"):
                conn.execute(f"DELETE FROM {table}")
            conn.execute(f"""INSERT INTO monthly_rollups
                SELECT card, {key}, {debit}, {credit}, {refund}, {paid}, COUNT(*), MIN(date), MAX(date)
                FROM transactions WHERE statement_month IS NOT NULL GROUP BY card, statement_month""")
            for table, col in (("category_rollups", "category"), ("merchant_rollups", "merchant")):
                conn.execute(f"""INSERT INTO {table}
                    SELECT card, {key}, {col}, {debit}, {refund}, SUM(txn_type='debit')
                    FROM transactions WHERE statement_month IS NOT NULL AND kind != 'payment'
                    GROUP BY card, statement_month, {col}""")

    def get_rollups(self, card_id: Optional[str] = None, year: Optional[int] = None, month: Optional[int] = None):
        """Get monthly rollups with optional filters."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM monthly_rollups WHERE 1=1"
            params = []
            if card_id:
                query += " AND card_id = ?"
                params.append(card_id)
            if year:
                query += " AND year = ?"
                params.append(year)
            if month:
                query += " AND month = ?"
                params.append(month)
            query += " ORDER BY year DESC, month DESC, card_id"
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_category_rollups(self, card_id: Optional[str] = None, year: Optional[int] = None, month: Optional[int] = None):
        """Get category rollups with optional filters."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM category_rollups WHERE 1=1"
            params = []
            if card_id:
                query += " AND card_id = ?"
                params.append(card_id)
            if year:
                query += " AND year = ?"
                params.append(year)
            if month:
                query += " AND month = ?"
                params.append(month)
            query += " ORDER BY year DESC, month DESC, card_id, total_spend DESC"
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_merchant_rollups(self, card_id: Optional[str] = None, year: Optional[int] = None, month: Optional[int] = None):
        """Get merchant rollups with optional filters."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM merchant_rollups WHERE 1=1"
            params = []
            if card_id:
                query += " AND card_id = ?"
                params.append(card_id)
            if year:
                query += " AND year = ?"
                params.append(year)
            if month:
                query += " AND month = ?"
                params.append(month)
            query += " ORDER BY year DESC, month DESC, card_id, total_spend DESC"
            cursor = conn.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]
    
    def get_extraction_logs(self, statement_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get extraction logs."""
        with get_db_connection(self.db_path) as conn:
            query = "SELECT * FROM extraction_log"
            params = []
            if statement_id:
                query += " WHERE statement_id = ?"
                params.append(statement_id)
            query += " ORDER BY created_at"
            cursor = conn.execute(query, params)
            rows = [dict(row) for row in cursor.fetchall()]
            for row in rows:
                if row["details"]:
                    try:
                        row["details"] = json.loads(row["details"])
                    except json.JSONDecodeError:
                        row["details"] = {}
            return rows
