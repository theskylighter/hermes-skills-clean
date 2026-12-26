"""
PDF Password Unlock Module

Handles password-protected credit card statement PDFs from Indian banks.
Supports common password patterns: DOB (DDMMYYYY), PAN, last 4 digits, etc.
"""

try:
    import pikepdf
    PIKEPDF_AVAILABLE = True
except ImportError:
    pikepdf = None
    PIKEPDF_AVAILABLE = False

from pathlib import Path
from typing import List, Optional, Tuple
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import logging
logger = logging.getLogger(__name__)


# Common password patterns for Indian bank statements
PASSWORD_PATTERNS = [
    # DOB patterns
    lambda dob: dob.strftime("%d%m%Y") if dob else None,      # DDMMYYYY
    lambda dob: dob.strftime("%d-%m-%Y") if dob else None,    # DD-MM-YYYY
    lambda dob: dob.strftime("%d/%m/%Y") if dob else None,    # DD/MM/YYYY
    lambda dob: dob.strftime("%d%m%y") if dob else None,       # DDMMYY
    lambda dob: dob.strftime("%d-%m-%y") if dob else None,    # DD-MM-YY
    lambda dob: dob.strftime("%m%Y") if dob else None,         # MMYYYY
    lambda dob: dob.strftime("%Y") if dob else None,           # YYYY
    lambda dob: dob.strftime("%d%m") if dob else None,         # DDMM
    
    # PAN-based (first 4 + last 4, etc.)
    lambda pan: pan[:4].lower() if pan else None,
    lambda pan: pan[-4:].upper() if pan else None,
    lambda pan: pan.lower() if pan else None,
    lambda pan: pan.upper() if pan else None,
    
    # Card last 4 digits
    lambda card_last4: card_last4 if card_last4 else None,
    
    # Common static passwords
    "1234",
    "123456",
    "0000",
    "password",
    "statement",
]


def generate_password_candidates(
    dob: Optional[str] = None,
    pan: Optional[str] = None,
    card_last4: Optional[str] = None,
    custom_patterns: Optional[List[str]] = None,
    name: Optional[str] = None
) -> List[str]:
    """
    Generate list of password candidates to try.
    
    Args:
        dob: Date of birth in YYYY-MM-DD format
        pan: PAN card number
        card_last4: Last 4 digits of card
        custom_patterns: Additional patterns to try
    
    Returns:
        List of password strings to attempt
    """
    candidates = []
    
    # Parse DOB if provided
    dob_obj = None
    if dob:
        try:
            dob_obj = datetime.strptime(dob, "%Y-%m-%d")
        except ValueError:
            pass
    
    # Documented bank rules first: ICICI = first 4 letters of name + DDMM,
    # SBI = DDMMYYYY + last 4 of card (card_last4 may be a comma-separated list).
    last4s = [x.strip() for x in (card_last4 or "").split(",") if x.strip()]
    if dob_obj and name:
        letters = re.sub(r"[^a-z]", "", name.lower())[:4]
        candidates += [letters + dob_obj.strftime("%d%m"), letters.upper() + dob_obj.strftime("%d%m")]
    if dob_obj:
        candidates += [dob_obj.strftime("%d%m%Y") + x for x in last4s]
    candidates += last4s
    card_last4 = None

    # Apply pattern functions
    for pattern_fn in PASSWORD_PATTERNS:
        try:
            if callable(pattern_fn):
                result = None
                if dob_obj and 'dob' in pattern_fn.__code__.co_varnames:
                    result = pattern_fn(dob_obj)
                elif pan and 'pan' in pattern_fn.__code__.co_varnames:
                    result = pattern_fn(pan)
                elif card_last4 and 'card_last4' in pattern_fn.__code__.co_varnames:
                    result = pattern_fn(card_last4)
                else:
                    result = pattern_fn()
                
                if result:
                    candidates.append(str(result))
            else:
                # Static password
                candidates.append(str(pattern_fn))
        except Exception:
            continue
    
    # Add custom patterns
    if custom_patterns:
        candidates.extend(custom_patterns)
    
    # Deduplicate while preserving order
    seen = set()
    unique_candidates = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            unique_candidates.append(c)
    
    return unique_candidates


