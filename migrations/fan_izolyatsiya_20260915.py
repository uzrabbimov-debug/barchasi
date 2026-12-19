# -*- coding: utf-8 -*-
"""Fan izolyatsiyasi — FAQAT QO'SHIMCHA indekslar va fan yaxlitligi auditi.

QURUQ (sukut): baza o'zgarmaydi. Fayl SHA256, sxema xeshi, har jadval
qator soni, `PRAGMA quick_check`, fan yaxlitligi auditi va indeks rejasi.

`--yoz`: izchil zaxira (`_zaxira.zaxira_ol`, WAL bilan) → `CREATE INDEX
IF NOT EXISTS` → qator soni, mazmun xeshi va mavjud sxema solishtiriladi;
birortasi o'zgarsa — rollback.

DROP / DELETE / UPDATE / eski yozuvni boshqa fanga «taxminan» ko'chirish
YO'Q. Audit hech narsani tuzatmaydi: LEGACY_SUBJECT_UNKNOWN faqat sanaladi.

    python migrations/fan_izolyatsiya_20260915.py                          # quruq
    python migrations/fan_izolyatsiya_20260915.py --json hisobot.json      # quruq + fayl
    python migrations/fan_izolyatsiya_20260915.py --yoz                    # zaxira + indeks
    python migrations/fan_izolyatsiya_20260915.py --yoz --baza NUSXA --zaxirasiz   # faqat staging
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
from migrations.admin_analytics_v2_20260914 import (fayl_xeshi, mazmun_xeshlari, sxema,  # noqa: E402
                                                    sxema_xeshi)

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

INDEKSLAR = (
    ("ix_user_events_user_subject_time", "user_events", "user_id, subject_id, event_time"),
    ("ix_test_attempts_user_topic_time", "test_attempts", "user_id, topic_id, attempted_at"),
    ("ix_topics_subject", "topics", "subject_id"),
    ("ix_mock_attempts_user_mock", "mock_attempts", "user_id, mock_id"),
)


def audit(conn: sqlite3.Connection) -> dict:
    from bot.services.analitika.fan_xizmati import AUDIT_SQL

    natija = {}
    for nom, sql in AUDIT_SQL.items():
        try:
            natija[nom] = conn.execute(sql).fetchone()[0]
        except sqlite3.Error:
            natija[nom] = None
    return natija


def yetishmagan_jadvallar(conn: sqlite3.Connection) -> list[str]:
    jadvallar = {n for (n,) in conn.execute("select name from sqlite_master where type='table'")}
    return sorted({jadval for _, jadval, _ in INDEKSLAR if jadval not in jadvallar})


def reja(conn: sqlite3.Connection) -> list[str]:
    """Indeks jadvali yo'q bo'lsa SKIP QILINMAYDI — `main` FAIL bilan to'xtaydi."""
    bor = {n for (n,) in conn.execute("select name from sqlite_master where type='index'")}
    return [f"CREATE INDEX IF NOT EXISTS {nom} ON {jadval} ({ustun})"
            for nom, jadval, ustun in INDEKSLAR if nom not in bor]


def _chiqar(hisob: dict, json_yol) -> None:
    matn = json.dumps(hisob, ensure_ascii=False, indent=1, default=str)
    print(matn)
    if json_yol:
        Path(json_yol).write_text(matn, encoding="utf-8")


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--baza", default=str(BAZA))
    p.add_argument("--zaxirasiz", action="store_true", help="FAQAT staging nusxa uchun")
    p.add_argument("--json", default=None)
    a = p.parse_args(argv)

    yol = Path(a.baza)
    if not yol.exists():
        print(f"Baza topilmadi: {yol}")
        return 1

    hisob: dict = {"baza": str(yol), "fayl_sha256_oldin": fayl_xeshi(yol)}
    conn = sqlite3.connect(yol)
    try:
        hisob["quick_check"] = conn.execute("pragma quick_check").fetchone()[0]
        oldin_qator = qatorlar(conn)
        oldin_sxema = sxema(conn)
        hisob.update(sxema_xeshi_oldin=sxema_xeshi(conn), qatorlar_oldin=oldin_qator,
                     fan_audit=audit(conn))
        buyruqlar = reja(conn)
        hisob["reja"] = buyruqlar
        yoq = yetishmagan_jadvallar(conn)
        hisob["yetishmagan_jadvallar"] = yoq
        if yoq:
            print("❌ FAIL: indeks jadvali yo'q — avval analytics asosiy jadvallari yaratilsin:", ", ".join(yoq))
            _chiqar(hisob, a.json)
            return 4

        if not a.yoz:
            print("QURUQ YUGURISH — baza o'zgarmaydi.\n")
            _chiqar(hisob, a.json)
            return 0
        if hisob["quick_check"] != "ok":
            print("❌ quick_check o'tmadi — yozilmaydi.")
            _chiqar(hisob, a.json)
            return 3
        if not a.zaxirasiz:
            zaxira = zaxira_ol(yol)
            hisob.update(zaxira=str(zaxira), zaxira_sha256=fayl_xeshi(zaxira))

        jadvallar = list(oldin_qator)
        oldin_mazmun = mazmun_xeshlari(conn, jadvallar)
        conn.execute("BEGIN")
        for b in buyruqlar:
            conn.execute(b)
        keyin_qator = qatorlar(conn)
        keyin_sxema = sxema(conn)
        yoqolgan = solishtir(oldin_qator, keyin_qator)
        ozgargan = [k for k, v in mazmun_xeshlari(conn, jadvallar).items() if v != oldin_mazmun[k]]
        sxema_ozgardi = [k for k, v in oldin_sxema.items() if keyin_sxema.get(k) != v]
        if yoqolgan or ozgargan or sxema_ozgardi:
            conn.rollback()
            print("❌ BEKOR QILINDI (rollback):", json.dumps(
                {"yoqolgan": yoqolgan, "mazmun_ozgargan": ozgargan, "sxema_ozgargan": sxema_ozgardi},
                ensure_ascii=False))
            return 2
        conn.commit()
        hisob.update(sxema_xeshi_keyin=sxema_xeshi(conn), qoshilgan_obyektlar=sorted(set(keyin_sxema) - set(oldin_sxema)),
                     ROW_DECREASE=0, mazmun_ozgargan=0, qatorlar_keyin=keyin_qator,
                     quick_check_keyin=conn.execute("pragma quick_check").fetchone()[0])
    finally:
        conn.close()
    hisob["fayl_sha256_keyin"] = fayl_xeshi(yol)
    print("✅ Yozildi.")
    _chiqar(hisob, a.json)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
