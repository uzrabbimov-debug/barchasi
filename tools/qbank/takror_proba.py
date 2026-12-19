# -*- coding: utf-8 -*-
"""Faylni import qilishdan OLDIN takror savollarni topadi.

NEGA: agentlar takror savollarni yechishga vaqt sarfladi — bir agent 44
savolni to'liq yechib bo'lgach hammasi takror ekanini bildi.

NEGA `store.norm(stem_text)` YARAMAYDI: bazadagi `stem_text` LaTeX
ishlovidan keyin o'zgargan (`topilsin(m/s)` -> `topilsin( m s)`), shuning
uchun aniq moslik deyarli hech qachon topilmaydi. Sinovda u `fizika_18`
faylida 43 takrordan 2 tasini, `Milliy serfikat kitob` da 762 takrordan
0 tasini topgan.

Bu yerda 6-grammalar Jaccard o'xshashligi ishlatiladi — u apostrof,
`MPa`/`Mpa`, `sm`/`cm` farqiga va PDF yutgan formulaga chidamli.
Sinovda: 0.85+ juftlar 8/8 haqiqiy takror, 0.6 dan past 1/10.

    python tools/qbank/takror_proba.py "<pdf nomi>"
    python tools/qbank/takror_proba.py "<pdf nomi>" --chek 0.75
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pdf_extract as P            # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
N = 6


def _tekis(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def _gram(s: str) -> set[str]:
    t = _tekis(s)
    return {t[i:i + N] for i in range(max(1, len(t) - N + 1))}


def _oxshash(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def proba(nom: str, chek: float) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    yol = P.topish(nom)
    qs = P.savollar(yol)
    conn = sqlite3.connect(BAZA)
    try:
        mavjud = [(_gram(s), s) for (s,) in conn.execute(
            "SELECT stem_text FROM question_bank_v2 WHERE subject_id = 4")]
    finally:
        conn.close()
    # Indeks: har 6-gramma -> qaysi savollarda uchraydi. Usiz har savol
    # butun baza bo'ylab solishtirilib, 1000 savolli fayl soatlab ketardi.
    indeks: dict[str, list[int]] = {}
    for i, (g, _) in enumerate(mavjud):
        for x in g:
            indeks.setdefault(x, []).append(i)

    takror, shubhali = [], []
    for q in qs:
        g = _gram(q["matn"])
        if not g:
            continue
        nomzod: dict[int, int] = {}
        for x in g:
            for i in indeks.get(x, ()):
                nomzod[i] = nomzod.get(i, 0) + 1
        eng = 0.0
        for i in sorted(nomzod, key=nomzod.get, reverse=True)[:20]:
            eng = max(eng, _oxshash(g, mavjud[i][0]))
        if eng >= chek:
            takror.append(q["raqam"])
        elif eng >= 0.6:
            shubhali.append((q["raqam"], round(eng, 2)))

    print(f"{yol.name}: {len(qs)} savol")
    print(f"  TAKROR (>= {chek}) : {len(takror)}")
    print(f"  shubhali (0.6-{chek}): {len(shubhali)} — qo'lda ko'ring")
    print(f"  YANGI              : {len(qs) - len(takror) - len(shubhali)}")
    if takror:
        print("  takror raqamlar:", takror[:60],
              "..." if len(takror) > 60 else "")
    if shubhali:
        print("  shubhali:", shubhali[:30], "..." if len(shubhali) > 30 else "")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("nom")
    p.add_argument("--chek", type=float, default=0.85)
    a = p.parse_args(argv)
    return proba(a.nom, a.chek)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
