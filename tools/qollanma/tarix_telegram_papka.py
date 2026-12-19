# -*- coding: utf-8 -*-
"""Tarix qo'llanma varaqlarini Telegramga yuborish uchun bir papkaga yig'adi.

`tools/materials/telegram_papka.py` fizika uchun nima qilsa, bu fayl
tarix uchun shuni qiladi va O'SHA KELISHUVGA amal qiladi:

  * nusxa YASSI — Telegramga papka yuborib bo'lmaydi, fayllar
    birma-bir tanlanadi;
  * nom oldida ikki raqamli tartib bor, shunda Telegram va Explorer
    alifbo bo'yicha saralaganda mavzular DARSLIK TARTIBIDA turadi;
  * nom ASCII ga o'giriladi (`o‘` -> `o`, `g‘` -> `g`, `’` tushadi) —
    apostrofli nom ba'zi mijozlarda buzuq ko'rinadi va qidiruvda
    topilmaydi.

Tartib raqami va mavzu nomi EXCELDAN olinadi (`nazariya_papka.py`
bilan bir manba), shuning uchun ikki papka bir-biriga mos tushadi.

    python tools/qollanma/tarix_telegram_papka.py --korish
    python tools/qollanma/tarix_telegram_papka.py
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import unicodedata
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import nazariya_papka as NP  # noqa: E402

CHIQISH = ILDIZ / "fanlar" / "tarix" / "telegram"

# Telegram bitta faylga 50 MB chek qo'yadi (oddiy hisobda).
ENG_KATTA = 50 * 1024 * 1024

APOS = re.compile(r"[’'`‘ʻʼ´]")


def ascii_nom(matn: str) -> str:
    """«O‘rta Osiyo temir asriga o‘tish» -> «orta-osiyo-temir-asriga-otish»."""
    matn = APOS.sub("", matn)
    matn = unicodedata.normalize("NFKD", matn)
    matn = "".join(c for c in matn if not unicodedata.combining(c))
    matn = matn.lower()
    matn = re.sub(r"[^a-z0-9]+", "-", matn)
    return matn.strip("-")


def juftlar() -> list[tuple[Path, str]]:
    """(manba PDF, Telegramdagi nomi)."""
    natija = []
    for q in NP.rejalar():
        if q["xato"]:
            print("!! %-34s %s" % (q["json"], q["xato"]))
            continue
        natija.append((q["pdf"],
                       "%02d-mavzu-%s.pdf" % (q["excel_id"],
                                              ascii_nom(q["papka"]))))
    natija.sort(key=lambda x: x[1])
    return natija


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--korish", action="store_true",
                   help="hech narsa yozmaydi, faqat rejani ko'rsatadi")
    a = p.parse_args(argv)

    juft = juftlar()
    if not juft:
        sys.exit("yig'iladigan PDF topilmadi")

    nomlar: dict[str, Path] = {}
    for manba, nom in juft:
        if nom in nomlar:
            sys.exit("nom takrorlandi: %s\n  %s\n  %s"
                     % (nom, nomlar[nom], manba))
        nomlar[nom] = manba
        print("%-58s <- %s" % (nom, manba.name))

    if a.korish:
        print("\n(--korish: hech narsa yozilmadi)")
        return 0

    # Eski, endi kerak bo'lmagan PDF o'chiriladi: hujjat qayta
    # terilganda nomi o'zgargan bo'lsa, eskisi qolib ketib ikki xil
    # nusxa yuborilardi.
    #
    # NEGA PAPKANING O'ZI O'CHIRILMAYDI. Ilgari `rmtree` + `mkdir`
    # ishlatilardi va Windows papkani o'chirgandan keyin bir necha
    # soniya band ushlab turgani uchun `mkdir` `PermissionError
    # [WinError 5]` bilan yiqilardi (2026-09-04 da ikki marta).
    # Papkani joyida qoldirib, faqat fayllarni yangilash bu poygani
    # butunlay yo'q qiladi.
    CHIQISH.mkdir(parents=True, exist_ok=True)
    for eski in CHIQISH.glob("*.pdf"):
        if eski.name not in nomlar:
            eski.unlink()
    for nom, manba in nomlar.items():
        shutil.copy2(manba, CHIQISH / nom)

    hajm = sum(x.stat().st_size for x in CHIQISH.glob("*.pdf"))
    katta = [x.name for x in CHIQISH.glob("*.pdf")
             if x.stat().st_size > ENG_KATTA]
    print("\n%d ta PDF -> %s" % (len(nomlar), CHIQISH))
    print("jami hajm: %.1f MB" % (hajm / 1024 / 1024))
    if katta:
        print("DIQQAT — 50 MB dan katta %d ta fayl:" % len(katta))
        for n in katta:
            print("   " + n)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
