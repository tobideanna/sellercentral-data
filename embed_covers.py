
"""
Embed resized thumbnails in an Excel workbook from a CSV/Excel file with image URLs.

Features:
  - Downloads images from URLs in a CSV/Excel column
  - Resizes images to specified dimensions (default: 90x90)
  - Embeds thumbnails directly into Excel workbook
  - Supports ASIN fallback for Amazon product images
  - Outputs a single .xlsx file with all data + images

Defaults:
  CSV input : ~/Downloads/inventory.csv
  Output    : ~/Downloads/inventory_with_covers.xlsx
  Image col : "image" (header with URLs)
  Size      : 90 x 90 px

Usage:
  python embed_covers.py
  python embed_covers.py --csv "/path/to/your.csv" --out "/path/to/out.xlsx" --img-col image --size 90

Requires:
  pip install pandas requests pillow xlsxwriter openpyxl
"""

import os
import sys
import argparse
from io import BytesIO

import pandas as pd
import requests
from PIL import Image
import xlsxwriter


def fetch_image_bytes(url: str, timeout: int = 15) -> BytesIO | None:
    """Download image bytes; return BytesIO or None on failure."""
    if not url:
        return None
    try:
        r = requests.get(url.strip(), headers={"User-Agent": "Mozilla/5.0"}, timeout=timeout)
        if r.status_code == 200 and r.content:
            return BytesIO(r.content)
    except Exception:
        pass
    return None


def asin_cdn_fallback(asin: str) -> str:
    """Return a public Amazon CDN URL for an ASIN (often works)."""
    return f"https://images-na.ssl-images-amazon.com/images/P/{asin}.01._SCLZZZZZZZ_.jpg"


def main():
    home_dl = os.path.expanduser("~/Downloads")
    default_csv = os.path.join(home_dl, "inventory.csv")
    default_out = os.path.join(home_dl, "inventory_with_covers.xlsx")

    ap = argparse.ArgumentParser(description="Embed 90x90 thumbnails in an Excel workbook from a CSV.")
    ap.add_argument("--csv", default=default_csv, help="Path to input CSV (default: %(default)s)")
    ap.add_argument("--out", default=default_out, help="Path to output XLSX (default: %(default)s)")
    ap.add_argument("--img-col", default="image", help="Header name of image URL column (default: %(default)s)")
    ap.add_argument("--size", type=int, default=90, help="Thumbnail size in pixels (width=height) (default: %(default)s)")
    ap.add_argument("--timeout", type=int, default=15, help="HTTP timeout per image in seconds (default: %(default)s)")
    ap.add_argument("--limit", type=int, default=0, help="Only process first N rows (0 = all)")
    args = ap.parse_args()

    if not os.path.exists(args.csv):
        sys.exit(f"File not found: {args.csv}")

    # Read CSV or Excel; keep everything as strings so nothing turns into NaN.
    file_ext = os.path.splitext(args.csv)[1].lower()
    if file_ext in ['.xlsx', '.xls']:
        df = pd.read_excel(args.csv, dtype=str, keep_default_na=False)
    else:
        df = pd.read_csv(args.csv, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    if args.img_col not in df.columns:
        # try case-insensitive match
        lower_map = {c.lower(): c for c in df.columns}
        if args.img_col.lower() in lower_map:
            args.img_col = lower_map[args.img_col.lower()]
        else:
            sys.exit(f"Column '{args.img_col}' not found. Available: {list(df.columns)}")

    # Prepare writer
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    workbook = xlsxwriter.Workbook(args.out)
    ws = workbook.add_worksheet("Books")

    # Write headers
    headers = list(df.columns)
    for c, h in enumerate(headers):
        ws.write(0, c, h)

    cover_col = len(headers)
    ws.write(0, cover_col, f"Cover {args.size}x{args.size}")
    # Set cover column width (~pixels/7 is a decent approximation in Excel units)
    ws.set_column(cover_col, cover_col, max(12.5, args.size / 7))

    # Write data cells (row 1-based for data; 0 is header)
    num_rows = len(df) if args.limit in (0, None) else min(len(df), args.limit)
    for r in range(num_rows):
        row = df.iloc[r]
        for c, h in enumerate(headers):
            ws.write(r + 1, c, row[h])

    # Insert thumbnails
    px = args.size
    row_height_points = px * 0.75   # 1 px ≈ 0.75 points
    # Attempt to find an ASIN column (optional)
    asin_col = None
    for candidate in ("ASIN", "asin"):
        if candidate in df.columns:
            asin_col = candidate
            break

    print(f"Embedding up to {num_rows} images at {px}x{px}…")
    inserted = 0
    for i in range(num_rows):
        url = str(df.iloc[i][args.img_col]).strip() if args.img_col in df.columns else ""
        img_bytes = fetch_image_bytes(url, timeout=args.timeout)

        # Fallback: try CDN via ASIN if first URL failed
        if img_bytes is None and asin_col:
            asin_val = str(df.iloc[i][asin_col]).strip()
            if asin_val:
                cdn = asin_cdn_fallback(asin_val)
                img_bytes = fetch_image_bytes(cdn, timeout=args.timeout)

        if img_bytes:
            try:
                im = Image.open(img_bytes)
                # Resize image to actual thumbnail size (much smaller file)
                im.thumbnail((px, px), Image.Resampling.LANCZOS)
                
                # Save resized image to new BytesIO
                resized_bytes = BytesIO()
                im.save(resized_bytes, format='JPEG', quality=85, optimize=True)
                resized_bytes.seek(0)

                ws.set_row(i + 1, row_height_points)
                ws.insert_image(i + 1, cover_col, f"img_{i+1}.jpg", {
                    "image_data": resized_bytes
                })
                inserted += 1
            except Exception as e:
                # skip bad images; leave blank
                pass

        # Optional light throttling to be polite to hosts with many rows
        # if (i % 50) == 0 and i > 0:
        #     time.sleep(0.2)

    workbook.close()
    print(f"Done. Embedded {inserted} of {num_rows} images into:\n  {args.out}")
    print("Open the XLSX and the thumbnails should persist when copying/sharing.")

if __name__ == "__main__":
    main()
