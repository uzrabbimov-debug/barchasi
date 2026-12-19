# -*- coding: utf-8 -*-
"""O'quv dvigateli 2.0 — o'lchov urinishi, kunlik kvota, ketma-ket qulf.

FAQAT QO'SHIMCHA. Hech bir jadval yoki ustun O'CHIRILMAYDI, mavjud
qatorlar o'zgartirilmaydi.

NIMA QILADI

    jadvallar  topic_attempts, daily_subject_usage,
               subscription_events (obuna tarixi) (+ indekslar)
    ustun      test_attempts.topic_attempt_id (NULL bo'lishi SHART —
               mavjud qatorlarda qiymat yo'q; NOT NULL ustun qo'shish
               migratsiyani jimgina qaytarib yuborardi)
    indeks     ux_test_attempts_urinish (QISMAN UNIQUE: bitta urinishda
               bitta savolga bitta javob; eski NULL qatorlarga tegmaydi)
    belgi      progressiya_qulfi_boshlandi — ketma-ket qulf SURATI

QULF SURATI NEGA KERAK. Qulf bugun joriy etilsa, ilgari erkin yurgan
o'quvchi ertaga o'z mavzusini yopiq ko'radi. Shu belgidan OLDIN
urinish bo'lgan mavzu ochiq qoladi (`oquv/progressiya.py`). Belgi
qotib qolgan vaqt: keyin yozilgan urinish qulfni ochmaydi — aks
holda o'quvchi yopiq mavzuda bitta savol ishlab, uni abadiy ochib
olardi (reviewer C1).

QAYTARISH (`--qaytar`) faqat MIGRATSIYA O'ZI YARATGAN narsani oladi:
ikkita yangi jadval, ikkita indeks va belgi. `topic_attempt_id`
ustuni QOLADI (SQLite'da ustun tashlash xavfli va u NULL bo'lgani
uchun hech kimga xalaqit bermaydi) — bu hisobotda aniq yoziladi.
Qaytargandan keyin `app_settings` ga `sxema_rollback_kutilmoqda`
yoziladi va `init_db` jadvallarni O'ZBOSHIMCHALIK bilan tiklamaydi.

    python migrations/oquv_dvigatel_2_20260918.py                      # quruq
    python migrations/oquv_dvigatel_2_20260918.py --yoz --baza X       # yozadi
    python migrations/oquv_dvigatel_2_20260918.py --qaytar --baza X
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ))

from migrations._zaxira import BAZA, qatorlar, solishtir, zaxira_ol  # noqa: E402

YANGI_JADVALLAR = ("topic_attempts", "daily_subject_usage",
                   "subscription_events")
USTUNLAR = (("test_attempts", "topic_attempt_id", "INTEGER"),
            # Kontent moderatsiyasi (61-band). Hammasi NULL bilan
            # qo'shiladi: mavjud darslar TASDIQLANGAN deb o'qiladi
            # va efirdan tushmaydi.
            ("lessons", "moderatsiya", "VARCHAR(12)"),
            ("lessons", "moderator_id", "BIGINT"),
            ("lessons", "moderatsiya_izoh", "TEXT"),
            ("lessons", "moderatsiya_vaqti", "DATETIME"))
INDEKSLAR = (
    "CREATE INDEX IF NOT EXISTS ix_test_attempts_urinish "
    "ON test_attempts (topic_attempt_id)",
    "CREATE UNIQUE INDEX IF NOT EXISTS ux_test_attempts_urinish "
    "ON test_attempts (topic_attempt_id, test_id) "
    "WHERE topic_attempt_id IS NOT NULL",
)
MIGRATSIYA_INDEKSLARI = ("ix_test_attempts_urinish", "ux_test_attempts_urinish",
                         "ix_lessons_moderatsiya")

QULF_BELGI = "progressiya_qulfi_boshlandi"
ROLLBACK_BELGI = "sxema_rollback_kutilmoqda"

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def _xavfsiz_yol(yol: Path) -> None:
    """Production yo'llari RAD ETILADI — bu skript local/staging uchun."""
    matn = str(yol).replace("\\", "/").lower()
    for taqiq in ("173.212", "/root/", "/opt/uzzehn", "/srv/"):
        if taqiq in matn:
            raise SystemExit(f"RAD ETILDI: production yo'li ko'rinadi ({yol})")


def ddl() -> list[str]:
    from sqlalchemy.dialects import sqlite as dialekt
    from sqlalchemy.schema import CreateIndex, CreateTable

    from bot.models_oquv import DailySubjectUsage, TopicAttempt
    from bot.models_sotuv import SubscriptionEvent

    buyruqlar = []
    for model in (TopicAttempt, DailySubjectUsage, SubscriptionEvent):
        jadval = model.__table__
        buyruqlar.append(
            str(CreateTable(jadval).compile(dialect=dialekt.dialect())).strip()
            .replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1))
        for ix in sorted(jadval.indexes, key=lambda i: i.name):
            buyruqlar.append(
                str(CreateIndex(ix).compile(dialect=dialekt.dialect())).strip()
                .replace("CREATE INDEX ", "CREATE INDEX IF NOT EXISTS ", 1)
                .replace("CREATE UNIQUE INDEX ",
                         "CREATE UNIQUE INDEX IF NOT EXISTS ", 1))
    return buyruqlar


def ustunlar(conn: sqlite3.Connection, jadval: str) -> list[str]:
    return [r[1] for r in conn.execute(f'pragma table_info("{jadval}")')]


