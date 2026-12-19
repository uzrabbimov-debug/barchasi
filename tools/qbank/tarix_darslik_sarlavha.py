# -*- coding: utf-8 -*-
"""Darslik betining DARS SARLAVHASINI topadi.

NEGA KERAK. Savolni qism mavzuga biriktirishda savolning O'Z matni
zaif signal: 1423 savolning 68 foizida taksonomiya nomlari bilan
0-1 ta so'z mos keladi (2026-08-26 o'lchandi). «Olimlar qaysi manbalar
yordamida tarixni qayta tiklaydi?» degan savol so'z bo'yicha «Qayta
qurish siyosati» (1980-yillar) ga tushib qoladi — bu taksonomiyani
ifloslantiradi.

Kuchli signal esa betning O'ZIDA: dars sarlavhasi. Savol darsning
oxirida turadi va shu darsning mavzusiga tegishli. Sarlavha topilsa,
bir bet uchun bitta qaror yetadi va u betdagi o'rtacha 3.3 savolga
tarqaladi (441 bet, 1459 savol).

Sarlavha shu betda bo'lmasligi mumkin (dars ikki betga yoyilgan) —
shuning uchun ORQAGA qarab eng yaqin sarlavha qidiriladi.
"""
from __future__ import annotations

import glob
import re
import sys
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_darslik as TD  # noqa: E402

# Sarlavha bo'la olmaydigan qatorlar — rubrika, kolontitul, suv belgisi.
EMAS = re.compile(
    r"^(SAVOL|TOPSHIRIQ|MA[’'`‘]LUMOT|BILASIZMI|IJODIY|MULOHAZA"
    r"|ESLAB|BUGUN|DARSDAN|ATAMALAR|BILAG|RESPUBLIKA|@|\d+\s*$"
    r"|O[’'`‘]?YLAB\s+KO|E[’'`‘]?TIBOR|DIQQAT|TOPSHIRIQLAR"
    r"|O[’'`‘]?ZBEKISTON\s+TARIXI\s+\d|JAHON\s+TARIXI\s+\d)",
    re.IGNORECASE)

# Dars raqami: «12-§», «5-DARS», «§ 7».
RAQAM = re.compile(r"^\s*(?:§\s*)?\d{1,2}\s*[-–]?\s*(?:§|dars|DARS)?\s*[.:]?\s*")


# Sarlavha shrifti QALIN bo'ladi. Nisbiy o'lchamga tayanish ishlamadi:
# suv belgisi (Arial 25.9) va rubrika (Graffiti1C 21.0) dars
# sarlavhasidan (16.8) yirikroq, ularni chiqarib tashlagach esa oddiy
# matn (14.7) betdagi eng yirik blokka aylanib sarlavha bo'lib qoldi.
# Shrift NOMI esa ikki tomonga ham xato qilmaydi.
QALIN = re.compile(r"bold|black|extra|semib|heavy|graffiti", re.IGNORECASE)


def _nomzod(blok: dict, eng_katta: float) -> str | None:
    """Blok dars sarlavhasi bo'la oladimi?"""
    if not blok.get("lines"):
        return None
    sp = blok["lines"][0]["spans"][0]
    if not QALIN.search(sp["font"]):
        return None
    # Qalin, lekin matndan KICHIK bo'lsa — rasm izohi yoki yon eslatma.
    if sp["size"] < eng_katta - 6:
        return None
    qatorlar = TD._qatorlar(blok)
    matn = TD._tozala(TD._birlashtir(qatorlar))
    # Sahifalovchi sarlavhani keyingi xatboshi bilan BIR blokka
    # qo'shib qo'yishi mumkin: «DINIY E'TIQODLARNING VUJUDGA KELISHI
    # Olam haqida to'plangan …». Butun blok 90 belgidan oshadi va
    # sarlavha yo'qoladi. Bunday holda BIRINCHI QATOR olinadi —
    # sarlavha har doim o'z qatorida turadi.
    if len(matn) > 90 and qatorlar:
        matn = TD._tozala(qatorlar[0])
    if not matn or len(matn) > 90 or len(matn) < 8:
        return None
    if EMAS.match(matn):
        return None
    # Kamida yarmi harf bo'lsin (raqam jadvali sarlavha emas).
    harf = sum(1 for c in matn if c.isalpha())
    if harf < len(matn) * 0.6:
        return None
    return RAQAM.sub("", matn).strip()


def bet_sarlavhasi(hujjat: fitz.Document, bet: int) -> tuple[str, int]:
    """(sarlavha, topilgan bet). Bet 1 dan boshlanadi.

    Shu betda topilmasa 3 bet orqaga qaraladi — dars ikki-uch betga
    yoyilgan bo'lishi mumkin va savol oxirgi betda turadi.
    """
    for orqaga in range(0, 4):
        i = bet - 1 - orqaga
        if i < 0:
            break
        bloklar = [b for b in hujjat[i].get_text("dict", sort=True)["blocks"]
                   if b["type"] == 0 and b.get("lines")]
        if not bloklar:
            continue
        # Eng katta shrift AXLATSIZ hisoblanadi. 6-sinf darsligida
        # `@edurtm_uz` suv belgisi Arial 25.9 pt — betdagi eng yirik
        # matn. Uni hisobga olsak haqiqiy sarlavha (16.8 pt) har doim
        # «juda kichik» bo'lib chiqadi va HECH QACHON topilmaydi
        # (2026-08-26: 8 betdan 3 tasida shu sababdan topilmagan edi).
        # RUBRIKA sarlavhalari ham chiqariladi. 6-sinfda «O'ylab
        # ko'ring» Graffiti1C 21.0 pt bilan yoziladi — dars
        # sarlavhasidan (16.8) YIRIKROQ. U hisobga olinsa sarlavha
        # yana kesilib ketadi.
        toza = []
        for b in bloklar:
            m = TD._birlashtir(TD._qatorlar(b))
            bosh = TD._tozala(m)
            if TD.AXLAT.search(m) or not bosh:
                continue
            if EMAS.match(bosh) or TD.RUBRIKALAR.match(bosh):
                continue
            toza.append(b)
        if not toza:
            continue
        eng_katta = max(b["lines"][0]["spans"][0]["size"] for b in toza)
        for b in toza:
            nom = _nomzod(b, eng_katta)
            if nom:
                return nom, i + 1
    return "", 0


def kitob_ochish(kitob: str) -> fitz.Document:
    yol = TD.pdf_yoli(kitob)
    if not yol:
        raise SystemExit("kitob topilmadi: " + kitob)
    return fitz.open(yol)


def main() -> int:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("kitob")
    p.add_argument("betlar", nargs="*", type=int)
    a = p.parse_args()
    d = kitob_ochish(a.kitob)
    for bet in (a.betlar or range(1, min(d.page_count, 30) + 1)):
        nom, manba = bet_sarlavhasi(d, bet)
        print("b%-4d <- b%-4d %s" % (bet, manba, nom or "(topilmadi)"))
    d.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
