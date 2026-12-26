---
name: career-pivot-roadmap
description: Build click-and-do career pivot roadmap for India.
compatibility: "Requires web_search, web_extract. Delivers to Obsidian vault at ~/Documents/Obsidian Vault/CAREER/Interview-Prep/Career-Pivots/"
metadata:
  tags: [career-guidance, document-generation, indian-job-market, mobile-first]
---

> **Use when:** User needs a career pivot roadmap (e.g., HR Ops → Marketing, Engineering → PM, Teaching → EdTech) for Indian startups/agencies with immediate execution focus.
>
> **Behavior:** Researches Indian market context, creates document with 9-section architecture, all external resources as direct working hyperlinks, copy-paste text blocks for resume/LinkedIn/DMs, smartphone-executable tasks.

## Document Architecture (9 Sections + Page 1 Index)

```
+-----------------------------------------------------------------+
|  PAGE 1 INDEX — Quick Navigation Table (section, purpose, time) |
+-----------------------------------------------------------------+
|  0. Market Research: Conventional vs Radical vs Our Path        |
+-----------------------------------------------------------------+
|  1. Tool Stack (8 mobile apps, direct install links)            |
+-----------------------------------------------------------------+
|  2. Resume Transformation (LinkedIn About + Real Resume Links)  |
+-----------------------------------------------------------------+
|  3. Learning List (Watch 15min + Read Commute + Cert Weekend)   |
+-----------------------------------------------------------------+
|  4. Degree/Diploma Paths + Reddit Signal + NIFT (India 2026)    |
+-----------------------------------------------------------------+
|  4.5. Indian Video Library (Curated YouTube links per track)    |
+-----------------------------------------------------------------+
|  5. Cold Outreach (DM ≤300 chars + Cover Letter ≤100 words)     |
+-----------------------------------------------------------------+
|  6. Execution Note (Make your own plan with pen & notebook)     |
+-----------------------------------------------------------------+
|  7. Target List (15 Indian startups/agencies hiring now)        |
+-----------------------------------------------------------------+
|  8. Stuck Protocol (4 blocks → 5-min fixes)                     |
+-----------------------------------------------------------------+
```

### Mandatory Rules

1. **Page 1 Index always first** — tappable in Obsidian Mobile, shows section #, title, purpose, est. time.
2. **Market Research section (Section 0) always included** — three-column comparison: Conventional (bootcamps, 6-12 mo, ₹50K-2L), Radical (X.com/YouTube strategies with named creators), Our Roadmap (2-week synthesis with 3-phase execution model).
3. **Direct links only** — every external resource must be a working hyperlink. No "search for X" instructions.
4. **Copy-paste assets** — resume bullets, LinkedIn About, DM scripts, cover letter, portfolio templates must be exact text blocks ready to copy-paste-save.
5. **Mobile-first execution** — all todo items executable on smartphone during 45-min commute. Tools must have iOS/Android direct install links.
6. **Indian context** — target companies, salary ranges, YouTube creators, LinkedIn voices, certification platforms must be India-relevant. No Western-only resources.
7. **Obsidian vault delivery** — save to `~/Documents/Obsidian Vault/CAREER/Interview-Prep/Career-Pivots/<slug>.md`
8. **LaTeX delimiters for math** — use `$...$` inline, `$$...$$` display. Never backticks for math symbols.
9. **Analogies + 2-3 concrete examples** — when explaining complex concepts (funnels, EB, content strategy), use analogies with specific products + impact numbers.
10. **Zero Portfolio notice** — User removed in v9.0. Do not include a "START HERE: ZERO PORTFOLIO? NO PROBLEM." section. Portfolio guidance lives implicitly in Learning List (cert projects) and Video Library (portfolio-building videos).
11. **Separate docs per track** — when user specifies multiple tracks (e.g., Candidate A + Candidate B), produce one document per track with track-specific: resume bullets, portfolio template, learning list, video library, outreach scripts, target list. Shared sections: tool stack, market research, execution note, stuck protocol.
12. **Verified resume resource links only** — no fabricated Fueler/Naukri/PrepInsta URLs. Use only verified working links:
    - Fueler: `fueler.io/blog/marketing-portfolios-that-actually-get-interviews`, `fueler.io/blog/best-resume-portfolio-examples-for-marketing-professionals`, `fueler.io/blog/resume-portfolio-examples-marketing-professionals-can-learn-from`, `fueler.io/blog/content-writer-portfolio-examples-for-beginners`, `fueler.io/blog/how-to-create-a-copywriter-portfolio-for-freshers-with-no-client-work`
    - Naukri: `resume.naukri.com/resume-samples`, `naukri.com/campus/career-guidance/resume-format-for-freshers`, `naukri.com/campus/career-guidance/digital-marketing-resume-for-freshers`
    - Career transition: `resumepro.win/guides/career-change-resume-india.html`, `stylingcv.com/blog/marketing-resume-india-2026-marketing-jobs-resume-kaise-banayein/`
