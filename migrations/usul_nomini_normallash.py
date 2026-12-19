# -*- coding: utf-8 -*-
"""Misol turi nomlaridagi ASCII o'rinbosarlarni haqiqiy belgiga aylantiradi.

Excel dagi 108 ta usul nomi matematik belgilar o'rniga so'z bilan
yozilgan: `omega = dfi/dt`, `eps`, `pi`, `sqrt(...)`, `a_n != 0`,
`1 grad = pi/180 rad`. Hujjatda bu shundayligicha bosiladi va
o'quvchi «omega», «eps», «gradus» degan so'zlarni ko'radi -- 09-qism
bosma nusxasida mutaxassis aynan shuni belgilagan.

LaTeX xato bermaydi: nom matn sifatida to'g'ri teriladi. Jim nuqson.

Nishon -- Unicode belgi (ω, ε, π, √, ≠). `latex_matn.xavfsiz()` ularni
o'zi LaTeX buyrug'iga o'giradi, shuning uchun bu yerda LaTeX yozish
SHART EMAS va zararli: keyin yana bir marta ekranlanib buzilardi.

`dv`, `dr` TEGILMAYDI: `dv/dt` hosila, `dv = omega*d` esa ayirma --
kontekstsiz farqlab bo'lmaydi, taxmin qilish xato kiritadi.

    python migrations/usul_nomini_normallash.py --quruq
    python migrations/usul_nomini_normallash.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZALAR = [
    (ILDIZ / "data" / "fzikayangibaza" / "fizika.db", "misol_turlari", "nom"),
    (ILDIZ / "data" / "ai_ustoz.db", "method_types", "name"),
]

# Tartib muhim: `omega0` `omega` dan OLDIN, aks holda `omega` mos kelib
# orqada `0` qolib ketadi (`ω0`).
ALMASH: list[tuple[str, str]] = [
    (r"\bomega0\b", "ω₀"), (r"\bomega_0\b", "ω₀"), (r"\bomega\b", "ω"),
    (r"\beps0\b", "ε₀"), (r"\beps\b", "ε"),
    (r"\bdfi\b", "Δφ"), (r"\bfi0\b", "φ₀"), (r"\bfi\b", "φ"),
    (r"\bpi\b", "π"),
    (r"\bdelta\b", "Δ"), (r"\bDelta\b", "Δ"),
    (r"\balpha\b", "α"), (r"\bbeta\b", "β"), (r"\bgamma\b", "γ"),
    (r"\blambda\b", "λ"), (r"\bmu\b", "μ"), (r"\brho\b", "ρ"),
    (r"\bsigma\b", "σ"), (r"\btau\b", "τ"), (r"\bnu\b", "ν"),
    (r"!=", "≠"), (r">=", "≥"), (r"<=", "≤"), (r"<=>", "⇔"),
    # `1 grad = pi/180 rad` -- bu yerda `grad` BIRLIK, «gradus» so'zi emas
    (r"\bgrad\b(?!us)", "°"),
    (r"\^2\b", "²"), (r"\^3\b", "³"),
]
# `sqrt(...)` -> `√(...)`: qavs saqlanadi, ichidagiga tegilmaydi
SQRT = re.compile(r"\bsqrt\s*\(")


def normalla(nom: str) -> str:
    yangi = SQRT.sub("√(", nom)
    for qolip, belgi in ALMASH:
        yangi = re.sub(qolip, belgi, yangi)
    return yangi


def main() -> int:
    quruq = "--quruq" in sys.argv
    jami = 0
    for baza, jadval, ustun in BAZALAR:
        if not baza.exists():
            print(f"o'tkazildi (yo'q): {baza.name}")
            continue
        db = sqlite3.connect(baza)
        yozuv = []
        for i, nom in db.execute(f"SELECT id, {ustun} FROM {jadval}"):
            if not nom:
                continue
            yangi = normalla(nom)
            if yangi != nom:
                yozuv.append((yangi, i))
                if len(yozuv) <= 6:
                    print(f"  {baza.name} {i}")
                    print(f"     - {nom[:96]}")
                    print(f"     + {yangi[:96]}")
        print(f"{baza.name}: {len(yozuv)} nom o'zgaradi")
        jami += len(yozuv)
        if quruq or not yozuv:
            continue
        zaxira = baza.with_name(
            f"{baza.stem}.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
        shutil.copy2(baza, zaxira)
        print(f"   zaxira: {zaxira.name}")
        db.executemany(f"UPDATE {jadval} SET {ustun} = ? WHERE id = ?", yozuv)
        db.commit()

    print(f"\njami: {jami}")
    if quruq:
        print("(quruq -- yozilmadi)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
