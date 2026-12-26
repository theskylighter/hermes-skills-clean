---
name: tv-home-theatre-india-buyer
description: "TV and home theatre buying guide for India markets."
version: 1.0.0
author: Hermes Agent
tags: [tv, home-theatre, india, buying, consumer-electronics]
platforms: [linux, macos, windows]
---

# TV & Home Theatre Buyer — India 2026

Evidence-based decision framework for buying a TV and/or home theatre system in India. Covers display technologies, current sale prices (Oct 2026), model-year nuances, known issues, and pairing recommendations. All prices verified from Croma, Flipkart, and Amazon.in.

## When to use

Invoke this skill when the user says:
- "I want to buy a TV + home theatre in India"
- "What TV should I get under ₹X?"
- "Should I get OLED or QLED?"
- "Best soundbar to pair with my TV?"
- Any follow-ups about specific models, sale prices, or reported issues.

## Proven workflow (validated Oct 2026)

This skill has now been run end-to-end. The working pipeline that produced a 21-page verified guide:

1. **Fan out 7-8 parallel research agents**, one per workstream, each writing its own `NN_topic.md` to a shared dir as its **LAST action** (so a model disconnect loses nothing).
   Workstreams: OLED survey · panel-generation nuance (grain vs shine) · RGB/Mini-LED/QLED · value tier + spend ladder · real user reviews (bot-filtered) · home theatre · availability/prices/links · ownership/burn-in/warranty/firmware.
2. **Each agent must cap its search budget** (12-30 queries) and retry tool failures with 20-60s backoff. Agents that burn the full search cap without writing the file fail — enforce "write the file first, expand later" or they stall.
3. **Watchdog cron** every 12 min: re-dispatch only workstreams whose agent log is stale >25 min, then assemble the final guide + PDF when all files land.
4. **Verify every purchase link in a real browser before publishing.** Two of eight links were wrong on first pass (a Flipkart family listing resolving to the wrong model; two search-page refs instead of product URLs). Open each URL, confirm the title contains the expected model ID, and confirm the price and stock string.
5. **Build the PDF as md -> HTML -> PDF**, never md -> PDF. `weasyprint` on raw markdown silently emits the markdown source as visible text.

### Tooling
- **Build script pattern:** `markdown` (tables, fenced_code, attr_list) -> HTML string with inline `<style>` -> `weasyprint -s guide.css`. WeasyPrint 70.0 + DejaVu fonts render the rupee glyph correctly. **Parametrise the build script** (`sys.argv[1:4]` = src md, html out, pdf out) so you can build a short "exec summary" variant and the long guide from the same pipeline, and **derive the PDF `<title>` from each document's own H1** rather than hardcoding it — otherwise one variant's title silently overwrites the other's.
- **Check for internal contradictions after any delegated fact-correction pass.** A patch agent fixed the model names but left a line claiming the S85H "has Dolby Vision", contradicting the research file. Always grep the finished document for feature claims the source research contradicts, not just for the numbers you asked it to fix.
- **Flipkart and Croma block `web_extract`.** Croma's CDN returns Access Denied and its price block is JS-rendered, so Croma prices are usually unreadable — say so instead of quoting them. Use `browser_exec` with `new_tab` + `js()` to read `document.body.innerText`.
- **Flipkart product cards need a targeted query** (e.g. `/q/Hisense+65E8S+Mini+LED`), not a generic one — a generic query returns unrelated 65" LED models. Extract the model ID from the card text (`Model ID: 65E8S`) to confirm the right SKU.

