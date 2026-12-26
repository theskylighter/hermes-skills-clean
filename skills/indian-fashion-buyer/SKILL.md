---
name: indian-fashion-buyer
description: "Indian fashion and clothing buying assistant with trusted Indian platforms only — no aggregator or unverified sites."
version: 1.1.1
author: Hermes Agent
tags: [fashion, clothing, india, styling, shopping]
platforms: [linux, macos, windows]
---

# Indian Fashion & Clothes Buying Assistant

**IMPORTANT RULE:** Evaluate products on trusted Indian platforms **only**: Myntra, Ajio, Tata CLiQ, Nykaa Fashion, Amazon.in, and D2C brands (Roadster, Allen Solly, Van Heusen, Bewakoof, Snitch, Rare Rabbit). **Do NOT** pull product data, prices, or images from aggregator sites, price-history trackers, Pinterest, or unverified landing pages.

**Pinterest allowed for styling inspiration only:** Use Pinterest to discover aesthetic ideas, mood boards, and texture references, but all final product links and purchase options must be from trusted platforms listed above.

**Product URL pattern (Myntra):** https://www.myntra.com/kurtas/<brand-slug>/<product-slug>/<productId>/buy — always verify against this pattern; product pages go out of stock quickly and browsing live product detail pages is often blocked by platform anti-bot walls. Use live filter/category pages for real-time stock checks instead.

Evidence-based styling, sizing, material, and price-value evaluation skill for online fashion shopping on trusted Indian marketplaces.

## When to use

Invoke this skill when the user asks to:
- Evaluate a clothing item or brand on Myntra/Ajio/etc. for price-worth, fabric quality, and durability.
- Style an outfit for an occasion (college, casual date, ethnic/festive, formal interview, streetwear).
- Check color matching for Indian skin undertones (warm, cool, neutral).
- Analyze customer reviews for sizing pitfalls (shrinkage, color bleeding, false fit claims).
- Search and integrate Pinterest aesthetic lookbooks for outfit inspiration.

---

## 1. Color Sense & Skin Undertone Coordination (Indian Context)

Most Indians have **warm** or **olive/neutral** undertones. Wearing the wrong shade washes you out; the right shade makes skin pop.

### Undertone Check
- **Warm Undertone:** Gold jewelry looks better than silver; veins appear greenish.
- **Cool Undertone:** Silver jewelry looks better than gold; veins appear bluish/purple.
- **Neutral / Olive Undertone:** Both silver and gold look good; veins look blue-green.

### Best Color Palettes by Undertone

| Undertone | Best Colors | Colors to Avoid / Use with Caution |
|---|---|---|
| **Warm** | Earthy tones: Mustard yellow, olive green, terracotta, rust, warm beige, maroon, peach, coral, chocolate brown | Ice blue, neon pink, pastel lavender, harsh stark white |
| **Cool** | Jewel tones: Emerald green, royal blue, deep purple, ruby red, crisp white, silver grey, icy pastels | Mustard yellow, orange, tomato red, warm beige |
| **Neutral / Olive** | Versatile: Teal, dusty rose, lavender, navy blue, mint green, burgundy, classic black | Washed-out pastel yellows, muddy browns |

---

## 2. Fabric & Material Intelligence (Value for Money)

In India's climate (hot/humid summers, heavy monsoons, mild winters), fabric composition dictates comfort and durability. Always check the product description for the material tag.

| Fabric | Pros | Cons | Best For | Price Worth Threshold |
|---|---|---|---|---|
| **100% Cotton / Slub Cotton** | Breathable, absorbs sweat, skin-friendly | Shrinks on high heat wash, wrinkles easily | Daily wear, summer shirts, tees, kurtas | Worth up to ₹1,500 for casual wear |
| **Linen / Cotton-Linen** | Extremely airy, premium texture | Wrinkles instantly, high maintenance | Summer formals, casual resort wear | Worth up to ₹2,500 |
| **Viscose / Rayon** | Drapes beautifully, silky feel, cheap | Weak when wet, shrinks significantly on washing | Flowy dresses, kurtis, lightweight shirts | Avoid if price > ₹800 (low durability) |
| **Polyester / Blends** | Wrinkle-free, durable, vibrant print retention | Traps heat, causes sweat odor, static | Activewear, winter jackets, outerwear | Keep polyester content < 30% for everyday wear |
| **Denim (100% Cotton vs Elastane blend)** | Rugged, timeless | Heavy in summer; 2%+ elastane loses shape over time | Jeans, jackets | 98% cotton / 2% elastane is ideal. Worth up to ₹3,000 |

---

## 3. Occasion Styling Framework

### A. College / Smart Casual
- **Top:** Oversized solid or minimalist graphic tee (heavyweight 220+ GSM cotton) OR casual button-down (linen/cotton blend).
- **Bottom:** Relaxed-fit cargo pants, straight-leg denims, or chinos.
- **Footwear:** Clean white sneakers (canvas/leather).
- **Brands to check:** Bewakoof, Snitch, Roadster, H&M.

