# -*- coding: utf-8 -*-
"""Repodagi HAQIQIY darsliklarni Kitoblar bo'limiga yuklash (LOCAL/STAGING).

Kitob nomi, sinf va izoh O'YLAB TOPILMAGAN: har biri PDF muqovasi/titul varag'idagi
yozuvdan olingan (04.10.2026 tekshiruvi, `fitz` bilan 1–3-sahifa matni). Muqova rasmi —
PDF ning o'z 1-sahifasi. Fayl nomida sinf va «YANGI 2022» yozuvi bor — ular ham manbadan.

Chiqarilganlar (darslik emas yoki takror): M.Avezov masalalar kitobi va uning nusxasi
«Tabiiy geografiya masala 2022.pdf» (sinfi yo'q), «Milliy sertifikat 1-2-var.pdf» (test).

Idempotent: `books.source_ref` (repo ichidagi yo'l) bo'yicha — bor kitob qayta yuklanmaydi.
Geografiya fani bazada yo'q bo'lsa — `migrations/premium_mock_yukla.py` dagi AYNAN o'sha
ta'rif bilan NOFAOL holda yaratiladi (productionda u 29.09 dan bor).

    python -m tools.kitoblar.kitob_seed --baza <nusxa.db> [--ombor <papka>]           # quruq
    python -m tools.kitoblar.kitob_seed --baza <nusxa.db> --yoz [--holat draft]
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
TARIX = "mavzularboyicha/tarix/maktab darsliklari"
GEO = "FANLAR/geografiya"

# (fan, sinf, fayl, nom — muqovadan, izoh — muqovadan yoki None)
MANIFEST = [
    ("history", 6, f"{TARIX}/6-sinf 6-Sinf Tarix.pdf", "Tarix. Qadimgi dunyo", None),
    ("history", 7, f"{TARIX}/7-sinf 7-Sinf Jahon tarixi.pdf",
     "Jahon tarixi (milodiy V asr oxiridan – XV asr oxirigacha)", None),
    ("history", 7, f"{TARIX}/7-sinf 7-Sinf O‘zbekiston tarixi.pdf",
     "O‘zbekiston tarixi (IV asrdan XVI asrgacha)", None),
    ("history", 8, f"{TARIX}/8-sinf 8-Sinf Jahon tarixi.pdf",
     "Jahon tarixi (XVI–XIX asrning 60-yillari)", None),
    ("history", 8, f"{TARIX}/8-sinf 8-Sinf O‘zbekiston tarixi.pdf", "O‘zbekiston tarixi", None),
    ("history", 9, f"{TARIX}/9-sinf 9-Sinf Jahon tarixi.pdf", "Jahon tarixi", None),
    ("history", 9, f"{TARIX}/9-sinf 9-Sinf O‘zbekiston tarixi.pdf",
     "O‘zbekiston tarixi (XIX asrning ikkinchi yarmi – XX asr boshlari)", None),
    ("history", 10, f"{TARIX}/10-sinf 10-Sinf Jahon tarixi.pdf", "Jahon tarixi (1918–1991-yillar)", None),
    ("history", 10, f"{TARIX}/10-sinf 10-Sinf O‘zbekiston tarixi.pdf",
     "O‘zbekiston tarixi (1917–1991-yillar)", None),
    ("history", 11, f"{TARIX}/11-sinf 11-Sinf Jahon tarixi.pdf", "Jahon tarixi (1991–2017-yillar)", None),
    ("history", 11, f"{TARIX}/11-sinf 11-Sinf O‘zbekiston tarixi.pdf",
     "O‘zbekiston tarixi (Mustaqillik davri)", None),
    ("geography", 5, f"{GEO}/5-sinf geografiya DARSLIK-2020.pdf",
     "Geografiya. Tabiiy geografiya boshlang‘ich kursi", None),
    ("geography", 6, f"{GEO}/6-sinf.pdf", "Geografiya. Materiklar va okeanlar tabiiy geografiyasi",
     "Toshkent — 2017"),
    ("geography", 7, f"{GEO}/7-sinf.pdf",
     "Geografiya. O‘rta Osiyo tabiiy geografiyasi. O‘zbekiston tabiiy geografiyasi",
     "Toshkent — 2017, qayta ishlangan beshinchi nashr"),
    ("geography", 7, f"{GEO}/7-sinf geografiya (YANGI) 2022.pdf", "Geografiya", "Yangi nashr (2022)"),
    ("geography", 8, f"{GEO}/8-sinf.pdf", "Geografiya. O‘zbekistonning iqtisodiy va ijtimoiy geografiyasi",
     "Toshkent — 2019"),
    ("geography", 9, f"{GEO}/9-sinf.pdf", "Geografiya", None),
    ("geography", 10, f"{GEO}/10-sinf.pdf", "Geografiya", "Birinchi nashri"),
    ("geography", 10, f"{GEO}/10-sinf geografiya (YANGI) 2022.pdf", "Geografiya", "Yangi nashr (2022)"),
]


async def _yukla(baza: Path, yozamiz: bool, holat: str, manba_ildiz: Path = ILDIZ) -> dict:
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

    from bot.database import Subject
    from bot.models_kitob import Book
    from bot.services.kitob import xizmat

    eng = create_async_engine(f"sqlite+aiosqlite:///{baza.as_posix()}")
    Sess = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    stat = {"yangi": 0, "bor": 0, "fayl_yoq": [], "fan_yaratildi": False}
    try:
        async with Sess() as s:
            if (await s.execute(select(Subject).where(Subject.code == "geography"))).scalar_one_or_none() is None:
                stat["fan_yaratildi"] = True
                if yozamiz:
                    from migrations.premium_mock_yukla import YANGI_FAN

                    f = YANGI_FAN["uzzehn-premium-geografiya-01"]
                    s.add(Subject(code=f["code"], name_uz_lat=f["name_uz_lat"], name_uz_cyr=f["name_uz_cyr"],
                                  icon=f["icon"], order=f["order"], description=f["description"],
                                  is_active=False))
                    await s.commit()
            for tartib, (fan, sinf, fayl, nom, izoh) in enumerate(MANIFEST, 1):
                yol = manba_ildiz / fayl
                if not yol.is_file():
                    stat["fayl_yoq"].append(fayl)
                    continue
                if (await s.execute(select(Book.id).where(Book.source_ref == fayl))).first():
                    stat["bor"] += 1
                    continue
                stat["yangi"] += 1
                if not yozamiz:
                    continue
                with open(yol, "rb") as pdf:
                    b = await xizmat.kitob_qosh(s, fan_kod=fan, sinf=sinf, nom=nom, tavsif=izoh,
                                                tartib=tartib, holat=holat, pdf=pdf, manba=fayl)
                print(f"  + #{b.id} {fan} {sinf}-sinf «{nom}» — {b.page_count} bet")
    finally:
        await eng.dispose()
    return stat


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", required=True)
    p.add_argument("--ombor", help="yopiq ombor papkasi (standart: data/kitoblar_private)")
    p.add_argument("--holat", default="published", choices=("draft", "published"))
    p.add_argument("--manba-ildiz", default=str(ILDIZ),
                   help="manifest yo'llari shu papkaga nisbatan (serverda repo manbalari yo'q — /tmp ga yuklanadi)")
    p.add_argument("--yoz", action="store_true")
    a = p.parse_args(argv)
    if a.ombor:
        os.environ["KITOB_OMBOR"] = a.ombor
    s = asyncio.run(_yukla(Path(a.baza), a.yoz, a.holat, Path(a.manba_ildiz)))
    print(f"Manifest: {len(MANIFEST)};  yangi {s['yangi']}, bor {s['bor']};  fayl yo'q: {s['fayl_yoq'] or '—'}")
    if s["fan_yaratildi"]:
        print("Geografiya fani bazada yo'q edi — nofaol holda " + ("yaratildi" if a.yoz else "yaratiladi"))
    if not a.yoz:
        print("(quruq rejim — hech narsa yozilmadi; --yoz bering)")
    return 1 if s["fayl_yoq"] else 0


if __name__ == "__main__":
    sys.exit(main())