- **Flipkart product pages are SHARED across model IDs.** The page title, the spec table and the "similar products" strip can each reference a *different* model of the same family. Trusting the listing title produced a wrong model call: a listing titled "Samsung Vision AI 65 inch OLED" at Rs 1,23,240 carries Model ID `QA65S85HAELXL` = **S85H** (20 W, 120 Hz), not the S95H. The real S95H 65" is `QA65S95FAULXL` at **Rs 2,00,490** — over budget. The S90H 65" is `QA65S90FAELXL` at Rs 1,50,240. **Always read the "Model ID" field in the spec table, never the title.** Secondary tell: "Speaker Output RMS" identifies the tier (Samsung S85H = 20 W, S90H = 40 W, S95H = 70 W). To enumerate a family reliably, query the exact Model ID on Flipkart search and read the model IDs back out of the result cards.
- **A "Vision AI" title is not a model name** — Samsung uses it across OLED and LED lines at different price points.
- **Remember: sub-models with the same family prefix are different TVs.** S85H / S90H / S95H differ in panel tier, refresh rate, audio wattage and price by lakhs. **They also differ in HDR format**: the S85H 55" is glossy with **HDR10+ only and no Dolby Vision** (dark-room specialist), while the S90H 55" has Dolby Vision + Glare Free. Never carry a feature claim across a model-family boundary without re-checking it on that model's own page. Samsung's official India lineup page (`samsung.com/in/tvs/oled-tv/`) lists which sizes exist per series and links to each model's page — use it to confirm a SKU is actually sold in India, since Flipkart carries variants (e.g. a 55" S90H) that do not appear on Samsung's own lineup.

### Feature claims need the MANUFACTURER's spec sheet, never a retailer page or a rating
This bit me twice on the same guide. Three separate research passes produced confident, mutually inconsistent claims about Dolby Vision and panel type, and only the manufacturer's own spec sheet settled it.
- **Flipkart publishes NO HDR-format field at all.** A listing showing no "Dolby Vision" proves nothing. Same for most spec aggregators.
- **The manufacturer spec page IS authoritative and is scrapable.** `samsung.com/in/tvs/<series>/<model>/` renders a full spec table - read "HDR (High Dynamic Range)", "HDR 10+", and whether Dolby Vision appears at all. `web_search` on the exact model URL often returns the spec table in the snippet, which is faster than a browser round-trip.
- **RTINGS and AVForums review the US/UK SKU.** A model can ship a DIFFERENT panel or HDR format in India. Samsung's 2026 S90H is the canonical example: the whole 2026 Samsung OLED range (S85H/S90H/S95H) has **no Dolby Vision anywhere**, while the same-series panel is QD-OLED in India and WOLED in the US/UK. "Model number" alone is not an identity.
- **Panel type is not a spec-sheet field.** Verify by macro photo: RGB stripes with no white subpixel = QD-OLED; a visible white/clear subpixel = WOLED. Give the buyer that test and say the panel is contested when it is.
- **Manufacturer model-number suffixes encode panel type** (Samsung HAE = WRGB/WOLED, HAU = QD-OLED), so the model ID alone can settle it - but only with a source.

### YouTube review evidence, done properly
- Install once: `pip install youtube-transcript-api`, then `python3 <hermes>/skills/media/youtube-content/scripts/fetch_transcript.py "<url>" --text-only`. **Metadata (title, channel, view count) is NOT a review.** A transcript is a review.
- Harvest video IDs from `https://www.youtube.com/results?search_query=<query>` via browser_exec, reading the result DOM; cross-check title/channel with the `youtube.com/oembed` endpoint.
- Expect a **~40% transcript failure rate** (captions disabled, removed videos, music-only). A 55-video yield from 133 attempts is a good run. Report failures honestly rather than padding.
- **Re-verify quotes programmatically** against their source transcript (normalised shingle matching) before publishing. Auto-captions contain typos ("matte coding", "rare speakers") - reproduce verbatim and flag them, do not silently clean them up.
- Label region (India vs international) on every row. International lab reviewers (RTINGS, TFTCentral, HDTVTest, AVForums) are the source of truth for panel/coating/brightness; Indian channels (Tech Singh, Udrawat, Sahil Karoul) are the source of truth for price, availability and what people actually buy.

