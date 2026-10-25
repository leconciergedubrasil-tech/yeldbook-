#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""YELD Vol.01 - boneca (dummy) 21x28 cm, 80 paginas.
Gera: (1) PDF pagina a pagina, (2) PDF em espelhos (spreads) com legendas, (3) CSV de paginacao.
"""
import csv, json, re, sys
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.colors import Color
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, Spacer, HRFlowable, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader

DEBUG = '--debug' in sys.argv
def log(*a):
    if DEBUG:
        print('[debug]', *a)

# ------------------------------------------------------------------ fonts
FD = '/usr/share/fonts/truetype/liberation/'
DJ = '/usr/share/fonts/truetype/dejavu/'
for name, f in [('Serif', 'LiberationSerif-Regular.ttf'), ('Serif-B', 'LiberationSerif-Bold.ttf'),
                ('Serif-I', 'LiberationSerif-Italic.ttf'), ('Serif-BI', 'LiberationSerif-BoldItalic.ttf'),
                ('Sans', 'LiberationSans-Regular.ttf'), ('Sans-B', 'LiberationSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name, FD + f))
pdfmetrics.registerFont(TTFont('Mono', DJ + 'DejaVuSansMono.ttf'))
pdfmetrics.registerFont(TTFont('Mono-B', DJ + 'DejaVuSansMono-Bold.ttf'))
pdfmetrics.registerFontFamily('Serif', normal='Serif', bold='Serif-B', italic='Serif-I', boldItalic='Serif-BI')
pdfmetrics.registerFontFamily('Mono', normal='Mono', bold='Mono-B', italic='Mono', boldItalic='Mono-B')
SERIF_CMAP = TTFont('Serif', FD + 'LiberationSerif-Regular.ttf').face.charToGlyph

# ------------------------------------------------------------------ constants
PW, PH = 21 * cm, 28 * cm            # corte (trim) 21 x 28 cm
M = 0.5 * cm                         # margem da arte na boneca
SLUG_H = 0.6 * cm                    # faixa inferior para folio/legenda
STRIP = 3.4 * cm                     # faixa de legenda no PDF de espelhos
TOTAL = 80
BG = Color(0.035, 0.035, 0.035)
CREAM = Color(0.88, 0.86, 0.80)
GOLD = Color(0.788, 0.659, 0.298)
GREEN = Color(0.0, 0.8, 0.42)
GREY = Color(0.5, 0.5, 0.5)
DGREY = Color(0.2, 0.2, 0.2)
RED = Color(0.86, 0.25, 0.22)
AMBER = Color(0.95, 0.65, 0.15)
OKG = Color(0.25, 0.75, 0.35)

ART = '/home/claude/boneca/art/'
META = {int(k): v for k, v in json.load(open('/home/claude/boneca/art_meta.json')).items()}
# recalcula tamanhos reais (apos aparas)
from PIL import Image
for n in list(META):
    w, h = Image.open(f'{ART}A{n:02d}.jpg').size
    META[n].update(w=w, h=h, ratio=w / h)
A38 = ART + 'A38.jpg'   # nota do autor (arte existente, aparada)
im38 = Image.open(A38); META[38] = dict(w=im38.size[0], h=im38.size[1], ratio=im38.size[0] / im38.size[1])

# ------------------------------------------------------------------ notas por arte (so o que foi verificado)
NOTES = {
    2: 'Pagina-manifesto: afirma "not education / not entertainment / this is documentation", "the character exists", "numbers are verified", "protocol is operational" - contradiz o aviso de ficcao. Reescrever. "12%" difere de 12,09% (outras paginas). Tem data-base (February 2026): manter.',
    4: 'Logos UNODC / INTERPOL / ANBIMA / ANCORD + "VERIFICATION OK": trocar por texto (certificacoes em lista) para evitar uso de emblemas institucionais.',
    8: '"Sao Paulo, 2049" (sem til) e ano nao bate com a historia (2026). Lettering embutido na imagem.',
    9: 'Composicao 1,86:1 (mais larga que 3:2): recompor/recortar para 3:2 ou aceitar faixas.',
    14: 'Composicao 1,78:1 (mais larga que 3:2): recompor/recortar para 3:2 ou aceitar faixas.',
    16: 'Selos "CVM" e "BACEN" + "COMPLIANCE: VERIFIED/GREEN" dentro da arte: emblemas de orgaos reguladores sugerem endosso. Trocar por selos ficticios/texto e manter so com aviso de ficcao inequivoco.',
    17: 'Preco baked na arte ("TIER 1: $297") vai envelhecer e soa como oferta: confirmar se fica. Valores 12% vs 4,25% / $7,750 precisam de nota de valores ilustrativos.',
    18: 'Marca d\'agua em estrela (Gemini) visivel no canto inferior direito: remover/regenerar.',
    19: 'Marca d\'agua em estrela (Gemini) visivel: remover/regenerar.',
    20: '"100% fixed income in 8 years" (a 12,09% a.a. = ~149%): trocar por formulacao precisa ("fixed real rate + inflation") e nota de valores ilustrativos. Marca d\'agua em estrela visivel.',
    21: 'Texto em PORTUGUES embutido numa edicao em ingles ("PAGINA 6", "Esse olhar... de assassino", "Acende") + marca d\'agua em estrela (Gemini). Refazer lettering; revisar as demais paginas por restos de PT.',
    22: 'Marca d\'agua em estrela (Gemini) visivel: remover/regenerar.',
    23: 'Marca d\'agua em estrela (Gemini) visivel: remover/regenerar.',
    24: 'Marca d\'agua em estrela (Gemini) visivel: remover/regenerar.',
    25: 'Typo na arte: "Stablized". Lettering embutido.',
    26: '4,25% vs 12,09%: ok como ilustracao, com nota de valores ilustrativos e data-base.',
    27: 'Glossario: erro "priod"; "Risk-Premium" repetido (2x); faltam cambio BRL/USD, duration, marcacao a mercado e tributacao.',
    28: 'Divisoria da prosa. Marca d\'agua em estrela pequena no canto inferior direito.',
    38: 'Nota do autor (arte existente, 992x1404): texto afirma "documents real operational structures", "Cardinal Protocol exists", "methods are legal and auditable" - reescrever com aviso de ficcao. Reaproveitar o visual.',
}
LABELS = {
    2: 'Pagina-manifesto / titulo (arte)', 3: 'Silhueta diante da tela (arte)', 4: 'Credenciais (arte)', 5: 'Accessing file (arte)',
    6: 'Retrato (arte)', 7: 'Olho / "it found you" (arte)', 8: 'Sao Paulo (arte)', 9: 'Torre Raphaella - triptico (arte)',
    10: 'Retorno da Europa (arte)', 11: 'Accessing archive (arte)', 12: 'Mapa-mundi / piano (arte)', 13: 'Voz do pai (arte)',
    14: 'Shadow capital networks (arte)', 15: 'Sovereign bond allocation (arte)', 16: 'Compliance green (arte)', 17: 'Cofre vermelho (arte)',
    18: 'Passalacqua (arte)', 19: 'Dialogo no lago (arte)', 20: 'Brazil! (arte)', 21: 'Cachimbo (arte)', 22: 'Mesa no lago (arte)',
    23: 'YouTubers (arte)', 24: 'Aperto de mao (arte)', 25: 'Execution confirmed (arte)', 26: '4,25% x 12,09% (arte)',
    27: 'Glossario (arte)', 28: 'Divisoria Herclestein Files (arte)', 38: 'Nota do autor (arte)',
}

# ------------------------------------------------------------------ helpers de desenho
def fill_bg(c, w=PW, h=PH, col=BG):
    c.setFillColor(col); c.rect(0, 0, w, h, stroke=0, fill=1)

def para(txt, style, w):
    p = Paragraph(txt, style); p.wrap(w, 10000); return p

def S(name, **kw):
    base = dict(fontName='Serif', fontSize=11, leading=15, textColor=CREAM, alignment=TA_LEFT)
    base.update(kw); return ParagraphStyle(name, **base)

def fit_box(iw, ih, bx, by, bw, bh):
    s = min(bw / iw, bh / ih)
    w, h = iw * s, ih * s
    return bx + (bw - w) / 2, by + (bh - h) / 2, w, h, s

def eff_ppi(n, spread=False):
    m = META[n]
    bw = (2 * PW - 2 * M) if spread else (PW - 2 * M)
    bh = PH - M - SLUG_H
    s = min(bw / m['w'], bh / m['h'])
    inches = m['w'] * s / 72.0
    return m['w'] / inches

def ppi_color(p):
    return RED if p < 150 else (AMBER if p < 225 else OKG)

def src_path(n):
    return f'{ART}A{n:02d}.jpg'

# ------------------------------------------------------------------ paginas "texto"
def draw_halftitle(c, pg):
    fill_bg(c)
    c.setFillColor(GOLD); c.setFont('Serif-B', 44)
    c.drawCentredString(PW / 2, PH * 0.55, 'Y E L D')

def draw_title(c, pg):
    fill_bg(c)
    c.setFillColor(GOLD); c.setFont('Serif-B', 60); c.drawCentredString(PW / 2, PH * 0.64, 'Y E L D')
    c.setStrokeColor(GOLD); c.setLineWidth(0.6); c.line(PW * 0.3, PH * 0.615, PW * 0.7, PH * 0.615)
    c.setFillColor(CREAM); c.setFont('Serif-I', 17); c.drawCentredString(PW / 2, PH * 0.58, 'Chronicles of the Financial Market')
    c.setFont('Sans', 8.5); c.setFillColor(GREY)
    c.drawCentredString(PW / 2, PH * 0.54, 'VOLUME 01  -  THE RETURN')
    c.setFillColor(CREAM); c.setFont('Serif-B', 15); c.drawCentredString(PW / 2, PH * 0.16, 'SOLOMON VON HERCLESTEIN')

COPY_DRAFT = ('<b>[RASCUNHO - revisar com advogado]</b> This is a work of fiction. Characters, funds, structures, events and '
              'dialogue are products of the author\'s imagination. The market instruments mentioned (NTN-B, CMN Resolution 4.373 '
              'and others) are real; all figures are illustrative and rounded, refer to the base date stated where indicated, and '
              'are not an offer, recommendation or investment advice. Investing in Brazilian bonds from abroad involves currency, '
              'inflation, interest-rate (mark-to-market) and sovereign risks; past or projected yields do not guarantee future results.')

def draw_copyright(c, pg):
    fill_bg(c)
    x, w = 2.4 * cm, PW - 5.0 * cm
    st = S('cp', fontSize=8.5, leading=12, textColor=CREAM)
    stg = S('cpg', fontSize=8.5, leading=12, textColor=GREY)
    y = PH - 3.0 * cm
    for t, s_ in [
        ('<b>YELD: Chronicles of the Financial Market</b> - Volume 01: The Return', st),
        ('(c) 2026 Solomon Von Herclestein. All rights reserved.', st),
        ('First edition - [mes/ano a definir]', st),
        ('[ISBN - solicitar a CBL - capa dura]  ·  [Editor / CNPJ a definir]  ·  [Impresso em ...]', stg),
        ('[Ficha catalografica - a solicitar]', stg),
        (COPY_DRAFT, S('cpd', fontSize=8.5, leading=12, textColor=AMBER)),
    ]:
        p = para(t, s_, w); y -= p.height; p.drawOn(c, x, y); y -= 9

def draw_epigraph(c, pg):
    fill_bg(c)
    st = S('ep', fontName='Serif-I', fontSize=17, leading=24, textColor=CREAM, alignment=TA_CENTER)
    p = para('The yield was always there.<br/>You simply didn\'t have the right coordinates.', st, PW - 6 * cm)
    p.drawOn(c, 3 * cm, PH * 0.52)

def draw_filler(c, pg):
    fill_bg(c)
    st = S('fl', fontName='Serif-I', fontSize=22, leading=30, textColor=GOLD, alignment=TA_CENTER)
    p = para(pg['quote'], st, PW - 6 * cm)
    p.drawOn(c, 3 * cm, PH * 0.5 - p.height / 2)
    t = para('RESPIRO - sugestao de citacao do proprio texto (trocar por arte extra, se preferir)',
             S('fls', fontName='Sans', fontSize=6.5, leading=8, textColor=GREY, alignment=TA_CENTER), PW - 4 * cm)
    t.drawOn(c, 2 * cm, 1.4 * cm)

def draw_teaser(c, pg):
    fill_bg(c)
    ctr = lambda **k: S('t', alignment=TA_CENTER, **k)
    items = [('COMING NEXT', ctr(fontName='Mono', fontSize=8, textColor=GREY)),
             ('Volume 2: The Network', ctr(fontName='Serif', fontSize=28, leading=34, textColor=CREAM)),
             ('THE OFFSHORE STRUCTURE - CLASSIFIED', ctr(fontName='Mono', fontSize=9, textColor=GOLD)),
             ('DM KEYWORD: CARDINAL<br/>TO BE NOTIFIED FIRST', ctr(fontName='Mono', fontSize=10, leading=16, textColor=GREEN))]
    y = PH * 0.68
    for t, st in items:
        p = para(t, st, PW - 6 * cm); y -= p.height; p.drawOn(c, 3 * cm, y); y -= 14
    c.setStrokeColor(GREEN); c.setDash(3, 3); c.rect(PW / 2 - 1.6 * cm, y - 3.6 * cm, 3.2 * cm, 3.2 * cm, stroke=1, fill=0); c.setDash()
    c.setFont('Sans', 7); c.setFillColor(GREY); c.drawCentredString(PW / 2, y - 4.1 * cm, '[QR CODE - lista do Vol. 2]')

def draw_end(c, pg):
    fill_bg(c)
    c.setFont('Mono', 8); c.setFillColor(GREY); c.drawCentredString(PW / 2, PH * 0.66, 'HERCLESTEIN FILES')
    st = S('en', fontName='Mono', fontSize=10.5, leading=17, textColor=GREEN, alignment=TA_CENTER)
    p = para('CARDINAL PROTOCOL: ACTIVE<br/>STATUS: OPERATIONAL<br/>YIELD: 12.09%<br/>DURATION: 8Y<br/>COMPLIANCE: GREEN \u2713', st, PW - 6 * cm)
    p.drawOn(c, 3 * cm, PH * 0.66 - 1.0 * cm - p.height)
    st2 = S('en2', fontName='Mono', fontSize=7.5, leading=12, textColor=GREY, alignment=TA_CENTER)
    p = para('YELD: CHRONICLES OF THE FINANCIAL MARKET<br/>\u00a9 2026 SOLOMON VON HERCLESTEIN<br/>ALL RIGHTS RESERVED', st2, PW - 6 * cm)
    p.drawOn(c, 3 * cm, 3.2 * cm)

def draw_blank(c, pg):
    fill_bg(c)

def draw_placeholder(c, pg):
    fill_bg(c, col=Color(0.075, 0.075, 0.08))
    c.setStrokeColor(GOLD); c.setLineWidth(0.8); c.setDash(5, 4)
    c.rect(1.2 * cm, 1.4 * cm, PW - 2.4 * cm, PH - 2.8 * cm, stroke=1, fill=0); c.setDash()
    c.setFont('Sans-B', 7.5); c.setFillColor(RED); c.drawString(1.9 * cm, PH - 2.2 * cm, pg.get('tag', 'A PRODUZIR'))
    c.setFont('Sans', 7.5); c.setFillColor(GREY); c.drawRightString(PW - 1.9 * cm, PH - 2.2 * cm, pg['sec'].upper())
    st = S('pt', fontName='Serif-B', fontSize=22, leading=27, textColor=GOLD)
    p = para(pg['title'], st, PW - 5 * cm); y = PH - 3.4 * cm - p.height; p.drawOn(c, 2.5 * cm, y); y -= 14
    for t in pg.get('bullets', []):
        b = para('\u2022 ' + t, S('pb', fontName='Serif', fontSize=11, leading=15, textColor=CREAM, leftIndent=10, firstLineIndent=-10), PW - 5 * cm)
        y -= b.height; b.drawOn(c, 2.5 * cm, y); y -= 6

# ------------------------------------------------------------------ pagina de arte
def draw_art(c, pg):
    fill_bg(c)
    n = pg['art']; m = META[n]
    bx, by, bw, bh = M, SLUG_H, PW - 2 * M, PH - M - SLUG_H
    x, y, w, h, s = fit_box(m['w'], m['h'], bx, by, bw, bh)
    c.drawImage(ImageReader(src_path(n)), x, y, w, h)

def draw_spread_half(c, pg):
    fill_bg(c)
    n = pg['art']; m = META[n]
    bx, by, bw, bh = M, SLUG_H, 2 * PW - 2 * M, PH - M - SLUG_H
    x, y, w, h, s = fit_box(m['w'], m['h'], bx, by, bw, bh)
    off = 0 if pg['half'] == 'L' else PW
    c.saveState()
    p = c.beginPath(); p.rect(0, 0, PW, PH); c.clipPath(p, stroke=0, fill=0)
    c.drawImage(ImageReader(src_path(n)), x - off, y, w, h)
    c.restoreState()

# ------------------------------------------------------------------ paginacao da prosa
def prose_flowables():
    src = open('/mnt/user-data/uploads/vol01.html', encoding='utf-8').read()
    blk = re.search(r'const TEXT_PAGES = \{(.*?)\n\};', src, re.S).group(1)
    pages = {}
    for m in re.finditer(r"(\d+):\s*\{\s*part:\s*'((?:\\'|[^'])*)',\s*content:\s*`(.*?)`\s*\}", blk, re.S):
        pages[int(m.group(1))] = (m.group(2).replace("\\'", "'"), m.group(3))
    def clean(t):
        t = t.strip().replace('<strong>', '<b>').replace('</strong>', '</b>').replace('<br>', '<br/>')
        t = re.sub(r'&(?!amp;|lt;|gt;|#)', '&amp;', t)
        return t
    stN = S('narr', fontSize=11.5, leading=17.5, textColor=Color(0.80, 0.78, 0.72), spaceAfter=8)
    stD = S('dlg', fontSize=11.5, leading=17.5, textColor=Color(0.96, 0.95, 0.90), spaceAfter=8)
    stG = S('gold', fontName='Serif-I', fontSize=13, leading=19, textColor=GOLD, spaceAfter=12)
    stBig = S('big', fontName='Serif-B', fontSize=19, leading=25, textColor=GOLD, spaceAfter=10)
    stH = S('head', fontName='Sans-B', fontSize=8.5, leading=11, textColor=GOLD, spaceBefore=0, spaceAfter=0)
    stSys = S('sys', fontName='Mono', fontSize=9.5, leading=17, textColor=GREEN, spaceBefore=4, spaceAfter=10)
    out = []   # (kind, flowable)
    def heading(t):
        out.append(('head', Spacer(1, 16)))
        out.append(('head', Paragraph(t.upper(), stH)))
        out.append(('head', HRFlowable(width='100%', thickness=0.5, color=GOLD, spaceBefore=3, spaceAfter=12)))
    def add_elems(html_):
        for m in re.finditer(r'<(p|div)\s+class="([^"]*)"([^>]*)>(.*?)</\1>', html_, re.S):
            tag, cls, attrs, inner = m.groups()
            if cls == 'end-note':
                add_elems(inner); continue
            if cls == 'text-part':
                heading(clean(inner)); continue
            txt = clean(inner)
            if cls == 'sys':
                out.append(('norm', Paragraph(txt, stSys)))
            elif 'font-size:2' in attrs:
                out.append(('norm', Paragraph(txt, stBig)))
            elif 'var(--gold)' in attrs:
                out.append(('norm', Paragraph(txt, stG)))
            elif cls == 'dlg':
                out.append(('norm', Paragraph(txt, stD)))
            else:
                out.append(('norm', Paragraph(txt, stN)))
    for n in range(29, 35):
        part, content = pages[n]
        heading(part.replace("\\'", "'"))
        add_elems(content)
    # confere glifos
    alltxt = ''.join(getattr(f, 'text', '') or '' for _, f in out)
    miss = sorted({ch for ch in alltxt if ord(ch) > 127 and ord(ch) not in SERIF_CMAP and ch not in '\u2713'})
    log('glifos ausentes na serifa:', miss)
    return out

IN_, OUT_ = 2.7 * cm, 2.1 * cm
FRAME_W, FRAME_H = PW - IN_ - OUT_, PH - 2.4 * cm - 2.8 * cm

def paginate(items, fw, fh):
    """items: lista de (kind, flowable). Devolve lista de paginas [(flowable, y_offset_from_frame_bottom)]."""
    pages, cur, rem = [], [], fh
    q = list(items)
    def newpage():
        nonlocal cur, rem
        pages.append(cur); cur = []; rem = fh
    while q:
        kind, f = q.pop(0)
        if kind == 'head':
            # bloco de cabecalho: precisa de espaco para os 3 flowables + ~4 linhas
            blk = [f]
            while q and q[0][0] == 'head':
                blk.append(q.pop(0)[1])
            need = 0
            for b in blk:
                _, h = b.wrap(fw, fh); need += h + b.getSpaceAfter() + b.getSpaceBefore()
            if rem < need + 70 and cur:
                newpage()
            for b in blk:
                _, h = b.wrap(fw, fh)
                if cur == [] and isinstance(b, Spacer):
                    continue          # sem respiro no topo da pagina
                hh = h + b.getSpaceAfter() + b.getSpaceBefore()
                cur.append((b, rem - h - b.getSpaceBefore())); rem -= hh
            continue
        _, h = f.wrap(fw, rem)
        hh = h + f.getSpaceAfter()
        if hh <= rem:
            cur.append((f, rem - h)); rem -= hh; continue
        parts = f.split(fw, rem) if hasattr(f, 'split') else []
        if len(parts) >= 2:
            p0 = parts[0]; _, h0 = p0.wrap(fw, rem)
            cur.append((p0, rem - h0)); rem -= h0
            newpage()
            for r in reversed(parts[1:]):
                q.insert(0, ('norm', r))
            continue
        if cur:
            newpage(); q.insert(0, (kind, f)); continue
        cur.append((f, rem - h)); rem -= hh
    if cur:
        pages.append(cur)
    return pages

def draw_prose(c, pg):
    fill_bg(c)
    odd = pg['n'] % 2 == 1
    x0 = IN_ if odd else OUT_
    y0 = 2.8 * cm
    for f, y in pg['flow']:
        f.drawOn(c, x0, y0 + y)
    c.setFont('Sans', 8); c.setFillColor(GREY)
    c.drawCentredString(x0 + FRAME_W / 2, 1.5 * cm, str(pg['n']))

# ------------------------------------------------------------------ montagem do livro
def build_pages():
    P = []
    def add(**k):
        k['n'] = len(P) + 1; P.append(k); return k
    def next_no(): return len(P) + 1

    add(kind='text', fn=draw_halftitle, sec='Pre-textuais', label='Falsa folha de rosto', status='novo')
    add(kind='blank', fn=draw_blank, sec='Pre-textuais', label='Verso em branco', status='novo')
    add(kind='text', fn=draw_title, sec='Pre-textuais', label='Folha de rosto', status='novo',
        note='Definir titulo/subtitulo unicos: capa diz "Chronicles of the Financial Market / Project Cardinal - Vol. 1"; site diz "Chronicles of Financial Markets" e "Vol. 01: The Return".')
    add(kind='text', fn=draw_copyright, sec='Pre-textuais', label='Creditos + aviso de ficcao/riscos (rascunho)', status='novo',
        note='Preencher ISBN (CBL), editor/CNPJ, ficha catalografica. Aviso de ficcao/riscos e RASCUNHO: revisar com advogado.')
    fillers = ['Don\'t lose money.<br/>Time always works in your favor.',
               'Don\'t follow the herd,<br/>don\'t read the newspaper.<br/>They\'re always late.',
               'Create your route.<br/>Remember the Templars.']
    fi = 0
    for n in range(2, 27):
        spread = META[n]['ratio'] >= 1.4
        if spread and next_no() % 2 == 1:
            add(kind='text', fn=draw_filler, sec='Quadrinho', label='Respiro (paridade de espelho)', quote=fillers[fi % 3], status='novo',
                note='Pagina extra para que o proximo espelho caia em verso/recto corretos. Usar citacao ou arte extra.')
            fi += 1
        if spread:
            add(kind='art', fn=draw_spread_half, art=n, half='L', sec='Quadrinho', label=LABELS.get(n, f'Arte A{n:02d}'), status='arte', spread_art=True)
            add(kind='art', fn=draw_spread_half, art=n, half='R', sec='Quadrinho', label=LABELS.get(n, f'Arte A{n:02d}') + ' (cont.)', status='arte', spread_art=True)
        else:
            add(kind='art', fn=draw_art, art=n, sec='Quadrinho', label=LABELS.get(n, f'Arte A{n:02d}'), status='arte')
    if next_no() % 2 == 0:
        add(kind='blank', fn=draw_blank, sec='Quadrinho', label='Verso em branco', status='novo')
    add(kind='art', fn=draw_art, art=28, sec='Prosa', label=LABELS[28], status='arte')
    flow_pages = paginate(prose_flowables(), FRAME_W, FRAME_H)
    for fp in flow_pages:
        add(kind='prose', fn=draw_prose, flow=fp, sec='Prosa', label='Prosa "what I was thinking" (texto do vol01.html)', status='texto')
    P[-1]['note'] = 'Texto = versao do vol01.html (nao os JPG antigos 29-37). Pendente: revisao de EN nativo, tom/profanidade, "cigar" -> "pipe", Templarios, "Royal family in RJ".'
    # glossario (espelho) - precisa iniciar em pagina par
    if next_no() % 2 == 1:
        add(kind='blank', fn=draw_blank, sec='Glossario', label='Verso em branco', status='novo')
    add(kind='art', fn=draw_spread_half, art=27, half='L', sec='Glossario', label=LABELS[27], status='arte', spread_art=True)
    add(kind='art', fn=draw_spread_half, art=27, half='R', sec='Glossario', label=LABELS[27] + ' (cont.)', status='arte', spread_art=True)
    if next_no() % 2 == 0:
        add(kind='blank', fn=draw_blank, sec='Field Guide', label='Verso em branco', status='novo')
    fg = [
        ('Field Guide - divisoria', ['Abertura da secao: "o que o gibi nao mostra"', 'Tom: educativo, fora do universo ficcional']),
        ('Como funciona a NTN-B', ['IPCA + juro real: o que e "fixed" e o que depende da inflacao', 'Cupom semestral x principal no vencimento']),
        ('O diferencial: 12,09% x 4,25%', ['Conta passo a passo, com data-base explicita', 'Calculo correto de 8 anos (compostos) e premissas de impostos/taxas']),
        ('Cambio BRL/USD', ['O risco que a historia nao mostra', 'Exemplo numerico: mesmo juro, cambio diferente']),
        ('Marcacao a mercado e duration', ['Segurar ate o vencimento x vender antes', 'Grafico ilustrativo (arte nova)']),
        ('Acesso para nao residentes (CMN 4.373)', ['Conceito geral e limites; sem promessa de canal', 'Pontos para conversar com custodiante e advogado']),
        ('Riscos e avisos', ['Cambio, inflacao, juros, soberano, liquidez, tributacao', 'Aviso de nao-recomendacao em linguagem clara']),
        ('Glossario ampliado + referencias', ['Incluir: BRL/USD, duration, marcacao a mercado, tributacao', 'Corrigir "priod" e "Risk-Premium" duplicado do glossario atual']),
    ]
    for t, b in fg:
        add(kind='ph', fn=draw_placeholder, sec='Field Guide', label=t, title=t, bullets=b, tag='A PRODUZIR (texto + arte)', status='novo')
    for t, b in [('Dossie: Solomon Von Herclestein', ['Perfil do personagem em 1 pagina (voz, simbolos, regras do pai)', 'Arte: retrato limpo, sem lettering']),
                 ('Dossie: Valentim', ['Perfil do personagem (ironia, riqueza, "I know everything")', 'Arte: retrato limpo']),
                 ('Dossie: Passalacqua / Lago de Como', ['Local real do hotel: confirmar dados verificaveis ou ficcionalizar', 'Arte: paisagem em pagina inteira']),
                 ('Dossie: Torre Raphaella / Sao Paulo', ['Cenario do inicio da historia', 'Arte: skyline limpo, sem lettering'])]:
        add(kind='ph', fn=draw_placeholder, sec='Dossie', label=t, title=t, bullets=b, tag='A PRODUZIR (texto + arte)', status='novo')
    tail_n = 6
    g_count = TOTAL - tail_n - len(P)
    log('paginas da galeria:', g_count)
    assert g_count >= 2, f'sem espaco para a galeria ({g_count})'
    for i in range(g_count):
        add(kind='ph', fn=draw_placeholder, sec='Galeria', label=f'Galeria {i + 1}/{g_count}',
            title=f'Galeria {i + 1}/{g_count} - arte em pagina inteira',
            bullets=['Arte limpa (sem lettering) das paginas-chave, em alta resolucao', 'Ou concept art / esbocos / bastidores'],
            tag='A PRODUZIR (arte)', status='novo')
    assert next_no() % 2 == 1, 'nota do autor deve cair em recto'
    add(kind='art', fn=draw_art, art=38, sec='Pos-textuais', label=LABELS[38], status='arte')
    add(kind='ph', fn=draw_placeholder, sec='Pos-textuais', label='Sobre o autor', title='Sobre o autor',
        bullets=['Bio curta (alinhar credenciais ja decididas)', 'Foto (alta resolucao, CMYK)'], tag='A PRODUZIR (texto)', status='novo')
    add(kind='text', fn=draw_teaser, sec='Pos-textuais', label='Proximo volume (texto do vol01.html)', status='texto',
        note='Trocar "DM KEYWORD / COMING SOON" por QR code; evitar "em breve" sem data.')
    add(kind='ph', fn=draw_placeholder, sec='Pos-textuais', label='Onde continuar (QRs)', title='Onde continuar',
        bullets=['QR para o site / leitura online', 'QR para lista do Vol. 2 e para o Cardinal Framework', 'Substitui os links e botoes da versao web'],
        tag='A PRODUZIR (QR)', status='novo')
    add(kind='text', fn=draw_end, sec='Pos-textuais', label='Fecho / colofao (texto do vol01.html)', status='texto',
        note='Contem "COMPLIANCE: GREEN" e "YIELD 12.09%": manter so com aviso de ficcao/valores ilustrativos.')
    add(kind='blank', fn=draw_blank, sec='Pos-textuais', label='Verso final em branco', status='novo')
    assert len(P) == TOTAL, len(P)
    # anota ppi e pendencias
    for p in P:
        if p['kind'] == 'art' and 'art' in p:
            n = p['art']; sp = p.get('spread_art', False)
            p['ppi'] = round(eff_ppi(n, sp)); p['note'] = NOTES.get(n, p.get('note', ''))
            p['note'] = (p['note'] + ' ' if p['note'] else '') + f'Resolucao efetiva ~{p["ppi"]} ppi no tamanho final (alvo 300): ampliar ~{300 / p["ppi"]:.1f}x.'
    return P

# ------------------------------------------------------------------ renderizacao
def slug(c, p, x0=0):
    c.setFont('Sans', 6); 
    if p.get('ppi'):
        c.setFillColor(ppi_color(p['ppi'])); c.circle(x0 + 0.7 * cm, 0.26 * cm, 0.1 * cm, stroke=0, fill=1)
    c.setFillColor(GREY)
    c.drawString(x0 + 0.95 * cm, 0.2 * cm, f"p. {p['n']}  \u00b7  {p['sec']}  \u00b7  {p['label']}"[:95])

def render_single(path, P):
    c = canvas.Canvas(path, pagesize=(PW, PH))
    c.setTitle('YELD Vol.01 - boneca 21x28 cm'); c.setAuthor('Solomon Von Herclestein'); c.setSubject('Boneca de paginacao (80 pp.)')
    for p in P:
        c.saveState(); p['fn'](c, p); c.restoreState()
        if p['kind'] != 'prose':
            slug(c, p)
        c.showPage()
    c.save()

def draw_into(c, p, x0, y0):
    c.saveState()
    c.translate(x0, y0)
    pth = c.beginPath(); pth.rect(0, 0, PW, PH); c.clipPath(pth, stroke=0, fill=0)
    p['fn'](c, p)
    if p['kind'] != 'prose':
        slug(c, p)
    c.restoreState()

def caption(c, p, x0):
    st = S('cap', fontName='Sans', fontSize=7.5, leading=9.5, textColor=Color(0.80, 0.80, 0.80))
    stb = S('capb', fontName='Sans-B', fontSize=8, leading=10, textColor=GOLD)
    w = PW - 1.4 * cm
    y = STRIP - 0.35 * cm
    hd = para(f"p. {p['n']} - {p['label']}  [{p['status']}]", stb, w); y -= hd.height; hd.drawOn(c, x0 + 0.7 * cm, y)
    if p.get('note'):
        nt = para(p['note'], st, w)
        y -= nt.height + 1
        if y < 0.1 * cm:
            nt = para(p['note'][:260] + '...', st, w); y = STRIP - 0.35 * cm - hd.height - nt.height - 1
        nt.drawOn(c, x0 + 0.7 * cm, y)

def render_spreads(path, P, intro_pages):
    SW, SH = 2 * PW, PH + STRIP
    c = canvas.Canvas(path, pagesize=(SW, SH))
    c.setTitle('YELD Vol.01 - boneca em espelhos (spreads) 21x28 cm'); c.setAuthor('Solomon Von Herclestein')
    for ip in intro_pages:
        ip(c, SW, SH); c.showPage()
    spreads = [(None, P[0])] + [(P[i], P[i + 1]) for i in range(1, TOTAL - 1, 2)] + [(P[TOTAL - 1], None)]
    for l, r in spreads:
        c.setFillColor(Color(0.13, 0.13, 0.14)); c.rect(0, 0, SW, SH, stroke=0, fill=1)
        c.setFillColor(Color(0.07, 0.07, 0.075)); c.rect(0, 0, SW, STRIP, stroke=0, fill=1)
        for p, x0 in ((l, 0), (r, PW)):
            if p is not None:
                draw_into(c, p, x0, STRIP); caption(c, p, x0)
            else:
                c.setFillColor(Color(0.16, 0.16, 0.17)); c.rect(x0, STRIP, PW, PH, stroke=0, fill=1)
        c.setStrokeColor(Color(0.35, 0.35, 0.35)); c.setLineWidth(0.5); c.line(PW, STRIP, PW, SH)
        c.showPage()
    c.save()

def intro_pages(P):
    def page_map(c, SW, SH):
        c.setFillColor(BG); c.rect(0, 0, SW, SH, stroke=0, fill=1)
        c.setFillColor(GOLD); c.setFont('Serif-B', 26); c.drawString(2 * cm, SH - 2.6 * cm, 'YELD Vol. 01 - boneca 21 x 28 cm - 80 paginas')
        c.setFillColor(GREY); c.setFont('Sans', 9)
        c.drawString(2 * cm, SH - 3.4 * cm, 'Visao em espelhos (spreads): cada folha mostra as duas paginas que o leitor ve ao abrir o livro. Paginas 1 e 80 aparecem sozinhas.')
        # tabela de secoes
        secs = []
        for p in P:
            if not secs or secs[-1][0] != p['sec']:
                secs.append([p['sec'], p['n'], p['n']])
            else:
                secs[-1][2] = p['n']
        rows = [['Secao', 'Paginas', 'Qtd']] + [[s, f'{a}-{b}' if a != b else str(a), str(b - a + 1)] for s, a, b in secs]
        tb = Table(rows, colWidths=[8 * cm, 4 * cm, 2.5 * cm])
        tb.setStyle(TableStyle([('FONT', (0, 0), (-1, 0), 'Sans-B', 9), ('FONT', (0, 1), (-1, -1), 'Sans', 9),
                                ('TEXTCOLOR', (0, 0), (-1, 0), GOLD), ('TEXTCOLOR', (0, 1), (-1, -1), CREAM),
                                ('LINEBELOW', (0, 0), (-1, 0), 0.6, GOLD), ('LINEBELOW', (0, 1), (-1, -1), 0.25, DGREY),
                                ('BOTTOMPADDING', (0, 0), (-1, -1), 4), ('TOPPADDING', (0, 0), (-1, -1), 4)]))
        w, h = tb.wrap(0, 0); tb.drawOn(c, 2 * cm, SH - 4.4 * cm - h)
        # legenda
        y = SH - 4.4 * cm - h - 1.2 * cm
        leg = [
            '<b>Status</b>: [arte] = arte existente do pages.rar; [texto] = texto do vol01.html; [novo] = pagina a produzir (placeholder tracejado).',
            '<b>Bolinha no rodape</b> = resolucao efetiva da arte no tamanho final: vermelho &lt;150 ppi, ambar 150-225, verde &gt;=225 (alvo 300).',
            '<b>Espelhos</b>: 9 composicoes horizontais (8 do quadrinho + o glossario) foram posicionadas como pagina dupla (42x28 cm). Para cada espelho cair no par certo (verso+recto), foram inseridas paginas de respiro: pp. ' + ', '.join(str(p['n']) for p in P if p['label'].startswith('Respiro')) + '.',
            '<b>Quadradas (1:1)</b>: ficam com faixa preta acima/abaixo numa pagina 3:4. Opcoes: recompor em 3:4 ou 2 quadros por pagina.',
            '<b>Prosa</b> montada em fundo escuro para combinar com o resto; alternativa: papel creme (menos tinta e menos marca de uso).',
            '<b>Capa</b> (frente A01) nao esta no miolo: vai na capa dura (frente + lombada + quarta). Lombada de 80 pp.: ver gerador de capa da grafica/plataforma.',
            '<b>Sangria</b> (3 mm) nao esta aplicada nesta boneca; a arte final precisa de sangria e 300 ppi.',
        ]
        st = S('leg', fontName='Sans', fontSize=9, leading=13, textColor=CREAM)
        for t in leg:
            p_ = para(t, st, SW - 4 * cm); y -= p_.height; p_.drawOn(c, 2 * cm, y); y -= 7
    def page_pend(c, SW, SH):
        c.setFillColor(BG); c.rect(0, 0, SW, SH, stroke=0, fill=1)
        c.setFillColor(GOLD); c.setFont('Serif-B', 20); c.drawString(2 * cm, SH - 2.4 * cm, 'Pendencias conhecidas por pagina (arte e texto)')
        st = S('pd', fontName='Sans', fontSize=8, leading=10.5, textColor=CREAM)
        items = [p for p in P if p.get('note') and p['kind'] != 'ph']
        colw = (SW - 5 * cm) / 2
        xs = [2 * cm, 2 * cm + colw + 1 * cm]
        y = [SH - 3.4 * cm, SH - 3.4 * cm]; col = 0
        for p in items:
            t = f"<b>p. {p['n']} - {p['label']}</b>: {p['note']}"
            para_ = para(t, st, colw)
            if y[col] - para_.height < 1.5 * cm:
                col = 1 if col == 0 else 1
                if y[col] - para_.height < 1.5 * cm:
                    break
            y[col] -= para_.height; para_.drawOn(c, xs[col], y[col]); y[col] -= 5
    return [page_map, page_pend]

def render_csv(path, P):
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['pagina', 'lado', 'espelho', 'secao', 'item', 'status', 'fonte_arte', 'ppi_efetivo', 'ampliar_x_para_300ppi', 'pendencia'])
        for p in P:
            n = p['n']
            lado = 'recto (direita)' if n % 2 == 1 else 'verso (esquerda)'
            esp = f'{n}' if n in (1, TOTAL) else (f'{n}-{n + 1}' if n % 2 == 0 else f'{n - 1}-{n}')
            ppi = p.get('ppi', ''); amp = round(300 / ppi, 1) if ppi else ''
            fonte = ''
            if 'art' in p:
                fonte = 'page-38.jpg' if p['art'] == 38 else f'page-{p["art"]:02d}.jpg'
            w.writerow([n, lado, esp, p['sec'], p['label'], p['status'], fonte, ppi, amp, p.get('note', '')])

if __name__ == '__main__':
    P = build_pages()
    out = '/mnt/user-data/outputs/'
    import os; os.makedirs(out, exist_ok=True)
    render_single(out + 'YELD_Vol01_boneca_21x28.pdf', P)
    render_spreads(out + 'YELD_Vol01_boneca_espelhos.pdf', P, intro_pages(P))
    render_csv(out + 'YELD_Vol01_paginacao.csv', P)
    secs = {}
    for p in P: secs.setdefault(p['sec'], []).append(p['n'])
    for k, v in secs.items(): print(f'{k:14s} {v[0]}-{v[-1]}  ({len(v)})')
    print('total', len(P))
