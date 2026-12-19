# -*- coding: utf-8 -*-
"""LaTeX yozuvini o'qiladigan Unicode matnga aylantiradi.

Nega alohida modul. Savol, nazariya va yechim matnlari turli manbadan
keladi: kitobdan import qilingani ham, model yozgani ham LaTeX ishlatadi
— lekin har xil ko'rinishda. Eski tozalagich `$...$` ichidagini tushunar,
undan tashqaridagini esa buzardi:

    \\frac{v - v_0}{t}   →   racv - v₀t      (\\f yo'qolib ketgan)
    60^{\\circ}          →   60^(∘)
    \\overline{ab}       →   \\overlineab
    \\[ s = v_0 t \\]     →   \\[ s = v₀ t \\]

O'quvchi buni ekranda ko'rib, formulani xato o'rganib oladi. Shuning
uchun bu modul FORMULANI BIRINCHI BO'LIB tozalaydi — qavslarni
sanaydigan qilib, ichma-ich joylashganini ham.

Chiqish — sof Unicode: kasr `(a)/(b)`, daraja `t²`, indeks `v₀`,
ildiz `√(x)`, gradus `60°`, vektor `v⃗`, tepa chiziq `a̅b̅`.
"""
from __future__ import annotations

import re

# Yunon harflari va belgilar — eng ko'p uchraydiganlari
BELGILAR = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "Delta": "Δ",
    "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ", "eta": "η",
    "theta": "θ", "Theta": "Θ", "vartheta": "ϑ", "iota": "ι",
    "kappa": "κ", "lambda": "λ", "Lambda": "Λ", "mu": "μ", "nu": "ν",
    "xi": "ξ", "pi": "π", "Pi": "Π", "rho": "ρ", "sigma": "σ",
    "Sigma": "Σ", "tau": "τ", "upsilon": "υ", "phi": "φ", "Phi": "Φ",
    "varphi": "φ", "chi": "χ", "psi": "ψ", "Psi": "Ψ", "omega": "ω",
    "Omega": "Ω",
    "times": "×", "cdot": "·", "div": "÷", "pm": "±", "mp": "∓",
    "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥", "neq": "≠", "ne": "≠",
    "approx": "≈", "equiv": "≡", "sim": "∼", "propto": "∝",
    "infty": "∞", "partial": "∂", "nabla": "∇", "int": "∫", "sum": "∑",
    "prod": "∏", "in": "∈", "notin": "∉", "subset": "⊂", "cup": "∪",
    "cap": "∩", "forall": "∀", "exists": "∃", "angle": "∠",
    "perp": "⊥", "parallel": "∥", "degree": "°", "circ": "°",
    "rightarrow": "→", "to": "→", "leftarrow": "←", "Rightarrow": "⇒",
    "leftrightarrow": "↔", "ldots": "…", "cdots": "⋯", "dots": "…",
    "prime": "′", "ell": "ℓ", "hbar": "ℏ", "percent": "%",
}

# Ustki va ostki indeks belgilari
USTKI = {"0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴", "5": "⁵",
         "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹", "+": "⁺", "-": "⁻",
         "−": "⁻", "n": "ⁿ", "i": "ⁱ", "(": "⁽", ")": "⁾"}
OSTKI = {"0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄", "5": "₅",
         "6": "₆", "7": "₇", "8": "₈", "9": "₉", "+": "₊", "-": "₋",
         "−": "₋", "(": "₍", ")": "₎", "a": "ₐ", "e": "ₑ", "o": "ₒ",
         "x": "ₓ", "n": "ₙ", "k": "ₖ", "m": "ₘ", "t": "ₜ", "i": "ᵢ",
         "j": "ⱼ", "p": "ₚ", "s": "ₛ", "r": "ᵣ", "u": "ᵤ", "v": "ᵥ"}

TEPA_CHIZIQ = "\u0305"   # birlashuvchi ustki chiziq
VEKTOR = "\u20d7"        # birlashuvchi strelka


