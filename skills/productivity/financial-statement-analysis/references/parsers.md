# Statement Parsers Reference v2.0

Updated to reflect the new pluggable parser architecture with registry pattern.

---

## Parser Architecture

All parsers inherit from `BaseParser` (in `scripts/parsers/registry.py`) and are registered via `@register_parser` decorator.

### BaseParser Interface

```python
class BaseParser(ABC):
    bank_name: str = "unknown"              # Must match Bank enum
    identification_keywords: List[str] = []  # Keywords for auto-detection
    transaction_patterns: List[str] = []     # Regex patterns for transaction lines
    date_formats: List[str] = [...]          # Date formats to try
    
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
        pass
    
    def parse_date(self, date_str: str) -> Optional[str]:
        """Parse date string to ISO format YYYY-MM-DD."""
        pass
    
    def normalize_amount(self, amount_str: str) -> float:
        """Normalize amount string to float."""
        pass
```

### Data Structures

```python
@dataclass
class ParsedTransaction:
    date: str              # Raw date string from statement
    merchant: str          # Raw merchant string
    amount: float          # Amount as float
    txn_type: str          # 'debit' or 'credit'
    raw_line: str          # Original line for debugging
    metadata: Dict[str, Any]  # Bank-specific extra fields

@dataclass
class StatementMetadata:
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
```

---

## Implemented Parsers

### SBI Card (`sbi_parser.py`)
**Format**: PDF tax invoice with transaction table

**Identification Keywords**: `SBI Card`, `SBI Cards and Payment Services`, `Shop & Smile`, `Reward Points`

**Transaction Pattern**:
```
Date (DD Mon YY)  Merchant (truncated)  Location  Amount  C/D
```
Example:
```
21 Oct 26  REDBUS  Bangalore IN  499.25  D
```

**Key Fields**:
- Date: `^(\d{2} \w{3} \d{2})`
- Merchant: captured until location code
- Amount: `([\d,]+\.?\d*)`
- Type: `C` (credit) or `D` (debit) at end

**Special**: Payment received lines have `PAYMENT RECEIVED` + reference ID

---

### ICICI Amazon Pay Card (`icici_parser.py`)
**Format**: PDF with "SPENDS OVERVIEW" table

**Identification Keywords**: `ICICI Bank`, `Amazon Pay ICICI`, `iMobile Pay`, `Amazon Pay balance`

**Transaction Pattern**:
```
SerNo.  Date  TxnRef  Merchant  Category%  Intl#  Amount  RewardPoints
```
Example:
```
1  19/10/2026  14402086659  REDBUS Bangalore IN  21%  6  616.98  0
```

**Key Fields**:
- Date: `(\d{2}/\d{2}/\d{4})`
- Merchant: text until category%
- Amount: last numeric before reward points
- Intl#: indicates international (non-zero = intl)

**Special**: 
- Wallet loads show as `AMAZON PAY WALLET LOAD BANGALORE IN`
- Payments show as `BBPS Payment received` with `CR` suffix

---

### Slice Card (`slice_parser.py`)
**Format**: PDF with UPI transaction list

**Identification Keywords**: `Slice`, `slice.bank.in`, `Repay`, `UPI`

**Current layout (pdftotext -layout) is a 3-line block per transaction**, not one line:
```
     Niyamat ullah          ₹45
 N
     19 Dec '26 • UPI
```
Line 1 is `merchant + amount`, line 2 is the single prefix letter, line 3 is `date • mode`. The parser matches this block first (`_MERCHANT_LINE` / `_PREFIX_LINE` / `_DATE_LINE`) and falls back to the legacy single-line form below.

**Legacy single-line pattern** (still handled):
```
R  Roop sagar food  ₹39.54  19 Oct '26 • UPI
```

**Key Fields**:
- Prefix: single letter — category hint only, never a reliable classifier (see pitfall)
- Merchant: text until the amount; names are truncated with an ellipsis (`Furkan general s…`)
- Amount: `₹([\d,]+\.?\d*)`
- Date: `(\d{1,2} \w{3} '?\d{2})` — day is not zero-padded

**Metadata traps**:
- The statement period `DD MON - DD MON` has no year; append the current year.
- `Due on D MON` is the payment due date — store it in `metadata.extra["due_date"]`, do NOT overwrite `period_end` with it.
- Reward points are comma-formatted (`Earned 2,384`); strip the comma before `int()`.

**Prefix Mapping**:
- K = Food/Dining (Kriyansh, Kamal)
- R = Food/Dining (Roop Sagar, Royal Empire) or Shopping
- B = Personal Transfer (Bunty, Bankey Bihari)
- G = Food/Dining (GVD Sonis Cafe)
- M = Food/Dining (MS China Town)
- S = Services (Sharda Infra)
- T = Transport (The RJ34 Rider)

---

### Generic Fallback (`generic_parser.py`)
**Format**: Heuristic extraction for unknown formats

**Identification Keywords**: [] (matches anything as fallback)

