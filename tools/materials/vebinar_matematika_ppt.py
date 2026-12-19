# -*- coding: utf-8 -*-
"""Matematika vebinari — PowerPoint (.pptx) taqdimoti.

HTML variantidagi dizaynni takrorlaydi: katakli varaq, siyoh ko'k,
oltin urg'u. Notiq izohlari PowerPoint eslatmalariga tushadi.

    python tools/materials/vebinar_matematika_ppt.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

sys.path.insert(0, str(Path(__file__).parent))
from vebinar_matematika import ILDIZ, olcha              # noqa: E402
from formula_rasm import Rasmxona                        # noqa: E402

CHIQISH = ILDIZ / "brand" / "vebinar" / "Matematika-vebinar-22-avgust.pptx"
FON = ILDIZ / "brand" / "vebinar" / "_fon"

# ── FAN SOZLAMALARI ─────────────────────────────────────────────
# Boshqa fan uchun shu qiymatlar tashqaridan almashtiriladi
# (masalan `vebinar_fizika_ppt.py` ni qarang).
FAN_KATTA = "MATEMATIKA"                    # muqovadagi katta yozuv
FAN_QATOR = "Matematika · 22-avgust"        # sarlavha qatori
KUN, OY = "22", "avgust"
SHIOR = "Nazariya yo'q. <b>20 ta real savol</b> — birga yechamiz."
LAVOZIM = "Matematika o'qituvchisi"
IQTIBOS = ("«Matematika qo'rqinchli fan emas. Uni ko'pincha noto'g'ri, "
           "murakkab qilib tushuntirishadi. Aslida har bir mavzuning "
           "ortida oddiy va mantiqli g'oya turadi.»")
DALILLAR = (("11", "yillik o'qituvchilik tajribasi"),
            ("A+", "Milliy sertifikat natijasi"),
            ("Magistr", "darajasiga ega"),
            ("1000+", "tayyorlangan shogird"))
# Shogirdlar natijalari: (ism, daraja, ball, izoh, rasm_fayl)
# Ma'lumotlar haqiqiy sertifikat rasmlaridan olindi.
NATIJALAR = (
    ("Isrofilov Shohrux", "A+", "77,72 ball · 100%",
     "Sertifikat: UZ26 787078", "isrofilov.jpg"),
    ("Hikmatullayev Nodirbek", "B+", "62,48 ball · 96,12%",
     "Sertifikat: UZ25 389966", "hikmatullayev.jpg"),
    ("Eshmurodov Diyorbek", "B+", "60,27 ball · 92,72%",
     "Sertifikat: UZ25 389573", "eshmurodov.jpg"),
)
SERTIFIKAT_PAPKA = (Path(__file__).resolve().parents[2] / "brand" / "vebinar"
                    / "sertifikat" / "matematika")

MIKRO2 = "Qolgan 26 savolni ham shunday yopmoqchimisiz?"
GAP_PAST = "Har biri imtihonning aniq savol o'rniga mos keladi."

USTOZ = "Nodir Nasimov"
ADMIN = "@nnadminnn"
NARX, NARX_ESKI, MUDDAT = "100 000", "599 000", "30 daqiqa"
# Ro'yxatdan o'tish anketasi. Havolani slaydga yozmaymiz — uzun va
# bosib bo'lmaydi; admin uni guruhga tashlaydi.
FORMA = ("https://docs.google.com/forms/d/e/1FAIpQLSdLAbpqTkd8xaG2VtmhaTRRPNA2lk1_9gDdeAu_FVsdyVEPQQ/viewform")
# Karta raqami slaydda ko'rsatilmaydi — to'lovni admin yuritadi.

# ── palitra ──────────────────────────────────────────────────────
# Ikki ohang: indigo (tuzilma) + oltin (yagona urg'u).
# Oltin faqat uch joyda ishlaydi: javob lentasi, narx, karta chizig'i.
TUN = RGBColor(0x0B, 0x10, 0x28)          # eng chuqur fon
TUN2 = RGBColor(0x16, 0x1D, 0x42)         # tungi kartochka
SIYOH = RGBColor(0x23, 0x2A, 0x6B)        # sarlavha, to'ldirish
YORQIN = RGBColor(0x3B, 0x4B, 0xC8)       # formula
VARAQ = RGBColor(0xE9, 0xED, 0xF5)        # varaq foni
OQ = RGBColor(0xFC, 0xFD, 0xFF)           # ko'tarilgan kartochka
CHIZIQ = RGBColor(0xC7, 0xD0, 0xE3)       # hairline
SOYA = RGBColor(0xD4, 0xDA, 0xE8)         # kartochka ostidagi soya
OLTIN = RGBColor(0xC9, 0x8C, 0x24)        # chuqurroq, jezga yaqin
OLTIN_OCH = RGBColor(0xE7, 0xC0, 0x6E)
YASHIL = RGBColor(0x15, 0x7F, 0x52)       # faqat to'g'ri javob
YASHIL_TUQ = RGBColor(0x0D, 0x53, 0x37)
QIZIL = RGBColor(0x8E, 0x2E, 0x20)
KUL = RGBColor(0x5A, 0x64, 0x82)
KUL_OCH = RGBColor(0x97, 0xA1, 0xBE)

SARLAVHA = "Bahnschrift"
MATN = "Segoe UI"
MONO = "Consolas"

EN, BO = Inches(13.333), Inches(7.5)
MODUL = Inches(1) / 3          # fon katagi bilan aynan bir xil qadam
CHET = MODUL * 2               # 0,667" — chekka ikki katak
KEN = EN - 2 * CHET

# ═══════════════════════════════════════════════════════════════
#  LaTeX -> Unicode (PowerPoint uchun)
# ═══════════════════════════════════════════════════════════════

YUQORI = str.maketrans("0123456789+-=()abcdefghijklmnoprstuvwxyz",
                       "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻ")
PAST = str.maketrans("0123456789+-=()aeioruvx", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑᵢₒᵣᵤᵥₓ")

PBELGI = {
    "cdot": "·", "times": "×", "pm": "±", "leq": "≤", "le": "≤",
    "geq": "≥", "ge": "≥", "neq": "≠", "ne": "≠", "approx": "≈",
    "Rightarrow": " ⇒ ", "Leftrightarrow": " ⇔ ", "rightarrow": "→",
    "to": "→", "in": "∈", "infty": "∞", "ldots": "…", "dots": "…",
    "Delta": "Δ", "Omega": "Ω", "Sigma": "Σ", "Gamma": "Γ",
    "varepsilon": "ε", "epsilon": "ε", "eta": "η", "rho": "ρ", "sigma": "σ",
    "omega": "ω", "nu": "ν", "tau": "τ", "psi": "ψ", "chi": "χ", "xi": "ξ",
    "alpha": "α", "beta": "β", "pi": "π", "circ": "°", "%": "%",
    "quad": "  ", "qquad": "    ", ",": " ", ";": " ", "!": "", " ": " ",
    "$": "$", "&": "&", "_": "_", "{": "{", "}": "}",
}
PFUNK = {"sin", "cos", "tg", "ctg", "tan", "cot", "log", "ln", "lg",
         "arcsin", "arccos", "arctg", "max", "min", "lim"}


def _pguruh(s: str, i: int) -> tuple[str, int]:
    if i >= len(s):
        return "", i
    if s[i] == "{":
        chuqur, j = 1, i + 1
        while j < len(s) and chuqur:
            chuqur += (s[j] == "{") - (s[j] == "}")
            j += 1
        return ptex(s[i + 1:j - 1]), j
    if s[i] == "\\":
        m = re.match(r"\\([a-zA-Z]+|.)", s[i:])
        return ptex(m.group(0)), i + len(m.group(0))
    return s[i], i + 1


def _kichik(ich: str, jadval, belgi: str) -> str:
    """Yuqori/quyi indeksni Unicode bilan, imkoni bo'lmasa `^(...)` bilan."""
    toza = ich
    if all(c in jadval for c in map(ord, toza)):
        return toza.translate(jadval)
    return belgi + ("(" + toza + ")" if len(toza) > 1 else toza)


