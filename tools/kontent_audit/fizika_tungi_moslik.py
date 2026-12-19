# -*- coding: utf-8 -*-
"""FIZIKA — tungi tiklash uchun DETERMINISTIK matn mosligi.

Bitta qoida: manba «topildi» deyish uchun savol matni manba hujjatida
NORMALLASHTIRILGAN holda TO'LIQ uchrashi shart. O'xshashlik foizi
(fuzzy) hech qachon «exact» bo'lmaydi — u faqat ekspert uchun nomzod.

Normallashtirish ikki tomonga BIR XIL qo'llanadi:
  * NFKC (Unicode matematik kursiv 𝑎 -> a, ² -> 2);
  * LaTeX buyruqlari: yunoncha harfga aylanadi (\\alpha -> α),
    qolganlari tashlanadi (\\frac, \\cdot, \\text ...);
  * kirill-lotin bir xil ko'rinadigan harflar lotinga (manba PDF larida
    «а» kirillcha, «a» lotincha aralash keladi);
  * faqat harf va raqam qoladi — tutuq belgisi, bo'sh joy, tinish,
    `$ { } ^ _` hammasi tashlanadi.

Natija: `norm_xarita(matn)` normallashgan satr VA har belgining xom
matndagi o'rnini qaytaradi — shunda topilgan joydan keyingi XOM
variantlarni («A) ... B) ...») o'zgartirmasdan kesib olish mumkin.
"""
from __future__ import annotations

import re
import unicodedata

YUNON = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε",
    "varepsilon": "ε", "zeta": "ζ", "eta": "η", "theta": "θ",
    "vartheta": "θ", "iota": "ι", "kappa": "κ", "lambda": "λ", "mu": "μ",
    "nu": "ν", "xi": "ξ", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ",
    "upsilon": "v", "phi": "φ", "varphi": "φ", "chi": "χ", "psi": "ψ",
    "omega": "ω",
}
# Kirillcha harf lotinchaga o'xshasa — lotinga. (Ikki tomonga bir xil.)
GOMOGLIF = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x",
    "к": "k", "м": "m", "т": "t", "в": "b", "н": "h", "і": "i", "ј": "j",
    "υ": "v",   # manbada tezlik «υ» (upsilon) bilan yoziladi
    "ς": "σ",
})
LATEX_BUYRUQ = re.compile(r"\\([A-Za-z]+)")
RUXSAT = re.compile(r"[0-9a-zа-яёўқғҳα-ω]")
# Birlik va yunon harfining ikki yozuvi bitta shaklga (ikki tomonga bir
# xil): «Ω»/«Om», «μF»/«mkF», «γ-kvant»/«gamma-kvant», «cm»/«sm».
YOZUV = [("ω", "om"), ("μ", "mk"), ("α", "alfa"), ("β", "beta"),
         ("γ", "gamma"), ("c", "s")]


def _yozuv(s: str) -> str:
    for a, b in YOZUV:
        s = s.replace(a, b)
    return s


def _latex(m: re.Match) -> str:
    nom = m.group(1)
    y = YUNON.get(nom.lower())
    return f" {y} " if y else " "


def oldin(matn: str) -> str:
    matn = unicodedata.normalize("NFKC", matn or "")
    matn = LATEX_BUYRUQ.sub(_latex, matn)
    return matn


def norm(matn: str) -> str:
    s = oldin(matn).lower().translate(GOMOGLIF)
    return _yozuv("".join(ch for ch in s if RUXSAT.match(ch)))


def norm_xarita(matn: str) -> tuple[str, list[int]]:
    """Normallashgan satr va har belgining XOM matndagi indeksi.

    LaTeX yo'q xom matnda (PDF/DOCX) ishlatiladi: NFKC belgi sonini
    o'zgartirishi mumkin, shuning uchun har xom belgi alohida
    normallashtiriladi va o'rni saqlanadi.
    """
    chiq, xarita = [], []
    for i, ch in enumerate(matn or ""):
        for c in unicodedata.normalize("NFKC", ch).lower().translate(GOMOGLIF):
            if RUXSAT.match(c):
                for c2 in _yozuv(c):
                    chiq.append(c2)
                    xarita.append(i)
    return "".join(chiq), xarita


VARIANT_BOSHI = re.compile(r"(?<![A-Za-z0-9])([A-E])\s*[)\.]\s*")


def xom_variantlar(xom: str) -> list[tuple[str, str]]:
    """Xom oyna matnidan «A) .. B) .. C) ..» variantlarini ketma-ket
    oladi. A dan boshlanib harflar KETMA-KET bo'lishi shart; aks holda
    bo'sh ro'yxat (taxmin yo'q)."""
    topildi = []
    kutilgan = "A"
    for m in VARIANT_BOSHI.finditer(xom):
        if m.group(1) == kutilgan:
            topildi.append((m.group(1), m.start(), m.end()))
            kutilgan = chr(ord(kutilgan) + 1)
            if kutilgan > "E":
                break
    if len(topildi) < 2:
        return []
    natija = []
    for i, (h, bosh, oxir) in enumerate(topildi):
        tugash = topildi[i + 1][1] if i + 1 < len(topildi) else None
        if tugash is None:
            # Oxirgi variant: birinchi qator oxirigacha yoki keyingi savol
            # raqamigacha.
            qolgan = xom[oxir:]
            m2 = re.search(r"\n\s*\d{1,3}\s*[.)]|\n\s*\n", qolgan)
            tugash = oxir + (m2.start() if m2 else min(len(qolgan), 120))
        bolak = xom[oxir:tugash].strip()
        toza = re.sub(r"\s+", " ", bolak)
        if "\n" in bolak:
            # Variant ICHIDA qator uzilishi: PDF da kasr/daraja alohida
            # qatorga tushgan — matn qatlami formulani yo'qotgan.
            toza += " ⟦⟧"
        natija.append((h, toza))
    return natija


YASSI_DARAJA = re.compile(r"10\s?[−\-–]\s?\d")


def variant_toza(matn: str) -> bool:
    """Manbadan olingan variant matni formulasiz-yo'qotishsizmi.

    ⟦ — DOCX formula/rasm obyekti yoki PDF da variant ichida qator
    uzilishi; «10−19» — daraja ko'rsatkichi matn qatlamida yassilangan.
    Bunday variant manbada BOR, lekin so'zma-so'z tiklab bo'lmaydi.
    """
    return bool(matn.strip()) and "⟦" not in matn and not YASSI_DARAJA.search(matn)
