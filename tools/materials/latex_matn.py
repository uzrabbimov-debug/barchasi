# -*- coding: utf-8 -*-
"""Xom matnni (Excel, OCR) LaTeX uchun xavfsiz holga keltiradi.

Nega kerak. Misol turlari nomlari Excel dan xom holda keladi va
ularda LaTeX buziladigan belgilar bor: `_`, `^`, `%`, `&`, `{`, `}`,
`~`, hamda Unicode indeks/daraja (`₀`, `ᵥ`, `⁻`) va matematik
belgilar (`√`, `⇒`, `≥`, `−`, `→`). Ularni to'g'ridan-to'g'ri
hujjatga qo'ysa xelatex «Missing $ inserted» beradi -- 52 xato
bilan butun mavzu hujjati yiqilgan edi.

TARTIB MUHIM. Avval LaTeX xizmatchi belgilari ekranlanadi, KEYIN
Unicode belgilar LaTeX buyruqlariga o'giriladi. Teskarisi bo'lsa
yangi kiritilgan `\` va `$` lar ham ekranlanib, buyruq buziladi.
Bu loyihada bir necha marta takrorlangan xato: matematika yasab
bo'lingandan keyin unga tegish -- har safar buzadi.

    from latex_matn import xavfsiz
    xavfsiz("Cᵥ = (5/2)R, 50 % FIK")
    -> "C$_{V}$ = (5/2)R, 50 \\% FIK"
"""
from __future__ import annotations

import re

# 1-bosqich: LaTeX xizmatchi belgilari
XIZMATCHI = {
    "\\": r"\textbackslash{}",
    "{": r"\{", "}": r"\}", "$": r"\$", "&": r"\&",
    "#": r"\#", "%": r"\%", "_": r"\_", "^": r"\^{}",
    "~": r"\textasciitilde{}",
}

# 2-bosqich: Unicode indeks va daraja
PAST = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
        "₆": "6", "₇": "7", "₈": "8", "₉": "9", "₊": "+", "₋": "-",
        "ₐ": "a", "ₑ": "e", "ₖ": "k", "ₙ": "n", "ₚ": "p", "ᵥ": "V",
        "ₓ": "x", "ₒ": "o", "ᵣ": "r", "ₛ": "s", "ₜ": "t"}
YUQORI = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
          "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁺": "+", "⁻": "-",
          "ⁿ": "n", "ⁱ": "i"}

# 2-bosqich: matematik va yunon belgilari
BELGILAR = {
    "−": "$-$", "–": "--", "—": "---", "·": r"$\cdot$", "×": r"$\times$",
    "√": r"$\surd$", "∫": r"$\int$", "∓": r"$\mp$", "±": r"$\pm$",
    "→": r"$\to$", "⇒": r"$\Rightarrow$", "↔": r"$\leftrightarrow$",
    "≥": r"$\ge$", "≤": r"$\le$", "≈": r"$\approx$", "≠": r"$\ne$",
    "∞": r"$\infty$", "°": r"$^{\circ}$", "ℰ": r"$\mathcal{E}$",
    "α": r"$\alpha$", "β": r"$\beta$", "γ": r"$\gamma$",
    "Δ": r"$\Delta$", "δ": r"$\delta$", "ε": r"$\varepsilon$",
    "η": r"$\eta$", "θ": r"$\theta$", "λ": r"$\lambda$", "μ": r"$\mu$",
    "ν": r"$\nu$", "π": r"$\pi$", "ρ": r"$\rho$", "σ": r"$\sigma$",
    "τ": r"$\tau$", "φ": r"$\varphi$", "χ": r"$\chi$", "ω": r"$\omega$",
    "Ω": r"$\Omega$", "Φ": r"$\Phi$", "Σ": r"$\Sigma$",
    "‘": "'", "’": "'", "ʻ": "'", "ʼ": "'", "“": "``", "”": "''",
    " ": " ",
}


def _guruh(matn: str, jadval: dict, qolip: str) -> str:
    """Ketma-ket kelgan indekslarni BITTA guruhga yig'adi: `x₁₂` -> `x_{12}`."""
    belgi = "".join(re.escape(c) for c in jadval)
    return re.sub(
        f"[{belgi}]+",
        lambda m: qolip % "".join(jadval[c] for c in m.group(0)),
        matn)


# `F_n`, `v_0`, `10^3` -- fizika yozuvida bu indeks va daraja, oddiy
# tagchiziq emas. Ular ekranlanmasdan MATEMATIKAGA aylanishi kerak.
INDEKS = re.compile(r"\b([A-Za-z])_(\{?)([A-Za-z0-9]{1,4})(\}?)")
DARAJA = re.compile(r"([A-Za-z0-9\)])\^(\{?)(-?[A-Za-z0-9]{1,4})(\}?)")


def xavfsiz(matn: str) -> str:
    """Xom matnni LaTeX ga xavfsiz o'giradi."""
    if not matn:
        return ""
    # 0) indeks va darajani matematikaga o'girib, SAQLAB qo'yamiz --
    #    aks holda keyingi bosqich `_` ni ekranlab qo'yadi
    saqlangan: list[str] = []

    def yashir(m: re.Match, qolip: str) -> str:
        saqlangan.append(qolip % (m.group(1), m.group(3)))
        return f"\x00{len(saqlangan) - 1}\x00"

    natija = INDEKS.sub(lambda m: yashir(m, "$%s_{%s}$"), matn)
    natija = DARAJA.sub(lambda m: yashir(m, "$%s^{%s}$"), natija)
    # 1) xizmatchi belgilar -- ENG AVVAL, aks holda keyingi bosqich
    #    kiritgan `\` va `$` lar ham ekranlanib buziladi
    natija = "".join(XIZMATCHI.get(c, c) for c in natija)
    # 2) Unicode indeks/daraja
    natija = _guruh(natija, PAST, "$_{%s}$")
    natija = _guruh(natija, YUQORI, "$^{%s}$")
    # 3) matematik va yunon belgilari
    for c, b in BELGILAR.items():
        natija = natija.replace(c, b)
    # 4) saqlangan matematikani qaytaramiz
    for i, m in enumerate(saqlangan):
        natija = natija.replace(f"\x00{i}\x00", m)
    # DIQQAT: yonma-yon `$...$$...$` ni birlashtirmang. `$\cdot$$N$`
    # dan `$$` olib tashlansa `$\cdotN$` chiqadi -- buyruq keyingi
    # harfga yopishib, «Undefined control sequence» beradi. Ikki
    # alohida matematika bo'lagi to'g'ri va xavfsiz teriladi.
    return natija


if __name__ == "__main__":
    for sinov in ("Cᵥ = (5/2)R", "FIKni harorat farqidan (%)",
                  "v-t grafikdan v₀ va tezlanishni o'qish",
                  "β⁺-yemirilish (pozitron)", "S ~ t² bog'liqlik",
                  "Kontur burilganda (0°→90°)", "1 m.a.b. = M/(12·N_A)",
                  "F_n = mg − N", "EYuK ℰ va r"):
        print(f"{sinov!r}\n  -> {xavfsiz(sinov)!r}")
