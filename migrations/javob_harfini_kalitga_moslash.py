# -*- coding: utf-8 -*-
"""Izoh oxiridagi «Javob X» harfini bazadagi kalitga moslaydi.

NUQSON. Variantlar aralashtirilganda `answer_key` yangilangan, lekin
izoh MATNIDAGI harf eski qolgan. Yechim PDF'i aynan shu matnni chop
etadi, ya'ni o'quvchi to'g'ri yechimni o'qib, oxirida NOTO'G'RI harfni
ko'radi. Fizikada harf yozilgan 5 655 savoldan 4 354 tasi shunday
(06.09.2026).

YO'NALISH ISBOTI. Izohdagi oxirgi «= <son>» ni variantlar bilan
solishtirib, bir ma'noli 2 689 ta holat tekshirildi:
    hisob KALITga mos, izohdagi harf xato ....... 2 090
    hisob IZOHga mos, kalit xato ................     8
    ikkalasi ham mos emas .......................    29
Demak kalit to'g'ri, matn eskirgan. Faqat matn tuzatiladi.

TEGILMAYDIGANLAR. Yuqoridagi 8 + 29 = 37 savolda hisob kalitni
tasdiqlamaydi -- ular QO'LDA ko'rilishi kerak, shuning uchun bu
migratsiya ularga tegmaydi va ro'yxatini chop etadi.

Eski matn `javob_harfini_kalitga_moslash_qaytarish.json` ga saqlanadi.

    venv/Scripts/python.exe migrations/javob_harfini_kalitga_moslash.py --sinov
    venv/Scripts/python.exe migrations/javob_harfini_kalitga_moslash.py
    venv/Scripts/python.exe migrations/javob_harfini_kalitga_moslash.py --qaytar
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
QAYTARISH = Path(__file__).with_name(
    "javob_harfini_kalitga_moslash_qaytarish.json")

FAN = 4
JAVOB = re.compile(r"([Jj]avob[:\s]*\$?\*?\*?)([A-E])\b")
SON = re.compile(r"=\s*\$?(-?\d+(?:[.,]\d+)?)\$?\s*[^=]{0,24}$")


def raqam(s):
    s = re.sub(r"[${}\\]|\\,|\s", "", s or "")
    s = re.sub(r"[A-Za-zА-Яа-я/·²³^]+", "", s)
    s = s.replace(",", ".").strip()
    try:
        return float(s)
    except ValueError:
        return None


def hisobdan_harf(izoh: str, joy: int, variantlar: str):
    """Izohdagi oxirgi son qaysi variantga tushishi (bir ma'noli bo'lsa)."""
    s = SON.search(izoh[:joy].strip())
    if not s:
        return None
    qiymat = raqam(s.group(1))
    if qiymat is None:
        return None
    try:
        var = json.loads(variantlar or "{}")
    except Exception:
        return None
    mos = [h for h, v in var.items()
           if raqam(v) is not None and abs(raqam(v) - qiymat) < 1e-6]
    return mos[0] if len(mos) == 1 else None


def qaytar(db) -> int:
    if not QAYTARISH.exists():
        print("qaytarish fayli yo'q -- hech narsa o'zgartirilmagan")
        return 1
    eski = json.loads(QAYTARISH.read_text(encoding="utf-8"))
    for kalit, matn in eski.items():
        db.execute("UPDATE question_bank_v2 SET answer_explanation=? "
                   "WHERE id=?", (matn, int(kalit)))
    db.commit()
    print("%d ta izoh eski holiga qaytarildi" % len(eski))
    return 0


def main() -> int:
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    if "--qaytar" in sys.argv:
        return qaytar(db)
    sinov = "--sinov" in sys.argv

    eski, ozgargan, shubhali = {}, 0, []
    for r in db.execute(
            "SELECT id, answer_key, answer_explanation, options_json "
            "FROM question_bank_v2 WHERE subject_id = ? "
            "AND status = 'qc_passed' AND answer_explanation IS NOT NULL",
            (FAN,)):
        izoh = r["answer_explanation"]
        m = None
        for m in JAVOB.finditer(izoh):
            pass                      # OXIRGI «Javob X» olinadi
        if m is None:
            continue
        kalit = (r["answer_key"] or "").strip().upper()
        if not kalit or kalit == m.group(2):
            continue

        # Hisob kalitni tasdiqlamasa -- TEGILMAYDI.
        haqiqiy = hisobdan_harf(izoh, m.start(), r["options_json"])
        if haqiqiy is not None and haqiqiy != kalit:
            shubhali.append((r["id"], kalit, m.group(2), haqiqiy))
            continue

        yangi = izoh[:m.start(2)] + kalit + izoh[m.end(2):]
        eski[str(r["id"])] = izoh
        ozgargan += 1
        if not sinov:
            db.execute("UPDATE question_bank_v2 SET answer_explanation=? "
                       "WHERE id=?", (yangi, r["id"]))

    if sinov:
        print("SINOV -- baza o'zgartirilmadi")
    else:
        if eski:
            QAYTARISH.write_text(
                json.dumps(eski, ensure_ascii=False, indent=1),
                encoding="utf-8")
        db.commit()

    print("%d ta izohdagi javob harfi kalitga moslandi" % ozgargan)
    print("%d ta savol TEGILMADI -- hisob kalitni tasdiqlamadi:"
          % len(shubhali))
    for i, k, h, x in shubhali[:40]:
        print("   %6d  kalit=%s  izoh=%s  hisob=%s" % (i, k, h, x))
    if not sinov and eski:
        print("\nqaytarish: %s" % QAYTARISH.name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
