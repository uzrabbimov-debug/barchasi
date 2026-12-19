# -*- coding: utf-8 -*-
"""Deploydan OLDINGI audit va tekshirilgan zaxira (1, 2, 29, 30-band).

    venv/bin/python -m tools.supurgi.server_audit            # audit + zaxira
    venv/bin/python -m tools.supurgi.server_audit --tekshir  # deploydan KEYIN

NIMA QILADI

  1-band — holatni yozadi: loyiha papkasi, commit, jarayonlar,
  `.env` joyi, `DATABASE_URL`, baza fayli, hajmi, SHA-256, jadvallar
  soni va qator sanoqlari.

  2-band — ZAXIRA oladi va uni TEKSHIRADI. Nusxa `sqlite3` ning o'z
  `backup()` API si bilan olinadi (WAL ham qamrab olinadi), so'ng
  nusxaning O'ZIDAN qator sanoqlari qayta o'qiladi va manba bilan
  solishtiriladi. Mos kelmasa — chiqish kodi 1, ya'ni deploy
  TO'XTAYDI.

  29-band — sxema suratini (jadval, ustun, indeks) yozib qo'yadi.
  30-band — qator sanoqlarini yozib qo'yadi.

`--tekshir` rejimida hech narsa yozilmaydi: oxirgi surat bilan
hozirgi holat solishtiriladi va sxema farqi hamda qator yo'qolishi
ko'rsatiladi.

BAZAGA YOZMAYDI. Ulanish `mode=ro` bilan ochiladi — bu vositaning
o'zi bazani o'zgartira olmaydi.

SIRLAR CHIQMAYDI (37-band): `DATABASE_URL` va token faqat
niqoblangan holda ko'rsatiladi.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

ZAXIRA_ILDIZI = ILDIZ / "backup"


# ─────────────────────────── yordamchilar ───────────────────────────

def _konsol_utf8() -> None:
    for oqim in (sys.stdout, sys.stderr):
        try:
            oqim.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _buyruq(*argv: str) -> str:
    try:
        return subprocess.run(argv, capture_output=True, text=True,
                              timeout=15).stdout.strip()
    except Exception:
        return ""


def _niqob(matn: str) -> str:
    """Sirlarni ko'rsatmaydi — faqat shakli ko'rinadi (37-band)."""
    if not matn:
        return "—"
    # Parol bo'lgan ulanish satri: postgres://user:PAROL@host/db
    matn = re.sub(r"://([^:/@]+):[^@]+@", r"://\1:***@", matn)
    if len(matn) > 72:
        matn = matn[:60] + "…" + matn[-8:]
    return matn


def _sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for bolak in iter(lambda: f.read(1 << 20), b""):
            h.update(bolak)
    return h.hexdigest()


def _baza_yoli() -> Path:
    """`DATABASE_URL` dan haqiqiy fayl yo'li."""
    try:
        from bot.config import settings
        url = settings.DATABASE_URL
    except Exception:
        url = os.environ.get("DATABASE_URL", "")
    if not url:
        return ILDIZ / "data" / "ai_ustoz.db"
    if "///" in url:
        return Path(url.split("///")[-1])
    return ILDIZ / "data" / "ai_ustoz.db"


def _ochish(baza: Path) -> sqlite3.Connection:
    """FAQAT O'QISH uchun. Bu vosita bazani o'zgartira olmaydi."""
    return sqlite3.connect(f"file:{baza}?mode=ro", uri=True)


def _sxema(conn: sqlite3.Connection) -> dict:
    jadval = {}
    nomlar = [r[0] for r in conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' "
        "AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    for nom in nomlar:
        ustunlar = [r[1] for r in conn.execute(f"PRAGMA table_info({nom})")]
        indekslar = sorted(r[1] for r in conn.execute(
            f"PRAGMA index_list({nom})"))
        jadval[nom] = {"ustunlar": ustunlar, "indekslar": indekslar}
    return jadval


def _qatorlar(conn: sqlite3.Connection) -> dict:
    sanoq = {}
    for nom in [r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' "
            "AND name NOT LIKE 'sqlite_%' ORDER BY name")]:
        try:
            sanoq[nom] = conn.execute(f"SELECT COUNT(*) FROM {nom}").fetchone()[0]
        except sqlite3.Error:
            sanoq[nom] = -1
    return sanoq


def _jarayonlar() -> list[str]:
    chiqish = []
    for xizmat in ("uzzehn_bot", "uzzehn_web"):
        holat = _buyruq("systemctl", "is-active", xizmat)
        chiqish.append(f"{xizmat}: {holat or 'topilmadi'}")
    ps = _buyruq("bash", "-c",
                 "ps -eo pid,cmd | grep -E 'run_bot|run_webapp' | grep -v grep")
    if ps:
        chiqish += ["  " + q for q in ps.splitlines()]
    else:
        chiqish.append("  (run_bot/run_webapp jarayoni ko'rinmadi)")
    return chiqish


# ─────────────────────────── audit ───────────────────────────

