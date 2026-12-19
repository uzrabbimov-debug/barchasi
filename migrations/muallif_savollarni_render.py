# -*- coding: utf-8 -*-
"""Render qilinmay qolgan muallif savollarini tiklaydi.

MUAMMO (2026-08-26 da topildi). `qc_passed` bo'lgan 60 qatorda
`image_path` ham, `classify_level` ham NULL. Ikkalasi bir xil 60 qator —
demak sabab bitta: bu savollar `store.save_question()` ni CHETLAB O'TIB
to'g'ridan-to'g'ri bazaga yozilgan. `save_question()` esa render qiladi,
`classify_level` qo'yadi va `subject_id` ni mavzudan oladi.

Natijada savol botga chiqishi mumkin, lekin RASMI YO'Q. Bu 2026-08-22
dagi N-3 nuqsonining (30 fizika savoli render qilinmagan) takrori.

Taqsimot: 41 matematika, 17 fizika, 2 tasi `subject_id` ham NULL
(mavzusi matematikaniki).

RASM NOMI. Standart slug `<pdf>_p<bet>_<raqam>` shaklida yasaladi.
Bu qatorlarda `source_number` NULL va `source_page` 0 — ya'ni HAMMASI
uchun bir xil nom chiqardi va oxirgi savol qolganlarning rasmini
ustiga yozardi. Bu 2026-08-22 dagi N-2 nuqsoni (96 rasmni 192 savol
bo'lishgan). Shuning uchun bu yerda slug ga qator `id` si qo'shiladi —
u har doim yagona.

    python migrations/muallif_savollarni_render.py --quruq
    python migrations/muallif_savollarni_render.py
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import subject  # noqa: E402
from render import render_question  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"


def tuzatiladiganlar(db: sqlite3.Connection) -> list[sqlite3.Row]:
    return list(db.execute(
        "SELECT id, subject_id, topic_id, latex_body, classify_level,"
        "       source_pdf, source_kind"
        "  FROM question_bank_v2"
        " WHERE status = 'qc_passed'"
        "   AND (image_path IS NULL OR image_path = ''"
        "        OR classify_level IS NULL)"
        " ORDER BY id"))


def fan_aniqla(db: sqlite3.Connection, qator: sqlite3.Row) -> int | None:
    """`subject_id` bo'sh bo'lsa mavzudan oladi."""
    if qator["subject_id"] is not None:
        return qator["subject_id"]
    r = db.execute("SELECT subject_id FROM topics WHERE id = ?",
                   (qator["topic_id"],)).fetchone()
    return r["subject_id"] if r else None


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--quruq", action="store_true",
                   help="hech narsa yozmaydi, faqat ko'rsatadi")
    args = p.parse_args(argv)

    db = sqlite3.connect(BAZA, timeout=120)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA busy_timeout=120000")

    qatorlar = tuzatiladiganlar(db)
    print("Tuzatiladigan qator:", len(qatorlar))
    if not qatorlar:
        db.close()
        return 0

    tuzatildi = 0
    xato = 0
    for q in qatorlar:
        fan_id = fan_aniqla(db, q)
        if fan_id is None:
            print("!! id=%d — fan aniqlanmadi (topic_id=%s)"
                  % (q["id"], q["topic_id"]))
            xato += 1
            continue

        # `id` slug ga MAJBURIY: `source_number` NULL bo'lgani uchun
        # standart nom hamma qatorga bir xil chiqardi.
        slug = "muallif_id%d" % q["id"]
        rasm = subject.image_dir(fan_id) / (slug + ".jpg")
        fan_kodi = subject.fan(fan_id).code

        if args.quruq:
            print("   id=%-6d fan=%d -> %s" % (q["id"], fan_id, rasm.name))
            tuzatildi += 1
            continue

        try:
            info = render_question(q["latex_body"], rasm, subject_code=fan_kodi)
        except Exception as e:                          # noqa: BLE001
            print("!! id=%d — render yiqildi: %s" % (q["id"], str(e)[:70]))
            xato += 1
            continue

        nisbiy = rasm.relative_to(subject.ILDIZ).as_posix()
        # Render kesilgan yoki juda baland bo'lsa savol `qc_passed`
        # bo'lib qololmaydi — `save_question()` da ham shu qoida.
        if info["overflow"] or info["too_tall"]:
            db.execute(
                "UPDATE question_bank_v2 SET image_path=?, image_width=?,"
                " image_height=?, classify_level=COALESCE(classify_level,'method'),"
                " subject_id=?, status='needs_human', needs_human_reason=?"
                " WHERE id=?",
                (nisbiy, info["width"], info["height"], fan_id,
                 "render kesilgan (overfull)" if info["overflow"]
                 else "rasm juda baland (%dpx)" % info["height"], q["id"]))
            print("!! id=%-6d karantinga: %s" % (
                q["id"], "overflow" if info["overflow"] else "baland"))
        else:
            db.execute(
                "UPDATE question_bank_v2 SET image_path=?, image_width=?,"
                " image_height=?, classify_level=COALESCE(classify_level,'method'),"
                " subject_id=? WHERE id=?",
                (nisbiy, info["width"], info["height"], fan_id, q["id"]))
        db.commit()
        tuzatildi += 1
        if tuzatildi % 10 == 0:
            print("   ... %d/%d" % (tuzatildi, len(qatorlar)), flush=True)

    db.close()
    print("Tuzatildi: %d, xato: %d" % (tuzatildi, xato))
    return 1 if xato else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
