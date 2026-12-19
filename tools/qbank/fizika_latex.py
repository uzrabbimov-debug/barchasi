# -*- coding: utf-8 -*-
"""DOCX dan ajratilgan fizika matnini render qilinadigan LaTeX ga aylantiradi.

Manba matnida OMML dan kelgan aralash yozuv bo'ladi:
    √3      ildiz            -> \\sqrt{3}
    ∙       ko'paytirish     -> \\cdot
    10^{-21}  daraja          -> $10^{-21}$
    Ω, µ, °, λ, α …          -> LaTeX buyruqlari
    (a)/(b) kasr             -> \\dfrac{a}{b}

Nega alohida modul: bu ish 770 qatorning HAR birida takrorlanadi va xato
qilinsa savol render bo'lmaydi yoki jimgina noto'g'ri ko'rinadi. Bir joyda
turgani uchun tuzatish ham bir joyda bo'ladi.

Chiqish shakli mavjud korpus bilan bir xil (id 22765 namunasi):

    <savol matni>
    \\par\\medskip
    \\noindent\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}
    A) $...$ & B) $...$ \\\\[1.6ex]
    C) $...$ & D) $...$
    \\end{tabular}
"""
from __future__ import annotations

import re

# ── belgi almashtirishlar ────────────────────────────────────────
# Tartib muhim: uzunroq naqsh oldin turadi.
BELGILAR = [
    # Manbada minus o'rniga tire/uzun tire yoziladi (U+2013/U+2212/U+2014).
    # Matematika rejimida ular xelatex uchun oddiy Unicode belgi va shrift
    # ularni topa olmasa render yiqiladi.
    ("−", "-"), ("–", "-"), ("—", "-"),
    ("∙", r"\cdot "), ("·", r"\cdot "), ("×", r"\times "),
    ("≈", r"\approx "), ("≠", r"\neq "), ("≤", r"\leqslant "),
    ("≥", r"\geqslant "), ("→", r"\rightarrow "), ("↔", r"\leftrightarrow "),
    ("±", r"\pm "), ("∓", r"\mp "), ("∞", r"\infty "),
    ("Ω", r"\Omega "), ("Δ", r"\Delta "), ("π", r"\pi "),
    ("α", r"\alpha "), ("β", r"\beta "), ("γ", r"\gamma "),
    ("λ", r"\lambda "), ("μ", r"\mu "), ("µ", r"\mu "),
    ("ν", r"\nu "), ("ρ", r"\rho "), ("σ", r"\sigma "),
    ("τ", r"\tau "), ("φ", r"\varphi "), ("ϑ", r"\vartheta "),
    ("θ", r"\theta "), ("ω", r"\omega "), ("Φ", r"\Phi "),
    ("ε", r"\varepsilon "), ("η", r"\eta "), ("ξ", r"\xi "),
    ("°", r"^\circ "), ("‰", r"\permil "),
    # U+25E6 «oq doiracha» — Word'da gradus o'rniga shu belgi qo'yiladi
    # («harorat 500 ^{◦}C»). U `°` EMAS, shuning uchun alohida yozilgan.
    ("◦", r"\circ "),
]

# `(a)/(b)` -> `\dfrac{a}{b}`. Ichma-ich qavslarni hisobga oladi.
KASR = re.compile(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)\s*/\s*\(([^()]*(?:\([^()]*\)[^()]*)*)\)")
# `√[3]x` yoki `√x`
ILDIZ_DARAJA = re.compile(r"√\[([^\]]+)\]")
# LaTeX'da maxsus ma'noli belgilar (matn qismida)
MATN_QOCHISH = {"%": r"\%", "&": r"\&", "#": r"\#", "_": r"\_"}


def _kasrlar(s: str) -> str:
    oldingi = None
    while oldingi != s:
        oldingi = s
        s = KASR.sub(r"\\dfrac{\1}{\2}", s)
    return s


# Word'da qo'shni sup/sub run'lar alohida chiqadi va `_{2}_{ }` yoki
# `^{–}^{1}` kabi ikki karra indeks hosil bo'ladi — LaTeX buni rad etadi
# («Double subscript», «Double superscript») va SAVOL UMUMAN SAQLANMAYDI.
BOSH_INDEKS = re.compile(r"([_^])\{\s*\}")
QOSH_INDEKS = re.compile(r"([_^])\{([^{}]*)\}\1\{([^{}]*)\}")


def _indekslarni_tozala(s: str) -> str:
    """Bo'sh va ketma-ket indekslarni birlashtiradi."""
    s = BOSH_INDEKS.sub("", s)                    # `_{ }` -> yo'q
    oldingi = None
    while oldingi != s:                            # `_{a}_{b}` -> `_{ab}`
        oldingi = s
        s = QOSH_INDEKS.sub(r"\1{\2\3}", s)
    return s