def _qavs_ichi(matn: str, boshi: int) -> tuple[str, int]:
    """`{` dan boshlab mos `}` gacha bo'lgan qismni qaytaradi.

    Ichma-ich qavslar sanaladi: `\\frac{\\frac{a}{b}}{c}` ham to'g'ri
    bo'linadi. Qaytaradi: (ichki matn, yopuvchi qavsdan keyingi o'rin).
    """
    if boshi >= len(matn) or matn[boshi] != "{":
        # Qavssiz shakl: `\frac ab` — bitta belgi olinadi
        if boshi < len(matn):
            return matn[boshi], boshi + 1
        return "", boshi
    daraja = 0
    for i in range(boshi, len(matn)):
        if matn[i] == "{":
            daraja += 1
        elif matn[i] == "}":
            daraja -= 1
            if daraja == 0:
                return matn[boshi + 1:i], i + 1
    return matn[boshi + 1:], len(matn)


def _sodda(qism: str) -> bool:
    """Qavssiz yozsa ham tushunarlimi (bitta son yoki harf)."""
    return bool(re.fullmatch(r"[A-Za-z0-9₀-₉]{1,2}", qism.strip()))


def _kasr(matn: str) -> str:
    """`\\frac{a}{b}` → `(a)/(b)`; sodda bo'lsa `a/b`."""
    natija = []
    i = 0
    while i < len(matn):
        moslik = re.match(r"\\[dt]?frac\s*", matn[i:])
        if not moslik:
            natija.append(matn[i])
            i += 1
            continue
        i += moslik.end()
        yuqori, i = _qavs_ichi(matn, i)
        while i < len(matn) and matn[i] == " ":
            i += 1
        pastki, i = _qavs_ichi(matn, i)
        yuqori, pastki = _kasr(yuqori), _kasr(pastki)
        # Har tomon alohida qavslanadi: `(v - v₀)/t` — bir belgilik
        # maxrajni qavsga olish matnni bekorga og'irlashtiradi.
        y = yuqori if _sodda(yuqori) else f"({yuqori})"
        m = pastki if _sodda(pastki) else f"({pastki})"
        natija.append(f"{y}/{m}")
    return "".join(natija)


def _buyruq_qavs(matn: str, buyruq: str, yasa) -> str:
    """`\\buyruq{...}` ni `yasa(ichi)` natijasiga almashtiradi."""
    natija = []
    i = 0
    naqsh = re.compile(r"\\" + buyruq + r"\s*")
    while i < len(matn):
        moslik = naqsh.match(matn, i)
        if not moslik:
            natija.append(matn[i])
            i += 1
            continue
        i = moslik.end()
        ichi, i = _qavs_ichi(matn, i)
        natija.append(yasa(ichi))
    return "".join(natija)


def _ildiz(matn: str) -> str:
    matn = re.sub(r"\\sqrt\s*\[\s*3\s*\]\s*", r"\\CUBE", matn)
    matn = _buyruq_qavs(matn, "CUBE", lambda x: f"∛({x})" if not _sodda(x) else f"∛{x}")
    return _buyruq_qavs(matn, "sqrt",
                        lambda x: f"√({x})" if not _sodda(x) else f"√{x}")


def _indeks(matn: str) -> str:
    """`x^{2}` → `x²`, `v_0` → `v₀`, `60^\\circ` → `60°`."""
    matn = re.sub(r"\^\s*\{?\s*(?:\\circ|°|o)\s*\}?", "°", matn)

    def ustki(m):
        ichi = m.group(1) or m.group(2) or ""
        if ichi and all(ch in USTKI for ch in ichi):
            return "".join(USTKI[ch] for ch in ichi)
        return f"^({ichi})" if ichi else ""

    def ostki(m):
        ichi = m.group(1) or m.group(2) or ""
        if ichi and all(ch in OSTKI for ch in ichi):
            return "".join(OSTKI[ch] for ch in ichi)
        return f"_({ichi})" if ichi else ""

    matn = re.sub(r"\^\{([^{}]*)\}|\^([A-Za-z0-9+\-−])", ustki, matn)
    matn = re.sub(r"_\{([^{}]*)\}|_([A-Za-z0-9+\-−])", ostki, matn)
    return matn


