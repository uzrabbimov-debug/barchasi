# -*- coding: utf-8 -*-
"""Har bir 6-sinf mavzusi uchun 20 savollik test varaqasi (PDF).

Manba — `6_sinf_qadimgi_dunyo_tarixi_har_mavzu_20_test.docx`: 49 mavzu,
har biriga 20 ta savol va mavzu oxirida javob kaliti. Sarlavhalar
darslikdagi dars nomlarining o'zi, shuning uchun testni mavzuga bog'lash
uchun hech qanday taxmin kerak emas (matn o'xshashligi bilan bog'lash
54% aniqlik bergan edi — bu yerda 100%).

    python tools/qollanma/tarix_mavzu_testi.py            # hammasi
    python tools/qollanma/tarix_mavzu_testi.py --dan 1 --gacha 10
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))
sys.path.insert(0, str(ILDIZ / "tools" / "qollanma"))

import tarix_har_mavzu_20 as H        # noqa: E402
import test_varaq as TV               # noqa: E402

MANBA_NOMI = "6-sinf Qadimgi dunyo tarixi — har mavzu bo'yicha 20 ta test"


def slug(s: str) -> str:
    s = re.sub(r"^\s*\d{1,2}(\s*[–—-]\s*\d{1,2})?\s*-?\s*§\s*\.?\s*", "", s)
    s = (s.replace("‘", "").replace("’", "").replace("'", "")
         .replace("ʻ", "").lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:52]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dan", type=int, default=1)
    p.add_argument("--gacha", type=int, default=49)
    a = p.parse_args()
    jami = 0
    for b in H.oqi():
        if not a.dan <= b["tartib"] <= a.gacha:
            continue
        savollar = [s for s in b["savollar"] if TV.sifatli(s)]
        partiya = {"test_fayli": MANBA_NOMI, "kalit_fayli": None,
                   "savollar": b["savollar"]}
        nom = "6sinf-test-%02d-%s" % (b["tartib"], slug(b["nom"]))
        sarlavha = "%d-mavzu: %s" % (b["tartib"], re.sub(
            r"^\s*\d{1,2}(\s*[–—-]\s*\d{1,2})?\s*-?\s*§\s*\.?\s*", "", b["nom"]))
        manba = ("Qamrov: %s  ·  %d ta savol, javobi belgilangan"
                 % (b["qamrov"].lower(), len(savollar)))
        yol = TV.yasa(partiya, nom=nom, sarlavha=sarlavha, manba=manba)
        if yol is None:
            print("%2d. kalitli savol yo'q" % b["tartib"])
            continue
        jami += len(savollar)
        print("%2d. %-58s %2d savol" % (b["tartib"], yol.name, len(savollar)))
    print("\nJami %d savol" % jami)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
