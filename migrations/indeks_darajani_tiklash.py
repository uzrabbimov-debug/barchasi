# -*- coding: utf-8 -*-
"""Yechim matnidagi TUSHIB QOLGAN indeks va darajalarni tiklaydi.

NEGA. `bolim_nazorat.py` 21-50 bo'limda uchta yechimni belgiladi:
matn `Ep2`, `cm2`, `m3`, `x2/x1`, `10^-3` ko'rinishida yozilgan --
ya'ni pastki indeks ham, ko'rsatkich ham oddiy raqam bo'lib qolgan.
LaTeX bunga xato bermaydi, o'quvchi esa `cm2` ni «santimetr ikki» deb
o'qiydi, `cm^2` deb emas (06.09.2026 talabi: «index va darajalarni
aniq qilib ol»).

USUL. Avtomatik almashtirish EMAS -- har bir matn qo'lda qayta
yozilgan va hisobi tekshirilgan:
   35198: 125·(7/5)^2 = 125·1,96 = 245 mJ
   35104: 300·10^-7 = 3·10^-5 = 0,00003 W
   35185: 13,6·1,5 = 20,4  =>  h = 20,4/20,4 = 1 cm
Sabab -- `cm3` har doim ham hajm emas: `dm2`, `dm3` detsimetr kvadrat
va kub bo'lib, ular allaqachon TO'G'RI yozilgan (24855, 24866, 25125,
32402 ...). Ko'r almashtirish ularni buzardi.

Eski matn `indeks_darajani_tiklash_qaytarish.json` ga saqlanadi.

    venv/Scripts/python.exe migrations/indeks_darajani_tiklash.py
    venv/Scripts/python.exe migrations/indeks_darajani_tiklash.py --qaytar
"""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
QAYTARISH = Path(__file__).with_name("indeks_darajani_tiklash_qaytarish.json")

YANGI = {
    35198: (
        r"$E_{p2}=E_{p1}\cdot\left(\dfrac{x_2}{x_1}\right)^{2}"
        r"=125\cdot\left(\dfrac{7}{5}\right)^{2}=125\cdot1{,}96=245$ mJ. "
        r"Javob B."
    ),
    35104: (
        r"$1$ g$=10^{-3}$ kg, $1$ cm$^{2}=10^{-4}$ m$^{2}$. "
        r"Demak $1$ g$\cdot$cm$^{2}$/s$^{3}=10^{-3}\cdot10^{-4}=10^{-7}$ "
        r"kg$\cdot$m$^{2}$/s$^{3}=10^{-7}$ W. "
        r"$300$ g$\cdot$cm$^{2}$/s$^{3}=300\cdot10^{-7}=3\cdot10^{-5}"
        r"=0{,}00003$ W. Javob B."
    ),
    35185: (
        r"Suv ustunining balandligi: $V=m/\rho=204/1=204$ cm$^{3}$, "
        r"$h_{\text{suv}}=204/10=20{,}4$ cm ($S_1=10$ cm$^{2}$). "
        r"Simob $S_1$ tirsagida $h'$ ga tushib, $S_2$ tirsagida $h$ ga "
        r"ko'tariladi; hajm saqlanadi: $10\cdot h'=5\cdot h$, demak "
        r"$h'=h/2$. Bosimlar tengligi ajralish sathida: "
        r"$1\cdot20{,}4=13{,}6\cdot(h+h')=13{,}6\cdot1{,}5\cdot h"
        r"=20{,}4\cdot h$. Bundan $h=1$ cm. Javob D."
    ),
}


def qaytar(db) -> int:
    if not QAYTARISH.exists():
        print("qaytarish fayli yo'q -- hech narsa o'zgartirilmagan")
        return 1
    eski = json.loads(QAYTARISH.read_text(encoding="utf-8"))
    for kalit, matn in eski.items():
        db.execute("UPDATE question_bank_v2 SET answer_explanation=? "
                   "WHERE id=?", (matn, int(kalit)))
    db.commit()
    print("%d ta yechim eski holiga qaytarildi" % len(eski))
    return 0


def main() -> int:
    db = sqlite3.connect(BAZA)
    if "--qaytar" in sys.argv:
        return qaytar(db)

    eski = {}
    ozgargan = 0
    for i, matn in YANGI.items():
        r = db.execute("SELECT answer_explanation FROM question_bank_v2 "
                       "WHERE id=?", (i,)).fetchone()
        if r is None:
            print("  %6d  SAVOL YO'Q" % i)
            continue
        if r[0] == matn:
            print("  %6d  allaqachon tuzatilgan" % i)
            continue
        eski[str(i)] = r[0]
        db.execute("UPDATE question_bank_v2 SET answer_explanation=? "
                   "WHERE id=?", (matn, i))
        ozgargan += 1
        print("  %6d  tuzatildi" % i)

    if eski:
        QAYTARISH.write_text(json.dumps(eski, ensure_ascii=False, indent=1),
                             encoding="utf-8")
    db.commit()
    print("\n%d ta yechim tuzatildi. Qaytarish: %s"
          % (ozgargan, QAYTARISH.name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
