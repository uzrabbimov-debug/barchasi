# -*- coding: utf-8 -*-
"""6-sinf «Qadimgi dunyo tarixi» — Karimov R.U. mavzulashgan testlarini `tests` ga yuklash.

Kim so'radi: egasi, 03.10.2026 («brendga o'tkazib testlarni moslab yukla botga»).
Kirish: `tools/qbank/tarix6_karimov.py` (items.json) va `tarix6_karimov_rasm.py` (brend kartalar).

  * kalit — manbadagi qizil variant; kaliti noaniq/yo'q savollar items.json ga umuman kirmagan;
  * mavzu `topics.code` bo'yicha (trd_6_NNN) — id bazadan bazaga farq qilishi mumkin;
  * `image_path` = brend karta (bot o'z kartasini chizmaydi, shu rasmni yuboradi); karta fayli
    bo'lmasa savol YOZILMAYDI;
  * `source` = "k6t:<sha1[:12]>" — takroriy ishga tushirish xavfsiz; mavjud tarix savoli bilan matni
    bir xil bo'lsa o'tkaziladi;
  * is_published=1, review_status NULL (mutaxassis paneli navbatida ko'rinadi).

    python migrations/tarix6_karimov_yukla.py --baza data/ai_ustoz.db [--quruq]
    python migrations/tarix6_karimov_yukla.py --baza data/ai_ustoz.db --orqaga
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
PREFIKS = "k6t:"
ROYXAT = re.compile(r"^((?:IV|III|II|I)\s*[.)\-–]|\d{1,2}\s*[.)]|[a-eа-е]\)|[-–•])")


def savol_matni(qatorlar: list[str]) -> str:
    out: list[str] = []
    for s in qatorlar:
        if out and not ROYXAT.match(s) and not re.search(r"[?:!]\s*$", out[-1]):
            out[-1] += " " + s
        else:
            out.append(s)
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--baza", required=True)
    ap.add_argument("--items", default=str(ILDIZ / "data/tarix6_karimov/items.json"))
    ap.add_argument("--kartalar", default=str(ILDIZ / "data/tarix6_karimov/rasm/natija.json"))
    ap.add_argument("--orqaga", action="store_true")
    ap.add_argument("--quruq", action="store_true", help="yozmasdan hisoblash")
    a = ap.parse_args()
    db = sqlite3.connect(a.baza)

    if a.orqaga:
        urin = db.execute("select count(*) from test_attempts where test_id in (select id from tests where source like ?)",
                          (PREFIKS + "%",)).fetchone()[0]
        n = db.execute("select count(*) from tests where source like ?", (PREFIKS + "%",)).fetchone()[0]
        if urin:
            print(f"urinish bor ({urin}) — {n} savol o'chirilmaydi, yashiriladi")
            if not a.quruq:
                db.execute("update tests set is_published=0 where source like ?", (PREFIKS + "%",)); db.commit()
            return 0
        print("o'chiriladi:", n)
        if not a.quruq:
            db.execute("delete from tests where source like ?", (PREFIKS + "%",)); db.commit()
        return 0

    items = json.load(open(a.items, encoding="utf-8"))
    karta = json.load(open(a.kartalar, encoding="utf-8"))
    kod_id = dict(db.execute("select code,id from topics where subject_id=5 and code like 'trd_6_%'"))
    bor = {r[0] for r in db.execute("select source from tests where source like ?", (PREFIKS + "%",))}
    matnlar = {re.sub(r"\W+", "", r[0].lower()) for r in db.execute(
        "select question_text from tests where topic_id in (select id from topics where subject_id=5) and source not like ?",
        (PREFIKS + "%",))}
    hozir = datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")
    yoz, hisob = [], Counter()
    for it in items:
        if it["source"] in bor:
            hisob["o'tkazildi: allaqachon bor"] += 1; continue
        tid = kod_id.get(it["topic_code"])
        if tid is None:
            hisob["o'tkazildi: mavzu yo'q"] += 1; continue
        k = karta.get(it["item_id"], {})
        if not (k.get("ok") and not k.get("overflow") and (ILDIZ / k["yol"]).is_file()):
            hisob["o'tkazildi: karta yo'q"] += 1; continue
        matn = savol_matni(it["stem"])
        kalit = re.sub(r"\W+", "", matn.lower())
        if kalit in matnlar and not it["rasmlar"]:
            hisob["o'tkazildi: matn bazada bor"] += 1; continue
        yoz.append((tid, matn, json.dumps(it["opts"], ensure_ascii=False), it["kalit"], "", 0.0, it["source"],
                    0, 1, 0, 0, 0, hozir, "mcq", k["yol"]))
        hisob["yoziladi"] += 1
    for k, v in sorted(hisob.items()):
        print(f"  {k:32} {v}")
    if a.quruq:
        return 0
    with db:
        db.executemany("""insert into tests (topic_id, question_text, options, correct_option_id, explanation,
            difficulty, source, is_premium_only, is_published, is_ai_generated, total_attempts, correct_attempts,
            created_at, answer_kind, image_path) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", yoz)
    print("yozildi:", len(yoz))
    return 0


if __name__ == "__main__":
    sys.exit(main())
