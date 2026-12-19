# -*- coding: utf-8 -*-
"""O'quvchi xabarlari navbati + yetim qatorni tozalash (22.09.2026).

NIMA QILADI

  1. Zaxira oladi (`data/ai_ustoz.db.bak_...`, WAL bilan izchil).
  2. Ko'chirmadan oldingi qator sanog'ini yozib oladi.
  3. BITTA tranzaksiyada:
        question_reports  — «⚠️ Savolda xato» va «💬 Fikr bildirish»
                            navbati (10-band). Ilgari bunday xabar
                            faqat Telegram xabari bo'lib ketardi va
                            hech qayerda saqlanmasdi.
  4. `user_topic_progress` dagi YETIM qatorni o'chiradi: `topic_id`
     mavjud bo'lmagan mavzuga ishora qiladi (`PRAGMA
     foreign_key_check` shuni topadi). Faqat 0 ta urinishi bo'lgan,
     ya'ni ma'lumot tashimaydigan qator o'chiriladi — urinishi bor
     qator TEGILMAYDI va hisobotda ko'rsatiladi.
  5. Qator sanog'ini qayta oladi va SOLISHTIRADI. Yetim qatordan
     boshqa birorta qator kamaysa — tranzaksiya orqaga qaytariladi.

IDEMPOTENT. Jadval `IF NOT EXISTS`, yetim qator esa ikkinchi marta
topilmaydi. Ikki marta yugurtirish natijasi bir xil.

    venv/Scripts/python.exe migrations/xabar_navbati_20260922.py         # quruq
    venv/Scripts/python.exe migrations/xabar_navbati_20260922.py --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from migrations._zaxira import (BAZA, qatorlar,  # noqa: E402
                                solishtir, zaxira_ol)

JADVAL = """
    CREATE TABLE IF NOT EXISTS question_reports (
        id          INTEGER PRIMARY KEY,
        kind        VARCHAR(8)  DEFAULT 'xato',
        test_id     INTEGER,
        user_id     INTEGER NOT NULL,
        subject_id  INTEGER,
        topic_id    INTEGER,
        reason      VARCHAR(64),
        comment     TEXT,
        status      VARCHAR(16) DEFAULT 'ochiq',
        handled_by  INTEGER,
        handled_at  DATETIME,
        created_at  DATETIME
    )
"""

INDEKSLAR = (
    "CREATE INDEX IF NOT EXISTS ix_qr_status  ON question_reports (status)",
    "CREATE INDEX IF NOT EXISTS ix_qr_test    ON question_reports (test_id)",
    "CREATE INDEX IF NOT EXISTS ix_qr_user    ON question_reports (user_id)",
    "CREATE INDEX IF NOT EXISTS ix_qr_subject ON question_reports (subject_id)",
    "CREATE INDEX IF NOT EXISTS ix_qr_topic   ON question_reports (topic_id)",
    "CREATE INDEX IF NOT EXISTS ix_qr_kind    ON question_reports (kind)",
    "CREATE INDEX IF NOT EXISTS ix_qr_created ON question_reports (created_at)",
)


def yetimlar(conn: sqlite3.Connection) -> list[tuple]:
    """`user_topic_progress` dagi mavjud bo'lmagan mavzuga ishoralar.

    Qaytaradi: (rowid, user_id, topic_id, total_attempts).
    """
    return list(conn.execute("""
        SELECT p.rowid, p.user_id, p.topic_id, COALESCE(p.total_attempts, 0)
        FROM user_topic_progress p
        LEFT JOIN topics t ON t.id = p.topic_id
        WHERE t.id IS NULL
    """))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true",
                   help="haqiqatan yozadi (aks holda quruq yugurish)")
    p.add_argument("--baza", default=str(BAZA))
    args = p.parse_args()

    baza = Path(args.baza)
    if not baza.exists():
        print(f"❌ Baza topilmadi: {baza}")
        return 1

    conn = sqlite3.connect(baza)
    conn.execute("PRAGMA foreign_keys = OFF")

    bor = {r[0] for r in conn.execute(
        "select name from sqlite_master where type='table'")}
    jadval_bor = "question_reports" in bor
    yetim = yetimlar(conn)
    bosh_yetim = [y for y in yetim if y[3] == 0]
    tolgan_yetim = [y for y in yetim if y[3] > 0]

    print("── HOLAT ──")
    print(f"  question_reports jadvali : {'BOR' if jadval_bor else 'YO‘Q'}")
    print(f"  yetim progress qatorlari : {len(yetim)}"
          f" (bo‘sh: {len(bosh_yetim)}, urinishi bor: {len(tolgan_yetim)})")
    for y in yetim:
        print(f"      rowid={y[0]} user={y[1]} topic={y[2]} urinish={y[3]}")
    if tolgan_yetim:
        print("  ⚠️ urinishi BOR yetim qator o‘chirilmaydi — qo‘lda ko‘rilsin")

    if not args.yoz:
        print("\nQURUQ YUGURISH — hech narsa yozilmadi. --yoz bilan qayta chaqiring.")
        conn.close()
        return 0

    nusxa = zaxira_ol(baza)
    print(f"\n🗄  Zaxira: {nusxa.name}")

    oldin = qatorlar(conn)
    try:
        conn.execute("BEGIN")
        conn.execute(JADVAL)
        for so in INDEKSLAR:
            conn.execute(so)
        for y in bosh_yetim:
            conn.execute("DELETE FROM user_topic_progress WHERE rowid = ?",
                         (y[0],))
        keyin = qatorlar(conn)
        # Yetim qatorlar ATAYLAB o'chirildi — sanoqni to'g'rilaymiz,
        # aks holda `solishtir` o'zimizning ishimizni xato deb ko'radi.
        kutilgan = dict(oldin)
        if bosh_yetim:
            kutilgan["user_topic_progress"] -= len(bosh_yetim)
        xatolar = solishtir(kutilgan, keyin)
        if xatolar:
            conn.execute("ROLLBACK")
            print("❌ Qator yo‘qoldi — orqaga qaytarildi:")
            for x in xatolar:
                print("   ", x)
            return 1
        conn.execute("COMMIT")
    except Exception as x:
        conn.execute("ROLLBACK")
        print(f"❌ Ko‘chirma bajarilmadi: {x}")
        return 1

    # Tekshiruv: jadval BOR va ichiga yozish mumkin; FK toza.
    conn.execute("PRAGMA foreign_keys = ON")
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    quick = conn.execute("PRAGMA quick_check").fetchone()[0]
    print(f"\n✅ question_reports yaratildi, {len(bosh_yetim)} yetim qator o‘chirildi")
    print(f"   quick_check        : {quick}")
    print(f"   foreign_key_check  : {len(fk)} ta buzilish")
    for r in fk[:5]:
        print("     ", r)
    conn.close()
    return 0 if quick == "ok" and not fk else 1


if __name__ == "__main__":
    raise SystemExit(main())
