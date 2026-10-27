#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YELD Vol.01 — Gabarito de capa v2
Baseado no gabarito oficial da gráfica: 20,5 x 27,5 cm
Canvas: 425,01 x 280,00 mm (bleed + capa + lombada + contracapa + bleed)
PDF/X-1a compliant structure (guides only — arte a sobrepor)
"""
import os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from PIL import Image as PILImage

# ── fonts ──────────────────────────────────────────────────────────────
FD = '/usr/share/fonts/truetype/liberation/'
DJ = '/usr/share/fonts/truetype/dejavu/'
for nm, f in [('Serif','LiberationSerif-Regular.ttf'),
              ('Serif-B','LiberationSerif-Bold.ttf'),
              ('Serif-I','LiberationSerif-Italic.ttf'),
              ('Sans','LiberationSans-Regular.ttf'),
              ('Sans-B','LiberationSans-Bold.ttf'),
              ('Mono', DJ+'DejaVuSansMono.ttf')]:
    pdfmetrics.registerFont(TTFont(nm, (FD if not f.startswith('/') else '')+f))

# ── GABARITO SPECS (confirmed from 20,5x27,5cm_malevel_vertical_frente.pdf) ──
BLEED  = 2.5    # mm — sangria (0,25cm)
SAFE   = 5.0    # mm — margem de segurança (0,5cm)
VINCO  = 7.0    # mm — margem de vinco (0,7cm) — faixa sem texto perto da lombada
W_PAGE = 205.0  # mm — largura de página (20,5cm)
H_PAGE = 275.0  # mm — altura de página (27,5cm)
SPINE  = 10.0   # mm — lombada placeholder (confirmar com gráfica no ato da compra)

W = (BLEED + W_PAGE + SPINE + W_PAGE + BLEED) * mm   # 425.0 mm
H = (BLEED + H_PAGE + BLEED) * mm                     # 280.0 mm

# x-origins in mm
X_BL  = 0
X_TB  = BLEED                          # trim back left
X_VL  = BLEED + W_PAGE - VINCO        # vinco left edge
X_SL  = BLEED + W_PAGE                # spine left
X_SR  = BLEED + W_PAGE + SPINE        # spine right
X_VR  = BLEED + W_PAGE + SPINE + VINCO# vinco right edge
X_TF  = BLEED + W_PAGE + SPINE        # trim front left
X_BR  = BLEED + W_PAGE + SPINE + W_PAGE + BLEED

Y_BB  = 0
Y_TB  = BLEED
Y_TT  = BLEED + H_PAGE
Y_BT  = BLEED + H_PAGE + BLEED

# colours
BG    = HexColor('#090909')
GOLD  = HexColor('#C9A84C')
CREAM = HexColor('#E0DDD5')
GREY  = Color(.5,.5,.5)
DGREY = Color(.18,.18,.18)
AMBER = HexColor('#F2A61A')
# guide colours (match gráfica conventions)
C_BLEED = Color(.85,.10,.10)   # red  — sangria
C_TRIM  = Color(.10,.55,.10)   # green — corte
C_SAFE  = Color(.90,.60,.00)   # yellow — segurança
C_VINCO = Color(.55,.55,.55)   # grey — vinco
C_SPINE = HexColor('#E07820')  # orange — lombada

ART = '/home/claude/boneca/art/'

def S(n, **k):
    d = dict(fontName='Serif', fontSize=9, leading=14,
             textColor=CREAM, alignment=TA_LEFT)
    d.update(k); return ParagraphStyle(n, **d)

def put(c, txt, style, x_mm, y_mm, w_mm):
    p = Paragraph(txt, style)
    p.wrap(w_mm*mm, 9999)
    p.drawOn(c, x_mm*mm, y_mm*mm - p.height)
    return p.height / mm

def clip_rect(c, x_mm, y_mm, w_mm, h_mm):
    p = c.beginPath()
    p.rect(x_mm*mm, y_mm*mm, w_mm*mm, h_mm*mm)
    c.clipPath(p, stroke=0, fill=0)

# ══════════════════════════════════════════════════════════════════════
# PAGE 1 — CAPA COMPLETA (contracapa + lombada + frente)
# ══════════════════════════════════════════════════════════════════════
def page_cover(c):
    c.setFillColor(BG); c.rect(0, 0, W, H, stroke=0, fill=1)

    # ── FRENTE — arte A01 ────────────────────────────────────────────
    im = PILImage.open(f'{ART}A01.jpg'); iw, ih = im.size
    # full bleed: X_TF..X_BR, Y_BB..Y_BT
    fx, fy = X_TF*mm, 0; fw, fh = (W_PAGE+BLEED)*mm, H
    sc = min(fw/iw, fh/ih); dw, dh = iw*sc, ih*sc
    dx = fx+(fw-dw)/2; dy = fy+(fh-dh)/2
    c.saveState(); clip_rect(c, X_TF, 0, W_PAGE+BLEED, H/mm)
    c.drawImage(ImageReader(f'{ART}A01.jpg'), dx, dy, dw, dh)
    c.restoreState()

    # ── CONTRACAPA — conteúdo ────────────────────────────────────────
    bx, by = X_TB*mm, Y_TB*mm; bw, bh = W_PAGE*mm, H_PAGE*mm

    # gradiente fundo
    for i in range(40):
        a = i/39
        c.setFillColor(Color(.035+.012*a,.035+.008*a,.035+.006*a))
        c.rect(bx, by+bh*(i/40), bw, bh/40+.3, stroke=0, fill=1)

    c.setFont('Serif-B', 10); c.setFillColor(GOLD)
    c.drawCentredString(bx+bw/2, by+bh-14*mm, 'Y E L D')
    c.setFont('Serif-I', 7.5); c.setFillColor(GREY)
    c.drawCentredString(bx+bw/2, by+bh-19*mm,
        'Chronicles of the Financial Market  ·  Vol. 01')
    c.setStrokeColor(GOLD); c.setLineWidth(0.5)
    c.line(bx+22*mm, by+bh-22.5*mm, bx+bw-22*mm, by+bh-22.5*mm)

    # epígrafe
    h1 = put(c,
        '\u201cThe yield was always there.<br/>You simply didn\u2019t have<br/>'
        'the right coordinates.\u201d',
        S('ep', fontName='Serif-I', fontSize=11, leading=17,
          alignment=TA_CENTER, textColor=CREAM),
        X_TB+16, Y_TB+H_PAGE-30, W_PAGE-32)

    c.setStrokeColor(DGREY); c.setLineWidth(0.3)
    c.line(bx+28*mm, by+bh-31*mm-h1*mm,
           bx+bw-28*mm, by+bh-31*mm-h1*mm)

    put(c,
        '[BLURB — 3 a 5 linhas. Preencher antes da impressão. '
        'Ex.: "The first Finance Noir graphic novel. '
        'São Paulo, 2049. A meeting at Passalacqua. '
        'A gap between 4.25% and 12.09%. '
        'And a man who knows exactly how to cross it."]',
        S('bl', fontSize=7.5, leading=11.5, textColor=GREY),
        X_TB+14, Y_TB+H_PAGE-35-h1, W_PAGE-28)

    c.setStrokeColor(DGREY); c.setLineWidth(0.3)
    c.line(bx+20*mm, by+54*mm, bx+bw-20*mm, by+54*mm)

    put(c,
        '<b>Solomon Von Herclestein</b> é banqueiro privado, analista '
        'macroeconômico e fundador do Cardinal Protocol. '
        '141 certificações financeiras. 20 anos no mercado brasileiro de renda fixa.',
        S('bio', fontSize=7, leading=11),
        X_TB+14, Y_TB+50, W_PAGE-28)

    # QR placeholder
    qx = X_TB+13; qy = Y_TB+17; qs = 18
    c.setStrokeColor(GOLD); c.setLineWidth(0.4); c.setDash(2,2)
    c.rect(qx*mm, qy*mm, qs*mm, qs*mm, stroke=1, fill=0); c.setDash()
    c.setFont('Sans', 4.5); c.setFillColor(GREY)
    c.drawCentredString((qx+qs/2)*mm, (qy-4)*mm, '[QR — yeldchronicles.com]')

    # ISBN placeholder
    ix = X_TB+W_PAGE-46; iy = Y_TB+14
    c.setStrokeColor(GREY); c.setLineWidth(0.3)
    c.rect(ix*mm, iy*mm, 39*mm, 17*mm, stroke=1, fill=0)
    c.setFont('Sans', 5.5); c.setFillColor(GREY)
    c.drawCentredString((ix+19.5)*mm, (iy+11)*mm, '[CÓDIGO DE BARRAS]')
    c.drawCentredString((ix+19.5)*mm, (iy+6)*mm,  'ISBN 978-…')
    c.drawCentredString((ix+19.5)*mm, (iy+2)*mm,  '[solicitar à CBL]')

    c.setFont('Sans', 5.5); c.setFillColor(GREY)
    c.drawCentredString(bx+bw/2, by+8*mm,
        '© 2026 Solomon Von Herclestein  ·  All rights reserved')

    # ── LOMBADA ──────────────────────────────────────────────────────
    sx = X_SL*mm; sw = SPINE*mm
    c.setFillColor(BG); c.rect(sx, 0, sw, H, stroke=0, fill=1)
    c.saveState(); c.translate(sx+sw/2, H/2); c.rotate(90)
    c.setFont('Sans-B', 4); c.setFillColor(GOLD)
    c.drawCentredString(0, 1.0*mm, 'YELD  Vol. 01')
    c.setFont('Sans', 3); c.setFillColor(GREY)
    c.drawCentredString(0, -2.0*mm, 'S. Von Herclestein')
    c.restoreStore = c.restoreState
    c.restoreState()
    c.saveState(); c.translate(sx+sw/2, Y_TB*mm+7*mm); c.rotate(90)
    c.setFont('Sans', 2.8); c.setFillColor(AMBER)
    c.drawCentredString(0, 0, '⚠ confirmar lombada com gráfica'); c.restoreState()

    # ════════════════════════════════════════════════════════════════
    # GUIAS — seguindo convenção do gabarito da gráfica
    # ════════════════════════════════════════════════════════════════
    def hln(y, col, lw=0.4, dash=None):
        c.setStrokeColor(col); c.setLineWidth(lw)
        c.setDash(*(dash or [])) if dash else c.setDash()
        c.line(0, y*mm, W, y*mm)
    def vln(x, col, lw=0.4, dash=None):
        c.setStrokeColor(col); c.setLineWidth(lw)
        c.setDash(*(dash or [])) if dash else c.setDash()
        c.line(x*mm, 0, x*mm, H)

    # Sangria (vermelho)
    for y in (Y_BB, Y_BT): hln(y, C_BLEED, 0.6)
    for x in (X_BL, X_BR): vln(x, C_BLEED, 0.6)

    # Linha de Corte / Trim (verde)
    for y in (Y_TB, Y_TT): hln(y, C_TRIM)
    for x in (X_TB, X_SL, X_SR, X_TF+W_PAGE): vln(x, C_TRIM)

    # Vinco — score line (cinza, tracejado)
    c.setDash(6, 3)
    for x in (X_VL, X_VR): vln(x, C_VINCO, 0.5, dash=None)
    c.setDash()

    # Segurança (amarelo, tracejado)
    c.setDash(4, 3)
    for rx, ry, rw, rh in [
        (X_TF+SAFE,  Y_TB+SAFE,  W_PAGE-SAFE*2, H_PAGE-SAFE*2),
        (X_TB+SAFE,  Y_TB+SAFE,  W_PAGE-SAFE*2, H_PAGE-SAFE*2),
    ]:
        c.setStrokeColor(C_SAFE); c.setLineWidth(0.3)
        c.rect(rx*mm, ry*mm, rw*mm, rh*mm, stroke=1, fill=0)
    c.setDash()

    # Lombada highlight (laranja, como no gabarito)
    c.setFillColor(Color(0.88, 0.47, 0.13, 0.15))
    c.rect(X_SL*mm, 0, SPINE*mm, H, stroke=0, fill=1)
    vln(X_SL, C_SPINE, 0.7); vln(X_SR, C_SPINE, 0.7)

    # ── Rótulos de área ──────────────────────────────────────────────
    c.setFont('Sans-B', 7)
    for txt, xc, yc, col in [
        ('CONTRACAPA', (X_TB+W_PAGE/2)*mm, (Y_TT-8)*mm,  GOLD),
        ('LOMBADA',    (X_SL+SPINE/2)*mm,  (Y_TT-8)*mm,  AMBER),
        ('CAPA',       (X_TF+W_PAGE/2)*mm, (Y_TT-8)*mm,  GOLD),
    ]:
        c.setFillColor(col); c.drawCentredString(xc, yc, txt)

    # ── Dimensões anotadas ───────────────────────────────────────────
    c.setFont('Mono', 5); c.setFillColor(GREY)
    for txt, xc, yc in [
        (f'← {W_PAGE:.0f} mm (20,5cm) →', (X_TB+W_PAGE/2)*mm,  (Y_BB+1.5)*mm),
        (f'←{SPINE:.0f}mm→',              (X_SL+SPINE/2)*mm,   (Y_BB+1.5)*mm),
        (f'← {W_PAGE:.0f} mm (20,5cm) →', (X_TF+W_PAGE/2)*mm,  (Y_BB+1.5)*mm),
        (f'Total: {W/mm:.1f} × {H/mm:.0f} mm', W/2,            (Y_BT-1.8)*mm),
        (f'↑ {H_PAGE:.0f}mm (27,5cm)',    (X_BR-1)*mm,          H/2),
    ]:
        c.drawCentredString(xc, yc, txt)

    # ── Legenda das guias ─────────────────────────────────────────────
    lx = X_TB+3; ly = Y_TB+2
    for col, txt in [
        (C_BLEED, '─ Sangria 0,25cm  (arte ultrapassa esta linha)'),
        (C_TRIM,  '─ Linha de corte  (tamanho final impresso)'),
        (C_SAFE,  '- Segurança 0,5cm (texto deve ficar dentro)'),
        (C_VINCO, '- Vinco 0,7cm     (sem texto nesta faixa)'),
    ]:
        c.setFont('Sans', 4.8); c.setFillColor(col)
        c.drawString(lx*mm, ly*mm, txt); ly += 4.8

    # ── Ficha técnica ────────────────────────────────────────────────
    c.setFont('Mono', 4.5)
    specs = [
        'YELD Vol.01  ·  Gabarito Capa  ·  20,5×27,5cm  ·  v2 (baseado no gabarito oficial da gráfica)',
        'Capa: Couché fosco 300g/m² (ou 350g)  ·  Laminação fosca + verniz UV no logotipo',
        f'Miolo: Couché fosco 150g/m²  ·  54 pp  ·  Lombada placeholder: {SPINE}mm  ·  CONFIRMAR com gráfica',
        'Sangria: 2,5mm  ·  Segurança: 5mm  ·  Vinco: 7mm  ·  300 DPI  ·  CMYK  ·  PDF/X-1a',
        'Preto rico: C40 M30 Y30 K100  ·  Verde neon: Pantone 802C (fora do gamut CMYK)',
    ]
    ys = (Y_TB+1)*mm
    for s in reversed(specs):
        c.setFillColor(AMBER if 'CONFIRMAR' in s else DGREY)
        c.drawRightString((X_TB+W_PAGE-3)*mm, ys, s); ys += 4.8*mm


# ══════════════════════════════════════════════════════════════════════
# PAGE 2 — MIOLO FRENTE (recto)
# ══════════════════════════════════════════════════════════════════════
def page_miolo_frente(c):
    W2 = (BLEED + W_PAGE + BLEED) * mm
    H2 = (BLEED + H_PAGE + BLEED) * mm
    c.setFillColor(Color(.97,.97,.97)); c.rect(0,0,W2,H2,stroke=0,fill=1)

    def hln2(y,col,lw=0.4,dash=None):
        c.setStrokeColor(col);c.setLineWidth(lw)
        c.setDash(*(dash or [])) if dash else c.setDash()
        c.line(0,y*mm,W2,y*mm)
    def vln2(x,col,lw=0.4,dash=None):
        c.setStrokeColor(col);c.setLineWidth(lw)
        c.setDash(*(dash or [])) if dash else c.setDash()
        c.line(x*mm,0,x*mm,H2)

    for y in (0,H_PAGE+2*BLEED): hln2(y,C_BLEED,0.6)
    for x in (0,W_PAGE+2*BLEED): vln2(x,C_BLEED,0.6)
    for y in (BLEED,BLEED+H_PAGE): hln2(y,C_TRIM)
    for x in (BLEED,BLEED+W_PAGE): vln2(x,C_TRIM)
    c.setDash(4,3)
    c.setStrokeColor(C_SAFE); c.setLineWidth(0.3)
    c.rect((BLEED+SAFE)*mm,(BLEED+SAFE)*mm,(W_PAGE-SAFE*2)*mm,(H_PAGE-SAFE*2)*mm,stroke=1,fill=0)
    c.setDash()

    c.setFont('Sans-B',8); c.setFillColor(Color(.4,.4,.4))
    c.drawCentredString(W2/2,(BLEED+H_PAGE/2+10)*mm,'MIOLO — FRENTE (RECTO)')
    c.setFont('Sans',6); c.setFillColor(Color(.6,.6,.6))
    c.drawCentredString(W2/2,(BLEED+H_PAGE/2-2)*mm,f'{W_PAGE:.0f} × {H_PAGE:.0f} mm  (20,5 × 27,5 cm)')
    c.drawCentredString(W2/2,(BLEED+H_PAGE/2-9)*mm,'Sangria: 2,5mm  ·  Segurança: 5mm')

    c.setFont('Mono',5); c.setFillColor(C_BLEED)
    c.drawString((BLEED+2)*mm,(BLEED+3)*mm,f'Sangria 2,5mm (0,25cm)')
    c.setFillColor(C_TRIM)
    c.drawString((BLEED+2)*mm,(BLEED+8)*mm,f'Linha de Corte — Corte Final')
    c.setFillColor(C_SAFE)
    c.drawString((BLEED+2)*mm,(BLEED+13)*mm,f'Segurança 5mm (0,5cm)')

    c.setFont('Sans-B',7); c.setFillColor(Color(.65,.65,.65))
    c.drawString((BLEED+2)*mm,(BLEED+H_PAGE-8)*mm,'1')


# ══════════════════════════════════════════════════════════════════════
# PAGE 3 — MIOLO VERSO
# ══════════════════════════════════════════════════════════════════════
def page_miolo_verso(c):
    W2 = (BLEED + W_PAGE + BLEED) * mm
    H2 = (BLEED + H_PAGE + BLEED) * mm
    c.setFillColor(Color(.97,.97,.97)); c.rect(0,0,W2,H2,stroke=0,fill=1)

    def hln2(y,col,lw=0.4,dash=None):
        c.setStrokeColor(col);c.setLineWidth(lw)
        c.setDash(*(dash or [])) if dash else c.setDash()
        c.line(0,y*mm,W2,y*mm)
    def vln2(x,col,lw=0.4,dash=None):
        c.setStrokeColor(col);c.setLineWidth(lw)
        c.setDash(*(dash or [])) if dash else c.setDash()
        c.line(x*mm,0,x*mm,H2)

    for y in (0,H_PAGE+2*BLEED): hln2(y,C_BLEED,0.6)
    for x in (0,W_PAGE+2*BLEED): vln2(x,C_BLEED,0.6)
    for y in (BLEED,BLEED+H_PAGE): hln2(y,C_TRIM)
    for x in (BLEED,BLEED+W_PAGE): vln2(x,C_TRIM)
    c.setDash(4,3)
    c.setStrokeColor(C_SAFE); c.setLineWidth(0.3)
    c.rect((BLEED+SAFE)*mm,(BLEED+SAFE)*mm,(W_PAGE-SAFE*2)*mm,(H_PAGE-SAFE*2)*mm,stroke=1,fill=0)
    c.setDash()

    c.setFont('Sans-B',8); c.setFillColor(Color(.4,.4,.4))
    c.drawCentredString(W2/2,(BLEED+H_PAGE/2+10)*mm,'MIOLO — VERSO')
    c.setFont('Sans',6); c.setFillColor(Color(.6,.6,.6))
    c.drawCentredString(W2/2,(BLEED+H_PAGE/2-2)*mm,f'{W_PAGE:.0f} × {H_PAGE:.0f} mm  (20,5 × 27,5 cm)')
    c.drawCentredString(W2/2,(BLEED+H_PAGE/2-9)*mm,'Sangria: 2,5mm  ·  Segurança: 5mm')

    c.setFont('Sans-B',7); c.setFillColor(Color(.65,.65,.65))
    c.drawString((BLEED+2)*mm,(BLEED+H_PAGE-8)*mm,'2')


# ══════════════════════════════════════════════════════════════════════
# BUILD
# ══════════════════════════════════════════════════════════════════════
if __name__ == '__main__':
    out = '/mnt/user-data/outputs/YELD_Vol01_gabarito_capa_v2.pdf'
    # Page 1: cover wrap (425 x 280mm)
    c = canvas.Canvas(out, pagesize=(W, H))
    c.setTitle('YELD Vol.01 — Gabarito Capa v2  ·  20,5×27,5cm')
    c.setAuthor('Solomon Von Herclestein')
    page_cover(c); c.showPage()

    # Pages 2-3: miolo frente/verso (210 x 280mm each = bleed+page+bleed)
    W2 = (BLEED+W_PAGE+BLEED)*mm; H2 = (BLEED+H_PAGE+BLEED)*mm
    c._pagesize = (W2, H2)
    page_miolo_frente(c); c.showPage()
    page_miolo_verso(c);  c.showPage()
    c.save()
    print(f'✓  {out}')
    print(f'   p1 (capa): {W/mm:.2f} × {H/mm:.2f} mm')
    print(f'   p2-3 (miolo): {W2/mm:.2f} × {H2/mm:.2f} mm')