Version increment on structural changes — v1.0 initial, v2.0 adds Index/Market Research, v3.0 adds Indian Video Library, v4.0 adds Zero Portfolio/Track Separation, v5.0 adds Degree/Diploma Paths (4.2) + Reddit Alumni Reviews (4.3), v6.0 removes Lazy Portfolio, merges NIFT+Reddit into Degree/Diploma table, replaces Checklist with Execution Note, v7.0 generalizes starting background (HR Ops / Corp Comm / Internal Comms / Teaching / Sales) with track-specific templates, v8.0 adds Travel Operations / B2B Client Servicing bridge skills template with EaseMyTrip example, **v9.0 removes Zero Portfolio section, adds background correction propagation rule, video library count validation, Page 1 Index heading-match rule**.
13. **No Undergraduate / Early-Career table** — User removed. Degree/Diploma Paths section includes only three tiers: Full-Time MBA/PGDM (Elite → Value ROI → Flexible), PG Diploma/Certificate (track-specific), NIFT (MFM/MFC). Do not include BBA/BMS/BA diploma rows.
14. **Degree/Diploma Paths section (Section 4) always included** — unified table with Reddit Consensus column + NIFT subsection. Three tiers: Full-Time MBA/PGDM (Elite → Value ROI → Flexible), PG Diploma/Certificate (track-specific), NIFT (MFM/MFC). Include admission cycles, fees, avg CTC, best-for. Label "Not required for 2-week sprint — Year 2+ planning."
15. **No separate Reddit Alumni Reviews section** — Reddit consensus is a column in the Degree/Diploma Paths table. Filter out general college frustration; keep only signal (batch size bias, ROI reality, location polarisation, top-quartile placement skew).
16. **No Lazy Portfolio section** — User removed. Portfolio guidance is implicit in Learning List (cert projects) and Video Library (portfolio-building videos). Do not include a separate Lazy Portfolio section.
17. **Execution Note replaces Execution Checklist** — Section 6 is a single note: "No rigid checklist. Read/watch everything in this doc, then sit with a pen & notebook and make your own 2-week plan. You know your commute, energy, and gaps better than any template."
18. **File naming convention** — When starting background is Travel Operations / B2B Client Servicing, use `Travel_Ops_to_<Track>.md` and `Travel_Ops_to_<Track>.pdf`. For other backgrounds: `<Background>_to_<Track>.md` (e.g., `HR_Ops_to_Brand_Marketing_EB_Pivot.md`, `Corp_Comm_to_Content_Marketing_Pivot.md`).

19. **User corrects background multiple times** — Apply the LATEST background correction to ALL sections immediately: Before baseline (Section 2), LinkedIn About (Section 2), DM scripts (Section 5), Cover letters (Section 5), Video library headers (Section 4.5), Resume links guidance (Section 2), Market Research \"Why it fails\" tables, Radical Path \"Client ops as asset\" rows. Grep for old role keywords (\"HR Ops\", \"Corp Comm\", \"Internal Comms\") and replace globally before regenerating PDFs.

20. **Video library prioritization numbers must match actual video count** — Before writing \"Prioritize #1, #5, #6, #X\", count the actual videos in Section 4.5. A reference to #13 when only 7-8 videos exist is a defect. Update the prioritization line after finalizing the video list.

