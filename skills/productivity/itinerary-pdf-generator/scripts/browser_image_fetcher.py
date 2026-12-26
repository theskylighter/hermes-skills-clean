#!/usr/bin/env python3
"""Browser-based image fetcher — scrapes Google Maps, Google Images, Unsplash, Instagram for location photos when API keys unavailable.

Uses Hermes browser_exec tool (CDP-controlled Chromium) to render JS-heavy pages and extract high-quality image URLs.
"""
import asyncio
import json
import re
import os
import sys
from pathlib import Path
from typing import Optional
from urllib.parse import quote_plus

# Add skill scripts to path
SKILL_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SKILL_DIR / "scripts"))
from common import request

MAX_BYTES = 30_000_000
MIN_WIDTH = 800


class BrowserImageFetcher:
    """Fetch images via browser automation when APIs unavailable."""
    
    def __init__(self, out_dir: Path):
        self.out = Path(out_dir)
        self.out.mkdir(parents=True, exist_ok=True)
        self.used_hashes = set()
        self.errors = []
    
    def _download_image(self, url: str) -> tuple[bytes, str]:
        """Download image and return (bytes, sha1_hash)."""
        import hashlib
        from PIL import Image
        import io
        
        r = request("GET", url, stream=True, timeout=60)
        data = bytearray()
        for chunk in r.iter_content(65536):
            data += chunk
            if len(data) > MAX_BYTES:
                raise ValueError("image too large")
        
        im = Image.open(io.BytesIO(bytes(data)))
        im.load()
        if im.width < MIN_WIDTH:
            raise ValueError(f"image too small ({im.width}px)")
        
        im = im.convert("RGB")
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=90)
        jpg_bytes = buf.getvalue()
        digest = hashlib.sha1(jpg_bytes).hexdigest()[:12]
        return jpg_bytes, digest
    
    def _save_image(self, jpg_bytes: bytes, digest: str) -> Path:
        path = self.out / f"{digest}.jpg"
        path.write_bytes(jpg_bytes)
        return path
    
    async def fetch_google_maps(self, query: str, max_images: int = 3) -> list[dict]:
        """Fetch photos from Google Maps place page via browser."""
        # This requires browser_exec tool - returns candidate URLs
        # The actual browser automation is done via Hermes browser_exec tool
        # This method returns the search URLs to use with browser_exec
        search_url = f"https://www.google.com/maps/search/{quote_plus(query)}"
        return [{"source_url": search_url, "query": query, "provider": "google_maps"}]
    
    async def fetch_google_images(self, query: str, max_images: int = 5) -> list[dict]:
        """Fetch from Google Images via browser."""
        search_url = f"https://www.google.com/search?q={quote_plus(query)}&tbm=isch&hl=en"
        return [{"source_url": search_url, "query": query, "provider": "google_images"}]
    
    async def fetch_unsplash(self, query: str, max_images: int = 5) -> list[dict]:
        """Fetch from Unsplash via browser (no API key needed for search)."""
        search_url = f"https://unsplash.com/s/photos/{quote_plus(query)}"
        return [{"source_url": search_url, "query": query, "provider": "unsplash"}]
    
    async def fetch_instagram(self, query: str, max_images: int = 5) -> list[dict]:
        """Fetch from Instagram via browser (public posts only)."""
        search_url = f"https://www.instagram.com/explore/tags/{quote_plus(query.replace(' ', ''))}/"
        return [{"source_url": search_url, "query": query, "provider": "instagram"}]
    
    def extract_image_urls_from_html(self, html: str, provider: str) -> list[str]:
        """Extract high-quality image URLs from page HTML based on provider."""
        urls = []
        
        if provider == "google_images":
            # Google Images: look for data-src, src with https
            patterns = [
                r'data-src="(https?://[^"]+\.(?:jpg|jpeg|png|webp))"',
                r'src="(https?://[^"]+\.(?:jpg|jpeg|png|webp))"',
                r'"(https?://[^"]+\.(?:jpg|jpeg|png|webp))"',
            ]
        elif provider == "google_maps":
            # Google Maps: photos in page
            patterns = [
                r'src="(https?://[^"]+/maps/[^"]+\.(?:jpg|jpeg|png|webp))"',
                r'data-src="(https?://[^"]+/maps/[^"]+\.(?:jpg|jpeg|png|webp))"',
                r'"(https?://lh[0-9]\.googleusercontent\.com/[^"]+\.(?:jpg|jpeg|png|webp))"',
            ]
        elif provider == "unsplash":
            # Unsplash: high-res images
            patterns = [
                r'src="(https?://images\.unsplash\.com/[^"]+\.(?:jpg|jpeg|png|webp))"',
                r'data-src="(https?://images\.unsplash\.com/[^"]+\.(?:jpg|jpeg|png|webp))"',
                r'"(https?://images\.unsplash\.com/[^"]+\.(?:jpg|jpeg|png|webp))"',
            ]
        elif provider == "instagram":
            # Instagram: meta tags for images
            patterns = [
                r'property="og:image" content="(https?://[^"]+\.(?:jpg|jpeg|png|webp))"',
                r'"(https?://scontent[^"]+\.(?:jpg|jpeg|png|webp))"',
            ]
        else:
            patterns = [r'src="(https?://[^"]+\.(?:jpg|jpeg|png|webp))"']
        
        for pattern in patterns:
            matches = re.findall(pattern, html)
            for m in matches:
                if m.startswith("http") and len(m) > 20:
                    urls.append(m)
        
        # Deduplicate while preserving order
        seen = set()
        unique = []
        for u in urls:
            if u not in seen:
                seen.add(u)
                unique.append(u)
        
        return unique[:10]  # Limit per provider
    
    async def fetch_for_query(self, query: str, providers: list[str] = None) -> Optional[dict]:
        """Main entry: try providers in order, return first successful image with credit."""
        if providers is None:
            providers = ["google_maps", "google_images", "unsplash", "instagram"]
        
        # Note: Actual browser navigation happens via Hermes browser_exec tool
        # This class prepares URLs and processes downloaded images
        # The caller should use browser_exec to navigate and get HTML, then call extract_image_urls_from_html
        
        return {
            "query": query,
            "providers": providers,
            "search_urls": {
                "google_maps": f"https://www.google.com/maps/search/{quote_plus(query)}",
                "google_images": f"https://www.google.com/search?q={quote_plus(query)}&tbm=isch&hl=en",
                "unsplash": f"https://unsplash.com/s/photos/{quote_plus(query)}",
                "instagram": f"https://www.instagram.com/explore/tags/{quote_plus(query.replace(' ', ''))}/",
            }
        }


# Standalone function for use with browser_exec
async def browser_fetch_images(query: str, provider: str, out_dir: Path) -> list[dict]:
    """
    Use with browser_exec:
    1. browser_exec navigates to search URL
    2. browser_exec extracts page HTML
    3. Call extract_image_urls_from_html(html, provider)
    4. Download and save images
    5. Return credit records
    """
    fetcher = BrowserImageFetcher(out_dir)
    # This is a placeholder - actual implementation uses browser_exec tool
    pass


if __name__ == "__main__":
    # Demo: show search URLs for a query
    import sys
    q = sys.argv[1] if len(sys.argv) > 1 else "Dharamshala landscape"
    fetcher = BrowserImageFetcher(Path("test_images"))
    info = asyncio.run(fetcher.fetch_for_query(q))
    print(json.dumps(info, indent=2))