def matematik(s: str) -> str:
    """Formulaviy bo'lakni LaTeX ga aylantiradi (`$...$` ichiga qo'yish uchun)."""
    s = _indekslarni_tozala(s)
    s = _kasrlar(s)
    s = ILDIZ_DARAJA.sub(r"\\sqrt[\1]", s)
    # Yakka `√` — PDF manbalarida ildiz ostidagi son RASM bo'lgani uchun
    # matnga faqat belgi tushadi («80√» yoki shunchaki «√»). `\sqrt` ga
    # aylantirilsa xelatex «Missing { inserted» berib SAVOLNI YO'QOTADI.
    # `\surd` — argumentsiz ildiz belgisi, u xavfsiz renderlanadi.
    s = re.sub(r"√(?![\{\[]|\d|[a-zA-Zα-ωΑ-Ω])", r"\\surd ", s)
    s = s.replace("√", r"\sqrt")
    for xom, latex in BELGILAR:
        s = s.replace(xom, latex)
    # `\sqrt` dan keyin qavs yo'q bo'lsa keyingi bo'lakni qavsga olamiz.
    # INDEKS ILDIZ ICHIDA qolishi shart: `√q_{1}` -> `\sqrt{q_{1}}`.
    # `\sqrt{q}_{1}` noto'g'ri bo'lardi — u «q ning ildizi, indeks 1» degani.
    s = re.sub(r"\\sqrt(?![\{\[])(\d+|[a-zA-Z])((?:_\{[^}]*\}|\^\{[^}]*\})*)",
               r"\\sqrt{\1\2}", s)
    # O'nlik vergul: 0,25 -> 0{,}25 (LaTeX vergulni operator deb bo'shliq qo'yadi)
    s = re.sub(r"(?<=\d),(?=\d)", "{,}", s)
    # YALANG'OCH `%` — LaTeX da IZOH belgisi: qator oxirigacha hamma narsani
    # yutadi. Variantlar jadvali ikki ustunli bo'lgani uchun `A) 60 %` dan
    # keyingi butun variant ko'rinmay qoladi («A) 60C) 25» bo'lib chiqadi).
    # OMML dan kelgan variantlar allaqachon `\%` bo'lib keladi, shuning uchun
    # muammo faqat manba oddiy MATN `%` yozganda chiqadi va darvozalar uni
    # ushlamasdi — savol `qc_passed` bo'lib toza ko'rinardi.
    s = re.sub(r"(?<!\\)%", r"\\%", s)
    return s.strip()


def matn(s: str) -> str:
    """Oddiy matn bo'lagi: LaTeX maxsus belgilarini qochiradi."""
    for xom, latex in MATN_QOCHISH.items():
        s = s.replace(xom, latex)
    return s


# Formulaviy ko'rinishdagi bo'lak: son, daraja, ildiz, kasr, indeksli o'zgaruvchi.
# DIQQAT: birinchi muqobil RAQAM bilan boshlanishi shart. Aks holda yolg'iz
# vergul yoki nuqta ham «formula» deb olinib `bo'lsa$,$` bo'lib qolardi —
# tinish belgisi kursivga aylanib, oldidan-keyinidan bo'shliq paydo bo'lardi.
FORMULA = re.compile(
    # LaTeX buyrug'i: `\vec{v}_{1}`, `\sqrt{3}`, `\Delta t`.
    # Bularsiz `\vec{v}` matn rejimida qolib «\vec allowed only in math
    # mode» xatosi chiqardi va savol saqlanmasdi.
    r"(\\[a-zA-Z]+(?:\{[^{}]*\})?(?:_\{[^}]*\}|\^\{[^}]*\})*"
    # Izotop: `^{225}_{88}Ra`, ion zaryadi bilan ham: `^{235}_{92}U^{+1}`.
    # Oxirgi `(...)*` bo'lmasa `U` dan keyingi `^{+1}` matn rejimida qolib
    # «Missing $ inserted» berardi va savol saqlanmasdi.
    r"|\^\{[^}]*\}_\{[^}]*\}[A-Za-z]+(?:\^\{[^}]*\}|_\{[^}]*\})*"
    # Yopuvchi qavsdan keyingi daraja: `(daqiqa)^{-1}`, `(mol)^{-1}`.
    # Fizikada o'lchov birligi shu shaklda yoziladi va juda tez uchraydi.
    r"|\)\s*(?:\^\{[^}]*\}|_\{[^}]*\})+"
    # YAKKA daraja/indeks bloki: `harorat 500 ^{◦}C`. Manbada son bilan
    # daraja orasida PROBEL turadi, shuning uchun son bo'lagiga qo'shilmaydi
    # va hech bir shoxga tushmasdi — `^{◦}` matn rejimida qolib xelatex
    # «Missing $ inserted» berardi va SAVOL UMUMAN SAQLANMASDI.
    r"|(?:\^|_)\{[^}]*\}"
    # Indeksli o'zgaruvchi: `q_{1}`, `v^{2}`, `E_{k}`
    r"|[a-zA-Zα-ωΑ-Ω](?:\^\{[^}]*\}|_\{[^}]*\})+"
    # Son va uning indekslari: `10^{-8}`, `3`, `0,25`
    r"|\d+(?:[.,]\d+)*(?:\^\{[^}]*\}|_\{[^}]*\})*"
    r"|√[^\s]*|\([^()]*\)\s*/\s*\([^()]*\))")


