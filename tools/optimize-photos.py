#!/usr/bin/env python3
"""Create the web-sized WebP copies the site loads. Originals are never changed.

Run from anywhere after adding photos:  python3 tools/optimize-photos.py
Needs Pillow:                           pip3 install Pillow
"""
import io
from pathlib import Path

from PIL import Image, ImageCms, ImageOps

WIDTHS = (800, 1200, 1600, 2400)  # keep in sync with PHOTO_WIDTHS in js/data.js
QUALITY = 80
PHOTOS = Path(__file__).resolve().parent.parent / "photos"

for folder in ("Interior Photos", "Exterior Photos"):
    out_dir = PHOTOS / "optimized" / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    for source in sorted((PHOTOS / folder).iterdir()):
        if source.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        with Image.open(source) as opened:
            profile = opened.info.get("icc_profile")
            image = ImageOps.exif_transpose(opened).convert("RGB")
        if profile:  # Adobe RGB -> sRGB, so colors stay right once the profile is dropped
            image = ImageCms.profileToProfile(
                image, ImageCms.ImageCmsProfile(io.BytesIO(profile)), ImageCms.createProfile("sRGB"))
        largest = min(image.width, WIDTHS[-1])
        if largest < WIDTHS[-1]:
            print(f"note: {source.name} is small; its js/data.js entry needs  width: {largest}")
        for width in sorted({w for w in WIDTHS if w < largest} | {largest}):
            target = out_dir / f"{source.stem}-{width}.webp"
            if target.exists() and target.stat().st_mtime >= source.stat().st_mtime:
                continue
            height = round(image.height * width / image.width)
            image.resize((width, height), Image.LANCZOS).save(
                target, "WEBP", quality=QUALITY, method=6, icc_profile=None, exif=b"")
