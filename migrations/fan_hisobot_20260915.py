# -*- coding: utf-8 -*-
"""Fan hisobotlari — FAQAT QO'SHIMCHA: `admin_report_settings`, `admin_report_deliveries`.

DDL `bot/models_analitika.py` dan kompilyatsiya qilinadi (`IF NOT EXISTS`).
Oldin/keyin: fayl SHA256, sxema, qator soni va mazmun xeshi; mavjud
jadvallardan birortasi o'zgarsa — rollback. DROP / DELETE / UPDATE yo'q.

    python migrations/fan_hisobot_20260915.py                          # quruq
    python migrations/fan_hisobot_20260915.py --yoz                    # zaxira + yozadi
    python migrations/fan_hisobot_20260915.py --yoz --baza NUSXA --zaxirasiz
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ))

from migrations._zaxira import BAZA, qatorlar, solishtir, zaxira_ol  # noqa: E402
from migrations.admin_analytics_v2_20260914 import fayl_xeshi, mazmun_xeshlari, sxema, sxema_xeshi  # noqa: E402

YANGI = ("admin_report_settings", "admin_report_deliveries")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def ddl() -> list[str]:
    from sqlalchemy.dialects import sqlite as dialekt
    from sqlalchemy.schema import CreateIndex, CreateTable

    from bot.models_analitika import AdminReportDelivery, AdminReportSetting

    buyruqlar = []
    for model in (AdminReportSetting, AdminReportDelivery):
        jadval = model.__table__
        buyruqlar.append(str(CreateTable(jadval).compile(dialect=dialekt.dialect())).strip()
                         .replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1))
        for ix in sorted(jadval.indexes, key=lambda i: i.name):
            buyruqlar.append(str(CreateIndex(ix).compile(dialect=dialekt.dialect())).strip()
                             .replace("CREATE INDEX ", "CREATE INDEX IF NOT EXISTS ", 1)
                             .replace("CREATE UNIQUE INDEX ", "CREATE UNIQUE INDEX IF NOT EXISTS ", 1))
    return buyruqlar


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxirasiz", action="store_true", help="FAQAT staging nusxa uchun")
    a = p.parse_args(argv)
    yol = Path(a.baza)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1
    buyruqlar = ddl()
    hisob: dict = {"baza": str(yol), "fayl_sha256_oldin": fayl_xeshi(yol)}
    conn = sqlite3.connect(yol)
    try:
        mavjud = [n for (n,) in conn.execute(
            "select name from sqlite_master where type='table' and name not like 'sqlite_%'")]
        eski = [n for n in mavjud if n not in YANGI]
        oldin_qator, oldin_sxema = qatorlar(conn), sxema(conn)
        hisob.update(sxema_xeshi_oldin=sxema_xeshi(conn), bor_edi=[n for n in YANGI if n in mavjud])
        if not a.yoz:
            print("QURUQ YUGURISH — baza o'zgarmaydi.\n")
            print(";\n\n".join(buyruqlar) + ";")
            print(json.dumps(hisob, ensure_ascii=False, indent=1))
            return 0
        if not a.zaxirasiz:
            hisob["zaxira"] = str(zaxira_ol(yol))
        oldin_mazmun = mazmun_xeshlari(conn, eski)
        conn.execute("BEGIN")
        for b in buyruqlar:
            conn.execute(b)
        keyin_qator, keyin_sxema = qatorlar(conn), sxema(conn)
        yoqolgan = solishtir({k: v for k, v in oldin_qator.items() if k in eski}, keyin_qator)
        ozgargan = [k for k, v in mazmun_xeshlari(conn, eski).items() if v != oldin_mazmun[k]]
        sxema_ozgardi = [k for k, v in oldin_sxema.items() if keyin_sxema.get(k) != v]
        if yoqolgan or ozgargan or sxema_ozgardi:
            conn.rollback()
            print("❌ BEKOR QILINDI (rollback):", json.dumps(
                {"yoqolgan": yoqolgan, "mazmun_ozgargan": ozgargan, "sxema_ozgargan": sxema_ozgardi},
                ensure_ascii=False))
            return 2
        conn.commit()
        hisob.update(sxema_xeshi_keyin=sxema_xeshi(conn), qoshilgan=sorted(set(keyin_sxema) - set(oldin_sxema)),
                     ROW_DECREASE=0, mazmun_ozgargan=0)
    finally:
        conn.close()
    hisob["fayl_sha256_keyin"] = fayl_xeshi(yol)
    print("✅ Yozildi.")
    print(json.dumps(hisob, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
