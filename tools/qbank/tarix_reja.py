# -*- coding: utf-8 -*-
"""Tarix manbalari bo'yicha ISH REJASI — qaysi fayl qanchani beradi.

Har fayl uchun o'lchaydi:
  * ajratilgan savol boshi va to'liq variantli savollar soni
  * manba matnining buzuqligi (OCR imzosi)
  * javob kaliti bor-yo'qligi (MCQ kaliti / ochiq javoblar)
  * bankka allaqachon kirgan savollar soni

Natija — ustuvorlik tartibida ro'yxat. Yuqorida turgan fayl: matni
toza, kaliti bor, hali kiritilmagan.

    python tools/qbank/tarix_reja.py
    python tools/qbank/tarix_reja.py --tez     # kalitlarni o'qimaydi
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_import as TI  # noqa: E402
import tarix_kalit as TK  # noqa: E402
import tarix_latex as TL  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"


def bankdagi_sonlar(db: sqlite3.Connection) -> dict[str, int]:
    return {r[0]: r[1] for r in db.execute(
        "SELECT source_pdf, COUNT(*) FROM question_bank_v2"
        " WHERE subject_id = 5 GROUP BY source_pdf")}


def olcha(test: Path, kalit_yoli: Path | None, tez: bool) -> dict:
    natija = {"nom": test.name, "savol": 0, "toliq": 0, "buzuq": 0.0,
              "kalit": 0, "ochiq_kalit": 0, "xato": ""}
    try:
        natija["buzuq"] = round(TI.manba_sifati(test), 2)
    except Exception as e:
        natija["xato"] = str(e)[:40]
        return natija

    try:
        xom = TI.savollar_betlardan(test)
    except Exception as e:
        natija["xato"] = str(e)[:40]
        return natija

    natija["savol"] = len(xom)
    for s in xom:
        matn = TI.defis_birlashtir(s.get("matn") or "")
        matn, _ = TI.ichki_javobni_ajrat(matn)
        variantlar = {}
        for h, v in (s.get("variantlar") or {}).items():
            v, _ = TI.ichki_javobni_ajrat(TI.defis_birlashtir(v))
            if v:
                variantlar[h] = v
        variantlar, ziddiyat = TI.variantlarni_qutqar(variantlar)
        if len(variantlar) >= 4 and matn and not ziddiyat:
            natija["toliq"] += 1

    if kalit_yoli and not tez and kalit_yoli.suffix.lower() == ".pdf":
        try:
            k, _ = TK.kalitlar_toliq(kalit_yoli)
            natija["kalit"] = len(k)
            natija["ochiq_kalit"] = len(TK.ochiq_javoblar(kalit_yoli))
        except Exception:
            pass
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--tez", action="store_true", help="kalit fayllarini o'qimaydi")
    a = p.parse_args()

    testlar, kalitlar = TI.fayllar()
    db = sqlite3.connect(BAZA)
    bankda = bankdagi_sonlar(db)
    db.close()

    qatorlar = []
    for t in testlar:
        if t.suffix.lower() != ".pdf":
            qatorlar.append({"nom": t.name, "savol": 0, "toliq": 0,
                             "buzuq": 0.0, "kalit": 0, "ochiq_kalit": 0,
                             "xato": "DOCX — alohida yo'l kerak",
                             "bankda": bankda.get(t.name, 0)})
            continue
        r = olcha(t, TI.kalit_fayli(t), a.tez)
        r["bankda"] = bankda.get(t.name, 0)
        qatorlar.append(r)

    # Ustuvorlik: toza manba + ko'p to'liq savol + kaliti bor + kam kiritilgan
    def ball(r: dict) -> tuple:
        toza = r["buzuq"] <= TL.MANBA_CHEGARA and not r["xato"]
        return (not toza, -(r["toliq"] - r["bankda"]),
                -(r["kalit"] + r["ochiq_kalit"]))

    qatorlar.sort(key=ball)

    print("%-46s %6s %7s %7s %6s %6s %7s"
          % ("FAYL", "SAVOL", "TO'LIQ", "BANKDA", "BUZUQ", "KALIT", "OCHIQ"))
    print("-" * 92)
    jami_toliq = jami_bankda = 0
    for r in qatorlar:
        jami_toliq += r["toliq"]
        jami_bankda += r["bankda"]
        belgi = "" if r["buzuq"] <= TL.MANBA_CHEGARA else "  BUZUQ MANBA"
        print("%-46s %6d %7d %7d %6.2f %6d %7d%s"
              % (r["nom"][:46], r["savol"], r["toliq"], r["bankda"],
                 r["buzuq"], r["kalit"], r["ochiq_kalit"],
                 belgi or ("  " + r["xato"] if r["xato"] else "")))

    print("\nJami: %d to'liq variantli savol, bankda %d ta"
          % (jami_toliq, jami_bankda))
    return 0


if __name__ == "__main__":
    sys.exit(main())
