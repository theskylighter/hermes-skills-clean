"""
Bank Detection Module

Automatically identifies the bank/issuer from statement text content.
Uses keyword matching with confidence scoring.
"""

import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


class Bank(Enum):
    SBI = "sbi"
    ICICI = "icici"
    SLICE = "slice"
    HDFC = "hdfc"
    AXIS = "axis"
    KOTAK = "kotak"
    YES = "yes"
    CSB = "csb"
    FEDERAL = "federal"
    IDFC = "idfc"
    UNKNOWN = "unknown"


@dataclass
class BankSignature:
    """Signature patterns for a bank statement"""
    name: Bank
    # High-confidence keywords (must appear)
    required_keywords: List[str]
    # Supporting keywords (boost confidence)
    supporting_keywords: List[str]
    # Negative keywords (reduce confidence if present)
    negative_keywords: List[str]
    # Regex patterns for unique identifiers
    regex_patterns: List[str]
    # Minimum confidence threshold
    min_confidence: float = 0.7


BANK_SIGNATURES = [
    BankSignature(
        name=Bank.SBI,
        required_keywords=[
            "SBI Card", "SBI Cards and Payment Services",
            "Shop & Smile", "Reward Points"
        ],
        supporting_keywords=[
            "GSTIN", "DLF Cyber City", "Gurugram",
            "sbicard.com", "CKYC", "Flexipay"
        ],
        negative_keywords=[
            "ICICI", "Amazon Pay", "Slice", "HDFC"
        ],
        regex_patterns=[
            r"SBI\s*Card",
            r"SBI\s*Cards\s*and\s*Payment\s*Services",
            r"Shop\s*&\s*Smile",
            r"GSTIN\s*of\s*SBI\s*Card",
        ],
        min_confidence=0.6
    ),
    BankSignature(
        name=Bank.ICICI,
        required_keywords=[
            "ICICI Bank", "Amazon Pay ICICI",
            "iMobile Pay", "Amazon Pay balance"
        ],
        supporting_keywords=[
            "ICICI Bank Tower", "Vadodara",
            "icicibank.com", "Amazon Pay Credit Card",
            "5%", "3%", "2%", "1%", "cashback"
        ],
        negative_keywords=[
            "SBI Card", "Slice", "HDFC"
        ],
        regex_patterns=[
            r"ICICI\s*Bank",
            r"Amazon\s*Pay\s*ICICI",
            r"iMobile\s*Pay",
            r"Amazon\s*Pay\s*balance",
        ],
        min_confidence=0.6
    ),
    BankSignature(
        name=Bank.SLICE,
        required_keywords=[
            "Slice", "slice.bank.in",
            "slice credit card"
        ],
        supporting_keywords=[
            "Indiqube Ashford Park View",
            "Koramangala", "Bengaluru",
            "customergrievance@slice.bank.in",
            "UPI", "Repay"
        ],
        negative_keywords=[
            "SBI Card", "ICICI", "HDFC", "Amazon Pay"
        ],
        regex_patterns=[
            r"\bSlice\b",
            r"slice\.bank\.in",
            r"Indiqube\s*Ashford",
        ],
        min_confidence=0.6
    ),
    BankSignature(
        name=Bank.HDFC,
        required_keywords=[
            "HDFC Bank", "HDFC Credit Card",
            "HDFC Bank Credit Card"
        ],
        supporting_keywords=[
            "HDFC Bank House", "Mumbai",
            "hdfcbank.com", "NetBanking",
            "Regalia", "Millennia", "Infinia"
        ],
        negative_keywords=[
            "SBI Card", "ICICI", "Slice"
        ],
        regex_patterns=[
            r"HDFC\s*Bank",
            r"HDFC\s*Credit\s*Card",
        ],
        min_confidence=0.6
    ),
    BankSignature(
        name=Bank.AXIS,
        required_keywords=[
            "Axis Bank", "Axis Credit Card",
            "Axis Bank Credit Card"
        ],
        supporting_keywords=[
            "Axis House", "Mumbai",
            "axisbank.com", "Neo", "Flipkart", "Ace"
        ],
        negative_keywords=[
            "SBI Card", "ICICI", "HDFC"
        ],
        regex_patterns=[
            r"Axis\s*Bank",
            r"Axis\s*Credit\s*Card",
        ],
        min_confidence=0.6
    ),
    BankSignature(
        name=Bank.KOTAK,
        required_keywords=[
            "Kotak Mahindra Bank", "Kotak Credit Card",
            "Kotak Bank Credit Card"
        ],
        supporting_keywords=[
            "Kotak Mahindra Bank Ltd", "Mumbai",
            "kotak.com", "811", "League", "Platinum"
        ],
        negative_keywords=[
            "SBI Card", "ICICI", "HDFC"
        ],
        regex_patterns=[
            r"Kotak\s*Mahindra\s*Bank",
            r"Kotak\s*Credit\s*Card",
        ],
        min_confidence=0.6
    ),
    BankSignature(
        name=Bank.YES,
        required_keywords=[
            "Yes Bank", "Yes Credit Card",
            "Yes Bank Credit Card"
        ],
        supporting_keywords=[
            "Yes Bank Ltd", "Mumbai",
            "yesbank.in", "Marquee", "Prosperity"
        ],
        negative_keywords=[
            "SBI Card", "ICICI", "HDFC"
        ],
        regex_patterns=[
            r"\bYes\s*Bank\b",
            r"YES\s*BANK",
        ],
        min_confidence=0.6
    ),
    BankSignature(
        name=Bank.CSB,
        required_keywords=[
            "CSB Bank", "CSB Credit Card",
            "Catholic Syrian Bank"
        ],
        supporting_keywords=[
            "CSB Bank Ltd", "Thrissur",
            "csb.co.in", "Edge"
        ],
        negative_keywords=[],
        regex_patterns=[
            r"CSB\s*Bank",
            r"Catholic\s*Syrian\s*Bank",
        ],
        min_confidence=0.5
    ),
    BankSignature(
        name=Bank.FEDERAL,
        required_keywords=[
            "Federal Bank", "Federal Credit Card"
        ],
        supporting_keywords=[
            "Federal Bank Ltd", "Aluva",
            "federalbank.co.in", "Signet", "Scapia"
        ],
        negative_keywords=[],
        regex_patterns=[
            r"Federal\s*Bank",
        ],
        min_confidence=0.5
    ),
    BankSignature(
        name=Bank.IDFC,
        required_keywords=[
            "IDFC First Bank", "IDFC Credit Card",
            "IDFC FIRST Bank"
        ],
        supporting_keywords=[
            "IDFC FIRST Bank Ltd", "Mumbai",
            "idfcfirstbank.com", "First Select", "Classic", "WOW"
        ],
        negative_keywords=[],
        regex_patterns=[
            r"IDFC\s*First\s*Bank",
            r"IDFC\s*FIRST\s*Bank",
        ],
        min_confidence=0.5
    ),
]


