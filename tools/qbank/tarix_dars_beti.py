# -*- coding: utf-8 -*-
"""Mundarijada bet raqami YO'Q kitoblarda dars betini kitobdan topadi.

MUAMMO (2026-09-04 o'lchandi). Uch darslikning mundarijasida bet
raqami umuman yozilmagan — 8-sinf O'zbekiston, 9-sinf O'zbekiston,
9-sinf Jahon. `tarix_dars_matni.kitob_darslari` esa darsni
`kitob_beti` bo'yicha filtrlaydi:

    xs = [x for x in r["darslar"] if x.get("tur") != "bolim"
          and x.get("kitob_beti")]

Bet 0 bo'lgani uchun uchala kitob ham BO'SH ro'yxat berardi va
`tarix_qism_mavzu --barchasi` ularga 0 dars, 0 qism mavzu yozardi
(`data/tarix_qism_mavzular.json`). Ya'ni 105 dars quvurdan
butunlay tushib qolgan edi.

YECHIM. Dars nomi mundarijada BOR — faqat beti yo'q. Nomni kitob
matnidan qidirib, bet raqami tiklanadi.

UCH TUZOQ VA ULARNING CHORASI (har biri o'lchov bilan topildi):

  T-1  Butun bet matnida qidirish HAMMA darsni MUNDARIJANING O'ZIGA
       biriktirardi (b3-b5) — 105/105 «topildi», hammasi xato.
       Chora: mundarija beti aniqlanadi (dars nomlarining choragidan
       ko'pi bir betda uchrasa — o'sha bet mundarija) va qidiruv
       undan KEYIN boshlanadi.

  T-2  Bitta qatorga solishtirish sarlavhaning yarmini yo'qotardi:
       kitob ichida sarlavha ikki-uch qatorga bo'linadi («Amir
       Temurning / davlat chegaralarini mustahkamlashi»). 32 darsdan
       9 tasi topildi. Chora: ketma-ket 1-3 qator birlashtiriladi.

  T-3  Mundarija ajratuvchisi betsiz kitoblarda matn ichidagi
       gaplarni ham «dars» deb olgan («Xulosa qilib aytganda, siz
       mazkur darslikda…»). Ular hech qachon sarlavha sifatida
       topilmaydi. Chora: mos darajasi past yozuv KIRITILMAYDI va
       `soxta` deb belgilanadi — jimgina o'chirilmaydi, hisobotda
       ko'rinadi.

Natija (2026-09-04): 8-uzb 25/32, 9-uzb 36/38, 9-jahon 34/35 —
95 dars tiklandi, kiritilmagan 10 yozuvning 9 tasi T-3 axlati.

    python tools/qbank/tarix_dars_beti.py --barchasi
    python tools/qbank/tarix_dars_beti.py "9-sinf jahon"
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

import fitz

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import tarix_darslik as TD  # noqa: E402

MUNDARIJA = ILDIZ / "data" / "tarix_mundarija.json"
CHIQISH = ILDIZ / "data" / "tarix_dars_betlari.json"

# Nomning shu ulushi bet matnida uchrasa — dars shu betda boshlanadi.
# 0.75 o'lchov bilan tanlandi: 0.80 da haqiqiy darslar tushib qolardi
# (sahifalovchi sarlavhaga so'z qo'shadi), 0.60 da T-3 axlati o'tardi.
MOS_CHEGARA = 0.75

# Qidirishda hisobga olinmaydigan qisqa so'zlar (3 harfgacha) —
# «va», «bilan» kabi bog'lovchilar mos darajasini yolg'on ko'taradi.
ENG_QISQA_SOZ = 4

APOS = re.compile(r"[’'`‘ʻʼ´]")
DARS_RAQAMI = re.compile(r"^\s*\d+\s*(?:[-–]\s*\d+\s*)?[-–]?\s*§?\s*[.:]?\s*")


def normalla(matn: str) -> str:
    """Solishtirish uchun matnni bir ko'rinishga keltiradi.

    Darsliklarda apostrof olti xil belgi bilan yoziladi (’ ' ` ‘ ʻ ʼ)
    va bitta kitob ichida ham aralashadi. Ular tenglashtirilmasa
    «Chig'atoy» va «Chigʻatoy» boshqa so'z bo'lib qoladi.
    """
    matn = unicodedata.normalize("NFKD", matn)
    matn = APOS.sub("'", matn)
    matn = matn.replace("­", "").replace("–", "-").replace("—", "-")
    matn = re.sub(r"[^0-9a-z']+", " ", matn.lower())
    return re.sub(r"\s+", " ", matn).strip()


def _tokenlar(nom: str) -> list[str]:
    return [w for w in normalla(DARS_RAQAMI.sub("", nom)).split()
            if len(w) >= ENG_QISQA_SOZ]


def bet_qatorlari(hujjat: fitz.Document) -> list[list[str]]:
    """Har bet uchun normallashtirilgan qatorlar ro'yxati."""
    natija = []
    for i in range(hujjat.page_count):
        qatorlar = (normalla(q) for q in hujjat[i].get_text("text").split("\n"))
        natija.append([q for q in qatorlar if q])
    return natija


def mundarija_oxiri(betlar: list[list[str]], nomlar: list[str]) -> int:
    """Mundarija tugagan betning indeksi (0 dan). Topilmasa 0.

    Mundarijada dars nomlari BIR betda to'planadi, kitob ichida esa
    har biri o'z betida turadi. Shu zichlik ikkalasini ajratadi.
    """
    chegara = max(3, int(len(nomlar) * 0.25))
    topilgan = []
    for i, qatorlar in enumerate(betlar):
        bet_matni = " | ".join(qatorlar)
        if sum(1 for n in nomlar if n and n in bet_matni) >= chegara:
            topilgan.append(i)
    return (max(topilgan) + 1) if topilgan else 0


def _eng_mos_bet(betlar: list[list[str]], nom: str, boshi: int) -> tuple[int, float]:
    """(bet raqami, mos darajasi). Bet 1 dan boshlanadi."""
    tk = _tokenlar(nom)
    if not tk:
        return 0, 0.0
    nomi = normalla(nom)
    # Sarlavhadan sezilarli uzun qator — matn ichidagi eslatma, sarlavha emas.
    eng_uzun = max(len(nomi) * 1.6, len(nomi) + 24)
    eng, eng_bet = 0.0, 0
    for i in range(boshi, len(betlar)):
        qatorlar = betlar[i]
        for j in range(len(qatorlar)):
            for n in (1, 2, 3):
                bolak = " ".join(qatorlar[j:j + n])
                if len(bolak) > eng_uzun:
                    break
                mos = sum(1 for t in tk if t in bolak) / len(tk)
                if mos > eng:
                    eng, eng_bet = mos, i + 1
        if eng >= 1.0:
            break
    return eng_bet, round(eng, 2)


def kitob_betlari(yozuv: dict) -> dict:
    """Bitta kitobning darslariga bet raqamini tiklaydi."""
    kitob = yozuv["kitob"]
    darslar = [x for x in yozuv.get("darslar", []) if x.get("tur") != "bolim"]
    yol = TD.pdf_yoli(kitob)
    if not yol:
        raise SystemExit("PDF topilmadi: " + kitob)

    hujjat = fitz.open(yol)
    betlar = bet_qatorlari(hujjat)
    hujjat.close()

    boshi = mundarija_oxiri(betlar, [normalla(x["nom"]) for x in darslar])
    tiklangan, soxta = [], []
    oxirgi = boshi
    for x in darslar:
        bet, mos = _eng_mos_bet(betlar, x["nom"], oxirgi)
        yangi = {"nom": x["nom"], "dars": x.get("dars", ""),
                 "kitob_beti": bet, "mos": mos}
        if mos >= MOS_CHEGARA and bet:
            # Keyingi dars shu betdan oldin bo'lmaydi — tartib monoton.
            oxirgi = bet - 1
            tiklangan.append(yangi)
        else:
            soxta.append(yangi)
    return {"kitob": kitob, "mundarija_oxiri": boshi,
            "darslar": tiklangan, "kiritilmagan": soxta}


def betsiz_kitoblar(mund: list[dict]) -> list[dict]:
    """Mundarijasida birorta bet raqami yo'q kitoblar."""
    natija = []
    for r in mund:
        darslar = [x for x in r.get("darslar", []) if x.get("tur") != "bolim"]
        if darslar and not any(x.get("kitob_beti") for x in darslar):
            natija.append(r)
    return natija


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob", nargs="?", help="fayl nomining bo'lagi")
    p.add_argument("--barchasi", action="store_true")
    a = p.parse_args(argv)

    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    if a.barchasi:
        nishon = betsiz_kitoblar(mund)
    elif a.kitob:
        nishon = [r for r in mund if a.kitob.lower() in r["kitob"].lower()]
        if len(nishon) != 1:
            raise SystemExit("kitob aniq emas: %d ta mos keldi" % len(nishon))
    else:
        p.error("kitob nomi yoki --barchasi kerak")

    hammasi = []
    for r in nishon:
        n = kitob_betlari(r)
        hammasi.append(n)
        jami = len(n["darslar"]) + len(n["kiritilmagan"])
        print("%-46s %2d/%-2d dars tiklandi (mundarija b%d gacha)"
              % (n["kitob"][:44], len(n["darslar"]), jami, n["mundarija_oxiri"]),
              flush=True)
        if not a.barchasi:
            for x in n["darslar"]:
                print("   b%-4d %.2f  %s" % (x["kitob_beti"], x["mos"], x["nom"][:62]))
        for x in n["kiritilmagan"]:
            print("   KIRITILMADI  %.2f  %s" % (x["mos"], x["nom"][:56]))

    if a.barchasi:
        CHIQISH.write_text(json.dumps(hammasi, ensure_ascii=False, indent=1),
                           encoding="utf-8")
        print("->", CHIQISH)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
