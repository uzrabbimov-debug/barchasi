"""LaTeX rendering for Telegram messages.

Telegram chat does not render LaTeX natively, so AI-generated content with
$...$ blocks must be transformed before sending. This module:

  1. Splits text into prose and $...$ formula blocks.
  2. Tries to convert each formula to plain Unicode (handles ~80% of school
     math: x², √a, π, ≤, ∫, etc.).
  3. Falls back to a PNG rendered by latex.codecogs.com for the remainder.
  4. HTML-escapes the prose so aiogram's HTML parse_mode never crashes on
     <, >, & characters present in the raw LaTeX or AI text.
"""
import asyncio
import html as _html
import logging
import re
from typing import Optional
from urllib.parse import quote

import httpx

log = logging.getLogger(__name__)


GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ",
    "epsilon": "ε", "varepsilon": "ε", "zeta": "ζ", "eta": "η",
    "theta": "θ", "vartheta": "ϑ", "iota": "ι", "kappa": "κ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ",
    "pi": "π", "varpi": "ϖ", "rho": "ρ", "varrho": "ϱ",
    "sigma": "σ", "varsigma": "ς", "tau": "τ", "upsilon": "υ",
    "phi": "φ", "varphi": "ϕ", "chi": "χ", "psi": "ψ", "omega": "ω",
    "Alpha": "Α", "Beta": "Β", "Gamma": "Γ", "Delta": "Δ",
    "Epsilon": "Ε", "Zeta": "Ζ", "Eta": "Η", "Theta": "Θ",
    "Iota": "Ι", "Kappa": "Κ", "Lambda": "Λ", "Mu": "Μ",
    "Nu": "Ν", "Xi": "Ξ", "Pi": "Π", "Rho": "Ρ",
    "Sigma": "Σ", "Tau": "Τ", "Upsilon": "Υ", "Phi": "Φ",
    "Chi": "Χ", "Psi": "Ψ", "Omega": "Ω",
}

SYMBOLS = {
    "cdot": "·", "times": "×", "div": "÷", "pm": "±", "mp": "∓",
    "ast": "∗", "star": "⋆", "circ": "∘", "bullet": "•",
    "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥",
    "neq": "≠", "ne": "≠", "approx": "≈", "equiv": "≡",
    "sim": "∼", "cong": "≅", "propto": "∝",
    "in": "∈", "notin": "∉", "ni": "∋",
    "subset": "⊂", "subseteq": "⊆", "supset": "⊃", "supseteq": "⊇",
    "cup": "∪", "cap": "∩", "emptyset": "∅", "varnothing": "∅",
    "forall": "∀", "exists": "∃", "nexists": "∄",
    "neg": "¬", "land": "∧", "lor": "∨", "wedge": "∧", "vee": "∨",
    "to": "→", "rightarrow": "→", "leftarrow": "←",
    "Rightarrow": "⇒", "Leftarrow": "⇐", "Leftrightarrow": "⇔",
    "leftrightarrow": "↔", "mapsto": "↦", "longrightarrow": "⟶",
    "infty": "∞", "partial": "∂", "nabla": "∇",
    "int": "∫", "oint": "∮", "iint": "∬", "iiint": "∭",
    "sum": "∑", "prod": "∏", "coprod": "∐",
    "angle": "∠", "triangle": "△",
    "parallel": "∥", "perp": "⊥",
    "prime": "′",
    "degree": "°",
    "dots": "…", "ldots": "…", "cdots": "⋯", "vdots": "⋮", "ddots": "⋱",
    "lfloor": "⌊", "rfloor": "⌋", "lceil": "⌈", "rceil": "⌉",
    "langle": "⟨", "rangle": "⟩",
    "Re": "ℜ", "Im": "ℑ", "aleph": "ℵ", "hbar": "ℏ", "ell": "ℓ",
}

# Multi-token shortcuts that include braces in the source LaTeX.
BRACE_LITERALS = {
    r"\mathbb{R}": "ℝ", r"\mathbb{N}": "ℕ", r"\mathbb{Z}": "ℤ",
    r"\mathbb{Q}": "ℚ", r"\mathbb{C}": "ℂ", r"\mathbb{P}": "ℙ",
    r"\mathbb{H}": "ℍ",
}

# These get the backslash stripped: \sin → sin.
FUNCTIONS = {
    "sin", "cos", "tan", "cot", "sec", "csc",
    "arcsin", "arccos", "arctan",
    "sinh", "cosh", "tanh",
    "log", "ln", "lg", "exp",
    "min", "max", "sup", "inf", "lim", "limsup", "liminf",
    "det", "dim", "ker", "gcd", "lcm",
    "mod", "arg",
}

# Spacing / styling commands that produce no visible output.
NOOP = {
    "left", "right", "displaystyle", "textstyle", "scriptstyle",
    "limits", "nolimits", "big", "Big", "bigg", "Bigg",
    "mathrm", "mathit", "mathbf", "mathsf", "mathtt", "boldsymbol",
}

SUP_MAP = {
    "0": "⁰", "1": "¹", "2": "²", "3": "³", "4": "⁴",
    "5": "⁵", "6": "⁶", "7": "⁷", "8": "⁸", "9": "⁹",
    "+": "⁺", "-": "⁻", "=": "⁼", "(": "⁽", ")": "⁾",
    "a": "ᵃ", "b": "ᵇ", "c": "ᶜ", "d": "ᵈ", "e": "ᵉ", "f": "ᶠ",
    "g": "ᵍ", "h": "ʰ", "i": "ⁱ", "j": "ʲ", "k": "ᵏ", "l": "ˡ",
    "m": "ᵐ", "n": "ⁿ", "o": "ᵒ", "p": "ᵖ", "r": "ʳ", "s": "ˢ",
    "t": "ᵗ", "u": "ᵘ", "v": "ᵛ", "w": "ʷ", "x": "ˣ", "y": "ʸ", "z": "ᶻ",
    "A": "ᴬ", "B": "ᴮ", "D": "ᴰ", "E": "ᴱ", "G": "ᴳ", "H": "ᴴ",
    "I": "ᴵ", "J": "ᴶ", "K": "ᴷ", "L": "ᴸ", "M": "ᴹ", "N": "ᴺ",
    "O": "ᴼ", "P": "ᴾ", "R": "ᴿ", "T": "ᵀ", "U": "ᵁ", "V": "ⱽ", "W": "ᵂ",
}

