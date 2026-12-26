"""
Category Map Module

Loads and manages merchant-to-category mapping from YAML file.
"""

import yaml
from pathlib import Path
from typing import Dict, Optional, List
import logging

logger = logging.getLogger(__name__)


# Default category map (embedded fallback)
DEFAULT_CATEGORY_MAP = {
    # Food & Dining
    "SWIGGY_FOOD": "Food Delivery",
    "ZOMATO": "Food Delivery",
    "ROOP_SAGAR_FOOD": "Food/Dining",
    "GVD_SONIS_CAFE": "Food/Dining",
    "MS_CHINA_TOWN": "Food/Dining",
    "KRIYANSH_ICE_CREAM": "Food/Dining",
    "BANKEY_BIHARI_CO": "Food/Dining",
    
    # Groceries
    "BLINKIT": "Groceries",
    "BIGBASKET": "Groceries",
    "GROFERS": "Groceries",
    "AMAZON_GROCERY": "Groceries",
    "AMAZON_FRESH": "Groceries",
    "DMART": "Groceries",
    "RELIANCE_FRESH": "Groceries",
    
    # Shopping
    "AMAZON_ECOMMERCE": "Shopping",
    "AMAZON_PAY": "Shopping",
    "FLIPKART": "Shopping",
    "MYNTRA": "Shopping",
    "AJIO": "Shopping",
    "ROYAL_EMPIRE": "Shopping",
    "NYKAA": "Shopping",
    "TATA_CLIQ": "Shopping",
    
    "FURKAN_GENERAL_STORE": "Groceries",
    "SWIGGY_INSTAMART": "Groceries",
    
    # Travel
    "REDBUS": "Travel",
    "MAKEMYTRIP": "Travel",
    "GOIBIBO": "Travel",
    "IXIGO": "Travel",
    "UBER": "Travel",
    "OLA": "Travel",
    "IRCTC": "Travel",
    
    # Wallet Loads
    "AMAZON_PAY_WALLET_LOAD": "Wallet Load",
    "PAYTM_WALLET_LOAD": "Wallet Load",
    "PHONEPE_WALLET_LOAD": "Wallet Load",
    "MOBIKWIK_WALLET_LOAD": "Wallet Load",
    
    # Entertainment
    "BOOKMYSHOW": "Entertainment",
    "PVRCINEMAS": "Entertainment",
    "INOX": "Entertainment",
    "NETFLIX": "Entertainment",
    "SPOTIFY": "Entertainment",
    "HOTSTAR": "Entertainment",
    "YOUTUBE_PREMIUM": "Entertainment",
    
    # Subscriptions
    "OPENAI_CHATGPT": "Subscriptions",
    "GOOGLE_PLAY": "Subscriptions",
    "GOOGLE_CLOUD": "Subscriptions",
    "APPLE_SERVICES": "Subscriptions",
    "MICROSOFT_365": "Subscriptions",
    "GITHUB": "Subscriptions",
    "AWS": "Subscriptions",
    
    # Services
    "SHARDA_INFRA": "Services",
    "ELECTRICITY_BILL": "Services",
    "WATER_BILL": "Services",
    "GAS_BILL": "Services",
    "INTERNET_BILL": "Services",
    "MOBILE_RECHARGE": "Services",
    
    # Personal Transfers
    "BUNTY_SAINI": "Personal Transfer",
    "KAMAL_JONWAL": "Personal Transfer",
    
    # Transport
    "THE_RJ34_RIDER": "Transport",
    "PETROL_PUMP": "Transport",
    "FUEL": "Transport",
    
    # Education
    "COURSERA": "Education",
    "UDEMY": "Education",
    "ALL_INDIA_MANAGEMENT_ASSOCIATION": "Education",
    "EDX": "Education",
    
    # Health
    "PHARMACY": "Health",
    "HOSPITAL": "Health",
    "DOCTOR": "Health",
}


def load_category_map(custom_path: Optional[Path] = None) -> Dict[str, str]:
    """
    Load merchant-to-category mapping.
    
    Priority:
    1. Custom YAML file if provided
    2. Default embedded map
    """
    category_map = DEFAULT_CATEGORY_MAP.copy()
    
    if custom_path and custom_path.exists():
        try:
            with open(custom_path, 'r') as f:
                custom_map = yaml.safe_load(f)
                if custom_map:
                    category_map.update(custom_map)
                    logger.info(f"Loaded {len(custom_map)} custom category mappings")
        except Exception as e:
            logger.warning(f"Could not load custom category map: {e}")
    
    return category_map


def categorize_merchant(merchant: str, category_map: Dict[str, str]) -> Optional[str]:
    """
    Categorize a merchant using the category map.
    
    Tries exact match first, then partial match.
    """
    # Exact match
    if merchant in category_map:
        return category_map[merchant]
    
    # Partial match on whole words, longest pattern first, so AMAZON_PAY_WALLET_LOAD
    # is not swallowed by AMAZON_PAY and OLA does not match COLA.
    padded = f"_{merchant}_"
    for pattern in sorted(category_map, key=len, reverse=True):
        if f"_{pattern}_" in padded:
            return category_map[pattern]

    # Fuzzy match for common variations
    merchant_upper = merchant.upper()
    
    # Common fuzzy patterns
    fuzzy_patterns = {
        "SWIGGY": "Food Delivery",
        "ZOMATO": "Food Delivery",
        "BLINKIT": "Groceries",
        "BIGBASKET": "Groceries",
        "AMAZON": "Shopping",
        "FLIPKART": "Shopping",
        "REDBUS": "Travel",
        "UBER": "Travel",
        "OLA": "Travel",
        "BOOKMYSHOW": "Entertainment",
        "NETFLIX": "Entertainment",
        "SPOTIFY": "Entertainment",
        "OPENAI": "Subscriptions",
        "GOOGLE": "Subscriptions",
        "PHARMACY": "Health",
        "HOSPITAL": "Health",
        "PETROL": "Transport",
        "FUEL": "Transport",
    }
    
    for pattern, category in fuzzy_patterns.items():
        if f"_{pattern}_" in f"_{merchant_upper}_":
            return category
    
    return None


def add_merchant_mapping(merchant: str, category: str, custom_path: Path) -> bool:
    """Add a new merchant mapping to the custom YAML file."""
    custom_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Load existing
    custom_map = {}
    if custom_path.exists():
        try:
            with open(custom_path, 'r') as f:
                custom_map = yaml.safe_load(f) or {}
        except Exception:
            pass
    
    # Add new mapping
    custom_map[merchant.upper()] = category
    
    # Save
    try:
        with open(custom_path, 'w') as f:
            yaml.dump(custom_map, f, default_flow_style=False, sort_keys=True)
        return True
    except Exception as e:
        logger.error(f"Could not save category map: {e}")
        return False


if __name__ == "__main__":
    # Test categorization
    cmap = load_category_map()
    
    test_merchants = [
        "SWIGGY_FOOD",
        "SWIGGY_FOOD_BANGALORE_IN",
        "BLINKIT",
        "AMAZON_ECOMMERCE",
        "REDBUS_BANGALORE_IN",
        "BOOKMYSHOW",
        "OPENAI_CHATGPT",
        "UNKNOWN_MERCHANT",
    ]
    
    for m in test_merchants:
        cat = categorize_merchant(m, cmap)
        print(f"{m} -> {cat}")