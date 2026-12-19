# -*- coding: utf-8 -*-
"""Qo'llanma varaqasini PDF qilishdan OLDIN tekshiradi.

NEGA KERAK. Varaq bo'sh rasm kataklari bilan ham muvaffaqiyatli
yasaladi — HTML to'g'ri, PDF chiqadi, xato yo'q. Nuqson faqat varaqni
KO'RGANDA seziladi: jadvalda oq katak turadi. Foydalanuvchi 2026-08-28
da aynan shuni ko'rsatdi: «rasmlar qolib ketmasin, bir-ikkita joyda
qolib ketgan».

Bu savol bankasidagi `gates.py` ning varaq uchun ekvivalenti.

DARVOZALAR:
    bosh_katak   rasm katagi bo'sh qolmagan
    rasm_bor     ko'rsatilgan rasm fayli mavjud
    tasdiqlangan AI rasmi `rasm_darvoza` dan o'tgan
    takror       bir rasm bitta varaqda ikki marta ishlatilmagan
    imlo         matnda kirill harfi va xom apostrof yo'q

    python tools/qollanma/varaq_darvoza.py data/qollanma/6sinf_id04.json
    python tools/qollanma/varaq_darvoza.py --hammasi
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
RASMLAR = ILDIZ / "data" / "qollanma_rasmlari"
AI_RASMLAR = ILDIZ / "data" / "mavzu_rasmlari"
DAFTAR = ILDIZ / "data" / "rasm_daftar.json"

KIRILL = re.compile(r"[Ѐ-ӿ]")
XOM_APOSTROF = re.compile(r"[‗ʻʼ]")

# Rasm katagi bo'lgan blok turlari va katak yo'llari.
RASMLI_BLOK = ("rasmlar", "jadval2", "bosqich", "taqqos", "asosiy_rasm")


class Natija:
    def __init__(self, nom: str):
        self.nom, self.buzilish = nom, []

    def buzildi(self, m: str) -> None:
        self.buzilish.append(m)


def _kataklar(d: dict):
    """(joy, fayl) juftliklari — varaqdagi HAR rasm katagi.

    `rasmsiz: true` deb belgilangan blok yoki tomon O'TKAZIB YUBORILADI.
    Ba'zi jadvallar ataylab matnli bo'ladi (manzilgohlar ro'yxati,
    atamalar jadvali) va ularga rasm qo'yish mazmunga zid. Belgi
    MAJBURIY: uni yozmasdan katakni bo'sh qoldirish — unutish, va
    darvoza aynan shuni ushlaydi.
    """
    for i, b in enumerate(d.get("bloklar", []), start=1):
        t = b.get("tur")
        if b.get("rasmsiz"):
            continue
        if t == "asosiy_rasm":
            yield ("blok%d asosiy_rasm" % i, b.get("fayl", ""))
        elif t == "rasmlar":
            for j, x in enumerate(b.get("qatorlar", []), start=1):
                yield ("blok%d rasmlar #%d (%s)" % (i, j, x.get("sarlavha", "")),
                       x.get("fayl", ""))
        elif t == "bosqich":
            for j, x in enumerate(b.get("qatorlar", []), start=1):
                if x.get("rasmsiz"):
                    continue
                yield ("blok%d bosqich #%d" % (i, j), x.get("fayl", ""))
        elif t == "jadval2":
            for tomon in ("chap", "ong"):
                if b.get(tomon, {}).get("rasmsiz"):
                    continue
                for j, x in enumerate(b.get(tomon, {}).get("qatorlar", []),
                                      start=1):
                    if x.get("rasmsiz"):
                        continue
                    yield ("blok%d jadval2 %s #%d (%s)"
                           % (i, tomon, j, x.get("nom", "")), x.get("fayl", ""))
        elif t == "taqqos":
            for tomon in ("chap", "ong"):
                if b.get(tomon, {}).get("rasmsiz"):
                    continue
                yield ("blok%d taqqos %s (%s)"
                       % (i, tomon, b.get(tomon, {}).get("sarlavha", "")),
                       b.get(tomon, {}).get("fayl", ""))


def _matnlar(d: dict):
    for b in d.get("bloklar", []):
        for k in ("matn",):
            if b.get(k):
                yield b[k]
        for x in b.get("qatorlar", []):
            for k in ("matn", "izoh", "nom", "yorliq", "sarlavha"):
                if x.get(k):
                    yield x[k]
        for tomon in ("chap", "ong"):
            t = b.get(tomon)
            if isinstance(t, dict):
                for k in ("matn", "izoh", "sarlavha"):
                    if t.get(k):
                        yield t[k]
                for x in t.get("qatorlar", []):
                    for k in ("nom", "izoh"):
                        if x.get(k):
                            yield x[k]


def _rasm_yoli(nom: str) -> Path | None:
    for p in (RASMLAR / nom, AI_RASMLAR / nom,
              AI_RASMLAR / "xom" / (Path(nom).stem + ".png")):
        if p.exists():
            return p
    return None


def tekshir(d: dict) -> list[Natija]:
    kataklar = list(_kataklar(d))

    bosh = Natija("bosh_katak")
    for joy, fayl in kataklar:
        if not fayl:
            bosh.buzildi("BO'SH: %s" % joy)

    mavjud = Natija("rasm_bor")
    for joy, fayl in kataklar:
        if fayl and _rasm_yoli(fayl) is None:
            mavjud.buzildi("fayl topilmadi: %s (%s)" % (fayl, joy))

    tasdiq = Natija("tasdiqlangan")
    daftar = json.loads(DAFTAR.read_text(encoding="utf-8")) if DAFTAR.exists() else {}
    for joy, fayl in kataklar:
        if not fayl:
            continue
        kalit = Path(fayl).stem + ".png"
        if kalit in daftar and daftar[kalit].get("holat") != "tasdiqlandi":
            tasdiq.buzildi("tasdiqlanmagan AI rasmi: %s (holat: %s)"
                           % (fayl, daftar[kalit].get("holat")))

    takror = Natija("takror")
    korilgan: dict[str, str] = {}
    for joy, fayl in kataklar:
        if not fayl:
            continue
        if fayl in korilgan:
            takror.buzildi("%s ikki marta: %s va %s"
                           % (fayl, korilgan[fayl], joy))
        else:
            korilgan[fayl] = joy

    imlo = Natija("imlo")
    for m in _matnlar(d):
        if KIRILL.search(m):
            imlo.buzildi("kirill harfi: %s" % m[:60])
        if XOM_APOSTROF.search(m):
            imlo.buzildi("xom apostrof: %s" % m[:60])

    return [bosh, mavjud, tasdiq, takror, imlo]


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("fayl", nargs="?")
    p.add_argument("--hammasi", action="store_true")
    a = p.parse_args(argv)

    fayllar = (sorted(glob.glob(str(ILDIZ / "data" / "qollanma" / "*.json")))
               if a.hammasi else [a.fayl])
    jami_buzuq = 0
    for f in fayllar:
        d = json.loads(Path(f).read_text(encoding="utf-8"))
        natijalar = tekshir(d)
        buzuq = [n for n in natijalar if n.buzilish]
        jami_buzuq += len(buzuq)
        belgi = "TOZA" if not buzuq else "BUZUQ"
        print("%-5s %s" % (belgi, Path(f).name))
        for n in buzuq:
            print("      FAIL %s" % n.nom)
            for b in n.buzilish[:12]:
                print("           %s" % b)
            if len(n.buzilish) > 12:
                print("           ... yana %d ta" % (len(n.buzilish) - 12))
    return 1 if jami_buzuq else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