SUB_MAP = {
    "0": "₀", "1": "₁", "2": "₂", "3": "₃", "4": "₄",
    "5": "₅", "6": "₆", "7": "₇", "8": "₈", "9": "₉",
    "+": "₊", "-": "₋", "=": "₌", "(": "₍", ")": "₎",
    "a": "ₐ", "e": "ₑ", "h": "ₕ", "i": "ᵢ", "j": "ⱼ", "k": "ₖ",
    "l": "ₗ", "m": "ₘ", "n": "ₙ", "o": "ₒ", "p": "ₚ", "r": "ᵣ",
    "s": "ₛ", "t": "ₜ", "u": "ᵤ", "v": "ᵥ", "x": "ₓ",
}


def _to_super(content: str) -> Optional[str]:
    if not content:
        return None
    return "".join(SUP_MAP[c] for c in content) if all(c in SUP_MAP for c in content) else None


def _to_sub(content: str) -> Optional[str]:
    if not content:
        return None
    return "".join(SUB_MAP[c] for c in content) if all(c in SUB_MAP for c in content) else None


def _replace_brace_literals(s: str) -> str:
    for src, dst in BRACE_LITERALS.items():
        s = s.replace(src, dst)
    return s


def _replace_macros(s: str) -> str:
    for name, char in GREEK.items():
        s = re.sub(r"\\" + name + r"(?![a-zA-Z])", char, s)
    for name, char in SYMBOLS.items():
        s = re.sub(r"\\" + re.escape(name) + r"(?![a-zA-Z])", char, s)
    for fn in FUNCTIONS:
        s = re.sub(r"\\" + fn + r"(?![a-zA-Z])", fn, s)
    for name in NOOP:
        s = re.sub(r"\\" + name + r"(?![a-zA-Z])", "", s)
    # \text{...}, \mathrm{...}, etc. — unwrap content.
    s = re.sub(r"\\(?:text|mathrm|mathit|mathbf|mathsf|operatorname)\{([^{}]*)\}", r"\1", s)
    # Whitespace macros.
    s = re.sub(r"\\[,;:!]", " ", s)
    s = re.sub(r"\\quad", "  ", s)
    s = re.sub(r"\\qquad", "    ", s)
    return s


def _process_frac_sqrt(s: str) -> str:
    prev = None
    while prev != s:
        prev = s
        s = re.sub(
            r"\\(?:d|t)?frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}",
            lambda m: f"({m.group(1)})/({m.group(2)})",
            s,
        )
        s = re.sub(
            r"\\sqrt\s*\[([^\]]+)\]\s*\{([^{}]+)\}",
            lambda m: f"({m.group(1)})√({m.group(2)})",
            s,
        )
        s = re.sub(
            r"\\sqrt\s*\{([^{}]+)\}",
            lambda m: f"√({m.group(1)})",
            s,
        )
    return s


def _process_sup_sub(s: str) -> str:
    def sup_brace(m):
        content = m.group(1)
        result = _to_super(content)
        return result if result is not None else f"^({content})"

    def sub_brace(m):
        content = m.group(1)
        result = _to_sub(content)
        return result if result is not None else f"_({content})"

    s = re.sub(r"\^\{([^{}]+)\}", sup_brace, s)
    s = re.sub(r"_\{([^{}]+)\}", sub_brace, s)

    def sup_single(m):
        c = m.group(1)
        return SUP_MAP.get(c, "^" + c)

    def sub_single(m):
        c = m.group(1)
        return SUB_MAP.get(c, "_" + c)

    s = re.sub(r"\^([0-9a-zA-Z])", sup_single, s)
    s = re.sub(r"_([0-9a-zA-Z])", sub_single, s)
    return s


def simple_to_unicode(latex: str) -> str:
    """Best-effort: convert a LaTeX fragment to Unicode-only plain text.

    May leave residue (\command, \begin{...}) — caller checks with
    `has_residual_latex` to decide whether to fall back to PNG render.
    """
    s = latex.strip()
    s = _replace_brace_literals(s)
    s = _process_frac_sqrt(s)
    s = _replace_macros(s)
    s = _process_sup_sub(s)
    # Strip leftover LaTeX grouping braces (only ones not escaped).
    s = re.sub(r"(?<!\\)[{}]", "", s)
    s = re.sub(r"[ \t]+", " ", s).strip()
    return s


def has_residual_latex(s: str) -> bool:
    """True if the string still contains unconverted LaTeX commands."""
    if "\\begin" in s or "\\end" in s:
        return True
    return bool(re.search(r"\\[a-zA-Z]+", s))


LATEX_BLOCK_RE = re.compile(
    r"\$\$(?P<dd>[^$]+?)\$\$"
    r"|\$(?P<d>[^$\n]+?)\$"
    r"|\\\((?P<paren>.+?)\\\)"
    r"|\\\[(?P<brack>.+?)\\\]",
    re.DOTALL,
)


# Render qilingan PNG'lar keshи — bir xil formula qayta render qilinmaydi
# (codecogs sekin/tashqi; kesh tez va xizmat tushса ham eski rasm ishlaydi).
_PNG_CACHE: dict[str, bytes] = {}
_PNG_CACHE_MAX = 500


