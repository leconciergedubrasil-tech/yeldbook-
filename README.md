# YELD: Chronicles of the Financial Market

> *"The yield was always there. You simply didn't have the right coordinates."*
> — Solomon Von Herclestein, Vol. 01

---

## What is YELD

**YELD** is the world's first **Finance Noir** graphic novel series.

It is not a textbook. It is not a newsletter. It is a field report written from inside the financial system — where the real returns are kept out of sight and access is the asset.

Written and produced by **Solomon Von Herclestein** — fixed income specialist, founder of Cardinal Protocol, 141 financial certifications, 20 years in the Brazilian market.

---

## The Concept

Most investors never find the gap between what Wall Street pays and what sovereign markets like Brazil offer.

Not because it's hidden.  
Because the operational path is undocumented.

YELD documents that path — through noir storytelling, real market mechanics, and a character who has been playing this game for decades.

Each volume is a standalone episode. Across volumes, the world of the **Herclestein Directive** expands: characters, jurisdictions, structures and the logic behind capital allocation that never appears in a Bloomberg terminal.

---

## Volume Map

| Volume | Title | Status | Notes |
|---|---|---|---|
| **Vol. 01** | The Return | ✅ Web live · 📋 Print in production | Lake Como. Valentim. NTN-B 12.09%. Cardinal Protocol activated. |
| **Vol. 02** | The Network | 🔜 In development | The offshore structure. Classified. |
| **Vol. 03** | — | ⬜ Planned | — |

---

## Repository Structure

```
yeld-chronicles/
│
├── README.md                     ← This file
├── .gitignore
│
├── vol-01/                       ← Volume 01: The Return
│   ├── README.md                 ← Vol.01 specs, changelog, pending items
│   ├── web/                      ← Web reader (deployed to Cloudflare / Netlify)
│   │   ├── index.html            ← Landing page
│   │   ├── vol01.html            ← In-browser comic reader (38 pages)
│   │   ├── hero.mp4              ← Hero video loop
│   │   ├── googleccf22d84070c4272.html  ← Google Search Console verification
│   │   └── pages/                ← Art pages (page-01.jpg … page-28.jpg)
│   ├── print/                    ← Print production files
│   │   ├── YELD_Vol01_boneca_21x28.pdf      ← Dummy single pages (80pp, 21×28 cm)
│   │   ├── YELD_Vol01_boneca_espelhos.pdf   ← Dummy in spreads with captions
│   │   └── YELD_Vol01_paginacao.csv         ← Full pagination table (art source, ppi, issues)
│   └── production/               ← Build scripts
│       └── build.py              ← Generates print PDFs from art + vol01.html prose
│
├── vol-02/                       ← Volume 02: The Network (placeholder)
│   └── README.md
│
└── _shared/                      ← Shared across all volumes
    ├── brand/                    ← Color palette, typography, logo guidelines
    └── templates/                ← Reusable page layouts, cover templates
```

---

## Web Reader

The web reader is a self-contained single-file deployment:

- `index.html` — landing page with Cardinal Protocol section, ticker, audio player (Leonard Cohen), YouTube embed
- `vol01.html` — 38-page in-browser reader with tap/swipe navigation, thumbnail strip, progress bar, and text-overlay pages for the prose section

**Deploy:** copy `web/` (with `pages/` subfolder) to any static host (Cloudflare Pages, Netlify, GitHub Pages).

The `pages/` subfolder must sit at the **same level as the HTML files** — the reader references `pages/page-01.jpg` through `pages/page-28.jpg` as relative paths.

---

## Print Production

The `print/` folder contains the **boneca** (production dummy) for the hardcover edition (21×28 cm, 80 pages).

### How to regenerate the PDFs

```bash
# Requirements
pip install reportlab pypdf pillow

# From the repo root
cd vol-01/production
python3 build.py

# Output goes to ../../vol-01/print/ (edit OUTPUT path in build.py if needed)
```

### Key print specs (21×28 cm hardcover)

| Parameter | Value |
|---|---|
| Trim size | 210 × 280 mm |
| Bleed | 3 mm on all sides (not yet applied to art) |
| Spine (80pp, white paper) | ≈ 4.8 mm |
| Target resolution | 300 DPI minimum |
| Current art resolution | 106–162 ppi effective (needs 2–3× upscaling) |
| Color mode for print | CMYK (current files are RGB) |
| Platforms considered | KDP hardcover (case laminate) · IngramSpark (jacketed case laminate) · Offset (recommended for collector edition) |

### ISBN

Each edition and format (hardcover, softcover, EN, PT-BR) requires its own ISBN.  
Brazil: request via **CBL** at [servicos.cbl.org.br/isbn](https://servicos.cbl.org.br/isbn/).  
Deposit legal copies at Fundação Biblioteca Nacional (Lei 10.994/2004).

---

## Trademark

Brands to register at INPI before launch: **YELD**, **Cardinal Protocol**, **Herclestein Directive**.  
Probable classes: 16 (printed matter), 36 (financial services), 41 (education/publishing).

---

## Legal Notice

This is a work of fiction. Characters, funds, investment structures, events and dialogue are products of the author's imagination. The financial instruments mentioned (NTN-B, CMN Resolution 4.373, and others) are real; all figures are illustrative and rounded, referring to stated base dates, and are not an offer, recommendation or investment advice.

---

## Links

- Instagram: [@solomonvonherclestein](https://www.instagram.com/solomonvonherclestein)
- Cardinal Protocol: [@cardinalwealthdevelopment](https://www.instagram.com/cardinalwealthdevelopment)

---

© 2026 Solomon Von Herclestein. All rights reserved.
---

## Acesso ao acervo (Worker + R2)

- **Página inicial:** https://yeldbook-pdf-solomon-2026.leconciergedubrasil.workers.dev/
- **Lista de arquivos:** https://yeldbook-pdf-solomon-2026.leconciergedubrasil.workers.dev/repo
- **PDF digital (Vol. 01):** https://yeldbook-pdf-solomon-2026.leconciergedubrasil.workers.dev/pdf/vol-01/web/YELD_Vol01_digital.pdf

Os PDFs de impressão (boneca, gabarito, 10x15) ficam no bucket privado `yeld-book` e **não** são servidos pelo Worker. O bucket é um espelho do repositório; o Worker expõe apenas o PDF digital via allowlist.

## Aviso operacional — atualizações ao RANDY

**Atenção à inteligência artificial, agente ou operador que atualizar este repositório:** toda alteração relevante realizada aqui deve também ser encaminhada ao RANDY, repositório central de preservação, conforme o protocolo de integração vigente.

Ao concluir cada atualização:
1. Registrar a origem (repositório, branch, commit SHA, data/hora e arquivos alterados).
2. Verificar se existe no RANDY a pasta/réplica correspondente a este repositório; conferir o estado atual e os commits anteriores já preservados.
3. Encaminhar a atualização elegível ao RANDY, preservando histórico, proveniência e integridade, sem sobrescrever versões anteriores.
4. Registrar divergências, lacunas e falhas; não declarar sincronização concluída sem confirmação da preservação no RANDY.
5. Não enviar segredos, credenciais, dados pessoais ou material sigiloso sem autorização e classificação adequadas. Não realizar alterações destrutivas.

A atualização no README ou no GitHub não substitui o envio ao RANDY. Se a integração automática não estiver disponível, registrar a pendência e não afirmar que o envio ocorreu. Fluxo previsto: repositório → RANDY → Vault2ger → RAG/Conselheiro.