def audit(baza: Path) -> dict:
    """1-band: holat hisoboti. Hech narsa o'zgartirilmaydi."""
    print("═" * 62)
    print("  DEPLOYDAN OLDINGI AUDIT")
    print("═" * 62)

    print(f"\n▶ Loyiha papkasi : {ILDIZ}")
    print(f"▶ Shox           : {_buyruq('git', 'rev-parse', '--abbrev-ref', 'HEAD') or '—'}")
    print(f"▶ Commit         : {_buyruq('git', 'rev-parse', '--short', 'HEAD') or '—'}")
    holat = _buyruq("git", "status", "--short")
    print(f"▶ Ish daraxti    : {'toza' if not holat else str(len(holat.splitlines())) + ' fayl o‘zgargan'}")

    print("\n▶ Jarayonlar:")
    for q in _jarayonlar():
        print("   " + q)

    env = ILDIZ / ".env"
    print(f"\n▶ .env           : {'bor' if env.exists() else 'YO‘Q'}  ({env})")
    try:
        from bot.config import settings
        print(f"▶ DATABASE_URL   : {_niqob(settings.DATABASE_URL)}")
        print(f"▶ Bot token      : {'bor' if getattr(settings, 'BOT_TOKEN', '') else 'YO‘Q'}")
        webapp = getattr(settings, "WEBAPP_URL", "") or ""
        print(f"▶ Mini App URL   : {webapp or '—'}")
    except Exception as e:
        print(f"▶ config o‘qilmadi: {type(e).__name__}: {e}")

    if not baza.exists():
        print(f"\n✗ BAZA TOPILMADI: {baza}")
        return {}

    hajm = baza.stat().st_size
    xesh = _sha256(baza)
    conn = _ochish(baza)
    try:
        sxema = _sxema(conn)
        qatorlar = _qatorlar(conn)
    finally:
        conn.close()

    print(f"\n▶ Baza fayli     : {baza}")
    print(f"▶ Hajmi          : {hajm:,} bayt")
    print(f"▶ SHA-256        : {xesh}")
    print(f"▶ Jadvallar      : {len(sxema)} ta")
    print(f"▶ Jami qatorlar  : {sum(v for v in qatorlar.values() if v > 0):,}")

    # Eng muhim jadvallar alohida ko'rsatiladi (12, 30-band).
    print("\n▶ Muhim jadvallar:")
    for nom in ("users", "test_attempts", "user_topic_progress",
                "mock_attempts", "mock_answers", "sales", "payments",
                "user_subject_subscriptions", "tests", "topics"):
        if nom in qatorlar:
            print(f"   {nom:<28} {qatorlar[nom]:>8,}")

    return {"vaqt": datetime.now().isoformat(timespec="seconds"),
            "baza": str(baza), "hajm": hajm, "sha256": xesh,
            "sxema": sxema, "qatorlar": qatorlar,
            "commit": _buyruq("git", "rev-parse", "HEAD")}


# ─────────────────────────── zaxira ───────────────────────────

def zaxira(baza: Path, holat: dict) -> tuple[bool, Path | None]:
    """2-band: zaxira olinadi va TEKSHIRILADI.

    Tekshiruv fayl hajmini solishtirish bilan cheklanmaydi: nusxaning
    o'zidan qator sanoqlari qayta o'qiladi. Buzuq nusxa ham
    to'g'ri hajmda bo'lishi mumkin.
    """
    from migrations._zaxira import zaxira_ol

    papka = ZAXIRA_ILDIZI / datetime.now().strftime("%Y%m%d_%H%M")
    papka.mkdir(parents=True, exist_ok=True)

    print("\n" + "═" * 62)
    print("  ZAXIRA")
    print("═" * 62)

    try:
        vaqtinchalik = zaxira_ol(baza)
    except Exception as e:
        print(f"✗ Zaxira olinmadi: {type(e).__name__}: {e}")
        return False, None

    nishon = papka / "database_copy"
    vaqtinchalik.replace(nishon)
    print(f"▶ Nusxa: {nishon}")

    # ── tekshiruv ──
    nusxa_hajm = nishon.stat().st_size
    nusxa_xesh = _sha256(nishon)
    conn = _ochish(nishon)
    try:
        nusxa_qatorlar = _qatorlar(conn)
    finally:
        conn.close()

    (papka / "db_sha256.txt").write_text(
        f"manba  {holat['sha256']}  {holat['hajm']}\n"
        f"nusxa  {nusxa_xesh}  {nusxa_hajm}\n", encoding="utf-8")
    (papka / "row_counts.json").write_text(
        json.dumps(holat["qatorlar"], indent=2, ensure_ascii=False),
        encoding="utf-8")
    (papka / "schema_dump.txt").write_text(
        json.dumps(holat["sxema"], indent=2, ensure_ascii=False),
        encoding="utf-8")
    (papka / "audit.json").write_text(
        json.dumps(holat, indent=2, ensure_ascii=False), encoding="utf-8")

    yoqolgan = [
        f"{nom}: {holat['qatorlar'][nom]} → {nusxa_qatorlar.get(nom, 0)}"
        for nom in holat["qatorlar"]
        if nusxa_qatorlar.get(nom, -1) < holat["qatorlar"][nom]
    ]

    print(f"▶ Manba hajmi    : {holat['hajm']:,}")
    print(f"▶ Nusxa hajmi    : {nusxa_hajm:,}")
    print(f"▶ Manba qatorlar : {sum(v for v in holat['qatorlar'].values() if v > 0):,}")
    print(f"▶ Nusxa qatorlar : {sum(v for v in nusxa_qatorlar.values() if v > 0):,}")

    if yoqolgan:
        print("\n✗ ZAXIRA TEKSHIRUVDAN O‘TMADI — qator kam:")
        for q in yoqolgan[:10]:
            print("   " + q)
        return False, papka

    # SHA teng bo'lmasligi NORMAL: `backup()` sahifalarni qayta
    # joylashtiradi, WAL esa asosiy faylga qo'shiladi. Shuning uchun
    # ishonchli mezon — QATOR SANOG'I, bayt-baytlik tenglik emas.
    print("\n✓ Zaxira tekshiruvdan o‘tdi (barcha jadval qatorlari joyida).")
    print(f"▶ Papka: {papka}")
    return True, papka


