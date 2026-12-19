# -*- coding: utf-8 -*-
"""Savol bankasining sifat nazorati — kalit, tushuntirish va formula.

    venv/bin/python -m tools.qbank.kalit_tekshir            # hisobot
    venv/bin/python -m tools.qbank.kalit_tekshir --csv      # + CSV fayl

Uchta nuqson qidiriladi:

1. **Kalit–tushuntirish ziddiyati.** Tushuntirishdagi yakuniy javob
   kalit variantiga emas, BOSHQA variantga to'g'ri kelsa — biri xato.
   Bu eng qimmat nuqson: o'quvchi to'g'ri yechadi, bot «xato» deydi.
   Solishtirish `mock_engine.normallash` bilan — `$13$`, `13`, `13 ta`
   bir xil qiymat deb qaraladi.

2. **Bo'sh yoki generik tushuntirish.** «Tengsizlikni yechib, butun
   yechimlar sonini aniqlash kerak» — bu tushuntirish emas, savolning
   qayta aytilishi. O'quvchi xatosini tushunmaydi.

3. **Buzilgan formula.** Matnda LaTeX qoldig'i (`\\;`, `\\dfrac`) yoki
   daraja tushib qolgan naqsh (`x2-10x` — aslida `x^2-10x`).

Skript hech narsani O'ZGARTIRMAYDI — faqat ro'yxat beradi.
"""
from __future__ import annotations

import csv
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bot.config import settings                      # noqa: E402
from bot.services import mock_engine as me           # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CHIQISH = Path("data/hisobot")

# Tushuntirish shulardan iborat bo'lsa — hech narsa bermaydi
GENERIK = [
    r"yechib.*aniqlash kerak",
    r"^\s*hisoblang\s*\.?\s*$",
    r"^\s*to'g'ri javob\s*[:\-]?\s*[A-D]\s*\.?\s*$",
    r"formuladan foydalaning",
    r"^\s*javob\s*[:\-]",
]
GENERIK_RE = [re.compile(n, re.I | re.S) for n in GENERIK]
MIN_IZOH = 40                       # shundan qisqa tushuntirish — bo'sh deb qaraladi

# Buzilgan formula alomatlari
LATEX_QOLDIQ = re.compile(r"\\[;,:!]|\\dfrac|\\frac|\\sqrt|\\pi|\\begin|\\left")
DARAJA_TUSHGAN = re.compile(r"(?<![\^{\w])([a-zA-Z])([2-9])(?![\w}])")

# Tushuntirishdagi yakuniy javobni ajratish
YAKUN_NAQSHLAR = [
    re.compile(r"(?:javob|jami|demak|natija)\s*[:\-—]?\s*\$?([^\s$.,;]+)", re.I),
    re.compile(r"=\s*\$?([^\s$.,;=]+)\s*\$?\s*$", re.M),
]


def _yakuniy_javob(izoh: str) -> str | None:
    """Tushuntirishning yakuniy qiymatini ajratadi (topilmasa None)."""
    if not izoh:
        return None
    oxirgi = izoh.strip().split("\n")[-1]
    for naqsh in YAKUN_NAQSHLAR:
        mos = naqsh.findall(oxirgi) or naqsh.findall(izoh)
        if mos:
            return mos[-1].strip()
    return None


def _variantlar(xom) -> list[dict]:
    if isinstance(xom, str):
        try:
            return json.loads(xom)
        except json.JSONDecodeError:
            return []
    return xom or []


