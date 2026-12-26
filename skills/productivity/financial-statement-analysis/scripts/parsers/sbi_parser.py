"""
SBI Card Statement Parser

Parses SBI Card PDF statements (tax invoice format with transaction table).
"""

import re
from typing import List, Dict, Any, Optional
from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser


@register_parser
class SBIParser(BaseParser):
    bank_name = "sbi"
    identification_keywords = [
        "SBI Card", "SBI Cards and Payment Services",
        "Shop & Smile", "Reward Points"
    ]
    
    transaction_patterns = [
        # Main transaction pattern: Date | Merchant | Location | Amount | C/D
        r"(\d{2}\s+\w{3}\s+\d{2})\s+(.+?)\s+([A-Z]{2,}\s+IN)\s+([\d,]+\.?\d*)\s+([CD])",
        # Payment received pattern
        r"(PAYMENT RECEIVED\s+\S+)\s+(\d{2}\s+\w{3}\s+\d{2})\s+([\d,]+\.?\d*)\s+(C)",
    ]
    
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        transactions = []
        
        # Find transaction section
        lines = text.split('\n')
        in_transaction_section = False
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Detect start of transaction table
            if "Transaction Details" in line or "TRANSACTIONS FOR" in line:
                in_transaction_section = True
                continue
            
            # Detect end of transaction table
            if in_transaction_section and (
                "Important Messages" in line or 
                "SAVINGS AND BENEFITS" in line or
                "Schedule of Charges" in line
            ):
                break
            
            if not in_transaction_section:
                continue
            
            # Skip header lines
            if any(skip in line for skip in ["Date", "Merchant", "Amount", "C/D", "---"]):
                continue
            if not line or len(line) < 10:
                continue
            
            # Try main transaction pattern
            for pattern in self.transaction_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    groups = match.groups()
                    
                    if len(groups) == 5 and groups[4] in ('C', 'D'):
                        # Regular transaction: date, merchant, location, amount, C/D
                        date_str, merchant, location, amount_str, cd = groups
                        amount = self.normalize_amount(amount_str)
                        txn_type = "credit" if cd == 'C' else "debit"
                        
                        # Clean merchant (remove location suffix)
                        merchant = merchant.strip()
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant=merchant,
                            amount=amount,
                            txn_type=txn_type,
                            raw_line=line,
                            metadata={"location": location.strip(), "cd": cd},
                            raw_merchant=merchant.strip()
                        ))
                        break
                    
                    elif len(groups) == 4 and "PAYMENT RECEIVED" in groups[0]:
                        # Payment received
                        ref, date_str, amount_str, cd = groups
                        amount = self.normalize_amount(amount_str)
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant="PAYMENT RECEIVED",
                            amount=amount,
                            txn_type="credit",
                            raw_line=line,
                            metadata={"reference": ref.strip(), "cd": cd},
                            raw_merchant="PAYMENT RECEIVED"
                        ))
                        break
        
        return transactions
    
    def extract_metadata(self, text: str) -> StatementMetadata:
        md = StatementMetadata(bank="sbi", extra={})
        date_re = r"(\d{1,2} \w{3} \d{2,4})"

        def amount(label: str):
            # label, then the first money value within a short gap (may be on the next line)
            m = re.search(label + r"[^\d]{0,80}?(\d[\d,]*\.\d{2})", text, re.I)
            return float(m.group(1).replace(",", "")) if m else None

        def day(label: str):
            m = re.search(label + r"[^\d]{0,60}?" + date_re, text, re.I)
            return self.parse_date(m.group(1)) if m else None

        m = re.search(r"Credit Card Number[^\dX]*(?:[X*]{4}\s*){3}([X*]{0,2}\d{2,4})", text, re.I)
        if m:
            md.card_last4 = re.sub(r"\D", "", m.group(1))

        m = re.search(r"Statement Period\s*:?\s*" + date_re + r"\s+to\s+" + date_re, text, re.I)
        if m:
            md.period_start, md.period_end = self.parse_date(m.group(1)), self.parse_date(m.group(2))
        md.statement_date = day(r"Statement Date") or md.period_end
        md.period_end = md.period_end or md.statement_date
        md.due_date = day(r"Payment Due Date")

        md.total_due = amount(r"(?:Total Amount Due|Total Outstanding)")
        md.min_due = amount(r"Minimum Amount Due")
        md.credit_limit = amount(r"(?<!Available )Credit Limit")
        md.available_credit = amount(r"Available Credit Limit")
        md.previous_balance = amount(r"Previous Balance")
        m = re.search(r"Reward Points\D{0,40}(\d+)", text)
        if m:
            md.reward_points = int(m.group(1))
        return md


if __name__ == "__main__":
    parser = SBIParser()
    
    # Test with sample text
    sample = """
    Transaction Details for Statement Period: 21 Oct 26 to 20 Nov 26
    
    Date        Merchant              Location      Amount     C/D
    21 Oct 26   REDBUS                Bangalore IN  499.25     D
    22 Oct 26   SWIGGY_FOOD           Bangalore IN  190.00     D
    24 Oct 26   GOOGLE CLOUD          Mumbai IN     2.00       C
    
    PAYMENT RECEIVED 000DP216294IDLMOEUX28NX  17 Nov 26  2,162.00  C
    """
    
    txns = parser.parse_transactions(sample)
    for t in txns:
        print(f"{t.date} | {t.merchant} | {t.amount} | {t.txn_type}")
    
    meta = parser.extract_metadata("""
    Credit Card Number XXXX XXXX XXXX 1234
    Statement Date 20 Nov 2026
    Payment Due Date 10 Dec 2026
    Credit Limit ( ₹ ) 75,000.00
    Available Credit Limit ( ₹ ) 71,185.99
    *Total Amount Due ( ₹ ) 3,814.00
    **Minimum Amount Due ( ₹ ) 200.00
    Reward Points 3526
    """)
    print(f"Meta: {meta}")