def detect_bank(text: str) -> Tuple[Bank, float, Dict]:
    """
    Detect bank from statement text.
    
    Returns:
        Tuple of (detected_bank, confidence, details_dict)
    """
    text_lower = text.lower()
    text_upper = text.upper()
    
    best_bank = Bank.UNKNOWN
    best_confidence = 0.0
    best_details = {}
    
    for sig in BANK_SIGNATURES:
        confidence = 0.0
        details = {
            "matched_required": [],
            "matched_supporting": [],
            "matched_negative": [],
            "matched_regex": []
        }
        
        # Check required keywords (high weight)
        required_matches = 0
        for kw in sig.required_keywords:
            if kw.lower() in text_lower:
                required_matches += 1
                details["matched_required"].append(kw)
        
        if required_matches == 0:
            # No required keywords = not this bank
            continue
        
        # Required keywords present - base confidence
        confidence = 0.4 + (0.3 * min(required_matches / len(sig.required_keywords), 1.0))
        
        # Supporting keywords (medium weight)
        for kw in sig.supporting_keywords:
            if kw.lower() in text_lower:
                confidence += 0.05
                details["matched_supporting"].append(kw)
        
        # Regex patterns (high weight)
        for pattern in sig.regex_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                confidence += 0.1
                details["matched_regex"].append(pattern)
        
        # Negative keywords (penalty)
        for kw in sig.negative_keywords:
            if kw.lower() in text_lower:
                confidence -= 0.15
                details["matched_negative"].append(kw)
        
        # Clamp confidence
        confidence = max(0.0, min(1.0, confidence))
        
        # Check minimum threshold
        if confidence >= sig.min_confidence and confidence > best_confidence:
            best_confidence = confidence
            best_bank = sig.name
            best_details = details
    
    return best_bank, best_confidence, best_details


def get_bank_parser_module(bank: Bank) -> str:
    """Get the parser module name for a detected bank."""
    parser_map = {
        Bank.SBI: "parsers.sbi_parser",
        Bank.ICICI: "parsers.icici_parser",
        Bank.SLICE: "parsers.slice_parser",
        Bank.HDFC: "parsers.hdfc_parser",
        Bank.AXIS: "parsers.axis_parser",
        Bank.KOTAK: "parsers.kotak_parser",
        Bank.YES: "parsers.yes_parser",
        Bank.CSB: "parsers.csb_parser",
        Bank.FEDERAL: "parsers.federal_parser",
        Bank.IDFC: "parsers.idfc_parser",
        Bank.UNKNOWN: "parsers.generic_parser",
    }
    return parser_map.get(bank, "parsers.generic_parser")


if __name__ == "__main__":
    # Test with sample texts
    test_cases = [
        ("SBI Card statement with Shop & Smile Reward Points GSTIN of SBI Card", Bank.SBI),
        ("ICICI Bank Amazon Pay ICICI iMobile Pay Amazon Pay balance 5% cashback", Bank.ICICI),
        ("Slice credit card slice.bank.in Indiqube Ashford Park View Koramangala", Bank.SLICE),
        ("HDFC Bank Credit Card Regalia Millennia NetBanking", Bank.HDFC),
        ("Axis Bank Credit Card Neo Flipkart Ace", Bank.AXIS),
        ("Random text without bank keywords", Bank.UNKNOWN),
    ]
    
    for text, expected in test_cases:
        bank, conf, details = detect_bank(text)
        status = "✓" if bank == expected else "✗"
        print(f"{status} Expected: {expected.value}, Got: {bank.value} (conf: {conf:.2f})")
        if bank != Bank.UNKNOWN:
            print(f"    Required: {details['matched_required']}")
            print(f"    Supporting: {details['matched_supporting']}")
            print(f"    Regex: {details['matched_regex']}")
            if details['matched_negative']:
                print(f"    Negative: {details['matched_negative']}")