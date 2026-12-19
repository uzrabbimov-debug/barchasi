# -*- coding: utf-8 -*-
"""Biologiya taksonomiyasini bazaga seed qiladi.

    Fan → Bo'lim → Mavzu → Qism mavzu → Mahorat (method_types)

Manba: `fanlar/biologiya/05_taksonomiya/taksonomiya*.json`.
Skript FAYLDAN o'qiydi va HECH NARSA TO'QIMAYDI: fayl bo'lmasa
u aynan shuni aytadi va to'xtaydi. Bo'lim/mavzu nomlarini o'zi
o'ylab topmaydi.

FAYL FORMATI

    [
      {
        "bolim": "Genetika",
        "bolim_no": 3,
        "mavzu": "Mendel qonunlari",
        "qism": "Monogibrid chatishtirish",
        "mahorat": "Genotip/fenotip nisbatini aniqlash",
        "competency": "genetik_masala",
        "is_calculation": true,
        "needs_image": false
      },
      ...
    ]

`competency` — `bot/models_oquv.py` dagi 17 turdan biri. Noto'g'ri
qiymat RAD qilinadi: yozuv xatosi bilan kiritilgan «genetika»
butun kompetensiya kesimini buzardi.

IDEMPOTENT. Mavjud yozuv qayta yaratilmaydi, faqat bo'sh
maydonlar to'ldiriladi. Mutaxassis qo'lda tahrirlagan nom
(`name_locked = 1`) qayta yozilmaydi.

    venv/Scripts/python.exe tools/biologiya/taksonomiya_seed.py         # quruq
    venv/Scripts/python.exe tools/biologiya/taksonomiya_seed.py --yoz
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from bot.models_oquv import KOMPETENSIYA_NOMI  # noqa: E402
from migrations._zaxira import BAZA, zaxira_ol  # noqa: E402

MANBA = ILDIZ / "fanlar" / "biologiya" / "05_taksonomiya"
FAN_KODI = "biology"


def _oqi() -> list[dict]:
    if not MANBA.exists():
        raise SystemExit(f"Papka yo'q: {MANBA}")
    fayllar = sorted(MANBA.glob("taksonomiya*.json"))
    if not fayllar:
        raise SystemExit(
            f"Taksonomiya fayli topilmadi: {MANBA.relative_to(ILDIZ)}/taksonomiya*.json\n"
            "Bu skript mavzu va mahorat nomlarini O'ZI TO'QIMAYDI — "
            "avval real manbadan tayyorlangan faylni shu papkaga qo'ying.")
    qatorlar: list[dict] = []
    for f in fayllar:
        data = json.loads(f.read_text(encoding="utf-8"))
        qatorlar += data if isinstance(data, list) else data.get("items", [])
    return qatorlar


def _tekshir(qatorlar: list[dict]) -> list[str]:
    xatolar = []
    for i, q in enumerate(qatorlar, 1):
        for maydon in ("bolim", "mavzu", "mahorat"):
            if not q.get(maydon):
                xatolar.append(f"{i}-qator: «{maydon}» bo'sh")
        k = q.get("competency")
        if k and k not in KOMPETENSIYA_NOMI:
            xatolar.append(
                f"{i}-qator: noma'lum competency «{k}» "
                f"(ruxsat etilgan: {', '.join(sorted(KOMPETENSIYA_NOMI))})")
    return xatolar


def seed(conn: sqlite3.Connection, qatorlar: list[dict]) -> dict[str, int]:
    fan_id = conn.execute(
        "select id from subjects where code = ?", (FAN_KODI,)).fetchone()
    if fan_id is None:
        raise SystemExit(f"Fan topilmadi: subjects.code = '{FAN_KODI}'")
    fan_id = fan_id[0]

    sanoq = {"mavzu": 0, "qism": 0, "mahorat": 0}
    bolim_no: dict[str, int] = {}
    mavzu_id: dict[tuple, int] = {}
    qism_id: dict[tuple, int] = {}

    for q in qatorlar:
        bolim = q["bolim"].strip()
        if bolim not in bolim_no:
            bolim_no[bolim] = int(q.get("bolim_no") or (len(bolim_no) + 1))
        no = bolim_no[bolim]

        # ── mavzu ──
        kalit = (bolim, q["mavzu"].strip())
        if kalit not in mavzu_id:
            row = conn.execute(
                "select id from topics where subject_id = ? and name_uz_lat = ?",
                (fan_id, kalit[1])).fetchone()
            if row:
                mavzu_id[kalit] = row[0]
            else:
                kod = f"bio_{no}_{len(mavzu_id) + 1}"
                cur = conn.execute(
                    'insert into topics (code, name_uz_lat, name_uz_cyr, '
                    '"order", subject_id, section_no, section, icon, target_goal) '
                    "values (?, ?, ?, ?, ?, ?, ?, '🧬', 'both')",
                    (kod, kalit[1], kalit[1], len(mavzu_id) + 1, fan_id, no, bolim))
                mavzu_id[kalit] = cur.lastrowid
                sanoq["mavzu"] += 1

        tid = mavzu_id[kalit]

        # ── qism mavzu ──
        qism_nomi = (q.get("qism") or q["mavzu"]).strip()
        qkalit = (tid, qism_nomi)
        if qkalit not in qism_id:
            row = conn.execute(
                "select id from subtopics where topic_id = ? and name = ?",
                (tid, qism_nomi)).fetchone()
            if row:
                qism_id[qkalit] = row[0]
            else:
                cur = conn.execute(
                    'insert into subtopics (topic_id, name, "order") values (?, ?, ?)',
                    (tid, qism_nomi, len(qism_id) + 1))
                qism_id[qkalit] = cur.lastrowid
                sanoq["qism"] += 1

        sid = qism_id[qkalit]

        # ── mahorat ──
        nom = q["mahorat"].strip()
        row = conn.execute(
            "select id, competency, name_locked from method_types "
            "where subtopic_id = ? and name = ?", (sid, nom)).fetchone()
        kompetensiya = q.get("competency")
        hisob = 1 if q.get("is_calculation") else 0
        rasm = 1 if q.get("needs_image") else 0

        if row is None:
            conn.execute(
                'insert into method_types (subtopic_id, topic_id, section_no, '
                'name, "order", competency, is_calculation, needs_image) '
                "values (?, ?, ?, ?, ?, ?, ?, ?)",
                (sid, tid, no, nom, 0, kompetensiya, hisob, rasm))
            sanoq["mahorat"] += 1
        elif kompetensiya and not row[1]:
            # Bo'sh maydonni to'ldiramiz, mavjudini USTIGA YOZMAYMIZ
            conn.execute(
                "update method_types set competency = ?, is_calculation = ?, "
                "needs_image = ? where id = ?",
                (kompetensiya, hisob, rasm, row[0]))

    return sanoq


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    qatorlar = _oqi()
    xatolar = _tekshir(qatorlar)
    if xatolar:
        print("TAKSONOMIYA RAD QILINDI:")
        print("\n".join(f"  {x}" for x in xatolar[:30]))
        return 2

    if a.yoz:
        print(f"Zaxira: {zaxira_ol(a.baza)}")

    conn = sqlite3.connect(a.baza)
    try:
        conn.execute("BEGIN")
        sanoq = seed(conn, qatorlar)
        if not a.yoz:
            conn.rollback()
            print("QURUQ YUGURISH — hech narsa yozilmadi\n")
        else:
            conn.commit()
        print(f"Manba qatorlari : {len(qatorlar)}")
        print(f"Yangi mavzu     : {sanoq['mavzu']}")
        print(f"Yangi qism mavzu: {sanoq['qism']}")
        print(f"Yangi mahorat   : {sanoq['mahorat']}")
        if not a.yoz:
            print("\nYozish uchun: --yoz")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