def tekshir(qator) -> list[tuple[str, str]]:
    """Bitta savol uchun (nuqson_turi, izoh) ro'yxati."""
    nuqsonlar = []
    savol = qator["question_text"] or ""
    izoh = qator["explanation"] or ""
    kalit = (qator["correct_option_id"] or "").strip().upper()
    variantlar = _variantlar(qator["options"])

    # ── 1. Kalit–tushuntirish ziddiyati ────────────────────────────────
    yakun = _yakuniy_javob(izoh)
    if yakun and variantlar:
        y = me.normallash(yakun)
        mos = [o["id"] for o in variantlar
               if o.get("text") and me.normallash(o["text"]) == y]
        if mos and kalit not in mos:
            nuqsonlar.append((
                "kalit-ziddiyat",
                f"tushuntirishda «{yakun}» → {'/'.join(mos)}, kalit esa {kalit}"))

    # ── 2. Bo'sh yoki generik tushuntirish ─────────────────────────────
    if not izoh.strip():
        nuqsonlar.append(("izoh-yoq", "tushuntirish umuman yo'q"))
    elif len(izoh.strip()) < MIN_IZOH:
        nuqsonlar.append(("izoh-qisqa", f"{len(izoh.strip())} belgi"))
    elif any(n.search(izoh) for n in GENERIK_RE):
        nuqsonlar.append(("izoh-generik", izoh.strip()[:60]))

    # ── 3. Buzilgan formula ────────────────────────────────────────────
    hamma_matn = savol + " " + " ".join(str(o.get("text", "")) for o in variantlar)
    if LATEX_QOLDIQ.search(hamma_matn) and "$" not in hamma_matn:
        nuqsonlar.append(("latex-qoldiq", "LaTeX buyrug'i $...$ dan tashqarida"))
    daraja = DARAJA_TUSHGAN.findall(savol)
    if daraja and "^" not in savol and "$" not in savol:
        nuqsonlar.append(("daraja-tushgan",
                          "".join(a + b for a, b in daraja[:3])))

    return nuqsonlar


def main() -> None:
    baza = Path(settings.DATABASE_URL.split("///")[-1])
    db = sqlite3.connect(f"file:{baza}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row

    qatorlar = db.execute(
        "SELECT id, topic_id, question_text, options, correct_option_id, explanation "
        "FROM tests WHERE is_published = 1").fetchall()

    topilgan: list[dict] = []
    sanoq: dict[str, int] = {}

    for q in qatorlar:
        for tur, izoh in tekshir(q):
            sanoq[tur] = sanoq.get(tur, 0) + 1
            topilgan.append({
                "id": q["id"], "topic_id": q["topic_id"], "tur": tur,
                "izoh": izoh,
                "savol": (q["question_text"] or "")[:120].replace("\n", " "),
                "kalit": q["correct_option_id"],
            })

    print(f"Tekshirildi: {len(qatorlar)} ta savol\n")
    print("NUQSONLAR")
    nomlar = {
        "kalit-ziddiyat": "Kalit tushuntirishga zid  ⚠️ ENG MUHIM",
        "izoh-yoq": "Tushuntirish yo'q",
        "izoh-qisqa": "Tushuntirish juda qisqa",
        "izoh-generik": "Tushuntirish generik (hech narsa bermaydi)",
        "latex-qoldiq": "LaTeX qoldig'i matnda",
        "daraja-tushgan": "Daraja tushib qolgan (x2 → x^2)",
    }
    for tur, nom in nomlar.items():
        print(f"  {sanoq.get(tur, 0):>6}  {nom}")

    ziddiyat = [t for t in topilgan if t["tur"] == "kalit-ziddiyat"]
    if ziddiyat:
        print(f"\nKALIT ZIDDIYATLARI (birinchi 15 tasi):")
        for t in ziddiyat[:15]:
            print(f"  #{t['id']}  {t['izoh']}")
            print(f"        {t['savol']}")

    if "--csv" in sys.argv and topilgan:
        CHIQISH.mkdir(parents=True, exist_ok=True)
        yol = CHIQISH / "kalit_tekshiruv.csv"
        with open(yol, "w", encoding="utf-8-sig", newline="") as f:
            yozuvchi = csv.DictWriter(
                f, fieldnames=["id", "topic_id", "tur", "izoh", "kalit", "savol"])
            yozuvchi.writeheader()
            yozuvchi.writerows(topilgan)
        print(f"\n📄 To'liq ro'yxat: {yol} ({len(topilgan)} qator)")


if __name__ == "__main__":
    main()
