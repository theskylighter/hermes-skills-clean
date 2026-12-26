"""
IDFC First Bank Statement Parser

Parses IDFC First Bank credit card PDF statements.
Extends the base parser with idfc-specific patterns.
"""

import re
from typing import List, Dict, Any, Optional
from .registry import BaseParser, ParsedTransaction, StatementMetadata, register_parser


@register_parser
class IdfcParser(BaseParser):
    bank_name = "idfc"
    identification_keywords = ['IDFC First Bank', 'IDFC FIRST Bank', 'First Select', 'Classic', 'WOW']
    
    transaction_patterns = [
        # TODO: Add IDFC First Bank-specific transaction regex patterns
        # Example patterns to customize:
        # r"(\d{2}/\d{2}/\d{4})\s+(.+?)\s+([\d,]+\.?\d*)",
        # r"(\d{2} \w{3} \d{2,4})\s+(.+?)\s+([\d,]+\.?\d*)",
    ]
    
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        transactions = []
        
        lines = text.split('\n')
        in_transaction_section = False
        
        for line in lines:
            line = line.strip()
            if not line or len(line) < 10:
                continue
            
            # TODO: Add IDFC First Bank-specific section detection
            # if "Transaction Details" in line:
            #     in_transaction_section = True
            #     continue
            
            # if in_transaction_section and ("Summary" in line or "Total" in line):
            #     break
            
            # if not in_transaction_section:
            #     continue
            
            # Skip headers
            if any(skip in line for skip in ["Date", "Merchant", "Amount", "---"]):
                continue
            
            # Try patterns
            for pattern in self.transaction_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    groups = match.groups()
                    if len(groups) >= 3:
                        date_str, merchant, amount_str = groups[:3]
                        amount = self.normalize_amount(amount_str)
                        txn_type = "credit" if "CR" in line.upper() else "debit"
                        
                        transactions.append(ParsedTransaction(
                            date=date_str,
                            merchant=merchant.strip(),
                            amount=amount,
                            txn_type=txn_type,
                            raw_line=line,
                            metadata={"parser": "idfc"}
                        ))
                        break
        
        return transactions
    
    def extract_metadata(self, text: str) -> StatementMetadata:
        metadata = StatementMetadata(bank="idfc")
        
        # TODO: Add IDFC First Bank-specific metadata extraction
        # Common patterns:
        # card_match = re.search(r"XXXX XXXX XXXX (\d{4})", text)
        # if card_match:
        #     metadata.card_last4 = card_match.group(1)
        # 
        # stmt_date_match = re.search(r"Statement Date\s+(\d{2} \w{3} \d{4})", text)
        # if stmt_date_match:
        #     metadata.statement_date = self.parse_date(stmt_date_match.group(1))
        # 
        # limit_match = re.search(r"Credit Limit\s+([\d,]+\.?\d*)", text)
        # if limit_match:
        #     metadata.credit_limit = float(limit_match.group(1).replace(',', ''))
        
        return metadata


if __name__ == "__main__":
    parser = IdfcParser()
    
    # Test with sample text (add real sample for testing)
    sample = """
    # Add sample IDFC First Bank statement text here
    """
    
    txns = parser.parse_transactions(sample)
    for t in txns:
        print(f"{t.date} | {t.merchant} | {t.amount} | {t.txn_type}")
    
    meta = parser.extract_metadata("""
    # Add sample metadata text here
    """)
    print(f"Meta: {meta}")
