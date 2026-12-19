# -*- coding: utf-8 -*-
r"""Eski hujjat importidan kelgan buzuq savollarni nashrdan olish.

MUAMMO (foydalanuvchi xabari, 03.09.2026). O'quvchi ekranda quyidagini
ko'rdi:

    Hisoblang. 810.75 * 32^-2/5 - 270.(3) * 16^-0.5 + 256^1/2

Bu — matematik ifoda emas, uning ASCII qoldig'i. `32^-2/5` ikki xil
o'qiladi: `(32^-2)/5` yoki `32^(-2/5)`. Bazada shu savolning UCHTA
nusxasi bor va uchalasi ham boshqacha buzilgan:

    id=125  810,75∙32−25−270,(3)∙16−0,5+2561/2   ← daraja YO'QOLGAN
    id=396  810.75 * 32 - 2^5 - ...              ← noto'g'ri o'qilgan
    id=557  810.75 * 32^-2/5 - ...               ← ASCII, ma'nosi noaniq

Ular `tests` ga LaTeX quvuri qurilishidan OLDIN, Word/PDF hujjatlardan
to'g'ridan-to'g'ri ko'chirilgan (`source` — `doc_...`).

NISHON. Faqat quyidagilarning HAMMASI to'g'ri bo'lgan savollar:

    • nashr qilingan;
    • matnda LaTeX YO'Q (`$...$` ham, `\komanda` ham);
    • matnda ASCII matematika BOR (`^`, `*` yoki `12/5` kabi kasr);
    • manbasi `doc_...` yoki `seed` — eski hujjat importi;
    • `method_type_id IS NULL` — taksonomiyaga bog'lanmagan.

To'rtala shart birga bo'lgani muhim: LaTeX'li savollarda ham `^` va `*`
uchraydi (`\begin{multline*}`, `x^{2}`) — ular tegilmaydi.

NIMA QILINADI. Savol O'CHIRILMAYDI, faqat `is_published = 0` bo'ladi:
u bazada qoladi, kerak bo'lsa tuzatib qayta nashr qilinadi va
`--qaytar` bilan bir buyruqda tiklanadi.

Ishlatish:
    python migrations/eski_buzuq_savollar.py            # quruq yurish
    python migrations/eski_buzuq_savollar.py --namuna   # matnlarini ko'rish
    python migrations/eski_buzuq_savollar.py --apply
    python migrations/eski_buzuq_savollar.py --qaytar
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
QAYTARISH = Path(__file__).resolve().parent / "eski_buzuq_qaytarish.json"

# LaTeX belgisi: `$...$` yoki `\komanda`
LATEX = re.compile(r"\$[^$]+\$|\\[a-zA-Z]+")

# ASCII matematika: daraja, ko'paytirish yoki raqamlar orasidagi kasr
ASCII_MATH = re.compile(r"\^|\*|(?<=\d)/(?=\d)")

# Eski hujjat importining manbasi. `id` oralig'iga TAYANIB bo'lmaydi:
# u lokal xususiyat va serverda boshqacha (u yerda savollar boshqa
# tartibda yozilgan). Manba esa ikkala bazada ham bir xil.
ESKI_MANBALAR = ("doc_%", "seed")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def nishonlar(conn: sqlite3.Connection) -> list[sqlite3.Row]:
    """Nashrdan olinadigan savollar."""
    conn.row_factory = sqlite3.Row
    qatorlar = conn.execute(
        "SELECT id, question_text, source FROM tests "
        "WHERE is_published = 1 "
        "  AND method_type_id IS NULL "
        "  AND (source LIKE 'doc_%' OR source = 'seed' OR source IS NULL)"
    ).fetchall()
    return [r for r in qatorlar
            if not LATEX.search(r["question_text"] or "")
            and ASCII_MATH.search(r["question_text"] or "")]


def bajar(yoz: bool = False, baza: Path | None = None) -> dict:
    conn = sqlite3.connect(Path(baza) if baza else BAZA)
    try:
        ro = nishonlar(conn)
        if yoz and ro:
            idlar = [r["id"] for r in ro]
            QAYTARISH.write_text(json.dumps(idlar), encoding="utf-8")
            conn.executemany("UPDATE tests SET is_published = 0 WHERE id = ?",
                             [(i,) for i in idlar])
            conn.commit()
        qolgan = conn.execute(
            "SELECT count(*) FROM tests WHERE is_published = 1").fetchone()[0]
        return {"nishon": len(ro), "namunalar": ro[:10], "nashrda": qolgan}
    finally:
        conn.close()


def qaytar(baza: Path | None = None) -> int:
    if not QAYTARISH.exists():
        print("Qaytarish ro'yxati yo'q — bekor qiladigan narsa topilmadi.")
        return 1
    idlar = json.loads(QAYTARISH.read_text(encoding="utf-8"))
    conn = sqlite3.connect(Path(baza) if baza else BAZA)
    try:
        conn.executemany("UPDATE tests SET is_published = 1 WHERE id = ?",
                         [(i,) for i in idlar])
        conn.commit()
    finally:
        conn.close()
    print(f"{len(idlar)} ta savol qayta nashr qilindi.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true")
    p.add_argument("--qaytar", action="store_true")
    p.add_argument("--namuna", action="store_true")
    p.add_argument("--baza", default=None)
    a = p.parse_args()

    if a.qaytar:
        return qaytar(a.baza)

    n = bajar(yoz=a.apply, baza=a.baza)
    print("Yozildi" if a.apply else "Quruq yurish (yozilmadi)")
    print(f"  nashrdan olinadi : {n['nishon']} ta")
    print(f"  nashrda qoladi   : {n['nashrda']} ta")
    if a.namuna:
        print()
        for r in n["namunalar"]:
            matn = " ".join((r["question_text"] or "").split())[:78]
            print(f"    id={r['id']:<5} {matn}")
    if not a.apply and n["nishon"]:
        print("\nYozish uchun: --apply   ·   Bekor qilish: --qaytar")
    return 0


if __name__ == "__main__":
    sys.exit(main())
