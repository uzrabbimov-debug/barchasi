# -*- coding: utf-8 -*-
"""Formula / indeks butunligi: matn qatlamli PDF span'laridan yuqori va quyi indekslarni tiklash.

Ajratishda (get_text) «IᴬIᴬ» → «IAIA», «CO₂» → «CO2» bo'lib yassilanadi. Bu yerda manba betining
span'lari (o'lcham + baseline) bo'yicha indekslar qayta tiklanadi. Dalil: bet, span matni, o'lchami.
"""
from __future__ import annotations

import re
from functools import lru_cache

from tools.biologiya.overnight import manba as M

SUP = str.maketrans("0123456789+-=()ABDEGHIJKLMNOPRTUWabcdefghijklmnoprstuvwxyz",
                    "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ᴬᴮᴰᴱᴳᴴᴵᴶᴷᴸᴹᴺᴼᴾᴿᵀᵁᵂᵃᵇᶜᵈᵉᶠᵍʰⁱʲᵏˡᵐⁿᵒᵖʳˢᵗᵘᵛʷˣʸᶻ")
SUB = str.maketrans("0123456789+-=()aehijklmnoprstuvx", "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ")


def _conv(s: str, table) -> str:
    out = s.translate(table)
    if any(c == o for c, o in zip(s, out) if not c.isspace()):
        return ("^{" if table is SUP else "_{") + s + "}"      # Unicode'da yo'q belgi — aniq belgilash
    return out


_DOCS: dict = {}


def _doc(path: str):
    import fitz
    if path not in _DOCS:
        _DOCS[path] = fitz.open(path)
    return _DOCS[path]


@lru_cache(maxsize=4096)
def page_marked(path: str, page: int) -> tuple[str, tuple[str, ...]]:
    """(yassi matn, har belgi uchun belgi: '' | 'sup' | 'sub')."""
    d = _doc(path)
    if True:
        if not (1 <= page <= d.page_count):
            return "", ()
        flat, marks = [], []
        import fitz
        for b in d[page - 1].get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]:
            for ln in b.get("lines", []):
                spans = [s for s in ln["spans"] if s["text"]]
                if not spans:
                    continue
                main = max(spans, key=lambda s: (s["size"], len(s["text"])))
                base, size = main["origin"][1], main["size"]
                for s in spans:
                    m = ""
                    if s["size"] < 0.85 * size and s["text"].strip():
                        dy = s["origin"][1] - base
                        if (s["flags"] & 1) or dy < -0.8:
                            m = "sup"
                        elif dy > 0.8:
                            m = "sub"
                    for ch in s["text"]:
                        flat.append(ch)
                        marks.append(m)
                flat.append(" ")
                marks.append("")
        return "".join(flat), tuple(marks)


def _norm_map(flat: str) -> tuple[str, list[int]]:
    out, idx = [], []
    prev_sp = True
    for i, ch in enumerate(flat):
        if ch.isspace() or ch == "\xad":
            if not prev_sp and ch != "\xad":
                out.append(" ")
                idx.append(i)
            prev_sp = ch != "\xad" and True
            continue
        out.append(ch)
        idx.append(i)
        prev_sp = False
    return "".join(out), idx


def restore(path: str, page: int, text: str) -> tuple[str, str] | None:
    """Matndagi yassilangan indekslarni manba span'lari bo'yicha tiklaydi (topilmasa None)."""
    if not text or not path.endswith(".pdf"):
        return None
    for pg in (page, page + 1):
        flat, marks = page_marked(path, pg)
        if not flat or not any(marks):
            continue
        nf, idx = _norm_map(flat)
        t = re.sub(r"\s+", " ", text.replace("\xad", "")).strip()
        j = nf.find(t)
        if j < 0:
            continue
        seg = [(nf[k], marks[idx[k]]) for k in range(j, j + len(t))]
        if not any(m for _, m in seg):
            return None
        out, ev, k = [], [], 0
        while k < len(seg):
            ch, m = seg[k]
            if not m:
                out.append(ch)
                k += 1
                continue
            run = ""
            while k < len(seg) and seg[k][1] == m:
                run += seg[k][0]
                k += 1
            out.append(_conv(run, SUP if m == "sup" else SUB))
            ev.append(f"{m}:«{run}»")
        new = "".join(out)
        if new != t:
            return new, f"p{pg} span indekslari: " + ", ".join(ev[:8])
    return None


SUSPECT = [
    (re.compile(r"\bI[AB0O]I[AB0O]\b"), "qon guruhi genotipi indekssiz (IᴬIᴮ)"),
    (re.compile(r"\b(cm|mm|sm|dm|m)\s*\?(?=\s)"), "OCR: kub/kvadrat daraja «?» bo'lib o'qilgan"),
    (re.compile(r"\bX[A-Za-z]?X[A-Za-z]\b|\bX[a-z]Y\b"), "jinsga birikkan genotip indekssiz"),
]


def suspects(text: str) -> list[str]:
    return [why for rx, why in SUSPECT if rx.search(text)]


def abs_path(rel: str) -> str:
    return str(M.manba_ildizi().parents[1] / rel)
