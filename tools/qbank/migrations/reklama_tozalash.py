# -*- coding: utf-8 -*-
"""Savol matniga yopishib qolgan o'quv markazi reklamasini kesadi.

Nuqson (`tg-113` topdi): manba betining pastidagi reklama qatori
variant matniga qo'shilib ketadi:

    C) faqat kritik temperaturada "Unco" o'quv markazi
       O'qituvchi: Qosimov S. Fan: Fizika Tel: 93-775-91-13

Variant BO'SH emas, shuning uchun `variant_bosh` ushlamaydi; render
xatosi ham bo'lmaydi. Savol `qc_passed` bo'lib turadi va o'quvchiga
ma'nosiz matn ko'rsatiladi.

    python tools/qbank/migrations/reklama_tozalash.py        # sanaydi
    python tools/qbank/migrations/reklama_tozalash.py --yoz  # tozalaydi
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import render as R  # noqa: E402

BAZA = Path(__file__).resolve().parents[3] / "data" / "ai_ustoz.db"

# Reklama BOSHLANADIGAN joy. Undan keyingi hamma narsa kesiladi —
# reklama qatori savol oxirida turadi va davomi bo'lmaydi.
BOSHI = re.compile(
    r"\s*[“\"'«]?[A-ZА-Я][\w'’]*[”\"'»]?\s*o[’'`]?quv\s+markazi"
    r"|\s*O[’'`]?qituvchi\s*:"
    r"|\s*Fan\s*:\s*Fizika",
    re.IGNORECASE)


def kes(s: str) -> str:
    m = BOSHI.search(s or "")
    return (s[:m.start()] if m else s).strip()


def main(yoz: bool) -> int:
    con = sqlite3.connect(BAZA, timeout=120)
    con.row_factory = sqlite3.Row
    nishon = []
    for r in con.execute(
        "SELECT id, options_json, stem_text, latex_body, image_path"
        " FROM question_bank_v2 WHERE subject_id = 4"
    ):
        joy = []
        if BOSHI.search(r["stem_text"] or ""):
            joy.append("stem")
        try:
            o = json.loads(r["options_json"] or "{}")
        except (ValueError, TypeError):
            o = {}
        if isinstance(o, dict):
            joy += [k for k, v in o.items() if BOSHI.search(str(v or ""))]
        if joy:
            nishon.append((r, o, joy))

    print("reklama yopishgan qator:", len(nishon))
    for r, o, joy in nishon:
        print("  [%s] %s" % (r["id"], ", ".join(joy)))

    if not yoz:
        print("\n(quruq yurish — tozalash uchun --yoz)")
        return 0

    n = 0
    for r, o, joy in nishon:
        lb = r["latex_body"] or ""
        yangi_o = dict(o)
        for k in joy:
            if k == "stem":
                continue
            eski = str(o[k])
            yangi = kes(eski)
            yangi_o[k] = yangi
            # `latex_body` da matn boshqacha terilgan bo'lishi mumkin —
            # shuning uchun reklama BOSHIDAN qator oxirigacha kesamiz.
            m = BOSHI.search(lb)
            if m:
                oxir = lb.find("&", m.start())
                oxir2 = lb.find("\\\\", m.start())
                kesim = min(x for x in (oxir, oxir2, len(lb)) if x >= 0)
                lb = lb[:m.start()] + lb[kesim:]
        yangi_st = kes(r["stem_text"]) if "stem" in joy else r["stem_text"]
        con.execute(
            "UPDATE question_bank_v2 SET options_json = ?, stem_text = ?,"
            " latex_body = ? WHERE id = ?",
            (json.dumps(yangi_o, ensure_ascii=False), yangi_st, lb, r["id"]))
        con.commit()
        try:
            info = R.render_question(lb, r["image_path"],
                                     subject_code="fizika")
            con.execute(
                "UPDATE question_bank_v2 SET image_width = ?, image_height = ?"
                " WHERE id = ?", (info["width"], info["height"], r["id"]))
            con.commit()
            n += 1
        except Exception as e:                        # noqa: BLE001
            print("  XATO id=%s render: %s" % (r["id"], str(e)[:80]))
    print("\ntozalandi va qayta render qilindi:", n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--yoz" in sys.argv))