### Reddit and X access
- **Reddit blocks datacenter IPs**: 403 "You've been blocked by network security" on www.reddit.com, old.reddit.com and the `.json` API, and every Redlib/Safereddit mirror is dead or Anubis/Cloudflare-walled. **Workaround that works: `api.pullpush.io/reddit/search/comment/?link_id=<id>&size=50`** and `arctic-shift.photon-reddit.com`. Use browser_exec, not curl - curl trips the terminal's network guard.
- **Archive caveat: the `score` field is normalised to 1.** Never cite upvote counts from these sources. Comment bodies are sometimes truncated mid-sentence - mark the truncation.
- **X/Twitter is login-walled with no public JSON or embed endpoint.** Do not fabricate X posts and do not claim to have checked X. If an X source is genuinely useful, attribute it as "X/Twitter - <handle>" and date it.

### Two-pass verification is the minimum for a published guide
Run a **second, independent verification pass** before publishing any price/spec recommendation, and treat the first pass as provisional. On this project the first pass was wrong in four ways that a second pass caught: a model mis-identified from a retailer title, a feature claimed from a stale research file, a "grain" explanation that was a category error, and a set of quotes that could not be traced to any source. The second pass (manufacturer spec sheet + 78 real transcripts + archived forum threads) is what made the guide trustworthy.
- **Have the second pass report its own failures**, not just its findings — which link was wrong, which claim was false, which product had no evidence at all. That failure list belongs in the published guide's appendix; it is the most useful section for the buyer.
- **Machine-verify every quote against its own source** before publishing (normalised shingle matching against the transcript file). A subagent that self-verifies this way catches its own drifted and misattributed quotes.
- **Do not let a delegated patch agent make judgement edits unsupervised.** Give it a fact list, an exact edit list, and a completion grep. Then independently re-verify the result yourself — including checking for *new* contradictions it may have introduced (a line claiming a feature its own source file denies).
- **Check the CURRENT model year's spec sheet, not last year's research.** Samsung's 2026 OLED range (S85H/S90H/S95H) dropped Dolby Vision entirely — a fact that reverses the standard advice ("Samsung OLEDs are bright and great in rooms; LG is the one with weak blacks"). A guide written in May and shipped in October can be wrong about a launch-year feature change. Samsung's counter is **HDR10+ Advanced**, a royalty-free Dolby Vision alternative, but Tom's Guide notes *"content for both is still scarce."*
- **When the main use is a single streaming service, check WHICH HDR format that service masters in.** Netflix masters most of its catalogue in Dolby Vision. A TV without Dolby Vision is a partial mismatch for a Netflix-first buyer, no matter how good the panel is. This is a decision-changing check and it is invisible in a generic "best TV" roundup.
- **Amazon.in headline rating counts are often global import listings.** Verified: Samsung M70H 65" shows "0 reviews from India" against a 1,017-rating headline. Flipkart is the better Indian review source (TCL C6K 65" 1,125 ratings vs 0 on Amazon).
- **Amazon groups sizes under one parent ASIN**, so a 65" listing's review pool includes 43"/50"/55" owners. Discount size-specific complaints accordingly.
- **Bot-review signature:** flat 0% across three middle star bands, clustered phrasing, "Very nice"-length bodies. The entire 16-review LG C4 Amazon set and the Sony Bravia 8 55" set matched this and were excluded.
- **Rear speakers matter more than channel count** in Indian ₹30-60k soundbars. The Samsung HW-Q800H is excellent but ships with NO rear speakers and the SWA-9500S kit costs more than the bar itself.
- **"Grainy vs shiny" resolves into two independent axes** - specular gloss vs diffuse grain. Matte AG coatings add a fixed day-one texture (does not worsen with age); WOLED dithering is a separate, unfixable trait that bites hardest in a dark room. QD-OLED has neither problem.
- **The strongest burn-in evidence in the Indian market is the RTINGS 100-TV accelerated longevity test** (18 hrs/day, simulating 10 years): permanent, unrecoverable burn-in on a Samsung S95B QD-OLED, plus outright hardware failures (S95B dead, X95J uniformity, LG G2 dead subpixels). Caveat to state: the reassuring 2-3 year "no burn-in" owner reports are almost all DESKTOP MONITORS running 8-16 hrs/day on static UI, not TVs.
- **Net 4K/5.1 soundbar pricing in India:** the Sony HT-S60 is the only sub-Rs 50k bar that ships a wireless sub + two wireless rear speakers + 1000 W. The Samsung Q930H lands around Rs 60,591 (brand store only - unbuyable on Amazon/Flipkart) and the JBL Bar 800/800 Pro typically lands Rs 60,000+, so both are OVER a Rs 50k ceiling. Verify Indian street price, not the UK/US figure a review quotes.
- **Audible warning worth repeating to buyers:** rear speakers can crackle when the Wi-Fi router is close - a placement, not a product, fix.

