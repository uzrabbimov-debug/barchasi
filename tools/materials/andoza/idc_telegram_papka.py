# -*- coding: utf-8 -*-
"""Tayyor bob PDF'larini Telegram uchun alohida papkaga yig'adi.

Loyihadagi papkalar (`oquv_materiallari/...`) o'z holicha qoladi --- bu
skript faqat NUSXA oladi va tushunarli nom beradi:

    telegram_pdf/
        01-bob_Burchaklar-va-masofalar_qollanma.pdf
        01-bob_Burchaklar-va-masofalar_yechim.pdf
        ...
        ROYXAT.txt

Bir nechta bob bitta qism mavzuni baham ko'rsa (10 va 11-bob), ular
bitta hujjatda bo'ladi --- nom ham "10-11-bob_..." bo'lib chiqadi.

Ishlatish:
    python tools/materials/andoza/idc_telegram_papka.py
    python tools/materials/andoza/idc_telegram_papka.py --papka D:/yuborish
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import BOBLAR, TAYYOR  # noqa: E402

MATN = ILDIZ / "oquv_materiallari" / "matematika"


def lotin(nom: str) -> str:
    """Fayl nomi uchun xavfsiz lotin yozuvi."""
    almash = {"'": "", "‘": "", "’": "", "`": "", "\"": ""}
    for a, b in almash.items():
        nom = nom.replace(a, b)
    nom = unicodedata.normalize("NFKD", nom)
    nom = "".join(c for c in nom if not unicodedata.combining(c))
    nom = re.sub(r"[^A-Za-z0-9]+", "-", nom).strip("-")
    return nom


def hujjatlar(papka: Path):
    """(qo'llanma, yechim) --- papkadagi ikkita asosiy PDF."""
    qoll = yech = None
    for f in sorted(papka.glob("*.pdf")):
        if "yechim" in f.name:
            yech = f
        elif "-yangi" not in f.name:
            qoll = f
    return qoll, yech


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--papka", default=str(ILDIZ / "telegram_pdf"),
                   help="nusxa saqlanadigan papka")
    a = p.parse_args()

    chiqish = Path(a.papka)
    chiqish.mkdir(parents=True, exist_ok=True)

    # Bitta papkani baham ko'radigan boblarni birlashtiramiz.
    guruh: dict[str, list[int]] = {}
    for r in sorted(TAYYOR):
        b = BOBLAR[r]
        if not b.papka:
            continue
        guruh.setdefault(b.papka, []).append(r)

    qatorlar, nusxa = [], 0
    for papka_nom, boblar in sorted(guruh.items(),
                                    key=lambda kv: min(kv[1])):
        manba = MATN / papka_nom
        qoll, yech = hujjatlar(manba)
        if qoll is None:
            print("OGOH: qo'llanma topilmadi --", papka_nom)
            continue

        raqam = "-".join("%02d" % r for r in boblar)
        nom = lotin(BOBLAR[boblar[0]].nom)
        if len(boblar) > 1:
            nom = lotin(" va ".join(BOBLAR[r].nom for r in boblar))
        savol = sum(BOBLAR[r].savol for r in boblar)
        betlar = "%d-%d" % (BOBLAR[boblar[0]].bet_bosh,
                            BOBLAR[boblar[-1]].bet_oxir)

        for tur, manba_fayl in (("qollanma", qoll), ("yechim", yech)):
            if manba_fayl is None:
                continue
            yangi = chiqish / ("%s-bob_%s_%s.pdf" % (raqam, nom, tur))
            shutil.copyfile(manba_fayl, yangi)
            nusxa += 1

        qatorlar.append("%s-bob | %s | %s-bet | %d masala"
                        % (raqam,
                           " va ".join(BOBLAR[r].nom for r in boblar),
                           betlar, savol))

    royxat = chiqish / "ROYXAT.txt"
    with royxat.open("w", encoding="utf-8") as f:
        f.write("IDC \"Geometriya\" --- tayyor boblar\n")
        f.write("Yangilandi: %s\n\n"
                % datetime.now().strftime("%Y-%m-%d %H:%M"))
        for q in qatorlar:
            f.write(q + "\n")
        f.write("\nHar bobdan ikkita fayl:\n")
        f.write("  *_qollanma.pdf --- masalalar va yechish uchun joy\n")
        f.write("  *_yechim.pdf   --- to'liq yechimlar bilan\n")

    print("Papka:", chiqish)
    print("Nusxa olingan PDF:", nusxa)
    print("Ro'yxat:", royxat.name)


if __name__ == "__main__":
    main()
