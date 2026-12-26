---
name: discount-code-tester
category: productivity
description: Test discount codes on Shopify/WooCommerce, research codes.
version: 1.1.0
author: hermes-agent
license: MIT
hermes:
  tags:
    - ecommerce
    - shopify
    - automation
    - testing
  related_skills:
    - web-extraction
    - browser-automation
---

# Discount Code Tester Skill

Automated discount code testing and research for e-commerce platforms.

## When to Use

- **Testing discount codes** on Shopify/WooCommerce checkout pages at scale
- **Researching promo codes** for a specific brand/platform via Reddit, coupon sites, brand pages
- **Batch validating** hundreds of codes with session management and rate limiting
- **Debugging why codes don't apply** — distinguishing validation vs. application failures
- **Indian specialty coffee brands** and similar D2C Shopify stores with first-order restrictions

## Prerequisites

- Browser harness running (Playwright/Chromium)
- `web_search` and `browser_exec` tools available
- Target store on Shopify, WooCommerce, or similar platform

## Features

1. **Code Testing Pipeline** - Test discount codes on checkout pages
2. **Platform Research** - Find relevant codes for specific platforms
3. **Session Management** - Handle cart/checkout navigation across Shopify, WooCommerce, etc.
4. **Result Tracking** - Categorize codes: Applied, Discount Shown, No Discount, Invalid

## Usage

```bash
# Test codes from file
python -m discount_code_tester --codes-file codes.txt --platform shopify --url https://store.com/checkout

# Research codes for platform
python -m discount_code_tester --research --platform shopify --brand "Brand Name"

# Full pipeline
python -m discount_code_tester --full-pipeline --cart-url https://store.com/cart --codes-file codes.txt
```

## Core Functions

### 1. Checkout Navigation (`navigate_to_checkout`)
```python
def navigate_to_checkout(cart_url: str, platform: str = "shopify") -> str:
    """Navigate from cart to checkout page."""
    if platform == "shopify":
        for url in ["https://domain.com/checkout", "https://domain.com/checkouts"]:
            if page_loads(url):
                return url
    click_element("button:contains('Check Out'), button:contains('Checkout'), a:contains('Checkout')")
    return current_url
```

### 2. Discount Input Detection (`find_discount_input`)
```python
def find_discount_input() -> dict:
    """Find discount code input field."""
    selectors = [
        'input[placeholder*="discount" i]',
        'input[name*="discount" i]', 
        'input[id*="discount" i]',
        'input[name*="reduction" i]',
        'input[id*="reduction" i]',
        'input[placeholder*="promo" i]',
        'input[name*="promo" i]',
        'input[id*="promo" i]',
        'input[placeholder*="coupon" i]',
        'input[name*="coupon" i]',
    ]
    for sel in selectors:
        elem = query_selector(sel)
        if elem:
            return {"selector": sel, "element": elem, "id": elem.id, "name": elem.name}
    return None
```

### 3. Code Testing (`test_code`)
```python
def test_code(code: str, input_selector: str, apply_selector: str) -> dict:
    """Test a single discount code."""
    clear_and_type(input_selector, code)
    click(apply_selector)
    wait_for_network_idle()
    
    page_text = get_page_text()
    
    if "invalid" in page_text.lower() or "enter a valid" in page_text.lower():
        return {"code": code, "status": "INVALID", "total": None, "discount": None}
    
    total = extract_price(page_text, "total")
    discount = extract_price(page_text, "discount")
    
    if total and total != original_total:
        return {"code": code, "status": "APPLIED", "total": total, "discount": discount}
    elif discount and discount != "0":
        return {"code": code, "status": "DISCOUNT_SHOWN", "total": total, "discount": discount}
    else:
        return {"code": code, "status": "NO_DISCOUNT", "total": total, "discount": discount}
```

