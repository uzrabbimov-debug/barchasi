# -*- coding: utf-8 -*-
"""Eskirgan «rangli kalit» nizo belgilarini olib tashlaydi.

NEGA: `rangli_kalit_solishtiruv.py` birinchi marta `kalitlar_rangdan()` ning
DASTLABKI, ZAIF versiyasi bilan yurgizilgan. U faqat run matni butunlay
variant harfidan iborat bo'lgan holatni ko'rar, run'lar bo'lingan yoki
javob MATNI bo'yalgan holatlarni esa o'tkazib yuborardi — natijada chala
kalit chiqib, TO'G'RI javoblar «javob nizosi» deb belgilangan.
`mavzu-molekulyar` buni `2.14` da topdi: 11 ta to'g'ri javob soxta
belgilangan edi.

Bu skript belgilangan har qatorni HOZIRGI ajratuvchi bilan qayta
solishtiradi va endi mos kelganlarni navbatdan chiqaradi. Boshqa sabab
(chizma, usul, variant) bo'lsa qator navbatda QOLADI.

    python migrations/rangli_kalit_tozalash.py           # ko'rsatadi
    python migrations/rangli_kalit_tozalash.py --yoz     # yozadi
"""
from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import docx_extract as D          # noqa: E402
import subject as S               # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"
BELGI = "rangli kalit solishtiruvi"
IZOH = re.compile(r";?\s*rangli kalit solishtiruvi: baza=[A-F], manba=[A-F]")


def _fayllar():
    for papka in S.docx_manbalari(4):
        for f in sorted(papka.rglob("*.docx")):
            if f.name.startswith("~$") or "KALIT" in f.name.upper():
                continue
            yield f


def yugur(yoz: bool) -> int:
    conn = sqlite3.connect(BAZA, timeout=120)
    conn.row_factory = sqlite3.Row
    tozalandi = qoldi = 0
    try:
        for fayl in _fayllar():
            rows = conn.execute(
                "SELECT id, source_number, answer_key, qc_notes,"
                "       needs_human_reason"
                "  FROM question_bank_v2"
                " WHERE subject_id = 4 AND qc_notes LIKE ?"
                "   AND replace(source_pdf, '\\', '/') LIKE ?",
                (f"%{BELGI}%", '%/' + fayl.name + '%')).fetchall()
            if not rows:
                continue
            try:
                kalit = D.kalitlar_rangdan(fayl)
            except Exception as e:                       # noqa: BLE001
                print(f"  ! {fayl.name[:44]}: {type(e).__name__}: {e}")
                continue
            for r in rows:
                try:
                    n = int(r["source_number"])
                except (TypeError, ValueError):
                    continue
                manba = kalit.get(n)
                javob = (r["answer_key"] or "").strip().upper()
                # Faqat HOZIRGI kalit MAVJUD va MOS bo'lgandagina tozalanadi.
                # Kalit topilmasa qator tegilmaydi: belgining sababi boshqa
                # manba (masalan agentning jadval kaliti) bo'lishi mumkin va
                # haqiqiy nizoni jimgina yopib yuborish eng yomon natija.
                if manba is None or manba != javob:
                    qoldi += 1
                    continue
                tozalandi += 1
                sabab = "; ".join(
                    x for x in (r["needs_human_reason"] or "").split("; ")
                    if x and x != "javob nizosi")
                izoh = IZOH.sub("", r["qc_notes"] or "").strip("; ")
                holat = "needs_human" if sabab else "qc_passed"
                print(f"  {r['id']:>7}  {fayl.name[:38]:<38} #{n:<3} "
                      f"-> {holat}")
                if yoz:
                    conn.execute(
                        "UPDATE question_bank_v2"
                        "   SET qc_answer = 'pass',"
                        "       status = ?,"
                        "       needs_human_reason = ?,"
                        "       qc_notes = ?"
                        " WHERE id = ?",
                        (holat, sabab or None, izoh, r["id"]))
        if yoz:
            conn.commit()
    finally:
        conn.close()
    print(f"\nEskirgan belgi tozalandi: {tozalandi}, haqiqiy nizo: {qoldi}")
    if not yoz:
        print("Yozish uchun: --yoz")
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--yoz", action="store_true")
    return yugur(p.parse_args(argv).yoz)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
