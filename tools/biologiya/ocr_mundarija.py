# -*- coding: utf-8 -*-
"""OCR qilingan mundarija betlaridan § -> bet xaritasini quradi.

Skanerlangan darslikda mundarija ham rasm. OCR uni yaxshi o'qiydi,
lekin § belgisini deyarli har safar boshqa harf bilan chiqaradi:

    «1-S. Botanika…»   «4-8. O‘simlik hujayrasi…»   «34-g. Meva…»

Shuning uchun `N-<harf>.` qolipi § deb qabul qilinadi va har bir
almashtirish yozib boriladi — jimgina tuzatish yo'q.

Bet raqami ba'zan alohida blokda («.105»), ba'zan sarlavha bilan
bitta blokda keladi. Ikkala holat ham qo'llab-quvvatlanadi.

CHIQISH: `06_ocr/<kitob>_mundarija.json`

    venv/Scripts/python.exe tools/biologiya/ocr_mundarija.py drs06a 142-144
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
OCR_PAPKA = ILDIZ / "fanlar" / "biologiya" / "06_ocr"

# «44-s. Qirqquloqlar bo‘limi..105» — § o'rnida s/S/8/g/$/§ bo'lishi mumkin
BAND = re.compile(r"^\s*(\d{1,3})\s*[-–]\s*([sS8§gG$eE])\s*\.?\s*(.*)$")
# Qatordagi oxirgi bet raqami: «..105» yoki «105»
BET_OXIR = re.compile(r"[.\s]*(\d{1,3})\s*$")
FAQAT_BET = re.compile(r"^[.\s]*(\d{1,3})\s*$")
# «V bob. O‘simliklar sistematikasi»
BOB = re.compile(r"^\s*([IVX]{1,5})\s*bob\b\s*\.?\s*(.*)$", re.IGNORECASE)


def _tozala(s: str) -> str:
    s = re.sub(r"[.·…]{2,}", " ", s)
    return re.sub(r"\s+", " ", s).strip(" .·—-")


def xarita(kitob: str, betlar: list[int]) -> tuple[list[dict], list[str]]:
    bandlar: list[dict] = []
    ogoh: list[str] = []
    bob_nomi = None

    for bet in betlar:
        yol = OCR_PAPKA / kitob / f"p{bet:03d}.json"
        if not yol.exists():
            ogoh.append(f"{bet}-bet OCR qilinmagan")
            continue
        y = json.loads(yol.read_text(encoding="utf-8"))
        bloklar = y["bloklar"]
        for i, b in enumerate(bloklar):
            matn = _tozala(b["normal_text"])
            mbob = BOB.match(matn)
            if mbob:
                bob_nomi = _tozala(mbob.group(0))
                continue
            m = BAND.match(matn)
            if not m:
                continue
            belgi_xom = m.group(2)
            qolgan = m.group(3)
            nom, kitob_bet = _tozala(qolgan), None
            mb = BET_OXIR.search(qolgan)
            if mb and len(qolgan.strip()) > len(mb.group(1)) + 1:
                kitob_bet = int(mb.group(1))
                nom = _tozala(qolgan[:mb.start()])
            elif i + 1 < len(bloklar):
                # Bet raqami keyingi blokda alohida turadi
                keyingi = FAQAT_BET.match(_tozala(bloklar[i + 1]["normal_text"]))
                if keyingi:
                    kitob_bet = int(keyingi.group(1))
            if not nom:
                continue
            yozuv = {
                "belgi": f"{m.group(1)}-§",
                "nom": nom,
                "bob": bob_nomi,
                "kitob_bet": kitob_bet,
                "mundarija_pdf_bet": bet,
                "ishonch": b["ishonch"],
                "ocr_belgi": f"{m.group(1)}-{belgi_xom}",
            }
            if belgi_xom != "§":
                yozuv["ozgarish"] = f"«{belgi_xom}» -> «§» deb o'qildi"
            if kitob_bet is None:
                ogoh.append(f"{yozuv['belgi']} — bet raqami topilmadi")
            bandlar.append(yozuv)

    # § raqamlari ketma-ket bo'lishi kerak
    raqamlar = [int(b["belgi"].split("-")[0]) for b in bandlar]
    yoq = sorted(set(range(min(raqamlar), max(raqamlar) + 1)) - set(raqamlar)) \
        if raqamlar else []
    if yoq:
        ogoh.append(f"mundarijada yo'q § raqamlari: {yoq}")
    betlar_ket = [b["kitob_bet"] for b in bandlar if b["kitob_bet"]]
    if betlar_ket != sorted(betlar_ket):
        ogoh.append("bet raqamlari o'sish tartibida emas")
    return bandlar, ogoh


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("kitob")
    p.add_argument("betlar", help="mundarija PDF betlari, masalan 142-144")
    a = p.parse_args()

    betlar: list[int] = []
    for qism in a.betlar.split(","):
        if "-" in qism:
            x, y = qism.split("-", 1)
            betlar += list(range(int(x), int(y) + 1))
        else:
            betlar.append(int(qism))

    bandlar, ogoh = xarita(a.kitob, betlar)
    chiqish = OCR_PAPKA / f"{a.kitob}_mundarija.json"
    chiqish.write_text(json.dumps(bandlar, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"{a.kitob}: {len(bandlar)} band -> "
          f"{chiqish.relative_to(ILDIZ)}")
    for b in bandlar:
        print(f"   {b['belgi']:7s} {str(b['kitob_bet'] or '?'):>4s}-bet  "
              f"{b['nom'][:56]}")
    for o in ogoh:
        print(f"   [!] {o}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
