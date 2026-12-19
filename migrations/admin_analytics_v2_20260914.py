# -*- coding: utf-8 -*-
"""Admin analytics v2 — FAQAT QO'SHIMCHA ko'chirma.

NIMA QILADI: `user_sessions`, `user_events`, `admin_audit_log` jadvallari
va ularning indekslarini `IF NOT EXISTS` bilan yaratadi. DROP / DELETE /
UPDATE / RESET yo'q.

DDL QO'LDA YOZILMAGAN: `bot/models_analitika.py` dan SQLite dialektiga
kompilyatsiya qilinadi — `init_db` yaratgan jadval bilan bir xil bo'lishi
shart (13.09.2026 dagi NOT NULL tuzog'i: server_default modelda bor).

OLDIN VA KEYIN: fayl SHA256, sxema xeshi, har jadval qator soni va
MAZMUN xeshi. Mavjud jadvallarning birortasida qator soni kamaysa YOKI
mazmun xeshi o'zgarsa — tranzaksiya orqaga qaytariladi.

    python migrations/admin_analytics_v2_20260914.py                    # quruq
    python migrations/admin_analytics_v2_20260914.py --yoz              # zaxira + yozadi
    python migrations/admin_analytics_v2_20260914.py --yoz --baza X --zaxirasiz   # faqat staging nusxa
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

YANGI = ("user_sessions", "user_events", "admin_audit_log")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def ddl() -> list[str]:
    from sqlalchemy.dialects import sqlite as dialekt
    from sqlalchemy.schema import CreateIndex, CreateTable

    from bot.models_analitika import AdminAuditLog, UserEvent, UserSession

    buyruqlar = []
    for model in (UserSession, UserEvent, AdminAuditLog):
        jadval = model.__table__
        buyruqlar.append(str(CreateTable(jadval).compile(dialect=dialekt.dialect())).strip()
                         .replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1))
        for ix in sorted(jadval.indexes, key=lambda i: i.name):
            buyruqlar.append(str(CreateIndex(ix).compile(dialect=dialekt.dialect())).strip()
                             .replace("CREATE INDEX ", "CREATE INDEX IF NOT EXISTS ", 1))
    return buyruqlar


def fayl_xeshi(yol: Path) -> str:
    return hashlib.sha256(Path(yol).read_bytes()).hexdigest()


def sxema(conn: sqlite3.Connection) -> dict[str, str]:
    return {f"{t}:{n}": (s or "") for t, n, s in conn.execute(
        "select type, name, sql from sqlite_master where name not like 'sqlite_%' order by type, name")}


def sxema_xeshi(conn: sqlite3.Connection) -> str:
    return hashlib.sha256(json.dumps(sxema(conn), sort_keys=True).encode()).hexdigest()


def mazmun_xeshlari(conn: sqlite3.Connection, jadvallar: list[str]) -> dict[str, str]:
    natija = {}
    for nom in jadvallar:
        x = hashlib.sha256()
        for qator in conn.execute(f'select * from "{nom}" order by rowid'):
            x.update(repr(qator).encode("utf-8", "surrogatepass"))
        natija[nom] = x.hexdigest()
    return natija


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
        oldin_qator = qatorlar(conn)
        oldin_sxema = sxema(conn)
        oldin_mazmun = mazmun_xeshlari(conn, eski)
        hisob.update(sxema_xeshi_oldin=sxema_xeshi(conn),
                     bor_edi=[n for n in YANGI if n in mavjud],
                     jadval_soni_oldin=len(mavjud))

        if not a.yoz:
            print("QURUQ YUGURISH — baza o'zgarmaydi.\n")
            print(";\n\n".join(buyruqlar) + ";")
            print(json.dumps(hisob, ensure_ascii=False, indent=1))
            return 0

        if not a.zaxirasiz:
            hisob["zaxira"] = str(zaxira_ol(yol))

        conn.execute("BEGIN")
        for b in buyruqlar:
            conn.execute(b)
        keyin_qator = qatorlar(conn)
        keyin_sxema = sxema(conn)
        yoqolgan = solishtir({k: v for k, v in oldin_qator.items() if k in eski}, keyin_qator)
        ozgargan = [k for k, v in mazmun_xeshlari(conn, eski).items() if v != oldin_mazmun[k]]
        sxema_ozgardi = [k for k, v in oldin_sxema.items() if keyin_sxema.get(k) != v]
        qoshildi = sorted(set(keyin_sxema) - set(oldin_sxema))
        if yoqolgan or ozgargan or sxema_ozgardi:
            conn.rollback()
            print("❌ BEKOR QILINDI (rollback):", json.dumps(
                {"yoqolgan": yoqolgan, "mazmun_ozgargan": ozgargan,
                 "sxema_ozgargan": sxema_ozgardi}, ensure_ascii=False))
            return 2
        conn.commit()
        hisob.update(
            sxema_xeshi_keyin=sxema_xeshi(conn), qoshilgan_obyektlar=qoshildi,
            mavjud_jadval_qator_kamaygan=0, mavjud_jadval_mazmun_ozgargan=0,
            mavjud_jadval_soni=len(eski),
            yangi_jadval_qatorlari={n: keyin_qator.get(n, 0) for n in YANGI},
            jami_qator_oldin=sum(oldin_qator[n] for n in eski),
            jami_qator_keyin=sum(keyin_qator[n] for n in eski))
    finally:
        conn.close()
    hisob["fayl_sha256_keyin"] = fayl_xeshi(yol)
    print("✅ Yozildi.")
    print(json.dumps(hisob, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
