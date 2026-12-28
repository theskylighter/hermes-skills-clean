# Activity Pusher — Source Coverage Matrix

| Source | URL Pattern | Cities | Best For | Viable? | Notes |
|---|---|---|---|---|---|
| BookMyShow | `in.bookmyshow.com/explore/events-<city>` | Jaipur, Delhi-NCR, Agra (thin), Mathura (thin) | Concerts, comedy, sports, movies | Yes | Needs `curl_cffi`; cross-city junk listings must be venue-filtered |
| AllEvents.in | `allevents.in/<city>` | Jaipur, Agra, Delhi | Festivals, weekend events, cafes, workshops | Yes | Server-rendered `<li>` cards; regex `is happening on DATE from TIME onwards at VENUE` |
| Orbit | `<city>orbit.com/events/api/get_events` | Jaipur, Delhi | 20 categories: music, comedy, nightlife, tech events, hackathons | Yes | JSON API; `title`, `venue`, `address`, `start_date`, `price_type`, `short_url` |
| Instagram Reels | `reel_urls.txt` queue | Any | Promoter/venue reels announcing events not on ticketing sites | Conditional | Anonymous hashtag discovery blocked by IG; user must paste reel URLs |
| Townscript | `townscript.com/in/<city>` | (none) | College/community events | No | Platform shut down (Dec 2026) |
| Unstop | `unstop.com/college-fests` | Jaipur, Delhi | College cultural/tech fests | No | Headless browser times out (bot protection) |

City coverage notes:
- **Mathura:** thin on all ticketing sources. Mostly temple/religious fairs. Widen radius to Agra/Vrindavan or manually seed venues.
- **Agra:** sparse but has some music/comedy events on BookMyShow and AllEvents.
- **Delhi-NCR:** best coverage across all sources.
- **Jaipur:** good coverage on AllEvents.in and Orbit; BookMyShow is thin.

## Source Selection Guidance

Start with BookMyShow + AllEvents.in + Orbit (Jaipur/Delhi). Add Instagram Reels only if the user provides a seed URL list. Do not add Townscript or Unstop — both verified non-viable.