def ptex(s: str) -> str:
    """LaTeX -> tekis Unicode matn."""
    chiq, i, n = [], 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            m = re.match(r"\\([a-zA-Z]+|.)", s[i:])
            if not m:
                i += 1
                continue
            b = m.group(1)
            i += len(m.group(0))
            if b in ("frac", "dfrac", "tfrac"):
                sur, i = _pguruh(s, i)
                mx, i = _pguruh(s, i)
                sur = sur if len(sur) <= 2 or sur.isalnum() else "(" + sur + ")"
                mx = mx if len(mx) <= 2 or mx.isalnum() else "(" + mx + ")"
                chiq.append(f"{sur}/{mx}")
            elif b == "sqrt":
                if i < n and s[i] == "[":
                    j = s.index("]", i)
                    dar, i = ptex(s[i + 1:j]), j + 1
                    ich, i = _pguruh(s, i)
                    chiq.append(f"{dar}√({ich})")
                else:
                    ich, i = _pguruh(s, i)
                    chiq.append("√" + (ich if len(ich) == 1 else f"({ich})"))
            elif b in ("text", "mathrm", "operatorname", "mathbf"):
                ich, i = _pguruh(s, i)
                chiq.append(ich)
            elif b == "mathbb":
                ich, i = _pguruh(s, i)
                chiq.append({"Z": "ℤ", "N": "ℕ", "Q": "ℚ", "R": "ℝ"}.get(ich, ich))
            elif b in ("left", "right", "big", "Big", "bigl", "bigr",
                       "Bigl", "Bigr", "displaystyle", "limits"):
                continue
            elif b in PFUNK:
                # `\log_2` da bo'shliq kerak emas, `\cos x` da kerak
                chiq.append(b if s[i:i + 1] in ("_", "^") else b + " ")
            elif b in PBELGI:
                chiq.append(PBELGI[b])
            else:
                chiq.append(b)
        elif c == "^":
            if s[i + 1:i + 6] == "\\circ":
                chiq.append("°")
                i += 6
                continue
            ich, i = _pguruh(s, i + 1)
            chiq.append(_kichik(ich, YUQORI, "^"))
        elif c == "_":
            ich, i = _pguruh(s, i + 1)
            chiq.append(_kichik(ich, PAST, "_"))
        elif c == "{":
            ich, i = _pguruh(s, i)
            chiq.append(ich)
        elif c == "$":
            i += 1
        else:
            chiq.append(c)
            i += 1
    return "".join(chiq)


def runlar(s: str) -> list[tuple[str, bool, bool]]:
    """Matnni (matn, qalin, monoshrift) bo'laklariga ajratadi."""
    s = s.replace("&nbsp;", " ").replace("&thinsp;", " ").replace("---", "—")
    chiq = []
    bolinish = re.compile(r"(\$\$.*?\$\$|\\\[.*?\\\]|\$[^$]*\$)", re.S)
    for bolak in bolinish.split(s):
        if not bolak:
            continue
        if bolak.startswith("$$") and bolak.endswith("$$"):
            chiq.append((ptex(bolak[2:-2]).strip(), False, True))
            continue
        if bolak.startswith("\\[") and bolak.endswith("\\]"):
            chiq.append((ptex(bolak[2:-2]).strip(), False, True))
            continue
        if bolak.startswith("$") and bolak.endswith("$") and len(bolak) > 1:
            chiq.append((ptex(bolak[1:-1]), False, True))
            continue
        qalin = False
        for qism in re.split(r"(</?b>|</?em>)", bolak):
            if qism in ("<b>", "<em>"):
                qalin = True
            elif qism in ("</b>", "</em>"):
                qalin = False
            elif qism:
                chiq.append((re.sub(r"<[^>]+>", "", qism), qalin, False))
    return chiq


# ═══════════════════════════════════════════════════════════════
#  Chizish yordamchilari
# ═══════════════════════════════════════════════════════════════

def fonlar() -> tuple[Path, Path]:
    """Katakli fon rasmlari (yorug' va tungi) — bir marta yasaladi."""
    FON.mkdir(parents=True, exist_ok=True)
    yollar = []
    for nom, orqa, chiziq, quyi in (
            ("varaq.png", (0xE9, 0xED, 0xF5), (0xDA, 0xE0, 0xEC), (0xDE, 0xE4, 0xEF)),
            ("tun.png", (0x0B, 0x10, 0x28), (0x15, 0x1C, 0x3E), (0x07, 0x0A, 0x1B))):
        yol = FON / nom
        if not yol.exists():
            im = Image.new("RGB", (1920, 1080), orqa)
            ch = ImageDraw.Draw(im)
            for x in range(0, 1921, 48):
                ch.line([(x, 0), (x, 1080)], fill=chiziq, width=1)
            for y in range(0, 1081, 48):
                ch.line([(0, y), (1920, y)], fill=chiziq, width=1)
            # Pastga qarab sezilmas qoraytirish — sahna yassi ko'rinmasin
            qat = Image.new("RGB", (1, 1080), orqa)
            for y in range(1080):
                t = (y / 1080) ** 1.6
                qat.putpixel((0, y), tuple(
                    int(orqa[i] + (quyi[i] - orqa[i]) * t) for i in range(3)))
            im = Image.blend(im, qat.resize((1920, 1080)), 0.55)
            im.save(yol)
        yollar.append(yol)
    return tuple(yollar)


def kotarilgan(sl, x, y, w, h, *, fon=None, chiziq=None):
    """Yumshoq soya bilan ko'tarilgan kartochka — chuqurlik beradi."""
    quti(sl, x + Inches(0.035), y + Inches(0.045), w, h, fon=SOYA)
    return quti(sl, x, y, w, h, fon=fon or OQ, chiziq=chiziq or CHIZIQ,
                qalinlik=0.75)


def quti(sl, x, y, w, h, fon=None, chiziq=None, qalinlik=1.0):
    from pptx.enum.shapes import MSO_SHAPE
    sh = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    sh.shadow.inherit = False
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
    sh.text_frame.text = ""
    return sh


def matnli(sl, x, y, w, h, bolaklar, *, shrift=MATN, olcham=18, rang=SIYOH,
           qalin=False, tekis=PP_ALIGN.LEFT, oraliq=1.22, katta=False,
           mono_rang=None, ustun=MSO_ANCHOR.TOP):
    """`bolaklar` — matn (str) yoki `runlar()` natijasi."""
    tb = sl.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = ustun
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = tekis
    p.line_spacing = oraliq
    if isinstance(bolaklar, str):
        bolaklar = [(bolaklar, qalin, False)]
    for txt, b, mono in bolaklar:
        r = p.add_run()
        r.text = txt.upper() if katta else txt
        f = r.font
        f.name = MONO if mono else shrift
        f.size = Pt(olcham)
        f.bold = b or qalin
        f.color.rgb = (mono_rang or rang) if mono else rang
    return tb


