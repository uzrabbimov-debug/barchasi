"""INOVA savol matnini LaTeXga aylantiradi.

Qo'lda yozilgan belgi ro'yxati yaramaydi: kitobda Unicode matematik
alfanumerik blokining (U+1D400…U+1D7FF) turli qismlari ishlatilgan va
har yangi mavzuda yangi belgi chiqadi. Shuning uchun harf Unicode NOMI
bo'yicha aniqlanadi — «MATHEMATICAL ITALIC SMALL NU» dan `\\nu`.

Konvertatsiya matematik MA'NONI o'zgartirmaydi: manbada `150∙10^{6}`
bo'lsa natija `$150\\times10^{6}$` — koeffitsiyent, daraja va birlik
saqlanadi. Tanilmagan belgi jimgina tushib qolmaydi: u ogohlantirish
ro'yxatiga tushadi va QA uni REVIEW_REQUIRED qilib belgilaydi.
"""
from __future__ import annotations

import re
import unicodedata

BS = chr(92)
# Tayyor LaTeX bo'lagi vaqtincha shu belgi orasiga yashiriladi —
# qochirish bosqichi uni buzmasin.
BAND = "\x00"

LATEX_QOCHIRISH = {
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}

# Yunon harfining LaTeX nomi. Kitobdagi shakl `\varphi` va
# `\varepsilon` ga yaqin.
YUNON_LATEX = {
    "ALPHA": "alpha", "BETA": "beta", "GAMMA": "gamma", "DELTA": "delta",
    "EPSILON": "varepsilon", "ZETA": "zeta", "ETA": "eta", "THETA": "theta",
    "IOTA": "iota", "KAPPA": "kappa", "LAMDA": "lambda", "LAMBDA": "lambda",
    "MU": "mu", "NU": "nu", "XI": "xi", "PI": "pi", "RHO": "rho",
    "SIGMA": "sigma", "TAU": "tau", "UPSILON": "upsilon", "PHI": "varphi",
    "CHI": "chi", "PSI": "psi", "OMEGA": "omega",
}
# LaTeXda alohida katta harf buyrug'i bor yunon harflari.
KATTA_YUNON = {"GAMMA", "DELTA", "THETA", "LAMBDA", "LAMDA", "XI", "PI",
               "SIGMA", "UPSILON", "PHI", "PSI", "OMEGA"}

# Matematik rejim talab qiladigan, yunon bo'lmagan belgilar.
OPERATOR = {
    "∙": "cdot", "·": "cdot", "⋅": "cdot", "•": "cdot", "×": "times",
    "÷": "div", "≤": "leq", "≥": "geq", "≠": "neq", "≈": "approx",
    "≅": "cong", "∞": "infty", "→": "rightarrow", "∠": "angle",
    "√": "surd", "±": "pm", "∆": "Delta", "Δ": "Delta", "∑": "sum",
    "∈": "in", "∥": "parallel", "⊥": "perp", "°": "circ", "′": "prime",
}
# Matn rejimida qoladigan belgilar. Qo'shtirnoq va tutuq belgisiga
# tegilmaydi: fontspec ularni asl ko'rinishida chiqaradi, almashtirish
# esa o'zbekcha `bo‘lgan` ni buzib yuboradi.
MATNIY = {"–": "--", "—": "---", "‒": "--",
          "−": "$-$", " ": " "}

MINUS = "[-–—−]"
# O'zbek imlosidagi tutuq belgisi va qo'shtirnoqlar — fontspec ularni
# to'g'ri chiqaradi, shuning uchun ogohlantirish ro'yxatiga tushmaydi.
TANISH_TINISH = "‘’“”„«»…ʻʼ–—− "