def aralash(s: str) -> str:
    """Matn ichidagi formulaviy bo'laklarni `$...$` ga o'raydi.

    Butun matnni matematik rejimga qo'yib bo'lmaydi — o'zbekcha so'zlar
    kursiv bo'lib, bo'shliqlar yo'qolib ketadi.
    """
    # Indekslarni AVVAL tozalaymiz: `10^{–}^{8}` bo'lakka bo'linsa, ikkinchi
    # `^{8}` matematika rejimidan tashqarida qolib «Missing $» beradi.
    # `60O` -> `60°`. PDF manbalarida gradus belgisi bosh `O` harfi
    # bo'lib chiqadi (`60O burchak`, `sin53O=0,8`). Bu FORMULAGA
    # BO'LINISHDAN OLDIN bajarilishi shart — aks holda `60` va `O`
    # ajralib ketadi va almashtirish ishlamaydi.
    # `(?<![A-Za-z])` kimyoviy formulani himoya qiladi: `H2O`,
    # `CO2` da raqamdan oldin harf turadi, gradusda esa turmaydi.
    s = re.sub(r"(?<![A-Za-z])(\d{1,3})O\b", r"\1^{\\circ}", s)
    s = _indekslarni_tozala(s)
    natija = []
    oxirgi = 0
    for m in FORMULA.finditer(s):
        natija.append(matn(s[oxirgi:m.start()]))
        natija.append("$" + matematik(m.group(0)) + "$")
        oxirgi = m.end()
    natija.append(matn(s[oxirgi:]))
    return "".join(natija)


def variant_latex(qiymat: str) -> str:
    """Variant matni — deyarli har doim formulaviy, butunlay `$...$` ichida."""
    q = qiymat.strip()
    if not q:
        return ""
    # Sof matnli variant («o'zgarmaydi», «2 marta ortadi») — matn rejimida
    if re.search(r"[a-zA-Zа-яА-Я']{4,}", re.sub(r"\\[a-zA-Z]+", "", q)):
        return aralash(q)
    return "$" + matematik(q) + "$"


def savol_latex(savol_matni: str, variantlar: dict | None,
                tikz: str | None = None) -> str:
    """To'liq `latex_body`: savol + (chizma) + variantlar jadvali.

    Variantlar mavjud korpusdagi bilan bir xil ikki ustunli `tabular` da.
    A-F (moslashtirish savollari) uchun uch qator chiqadi.

    `tikz` berilsa u savol matni bilan variantlar orasiga `\\shakl{...}`
    ichida qo'yiladi — mavjud fizika savollari shu shaklda yozilgan.
    """
    bolaklar = [aralash(savol_matni.strip())]
    if tikz:
        ichki = tikz.strip()
        bolaklar.append(ichki if ichki.startswith("\\shakl")
                        else "\\shakl{%s}" % ichki)
    if not variantlar:
        return "\n".join(bolaklar) + "\n"

    harflar = [h for h in "ABCDEF" if h in variantlar]
    kataklar = [f"{h}) {variant_latex(variantlar[h])}" for h in harflar]

    qatorlar = []
    for i in range(0, len(kataklar), 2):
        juft = kataklar[i:i + 2]
        qatorlar.append(" & ".join(juft) if len(juft) == 2 else juft[0] + " &")

    jadval = " \\\\[1.6ex]\n".join(qatorlar)
    bolaklar.append("\\par\\medskip")
    bolaklar.append(
        "\\noindent\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}")
    bolaklar.append(jadval)
    bolaklar.append("\\end{tabular}")
    return "\n".join(bolaklar) + "\n"


def stem_text(savol_matni: str) -> str:
    """Qidiruv uchun oddiy matn — LaTeX belgilarisiz."""
    s = re.sub(r"\s+", " ", savol_matni).strip()
    return s
