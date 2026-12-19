# -*- coding: utf-8 -*-
"""Yangi bazaning to'liq sifat hisoboti.

Ertalab bir buyruq bilan bazaning holatini ko'rish uchun:

    python tools/materials/yangibaza_hisobot.py

Ko'rsatadi: bo'limlar bo'yicha qamrov, chizma zichligi, darvoza
holati, shubhali savollar ro'yxati va bo'shliqlar (ko'chirilmagan
savol raqamlari).
"""
from __future__ import annotations

import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
sys.path.insert(0, str(ILDIZ / "migrations"))

# Bo`lim ro`yxati bitta joyda -- migratsiyada. Ikki nusxa
# saqlansa vaqt o`tib bir-biridan uzoqlashadi.
from bolimni_belgilash import BOLIMLAR  # noqa: E402


def main() -> int:
    if not BAZA.exists():
        print("baza topilmadi")
        return 1
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    jami = db.execute("SELECT COUNT(*) FROM savollar").fetchone()[0]
    chizma = db.execute(
        "SELECT COUNT(*) FROM savollar WHERE shakl IS NOT NULL").fetchone()[0]
    tayyor = db.execute(
        "SELECT COUNT(*) FROM savollar WHERE holat='tayyor'").fetchone()[0]

    print("=" * 78)
    print(f"{'YANGI FIZIKA BAZASI':<40}{'data/fzikayangibaza/fizika.db':>38}")
    print("=" * 78)
    print(f"  savollar: {jami}     chizmalar: {chizma}     "
          f"darvozadan o'tgan: {tayyor}")

    print("\n" + "-" * 78)
    print(f"{'BO`LIM':<40}{'BOR':>6}{'KITOB':>7}{'%':>6}{'CHIZMA':>8}{'TAYYOR':>8}")
    print("-" * 78)
    bor_jami = kitob_jami = 0
    for _, kalit, nom, _, _, kutilgan in BOLIMLAR:
        r = db.execute(
            "SELECT COUNT(*) n, SUM(shakl IS NOT NULL) c, "
            "SUM(holat='tayyor') t FROM savollar "
            "WHERE bolim = ?", (kalit,)).fetchone()
        n = r["n"] or 0
        foiz = f"{100 * n / kutilgan:.0f}" if kutilgan else "-"
        bor_jami += n
        kitob_jami += kutilgan
        belgi = " " if n >= kutilgan else ("~" if n else "!")
        print(f"{belgi}{nom[:38]:<39}{n:>6}{kutilgan:>7}{foiz:>6}"
              f"{r['c'] or 0:>8}{r['t'] or 0:>8}")
    print("-" * 78)
    foiz = f"{100 * bor_jami / kitob_jami:.0f}" if kitob_jami else "-"
    print(f"{'JAMI':<39}{bor_jami:>6}{kitob_jami:>7}{foiz:>6}")

    # Darvoza nuqsonlari
    nuqson = Counter()
    for r in db.execute("SELECT darvoza FROM savollar "
                        "WHERE darvoza IS NOT NULL"):
        for x in (r["darvoza"] or "").split("; "):
            if x:
                nuqson[x] += 1
    if nuqson:
        print("\nDARVOZA NUQSONLARI:")
        for n, k in nuqson.most_common():
            print(f"  {k:>5}  {n}")

    # Shubhali savollar -- odam qaroriga muhtoj
    # `manba_bet` ishonchsiz (agentlar PDF varaq indeksi va bosma bet
    # raqamini aralashtirgan), shuning uchun bo'lim + savol raqami.
    shubha = db.execute(
        "SELECT bolim, manba_raqam, izoh, matn FROM savollar "
        "WHERE holat='shubha' ORDER BY bolim, manba_raqam").fetchall()
    if shubha:
        print(f"\nSHUBHALI ({len(shubha)}) -- yechim kitob kaliti bilan "
              f"kelishmadi:")
        for s in shubha:
            matn = re.sub(r"\s+", " ", s["matn"] or "")[:58]
            print(f"  {s['bolim']} {s['manba_raqam']}-savol: "
                  f"{s['izoh'] or ''}")
            print(f"      {matn}...")

    # Chizma kerak, lekin yo'q
    yoq = db.execute("SELECT COUNT(*) FROM savollar "
                     "WHERE chizma_shart=1 AND shakl IS NULL").fetchone()[0]
    print(f"\nchizma shart, lekin YO'Q: {yoq}"
          f"{'  <-- tuzatish kerak' if yoq else '  (toza)'}")

    hujjatlar = ILDIZ / "data" / "fzikayangibaza" / "hujjatlar"
    pdflar = sorted(hujjatlar.glob("*.pdf")) if hujjatlar.exists() else []
    if pdflar:
        print(f"\nTAYYOR HUJJATLAR ({len(pdflar)}):")
        for p in pdflar:
            print(f"  {p.stat().st_size / 1024:>7.0f} KB  {p.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
