# -*- coding: utf-8 -*-
"""Excel tartibi bo'yicha qaysi qism mavzu navbatda ekanini boshqaradi.

Foydalanuvchi qarori (2026-08-27):
  * navbat AYNAN Excel'dagi tartibda ketadi — 6-sinf, keyin 7-O'zbekiston,
    7-Jahon, ... 11-Jahon;
  * «davom et» -> keyingi bitta qism mavzu;
  * «to'xtamay davom et» -> to'xtatilmaguncha ketma-ket.

NEGA ALOHIDA HOLAT FAYLI. Ilgari holat `rasm_holat.json` da kitob va
dars raqami bilan saqlanardi. U Excel tartibiga bog'lanmagan edi va
«keyingi qism mavzu» degani noaniq bo'lardi. Endi kalit — Excel'dagi
qator ID si, ya'ni yagona va tartibli.

    python tools/qollanma/navbat.py --holat
    python tools/qollanma/navbat.py --keyingi
    python tools/qollanma/navbat.py --tugatildi 1
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import tarix_excel as TE  # noqa: E402

HOLAT = ILDIZ / "data" / "qollanma_navbat.json"


def _holat() -> dict:
    if HOLAT.exists():
        return json.loads(HOLAT.read_text(encoding="utf-8"))
    return {"tugatilgan": [], "izohlar": {}}


def _saqla(h: dict) -> None:
    HOLAT.parent.mkdir(parents=True, exist_ok=True)
    HOLAT.write_text(json.dumps(h, ensure_ascii=False, indent=1),
                     encoding="utf-8")


def keyingi(nechta: int = 1) -> list[dict]:
    """Excel tartibida keyingi tugatilmagan qism mavzular."""
    h = _holat()
    tugatilgan = set(h.get("tugatilgan", []))
    natija = []
    for d in TE.darslar():
        if d["id"] in tugatilgan:
            continue
        natija.append(d)
        if len(natija) >= nechta:
            break
    return natija


def tugatildi(excel_id: int, izoh: str = "") -> None:
    h = _holat()
    if excel_id not in h.setdefault("tugatilgan", []):
        h["tugatilgan"].append(excel_id)
        h["tugatilgan"].sort()
    if izoh:
        h.setdefault("izohlar", {})[str(excel_id)] = izoh
    _saqla(h)


def cmd_holat() -> None:
    ds = TE.darslar()
    h = _holat()
    tugatilgan = set(h.get("tugatilgan", []))
    print("Excel'da jami qism mavzu : %d" % len(ds))
    print("Tugatilgan               : %d" % len(tugatilgan))
    print("Qolgan                   : %d" % (len(ds) - len(tugatilgan)))
    keyin = keyingi(1)
    if keyin:
        d = keyin[0]
        print("\nNAVBATDAGI:")
        print("  ID %d  %s" % (d["id"], d["bolim"]))
        print("  Mavzu      : %s" % d["mavzu"])
        print("  Qism mavzu : %s" % d["qism_mavzu"])
        print("  Kitob beti : %s" % d["kitob_beti"])
    else:
        print("\nHAMMASI TUGATILDI")


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--holat", action="store_true")
    p.add_argument("--keyingi", type=int, nargs="?", const=1)
    p.add_argument("--tugatildi", type=int)
    p.add_argument("--izoh", default="")
    a = p.parse_args(argv)

    if a.tugatildi:
        tugatildi(a.tugatildi, a.izoh)
        print("Tugatildi deb belgilandi: ID %d" % a.tugatildi)
        return 0
    if a.keyingi:
        for d in keyingi(a.keyingi):
            print("ID %-4d %-30s b%-4s %s"
                  % (d["id"], d["bolim"], d["kitob_beti"], d["qism_mavzu"]))
        return 0
    cmd_holat()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
