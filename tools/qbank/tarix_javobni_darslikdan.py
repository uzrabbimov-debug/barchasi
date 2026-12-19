# -*- coding: utf-8 -*-
"""Test javobini DARSLIK MATNIDAN topish (taxmin emas, dalil bilan).

NEGA. Tarixda 954 ta savol tayyor, lekin rasmiy javob varaqasi yo'q
(«Majburiy Fanlar 600 ta TEST», «Milliy Sertifikat namunasidagi testlar»
va 6-sinf MS to'plamlari). Egasining qarori 06.09.2026: javob
DARSLIKDAN topilsin, o'ylab topilmasin (`docs/TARIX-QARORLAR.md`).

QANDAY. To'g'ri variant darslikda savol bilan BIR JOYDA turadi:
«Marafon jangi» degan javob «yunon-fors urushlari» matnining ichida
uchraydi, «Vena jangi» esa umuman uchramaydi. Shuning uchun har variant
uchun quyidagi izlanadi:

    savoldagi nodir so'z  VA  variant matni  bitta betda birga bormi

Ball ikkalasining kamdan-kam uchrashiga qarab beriladi (idf): «jang»
hamma betda bor, «Plateya» esa bittasida.

ISHONCH. Usul o'lchanadi: kaliti RASMIY ma'lum 266 savolda sinaladi va
necha foizini to'g'ri topgani ko'rsatiladi. Chegara shu o'lchovdan
tanlanadi — «tuyuldi» degan javob bazaga tushmaydi.

    python tools/qbank/tarix_javobni_darslikdan.py --sinov
    python tools/qbank/tarix_javobni_darslikdan.py --top --sinf 6 --chiqish data/tarix_javob_6sinf.json
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
MATN = ILDIZ / "data" / "tarix_darslik_matn"
KITOBLAR = ILDIZ / "mavzularboyicha" / "tarix"
QIDIRUV = ILDIZ / "data" / "tarix_javob_qidiruv.json"

FAYLLAR = {
    6: ["yangikitob/6-sinf Qadimgi dunyo tarixi. Yangi darslik kitob.pdf"],
    7: ["yangikitob/7-sinf O'zbekiston tarix - 2022.pdf",
        "yangikitob/7-sinf Jahon tarixi - 2022.pdf"],
    8: ["yangikitob/8 uzb 2023 @Tarixchi_Usmonov.pdf",
        "yangikitob/8-Jahon tarixi - 2024           [To'xtayev_Alpomish].pdf"],
    9: ["yangikitob/9-Oʼzbekiston tarixi 2024  [Toʼxtayev_Alpomish].pdf",
        "yangikitob/9-sinf jahon tarixi 2024.pdf"],
    10: ["yangikitob/10-Oʼzbekiston tarixi 2022  [Toʼxtayev_Alpomish].pdf",
         "yangikitob/10-Jahon tarixi 2022  [Toʼxtayev_Alpomish].pdf"],
    11: ["maktab darsliklari/11-sinf 11-Sinf O‘zbekiston tarixi.pdf",
         "maktab darsliklari/11-sinf 11-Sinf Jahon tarixi.pdf"],
}

QISQA = 4


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or ""))
    for a in "‘’ʼ`´":
        s = s.replace(a, "'")
    s = re.sub(r"[^A-Za-z0-9']+", " ", s)
    return s.lower()


def belgilar(s: str) -> set[str]:
    t = norm(s)
    return ({w for w in t.split() if len(w) >= QISQA}
            | set(re.findall(r"\b\d{3,4}\b", t)))


def betlar(sinflar: list[int]) -> list[tuple[str, set[str]]]:
    """[(manba nomi, bet belgilari)] — qidiruv maydoni."""
    natija = []
    for sinf in sinflar:
        for nisbiy in FAYLLAR.get(sinf, []):
            yol = KITOBLAR / nisbiy
            if not yol.exists():
                continue
            hujjat = fitz.open(yol)
            nom = Path(nisbiy).name
            for i in range(hujjat.page_count):
                natija.append((f"{nom}, {i + 1}-bet",
                               belgilar(hujjat[i].get_text())))
            hujjat.close()
    return natija


def ogirlik(maydon: list[tuple[str, set[str]]]) -> dict[str, float]:
    df = Counter()
    for _nom, b in maydon:
        df.update(b)
    n = len(maydon)
    return {w: math.log(n / (1 + c)) for w, c in df.items()}


def javobni_top(savol: dict, maydon, og) -> tuple[str | None, float, float, str]:
    """(harf, ball, ikkinchi ball, dalil beti)."""
    sb = belgilar(savol["stem"])
    ballar = []
    for harf, matn in (savol.get("variantlar") or {}).items():
        vb = belgilar(matn)
        if not vb:
            ballar.append((0.0, harf, ""))
            continue
        eng, dalil = 0.0, ""
        for nom, bet in maydon:
            v = vb & bet
            if not v:
                continue
            s = sb & bet
            # IKKALASI HAM BO'LSIN. Faqat variant uchragan bet dalil emas:
            # «Vena» so'zi kitobning boshqa bo'limida ham chiqadi.
            ball = (sum(og.get(w, 0.0) for w in v)
                    * (1.0 + sum(og.get(w, 0.0) for w in s)))
            if ball > eng:
                eng, dalil = ball, nom
        ballar.append((eng, harf, dalil))
    if not ballar:
        return None, 0.0, 0.0, ""
    ballar.sort(key=lambda x: -x[0])
    eng = ballar[0]
    ikki = ballar[1][0] if len(ballar) > 1 else 0.0
    return eng[1], eng[0], ikki, eng[2]


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--sinov", action="store_true",
                   help="kaliti ma'lum savollarda aniqlikni o'lchash")
    p.add_argument("--top", action="store_true")
    p.add_argument("--sinf", type=int, action="append")
    p.add_argument("--chiqish")
    p.add_argument("--chek", type=float, default=0.0)
    p.add_argument("--nisbat", type=float, default=1.0)
    a = p.parse_args()
    if not (a.sinov or a.top):
        p.error("--sinov yoki --top bering")

    sinflar = a.sinf or [6]
    print(f"Qidiruv maydoni: {sinflar}-sinf darsliklari…")
    maydon = betlar(sinflar)
    og = ogirlik(maydon)
    print(f"  {len(maydon)} bet, {len(og)} belgi")

    manba = json.loads(QIDIRUV.read_text(encoding="utf-8"))

    if a.sinov:
        natija = []
        for s in manba["kalitli"]:
            harf, ball, ikki, dalil = javobni_top(s, maydon, og)
            natija.append((harf == s["kalit"], ball, ikki))
        print(f"\nSinov: {len(natija)} ta rasmiy kalitli savol")
        for chek in (0, 20, 50, 100, 200):
            for nisbat in (1.0, 1.5, 2.0):
                tan = [x for x in natija
                       if x[1] >= chek and x[1] >= x[2] * nisbat]
                if len(tan) < 10:
                    continue
                print(f"  ball>={chek:<4} ustunlik x{nisbat}: "
                      f"qamrov {len(tan):>3}/{len(natija)} "
                      f"aniqlik {sum(1 for x in tan if x[0]) * 100 // len(tan)}%")
        return 0

    topildi = []
    for s in manba["kalitsiz"]:
        harf, ball, ikki, dalil = javobni_top(s, maydon, og)
        if harf and ball >= a.chek and ball >= ikki * a.nisbat:
            topildi.append({**s, "kalit": harf, "ball": round(ball, 1),
                            "dalil": dalil})
    print(f"\nJavobi topildi: {len(topildi)} / {len(manba['kalitsiz'])}")
    if a.chiqish:
        Path(a.chiqish).write_text(
            json.dumps(topildi, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Yozildi:", a.chiqish)
    return 0


if __name__ == "__main__":
    sys.exit(main())