def unlock_pdf(
    pdf_path: Path,
    passwords: List[str],
    output_path: Optional[Path] = None
) -> Tuple[bool, Optional[bytes], Optional[str]]:
    """
    Attempt to unlock a password-protected PDF.
    
    Args:
        pdf_path: Path to the encrypted PDF
        passwords: List of passwords to try
        output_path: Optional path to save unlocked PDF
    
    Returns:
        Tuple of (success, unlocked_bytes, password_used)
    """
    if not PIKEPDF_AVAILABLE:
        raise RuntimeError("pikepdf not installed. Install with: pip install pikepdf")
    
    import tempfile
    for pwd in passwords:
        try:
            pdf = pikepdf.open(pdf_path, password=pwd)
            # pikepdf 10.x has no save_to_bytes(); save to temp file then read bytes
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
                tmp_path = Path(tmp.name)
            try:
                pdf.save(tmp_path)
                unlocked_bytes = tmp_path.read_bytes()
            finally:
                tmp_path.unlink(missing_ok=True)
            
            if output_path:
                with open(output_path, 'wb') as f:
                    f.write(unlocked_bytes)
            
            pdf.close()
            return True, unlocked_bytes, pwd
            
        except pikepdf.PasswordError:
            continue
        except Exception as e:
            logger.debug("unlock attempt failed for %s: %s", pdf_path.name, e)
            continue
    
    return False, None, None


def unlock_pdf_with_fallback(
    pdf_path: Path,
    dob: Optional[str] = None,
    pan: Optional[str] = None,
    card_last4: Optional[str] = None,
    custom_patterns: Optional[List[str]] = None,
    output_path: Optional[Path] = None,
    name: Optional[str] = None
) -> Tuple[bool, Optional[bytes], Optional[str]]:
    """
    High-level unlock with automatic password candidate generation.
    """
    candidates = generate_password_candidates(
        dob=dob,
        pan=pan,
        card_last4=card_last4,
        custom_patterns=custom_patterns,
        name=name
    )

    if not PIKEPDF_AVAILABLE:
        logger.warning("pikepdf not installed — cannot unlock password-protected PDFs")
        return False, None, None

    return unlock_pdf(pdf_path, candidates, output_path)


def is_encrypted(pdf_path: Path) -> bool:
    """True if the PDF needs a password to open."""
    if not PIKEPDF_AVAILABLE:
        return False
    try:
        pikepdf.open(pdf_path).close()
        return False
    except pikepdf.PasswordError:
        return True
    except Exception:
        return False


def extract_text_from_pdf(pdf_path: Path, raw: bool = False) -> str:
    """Extract the text layer with pdftotext. Empty string if there is none."""
    import subprocess
    try:
        result = subprocess.run(["pdftotext", "-raw" if raw else "-layout", str(pdf_path), "-"],
                                capture_output=True, text=True, timeout=60)
        return result.stdout if result.returncode == 0 else ""
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return ""


def ocr_pdf(pdf_path: Path, max_pages: int = 3, dpi: int = 300) -> str:
    """OCR the first pages of an image-only PDF (transactions are at the front)."""
    import subprocess
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-l", str(max_pages), "-png",
                        str(pdf_path), f"{td}/page"], check=True, capture_output=True, timeout=180)
        def read(img: Path) -> str:
            # One thread per page: parallel pages beat tesseract's own threading.
            env = dict(os.environ, OMP_THREAD_LIMIT="1")
            return subprocess.run(["tesseract", str(img), "-", "--psm", "4"], check=True, text=True,
                                  capture_output=True, timeout=180, env=env).stdout

        with ThreadPoolExecutor(max_workers=3) as pool:
            return "\f".join(pool.map(read, sorted(Path(td).glob("page*.png"))))


if __name__ == "__main__":
    # Test password generation
    candidates = generate_password_candidates(
        dob="1995-03-15",
        pan="ABCDE1234F",
        card_last4="1234"
    )
    print(f"Generated {len(candidates)} candidates:")
    for c in candidates[:20]:
        print(f"  {c}")
    if len(candidates) > 20:
        print(f"  ... and {len(candidates) - 20} more")