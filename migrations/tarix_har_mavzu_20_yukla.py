# -*- coding: utf-8 -*-
"""«Har mavzu 20 test» to'plamini bazaga yozadi (6-sinf, 49 mavzu).

Nega bu manba alohida. Tarixdagi asosiy nuqson — test noto'g'ri darsga
bog'langani edi (foydalanuvchi: «judayam qo'pol xato»). Matn o'xshashligi
bo'yicha avtomatik bog'lash o'lchanganda 11 kitob bo'ylab atigi 54%
aniqlik bergan va shu sababli ISHLATILMAGAN. Bu docx da esa savollar
darsning O'Z NOMI ostida turadi: bog'lash uchun taxmin kerak emas, 49
sarlavhaning 49 tasi baza nomiga mos keldi (tekshirildi 06.09.2026).

Kalit ham shu yerda: har mavzu oxirida `JAVOB KALITI: 1-C 2-D ...`.
Kalit harfi variantlar orasida bo'lmasa, savol TASHLANADI — siljigan
kalit yolg'on javob demakdir.

Test qism mavzuga faqat `method_types` orqali bog'lanadi, shuning uchun
har mavzuning birinchi usul turi olinadi.

    python -m migrations.tarix_har_mavzu_20_yukla          # quruq
    python -m migrations.tarix_har_mavzu_20_yukla --yoz
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN_ID = 5
MANBA = "har-mavzu-20"
# Variantga keyingi savol matni qo'shilib ketgan bo'lsa — tashlanadi
# (`test_varaq.MAKS_VARIANT` bilan bir xil chegara).
MAKS_VARIANT = 180

# Serverda `python-docx` yo'q va faqat shu bitta migratsiya uchun
# bog'liqlik qo'shish ortiqcha. Shuning uchun docx lokalda bir marta
# o'qilib, tayyor JSON deploy bilan boradi; docx bo'lsa — undan.
TAYYOR = ILDIZ / "data" / "tarix_har_mavzu_20.json"


def _bloklar() -> list[dict]:
    if TAYYOR.exists():
        return json.loads(TAYYOR.read_text(encoding="utf-8"))
    import tarix_har_mavzu_20 as H                          # noqa: PLC0415
    return H.oqi()

PARAGRAF = re.compile(r"^\s*\d{1,2}(\s*[–—-]\s*\d{1,2})?\s*-?\s*§\s*\.?\s*")


def _norm(s: str) -> str:
    s = PARAGRAF.sub("", s)
    s = unicodedata.normalize("NFKD", s).lower().replace("‘", "'").replace("’", "'")
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    mavzular = {r[0]: (r[1], r[2]) for r in db.execute(
        'SELECT "order", id, name_uz_lat FROM topics '
        'WHERE subject_id=? AND section_no>0 AND "order"<=49', (FAN_ID,))}
    mavjud = {(r[0], r[1]) for r in db.execute(
        "SELECT topic_id, question_text FROM tests")}

    qoshildi = tashlandi = takror = 0
    for b in _bloklar():
        tid, dbnom = mavzular[b["tartib"]]
        if _norm(b["nom"])[:24] != _norm(dbnom)[:24]:
            print("XATO: %d-mavzu nomi mos emas\n  fayl: %s\n  baza: %s"
                  % (b["tartib"], b["nom"], dbnom))
            return 1
        usul = db.execute(
            "SELECT id FROM method_types WHERE topic_id=? ORDER BY id LIMIT 1",
            (tid,)).fetchone()
        if usul is None:
            print("XATO: %d-mavzuda (%d) usul turi yo'q" % (b["tartib"], tid))
            return 1
        usul_id = usul[0]

        mavzuda = 0
        for s in b["savollar"]:
            kalit = (s.get("answer_key") or "").strip().upper()
            v = s.get("variantlar") or {}
            if (not kalit or kalit not in v or len(v) < 4
                    or any(len(x) > MAKS_VARIANT for x in v.values())):
                tashlandi += 1
                continue
            matn = s["matn"].strip()
            if (tid, matn) in mavjud:
                takror += 1
                continue
            variantlar = json.dumps(
                [{"id": h, "text": v[h]} for h in sorted(v)],
                ensure_ascii=False)
            if a.yoz:
                db.execute(
                    # `explanation` NOT NULL — manba izoh bermaydi,
                    # bo'sh satr yoziladi (yolg'on izoh to'qilmaydi).
                    "INSERT INTO tests (topic_id, question_text, options, "
                    "correct_option_id, explanation, difficulty, source, "
                    "is_premium_only, is_published, is_ai_generated, "
                    "method_type_id, answer_kind, total_attempts, "
                    "correct_attempts, created_at)"
                    " VALUES (?,?,?,?,'',0.0,?,0,1,0,?,'mcq',0,0,"
                    "CURRENT_TIMESTAMP)",
                    (tid, matn, variantlar, kalit,
                     "%s:%d-%d" % (MANBA, b["tartib"], s["raqam"]), usul_id))
            mavjud.add((tid, matn))
            qoshildi += 1
            mavzuda += 1
        print("%2d. %-50s topic %4d  +%2d" % (b["tartib"], dbnom[:50], tid, mavzuda))

    if a.yoz:
        db.commit()
        print("\nYozildi: %d savol qo'shildi" % qoshildi)
    else:
        print("\nQuruq ishladi: %d savol qo'shilardi" % qoshildi)
    print("Tashlandi (kalit/variant nuqsoni): %d, takror: %d" % (tashlandi, takror))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
