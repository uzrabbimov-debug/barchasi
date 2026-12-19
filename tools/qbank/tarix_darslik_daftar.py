# -*- coding: utf-8 -*-
"""Darslik savollarini o'girish jarayonining hisob daftari.

NEGA KERAK. Ajratilgan 1459 savolni MCQ ga aylantirish ko'p seansga
cho'ziladi. Har seans boshida «qayerda to'xtagan edim?» degan savolga
aniq javob bo'lishi shart, aks holda ba'zi betlar ikki marta, ba'zilari
umuman ishlanmay qoladi.

Bankdagi qatorga QARAB hisoblash yetarli emas: bir darslik savoli
bankka boshqa `source_number` bilan tushishi mumkin (nom to'qnashuvi
sababli), ba'zilari esa ATAYLAB o'tkazib yuboriladi — ijodiy topshiriq
yoki javobi shu betda yo'q savol. «Yo'q» va «hali qilinmagan» ni
farqlash uchun alohida daftar kerak.

Holatlar:
    kutmoqda   — hali ishlanmagan
    kiritildi  — MCQ qilinib bankka yozildi
    otkazildi  — ataylab olinmadi (sabab majburiy)

    python tools/qbank/tarix_darslik_daftar.py --boshla
    python tools/qbank/tarix_darslik_daftar.py --holat
    python tools/qbank/tarix_darslik_daftar.py --keyingi 3
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
XOM = ILDIZ / "data" / "tarix_darslik_xom.json"

JADVAL = """
CREATE TABLE IF NOT EXISTS tarix_darslik_daftar (
    kitob      TEXT NOT NULL,
    bet        INTEGER NOT NULL,
    nom        INTEGER NOT NULL,
    matn       TEXT NOT NULL,
    holat      TEXT NOT NULL DEFAULT 'kutmoqda',
    sabab      TEXT,
    bank_id    INTEGER,
    vaqt       TEXT,
    PRIMARY KEY (kitob, bet, nom, matn)
)"""


def db() -> sqlite3.Connection:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout=120000")
    conn.execute(JADVAL)
    return conn


def boshla(conn: sqlite3.Connection) -> int:
    """Ajratilgan savollarni daftarga qo'shadi (mavjudlari tegilmaydi)."""
    if not XOM.exists():
        raise SystemExit("avval ajratish kerak: tarix_darslik_ajrat.py")
    ss = json.loads(XOM.read_text(encoding="utf-8"))
    qoshildi = 0
    for s in ss:
        cur = conn.execute(
            "INSERT OR IGNORE INTO tarix_darslik_daftar"
            " (kitob, bet, nom, matn) VALUES (?,?,?,?)",
            (s["kitob"], s["bet"], s["nom"], s["matn"]))
        qoshildi += cur.rowcount
    conn.commit()
    return qoshildi


def belgila(conn: sqlite3.Connection, kitob: str, bet: int, matn: str,
            holat: str, sabab: str = "", bank_id: int | None = None) -> int:
    """Savolni holat bilan belgilaydi. `matn` boshi bo'yicha topiladi."""
    if holat not in ("kutmoqda", "kiritildi", "otkazildi"):
        raise ValueError("noma'lum holat: " + holat)
    if holat == "otkazildi" and not sabab:
        raise ValueError("o'tkazib yuborishda sabab MAJBURIY")
    # PREFIKS bo'yicha topiladi: chaqiruvchi savolning boshini beradi,
    # to'liq matnni ko'chirib o'tirmaydi. `substr(...)=substr(...)`
    # ishlamasdi — berilgan bo'lak 50 belgidan qisqa bo'lsa ikki tomon
    # har xil uzunlikda chiqardi va hech qachon teng bo'lmasdi.
    cur = conn.execute(
        "UPDATE tarix_darslik_daftar SET holat=?, sabab=?, bank_id=?,"
        " vaqt=datetime('now')"
        " WHERE kitob=? AND bet=? AND matn LIKE ? || '%'",
        (holat, sabab or None, bank_id, kitob, bet, matn))
    conn.commit()
    return cur.rowcount


def holat(conn: sqlite3.Connection) -> None:
    jami = conn.execute(
        "SELECT COUNT(*) FROM tarix_darslik_daftar").fetchone()[0]
    if not jami:
        print("daftar bo'sh — `--boshla` bilan to'ldiring")
        return
    print("Jami savol:", jami)
    for r in conn.execute(
        "SELECT holat, COUNT(*) n FROM tarix_darslik_daftar"
        " GROUP BY holat ORDER BY n DESC"
    ):
        print("   %-11s %5d  (%.1f%%)" % (r["holat"], r["n"],
                                          100 * r["n"] / jami))
    print("\nKitob bo'yicha (kiritildi / jami):")
    for r in conn.execute(
        "SELECT kitob, COUNT(*) jami,"
        " SUM(holat='kiritildi') tayyor,"
        " SUM(holat='otkazildi') otkazildi"
        " FROM tarix_darslik_daftar GROUP BY kitob ORDER BY kitob"
    ):
        print("   %-42s %4d / %4d   (o'tkazildi %d)"
              % (r["kitob"][:40], r["tayyor"], r["jami"], r["otkazildi"]))


def keyingi(conn: sqlite3.Connection, nechta: int) -> None:
    """Keyingi ishlanadigan BETLARni ko'rsatadi."""
    for r in conn.execute(
        "SELECT kitob, bet, COUNT(*) n FROM tarix_darslik_daftar"
        " WHERE holat='kutmoqda' GROUP BY kitob, bet"
        " ORDER BY kitob, bet LIMIT ?", (nechta,)
    ):
        print("   %-42s b%-4d %d savol" % (r["kitob"][:40], r["bet"], r["n"]))
        for q in conn.execute(
            "SELECT nom, matn FROM tarix_darslik_daftar"
            " WHERE kitob=? AND bet=? AND holat='kutmoqda' ORDER BY nom",
                (r["kitob"], r["bet"])):
            print("        %d. %s" % (q["nom"], q["matn"][:88]))


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--boshla", action="store_true")
    p.add_argument("--holat", action="store_true")
    p.add_argument("--keyingi", type=int)
    a = p.parse_args(argv)

    conn = db()
    if a.boshla:
        print("Daftarga qo'shildi:", boshla(conn))
    if a.keyingi:
        keyingi(conn, a.keyingi)
    if a.holat or not (a.boshla or a.keyingi):
        holat(conn)
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
