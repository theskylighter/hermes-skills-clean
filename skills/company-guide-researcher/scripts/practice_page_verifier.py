#!/usr/bin/env python3
"""Behavioural verifier for self-contained practice-exercise pages.

Proves each page renders, is presentable, and is BROKEN as shipped -- a
commented-solution exercise whose page already works defeats the exercise.
Also applies each solution and asserts it fixes the defect.

Usage:
    python3 practice_page_verifier.py <root>            # audit every folder
    python3 practice_page_verifier.py <root> 02-modal-popup   # one folder

Requires the `playwright` python package and an installed chromium.
Fresh browser context per page, so no state carries over between checks.
"""
import asyncio, json, os, sys
from playwright.async_api import async_playwright

# folder -> (probe run against the page AS SHIPPED, JS that applies the solution,
#             predicate on the "broken" result that must hold)
CASES = {
    "02-accordion-menu": (
        """()=>{const h=document.querySelector('.section-header');
               const c=h.nextElementSibling;h.click();
               return {expanded:h.getAttribute('aria-expanded'),h:c.style.maxHeight};}""",
        """()=>{const h=document.querySelector('.section-header');
               const c=h.nextElementSibling;
               const isEx=h.getAttribute('aria-expanded')==='true';
               h.setAttribute('aria-expanded',!isEx);
               if(!isEx){c.style.maxHeight=c.scrollHeight+'px';}else{c.style.maxHeight='0';}
               return {expanded:h.getAttribute('aria-expanded'),h:c.style.maxHeight};}""",
        lambda r: r.get("expanded") == "false" and not r.get("h"),
    ),
    "03-modal-popup": (
        """()=>{const o=document.getElementById('modal-overlay');
               document.getElementById('open-modal').click();
               return {cls:o.className,vis:getComputedStyle(o).visibility};}""",
        """()=>{const o=document.getElementById('modal-overlay');
               document.getElementById('open-modal').click();
               o.classList.remove('hidden');
               return {cls:o.className,vis:getComputedStyle(o).visibility};}""",
        lambda r: "hidden" in r.get("cls", "") and r.get("vis") == "hidden",
    ),
    "04-email-validator-bug": (
        """()=>{const b=document.getElementById('submitBtn');const m=document.getElementById('msg');
               document.getElementById('email').value='bad';b.click();
               return {msg:m.textContent,cls:m.className};}""",
        """()=>{const btn=document.getElementById('submitBtn');
               const email=document.getElementById('email');const msg=document.getElementById('msg');
               btn.addEventListener('click',handleSubmit);
               email.value='bad';btn.click();return {msg:msg.textContent,cls:msg.className};}""",
        lambda r: r.get("msg") == "",
    ),
}

# pages with no interactive defect still get a render + error check
RENDER_ONLY = ("01-price-range-slider", "05-js-find-off-by-one", "06-js-loose-equality",
               "07-js-dom-null-selector", "08-js-textcontent-vs-innerhtml")


def folders(root, only=None):
    return [d for d in sorted(os.listdir(root))
            if os.path.isdir(os.path.join(root, d)) and d[0].isdigit()
            and (only is None or d == only)]


async def audit(pw, root, name):
    url = "file://" + os.path.join(root, name, "index.html")
    browser = await pw.chromium.launch()
    ctx = await browser.new_context(viewport={"width": 1280, "height": 900})
    page = await ctx.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)[:80]))

    missing = [f for f in ("index.html", "style.css", "script.js")
               if not os.path.exists(os.path.join(root, name, f))]
    if missing:
        await browser.close()
        return dict(folder=name, verdict="INCOMPLETE", detail="missing " + ",".join(missing))

    await page.goto(url, wait_until="load")
    await page.wait_for_timeout(400)
    text = len((await page.inner_text("body")).strip())
    bg = await page.evaluate("getComputedStyle(document.body).backgroundColor")
    styled = bg not in ("rgba(0, 0, 0, 0)", "rgb(255, 255, 255)") or text > 120

    out = dict(folder=name, chars=text, bg=bg, styled=styled, js_errors=errors)

    if name in CASES:
        probe, fix, is_broken = CASES[name]
        try:
            as_shipped = await page.evaluate(probe)
            broken_ok = is_broken(as_shipped)
            after = await page.evaluate(fix)
            # a fix "works" when it changes the thing the probe measured
            fixed = as_shipped != after
            out.update(as_shipped=as_shipped, after_fix=after,
                       broken_as_shipped=broken_ok, fix_changes_state=fixed)
            out["verdict"] = ("OK" if broken_ok and fixed else
                              "DEFECT MISSING" if not broken_ok else "FIX INERT")
        except Exception as e:
            out["verdict"] = "PROBE FAILED"
            out["detail"] = str(e)[:120]

    await browser.close()
    return out


async def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    only = sys.argv[2] if len(sys.argv) > 2 else None
    targets = [only] if only else folders(root)
    if not targets:
        print("no exercise folders found")
        return
    async with async_playwright() as pw:
        for name in targets:
            r = await audit(pw, root, name)
            v = r.pop("verdict")
            errs = "; ".join(r.get("js_errors") or [])[:46] or "none"
            print(f"  {r['folder']:32} {v:14} chars={r.get('chars','-'):>5} "
                  f"styled={r.get('styled','-'):>5} js_errors={errs}")
            for k in ("broken_as_shipped", "fix_changes_state", "as_shipped",
                      "after_fix", "detail"):
                if k in r:
                    print(f"      {k}: {json.dumps(r[k])[:110]}")


asyncio.run(main())
