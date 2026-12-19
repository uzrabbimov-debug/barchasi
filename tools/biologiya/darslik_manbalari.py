# -*- coding: utf-8 -*-
"""Darsliklarning provenansi: qayerdan, qachon, qanday huquq bilan.

Har darslik uchun bitta yozuv: yuklab olingan manzil, o'lcham,
SHA-256, sinf, nashr yili, matn qatlami bor-yo'qligi va huquqiy
holati. Bu ro'yxat `Biology_Missing_Sources.xlsx` uchun asos bo'ladi
va keyinchalik «bu fayl qayerdan keldi?» degan savolga javob beradi.

Eski darsliklar `09_import/_manifest.json` dan olinadi (ular
`manba_yigish.py` orqali kelgan). Phase 2A.1 da qo'shilganlar shu
faylda ochiq yozilgan, chunki ular qo'lda, maqsadli qidiruv bilan
topilgan.

    venv/Scripts/python.exe tools/biologiya/darslik_manbalari.py
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
MANIFEST = FAN / "09_import" / "_manifest.json"
MUNDARIJA = FAN / "05_taksonomiya" / "_darslik_mundarija.json"
CHIQISH = FAN / "05_taksonomiya" / "_darslik_manbalari.json"

# Phase 2A.1 da maqsadli qidiruv bilan topilganlar.
# «kutilgan_nashr» — nmt02 havolasida ko'rsatilgan nashr.
YANGI = {
    "drs06a": {
        "url": "https://static.oliygoh.uz/uploads/4/botanika_6_uzb.pdf",
        "manba": "oliygoh.uz (static)",
        "sarlavha": "Biologiya (Botanika) 6 — muqovadan o'qildi",
        "nashriyot": "«O'zbekiston», Toshkent",
        "yil": 2017,
        "sinf": 6,
        "kutilgan_nashr": "O'. Pratov va boshqalar, 6-sinf, 2017",
        "nashr_mosligi": "MOS",
        "huquq": "Xalq ta'limi vazirligi tasdiqlagan darslik, ochiq "
                 "ta'lim portalida joylashgan; pullik emas",
    },
    "drs08a": {
        "url": "https://static.oliygoh.uz/uploads/4/"
               "odam_va_uning_salomatligi_8_uzb.pdf",
        "manba": "oliygoh.uz (static), muqovada eduportal.uz suv belgisi",
        "sarlavha": "Biologiya (Odam va uning salomatligi) 8 — "
                    "O. Mavlonov, T. Tilavov, B. Aminov",
        "nashriyot": "«O'qituvchi», Toshkent",
        "yil": 2019,
        "sinf": 8,
        "kutilgan_nashr": "O. Mavlonov va boshqalar, 8-sinf",
        "nashr_mosligi": "MOS",
        "huquq": "Xalq ta'limi vazirligi tavsiya etgan darslik, davlat "
                 "ta'lim portali suv belgisi bilan",
    },
    "drs08b": {
        "url": "https://n.ziyouz.com/books/darsliklar/yangi/8-sinf/"
               "Odam va uning salomatligi. 8-sinf (2014, B.Aminov, "
               "T.Tilavov).pdf",
        "manba": "Ziyouz kutubxonasi",
        "sarlavha": "Odam va uning salomatligi 8 — B. Aminov, T. Tilavov, "
                    "O. Mavlonov",
        "nashriyot": "«O'qituvchi», Toshkent",
        "yil": 2014,
        "sinf": 8,
        "kutilgan_nashr": "O. Mavlonov va boshqalar, 8-sinf",
        "nashr_mosligi": "NASHR FARQI — mualliflar bir xil, yil boshqa",
        "huquq": "ochiq kutubxona nusxasi",
    },
    "drs11a": {
        "url": "https://static.oliygoh.uz/uploads/4/biologiya_11_uzb.pdf",
        "manba": "oliygoh.uz (static)",
        "sarlavha": "Biologiya 11 — A. G'afurov va boshqalar",
        "nashriyot": "«Sharq», Toshkent",
        "yil": 2018,
        "sinf": 11,
        "kutilgan_nashr": "A. G'afurov va boshqalar, 11-sinf, «Sharq»",
        "nashr_mosligi": "MOS",
        "huquq": "Xalq ta'limi vazirligi tasdiqlagan darslik, ochiq "
                 "ta'lim portalida joylashgan",
    },
}


def _sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with yol.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def yig() -> list[dict]:
    eski = {}
    if MANIFEST.exists():
        for x in json.loads(MANIFEST.read_text(encoding="utf-8")):
            n = x["nomzod"]
            eski[n["id"]] = {"url": n["url"], "manba": n["manba"],
                             "sarlavha": n["nom"], "yil": n.get("yil"),
                             "huquq": "Phase 1 da tasdiqlangan"}

    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    matnli = {b["darslik"] for b in mund}

    natija = []
    for yol in sorted((FAN / "01_pdf").glob("drs*.pdf")):
        kod = yol.stem
        yozuv = dict(YANGI.get(kod) or eski.get(kod) or {})
        yozuv.update({
            "kod": kod,
            "fayl": str(yol.relative_to(ILDIZ)),
            "bayt": yol.stat().st_size,
            "sha256": _sha256(yol),
            "matn_qatlami": kod in matnli,
            "qoshilgan_bosqich": "2A.1" if kod in YANGI else "1",
        })
        m = re.match(r"drs(\d{2})", kod)
        yozuv.setdefault("sinf", int(m.group(1)) if m else None)
        natija.append(yozuv)
    return natija


def main() -> int:
    d = yig()
    CHIQISH.write_text(json.dumps(d, ensure_ascii=False, indent=2),
                       encoding="utf-8")
    print(f"Yozildi: {CHIQISH.relative_to(ILDIZ)}  ({len(d)} darslik)")
    for x in d:
        print(f"   {x['kod']}  {x['sinf']}-sinf  "
              f"{x['bayt'] // 1024 // 1024:3d} MB  "
              f"{'matnli' if x['matn_qatlami'] else 'SKAN'}  "
              f"{x.get('yil', '?')}  {x['qoshilgan_bosqich']}-bosqich")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
