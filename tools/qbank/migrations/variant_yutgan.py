# -*- coding: utf-8 -*-
"""Variantga yopishib qolgan KEYINGI savolni kesib tashlaydi.

Nuqson (`tg-30`, `tg-39` mustaqil ko'rsatdi): PDF da oxirgi variant
keyingi savolning yoki bo'lim sarlavhasining matnini yutadi:

    D) 400 24. Intensivliklari 3I va 4I ... to'lqin
    D) 10 10-test 31. Rasmda jism tezligini ...

Variantning HAQIQIY qiymati yutilgan qismdan oldingi bo'lak. Render
xatosi bo'lmagani uchun savol `qc_passed` bo'lib toza ko'rinardi.

Kesishdan keyin javob kaliti mavjud variantga mos kelmasa yoki qiymat
bo'sh qolsa — savol `needs_human` ga o'tadi, chunki bunday holatda
variantning o'zi ham buzilgan bo'lishi mumkin.
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = Path(__file__).resolve().parents[3] / "data" / "ai_ustoz.db"

# «10-test», yoki « 24. Intensivliklari» (raqam + nuqta + bosh harfli so'z).
# Bosh harf SHART: «1,5 m» yoki «2. 5» kabi qonuniy qiymatlar tushmasin.
YUTGAN = re.compile(r"\d{1,2}\s*-\s*test|\s\d{1,2}\s*\.\s+[A-ZА-ЯO'‘][a-zа-я]")


def tozala(qiymat: str) -> str:
    m = YUTGAN.search(qiymat or "")
    return (qiymat[:m.start()] if m else qiymat).strip(" .;,")


def main(yoz: bool) -> int:
    con = sqlite3.connect(BAZA, timeout=120)
    con.row_factory = sqlite3.Row
    tuzatildi = navbatga = 0
    for r in con.execute(
        "SELECT id, status, needs_human_reason, options_json, answer_key"
        " FROM question_bank_v2 WHERE subject_id = 4"
        " AND options_json IS NOT NULL AND options_json <> ''"
    ).fetchall():
        try:
            opts = json.loads(r["options_json"])
        except (ValueError, TypeError):
            continue
        if not isinstance(opts, dict):
            continue
        if not any(YUTGAN.search(str(v or "")) for v in opts.values()):
            continue

        yangi = {k: tozala(str(v or "")) for k, v in opts.items()}
        bosh = [k for k, v in yangi.items() if not v]
        kalit = (r["answer_key"] or "").strip()
        shubha = bool(bosh) or (kalit and kalit in yangi and not yangi[kalit])

        print("[%s] %s" % (r["id"], r["status"]))
        for k in opts:
            if str(opts[k]) != yangi[k]:
                print("   %s) %r -> %r" % (k, str(opts[k])[:60], yangi[k][:40]))

        if not yoz:
            continue

        con.execute(
            "UPDATE question_bank_v2 SET options_json = ? WHERE id = ?",
            (json.dumps(yangi, ensure_ascii=False), r["id"]))
        tuzatildi += 1
        if shubha and r["status"] == "qc_passed":
            sabab = "; ".join(x for x in (r["needs_human_reason"],
                                          "variant kesilgandan keyin bo'sh")
                              if x)
            con.execute(
                "UPDATE question_bank_v2 SET status = 'needs_human',"
                " needs_human_reason = ? WHERE id = ?", (sabab, r["id"]))
            navbatga += 1
    con.commit()
    if yoz:
        print("\ntuzatildi: %d | navbatga: %d" % (tuzatildi, navbatga))
    else:
        print("\n(quruq yurish — yozish uchun --yoz)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--yoz" in sys.argv))
