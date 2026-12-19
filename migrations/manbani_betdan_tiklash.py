# -*- coding: utf-8 -*-
"""Savollarning `manba_id` sini `bet` oralig'iga qarab tiklaydi.

Sabab. Import ilgari butun JSON faylga BITTA manba yozardi. Agentlar
esa mavzuni to'ldirish uchun bir necha to'plamdan savol yig'adi --
natijada Innova va Usmonov savollari «Ruziyev mavzuli testlar» deb
belgilanib qolgan.

Manba nomi mahsulotning sifat da'vosi qismi: savol qayerdan
kelganini bilmasak, kalit ishonchliligini ham baholay olmaymiz.
`bet` oralig'i esa manbani aniq bildiradi (`tools/materials/manbalar.py`).

DTM kitobining qatorlariga TEGILMAYDI -- ular `bolim` ustuni bilan
ajralib turadi va ularning `bet` i haqiqiy varaq indeksi.

    python migrations/manbani_betdan_tiklash.py --quruq
    python migrations/manbani_betdan_tiklash.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
from manbalar import manba_nomi, manba_yoli  # noqa: E402

BAZA = ILDIZ / "data" / "fzikayangibaza" / "fizika.db"


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    hozirgi = {r["id"]: r["nom"] for r in db.execute("SELECT id, nom "
                                                     "FROM manbalar")}
    kerak: dict[str, int] = {}
    ozgarish, sanoq = [], Counter()
    for r in db.execute("SELECT id, manba_id, manba_bet, manba_raqam, bolim, "
                        "qism_mavzu FROM savollar WHERE bolim IS NULL"):
        try:
            nom = manba_nomi(r["manba_bet"])
        except ValueError as x:
            print(f"  ? bet={r['manba_bet']} ({r['qism_mavzu']}): {x}")
            return 1
        if hozirgi.get(r["manba_id"]) == nom:
            continue
        kerak.setdefault(nom, 0)
        ozgarish.append((nom, r["id"]))
        sanoq[f"{hozirgi.get(r['manba_id'])} -> {nom}"] += 1

    print(f"tuzatiladigan qator: {len(ozgarish)}")
    for k, v in sanoq.most_common():
        print(f"  {v:>5}  {k}")
    if not ozgarish:
        print("hammasi joyida")
        return 0
    if quruq:
        print("(quruq -- yozilmadi)")
        return 0

    zaxira = BAZA.with_name(f"fizika.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print(f"zaxira: {zaxira.name}")

    nom_id: dict[str, int] = {}
    for nom in kerak:
        r = db.execute("SELECT id FROM manbalar WHERE nom = ?",
                       (nom,)).fetchone()
        if not r:
            db.execute("INSERT INTO manbalar (nom, yol) VALUES (?, ?)",
                       (nom, manba_yoli(nom)))
            r = db.execute("SELECT id FROM manbalar WHERE nom = ?",
                           (nom,)).fetchone()
            print(f"  yangi manba: {nom}")
        nom_id[nom] = r["id"]

    db.executemany("UPDATE savollar SET manba_id = ? WHERE id = ?",
                   [(nom_id[nom], sid) for nom, sid in ozgarish])
    db.commit()
    print(f"{len(ozgarish)} qator tuzatildi\n")
    for r in db.execute("SELECT m.nom, COUNT(*) n FROM savollar s "
                        "JOIN manbalar m ON m.id = s.manba_id "
                        "GROUP BY 1 ORDER BY 2 DESC"):
        print(f"  {r['n']:>5}  {r['nom']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
