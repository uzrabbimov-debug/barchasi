# -*- coding: utf-8 -*-
"""Fizika release — qo'lda/vizual QA paketi (Telegramga YUBORILMAYDI).

Avtomatik sinov ko'ra olmaydigan narsa — ko'z: kartada formula chiroyli
chiqdimi, rasm savolga mosmi, uzun savol o'qiladimi. Bu skript release
pooli (`bot_activation_ready`) dan deterministik namuna oladi:

    20 oddiy MCQ · 20 formulali · 20 rasmli · 10 uzun · 10 chekka-holat variantli

va har biriga LOKAL preview tayyorlaydi — botning O'Z render funksiyalari bilan:

    Telegram  `latex_render.render_test_card_png_async` (rasm bo'lsa — o'sha JPEG)
              + `keyboards.answer_letters_kb` (tugmalar, callback_data)
    Mini App  `journey_api._savol` bilan bir xil yuklama (bilet — soxta)

Chiqish:
    audit/fizika/bot_release/FIZIKA_MANUAL_QA_SAMPLE.csv
    data/local_release/qa_preview/<id>.png|jpg   (gitignore — binar)
    data/local_release/qa_preview/<id>.json      (Telegram + Mini App yuklamasi)

    python tools/kontent_audit/fizika_manual_qa.py
"""
from __future__ import annotations

import asyncio
import csv
import json
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

RC = Path("data/rebuild/fizika_bot_release_candidate.db")
PREVIEW = Path("data/local_release/qa_preview")
CHIQ = Path("audit/fizika/bot_release/FIZIKA_MANUAL_QA_SAMPLE.csv")
RASM_ILDIZ = Path("E:/soxb/testyangiloyiha")

TOIFALAR = [
    ("SIMPLE_MCQ", 20, "image_path IS NULL AND question_text NOT LIKE '%$%' AND options_json NOT LIKE '%$%' AND question_text NOT LIKE '%\%'",
     "Rasmsiz, formulasiz — Pillow kartasi, oddiy matn"),
    ("FORMULA", 20, "image_path IS NULL AND (question_text LIKE '%$%' OR options_json LIKE '%$%')",
     "Rasmsiz formulali — kartada √, kasr, daraja, indeks; Mini App KaTeX"),
    ("IMAGE", 20, "image_path IS NOT NULL",
     "Tayyor JPEG — savolga aynan tegishlimi, chizma kesilmaganmi, variantlar ko'rinadimi"),
    ("LONG", 10, "1=1", "Eng uzun savol matni — karta/rasm o'qiladimi"),
    ("EDGE_OPTIONS", 10, "(option_count=4 OR options_json LIKE '%(rasmda)%' OR "
                         "length(options_json) > 600)",
     "Chekka holat: 4 variant, «(rasmda)» joy tutar, juda uzun variant"),
]


def _tanla(c, shart: str, soni: int, band: set[int], uzun: bool = False) -> list[sqlite3.Row]:
    qator = c.execute(
        f"SELECT * FROM bot_activation_ready WHERE {shart} ORDER BY "
        + ("length(question_text) DESC, canonical_question_id" if uzun else "canonical_question_id")
    ).fetchall()
    qator = [r for r in qator if r["canonical_question_id"] not in band]
    if uzun or len(qator) <= soni:
        return qator[:soni]
    qadam = len(qator) / soni            # butun pool bo'ylab tekis tarqalgan namuna
    return [qator[int(i * qadam)] for i in range(soni)]


async def _preview(r) -> tuple[str, dict]:
    from bot.keyboards import answer_letters_kb
    from bot.services.kontent.latex_render import render_test_card_png_async

    v = json.loads(r["options_json"])
    qid = r["canonical_question_id"]
    rasm = str(RASM_ILDIZ / r["image_path"]) if r["image_path"] else None
    bayt = await render_test_card_png_async(r["question_text"], v, rasm=rasm)
    kengaytma = "jpg" if r["image_path"] else "png"
    yol = PREVIEW / f"{qid}.{kengaytma}"
    yol.write_bytes(bayt or b"")
    kb = answer_letters_kb(qid, v)
    yuk = {
        "telegram": {"usul": "sendPhoto", "caption": f"<b>{r['topic_code']}</b> — savol 1",
                     "reply_markup": [[{"text": b.text, "callback_data": b.callback_data}
                                       for b in q] for q in kb.inline_keyboard],
                     "rasm_manbasi": "tayyor JPEG" if r["image_path"] else "Pillow karta"},
        "miniapp": {"id": qid, "bilet": "<server yasaydi>", "matn": r["question_text"],
                    "variantlar": v,
                    "rasm": f"/api/savol-rasm/{qid}" if r["image_path"] else None},
    }
    (PREVIEW / f"{qid}.json").write_text(json.dumps(yuk, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
    return str(yol), yuk


async def main() -> int:
    PREVIEW.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(f"file:{RC.as_posix()}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    band: set[int] = set()
    qatorlar = []
    for toifa, soni, shart, nima in TOIFALAR:
        for r in _tanla(c, shart, soni, band, uzun=(toifa == "LONG")):
            band.add(r["canonical_question_id"])
            yol, _ = await _preview(r)
            qatorlar.append({
                "category": toifa, "canonical_question_id": r["canonical_question_id"],
                "topic_code": r["topic_code"], "option_count": r["option_count"],
                "has_image": int(bool(r["image_path"])), "question_len": len(r["question_text"]),
                "correct_option_id": r["correct_option_id"], "source_file": r["source_file"],
                "source_page": r["source_page"], "preview_image": yol,
                "preview_payload": str(PREVIEW / f"{r['canonical_question_id']}.json"),
                "what_to_check": nima, "QA_RESULT": "", "QA_COMMENT": "",
            })
    c.close()
    with open(CHIQ, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";", lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)
    from collections import Counter

    print(f"{len(qatorlar)} qator -> {CHIQ}", dict(Counter(q["category"] for q in qatorlar)))
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
