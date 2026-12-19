# -*- coding: utf-8 -*-
"""Matematika vebinari taqdimotini yig'adi.

Bazadan tanlangan 16 ta misol (8 mavzu x oson/qiyin) + qadamli yechimlar.
LaTeX -> HTML o'giriladi (KaTeX kerak emas, hamma narsa faylning ichida).

Ishlatish:
    python tools/materials/vebinar_matematika.py
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
ANDOZA = ILDIZ / "brand" / "vebinar" / "vebinar-taqdimot.html"
NATIJA = ILDIZ / "brand" / "vebinar" / "matematika-misollar.html"

# ═══════════════════════════════════════════════════════════════
#  LaTeX -> HTML
# ═══════════════════════════════════════════════════════════════

BELGI = {
    "cdot": "·", "times": "×", "div": ":", "pm": "±", "mp": "∓",
    "leq": "≤", "le": "≤", "geq": "≥", "ge": "≥", "neq": "≠", "ne": "≠",
    "approx": "≈", "equiv": "≡", "Rightarrow": "⇒", "Leftrightarrow": "⇔",
    "rightarrow": "→", "to": "→", "Leftarrow": "⇐", "in": "∈", "notin": "∉",
    "infty": "∞", "ldots": "…", "dots": "…", "cdots": "⋯",
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "pi": "π",
    "varphi": "φ", "phi": "φ", "theta": "θ", "lambda": "λ", "mu": "μ",
    "Delta": "Δ", "Omega": "Ω", "Sigma": "Σ", "Gamma": "Γ",
    "varepsilon": "ε", "epsilon": "ε", "eta": "η", "rho": "ρ", "sigma": "σ",
    "omega": "ω", "nu": "ν", "tau": "τ", "psi": "ψ", "chi": "χ", "xi": "ξ",
    "cup": "∪", "cap": "∩", "angle": "∠", "emptyset": "∅", "varnothing": "∅",
    "subset": "⊂", "subseteq": "⊆", "supset": "⊃", "supseteq": "⊇",
    "int": "∫", "sum": "Σ", "prod": "Π", "perp": "⊥", "parallel": "∥",
    "triangle": "△", "sim": "∼", "cong": "≅", "forall": "∀", "exists": "∃",
    "setminus": "\\", "mid": "|", "colon": ":", "prime": "′",
    "circ": "°", "degree": "°", "percent": "%", "%": "%", "$": "$",
    "&": "&amp;", "#": "#", "_": "_", "{": "{", "}": "}",
    "quad": "&nbsp;&nbsp;", "qquad": "&nbsp;&nbsp;&nbsp;&nbsp;",
    ",": "&thinsp;", ";": "&nbsp;", "!": "", " ": " ", "\\": "<br>",
}
FUNKSIYA = {"sin", "cos", "tg", "ctg", "tan", "cot", "log", "ln", "lg",
            "arcsin", "arccos", "arctg", "max", "min", "lim"}


def _guruh(s: str, i: int) -> tuple[str, int]:
    """`{...}` yoki bitta belgini o'qiydi."""
    if i >= len(s):
        return "", i
    if s[i] == "{":
        chuqur, j = 1, i + 1
        while j < len(s) and chuqur:
            if s[j] == "{":
                chuqur += 1
            elif s[j] == "}":
                chuqur -= 1
            j += 1
        return tex(s[i + 1:j - 1]), j
    if s[i] == "\\":
        m = re.match(r"\\([a-zA-Z]+|.)", s[i:])
        return tex(m.group(0)), i + len(m.group(0))
    return tex(s[i]), i + 1


def tex(s: str) -> str:
    """LaTeX matnini HTML ga o'giradi."""
    chiq, i, n = [], 0, len(s)
    while i < n:
        c = s[i]

        if c == "\\":
            m = re.match(r"\\([a-zA-Z]+|.)", s[i:])
            if not m:
                i += 1
                continue
            buyruq = m.group(1)
            i += len(m.group(0))

            if buyruq in ("frac", "dfrac", "tfrac"):
                sur, i = _guruh(s, i)
                max_, i = _guruh(s, i)
                chiq.append(f'<span class="fr"><span class="fr-s">{sur}</span>'
                            f'<span class="fr-m">{max_}</span></span>')
            elif buyruq == "sqrt":
                dar = ""
                if i < n and s[i] == "[":
                    j = s.index("]", i)
                    dar = f'<span class="rd-d">{tex(s[i+1:j])}</span>'
                    i = j + 1
                ich, i = _guruh(s, i)
                chiq.append(f'{dar}<span class="rd">&radic;<span class="rd-i">'
                            f'{ich}</span></span>')
            elif buyruq in ("text", "mathrm", "operatorname", "mathbf"):
                ich, i = _guruh(s, i)
                chiq.append(f"<span class='tx'>{ich}</span>")
            elif buyruq == "mathbb":
                ich, i = _guruh(s, i)
                chiq.append({"Z": "ℤ", "N": "ℕ", "Q": "ℚ", "R": "ℝ"}
                            .get(re.sub("<[^>]+>", "", ich), ich))
            elif buyruq in ("left", "right", "big", "Big", "bigg", "Bigg",
                            "bigl", "bigr", "Bigl", "Bigr", "displaystyle",
                            "limits", "medskip", "smallskip", "noindent"):
                continue
            elif buyruq in FUNKSIYA:
                chiq.append(f'<span class="fn">{buyruq}</span>')
            elif buyruq in BELGI:
                chiq.append(BELGI[buyruq])
            else:
                chiq.append(buyruq)

        elif c == "^":
            # `^\circ` -> daraja belgisi
            if s[i + 1:i + 6] == "\\circ":
                chiq.append("°")
                i += 6
                continue
            ich, i = _guruh(s, i + 1)
            chiq.append(f"<sup>{ich}</sup>")

        elif c == "_":
            ich, i = _guruh(s, i + 1)
            chiq.append(f"<sub>{ich}</sub>")

        elif c == "{":
            ich, i = _guruh(s, i)
            chiq.append(ich)

        elif c == "$":
            i += 1

        elif c == "<":
            chiq.append("&lt;")
            i += 1
        elif c == ">":
            chiq.append("&gt;")
            i += 1
        else:
            chiq.append(c)
            i += 1

    return "".join(chiq)


