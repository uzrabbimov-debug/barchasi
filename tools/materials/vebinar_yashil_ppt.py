# -*- coding: utf-8 -*-
"""Vebinar taqdimoti — «ko'k efir» shabloni.

Tuzilma namunadagi jonli efirdan olindi: slaydning chap yarmi bo'sh
Butun sahifa ishlatiladi: to'q ko'k fon, ustida oq yumaloq kartalar.
Matn kam, shrift yirik — namunadagi jonli efir uslubida.

    python tools/materials/vebinar_yashil_ppt.py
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
from formula_rasm import Rasmxona                       # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]

# ═══════════════════════════════════════════════════════════════
#  FAN SOZLAMALARI — boshqa fan uchun shularni almashtirish yetarli
# ═══════════════════════════════════════════════════════════════
FAN_KATTA = "MATEMATIKA"
FAN_QATOR = "MATEMATIKA · 22-AVGUST"
KUN, OY = "22", "avgust"

USTOZ = "Nodir Nasimov"
LAVOZIM = "MATEMATIKA USTOZI"
IQTIBOS = ("«Matematika qo'rqinchli fan emas. Har bir mavzuning ortida "
           "oddiy va mantiqli g'oya turadi.»")
DALILLAR = (("11", "yillik o'qituvchilik tajribasi"),
            ("A+", "Milliy sertifikat natijasi"),
            ("Magistr", "darajasiga ega"),
            ("1000+", "tayyorlangan shogird"))

# (ism, daraja, ball, sertifikat, rasm_fayl)
NATIJALAR = (
    ("Isrofilov Shohrux", "A+", "77,72 ball · 100%",
     "UZ26 787078", "isrofilov.jpg"),
    ("Nasimov Sadriddinxon", "B+", "63,88 ball · 98,28%",
     "UZ26 797178", "nasimov.jpg"),
    ("Hikmatullayev Nodirbek", "B+", "62,48 ball · 96,12%",
     "UZ25 389966", "hikmatullayev.jpg"),
    ("Eshmurodov Diyorbek", "B+", "60,27 ball · 92,72%",
     "UZ25 389573", "eshmurodov.jpg"),
)
SERTIFIKAT_PAPKA = ILDIZ / "brand" / "vebinar" / "sertifikat" / "matematika"
IKON_PAPKA = ILDIZ / "brand" / "vebinar" / "ikon"

KANAL = "t.me/nodirmatematika1"
INSTAGRAM = "instagram.com/nodirmatematika"
YOUTUBE = "@nodirmatematika"
ADMIN = "@nnadminnn"

NARX, NARX_ESKI = "100 000", "599 000"
KURS_KUN = 55
FORMA = ("https://docs.google.com/forms/d/e/1FAIpQLSdLAbpqTkd8xaG2Vtmha"
         "TRRPNA2lk1_9gDdeAu_FVsdyVEPQQ/viewform")

MIKRO1 = "Ovoz eshitilyaptimi?"
MIKRO2 = "Qolgan 26 savolni ham shunday yopmoqchimisiz?"
GAP_KATTA = "20 ta savol. Bittasi ham tasodifiy emas."
GAP_PAST = "Har biri imtihonning aniq savol o'rniga mos keladi."

XARITA_45 = [
    "Eng katta va eng kichik qiymat",          # 1
    "Kasrlar ustida amallar (davriy)",         # 2
    "Nisbatga oid matnli masala",              # 3
    "Foizga oid masala",                       # 4
    "Murakkab ildizlar (soddalashtirish)",     # 5
    "Sonlarni taqqoslash",                     # 6
    "Ildizli ifodalar (soddalashtirish)",      # 7
    "Arifmetik progressiya",                   # 8
    "Geometrik progressiya",                   # 9
    "O'rniga qo'yish, ifodalash",              # 10
    "Sonning darajasi, algebraik ifodalar",    # 11
    "Trigonometriya (sodda)",                  # 12
    "Trigonometriya (murakkab)",               # 13
    "Ko'rsatkichli tenglama",                  # 14
    "Logarifmik tenglama",                     # 15
    "Kvadrat tenglama, Viet teoremasi",        # 16
    "Ratsional tenglama",                      # 17
    "Irratsional tengsizlik",                  # 18
    "Ratsional tengsizlik",                    # 19
    "Funksiya (juft, toq)",                    # 20
    "Murakkab funksiya",                       # 21
    "Hosila",                                  # 22
    "Integral (boshlang'ich funksiya)",        # 23
    "Burchaklar",                              # 24
    "Uchburchak (mediana, perimetr)",          # 25
    "Aylana va uchburchak",                    # 26
    "Parallelogramm yuzi",                     # 27
    "Muntazam ko'pburchak va aylanalar",       # 28
    "Stereometriya (tekislikkacha masofa)",    # 29
    "Vektorlar",                               # 30
    "To'plamlar nazariyasi",                   # 31
    "Ehtimollar nazariyasi",                   # 32
    "Moslashtirish: stereometriya (yuz)",      # 33
    "Moslashtirish: stereometriya (hajm)",     # 34
    "Moslashtirish: foiz",                     # 35
    "Ochiq: tenglama (ildizlar soni)",         # 36
    "Ochiq: trigonometrik tenglama",           # 37
    "Ochiq: funksiya grafigi",                 # 38
    "Ochiq: hosila grafigi",                   # 39
    "Ochiq: integral (shakl yuzi)",            # 40
    "Ochiq: geometriya (aylana)",              # 41
    "Ochiq: geometriya (kvadrat)",             # 42
    "Ochiq: geometriya (koordinata)",          # 43
    "Ochiq: stereometriya (piramida)",         # 44
    "Ochiq: ekstremumga oid masala",           # 45
]

CHIQISH = ILDIZ / "brand" / "vebinar" / "Matematika-vebinar-22-avgust.pptx"
FORMULA_PAPKA = ILDIZ / "brand" / "vebinar" / "_formula_yashil"

# ═══════════════════════════════════════════════════════════════
#  DIZAYN
# ═══════════════════════════════════════════════════════════════
ZAMIN = RGBColor(0x11, 0x3A, 0x6E)       # asosiy ko'k
ZAMIN_TUN = RGBColor(0x0A, 0x27, 0x4C)   # to'q ko'k
OQ = RGBColor(0xFF, 0xFF, 0xFF)
KREM = RGBColor(0xF4, 0xE5, 0xC2)        # urg'u matni
QORA = RGBColor(0x14, 0x20, 0x2B)        # oq karta ustidagi matn
KUL = RGBColor(0x5C, 0x6B, 0x72)
KUL_OCH = RGBColor(0xC3, 0xCF, 0xE2)
OLTIN = RGBColor(0xE0, 0xA9, 0x3B)
BRONZA = RGBColor(0xB5, 0x76, 0x2F)
KUMUSH = RGBColor(0x8C, 0x99, 0xA4)

SARLAVHA = "Bahnschrift"
MATN = "Segoe UI"
MONO = "Consolas"

EN, BO = Inches(13.333), Inches(7.5)
PX = Inches(0.75)                        # mazmun chekkasi
PW = EN - PX * 2                         # foydali kenglik — butun sahifa


# ── asosiy chizuvchilar ──────────────────────────────────────────
def yangi(prs):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    fon = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EN, BO)
    fon.shadow.inherit = False
    fon.fill.solid()
    fon.fill.fore_color.rgb = ZAMIN
    fon.line.fill.background()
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


def karta(sl, x, y, w, h, *, fon=None):
    """Oq yumaloq karta — namunadagi asosiy element."""
    r = min(0.5, float(Inches(0.16)) / max(float(min(w, h)), 1.0))
    return quti(sl, x, y, w, h, fon=fon or OQ,
                shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=r)


def matnli(sl, x, y, w, h, txt, *, shrift=MATN, olcham=18, rang=QORA,
           qalin=False, tekis=PP_ALIGN.LEFT, oraliq=1.2, katta=False,
           ustun=MSO_ANCHOR.TOP):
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
    r.font.color.rgb = rang
    return tb


def belgi(sl, x, y, d, txt, *, fon=OQ, rang=ZAMIN, olcham=17):
    """Raqamli yumaloq nishon."""
    quti(sl, x, y, d, d, fon=fon, shakl=MSO_SHAPE.OVAL)
    matnli(sl, x, y, d, d, txt, shrift=SARLAVHA, olcham=olcham, rang=rang,
           qalin=True, tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)


# ── ijtimoiy tarmoq ikonkalari (shakllardan chiziladi) ───────────
TG_RANG = RGBColor(0x22, 0x9E, 0xD9)
YT_RANG = RGBColor(0xE6, 0x2B, 0x1E)
IG_RANG = RGBColor(0xC1, 0x35, 0x84)


def ikon_telegram(sl, x, y, d):
    quti(sl, x, y, d, d, fon=TG_RANG, shakl=MSO_SHAPE.OVAL)
    uch = quti(sl, x + d * 0.22, y + d * 0.3, d * 0.56, d * 0.4, fon=OQ,
               shakl=MSO_SHAPE.ISOSCELES_TRIANGLE)
    uch.rotation = 90


def ikon_youtube(sl, x, y, d):
    quti(sl, x, y + d * 0.14, d, d * 0.72, fon=YT_RANG,
         shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.3)
    uch = quti(sl, x + d * 0.36, y + d * 0.3, d * 0.28, d * 0.4, fon=OQ,
               shakl=MSO_SHAPE.ISOSCELES_TRIANGLE)
    uch.rotation = 90


def ikon_instagram(sl, x, y, d):
    quti(sl, x, y, d, d, fon=IG_RANG, shakl=MSO_SHAPE.ROUNDED_RECTANGLE,
         radius=0.28)
    quti(sl, x + d * 0.27, y + d * 0.27, d * 0.46, d * 0.46, fon=None,
         chiziq=OQ, qalinlik=2.0, shakl=MSO_SHAPE.OVAL)
    quti(sl, x + d * 0.72, y + d * 0.16, d * 0.12, d * 0.12, fon=OQ,
         shakl=MSO_SHAPE.OVAL)


IKONKA = {"telegram": ikon_telegram, "youtube": ikon_youtube,
          "instagram": ikon_instagram}


def bosh(sl, raqam, *, sarlavha_matni=None, olcham=34):
    """Panel tepasi: kichik yorliq, raqam va sarlavha."""
    # Slaydda ortiqcha yozuv qolmasin: fan yorlig'i ham, raqam ham yo'q.
    del raqam
    if sarlavha_matni:
        matnli(sl, PX, Inches(0.85), PW, Inches(1.0), sarlavha_matni,
               shrift=SARLAVHA, olcham=olcham, rang=KREM, qalin=True,
               katta=True, oraliq=0.98)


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
    sl.shapes.add_picture(str(rx.yol(kalit)), int(x), ust,
                          width=W, height=H)
    return H


# ═══════════════════════════════════════════════════════════════
#  SLAYDLAR
# ═══════════════════════════════════════════════════════════════
def s_muqova(prs):
    """Faqat vebinar nomi — boshqa hech nima."""
    sl = yangi(prs)
    qatorlar = (FAN_KATTA, "MILLIY SERTIFIKAT", "ONLAYN VEBINAR")
    y = Inches(2.25)
    for k, q in enumerate(qatorlar):
        matnli(sl, PX, y, PW, Inches(1.15), q, shrift=SARLAVHA,
               olcham=72 if k == 0 else 46, rang=OQ if k == 0 else KREM,
               qalin=True, katta=True, tekis=PP_ALIGN.CENTER)
        y += Inches(1.12) if k == 0 else Inches(0.78)
    izohla(sl, "Efirni shu slayd bilan boshlang.")


def s_mikro(prs, katta_matn, izoh):
    sl = yangi(prs)
    matnli(sl, PX, Inches(1.5), PW, Inches(2.4), katta_matn,
           shrift=SARLAVHA, olcham=46, rang=OQ, qalin=True, oraliq=1.05)
    karta(sl, PX, Inches(4.2), Inches(3.3), Inches(0.66))
    matnli(sl, PX, Inches(4.2), Inches(3.3), Inches(0.66),
           "Chatga + yozing", shrift=SARLAVHA, olcham=20, rang=ZAMIN,
           qalin=True, tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
    karta(sl, EN - Inches(2.6), Inches(4.9), Inches(1.9), Inches(1.9))
    matnli(sl, EN - Inches(2.6), Inches(4.9), Inches(1.9), Inches(1.9), "+",
           shrift=SARLAVHA, olcham=86, rang=ZAMIN, qalin=True,
           tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
    izohla(sl, izoh)


def s_bandlar(prs, raqam, sarl, bandlar, *, izoh="", oltin_oxirgi=False):
    """Kartalar ro'yxati. Raqam o'rnida ikonka uchun joy qoldiriladi.

    Ro'yxat elementi matn yoki `(matn, ikonka_fayli)` bo'lishi mumkin.
    Ikonka `brand/vebinar/ikon/` dan olinadi; fayl bo'lmasa o'rni bo'sh
    kvadrat bo'lib turadi — keyin shu joyga rasm qo'yiladi.
    """
    sl = yangi(prs)
    bosh(sl, raqam, sarlavha_matni=sarl)
    band = [(b, None) if isinstance(b, str) else b for b in bandlar]
    n = len(band)
    y0 = Inches(2.05)
    bal = min(Inches(1.02), (Inches(7.05) - y0) / n)
    h = bal - Inches(0.16)
    d = min(Inches(0.62), h - Inches(0.16))
    for i, (txt, ikon) in enumerate(band):
        y = y0 + bal * i
        oltin = oltin_oxirgi and i == n - 1
        karta(sl, PX, y, PW, h, fon=OLTIN if oltin else OQ)
        ix, iy = PX + Inches(0.26), y + (h - d) / 2
        yol = (IKON_PAPKA / ikon) if ikon else None
        if yol is not None and yol.exists():
            from PIL import Image as _Im
            with _Im.open(yol) as im:
                iw, ih = im.size
            k = min(d / iw, d / ih)
            sl.shapes.add_picture(str(yol), int(ix + (d - iw * k) / 2),
                                  int(iy + (d - ih * k) / 2),
                                  width=int(iw * k), height=int(ih * k))
        else:
            quti(sl, ix, iy, d, d,
                 fon=RGBColor(0xF3, 0xC8, 0x78) if oltin
                 else RGBColor(0xEC, 0xF0, 0xF7),
                 shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.22)
        matnli(sl, ix + d + Inches(0.3), y, PW - d - Inches(0.85), h, txt,
               shrift=SARLAVHA, olcham=21 if n <= 5 else 19, rang=QORA,
               qalin=True, ustun=MSO_ANCHOR.MIDDLE, oraliq=1.05)
    izohla(sl, izoh or sarl)


def s_ustoz(prs, raqam):
    sl = yangi(prs)
    bosh(sl, raqam)
    matnli(sl, PX, Inches(1.0), PW, Inches(1.0), USTOZ, shrift=SARLAVHA,
           olcham=44, rang=OQ, qalin=True, katta=True, oraliq=0.98)
    karta(sl, PX, Inches(2.02), Inches(3.15), Inches(0.5))
    matnli(sl, PX, Inches(2.02), Inches(3.15), Inches(0.5), LAVOZIM,
           shrift=SARLAVHA, olcham=14, rang=ZAMIN, qalin=True,
           tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
    y = Inches(2.9)
    for son, tavsif in DALILLAR:
        karta(sl, PX, y, PW, Inches(0.78))
        matnli(sl, PX + Inches(0.3), y, Inches(1.6), Inches(0.78), son,
               shrift=SARLAVHA, olcham=25, rang=ZAMIN, qalin=True,
               ustun=MSO_ANCHOR.MIDDLE)
        matnli(sl, PX + Inches(2.0), y, PW - Inches(2.3), Inches(0.78),
               tavsif, olcham=15, rang=KUL, ustun=MSO_ANCHOR.MIDDLE,
               oraliq=1.15)
        y += Inches(0.92)
    izohla(sl, "Ikki daqiqadan oshmasin. " + IQTIBOS)


def s_natijalar(prs, raqam):
    """Sertifikatning ma'lumot qismi qirqib olingan holda ko'rsatiladi."""
    sl = yangi(prs)
    bosh(sl, raqam, sarlavha_matni="Shogirdlarim natijalari", olcham=38)
    n = max(len(NATIJALAR), 1)
    orin = Inches(0.32)
    w = (PW - orin * (n - 1)) / n
    y = Inches(2.0)
    rw = w - Inches(0.44)
    for i, (ism, daraja, ball, sert, rasm) in enumerate(NATIJALAR):
        x = PX + (w + orin) * i
        yol = (SERTIFIKAT_PAPKA / rasm) if SERTIFIKAT_PAPKA else None
        rh = Inches(1.15)
        if yol and yol.exists():
            from PIL import Image as _Im
            with _Im.open(yol) as im:
                iw, ih = im.size
            rh = int(rw * ih / iw)
        h = Inches(0.3) + rh + Inches(1.85)
        karta(sl, x, y, w, h)
        if yol and yol.exists():
            sl.shapes.add_picture(str(yol), int(x + Inches(0.22)),
                                  int(y + Inches(0.24)),
                                  width=int(rw), height=int(rh))
        else:
            quti(sl, x + Inches(0.22), y + Inches(0.24), rw, rh,
                 fon=RGBColor(0xEE, 0xF1, 0xF7),
                 chiziq=RGBColor(0xD3, 0xD9, 0xE6), qalinlik=0.75)
            matnli(sl, x, y + rh / 2, w, Inches(0.4), "SERTIFIKAT",
                   shrift=SARLAVHA, olcham=11,
                   rang=RGBColor(0xB6, 0xBF, 0xD2), qalin=True,
                   tekis=PP_ALIGN.CENTER)
        ty = y + Inches(0.34) + rh
        matnli(sl, x + Inches(0.18), ty, w - Inches(0.36), Inches(0.42),
               ism, shrift=SARLAVHA, olcham=16, rang=QORA, qalin=True,
               tekis=PP_ALIGN.CENTER, oraliq=1.05)
        matnli(sl, x, ty + Inches(0.46), w, Inches(0.62), daraja,
               shrift=SARLAVHA, olcham=34, rang=OLTIN, qalin=True,
               tekis=PP_ALIGN.CENTER)
        matnli(sl, x, ty + Inches(1.12), w, Inches(0.3), ball, olcham=13,
               rang=KUL, tekis=PP_ALIGN.CENTER)
        matnli(sl, x, ty + Inches(1.4), w, Inches(0.28), sert, shrift=MONO,
               olcham=11, rang=KUL, tekis=PP_ALIGN.CENTER)
    izohla(sl, "Sertifikat raqamlarini ovoz chiqarib o'qing — ularni "
               "har kim tekshira oladi.")


def s_mavzular(prs, raqam, mavzular):
    sl = yangi(prs)
    bosh(sl, raqam, sarlavha_matni="Bugun qaysi mavzular", olcham=32)
    karta(sl, PX, Inches(2.0), PW, Inches(5.05))
    ustun = 4 if len(mavzular) > 10 else 2
    qator = -(-len(mavzular) // ustun)
    y0, bal = Inches(2.3), Inches(4.5) / max(qator, 1)
    ken = (PW - Inches(0.6)) / ustun
    for i, mv in enumerate(mavzular):
        x = PX + Inches(0.3) + ken * (i // qator)
        y = y0 + bal * (i % qator)
        matnli(sl, x, y, Inches(0.36), bal, str(i + 1), shrift=SARLAVHA,
               olcham=15, rang=OLTIN, qalin=True, ustun=MSO_ANCHOR.MIDDLE)
        matnli(sl, x + Inches(0.42), y, ken - Inches(0.55), bal, mv,
               olcham=15, rang=QORA, ustun=MSO_ANCHOR.MIDDLE, oraliq=1.05)
    izohla(sl, "Ro'yxatni o'qib chiqing va so'rang: «Qaysi biri sizga eng "
               "qiyin?» Javoblarni eslab qoling.")


def s_xarita(prs, raqam, qamrov):
    sl = yangi(prs)
    bosh(sl, raqam, sarlavha_matni="Savollar imtihonning qayerida",
         olcham=30)
    matnli(sl, PX, Inches(1.95), PW, Inches(0.4),
           "Imtihonda 45 ta savol. Bugun shulardan %d tasi." % len(qamrov),
           olcham=16, rang=KREM)
    karta(sl, PX, Inches(2.5), PW, Inches(3.4))
    k = Inches(0.62)
    bosh_x = PX + (PW - (k * 15 + Inches(0.11) * 14)) / 2
    for n in range(1, 46):
        i = n - 1
        x = bosh_x + (k + Inches(0.11)) * (i % 15)
        y = Inches(3.0) + (k + Inches(0.13)) * (i // 15)
        bor = n in qamrov
        quti(sl, x, y, k, k, fon=ZAMIN if bor else OQ,
             chiziq=None if bor else RGBColor(0xCD, 0xD6, 0xE4),
             qalinlik=0.75, shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.2)
        matnli(sl, x, y, k, k, str(n), shrift=MONO, olcham=14,
               rang=OQ if bor else KUL, qalin=bor, tekis=PP_ALIGN.CENTER,
               ustun=MSO_ANCHOR.MIDDLE)
    matnli(sl, PX, Inches(6.1), PW, Inches(0.4),
           "To'ldirilgan kataklar — bugun ishlaydigan o'rinlar",
           olcham=14, rang=KUL_OCH, tekis=PP_ALIGN.CENTER)
    izohla(sl, "«Savollarni tasodifan tanlamadim — har misol imtihonning "
               "aniq o'rniga bog'langan.»")


def s_savol(prs, raqam, m, rx):
    """Butun slayd oq: faqat savol va to'rt variant. Ramka yo'q."""
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    fon = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, EN, BO)
    fon.shadow.inherit = False
    fon.fill.solid()
    fon.fill.fore_color.rgb = OQ
    fon.line.fill.background()

    ich_x = Inches(0.9)
    ich_w = EN - ich_x * 2

    # savol
    rasmla(sl, rx, m["k_sav"], ich_x, Inches(0.95),
           eng_ken=ich_w / 914400, eng_bal=2.3)

    # to'rt variant — ikki ustun
    vw = (ich_w - Inches(0.7)) / 2
    for i, kal in enumerate(m["k_var"]):
        x = ich_x + (vw + Inches(0.7)) * (i % 2)
        y = Inches(4.05) + Inches(1.25) * (i // 2)
        belgi(sl, x, y + Inches(0.1), Inches(0.66), "ABCD"[i],
              fon=ZAMIN, rang=OQ, olcham=23)
        rasmla(sl, rx, kal, x + Inches(0.92), y,
               eng_ken=(vw - Inches(1.0)) / 914400, eng_bal=0.9,
               markaz=Inches(0.86))

    ohang = m["izoh"] or "Savolni o'qing va 60 soniya kuting."
    javob = re.sub("<[^>]+>", "", m["javob"]).replace("&nbsp;", " ")
    izohla(sl, ohang + chr(10) * 2
           + "To'g'ri javob (faqat siz ko'rasiz): %s) %s"
           % ("ABCD"[m["togri"]], javob.strip())
           + chr(10) + "Yechimni planshetda jonli yozasiz.")


def s_gap(prs, katta_matn, past):
    sl = yangi(prs)
    matnli(sl, PX, Inches(1.7), PW, Inches(2.6), katta_matn,
           shrift=SARLAVHA, olcham=40, rang=KREM, qalin=True, oraliq=1.08)
    karta(sl, PX, Inches(4.5), PW, Inches(1.35))
    matnli(sl, PX + Inches(0.35), Inches(4.5), PW - Inches(0.7),
           Inches(1.35), past, olcham=18, rang=QORA,
           ustun=MSO_ANCHOR.MIDDLE, oraliq=1.3)
    izohla(sl, "Sotuvga o'tish nuqtasi. Pauza qiling.")


def s_daraja(prs, raqam, nom, bosh_n, oxir_n, kun_matni, rang_belgi):
    sl = yangi(prs)
    bosh(sl, raqam)
    matnli(sl, PX, Inches(0.85), PW - Inches(2.3), Inches(0.9), nom,
           shrift=SARLAVHA, olcham=40, rang=KREM, qalin=True, katta=True)
    karta(sl, EN - Inches(2.65), Inches(0.82), Inches(2.2), Inches(0.86),
          fon=rang_belgi)
    matnli(sl, EN - Inches(2.65), Inches(0.9), Inches(2.2), Inches(0.34),
           kun_matni, olcham=12, rang=OQ, tekis=PP_ALIGN.CENTER)
    matnli(sl, EN - Inches(2.65), Inches(1.18), Inches(2.2), Inches(0.4),
           "%d-%d savol" % (bosh_n, oxir_n), shrift=SARLAVHA, olcham=17,
           rang=OQ, qalin=True, tekis=PP_ALIGN.CENTER)
    band = [(k, XARITA_45[k - 1]) for k in range(bosh_n, oxir_n + 1)]
    karta(sl, PX, Inches(1.95), PW, Inches(5.1))
    y0 = Inches(2.12)
    bal = Inches(4.76) / len(band)
    for i, (k, nomi) in enumerate(band):
        y = y0 + bal * i
        quti(sl, PX + Inches(0.3), y + Inches(0.02), Inches(0.46),
             bal - Inches(0.08), fon=rang_belgi,
             shakl=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
        matnli(sl, PX + Inches(0.3), y, Inches(0.46), bal, str(k),
               shrift=MONO, olcham=12, rang=OQ, qalin=True,
               tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
        matnli(sl, PX + Inches(0.92), y, PW - Inches(1.3), bal, nomi,
               olcham=15, rang=QORA, ustun=MSO_ANCHOR.MIDDLE, oraliq=1.05)
        if i < len(band) - 1:
            quti(sl, PX + Inches(0.92), y + bal - Emu(9525),
                 PW - Inches(1.3), Emu(9525),
                 fon=RGBColor(0xE6, 0xEA, 0xF2))
    izohla(sl, "«Bu ro'yxatni men o'ylab topmadim — u imtihon "
               "spetsifikatsiyasidan chiqqan.»")


def s_narxgap(prs, raqam):
    sl = yangi(prs)
    bosh(sl, raqam)
    matnli(sl, PX, Inches(1.6), PW, Inches(2.6),
           "Shuncha bilimning narxi qancha?", shrift=SARLAVHA, olcham=44,
           rang=KREM, qalin=True, katta=True, oraliq=1.05)
    karta(sl, PX, Inches(4.6), PW, Inches(1.1))
    matnli(sl, PX, Inches(4.6), PW, Inches(1.1),
           "Bu — xarajat emas, sarmoya.", shrift=SARLAVHA, olcham=24,
           rang=ZAMIN, qalin=True, tekis=PP_ALIGN.CENTER,
           ustun=MSO_ANCHOR.MIDDLE)
    izohla(sl, "Sekin gapiring va pauza qiling. Shoshmang.")


def s_kunlik(prs, raqam, narx_soni):
    sl = yangi(prs)
    bosh(sl, raqam, sarlavha_matni="Keling, birga hisoblaymiz", olcham=30)
    kunlik = int(round(narx_soni / KURS_KUN))
    karta(sl, PX, Inches(2.15), PW, Inches(2.9))
    matnli(sl, PX, Inches(2.5), PW, Inches(0.6),
           "%s  :  %d kun" % ("{:,}".format(narx_soni).replace(",", " "),
                              KURS_KUN),
           shrift=SARLAVHA, olcham=28, rang=KUL, qalin=True,
           tekis=PP_ALIGN.CENTER)
    matnli(sl, PX, Inches(3.2), PW, Inches(1.3),
           "%s so'm" % "{:,}".format(kunlik).replace(",", " "),
           shrift=SARLAVHA, olcham=58, rang=ZAMIN, qalin=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.0)
    matnli(sl, PX, Inches(4.35), PW, Inches(0.4), "kuniga",
           shrift=SARLAVHA, olcham=20, rang=KUL, tekis=PP_ALIGN.CENTER)
    matnli(sl, PX, Inches(5.4), PW, Inches(0.5),
           "Bir piyola choy pulicha", olcham=20, rang=KREM,
           tekis=PP_ALIGN.CENTER)
    izohla(sl, "Hisobni ekranda ovoz chiqarib bajaring.")


def s_narx(prs, raqam):
    sl = yangi(prs)
    bosh(sl, raqam)
    karta(sl, PX, Inches(1.7), PW, Inches(4.4), fon=OLTIN)
    matnli(sl, PX, Inches(2.25), PW, Inches(0.55), NARX_ESKI + " so'm",
           shrift=SARLAVHA, olcham=30, rang=RGBColor(0x8A, 0x66, 0x18),
           tekis=PP_ALIGN.CENTER)
    quti(sl, PX + Inches(1.9), Inches(2.49), PW - Inches(3.8), Emu(28575),
         fon=RGBColor(0x8A, 0x66, 0x18))
    matnli(sl, PX, Inches(3.0), PW, Inches(1.7), NARX, shrift=SARLAVHA,
           olcham=92, rang=QORA, qalin=True, tekis=PP_ALIGN.CENTER,
           oraliq=0.92)
    matnli(sl, PX, Inches(4.6), PW, Inches(0.45), "so'm", shrift=SARLAVHA,
           olcham=24, rang=QORA, qalin=True, tekis=PP_ALIGN.CENTER)
    quti(sl, PX + Inches(1.4), Inches(5.28), PW - Inches(2.8), Emu(19050),
         fon=RGBColor(0xA8, 0x7A, 0x18))
    matnli(sl, PX, Inches(5.48), PW, Inches(0.45),
           "Ro'yxatga yozilish uchun", olcham=19, rang=QORA,
           tekis=PP_ALIGN.CENTER)
    izohla(sl, "Ekranni uzoq ushlang. «Odatdagi narx %s so'm. Bugun "
               "efirda bo'lganlar uchun - %s so'm.»" % (NARX_ESKI, NARX))


def s_savoljavob(prs, raqam):
    sl = yangi(prs)
    bosh(sl, raqam)
    matnli(sl, PX, Inches(1.5), PW, Inches(1.5), "Savollaringiz bormi?",
           shrift=SARLAVHA, olcham=44, rang=OQ, qalin=True, oraliq=1.02)
    matnli(sl, PX, Inches(2.75), PW, Inches(0.45),
           "Chatga yozing — hammasiga javob beraman", olcham=19,
           rang=KREM)
    karta(sl, PX, Inches(3.85), PW, Inches(2.2))
    matnli(sl, PX, Inches(4.15), PW, Inches(0.35), "ANKETA",
           shrift=SARLAVHA, olcham=13, rang=KUL, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER)
    matnli(sl, PX + Inches(0.35), Inches(4.6), PW - Inches(0.7),
           Inches(0.7), "Ro'yxatdan o'tish — anketa orqali",
           shrift=SARLAVHA, olcham=25, rang=ZAMIN, qalin=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.05)
    matnli(sl, PX + Inches(0.35), Inches(5.42), PW - Inches(0.7),
           Inches(0.4), "Havolani admin guruhga tashlaydi", olcham=16,
           rang=KUL, tekis=PP_ALIGN.CENTER)
    izohla(sl, "Havolani ekranga chiqarmaymiz — admin guruhga tashlaydi. "
               "Anketa: " + FORMA)


def s_yakun(prs):
    sl = yangi(prs)
    matnli(sl, PX, Inches(1.9), PW, Inches(1.3), "Rahmat",
           shrift=SARLAVHA, olcham=64, rang=KREM, qalin=True,
           tekis=PP_ALIGN.CENTER)
    band = (("telegram", "ADMIN", ADMIN),
            ("telegram", "KANAL", KANAL),
            ("youtube", "YOUTUBE", YOUTUBE),
            ("instagram", "INSTAGRAM", INSTAGRAM))
    w = (PW - Inches(0.4) * (len(band) - 1)) / len(band)
    for i, (ikon, yorliq_, qiymat) in enumerate(band):
        x = PX + (w + Inches(0.4)) * i
        y, h = Inches(3.5), Inches(2.1)
        karta(sl, x, y, w, h)
        d = Inches(0.72)
        IKONKA[ikon](sl, x + (w - d) / 2, y + Inches(0.3), d)
        matnli(sl, x, y + Inches(1.2), w, Inches(0.3), yorliq_,
               shrift=SARLAVHA, olcham=11, rang=KUL, qalin=True,
               katta=True, tekis=PP_ALIGN.CENTER)
        matnli(sl, x + Inches(0.18), y + Inches(1.55), w - Inches(0.36),
               Inches(0.45), qiymat, shrift=MONO, olcham=13, rang=ZAMIN,
               qalin=True, tekis=PP_ALIGN.CENTER, oraliq=1.1)
    izohla(sl, "Efirni shu slaydda ushlab turing — odamlar manzillarni "
               "yozib olishadi.")


# ═══════════════════════════════════════════════════════════════
#  YIG'ISH
# ═══════════════════════════════════════════════════════════════
def olcha():
    """Ma'lumot manbai — fan wrapper'i buni almashtiradi."""
    from vebinar_matematika import olcha as _o
    return _o()


def formulalar(ms):
    rx = Rasmxona(FORMULA_PAPKA)
    ich_pt = (EN - Inches(1.8)) / 12700          # EMU -> pt
    for m in ms:
        m["k_sav"] = rx.qosh(m["sav_tex"], pt=32, en_pt=ich_pt,
                             matn_rangi="matnrang",
                             formula_rangi="matnrang")
        m["k_var"] = [rx.qosh(v, pt=28, en_pt=ich_pt / 2 - 75,
                              matn_rangi="matnrang",
                              formula_rangi="matnrang")
                      for v in m["var_tex"]]
    rx.yasa()
    print("formula bo'laklari:", len(rx.buyurtma))
    return rx


def qur():
    ms = olcha()
    rx = formulalar(ms)

    prs = Presentation()
    prs.slide_width, prs.slide_height = EN, BO

    mavzular, korilgan, qamrov = [], set(), []
    for m in ms:
        if m["mavzu"] not in korilgan:
            korilgan.add(m["mavzu"])
            mavzular.append(m["mavzu"])
        qamrov += m["orinlar"]
    qamrov = sorted(set(qamrov))

    jami = 12 + len(ms) + 8
    n = [0]

    def raqam():
        n[0] += 1
        return "%02d / %d" % (n[0], jami)

    # 1. Ochilish
    s_muqova(prs); n[0] += 1
    s_mikro(prs, MIKRO1, "Birinchi mikro-harakat. Chatni jonlantiradi va "
                         "texnikani tekshiradi."); n[0] += 1
    s_bandlar(prs, raqam(), "Darsni o'zlashtirish uchun",
              [("Daftar va ruchka", "daftar.png"),
               ("Tinch joy", "tinchlik.png"),
               ("Yozib boring", "qalam.png"),
               ("Chatda aktiv bo'ling", "chat.png")],
              izoh="To'rttasini o'qing va chatdan tasdiq oling.")
    s_bandlar(prs, raqam(), "Bugun nima bo'ladi",
              [("Tanishuv", "salom.png"),
               ("Savollarni birga yechamiz", "savol.png"),
               ("Kurs taqdimoti", "kurs.png"),
               ("Maxsus taklif", "sovga.png")], oltin_oxirgi=True,
              izoh="4-bandni ta'kidlang — efirni tark etmaslik sababi.")

    # 2. Ishonch
    s_ustoz(prs, raqam())
    s_natijalar(prs, raqam())

    # 3. Qiymat
    s_mavzular(prs, raqam(), mavzular)
    s_bandlar(prs, raqam(), "Qanday ishlaymiz",
              [("Savol chiqadi — javobni chatga yozasiz", "savol.png"),
               ("Planshetda birga yechamiz", "planshet.png"),
               ("To'g'ri javobni topamiz", "belgi.png")],
              izoh="«Avval o'zingiz urinib ko'ring.»")
    s_xarita(prs, raqam(), qamrov)
    for m in ms:
        s_savol(prs, raqam(), m, rx)

    # 4. Ko'prik
    s_gap(prs, GAP_KATTA, GAP_PAST); n[0] += 1
    s_mikro(prs, MIKRO2, "Ikkinchi mikro-harakat — sotuvga o'tishdan "
                         "oldin."); n[0] += 1

    # 5. Mahsulot
    s_daraja(prs, raqam(), "C, C+ daraja", 1, 15, "Birinchi 15 kun",
             BRONZA)
    s_daraja(prs, raqam(), "B, B+ daraja", 16, 30, "Ikkinchi 15 kun",
             KUMUSH)
    s_daraja(prs, raqam(), "A, A+ daraja", 31, 45, "Oxirgi 15 kun",
             OLTIN)
    s_bandlar(prs, raqam(), "Kursga nima kiradi",
              [("Jonli darslar", "video.png"),
               ("20 000+ test bazasi", "test.png"),
               ("Mavzu qo'llanmalari", "kitob.png"),
               ("Mock imtihon", "nishon.png"),
               ("Zaif mavzu tahlili", "grafik.png")],
              izoh="Har bandni bir jumlada ayting.")

    # 6. Narx
    s_narxgap(prs, raqam())
    s_kunlik(prs, raqam(), int(NARX.replace(" ", "")))
    s_narx(prs, raqam())

    # 7. Yakun
    s_savoljavob(prs, raqam())
    s_yakun(prs); n[0] += 1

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
    print("%s — %d slayd, %.1f KB"
          % (nishon.name, len(prs.slides._sldIdLst),
             nishon.stat().st_size / 1024))


if __name__ == "__main__":
    qur()
