# -*- coding: utf-8 -*-
"""Prerequisite grafini bazaga seed qiladi.

Manba: `fanlar/biologiya/05_taksonomiya/zanjir*.json`.

    [
      {"mahorat": "Gameta tuzish",
       "asos": "Meyoz bosqichlari",
       "importance": 5},
      ...
    ]

`importance` 1..5. Faqat 4 va 5 TO'SUVCHI asos hisoblanadi
(`zanjir.tayyormi`): agar har bir yumshoq bog'lanish to'sib
qo'ysa, o'quvchi hech qachon oldinga siljimasdi.

Mahorat nomlari `method_types.name` bilan AYNAN mos kelishi
kerak. Topilmagan nom RAD qilinadi va jimgina o'tkazib
yuborilmaydi: bu odatda taksonomiyadagi yozuv xatosi va uni
keyin topish qiyin.

SIKL YARATILMAYDI. `zanjir.bogla` mantiqi shu yerda ham
qo'llanadi: A → B bog'lanish qo'shilishidan oldin B ning
asoslari ichida A yo'qligi tekshiriladi.

    venv/Scripts/python.exe tools/biologiya/zanjir_seed.py         # quruq
    venv/Scripts/python.exe tools/biologiya/zanjir_seed.py --yoz
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

from migrations._zaxira import BAZA, zaxira_ol  # noqa: E402

MANBA = ILDIZ / "fanlar" / "biologiya" / "05_taksonomiya"
FAN_KODI = "biology"
MAKS_CHUQUR = 6


def _oqi() -> list[dict]:
    fayllar = sorted(MANBA.glob("zanjir*.json")) if MANBA.exists() else []
    if not fayllar:
        raise SystemExit(
            f"Zanjir fayli topilmadi: {MANBA.relative_to(ILDIZ)}/zanjir*.json\n"
            "Bu skript bog'liqlikni O'ZI O'YLAB TOPMAYDI — asos grafi "
            "mutaxassis tomonidan tuzilishi kerak.")
    qatorlar: list[dict] = []
    for f in fayllar:
        data = json.loads(f.read_text(encoding="utf-8"))
        qatorlar += data if isinstance(data, list) else data.get("items", [])
    return qatorlar


def _mahoratlar(conn: sqlite3.Connection) -> dict[str, int]:
    rows = conn.execute(
        "select mt.name, mt.id from method_types mt "
        "join topics t on t.id = mt.topic_id "
        "join subjects s on s.id = t.subject_id where s.code = ?",
        (FAN_KODI,)).fetchall()
    return {nom: mid for nom, mid in rows}


def _asoslari(conn: sqlite3.Connection, skill_id: int) -> set[int]:
    """Zanjirdagi hamma asos — sikl tekshiruvi uchun."""
    korilgan = {skill_id}
    qatlam = [skill_id]
    for _ in range(MAKS_CHUQUR):
        if not qatlam:
            break
        belgi = ",".join("?" * len(qatlam))
        rows = conn.execute(
            "select prerequisite_skill_id from skill_prerequisites "
            f"where skill_id in ({belgi})", qatlam).fetchall()
        keyingi = [r[0] for r in rows if r[0] not in korilgan]
        korilgan.update(keyingi)
        qatlam = keyingi
    korilgan.discard(skill_id)
    return korilgan


def seed(conn: sqlite3.Connection, qatorlar: list[dict]) -> tuple[int, list[str]]:
    nomlar = _mahoratlar(conn)
    if not nomlar:
        raise SystemExit(
            "Biologiyada mahorat yo'q. Avval taksonomiya_seed.py yugurtiring.")

    qoshildi, xatolar = 0, []
    for i, q in enumerate(qatorlar, 1):
        m, a = (q.get("mahorat") or "").strip(), (q.get("asos") or "").strip()
        if not m or not a:
            xatolar.append(f"{i}-qator: «mahorat» yoki «asos» bo'sh")
            continue
        if m not in nomlar:
            xatolar.append(f"{i}-qator: mahorat topilmadi — «{m}»")
            continue
        if a not in nomlar:
            xatolar.append(f"{i}-qator: asos topilmadi — «{a}»")
            continue

        mid, aid = nomlar[m], nomlar[a]
        if mid == aid:
            xatolar.append(f"{i}-qator: mahorat o'ziga asos qilingan — «{m}»")
            continue

        muhim = int(q.get("importance") or 3)
        if not 1 <= muhim <= 5:
            xatolar.append(f"{i}-qator: importance 1..5 bo'lishi kerak ({muhim})")
            continue

        bor = conn.execute(
            "select id from skill_prerequisites "
            "where skill_id = ? and prerequisite_skill_id = ?",
            (mid, aid)).fetchone()
        if bor:
            conn.execute("update skill_prerequisites set importance = ? where id = ?",
                         (muhim, bor[0]))
            continue

        if mid in _asoslari(conn, aid):
            xatolar.append(
                f"{i}-qator: SIKL — «{a}» allaqachon «{m}» ga tayanadi")
            continue

        conn.execute(
            "insert into skill_prerequisites (skill_id, prerequisite_skill_id, "
            "importance) values (?, ?, ?)", (mid, aid, muhim))
        qoshildi += 1

    return qoshildi, xatolar


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    qatorlar = _oqi()
    if a.yoz:
        print(f"Zaxira: {zaxira_ol(a.baza)}")

    conn = sqlite3.connect(a.baza)
    try:
        conn.execute("BEGIN")
        qoshildi, xatolar = seed(conn, qatorlar)
        if xatolar:
            conn.rollback()
            print("ZANJIR RAD QILINDI:")
            print("\n".join(f"  {x}" for x in xatolar[:30]))
            return 2
        if not a.yoz:
            conn.rollback()
            print("QURUQ YUGURISH — hech narsa yozilmadi")
        else:
            conn.commit()
        print(f"Manba qatorlari: {len(qatorlar)}")
        print(f"Yangi bog'lanish: {qoshildi}")
        if not a.yoz:
            print("\nYozish uchun: --yoz")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    raise SystemExit(main())