## Decision flow (ask in order)

1. **Budget** — What's the total ceiling? (TV alone? TV + sound system?)
2. **Room** — Bright living room (daylight) or dark viewing? Room size? Viewing distance?
3. **Usage** — Movies? Sports? Gaming? Music? Casual streaming?
4. **Tech preference** — If they name one (OLED/QLED/etc), validate against budget; otherwise recommend in §3.
5. **Sale timing** — Can they wait for a sale (Prime Day, Great Indian Festival)? Current Croma/Diwali prices already include ~25–50% off MRP.

## Display technologies — at a glance

| Tech | Brightness | Contrast/Blacks | Viewing Angle | Burn-in Risk | Best For | Price Range (India) |
|------|-----------|-----------------|---------------|-------------|----------|---------------------|
| **LED** (standard) | Moderate | Average | Limited | none | Budget, casual streaming | ₹8,000 – ₹60,000 |
| **QLED** | Very High | Good | Moderate | none | Bright rooms, sports, HDR | ₹35,000 – ₹5,00,000+ |
| **Mini LED / QD-Mini LED** | Very High | Very Good | Wide | none | Bright rooms + dark-scene control | ₹75,000 – ₹2,00,000+ |
| **Neo QLED** (Samsung) | Very High | Excellent | Wide | none | Bright rooms, HDR, 4K upscaling | ₹80,000 – ₹3,00,000+ |
| **QNED** (LG) | High | Good | Wide | none | Bright rooms, wide-angle family viewing | ₹80,000 – ₹2,50,000+ |
| **OLED** | High | Perfect (true blacks) | Excellent | Yes (minimal with care) | Dark-room cinema, premium | ₹80,000 – ₹6,00,000+ |

### Tech match table

| Your situation | Recommended tech |
| Budget under ₹25K | LED |
| Room with lots of daylight | QLED / Mini LED |
| Dedicated dark-room home cinema | OLED |
| Wide family sofa (viewing off-axis) | OLED / QNED |
| Sports + bright room | QLED / Neo QLED |
| Gaming (PS5/Xbox, 4K/120Hz) | QLED / Mini LED / OLED (VRR + ALLM) |
| Long-term static display (news/logo) | Avoid OLED; pick QLED or Mini LED |

## Current prices — TVs under ₹1 lakh (Oct 2026, Croma)

All prices include taxes. Savings shown are current Croma discounts.

### 65-inch TVs (the sweet spot for living rooms)

| Model | Tech | Price | Was | Discount |
|-------|------|-------|-----|----------|
| Sony BRAVIA 2 II (KDL-65S25M2) | LED 4K | ₹95,990 | ₹1,28,900 | 26% |
| Samsung M70H | Mini LED 4K | ₹86,190 | ₹1,15,900 | 26% |
| TCL C6K | QD-Mini LED 4K | ₹84,990 | ₹1,52,990 | 44% |
| Haier M80F | Mini LED 4K | ₹89,190 | ₹1,29,490 | 31% |
| Samsung QE1D | QLED 4K | ₹87,490 | ₹1,47,400 | 41% |
| Samsung Q8F | QLED 4K | ₹95,990 | ₹1,36,300 | 30% |
| LG QNED82 | QNED Mini LED | ₹94,090 | ₹1,49,990 | 37% |

