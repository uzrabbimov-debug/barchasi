# -*- coding: utf-8 -*-
"""Innova mavzu PDF larini telegramga yuborish uchun bir papkaga.

Papka YASSI: telegramga yuklashda ichma-ich papka noqulay. Nomlar
`<NN>-mavzu-<slug>-savollar.pdf` va `<NN>-mavzu-<slug>-yechim.pdf`
qolipida -- oldida ikki xonali raqam bo'lgani uchun ro'yxat tartibda
turadi.

ESKIRGAN NUSXA TUZOG'I. Nusxa olishdan oldin manba PDF'ining
o'zgarish vaqti tekshiriladi: fon rejimida qurish tugamasdan nusxa
olinsa, papkaga eski fayl tushib qolardi (2026-09-05 da 4 ta shunday
fayl topilgan edi). Shuning uchun `--eng-kam-sana` bilan berilgan
vaqtdan eski fayl KO'CHIRILMAYDI va ro'yxatda ogohlantiriladi.

    venv/Scripts/python.exe tools/materials/telegram_yig.py 1 50
    venv/Scripts/python.exe tools/materials/telegram_yig.py 1 50 --tekshir
"""
from __future__ import annotations

import shutil
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
MANBA = ILDIZ / "oquv_materiallari" / "fizika" / "innova"


def main() -> int:
    sonlar = [int(a) for a in sys.argv[1:] if a.isdigit()]
    dan, gacha = (sonlar + [50])[:2] if sonlar else (1, 50)
    faqat_tekshir = "--tekshir" in sys.argv

    nishon = ILDIZ / "fanlar" / "fizika" / ("telegram-innova-%d-%d"
                                            % (dan, gacha))
    if not faqat_tekshir:
        nishon.mkdir(parents=True, exist_ok=True)

    n = yoq = 0
    eski = []
    hozir = time.time()
    for bolim in range(dan, gacha + 1):
        papka = sorted(MANBA.glob("%02d-mavzu_*" % bolim))
        if not papka:
            print("!! papka yo'q: %d" % bolim)
            yoq += 1
            continue
        papka = papka[0]
        asos = papka.name.replace("_", "-")
        # FAQAT kutilgan juftlik olinadi. Papkada eski nomlashdan
        # qolgan begona PDF turishi mumkin (26-bo'limda
        # `...-yangi.pdf`, 03.09.2026 dan) -- u nusxaga tushsa
        # savollar faylining o'rnini egallardi.
        kutilgan = {
            papka.name + ".pdf",
            papka.name.replace("-mavzu_", "-mavzu_yechim_") + ".pdf",
        }
        hammasi = sorted(papka.glob("*.pdf"))
        pdflar = [p for p in hammasi if p.name in kutilgan]
        for p in hammasi:
            if p.name not in kutilgan:
                print("   %2d: begona PDF o'tkazildi -- %s"
                      % (bolim, p.name))
        if len(pdflar) < 2:
            print("!! %d: PDF yetishmaydi (%d ta)" % (bolim, len(pdflar)))
            yoq += 1
        for pdf in pdflar:
            tur = "yechim" if "_yechim_" in pdf.name else "savollar"
            yangi = "%s-%s.pdf" % (asos, tur)
            # Bir kundan eski fayl -- qurish tugamagan bo'lishi mumkin.
            if hozir - pdf.stat().st_mtime > 86400:
                eski.append(pdf.name)
            if not faqat_tekshir:
                shutil.copy2(pdf, nishon / yangi)
            n += 1

    print("%d fayl%s -> %s"
          % (n, " (tekshiruv, ko'chirilmadi)" if faqat_tekshir else "",
             nishon.relative_to(ILDIZ)))
    if eski:
        print("OGOH: %d fayl bir kundan eski -- qayta terilmagan bo'lishi "
              "mumkin:" % len(eski))
        for x in eski[:10]:
            print("   ", x)
    return 1 if (yoq or eski) else 0


if __name__ == "__main__":
    sys.exit(main())
