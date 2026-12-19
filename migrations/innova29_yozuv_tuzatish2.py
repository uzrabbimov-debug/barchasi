# -*- coding: utf-8 -*-
"""Innova 29-bo'lim ko'rigining IKKINCHI to'plami.

Birinchi to'plam (`innova29_yozuv_tuzatish.py`) mutaxassis ko'rsatgan
savollarni tuzatdi. Keyin hujjat qayta terilib, O'SHA NUQSON SINFI
bo'yicha qidirildi -- yana to'rtta savol va oltita usul nomi chiqdi.

Ikki sinf:

  1. `TJY` QISQARTMASI. Variantda qisqartma turishi kerak emas:
     o'quvchi uni formula deb o'qiydi (`$TJY$` matematika rejimida
     `T·J·Y` ko'paytmasiga o'xshab chiqadi). To'g'risi -- to'liq
     yozuv: «To'g'ri javob yo'q».

  2. BURCHAK `a` HARFI BILAN. Usul nomlarida `sin(a)`, `cos(a)` --
     bu yerdagi `a` burchak (alfa), tezlanish EMAS. Bir hujjatda
     `a` ham tezlanish, ham burchak bo'lib turishi o'quvchini
     chalg'itadi: `mg·sin(a)` ifodasini u «tezlanish sinusi» deb
     o'qiydi. `sin(b)` esa beta.

     Qavs ichidagi bitta harf trigonometrik funksiya argumenti
     bo'lgani uchun uni burchak deb olish XAVFSIZ: tezlanish
     sinusining fizik ma'nosi yo'q.

    venv/Scripts/python.exe migrations/innova29_yozuv_tuzatish2.py --quruq
    venv/Scripts/python.exe migrations/innova29_yozuv_tuzatish2.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

# Windows konsoli cp1251 -- yunon harfi chiqarilganda UnicodeEncodeError
# beradi va migratsiya bazaga YOZISHDAN OLDIN to'xtab qoladi. Xatoga
# chidamli chiqish shu holatni oldini oladi.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

JAVOB_YOQ = "To'g'ri javob yo'q"

# (savol id, ustun, eski, yangi, izoh)
SAVOLLAR = [
    (35690, "latex_body", "E) $TJY$ &", "E) %s &" % JAVOB_YOQ, "6-savol E"),
    (35690, "options_json", '"E": "TJY"', '"E": "%s"' % JAVOB_YOQ,
     "6-savol E (manba)"),
    (37749, "latex_body", "E) $TJY$ &", "E) %s &" % JAVOB_YOQ, "35-savol E"),
    (37749, "options_json", '"E": "TJY"', '"E": "%s"' % JAVOB_YOQ,
     "35-savol E (manba)"),
    (43767, "latex_body", "E) TJY &", "E) %s &" % JAVOB_YOQ, "72-savol E"),
    (43767, "options_json", '"E": "TJY"', '"E": "%s"' % JAVOB_YOQ,
     "72-savol E (manba)"),
    (38120, "latex_body", "Ishqalanish koeffitsiyenti mu qanday",
     "Ishqalanish koeffitsiyenti $\\mu$ qanday", "70-savol matni"),
    (38120, "stem_text", "koeffitsiyenti mu qanday",
     "koeffitsiyenti μ qanday", "70-savol manba matni"),
]

# Trigonometrik argumentdagi bitta harf -> yunon burchagi.
BURCHAK = [
    (re.compile(r"\b(sin|cos|tg|ctg)\(a\)"), r"\1(α)"),
    (re.compile(r"\b(sin|cos|tg|ctg)\(b\)"), r"\1(β)"),
]


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    print("### 1. Savollar ###")
    kesh: dict[tuple[int, str], str] = {}
    topilmadi = []
    for sid, ustun, eski, yangi, izoh in SAVOLLAR:
        kalit = (sid, ustun)
        if kalit not in kesh:
            r = db.execute(
                "SELECT %s AS q FROM question_bank_v2 WHERE id=?" % ustun,
                (sid,)).fetchone()
            if r is None:
                topilmadi.append("%d: savol yo'q" % sid)
                continue
            kesh[kalit] = r["q"] or ""
        if eski not in kesh[kalit]:
            topilmadi.append("%d.%s: «%s» topilmadi" % (sid, ustun, izoh))
            continue
        kesh[kalit] = kesh[kalit].replace(eski, yangi)
        print("  %6d %-13s %s" % (sid, ustun, izoh))

    print()
    print("### 2. Usul nomlari ###")
    usullar = {}
    for r in db.execute(
            "SELECT m.id, m.name FROM method_types m JOIN topics t "
            "ON t.id=m.topic_id WHERE t.subject_id=4").fetchall():
        yangi = r["name"]
        for nq, alm in BURCHAK:
            yangi = nq.sub(alm, yangi)
        if yangi != r["name"]:
            usullar[r["id"]] = yangi
            print("  %6d %s" % (r["id"], yangi[:96]))

    if topilmadi:
        print("\nOGOHLANTIRISH:")
        for x in topilmadi:
            print("   ", x)

    print("\nsavol maydoni: %d, usul nomi: %d" % (len(kesh), len(usullar)))
    if quruq:
        print("quruq -- bazaga yozilmadi")
        return 0
    if not kesh and not usullar:
        print("o'zgarish yo'q")
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("zaxira:", zaxira.name)
    for (sid, ustun), matn in kesh.items():
        db.execute("UPDATE question_bank_v2 SET %s=? WHERE id=?" % ustun,
                   (matn, sid))
    for mid, nom in usullar.items():
        db.execute("UPDATE method_types SET name=? WHERE id=?", (nom, mid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
