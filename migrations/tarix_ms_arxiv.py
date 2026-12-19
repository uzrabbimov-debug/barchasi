# -*- coding: utf-8 -*-
"""Tarixning Milliy sertifikat (MS) daraxtini arxivlash.

NEGA. 05.09.2026 da tarix darslik tuzilmasiga o'tkazildi
(`migrations/seed_tarix_darslik.py`). Ikkita daraxt bir vaqtda ko'rinsa,
mutaxassis ham, o'quvchi ham bir xil mavzuni ikki joyda ko'radi va
videoni qaysi biriga yuklashni bilmaydi.

QATOR O'CHIRILMAYDI. `section_no = 0` — loyihadagi mavjud «arxiv» belgisi:
mavzu ro'yxatining hamma so'rovi `Topic.section_no > 0` filtridan o'tadi
(`bot/handlers/oquv/journey.py:389,512`, `bot/services/oquv/adaptiv.py:172,327`,
`webapp/server.py`), shuning uchun MS mavzulari UI dan yo'qoladi, lekin
testlari, savollari va bog'lanishlari joyida qoladi. `--qaytar` bilan
to'liq tiklanadi.

Ishlatilishi:
    python -m migrations.tarix_ms_arxiv            # quruq ko'rish
    python -m migrations.tarix_ms_arxiv --yoz
    python -m migrations.tarix_ms_arxiv --qaytar   # tiklash
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

FAN_ID = 5
# MS mavzularining kod prefiksi (`seed_tarix_taksonomiya.py::mavzu_kodi`).
# Darslik daraxti `trd_` bilan boshlanadi va bu shablonga TUSHMAYDI.
KOD = "tr\\_%"

# Arxivdan tiklashda qaytariladigan bo'lim raqami — kodning birinchi
# bo'lagidan olinadi: `tr_1_10` -> 1. MS da 3 ta bo'lim bor edi.
def _bolim(kod: str) -> int:
    try:
        return int(kod.split("_")[1])
    except (IndexError, ValueError):
        return 1


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="arxivlaydi")
    p.add_argument("--qaytar", action="store_true", help="arxivdan tiklaydi")
    p.add_argument("--baza", default=str(BAZA))
    a = p.parse_args()

    db = sqlite3.connect(a.baza)
    qatorlar = db.execute(
        "SELECT id, code, name_uz_lat, section_no FROM topics "
        "WHERE subject_id=? AND code LIKE ? ESCAPE '\\' ORDER BY id",
        (FAN_ID, KOD)).fetchall()

    if a.qaytar:
        nishon = [r for r in qatorlar if r[3] == 0]
        amal = "tiklanadi"
    else:
        nishon = [r for r in qatorlar if r[3] != 0]
        amal = "arxivlanadi"

    print(f"MS mavzulari: {len(qatorlar)}, {amal}: {len(nishon)}")
    for r in nishon[:5]:
        print(f"  {r[1]:<10} {r[2][:60]}  (bo'lim {r[3]})")
    if len(nishon) > 5:
        print(f"  … yana {len(nishon) - 5} ta")

    if a.yoz or a.qaytar:
        for tid, kod, _nom, _b in nishon:
            db.execute("UPDATE topics SET section_no=? WHERE id=?",
                       (_bolim(kod) if a.qaytar else 0, tid))
        db.commit()
        print("Bajarildi.")
    else:
        print("(quruq rejim — bazaga yozilmadi; --yoz bering)")

    qoldi = db.execute(
        "SELECT count(*) FROM topics WHERE subject_id=? AND section_no>0",
        (FAN_ID,)).fetchone()[0]
    print(f"Tarixda ko'rinadigan mavzu: {qoldi}")
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