def yorliq(sl, x, y, matn_, *, fon, rang, olcham=11, en=None,
           bo=Inches(0.28), chegara=None):
    en = en or Inches(0.14 + 0.105 * len(matn_))
    quti(sl, x, y, en, bo, fon=fon, chiziq=chegara, qalinlik=0.9)
    matnli(sl, x, y, en, bo, matn_, shrift=SARLAVHA, olcham=olcham, rang=rang,
           qalin=True, tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
    return x + en


def qosh_qator(sl, chap_bolaklar, raqam, *, tungi=False):
    """Slayd tepasidagi yordamchi qator."""
    y = Inches(0.38)
    x = CHET
    for txt, tur in chap_bolaklar:
        if tur == "vaqt":
            # Vaqt — kichkina, sokin. Urg'u emas, mo'ljal.
            matnli(sl, x, y + Inches(0.03), Inches(0.6), Inches(0.28), txt,
                   shrift=MONO, olcham=11.5,
                   rang=KUL_OCH if tungi else KUL, qalin=True)
            x += Inches(0.52)
        elif tur == "orin":
            x = yorliq(sl, x, y, txt, fon=None, rang=KUL_OCH if tungi else KUL,
                       olcham=10, chegara=KUL_OCH if tungi else CHIZIQ) + Inches(0.13)
        elif tur in ("oson", "qiyin"):
            # Bir ohang, ikki og'irlik — yashil/qizil o'rniga
            if tur == "qiyin":
                x = yorliq(sl, x, y, txt, fon=SIYOH, rang=OQ, olcham=10)
            else:
                x = yorliq(sl, x, y, txt, fon=None, rang=SIYOH, olcham=10,
                           chegara=SIYOH)
            x += Inches(0.13)
        else:
            tb = matnli(sl, x, y + Inches(0.03), Inches(6.2), Inches(0.28), txt,
                        shrift=SARLAVHA, olcham=12,
                        rang=KUL_OCH if tungi else KUL, katta=True)
            tb.text_frame.paragraphs[0].runs[0].font.bold = True
            x += Inches(0.1 + 0.088 * len(txt))
    matnli(sl, EN - CHET - Inches(1.6), y + Inches(0.03), Inches(1.6),
           Inches(0.28), raqam, shrift=MONO, olcham=11,
           rang=KUL_OCH if tungi else KUL, tekis=PP_ALIGN.RIGHT)


def sarlavha(sl, txt, *, tungi=False, y=Inches(0.86), olcham=40):
    matnli(sl, CHET, y, KEN, Inches(0.9), txt, shrift=SARLAVHA, olcham=olcham,
           rang=VARAQ if tungi else SIYOH, qalin=True, katta=True, oraliq=0.98)


# ═══════════════════════════════════════════════════════════════
#  IJTIMOIY TARMOQLAR
# ═══════════════════════════════════════════════════════════════

KANAL = "t.me/nodirmatematika1"
YOUTUBE = "@nodirmatematika"
INSTAGRAM = "instagram.com/nodirmatematika"
KANAL_NOMI = "Matematika Milliy sertifikat"


def _shakl(sl, tur, x, y, w, h, *, fon=None, chiziq=None, qalinlik=1.2,
           burilish=0):
    from pptx.enum.shapes import MSO_SHAPE
    sh = sl.shapes.add_shape(getattr(MSO_SHAPE, tur), int(x), int(y),
                             int(w), int(h))
    sh.shadow.inherit = False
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
    if burilish:
        sh.rotation = burilish
    sh.text_frame.text = ""
    return sh


def ikon_telegram(sl, x, y, o, rang, fon_rang):
    _shakl(sl, "OVAL", x, y, o, o, fon=rang)
    _shakl(sl, "ISOSCELES_TRIANGLE", x + o * 0.26, y + o * 0.28,
           o * 0.48, o * 0.44, fon=fon_rang, burilish=90)


def ikon_youtube(sl, x, y, o, rang, fon_rang):
    _shakl(sl, "ROUNDED_RECTANGLE", x, y + o * 0.13, o, o * 0.74, fon=rang)
    _shakl(sl, "ISOSCELES_TRIANGLE", x + o * 0.36, y + o * 0.32,
           o * 0.34, o * 0.36, fon=fon_rang, burilish=90)


def ikon_instagram(sl, x, y, o, rang, fon_rang):
    _shakl(sl, "ROUNDED_RECTANGLE", x, y, o, o, chiziq=rang, qalinlik=1.6)
    _shakl(sl, "OVAL", x + o * 0.27, y + o * 0.27, o * 0.46, o * 0.46,
           chiziq=rang, qalinlik=1.6)
    _shakl(sl, "OVAL", x + o * 0.70, y + o * 0.14, o * 0.13, o * 0.13,
           fon=rang)


def ijtimoiy(sl, y, *, tungi=False, olcham=13, markaz=False):
    """Uchta tarmoq: ikona + manzil. Bir qatorda."""
    rang = OLTIN if tungi else SIYOH
    fon_rang = TUN if tungi else VARAQ
    matn_rang = VARAQ if tungi else SIYOH
    o = Inches(0.26)
    band = [(ikon_telegram, KANAL), (ikon_youtube, YOUTUBE),
            (ikon_instagram, INSTAGRAM)]
    kengliklar = [Inches(0.26 + 0.088 * len(t) + 0.55) for _, t in band]
    jami = sum(kengliklar)
    x = (EN - jami) / 2 if markaz else CHET
    for (chiz, manzil), w in zip(band, kengliklar):
        chiz(sl, x, y, o, rang, fon_rang)
        matnli(sl, x + Inches(0.38), y - Inches(0.02), w - Inches(0.38),
               Inches(0.3), manzil, shrift=MONO, olcham=olcham,
               rang=matn_rang, ustun=MSO_ANCHOR.MIDDLE)
        x += w


def futer(sl, *, tungi=False):
    """Har slaydning pastki chetidagi kichkina brend qatori."""
    rang = KUL_OCH if tungi else KUL
    matnli(sl, CHET, BO - Inches(0.44), Inches(6.0), Inches(0.26),
           KANAL_NOMI + "  ·  " + KANAL, shrift=MONO, olcham=10.5, rang=rang)
    matnli(sl, EN - CHET - Inches(5.0), BO - Inches(0.44), Inches(5.0),
           Inches(0.26), USTOZ, shrift=SARLAVHA, olcham=11, rang=rang,
           qalin=True, katta=True, tekis=PP_ALIGN.RIGHT)


# ═══════════════════════════════════════════════════════════════
#  Slaydlar
# ═══════════════════════════════════════════════════════════════

def yangi(prs, rasm, *, futerli=True):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    sl.shapes.add_picture(str(rasm), 0, 0, width=EN, height=BO)
    if futerli:
        futer(sl, tungi=rasm.name.startswith("tun"))
    return sl


def izohla(sl, matn_):
    toza = re.sub(r"<[^>]+>", "", matn_).replace("&nbsp;", " ")
    sl.notes_slide.notes_text_frame.text = toza


def s_muqova(prs, varaq, tun):
    sl = yangi(prs, tun, futerli=False)
    matnli(sl, CHET, Inches(1.35), KEN, Inches(0.34),
           "Milliy sertifikat · Bepul jonli dars", shrift=SARLAVHA,
           olcham=15, rang=OLTIN_OCH, qalin=True, katta=True)
    quti(sl, CHET, Inches(1.78), Inches(1.6), Inches(0.035), fon=OLTIN)
    matnli(sl, CHET, Inches(1.9), KEN, Inches(1.5), FAN_KATTA,
           shrift=SARLAVHA, olcham=88, rang=VARAQ, qalin=True, oraliq=0.9)
    matnli(sl, CHET, Inches(3.5), Inches(8.4), Inches(1.3),
           runlar(SHIOR),
           olcham=20, rang=KUL_OCH, oraliq=1.35)
    quti(sl, CHET, Inches(5.75), KEN, Emu(9525), fon=RGBColor(0x3A, 0x42, 0x70))
    matnli(sl, CHET, Inches(5.95), Inches(5), Inches(0.7), KUN,
           shrift=SARLAVHA, olcham=40, rang=VARAQ, qalin=True)
    matnli(sl, CHET + Inches(1.0), Inches(6.16), Inches(5), Inches(0.4),
           OY.upper() + " · 20:00", shrift=MATN, olcham=14,
           rang=KUL_OCH)
    yorliq(sl, EN - CHET - Inches(2.5), Inches(6.0), "BEPUL JONLI DARS",
           fon=OLTIN, rang=TUN, olcham=13, en=Inches(2.5), bo=Inches(0.42))
    matnli(sl, EN - CHET - Inches(4.2), Inches(5.28), Inches(4.2), Inches(0.4),
           USTOZ, shrift=SARLAVHA, olcham=20, rang=VARAQ, qalin=True,
           tekis=PP_ALIGN.RIGHT)
    ijtimoiy(sl, Inches(6.82), tungi=True, olcham=13, markaz=True)
    izohla(sl, "Efirdan 2 daqiqa oldin shu slayd tursin. Boshlanganda: "
               "«Bugun sizga qoida o'rgatmayman. Birga misol ishlaymiz. Har "
               "misolni avval o'zingiz urinib ko'rasiz, keyin birga yechamiz.» "
               "Ovoz va ekranni tekshiring.")


def s_ustoz(prs, varaq, tun, raqam):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Kim gapiryapti")
    matnli(sl, CHET, Inches(1.95), Inches(6.0), Inches(0.9), USTOZ,
           shrift=SARLAVHA, olcham=46, rang=TUN, qalin=True, katta=True)
    matnli(sl, CHET, Inches(2.72), Inches(6.0), Inches(0.4),
           LAVOZIM + " · " + KANAL_NOMI, olcham=16, rang=KUL)
    matnli(sl, CHET, Inches(3.45), Inches(5.9), Inches(2.0),
           IQTIBOS, olcham=16, rang=KUL, oraliq=1.4)
    y = Inches(2.0)
    for son, tavsif in DALILLAR:
        matnli(sl, Inches(7.3), y, Inches(1.5), Inches(0.6), son,
               shrift=SARLAVHA, olcham=32, rang=YORQIN, qalin=True)
        matnli(sl, Inches(8.85), y + Inches(0.11), Inches(3.9), Inches(0.6),
               tavsif, olcham=15, rang=TUN, oraliq=1.25)
        quti(sl, Inches(7.3), y + Inches(0.72), Inches(5.35), Emu(9525),
             fon=RGBColor(0xD5, 0xDA, 0xE8))
        y += Inches(0.94)
    ijtimoiy(sl, Inches(5.85), olcham=13)
    izohla(sl, "2 daqiqadan oshmasin. Ishonch regaliyadan emas, keyingi 70 "
               "daqiqadagi foydadan keladi. Tarmoqlarni bir og'iz eslatib "
               "o'ting: «Kanalga obuna bo'ling, kunlik testlar shu yerda.»")


def s_mavzular(prs, varaq, raqam, mavzular):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Bugun qaysi mavzulardan ishlaymiz")
    # Ro'yxat uzunligiga qarab ustun soni: 8 tagacha 2, undan ko'pi 3
    ustun = 2 if len(mavzular) <= 8 else 3
    qator = -(-len(mavzular) // ustun)
    y0 = Inches(2.3)
    bal = min(Inches(0.86), (Inches(6.95) - y0) / max(qator, 1))
    ustun_en = (KEN - Inches(0.4) * (ustun - 1)) / ustun
    olch = 17 if ustun == 2 else 14.5
    for i, mv in enumerate(mavzular):
        x = CHET + (ustun_en + Inches(0.4)) * (i // qator)
        y = y0 + bal * (i % qator)
        matnli(sl, x, y, Inches(0.45), bal - Inches(0.12), str(i + 1),
               shrift=SARLAVHA, olcham=olch + 3, rang=KUL_OCH, qalin=True)
        matnli(sl, x + Inches(0.5), y + Inches(0.03), ustun_en - Inches(0.5),
               bal - Inches(0.12), mv, olcham=olch, rang=SIYOH, oraliq=1.15)
        quti(sl, x, y + bal - Inches(0.13), ustun_en, Emu(9525),
             fon=RGBColor(0xD5, 0xDA, 0xE8))
    izohla(sl, "Ro'yxatni o'qib chiqing va so'rang: «Qaysi biri sizga eng "
               "qiyin?» Chatdagi javoblarni eslab qoling — o'sha mavzuga "
               "kelganda o'sha odamning ismini ayting.")


def s_format(prs, varaq, raqam):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Qanday ishlaymiz")
    bandlar(sl, ["Savol chiqadi — javobni chatga yozasiz",
                 "Doskada birga yechamiz",
                 "To'g'ri javobni topamiz"])
    izohla(sl, "Qoidani aniq belgilang: «Iltimos, avval o'zingiz urinib "
               "ko'ring. Yechimni ko'rish oson, o'zi yechish qiyin — lekin "
               "imtihonda faqat ikkinchisi ishlaydi.» Slaydda yechim yo'q — "
               "hammasini doskada yozasiz, eslatmada to'g'ri javob bor.")


def s_xarita(prs, varaq, raqam, qamrov, jadval):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Bugungi savollar imtihonning qayerida", olcham=36)
    matnli(sl, CHET, Inches(1.72), KEN, Inches(0.4),
           runlar("Imtihonda <b>45 ta savol</b>. Bugun shulardan "
                  "<b>%d tasi</b>." % len(qamrov)), olcham=16, rang=KUL)
    k, bosh_y = Inches(0.62), Inches(2.28)
    for n in range(1, 46):
        i = n - 1
        x = CHET + (k + Inches(0.09)) * (i % 15)
        y = bosh_y + (k + Inches(0.09)) * (i // 15)
        bor = n in qamrov
        quti(sl, x, y, k, k, fon=SIYOH if bor else OQ,
             chiziq=SIYOH if bor else CHIZIQ, qalinlik=0.75)
        matnli(sl, x, y, k, k, str(n), shrift=MONO, olcham=12,
               rang=OQ if bor else KUL, qalin=bor, tekis=PP_ALIGN.CENTER,
               ustun=MSO_ANCHOR.MIDDLE)
    y = bosh_y + (k + Inches(0.09)) * 3 + Inches(0.12)
    matnli(sl, CHET, y, KEN, Inches(0.3),
           "To'ldirilgan kataklar — bugun ishlaydigan o'rinlar",
           olcham=15, rang=KUL, tekis=PP_ALIGN.CENTER)
    izohla(sl, "Bu slayd — vebinarning eng ishonch beradigan joyi. «Men "
               "savollarni tasodifan tanlamadim. Bazada har misol turi "
               "imtihonning qaysi savoliga tushishi yozilgan.» Panjarani "
               "ko'rsating: oltin kataklar — bugungi joylarimiz.")


def rasmla(sl, rx, kalit, x, y, *, eng_ken=None, eng_bal=None, markaz=None):
    """Formula rasmini tabiiy o'lchamda joylaydi, kerak bo'lsa kichraytiradi."""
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


def s_savol(prs, varaq, raqam, m, rx):
    """Savol + to'rt variant, pastda ustoz jonli yozadigan bo'sh maydon."""
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(m["vaqt"].split(":")[0].lstrip("0") + "′", "vaqt"),
                    (m["mavzu"], "nom"), (m["daraja"], m["daraja"]),
                    ("MS " + m["orin"], "orin")], raqam)

    # ── yuqori kartochka: savol matni + to'rt variant ──
    kotarilgan(sl, CHET, Inches(1.0), KEN, Inches(3.02))
    rasmla(sl, rx, m["k_sav"], CHET + Inches(0.5), Inches(1.32),
           eng_ken=11.2, eng_bal=1.02)
    w = (KEN - Inches(1.3)) / 2
    for i, kal in enumerate(m["k_var"]):
        x = CHET + Inches(0.45) + (w + Inches(0.4)) * (i % 2)
        y = Inches(2.52) + Inches(0.68) * (i // 2)
        quti(sl, x, y, w, Inches(0.58), fon=VARAQ, chiziq=CHIZIQ,
             qalinlik=0.75)
        quti(sl, x, y, Inches(0.44), Inches(0.58), fon=SIYOH)
        matnli(sl, x, y, Inches(0.44), Inches(0.58), "ABCD"[i],
               shrift=SARLAVHA, olcham=16, rang=OQ, qalin=True,
               tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
        rasmla(sl, rx, kal, x + Inches(0.62), y,
               eng_ken=(w - Inches(0.78)) / 914400, eng_bal=0.42,
               markaz=Inches(0.58))

    # ── pastki kartochka: ustoz doskada yechadigan bo'sh maydon ──
    ish_y, ish_b = Inches(4.28), Inches(2.62)
    kotarilgan(sl, CHET, ish_y, KEN, ish_b)
    quti(sl, CHET, ish_y, KEN, Inches(0.045), fon=SIYOH)
    matnli(sl, CHET + Inches(0.3), ish_y + Inches(0.14), Inches(6),
           Inches(0.3), "YECHIM MAYDONI", shrift=SARLAVHA, olcham=11.5,
           rang=KUL_OCH, qalin=True, katta=True)
    matnli(sl, EN - CHET - Inches(6.3), ish_y + Inches(0.14), Inches(6),
           Inches(0.3), "Ekranga yozib ishlanadi", olcham=11.5, rang=KUL_OCH,
           tekis=PP_ALIGN.RIGHT)
    # yozuvni tekis ushlab turadigan xira chiziqlar
    for k in range(1, 5):
        yy = ish_y + Inches(0.62) + Inches(0.44) * (k - 1)
        quti(sl, CHET + Inches(0.3), yy, KEN - Inches(0.6), Emu(9525),
             fon=RGBColor(0xE2, 0xE7, 0xF0))

    matnli(sl, CHET, Inches(7.06), Inches(5), Inches(0.3),
           "Savol bazadan · id %s" % m["qid"], olcham=11.5, rang=KUL)
    matnli(sl, EN - CHET - Inches(5.0), Inches(7.06), Inches(5), Inches(0.3),
           "Javobingizni chatga yozing", olcham=12.5, rang=SIYOH, qalin=True,
           tekis=PP_ALIGN.RIGHT)

    ohang = m["izoh"] or "Savolni o'qing va 60 soniya kuting."
    javob = re.sub("<[^>]+>", "", m["javob"]).replace("&nbsp;", " ")
    andoza = ("%s" + chr(10) * 2
              + "To'g'ri javob (faqat siz ko'rasiz): %s) %s")
    izohla(sl, andoza % (ohang, "ABCD"[m["togri"]], javob.strip()))


def s_yechim(prs, varaq, raqam, m, rx):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(m["vaqt"].split(":")[0].lstrip("0") + "′", "vaqt"),
                    (m["mavzu"] + " - yechim", "nom"),
                    (m["daraja"], m["daraja"]),
                    ("MS " + m["orin"], "orin")], raqam)
    n = len(m["k_qadam"])
    tabiiy = sum(rx.olcham[k][1] for k in m["k_qadam"])
    joy, oraliq = 5.05, 0.16
    # Bo'sh joy qolsa qadamlar kattalashadi (o'qish oson bo'lsin),
    # sig'masa kichrayadi. So'ng blok vertikal markazga qo'yiladi.
    # Kattalashtirish balandlik bilan ham, kenglik bilan ham cheklanadi
    eng_ken = (KEN - Inches(0.62)) / 914400
    keng = max(rx.olcham[k_][0] for k_ in m["k_qadam"])
    k = min(1.42,
            (joy - oraliq * (n - 1)) / max(tabiiy, 0.01),
            eng_ken / max(keng, 0.01))
    band = tabiiy * k + oraliq * (n - 1)
    y = Inches(1.02) + Inches(max(joy - band, 0) / 2)
    for i, kal in enumerate(m["k_qadam"]):
        w, h = rx.olcham[kal]
        H = Inches(h * k)
        quti(sl, CHET, y + (H - Inches(0.36)) / 2, Inches(0.36), Inches(0.36),
             fon=SIYOH)
        matnli(sl, CHET, y + (H - Inches(0.36)) / 2, Inches(0.36),
               Inches(0.36), str(i + 1), shrift=SARLAVHA, olcham=13, rang=OQ,
               qalin=True, tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
        sl.shapes.add_picture(str(rx.yol(kal)), int(CHET + Inches(0.58)),
                              int(y), width=Inches(w * k), height=H)
        y += H + Inches(oraliq)
    quti(sl, CHET, Inches(6.3), KEN, Inches(0.72), fon=SIYOH)
    matnli(sl, CHET + Inches(0.35), Inches(6.3), Inches(1.6), Inches(0.72),
           "JAVOB", shrift=SARLAVHA, olcham=13, rang=OLTIN_OCH, qalin=True,
           ustun=MSO_ANCHOR.MIDDLE)
    matnli(sl, CHET + Inches(1.75), Inches(6.3), Inches(0.6), Inches(0.72),
           "ABCD"[m["togri"]] + ")", shrift=SARLAVHA, olcham=22, rang=OLTIN_OCH,
           qalin=True, ustun=MSO_ANCHOR.MIDDLE)
    rasmla(sl, rx, m["k_javob"], CHET + Inches(2.4), Inches(6.3),
           eng_ken=8.0, eng_bal=0.5, markaz=Inches(0.72))
    izohla(sl, "Har qadamni doskada takrorlang. Oxirgi qadamdan keyin "
               "so'rang: «Tushunarli bo'ldimi?» - chatda «+» yozdiring.")


def s_gap(prs, tun, katta, past):
    sl = yangi(prs, tun, futerli=False)
    matnli(sl, CHET, Inches(2.3), KEN, Inches(2.0), katta, shrift=SARLAVHA,
           olcham=50, rang=VARAQ, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.06)
    matnli(sl, CHET + Inches(1.5), Inches(4.4), KEN - Inches(3.0),
           Inches(1.4), past, olcham=19, rang=KUL_OCH,
           tekis=PP_ALIGN.CENTER, oraliq=1.4)
    izohla(sl, "Sotuvga o'tish nuqtasi. Pauza qiling. «Bugun 16 tasini "
               "yechdik. Bazada 20 mingdan ortiq - va har biriga xuddi "
               "shunday yechim yozilgan.»")


def s_royxat(prs, tun, raqam):
    """Faqat narx: eski narx tepada chizilgan, pastda bugungi narx."""
    sl = yangi(prs, tun, futerli=False)
    qosh_qator(sl, [("80′", "vaqt"), (FAN_QATOR, "nom")],
               raqam, tungi=True)

    kw, kb = Inches(7.4), Inches(4.5)
    kx = (EN - kw) / 2
    ky = Inches(1.75)
    quti(sl, kx, ky, kw, kb, fon=OLTIN)

    # eski narx — ustidan chizilgan
    eski_y = ky + Inches(0.55)
    matnli(sl, kx, eski_y, kw, Inches(0.5), NARX_ESKI + " so'm",
           shrift=SARLAVHA, olcham=30, rang=RGBColor(0x8A, 0x66, 0x18),
           tekis=PP_ALIGN.CENTER)
    quti(sl, kx + Inches(2.35), eski_y + Inches(0.24),
         kw - Inches(4.7), Emu(28575), fon=RGBColor(0x8A, 0x66, 0x18))

    # bugungi narx
    matnli(sl, kx, ky + Inches(1.35), kw, Inches(1.7), NARX,
           shrift=SARLAVHA, olcham=104, rang=TUN, qalin=True,
           tekis=PP_ALIGN.CENTER, oraliq=0.92)
    matnli(sl, kx, ky + Inches(2.95), kw, Inches(0.45), "so'm",
           shrift=SARLAVHA, olcham=26, rang=TUN, qalin=True,
           tekis=PP_ALIGN.CENTER)
    quti(sl, kx + Inches(1.6), ky + Inches(3.6), kw - Inches(3.2),
         Emu(19050), fon=RGBColor(0xA8, 0x7A, 0x18))
    matnli(sl, kx, ky + Inches(3.85), kw, Inches(0.45),
           "Ro'yxatga yozilish uchun", olcham=20, rang=TUN,
           tekis=PP_ALIGN.CENTER)

    izohla(sl, "Ekranni uzoq ushlang. Chegirmani aniq ayting: «Odatdagi "
               "narx %s so'm. Bugun efirda bo'lganlar uchun - %s so'm.» "
               "Bosim o'tkazmang." % (NARX_ESKI, NARX))


# ═══════════════════════════════════════════════════════════════
#  VORONKA SLAYDLARI
#  Tuzilma raqobatchi tahlilidan olindi, dizayn — o'zimizniki.
# ═══════════════════════════════════════════════════════════════

KURS_KUN = 55          # kurs davomiyligi — kunlik narx shundan hisoblanadi

# Imtihonning 45 o'rni — bazadagi `method_types.frequency` dan chiqarilgan
XARITA_45 = [
    "Sonlar va amallar",
    "Sonlar va amallar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Algebraik shakl almashtirishlar",
    "Tenglama va tengsizliklar",
    "Tenglama va tengsizliklar",
    "Tenglama va tengsizliklar",
    "Tenglama va tengsizliklar",
    "Tenglama va tengsizliklar",
    "Tenglama va tengsizliklar",
    "Funksiyalar",
    "Funksiyalar",
    "Matematik analiz asoslari",
    "Matematik analiz asoslari",
    "Geometriya",
    "Geometriya",
    "Geometriya",
    "Geometriya",
    "Geometriya",
    "Geometriya",
    "Geometriya",
    "To'plam, kombinatorika, ehtimollar",
    "To'plam, kombinatorika, ehtimollar",
    "Geometriya — moslashtirish",
    "Geometriya — moslashtirish",
    "Geometriya — moslashtirish",
    "Tenglama va tengsizliklar — ochiq",
    "Tenglama va tengsizliklar — ochiq",
    "Funksiyalar — ochiq",
    "Matematik analiz — ochiq",
    "Matematik analiz — ochiq",
    "Geometriya — ochiq",
    "Geometriya — ochiq",
    "Geometriya — ochiq",
    "Geometriya — ochiq",
    "To'plam, kombinatorika — ochiq",
]


def s_mikro(prs, tun, katta, chaqiriq, izoh):
    """Chatdan javob so'raydigan bitta gapli slayd."""
    sl = yangi(prs, tun, futerli=False)
    matnli(sl, CHET, Inches(2.35), KEN, Inches(2.0), katta, shrift=SARLAVHA,
           olcham=54, rang=VARAQ, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.04)
    w = Inches(5.2)
    quti(sl, (EN - w) / 2, Inches(4.7), w, Inches(0.74), fon=None,
         chiziq=OLTIN, qalinlik=2.0)
    matnli(sl, (EN - w) / 2, Inches(4.7), w, Inches(0.74), chaqiriq,
           shrift=SARLAVHA, olcham=22, rang=OLTIN, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
    izohla(sl, izoh)


def bandlar(sl, ronxat, *, y0=None, oltin_oxirgi=False):
    """Raqamlangan kartalar — barcha ro'yxatli slaydlar uchun yagona ko'rinish.

    Faqat sarlavha yoziladi: slaydda kam matn, gapni notiq aytadi.
    """
    n = len(ronxat)
    ustun = 1 if n <= 4 else 2
    qator = -(-n // ustun)
    y0 = y0 if y0 is not None else Inches(2.25)
    bal = min(Inches(1.05), (Inches(6.95) - y0) / qator)
    ken = (KEN - Inches(0.4) * (ustun - 1)) / ustun
    for i, bosh in enumerate(ronxat):
        x = CHET + (ken + Inches(0.4)) * (i // qator)
        y = y0 + bal * (i % qator)
        h = bal - Inches(0.22)
        oltin = oltin_oxirgi and i == n - 1
        kotarilgan(sl, x, y, ken, h)
        quti(sl, x, y, Inches(0.5), h, fon=OLTIN if oltin else SIYOH)
        matnli(sl, x, y, Inches(0.5), h, str(i + 1), shrift=SARLAVHA,
               olcham=20, rang=TUN if oltin else OQ, qalin=True,
               tekis=PP_ALIGN.CENTER, ustun=MSO_ANCHOR.MIDDLE)
        matnli(sl, x + Inches(0.72), y, ken - Inches(1.0), h, bosh,
               shrift=SARLAVHA, olcham=24 if ustun == 1 else 21,
               rang=OLTIN if oltin else SIYOH, qalin=True, katta=True,
               ustun=MSO_ANCHOR.MIDDLE)


def s_qoidalar(prs, varaq, raqam):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Darsni to'liq o'zlashtirish uchun", olcham=36)
    bandlar(sl, ["Daftar va ruchka", "Tinch joy", "Yozib boring",
                 "Chatda aktiv bo'ling"])
    izohla(sl, "To'rttasini ovoz chiqarib o'qing va chatdan tasdiq oling: "
               "«Daftar oldingizdami? + yozing.» Bu — o'quvchidan rozilik "
               "olish. Rozilik bergan odam oxirigacha qoladi.")


def s_reja4(prs, varaq, raqam):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Bugun nima bo'ladi")
    bandlar(sl, ["Tanishuv", "Savollarni birga yechamiz", "Kurs taqdimoti",
                 "Maxsus taklif"], oltin_oxirgi=True)
    izohla(sl, "4-bandni alohida ta'kidlang: «Oxirigacha qolganlar uchun "
               "maxsus taklif bor.» Bu — efirni tark etmaslik sababi. "
               "Vaqtlarni aytmang, faqat bloklarni sanang.")


def s_natijalar(prs, varaq, raqam):
    """Shogirdlar natijalari. Sertifikat rasmi bo'lsa — qo'yiladi."""
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Shogirdlarim natijalari", olcham=38)
    matnli(sl, CHET, Inches(1.72), KEN, Inches(0.4),
           "Haqiqiy sertifikatlar", olcham=16, rang=KUL)

    n = max(len(NATIJALAR), 1)
    w = (KEN - Inches(0.35) * (n - 1)) / n
    for i, natija in enumerate(NATIJALAR):
        ism, daraja, ball, izoh, rasm = natija
        x = CHET + (w + Inches(0.35)) * i
        kotarilgan(sl, x, Inches(2.3), w, Inches(3.6))
        quti(sl, x, Inches(2.3), w, Inches(0.06), fon=OLTIN)

        # sertifikat rasmi (bo'lsa)
        yol = None
        if rasm and SERTIFIKAT_PAPKA:
            nomzod = Path(SERTIFIKAT_PAPKA) / rasm
            if nomzod.exists():
                yol = nomzod
        if yol:
            from PIL import Image as _Im
            with _Im.open(yol) as im:
                iw, ih = im.size
            eng_bal = Inches(1.9)
            k = min((w - Inches(0.7)) / iw, eng_bal / ih)
            sl.shapes.add_picture(str(yol),
                                  int(x + (w - iw * k) / 2),
                                  int(Inches(2.5)),
                                  width=int(iw * k), height=int(ih * k))
        else:
            quti(sl, x + Inches(0.35), Inches(2.5), w - Inches(0.7),
                 Inches(1.9), fon=VARAQ, chiziq=CHIZIQ, qalinlik=0.75)
            matnli(sl, x, Inches(3.25), w, Inches(0.5),
                   "SERTIFIKAT RASMI", shrift=SARLAVHA, olcham=12,
                   rang=CHIZIQ, qalin=True, tekis=PP_ALIGN.CENTER)

        matnli(sl, x + Inches(0.3), Inches(4.55), w - Inches(0.6),
               Inches(0.4), ism, shrift=SARLAVHA, olcham=20, rang=TUN,
               qalin=True, katta=True, tekis=PP_ALIGN.CENTER)
        matnli(sl, x + Inches(0.3), Inches(5.0), w - Inches(0.6),
               Inches(0.5), daraja, shrift=SARLAVHA, olcham=34,
               rang=OLTIN, qalin=True, tekis=PP_ALIGN.CENTER)
        matnli(sl, x + Inches(0.3), Inches(5.5), w - Inches(0.6),
               Inches(0.32), ball, shrift=MONO, olcham=15, rang=SIYOH,
               qalin=True, tekis=PP_ALIGN.CENTER)
        if izoh:
            matnli(sl, x + Inches(0.25), Inches(5.85), w - Inches(0.5),
                   Inches(0.32), izoh, olcham=14, rang=KUL,
                   tekis=PP_ALIGN.CENTER)

    if not NATIJALAR:
        matnli(sl, CHET, Inches(3.6), KEN, Inches(0.5),
               "Natijalar kiritilmagan", shrift=SARLAVHA, olcham=16,
               rang=CHIZIQ, qalin=True, tekis=PP_ALIGN.CENTER)
    izohla(sl, "Har natija haqida bir og'iz gapiring: kim, qaysi "
               "darajadan boshlagan, nechchi ball olgan. Sertifikat "
               "raqamini ko'rsating — «istagan odam tekshirib ko'rishi "
               "mumkin». Bu ishonchni eng ko'p oshiradigan slayd.")


def s_daraja(prs, varaq, raqam, nom, bosh, oxir, izoh_matn, rang_belgi):
    """Kurs darajasi: imtihonning qaysi savollarini yopadi."""
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, nom, olcham=40)

    yorliq(sl, EN - CHET - Inches(2.3), Inches(0.86), "%d-%d SAVOL"
           % (bosh, oxir), fon=rang_belgi, rang=OQ, olcham=15,
           en=Inches(2.3), bo=Inches(0.44))
    # Har savolni sanamaymiz — bo'limlarni ko'rsatamiz
    korilgan, bolimlar = set(), []
    for k in range(bosh, oxir + 1):
        nomi = XARITA_45[k - 1]
        if nomi not in korilgan:
            korilgan.add(nomi)
            bolimlar.append(nomi)
    bandlar(sl, bolimlar, y0=Inches(2.35))
    izohla(sl, "Bu slayd raqobatchilarda qo'lda yozilgan ro'yxat. Bizda u "
               "bazadan chiqadi — har mavzu imtihonning aniq savoliga "
               "bog'langan. Shuni ayting: «Bu ro'yxatni men o'ylab "
               "topmadim, u imtihon tahlilidan chiqqan.»")


# Hozircha ishlatilmaydi (buyurtma bo'yicha olib tashlandi).
def s_yol(prs, varaq, raqam):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Kurs qanday o'tadi")
    band = [("Har kuni jonli dars", "Kechqurun [20:00] da, [1,5-2] soat"),
            ("Dars yozuvi qoladi", "Ulgurmasangiz — keyin ko'rasiz"),
            ("Uy vazifasi test ko'rinishida", "Har darsdan keyin"),
            ("Har savolga to'liq yechim", "Javob emas — qadamma-qadam yechim"),
            ("Haftada bir mock test", "Real format, real vaqt"),
            ("Savolga javob", "Yopiq kanalda, ustozning o'zidan")]
    w = (KEN - Inches(0.4)) / 2
    for i, (bosh, tavsif) in enumerate(band):
        x = CHET + (w + Inches(0.4)) * (i % 2)
        y = Inches(2.2) + Inches(1.38) * (i // 2)
        kotarilgan(sl, x, y, w, Inches(1.1))
        quti(sl, x, y, Inches(0.055), Inches(1.1), fon=SIYOH)
        matnli(sl, x + Inches(0.4), y + Inches(0.18), w - Inches(0.7),
               Inches(0.4), bosh, shrift=SARLAVHA, olcham=21, rang=SIYOH,
               qalin=True)
        matnli(sl, x + Inches(0.4), y + Inches(0.62), w - Inches(0.7),
               Inches(0.36), tavsif, olcham=15, rang=KUL)
    izohla(sl, "Qavslardagi vaqtlarni o'z jadvalingizga moslang. Har bandni "
               "bir jumlada ayting, o'qib bermang.")


def s_narxgap(prs, tun, raqam):
    sl = yangi(prs, tun, futerli=False)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam, tungi=True)
    matnli(sl, CHET, Inches(1.9), Inches(7.6), Inches(1.9),
           "Shuncha bilimning narxi qancha?", shrift=SARLAVHA, olcham=54,
           rang=VARAQ, qalin=True, katta=True, oraliq=1.02)
    quti(sl, CHET, Inches(4.05), Inches(1.5), Inches(0.035), fon=OLTIN)
    matnli(sl, CHET, Inches(4.35), Inches(7.4), Inches(0.8),
           "Bu — xarajat emas, sarmoya.", olcham=22, rang=KUL_OCH,
           oraliq=1.3)
    izohla(sl, "Sekin gapiring va pauza qiling. Bu slayd narxni aytishdan "
               "oldingi ruhiy tayyorgarlik. Shoshmang.")


def s_kunlik(prs, varaq, raqam, narx_soni):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Keling, birga hisoblaymiz", olcham=38)
    kunlik = int(round(narx_soni / KURS_KUN))
    kw = KEN
    kotarilgan(sl, CHET, Inches(2.25), kw, Inches(2.5))
    matnli(sl, CHET, Inches(2.7), kw, Inches(0.9),
           "%s  :  %d kun" % ("{:,}".format(narx_soni).replace(",", " "),
                              KURS_KUN),
           shrift=SARLAVHA, olcham=44, rang=KUL, qalin=True,
           tekis=PP_ALIGN.CENTER)
    matnli(sl, CHET, Inches(3.55), kw, Inches(1.0),
           "%s so'm / kuniga" % "{:,}".format(kunlik).replace(",", " "),
           shrift=SARLAVHA, olcham=62, rang=SIYOH, qalin=True,
           tekis=PP_ALIGN.CENTER, oraliq=1.0)
    matnli(sl, CHET, Inches(5.1), KEN, Inches(0.5),
           "Bir piyola choy pulicha", olcham=21, rang=KUL,
           tekis=PP_ALIGN.CENTER)
    izohla(sl, "Katta raqamni kunlik chiqimga aylantirish — narxni "
               "qabul qilishning eng oson yo'li. Hisobni ekranda ovoz "
               "chiqarib bajaring, tayyor natijani ko'rsatmang.")


# Hozircha ishlatilmaydi (buyurtma bo'yicha olib tashlandi).
def s_kafolat(prs, varaq, raqam):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Kafolat va ochiq javoblar", olcham=38)
    band = [("[N] kun ichida pul qaytadi",
             "Yoqmasa — sababini so'ramaymiz."),
            ("Sertifikat kafolatlanmaydi",
             "Buni hech kim kafolatlay olmaydi — bu sizning mehnatingizga "
             "bog'liq."),
            ("Materiallar sizda qoladi",
             "Yuklab olasiz, kirish muddati tugasa ham."),
            ("Savolingiz javobsiz qolmaydi",
             "Yopiq kanalda ustozning o'zi javob beradi.")]
    w = (KEN - Inches(0.4)) / 2
    for i, (bosh, tavsif) in enumerate(band):
        x = CHET + (w + Inches(0.4)) * (i % 2)
        y = Inches(2.2) + Inches(2.2) * (i // 2)
        kotarilgan(sl, x, y, w, Inches(1.85))
        quti(sl, x, y, Inches(0.055), Inches(1.85),
             fon=OLTIN if i == 1 else SIYOH)
        matnli(sl, x + Inches(0.42), y + Inches(0.28), w - Inches(0.8),
               Inches(0.5), bosh, shrift=SARLAVHA, olcham=22,
               rang=OLTIN if i == 1 else SIYOH, qalin=True)
        matnli(sl, x + Inches(0.42), y + Inches(0.85), w - Inches(0.8),
               Inches(0.85), tavsif, olcham=16, rang=KUL, oraliq=1.38)
    izohla(sl, "Ikkinchi bandni ALBATTA ayting. «Boshqa joyda "
               "'kafolatlangan A+' deyishsa — ishonmang.» Rostini aytish "
               "eng kuchli sotuv argumenti va uzoq muddatda ishlaydi.")


def s_paket(prs, varaq, raqam):
    sl = yangi(prs, varaq)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam)
    sarlavha(sl, "Kursga nima kiradi")
    bandlar(sl, ["Jonli darslar", "20 000+ test bazasi",
                 "Mavzu qo'llanmalari", "Mock imtihon",
                 "Zaif mavzu tahlili"])
    izohla(sl, "Har bandni bir jumlada ayting. Eng kuchlisi — «zaif mavzu "
               "tahlili»: «Bu sizning o'zingiz sezmagan bo'shliqni "
               "ko'rsatadi.» Unga ko'proq vaqt bering.")


def s_savoljavob(prs, tun, raqam):
    """Yakundan oldingi slayd: savollar va Google Form."""
    sl = yangi(prs, tun, futerli=False)
    qosh_qator(sl, [(FAN_QATOR, "nom")], raqam, tungi=True)
    matnli(sl, CHET, Inches(1.6), KEN, Inches(1.1), "Savollaringiz bormi?",
           shrift=SARLAVHA, olcham=58, rang=VARAQ, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER)
    matnli(sl, CHET, Inches(2.75), KEN, Inches(0.45),
           "Chatga yozing — hammasiga javob beraman", olcham=21,
           rang=KUL_OCH, tekis=PP_ALIGN.CENTER)

    kw, kb = Inches(8.6), Inches(2.5)
    kx, ky = (EN - kw) / 2, Inches(3.75)
    quti(sl, kx, ky, kw, kb, fon=VARAQ)
    quti(sl, kx, ky, kw, Inches(0.09), fon=OLTIN)
    matnli(sl, kx, ky + Inches(0.42), kw, Inches(0.35), "ANKETA",
           shrift=SARLAVHA, olcham=13, rang=KUL, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER)
    matnli(sl, kx + Inches(0.4), ky + Inches(0.92), kw - Inches(0.8),
           Inches(0.7), "Ro'yxatdan o'tish — anketa orqali",
           shrift=SARLAVHA, olcham=28, rang=TUN, qalin=True,
           tekis=PP_ALIGN.CENTER)
    matnli(sl, kx + Inches(0.4), ky + Inches(1.68), kw - Inches(0.8),
           Inches(0.4), "Havolani admin guruhga tashlaydi", olcham=18,
           rang=SIYOH, tekis=PP_ALIGN.CENTER)

    izohla(sl, "Havolani ekranga chiqarmaymiz — admin uni guruhga tashlaydi. "
               "Siz faqat ayting: «Ro'yxatdan o'tish anketa orqali, havola "
               "guruhda bo'ladi.» Anketa: " + FORMA)


def s_yakun(prs, tun):
    sl = yangi(prs, tun, futerli=False)
    matnli(sl, CHET, Inches(2.4), KEN, Inches(1.4), "Rahmat",
           shrift=SARLAVHA, olcham=74, rang=VARAQ, qalin=True, katta=True,
           tekis=PP_ALIGN.CENTER)
    w = KEN / 3
    for i, (yor, qiy) in enumerate((("Admin", ADMIN),
                                    ("Kirish", "Yopiq kanal"),
                                    ("Muddat", MUDDAT))):
        x = CHET + w * i
        matnli(sl, x, Inches(4.15), w, Inches(0.3), yor, shrift=SARLAVHA,
               olcham=12, rang=KUL_OCH, qalin=True, katta=True,
               tekis=PP_ALIGN.CENTER)
        matnli(sl, x, Inches(4.52), w, Inches(0.5), qiy, shrift=MONO,
               olcham=22, rang=VARAQ, qalin=True, tekis=PP_ALIGN.CENTER)
    quti(sl, CHET + Inches(2.0), Inches(5.5), KEN - Inches(4.0), Emu(9525),
         fon=RGBColor(0x3A, 0x42, 0x70))
    matnli(sl, CHET, Inches(5.72), KEN, Inches(0.3),
           "Kunlik testlar va darslar", shrift=SARLAVHA, olcham=12,
           rang=KUL_OCH, qalin=True, katta=True, tekis=PP_ALIGN.CENTER)
    ijtimoiy(sl, Inches(6.18), tungi=True, olcham=15, markaz=True)
    izohla(sl, "Savol-javob. Chatdagi savollarga javob bering. Efirni "
               "to'satdan yopmang - muddat tugagunga qadar admin javob "
               "berishini eslating.")


# ═══════════════════════════════════════════════════════════════
#  Yig'ish
# ═══════════════════════════════════════════════════════════════

def qur() -> None:
    varaq, tun = fonlar()
    ms = olcha()

    # ── formulalarni bitta xelatex yurishida rasmga aylantiramiz ──
    rx = Rasmxona(ILDIZ / "brand" / "vebinar" / "_formula")
    for m in ms:
        m["k_sav"] = rx.qosh(m["sav_tex"], pt=23, en_pt=820)
        m["k_var"] = [rx.qosh(v, pt=19, en_pt=340) for v in m["var_tex"]]
        m["k_qadam"] = [rx.qosh(q, pt=17, en_pt=830) for q in m["qadam_tex"]]
        m["k_javob"] = rx.qosh(m["javob_tex"], pt=23, en_pt=560,
                               matn_rangi="oqrang", formula_rangi="oqrang")
    print("formula bo'laklari:", len(rx.buyurtma))
    rx.yasa()

    prs = Presentation()
    prs.slide_width, prs.slide_height = EN, BO

    mavzular, korilgan = [], set()
    qamrov, mavzu_orin = [], {}
    for m in ms:
        if m["mavzu"] not in korilgan:
            korilgan.add(m["mavzu"])
            mavzular.append(m["mavzu"])
        qamrov += m["orinlar"]
        mavzu_orin.setdefault(m["mavzu"], set()).update(m["orinlar"])
    qamrov = sorted(set(qamrov))
    # Jadval mavzu nomi bo'yicha emas, rasmiy spetsifikatsiya bo'limlari
    # bo'yicha guruhlanadi — shunda qatorlar soni misollar sonidan
    # qat'i nazar bo'limlar soni bilan chegaralanadi.
    bolim_orin: dict[str, list[int]] = {}
    for o in qamrov:
        if 1 <= o <= len(XARITA_45):
            bolim_orin.setdefault(XARITA_45[o - 1], []).append(o)
    jadval = [[", ".join(str(o) for o in v), k]
              for k, v in bolim_orin.items()]

    jami = 12 + len(ms) + 8
    n = [0]

    def raqam():
        n[0] += 1
        return "%02d / %d" % (n[0], jami)

    # ── 1. OCHILISH: mikro-harakatlar ──
    s_muqova(prs, varaq, tun); n[0] += 1
    s_mikro(prs, tun, "Ovoz eshitilyaptimi?", "Chatga + yozing",
            "Birinchi mikro-harakat. Chatni jonlantiradi va texnikani "
            "tekshiradi. 20 soniya kuting, javob yozganlarni ism bilan "
            "salomlashtiring."); n[0] += 1
    s_qoidalar(prs, varaq, raqam())
    s_reja4(prs, varaq, raqam())

    # ── 2. ISHONCH ──
    s_ustoz(prs, varaq, tun, raqam())
    s_natijalar(prs, varaq, raqam())

    # ── 3. QIYMAT: 16 ta savol ──
    s_mavzular(prs, varaq, raqam(), mavzular)
    s_format(prs, varaq, raqam())
    s_xarita(prs, varaq, raqam(), qamrov, jadval)
    for m in ms:
        # Yechim slaydi yig'ilmaydi — yechim jonli, doskada ishlanadi.
        s_savol(prs, varaq, raqam(), m, rx)

    # ── 4. KO'PRIK ──
    s_gap(prs, tun, "20 ta savol. Bittasi ham tasodifiy emas.",
          GAP_PAST); n[0] += 1
    s_mikro(prs, tun, MIKRO2,
            "Chatga + yozing",
            "Ikkinchi mikro-harakat — sotuvga o'tishdan oldin. Chatdagi "
            "«+» soni auditoriya qiziqishini ko'rsatadi."); n[0] += 1

    # ── 5. MAHSULOT ──
    s_daraja(prs, varaq, raqam(), "C, C+ daraja", 1, 15,
             "Birinchi bosqich — imtihonning asosiy qismini yopadi.", SIYOH)
    s_daraja(prs, varaq, raqam(), "B, B+ daraja", 16, 30,
             "Ikkinchi bosqich — o'rta va yuqori ball uchun.", YORQIN)
    s_daraja(prs, varaq, raqam(), "A, A+ daraja", 31, 45,
             "Uchinchi bosqich — ochiq savollar va eng yuqori daraja.", OLTIN)
    s_paket(prs, varaq, raqam())

    # ── 6. NARX ──
    s_narxgap(prs, tun, raqam())
    s_kunlik(prs, varaq, raqam(), 100000)
    s_royxat(prs, tun, raqam())

    # ── 7. YAKUN ──
    s_savoljavob(prs, tun, raqam())
    s_yakun(prs, tun); n[0] += 1

    # Fayl PowerPointda ochiq bo'lsa yozib bo'lmaydi — bo'sh nom topamiz
    nishon = None
    for i in range(6):
        nom = CHIQISH if i == 0 else CHIQISH.with_name(
            "%s-yangi%s%s" % (CHIQISH.stem, "" if i == 1 else i, CHIQISH.suffix))
        try:
            prs.save(nom)
            nishon = nom
            break
        except PermissionError:
            continue
    if nishon is None:
        raise SystemExit("faylni yozib bo'lmadi — PowerPointda ochiq bo'lsa yoping")
    print("%s — %d slayd, %.1f KB"
          % (nishon.name, len(prs.slides._sldIdLst),
             nishon.stat().st_size / 1024))


if __name__ == "__main__":
    qur()