def mazmun_xeshlari(conn: sqlite3.Connection,
                    tuzilma: dict[str, list[str]]) -> dict[str, str]:
    """Faqat OLDINDAN bor ustunlar bo'yicha — yangi ustun xeshni buzmaydi."""
    natija = {}
    for nom, cols in tuzilma.items():
        x = hashlib.sha256()
        royxat = ", ".join(f'"{c}"' for c in cols)
        for qator in conn.execute(f'select {royxat} from "{nom}" order by rowid'):
            x.update(repr(qator).encode("utf-8", "surrogatepass"))
        natija[nom] = x.hexdigest()
    return natija


def _belgi_yoz(conn: sqlite3.Connection, kalit: str, qiymat: str) -> None:
    conn.execute(
        "insert into app_settings (key, value, updated_at) values (?, ?, datetime('now')) "
        "on conflict(key) do update set value=excluded.value, updated_at=excluded.updated_at",
        (kalit, qiymat))


def _belgi_oqi(conn: sqlite3.Connection, kalit: str):
    qator = conn.execute("select value from app_settings where key=?", (kalit,)).fetchone()
    return qator[0] if qator else None


def qaytar(conn: sqlite3.Connection, hisob: dict) -> None:
    """Faqat migratsiya O'ZI yaratgan narsani oladi."""
    conn.execute("BEGIN")
    for ix in MIGRATSIYA_INDEKSLARI:
        conn.execute(f"DROP INDEX IF EXISTS {ix}")
    for jadval in YANGI_JADVALLAR:
        conn.execute(f'DROP TABLE IF EXISTS "{jadval}"')
    conn.execute("delete from app_settings where key=?", (QULF_BELGI,))
    _belgi_yoz(conn, ROLLBACK_BELGI, datetime.utcnow().isoformat(timespec="seconds"))
    conn.commit()
    hisob["qaytarildi"] = list(YANGI_JADVALLAR) + list(MIGRATSIYA_INDEKSLARI)
    hisob["qolgan_ustun"] = ["test_attempts.topic_attempt_id (NULL, zararsiz)"]


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--qaytar", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxirasiz", action="store_true",
                   help="FAQAT staging/test nusxasi uchun")
    a = p.parse_args(argv)

    yol = Path(a.baza)
    _xavfsiz_yol(yol)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1

    conn = sqlite3.connect(yol)
    try:
        mavjud = [n for (n,) in conn.execute(
            "select name from sqlite_master where type='table' "
            "and name not like 'sqlite_%'")]
        hisob: dict = {"baza": str(yol)}

        if a.qaytar:
            if not a.zaxirasiz:
                hisob["zaxira"] = str(zaxira_ol(yol))
            qaytar(conn, hisob)
            print("↩️ Qaytarildi.")
            print(json.dumps(hisob, ensure_ascii=False, indent=1))
            return 0

        kerak = [(t, c, tur) for t, c, tur in USTUNLAR
                 if t in mavjud and c not in ustunlar(conn, t)]
        buyruqlar = ddl() + [f'ALTER TABLE "{t}" ADD COLUMN {c} {tur}'
                             for t, c, tur in kerak]
        if "test_attempts" in mavjud:
            buyruqlar += list(INDEKSLAR)
        if "lessons" in mavjud:
            buyruqlar.append(
                "CREATE INDEX IF NOT EXISTS ix_lessons_moderatsiya "
                "ON lessons (moderatsiya)")

        eski = [n for n in mavjud if n not in YANGI_JADVALLAR]
        # `app_settings` — migratsiyaning O'Z daftari (qulf surati,
        # rollback belgisi). Uning mazmuni ATAYLAB o'zgaradi, shuning
        # uchun «mazmun buzilmadimi» tekshiruvidan chiqariladi.
        # Qolgan hamma jadval avvalgidek qattiq tekshiriladi.
        tuzilma = {n: ustunlar(conn, n) for n in eski if n != "app_settings"}
        hisob.update(qoshiladigan_ustunlar=[f"{t}.{c}" for t, c, _ in kerak],
                     bor_edi=[n for n in YANGI_JADVALLAR if n in mavjud],
                     qulf_belgisi=_belgi_oqi(conn, QULF_BELGI))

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

        # Qulf surati — FAQAT bir marta. Ikkinchi yugurishda vaqt
        # SURILMAYDI, aks holda oraliqda ishlangan mavzular ham
        # «eski» bo'lib qolardi va qulf bo'shashardi.
        belgi = _belgi_oqi(conn, QULF_BELGI)
        if belgi:
            hisob["qulf_surati"] = f"allaqachon bor: {belgi}"
        else:
            vaqt = datetime.utcnow().isoformat(timespec="seconds")
            _belgi_yoz(conn, QULF_BELGI, vaqt)
            hisob["qulf_surati"] = f"yozildi: {vaqt}"
        # Qayta yugurtirilsa rollback kutilmayapti.
        conn.execute("delete from app_settings where key=?", (ROLLBACK_BELGI,))

        yoqolgan = solishtir({k: v for k, v in oldin_qator.items() if k in eski},
                             qatorlar(conn))
        ozgargan = [k for k, v in mazmun_xeshlari(conn, tuzilma).items()
                    if v != oldin_mazmun[k]]
        if yoqolgan or ozgargan:
            conn.rollback()
            print("❌ BEKOR QILINDI (rollback):", json.dumps(
                {"yoqolgan": yoqolgan, "mazmun_ozgargan": ozgargan},
                ensure_ascii=False))
            return 2
        conn.commit()

        tekshiruv = conn.execute("pragma quick_check").fetchone()
        hisob["quick_check"] = tekshiruv[0] if tekshiruv else "?"
        hisob["qatorlar_keyin"] = {n: qatorlar(conn).get(n, 0)
                                   for n in YANGI_JADVALLAR}
    finally:
        conn.close()
    print("✅ Yozildi.")
    print(json.dumps(hisob, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
