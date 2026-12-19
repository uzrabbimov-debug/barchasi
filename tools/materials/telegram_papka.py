# -*- coding: utf-8 -*-
"""Qo'llanmaning hamma PDF ini Telegramga yuborish uchun bitta papkaga yig'adi.

Telegramga papka yuborib bo'lmaydi -- fayllar tanlanadi, shuning uchun
nusxa YASSI bo'ladi: hech qanday ichki papka yo'q. Nomlar shunday
tanlanganki, Telegram (va Explorer) ularni alifbo bo'yicha saralaganda
mavzu o'z qism-mavzularidan OLDIN turadi:

    01-mavzu-kinematika-savollar.pdf
    01-mavzu-kinematika-yechim.pdf
    0101-mexanik-harakat-...-savollar.pdf
    0101-mexanik-harakat-...-yechim.pdf
    0102-...

`Mutaxasisuchun/` dagi mavzu darajasidagi PDF lar `nazariya/` va
`yechimlar/` dagilar bilan AYNAN bir xil (md5 tekshirildi), shuning
uchun ular bir marta olinadi -- ikki nusxa yubormaslik uchun.

`yechimlar/00-shubhali-korik.pdf` KIRMAYDI: u ichki ko'rik hujjati,
javobi shubhali savollar ro'yxati, o'quvchiga mo'ljallanmagan.

    python tools/materials/telegram_papka.py
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FIZIKA = ILDIZ / "fanlar" / "fizika"
CHIQISH = FIZIKA / "telegram"


def main() -> int:
    if not FIZIKA.exists():
        sys.exit(f"papka yo'q: {FIZIKA}")

    # Eski nusxa butunlay o'chiriladi: hujjat qayta terilganda nomi
    # o'zgargan bo'lsa, eskisi qolib ketib ikki xil nusxa yuborilardi.
    if CHIQISH.exists():
        shutil.rmtree(CHIQISH)
    CHIQISH.mkdir(parents=True)

    juftlar: list[tuple[Path, str]] = []

    # 1) mavzu darajasi -- nazariya/ (savollar) va yechimlar/ (yechim)
    for pdf in sorted((FIZIKA / "nazariya").rglob("*-savollar.pdf")):
        # `01-kinematika-savollar` -> `01-mavzu-kinematika-savollar`
        raqam, qolgan = pdf.stem.split("-", 1)
        juftlar.append((pdf, f"{raqam}-mavzu-{qolgan}.pdf"))
    for pdf in sorted((FIZIKA / "yechimlar").glob("*-yechim.pdf")):
        raqam, qolgan = pdf.stem.split("-", 1)
        if not raqam.isdigit() or raqam == "00":
            continue                      # ichki ko'rik hujjati
        juftlar.append((pdf, f"{raqam}-mavzu-{qolgan}.pdf"))

    # 2) qism-mavzu darajasi -- Mutaxasisuchun/ ning ICHKI papkalari.
    #    Mavzu darajasidagilar (`NN-...`) nazariya/yechimlar bilan
    #    bir xil, shuning uchun faqat to'rt raqamli qism olinadi.
    for pdf in sorted((FIZIKA / "Mutaxasisuchun").rglob("*.pdf")):
        raqam = pdf.stem.split("-", 1)[0]
        if len(raqam) != 4 or not raqam.isdigit():
            continue
        juftlar.append((pdf, pdf.name))

    nomlar: dict[str, Path] = {}
    for manba, nom in juftlar:
        if nom in nomlar:
            sys.exit(f"nom takrorlandi: {nom}\n  {nomlar[nom]}\n  {manba}")
        nomlar[nom] = manba
        shutil.copy2(manba, CHIQISH / nom)

    hajm = sum(p.stat().st_size for p in CHIQISH.glob("*.pdf"))
    katta = [p.name for p in CHIQISH.glob("*.pdf")
             if p.stat().st_size > 50 * 1024 * 1024]
    print(f"{len(nomlar)} ta PDF -> {CHIQISH}")
    print(f"jami hajm: {hajm / 1024 / 1024:.1f} MB")
    if katta:
        # Telegram bitta faylga 50 MB chek qo'yadi (oddiy hisobda).
        print(f"DIQQAT -- 50 MB dan katta {len(katta)} ta fayl:")
        for n in katta:
            print(f"   {n}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