# ─────────────────────────── keyingi tekshiruv ───────────────────────────

def tekshir(baza: Path) -> int:
    """28, 29, 30-band: deploydan KEYIN farqni ko'rsatadi."""
    suratlar = sorted(ZAXIRA_ILDIZI.glob("*/audit.json"))
    if not suratlar:
        print("✗ Oldingi surat topilmadi. Avval `server_audit` ni zaxirasiz "
              "yugurtiring.")
        return 1
    oldin = json.loads(suratlar[-1].read_text(encoding="utf-8"))

    conn = _ochish(baza)
    try:
        sxema = _sxema(conn)
        qatorlar = _qatorlar(conn)
    finally:
        conn.close()

    print("═" * 62)
    print("  DEPLOYDAN KEYINGI TEKSHIRUV")
    print("═" * 62)
    print(f"\n▶ Surat: {suratlar[-1].parent.name}")

    # ── sxema farqi (29-band) ──
    yangi_jadval = sorted(set(sxema) - set(oldin["sxema"]))
    yoq_jadval = sorted(set(oldin["sxema"]) - set(sxema))
    ustun_farq = []
    for nom in sorted(set(sxema) & set(oldin["sxema"])):
        eski_u = set(oldin["sxema"][nom]["ustunlar"])
        yangi_u = set(sxema[nom]["ustunlar"])
        for u in sorted(yangi_u - eski_u):
            ustun_farq.append(f"+ {nom}.{u}")
        for u in sorted(eski_u - yangi_u):
            ustun_farq.append(f"- {nom}.{u}")

    print("\n▶ SXEMA FARQI:")
    if not (yangi_jadval or yoq_jadval or ustun_farq):
        print("   0 — sxema o‘zgarmagan ✅")
    else:
        for j in yangi_jadval:
            print(f"   + jadval {j}")
        for j in yoq_jadval:
            print(f"   ✗ JADVAL YO‘QOLDI: {j}")
        for u in ustun_farq:
            print("   " + u)

    # ── qator yo'qolishi (30-band) ──
    kamaygan = []
    for nom, eski in oldin["qatorlar"].items():
        yangi = qatorlar.get(nom)
        if yangi is None:
            kamaygan.append(f"{nom}: JADVAL YO‘Q (oldin {eski})")
        elif yangi < eski:
            kamaygan.append(f"{nom}: {eski} → {yangi}")

    print("\n▶ QATOR SANOG‘I:")
    if not kamaygan:
        print("   Kutilmagan kamayish yo‘q ✅")
    else:
        print("   ✗ KAMAYGAN:")
        for q in kamaygan:
            print("     " + q)

    yiqildi = bool(yoq_jadval or kamaygan
                   or [u for u in ustun_farq if u.startswith("- ")])
    print("\n" + ("✗ CRITICAL FAIL" if yiqildi else "✓ PASS"))
    return 1 if yiqildi else 0


def main() -> int:
    _konsol_utf8()
    p = argparse.ArgumentParser()
    p.add_argument("--tekshir", action="store_true",
                   help="deploydan KEYIN: sxema va qator farqini ko‘rsatadi")
    p.add_argument("--zaxirasiz", action="store_true",
                   help="faqat audit va surat; nusxa olinmaydi")
    a = p.parse_args()

    baza = _baza_yoli()
    if a.tekshir:
        return tekshir(baza)

    holat = audit(baza)
    if not holat:
        return 1
    if a.zaxirasiz:
        papka = ZAXIRA_ILDIZI / datetime.now().strftime("%Y%m%d_%H%M")
        papka.mkdir(parents=True, exist_ok=True)
        (papka / "audit.json").write_text(
            json.dumps(holat, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n▶ Surat saqlandi (zaxirasiz): {papka}")
        return 0

    ok, _papka = zaxira(baza, holat)
    if not ok:
        print("\n✗ ZAXIRA PASS BO‘LMADI — DEPLOYNI TO‘XTATING.")
        return 1
    print("\n✓ Deployga tayyor.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
