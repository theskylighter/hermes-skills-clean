"""
Parser Registry Module

Pluggable parser architecture for bank statement formats.
Each bank has its own parser module implementing a common interface.
"""

import re
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import importlib
import logging

logger = logging.getLogger(__name__)


@dataclass
class ParsedTransaction:
    """Parsed transaction before normalization"""
    date: str              # Raw date string from statement
    merchant: str          # Raw merchant string
    amount: float          # Amount as float
    txn_type: str          # 'debit' or 'credit'
    raw_line: str          # Original line for debugging
    metadata: Dict[str, Any]  # Bank-specific extra fields
    raw_merchant: str      # Extracted merchant name


@dataclass
class StatementMetadata:
    """Statement-level metadata extracted from PDF"""
    bank: str
    statement_date: Optional[str] = None
    period_start: Optional[str] = None
    period_end: Optional[str] = None
    total_due: Optional[float] = None
    min_due: Optional[float] = None
    credit_limit: Optional[float] = None
    available_credit: Optional[float] = None
    card_last4: Optional[str] = None
    card_type: Optional[str] = None
    reward_points: Optional[int] = None
    extra: Dict[str, Any] = None
    due_date: Optional[str] = None
    previous_balance: Optional[float] = None
    stated_purchases: Optional[float] = None   # purchases/charges printed on the statement
    stated_credits: Optional[float] = None     # payments + refunds printed on the statement


class BaseParser(ABC):
    """Abstract base class for statement parsers."""
    
    # Bank identifier (must match Bank enum)
    bank_name: str = "unknown"
    
    # Keywords that identify this bank's statement format
    identification_keywords: List[str] = []
    
    # Regex patterns for transaction lines
    transaction_patterns: List[str] = []
    
    # Date format patterns to try
    date_formats: List[str] = [
        "%d %b %Y", "%d %b %y", "%d %b '%y",
        "%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y", "%Y-%m-%d",
        "%B %d, %Y", "%b %d, %Y",
    ]
    
    def __init__(self):
        self.compiled_patterns = [re.compile(p, re.IGNORECASE | re.MULTILINE) 
                                   for p in self.transaction_patterns]
    
    @abstractmethod
    def parse_transactions(self, text: str) -> List[ParsedTransaction]:
        """Parse transactions from statement text."""
        pass
    
    @abstractmethod
    def extract_metadata(self, text: str) -> StatementMetadata:
        """Extract statement-level metadata."""
        pass
    
    def can_parse(self, text: str) -> bool:
        """Check if this parser can handle the given text."""
        text_lower = text.lower()
        return all(kw.lower() in text_lower for kw in self.identification_keywords)
    
    def parse_date(self, date_str: str) -> Optional[str]:
        """Parse date string to ISO format YYYY-MM-DD."""
        date_str = re.sub(r"\s+", " ", date_str.strip())
        for fmt in self.date_formats:
            try:
                return datetime.strptime(date_str, fmt).strftime("%Y-%m-%d")
            except ValueError:
                continue
        logger.warning(f"Could not parse date: {date_str}")
        return None

    def normalize_amount(self, amount_str: str, ocr: bool = False) -> float:
        """Return the absolute amount. Direction lives in txn_type, never in the sign.

        ocr=True re-inserts a decimal point that OCR dropped ("18800" -> 188.00).
        It must stay off for text PDFs, where "150" really is 150 rupees.
        """
        cleaned = re.sub(r"[^\d.]", "", amount_str)
        if not cleaned.strip("."):
            return 0.0
        if ocr and "." not in cleaned and len(cleaned) > 2:
            cleaned = cleaned[:-2] + "." + cleaned[-2:]
        return abs(float(cleaned))


# Parser registry
_PARSER_REGISTRY: Dict[str, BaseParser] = {}


def register_parser(parser_class: type) -> type:
    """Decorator to register a parser class."""
    instance = parser_class()
    _PARSER_REGISTRY[instance.bank_name] = instance
    logger.info(f"Registered parser for {instance.bank_name}")
    return parser_class


def get_parser(bank_name: str) -> Optional[BaseParser]:
    """Get parser instance for a bank."""
    return _PARSER_REGISTRY.get(bank_name.lower())


def get_all_parsers() -> List[BaseParser]:
    """Get all registered parsers."""
    return list(_PARSER_REGISTRY.values())


def auto_detect_parser(text: str) -> Optional[BaseParser]:
    """Auto-detect the appropriate parser for the given text."""
    for parser in _PARSER_REGISTRY.values():
        if parser.can_parse(text):
            logger.info(f"Auto-detected parser: {parser.bank_name}")
            return parser
    return None


# Import all parser modules to register them
def _load_parsers():
    """Load all parser modules from the parsers package."""
    parser_modules = [
        "sbi_parser",
        "icici_parser", 
        "slice_parser",
        "hdfc_parser",
        "axis_parser",
        "kotak_parser",
        "yes_parser",
        "csb_parser",
        "federal_parser",
        "idfc_parser",
        "generic_parser",
    ]
    
    for module_name in parser_modules:
        try:
            importlib.import_module(f".{module_name}", package="scripts.parsers")
        except ImportError as e:
            logger.debug(f"Parser {module_name} not available: {e}")


# Load parsers on import
_load_parsers()


if __name__ == "__main__":
    # Test registry
    print("Registered parsers:")
    for name, parser in _PARSER_REGISTRY.items():
        print(f"  {name}: {parser.__class__.__name__}")
        print(f"    Keywords: {parser.identification_keywords}")