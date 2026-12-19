# -*- coding: utf-8 -*-
"""PDF korpusini import qilishdan OLDIN tasniflaydi.

NEGA: «Fizika telegramdan yigilganlar» — 87 ta PDF, aralash sifatda.
Ichida yechim daftarlari, nazariya kitoblari, skanerlangan (matn qatlamisiz)
sahifalar va allaqachon bazada bor testlar bor. Agentlarni ko'r-ko'rona
ishga tushirish ularning vaqtini takroriy va yaroqsiz materialga sarflaydi.

Har fayl uchun beriladi:
  * matn qatlami bor-yo'qligi (skanerlangan bo'lsa import qilib bo'lmaydi)
  * turi: TEST / YECHIM / NAZARIYA / NOANIQ
  * taxminiy savol soni
  * bazada MAVJUD ulushi (birinchi 40 savol matni bo'yicha)

Ishlatish:
    python tools/qbank/pdf_triaj.py "<papka>"
    python tools/qbank/pdf_triaj.py "<papka>" --md hisobot.md
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import fitz                        # noqa: E402
import dedup                       # noqa: E402
import fizika_latex as FL          # noqa: E402
import pdf_extract as P            # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Yechim daftari: «1. Javob: C» yoki «Yechish:» ko'p takrorlanadi.
YECHIM = re.compile(r"\b(?:yechish|yechim|javob\s*:)\b", re.IGNORECASE)
# Nazariya: variantlar deyarli yo'q, «§», «ta'rif», «formula» ko'p.
VARIANT = re.compile(r"(?<![\(\w])[ABCD]\s*\)")


def _tur(matn: str, savol_soni: int, variant_soni: int) -> str:
    yechim_soni = len(YECHIM.findall(matn))
    if savol_soni >= 5 and variant_soni >= savol_soni * 2:
        # Yechim fayli ham savol matnini takrorlashi mumkin — variantlar
        # zichligi bilan ajratamiz.
        if yechim_soni > savol_soni:
            return "TEST+YECHIM"
        return "TEST"
    if yechim_soni >= 10:
        return "YECHIM"
    if variant_soni < 10:
        return "NAZARIYA"
    return "NOANIQ"


def tekshir(yol: Path, mavjud: set[str]) -> dict:
    natija = {"fayl": yol.name, "betlar": 0, "matn": False, "tur": "?",
              "savol": 0, "takror": 0, "xato": ""}
    try:
        d = fitz.open(yol)
    except Exception as e:                                # noqa: BLE001
        natija["xato"] = f"{type(e).__name__}: {e}"
        return natija
    try:
        natija["betlar"] = len(d)
        matn = "\n".join(d[i].get_text() for i in range(min(len(d), 60)))
    finally:
        d.close()
    # Matn qatlami: bet boshiga 40 belgidan kam bo'lsa skanerlangan.
    natija["matn"] = len(matn.strip()) > 40 * min(natija["betlar"], 60)
    if not natija["matn"]:
        natija["tur"] = "SKANER"
        return natija
    try:
        savollar = P.savollar(yol)
    except Exception as e:                                # noqa: BLE001
        savollar = []
        natija["xato"] = f"savollar(): {type(e).__name__}"
    natija["savol"] = len(savollar)
    natija["tur"] = _tur(matn, len(savollar), len(VARIANT.findall(matn)))
    # Bazada bormi — birinchi 40 savolning dedup kaliti bo'yicha.
    tekshirilgan = [q for q in savollar if q.get("variantlar")][:40]
    for q in tekshirilgan:
        kalit = dedup.norm(FL.savol_latex(q["matn"], q["variantlar"]))
        if kalit in mavjud:
            natija["takror"] += 1
    natija["namuna"] = len(tekshirilgan)
    return natija


def _mavjud_kalitlar(conn: sqlite3.Connection) -> set[str]:
    """Bazadagi fizika savollarining normallashtirilgan matni."""
    return {dedup.norm(lb or "") for (lb,) in conn.execute(
        "SELECT latex_body FROM question_bank_v2 WHERE subject_id = 4")}


def main(argv: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("papka", type=Path)
    p.add_argument("--md", type=Path)
    a = p.parse_args(argv)
    if not a.papka.is_dir():
        print("Papka topilmadi:", a.papka)
        return 2

    conn = sqlite3.connect(BAZA)
    try:
        mavjud = _mavjud_kalitlar(conn)
    finally:
        conn.close()
    print(f"Bazadagi fizika savollari: {len(mavjud)}")

    satrlar = ["| Fayl | Bet | Tur | Savol | Takror (namunadan) |",
               "|---|---|---|---|---|"]
    for yol in sorted(a.papka.rglob("*.pdf")):
        r = tekshir(yol, mavjud)
        ulush = (f"{r['takror']}/{r.get('namuna', 0)}"
                 if r.get("namuna") else "-")
        satrlar.append(f"| {r['fayl'][:52]} | {r['betlar']} | {r['tur']} "
                       f"| {r['savol']} | {ulush} {r['xato']} |")
        print(satrlar[-1])
    if a.md:
        a.md.write_text("# PDF triaj\n\n" + "\n".join(satrlar) + "\n",
                        encoding="utf-8")
        print("\nYozildi:", a.md)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