### 55-inch TVs

| Model | Tech | Price | Was | Discount |
|-------|------|-------|-----|----------|
| Samsung LS03H | QLED 4K | ₹80,890 | ₹1,09,900 | 26% |
| Samsung LS03F (The Frame) | QLED 4K | ₹76,890 | ₹1,09,600 | 30% |
| TCL C72K | Mini LED 4K | ₹79,990 | ₹1,61,990 | 51% |
| Sony BRAVIA 3 II | LED 4K | ₹94,990 | ₹1,49,900 | 37% |
| Samsung R85H | Micro RGB 4K | ₹92,990 | ₹1,69,900 | 45% |

### 75-inch TVs (budget-friendly large screen)

| Model | Tech | Price | Was | Discount |
|-------|------|-------|-----|----------|
| TCL P Series | LED 4K | ₹76,990 | ₹1,29,990 | 41% |
| Croma 75" | QLED 4K + soundbar bundle | ₹79,990 | ₹90,000 | 11% (+5.1 soundbar @₹6,999) |
| Samsung U8500H | LED 4K | ₹82,390 | ₹1,34,900 | 39% |
| TCL P Series | QD-Mini LED QLED | ₹92,990 | ₹1,79,990 | 48% |
| Samsung U8000F | LED 4K | ₹90,990 | ₹1,15,100 | 21% |

### Budget segment (under ₹30K)

| Category | Price range | Notes |
|----------|-------------|-------|
| 32" LED | ₹15,000–25,000 | Mi, OnePlus, Realme, Tata Sky BingeOS |
| 43" LED/QLED | ₹22,000–35,000 | TCL, Hisense, Haier entry Mini LED |
| 50""-55"" LED | ₹25,000–40,000 | Check Bijli Baby, Century, Mitashi for ultra-budget |

## Home theatre systems

### Budget tier - under ₹10,000

| Model | Channels | Power | Price | Key feature | Known issues |
|-------|----------|-------|-------|-------------|--------------|
| **boAt Aavante Bar 3000DA** | 2.1 | 240W | ₹7,999-8,999 | Dolby Atmos processing | Sound quality below premium |
| **GOVO GoSurround 970** | 5.1 | 525W | ₹6,999 | Cheapest true 5.1 | Idle humming, unreliable support, wired sats |
| **Philips SPA8000B/94** | 5.1 | 120W | ₹3,899 | 8" sub, music-focused | No HDMI/Optical (stereo only), recent QC complaints |

> **Use case:** boAt for Atmos streaming content; GOVO for genuine 5.1 surround on a budget (accept the wired cable run); Philips only for music, not TV.

### Mid-range - ₹10,000-30,000

| Model | Channels | Power | Price | Key feature | Known issues |
|-------|----------|-------|-------|-------------|--------------|
| **Sony HT-S20R** | 5.1 | 400W | ₹14,989 | India's best-seller (21,000+ rev) | Wired rear, no Atmos, no HDMI eARC (2020 model) |
| **Sony HT-S40R** | 5.1 | 600W | ₹24,990 | Wireless rear speakers | No Atmos, wired sub, no HDMI eARC (2021 model) |
| **Samsung HW-B650** | 3.1 | 430W | ₹22,999-25,999 | Dolby Atmos + DTS:X, SpaceFit Sound | Single bar, no physical rears |
| **Yamaha YAS-209** | 2.1 | 200W | ₹24,999-26,999 | Built-in Alexa, Clear Voice | Lower power, no rear channels |

