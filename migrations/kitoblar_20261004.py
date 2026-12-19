# -*- coding: utf-8 -*-
"""📚 Kitoblar moduli jadvallari — MIGRATSIYA (init_db emas, rollback emas).

INIT ≠ MIGRATION ≠ ROLLBACK:
    • init_db()  — bot ishga tushganda `create_all`: yo'q jadvalni yaratadi, borini tekshirmaydi;
    • shu fayl   — mavjud bazaga ONGLI qo'llash: zaxira → tekshiruvlar → yaratish → sxemani tasdiqlash;
    • --orqaga   — faqat shu migratsiya yaratgan 5 jadvalni olib tashlaydi (avval zaxira);
                   jadvallarda ma'lumot bo'lsa RAD etadi (--majburiy bilan ham zaxiradan keyin).

Faqat YANGI jadvallar: books, book_assets, user_book_progress, book_access, book_access_log.
users, subjects, premium, test, mock jadvallariga TEGILMAYDI (ALTER yo'q, UPDATE yo'q).

Deterministik va idempotent: ikkinchi marta ishlatilsa «hammasi bor» deydi va hech narsa
yozmaydi (zaxira ham olinmaydi).

    python -m migrations.kitoblar_20261004 --baza <nusxa.db>              # quruq: reja + tekshiruv
    python -m migrations.kitoblar_20261004 --baza <nusxa.db> --yoz        # qo'llash
    python -m migrations.kitoblar_20261004 --baza <nusxa.db> --orqaga     # qaytarish

Avval NUSXADA sinab ko'riladi (CLAUDE.md: backup → rehearse on copy → apply).
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

JADVALLAR = ("books", "book_assets", "user_book_progress", "book_access", "book_access_log")


def _metadata_jadvallar():
    from bot.database import Base
    from bot import models_kitob  # noqa: F401  — jadvallarni Base ga ro'yxatdan o'tkazadi

    return [Base.metadata.tables[t] for t in JADVALLAR]


def tekshiruvlar(baza: Path) -> dict:
    """quick_check, integrity_check, foreign_key_check — hammasi toza bo'lishi shart."""
    db = sqlite3.connect(f"file:{baza}?mode=ro", uri=True)
    try:
        quick = db.execute("PRAGMA quick_check").fetchall()
        integ = db.execute("PRAGMA integrity_check").fetchall()
        fk = db.execute("PRAGMA foreign_key_check").fetchall()
    finally:
        db.close()
    return {"quick_check": [r[0] for r in quick], "integrity_check": [r[0] for r in integ],
            "foreign_key_check": len(fk), "toza": quick == [("ok",)] and integ == [("ok",)]}


