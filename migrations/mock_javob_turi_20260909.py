# -*- coding: utf-8 -*-
"""MOCK: javob turi metadatasi, pauza va sinov urinishi.

NIMA QO'SHILADI (faqat QO'SHILADI — hech narsa o'chirilmaydi):

    mock_test_items
        answer_type          single_choice | integer | math_expression ...
        unit_required        birlik yozish SHARTMI (fizika)
        allowed_units        "m/s, km/h" — qabul qilinadigan birliklar
        numeric_tolerance    sonli javobdagi ruxsat etilgan chetlanish
        accepted_answers     bir savolning bir necha to'g'ri yozilishi
        normalization_rules  qo'shimcha normallashtirish izohi
        question_text        savol matni (rasm kartasi bo'lmagan mockda)
        options_json         variantlar matni

    mock_tests
        pause_allowed        pauza ruxsatimi (19-band: STRICT mockda yo'q)

    mock_attempts
        paused_seconds       pauzada turgan jami vaqt — taymer shuni ayiradi
        paused_at            hozir pauzadami (NULL = yo'q)
        is_preview           mutaxassisning sinov urinishi

NEGA `is_preview` USTUNI KERAK. Mutaxassis «o'quvchi kabi ko'rish»
rejimida mockni ochsa, uning urinishi reytingga, T-ballga va guruh
o'rtachasiga tushmasligi kerak (29-band). Urinishni umuman yozmaslik
mumkin emas edi: javob saqlash, taymer va davom ettirish — hammasi
`mock_attempts` ga tayanadi. Shuning uchun urinish YOZILADI, lekin
belgilanadi va statistikadan chetlab o'tiladi.

XAVFSIZLIK. Har ustun `PRAGMA table_info` bilan tekshiriladi va faqat
yo'q bo'lsa qo'shiladi — ko'chirma necha marta yugursa ham bir xil
natija beradi. Qatorlar soni oldin/keyin solishtiriladi: bitta qator
yo'qolsa tranzaksiya orqaga qaytariladi.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from migrations._zaxira import (BAZA, hisobot, qatorlar,  # noqa: E402
                                solishtir, zaxira_ol)

from bot.services.mock import javob_turi as jt  # noqa: E402

USTUNLAR = {
    "mock_test_items": (
        ("answer_type", "VARCHAR(24)"),
        ("unit_required", "INTEGER DEFAULT 0"),
        ("allowed_units", "TEXT"),
        ("numeric_tolerance", "REAL"),
        ("accepted_answers", "TEXT"),
        ("normalization_rules", "TEXT"),
        ("question_text", "TEXT"),
        ("options_json", "TEXT"),
    ),
    "mock_tests": (
        ("pause_allowed", "INTEGER DEFAULT 1"),
    ),
    "mock_attempts": (
        ("paused_seconds", "INTEGER DEFAULT 0"),
        ("paused_at", "DATETIME"),
        ("is_preview", "INTEGER DEFAULT 0"),
    ),
}


def _ustunlar(conn: sqlite3.Connection, jadval: str) -> set[str]:
    return {r[1] for r in conn.execute(f"PRAGMA table_info({jadval})")}


def _jadval_bormi(conn: sqlite3.Connection, jadval: str) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (jadval,)).fetchone() is not None


def _sxema(conn: sqlite3.Connection) -> list[str]:
    """Yo'q ustunlarni qo'shadi. Qaytaradi: qo'shilganlar ro'yxati."""
    qoshildi = []
    for jadval, ustunlar in USTUNLAR.items():
        if not _jadval_bormi(conn, jadval):
            # Jadvalning o'zi yo'q — mock moduli hali ishlatilmagan.
            # Uni BU YERDA yaratmaymiz: sxema `bot/mock_models.py` da va
            # `init_db()` uni o'zi quradi.
            continue
        bor = _ustunlar(conn, jadval)
        for nom, turi in ustunlar:
            if nom in bor:
                continue
            conn.execute(f"ALTER TABLE {jadval} ADD COLUMN {nom} {turi}")
            qoshildi.append(f"{jadval}.{nom}")
    return qoshildi


def _fan_kodlari(conn: sqlite3.Connection) -> dict[int, str]:
    if not _jadval_bormi(conn, "subjects"):
        return {}
    return {sid: kod for sid, kod in conn.execute(
        "SELECT id, code FROM subjects")}


def _turlarni_toldir(conn: sqlite3.Connection) -> int:
    """Bo'sh `answer_type` ni eski `test_kind` dan chiqarib yozadi.

    To'ldirilgan qatorga TEGILMAYDI: mutaxassis qo'lda o'zgartirgan
    tur ko'chirma qayta yugurganda yo'qolib ketmasin.
    """
    if not _jadval_bormi(conn, "mock_test_items"):
        return 0
    fanlar = _fan_kodlari(conn)
    qatorlar_ = conn.execute(
        "SELECT i.mock_id, i.slot_no, i.test_kind, m.subject_id "
        "FROM mock_test_items i "
        "LEFT JOIN mock_tests m ON m.id = i.mock_id "
        "WHERE i.answer_type IS NULL OR i.answer_type = ''").fetchall()

    n = 0
    for mock_id, slot, kind, subject_id in qatorlar_:
        turi = jt.taxmin(kind or "", fanlar.get(subject_id))
        conn.execute(
            "UPDATE mock_test_items SET answer_type=? "
            "WHERE mock_id=? AND slot_no=?", (turi, mock_id, slot))
        n += 1
    return n


def yur(baza: Path, yoz: bool, zaxirasiz: bool) -> int:
    if not Path(baza).exists():
        print(f"Baza topilmadi: {baza}")
        return 1

    if yoz and not zaxirasiz:
        print(f"+ zaxira  {zaxira_ol(baza)}")

    conn = sqlite3.connect(str(baza))
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        oldin = qatorlar(conn)
        conn.execute("BEGIN")

        qoshildi = _sxema(conn)
        toldirildi = _turlarni_toldir(conn)

        for nom in qoshildi:
            print(f"+ ustun  {nom}")
        print(f"+ tur    {toldirildi} ta qatorga answer_type yozildi")

        keyin = qatorlar(conn)
        yoqolgan = solishtir(oldin, keyin)
        if yoqolgan:
            conn.rollback()
            raise RuntimeError("QATOR YO'QOLDI:\n  " + "\n  ".join(yoqolgan))

        if yoz:
            conn.commit()
            print("\n" + hisobot(oldin, keyin))
            print("YOZILDI.")
        else:
            conn.rollback()
            print("\nSINOV rejimi — hech narsa yozilmadi (--yoz bilan yozadi).")
        return 0
    finally:
        conn.close()


def _konsol_utf8() -> None:
    """Windows konsoli cp1251 bo'lsa hisobot yiqitib yubormasin."""
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def main() -> int:
    _konsol_utf8()
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxirasiz", action="store_true")
    a = p.parse_args()
    return yur(Path(a.baza), a.yoz, a.zaxirasiz)


if __name__ == "__main__":
    sys.exit(main())
