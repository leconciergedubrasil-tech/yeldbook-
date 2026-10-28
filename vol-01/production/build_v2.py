#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YELD Vol.01 — boneca 21x28 cm  (build v2)
Formato: livro-revista / graphic novel puro.
Sem prosa, sem Field Guide, sem Dossiê, sem Galeria.
"""
import csv, json, re, sys, os
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.colors import Color
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from PIL import Image as PILImage

DEBUG = '--debug' in sys.argv
def log(*a):
    if DEBUG: print('[debug]', *a)

# ── fonts ──────────────────────────────────────────────────────────────
FD = '/usr/share/fonts/truetype/liberation/'
DJ = '/usr/share/fonts/truetype/dejavu/'
for name, f in [
    ('Serif',    'LiberationSerif-Regular.ttf'),
    ('Serif-B',  'LiberationSerif-Bold.ttf'),
    ('Serif-I',  'LiberationSerif-Italic.ttf'),
    ('Serif-BI', 'LiberationSerif-BoldItalic.ttf'),
    ('Sans',     'LiberationSans-Regular.ttf'),
    ('Sans-B',   'LiberationSans-Bold.ttf'),
    ('Mono',     DJ + 'DejaVuSansMono.ttf'),
    ('Mono-B',   DJ + 'DejaVuSansMono-Bold.ttf'),
]:
    pdfmetrics.registerFont(TTFont(name, (FD if not f.startswith('/') else '') + f))
pdfmetrics.registerFontFamily('Serif', normal='Serif', bold='Serif-B',
                               italic='Serif-I', boldItalic='Serif-BI')

# ── constants ──────────────────────────────────────────────────────────
# Gabarito gráfica: canvas = trim + sangria
W_TRIM, H_TRIM = 20.5 * cm, 27.5 * cm   # 205 x 275 mm
BLEED_MM = 0.25 * cm                      # 2,5 mm sangria
SAFE_MM  = 0.5  * cm                      # 5,0 mm safe zone
PW = W_TRIM + 2 * BLEED_MM               # 210 mm canvas
PH = H_TRIM + 2 * BLEED_MM               # 280 mm canvas
SLUG_H   = 0.0 * cm   # no slug bar — guides overlaid instead
STRIP    = 3.2 * cm       # caption strip in spreads PDF

# ── production guides (trim + safe zone) ──────────────────────────
_GRN  = Color(.1, .70, .30)    # trim / corte
_RED  = Color(.85, .15, .15)   # safe zone
_LBLU = Color(.2, .4, .85)     # sangria label
def draw_guides(c):
    """Overlay trim mark and safe zone on every page — matches gráfica gabarito."""
    # trim line (green) — corte final
    c.setStrokeColor(_GRN); c.setLineWidth(0.35); c.setDash(4, 3)
    c.rect(BLEED_MM, BLEED_MM, W_TRIM, H_TRIM, stroke=1, fill=0)
    # safe zone (red) — 5mm inside trim
    c.setStrokeColor(_RED); c.setLineWidth(0.25); c.setDash(3, 4)
    c.rect(BLEED_MM + SAFE_MM, BLEED_MM + SAFE_MM,
           W_TRIM - 2*SAFE_MM, H_TRIM - 2*SAFE_MM, stroke=1, fill=0)
    c.setDash()
    # corner tick marks (crop marks style)
    TL = 0.4 * cm  # tick length
    c.setStrokeColor(_GRN); c.setLineWidth(0.3)
    for x in (BLEED_MM, BLEED_MM + W_TRIM):
        for y in (BLEED_MM, BLEED_MM + H_TRIM):
            # horizontal tick
            dx = -TL if x == BLEED_MM else TL
            c.line(x, y, x - dx, y)
            # vertical tick
            dy = -TL if y == BLEED_MM else TL
            c.line(x, y, x, y - dy)
    # folio (page number) — bottom centre, inside safe zone
    n = c._pageNumber
    c.setFont('Sans', 5); c.setFillColor(Color(.4, .4, .4))
    c.drawCentredString(PW/2, BLEED_MM + 0.3*cm, str(n))


BG     = Color(0.035, 0.035, 0.035)
CREAM  = Color(0.88,  0.86,  0.80)
GOLD   = Color(0.788, 0.659, 0.298)
GREEN  = Color(0.0,   0.80,  0.42)
GREY   = Color(0.5,   0.5,   0.5)
DGREY  = Color(0.2,   0.2,   0.2)
RED    = Color(0.86,  0.25,  0.22)
AMBER  = Color(0.95,  0.65,  0.15)
OKG    = Color(0.25,  0.75,  0.35)
WHITE  = Color(1, 1, 1)

ART  = '/home/claude/boneca/art/'
META = {}
for n in list(range(1, 29)) + [38]:
    path = f'{ART}A{n:02d}.jpg'
    if os.path.exists(path):
        w, h = PILImage.open(path).size
        META[n] = dict(w=w, h=h, ratio=w/h,
                       kind=('spread' if w/h >= 1.4 else
                             'portrait' if w/h < 0.85 else 'square'))

# issues known from audit
NOTES = {
    2:  'Manifesto: "this is documentation / the character exists / numbers are verified" contradiz aviso de ficcao. Reescrever.',
    4:  'Logos UNODC/Interpol/ANBIMA/ANCORD + "VERIFICATION OK": trocar por texto ou selos fictícios.',
    8:  '"Sao Paulo, 2049" sem til, ano diverge da historia (2026). Lettering embutido.',
    16: 'Selos CVM/BACEN + "COMPLIANCE: GREEN": so com aviso de ficcao inequivoco.',
    17: '"TIER 1: $297" baked: vai envelhecer. Confirmar se fica.',
    18: 'Marca d\'agua Gemini (estrela) visivel. Regenerar.',
    19: 'Marca d\'agua Gemini visivel. Regenerar.',
    20: '"100% fixed income in 8 years" impreciso (12,09% a.a. = ~149%). Reformular + nota valores ilustrativos. Gemini watermark.',
    21: 'Texto em PORTUGUES embutido ("PAGINA 6", "Esse olhar... de assassino", "Acende") em edicao em ingles. Refazer lettering. Gemini watermark.',
    22: 'Gemini watermark visivel. Regenerar.',
    23: 'Gemini watermark visivel. Regenerar.',
    24: 'Gemini watermark visivel. Regenerar.',
    25: 'Typo "Stablized" embutido na arte.',
    27: 'Glossario: typo "priod"; "Risk-Premium" duplicado; faltam BRL/USD, duration, marcacao a mercado, tributacao.',
    38: 'Nota do autor: reescrever para alinhar com aviso de ficcao (atualmente afirma "structures are real", "compliance green").',
}
LABELS = {
    1:  'Capa — frente (A01)', 2:  'Pagina-manifesto', 3:  'Silhueta / tela',
    4:  'Credenciais', 5:  'Accessing file', 6:  'Retrato Solomon',
    7:  'Olho — "it found you"', 8:  'Sao Paulo 2049', 9:  'Torre Raphaella (triptico)',
    10: 'Retorno da Europa', 11: 'Accessing archive', 12: 'Mapa-mundi / piano',
    13: 'Voz do pai', 14: 'Shadow capital networks', 15: 'Sovereign bond allocation',
    16: 'Compliance green', 17: 'Cofre / tier', 18: 'Passalacqua',
    19: 'Dialogo no lago', 20: 'Brazil!', 21: 'Cachimbo',
    22: 'Mesa no lago', 23: 'YouTubers', 24: 'Aperto de mao',
    25: 'Execution confirmed', 26: '4,25% x 12,09%', 27: 'Glossario',
    38: 'Nota do autor',
}

# ── helpers ────────────────────────────────────────────────────────────
def fill_bg(c, col=BG, w=PW, h=PH):
    c.setFillColor(col); c.rect(0, 0, w, h, stroke=0, fill=1)

def S(name, **kw):
    base = dict(fontName='Serif', fontSize=11, leading=15,
                textColor=CREAM, alignment=TA_LEFT)
    base.update(kw); return ParagraphStyle(name, **base)

def para(txt, style, w):
    p = Paragraph(txt, style); p.wrap(w, 10000); return p

def fit_box(iw, ih, bx, by, bw, bh):
    s = min(bw/iw, bh/ih)
    w, h = iw*s, ih*s
    return bx+(bw-w)/2, by+(bh-h)/2, w, h, s

def src_path(n):
    return f'{ART}A{n:02d}.jpg'

def eff_ppi(n, spread=False):
    m = META[n]
    bw = 2*PW if spread else PW
    s  = min(bw/m['w'], PH/m['h'])
    return m['w'] / (m['w']*s/72.0)

def ppi_color(p):
    return RED if p < 150 else (AMBER if p < 225 else OKG)

# ── text helpers ───────────────────────────────────────────────────────
COPY_DRAFT = (
        'This is a work of fiction. Characters, funds, structures, events and dialogue '
    'are products of the author\'s imagination. The market instruments mentioned '
    '(NTN-B, CMN Resolution 4.373 and others) are real; all figures are illustrative '
    'and rounded, refer to the stated base date where applicable, and are not an '
    'offer, recommendation or investment advice. Investing in Brazilian sovereign bonds '
    'from abroad involves currency, inflation, interest-rate (mark-to-market) and '
    'sovereign risks; past or projected yields do not guarantee future results.'
)

# ── draw functions ─────────────────────────────────────────────────────
def draw_blank(c, pg):
    fill_bg(c)
    lbl = pg.get('label','')
    if 'Verso da capa' in lbl:
        # p2: pequena marca da série — discreta
        c.setFont('Serif-I', 9); c.setFillColor(Color(.25,.25,.25))
        c.drawCentredString(PW/2, PH*0.08, 'YELD · Chronicles of the Financial Market')
    elif 'Verso em branco' in lbl and pg.get('sec')=='Pré-textuais':
        # p4: epígrafe entre falsa folha e título
        from reportlab.platypus import Paragraph
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.lib.enums import TA_CENTER
        st = ParagraphStyle('epi', fontName='Serif-I', fontSize=14,
                             leading=22, textColor=Color(.70,.68,.62),
                             alignment=TA_CENTER)
        p = Paragraph('“The yield was always there.<br/>You simply didn’t have<br/>the right coordinates.”',
                      st)
        p.wrap(PW-8*cm, 200)
        p.drawOn(c, 4*cm, PH*0.48)
    elif 'Verso em branco' in lbl and pg.get('sec')=='Quadrinho':
        # p48: fechamento do episódio
        c.setFont('Mono', 8); c.setFillColor(Color(.35,.35,.35))
        c.drawCentredString(PW/2, PH*0.52, '[ END OF EPISODE 1 ]')
        c.setFont('Serif-I', 10); c.setFillColor(Color(.30,.30,.30))
        c.drawCentredString(PW/2, PH*0.47, 'YELD · Vol. 02: The Network')
        c.drawCentredString(PW/2, PH*0.43, 'Coming next.')


def draw_capa(c, pg):
    """Pagina 1 = capa (frente). Full bleed, sem slug."""
    fill_bg(c)
    n = 1; m = META[n]
    x, y, w, h, _ = fit_box(m['w'], m['h'], 0, 0, PW, PH)
    c.drawImage(ImageReader(src_path(n)), x, y, w, h)

def draw_halftitle(c, pg):
    fill_bg(c)
    c.setFillColor(GOLD); c.setFont('Serif-B', 44)
    c.drawCentredString(PW/2, BLEED_MM + H_TRIM*0.53, 'Y E L D')

def draw_title(c, pg):
    fill_bg(c)
    T = BLEED_MM  # text baseline reference
    c.setFillColor(GOLD); c.setFont('Serif-B', 60)
    c.drawCentredString(PW/2, T + H_TRIM*0.62, 'Y E L D')
    c.setStrokeColor(GOLD); c.setLineWidth(0.6)
    c.line(PW*0.3, T+H_TRIM*0.595, PW*0.7, T+H_TRIM*0.595)
    c.setFillColor(CREAM); c.setFont('Serif-I', 17)
    c.drawCentredString(PW/2, T+H_TRIM*0.555, 'Chronicles of the Financial Market')
    c.setFont('Sans', 8.5); c.setFillColor(GREY)
    c.drawCentredString(PW/2, T+H_TRIM*0.515, 'VOLUME 01  ·  THE RETURN')
    c.setFillColor(CREAM); c.setFont('Serif-B', 15)
    c.drawCentredString(PW/2, T+H_TRIM*0.13, 'SOLOMON VON HERCLESTEIN')

def draw_copyright(c, pg):
    fill_bg(c)
    x, w = BLEED_MM+2.2*cm, PW-BLEED_MM*2-4.8*cm
    st  = S('cp', fontSize=8.5, leading=12, textColor=CREAM)
    stg = S('cpg', fontSize=8.5, leading=12, textColor=GREY)
    y = PH-BLEED_MM-2.8*cm
    for t, s_ in [
        ('<b>YELD: Chronicles of the Financial Market</b> — Volume 01: The Return', st),
        ('© 2026 Solomon Von Herclestein. All rights reserved.', st),
        ('First edition — [mês/ano a definir]', st),
        ('[ISBN — solicitar à CBL — capa dura]  ·  [Editor/CNPJ a definir]  ·  [Impresso em …]', stg),
        ('[Ficha catalográfica — a solicitar]', stg),
        (COPY_DRAFT, S('cpd', fontSize=8.5, leading=12, textColor=CREAM)),
    ]:
        p = para(t, s_, w); y -= p.height; p.drawOn(c, x, y); y -= 9

def draw_dedicatoria(c, pg):
    fill_bg(c)
    st = S('ded', fontName='Serif-I', fontSize=15, leading=22,
           textColor=CREAM, alignment=TA_CENTER)
    txt = (
        'To [complete before printing]<br/><br/>'
        '<font size="11" color="grey">'
        '[Ex.: "To everyone who understood that the yield<br/>'
        'was always there — they simply needed<br/>'
        'the right coordinates."]'
        '</font>'
    )
    p = para(txt, st, PW-6*cm)
    p.drawOn(c, 3*cm, PH*0.52)
    c.setFont('Sans', 6.5); c.setFillColor(AMBER)
    c.drawCentredString(PW/2, 1.8*cm, '[DEDICATÓRIA — preencher antes da impressão]')

def draw_art(c, pg):
    """Arte single-page — full bleed."""
    fill_bg(c)
    n = pg['art']; m = META[n]
    x, y, w, h, _ = fit_box(m['w'], m['h'], 0, 0, PW, PH)
    c.drawImage(ImageReader(src_path(n)), x, y, w, h)

def draw_spread_half(c, pg):
    """Arte em espelho — full bleed, sem margens."""
    fill_bg(c)
    n = pg['art']; m = META[n]
    # full spread box: 2*PW × PH, sem margens
    bx, by, bw, bh = 0, 0, 2*PW, PH
    x, y, w, h, _ = fit_box(m['w'], m['h'], bx, by, bw, bh)
    off = 0 if pg['half'] == 'L' else PW
    c.saveState()
    p = c.beginPath(); p.rect(0, 0, PW, PH); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ImageReader(src_path(n)), x - off, y, w, h)
    c.restoreState()

def draw_filler(c, pg):
    fill_bg(c)
    st = S('fl', fontName='Serif-I', fontSize=22, leading=30,
           textColor=GOLD, alignment=TA_CENTER)
    p = para(pg['quote'], st, PW-6*cm)
    p.drawOn(c, 3*cm, PH*0.5 - p.height/2)

def draw_nota_autor(c, pg):
    """Nota do autor — usa arte A38."""
    fill_bg(c)
    n = 38; m = META[n]
    x, y, w, h, _ = fit_box(m['w'], m['h'], 0, 0, PW, PH)
    c.drawImage(ImageReader(src_path(n)), x, y, w, h)

def draw_sobre_autor(c, pg):
    fill_bg(c)
    # FOTO — placeholder (substituir por JPEG 300 DPI, CMYK)
    fw, fh = 5.0*cm, 5.0*cm
    fx = PW/2 - fw/2; fy = PH - 4.5*cm - fh
    c.setStrokeColor(GOLD); c.setLineWidth(0.5); c.setDash(3,2)
    c.rect(fx, fy, fw, fh, stroke=1, fill=0); c.setDash()
    c.setFont('Sans', 7); c.setFillColor(GREY)
    c.drawCentredString(PW/2, fy-0.5*cm, '[FOTO — inserir antes da impressão]')

    # NOME
    c.setFont('Serif-B', 16); c.setFillColor(GOLD)
    c.drawCentredString(PW/2, fy - 1.5*cm, 'Solomon Von Herclestein')

    c.setStrokeColor(GOLD); c.setLineWidth(0.5)
    c.line(PW*0.3, fy-1.9*cm, PW*0.7, fy-1.9*cm)

    # BIO
    from reportlab.platypus import Paragraph
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.enums import TA_LEFT
    bio = (
        'Private banker and macroeconomic analyst based in São Paulo. '
        'More than twenty years inside the Brazilian financial market.<br/><br/>'
        'Holder of 141 financial certifications across ANBIMA, ANCORD, '
        'UNODC / United Nations, Interpol, Harvard University, '
        'Yale University, and Università Bocconi — a curriculum built as a '
        'working toolkit for one of the most structurally complex fixed income '
        'markets in the world.<br/><br/>'
        'His practice centres on sovereign debt and inflation-linked instruments '
        '(NTN-B / IMA-B5), structured credit, treasury operations, '
        'and foreign exchange risk architecture. He founded Cardinal Protocol '
        'to give qualified international investors access to the yield differential '
        'that most foreign allocators systematically misprice.<br/><br/>'
        'Since 2018 he has contributed macroeconomic and fixed income analysis '
        'to Investing.com. He hosts <i>AVVISI — Financial Intelligence Podcast</i> '
        'and publishes at solomonvonherclestein.substack.com.<br/><br/>'
        'He works exclusively with ultra-high-net-worth individuals, family '
        'offices, institutional treasury departments, and qualified '
        'international investors.<br/><br/>'
        '<i>YELD: Chronicles of the Financial Market</i> is his first graphic '
        'novel. Volume 2 follows.'
    )
    st = ParagraphStyle('bio', fontName='Serif', fontSize=9.5, leading=15,
                        textColor=Color(.82,.80,.74), alignment=TA_LEFT)
    p = Paragraph(bio, st); p.wrap(PW-5*cm, 9999)
    p.drawOn(c, 2.5*cm, fy - 2.3*cm - p.height)

def draw_teaser(c, pg):
    fill_bg(c)
    ctr = lambda **k: S('t', alignment=TA_CENTER, **k)
    items = [
        ('COMING NEXT',                     ctr(fontName='Mono',   fontSize=8,  textColor=GREY)),
        ('Volume 2: The Network',           ctr(fontName='Serif',  fontSize=28, leading=34, textColor=CREAM)),
        ('THE OFFSHORE STRUCTURE',          ctr(fontName='Mono',   fontSize=9,  textColor=GOLD)),
        ('DM KEYWORD: CARDINAL<br/>TO BE NOTIFIED FIRST',
                                            ctr(fontName='Mono',   fontSize=10, leading=16, textColor=GREEN)),
    ]
    y = PH*0.68
    for t, st in items:
        p = para(t, st, PW-6*cm); y -= p.height; p.drawOn(c, 3*cm, y); y -= 14
    # QR placeholder
    c.setStrokeColor(GREEN); c.setDash(3,3)
    c.rect(PW/2-1.6*cm, y-3.8*cm, 3.2*cm, 3.2*cm, stroke=1, fill=0); c.setDash()
    c.setFont('Sans', 7); c.setFillColor(GREY)
    c.drawCentredString(PW/2, y-4.3*cm, '[QR CODE — lista Vol. 2]')

def draw_contracapa(c, pg):
    """Contra-capa — placeholder."""
    fill_bg(c, col=Color(0.05,0.05,0.06))
    c.setStrokeColor(GOLD); c.setLineWidth(0.8); c.setDash(5,4)
    c.rect(1.4*cm, 1.8*cm, PW-2.8*cm, PH-3.6*cm, stroke=1, fill=0); c.setDash()
    c.setFont('Sans-B', 8); c.setFillColor(RED)
    c.drawString(2.0*cm, PH-2.4*cm, 'A PRODUZIR — CONTRA-CAPA')
    # elements
    c.setFont('Serif-I', 13); c.setFillColor(CREAM)
    c.drawCentredString(PW/2, PH*0.72,
        '"The yield was always there.')
    c.drawCentredString(PW/2, PH*0.68,
        'You simply didn\'t have')
    c.drawCentredString(PW/2, PH*0.64,
        'the right coordinates."')
    # QR placeholder
    c.setStrokeColor(GREEN); c.setDash(3,3)
    c.rect(PW/2-1.4*cm, PH*0.36, 2.8*cm, 2.8*cm, stroke=1, fill=0); c.setDash()
    c.setFont('Sans', 7); c.setFillColor(GREY)
    c.drawCentredString(PW/2, PH*0.33, '[QR — yeld-site URL]')
    # isbn
    c.setStrokeColor(GREY); c.setLineWidth(0.4)
    c.rect(PW-4.6*cm, 1.8*cm, 3.8*cm, 1.4*cm, stroke=1, fill=0)
    c.setFont('Sans', 7); c.setFillColor(GREY)
    c.drawCentredString(PW-2.7*cm, 2.65*cm, '[CÓDIGO DE BARRAS ISBN]')
    c.drawCentredString(PW-2.7*cm, 2.2*cm,  '[ISBN 978-…]')
    c.setFont('Sans', 7); c.setFillColor(GREY)
    c.drawCentredString(PW/2, 1.3*cm,
        '© 2026 Solomon Von Herclestein  ·  yeldchronicles.com')
    c.setFont('Sans-B', 8); c.setFillColor(RED)
    c.drawCentredString(PW/2, 1.0*cm,
        '[nota do autor, blurb e ISBN a definir antes da impressão]')

def draw_end(c, pg):
    fill_bg(c)
    c.setFont('Mono', 8); c.setFillColor(GREY)
    c.drawCentredString(PW/2, PH*0.66, 'HERCLESTEIN FILES')
    st = S('en', fontName='Mono', fontSize=10.5, leading=17,
           textColor=GREEN, alignment=TA_CENTER)
    p = para('CARDINAL PROTOCOL: ACTIVE<br/>STATUS: OPERATIONAL<br/>'
             'YIELD: 12.09%<br/>DURATION: 8Y<br/>COMPLIANCE: GREEN \u2713',
             st, PW-6*cm)
    p.drawOn(c, 3*cm, PH*0.66 - 1.0*cm - p.height)
    st2 = S('en2', fontName='Mono', fontSize=7.5, leading=12,
            textColor=GREY, alignment=TA_CENTER)
    p2 = para('YELD: CHRONICLES OF THE FINANCIAL MARKET<br/>'
              '\u00a9 2026 SOLOMON VON HERCLESTEIN<br/>ALL RIGHTS RESERVED',
              st2, PW-6*cm)
    p2.drawOn(c, 3*cm, 3.2*cm)

def draw_placeholder(c, pg):
    fill_bg(c, col=Color(0.07,0.07,0.08))
    c.setStrokeColor(GOLD); c.setLineWidth(0.8); c.setDash(5,4)
    c.rect(1.2*cm, 1.4*cm, PW-2.4*cm, PH-2.8*cm, stroke=1, fill=0); c.setDash()
    c.setFont('Sans-B', 7.5); c.setFillColor(RED)
    c.drawString(1.9*cm, PH-2.2*cm, pg.get('tag','A PRODUZIR'))
    c.setFont('Sans', 7.5); c.setFillColor(GREY)
    c.drawRightString(PW-1.9*cm, PH-2.2*cm, pg['sec'].upper())
    st = S('pt', fontName='Serif-B', fontSize=22, leading=27, textColor=GOLD)
    p = para(pg['title'], st, PW-5*cm)
    y = PH-3.4*cm - p.height; p.drawOn(c, 2.5*cm, y); y -= 14
    for t in pg.get('bullets',[]):
        b = para('\u2022 '+t,
                 S('pb', fontName='Serif', fontSize=11, leading=15,
                   textColor=CREAM, leftIndent=10, firstLineIndent=-10),
                 PW-5*cm)
        y -= b.height; b.drawOn(c, 2.5*cm, y); y -= 6

# ── pagination ─────────────────────────────────────────────────────────
FILLERS = [
    'Don\'t lose money.<br/>Time always works in your favor.',
    'Don\'t follow the herd,<br/>don\'t read the newspaper.<br/>They\'re always late.',
    'Create your route.<br/>Remember the Templars.',
]

def build_pages():
    P = []
    def add(**k):
        k['n'] = len(P)+1; P.append(k); return k
    def nxt(): return len(P)+1

    # ── PRÉ-TEXTUAIS ─────────────────────────────────────────────────
    add(kind='capa',  fn=draw_capa,        sec='Pré-textuais', label='Capa — frente (A01)',      status='arte')
    add(kind='blank', fn=draw_blank,       sec='Pré-textuais', label='Verso da capa (branco)',   status='novo')
    add(kind='text',  fn=draw_halftitle,   sec='Pré-textuais', label='Falsa folha de rosto',     status='novo')
    add(kind='blank', fn=draw_blank,       sec='Pré-textuais', label='Verso em branco',          status='novo')
    add(kind='text',  fn=draw_title,       sec='Pré-textuais', label='Folha de rosto',           status='novo',
        note='Fixar título único: "Chronicles of the Financial Market" (capa) vs "Chronicles of Financial Markets" (site).')
    add(kind='text',  fn=draw_copyright,   sec='Pré-textuais', label='Créditos + aviso ficção',  status='novo',
        note='RASCUNHO — revisar com advogado. Preencher: ISBN (CBL), editor/CNPJ, ficha catalográfica.')
    add(kind='text',  fn=draw_dedicatoria, sec='Pré-textuais', label='Dedicatória',              status='novo',
        note='Preencher antes da impressão.')
    add(kind='blank', fn=draw_blank,       sec='Pré-textuais', label='Verso da dedicatória',     status='novo')

    # ── QUADRINHO A02–A27 ────────────────────────────────────────────
    fi = 0
    for n in range(2, 28):   # A02 a A27 inclusive (A27 = glossário)
        spread = META[n]['ratio'] >= 1.4
        if spread and nxt() % 2 == 1:
            add(kind='filler', fn=draw_filler, sec='Quadrinho',
                label='Respiro (paridade de espelho)',
                quote=FILLERS[fi % 3], status='novo',
                note='Página extra de paridade. Substituir por arte avulsa se disponível.')
            fi += 1
        if spread:
            add(kind='art', fn=draw_spread_half, art=n, half='L',
                sec='Quadrinho', label=LABELS.get(n,f'A{n:02d}'), status='arte', spread_art=True)
            add(kind='art', fn=draw_spread_half, art=n, half='R',
                sec='Quadrinho', label=LABELS.get(n,f'A{n:02d}')+' (cont.)', status='arte', spread_art=True)
        else:
            add(kind='art', fn=draw_art, art=n,
                sec='Quadrinho', label=LABELS.get(n,f'A{n:02d}'), status='arte')

    # garante que o próximo bloco começa em recto (ímpar)
    if nxt() % 2 == 0:
        add(kind='blank', fn=draw_blank, sec='Quadrinho', label='Verso em branco', status='novo')

    # ── PÓS-TEXTUAIS ─────────────────────────────────────────────────
    add(kind='art',  fn=draw_nota_autor,  sec='Pós-textuais', label='Nota do autor (A38)',   status='arte',
        note=NOTES[38])
    add(kind='text', fn=draw_sobre_autor, sec='Pós-textuais', label='Sobre o autor',         status='novo',
        note='Bio curta + foto. Alinhar credenciais já decididas.')
    add(kind='text', fn=draw_teaser,      sec='Pós-textuais', label='Vol. 2 — The Network',  status='novo',
        note='Substituir "DM keyword" por QR code antes da impressão.')
    add(kind='text', fn=draw_end,         sec='Pós-textuais', label='Fecho / colofão',       status='novo',
        note='"COMPLIANCE: GREEN" e "YIELD 12.09%" embutidos: manter só com aviso de ficção inequívoco.')
    add(kind='blank', fn=draw_blank,      sec='Pós-textuais', label='Verso em branco',       status='novo')
    add(kind='capa', fn=draw_contracapa,  sec='Pós-textuais', label='Contra-capa (placeholder)', status='novo',
        note='Preencher: blurb, ISBN, QR URL, nota do autor. Arquivo de impressão separado do miolo.')

    # ── garante número par ──────────────────────────────────────────
    if len(P) % 2 == 1:
        add(kind='blank', fn=draw_blank, sec='Pós-textuais', label='Página final (ajuste par)', status='novo')

    # ── PPI e notas nas páginas de arte ────────────────────────────
    for p in P:
        if p.get('art'):
            n = p['art']; sp = p.get('spread_art', False)
            p['ppi'] = round(eff_ppi(n, sp))
            note_art = NOTES.get(n, '')
            note_ppi = f'Resolução efetiva ~{p["ppi"]} ppi (alvo 300): ampliar ~{300/p["ppi"]:.1f}×.'
            p['note'] = ((note_art + ' ') if note_art else '') + note_ppi

    log('total páginas:', len(P))
    return P

# ── slug ───────────────────────────────────────────────────────────────
def slug(c, p, x0=0):
    c.setFont('Sans', 5.5)
    if p.get('ppi'):
        col = ppi_color(p['ppi'])
        c.setFillColor(col); c.circle(x0+0.6*cm, 0.25*cm, 0.09*cm, stroke=0, fill=1)
    c.setFillColor(GREY)
    label = f"p. {p['n']}  ·  {p['sec']}  ·  {p['label']}"[:100]
    c.drawString(x0+0.9*cm, 0.18*cm, label)

# ── render single ──────────────────────────────────────────────────────
def render_single(path, P):
    c = canvas.Canvas(path, pagesize=(PW, PH))
    c.setTitle('YELD Vol.01 — boneca 20,5×27,5cm + sangria 2,5mm')
    c.setAuthor('Solomon Von Herclestein')
    for p in P:
        c.saveState(); p['fn'](c, p); c.restoreState()
        draw_guides(c)
        if p['kind'] not in ('capa',):
            slug(c, p)
        c.showPage()
    c.save()

# ── render spreads ─────────────────────────────────────────────────────
def caption(c, p, x0):
    stb = S('capb', fontName='Sans-B', fontSize=7.5, leading=9.5, textColor=GOLD)
    st  = S('cap',  fontName='Sans',   fontSize=7,   leading=9.5, textColor=Color(.75,.75,.75))
    w   = PW-1.4*cm
    y   = STRIP-0.3*cm
    hd = para(f"p. {p['n']} — {p['label']}  [{p['status']}]", stb, w)
    y -= hd.height; hd.drawOn(c, x0+0.6*cm, y)
    if p.get('note'):
        nt = para(p['note'][:280]+('…' if len(p.get('note',''))>280 else ''), st, w)
        y -= nt.height+1
        if y > 0.08*cm: nt.drawOn(c, x0+0.6*cm, y)

def draw_into(c, p, x0, y0):
    c.saveState(); c.translate(x0, y0)
    pth = c.beginPath(); pth.rect(0,0,PW,PH); c.clipPath(pth, stroke=0, fill=0)
    p['fn'](c, p)
    draw_guides(c)
    if p['kind'] not in ('capa',): slug(c, p)
    c.restoreState()

def intro_page(c, P, SW, SH):
    c.setFillColor(BG); c.rect(0,0,SW,SH,stroke=0,fill=1)
    c.setFillColor(GOLD); c.setFont('Serif-B', 24)
    c.drawString(2*cm, SH-2.4*cm, 'YELD Vol. 01 — boneca 21×28 cm (v2)  ·  livro-revista')
    # section table
    secs=[]
    for p in P:
        if not secs or secs[-1][0]!=p['sec']: secs.append([p['sec'],p['n'],p['n'],0])
        secs[-1][2]=p['n']; secs[-1][3]+=1
    rows=[['Seção','Páginas','Qtd']]+[[s,f"{a}–{b}" if a!=b else str(a),str(q)] for s,a,b,q in secs]
    tb = Table(rows, colWidths=[8*cm,4*cm,2.5*cm])
    from reportlab.platypus import TableStyle as TS
    tb.setStyle(TS([
        ('FONT',(0,0),(-1,0),'Sans-B',9),('FONT',(0,1),(-1,-1),'Sans',9),
        ('TEXTCOLOR',(0,0),(-1,0),GOLD),('TEXTCOLOR',(0,1),(-1,-1),CREAM),
        ('LINEBELOW',(0,0),(-1,0),0.6,GOLD),('LINEBELOW',(0,1),(-1,-1),0.25,DGREY),
        ('BOTTOMPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),
    ]))
    w,h=tb.wrap(0,0); tb.drawOn(c, 2*cm, SH-3.8*cm-h)
    leg=[
        '<b>v2 — mudanças em relação à boneca anterior:</b> arte em full bleed (sem margens laterais = linha branca da p. 11 corrigida); removidos: A28 divisória, prosa, glossário-espelho, Field Guide, Dossiê, Galeria; adicionados: capa (A01), dedicatória, contra-capa; loop do quadrinho agora inclui A27 (glossário).',
        '<b>Bolinha no rodapé</b> = resolução efetiva: ● vermelho &lt;150 ppi, ● âmbar 150–225, ● verde ≥225 (alvo 300 ppi).',
        '<b>Contra-capa e capa</b> são arquivos de impressão separados do miolo — aparecem aqui só como referência.',
        '<b>Sangria</b> (3 mm) ainda não aplicada; a arte final precisa de 3 mm de sangria e 300 ppi, em CMYK.',
        f'<b>Total: {len(P)} páginas</b> — número par ✓. Mínimo KDP capa dura: 75 pp. (abaixo); IngramSpark: verificar formato; offset: sem mínimo.',
    ]
    st = S('lg', fontName='Sans', fontSize=8.5, leading=13, textColor=CREAM)
    y = SH-3.8*cm-h-1.2*cm
    for t in leg:
        p_ = para(t, st, SW-4*cm); y -= p_.height; p_.drawOn(c, 2*cm, y); y -= 7

def render_spreads(path, P):
    SW, SH = 2*PW, PH+STRIP
    c = canvas.Canvas(path, pagesize=(SW, SH))
    c.setTitle('YELD Vol.01 — espelhos 21×28 cm v2')
    intro_page(c, P, SW, SH); c.showPage()
    pairs = [(None, P[0])]
    for i in range(1, len(P)-1, 2): pairs.append((P[i], P[i+1]))
    if len(P) % 2 == 0: pairs.append((P[-1], None))
    for l, r in pairs:
        c.setFillColor(Color(.13,.13,.14)); c.rect(0,0,SW,SH,stroke=0,fill=1)
        c.setFillColor(Color(.07,.07,.075)); c.rect(0,0,SW,STRIP,stroke=0,fill=1)
        for p, x0 in ((l,0),(r,PW)):
            if p: draw_into(c, p, x0, STRIP); caption(c, p, x0)
            else:
                c.setFillColor(Color(.16,.16,.17)); c.rect(x0,STRIP,PW,PH,stroke=0,fill=1)
        c.setStrokeColor(Color(.35,.35,.35)); c.setLineWidth(0.5)
        c.line(PW, STRIP, PW, SH)
        c.showPage()
    c.save()

def render_csv(path, P):
    with open(path,'w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';')
        w.writerow(['pagina','lado','secao','item','status','fonte_arte','ppi','ampliar_x','pendencia'])
        for p in P:
            lado = 'recto' if p['n']%2==1 else 'verso'
            ppi  = p.get('ppi','')
            amp  = round(300/ppi,1) if ppi else ''
            arte = (f"page-38.jpg" if p.get('art')==38
                    else f"page-{p['art']:02d}.jpg" if p.get('art') else '')
            w.writerow([p['n'],lado,p['sec'],p['label'],p['status'],arte,ppi,amp,p.get('note','')])

# ── main ───────────────────────────────────────────────────────────────
if __name__ == '__main__':
    P   = build_pages()
    out = '/mnt/user-data/outputs/'
    os.makedirs(out, exist_ok=True)
    render_single  (out+'YELD_Vol01_boneca_v2_21x28.pdf',    P)
    render_spreads (out+'YELD_Vol01_boneca_v2_espelhos.pdf', P)
    render_csv     (out+'YELD_Vol01_paginacao_v2.csv',       P)
    secs={}
    for p in P: secs.setdefault(p['sec'],[]).append(p['n'])
    for k,v in secs.items(): print(f'  {k:16s}  pp. {v[0]}–{v[-1]}  ({len(v)} pp.)')
    print(f'\n  TOTAL: {len(P)} páginas')