21. **Page 1 Index must match actual section headings exactly** — Section names in the Index table (Section column) must match the H2/H3 headings in the document 1:1. If a section is renamed (e.g., \"Learning List\" → \"Immediate Learning List\"), update the Index in the same turn. Do not ship with mismatched names.
22. **PDF generation with WeasyPrint** — After writing markdown, regenerate PDFs using `~/convert_md_to_pdf.py` with mobile-friendly CSS: `table-layout: fixed`, `font-size: 8pt`, `word-wrap: break-word; overflow-wrap: break-word; word-break: break-word; hyphens: auto`, column width hints for last 3 columns (35%/15%/10%). Verify with `pdfinfo` — pages should fit A4 without horizontal overflow.

## Workflow

### Phase 1: Clarify Tracks (1 turn)
- Identify Candidate A track (e.g., Brand Marketing / Employer Branding) and Candidate B track (e.g., Content Marketing / Social Media)
- Confirm target audience: Indian startups/agencies, 0-2 years exp, smartphone-first

### Phase 2: Research Indian Market Context (parallel web_search)
- Search for: Indian YouTube creators for career pivot, Indian startup EB/content marketing hiring, Indian salary data, Internshala/LinkedIn job patterns, Indian certification platforms
- Search for: "HR to marketing" India transition stories, "Corp Comm to marketing" India, "Internal Comms to marketing" India, Indian employer branding case studies, Indian content marketing roadmaps
- Search for: MBA/PGDM marketing colleges India 2026 (IIM, XLRI, FMS, SPJIMR, MICA, IMT, SIBM, NMIMS, JBIMS) — fees, cutoffs, avg CTC, ROI
- Search for: PG Diploma digital marketing / employer branding India (IIDE, NMIMS, MITSDE, SCDL, Great Lakes, IIM Exec Ed, ETHRWorld)
- Search for: Reddit alumni reviews per program (r/MBAIndia, r/CATpreparation, r/DigitalMarketing) — batch size bias, ROI reality, location polarisation, top-quartile skew
- Verify all links work before including

### Phase 3: Build Documents
- **If single track**: Construct 10 sections with direct links, copy-paste blocks, mobile-friendly tables in one file
- **If multiple tracks**: Produce ONE document per track with track-specific sections (2, 3, 4, 4.2, 4.5, 5, 7) + shared sections (0, 1, 6, 8)
- Include Page 1 Index as first section in each doc
- Include Market Research as Section 0 in each doc
- Include Zero Portfolio notice at top of each doc
- Use ASCII-only tables (no Unicode box-drawing)
- Version the file (v1.0, v2.0...)
- **Generate PDF** via `convert_md_to_pdf.py` → verify with `pdfinfo`

### Phase 4: Deliver & Confirm
- Confirm file(s) saved to vault path
- Provide one-line summary of what changed

## Section Templates

### Section 1: Tool Stack (8 tools)
| Tool Name | Why It's Critical | Direct Download/Access Link |
|---|---|---|
| ChatGPT | AI writing partner | https://chat.openai.com/ |
| Claude | Long-form writing, strategy | https://claude.ai/ |
| Canva Mobile | Design decks, posts, carousels | iOS: https://apps.apple.com/app/id897446215 | Android: https://play.google.com/store/apps/details?id=com.canva.editor |
| Feedly | Listening tool: newsletters, competitor blogs | https://feedly.com/ |
| LinkedIn Mobile | Job board, networking, portfolio | iOS: https://apps.apple.com/app/id288429040 | Android: https://play.google.com/store/apps/details?id=com.linkedin.android |
| Notion Mobile | Build & host portfolio, public link | iOS: https://apps.apple.com/app/id1279192992 | Android: https://play.google.com/store/apps/details?id=notion.id |
| Grammarly Keyboard | Real-time grammar/tone check | iOS: https://apps.apple.com/app/id1107233290 | Android: https://play.google.com/store/apps/details?id=com.grammarly.android.keyboard |
| Google Sheets Mobile | Track applications, outreach | iOS: https://apps.apple.com/app/id842842640 | Android: https://play.google.com/store/apps/details?id=com.google.android.apps.docs.editors.sheets |

### Section 2: Resume Transformation
- **Before**: Generic baseline bullet matching user's actual background (e.g., HR Ops, Corp Comm, Internal Comms, Teaching, Sales, **Travel Operations / B2B Client Servicing**, Engineering). Must be provided or elicited.
- **LinkedIn About**: ~100 words positioning user's actual background as "Audience Intelligence Advantage" (track-specific). Bridge skills map from actual experience to target marketing role.
- **Real Resume Links Table**: 8-9 verified working links to Fueler marketing portfolios, Naukri searchable samples, career transition guides — NO embedded sample resumes (user preference: links only)
  - **EB Track additions**: Zestume Recruiter Fresher, Jobsprout EB Manager Template
  - **Content Track additions**: HelloIntern Content Writer, Quibus DM Fresher Samples, TealHQ DM Fresher Templates, Indeed DM Fresher Guide
- **Usage instruction**: "Open 5–10 profiles on Fueler.io → Note structure, metrics, project format → Search Naukri samples for target role → Replicate in your resume using your actual background numbers (Part 2 Before baseline)"

### Track-Specific Bridge Skills Templates (Add to Section 2)

#### Travel Operations / B2B Client Servicing → Marketing
- **Before Baseline** (EaseMyTrip example):
  - Corporate Operations Executive (Travel Ops): 500+ bookings/mo, 98% SLA compliance
  - Client Servicing Executive (B2B): 25 key accounts, ₹50L+ revenue, 92% retention, ₹15L/quarter upsell
  - Key Account Coordinator: 15 enterprise clients, 12% vendor savings, 200 travellers/mo
  - Operations & Billing Coordinator: billing 14→7 days, 1000 invoices/mo, 40% dispute reduction
- **Bridge Skills → EB**: Key account mgmt → Candidate nurture funnel | QBRs → EVP messaging | Custom package design → Careers site content | Client retention programs → Referral/ambassador programs | Billing/ops streamlining → Crisis/reputation mgmt
- **Bridge Skills → Content**: Key account mgmt → Candidate nurture funnel | QBRs → EVP messaging | Custom package design → Careers site content | Client retention programs → Referral/ambassador programs | Billing/ops streamlining → Crisis/reputation mgmt
- **LinkedIn About Hook**: "I translate B2B client lifecycle intelligence into employer brand/content stories..."
- **DM Script Hook**: "Pivoting from Travel Operations (18mo, EaseMyTrip — 25 key accounts, 92% retention, ₹50L+ revenue)"
- **Cover Letter Hook**: "Travel Operations & B2B Client Servicing at EaseMyTrip — managing 25+ key corporate accounts (₹50L+ revenue), 92% retention, custom travel packages driving renewals"

### Section 3: Lazy Portfolio (REMOVED — v9.0)
- User explicitly removed this section. Portfolio guidance is implicit in Learning List (cert projects) and Video Library (portfolio-building videos). Do not include a separate Lazy Portfolio section.

### Section 4: Learning List
| Format | Time | Resource | Direct URL |
|---|---|---|---|
| Watch (15 min) | Specific YouTube video | https://... |
| Read (Commute) | Specific blog/newsletter | https://... |
| Certify (Weekend) | Direct certification URL (free/trial) | https://... |

### Section 4.2: Degree/Diploma Paths (India 2026)
| Tier | Institute | Program | Duration | Entrance | Fees | Avg CTC | Best For | **Reddit Consensus (Signal Only)** |
|---|---|---|---|---|---|---|---|---|
| Elite | IIM A/B/C | PGP | 2 yr | CAT 99%+ | ₹23–30L | ₹30–35 LPA | Top-tier brand, consulting | Academic rigor real, peer elite, alumni run half corporate India. IIM tag ≠ magic. |
| Elite | XLRI Jamshedpur | PGDM BM/HRM | 2 yr | XAT 96%+ | ₹23L | ₹30 LPA | HR + Marketing dual strength | HR flagship unmatched. BM strong for marketing. Jamshedpur location polarising. |
| Elite | FMS Delhi | MBA | 2 yr | CAT 98%+ | ₹2L | ₹34 LPA | Best ROI, low fees | Best ROI (₹2L→₹25-34L). DU bureaucracy real. Avg profile + workex: FMS > newer IIMs. |
| Top Private | SPJIMR Mumbai | PGDM | 2 yr | CAT/XAT/GMAT | ₹22L | ₹33 LPA | Marketing ROI, experiential | Marketing flagship = top-tier. Profile-based admission. 100% placement 20+ yrs. Median ₹32.85L. |
| Top Private | MDI Gurgaon | PGDM | 2 yr | CAT 95%+ | ₹22L | ₹26 LPA | NCR corporate access | — |
| Marketing Specialist | MICA Ahmedabad | PGDM-C | 2 yr | CAT/XAT/MICAT | ₹24–26L | ₹19 LPA | Brand, Media, Communications | Marketing mecca for brand/comms. PGDM-C > PGDM. Recent grad claims avg ₹13L vs reported ₹19L. |
| Strong Private | IMT Ghaziabad | PGDM | 2 yr | CAT/XAT 90%+ | ₹19L | ₹17 LPA | Sales & Marketing, MarTech | Marketing strong IF top 25%. Batch 700-900 = bottom half struggles. ROI decent. |
| Strong Private | SIBM Pune | MBA | 2 yr | SNAP 97%+ | ₹18L | ₹25 LPA | Symbiosis brand, diverse roles | Symbiosis brand safe. Large batch 400+. Not "Tier 1 equivalent" per r/MBAIndia. |
| Strong Private | NMIMS Mumbai | MBA/PGDM | 2 yr | NMAT 230+ | ₹19–24L | ₹26 LPA | Mumbai ecosystem | Mumbai ecosystem access. Batch bloated 600+. Fees high vs avg ₹26L — ROI questioned. |
| Value ROI | JBIMS Mumbai | MMS | 2 yr | MAH-CET 99.9% | ₹6L | ₹26 LPA | Unbeatable ROI | CEO Factory. MMS ₹6L→avg ₹26L = unbeatable ROI. MAH-CET 99.9%ile. |
| Flexible | MITSDE (MIT Pune) | PGDM Distance | 1–2 yr | Direct | ₹1.5–2L | ₹6–12 LPA | Working professionals | Distance = flexibility for working pros, not freshers. Low fees, recognised degree. Placement support minimal. |

> **Admission Cycle:** CAT (Nov), XAT (Jan), NMAT (Oct–Dec), SNAP (Dec), MAH-CET (Mar). Prep 6–12 months. Not for 2-week sprint — Year 2+ planning.

### NIFT — Design-Infused Brand / Communication Credentials (EB/Content Focus)
| Program | Campus | Duration | Focus | **Why Relevant** | **Reddit Consensus (Signal Only)** |
|---|---|---|---|---|---|
| **Master of Fashion Management (MFM)** | Delhi, Mumbai, Bangalore, Chennai, Kolkata, Hyderabad, Gandhinagar, Jodhpur, Kangra, Kannur, Patna, Bhopal, Shillong, Srinagar | 2 yr | Fashion business, retail, merchandising, brand management, consumer behaviour, digital marketing | Brand strategy, consumer insights, retail branding, digital commerce — direct overlap with Employer Branding + Brand Marketing | Premier design-infused management. Strong industry links. NIFT entrance (CAT/GAT) → Situation Test. 14 campuses. Not just fashion — brand/comms/retail management. |
| **Master of Fashion Communication (MFC)** | Delhi, Mumbai, Bangalore, Chennai, Hyderabad | 2 yr | Fashion journalism, visual communication, branding, advertising, digital media, PR, storytelling | Content strategy, visual storytelling, brand communication, digital media — maps to Content Marketing + Social Media + EB storytelling | Design-infused comms. Visual storytelling + branding + digital media. 5 campuses. Strong for content/visual/PR roles. |

> **Admission:** NIFT Entrance Exam (Jan/Feb) → CAT (Creative Ability Test) + GAT (General Ability Test) → Situation Test/Interview. Prep 6–12 months. Not for 2-week sprint — Year 2+ if you want design-infused brand/comms credential.

### Section 5: Cold Outreach
- **DM Script**: ≤300 chars, references one specific post/campaign, mentions user's actual background (e.g., Corp Comm, Internal Comms, HR Ops)
- **Cover Letter**: ≤100 words, acknowledges user's actual background (e.g., Corp Comm, Internal Comms, HR Ops) as strength

## Pitfalls

1. **Western-only resources** — User explicitly rejected non-Indian YouTube/LinkedIn suggestions. Always search for Indian creators first (BizBoost, Digital Dawn, Kraftshala, Think School, LLA, Fueler, CareerGrowKaro).
2. **Missing Page 1 Index** — User corrected: "always include a page 1 index whenever creating such long documents." This is now mandatory.
3. **No Market Research section** — User requested: "add a market research section about what has been the conventional path, the radical path, & what is our roadmap." This is now Section 0.
4. **Generic "search for" instructions** — Every resource must be a direct working hyperlink. If a certification URL changes, find the current one.
5. **Non-mobile-executable tasks** — All todos must work on phone: Canva Mobile, Notes app, LinkedIn Mobile, Google Sheets Mobile.
6. **Obsidian math rendering** — User noted Unicode math symbols (→, ×, ≈, σ, ∞) wrapped in backticks render as missing glyphs. Use LaTeX delimiters `$...$` / `$$...$$`.
7. **Stale deliverable path** — Never use `~/` for deliverables. Always use vault path: `~/Documents/Obsidian Vault/...`
8. **Versioning** — Increment version (v1.0 → v2.0) when user requests structural additions (Index, Market Research, Indian videos, Zero Portfolio, Track Separation, Degree/Diploma Paths, Reddit Reviews).
9. **Fabricated resource links** — User caught fake Fueler/Naukri/PrepInsta URLs. Always verify links exist via web_search before including. Use only the verified working URLs listed in Mandatory Rule #12.
10. **Embedded sample resumes** — User initially requested samples, then corrected: "remove the resume bullet points section & resume samples from both docs, just include the links to view those real sample resumes." Section 2 must contain ONLY LinkedIn About template + Real Resume Links table.
11. **Combined doc for multiple tracks** — User corrected: "now separate it into two docs, one for each role." Always produce separate track-specific documents when multiple tracks are specified.
12. **Missing Degree/Diploma Paths (4.2)** — User requested: "research & add proper universities or colleges for trusted & popular proper degree/diploma courses path." This is now mandatory Section 4.2.
13. **Missing Reddit Alumni Reviews (4.3)** — User requested: "consider alumni or student raw review from reddit etc." This is now mandatory Section 4.3 with clickable thread links.
14. **Track-specific resume links** — EB and Content tracks need different resource links (Zestume/Jobsprout for EB; HelloIntern/Quibus/TealHQ/Indeed for Content). Update Section 2 template accordingly.
15. **Reddit review filtering** — Keep only signal: batch size bias, ROI reality, location polarisation, top-quartile placement skew. Filter out general "college sucks" frustration.
16. **Hardcoded HR Ops background** — Starting background varies (HR Ops, Corp Comm, Internal Comms, Teaching, Sales, Engineering). Section 2 "Before" baseline, LinkedIn About bridge skills, Section 5 DM/cover letter must adapt to actual background. Never assume HR Ops.
17. **Lazy Portfolio section** — User explicitly removed in v9.0. Do not include Section 3. Portfolio guidance lives in Learning List (cert projects) and Video Library (portfolio-building videos).
18. **Hardcoded file naming** — Starting background varies. File prefix must match actual background (Travel_Ops, HR_Ops, Corp_Comm, Internal_Comms, Teaching, Sales, Engineering). Defaulting to HR_Ops causes user correction.
19. **Missing PDF generation step** — Markdown alone is not the final deliverable. User expects mobile-readable PDFs generated via WeasyPrint with table overflow fixes. Always run `convert_md_to_pdf.py` and verify with `pdfinfo`.
20. **Table overflow in PDF** — Wide tables (Reddit Consensus column, NIFT campus list) exceed A4 width. CSS must use `table-layout: fixed`, `font-size: 8pt`, `word-wrap: break-word; overflow-wrap: break-word; word-break: break-word; hyphens: auto`, and column width hints (`th:nth-last-child(1) { width: 35% }` etc.).

21. **Background correction not propagated to all sections** — User corrects background multiple times (HR Ops → Corp Comm → Travel Ops). If the latest correction isn't grepped and replaced everywhere (Before baseline, LinkedIn About, DM scripts, Cover letters, Video headers, Resume guidance, Market Research tables, Radical Path rows), the PDF ships with stale background. Run global find-replace before final PDF generation.

22. **Video library prioritization references non-existent videos** — Writing \"Prioritize #1, #5, #6, #13\" when Section 4.5 only has 7-8 videos is a defect. Count videos first, then write the prioritization line. Update it after any video list change.

23. **Page 1 Index section names mismatch actual headings** — Index table shows \"Learning List\" but document heading is \"Immediate Learning List\". Update Index in same turn as heading rename. Ship only when 1:1 match.

## Indian YouTube Channels (Curated)

| Channel | Focus | Link |
|---|---|---|
| BizBoost Digital Academy | HR→Digital Marketing transitions, AI marketing | https://www.youtube.com/@BizBoostDigitalAcademy |
| Digital Dawn | Digital marketing career path India, salaries, portfolio | https://www.youtube.com/@DigitalDawn |
| Kraftshala | Marketing careers, placements, salary reports | https://www.youtube.com/@Kraftshala |
| Think School | Business case studies, Indian startup marketing, D2C brands | https://www.youtube.com/@ThinkSchool |
| Labour Law Advisor (LLA) | Career guidance, interview prep, job search India | https://www.youtube.com/@LabourLawAdvisor |
| Fueler.io | Portfolio building, freelance, startup jobs for freshers | https://www.youtube.com/@FuelerHQ |
| CareerGrowKaro | Content creator jobs, digital marketing, WFH India | https://www.youtube.com/@CareerGrowKaro |

## Indian LinkedIn Voices to Reference

| Name | Role | Why Follow | Profile Search |
|---|---|---|---|
| Kartik Singh | Marketing @ Yellow Octo | HR Manager → Marketing; posts about transition, cold outreach, portfolio | Search "Kartik Singh Yellow Octo" |
| Manish (BizBoost) | Digital Marketing Mentor | HR Associate → SEO/Link Building Specialist; remote international roles | Search "Manish BizBoost Digital Academy" |
| Varun Kumar | HR Manager, Microsoft India | Supply Chain → HR at Microsoft; career pivot workshop speaker | Search "Varun Kumar Microsoft HR" |
| Dr. Rima Dey | Founder, Dynamic Professionals Hub | Scientist → Career Coach; career transition frameworks | Search "Dr. Rima Dey Dynamic Professionals Hub" |
| Rishabh Jain | Founder, Kraftshala | Marketing education, placements, industry trends | Search "Rishabh Jain Kraftshala" |

## Certification Platforms (India-Relevant)

| Platform | Certifications | Cost |
|---|---|---|
| HubSpot Academy | Content Marketing, Employer Branding, Inbound | Free |
| LinkedIn Learning | Employer Branding Foundations, Content Marketing | 1-month free trial |
| Google Digital Garage | Fundamentals of Digital Marketing (Module 12: Content) | Free |
| Meta Blueprint | Social Media Marketing | Free |
| Google Skillshop | Google Ads, Analytics | Free |

## References

- `references/indian_youtube_creators.md` — curated list of Indian career/marketing YouTube channels with direct links
- `references/reddit_alumni_reviews.md` — raw student/alum takes from r/MBAIndia, r/CATpreparation, r/DigitalMarketing for every program in Section 4.2
- `references/indian_startup_targets.md` — 15+ Indian startups/agencies hiring for EB/Content roles with salary ranges
- `references/certification_urls.md` — verified direct URLs for free/trial certifications
- `references/portfolio_templates.md` — Culture Audit deck structure, 3-Post Strategy template
- `references/outreach_scripts.md` — DM scripts, cover letter templates, follow-up templates