def _belgilar(matn: str) -> str:
    def almash(m):
        nom = m.group(1)
        if nom in BELGILAR:
            return BELGILAR[nom]
        # Funksiya nomlari: \sin, \cos, \log, \lim…
        if nom in {"sin", "cos", "tan", "tg", "ctg", "cot", "log", "ln",
                   "lg", "lim", "max", "min", "exp", "arcsin", "arccos",
                   "arctan"}:
            return nom
        return nom  # noma'lum buyruq — teskari chiziqsiz, o'qilsin

    return re.sub(r"\\([A-Za-z]+)", almash, matn)


def tozala(matn: str, *, kes: bool = True) -> str:
    """LaTeX yozuvini Unicode matnga aylantiradi.

    Bu funksiya matnni RASMGA yoki oddiy xabarga chizishdan oldin
    chaqiriladi. HTML belgilari qo'shmaydi — faqat matn.
    """
    if not matn:
        return matn or ""

    t = matn

    # 1. Matematika chegaralari olib tashlanadi, ichi qoladi
    t = t.replace("\\[", " ").replace("\\]", " ")
    t = t.replace("\\(", " ").replace("\\)", " ")
    t = re.sub(r"\$\$(.+?)\$\$", r"\1", t, flags=re.S)
    t = re.sub(r"\$(.+?)\$", r"\1", t, flags=re.S)

    # 2. Bezak buyruqlari — ichidagi matn qoladi
    for buyruq in ("text", "mathrm", "mathbf", "mathit", "textbf",
                   "textit", "operatorname", "mbox"):
        t = _buyruq_qavs(t, buyruq, lambda x: x)

    # 3. Tepa chiziq va vektor — har harfga birlashuvchi belgi
    t = _buyruq_qavs(t, "overline",
                     lambda x: "".join(ch + TEPA_CHIZIQ for ch in x))
    t = _buyruq_qavs(t, "bar",
                     lambda x: "".join(ch + TEPA_CHIZIQ for ch in x))
    t = _buyruq_qavs(t, "vec",
                     lambda x: "".join(ch + VEKTOR for ch in x))
    t = _buyruq_qavs(t, "hat", lambda x: x + "\u0302")

    # 4. Kasr va ildiz (ichma-ich bo'lishi mumkin)
    t = _kasr(t)
    t = _ildiz(t)

    # 5. Bo'sh joy buyruqlari va qavs o'lchagichlari
    t = re.sub(r"\\(?:left|right|big|Big|bigg|Bigg)\b", "", t)
    t = re.sub(r"\\(?:quad|qquad)", "  ", t)
    t = re.sub(r"\\[,;:!]", " ", t)
    t = t.replace("\\\\", "\n")

    # 6. Daraja/indeks, so'ng belgilar
    t = _indeks(t)
    t = _belgilar(t)

    # 7. Markdown qalinligi — rasmda yulduzcha bo'lib qolmasin
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t, flags=re.S)
    t = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"\1", t, flags=re.S)

    # 8. Taqqoslash belgilari atrofida bo'shliq: `60°≈8` emas, `60° ≈ 8`
    t = re.sub(r"(?<=[^\s])([≈≤≥≠±∓])", r" \1", t)
    t = re.sub(r"([≈≤≥≠±∓])(?=[^\s])", r"\1 ", t)

    # Qolgan bo'sh qavslar va ortiqcha bo'shliq
    t = t.replace("{", "").replace("}", "")
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r" +([,.;:!?])", r"\1", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip() if kes else t


def html_tayyorla(matn: str) -> str:
    """Telegram xabari uchun: formula tozalanadi, `**qalin**` → `<b>`.

    Matn HTML uchun ekranlanadi — o'quvchi yozgan `<` yoki `&` xabarni
    buzmasin.
    """
    from html import escape

    t = tozala(matn or "")
    t = escape(t)
    # tozala() yulduzchalarni olib tashlaydi, shuning uchun qalinlikni
    # undan OLDIN belgilab olamiz
    return t


def qalin_bilan(matn: str) -> str:
    """`**qalin**` saqlanadi (HTML `<b>`), qolgan formula tozalanadi."""
    from html import escape

    if not matn:
        return ""
    bolaklar = re.split(r"\*\*(.+?)\*\*", matn, flags=re.S)
    natija = []
    for i, bolak in enumerate(bolaklar):
        toza = escape(tozala(bolak, kes=False))
        natija.append(f"<b>{toza}</b>" if i % 2 else toza)
    return "".join(natija)
