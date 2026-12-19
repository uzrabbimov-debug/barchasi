# -*- coding: utf-8 -*-
"""Har darslikni rasmiy taksonomiyaning MAVZULARIGA bog'laydi.

NEGA KERAK. So'z mosligi biriktirish uchun yaramaydi — o'lchandi
(2026-08-26): savol matni bo'yicha 68 %, dars sarlavhasi bo'yicha 71 %
holatda eng yaxshi nomzodda 0-1 ta so'z mos keladi. «AKKADNING
YUKSALISHI» sarlavhasi «Qadimgi Yunonistonning yuksalishi» ga tushib
qoladi, chunki yagona umumiy so'z — «yuksalishi».

Lekin ikkala tomon ham XRONOLOGIK: rasmiy taksonomiya davrlar bo'yicha
tuzilgan (1.1 Qadimgi Sharq -> 1.26 Mustaqillik davri), darsliklar ham
sinf bo'yicha davrga bo'lingan. Shuning uchun kitobning O'ZI eng
ishonchli signal: 6-sinf «Qadimgi dunyo tarixi» dagi savol 1917-yilgi
inqilobga tegishli BO'LA OLMAYDI.

Bu jadval 426 qism mavzuni har kitob uchun ~20-60 tagacha qisqartiradi.
Yakuniy tanlov baribir odam/agent zimmasida — jadval faqat NOMZOD
doirasini beradi va aniq XATO variantlarni kesadi.

Mavzu kodlari `topics.name_uz_lat` boshidagi raqam bilan beriladi
(«1.1», «2.3») — `topic_id` emas, chunki id baza ko'chirilganda
o'zgarishi mumkin, kod esa rasmiy hujjatdan keladi.
"""
from __future__ import annotations

import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN_ID = 5

# kitob nomining bo'lagi -> rasmiy mavzu kodlari
KITOB_MAVZULARI: list[tuple[str, tuple[str, ...]]] = [
    # 6-sinf: qadimgi dunyo (Sharq, Yunoniston-Rim, O'rta Osiyo) +
    # ibtidoiy jamoa madaniyati.
    ("6-sinf", ("1.1", "1.2", "1.3", "2.1", "3.1", "3.2")),
    # 7-sinf Jahon: ilk va rivojlangan o'rta asrlar Yevropa/Osiyo.
    ("7-sinf Jahon", ("1.8", "1.9", "1.10", "1.11", "2.2", "2.4", "3.5")),
    # 7-sinf O'zbekiston: ilk o'rta asrlar - temuriylar.
    ("7-sinf O'zbekiston", ("1.4", "1.5", "1.6", "1.7", "2.2", "2.3",
                            "3.3", "3.4")),
    # 8-sinf Jahon: XV asr oxiri - XIX asr o'rtasi (yangi davr).
    ("8-Jahon", ("1.12", "1.16", "1.17", "1.18", "1.19", "2.5", "2.6", "3.7")),
    # 8-sinf O'zbekiston: temuriylardan keyingi davr, xonliklar.
    ("8 uzb", ("1.6", "1.7", "1.12", "1.13", "1.14", "2.3", "2.5",
               "3.3", "3.4", "3.6")),
    # 9-sinf Jahon: XIX asr oxiri - XX asr boshi.
    ("9-sinf jahon", ("1.20", "1.21", "2.7", "2.8", "3.8", "3.9")),
    # 9-sinf O'zbekiston: xonliklar oxiri, mustamlaka davri.
    ("9-O", ("1.13", "1.14", "1.15", "1.21", "2.8", "3.6")),
    # 10-sinf Jahon: eng yangi tarix 1918-1991.
    ("10-Jahon", ("1.23", "1.24", "2.10", "2.11", "3.11")),
    # 10-sinf O'zbekiston: 1917-1991.
    ("10-O", ("1.22", "2.9", "3.10")),
    # 11-sinf: 1991 dan keyingi davr.
    # `yangikitob/` dagi ikkala 11-sinf darsligi SKAN (0 savol berdi),
    # shuning uchun ular ESKI nashrdan olinadi. Fayl nomlari boshqacha
    # («11-sinf 11-Sinf ...»), ikkala shakl ham ro'yxatda.
    ("11-SINF O'ZBEKISTON", ("1.25", "1.26", "2.12", "2.13", "3.11", "3.12")),
    ("11-Sinf O‘zbekiston", ("1.25", "1.26", "2.12", "2.13", "3.11", "3.12")),
    ("11-sinf Jahon", ("1.24", "1.25", "2.11", "2.12", "3.11")),
    ("11-Sinf Jahon", ("1.24", "1.25", "2.11", "2.12", "3.11")),
]

KOD = re.compile(r"^\s*(\d+\.\d+)")


def kitob_kodlari(kitob: str) -> tuple[str, ...]:
    for bolak, kodlar in KITOB_MAVZULARI:
        if bolak.lower() in kitob.lower():
            return kodlar
    return ()


def nomzod_qismlar(kitob: str) -> list[dict]:
    """Kitobga mos MAVZULARDAGI barcha qism mavzular."""
    kodlar = set(kitob_kodlari(kitob))
    if not kodlar:
        return []
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    natija = []
    for r in db.execute(
        """SELECT st.id AS qism_id, st.name AS qism, t.id AS mavzu_id,
                  t.name_uz_lat AS mavzu, t.section AS bolim
             FROM subtopics st JOIN topics t ON t.id = st.topic_id
            WHERE t.subject_id = ? ORDER BY t.id, st."order", st.id""",
            (FAN_ID,)):
        m = KOD.match(r["mavzu"] or "")
        if m and m.group(1) in kodlar:
            natija.append(dict(r))
    db.close()
    return natija


def main() -> int:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("kitob", help="kitob nomi yoki bo'lagi")
    a = p.parse_args()

    kodlar = kitob_kodlari(a.kitob)
    if not kodlar:
        print("Bu kitob uchun mavzu doirasi belgilanmagan:", a.kitob)
        return 1
    print("MAVZU DOIRASI:", ", ".join(kodlar))
    oxirgi = None
    for q in nomzod_qismlar(a.kitob):
        if q["mavzu"] != oxirgi:
            oxirgi = q["mavzu"]
            print("\n  [%s] %s" % (q["bolim"], q["mavzu"]))
        print("      %-6d %s" % (q["qism_id"], q["qism"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
