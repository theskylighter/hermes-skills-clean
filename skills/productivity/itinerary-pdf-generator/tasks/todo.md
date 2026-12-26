# Image fetcher v2 + Dharamshala image fix

## Audit of trip_final_v3.json (viewed)
- WRONG: Panchpula (683aa86290c6 = temple), Dainkund (6d35eb0ad255 = war memorial gardens),
  Kangra Fort (472335e70399 = war memorial), Khajjiar (29148740ed1c = mountain ridge, no meadow),
  Kalatop (516687e52a4a = golden stupa), St John's (0e11e0724647 = Buddhist statues; places + day 5)
- WEAK: Bhagsu (360x640 Instagram frame with person and text; credit "@travelgram" unverified)
- PLAUSIBLE: Tsuglagkhang (fb6f8ba01335), Naddi (79538c9093a9, location not provable by eye)
- Eight Wikimedia downloads in images/ are 0 bytes

## Plan
- [ ] scripts/image_fetcher_v2.py: collect candidates (url, credit, source page), download,
      reject 0-byte / <1200px / portrait, write contact sheet; accept only visually approved picks;
      return place_name -> {image_path, credit, source_url}
- [ ] Reach a browser over CDP (check whether the running Hermes Chromium has the Instagram login)
- [ ] Fetch and view candidates for all 9 places; leave a place unfilled rather than guess
- [ ] Write trip_final_v4.json (v3 kept), update places and days
- [ ] Render dharamshala_mcleodganj_dalhousie_v4.pdf, view preview pages

## Review

# Image-place verifier (design only)

- [x] Write VERIFIER_DESIGN.md
- [ ] User approves design and answers section 11
- [ ] Phase 1: integrity + provenance + render gate (not started)

## Review
No skill code changed. v4 trip/PDF found broken: 3 logo placeholders, hydrangea for Kalatop (design section 0.1).