def _yunon(belgi: str) -> str | None:
    """Unicode nomidan yunon harfining LaTeX buyrug'ini chiqaradi."""
    try:
        nom = unicodedata.name(belgi)
    except ValueError:
        return None
    # Nom ikki xil bo'ladi: «GREEK SMALL LETTER NU» va matematik
    # blokda «MATHEMATICAL ITALIC SMALL NU» — ikkalasi ham yunon harfi.
    if "GREEK" not in nom and "MATHEMATICAL" not in nom:
        return None
    oxirgi = nom.split()[-1]
    latex = YUNON_LATEX.get(oxirgi)
    if latex is None:
        return None
    # `{}` buyruq nomini keyingi harfdan ajratadi: `\omegaR` emas,
    # `\omega{}R`. Matematik rejimda `{}` hech narsa chizmaydi.
    if "CAPITAL" in nom:
        if oxirgi not in KATTA_YUNON:
            return None  # LaTeXda buyrug'i yo'q — lotin harfiday chiqadi
        return latex.replace("var", "").capitalize() + "{}"
    return latex + "{}"


def _lotin(belgi: str) -> str | None:
    """Matematik italik/qalin lotin harfini oddiy harfga qaytaradi."""
    kod = ord(belgi)
    # Italic, bold, bold-italic, script, sans — hammasi A-Z, a-z tartibida.
    for boshi in (0x1D434, 0x1D400, 0x1D468, 0x1D49C, 0x1D5A0, 0x1D608):
        if boshi <= kod <= boshi + 51:
            siljish = kod - boshi
            return (chr(ord("A") + siljish) if siljish < 26
                    else chr(ord("a") + siljish - 26))
    return None


def _matem_belgi(belgi: str) -> str | None:
    """Belgining matematik rejimdagi ko'rinishini qaytaradi."""
    lotin = _lotin(belgi)
    if lotin is not None:
        return lotin
    yunon = _yunon(belgi)
    if yunon is not None:
        return BS + yunon
    if belgi in OPERATOR:
        return BS + OPERATOR[belgi] + "{}"
    return None


class _Bandlar:
    """Tayyor LaTeX bo'laklarini saqlaydi va o'rniga belgi qo'yadi."""

    def __init__(self) -> None:
        self.royxat: list[str] = []

    def qo(self, latex: str) -> str:
        self.royxat.append(latex)
        return f"{BAND}{len(self.royxat) - 1}{BAND}"

    def tikla(self, matn: str) -> str:
        return re.sub(rf"{BAND}(\d+){BAND}",
                      lambda m: self.royxat[int(m.group(1))], matn)


# Ilmiy yozuv: `150∙10^{6}`, `0,53∙10^{–10}`, `10^{6}`. Manbadagi
# ko'paytirish belgisi turlicha (∙ · ⋅ × x *) — hammasi canonical
# `\times` ga keladi, koeffitsiyent va daraja aynan saqlanadi.
KOPAYTIRISH = "[∙·⋅•×xX*]"
ILMIY = re.compile(
    rf"(?:(\d+(?:[.,]\d+)?)\s*{KOPAYTIRISH}\s*)?"
    rf"10\s*\^\s*\{{\s*({MINUS}?)\s*(\d+)\s*\}}"
)
# Burchak kitobda `360^{O}` — yuqori indeksdagi katta O harfi. Bu faqat
# SONDAN keyin daraja bo'ladi; `x^{O}` (o'zgaruvchi darajasi) tegilmaydi.
DARAJA_O = re.compile(r"(?<=\d)\s*\^\s*\{\s*[OoО0о]\s*\}")
# Matematik harfdan keyingi daraja/indeks shu formulaning bir qismi.
MATEM_DARAJA = re.compile(r"(.)([\^_])\s*\{([^{}]*)\}")
YUQORI = re.compile(r"\^\s*\{([^{}]*)\}")
QUYI = re.compile(r"(?<!\\)_\s*\{([^{}]*)\}")


