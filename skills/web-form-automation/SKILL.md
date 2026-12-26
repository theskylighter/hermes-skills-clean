---
name: web-form-automation
description: Web form automation pitfalls and best practices.
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [web-automation, playwright, form-filling, tally, react-forms, troubleshooting]
    related_skills: [google-workspace, productivity]
---

# Web Form Automation — Lessons from Production

## When to Use

- Automating submission of web forms (Tally, Typeform, custom React forms)
- Filling forms via Playwright when vision models are unavailable or unreliable
- Debugging form fields that don't respond to standard fill methods
- Handling conditional/hidden fields that depend on other field values

## Common Errors and How to Avoid Them

### Error 1: Filling before inspecting
**Symptom:** Fields don't exist, wrong values, form rejects submission.
**Fix:** Always dump the form configuration first (see below).

### Error 2: Phone/masked inputs
**Symptom:** `.fill()` silently fails on `role=combobox` inputs; values don't appear.
**Fix:** Use `.type(digits, delay=30)` instead of `.fill()`. Check `role` and `type` attributes first.

### Error 3: Conditional fields not appearing
**Symptom:** Expected fields (College Name, etc.) are missing from DOM after selecting a trigger value.
**Fix:** Fill the trigger field, wait 2-3s, re-inspect. If still missing, dispatch `change`/`blur` events to force React state update. Many conditional fields aren't server-side required.

### Error 4: Misleading UI labels
**Symptom:** "Page 1 of 2" text but no Next button exists; form submitted despite missing fields.
**Fix:** Verify actual DOM structure, not body text. Click submit with partial data to see real validation errors.

### Error 5: Vision model unavailable
**Symptom:** Gemini returns 503; can't see screenshots to debug.
**Fix:** Use text-based fallbacks: `page.content()`, `page.evaluate()` to dump all elements, `page.locator("text=...")` for finding elements.

## Form Inspection Pattern

```python
import re, json
content = page.content()
# Extract __NEXT_DATA__ for Tally/Next.js forms
match = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', content, re.DOTALL)
if match:
    data = json.loads(match.group(1))
    blocks = data['props']['pageProps']['formProps']['blocks']
    for b in blocks:
        p = b.get('payload', {})
        print(f"{b['uuid']} | {b['type']} | hidden={p.get('isHidden', False)} | required={p.get('isRequired', False)}")
```

## Input Handling Quick Reference

| Field | Detect | Fill |
|---|---|---|
| Plain text | `type=text`, no role | `.fill(val)` |
| Phone (masked) | `type=tel`, `role=combobox` | `.type(digits, delay=30)` |
| Email | `type=email` | `.fill(val)` |
| Dropdown-as-input | `role=combobox` | Click → wait → click option → Escape |
| Real select | `tagName=SELECT` | `.select_option(label)` |

## Pitfall: Positional field indexing is brittle

`page.locator("input").nth(0)`, `.nth(1)`, etc. break the moment the page adds or reorders inputs (e.g. a new ad widget, a re-rendered section). Field order is not a stable API.

**Fix:** Target fields by their stable attributes — `id`, `name`, `aria-labelledby`, `placeholder`, or surrounding label text. Only fall back to positional indexing when no stable attribute exists, and verify the count and order before assuming positions.

```python
# BAD: breaks if a new input appears before First Name
page.locator("input").nth(0).fill("USER_NAME")

# GOOD: target by stable attribute or label
page.locator("input[placeholder*='first name' i]").fill("USER_NAME")
# or
page.locator("label:has-text('First Name')").locator("xpath=../input").fill("USER_NAME")
```

After filling a field that should trigger conditional logic:

```python
page.evaluate("""() => {
    const el = document.querySelector('input#target-id');
    el?.dispatchEvent(new Event('change', { bubbles: true }));
    el?.dispatchEvent(new Event('blur', { bubbles: true }));
}")
```

## Submit Verification

- Don't assume URL changes after submit (SPA forms)
- Wait 5+ seconds, then check `document.body.textContent` for thank-you text
- Thank-you markers: "You're in!", "Form submitted", "Thank you", "Confirmed"

## Full Checklist

1. [ ] Dump page HTML / `__NEXT_DATA__` / form config
2. [ ] List all fields: type, role, required, hidden status
3. [ ] Identify conditional fields and their triggers
4. [ ] Fill trigger fields first → wait → check for new fields
5. [ ] For each field: check role/type → pick correct fill method
6. [ ] Masked inputs: `.type()` with delays, never `.fill()`
7. [ ] Dispatch change/blur events after filling trigger fields
8. [ ] Submit → wait 5s → verify thank-you text in body
9. [ ] Screenshot at each major step for debugging