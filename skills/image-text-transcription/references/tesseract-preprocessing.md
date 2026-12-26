# Tesseract OCR Preprocessing Recipes

## Base command

tesseract <input> stdout --psm <mode> --oem 1

## PSM modes to try (in order)
- psm 6 — assume a single uniform block of text (best for memes, slides, posters)
- psm 3 — fully automatic page segmentation (default, good for mixed layouts)
- psm 11 — sparse text (best when text is scattered across the image)
- psm 12 — sparse text with OSD (orientation + script detection)

## ImageMagick preprocessing pipeline (apply before tesseract)

convert in.jpg \
  -resize 800% \
  -colorspace Gray \
  -contrast-stretch 2%x2% \
  -sharpen 0x2 \
  out.png

## Uneven lighting / shadows

convert in.jpg \
  -resize 1000% \
  -colorspace Gray \
  -lat 60x60+12% \
  -sharpen 0x2 \
  out.png

## Notes
- tesseract 5.5.0 is installed at /usr/bin/tesseract; ImageMagick at /usr/bin/convert
- Save preprocessed images to $TMPDIR (~/.hermes/cache/scratch/), never /tmp
- If upscaling doesn't change the OCR output, the source pixels genuinely aren't there — stop, don't keep rescoring