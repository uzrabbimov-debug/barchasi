# -*- coding: utf-8 -*-
"""Asosiy jadvallarga yangi ustunlarni qo'shadi (idempotent).

    venv/Scripts/python.exe -m migrations.ustun_qosh

`init_db` faqat YO'Q jadvalni yaratadi; mavjud jadvalga ustun qo'shmaydi.
Shuning uchun modelga yangi maydon qo'shilganda serverdagi baza eskiligicha
qoladi va bot «no such column» bilan yiqiladi. Bu skript ana shu farqni
yopadi va har yangilanishda ishlaydi.
"""
from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# jadval -> {ustun: SQL turi}
USTUNLAR: dict[str, dict[str, str]] = {
    # Yechim ko'rib belgilangan javob: foizga va XP ga qo'shilmaydi
    "test_attempts": {"solution_used": "BOOLEAN NOT NULL DEFAULT 0"},
    # Video admin qaysi fanga biriktirilgani + obuna qaysi fanga ochilgani
    "users": {"role_subject_id": "INTEGER",
              "premium_subject_id": "INTEGER",
              "fan_tanlandi": "BOOLEAN NOT NULL DEFAULT 0"},
    # O'qituvchi tekshiruvi (qachon va kim ko'rgani) + ochiq (yozma javobli) savol maydonlari.
    # `answer_kind='ochiq'` bo'lsa o'quvchi javobni matn qilib yozadi;
    # kalit `open_answer` da turadi, chunki `correct_option_id` bor-yo'g'i
    # 2 belgi va javob matnini sig'dira olmaydi.
    "tests": {"reviewed_at": "DATETIME", "reviewed_by": "INTEGER",
              "answer_kind": "TEXT NOT NULL DEFAULT 'mcq'",
              "open_answer": "TEXT"},
    # Qism-mavzu nazariyasi — bir marta yozilib keshlanadi
    "subtopics": {"description": "TEXT"},
}


def _baza() -> Path:
    from bot.config import settings

    return Path(settings.DATABASE_URL.split("///")[-1])


def main() -> None:
    yol = _baza()
    if not yol.exists():
        print(f"  ! Baza topilmadi: {yol} — o'tkazildi")
        return

    db = sqlite3.connect(yol)
    qoshildi = bor = 0

    for jadval, ustunlar in USTUNLAR.items():
        mavjud = {r[1] for r in db.execute(f"PRAGMA table_info({jadval})")}
        if not mavjud:
            print(f"  ! {jadval} jadvali yo'q — o'tkazildi")
            continue
        for ustun, turi in ustunlar.items():
            if ustun in mavjud:
                bor += 1
                continue
            db.execute(f"ALTER TABLE {jadval} ADD COLUMN {ustun} {turi}")
            print(f"  ✅ {jadval}.{ustun} qo'shildi")
            qoshildi += 1

    db.commit()
    print(f"Ustunlar: {qoshildi} qo'shildi · {bor} avvaldan bor")


if __name__ == "__main__":
    main()