def matn(s: str) -> str:
    """Aralash matn: `$...$` ichi formula, tashqarisi oddiy matn."""
    s = s.replace("\\medskip", "").replace("---", "—")
    bolak, oxir = [], 0
    naqsh = re.compile(r"\$\$(.+?)\$\$|\\\[(.+?)\\\]|\$(.+?)\$"
                       r"|\\\((.+?)\\\)", re.S)
    for m in naqsh.finditer(s):
        bolak.append(_oddiy(s[oxir:m.start()]))
        blok = m.group(1) or m.group(2)
        ich = blok or m.group(3) or m.group(4)
        bolak.append(f'<span class="{"fm blok" if blok else "fm"}">'
                     f'{tex(ich)}</span>')
        oxir = m.end()
    bolak.append(_oddiy(s[oxir:]))
    return "".join(bolak).strip()


def _oddiy(s: str) -> str:
    """Formuladan tashqaridagi matn.

    Bu yerdagi HTML ishonchli (bazadan va qo'lda yozilgan izohlardan
    keladi), shuning uchun `<b>`, `<em>` va `&nbsp;` saqlanadi —
    faqat yolg'iz `&` himoyalanadi.
    """
    s = re.sub(r"&(?![a-zA-Z]+;|#\d+;)", "&amp;", s)
    return s.replace("\n\n", "<br>").replace("\n", " ")


# Misollar va notiq izohlari alohida modulda — tanlov rasmiy
# spetsifikatsiya bo'yicha qilingan.
from misollar_matematika import (MISOLLAR, IZOH,      # noqa: E402
                                 ALMASHTIRISH)


def orinla(s: str) -> list[int]:
    """«6, 7-savol» yoki «41–43-savol» dan savol raqamlarini ajratadi."""
    chiq = []
    for m in re.finditer(r"(\d+)\s*[–-]\s*(\d+)|(\d+)", s):
        if m.group(1):
            chiq += list(range(int(m.group(1)), int(m.group(2)) + 1))
        else:
            chiq.append(int(m.group(3)))
    return sorted(set(chiq))


def olcha() -> list[dict]:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    natija = []
    for tid, mavzu, qid, daraja, poz, qadamlar in MISOLLAR:
        r = db.execute("select * from question_bank_v2 where id=?",
                       (qid,)).fetchone()
        if not r:
            raise SystemExit(f"savol topilmadi: {qid}")
        mt = db.execute("select name, frequency from method_types where id=?",
                        (r["method_type_id"],)).fetchone()
        # Savol o'rni rasmiy spetsifikatsiyadan olinadi, bazadagi
        # `frequency` dan emas — hujjat aniqroq.
        chast = ""
        if mt and mt["frequency"]:
            chast = mt["frequency"].split("·")[0].strip()
        orin = poz
        orinlar = orinla(poz)
        opt = json.loads(r["options_json"])
        # savol matni: variantlar jadvalisiz qismi
        tana = re.split(r"\\begin\{tabular\}", r["latex_body"])[0]
        tana = re.sub(r"\\medskip\s*$", "", tana).strip()
        # vaqt jadvali: 4-daqiqadan boshlab har misolga ~4,5 daqiqa
        vaqt = "%02d:00" % (4 + round(len(natija) * 3.4))
        natija.append(dict(
            tid=tid, mavzu=mavzu, qid=qid, daraja=daraja, vaqt=vaqt,
            sav=matn(tana),
            var=[matn(opt[k]) for k in "ABCD"],
            togri="ABCD".index(r["answer_key"]),
            qadamlar=[matn(q) for q in qadamlar],
            javob=matn(opt[r["answer_key"]]),
            izoh=IZOH.get(qid, ""),
            usul=mt["name"] if mt else "",
            chastota=chast, orin=orin, orinlar=orinlar,
            # PowerPoint uchun xom LaTeX (HTML emas)
            sav_tex=tana, var_tex=[opt[k] for k in "ABCD"],
            qadam_tex=list(qadamlar), javob_tex=opt[r["answer_key"]],
        ))
    db.close()
    # Misollar osondan qiyinga qarab beriladi; teng darajada — imtihon
    # savoli tartibida.
    daraja_ogirligi = {"oson": 0, "o'rta": 1, "qiyin": 2}
    natija.sort(key=lambda m: (daraja_ogirligi.get(m["daraja"], 9),
                               m["orinlar"][0] if m["orinlar"] else 99))
    for a, b in ALMASHTIRISH:
        natija[a - 1], natija[b - 1] = natija[b - 1], natija[a - 1]
    for k, m in enumerate(natija):
        m["vaqt"] = "%02d:00" % (4 + round(k * 3.4))
    return natija


if __name__ == "__main__":
    for m in olcha():
        print(f"[{m['qid']}] {m['daraja']:5} {m['mavzu'][:30]:30} "
              f"→ {re.sub('<[^>]+>', '', m['javob'])}")
        print("   SAV:", re.sub("<[^>]+>", "", m["sav"])[:110])