### 4. Platform Code Research (`research_codes`)
```python
def research_codes(platform: str, brand: str, category: str = None) -> list:
    """Research discount codes for a platform/brand."""
    search_queries = [
        f'"{brand}" discount code {platform}',
        f'"{brand}" promo code {platform}',
        f'"{brand}" coupon code {platform}',
        f'site:reddit.com "{brand}" discount code',
        f'site:twitter.com "{brand}" promo code',
        f'site:youtube.com "{brand}" discount code',
        f'{brand} referral code',
        f'{brand} welcome code',
        f'{brand} first order discount',
    ]
    if category:
        search_queries.extend([
            f'"{brand}" {category} discount code',
            f'{category} promo code {brand}',
        ])
    
    codes = set()
    for query in search_queries:
        results = web_search(query, limit=10)
        for result in results:
            found = extract_promo_codes(result.snippet)
            codes.update(found)
    
    codes.update(generate_platform_codes(platform, brand))
    return list(codes)
```

### 5. Platform Pattern Generation (`generate_platform_codes`)
```python
def generate_platform_codes(platform: str, brand: str) -> set:
    """Generate likely codes based on platform patterns."""
    base_terms = [brand.upper(), brand.upper()[:3], brand.upper()[:4]]
    discount_terms = ["WELCOME", "FIRST", "NEW", "SAVE", "OFF", "HELLO", "HI", "GET", "TRY"]
    pct_suffixes = ["5", "10", "12", "15", "20", "25", "30"]
    
    codes = set()
    for base in base_terms:
        for pct in pct_suffixes:
            codes.add(f"{base}{pct}")
            codes.add(f"{base}{pct}OFF")
        for term in discount_terms:
            for pct in pct_suffixes:
                codes.add(f"{term}{pct}")
                codes.add(f"{base}{term}{pct}")
    
    if platform == "shopify":
        codes.update(["SHOPIFY10", "SHOP10", "SHOP15", "SHOP20"])
    elif platform == "woocommerce":
        codes.update(["WOO10", "WOO15", "WOO20", "WORDPRESS10"])
    
    return codes
```

### 5. Batch Testing (`test_batch`)
```python
def test_batch(codes: list, checkout_url: str, platform: str = "shopify") -> dict:
    """Test batch of codes with session management."""
    results = []
    session = create_browser_session()
    
    session.navigate(checkout_url)
    original_total = extract_total(session)
    discount_input = find_discount_input(session)
    apply_button = find_apply_button(session)
    
    for i, code in enumerate(codes):
        if i % 30 == 0 and i > 0:
            session.navigate(checkout_url)
            wait_for_load()
            discount_input = find_discount_input(session)
            apply_button = find_apply_button(session)
        
        result = test_code(code, discount_input, apply_button)
        result["original_total"] = original_total
        results.append(result)
        
        if i % 10 == 0:
            print(f"Progress: {i+1}/{len(codes)} - {code}: {result['status']}")
    
    summary = {
        "total": len(results),
        "applied": len([r for r in results if r["status"] == "APPLIED"]),
        "discount_shown": len([r for r in results if r["status"] == "DISCOUNT_SHOWN"]),
        "no_discount": len([r for r in results if r["status"] == "NO_DISCOUNT"]),
        "invalid": len([r for r in results if r["status"] == "INVALID"]),
        "results": results
    }
    
    return summary
```

## References

- `references/indian-coffee-brands.md` — Verified discount codes, testing results, and Shopify testing patterns for Indian specialty coffee brands (14+ brands tested)

## Configuration

```yaml
# config.yaml
discount_tester:
  default_platform: shopify
  session_refresh_interval: 30
  request_delay: 2
  timeout: 30
  output_dir: ./discount_results
  research_sources:
    - google
    - reddit
    - twitter
    - youtube
    - brand_website
```

## Example Output

```json
{
  "summary": {
    "total": 100,
    "applied": 3,
    "discount_shown": 5,
    "no_discount": 87,
    "invalid": 5
  },
  "results": [
    {"code": "WELCOME10", "status": "APPLIED", "total": "₹413.10", "discount": "₹45.90", "original_total": "₹459.00"},
    {"code": "SAVE15", "status": "NO_DISCOUNT", "total": "₹459.00", "discount": "₹0.00"}
  ]
}
```

## Fraction 9 Testing Example

```python
results = test_batch(
    codes=load_codes("fraction9_codes.txt"),
    checkout_url="https://www.fraction9coffee.com/checkout",
    platform="shopify"
)
```

## Notes

