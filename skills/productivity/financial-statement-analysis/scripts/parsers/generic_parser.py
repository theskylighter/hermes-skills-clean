"""
Generic Statement Parser (Fallback)

Fallback parser for unknown bank formats. Uses heuristic extraction.
"""

import re
from typing import List, Dict, Any, Optional
from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser
from datetime import datetime


@register_parser
class GenericParser(BaseParser):
    bank_name = "generic"
    identification_keywords = []  # Matches anything as fallback
    
    transaction_patterns = [
        # Generic date + merchant + amount patterns
        r"(\d{2}[\s\/\-]\w{3}[\s\/\-]\d{2,4})\s+(.+?)\s+([\d,]+\.?\d*)",
        r"(\d{2}/\d{2}/\d{4})\s+(.+?)\s+([\d,]+\.?\d*)",
        r"(\d{2}\s+\w{3}\s+\d{2,4})\s+(.+?)\s+([\d,]+\.?\d*)",
    ]
    
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        transactions = []
        
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 10:
                continue
            
            # Skip obvious non-transaction lines
            if any(skip in line.lower() for skip in [
                "statement", "summary", "total", "balance", "limit", 
                "due", "payment", "reward", "points", "gst", "tax",
                "page", "date", "merchant", "amount", "category"
            ]) and not re.search(r"\d{2}[\s\/\-]\w{3}", line):
                continue
            
            for pattern in self.transaction_patterns:
                matches = re.findall(pattern, line)
                for match in matches:
                    if len(match) >= 3:
                        date_str, merchant, amount_str = match[:3]
                        amount = self.normalize_amount(amount_str)
                        
                        # Heuristic: if amount is negative or line has "cr"/"credit", it's a credit
                        txn_type = "credit" if ("cr" in line.lower() or "credit" in line.lower() or amount < 0) else "debit"
                        amount = abs(amount)
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant=merchant.strip(),
                            amount=amount,
                            txn_type=txn_type,
                            raw_line=line,
                            metadata={"parser": "generic", "heuristic": True}
                        ))
                        break
        
        return transactions
    
    def extract_metadata(self, text: str) -> StatementMetadata:
        metadata = StatementMetadata(bank="generic")
        
        # Try to find card number pattern
        card_match = re.search(r"XXXX XXXX XXXX (\d{4})", text)
        if card_match:
            metadata.card_last4 = card_match.group(1)
        
        # Try to find date patterns
        date_patterns = [
            r"Statement Date\s+(\d{2} \w{3} \d{4})",
            r"Statement Date\s+([A-Za-z]+ \d{1,2}, \d{4})",
            r"(\d{2} \w{3}) - (\d{2} \w{3})",
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                if match.lastindex >= 1:
                    parsed = self.parse_date(match.group(1))
                    if parsed:
                        metadata.statement_date = parsed
                if match.lastindex >= 2:
                    parsed = self.parse_date(match.group(2))
                    if parsed:
                        metadata.period_end = parsed
                break
        
        # Try to find amounts
        amount_patterns = [
            (r"Total Amount Due\s+([\d,]+\.?\d*)", "total_due"),
            (r"Minimum Amount Due\s+([\d,]+\.?\d*)", "min_due"),
            (r"Credit Limit\s+([\d,]+\.?\d*)", "credit_limit"),
            (r"Available Credit\s+([\d,]+\.?\d*)", "available_credit"),
        ]
        
        for pattern, attr in amount_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    setattr(metadata, attr, float(match.group(1).replace(',', '')))
                except ValueError:
                    pass
        
        return metadata


if __name__ == "__main__":
    parser = GenericParser()
    
    sample = """
    21 Oct 2026 Some Merchant 499.25
    22/10/2026 Another Merchant 190.00
    """
    
    txns = parser.parse_transactions(sample)
    for t in txns:
        print(f"{t.date} | {t.merchant} | {t.amount} | {t.txn_type}")