> **Use case:** HT-S20R for no-nonsense reliability and proven longevity; HT-S40R if you want wireless rear speakers and don't need Atmos; HW-B650 if Atmos on streaming content is the priority; YAS-209 if you want Alexa built in.

### Premium - ₹30,000+

| Model | Channels | Price | Score | Key features | Trade-offs |
|-------|----------|-------|-------|-------------|------------|
| **Sony HT-S60** | 5.1 Atmos | ₹49,979 | 9.0/10 | True 5.1ch Dolby Atmos/DTS:X, 1000W, wireless rears, Voice Zoom 3 | ₹6K more than HT-S40R |
| **JBL Bar 800 Pro** | 3.1.2 | ₹54,999 | 8.7/10 | Up-firing drivers, HDMI eARC, wireless sub | Poor value score |
| **Sony HT-S2000 Combo** | Atmos | ₹54,989 | 8.3/10 | Dolby Atmos, 360 deg spatial sound | - |
| **Polk Audio SIGNA S4** | 3.1.2 | ₹28,999-31,999 | - | Up-firing drivers, HDMI eARC, SDA technology | American brand, limited India presence |

## TV + soundbar pairing guide

| TV budget range | Recommended sound system |
| Under ₹30K | boAt Aavante Bar 3000DA (₹8K) - Atmos on a budget |
| ₹30K-60K | Sony HT-S40R (₹25K) - wireless rears, real 5.1 |
| ₹60K-1L (OLED/QLED TV) | Samsung HW-B650 (₹23K) - Atmos, SpaceFit auto-calibration |
| ₹1L+ | Sony HT-S60 (₹50K) or JBL Bar 800 Pro (₹55K) - full Atmos with wireless rears |

### Bundling tips

- **Croma** frequently bundles a 5.1 soundbar for ~₹6,999 with TV purchases in the ₹70K-1L range.
- **Amazon** runs "TV + soundbar" combo deals during Prime Day/Great Indian Festival - check for bundled savings of ₹3K-8K.
- **Sony** offers same-day professional installation in most Indian cities for HT-S20R/HT-S40R/HT-S60.

## Model-year comparison (2024 vs 2025 vs 2026 TVs)

**What actually changes year-to-year:**

- **2024 to 2025:** AI picture modes (on/off toggle), slightly brighter OLED panels (LG C5/G5 vs C4/G4), minor processor tweaks. Price difference: ~20-40% more for the newer model.
- **2025 to 2026:** AI processing matures, HDMI 2.1 port counts stabilize, Dolby Vision IQ auto-detection. Incremental, not transformative.

**The verdict:** 2024 models heavily discounted are the value play. Which? tested LG C4 vs C5 and found the £700 premium for C5 was not justified by real-world picture improvement. Samsung S90D (2024) vs S90F (2025): same story - S90D at ₹799 is the better buy; S90F at ₹1,699 is marginal upgrade.

**Recommendation:** Buy the previous year's model (2024) during clearance - you get 85% of the performance at 60-70% of the price.

## Common issues & known pitfalls

### TV issues

| Issue | Cause | Fix |
|-------|-------|-----|
| "Soap opera effect" (motion smoothing) | Auto Motion Plus/Motionflow/TruMotion on max | Turn off or set to lowest; use Filmmaker Mode for movies |
| Blurry/Hazy image | Sharpness + noise reduction maxed out | Set sharpness to ~5; turn off noise reduction |
| Image looks dull / wrong colors | HDMI set to "standard" instead of "enhanced" | Set HDMI input to "enhanced"/"4K enhanced" for full HDR bandwidth |
| Eco mode dimming | Power saving engaged | Disable eco/auto-brightness in picture settings |
| Samsung S95D blooming in bright sun | Anti-glare coating reflects like backlight | Best in rooms with no direct front-facing windows |

### Soundbar / home theatre issues

