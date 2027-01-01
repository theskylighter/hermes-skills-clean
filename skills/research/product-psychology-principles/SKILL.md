---
name: product-psychology-principles
description: Use for app/product UX review. Runs psychology checklist.
version: 1.0.0
author: Hermes Agent
license: MIT
tags: [product, ux, psychology, pricing, retention, onboarding]
related_skills: []
---

## When to Use

- Designing or building a new app, web product, or feature (onboarding, signup, dashboard)
- Designing a pricing or plans page
- Building retention / engagement mechanics (streaks, trials, checklists)
- Reviewing an existing product's UX before launch

Behavior: run the 7-principle checklist below against the product's screens and flag violations with concrete fixes.

# Product Psychology Principles — Build Checklist

Source: Abdrazak's "Psychology of Better Products" series (X, Dec 2026). Full notes: `Obsidian Vault/Hermes/Research/Product-Psychology/Psychology_of_Better_Products.md`. 7 of 20 cards captured.

Run through these in order whenever designing or reviewing a product screen. For each, ask the question and fix violations.

## 1. Hick's Law (screen design)
**Ask:** Does this screen present exactly ONE obvious next step?
- One primary CTA per screen — a screen has one job, not five
- Secondary actions/settings go into menus, not the main view
- Big forms → one question per step (wizard), never 12 fields at once
- NEVER hide essential navigation just to look minimal

## 2. Loss Aversion (retention)
**Ask:** Does the user own something they'd hate to lose?
- Give ownership first: streaks, trials, saved progress
- Warn right before progress/perks expire
- Provide a one-click safety net to keep what they built
- Real effort only — fake urgency or harsh penalties backfire

## 3. Zeigarnik Effect (onboarding)
**Ask:** Is there a visible, almost-finished task pulling the user forward?
- Pre-check step one — start users past zero
- Show exact remaining work: "1 step left" beats "Complete setup"
- Keep the checklist pinned until done
- Don't make checklists endless — if finishing spawns more steps, users quit

## 4. Price Anchoring (pricing page)
**Ask:** What number does the buyer see FIRST?
- Order tiers highest → lowest; premium tier appears first
- Compare to a real alternative (hiring cost, manual effort), not to $0
- Anchor must be credible — no fake strikethroughs or inflated "was" prices

## 5. Decoy Effect (pricing page)
**Ask:** Is there an inferior third option that makes the TARGET plan obvious?
- Pick the one target plan; design the whole page around it
- Price decoy just below target so the target looks like a no-brainer
- Upgrade value must be graspable in 2 seconds — if tiers need a spreadsheet to compare, simplify

## 6. Social Proof (CTA + signup)
**Ask:** Is proof placed exactly where hesitation happens?
- Ratings/counts/quotes sit next to the CTA, not on a separate testimonial page
- Use specific numbers ("418 reviews"), never "hundreds"
- Quotes must match the buyer's exact role/goal
- Fake or generic stock testimonials destroy trust faster than no proof — verify before shipping any social proof

## 7. Endowment Effect (onboarding + paywall)
**Ask:** Has the user PERSONALIZED something before hitting the paywall?
- Possessive copy: "Your workspace", "My library" — not "Dashboard"
- Light input in minute one: name a project, pick a template/icon
- Reverse trials: full Pro upfront so downgrading feels like loss
- NEVER ask for a credit card before the user has created anything

## 8. Audio Feedback — Sound Intensity Matching (actions + onboarding)

**Ask:** Does the sound match how much the action matters?

- **subtle**: Small taps / minor UI actions (toggle, checkbox, minor navigation)
- **normal**: Everyday routine interactions (send message, navigate screens)
- **strong**: Big wins / high-stakes actions (send money, publish, delete account — confirmation needs reassurance)
- NEVER pair subtle sound with a big win — weak feedback undercuts accomplishment
- Confirm the user's action, not the system's

**Product reference:** `ruido` — UI sound library, `$ bun add @anaarsonist/ruido`, docs at `ruido.ana.sh`. Cards show: "Subtle for small taps", "Strong for big wins".

# Deliverable format

When reviewing a product, output a table-by-screen verdict: for each screen, list principles PASSES ✅ / VIOLATES ❌ + one-line fix per violation. When designing from scratch, apply the matrix:
- Onboarding → #3 + #7
- Pricing page → #4 + #5
- Signup/CTA → #1 + #6
- Audio feedback → #8
- Retention mechanics → #2 + #7

# Verbatim AI prompts from the original cards (paste into agents/codegen)

- **Loss Aversion:** "Add a daily usage streak counter to the user dashboard. Send an in-app reminder 4 hours before the streak expires showing what they will lose, plus a one-click way to keep it alive."
- **Social Proof:** "Add a compact social proof strip directly under the main signup CTA showing verified user count, average rating, and one specific customer quote with their name and role."

# Pitfalls

- These are engagement levers, not dark patterns: every principle has a "common mistake" that turns it into user-hostile design. When in doubt, protect real user value.
- Social proof must be REAL. Fabricating numbers/reviews is fraud, not psychology.
- 7 of 20 principles captured; principles 8–20 were not in the source post.
