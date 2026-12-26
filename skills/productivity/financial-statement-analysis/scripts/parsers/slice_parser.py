"""
Slice Card Statement Parser

Parses Slice credit card PDF statements (UPI transaction list format).
"""

import re
from datetime import datetime
from typing import List, Dict, Any, Optional
from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser


@register_parser
class SliceParser(BaseParser):
    bank_name = "slice"
    identification_keywords = [
        "Slice", "slice.bank.in",
        "Repay", "UPI"
    ]
    
    transaction_patterns = [
        # UPI transaction: Prefix MerchantName Amount Date • UPI
        r"^([A-Z])\s+(.+?)\s+₹([\d,]+\.?\d*)\s+(\d{2}\s+\w{3}\s+'\d{2})\s+•\s+UPI",
        # Alternative format
        r"^([A-Z])\s+(.+?)\s+(\d{2}\s+\w{3}\s+'\d{2})\s+₹([\d,]+\.?\d*)\s+•\s+UPI",
    ]
    
    # Prefix to category mapping
    PREFIX_CATEGORIES = {
        'K': 'Food/Dining',      # Kriyansh, Kamal
        'R': 'Food/Dining',      # Roop Sagar, Royal Empire
        'B': 'Personal Transfer', # Bunty, Bankey Bihari
        'G': 'Food/Dining',      # GVD Sonis Cafe
        'M': 'Food/Dining',      # MS China Town
        'S': 'Services',         # Sharda Infra
        'T': 'Transport',        # The RJ34 Rider
    }
    
    # Current slice layout (pdftotext -layout): each transaction is a 3-line block:
    #   "     Niyamat ullah          ₹45"   (merchant + amount)
    #   " N"                          (prefix letter)
    #   "     19 Dec '26 • UPI"       (date + payment mode)
    _MERCHANT_LINE = re.compile(r"^\s*(\S.*?)\s+₹([\d,]+\.?\d*)\s*$")
    _PREFIX_LINE = re.compile(r"^\s*([A-Z])\s*$")
    _DATE_LINE = re.compile(r"^\s*(\d{1,2}\s+\w{3}\s+'?\d{2})\s*•\s*([A-Za-z&.\s]+?)\s*$")

    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        transactions = []

        lines = [ln.replace('\f', '').strip() if ln.strip() else ln for ln in text.split('\n')]
        lines = [ln for ln in lines]
        n = len(lines)

        def add_txn(merchant: str, amount_str: str, date_str: str, prefix: str, mode: str, raw: str, raw_merchant: str = ""):
                category = self.PREFIX_CATEGORIES.get(prefix)
                transactions.append(ParsedTransaction(
                    date=date_str.strip(),
                    merchant=merchant.strip(),
                    amount=self.normalize_amount(amount_str),
                    txn_type="debit",  # Slice UPI transactions are all debits
                    raw_line=raw,
                    raw_merchant=raw_merchant,
                    metadata={
                        "prefix": prefix,
                        "mode": mode,
                        **({"category_hint": category} if category else {}),
                    }
                ))

        i = 0
        while i < n:
            line = lines[i]
            s = line.strip()
            if not s:
                i += 1
                continue

            # Skip header/footer/glossary lines - use word boundary matching
            skip_words = [
                "Statement", "Repay", "Limit", "GST", "monies", "Important",
                "Glossary", "obligations", "Method of payment", "Interest",
                "security", "Grievance", "For further", "Late fee",
                "Foreclosure", "Ongoing", "Carry forward", "All money",
                "Bank transfers", "Refunds & repayments", "Surcharge",
                "Flat fee", "₹2,", "Total amount due", "Min amount due",
                "Total credit limit", "Available credit limit",
            ]
            if any(f" {skip} " in f" {s} " or s == skip or s.startswith(f"{skip} ") or s.endswith(f" {skip}") for skip in skip_words):
                i += 1
                continue

            # 1) New 3-line block layout: merchant+amount / prefix / date • mode
            if i + 2 < n:
                m_mer = self._MERCHANT_LINE.match(line)
                m_pre = self._PREFIX_LINE.match(lines[i + 1])
                m_dt = self._DATE_LINE.match(lines[i + 2])
                if m_mer and m_pre and m_dt:
                    merchant, amount_str = m_mer.groups()
                    prefix = m_pre.group(1)
                    date_str, mode = m_dt.groups()
                    add_txn(merchant, amount_str, date_str, prefix, mode,
                                                    " | ".join([s, lines[i + 1].strip(), lines[i + 2].strip()]),
                                                    merchant)  # Pass extracted merchant name
                    i += 3
                    continue

            # 2) Legacy single-line layout: "K Kriyansh ice crea…  ₹20  17 Nov '26 • UPI"
            matched_single = False
            for pattern in self.transaction_patterns:
                match = re.search(pattern, s)
                if match:
                    groups = match.groups()
                    # the two legacy patterns order date and amount differently
                    prefix, merchant, x, y = groups
                    amount_str, date_str = (y, x) if "'" in x else (x, y)
                    add_txn(merchant, amount_str, date_str, prefix, "UPI", s, merchant)
                    matched_single = True
                    break
            i += 1

        return transactions
    
    def extract_metadata(self, text: str) -> StatementMetadata:
        md = StatementMetadata(bank="slice", extra={})

        def amount(label: str):
            m = re.search(label + r"\s*₹([\d,]+\.?\d*)", text, re.I)
            return self.normalize_amount(m.group(1)) if m else None

        m = re.search(r"XXXX XXXX XXXX (\d{4})", text)
        if m:
            md.card_last4 = m.group(1)

        # The header period has no year. Take it from the transactions: the period must
        # end on or after the last one.
        found = re.findall(r"\b(\d{1,2} \w{3} '\d{2})\b", text)
        txn_dates = sorted(d for d in (self.parse_date(x) for x in found) if d)
        last = datetime.fromisoformat(txn_dates[-1]) if txn_dates else None

        def dated(day_month: str, not_before: datetime):
            for year in (not_before.year, not_before.year + 1):
                iso = self.parse_date(f"{day_month} {year}")
                if iso and datetime.fromisoformat(iso) >= not_before:
                    return iso
            return None

        m = re.search(r"(\d{1,2} [A-Za-z]{3}) - (\d{1,2} [A-Za-z]{3})", text)
        if m:
            if last:
                md.period_end = dated(m.group(2), last)
            else:
                now = datetime.now()
                iso = self.parse_date(f"{m.group(2)} {now.year}")
                if iso and datetime.fromisoformat(iso) > now:
                    iso = self.parse_date(f"{m.group(2)} {now.year - 1}")
                md.period_end = iso
            if md.period_end:
                year = int(md.period_end[:4])
                start = self.parse_date(f"{m.group(1)} {year}")
                if start and start > md.period_end:
                    start = self.parse_date(f"{m.group(1)} {year - 1}")
                md.period_start = start
        md.statement_date = md.period_end

        m = re.search(r"Due on (\d{1,2} \w{3})", text)
        if m and md.period_end:
            md.due_date = dated(m.group(1), datetime.fromisoformat(md.period_end))

        md.total_due = amount("Total amount due")
        if md.total_due is None:
            m = re.search(r"₹([\d,]+\.?\d*)\s*(?:Repay)?\s*Due on", text)
            md.total_due = self.normalize_amount(m.group(1)) if m else None
        md.min_due = amount("Min amount due")
        md.credit_limit = amount("Total credit limit")
        md.available_credit = amount("Available credit limit")
        md.stated_purchases = amount(r"Statement summary\s+Spends")
        md.stated_credits = amount(r"Refunds & repayments")
        md.previous_balance = amount("Carry forward") or 0.0  # only printed when non-zero
        md.extra["fees"] = sum(amount(x) or 0.0 for x in ("Interest", "Surcharge", "Late fee"))

        m = re.search(r"Earned\s+([\d,]+)", text)
        if m:
            md.reward_points = int(m.group(1).replace(",", ""))
        return md


if __name__ == "__main__":
    from datetime import datetime
    parser = SliceParser()
    
    sample = """
    Spends
    K Kriyansh ice crea…  ₹20  17 Nov '26 • UPI
    K Kriyansh ice crea…  ₹20  16 Nov '26 • UPI
    K Kriyansh ice crea…  ₹81  16 Nov '26 • UPI
    R Roop sagar food…    ₹19.77 11 Nov '26 • UPI
    R Roop sagar food…    ₹20    10 Nov '26 • UPI
    B Bunty saini         ₹80    9 Nov '26  • UPI
    B Bankey bihari co…   ₹90    3 Nov '26  • UPI
    """
    
    txns = parser.parse_transactions(sample)
    for t in txns:
        print(f"{t.date} | {t.merchant} | {t.amount} | {t.metadata.get('category_hint')}")
    
    meta = parser.extract_metadata("""
    USER_NAME's Credit card statement
    XXXX XXXX XXXX 2615
    20 OCT - 19 NOV
    ₹2,103.85 Due on 4 Dec
    Total credit limit ₹25,000
    Available credit limit ₹22,896
    Earned 20 Oct - 19 Nov 2,102
    """)
    print(f"Meta: {meta}")