# -*- coding: utf-8 -*-
"""Botdagi savollar sifati — o'quvchi nimani ko'ryapti.

Nega kerak. Ekranda savol «chiqadi», ya'ni texnik nosozlik yo'q —
lekin matematik ma'nosi buzilgan bo'lishi mumkin: daraja ko'rsatkichi
yo'qolgan, ildiz ostidagi ifoda ajralib ketgan, bitta savolning bir
necha buzuq nusxasi yotibdi. Bunday nuqsonni na render xatosi, na
test tutadi — faqat o'lchash ko'rsatadi.

Foydalanish:
    python -m tools.supurgi.savol_sifati            # umumiy hisobot
    python -m tools.supurgi.savol_sifati --namuna   # har turdan 5 ta namuna
"""
from __future__ import annotations

import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

# `tools/supurgi/` ichida turadi — ildiz IKKI qavat yuqorida.
ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ── Nuqson naqshlari ────────────────────────────────────────────

# LaTeX belgisi: `$...$` yoki `\komanda`
LATEX = re.compile(r"\$[^$]+\$|\\[a-zA-Z]+")

# ASCII matematika: daraja, ko'paytirish, kasr — LaTeX'siz
ASCII_MATH = re.compile(r"\^|\*|(?<=\d)/(?=\d)")

# Osilgan daraja: `32^-2/5` kabi qavssiz ko'rsatkich — ma'nosi
# ikki xil o'qiladi: (32^-2)/5 yoki 32^(-2/5).
QAVSSIZ_DARAJA = re.compile(r"\^\s*-?\d+\s*/\s*\d+")

# Yo'qolgan daraja: `2561/2` — `256^(1/2)` dan ko'rsatkich tushib
# qolgan (uzun son + darrov kasr).
YOQOLGAN_DARAJA = re.compile(r"\d{3,}\s*/\s*\d+")

# Ildiz belgisi bor, ostida operand yo'q
OSILGAN_ILDIZ = re.compile(r"(?:√|\\sqrt)\s*(?:\{\s*\})?\s*(?:[.,;]|$)")


def _tozalangan(matn: str) -> str:
    """Taqqoslash uchun: bo'shliq, tinish va belgi farqi olib tashlanadi."""
    return re.sub(r"[^0-9a-zA-Zа-яА-Я]", "", (matn or "").lower())


def main() -> int:
    if not BAZA.exists():
        print("Baza topilmadi:", BAZA)
        return 1
    conn = sqlite3.connect(BAZA)
    conn.row_factory = sqlite3.Row

    qatorlar = conn.execute(
        "SELECT t.id, t.question_text, t.options, t.topic_id, s.name_uz_lat "
        "FROM tests t "
        "JOIN topics tp ON tp.id = t.topic_id "
        "JOIN subjects s ON s.id = tp.subject_id "
        "WHERE t.is_published = 1").fetchall()

    jami = len(qatorlar)
    nuqson: dict[str, list] = defaultdict(list)
    fan_boyicha: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    dublikat: dict[str, list[int]] = defaultdict(list)

    for r in qatorlar:
        matn = r["question_text"] or ""
        fan = r["name_uz_lat"]
        latexmi = bool(LATEX.search(matn))

        dublikat[_tozalangan(matn)[:120]].append(r["id"])

        if not latexmi and ASCII_MATH.search(matn):
            nuqson["ascii_matematika"].append((r["id"], fan, matn))
            fan_boyicha[fan]["ascii_matematika"] += 1
        if QAVSSIZ_DARAJA.search(matn):
            nuqson["qavssiz_daraja"].append((r["id"], fan, matn))
            fan_boyicha[fan]["qavssiz_daraja"] += 1
        if YOQOLGAN_DARAJA.search(matn):
            nuqson["yoqolgan_daraja"].append((r["id"], fan, matn))
            fan_boyicha[fan]["yoqolgan_daraja"] += 1
        if OSILGAN_ILDIZ.search(matn):
            nuqson["osilgan_ildiz"].append((r["id"], fan, matn))
            fan_boyicha[fan]["osilgan_ildiz"] += 1

    takror = {k: v for k, v in dublikat.items() if len(v) > 1}
    takror_savol = sum(len(v) for v in takror.values())

    print("═" * 64)
    print(f"SAVOL SIFATI · {jami} ta nashr qilingan savol")
    print("═" * 64)

    def satr(nom: str, soni: int, izoh: str):
        foiz = 100 * soni / max(1, jami)
        print(f"  {nom:<22} {soni:>6}  ({foiz:>5.1f}%)  {izoh}")

    satr("ASCII matematika", len(nuqson["ascii_matematika"]),
         "LaTeX yo'q — ekranda ^ va * bo'lib chiqadi")
    satr("Qavssiz daraja", len(nuqson["qavssiz_daraja"]),
         "32^-2/5 — ma'nosi ikki xil o'qiladi")
    satr("Yo'qolgan daraja", len(nuqson["yoqolgan_daraja"]),
         "2561/2 — ko'rsatkich tushib qolgan")
    satr("Osilgan ildiz", len(nuqson["osilgan_ildiz"]),
         "ildiz bor, ostida operand yo'q")
    print()
    satr("Takrorlangan savol", takror_savol,
         f"{len(takror)} ta guruh — bir savolning bir necha nusxasi")

    print("\n── Fan bo'yicha ─────────────────────────────────────────")
    for fan, turlar in sorted(fan_boyicha.items()):
        jami_fan = sum(1 for r in qatorlar if r["name_uz_lat"] == fan)
        eng = ", ".join(f"{k}={v}" for k, v in sorted(turlar.items()))
        print(f"  {fan[:28]:<28} ({jami_fan} savol)  {eng}")

    if "--namuna" in sys.argv:
        print("\n── Namunalar ────────────────────────────────────────────")
        for tur, ro in nuqson.items():
            print(f"\n  [{tur}]")
            for tid, fan, matn in ro[:5]:
                print(f"    id={tid:<6} {' '.join(matn.split())[:80]}")
        print("\n  [takrorlangan]")
        for idlar in list(takror.values())[:5]:
            print(f"    id lar: {idlar}")

    conn.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
