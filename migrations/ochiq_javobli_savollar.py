# -*- coding: utf-8 -*-
"""Variantsiz savollarni `answer_kind='ochiq'` deb belgilash.

MUAMMO. IDC Geometriya kitobidan import qilingan savollarning bir qismi
variantsiz: `options_json` bo'sh, lekin javob kaliti bor (`$AC=20$`).
Ular sukut bo'yicha `answer_kind='mcq'` bo'lib qolgan. Natijada:

  • `tools/qbank/gates.py` → `_gate_options_present` ularni «variantlar
    yo'q» deb buzuq hisoblaydi (darvoza haqiqatan ham to'g'ri ishlayapti —
    xato ma'lumotda);
  • botga eksport qilinsa, o'quvchiga A/B/C/D tugmalari ko'rsatiladi va
    bosadigan hech narsa bo'lmaydi.

YECHIM. Bunday qatorlar `answer_kind='ochiq'` deb belgilanadi. Darvoza
ochiq javobli savoldan variant talab qilmaydi (faqat javob kaliti bo'sh
bo'lmasligini tekshiradi), bot esa bunday savolga **matematik
klaviatura** ochadi.

SHART. Faqat javob kaliti BO'SH EMAS bo'lgan qatorlar o'zgartiriladi.
Kaliti ham, varianti ham yo'q savol — bu ochiq savol emas, bu **buzuq**
savol; u `mcq` bo'lib qoladi va darvoza uni to'g'ri ushlab turaveradi.

Idempotent: allaqachon `'ochiq'` bo'lganlar qayta yozilmaydi.
Savol mazmuniga (`latex_body`, `stem_text`, `answer_key`) TEGILMAYDI.

Ishlatish:
    python migrations/ochiq_javobli_savollar.py            # quruq yurish
    python migrations/ochiq_javobli_savollar.py --apply
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
QAYTARISH = Path(__file__).resolve().parent / "ochiq_javobli_qaytarish.json"

# Variantsiz = `options_json` yo'q, bo'sh satr yoki bo'sh JSON ro'yxat.
VARIANTSIZ = ("(options_json IS NULL OR TRIM(options_json) = '' "
              "OR TRIM(options_json) = '[]' OR TRIM(options_json) = '{}')")
KALIT_BOR = "(answer_key IS NOT NULL AND TRIM(answer_key) != '')"


def _ustun_bormi(conn: sqlite3.Connection) -> bool:
    return "answer_kind" in {r[1] for r in
                             conn.execute("PRAGMA table_info(question_bank_v2)")}


def bajar(yoz: bool = False, baza: Path | None = None) -> dict:
    """Qaytaradi: nechta qator o'zgardi va nechtasi buzuq bo'lib qoldi."""
    yol = Path(baza) if baza else BAZA
    conn = sqlite3.connect(yol)
    conn.row_factory = sqlite3.Row
    try:
        if not _jadval_bormi(conn):
            return {"xato": "question_bank_v2 jadvali bu bazada yo'q. "
                            "Bu migratsiya savol TAYYORLASH bankasi uchun; "
                            "server bazasida (faqat `tests`) kerak emas."}
        if not _ustun_bormi(conn):
            return {"xato": "answer_kind ustuni yo'q — avval "
                            "migrations/fizika_mock_schema.py --apply"}

        nomzod = conn.execute(
            f"SELECT count(*) FROM question_bank_v2 "
            f"WHERE {VARIANTSIZ} AND {KALIT_BOR} "
            f"AND (answer_kind IS NULL OR answer_kind != 'ochiq')"
        ).fetchone()[0]

        # Kaliti ham yo'q — bular ochiq savol EMAS, buzuq savol.
        buzuq = [dict(r) for r in conn.execute(
            f"SELECT id, source_pdf, source_page, source_number "
            f"FROM question_bank_v2 WHERE {VARIANTSIZ} AND NOT {KALIT_BOR} "
            f"LIMIT 20")]
        buzuq_soni = conn.execute(
            f"SELECT count(*) FROM question_bank_v2 "
            f"WHERE {VARIANTSIZ} AND NOT {KALIT_BOR}").fetchone()[0]

        if yoz and nomzod:
            # Qaytarish ro'yxati — BUTUN BAZA NUSXASI O'RNIGA.
            # Diskda 965 MB bo'sh joy qolgan (403 GB dan), baza esa
            # 112 MB. Bu migratsiya bitta ustunni o'zgartiradi, shuning
            # uchun tegilgan `id` lar ro'yxati yetarli: `--qaytar` uni
            # o'qib, aynan o'sha qatorlarni `mcq` ga qaytaradi.
            idlar = [r[0] for r in conn.execute(
                f"SELECT id FROM question_bank_v2 "
                f"WHERE {VARIANTSIZ} AND {KALIT_BOR} "
                f"AND (answer_kind IS NULL OR answer_kind != 'ochiq')")]
            QAYTARISH.write_text(json.dumps(idlar), encoding="utf-8")

            conn.execute(
                f"UPDATE question_bank_v2 SET answer_kind = 'ochiq' "
                f"WHERE {VARIANTSIZ} AND {KALIT_BOR} "
                f"AND (answer_kind IS NULL OR answer_kind != 'ochiq')")
            conn.commit()

        # classify_level — usul biriktirilgan bo'lsa 'method' bo'lishi
        # shart. Geometriya importi topic/subtopic/method_type ni ham,
        # classify_reason ni ham yozgan, lekin bu YORLIQNI yozmagan.
        # Bu yangi ma'lumot o'ylab topish emas: yorliq allaqachon bor
        # `method_type_id` dan kelib chiqadi.
        daraja_nomzod = conn.execute(
            "SELECT count(*) FROM question_bank_v2 "
            "WHERE (classify_level IS NULL OR classify_level = '') "
            "AND method_type_id IS NOT NULL").fetchone()[0]
        if yoz and daraja_nomzod:
            conn.execute(
                "UPDATE question_bank_v2 SET classify_level = 'method' "
                "WHERE (classify_level IS NULL OR classify_level = '') "
                "AND method_type_id IS NOT NULL")
            conn.commit()

        taqsimot = dict(conn.execute(
            "SELECT answer_kind, count(*) FROM question_bank_v2 "
            "GROUP BY answer_kind").fetchall())
        return {"belgilandi": nomzod if yoz else 0,
                "nomzod": nomzod,
                "daraja_nomzod": daraja_nomzod,
                "kalitsiz_buzuq": buzuq_soni,
                "buzuq_namuna": buzuq[:5],
                "taqsimot": taqsimot}
    finally:
        conn.close()


def _jadval_bormi(conn: sqlite3.Connection) -> bool:
    """`question_bank_v2` shu bazada bormi.

    Serverda YO'Q: u yerga faqat bot bankasi (`tests`) ko'chiriladi,
    savol tayyorlash bankasi esa lokalda qoladi. Tekshiruvsiz skript
    `no such table` bilan yiqilardi (02.09.2026 da serverda kuzatildi).
    """
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' "
        "AND name='question_bank_v2'").fetchone() is not None


def qaytar(baza: Path | None = None) -> int:
    """Oxirgi `--apply` ni bekor qiladi (tegilgan id lar ro'yxati bo'yicha)."""
    if not QAYTARISH.exists():
        print("Qaytarish ro'yxati yo'q — bekor qiladigan narsa topilmadi.")
        return 1
    idlar = json.loads(QAYTARISH.read_text(encoding="utf-8"))
    conn = sqlite3.connect(Path(baza) if baza else BAZA)
    try:
        if not _jadval_bormi(conn):
            print("question_bank_v2 jadvali bu bazada yo'q — "
                  "qaytaradigan narsa yo'q (bu server bazasi bo'lsa, "
                  "migratsiya bu yerda umuman kerak emas).")
            return 0
        conn.executemany(
            "UPDATE question_bank_v2 SET answer_kind='mcq' WHERE id=?",
            [(i,) for i in idlar])
        conn.commit()
    finally:
        conn.close()
    print(f"{len(idlar)} qator 'mcq' ga qaytarildi.")
    return 0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--apply", action="store_true", help="o'zgarishni yozadi")
    p.add_argument("--qaytar", action="store_true",
                   help="oxirgi --apply ni bekor qiladi")
    p.add_argument("--baza", default=None)
    a = p.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    if a.qaytar:
        return qaytar(a.baza)

    n = bajar(yoz=a.apply, baza=a.baza)
    if "xato" in n:
        print("XATO:", n["xato"])
        return 1

    print("Quruq yurish (yozilmadi)" if not a.apply else "Yozildi")
    print(f"  ochiq deb belgilanadigan : {n['nomzod']}")
    print(f"  classify_level='method'  : {n['daraja_nomzod']}")
    print(f"  kaliti ham yo'q (buzuq)  : {n['kalitsiz_buzuq']}")
    for q in n["buzuq_namuna"]:
        print(f"      id={q['id']} {q['source_pdf']} "
              f"b{q['source_page']} #{q['source_number']}")
    print(f"  answer_kind taqsimoti    : {n['taqsimot']}")
    if not a.apply and (n["nomzod"] or n["daraja_nomzod"]):
        print("\nYozish uchun: --apply")
    return 0


if __name__ == "__main__":
    sys.exit(main())