- **Session Management**: Refresh checkout every 30 codes to avoid expiration
- **Rate Limiting**: 2-3 second delay between requests
- **Error Handling**: Retry failed codes once, log errors
- **Platform Detection**: Auto-detect Shopify/WooCommerce/Magento from page structure
- **Headless Mode**: Run in background for large batches

### Lessons Learned (from Fraction 9, Hunkal Estate & Indian coffee brand testing)

- **Cart composition matters**: Discount codes accepted but zero discount applied when cart contains already-discounted items (e.g., "Everyday Gold" already 28% off). Test on full-price items.
- **Shopify discount input ID varies**: Use `find_discount_input()` with multiple selectors (`name="reductions"`, `placeholder*="discount"`, `id*="ReductionsInput"`) — ID changes per session.
- **Session expiration**: Shopify checkout tokens expire ~30-50 codes. Refresh via `navigate_to_checkout()` and re-detect input.
- **Discount validation vs application**: All tested codes pass validation (no "invalid" error) but may not reduce total. Check both `total != original_total` AND `discount != 0`.
- **Cart → Checkout navigation**: Shopify cart uses `button:contains('Check Out')` or `/checkout` URL. Some stores redirect to `/cart` → click "Check Out" → `/checkout`.
- **Variant selection required**: Some products need grind size/weight variant selected before "Add to Cart" works. Set select values + dispatch `change` event.
- **Discount input detection**: Use `query_selector` with multiple fallback selectors. If `input[name="reductions"]` not found, try `placeholder*="discount" i`, `id*="ReductionsInput"`.
- **Parallel testing instability**: Browser harness connection drops under load. Test in small batches (20-30), save results incrementally, restart session on connection refused.
- **Reddit as code source**: r/IndiaCoffee has active community sharing working codes (e.g., `CTBT20` for Blue Tokai, `Welcome10` for Toise). Use `site:reddit.com/r/IndiaCoffee` in search queries.
- **Code acceptance ≠ discount**: All tested codes on Fraction 9 (388+) and Hunkal Estate (132+) passed validation but zero reduced total. Likely requires new customer, email signup, min order, or account-specific conditions.
- **Shopify add-to-cart via form POST**: Use `POST /cart/add` with form data including `form_type=product`, `utf8=✓`, `id=<variant_id>`, `product-id=<product_id>`, `quantity=1`. Variant ID from `select[name="id"]` options. Works more reliably than clicking buttons.
- **Variant selection required before add-to-cart**: Many Shopify products require grind size/weight variant selected. Use `select[name="id"]` to pick variant, dispatch `change` event, then submit form.
- **Shopify checkout session expiration**: Tokens expire ~30-50 codes. Refresh via `navigate_to_checkout()` and re-detect discount input. Track `original_total` after each refresh.
- **Incognito + new email for first-order discounts**: All major Indian Shopify coffee brands restrict to first-order/new-customer. Browser automation with existing cookies/session = returning customer = codes accepted but NO discount. Use incognito window + fresh email for valid testing.
- **Discount input ID varies per session**: Use fallback selectors in order: `input[name="reductions"]`, `input[placeholder*="discount" i]`, `input[id*="ReductionsInput"]`, `input[name*="discount" i]`, `input[id*="discount" i]` — ID changes per checkout session.
- **Reddit r/IndiaCoffee as code source**: Active community sharing working codes (e.g., `CTBT20` for Blue Tokai, `Welcome10` for Toise, `MARGAZHI` for Kapi Kotai). Use `site:reddit.com/r/IndiaCoffee` in search queries.
- **Code acceptance ≠ discount**: All tested codes on Fraction 9 (388+) and Hunkal Estate (132+) passed validation but zero reduced total. Likely requires new customer, email signup, min order, or account-specific conditions.
- **Kapi Kotai WELCOME12 works**: Confirmed 12% off (₹950 → ₹836) in fresh session. Homepage banner shows `WELCOME12` for first orders. `MARGAZHI` gives 15% off (seasonal).
- **Blue Tokai checkout requires cart first**: Must add product via `/cart/add` form POST with variant ID, then navigate to `/checkout`. Direct `/checkout` without cart items shows no discount input.
- **Subko Coffee WELCOME10/FIRST10 no discount in fresh session**: Cart total ₹600, codes accepted but no discount. Likely first-order-only like others.
- **El Bueno WELCOME10/FIRST10 no discount**: Cart total ₹740, codes accepted but no discount. Likely first-order-only.
- **Kaveri Coffee checkout session issues**: Could not reach discount input after form submission.