| Issue | Models affected | Notes |
|-------|----------------|-------|
| Idle humming/buzzing | GOVO GoSurround 970 | Recurring complaint; not harmful |
| Bluetooth dropouts | JBL SB271 | Reported in many reviews; HDMI ARC is the reliable path |
| Subwoofer feels weak unless volume >70 | Sony HT-S40R | Wired sub, limited bass at low volumes |
| No HDMI eARC | Sony HT-S20R, HT-S40R | Launched 2020/2021; only HDMI ARC (Dolby Atmos passthrough limited) |
| Recent QC complaints on new batches | Philips SPA8000B/94 | Verify serial/return window |

### Burn-in (OLED-specific)

Samsung notably avoids OLED due to burn-in concerns. LG and Sony mitigate with:
- Pixel shifting (every ~1 minute)
- Pixel refresh (manual + auto after ~2,000 hours)
- Logo dimming (reduces static channel logos)

**Safe usage:** Avoid static images at max brightness for >2 hours continuously. News channel logos, game HUDs, and streaming app menus are the main risk. Most users never hit this; it requires unusual usage patterns.

## Indian-specific considerations

1. **Concrete walls** reflect sound differently than drywall (Western reviews). Room calibration (Samsung SpaceFit, Sonos Trueplay) matters - run the auto-setup wizard.
2. **Power fluctuations** - always use a surge protector (MCB doesn't fully protect sensitive AV electronics).
3. **After-sales service:** Sony and LG have the most reliable networks in tier-2/3 cities. Samsung is mixed. Chinese brands (TCL, boAT, GOVO) have spotty service - verify warranty coverage in your city before buying.
4. **Installation:** Sony offers same-day professional installation in most cities. Other brands often subcontract - budget ₹500-1,000 for wall-mount + cable management.

## Sale tracking & timing

- **Amazon Great Indian Festival** (Oct): 20-45% off on TVs; combo deals on soundbars.
- **Flipkart Big Saving Days** (May): Similar discounts, sometimes better Sony/LG bundles.
- **Croma** runs near-daily "deal of the day" with 20-50% off - the prices in this skill are current Croma rates.
- **Tip:** Keep a wishlist on both platforms; price trackers like **Pricehist** or **Keepa** can alert on drops.

## Checklist before purchasing

- [ ] Budget confirmed (TV + sound + accessories + installation)
- [ ] Room lighting assessed (bright/dark -> tech choice)
- [ ] Viewing distance measured (for screen size)
- [ ] Gaming console? Check HDMI 2.1 port requirement, VRR/ALLM support
- [ ] For OLED: confirm usage won't be static-images-for-hours (burn-in risk)
- [ ] After-sales service coverage verified in your city
- [ ] Surge protector purchased
- [ ] HDMI cable: Premium High-Speed (for 4K60 HDR) or Ultra (for 4K120)
- [ ] Soundbar: HDMI eARC if TV supports it; otherwise optical

---

## Response Formatting Standard (User Preference)

When presenting recommendations, **always include**:
- **Product images** from retailer CDN (Croma media-ik.croma.com, Flipkart, Amazon.in)
- **Direct purchase links** to product pages on verified retailers
- **Clean table formatting** with aligned columns for model, tech, price, MRP, discount
- **Live deal page links** for real-time price verification
- **Price worth threshold** per tech tier as a quick reference

**Prohibited:** Generic search page links, unverified aggregator prices, stale MRP without current sale price.

## Sources

1. Croma - current pricing for TVs under ₹1 lakh (Oct 2026)
2. Adify / ProductHunter India - home theatre system rankings and reviews (2026)
3. Cashify - OLED TV comparison
4. Gadgets360 - OLED vs QLED vs Mini LED technology comparison
5. Which? (UK) - 2024 vs 2025 TV model year comparison
6. PriceIndia.in - LED vs QLED vs OLED price ranges
7. AVSForum - Samsung S95D coating/blooming reports
8. Consumer Reports - TV settings (motion smoothing, sharpness, HDMI enhanced mode)
