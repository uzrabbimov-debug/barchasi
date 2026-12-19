# -*- coding: utf-8 -*-
"""Bet raqami bir birlikka siljigan dublikat savollarni o'chiradi.

Ikki agent bir xil savollarni ikki xil konvensiya bilan kiritgan:
biri PDF varaq indeksi (to'g'ri), ikkinchisi kitobdagi BOSMA bet
raqami (PDF indeks + 1). Natijada elektrostatikada 28--58 savollar
bazada ikki nusxada turibdi va hujjatga ikki marta chiqadi.

To'g'ri konvensiya PDF indeksi -- manbadan tekshirilgan: PDF ning
76-varag'ida bosma «77» yozilgan va o'sha varaqda 30-savol turibdi.
Shuning uchun juftlikdan KICHIK betlisi saqlanadi.

    python migrations/dublikat_tozala.py --quruq
    python migrations/dublikat_tozala.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"
# Ikki matn shu darajada o'xshasa -- ayni savol
OXSHASHLIK = 0.90


def sodda(s: str) -> str:
    """Taqqoslash uchun: LaTeX bezaklari va bo'shliqlar olib tashlanadi."""
    s = re.sub(r"\\[a-zA-Z]+|[${}\\]", "", s or "")
    return re.sub(r"[^0-9a-z]+", "", s.lower())


def main() -> int:
    quruq = "--quruq" in sys.argv
    if not quruq:
        zaxira = BAZA.with_name(
            f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
        shutil.copy2(BAZA, zaxira)
        print(f"zaxira: {zaxira.name}")

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT id, manba_bet, manba_raqam, matn, holat, shakl "
                      "FROM savollar ORDER BY manba_bet, manba_raqam").fetchall()

    # Bir xil savol raqami + qo'shni bet
    guruh: dict[int, list] = {}
    for r in rows:
        guruh.setdefault(r["manba_raqam"], []).append(r)

    ochir = []
    for raqam, ro in sorted(guruh.items()):
        for i, a in enumerate(ro):
            for b in ro[i + 1:]:
                if b["manba_bet"] - a["manba_bet"] != 1:
                    continue
                ta, tb = sodda(a["matn"]), sodda(b["matn"])
                if not ta or not tb:
                    continue
                qisqa, uzun = sorted((ta, tb), key=len)
                # oddiy o'xshashlik: qisqasi uzunning ichida yoki
                # boshlanishi 90% ga mos
                bir = sum(x == y for x, y in zip(ta, tb)) / max(len(ta), len(tb))
                if qisqa in uzun or bir >= OXSHASHLIK:
                    ochir.append((b, a))  # kattaroq betli -- ortiqcha

    print(f"topilgan dublikat juftlik: {len(ochir)}")
    for ortiq, asl in ochir:
        belgi = ""
        if ortiq["shakl"] and not asl["shakl"]:
            belgi = "  <-- DIQQAT: ortiqchasida chizma bor, aslida yo'q"
        print(f"  o'chiriladi id={ortiq['id']} (bet {ortiq['manba_bet']}, "
              f"{ortiq['manba_raqam']}-savol) <- saqlanadi id={asl['id']} "
              f"(bet {asl['manba_bet']}){belgi}")
    if not quruq and ochir:
        db.executemany("DELETE FROM savollar WHERE id = ?",
                       [(o["id"],) for o, _ in ochir])
        db.commit()
        print(f"\n{len(ochir)} qator o'chirildi")
    elif quruq:
        print("\n(quruq -- o'chirilmadi)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
