#!/usr/bin/env python3
"""Instagram artifact preprocessor — removes UI overlays, text, stickers from downloaded images.

Pipeline: EXIF transpose → Gradient crop (bottom) → OCR edge cleanup → (optional) Vision ML
"""
import io
import re
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter, ImageEnhance

try:
    import pytesseract
    HAS_TESSERACT = True
except ImportError:
    HAS_TESSERACT = False


def has_bottom_gradient(im: Image.Image, threshold: float = 0.02) -> bool:
    """Detect unnatural gradient in bottom 15% (common in Instagram story/reel UI)."""
    w, h = im.size
    bottom = im.crop((0, int(h * 0.85), w, h))
    # Convert to grayscale, check vertical variance
    gray = bottom.convert("L")
    pixels = list(gray.getdata())
    # Sample columns, check if brightness changes smoothly (gradient) vs noise
    col_vars = []
    for x in range(0, w, max(1, w // 20)):
        col = [pixels[y * w + x] for y in range(bottom.height)]
        if len(col) > 1:
            diffs = [abs(col[i] - col[i-1]) for i in range(1, len(col))]
            col_vars.append(sum(diffs) / len(diffs) if diffs else 0)
    avg_var = sum(col_vars) / len(col_vars) if col_vars else 0
    return avg_var < threshold * 255  # Low variance = smooth gradient


def crop_bottom_gradient(im: Image.Image, max_crop_ratio: float = 0.15) -> Image.Image:
    """Crop bottom if gradient detected, up to max_crop_ratio."""
    w, h = im.size
    if has_bottom_gradient(im):
        # Binary search for crop amount
        low, high = 0, int(h * max_crop_ratio)
        while low < high:
            mid = (low + high + 1) // 2
            test = im.crop((0, 0, w, h - mid))
            if has_bottom_gradient(test):
                low = mid
            else:
                high = mid - 1
        if low > 0:
            return im.crop((0, 0, w, h - low))
    return im


INSTAGRAM_UI_PATTERNS = [
    r"^@[\w.]+$",           # @username
    r"^#[\w]+$",            # #hashtag
    r"^\d{1,2}:\d{2}$",     # timestamp 12:34
    r"^[A-Z]{3} \d{1,2}$",  # MON 12 (day)
    r"^\d{1,2} [A-Z]{3}$",  # 12 MON
    r"^[\w\s]+ · [\w\s]+$", # Location · Category
    r"^📍\s*[\w\s,]+$",     # 📍 Location
    r"^\d+[kK]?\s*(likes|views|comments)?$",  # 1.2k likes
]


def is_instagram_ui_text(text: str) -> bool:
    """Check if OCR text matches known Instagram UI patterns."""
    text = text.strip()
    if not text or len(text) > 50:
        return False
    for pattern in INSTAGRAM_UI_PATTERNS:
        if re.match(pattern, text, re.IGNORECASE):
            return True
    return False


def ocr_edge_regions(im: Image.Image, margin_ratio: float = 0.08) -> list:
    """Run OCR on edge margins (top, bottom, left, right) where Instagram UI lives."""
    if not HAS_TESSERACT:
        return []
    
    w, h = im.size
    margin_w, margin_h = int(w * margin_ratio), int(h * margin_ratio)
    regions = []
    
    # Define edge strips
    strips = [
        ("top", (0, 0, w, margin_h)),
        ("bottom", (0, h - margin_h, w, h)),
        ("left", (0, 0, margin_w, h)),
        ("right", (w - margin_w, 0, w, h)),
    ]
    
    for name, box in strips:
        strip = im.crop(box)
        # Enhance for OCR
        strip = ImageEnhance.Contrast(strip).enhance(2.0)
        strip = strip.convert("L").point(lambda x: 0 if x < 128 else 255)
        try:
            text = pytesseract.image_to_string(strip, config="--psm 6")
            for line in text.split("\n"):
                line = line.strip()
                if is_instagram_ui_text(line):
                    # Estimate bbox in original image coordinates
                    regions.append({
                        "text": line,
                        "region": name,
                        "bbox": box
                    })
        except Exception:
            pass
    
    return regions


def inpaint_region(im: Image.Image, bbox: tuple, method: str = "blur") -> Image.Image:
    """Simple inpainting - blur or fill with surrounding color."""
    x0, y0, x1, y1 = bbox
    region = im.crop(bbox)
    if method == "blur":
        region = region.filter(ImageFilter.GaussianBlur(radius=8))
    elif method == "fill":
        # Sample color from just outside the region
        sample_x = max(0, x0 - 5)
        sample_y = max(0, y0 - 5)
        color = im.getpixel((sample_x, sample_y))
        region = Image.new("RGB", (x1 - x0, y1 - y0), color)
    im.paste(region, (x0, y0))
    return im


def preprocess_instagram(image_path: str, output_path: str = None, use_vision: bool = False) -> str:
    """Main preprocessing pipeline for Instagram images.
    
    Args:
        image_path: Input image path
        output_path: Output path (defaults to overwriting input)
        use_vision: Whether to use vision ML backend (not implemented yet)
    
    Returns:
        Path to processed image
    """
    im = Image.open(image_path)
    im = ImageOps.exif_transpose(im).convert("RGB")
    
    # 1. Crop bottom gradient (Instagram story/reel UI)
    im = crop_bottom_gradient(im)
    
    # 2. OCR edge cleanup for @handles, hashtags, location pins
    ui_regions = ocr_edge_regions(im)
    for region in ui_regions:
        # Expand bbox slightly for clean removal
        x0, y0, x1, y1 = region["bbox"]
        w, h = im.size
        pad = 10
        x0 = max(0, x0 - pad)
        y0 = max(0, y0 - pad)
        x1 = min(w, x1 + pad)
        y1 = min(h, y1 + pad)
        im = inpaint_region(im, (x0, y0, x1, y1), method="blur")
    
    # 3. Optional: Vision ML backend for complex cases
    if use_vision:
        # TODO: Integrate with Moondream/Gemini for "has Instagram UI" classification
        pass
    
    # Save
    if output_path is None:
        output_path = image_path
    im.save(output_path, "JPEG", quality=95)
    return output_path


def batch_preprocess(input_dir: str, output_dir: str = None, pattern: str = "*.jpg"):
    """Batch process all images in a directory."""
    input_path = Path(input_dir)
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = input_path
    
    results = []
    for img_file in input_path.glob(pattern):
        out_file = output_path / img_file.name
        try:
            preprocess_instagram(str(img_file), str(out_file))
            results.append({"input": str(img_file), "output": str(out_file), "status": "ok"})
        except Exception as e:
            results.append({"input": str(img_file), "error": str(e), "status": "failed"})
    return results


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        preprocess_instagram(sys.argv[1])
    else:
        print("Usage: python instagram_preprocessor.py <image_path>")