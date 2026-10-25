# Templates — Reusable Across Volumes

## Available Templates

*(Add files here as the series matures)*

| Template | Format | Description |
|---|---|---|
| `cover-wrap-21x28.pdf` | PDF | Cover wrap template (front + spine + back) for 21×28 cm hardcover. Spine width adjusts by page count. |
| `page-single-21x28.pdf` | PDF | Single interior page template with bleed guides (3 mm) |
| `spread-42x28.pdf` | PDF | Double-page spread template with bleed and gutter safe zone |
| `build.py` | Python | Base print-dummy build script (copy to each vol's `production/` and customise) |

## How to Start a New Volume

1. Copy `vol-01/` to `vol-XX/`
2. Clear `web/pages/` — add new art
3. Update `web/index.html` and `web/vol01.html` with new content
4. Update `vol-XX/production/build.py` — change `ART`, `TOTAL`, `NOTES`, `LABELS` and `LABLES`
5. Run `python3 build.py --debug` to generate print dummy
6. Fill in `vol-XX/README.md`
7. Request new ISBN (CBL) for the new volume

## Page Count Targets by Volume

| Volume | Target pp. | Spine (white paper) |
|---|---|---|
| Vol. 01 | 80 | ≈ 4.8 mm |
| Vol. 02+ | 80–96 | 4.8–5.8 mm |

Offset printing: aim for **multiples of 16 pages** (signature efficiency).  
POD (KDP / IngramSpark): any even number above the platform minimum.
