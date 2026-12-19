# -*- coding: utf-8 -*-
"""Vebinar taqdimoti — siyoh-ko'k dizayn tizimi, native PPTX.

HTML deck bilan bir xil 13 arxetip, bir xil paletka va ketma-ketlik.
Konvertatsiya yo'q: har element tahrirlanadigan shakl/matn qutisi,
formulalar esa shaffof PNG.

    python tools/materials/vebinar_kok_ppt.py          # matematika
    python tools/materials/vebinar_kok_ppt_fizika.py   # fizika
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).parent))
from formula_rasm import Rasmxona                  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
RENDER = ILDIZ / "brand" / "vebinar" / "render"

# ═══════════════════════════════════════════════════════════════
#  FAN SOZLAMALARI
# ═══════════════════════════════════════════════════════════════
FAN = "MATEMATIKA"
USTOZ = "Nodir Nasimov"
ADMIN = "@nnadminnn"
NARX, NARX_ESKI, KURS_KUN = "100 000", "599 000", 55

SERTIFIKAT = ILDIZ / "brand" / "vebinar" / "sertifikat" / "matematika"
SERTIFIKATLAR = [
    ("isrofilov.jpg", "Isrofilov Shohrux", "A+", "77,72 ball · 100%"),
    ("nasimov.jpg", "Nasimov Sadriddinxon", "B+", "63,88 ball · 98,28%"),
    ("hikmatullayev.jpg", "Hikmatullayev Nodirbek", "B+",
     "62,48 ball · 96,12%"),
    ("eshmurodov.jpg", "Eshmurodov Diyorbek", "B+", "60,27 ball · 92,72%"),
]

KURS_TARKIBI = [
    "Jonli darslar — har kuni, yozuvi bilan",
    "20 000+ test bazasi",
    "Mavzu qo'llanmalari (PDF)",
    "Mock imtihon — real format, real vaqt",
    "Zaif mavzu tahlili",
]

XARITA_45 = [
    "Eng katta va eng kichik qiymat", "Kasrlar ustida amallar (davriy)",
    "Nisbatga oid matnli masala", "Foizga oid masala",
    "Murakkab ildizlar", "Sonlarni taqqoslash", "Ildizli ifodalar",
    "Arifmetik progressiya", "Geometrik progressiya",
    "O'rniga qo'yish, ifodalash", "Sonning darajasi, algebraik ifodalar",
    "Trigonometriya (sodda)", "Trigonometriya (murakkab)",
    "Ko'rsatkichli tenglama", "Logarifmik tenglama",
    "Kvadrat tenglama, Viet teoremasi", "Ratsional tenglama",
    "Irratsional tengsizlik", "Ratsional tengsizlik",
    "Funksiya (juft, toq)", "Murakkab funksiya", "Hosila",
    "Integral (boshlang'ich funksiya)", "Burchaklar",
    "Uchburchak (mediana, perimetr)", "Aylana va uchburchak",
    "Parallelogramm yuzi", "Muntazam ko'pburchak va aylanalar",
    "Stereometriya (masofa)", "Vektorlar",
    "To'plamlar nazariyasi", "Ehtimollar nazariyasi",
    "Moslashtirish: stereometriya (yuz)",
    "Moslashtirish: stereometriya (hajm)", "Moslashtirish: foiz",
    "Ochiq: tenglama (ildizlar soni)", "Ochiq: trigonometrik tenglama",
    "Ochiq: funksiya grafigi", "Ochiq: hosila grafigi",
    "Ochiq: integral (shakl yuzi)", "Ochiq: geometriya (aylana)",
    "Ochiq: geometriya (kvadrat)", "Ochiq: geometriya (koordinata)",
    "Ochiq: stereometriya (piramida)", "Ochiq: ekstremumga oid masala",
]

CHIQISH = ILDIZ / "brand" / "vebinar" / "Matematika-vebinar.pptx"
FORMULA_PAPKA = ILDIZ / "brand" / "vebinar" / "_formula_kok"


def olcha():
    from vebinar_matematika import olcha as _o
    return _o()


# ═══════════════════════════════════════════════════════════════
#  DIZAYN TIZIMI
# ═══════════════════════════════════════════════════════════════
FON = RGBColor(0x0B, 0x24, 0x47)
FON2 = RGBColor(0x10, 0x31, 0x5C)
GRAD1 = RGBColor(0x06, 0x0E, 0x1C)
GRAD2 = RGBColor(0x12, 0x30, 0x57)
OQ = RGBColor(0xFF, 0xFF, 0xFF)
MUZ = RGBColor(0xE0, 0xF2, 0xFE)
AKS = RGBColor(0x38, 0xBD, 0xF8)
AKS2 = RGBColor(0x7D, 0xD3, 0xFC)
KUMUSH = RGBColor(0xCB, 0xD5, 0xE1)
QIZIL = RGBColor(0xE2, 0x3A, 0x2E)
MATN2 = RGBColor(0xBF, 0xD3, 0xEA)
QORA = RGBColor(0x0F, 0x17, 0x2A)
KUL = RGBColor(0x5B, 0x6B, 0x80)
PILL_MATN = RGBColor(0x06, 0x24, 0x3B)

# Montserrat o'rnatilmagan — Segoe UI oilasi aynan shu tarhda chiziladi.
SARL = "Segoe UI Black"
YARIM = "Segoe UI Semibold"
MATN = "Segoe UI"

EN, BO = Inches(13.333), Inches(7.5)
CHET = Inches(0.556)                     # 80 px
KEN = EN - CHET * 2

# px -> pt (1920 px = 13.333 in)
def pt(px: float) -> float:
    return px * 0.75


def inx(px: float):
    return Inches(px / 144.0)


# ═══════════════════════════════════════════════════════════════
#  ASOSIY CHIZUVCHILAR
# ═══════════════════════════════════════════════════════════════
def yangi(prs, *, fon=None, gradient=False):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    sh = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EN, BO)
    sh.shadow.inherit = False
    sh.line.fill.background()
    if gradient:
        sh.fill.gradient()
        sh.fill.gradient_angle = 160.0
        sh.fill.gradient_stops[0].color.rgb = GRAD1
        sh.fill.gradient_stops[0].position = 0.0
        sh.fill.gradient_stops[1].color.rgb = GRAD2
        sh.fill.gradient_stops[1].position = 1.0
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fon or FON
    return sl


def quti(sl, x, y, w, h, *, fon=None, chiziq=None, qalinlik=1.0,
         shakl=MSO_SHAPE.RECTANGLE, radius=None):
    sh = sl.shapes.add_shape(shakl, int(x), int(y), int(w), int(h))
    sh.shadow.inherit = False
    if radius is not None and sh.adjustments:
        sh.adjustments[0] = radius
    if fon is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fon
    if chiziq is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = chiziq
        sh.line.width = Pt(qalinlik)
    return sh


def karta(sl, x, y, w, h, *, fon=None, r_px=24):
    """Oq yumaloq karta — dizayn tizimidagi asosiy element."""
    r = min(0.5, float(inx(r_px)) / max(float(min(w, h)), 1.0))
    return quti(sl, x, y, w, h, fon=fon or OQ,
                shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=r)


def matnli(sl, x, y, w, h, txt, *, shrift=MATN, olcham=24, rang=OQ,
           qalin=False, tekis=PP_ALIGN.LEFT, oraliq=1.35, katta=False,
           ustun=MSO_ANCHOR.TOP, kursiv=False, chizib=False):
    tb = sl.shapes.add_textbox(int(x), int(y), int(w), int(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ustun
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = tekis
    p.line_spacing = oraliq
    r = p.add_run()
    r.text = txt.upper() if katta else txt
    r.font.name = shrift
    r.font.size = Pt(olcham)
    r.font.bold = qalin
    r.font.italic = kursiv
    r.font.color.rgb = rang
    if chizib:
        r.font._rPr.set("strike", "sngStrike")
    return tb


def pill(sl, x, y, txt, *, fon=AKS, rang=PILL_MATN, olcham=18,
         bal_px=48, chet_px=26):
    """Yumaloq badge. Kengligi matnga qarab hisoblanadi."""
    h = inx(bal_px)
    w = inx(chet_px * 2) + Inches(olcham * 0.0105 * len(txt))
    quti(sl, x, y, w, h, fon=fon, shakl=MSO_SHAPE.ROUNDED_RECTANGLE,
         radius=0.5)
    matnli(sl, x, y, w, h, txt, shrift=YARIM, olcham=olcham, rang=rang,
           qalin=True, tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
    return w


def doira(sl, x, y, d, txt, *, fon=AKS, rang=PILL_MATN, olcham=22):
    quti(sl, x, y, d, d, fon=fon, shakl=MSO_SHAPE.OVAL)
    matnli(sl, x, y, d, d, txt, shrift=SARL, olcham=olcham, rang=rang,
           qalin=True, tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)


def render(sl, nom, x, y, w, h):
    """3D render; fayl bo'lmasa — punktir bo'sh joy."""
    yol = RENDER / nom
    if yol.exists():
        from PIL import Image as _Im
        with _Im.open(yol) as im:
            iw, ih = im.size
        k = min(w / iw, h / ih)
        sl.shapes.add_picture(str(yol), int(x + (w - iw * k) / 2),
                              int(y + (h - ih * k) / 2),
                              width=int(iw * k), height=int(ih * k))
    else:
        sh = quti(sl, x, y, w, h, fon=None,
                  chiziq=RGBColor(0x2E, 0x5A, 0x8C), qalinlik=1.5,
                  shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
        sh.line.dash_style = 4          # MSO_LINE_DASH_STYLE.DASH
        matnli(sl, x, y, w, h, nom, shrift=MATN, olcham=13,
               rang=RGBColor(0x4F, 0x7C, 0xAE), tekis=PP_ALIGN.CENTER,
               ustun=MSO_ANCHOR.MIDDLE)


def izohla(sl, txt):
    sl.notes_slide.notes_text_frame.text = re.sub(r"<[^>]+>", "", txt)


def rasmla(sl, rx, kalit, x, y, *, eng_ken=None, eng_bal=None, markaz=None):
    w, h = rx.olcham[kalit]
    k = 1.0
    if eng_ken and w > eng_ken:
        k = min(k, eng_ken / w)
    if eng_bal and h > eng_bal:
        k = min(k, eng_bal / h)
    W, H = Inches(w * k), Inches(h * k)
    ust = int(y if markaz is None else y + (markaz - H) / 2)
    sl.shapes.add_picture(str(rx.yol(kalit)), int(x), ust, width=W, height=H)
    return H


# ═══════════════════════════════════════════════════════════════
#  SLAYDLAR — 13 arxetip
# ═══════════════════════════════════════════════════════════════
def s_muqova(prs):
    sl = yangi(prs, gradient=True)
    matnli(sl, CHET, inx(300), KEN, inx(200), FAN, shrift=SARL,
           olcham=pt(150), rang=OQ, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.0)
    matnli(sl, CHET, inx(500), KEN, inx(90), "MILLIY SERTIFIKAT",
           shrift=SARL, olcham=pt(66), rang=AKS2, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.0)
    matnli(sl, CHET, inx(586), KEN, inx(90), "ONLAYN VEBINAR",
           shrift=SARL, olcham=pt(66), rang=AKS2, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.0)
    matnli(sl, CHET, inx(730), KEN, inx(50), USTOZ, shrift=MATN,
           olcham=pt(34), rang=MATN2, katta=True, tekis=PP_ALIGN.CENTER)
    izohla(sl, "Efirni shu slayddan boshlang. Salomlashing, ismingizni "
               "ayting va darrov qoidani belgilang: nazariya yo'q, faqat "
               "real savollar. Chatdan ovoz tekshiruvini so'rang.")


def s_reja(prs, band):
    sl = yangi(prs)
    matnli(sl, CHET, inx(96), KEN, inx(130), "BUGUN", shrift=SARL,
           olcham=pt(96), rang=OQ, qalin=True, oraliq=1.06)
    y = inx(300)
    for i, (b, t) in enumerate(band):
        oxirgi = i == len(band) - 1
        h = inx(132)
        quti(sl, CHET, y, KEN, h, fon=RGBColor(0x14, 0x38, 0x63),
             chiziq=RGBColor(0x28, 0x55, 0x84), qalinlik=1.0,
             shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.16)
        doira(sl, CHET + inx(34), y + (h - inx(64)) / 2, inx(64), str(i + 1))
        matnli(sl, CHET + inx(128), y + inx(24), KEN - inx(180), inx(56), b,
               shrift=SARL, olcham=pt(44), rang=QIZIL if oxirgi else OQ,
               qalin=True, kursiv=oxirgi, oraliq=1.0)
        matnli(sl, CHET + inx(128), y + inx(82), KEN - inx(180), inx(36), t,
               shrift=MATN, olcham=pt(26), rang=MATN2, oraliq=1.0)
        y += inx(158)
    izohla(sl, "Rejani sanab o'ting, lekin vaqt aytmang. To'rtinchi bandda "
               "to'xtang: maxsus taklif faqat efir oxirida bo'ladi. Bu — "
               "odamlarni oxirigacha ushlab turadigan yagona sabab.")


def s_ilmoq(prs, sarl, past, rasm_nomi, izoh):
    sl = yangi(prs)
    # Sarlavha uzunligiga qarab shrift va matn boshlanishi moslashadi
    qator = max(1, round(len(sarl) / 26))
    olch = 88 if qator <= 2 else 74
    bal = qator * olch * 1.12
    ust = inx(max(200, 540 - bal / 2))
    matnli(sl, CHET, ust, inx(1020), inx(bal), sarl, shrift=SARL,
           olcham=pt(olch), rang=OQ, qalin=True, katta=True, oraliq=1.06)
    matnli(sl, CHET, ust + inx(bal + 40), inx(1020), inx(120), past,
           shrift=MATN, olcham=pt(34), rang=MATN2, oraliq=1.35)
    render(sl, rasm_nomi, inx(1290), inx(240), inx(520), inx(600))
    izohla(sl, izoh)


def s_savol(prs, m, tartib, jami, rx):
    """Oq varaq: savol, to'rt variant va yechish uchun bo'sh maydon."""
    sl = yangi(prs, fon=OQ)
    ix, iw = inx(130), EN - inx(260)

    rasmla(sl, rx, m["k_sav"], ix, inx(90),
           eng_ken=iw / 914400, eng_bal=1.9)

    vw = (iw - inx(60)) / 2
    for i, kal in enumerate(m["k_var"]):
        x = ix + (vw + inx(60)) * (i % 2)
        y = inx(420) + inx(130) * (i // 2)
        doira(sl, x, y + inx(4), inx(66), "ABCD"[i], fon=FON, rang=OQ,
              olcham=pt(30))
        rasmla(sl, rx, kal, x + inx(94), y,
               eng_ken=(vw - inx(104)) / 914400, eng_bal=0.72,
               markaz=inx(74))

    # ── yechish maydoni ──
    my = inx(700)
    matnli(sl, ix, my, inx(600), inx(34), "YECHIM MAYDONI", shrift=YARIM,
           olcham=pt(20), rang=RGBColor(0x94, 0xA3, 0xB8), qalin=True,
           katta=True)
    for k in range(4):
        quti(sl, ix, my + inx(72 + 76 * k), iw, Emu(9525),
             fon=RGBColor(0xE2, 0xE8, 0xF0))

    javob = re.sub("<[^>]+>", "", m["javob"]).replace("&nbsp;", " ")
    izoh = re.sub("<[^>]+>", "", m["izoh"] or "")
    izohla(sl, "%s (%d / %d, MS %s, %s) To'g'ri javob: %s) %s. "
               "60 soniya bering, chatdagi javoblarni o'qing, keyin "
               "yechim maydonida yozib yeching."
               % (izoh, tartib, jami, m["orin"], m["daraja"],
                  "ABCD"[m["togri"]], javob.strip()))


def s_cta(prs, sarl, izoh):
    sl = yangi(prs, fon=FON2)
    matnli(sl, CHET, inx(340), inx(1020), inx(260), sarl, shrift=SARL,
           olcham=pt(88), rang=OQ, qalin=True, katta=True, oraliq=1.06)
    pill(sl, CHET, inx(640), "Chatga + qoldiring", olcham=pt(32),
         bal_px=76, chet_px=40)
    render(sl, "kursor.png", inx(1290), inx(280), inx(520), inx(520))
    izohla(sl, izoh)


def s_balki(prs, bubble, zarba, izoh):
    sl = yangi(prs, fon=FON2)
    matnli(sl, CHET, inx(110), KEN, inx(130), "BALKI…", shrift=SARL,
           olcham=pt(96), rang=OQ, qalin=True, oraliq=1.0)
    y = inx(290)
    for i, b in enumerate(bubble):
        x = CHET + inx(180) * i
        w = inx(760)
        h = inx(104)
        quti(sl, x, y, w, h, fon=RGBColor(0x1B, 0x46, 0x77),
             chiziq=RGBColor(0x35, 0x6E, 0xA4), qalinlik=1.0,
             shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.14)
        matnli(sl, x + inx(36), y, w - inx(72), h, b, shrift=MATN,
               olcham=pt(38), rang=RGBColor(0xDC, 0xEB, 0xFA),
               ustun=MSO_ANCHOR.MIDDLE, oraliq=1.1)
        y += inx(130)
    matnli(sl, CHET, inx(760), KEN, inx(100), zarba, shrift=SARL,
           olcham=pt(64), rang=AKS2, qalin=True, oraliq=1.0)
    render(sl, "savol-kichik.png", inx(1400), inx(300), inx(400), inx(400))
    izohla(sl, izoh)


def s_silabus(prs):
    sl = yangi(prs)
    matnli(sl, CHET, inx(70), KEN, inx(100), "45 SAVOL — UCH BOSQICH",
           shrift=SARL, olcham=pt(66), rang=OQ, qalin=True, katta=True,
           oraliq=1.0)
    ust = (("C, C+ DARAJA", 1, 15, "Birinchi 15 kun"),
           ("B, B+ DARAJA", 16, 30, "Ikkinchi 15 kun"),
           ("A, A+ DARAJA", 31, 45, "Oxirgi 15 kun"))
    w = (KEN - inx(68)) / 3
    for k, (nom, a, b, kun) in enumerate(ust):
        x = CHET + (w + inx(34)) * k
        y, h = inx(200), inx(800)
        karta(sl, x, y, w, h)
        matnli(sl, x + inx(30), y + inx(24), w - inx(60), inx(46), nom,
               shrift=SARL, olcham=pt(32), rang=QORA, qalin=True,
               oraliq=1.0)
        pill(sl, x + inx(30), y + inx(80), kun, olcham=pt(17), bal_px=34,
             chet_px=18)
        yy = y + inx(140)
        qat = (h - inx(160)) / 15
        for i in range(a, b + 1):
            matnli(sl, x + inx(30), yy, inx(40), qat, str(i), shrift=YARIM,
                   olcham=pt(19), rang=AKS, qalin=True,
                   ustun=MSO_ANCHOR.MIDDLE)
            matnli(sl, x + inx(72), yy, w - inx(102), qat,
                   XARITA_45[i - 1], shrift=MATN, olcham=pt(19), rang=QORA,
                   ustun=MSO_ANCHOR.MIDDLE, oraliq=1.0)
            if i < b:
                quti(sl, x + inx(30), yy + qat - Emu(6350), w - inx(60),
                     Emu(6350), fon=RGBColor(0xE8, 0xEE, 0xF6))
            yy += qat
    izohla(sl, "Bu — vebinarning eng ishonchli slaydi. Bu ro'yxatni men "
               "o'ylab topmadim, u rasmiy spetsifikatsiyadan olingan. Har "
               "ustunni besh soniyada sanab o'ting, batafsil o'qimang.")


def s_mahsulot(prs):
    sl = yangi(prs)
    matnli(sl, CHET, inx(200), inx(1000), inx(130), "KURSGA NIMA KIRADI",
           shrift=SARL, olcham=pt(88), rang=OQ, qalin=True, katta=True,
           oraliq=1.06)
    y = inx(380)
    for x_ in KURS_TARKIBI:
        quti(sl, CHET + inx(4), y + inx(14), inx(26), inx(26), fon=AKS,
             shakl=MSO_SHAPE.OVAL)
        matnli(sl, CHET + inx(56), y, inx(940), inx(56), x_, shrift=MATN,
               olcham=pt(38), rang=RGBColor(0xE6, 0xF1, 0xFB), oraliq=1.1)
        y += inx(88)
    render(sl, "kitob.png", inx(1240), inx(160), inx(580), inx(760))
    izohla(sl, "Har bandni bir jumlada ayting. Eng kuchlisi — zaif mavzu "
               "tahlili: bu sizning o'zingiz sezmagan bo'shliqni "
               "ko'rsatadi. Unga ko'proq vaqt bering.")


def s_isbot(prs):
    sl = yangi(prs, fon=FON2)
    matnli(sl, CHET, inx(70), KEN, inx(120), "SHOGIRDLARIM NATIJALARI",
           shrift=SARL, olcham=pt(72), rang=OQ, qalin=True, katta=True,
           oraliq=1.0)
    n = max(len(SERTIFIKATLAR), 1)
    w = (KEN - inx(30) * (n - 1)) / n
    for i, (fayl, ism, daraja, ball) in enumerate(SERTIFIKATLAR):
        x, y, h = CHET + (w + inx(30)) * i, inx(230), inx(760)
        karta(sl, x, y, w, h)
        yol = SERTIFIKAT / fayl
        rh = inx(480)
        if yol.exists():
            from PIL import Image as _Im
            with _Im.open(yol) as im:
                iw, ih = im.size
            k = min((w - inx(56)) / iw, rh / ih)
            sl.shapes.add_picture(str(yol), int(x + (w - iw * k) / 2),
                                  int(y + inx(28)),
                                  width=int(iw * k), height=int(ih * k))
        else:
            quti(sl, x + inx(28), y + inx(28), w - inx(56), rh,
                 fon=RGBColor(0xEE, 0xF3, 0xF9))
        matnli(sl, x + inx(20), y + inx(530), w - inx(40), inx(40), ism,
               shrift=YARIM, olcham=pt(24), rang=QORA, qalin=True,
               tekis=PP_ALIGN.CENTER)
        matnli(sl, x, y + inx(578), w, inx(70), daraja, shrift=SARL,
               olcham=pt(46), rang=FON, qalin=True, tekis=PP_ALIGN.CENTER,
               oraliq=1.0)
        matnli(sl, x, y + inx(660), w, inx(36), ball, shrift=MATN,
               olcham=pt(20), rang=KUL, tekis=PP_ALIGN.CENTER)
    izohla(sl, "Sertifikat raqamlarini ovoz chiqarib o'qing — ularni har "
               "kim tekshira oladi. Bular o'tgan yilgi shogirdlarim; ular "
               "sizdan aqlliroq emas, shunchaki oldinroq boshlashdi.")


def s_narx(prs):
    sl = yangi(prs)
    kunlik = int(round(int(NARX.replace(" ", "")) / KURS_KUN))
    matnli(sl, CHET, inx(180), inx(1000), inx(130), "KUNIGA QANCHA?",
           shrift=SARL, olcham=pt(88), rang=OQ, qalin=True, katta=True,
           oraliq=1.06)
    kx, ky, kw, kh = CHET, inx(340), inx(880), inx(420)
    karta(sl, kx, ky, kw, kh, fon=MUZ)
    matnli(sl, kx + inx(52), ky + inx(44), kw - inx(104), inx(50),
           "%s so'm : %d kun" % (NARX, KURS_KUN), shrift=MATN,
           olcham=pt(34), rang=RGBColor(0x43, 0x60, 0x7F), oraliq=1.0)
    matnli(sl, kx + inx(52), ky + inx(108), kw - inx(104), inx(180),
           "{:,}".format(kunlik).replace(",", " "), shrift=SARL,
           olcham=pt(132), rang=FON, qalin=True, oraliq=1.0)
    matnli(sl, kx + inx(52), ky + inx(300), kw - inx(104), inx(56),
           "so'm / kuniga", shrift=YARIM, olcham=pt(32),
           rang=RGBColor(0x43, 0x60, 0x7F), qalin=True, oraliq=1.0)
    matnli(sl, CHET, ky + kh + inx(40), inx(880), inx(60),
           "Bir piyola choy pulicha.", shrift=MATN, olcham=pt(30),
           rang=MATN2)
    render(sl, "choy.png", inx(1290), inx(240), inx(520), inx(620))
    izohla(sl, "Hisobni ekranda ovoz chiqarib bajaring — tayyor natijani "
               "ko'rsatmang. Katta raqamni kunlik chiqimga aylantirish "
               "narxni qabul qilishning eng oson yo'li.")


def s_qaror(prs):
    sl = yangi(prs, gradient=True)
    matnli(sl, CHET, inx(260), inx(1000), inx(50),
           "Bugungi darajani o'zgartirish uchun", shrift=MATN,
           olcham=pt(30), rang=MATN2, oraliq=1.0)
    matnli(sl, CHET, inx(330), inx(1000), inx(280),
           "BUGUN YANGI QAROR KERAK", shrift=SARL, olcham=pt(96),
           rang=OQ, qalin=True, katta=True, oraliq=1.06)
    matnli(sl, CHET, inx(640), inx(940), inx(140),
           "Bugun qaror qilmasangiz, bir yildan keyin ham shu joyda "
           "bo'lasiz. Tanlov sizniki.", shrift=MATN, olcham=pt(34),
           rang=MATN2, oraliq=1.35)
    render(sl, "zinapoya.png", inx(1290), inx(240), inx(520), inx(600))
    izohla(sl, "Ovozni pasaytiring va sekin gapiring. Bu slayd bosim "
               "o'tkazish uchun emas — mas'uliyatni odamning o'ziga "
               "qaytarish uchun. Oxirgi jumladan keyin uch soniya jim "
               "turing.")


def s_oferta(prs):
    sl = yangi(prs)
    kx, ky, kw, kh = CHET, inx(220), inx(1000), inx(500)
    karta(sl, kx, ky, kw, kh, fon=MUZ)
    matnli(sl, kx + inx(52), ky + inx(44), kw - inx(104), inx(120),
           "EFIR TUGAGUNCHA JOYINI BAND QILGANLAR UCHUN", shrift=YARIM,
           olcham=pt(34), rang=RGBColor(0x2A, 0x4A, 0x6B), qalin=True,
           oraliq=1.24)
    matnli(sl, kx + inx(52), ky + inx(190), kw - inx(104), inx(70),
           NARX_ESKI + " so'm", shrift=MATN, olcham=pt(44),
           rang=RGBColor(0x7C, 0x8E, 0xA3), chizib=True, oraliq=1.0)
    matnli(sl, kx + inx(52), ky + inx(270), kw - inx(104), inx(180),
           NARX + " so'm", shrift=SARL, olcham=pt(110), rang=FON,
           qalin=True, oraliq=1.0)
    pill(sl, CHET, inx(770), "Izohlarda «5» raqamini qoldiring!",
         olcham=pt(32), bal_px=76, chet_px=40)
    render(sl, "savol-katta.png", inx(1300), inx(200), inx(520), inx(620))
    izohla(sl, "Chegirmani aniq ayting: odatdagi narx %s so'm, bugun "
               "efirda bo'lganlar uchun %s so'm. Keyin izohga «5» yozishni "
               "so'rang va sanab turing." % (NARX_ESKI, NARX))


def s_tolov(prs):
    sl = yangi(prs)
    kx, kw = CHET + inx(240), KEN - inx(480)
    ky, kh = inx(130), inx(820)
    karta(sl, kx, ky, kw, kh)
    matnli(sl, kx, ky + inx(46), kw, inx(70), "RO'YXATDAN O'TISH",
           shrift=SARL, olcham=pt(44), rang=FON, qalin=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.0)
    y = ky + inx(160)
    for i, q in enumerate(("Adminga yozing", "To'lovni amalga oshirasiz",
                           "Yopiq kanalga qo'shilasiz")):
        h = inx(96)
        quti(sl, kx + inx(60), y, kw - inx(120), h,
             fon=RGBColor(0xF1, 0xF6, 0xFC),
             shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
        doira(sl, kx + inx(88), y + (h - inx(56)) / 2, inx(56), str(i + 1),
              fon=FON, rang=OQ, olcham=pt(26))
        matnli(sl, kx + inx(170), y, kw - inx(240), h, q, shrift=YARIM,
               olcham=pt(36), rang=QORA, qalin=True,
               ustun=MSO_ANCHOR.MIDDLE, oraliq=1.0)
        y += inx(120)
    matnli(sl, kx, y + inx(40), kw, inx(130), ADMIN, shrift=SARL,
           olcham=pt(88), rang=FON, qalin=True, tekis=PP_ALIGN.CENTER,
           oraliq=1.0)
    matnli(sl, kx, y + inx(180), kw, inx(50),
           "To'lov ma'lumotlarini admin shaxsan yuboradi.", shrift=MATN,
           olcham=pt(26), rang=KUL, tekis=PP_ALIGN.CENTER)
    izohla(sl, "Admin manzilini ovoz chiqarib ikki marta o'qing va ekranni "
               "uzoq ushlang — odamlar skrinshot oladi. To'lov "
               "tafsilotlarini adminning o'zi yuboradi.")


# ═══════════════════════════════════════════════════════════════
#  YIG'ISH
# ═══════════════════════════════════════════════════════════════
def formulalar(ms):
    rx = Rasmxona(FORMULA_PAPKA)
    ich_pt = (KEN - inx(128)) / 12700
    for m in ms:
        m["k_sav"] = rx.qosh(m["sav_tex"], pt=30, en_pt=ich_pt,
                             matn_rangi="matnrang",
                             formula_rangi="matnrang")
        m["k_var"] = [rx.qosh(v, pt=26, en_pt=ich_pt / 2 - 80,
                              matn_rangi="matnrang",
                              formula_rangi="matnrang")
                      for v in m["var_tex"]]
    rx.yasa()
    print("formula bo'laklari:", len(rx.buyurtma))
    return rx


def qur():
    ms = olcha()
    jami = len(ms)
    rx = formulalar(ms)

    prs = Presentation()
    prs.slide_width, prs.slide_height = EN, BO

    s_muqova(prs)
    s_reja(prs, [
        ("%d ta real savol" % jami, "Imtihon bazasidan — birga yechamiz"),
        ("Har savol imtihonning qayerida",
         "Rasmiy spetsifikatsiya bo'yicha"),
        ("%d kunlik tayyorgarlik tizimi" % KURS_KUN,
         "C dan A+ gacha bosqichma-bosqich"),
        ("Efir oxirida maxsus taklif", "Faqat oxirigacha qolganlar uchun"),
    ])
    s_ilmoq(prs, "45 SAVOLNING YARMI QAYERGA YO'QOLADI?",
            "Bilim yetmagani uchun emas — usul yetmagani uchun.",
            "chaqmoq.png",
            "Auditoriyaning og'rig'ini nomlang: ko'pchilik nazariyani "
            "biladi, lekin imtihonda vaqt yetmaydi. Bu jumla butun "
            "vebinarning va'dasi.")

    for i, m in enumerate(ms):
        s_savol(prs, m, i + 1, jami, rx)
        if i == 4:
            s_cta(prs, "YECHA OLDINGIZMI?",
                  "Chatdagi javoblarni ovoz chiqarib o'qing va ikki-uch "
                  "kishini ism bilan maqtang. Bu qolganlarni ham yozishga "
                  "undaydi.")
        elif i == 9:
            s_cta(prs, "QIYINLASHDIMI?",
                  "Endi qiyinroq bo'ladi deb ogohlantiring. Qiyinlik — "
                  "qiymat belgisi: odam qiyin savolni yechganda o'ziga "
                  "ishonchi ortadi.")
        elif i == 14:
            s_ilmoq(prs, "KO'PCHILIK AYNAN SHU YERDA TO'XTAYDI",
                    "Qolgan savollar A darajani hal qiladi.", "soat.png",
                    "Ikkinchi ilmoq. Shu yergacha yechganlar allaqachon B "
                    "darajada, keyingilari A uchun. Chatdan kim davom "
                    "etayotganini so'rang.")

    s_balki(prs, ["«Vaqtim yo'q edi…»",
                  "«O'zim mustaqil o'rganaman dedim…»",
                  "«Keyingi yilga qoldiraman…»"],
            "Vaqt ortga qaytmaydi.",
            "Sekin gapiring. Har jumlani o'qib, bir soniya pauza qiling. "
            "Odamlar o'z fikrini eshitadi — qarshilik shu yerda sinadi.")
    s_silabus(prs)
    s_mahsulot(prs)
    if SERTIFIKATLAR:            # sertifikat yo'q bo'lsa slayd tushiriladi
        s_isbot(prs)
    s_narx(prs)
    s_qaror(prs)
    s_oferta(prs)
    s_tolov(prs)
    s_cta(prs, "SHUNDAY NATIJA XOHLAYDIGANLAR BORMI?",
          "Yakuniy chaqiriq. Plyuslarni sanab turing va har beshtasidan "
          "keyin adminni eslating. Efirni shu slaydda ushlab turing.")

    nishon = None
    for i in range(6):
        nom = CHIQISH if i == 0 else CHIQISH.with_name(
            "%s-yangi%s%s" % (CHIQISH.stem, "" if i == 1 else i,
                              CHIQISH.suffix))
        try:
            prs.save(nom)
            nishon = nom
            break
        except PermissionError:
            continue
    if nishon is None:
        raise SystemExit("faylni yozib bo'lmadi — PowerPointda ochiq")
    print("%s — %d slayd, %.0f KB"
          % (nishon.name, len(prs.slides._sldIdLst),
             nishon.stat().st_size / 1024))


if __name__ == "__main__":
    qur()