def normalize_png_for_telegram(data: bytes) -> bytes:
    """Formula PNG'ни Telegram qabul qiladigan o'lchamга keltirish.

    Telegram PHOTO_INVALID_DIMENSIONS beradi, agar rasm:
      - juda keng-yassi yoki tor-baland bo'lsa (tomonlar nisbati > 20),
      - yoki juda kichik bo'lsa.
    Bir qatorli formula odatда keng-yassi (masalan 900×40) — shuning uchun
    uни oq fonли kanvas markaziga joylaб, nisbatни xavfsiz qilamiz.
    """
    try:
        import io as _io
        from PIL import Image
    except Exception:
        return data
    try:
        im = Image.open(_io.BytesIO(data)).convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im).convert("RGB")
        w, h = im.size
        MAX_RATIO = 8.0   # Telegram limiti 20; biz 8 ni xavfsiz oraliq deb olamiz
        MIN_SIDE = 100    # juda kichik rasmlar ham rad etiladi
        tw, th = w, h
        if w / max(1, h) > MAX_RATIO:
            th = int(round(w / MAX_RATIO))
        if h / max(1, w) > MAX_RATIO:
            tw = int(round(h / MAX_RATIO))
        tw = max(tw, MIN_SIDE)
        th = max(th, MIN_SIDE)
        if (tw, th) != (w, h):
            canvas = Image.new("RGB", (tw, th), (255, 255, 255))
            canvas.paste(im, ((tw - w) // 2, (th - h) // 2))
            im = canvas
        out = _io.BytesIO()
        im.save(out, format="PNG")
        return out.getvalue()
    except Exception as e:
        log.warning("PNG normalize failed: %s", e)
        return data


async def render_codecogs(latex: str, timeout: float = 8.0) -> Optional[bytes]:
    """Render a LaTeX fragment to a PNG via latex.codecogs.com.

    Returns PNG bytes on success, None on failure. The service is free and
    requires no API key; in practice it answers in ~300–800 ms.
    Bir xil formula ikkinchi marta — keshдан darhol.
    """
    formula = latex.strip().strip("$").strip()
    if not formula:
        return None

    cached = _PNG_CACHE.get(formula)
    if cached is not None:
        return cached
    # \dpi controls resolution; \bg_white avoids a transparent background that
    # would render dark formulas invisible on Telegram's dark theme.
    prefix = r"\dpi{220}\bg_white\large "
    url = "https://latex.codecogs.com/png.image?" + quote(prefix + formula, safe="")
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            r = await client.get(url)
        if r.status_code == 200 and r.content and len(r.content) > 200:
            png = normalize_png_for_telegram(r.content)
            if len(_PNG_CACHE) < _PNG_CACHE_MAX:
                _PNG_CACHE[formula] = png
            return png
        log.warning("codecogs render failed: status=%s len=%d", r.status_code, len(r.content or b""))
    except Exception as e:
        log.warning("codecogs render exception: %s", e)
    return None


def normalize_math_unicode(text: str, convert_italic: bool = False) -> str:
    """Math Unicode tozalash — DEFAULT: faqat strelka takrorlanishini tozalaydi.

    Args:
        text: matn
        convert_italic: True bo'lsa, math italic/bold harflarni ASCII'ga
            aylantiradi. Default False — original ko'rinish saqlanadi
            (math italic harflar formulalarda chiroyli ko'rinadi).

    Faqat strelka/overline takroriyish PDF artefakti tuzatiladi — bu xato
    ko'rinishni keltirib chiqaradi.
    """
    if not text:
        return text

    if convert_italic:
        # Aggressive: math italic → ASCII (eski xulq)
        out = []
        for ch in text:
            code = ord(ch)
            if 0x1D434 <= code <= 0x1D44D:
                out.append(chr(ord("A") + (code - 0x1D434)))
            elif code == 0x210E:
                out.append("h")
            elif 0x1D44E <= code <= 0x1D467:
                out.append(chr(ord("a") + (code - 0x1D44E)))
            elif 0x1D400 <= code <= 0x1D419:
                out.append(chr(ord("A") + (code - 0x1D400)))
            elif 0x1D41A <= code <= 0x1D433:
                out.append(chr(ord("a") + (code - 0x1D41A)))
            elif 0x1D468 <= code <= 0x1D481:
                out.append(chr(ord("A") + (code - 0x1D468)))
            elif 0x1D482 <= code <= 0x1D49B:
                out.append(chr(ord("a") + (code - 0x1D482)))
            elif 0x1D49C <= code <= 0x1D4B5:
                out.append(chr(ord("A") + (code - 0x1D49C)))
            elif 0x1D4B6 <= code <= 0x1D4CF:
                out.append(chr(ord("a") + (code - 0x1D4B6)))
            elif 0x1D5A0 <= code <= 0x1D5B9:
                out.append(chr(ord("A") + (code - 0x1D5A0)))
            elif 0x1D5BA <= code <= 0x1D5D3:
                out.append(chr(ord("a") + (code - 0x1D5BA)))
            elif 0x1D538 <= code <= 0x1D551:
                out.append(chr(ord("A") + (code - 0x1D538)))
            elif 0x1D7CE <= code <= 0x1D7D7:
                out.append(chr(ord("0") + (code - 0x1D7CE)))
            elif 0x1D7D8 <= code <= 0x1D7E1:
                out.append(chr(ord("0") + (code - 0x1D7D8)))
            elif 0x1D7E2 <= code <= 0x1D7EB:
                out.append(chr(ord("0") + (code - 0x1D7E2)))
            elif 0x1D7EC <= code <= 0x1D7F5:
                out.append(chr(ord("0") + (code - 0x1D7EC)))
            elif 0x1D7F6 <= code <= 0x1D7FF:
                out.append(chr(ord("0") + (code - 0x1D7F6)))
            else:
                out.append(ch)
        text = "".join(out)

    # Strelka/overline takrori (PDF artefakti) — har doim bajariladi
    text = re.sub("⃗+", "⃗", text)
    text = re.sub("⃖+", "⃖", text)
    text = re.sub("⃡+", "⃡", text)
    text = re.sub("̅+", "̅", text)
    text = re.sub("̄+", "̄", text)

    return text


def clean_math_text(text: str) -> str:
    """Storage-quality cleanup. Import paytida saqlashdan oldin ishlatiladi.

    Bajaradi:
    1. Math italic/bold → ASCII
    2. Combining marks (vektor, overline) takrorlanmalari → bittaga
    3. Soft hyphen, zero-width space va h.k. ko'rinmas belgilarni olib tashlash
    4. Birikkan probellarni bittaga
    5. PDF artefakti: 3 yoki ko'p bo'sh qator → 2 ta
    6. Qatorlar boshidagi ortiqcha bo'shliqlar
    """
    if not text:
        return text

    # 1. Unicode normalize (math italic, vektor strelkalar)
    text = normalize_math_unicode(text)

    # 2. Ko'rinmas belgilarni olib tashlash
    for invisible in (
        "­",  # soft hyphen
        "​",  # zero-width space
        "‌",  # zero-width non-joiner
        "‍",  # zero-width joiner
        "﻿",  # BOM
        "⁠",  # word joiner
    ):
        text = text.replace(invisible, "")

    # 3. Standart whitespace normalize (non-breaking space, em-space)
    for ws in (" ", " ", " ", " "):
        text = text.replace(ws, " ")

    # 4. PDF hyphenation: "matrits-\na" → "matritsa"
    text = re.sub(r"-\n([a-zo'g'O'G'a-zA-Z])", r"\1", text)

    # 5. Bir necha probellar → bitta
    text = re.sub(r"[ \t]+", " ", text)

    # 6. Bir nechta bo'sh qator → 2 ta max
    text = re.sub(r"\n{3,}", "\n\n", text)

    # 7. Qator oxiri bo'shliqlari
    text = re.sub(r"[ \t]+\n", "\n", text)

    # 8. PDF artefakti: "x x x" qatori (faqat bitta harf takrorlangan)
    # Bunga tegmaymiz — false positive bo'lishi mumkin

    # 9. Trim
    return text.strip()


def detect_math_subscripts(text: str) -> str:
    """A1B1C1D1 → A₁B₁C₁D₁ va A_1 → A₁ aqlli aniqlash.

    Heuristic: agar 3+ ketma-ket [harf][raqam] (yoki [harf]_[raqam]) uchrasa,
    bu math subscript deb hisoblanadi va Unicode subscript bilan almashtiriladi.

    Misol:
        ABCDA1B1C1D1 → ABCDA₁B₁C₁D₁ (kub vertikslari)
        sin30  → tegmaymiz (3 ta ketma-ket pattern yo'q)
    """
    if not text:
        return text

    # Birinchi: aniq X_N yoki X_{NN} pattern'lari
    def sub_brace(m):
        base = m.group(1)
        content = m.group(2)
        result = _to_sub(content)
        if result is not None:
            return base + result
        return m.group(0)

    text = re.sub(r"([A-Za-zA-Za-zΑ-Ωα-ω])_\{([0-9]+)\}", sub_brace, text)
    text = re.sub(r"([A-Za-z])_([0-9])", lambda m: m.group(1) + SUB_MAP.get(m.group(2), "_" + m.group(2)), text)

    # Endi: ketma-ket [harf][raqam] pattern'larini topish
    # Patternni topish: kamida 3 ta ketma-ket
    def replace_sequence(m):
        seq = m.group(0)
        # Har [harf][raqam] juftligi → [harf][sub_raqam]
        result = []
        i = 0
        while i < len(seq):
            ch = seq[i]
            if ch.isalpha() and i + 1 < len(seq) and seq[i+1].isdigit():
                # Subscript bilan birlashtirish
                result.append(ch)
                # Bir nechta raqam ham bo'lishi mumkin (A12)
                j = i + 1
                digits = ""
                while j < len(seq) and seq[j].isdigit():
                    digits += seq[j]
                    j += 1
                result.append("".join(SUB_MAP.get(d, d) for d in digits))
                i = j
            else:
                result.append(ch)
                i += 1
        return "".join(result)

    # 2+ ketma-ket [harf][raqam] pattern (A1B1, C1D1, ABCDA1B1C1D1)
    text = re.sub(r"(?:[A-Za-z]\d+){2,}", replace_sequence, text)
    # Math italic uchun ham
    text = re.sub(r"(?:[\U0001D400-\U0001D7FF]\d+){2,}", replace_sequence, text)

    # Vektor kontekstda yagona [harf][raqam] ham subscript (CC1⃗, AB2⃗)
    # Lookahead ⃗ qo'shilmaydi (allaqachon joyida)
    def vec_sub(m):
        letter = m.group(1)
        digit = m.group(2)
        return letter + SUB_MAP.get(digit, digit)
    text = re.sub(r"([A-Za-z])(\d)(?=⃗)", vec_sub, text)

    # CC1, BD2 pattern: kappital harf takrori + raqam = subscript
    # CC1 → CC₁ (CC bilan boshlanadi, keyin raqam)
    def double_letter_sub(m):
        prefix = m.group(1)
        last_letter = m.group(2)
        digit = m.group(3)
        return prefix + last_letter + SUB_MAP.get(digit, digit)
    text = re.sub(r"([A-Z])([A-Z])(\d)(?![A-Za-z])", double_letter_sub, text)

    return text


def transform_log_base(text: str, to_latex: bool = False) -> str:
    """Logarifm asosini (base) o'qiladigan ko'rinishga keltirish.

    Manba matnda asos oddiy yozilgan: `log3x+4(...)`, `log2x+3(...)`, `log2(8)`.
    Bu "log 3x+4 (...)" deb noto'g'ri o'qiladi. Funksiya asosni subscript qiladi:

        log3x+4(4x²+12x+9)  →  log₃ₓ₊₄(4x²+12x+9)
        log2(8)             →  log₂(8)

    to_latex=True bo'lsa PNG render uchun LaTeX qaytaradi: \\log_{3x+4}(...)

    Allaqachon subscriptlangan (log₂) yoki asossiz (log(x)) — tegilmaydi.
    """
    if not text:
        return text

    def repl(m):
        base = m.group(1)
        if to_latex:
            return rf"\log_{{{base}}}("
        sub = _to_sub(base)
        if sub is not None:
            return f"log{sub}("
        # Subscript imkonsiz bo'lsa ham asosni aniq ko'rsatamiz
        return f"log_({base})("

    # log<asos>( — asos harf/raqam/+/- bilan, ( bilan tugaydi.
    # \b — "catalog(", "blog(" ichida noto'g'ri ishlamasligi uchun.
    return re.sub(r"\blog([0-9A-Za-z][0-9A-Za-z+\-]*)\(", repl, text)


def text_to_latex(text: str) -> str:
    """Plain text → LaTeX (PNG render uchun).

    Math italic harflarni ASCII'ga, vektorlarni \\vec'ga, subscript'larni
    _ ga aylantiradi.
    """
    if not text:
        return text

    # $...$ delimiterlarni olib tashlash — ichidagi allaqachon LaTeX, render
    # math-mode'da bo'ladi (aks holda codecogs ichki $ dan buziladi).
    text = text.replace("$", "")

    # Math italic → ASCII
    text = normalize_math_unicode(text, convert_italic=True)

    # Logarifm asosi: log3x+4(...) → \log_{3x+4}(...)  (subscript reversal'dan OLDIN)
    text = transform_log_base(text, to_latex=True)

    # Vektor X⃗ → \vec{X}, AB⃗ → \vec{AB}
    text = re.sub(r"([A-Za-z]+)⃗", lambda m: r"\vec{" + m.group(1) + r"}", text)

    # Subscript Unicode → _N
    sub_reverse = {v: k for k, v in SUB_MAP.items() if k in "0123456789"}
    for sub_char, digit in sub_reverse.items():
        text = text.replace(sub_char, f"_{digit}")

    # Superscript Unicode → ^N
    sup_reverse = {v: k for k, v in SUP_MAP.items() if k in "0123456789"}
    for sup_char, digit in sup_reverse.items():
        text = text.replace(sup_char, f"^{digit}")

    # Multiplication symbols
    text = text.replace("·", r" \cdot ").replace("∙", r" \cdot ").replace("×", r" \times ")
    # Other math
    text = text.replace("∞", r"\infty").replace("≤", r"\leq").replace("≥", r"\geq")
    text = text.replace("≠", r"\neq").replace("≈", r"\approx")
    text = text.replace("π", r"\pi").replace("α", r"\alpha").replace("β", r"\beta")
    text = text.replace("∫", r"\int").replace("∑", r"\sum").replace("∂", r"\partial")
    text = text.replace("√", r"\sqrt")

    return text


def to_unicode_inline(text: str) -> str:
    """Matnni toza Unicode'ga keltirish — tugma/ro'yxat/inline ko'rinish uchun.

    PNG ishlatib bo'lmaydigan joylar (Telegram tugmalari, test ro'yxati, admin
    ko'rinishi) uchun: $...$ LaTeX → Unicode, bare \\alpha/\\cos/\\frac → Unicode.

        $\\frac{a}{b}$  → (a)/(b)
        tg 5\\alpha     → tg 5α
        log3x+4(...)    → log₃ₓ₊₄(...)
    """
    if not text:
        return text
    # Kasr, ildiz, daraja, gradus va tepa chiziq — qavslarni sanaydigan
    # tozalagich orqali. Usiz `\frac{a}{b}` `$...$` dan tashqarida
    # buzilib chiqardi.
    from bot.services.formula import tozala

    s = tozala(text)
    s = normalize_math_unicode(s)
    s = detect_math_subscripts(s)
    s = transform_bare_math(s)
    # $...$ bloklarini Unicode'ga
    s = re.sub(r"\$([^$]+)\$", lambda m: simple_to_unicode(m.group(1)), s)
    # Qolgan bare LaTeX makroslari (\alpha, \cos, \cdot ...)
    if "\\" in s:
        s = simple_to_unicode(s)
    return s


def has_complex_math(text: str) -> bool:
    """Aniqlash: text'da murakkab formula bormi (PNG render uchun mos)."""
    if not text:
        return False
    # Vektor strelka
    if "⃗" in text or "⃖" in text:
        return True
    # Math italic harflar
    if any(0x1D400 <= ord(c) <= 0x1D7FF for c in text):
        return True
    # Aniq LaTeX: \vec, \frac, \sqrt, va h.k.
    if re.search(r"\\[a-zA-Z]+", text):
        return True
    # $...$ block
    if "$" in text:
        return True
    return False


def transform_bare_math(text: str) -> str:
    """Convert bare ^N, _N, x^(...), x_(...) patterns to Unicode.

    This handles AI explanations that don't use $...$ markers, e.g.
    "x^n", "x^(n+1)", "a_1" all become "xⁿ", "xⁿ⁺¹", "a₁".

    Conservative: only transforms when pattern is clearly mathematical
    (word char before ^ or _, single char or parenthesized after).
    """
    if not text:
        return text

    # Logarifm asosini subscript qilish: log3x+4(...) → log₃ₓ₊₄(...)
    text = transform_log_base(text, to_latex=False)

    # x^(content) — parenthesized exponent
    def sup_paren(m):
        base = m.group(1)
        content = m.group(2)
        # Try to convert content to superscript chars
        result = _to_super(content)
        if result is not None:
            return base + result
        # Fallback: keep as "x^(n+1)"
        return base + "^(" + content + ")"

    # \frac-style replacements before processing carets
    # x^N (single alphanumeric char after caret)
    def sup_single(m):
        base = m.group(1)
        c = m.group(2)
        return base + SUP_MAP.get(c, "^" + c)

    # x_(content) — parenthesized subscript
    def sub_paren(m):
        base = m.group(1)
        content = m.group(2)
        result = _to_sub(content)
        if result is not None:
            return base + result
        return base + "_(" + content + ")"

    def sub_single(m):
        base = m.group(1)
        c = m.group(2)
        return base + SUB_MAP.get(c, "_" + c)

    # Apply transformations. Word boundary protects "C++" or "5^a^b" style.
    # Also accept ")" or "]" before ^, so "(a+b)^n" → "(a+b)ⁿ".
    base_re = r"([\w\)\]])"
    # x^(...) — must come before x^N
    text = re.sub(base_re + r"\^\(([^()]+)\)", sup_paren, text)
    # x^N where N is single alphanumeric
    text = re.sub(base_re + r"\^([0-9a-zA-Z])(?![a-zA-Z0-9])", sup_single, text)

    text = re.sub(base_re + r"_\(([^()]+)\)", sub_paren, text)
    text = re.sub(base_re + r"_([0-9a-zA-Z])(?![a-zA-Z0-9])", sub_single, text)

    return text


# Chizma bloki: matn yo'liga tushib qolsa, kod o'rniga belgi qo'yiladi.
# `center` o'ramasi ham qo'shib olinadi — aks holda bo'sh center bloki
# qolib ketadi.
CHIZMA_BLOKI = re.compile(
    r"(?:\\begin\{center\}\s*)?"
    r"\\begin\{(tikzpicture|circuitikz)\}.*?\\end\{\1\}"
    r"(?:\s*\\end\{center\})?",
    re.S)


def prepare_text_for_telegram(text: str) -> tuple[str, list[str]]:
    """Transform AI output into a Telegram-safe HTML message + image queue.

    Returns:
        (html_text, complex_latex_list)
        - html_text: HTML-escaped text where each $...$ block is either
          replaced inline with its Unicode form (wrapped in <code>) or with
          a "[📷 formula N]" marker pointing at an image to send afterwards.
        - complex_latex_list: raw LaTeX strings needing PNG rendering,
          in display order.

    Also processes bare math patterns (x^n, a_1) in text OUTSIDE $...$ blocks.
    """
    if not text:
        return "", []

    # Chizma bloklari MATNGA CHIQMASIN.
    #
    # Savol matnida `egin{tikzpicture}...\end{tikzpicture}` bo'lishi
    # mumkin (masalan grafikli savollar). Odatda bunday savol PNG bo'lib
    # yuboriladi, lekin render ishlamay qolsa oqim shu matn yo'liga
    # tushadi — va bu funksiya kodni shunchaki HTML-ekranlab, o'quvchiga
    # o'nlab qator `\draw[->] (-7.5,0) ...` ko'rsatardi (id=14245 shunday
    # topildi). Savol o'rniga kod ko'rgan o'quvchi uchun bu botning
    # buzilgani bilan barobar. Endi blok o'rniga qisqa belgi qoladi.
    text = CHIZMA_BLOKI.sub("[📈 chizma]", text)

    # Birinchi: Unicode math (math italic SAQLANADI; strelka takrorlari tuzatiladi)
    text = normalize_math_unicode(text)
    # Smart subscripts: A1B1C1D1 → A₁B₁C₁D₁
    text = detect_math_subscripts(text)

    parts: list[str] = []
    images: list[str] = []
    cursor = 0

    for m in LATEX_BLOCK_RE.finditer(text):
        # Plain text OUTSIDE $...$ — apply bare math transform
        plain = text[cursor:m.start()]
        plain = transform_bare_math(plain)
        parts.append(_html.escape(plain))

        latex = m.group("dd") or m.group("d") or m.group("paren") or m.group("brack") or ""
        latex = latex.strip()
        if not latex:
            cursor = m.end()
            continue
        unicode_form = simple_to_unicode(latex)
        if unicode_form and not has_residual_latex(unicode_form):
            parts.append(f"<code>{_html.escape(unicode_form)}</code>")
        else:
            images.append(latex)
            parts.append(f"<b>[📷 formula {len(images)}]</b>")
        cursor = m.end()

    # Final tail — also transform bare math
    tail = transform_bare_math(text[cursor:])
    parts.append(_html.escape(tail))
    return "".join(parts), images


async def render_images(latex_list: list[str]) -> list[Optional[bytes]]:
    """Render multiple LaTeX fragments concurrently. Failures map to None."""
    if not latex_list:
        return []
    results = await asyncio.gather(
        *(render_codecogs(l) for l in latex_list),
        return_exceptions=True,
    )
    return [r if isinstance(r, (bytes, bytearray)) else None for r in results]


async def _send_formula_photos(
    target,
    latex_list: list[str],
    images: list[Optional[bytes]],
    final_reply_markup=None,
) -> list[int]:
    """Send rendered formulas as photos; attach `final_reply_markup` to the last one.

    Yuborilgan xabar id lari qaytariladi: chaqiruvchi ularni keyin
    chatdan olib tashlashi mumkin (masalan keyingi savolga o'tganda).
    """
    from aiogram.types import BufferedInputFile

    yuborilgan: list[int] = []
    total = len(latex_list)
    for i, (latex, img_bytes) in enumerate(zip(latex_list, images), 1):
        is_last = i == total
        rm = final_reply_markup if is_last else None
        if img_bytes is None:
            xabar = await target.answer(
                f"⚠️ Formula {i} render qilinmadi:\n<code>{_html.escape(latex)}</code>",
                reply_markup=rm,
            )
        else:
            file = BufferedInputFile(img_bytes, filename=f"formula_{i}.png")
            xabar = await target.answer_photo(
                photo=file,
                caption=f"📷 Formula {i}",
                reply_markup=rm,
            )
        if xabar is not None:
            yuborilgan.append(xabar.message_id)
    return yuborilgan


async def send_ai_question(
    placeholder,
    ai_text: str,
    *,
    prefix: str = "",
    suffix: str = "",
    reply_markup=None,
) -> None:
    """Replace a placeholder message with an AI question.

    `prefix` and `suffix` are inserted around the processed AI body and must
    already be valid Telegram HTML — they are NOT escaped. `ai_text` is the
    raw AI output and IS escaped + formula-processed.

    Simple path (no complex LaTeX): edits the placeholder in place.
    Complex path: deletes the placeholder, sends the text, then sends each
    rendered formula as a photo. The reply markup attaches to the last
    message so the user always sees the answer buttons under the final
    piece of the question.
    """
    body, latex_list = prepare_text_for_telegram(ai_text)
    full = f"{prefix}{body}{suffix}"

    if not latex_list:
        await placeholder.edit_text(full, reply_markup=reply_markup)
        return

    images = await render_images(latex_list)
    try:
        await placeholder.delete()
    except Exception:
        pass
    await placeholder.answer(full)
    await _send_formula_photos(placeholder, latex_list, images, final_reply_markup=reply_markup)


async def send_rich_text(
    target,
    text: str,
    *,
    prefix: str = "",
    suffix: str = "",
    reply_markup=None,
    edit_placeholder=None,
    auto_png: bool = True,
) -> list[int]:
    """Mukammal render: matn + agar kerak bo'lsa PNG formula.

    Qaytaradi: yuborilgan xabar id lari. Ular sessiyaga yozilib,
    keyingi savolga o'tganda chatdan olib tashlanadi — chat
    tushuntirishlar bilan to'lib ketmasin.

    Pipeline:
    1. Math italic saqlangan, subscript'lar Unicode'da
    2. Strelka takrori tuzatilgan
    3. $...$ block'lari rendered (inline yoki PNG)
    4. Agar text'da murakkab math bor bo'lsa, butun savol/formula PNG sifatida ham yuboriladi
    """
    if not text:
        return []

    yuborilgan: list[int] = []

    # 1-bosqich: matnli ko'rinish (chiroyli Unicode)
    pretty = normalize_math_unicode(text)  # math italic saqlangan
    pretty = detect_math_subscripts(pretty)  # A1 → A₁

    body, latex_list = prepare_text_for_telegram(pretty)
    full = f"{prefix}{body}{suffix}"

    text_rm = reply_markup if not latex_list else None
    if edit_placeholder is not None:
        try:
            await edit_placeholder.edit_text(full, reply_markup=text_rm)
        except Exception:
            try:
                xabar = await target.answer(full, reply_markup=text_rm)
                yuborilgan.append(xabar.message_id)
            except Exception as e:
                log.warning(f"send_rich_text edit fallback failed: {e}")
                return yuborilgan
    else:
        try:
            xabar = await target.answer(full, reply_markup=text_rm)
            yuborilgan.append(xabar.message_id)
        except Exception as e:
            log.warning(f"send_rich_text answer failed: {e}")
            return yuborilgan

    # 2-bosqich: $...$ block'lari ichidagi formulalarni PNG
    if latex_list:
        images = await render_images(latex_list)
        yuborilgan += await _send_formula_photos(
            target, latex_list, images, final_reply_markup=reply_markup)
        return yuborilgan

    # 3-bosqich: agar text'da murakkab math bo'lsa, butun formulani PNG sifatida ham yuboramiz
    if auto_png and has_complex_math(text):
        try:
            latex_version = text_to_latex(text)
            # PNG render
            png = await render_codecogs(latex_version)
            if png:
                from aiogram.types import BufferedInputFile
                file = BufferedInputFile(png, filename="formula.png")
                xabar = await target.answer_photo(
                    photo=file,
                    caption="📷 <i>Formulaning rasm shakli</i>",
                    reply_markup=reply_markup,
                )
                yuborilgan.append(xabar.message_id)
                return yuborilgan
        except Exception as e:
            log.warning(f"Auto PNG failed: {e}")

    # 4-bosqich: agar avval reply_markup yuborilmagan bo'lsa
    if reply_markup and not text_rm:
        try:
            xabar = await target.answer("👇", reply_markup=reply_markup)
            yuborilgan.append(xabar.message_id)
        except Exception:
            pass

    return yuborilgan


async def send_explanation(target, matn: str, *, prefix: str = "") -> list[int]:
    """Tushuntirishni yuboradi: formulasi bor bo'lsa — RASM bo'lib.

    Nega alohida yo'l. Formulani codecogs xizmati chizadi, u esa
    tashqi sayt: sekinlashadi, ba'zan javob bermaydi va o'shanda
    o'quvchi «⚠️ Formula render qilinmadi» degan xom LaTeX ko'radi.
    Bundan tashqari u matnni math-rejimda chizganda o'zbekcha so'zlar
    bir-biriga yopishib ketadi.

    Shuning uchun formulali tushuntirish `render_test_card_png` bilan
    chiziladi: offline (Pillow), matn — matn, formula — Unicode.
    Formula umuman bo'lmasa, oddiy matn yuboriladi.

    Qaytaradi: yuborilgan xabar id lari.
    """
    if not matn or not matn.strip():
        return []

    if has_complex_math(matn):
        png = await render_test_card_png_async(matn)
        if png:
            from aiogram.types import BufferedInputFile

            xabar = await target.answer_photo(
                BufferedInputFile(png, filename="tushuntirish.png"),
                caption=prefix.strip() or None)
            return [xabar.message_id]

    return await send_rich_text(target, matn, prefix=prefix, auto_png=False)


async def send_ai_text(
    target,
    ai_text: str,
    *,
    prefix: str = "",
    suffix: str = "",
    reply_markup=None,
    edit_placeholder=None,
) -> None:
    """Send AI text (tutor reply, explanation) with formula handling.

    `prefix` and `suffix` must already be safe Telegram HTML.

    If `edit_placeholder` is provided, the text part replaces that message;
    formula images are always sent as fresh messages afterwards.
    """
    body, latex_list = prepare_text_for_telegram(ai_text)
    full = f"{prefix}{body}{suffix}"

    text_rm = reply_markup if not latex_list else None
    # Javob butunlay formuladan iborat bo'lsa matn qismi bo'sh qoladi —
    # ilgari faqat «👨‍🏫 Ustoz» sarlavhali bo'sh xabar ketardi (10.10.2026).
    # Endi bo'sh matn yuborilmaydi: kutish xabari o'chiriladi, javob
    # formula rasmlarida keladi.
    if latex_list and not (body or "").strip():
        if edit_placeholder is not None:
            try:
                await edit_placeholder.delete()
            except Exception:
                pass
        images = await render_images(latex_list)
        await _send_formula_photos(target, latex_list, images, final_reply_markup=reply_markup)
        return
    if edit_placeholder is not None:
        try:
            await edit_placeholder.edit_text(full, reply_markup=text_rm)
        except Exception:
            await target.answer(full, reply_markup=text_rm)
    else:
        await target.answer(full, reply_markup=text_rm)

    if not latex_list:
        return

    images = await render_images(latex_list)
    await _send_formula_photos(target, latex_list, images, final_reply_markup=reply_markup)


# ==================== TEST KARTA (Pillow bilan rasm) ====================

_FONT_CANDIDATES = [
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/usr/local/share/fonts/DejaVuSans.ttf",
]
_FONT_BOLD_CANDIDATES = [
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/local/share/fonts/DejaVuSans-Bold.ttf",
]

# Shrift topilmagani BIR MARTA aytiladi — har savolda log to'lmasin.
_shrift_ogohlantirildi = False


def shrift_bormi() -> bool:
    """Rasm chizish uchun haqiqiy TTF shrift bormi.

    Nega muhim. Shrift topilmasa Pillow `load_default()` beradi — u
    ~10 piksellik bitmap shrift. 1080 pikselli kartada u ko'zga
    ko'rinmaydi va o'quvchi BO'SH kulrang rasm oladi: savol yo'q,
    faqat tugmalar. Serverda `fonts-dejavu-core` o'rnatilmagan bo'lsa
    aynan shunday bo'ladi.
    """
    from PIL import ImageFont

    for path in _FONT_CANDIDATES:
        try:
            ImageFont.truetype(path, 20)
            return True
        except Exception:
            continue
    return False


def _load_font(bold: bool, size: int):
    from PIL import ImageFont
    for path in (_FONT_BOLD_CANDIDATES if bold else _FONT_CANDIDATES):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue

    global _shrift_ogohlantirildi
    if not _shrift_ogohlantirildi:
        _shrift_ogohlantirildi = True
        log.error(
            "SHRIFT TOPILMADI — savol rasmlari bo'sh chiqadi. "
            "Serverda o'rnating: apt-get install -y fonts-dejavu-core")
    return ImageFont.load_default()


# Suv belgisining rangi. Nomlangan doimiy: test aynan shu rangni
# kartadan qidiradi (och pikselni «bor» deb sanash ishonchsiz —
# matn chetidagi silliqlash ham och bo'lib chiqadi).
SUV_BELGI_RANGI = (245, 245, 247)


def _suv_belgisi(img, W: int, H: int) -> None:
    """Kartaning ORQA foniga och kulrang `@uzzehn_bot` yozadi.

    Nega. Savol kartalari skrinshot bo'lib tarqaladi va manbasi
    ko'rinmaydi — rasm butunlay oq edi, hech qanday brend yo'q.

    Nega markazda va JUDA och. Suv belgisi savolni o'qishga xalaqit
    bermasligi shart: o'quvchi imtihonga tayyorlanyapti, bezak emas.
    Shuning uchun rang oqdan atigi bir oz farq qiladi (≈6%) va matn
    ustidan EMAS, ostidan chiziladi — matn keyin yoziladi.

    Xatolik yutiladi: suv belgisi tushmagani savolni ko'rsatmaslikka
    sabab bo'lmasligi kerak.
    """
    from PIL import ImageDraw

    try:
        # Kech import: bu modul `bot.config` ga bog'liq bo'lib qolmasin
        # (u offline vositalarda ham ishlatiladi).
        from bot.config import settings

        matn = f"@{settings.BRAND_BOT_USERNAME}"
        # O'lcham kartaning eniga qarab: uzun savolda ham, qisqasida ham
        # bir xil nisbatda ko'rinsin.
        olcham = max(34, min(80, W // 15))
        font = _load_font(True, olcham)
        d = ImageDraw.Draw(img)

        quti = d.textbbox((0, 0), matn, font=font)
        eni, boyi = quti[2] - quti[0], quti[3] - quti[1]
        x = (W - eni) // 2
        y = (H - boyi) // 2

        # Oq fondan sal quyuqroq kulrang. Qiymat sinab tanlandi: 238 da
        # yozuv variantlar ustida sezilib, o'qishga xalaqit berardi;
        # 245 da esa u fon bo'lib qoladi va faqat diqqat bilan qaralsa
        # ko'rinadi — suv belgisidan aynan shu talab qilinadi.
        d.text((x, y), matn, fill=SUV_BELGI_RANGI, font=font)
    except Exception as e:  # pragma: no cover — bezak, savoldan muhim emas
        log.debug("Suv belgisi chizilmadi: %s", e)


def _wrap_by_width(draw, text: str, font, max_w: int) -> list[str]:
    """Matnni piksel kengligiga qarab so'zlab o'rash."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=font) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def _preclean_commands(t: str) -> str:
    """Umumiy LaTeX buyruqlarini xavfsiz Unicode'ga (to_unicode_inline ba'zilarini buzadi)."""
    if not t:
        return t
    t = t.replace(r"\times", " × ").replace(r"\cdot", " · ").replace(r"\div", " ÷ ")
    t = t.replace(r"\pm", " ± ").replace(r"\mp", " ∓ ")
    t = t.replace(r"\ldots", "…").replace(r"\cdots", "⋯").replace(r"\dots", "…")
    t = t.replace(r"\leq", " ≤ ").replace(r"\geq", " ≥ ").replace(r"\neq", " ≠ ")
    t = re.sub(r"\\text\s*\{([^{}]*)\}", r"\1", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    return t


def _card_unicode(text: str) -> str:
    """Karta uchun matn: LaTeX → Unicode.

    Avval `formula.tozala` ishlaydi — u kasr, ildiz, daraja, indeks,
    gradus va tepa chiziqni qavslarni sanab aylantiradi. Eski
    `to_unicode_inline` bularni faqat `$...$` ichida tushunardi va
    tashqarisidagini buzardi (`\\frac{v-v_0}{t}` → `racv - v₀t`).
    """
    from bot.services.formula import tozala

    return to_unicode_inline(tozala(text or ""))


def render_test_card_png(question: str, options: list | None = None) -> Optional[bytes]:
    """Savol + variantlarni TOZA rasm qilib chizadi (o'zbekcha matn + Unicode formula).

    codecogs matnни math-mode'да buzadi (so'zlar yopishadi). Bu funksiya matnni matn,
    formulani Unicode qilib chizadi — hech qachon yopishmaydi. Offline, Pillow bilan.
    """
    try:
        from PIL import Image, ImageDraw
    except Exception as e:
        log.warning("Pillow yo'q, karta chizilmadi: %s", e)
        return None

    # Shrift yo'q bo'lsa RASM CHIZMAYMIZ. Bo'sh kulrang rasm o'quvchi
    # uchun eng yomon holat: savol umuman ko'rinmaydi. Rasm o'rniga
    # matnli ko'rinish beriladi — u har doim o'qiladi.
    if not shrift_bormi():
        return None

    try:
        W = 1080
        PAD = 48
        max_w = W - 2 * PAD
        q_font = _load_font(False, 44)
        opt_font = _load_font(False, 40)
        lbl_font = _load_font(True, 40)

        # Matnni Unicode'ga (formula → Unicode, matn — matn)
        q_text = _card_unicode(question)

        tmp = Image.new("RGB", (10, 10))
        d0 = ImageDraw.Draw(tmp)

        blocks = []  # (font, text, is_option)
        for ln in _wrap_by_width(d0, q_text, q_font, max_w):
            blocks.append((q_font, ln, False))

        if options:
            blocks.append((q_font, "", False))  # bo'sh qator
            for o in options:
                label = f"{o.get('id','?')}) "
                otext = _card_unicode(o.get("text", ""))
                indent = d0.textlength(label, font=lbl_font)
                wrapped = _wrap_by_width(d0, otext, opt_font, max_w - indent)
                for i, ln in enumerate(wrapped):
                    blocks.append((opt_font, (label + ln) if i == 0 else ("   " + ln), True))

        # Balandlik hisoblash
        line_h = 58
        H = PAD * 2 + line_h * len(blocks)
        img = Image.new("RGB", (W, H), (255, 255, 255))
        _suv_belgisi(img, W, H)
        draw = ImageDraw.Draw(img)
        y = PAD
        for font, text, is_opt in blocks:
            draw.text((PAD, y), text, fill=(20, 20, 40), font=font)
            y += line_h

        import io as _io
        buf = _io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()
    except Exception as e:
        log.exception("render_test_card_png xato: %s", e)
        return None


# ---------------------------------------------------------------------------
# Kartani fon oqimida chizish
# ---------------------------------------------------------------------------
# `render_test_card_png` — sof PIL ishi (shrift yuklash, o'rash, kompozitsiya)
# va u ~40 ms davom etadi. Async handler ichida to'g'ridan-to'g'ri chaqirilsa
# butun bot shu vaqt davomida hamma foydalanuvchi uchun to'xtaydi. Shuning
# uchun ish alohida oqimga beriladi va natija keshlanadi: bir xil savol
# ko'pincha ko'p o'quvchiga chiqadi.

_KARTA_KESH: "OrderedDict[tuple, Optional[bytes]]" = None


async def render_test_card_png_async(question: str,
                                     options: list | None = None
                                     ) -> Optional[bytes]:
    """Kartani fon oqimida chizadi (natija keshlanadi)."""
    import asyncio
    from collections import OrderedDict

    global _KARTA_KESH
    if _KARTA_KESH is None:
        _KARTA_KESH = OrderedDict()

    kalit = (question, tuple(
        (o.get("id"), o.get("text")) for o in (options or [])))
    if kalit in _KARTA_KESH:
        _KARTA_KESH.move_to_end(kalit)
        return _KARTA_KESH[kalit]

    png = await asyncio.to_thread(render_test_card_png, question, options)

    _KARTA_KESH[kalit] = png
    if len(_KARTA_KESH) > 500:            # ~50 MB dan oshmasin
        _KARTA_KESH.popitem(last=False)
    return png
