# -*- coding: utf-8 -*-
"""PROMPT 5 — Learning intelligence. FAQAT QO'SHIMCHA ko'chirma (LOCAL/STAGING uchun tayyorlangan).

NIMA QILADI (hammasi `IF NOT EXISTS` / ustun bo'lmasa):
    jadvallar  learning_reviews, learning_reminders (+ indekslar)
    ustunlar   users.last_learning_at, users.reminder_opt_out,
               user_topic_progress.mastered_at, user_events.idempotency_key
    indeks     ux_user_events_idempotency (UNIQUE; NULL lar takrorlanadi)

DROP / DELETE yo'q. Mavjud jadvallarning MAVJUD ustunlari mazmuni xeshlanadi
(yangi ustun qo'shilgani xeshni buzmaydi) — birortasi o'zgarsa yoki qator
kamaysa tranzaksiya orqaga qaytariladi.

`--takror-bosqich` (ixtiyoriy, alohida qaror): 7→30→90 jadvali 3→7→30→90 ga
kengaygani uchun mavjud `takror_bosqichi > 0` qatorlarini bittaga suradi —
eski «7 kunlik tekshiruv kutilmoqda» (1) yangi sxemada 2 bo'ladi. `app_settings`
belgisi bor: ikkinchi marta surmaydi. Ishlatilmasa: eski qatorlar bitta
qo'shimcha 7 kunlik tekshiruv oladi (zararsiz).

    python migrations/learning_intelligence_20260917.py                        # quruq
    python migrations/learning_intelligence_20260917.py --yoz --baza X --zaxirasiz  # staging nusxa
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ))

from migrations._zaxira import BAZA, qatorlar, solishtir, zaxira_ol  # noqa: E402

YANGI = ("learning_reviews", "learning_reminders")
USTUNLAR = (
    ("users", "last_learning_at", "DATETIME"),
    ("users", "reminder_opt_out", "BOOLEAN DEFAULT 0"),
    ("user_topic_progress", "mastered_at", "DATETIME"),
    ("user_events", "idempotency_key", "VARCHAR(96)"),
)
INDEKSLAR = ("CREATE UNIQUE INDEX IF NOT EXISTS ux_user_events_idempotency "
             "ON user_events (idempotency_key)",)
BOSQICH_BELGI = "migr:takror_3kun_bosqich_surildi"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def ddl() -> list[str]:
    from sqlalchemy.dialects import sqlite as dialekt
    from sqlalchemy.schema import CreateIndex, CreateTable

    from bot.models_analitika import LearningReminder, LearningReview

    buyruqlar = []
    for model in (LearningReview, LearningReminder):
        jadval = model.__table__
        buyruqlar.append(str(CreateTable(jadval).compile(dialect=dialekt.dialect())).strip()
                         .replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1))
        for ix in sorted(jadval.indexes, key=lambda i: i.name):
            buyruqlar.append(str(CreateIndex(ix).compile(dialect=dialekt.dialect())).strip()
                             .replace("CREATE INDEX ", "CREATE INDEX IF NOT EXISTS ", 1)
                             .replace("CREATE UNIQUE INDEX ", "CREATE UNIQUE INDEX IF NOT EXISTS ", 1))
    return buyruqlar


def ustunlar(conn: sqlite3.Connection, jadval: str) -> list[str]:
    return [r[1] for r in conn.execute(f'pragma table_info("{jadval}")')]


def mazmun_xeshlari(conn: sqlite3.Connection, tuzilma: dict[str, list[str]]) -> dict[str, str]:
    """Faqat OLDINDAN bor ustunlar bo'yicha — qo'shilgan ustun xeshni o'zgartirmaydi."""
    natija = {}
    for nom, cols in tuzilma.items():
        x = hashlib.sha256()
        royxat = ", ".join(f'"{c}"' for c in cols)
        for qator in conn.execute(f'select {royxat} from "{nom}" order by rowid'):
            x.update(repr(qator).encode("utf-8", "surrogatepass"))
        natija[nom] = x.hexdigest()
    return natija


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxirasiz", action="store_true", help="FAQAT staging nusxa uchun")
    p.add_argument("--takror-bosqich", action="store_true")
    a = p.parse_args(argv)

    yol = Path(a.baza)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1
    conn = sqlite3.connect(yol)
    try:
        mavjud = [n for (n,) in conn.execute(
            "select name from sqlite_master where type='table' and name not like 'sqlite_%'")]
        kerak = [(t, c, tur) for t, c, tur in USTUNLAR if t in mavjud and c not in ustunlar(conn, t)]
        buyruqlar = ddl() + [f'ALTER TABLE "{t}" ADD COLUMN {c} {tur}' for t, c, tur in kerak]
        if "user_events" in mavjud:
            buyruqlar += list(INDEKSLAR)
        eski = [n for n in mavjud if n not in YANGI]
        tuzilma = {n: ustunlar(conn, n) for n in eski}
        hisob = {"baza": str(yol), "qoshiladigan_ustunlar": [f"{t}.{c}" for t, c, _ in kerak],
                 "bor_edi": [n for n in YANGI if n in mavjud]}
        if not a.yoz:
            print("QURUQ YUGURISH — baza o'zgarmaydi.\n")
            print(";\n\n".join(buyruqlar) + ";")
            print(json.dumps(hisob, ensure_ascii=False, indent=1))
            return 0
        if not a.zaxirasiz:
            hisob["zaxira"] = str(zaxira_ol(yol))

        oldin_qator = qatorlar(conn)
        oldin_mazmun = mazmun_xeshlari(conn, tuzilma)
        conn.execute("BEGIN")
        for b in buyruqlar:
            conn.execute(b)
        yoqolgan = solishtir({k: v for k, v in oldin_qator.items() if k in eski}, qatorlar(conn))
        ozgargan = [k for k, v in mazmun_xeshlari(conn, tuzilma).items() if v != oldin_mazmun[k]]
        if yoqolgan or ozgargan:
            conn.rollback()
            print("❌ BEKOR QILINDI (rollback):", json.dumps(
                {"yoqolgan": yoqolgan, "mazmun_ozgargan": ozgargan}, ensure_ascii=False))
            return 2
        if a.takror_bosqich:
            belgi = conn.execute("select value from app_settings where key=?", (BOSQICH_BELGI,)).fetchone()
            if belgi:
                hisob["takror_bosqich"] = f"allaqachon surilgan: {belgi[0]}"
            else:
                n = conn.execute("update user_topic_progress set takror_bosqichi = takror_bosqichi + 1 "
                                 "where takror_bosqichi > 0").rowcount
                conn.execute("insert into app_settings (key, value, updated_at) "
                             "values (?, datetime('now'), datetime('now'))", (BOSQICH_BELGI,))
                hisob["takror_bosqich"] = f"surildi: {n} qator"
        conn.commit()
        hisob["qatorlar_keyin"] = {n: qatorlar(conn).get(n, 0) for n in YANGI}
    finally:
        conn.close()
    print("✅ Yozildi.")
    print(json.dumps(hisob, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
