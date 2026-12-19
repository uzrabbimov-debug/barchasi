# -*- coding: utf-8 -*-
"""Darsliklarning mundarijasidan bo'lim/bob/§ va bet raqamini oladi.

MANBA: `fanlar/biologiya/01_pdf/*.pdf` va `99_archive/*.pdf`
(maktab darsliklari).

NEGA MUNDARIJA, DARSLIK MATNI EMAS
Taksonomiyaning «Boshlanish beti» ustunini to'ldirish uchun mavzu
qayerdan boshlanishini bilish kifoya. Darslik matnini bazaga
ko'chirish bu bosqichda taqiqlangan (mualliflik huquqi va
«avval taksonomiya, keyin kontent» qoidasi).

MUNDARIJA KO'RINISHI (uchala darslikda ham bir xil qolip)
    1- §. Tirik organizmlarning o'ziga xos xususiyatlari ....... 5
    I BOB. Hayotning umumiy qonuniyatlari ..................... 5
Nuqtalar ba'zan probel bilan ajratilgan («.  .  .  .»), sarlavha
so'zi ham ba'zan harflab yozilgan («M U N D A R I J A»).
Bet raqami — qatordagi oxirgi son.

CHEGARA: bu skript faqat mundarija BOR darsliklar uchun ishlaydi.
Mundarija topilmasa — fayl NEEDS_REVIEW bilan belgilanadi, taxminiy
bet yozilmaydi.

    venv/Scripts/python.exe tools/biologiya/darslik_parser.py
    venv/Scripts/python.exe tools/biologiya/darslik_parser.py --json
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, asdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
CHIQISH = FAN / "05_taksonomiya" / "_darslik_mundarija.json"

PAPKALAR = ("01_pdf", "99_archive")

# Mundarija sarlavhasi: «MUNDARIJA» yoki «M U N D A R I J A»
MUNDARIJA = re.compile(r"M\s?U\s?N\s?D\s?A\s?R\s?I\s?J\s?A", re.IGNORECASE)

# «1- §.» / «12-§.» / «I BOB.» / «II BO‘LIM.»
PARAGRAF = re.compile(r"^\s*(\d{1,3})\s*[-–]?\s*§")
BOB = re.compile(r"^\s*([IVX]{1,6})\s*(BOB|BO[‘'`]LIM)\b", re.IGNORECASE)
# Qator oxiridagi bet raqami (nuqtalardan keyin)
BET = re.compile(r"(\d{1,4})\s*$")


@dataclass
class Band:
    darslik: str
    tur: str            # "bob" | "paragraf"
    belgi: str          # «I BOB» yoki «27-§»
    nom: str
    bet: int
    mundarija_beti: int


def _nom(satr: str) -> str:
    """Qatordan nuqtalar va bet raqamini olib tashlaydi."""
    satr = BET.sub("", satr)
    satr = re.sub(r"[.…\s]{4,}$", "", satr)
    return re.sub(r"\s+", " ", satr).strip(" .·—-")


def mundarija(yol: Path) -> tuple[list[Band], list[str]]:
    import fitz

    d = fitz.open(yol)
    betlar = [i for i in range(d.page_count)
              if MUNDARIJA.search(d[i].get_text())]
    if not betlar:
        # Skanerlangan darslikda matn qatlami umuman yo'q — bu
        # «mundarija yo'q» degani emas, uni o'qib bo'lmaydi degani.
        # Skanerlangan nusxada ham suv belgisi (masalan
        # «http://eduportal.uz») matn sifatida chiqadi. Shuning uchun
        # havolalar olib tashlanib, faqat harflar sanaladi.
        namuna = 0
        for i in range(min(20, d.page_count)):
            matn = re.sub(r"https?://\S+", " ", d[i].get_text())
            namuna += sum(1 for ch in matn if ch.isalpha())
        d.close()
        if namuna < 200:
            return [], ["matn qatlami yo'q (skan) — OCR kerak"]
        return [], ["mundarija topilmadi"]

    natija: list[Band] = []
    izoh: list[str] = []
    # Mundarija bir necha betga cho'zilishi mumkin — birinchisidan
    # oxirgi betgacha o'qiymiz
    for i in range(betlar[0], d.page_count):
        for satr in d[i].get_text().splitlines():
            satr = satr.replace("\t", " ")
            mb = BET.search(satr)
            if not mb:
                continue
            bet = int(mb.group(1))
            if not 1 <= bet <= d.page_count:
                continue
            mp, mbob = PARAGRAF.match(satr), BOB.match(satr)
            if mp:
                tur, belgi = "paragraf", f"{mp.group(1)}-§"
            elif mbob:
                tur, belgi = "bob", f"{mbob.group(1).upper()} " \
                                    f"{mbob.group(2).upper()}"
            else:
                continue
            nom = _nom(satr[(mp or mbob).end():])
            if not nom:
                continue
            natija.append(Band(yol.stem, tur, belgi, nom, bet, i + 1))
    d.close()

    betlar_ketma = [b.bet for b in natija]
    if betlar_ketma != sorted(betlar_ketma):
        izoh.append("bet raqamlari o'sish tartibida emas — tekshirilsin")
    if not natija:
        izoh.append("mundarija bor, lekin qator ajratilmadi")
    elif not any(b.tur == "bob" for b in natija):
        # drs10a da bob sarlavhasi va bet raqami turli qatorlarda
        izoh.append("bob sarlavhalari bet raqamisiz — faqat § olindi")
    return natija, izoh


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    hammasi: list[Band] = []
    for papka in PAPKALAR:
        for yol in sorted((FAN / papka).glob("*.pdf")):
            bandlar, izoh = mundarija(yol)
            hammasi += bandlar
            bob = sum(1 for b in bandlar if b.tur == "bob")
            par = sum(1 for b in bandlar if b.tur == "paragraf")
            holat = "; ".join(izoh) or "OK"
            print(f"{papka}/{yol.name:12s} bob {bob:3d}  § {par:3d}  {holat}")

    print(f"\nJami: {len(hammasi)} band")
    if a.json:
        CHIQISH.write_text(json.dumps([asdict(x) for x in hammasi],
                                      ensure_ascii=False, indent=2),
                           encoding="utf-8")
        print(f"JSON: {CHIQISH.relative_to(ILDIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