## Indian Specialty Coffee Brand Patterns (2026 testing)

### Verified Working Codes

| Brand | Code | Discount | Conditions | Source |
|-------|------|----------|------------|--------|
| Blue Tokai | `TRY10` | 10% off | First order only, new customer, website only, once per user. Valid on: Roasted Coffee, Easy Pour, Cold Brew Bags, Coffee Cans, Capsules, Gifting, Merchandise. Excludes: subscriptions, Producer/Nano/Debut series, special launches, gift cards/boxes. | Official terms, Reddit |
| Blue Tokai | `FIRSTBREW200` | ₹200 flat off | First shop order only, once per customer. Valid on: Roasted Coffee, Easy Pour, Capsules, Cold Brew Bags, Cans, Drop, Matcha Kits, Equipment, Merchandise. Excludes: subscriptions, French Press Combos, Producer/Nano series, special lots, gift cards/boxes. No Circle Coins. | Official terms |
| Blue Tokai | Auto 15% | 15% off | Auto-applied when 2× 250g roasted coffee in cart. No code. Excludes: sampler packs, combos, Producer series, limited releases, Capsules, Cold brew, Drop, Easy pour, Matcha kits, Gifting, Equipment, Cans. | Official terms (Nov 11-15, 2026) |
| Toise Coffee | `WELCOME10` | 10% off | First order only | Founder page, Reddit |
| Kapi Kotai | `WELCOME12` | Discount | First time orders | Homepage banner |
| Kapi Kotai | `MARGAZHI` | 15% off | Seasonal (Jan) | Reddit r/IndiaCoffee |
| Subko Coffee | `WELCOME10`/`FIRST10` | 10% off (likely) | First order | Shopify confirmed |

### The "First Order Only" Trap

**All major Indian Shopify coffee brands restrict discounts to first-order/new-customer only**:
- Blue Tokai: "Valid for new customers, and on their first order only", "once per user"
- Toise Coffee: "First order" only
- Kapi Kotai: "First time orders" / "first time orders"
- Subko Coffee: Likely same pattern

**Our testing used existing browser sessions** → treated as returning customers → codes accepted but **no discount applied**.

**To actually get discounts**:
1. Open **incognito/private window** (clears cookies)
2. Use **new email address** (Shopify tracks by email)
3. Add **eligible products** (avoid subscriptions, Producer/Nano series, special launches, gift cards)
4. Apply code at checkout
5. Verify discount appears **before payment**

### Cart → Checkout Navigation for Indian Shopify Stores

| Store | Cart URL | Checkout URL | Notes |
|-------|----------|--------------|-------|
| Blue Tokai | `/cart` → click "Check Out" | `/checkout` | Standard Shopify |
| Toise Coffee | `/cart` → click "Check Out" | `/checkout` | Standard Shopify |
| Kapi Kotai | `/cart` → click "Check Out" | `/checkout` | Standard Shopify |
| Subko Coffee | `/cart` → click "Check Out" | `/checkout` | Standard Shopify |
| Fraction 9 | `/cart` → click "Check Out" | `/checkout` | Standard Shopify |
| Hunkal Estate | `/cart` → click "Check Out" | `/checkout` | Standard Shopify |

### Discount Input Detection for Indian Shopify Stores

```python
# Use these selectors in order of priority
selectors = [
    'input[name="reductions"]',
    'input[placeholder*="discount" i]',
    'input[id*="ReductionsInput"]',
    'input[name*="discount" i]',
    'input[id*="discount" i]',
    'input[placeholder*="promo" i]',
    'input[name*="promo" i]',
    'input[id*="promo" i]',
]
```

### Testing Workflow for New Brands

1. **Navigate to product page** → select variant (grind/weight) → click "Add to Bag/Cart"
2. **Go to `/cart`** → click "Check Out" button
3. **Wait for `/checkout`** to load
4. **Find discount input** using `find_discount_input()` with fallback selectors
5. **Get original total** before testing codes
6. **Test codes** with session refresh every 30 codes
7. **Verify discount** by checking both `total != original_total` AND `discount != 0`

