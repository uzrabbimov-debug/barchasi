# -*- coding: utf-8 -*-
"""Bitta darsning BARCHA betlari matnini beradi.

Excel uchun savol turlari ham, bankka kiritiladigan MCQ ham DARSNING
matnidan chiqadi. Shuning uchun dars bir marta o'qiladi va ikki ishga
xizmat qiladi (foydalanuvchi qarori 2026-08-26: «ikkalasi parallel»).

Dars chegarasi mundarijadan olinadi: shu darsning beti — keyingi
darsning betidan bitta oldingacha.

    python tools/qbank/tarix_dars_matni.py "7-sinf Jahon" 1
    python tools/qbank/tarix_dars_matni.py "7-sinf Jahon" --royxat
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_darslik as TD  # noqa: E402

MUNDARIJA = ILDIZ / "data" / "tarix_mundarija.json"
TIKLANGAN = ILDIZ / "data" / "tarix_dars_betlari.json"


def _tiklangan_darslar(kitob: str) -> list[dict] | None:
    """`tarix_dars_beti.py` tiklagan betlar, bo'lsa.

    Uch darslikning mundarijasida bet raqami umuman yo'q va quyidagi
    `kitob_beti` filtri ularni BO'SH qoldirardi — 105 dars quvurdan
    tushib qolgan edi. Betlar kitob matnidan tiklanadi.
    """
    if not TIKLANGAN.exists():
        return None
    for r in json.loads(TIKLANGAN.read_text(encoding="utf-8")):
        if r["kitob"] == kitob and r.get("darslar"):
            return [dict(x) for x in r["darslar"]]
    return None


def kitob_darslari(kalit: str) -> tuple[str, list[dict]]:
    """(fayl nomi, darslar). Dars chegaralari hisoblab qo'yiladi."""
    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    # AYNAN mos kelgan nom ustun. Eski nashrdagi «11-sinf Jahon
    # tarixi.pdf» yangi nashrdagi «11-sinf 11-Sinf Jahon tarixi.pdf»
    # ning ICHIDA turadi va bo'lak bo'yicha qidiruv ikkalasini ham
    # topib «kitob aniq emas» deb to'xtardi — 11-sinf butunlay
    # o'tkazib yuborilardi (2026-09-04).
    mos = [r for r in mund if r["kitob"] == kalit]
    if not mos:
        mos = [r for r in mund if kalit.lower() in r["kitob"].lower()]
    if len(mos) != 1:
        raise SystemExit("kitob aniq emas: %d ta mos keldi" % len(mos))
    r = mos[0]
    xs = [x for x in r["darslar"] if x.get("tur") != "bolim"
          and x.get("kitob_beti")]
    if not xs:
        xs = _tiklangan_darslar(r["kitob"]) or []
    for i, x in enumerate(xs):
        keyingi = xs[i + 1]["kitob_beti"] if i + 1 < len(xs) else None
        x["oxirgi_bet"] = (keyingi - 1) if keyingi else x["kitob_beti"] + 5
    return r["kitob"], xs


def dars_matni(kitob: str, boshi: int, oxiri: int) -> str:
    yol = TD.pdf_yoli(kitob)
    if not yol:
        raise SystemExit("PDF topilmadi: " + kitob)
    d = fitz.open(yol)
    bolaklar = []
    for i in range(boshi, min(oxiri, d.page_count) + 1):
        if i < 1:
            continue
        xom = d[i - 1].get_text("text", sort=True).replace("\n", " ")
        toza = TD._tozala(xom)
        if toza:
            bolaklar.append("[%d-bet] %s" % (i, toza))
    d.close()
    return "\n\n".join(bolaklar)


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob")
    p.add_argument("dars", nargs="?", type=int,
                   help="darsning tartib raqami (ro'yxatdagi o'rni, 1 dan)")
    p.add_argument("--royxat", action="store_true")
    a = p.parse_args(argv)

    kitob, darslar = kitob_darslari(a.kitob)
    if a.royxat or not a.dars:
        print("KITOB:", kitob)
        for i, x in enumerate(darslar, start=1):
            print("  %2d) b%-4d-%-4d %s"
                  % (i, x["kitob_beti"], x["oxirgi_bet"], x["nom"][:64]))
        return 0

    if not 1 <= a.dars <= len(darslar):
        raise SystemExit("dars raqami 1..%d oralig'ida" % len(darslar))
    x = darslar[a.dars - 1]
    print("KITOB: %s" % kitob)
    print("DARS %d: %s   (b%d-%d)"
          % (a.dars, x["nom"], x["kitob_beti"], x["oxirgi_bet"]))
    print("=" * 72)
    print(dars_matni(kitob, x["kitob_beti"], x["oxirgi_bet"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
