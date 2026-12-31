---
name: verified-beginner-guide-creation
description: Create verified beginner guides with real links and audits.
version: 1.0.0
category: research
author: hermes-agent
license: MIT
metadata:
  hermes:
    tags: []
    related_skills: []
---

# Verified Beginner Guide Creation

Create beginner-friendly technical guides with real links, community insights, cost audits, and an independent audit/polish cycle.

## When to Use

Use when the user asks to create a crash course, beginner guide, or step-by-step project guide for a technical topic — especially hardware/electronics builds where verified sourcing, cost transparency, and community review matter.

## Always-on rules

- Every factual claim backed by a fetched link.
- Multi-source research: official docs > GitHub > Reddit > vendor comparison pages.
- Page-1 Table of Contents for any guide over 5 sections.
- India-specific pricing checked on live Indian vendor pages.
- Cost audit table itemizing every part + PCB + one-time tools.
- Troubleshooting quick table at the end.
- Verified link appendix mapping every claim to its source URL.
- Independent subagent audit before finalizing.
- Polish pass after audit.
- No sleep/bedtime reminders.
- Include prerequisite crash course videos at the beginning of guides (~3 hours total), verified against exact project hardware.
- Obsidian markdown with $...$ LaTeX for math.

## Procedure

1. Decode the reference.
2. Multi-source research batch.
3. Extract verified spec tables from primary sources.
4. Check India pricing from live vendor pages.
5. Write the guide in order: hook, TOC, roadmap, shopping list, build stages, design rules, Gerber export, soldering, first boot, video plan, cost audit, troubleshooting, verified links.
6. Scrape companion material: find 2-3 comparable beginner guides (official tutorial, vendor walkthrough, Reddit/forum thread). Distill what they add — test-before-flash sanity checks, clone-first reference designs, learning paths — and fold it into a companion-material section with scraped status markers.
7. Deploy independent audit subagent.
8. Polish pass after audit findings.
9. If PDF requested: render with WeasyPrint markdown pipeline — table-based TOC with target-counter page numbers (href on the page-number cell, not an anchor wrapper), page-break-inside avoid on paragraphs, right-align price cells.
10. If Discord delivery requested: upload via discord-api-posting script, then verify with discord fetch_messages that the message's attachments array is non-empty — the script's "SENT" output alone is not delivery proof.
11. Confirm the file landed.

## Pitfalls

- Robu.in product pages via web_extract return only a GTM iframe — use web_search snippets for prices.
- MAX98357A GAIN pin default is unconnected (9 dB), not strapped to GND.
- ESP32-S3 dev board must be N16R8 (16 MB flash + 8 MB PSRAM).
- INMP441 L/R pin must be shorted to GND.
- MAX98357A speaker terminals are bridge-tied — never connect either speaker lead to GND.
- Always check GND↔3V3 short with multimeter before USB power.
- KiCad Gerber export — include drill file, flat zip, no nested folders.
- KiCad version v10 is current.
- WeasyPrint TOC must be table-based, not flexbox — flexbox dotted leaders leak outside the container onto the page body.
- WeasyPrint target-counter(attr(href), page) needs href on the page-number <td>, not on an <a> wrapping the row.
- WeasyPrint paragraphs split mid-sentence at page bottom unless page-break-inside: avoid is set.
- pypdf is not in the default python — use pdftoppm directly for page-image verification.
- Discord upload "SENT" output is not delivery proof — verify the message's attachments array via fetch_messages.
- Wire-and-test before flashing firmware on hardware builds: run a mic/speaker test sketch on the breadboard first — a wiring mistake is an order of magnitude easier to fix before the PCB is ordered and soldered.
- Do not include tutorial videos from generic search without verifying they match exact project hardware/firmware — Tech Talkies Xiaozhi videos verified for ESP32-S3+INMP441+MAX98357A+OLED; unverified grabs may use different boards.
- Wiring SVG diagrams — do not cram pin labels onto tiny pins; they overlap and become unreadable. Use physical layout with colored dots only, and put the GPIO→wire color→module pin→purpose mapping in a separate HTML/pinout table below.

## References

- references/xiaozhi-breadboard-wiring — wiring tables from xiaozhi.dev hardware guide
- references/india-hardware-sourcing — Robu.in part prices, LionCircuits vs JLCPCB decision table