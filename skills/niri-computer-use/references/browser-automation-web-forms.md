# Browser Automation for Web Forms (Playwright via browser_exec)

When AT-SPI synthetic keystrokes fail on React/web input fields, use `browser_exec` (Playwright) to directly manipulate the DOM via JavaScript.

## Why This Works Better

- **Direct DOM manipulation** — `element.fill()`, `element.click()`, `dispatchEvent` bypass synthetic input entirely
- **Session handling** — Fresh navigation via `page.goto()` handles expired checkout tokens
- **Verification** — Can read actual page text, prices, error messages after each attempt
- **No coordinate math** — Selectors target elements by ID/name/placeholder

## Working Pattern (Fraction 9 Coffee Checkout)

```python
# 1. Navigate to checkout URL (fresh session)
await page.goto("https://www.fraction9coffee.com/checkouts/...", wait_until="networkidle")

# 2. Find discount input by accessible attributes
input = await page.query_selector('input[placeholder*="discount" i], input[name*="discount" i], input[id*="discount" i]')

# 3. Fill and trigger events
await input.fill("CODE")
await input.dispatch_event('input', {bubbles: True})
await input.dispatch_event('change', {bubbles: True})

# 4. Click apply button
await page.click('button:has-text("Apply")')

# 5. Wait and verify
await page.wait_for_load_state()
page_text = await page.text_content('body')
if 'invalid' in page_text.lower():
    print("FAILED")
else:
    # Extract prices, check for discount
    prices = re.findall(r'₹[\d,]+\.?\d*', page_text)
```

## Key Selectors Used in This Session

- Discount input: `id="ReductionsInputP0-65"`, `name="reductions"`, `placeholder="Discount code"`
- Apply button: `button:has-text("Apply")`

## When to Use

| Use AT-SPI (computer_use / MCP) | Use browser_exec (Playwright) |
|--------------------------------|--------------------------------|
| Clicking known coordinates | Form input fields | 
| Native desktop apps | React/Vue/Angular web apps |
| No DOM access needed | Session-based pages |
| Quick one-off clicks | Batch testing multiple values |
| When browser not available | Need verification of result |

## Common Pitfall: Stale Session

Checkout pages (Shopify, etc.) use short-lived tokens. If `page.goto()` redirects to homepage, the session expired. **Always navigate fresh before each test batch**.
