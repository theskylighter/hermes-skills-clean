# YouTube Thumbnail URL Patterns

YouTube serves thumbnails at several resolutions per video ID. URL patterns:

| Resolution | URL Pattern | Notes |
|------------|-------------|-------|
| Max (1280x720) | `https://i.ytimg.com/vi/<id>/maxresdefault.jpg` | Not available for all videos (404 if missing) |
| High (480x360) | `https://i.ytimg.com/vi/<id>/hqdefault.jpg` | Almost always available |
| Medium (320x180) | `https://i.ytimg.com/vi/<id>/mqdefault.jpg` | Always available |
| Standard (640x480) | `https://i.ytimg.com/vi/<id>/sddefault.jpg` | May 404 for some videos |

## Fallback chain

Try `maxresdefault.jpg` first; on 404 or empty response, fall back to `hqdefault.jpg`, then `mqdefault.jpg`.

## Download command

```
curl -s -m 15 -o thumb_<slug>.jpg "https://i.ytimg.com/vi/<video-id>/maxresdefault.jpg"
```

Verify the download is a real image (not an HTML error page):
```
file thumb_<slug>.jpg
# Expect: JPEG image data, JFIF standard...
```

If `file` reports HTML or ASCII text, the URL 404'd — try the next resolution in the fallback chain.