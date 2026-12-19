# -*- coding: utf-8 -*-
"""Fizika taksonomiyasi: fan + 22 mavzu + 134 qism mavzu.

Manba: `mavzularboyicha/fizika/Fizika_Milliy_Sertifikat_Mavzular
(misol turlari 1692).xlsx`, "Mavzular" varag'i.

Tuzilma matematika bilan bir xil:
    Bo'lim (topics.section) → Mavzu (topics) → Qism mavzu (subtopics)

Usul turlari alohida skriptda: `migrations/seed_physics_method_types.py`.

MUHIM: fizika `subtopics.source_id` va `method_types.source_id` qiymatlariga
`OFFSET` qo'shiladi. Bu ustunlar butun baza bo'ylab global va matematikada
1..230 / 1..2140 oralig'i band — offsetsiz to'qnashadi.

Ishga tushirish:
    venv/Scripts/python.exe -m migrations.seed_physics_full
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
XLSX = (ILDIZ / "mavzularboyicha" / "fizika" /
        "Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx")

FAN = {"code": "physics", "name_uz_lat": "Fizika",
       "name_uz_cyr": "Физика (Миллий Сертификат)", "icon": "⚛️", "order": 4}

# Fizika manba ID lariga qo'shiladigan siljish — matematika bilan to'qnashmasligi uchun.
OFFSET = 10000

RIM = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5,
       "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10}


def bolim_raqami(bolim: str) -> int:
    """'III. Elektr va magnetizm' → 3."""
    m = re.match(r"\s*([IVX]+)\s*\.", bolim or "")
    return RIM.get(m.group(1), 0) if m else 0


def varaq(xlsx: Path = XLSX) -> list[tuple[int, str, str, str]]:
    """Excel 'Mavzular' varag'i: (ID, Bo'lim, Mavzu, Qism mavzu)."""
    if not xlsx.exists():
        sys.exit(f"XATO: fayl topilmadi: {xlsx}")
    wb = openpyxl.load_workbook(xlsx, read_only=True)
    qatorlar = []
    for r in list(wb["Mavzular"].iter_rows(values_only=True))[1:]:
        if r[0] is None or not r[2]:
            continue
        qatorlar.append((int(r[0]), str(r[1] or "").strip(),
                         str(r[2]).strip(), str(r[3] or "").strip()))
    wb.close()
    return qatorlar


def _fan_id(db: sqlite3.Connection) -> int:
    bor = db.execute("SELECT id FROM subjects WHERE code=?", (FAN["code"],)).fetchone()
    if bor:
        db.execute('UPDATE subjects SET name_uz_lat=?, name_uz_cyr=?, icon=?, "order"=? '
                   "WHERE id=?", (FAN["name_uz_lat"], FAN["name_uz_cyr"],
                                  FAN["icon"], FAN["order"], bor[0]))
        return bor[0]
    # Kontent 2-fazada tayyor bo'ladi — shu paytgacha fan botda ko'rinmasin.
    cur = db.execute(
        'INSERT INTO subjects (code, name_uz_lat, name_uz_cyr, icon, "order", '
        "is_active, created_at) VALUES (?,?,?,?,?,0,datetime('now'))",
        (FAN["code"], FAN["name_uz_lat"], FAN["name_uz_cyr"], FAN["icon"], FAN["order"]))
    return cur.lastrowid


def seed(baza: Path | str = BAZA, xlsx: Path = XLSX) -> dict:
    """Fan, mavzular va qism mavzularni yozadi. Idempotent."""
    qatorlar = varaq(xlsx)
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        fan_id = _fan_id(db)

        # ── Mavzular: Excel'dagi ko'rinish tartibida, takrorlanmasdan ──
        mavzular: dict[str, dict] = {}
        for _, bolim, mavzu, _qism in qatorlar:
            if mavzu not in mavzular:
                mavzular[mavzu] = {"bolim": bolim, "tartib": len(mavzular) + 1}

        topic_id: dict[str, int] = {}
        for nom, meta in mavzular.items():
            sec = bolim_raqami(meta["bolim"])
            kod = "fz%02d_%03d" % (sec, meta["tartib"])
            bor = db.execute("SELECT id FROM topics WHERE code=?", (kod,)).fetchone()
            if bor:
                db.execute(
                    'UPDATE topics SET name_uz_lat=?, name_uz_cyr=?, subject_id=?, '
                    'section_no=?, section=?, "order"=?, target_goal=? WHERE id=?',
                    (nom, nom, fan_id, sec, meta["bolim"], meta["tartib"],
                     "sertifikat", bor["id"]))
                topic_id[nom] = bor["id"]
            else:
                cur = db.execute(
                    'INSERT INTO topics (code, name_uz_lat, name_uz_cyr, icon, "order", '
                    "target_goal, subject_id, section_no, section) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (kod, nom, nom, "⚛️", meta["tartib"], "sertifikat",
                     fan_id, sec, meta["bolim"]))
                topic_id[nom] = cur.lastrowid

        # ── Qism mavzular: source_id = OFFSET + Excel ID ──
        tartib_mavzuda: dict[int, int] = {}
        qism_qoshildi = qism_yangilandi = 0
        for xid, _bolim, mavzu, qism in qatorlar:
            if not qism:
                continue
            tid = topic_id[mavzu]
            tartib_mavzuda[tid] = tartib_mavzuda.get(tid, 0) + 1
            src = OFFSET + xid
            bor = db.execute("SELECT id FROM subtopics WHERE source_id=?",
                             (src,)).fetchone()
            if bor:
                db.execute('UPDATE subtopics SET topic_id=?, name=?, "order"=? WHERE id=?',
                           (tid, qism, tartib_mavzuda[tid], bor["id"]))
                qism_yangilandi += 1
            else:
                db.execute('INSERT INTO subtopics (topic_id, name, "order", source_id, '
                           "created_at) VALUES (?,?,?,?,datetime('now'))",
                           (tid, qism, tartib_mavzuda[tid], src))
                qism_qoshildi += 1

        db.commit()
        return {"fan_id": fan_id, "mavzu": len(topic_id),
                "qism_qoshildi": qism_qoshildi, "qism_yangilandi": qism_yangilandi}
    finally:
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description="Fizika mavzular taksonomiyasi")
    p.add_argument("--db", default=str(BAZA))
    a = p.parse_args()
    n = seed(a.db)
    print(f"Fan id: {n['fan_id']}, mavzular: {n['mavzu']}")
    print(f"Qism mavzular — qo'shildi: {n['qism_qoshildi']}, "
          f"yangilandi: {n['qism_yangilandi']}")


if __name__ == "__main__":
    main()
