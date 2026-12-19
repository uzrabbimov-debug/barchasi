# -*- coding: utf-8 -*-
"""Rufat Karimov shablonidagi «MAVZULASHGAN TEST SAVOLLARI» PDF chizgichi.
Foydalanish: python chiz_mtest.py <mavzular.json yoki papka> <chiqish.pdf> "<sinf fan sarlavhasi>"
Ma'lumot formati (namuna JS bilan bir xil): [{sar, qisqa, bet, testlar:[...], yozma:[...]}]
 testlar elementi: [savol, TO'G'RI, xato, xato, xato] yoki
   {t:'m', items:[3], desc:[6], ok, wrong:[3]}  — moslashtirish
   {t:'g', groups:[3], desc:[6], ok, wrong:[3]} — guruhlash
   {t:'k', items:[4], ok, wrong:[3]}             — ketma-ketlik
 yozma elementi: [mavzu, a-savol, b-savol, a-javob, b-javob]
"""
import json, sys, os, glob, hashlib, random
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, PageBreak,
                                Spacer, KeepTogether, FrameBreak, CondPageBreak)
from xml.sax.saxutils import escape

FD = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('Serif', FD + 'DejaVuSerif.ttf'))
pdfmetrics.registerFont(TTFont('SerifB', FD + 'DejaVuSerif-Bold.ttf'))
pdfmetrics.registerFont(TTFont('Sans', FD + 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('SansB', FD + 'DejaVuSans-Bold.ttf'))
from reportlab.lib.fonts import addMapping
pdfmetrics.registerFont(TTFont('SerifI', FD + 'DejaVuSerif-Italic.ttf'))
pdfmetrics.registerFont(TTFont('SerifBI', FD + 'DejaVuSerif-BoldItalic.ttf'))
addMapping('Serif', 0, 0, 'Serif'); addMapping('Serif', 1, 0, 'SerifB'); addMapping('Serif', 0, 1, 'SerifI'); addMapping('Serif', 1, 1, 'SerifBI')

BROWN = '#26150A'; OCHRA = '#B8771E'
S_Q = ParagraphStyle('q', fontName='Serif', fontSize=9.6, leading=12.2, spaceBefore=5)
S_O = ParagraphStyle('o', fontName='Serif', fontSize=9.4, leading=11.8, leftIndent=9)
S_SEC = ParagraphStyle('s', fontName='SansB', fontSize=11, leading=14, alignment=TA_CENTER,
                       textColor=BROWN, spaceBefore=6, spaceAfter=4, keepWithNext=1)
S_SUB = ParagraphStyle('ss', fontName='SansB', fontSize=10, leading=13, alignment=TA_CENTER,
                       textColor=OCHRA, spaceBefore=6, spaceAfter=3, keepWithNext=1)
S_K = ParagraphStyle('k', fontName='Serif', fontSize=9.2, leading=11.6, spaceBefore=2)
FOOT = 'Telegram: @karimovtarixchi | Bot: @uzzehn_bot | Telefon: +998 99 707 05 44'
L = 'ABCD'


def e(s):
    return escape(str(s))


def rng(key):
    return random.Random(int(hashlib.md5(key.encode('utf-8')).hexdigest()[:12], 16))


def shuffled(key, ok, wrongs):
    """To'g'ri javobni deterministik joylash; kalit harfini qaytaradi."""
    opts = [ok] + list(wrongs)
    r = rng(key); r.shuffle(opts)
    return opts, L[opts.index(ok)]


def q_block(n, stem_html, opts):
    parts = [Paragraph(f'<b>{n}.</b> {stem_html}', S_Q)]
    for i, o in enumerate(opts):
        parts.append(Paragraph(f'{L[i]}) {e(o)}', S_O))
    return KeepTogether(parts)


def build_topic(T):
    story, keys, izohlar = [], [], []
    story.append(Paragraph(e(T['sar']), S_SEC))
    story.append(Paragraph('I. Test savollari', S_SUB))
    n = 0
    for t in T['testlar']:
        n += 1
        if isinstance(t, list):
            stem, ok, *w = t
            opts, k = shuffled(T['qisqa'] + stem, ok, w)
            story.append(q_block(n, e(stem), opts)); keys.append((n, k))
        elif t['t'] == 'm':
            lines = '<br/>'.join(f'{i+1}) {e(x)}' for i, x in enumerate(t['items']))
            descs = '<br/>'.join(f'{"abcdef"[i]}) {e(x)}' for i, x in enumerate(t['desc']))
            stem = f'Moslikni aniqlang va mos berilgan javobni toping.<br/>{lines}<br/>{descs}'
            opts, k = shuffled(T['qisqa'] + lines, t['ok'], t['wrong'])
            story.append(q_block(n, stem, opts)); keys.append((n, k))
            pairs = []
            for p in t['ok'].split(','):
                a, b = p.strip().split('-')
                pairs.append(f"{t['items'][int(a)-1]} — {t['desc']['abcdef'.index(b.strip())]}")
            izohlar.append(f'<b>{n}. {k}) {e(t["ok"])}.</b> Izoh: ' + e('; '.join(pairs)) + '.')
        elif t['t'] == 'g':
            gl = '<br/>'.join(f'{"I"*(i+1) if i<3 else i+1}. {e(x)}' for i, x in enumerate(t['groups']))
            descs = '<br/>'.join(f'{"abcdef"[i]}) {e(x)}' for i, x in enumerate(t['desc']))
            stem = f'Ma’lumotlarni guruhlarga to‘g‘ri ajrating.<br/>{gl}<br/>{descs}'
            opts, k = shuffled(T['qisqa'] + gl + descs, t['ok'], t['wrong'])
            story.append(q_block(n, stem, opts)); keys.append((n, k))
            gs = []
            for gi, part in enumerate(t['ok'].split(';')):
                _, lets = part.strip().split('-', 1)
                items = [t['desc']['abcdef'.index(x.strip())] for x in lets.split(',')]
                gs.append(f"{'I'*(gi+1)} — " + '; '.join(items))
            izohlar.append(f'<b>{n}. {k}) {e(t["ok"])}.</b> Izoh: ' + e('. '.join(gs)) + '.')
        elif t['t'] == 'k':
            lines = '<br/>'.join(f'{i+1}) {e(x)}' for i, x in enumerate(t['items']))
            stem = t.get('savol') or 'Voqealarni xronologik ketma-ketlikda joylashtiring.'
            stem = f'{e(stem)}<br/>{lines}'
            opts, k = shuffled(T['qisqa'] + lines, t['ok'], t['wrong'])
            story.append(q_block(n, stem, opts)); keys.append((n, k))
            izohlar.append(f'<b>{n}. {k}) {e(t["ok"])}.</b>')
    story.append(Paragraph('II. Yozma testlar', S_SUB))
    for i, y in enumerate(T['yozma'], 1):
        story.append(KeepTogether([
            Paragraph(f'<b>{i}. {e(y[0])}</b>', S_Q),
            Paragraph(f'a) {e(y[1])} Javob: ______________________', S_O),
            Paragraph(f'b) {e(y[2])} Javob: ______________________', S_O)]))
    story.append(CondPageBreak(40 * mm))
    story.append(Paragraph('III. Javoblar kaliti va qisqa izohlar', S_SUB))
    story.append(Paragraph('  '.join(f'{a}–{b}' for a, b in keys), S_K))
    story.append(Paragraph(f'<i>Darslik: {e(T["qisqa"])}; {e(T.get("bet",""))}-b.</i>', S_K))
    for iz in izohlar:
        story.append(Paragraph(iz, S_K))
    story.append(Paragraph('<b>Yozma testlar javoblari</b>', S_K))
    for i, y in enumerate(T['yozma'], 1):
        story.append(Paragraph(f'{i}. a) {e(y[3])}; b) {e(y[4])}.', S_K))
    return story, len(keys)


def render(topics, out, title):
    W, H = A4
    m = 13 * mm; gap = 7 * mm
    cw = (W - 2 * m - gap) / 2
    fr = [Frame(m, 16 * mm, cw, H - 32 * mm, id='l', leftPadding=0, rightPadding=0),
          Frame(m + cw + gap, 16 * mm, cw, H - 32 * mm, id='r', leftPadding=0, rightPadding=0)]
    head = f'RUFAT KARIMOV. {title} MAVZULASHGAN TEST SAVOLLARI'

    def deco(c, d):
        c.saveState()
        c.setFillColor(BROWN); c.setFont('SansB', 9.5)
        c.drawCentredString(W / 2, H - 11 * mm, head)
        c.setStrokeColor(OCHRA); c.setLineWidth(1.2); c.line(m, H - 13 * mm, W - m, H - 13 * mm)
        c.line(m, 13.5 * mm, W - m, 13.5 * mm)
        c.setLineWidth(0.4); c.setStrokeColor('#C9B79C')
        c.line(W / 2, 17 * mm, W / 2, H - 16 * mm)
        c.setFillColor('#444444'); c.setFont('Sans', 7.8)
        c.drawCentredString(W / 2, 9.5 * mm, FOOT)
        c.drawCentredString(W / 2, 5.5 * mm, str(d.page))
        c.restoreState()

    doc = BaseDocTemplate(out, pagesize=A4, title=head, author='UZZEHN',
                          pageTemplates=[PageTemplate('p', fr, onPage=deco)])
    story, stat = [], []
    for i, T in enumerate(topics):
        if i:
            story.append(PageBreak())  # har § yangi sahifadan
        s, n = build_topic(T)
        story += s; stat.append((T['qisqa'], n, len(T['yozma'])))
    doc.build(story)
    return stat


def load(path):
    if os.path.isdir(path):
        fs = sorted(glob.glob(os.path.join(path, '*.json')),
                    key=lambda f: int(''.join(c for c in os.path.basename(f).split('_')[0] if c.isdigit()) or 0))
        return [json.load(open(f, encoding='utf-8')) for f in fs]
    d = json.load(open(path, encoding='utf-8'))
    return d if isinstance(d, list) else [d]


if __name__ == '__main__':
    topics = load(sys.argv[1])
    st = render(topics, sys.argv[2], sys.argv[3])
    for q, n, y in st:
        print(f'{q}: {n} test, {y} yozma')
