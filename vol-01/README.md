# Vol. 01 — The Return

> *"The silence is deafening."*

## Summary

Solomon Von Herclestein returns from Europe. A month at Passalacqua (Lake Como, Italy), waiting for a client. He calls Valentim. Brazilian sovereign bonds paying 12.09% per year. The Cardinal Protocol is activated.

**38 pages in the web reader** (28 art pages + 10 prose/text pages).  
**80 pages in the print dummy** (art + prose + Field Guide + Dossier + Gallery).

---

## Web Reader — File Map

| File | Role |
|---|---|
| `web/index.html` | Landing page (Cardinal Protocol, ticker, audio, contact) |
| `web/vol01.html` | In-browser reader — 38 pages |
| `web/hero.mp4` | Hero video loop (720×1280, H.264, 20 s, 12 fps) |
| `web/pages/page-01…28.jpg` | Art pages (28 files) |

**Note:** pages 29–38 in the reader are rendered as HTML text overlays (not image files). The prose text lives inside `vol01.html` in the `TEXT_PAGES` constant.

---

## Print Dummy — Pagination (80 pp.)

| Pages | Section | Content | Status |
|---|---|---|---|
| 1–4 | Pre-textuais | Half-title, blank, title page, copyright + fiction notice | 🟡 Draft (legal review needed) |
| 5–40 | Quadrinho | Art pages A02–A26 (9 spreads + singles + 3 parity fillers) | 🔴 Art needs upscaling |
| 41–46 | Prosa | "What I was thinking while it happened" — prose from vol01.html | 🟡 Needs EN review |
| 47–49 | Glossário | Glossary spread (art A27) | 🔴 Has errors (see below) |
| 50–58 | Field Guide | 8 educational pages: NTN-B mechanics, FX risk, CMN 4373, risks | ⬜ To produce |
| 59–62 | Dossiê | Character profiles: Solomon, Valentim, Passalacqua, Torre Raphaella | ⬜ To produce |
| 63–74 | Galeria | 12 full-page clean art pages (no lettering) | ⬜ To produce |
| 75–80 | Pós-textuais | Author's note (A38), about the author, Vol.2 teaser, QRs, colophon | 🟡 Partial |

---

## Known Issues — Art (pages.rar)

All issues were identified during the print dummy review. They apply to the files in `web/pages/`.

| Art file | Page in dummy | Issue | Action |
|---|---|---|---|
| `page-01.jpg` | Cover | Used only for cover (not in interior). Needs spine + back cover. | Produce full cover wrap |
| `page-02.jpg` (p. 5) | Manifesto | States "not education / not entertainment / **this is documentation**", "the character exists", "numbers are verified". Contradicts fiction notice. | Rewrite text |
| `page-04.jpg` (p. 7) | Credentials | UNODC, Interpol, ANBIMA, ANCORD logos + "VERIFICATION OK". Institutional emblems imply endorsement. | Replace with text list or fictional badges |
| `page-08.jpg` (p. 12) | São Paulo | "Sao Paulo, 2049" (missing tilde; year ≠ story year). Text baked into image. | Correct in re-lettering pass |
| `page-09.jpg` (p. 14–15) | Torre Raphaella | Ratio 1.86:1 — wider than 3:2 spread (42×28 cm). Side strips appear. | Recompose to 3:2 or accept strips |
| `page-14.jpg` (p. 22–23) | Shadow Capital | Ratio 1.78:1 — same issue. | Recompose or accept strips |
| `page-16.jpg` (p. 27) | Compliance | CVM + BACEN seals + "COMPLIANCE: VERIFIED/GREEN". Regulatory emblems suggest official endorsement. | Replace with fictional seals; keep only with unambiguous fiction notice |
| `page-17.jpg` (p. 28) | Tier / price | "TIER 1: $297" baked into art. Will date quickly. | Remove or parameterize |
| `page-18.jpg` (p. 29) | Passalacqua | Gemini ✦ watermark bottom-right corner. | Regenerate clean |
| `page-19.jpg` (p. 30) | Dialogue | Gemini ✦ watermark. | Regenerate clean |
| `page-20.jpg` (p. 31) | Brazil! | "100% fixed income in 8 years" (at 12.09% a.a. = ~149% gross). Gemini ✦ watermark. | Reword to "fixed real rate + inflation" + illustrative note; regenerate clean |
| `page-21.jpg` (p. 32) | Pipe | **Portuguese text baked in** ("PÁGINA 6", "Esse olhar... de assassino", "Acende") in an English edition. Gemini ✦ watermark. | Re-letter in English; audit all pages for PT text remnants |
| `page-22.jpg` (p. 33) | Mesa no lago | Gemini ✦ watermark. | Regenerate clean |
| `page-23.jpg` (p. 34) | YouTubers | Gemini ✦ watermark. | Regenerate clean |
| `page-24.jpg` (p. 35) | Handshake | Gemini ✦ watermark. | Regenerate clean |
| `page-25.jpg` (p. 38) | Execution confirmed | Typo: "Stablized" baked in art. | Fix in re-lettering pass |
| `page-27.jpg` (p. 48–49) | Glossary | "priod" typo; "Risk-Premium" duplicated; missing: FX (BRL/USD), duration, mark-to-market, taxation. | Fix text in re-lettering pass |
| `page-38.jpg` (p. 75) | Author's Note | States "documents real operational structures", "Cardinal Protocol exists", "methods are legal and auditable", "COMPLIANCE: GREEN ✓". | Rewrite to align with fiction notice |