def _bor_jadvallar(baza: Path) -> set[str]:
    db = sqlite3.connect(f"file:{baza}?mode=ro", uri=True)
    try:
        return {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    finally:
        db.close()


def zaxira(baza: Path, yorliq: str) -> Path:
    """SQLite backup API (WAL dagi oxirgi tranzaksiyalar ham kiradi; `cp` emas)."""
    vaqt = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    yol = baza.with_name(f"{baza.name}.kitoblar_{yorliq}_{vaqt}.bak")
    s, z = sqlite3.connect(baza), sqlite3.connect(yol)
    try:
        with z:
            s.backup(z)
    finally:
        z.close()
        s.close()
    return yol


def _ustunlar(baza: Path, jadval: str) -> set[str]:
    db = sqlite3.connect(f"file:{baza}?mode=ro", uri=True)
    try:
        return {r[1] for r in db.execute(f'PRAGMA table_info("{jadval}")')}
    finally:
        db.close()


def sxema_tasdiq(baza: Path) -> list[str]:
    """Bazadagi jadval modeldagi har ustunga ega ekanini tekshiradi. Qaytaradi: xatolar."""
    xatolar = []
    for t in _metadata_jadvallar():
        bor = _ustunlar(baza, t.name)
        if not bor:
            xatolar.append(f"{t.name}: jadval yo'q")
            continue
        yoq = {c.name for c in t.columns} - bor
        if yoq:
            xatolar.append(f"{t.name}: ustun yo'q {sorted(yoq)}")
    return xatolar


def qolla(baza: Path, yozamiz: bool) -> dict:
    if not baza.is_file():
        raise SystemExit(f"✗ baza yo'q: {baza}")
    t = tekshiruvlar(baza)
    if not t["toza"]:
        raise SystemExit(f"✗ baza butun emas, migratsiya to'xtatildi: {t}")
    bor = _bor_jadvallar(baza)
    yangi = [j for j in JADVALLAR if j not in bor]
    natija = {"tekshiruv": t, "yangi": yangi, "bor": [j for j in JADVALLAR if j in bor],
              "zaxira": None, "sxema_xato": []}
    if not yangi:
        natija["sxema_xato"] = sxema_tasdiq(baza)
        return natija
    if not yozamiz:
        return natija
    natija["zaxira"] = str(zaxira(baza, "oldin"))
    from sqlalchemy import create_engine

    eng = create_engine(f"sqlite:///{baza.as_posix()}")
    try:
        from bot.database import Base

        Base.metadata.create_all(eng, tables=_metadata_jadvallar(), checkfirst=True)
    finally:
        eng.dispose()
    natija["sxema_xato"] = sxema_tasdiq(baza)
    keyin = tekshiruvlar(baza)
    # Oldindan bor FK buzilishlari (eski ma'lumot) to'siq emas — lekin migratsiya yangisini qo'shmasin
    if (not keyin["toza"] or natija["sxema_xato"]
            or keyin["foreign_key_check"] > t["foreign_key_check"]):
        raise SystemExit(f"✗ migratsiyadan keyin tekshiruv o'tmadi: {keyin} {natija['sxema_xato']}\n"
                         f"  zaxira: {natija['zaxira']}")
    return natija


def orqaga(baza: Path, majburiy: bool = False) -> dict:
    bor = [j for j in JADVALLAR if j in _bor_jadvallar(baza)]
    if not bor:
        return {"olib_tashlandi": [], "zaxira": None}
    db = sqlite3.connect(baza)
    try:
        qatorlar = {j: db.execute(f'SELECT COUNT(*) FROM "{j}"').fetchone()[0] for j in bor}
    finally:
        db.close()
    if any(qatorlar.values()) and not majburiy:
        raise SystemExit(f"✗ jadvallarda ma'lumot bor {qatorlar} — qaytarish rad etildi "
                         "(ataylab bo'lsa --majburiy; zaxira baribir olinadi)")
    z = zaxira(baza, "orqaga")
    db = sqlite3.connect(baza)
    try:
        with db:
            for j in reversed(JADVALLAR):          # bog'liqlar avval
                if j in bor:
                    db.execute(f'DROP TABLE "{j}"')
    finally:
        db.close()
    return {"olib_tashlandi": bor, "zaxira": str(z), "qatorlar": qatorlar}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--orqaga", action="store_true")
    p.add_argument("--majburiy", action="store_true")
    a = p.parse_args(argv)
    baza = Path(a.baza)
    if a.orqaga:
        n = orqaga(baza, a.majburiy)
        print(f"↺ olib tashlandi: {n['olib_tashlandi'] or 'hech narsa'}; zaxira: {n['zaxira']}")
        return 0
    n = qolla(baza, a.yoz)
    t = n["tekshiruv"]
    print(f"Tekshiruv: quick_check={t['quick_check'][0]} integrity_check={t['integrity_check'][0]} "
          f"foreign_key_check={t['foreign_key_check']} ta qator")
    print(f"Yangi jadval: {n['yangi'] or '—'};  bor: {n['bor'] or '—'}")
    if n["zaxira"]:
        print(f"Zaxira: {n['zaxira']}")
    if n["sxema_xato"]:
        print("✗ sxema mos emas:", *n["sxema_xato"], sep="\n  ")
        return 1
    if n["yangi"] and not a.yoz:
        print("(quruq rejim — hech narsa yozilmadi; --yoz bering)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
