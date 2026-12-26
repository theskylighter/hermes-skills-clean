# API Integration Guide

This document explains how to configure external APIs for enhanced research and image fetching capabilities.

## Required Environment Variables

Add these to your `~/.hermes/.env` file or export them in your shell:

```bash
# Google Places API (New) - for structured place data, photos, ratings
export GOOGLE_PLACES_API_KEY="your_google_places_api_key_here"

# Unsplash API - for high-quality royalty-free photos
export UNSPLASH_ACCESS_KEY="your_unsplash_access_key_here"

# Firecrawl API - for advanced web scraping (optional, uses DDG as fallback)
export FIRECRAWL_API_KEY="your_firecrawl_api_key_here"
```

## Getting API Keys

### Google Places API (New)
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable "Places API (New)" 
4. Create credentials → API Key
5. Restrict key to Places API (New) for security
6. Enable billing (has generous free tier: $200/month free)

### Unsplash API
1. Go to [Unsplash Developers](https://unsplash.com/developers)
2. Create an application
3. Get your Access Key
3. Free tier: 50 requests/hour

### Firecrawl API (Optional)
1. Go to [Firecrawl](https://firecrawl.dev/)
2. Sign up for API access
3. Free tier available

## Usage

### With API Keys (Full Capability)
```bash
# Research + auto-generate + fetch images
python scripts/generate_itinerary.py auto "Auli, Uttarakhand" --days 3 -w work/output

# Or step by step:
python scripts/generate_itinerary.py research "Auli, Uttarakhand" --days 3 -o work/research.json
python scripts/generate_itinerary.py draft work/research.json --type pilgrimage -o work/trip.json
python scripts/generate_itinerary.py images work/trip.json --providers google,unsplash
python scripts/generate_itinerary.py render work/trip.json -o work/trip.pdf --preview work/preview
```

### Without API Keys (Fallback Mode)
- Uses DuckDuckGo HTML scraping for web search
- Uses Wikipedia geosearch for attractions
- Uses Open-Meteo for weather (no key needed)
- Uses OSRM for routing (no key needed)
- Uses Wikivoyage for travel guides (no key needed)
- Images: Wikimedia Commons only (CC0/CC-BY licensed)

```bash
# Still works, just less structured data
python scripts/generate_itinerary.py auto "Munsiyari, Uttarakhand" --days 4 -w work/output
```

## Provider Priority for Images

1. **Google Places Photos** — Best for specific places, proper attribution, high quality
2. **Unsplash** — Excellent landscape/hero images, generous license
3. **Wikimedia Commons** — Fallback, only CC0/CC-BY (no NC), landscape orientation

## Rate Limits & Costs

| Provider | Free Tier | Paid |
|----------|-----------|------|
| Google Places | $200/month credit | Pay per request |
| Unsplash | 50 req/hour | Enterprise plans |
| Firecrawl | Varies | Per scrape |
| DDG/Wikipedia/Open-Meteo/OSRM | Unlimited (polite usage) | N/A |

## Attribution Requirements

All fetched images include proper attribution in the `credit` field:
- Google: "Photo: [author] / Google Maps"
- Unsplash: "Photo: [author] / Unsplash"
- Wikimedia: "Photo: [author] / Wikimedia Commons, [license]"

These are automatically added to the PDF by the generator.

## Troubleshooting

**Google Places API Key not working:**
- Verify "Places API (New)" is enabled (not legacy Places API)
- Check billing is enabled
- Verify API key restrictions

**Unsplash rate limited:**
- Add delay between requests
- Upgrade plan for higher limits

**No images found:**
- Try broader search queries
- Check Wikimedia Commons for the location
- Use custom photos in the trip folder