**All 28 art pages are 120 ppi (declared) and cropped from 2400×1350 white canvases.**  
Effective print resolution at 21×28 cm: **106–162 ppi**. Target is 300 ppi.  
Required upscaling factor: **1.9× – 2.8×** per page.

---

## Known Issues — Prose Text (vol01.html, pp. 41–46)

The prose text used in the print dummy is the version inside `vol01.html` (`TEXT_PAGES` constant, pages 29–34). The older JPG versions (page-29…37 from `pages.rar`) were discarded — they contain passages removed from the canonical version.

Remaining items for the vol01.html prose:

- Native English review (translation artifacts present)
- Verify Passalacqua details (Churchill / Napoleon suite claim)
- "Royal family in RJ still gets money… more than 500 years of income" — historically incorrect (monarchy ended 1889)
- Templars: "13 ships sailed… 3 arrived" — needs source or explicit fictionalization
- Decide on tone of some passages before print lock

---

## Known Issues — Web Reader (index.html + vol01.html)

| Issue | File | Fix |
|---|---|---|
| 5 dead links (`href="#"`) in contact section | index.html | Add real URLs |
| Instagram handle inconsistency: `@cardinalwealthdevelopment` vs `@solomonvonherclestein` | index.html / vol01.html | Align to one handle |
| No `og:image` or `canonical` tag → no image preview on WhatsApp/LinkedIn | index.html | Add both |
| `hero.mp4` is vertical (720×1280) used as desktop background → crops badly | index.html | Re-export horizontal or use CSS object-position |
| Tap zones (prev/next) cover 80% of screen on text pages — links unclickable | vol01.html | Reduce tap zone height for text pages |
| `user-scalable=no` blocks zoom (accessibility) | vol01.html | Remove or use `minimum-scale=1` |
| No image load fallback: failed JPG = blank white page | vol01.html | Add `onerror` handler |
| `alt` always reads "Page 1" regardless of current page | vol01.html | Set `alt` dynamically |
| Leonard Cohen audio — confirm track is an official licensed upload on YouTube | both | Legal check |
| Copyright footer says © 2025, site header says Est. 2025 | index.html | Update to 2026 |
| Title inconsistency: "Chronicles of the Financial Market" (cover art) vs "Chronicles of **Financial Markets**" (site/schema) | both | Fix to one canonical title |

---

## Print Specs Summary

| Parameter | Value |
|---|---|
| Format | 210 × 280 mm (21 × 28 cm) |
| Total pages | 80 (even number ✓) |
| Spine width (80pp white paper) | ≈ 4.8 mm |
| Bleed | 3 mm — **not yet applied to art files** |
| Color mode | RGB (current) → must convert to CMYK for print |
| Min resolution | 300 DPI (current art: 106–162 ppi effective) |
| Font licensing | All web fonts (Playfair Display, EB Garamond, Courier Prime) are Google Fonts (OFL) — confirm commercial print license |
| Platforms | KDP hardcover (case laminate, no dust jacket) · IngramSpark (jacketed case laminate available) · Offset recommended for collector edition |

---

## Regenerating the Print PDFs

```bash
# Dependencies
pip install reportlab pypdf pillow

# Run from this folder
cd vol-01/production
python3 build.py

# Debug mode (verbose output)
python3 build.py --debug
```

Output files write to `../print/`.  
Art source: `../web/pages/page-01…28.jpg`.  
Prose source: `../web/vol01.html` (TEXT_PAGES constant parsed at build time).

---

## Changelog

| Date | Change |
|---|---|
| 2026-10 | Initial web deployment (Cloudflare + Netlify) |
| 2026-10 | Print dummy v1 generated (80pp, 21×28 cm) |
| 2026-10 | Full art and text audit completed; issues logged above |
