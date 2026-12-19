# -*- coding: utf-8 -*-
"""Darslik betlaridan illyustratsiyalarni ajratib oladi.

Qo'llanma varaqasidagi suratlar avval DARSLIKDAN olinadi (foydalanuvchi
qarori 2026-08-27) — ular mavzuga aniq mos, bepul va uslubi darslik
bilan bir xil. Faqat mos rasm bo'lmagandagina AI bilan yasaladi.

IKKI XIL RASM. PDF ichida ikki toifa obyekt bor:

  * `564x806` o'lchamli, har betda takrorlanadigan obyekt — bu betning
    FON skani yoki suv belgisi qatlami, illyustratsiya emas.
  * kichikroq, betdan-betga o'zgaradigan obyektlar — haqiqiy rasmlar.

Shuning uchun ajratishda fon o'lchami chetlanadi: u har betda bir xil
takrorlanadi va uni rasm deb olish qo'llanmaga betning nusxasini
tiqishtirardi.

    python tools/qollanma/rasm_ajrat.py "6-sinf" 8 17
    python tools/qollanma/rasm_ajrat.py "6-sinf" 8 17 --eng-kichik 150
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image
import io as _io

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import tarix_darslik as TD  # noqa: E402

CHIQISH = ILDIZ / "data" / "qollanma_rasmlari"

# Betdan-betga TAKRORLANADIGAN o'lcham fon hisoblanadi. Chegara: bir xil
# o'lchamli obyekt betlarning yarmidan ko'pida uchrasa — u fon.
FON_ULUSH = 0.5


def _fon_olchamlari(d: fitz.Document, boshi: int, oxiri: int) -> set:
    import collections
    hisob = collections.Counter()
    betlar = 0
    for bet in range(boshi, oxiri + 1):
        if not 1 <= bet <= d.page_count:
            continue
        betlar += 1
        korilgan = set()
        for x in d[bet - 1].get_images(full=True):
            try:
                info = d.extract_image(x[0])
            except Exception:                            # noqa: BLE001
                continue
            korilgan.add((info["width"], info["height"]))
        hisob.update(korilgan)
    return {o for o, n in hisob.items() if betlar and n / betlar > FON_ULUSH}


def ajrat(kitob: str, boshi: int, oxiri: int, eng_kichik: int = 180) -> list[dict]:
    yol = TD.pdf_yoli(kitob)
    if not yol:
        mos = [y for y in TD.manbalar() if kitob.lower() in y.lower()]
        if len(mos) != 1:
            raise SystemExit("kitob aniq emas: %d ta mos" % len(mos))
        yol = mos[0]
    d = fitz.open(yol)
    fon = _fon_olchamlari(d, boshi, oxiri)

    CHIQISH.mkdir(parents=True, exist_ok=True)
    natija = []
    for bet in range(boshi, oxiri + 1):
        if not 1 <= bet <= d.page_count:
            continue
        for k, x in enumerate(d[bet - 1].get_images(full=True), start=1):
            try:
                info = d.extract_image(x[0])
            except Exception:                            # noqa: BLE001
                continue
            w, h = info["width"], info["height"]
            if (w, h) in fon:
                continue
            if w < eng_kichik or h < eng_kichik:
                continue
            # BO'SH BEZAKNI CHETLASH. O'lcham filtri yetarli emas:
            # 145x174 li «rasm» butunlay och sariq bezak bo'lib chiqdi
            # va qo'llanmada bo'sh katak bo'lib ko'rindi (2026-08-27).
            # Mazmunli rasmda yorug'lik tarqalishi keng bo'ladi.
            try:
                kul = Image.open(_io.BytesIO(info["image"])).convert("L")
                if float(np.asarray(kul, dtype=np.float32).std()) < 18:
                    continue
            except Exception:                        # noqa: BLE001
                pass
            nom = "b%03d_%d.%s" % (bet, k, info["ext"])
            (CHIQISH / nom).write_bytes(info["image"])
            natija.append({"bet": bet, "fayl": nom, "en": w, "bo": h})
    d.close()
    return natija


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob")
    p.add_argument("boshi", type=int)
    p.add_argument("oxiri", type=int)
    p.add_argument("--eng-kichik", type=int, default=180)
    a = p.parse_args(argv)

    rasmlar = ajrat(a.kitob, a.boshi, a.oxiri, a.eng_kichik)
    print("Ajratildi: %d ta  ->  %s" % (len(rasmlar), CHIQISH))
    for r in rasmlar:
        print("   b%-4d %-16s %dx%d" % (r["bet"], r["fayl"], r["en"], r["bo"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