**Transaction Patterns**:
- `(\d{2}[\s\/\-]\w{3}[\s\/\-]\d{2,4})\s+(.+?)\s+([\d,]+\.?\d*)`
- `(\d{2}/\d{2}/\d{4})\s+(.+?)\s+([\d,]+\.?\d*)`
- `(\d{2}\s+\w{3}\s+\d{2,4})\s+(.+?)\s+([\d,]+\.?\d*)`

**Logic**: 
- Finds lines with date-like pattern + merchant + amount
- Heuristic: negative amount or "CR"/"credit" in line = credit
- Low confidence, used only when no specific parser matches

---

## Stub Parsers (Extendable)

The following parsers exist as stubs in `scripts/parsers/` with `identification_keywords` defined but `transaction_patterns` empty — ready for implementation:

| Parser | Bank | Keywords |
|--------|------|----------|
| `hdfc_parser.py` | HDFC Bank | HDFC Bank, HDFC Credit Card, Regalia, Millennia, Infinia |
| `axis_parser.py` | Axis Bank | Axis Bank, Axis Credit Card, Neo, Flipkart, Ace |
| `kotak_parser.py` | Kotak Mahindra | Kotak Mahindra Bank, Kotak Credit Card, 811, League, Platinum |
| `yes_parser.py` | Yes Bank | Yes Bank, Yes Credit Card, Marquee, Prosperity |
| `csb_parser.py` | CSB Bank | CSB Bank, Catholic Syrian Bank, Edge |
| `federal_parser.py` | Federal Bank | Federal Bank, Federal Credit Card, Signet, Scapia |
| `idfc_parser.py` | IDFC First Bank | IDFC First Bank, IDFC FIRST Bank, First Select, Classic, WOW |

### Adding a New Bank Parser

1. Create `scripts/parsers/{bank}_parser.py` following the pattern
2. Set `bank_name` to match `Bank` enum value
3. Define `identification_keywords` (unique to that bank)
4. Add `transaction_patterns` with regex for that bank's format
5. Implement `parse_transactions()` and `extract_metadata()`
6. The `@register_parser` decorator auto-registers it

---

## Normalization Rules

### Merchant Normalization
Applied in `parse_and_analyze.py` after parsing:

```python
# Examples:
"SWIGGY_FOOD Bangalore IN"           → "SWIGGY_FOOD"
"AMAZON PAY IN E COMMERC BANGALORE IN" → "AMAZON_ECOMMERCE"
"AMAZON PAY WALLET LOAD BANGALORE IN"  → "AMAZON_PAY_WALLET_LOAD"
"AMAZON PAY IN GROCERY BANGALORE IN"   → "AMAZON_GROCERY"
"GOOGLE PLAY MUMBAI IN"               → "GOOGLE_PLAY"
"OPENAI *CHATGPT SUBSCR OPENAI.COM CA" → "OPENAI_CHATGPT"
```

**Algorithm**:
1. Convert to uppercase
2. Replace punctuation with spaces
3. Collapse multiple spaces to single underscore
4. Strip leading/trailing underscores

### Date Parsing
All dates converted to ISO format `YYYY-MM-DD`.

**Supported Formats**:
- `DD Mon YY` — `21 Oct 26`
- `DD/MM/YYYY` — `21/10/2026`
- `DD Mon 'YY` — `19 Oct '26`
- `DD-MM-YYYY` — `21-10-2026`
- `YYYY-MM-DD` — `2026-10-21`
- `Month DD, YYYY` — `November 19, 2026`

### Amount Normalization
- Remove currency symbols (₹, $), commas, spaces
- Handle CR/DR suffixes: `CR` = negative (credit), `DR` = positive (debit)
- Return absolute float value; `txn_type` field tracks debit/credit

---

## Auto-Detection Logic

`detect_bank()` in `scripts/parsers/detect_bank.py` uses weighted scoring:

1. **Required keywords** (must all appear): +0.4 to +0.7 base confidence
2. **Supporting keywords**: +0.05 each
3. **Regex patterns**: +0.1 each
4. **Negative keywords** (other banks): -0.15 each

**Threshold**: Minimum 0.5-0.7 confidence per bank (configurable per signature)

Returns: `(Bank enum, confidence float, details dict)`

---

## Usage in Pipeline

```python
from scripts.parsers.registry import get_parser, auto_detect_parser
from scripts.parsers.detect_bank import detect_bank

# Option 1: Auto-detect
parser = auto_detect_parser(text)
if not parser:
    from scripts.parsers.generic_parser import GenericParser
    parser = GenericParser()

# Option 2: Known bank
parser = get_parser("sbi")  # Returns SBIParser instance

# Parse
transactions = parser.parse_transactions(text)
metadata = parser.extract_metadata(text)
```

---

## Testing Parsers

Each parser has a `__main__` block for quick testing:

```bash
python -m scripts.parsers.sbi_parser
python -m scripts.parsers.icici_parser
python -m scripts.parsers.slice_parser
```

Add sample text to the `__main__` block for regression testing.