def _indeks_matni(xom: str, matematik: bool = False) -> str:
    """Daraja/indeks ichidagi matnni tozalaydi (minus, italik harf).

    `matematik=True` — indeks allaqachon `$...$` ichida. Bunda buyruq
    yana `$` bilan o'ralmaydi: `v_{o′r}` da `$\prime$` ichki `$` ni
    yopib, «Missing } inserted» xatosini bergan edi.
    """
    matn = re.sub(MINUS, "-", xom.strip())
    bolaklar = []
    for belgi in matn:
        matem = _matem_belgi(belgi)
        if matem and matem.startswith(BS) and not matematik:
            # Indeks matn rejimida — buyruq $...$ ichiga olinadi.
            bolaklar.append(f"${matem}$")
        else:
            bolaklar.append(matem or belgi)
    return "".join(bolaklar)


def tayyorla(xom: str) -> tuple[str, list[str]]:
    """Xom savol matnini LaTeXga aylantiradi.

    Qaytaradi: (latex, ogohlantirishlar). Ogohlantirish bo'lsa savol QA
    da REVIEW_REQUIRED bo'ladi — hech narsa avtomatik "tuzatilmaydi".
    """
    bandlar = _Bandlar()
    ogohlar: list[str] = []

    def ilmiy(m: re.Match) -> str:
        koef, ishora, daraja = m.group(1), m.group(2), m.group(3)
        # O'nlik verguli manbadagidek qoladi, lekin matematik rejimda
        # `,` dan keyin bo'shliq qo'yiladi — `{,}` uni to'sadi.
        bosh = f"{koef.replace(',', '{,}')}{BS}times" if koef else ""
        return bandlar.qo(f"${bosh}10^{{{'-' if ishora else ''}{daraja}}}$")

    matn = ILMIY.sub(ilmiy, xom)

    daraja_soni = len(DARAJA_O.findall(matn))
    if daraja_soni:
        matn = DARAJA_O.sub(bandlar.qo(f"$^{{{BS}circ}}$"), matn)
        ogohlar.append(f"DARAJA_TIKLANDI: {daraja_soni} ta `^{{O}}` gradusga")

    def matem_daraja(m: re.Match) -> str:
        asos = _matem_belgi(m.group(1))
        if asos is None:
            return m.group(0)  # lotin matni — pastda textsuperscript bo'ladi
        return bandlar.qo(
            f"${asos}{m.group(2)}{{{_indeks_matni(m.group(3), True)}}}$")

    matn = MATEM_DARAJA.sub(matem_daraja, matn)
    matn = YUQORI.sub(
        lambda m: bandlar.qo(BS + "textsuperscript{"
                             + _indeks_matni(m.group(1)) + "}"), matn)
    matn = QUYI.sub(
        lambda m: bandlar.qo(BS + "textsubscript{"
                             + _indeks_matni(m.group(1)) + "}"), matn)

    # Qolgan belgilar: matematik ketma-ketlik bitta $...$ ichiga
    # yig'iladi, shunda `2πR` uzuq-yuluq emas, yaxlit formula chiqadi.
    natija: list[str] = []
    tuplam: list[str] = []

    def yop() -> None:
        if tuplam:
            natija.append(bandlar.qo("$" + "".join(tuplam) + "$"))
            tuplam.clear()

    for belgi in matn:
        matem = _matem_belgi(belgi)
        if matem is not None:
            tuplam.append(matem)
            continue
        yop()
        if belgi in MATNIY:
            natija.append(MATNIY[belgi])
        elif belgi in LATEX_QOCHIRISH:
            natija.append(LATEX_QOCHIRISH[belgi])
        else:
            if (ord(belgi) > 0x2000 and belgi not in TANISH_TINISH
                    and unicodedata.category(belgi)[0] in "SPC"):
                ogohlar.append(f"NOMALUM_BELGI: U+{ord(belgi):04X} "
                               f"{unicodedata.name(belgi, '?')}")
            natija.append(belgi)
    yop()

    return bandlar.tikla("".join(natija)), ogohlar


def oddiy_qochir(matn: str) -> str:
    """Sarlavha kabi formula bo'lmagan matnni qochiradi."""
    return "".join(LATEX_QOCHIRISH.get(b, b) for b in matn)
