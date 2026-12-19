# -*- coding: utf-8 -*-
"""Chizmada g'altakka yetib bormagan iplarni ulaydi.

MUAMMO. Ip jismdan chiqib g'altakka BORMASDAN havoda uzilib qolgan.
Bu bezak emas: ulanmagan ip kuch uzatmaydi. O'quvchi chizmaga qarab
ikkita ALOHIDA jism ko'radi va sistemani bog'lamaydi -- masalaning
mohiyati esa aynan ularning bir ip bilan bog'langanida.

Nazorat (`qollanma_nazorat.py`, «ip g'altakka yetib bormagan») butun
bank bo'ylab uchta savol topdi.

  43806 -- ikkala ip ham kalta (0,43 va 0,62; g'altak radiusi 0,22).
           Iplar burilgan scope ichida, g'altak esa tashqarisida.
  43807 -- qiya tekislikdagi jismning ipi 0,24 da to'xtagan (r=0,17).
  31361 -- bu yerda IP emas, G'ALTAK noto'g'ri joyda. Ikkala ip uchi
           ham markaz 4,74 ekanini ko'rsatadi: gorizontal ip 4,74 da
           tugaydi (yuqori urinma), tushuvchi ip 5,08 da (o'ng urinma
           = 4,74+0,34), osilgan yuk ham 5,08 ga markazlashgan.
           G'altak esa 4,2 ga -- stol chekkasiga qo'yilgan. Uni 4,2 da
           qoldirib ipni qisqartirsak, yuk stolning tik yuzasiga
           kirib ketadi; shuning uchun g'altak suriladi.

Ip uzunliklari CHIZILGAN doiraga tegadigan qilib hisoblangan: ip
chizig'i bilan g'altak markazi orasidagi masofa radiusdan kichik,
demak chiziq doirani kesib o'tadi -- kesishish nuqtasi olindi.

    venv/Scripts/python.exe migrations/ipni_galtakka_ulash.py --quruq
    venv/Scripts/python.exe migrations/ipni_galtakka_ulash.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# (id, eski, yangi, izoh)
TUZATISH = [
    # 43806: ikki qiya tekislik cho'qqisidagi g'altak (2,17; 3,06) r=0,22.
    # Chap ip 53 daraja scope ichida: lokal uzunlik 1,35 -> 1,57.
    (43806,
     r"\draw[tzchiz] (0.40,0.23) -- (1.35,0.23);",
     r"\draw[tzchiz] (0.40,0.23) -- (1.57,0.23);",
     "m1 ipi g'altakka uzaytirildi"),
    # O'ng ip -37 daraja scope ichida: 1,90 -> 2,31.
    (43806,
     r"\draw[tzchiz] (-0.40,0.23) -- (-1.90,0.23);",
     r"\draw[tzchiz] (-0.40,0.23) -- (-2.31,0.23);",
     "m2 ipi g'altakka uzaytirildi"),
    # 43807: qiya tekislikdagi jismning yuqoriga ketgan ipi.
    (43807,
     r"\draw[tzchiz] (0.42,0.25) -- (1.28,0.25);",
     r"\draw[tzchiz] (0.42,0.25) -- (1.44,0.25);",
     "qiya tekislik ipi g'altakka uzaytirildi"),
    # 31361: g'altak ikkala ip ko'rsatgan joyga suriladi.
    (31361,
     r"\fzblok{4.2}{0.4}{0.34}",
     r"\fzblok{4.74}{0.4}{0.34}",
     "g'altak iplar ko'rsatgan markazga surildi"),
]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    kesh: dict[int, str] = {}
    topilmadi = []
    for sid, eski, yangi, izoh in TUZATISH:
        if sid not in kesh:
            r = db.execute("SELECT latex_body FROM question_bank_v2 "
                           "WHERE id=?", (sid,)).fetchone()
            if r is None:
                topilmadi.append("%d: savol yo'q" % sid)
                continue
            kesh[sid] = r["latex_body"] or ""
        if kesh[sid].count(eski) != 1:
            topilmadi.append("%d: «%s» %d marta uchradi (1 kutilgan)"
                             % (sid, izoh, kesh[sid].count(eski)))
            continue
        kesh[sid] = kesh[sid].replace(eski, yangi)
        print("  %6d %s" % (sid, izoh))

    if topilmadi:
        print("\nOGOHLANTIRISH:")
        for x in topilmadi:
            print("   ", x)

    # Tuzatish HAQIQATAN yordam berdimi -- nazoratning o'zidan so'raladi.
    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from qollanma_nazorat import chizma_nuqsonlari  # noqa: E402
    print("\nnazorat:")
    for sid, matn in kesh.items():
        qoldi = [x for x in chizma_nuqsonlari(matn) if "g'altak" in x]
        print("  %6d %s" % (sid, qoldi or "toza"))

    print("\nyozuv: %d savol" % len(kesh))
    if quruq or not kesh:
        if quruq:
            print("quruq -- bazaga yozilmadi")
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for sid, matn in kesh.items():
        db.execute("UPDATE question_bank_v2 SET latex_body=? WHERE id=?",
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
