"""
Transaction Deduplication Module

Hash-based deduplication for credit card transactions.
Supports incremental processing with persistent state.
"""

import hashlib
import json
from pathlib import Path
from typing import Dict, List, Set, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import threading


@dataclass
class Transaction:
    """Normalized transaction structure"""
    date: str              # ISO format YYYY-MM-DD
    merchant: str          # Normalized merchant name
    amount: float          # Always positive; direction is in `type`
    category: str          # Assigned category
    card: str              # Card identifier (last 4 digits or nickname)
    type: str              # "debit" or "credit"
    raw_merchant: str      # Original merchant string from statement
    hash: str              # Deduplication hash
    txn_ref: str = ""      # Bank reference number, if printed
    kind: str = "purchase"  # purchase | refund | payment
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Transaction':
        return cls(**data)


class TransactionDeduplicator:
    """
    Handles transaction deduplication using content-based hashing.
    
    Hash is computed from: date | merchant | amount | card | type
    This ensures the same transaction appearing in multiple statements
    (e.g., carried forward) is detected as duplicate.
    """
    
    def __init__(self, state_file: Optional[Path] = None):
        self.state_file = state_file or Path("~/.hermes/scripts/cc_analysis/state.json").expanduser()
        self.processed_hashes: Set[str] = set()
        self._lock = threading.Lock()
        self._load_state()
    
    def _load_state(self):
        """Load processed hashes from state file."""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    self.processed_hashes = set(state.get("processed_hashes", []))
            except Exception:
                self.processed_hashes = set()
    
    def _save_state(self):
        """Save processed hashes to state file."""
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        state = {
            "last_updated": datetime.now().isoformat(),
            "processed_hashes": list(self.processed_hashes),
            "total_transactions": len(self.processed_hashes)
        }
        with open(self.state_file, 'w') as f:
            json.dump(state, f, indent=2)
    
    @staticmethod
    def compute_hash(txn: Transaction) -> str:
        """
        Compute deterministic hash for a transaction.
        
        Uses: date|merchant|amount|card|type
        Amount is rounded to 2 decimal places to avoid float precision issues.
        """
        key = (f"{txn.card}|ref|{txn.txn_ref}" if txn.txn_ref else
               f"{txn.date}|{txn.merchant}|{txn.amount:.2f}|{txn.card}|{txn.type}")
        return hashlib.sha256(key.encode()).hexdigest()[:16]
    
    @staticmethod
    def compute_hash_from_fields(
        date: str,
        merchant: str,
        amount: float,
        card: str,
        txn_type: str
    ) -> str:
        """Compute hash from individual fields."""
        key = f"{date}|{merchant}|{amount:.2f}|{card}|{txn_type}"
        return hashlib.sha256(key.encode()).hexdigest()[:16]
    
    def is_duplicate(self, txn: Transaction) -> bool:
        """Check if transaction has been processed before."""
        with self._lock:
            return txn.hash in self.processed_hashes
    
    def is_duplicate_hash(self, txn_hash: str) -> bool:
        """Check if hash exists in processed set."""
        with self._lock:
            return txn_hash in self.processed_hashes
    
    def add_transaction(self, txn: Transaction) -> bool:
        """
        Add transaction to processed set.
        
        Returns:
            True if new (not duplicate), False if already existed
        """
        with self._lock:
            if txn.hash in self.processed_hashes:
                return False
            self.processed_hashes.add(txn.hash)
            self._save_state()
            return True
    
    def add_hash(self, txn_hash: str) -> bool:
        """Add hash directly."""
        with self._lock:
            if txn_hash in self.processed_hashes:
                return False
            self.processed_hashes.add(txn_hash)
            self._save_state()
            return True
    
    def filter_new_transactions(self, transactions: List[Transaction]) -> List[Transaction]:
        """
        Filter list to only new (non-duplicate) transactions.
        Also assigns hashes to transactions that don't have them.

        The content hash is (date|merchant|amount|card|type). Two genuinely
        distinct charges can share that key within one statement (e.g. two
        ₹15 payments to the same merchant on the same day). To keep those
        while still collapsing a transaction that is re-emitted across
        statements, the hash is suffixed with the occurrence index of that
        key within the current batch. A cross-statement repeat carries the
        same index and is dropped; a real extra charge carries a higher index
        and is kept.

        NOTE: Hashes are NOT saved to state here. Call add_transaction() for
        each transaction after it has been successfully stored in the database.
        """
        new_transactions = []
        occurrence: Dict[str, int] = {}
        for txn in transactions:
            base = self.compute_hash(txn)
            idx = occurrence.get(base, 0)
            occurrence[base] = idx + 1
            txn.hash = f"{base}:{idx}"

            if not self.is_duplicate(txn):
                new_transactions.append(txn)

        return new_transactions
    
    def get_stats(self) -> Dict[str, Any]:
        """Get deduplication statistics."""
        with self._lock:
            return {
                "total_processed": len(self.processed_hashes),
                "state_file": str(self.state_file),
                "state_file_exists": self.state_file.exists()
            }
    
    def clear(self):
        """Clear all processed hashes (use with caution)."""
        with self._lock:
            self.processed_hashes.clear()
            self._save_state()


def deduplicate_transactions(
    transactions: List[Transaction],
    state_file: Optional[Path] = None
) -> Tuple[List[Transaction], Dict[str, Any]]:
    """
    Convenience function to deduplicate a list of transactions.
    
    Returns:
        Tuple of (new_transactions, stats)
    """
    deduplicator = TransactionDeduplicator(state_file)
    new_txns = deduplicator.filter_new_transactions(transactions)
    stats = deduplicator.get_stats()
    stats["input_count"] = len(transactions)
    stats["new_count"] = len(new_txns)
    stats["duplicate_count"] = len(transactions) - len(new_txns)
    return new_txns, stats


if __name__ == "__main__":
    # Test deduplication
    txns = [
        Transaction(
            date="2026-10-21",
            merchant="REDBUS",
            amount=499.25,
            category="Travel",
            card="SBI_70",
            type="debit",
            raw_merchant="REDBUS Bangalore IN",
            hash=""
        ),
        Transaction(
            date="2026-10-21",
            merchant="REDBUS",
            amount=499.25,
            category="Travel",
            card="SBI_70",
            type="debit",
            raw_merchant="REDBUS Bangalore IN",
            hash=""
        ),  # Duplicate
        Transaction(
            date="2026-10-22",
            merchant="SWIGGY_FOOD",
            amount=190.00,
            category="Food Delivery",
            card="SBI_70",
            type="debit",
            raw_merchant="SWIGGY_FOOD Bangalore IN",
            hash=""
        ),
    ]
    
    new_txns, stats = deduplicate_transactions(txns)
    print(f"Input: {stats['input_count']}, New: {stats['new_count']}, Duplicates: {stats['duplicate_count']}")
    for txn in new_txns:
        print(f"  {txn.date} | {txn.merchant} | {txn.amount} | {txn.hash}")