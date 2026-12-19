# -*- coding: utf-8 -*-
"""Fizika 1-qism mavzudan xato o'chirilgan import savollarini tiklaydi.

SABAB: `tools/materials/andoza/fizika_qism1_bazaga_qosh.py` ning tozalash
bosqichi qism mavzu bo'yicha KENG qidirgan va o'z ro'yxatida yo'q har
qanday savolni o'chirgan -- shu jumladan ommaviy import qilinganlarni ham.
Skript qayta ishga tushirilganda 97 ta import savoli yo'qolgan.

Tozalash bosqichi endi `dedup_key LIKE 'fz267-q<N>-%'` bilan chegaralangan
(qism 1-6 skriptlarining hammasida), shuning uchun bu takrorlanmaydi.

Bu migratsiya zaxiradan faqat YETISHMAYOTGAN qatorlarni qaytaradi:
  - `fz267-q%` prefiksli (skript yozgan) qatorlarga tegilmaydi;
  - `dedup_key` bo'yicha allaqachon bor qatorlar o'tkazib yuboriladi;
  - `method_type_id` zaxiradagi (qism mavzu, usul tartibi) juftligi
    orqali joriy bazaga qayta bog'lanadi -- id lar mos kelmasligi mumkin.

Ishlatish:
    venv/Scripts/python.exe migrations/fizika_qism1_savollarni_tiklash.py
    venv/Scripts/python.exe migrations/fizika_qism1_savollarni_tiklash.py --quruq
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
ZAXIRA = ILDIZ / "data" / "backup" / "ai_ustoz-2026-08-17-kalit2-oldidan.db"

QISMLAR = range(10001, 10007)
SKRIPT_PREFIKS = "fz267-q"


def _usul_xaritasi(db: sqlite3.Connection) -> dict[tuple[int, int], int]:
    """(qism mavzu source_id, usul tartibi) -> method_types.id."""
    band = ",".join(str(x) for x in QISMLAR)
    return {(r["src"], r["o"]): r["id"] for r in db.execute(
        'SELECT m.id, m."order" o, s.source_id src FROM method_types m '
        "JOIN subtopics s ON s.id=m.subtopic_id "
        "WHERE s.source_id IN (%s)" % band)}


def tikla(baza: Path | str = BAZA, zaxira: Path | str = ZAXIRA,
          quruq: bool = False) -> dict:
    zaxira = Path(zaxira)
    if not zaxira.exists():
        raise SystemExit("XATO: zaxira topilmadi: %s" % zaxira)

    z = sqlite3.connect("file:%s?mode=ro" % zaxira, uri=True)
    z.row_factory = sqlite3.Row
    db = sqlite3.connect(baza)
    db.row_factory = sqlite3.Row
    try:
        zx, cx = _usul_xaritasi(z), _usul_xaritasi(db)
        teskari = {v: k for k, v in zx.items()}
        bor = {r[0] for r in db.execute(
            "SELECT dedup_key FROM question_bank_v2 WHERE dedup_key IS NOT NULL")}

        ustunlar = [r[1] for r in db.execute("PRAGMA table_info(question_bank_v2)")
                    if r[1] != "id"]
        band = ",".join(str(x) for x in QISMLAR)
        nomzodlar = z.execute(
            "SELECT q.* FROM question_bank_v2 q "
            "JOIN method_types m ON m.id=q.method_type_id "
            "JOIN subtopics s ON s.id=m.subtopic_id "
            "WHERE s.source_id IN (%s)" % band).fetchall()

        tiklandi, otkazildi, bogsiz = 0, 0, 0
        for r in nomzodlar:
            kalit = r["dedup_key"] or ""
            if kalit.startswith(SKRIPT_PREFIKS):
                otkazildi += 1
                continue                      # skript o'zi qayta yozadi
            if kalit and kalit in bor:
                otkazildi += 1
                continue                      # allaqachon bor
            joy = teskari.get(r["method_type_id"])
            yangi_mid = cx.get(joy) if joy else None
            if yangi_mid is None:
                bogsiz += 1
                continue                      # usul joriy taksonomiyada yo'q
            qiymatlar = [yangi_mid if u == "method_type_id" else r[u]
                         for u in ustunlar]
            if not quruq:
                db.execute(
                    "INSERT INTO question_bank_v2 (%s) VALUES (%s)"
                    % (",".join(ustunlar), ",".join("?" * len(ustunlar))),
                    qiymatlar)
            tiklandi += 1

        if not quruq:
            db.commit()
        return {"tiklandi": tiklandi, "otkazildi": otkazildi,
                "bogsiz": bogsiz, "nomzod": len(nomzodlar)}
    finally:
        z.close()
        db.close()


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxira", default=str(ZAXIRA))
    p.add_argument("--quruq", action="store_true",
                   help="hech narsa yozilmaydi, faqat sanoq ko'rsatiladi")
    a = p.parse_args()
    n = tikla(a.baza, a.zaxira, a.quruq)
    print("Tiklandi: %(tiklandi)d, o'tkazildi: %(otkazildi)d, "
          "usuli topilmadi: %(bogsiz)d (nomzod %(nomzod)d)" % n)


if __name__ == "__main__":
    main()
