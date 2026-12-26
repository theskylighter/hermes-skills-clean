"""Merchant normalization: raw statement text -> stable key -> readable name."""

import re

BILL_PAYMENT = "BILL_PAYMENT"

# First match wins, so specific rules come before general ones. Matched against
# upper-case text with punctuation turned into spaces.
_ALIASES = [
    (r"PAYMENT RECEIVED|BBPS PAYMENT|AUTOPAY PAYMENT", BILL_PAYMENT),
    (r"AMAZON PAY WALLET LOAD", "AMAZON_PAY_WALLET_LOAD"),
    (r"AMAZON PAY IN GROCERY|AMAZON FRESH", "AMAZON_GROCERY"),
    (r"AMAZON PAY IN E COMMER|AMAZON E ?COMMER", "AMAZON_ECOMMERCE"),
    (r"GOOGLE PLAY", "GOOGLE_PLAY"),
    (r"GOOGLE CLOUD", "GOOGLE_CLOUD"),
    (r"OPENAI|CHATGPT", "OPENAI_CHATGPT"),
    (r"SWIGGY ?INSTAMART|INSTAMART", "SWIGGY_INSTAMART"),
    (r"SWIGGY", "SWIGGY_FOOD"),
    (r"MAKEMYTRIP", "MAKEMYTRIP"),
    (r"REDBUS", "REDBUS"),
    (r"ALL INDIA MANAGEMENT A", "ALL_INDIA_MANAGEMENT_ASSOCIATION"),
    # Slice truncates long names
    (r"KRIYANSH ICE CREA", "KRIYANSH_ICE_CREAM"),
    (r"ROOP SAGAR FOOD", "ROOP_SAGAR_FOOD"),
    (r"BANKEY BIHARI CO", "BANKEY_BIHARI_CO"),
    (r"FURKAN GENERAL S", "FURKAN_GENERAL_STORE"),
]
_ALIASES = [(re.compile(rf"\b(?:{p})"), k) for p, k in _ALIASES]

_GATEWAY = re.compile(r"^(?:RAZ|RAZORPAY|PAYU|CCAVENUE|BILLDESK|PYU|PTM)\s*\*\s*")
_LOCATION = re.compile(
    r"\s+(?:BANGALORE|BENGALURU|MUMBAI|NEW DELHI|DELHI|GURGAON|GURUGRAM|NOIDA|JAIPUR|HYDERABAD|"
    r"CHENNAI|PUNE|KOLKATA)(?:\s+(?:KA|UKA|MH|RJ|DL|HR|TN|TG))?(?:\s+IN)?$")

_DISPLAY = {
    BILL_PAYMENT: "Bill payment",
    "SWIGGY_FOOD": "Swiggy",
    "SWIGGY_INSTAMART": "Swiggy Instamart",
    "AMAZON_ECOMMERCE": "Amazon",
    "AMAZON_PAY_WALLET_LOAD": "Amazon Pay wallet load",
    "MAKEMYTRIP": "MakeMyTrip",
    "OPENAI_CHATGPT": "OpenAI ChatGPT",
    "REDBUS": "redBus",
    "ALL_INDIA_MANAGEMENT_ASSOCIATION": "All India Management Assoc.",
}


def normalize_merchant(raw: str) -> str:
    text = _GATEWAY.sub("", raw.upper().strip())
    text = re.sub(r"\s+-?\d{1,3}$", "", text)          # stray reward-points column
    text = re.sub(r"[^A-Z0-9 ]", " ", text.replace("_", " "))
    text = re.sub(r"\s+", " ", text).strip()
    for pattern, key in _ALIASES:
        if pattern.search(text):
            return key
    text = _LOCATION.sub("", text)
    return text.replace(" ", "_") or "UNKNOWN"


def display_name(key: str) -> str:
    return _DISPLAY.get(key) or key.replace("_", " ").title()
