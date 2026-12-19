# -*- coding: utf-8 -*-
"""Barcha yangi tarix darsliklarini ajratadi va JSON ga yozadi.

KESH NEGA KERAK. `9-sinf jahon tarixi 2024.pdf` da o'rnatilgan shrift
buzuq (`FT_New_Memory_Face(SourceSans3-Italic): unknown file format`).
PyMuPDF uni betiga ~12 soniya sarflaydi — boshqa kitoblarda 0.1 s.
O'lchandi: shu bitta kitob **2122 soniya (35 daqiqa)** oladi, qolgan
o'nta kitob birgalikda ~3 daqiqa.

Ajratish qoidasi har o'zgarganda hammasini qaytadan o'qish 35 daqiqani
qayta sarflaydi va ish sekinlashadi. Shuning uchun har kitob natijasi
alohida keshlanadi. Kesh kaliti — PDF ning hajmi va o'zgartirilgan
vaqti, va AJRATUVCHI MODUL matnining nazorat summasi: qoida o'zgarsa
kesh o'z-o'zidan bekor bo'ladi.

    python tools/qbank/tarix_darslik_ajrat.py
    python tools/qbank/tarix_darslik_ajrat.py --keshsiz
"""
from __future__ import annotations

import argparse
import dataclasses
import glob
import hashlib
import json
import sys
import time
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_darslik as TD  # noqa: E402

CHIQISH = ILDIZ / "data" / "tarix_darslik_xom.json"
KESH = ILDIZ / "data" / "tarix_darslik_kesh"


def _qoida_summasi() -> str:
    """Ajratuvchi modul matnining summasi — qoida o'zgarsa kesh bekor."""
    matn = (Path(TD.__file__).read_bytes())
    return hashlib.sha256(matn).hexdigest()[:16]


def _kesh_kaliti(pdf: Path, qoida: str) -> str:
    st = pdf.stat()
    xom = "%s|%d|%d|%s" % (pdf.name, st.st_size, int(st.st_mtime), qoida)
    return hashlib.sha256(xom.encode("utf-8")).hexdigest()[:20]


def kitob(pdf: Path, qoida: str, keshsiz: bool) -> tuple[list[dict], bool]:
    """(savollar, keshdan olindimi)"""
    fayl = KESH / (_kesh_kaliti(pdf, qoida) + ".json")
    if not keshsiz and fayl.exists():
        return json.loads(fayl.read_text(encoding="utf-8")), True
    ss = [dataclasses.asdict(s) for s in TD.savollar(str(pdf))]
    KESH.mkdir(parents=True, exist_ok=True)
    fayl.write_text(json.dumps(ss, ensure_ascii=False), encoding="utf-8")
    return ss, False


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--keshsiz", action="store_true")
    args = p.parse_args(argv)

    qoida = _qoida_summasi()
    hammasi: list[dict] = []
    for yol in TD.manbalar():
        pdf = ILDIZ / yol
        t0 = time.time()
        try:
            ss, keshdan = kitob(pdf, qoida, args.keshsiz)
        except Exception as e:                          # noqa: BLE001
            print("XATO %-42s %s" % (pdf.name[:40], str(e)[:50]), flush=True)
            continue
        hammasi.extend(ss)
        print("%-44s %4d savol  %6.1fs%s" % (
            pdf.name[:42], len(ss), time.time() - t0,
            "  (kesh)" if keshdan else ""), flush=True)

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text(json.dumps(hammasi, ensure_ascii=False, indent=1),
                       encoding="utf-8")
    print("-" * 58, flush=True)
    print("JAMI: %d  ->  %s" % (len(hammasi), CHIQISH), flush=True)
    print("  rasmga tayanadi:", sum(1 for s in hammasi if s["rasmli"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