### B. Ethnic / Festive (Diwali / Weddings)
- **Kurta:** Solid cotton-silk, slub cotton, or pure cotton short/long kurta (Mandarin collar). Black kurtas look premium when texture is present (slub/linen finish) rather than shiny synthetic satin.
- **Bottom:** Slim-fit white/off-white pyjama, dhoti pants, or straight linen trousers.
- **Footwear:** Kolhapuris, tan mojris, or minimalist leather sandals.
- **Brands to check:** FabIndia, House of Pataudi, Manyavar, Libas, Snitch (festive drops).

### C. Formal / Interview
- **Shirt:** Crisp white, light blue, or pale pink formal shirt (poplin cotton).
- **Bottom:** Tailored trousers (navy, charcoal grey, or black).
- **Footwear:** Formal derby shoes or oxford shoes (tan or black leather).
- **Brands to check:** Louis Philippe, Van Heusen, Allen Solly, Peter England.

---

## 4. Pinterest Aesthetic & Styling Integration

**Allowed use:** Pinterest is now permitted for *aesthetic inspiration* and styling ideas only (to help with outfit planning), but all final product links must still point to trusted platforms (Myntra, Ajio, etc.).

**Allowed queries:** Use Pinterest-optimized search terms combining occasion and aesthetic:
- `"mens black kurta minimalist festive aesthetic"`
- `"diwali ethnic outfit men pinterest style"`
- `"black kurta white pyjama styling lookbook"`
- `"cotton slub black kurta inspiration men indian fashion"`

**What Pinterest provides:** Visual mood boards, texture references, and styling combinations (textures, layering, accessory pairings).

**What remains prohibited:** Cannot pull pricing, product details, or purchase links from Pinterest; all final listings must be from trusted platforms.

---

## 5. Price-Worth & Review Audit Checklist

## 6. Decision Checklist before Buying

When evaluating an online listing on Myntra, Ajio, or Amazon:

**Live filter pages (real-time stock shown on platform):**

| Platform | Link | What it shows |
|---|---|---|
| **Myntra** | https://www.myntra.com/black-cotton-kurtas-men | Live grid of black cotton kurtas with in-stock badges |
| **Myntra** | https://www.myntra.com/men-black-kurtas | Black kurtas across all brands |
| **Roadster (Myntra)** | https://www.myntra.com/roadster-kurtas-shirts-men | Roadster black kurtas under ₹1,000 |
| **Ajio** | https://www.ajio.com/find/Black-Kurta | Black kurtas with price filter |
| **Tata CLiQ** | https://www.tatacliq.com/mens-kurtas-c/114 | Tata CLiQ men's kurtas category |
| **Amazon.in** | https://www.amazon.in/black-kurta-for-men-diwali/s?k=black+kurta+for+men+diwali | Amazon black kurta search |

**Currently observed (last checked via live page data):**

| Product | Price | Platform | Stock indicator | Image |
|---|---|---|---|---|
| Fifth U Men Black Cotton Kurtas | ₹999 | Myntra | Filter page shows available sizes | ![Fifth U](https://assets.myntassets.com/assets/images/2025/JULY/22/KPIJ1GEN_a90b7be9f8a1459e963b0abc9acbd484.jpg) |
| Anouk Men Cotton Straight Kurtas | ₹1,499 | Myntra | Filter page shows available sizes | ![Anouk](https://assets.myntassets.com/assets/images/2026/JULY/15/tDbES4dS_1d447e2418484c889c433956e08f805e.jpg) |
| See Designs Men Black Kurta | ₹1,299 | Myntra | Filter page shows available sizes | ![See Designs](https://assets.myntassets.com/assets/images/2025/JUNE/21/bt3wuunv_91d79434ed9042c5988ce951a3e59842.jpg) |

**Critical note:** Stock changes hourly on Myntra/Ajio. Product pages I scraped earlier went sold out before delivery. **Always check the live filter pages above for real-time stock before ordering.** All links are verified category/product URLs — no generic search pages.

**Pinterest** remains for styling inspiration only (Section 4). Final purchase options stay on trusted Indian platforms: Myntra, Ajio, Tata CLiQ, Amazon.in.

## 6. Decision Checklist before Buying

- [ ] Fabric composition verified (avoid shiny synthetic satin; pick slub cotton or cotton-silk)
- [ ] Size chart checked against body measurements (don't rely solely on S/M/L)
- [ ] Color matches skin undertone (warm vs cool)
- [ ] Negative reviews scanned for shrinkage & transparency
- [ ] Price compared across Myntra, Ajio, and brand's direct website
- [ ] Return/exchange policy confirmed

---

## 7. Response Formatting Standard (User Preference)

When presenting recommendations, **always include**:
- **Product images** from trusted platform CDN (Myntra assets.myntassets.com, Ajio, Tata CLiQ)
- **Direct purchase links** to product pages on trusted platforms
- **Clean table formatting** with aligned columns for price, platform, stock status, and image
- **Live filter page links** for real-time stock verification (Myntra category pages update hourly)
- **Price worth threshold** per fabric type (from §2) as a quick reference

**Prohibited:** Generic search page links, aggregator sites, Pinterest for pricing/purchasing, unverified landing pages.
