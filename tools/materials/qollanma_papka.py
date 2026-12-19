# -*- coding: utf-8 -*-
"""Nazariya qo'llanmalarini bitta papkaga, o'qiladigan nom bilan nusxalaydi.

    venv/Scripts/python.exe tools/materials/qollanma_papka.py

Nega kerak. Qo'llanmalar `data/nazariya_tex/` da texnik nom bilan yotadi
(`qism-100_monotonlik-osuvchi-kamayuvchi-nol-orinla.pdf`) — Telegramga
yuborganda qaysi mavzu ekani ko'rinmaydi. Bu skript ularni

    qollanmalar/01-sonlar-nazariyasi/03 EKUB va EKUK.pdf

ko'rinishida bitta papkaga yig'adi: bo'lim → mavzu tartibi → qism nomi.
Asl fayllarga tegilmaydi.
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

MANBA = ILDIZ / "data" / "nazariya_tex"
NATIJA = ILDIZ / "qollanmalar"
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Windows fayl nomida ishlatib bo'lmaydigan belgilar
TAQIQ = re.compile(r'[<>:"/\\|?*]')


def _toza(nom: str, uzunlik: int = 70) -> str:
    nom = TAQIQ.sub("", nom).strip().rstrip(".")
    nom = re.sub(r"\s{2,}", " ", nom)
    return nom[:uzunlik].strip()


def main() -> None:
    if not MANBA.exists():
        print(f"✗ Manba topilmadi: {MANBA}")
        return

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    qismlar = {
        r["id"]: r for r in db.execute(
            'select s.id, s.name, s."order" qism_tartib, t.name_uz_lat mavzu,'
            ' t.section bolim, t.section_no, t."order" mavzu_tartib'
            " from subtopics s join topics t on t.id = s.topic_id")
    }

    if NATIJA.exists():
        shutil.rmtree(NATIJA)
    NATIJA.mkdir(parents=True)

    kochirildi = nomasiz = 0
    for fayl in sorted(MANBA.glob("qism-*.pdf")):
        raqam = fayl.name.split("_")[0].replace("qism-", "")
        qism = qismlar.get(int(raqam)) if raqam.isdigit() else None

        if qism is None:
            # Bazada topilmadi — nomini o'zgartirmay, alohida papkaga
            papka = NATIJA / "00-aniqlanmagan"
            nom = fayl.name
            nomasiz += 1
        else:
            papka = NATIJA / _toza(
                f"{qism['section_no']:02d}-{qism['bolim'] or 'bolim'}", 60)
            nom = _toza(
                f"{qism['mavzu_tartib']:02d}.{qism['qism_tartib']:02d} "
                f"{qism['name']}") + ".pdf"

        papka.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fayl, papka / nom)
        kochirildi += 1

    papkalar = sorted(p for p in NATIJA.iterdir() if p.is_dir())
    print(f"✅ {kochirildi} ta qo'llanma → {NATIJA}")
    for p in papkalar:
        print(f"   {p.name}: {len(list(p.glob('*.pdf')))} ta")
    if nomasiz:
        print(f"   ! {nomasiz} tasi bazada topilmadi (00-aniqlanmagan)")


if __name__ == "__main__":
    main()