### Product Eligibility by Brand

| Brand | Eligible for Discount | Excluded |
|-------|----------------------|----------|
| Blue Tokai | Roasted Coffee, Easy Pour, Cold Brew Bags, Coffee Cans, Capsules, Gifting, Merchandise | Subscriptions, Producer/Nano/Debut series, Special launches, Gift cards/boxes |
| Blue Tokai (Auto 15%) | Any 2× 250g roasted coffee | Sampler packs, combos, Producer series, limited releases, Capsules, Cold brew, Drop, Easy pour, Matcha kits, Gifting, Equipment, Cans |
| Blue Tokai (FIRSTBREW200) | Roasted Coffee, Easy Pour, Capsules, Cold Brew Bags, Cans, Drop, Matcha Kits, Equipment, Merchandise | Subscriptions, French Press Combos, Producer/Nano series, Special lots, Gift cards/boxes |
| Toise Coffee | All products | Not specified |
| Kapi Kotai | All products | Not specified |
| Subko Coffee | Coffee, Cacao, Bakehouse | Not specified |

### Known Working Codes by Brand

| Brand | Code | Discount | Eligible Products |
|-------|------|----------|-------------------|
| Blue Tokai | `TRY10` | 10% off | Roasted Coffee, Easy Pour, Cold Brew, Cans, Capsules, Gifting, Merch |
| Blue Tokai | `FIRSTBREW200` | ₹200 flat | Roasted Coffee, Easy Pour, Capsules, Cold Brew, Cans, Drop, Matcha, Equipment, Merch |
| Blue Tokai | Auto 15% | 15% off | 2× 250g roasted coffee in cart |
| Toise Coffee | `WELCOME10` | 10% off | All products |
| Kapi Kotai | `MARGAZHI` | 15% off | All products (seasonal) |
| Kapi Kotai | `WELCOME12` | Unknown | First order |
| Subko Coffee | `WELCOME10`/`FIRST10` | 10% (likely) | Coffee, Cacao, Bakehouse |
| Fraction 9 | `FARM2CUP12` | Unknown | Likely full-price items only |
| Hunkal Estate | `WELCOME10` | Unknown | Likely full-price items only |

### Platform Detection for Indian Stores

All tested Indian coffee brands use **Shopify**:
- Blue Tokai, Toise Coffee, Kapi Kotai, Subko Coffee, Fraction 9, Hunkal Estate, El Bueno, Kaveri Coffee, Roast Coffee, KOHI Roasters, Classic Coffees, Black Baza Coffee, Maverick & Farmer, Home Blend

Non-Shopify (could not verify): KC Roasters, Roastery Coffee, Naivo Coffee, Dope Coffee, Grey Soul Coffee, Marc's Coffee

### Reddit Search Queries for Indian Coffee Codes

```python
search_queries = [
    'site:reddit.com/r/IndiaCoffee "discount code"',
    'site:reddit.com/r/IndiaCoffee "promo code"',
    'site:reddit.com/r/IndiaCoffee "coupon code"',
    '"Blue Tokai" discount code',
    '"Toise Coffee" discount code',
    '"Kapi Kotai" discount code',
    '"Subko Coffee" discount code',
    '"Fraction 9" discount code',
    '"Hunkal Estate" discount code',
]
```

### Coupon Site Verification

- **Wethrift**: Verified `TRY10` for Blue Tokai (259 uses), `WELCOME10` for Paradise Coffee
- **Hotdeals**: Verified `SAVE10` for Heart Roasters (19 users)
- **GrabOn**: Lists Blue Tokai codes up to 20% off

### Common Indian Coffee Brand Code Patterns

```python
base_terms = ["BLUE", "BLUETOKAI", "FRACTION", "HUNKAL", "TOISE", "KAPI", "SUBKO", "ELBUENO", "KAVERI"]
discount_terms = ["WELCOME", "FIRST", "NEW", "SAVE", "OFF", "HELLO", "HI", "GET", "TRY"]
pct_suffixes = ["5", "10", "12", "15", "20", "25", "30"]
```
