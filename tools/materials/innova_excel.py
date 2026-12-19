# -*- coding: utf-8 -*-
"""Innova mundarijasiga MOSLANGAN alohida Excel yasaydi.

Nima qiladi. Asosiy Excel («Fizika_Milliy_Sertifikat_Mavzular») 134 ta
qism-mavzu va 3130 ta misol turini saqlaydi -- u Milliy Sertifikat
dasturi bo'yicha tuzilgan. Innova to'plami esa BOSHQACHA bo'lingan:
145 ta bo'lim, ular ba'zan bir qism-mavzuni ikkiga bo'ladi, ba'zan
bir nechtasini birlashtiradi.

Bu skript uchinchi faylni yasaydi: tuzilma INNOVA bo'yicha, ichida
faqat Innova'da HAQIQATAN savoli bor misol turlari.

NEGA ASOSIY EXCEL O'ZGARTIRILMAYDI. Undan `fanlar/fizika/` quvuri
oziqlanadi: 134 qism-mavzu, 2176 savol, 23 ta nazorat. Innova'da yo'q
misol turlarini o'sha fayldan o'chirish o'sha quvurni buzadi -- u
Innova'ga emas, Milliy Sertifikat dasturiga bog'langan. Shuning uchun
Innova kesimi ALOHIDA faylda beriladi, asl fayl daxlsiz qoladi.

Faqat O'QILGAN bo'limlar chiqadi: o'qilmagan bo'lim haqida «bu turda
savol yo'q» deb bo'lmaydi.

    python tools/materials/innova_excel.py
"""
from __future__ import annotations

import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
CHIQISH = ILDIZ / "fanlar" / "fizika" / "mavzular" / "Innova_mundarija_kesim.xlsx"


def main() -> int:
    import openpyxl

    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from innova_mundarija import MOSLIK, mundarija
    from innova_qamrov import OQILGAN

    nomlar = {r[0]: (r[1], r[2]) for r in mundarija() if r[0]}
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    # Excel kodi -> ai_ustoz subtopic id (fizika ichida)
    kod_id = {}
    for r in db.execute(
            'SELECT s.id AS sid, t."order" AS m, s."order" AS q '
            'FROM subtopics s JOIN topics t ON t.id = s.topic_id '
            'WHERE t.subject_id = 4'):
        kod_id[f"{r['m']:02d}{r['q']:02d}"] = r["sid"]

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Innova misol turlari"
    ws.append(["Innova bo'limi", "Bo'lim nomi", "Bet",
               "Excel qism-mavzu", "Misol turi", "Savol soni"])

    hisob = defaultdict(int)
    for bolim in sorted(OQILGAN):
        nom, bet = nomlar.get(bolim, ("?", 0))
        kod = MOSLIK.get(bolim)
        if kod is None:
            continue
        kodlar = [kod] if isinstance(kod, str) else list(kod)
        sidlar = [kod_id[k] for k in kodlar if k in kod_id]
        if not sidlar:
            print(f"OGOH: {bolim}-bo'lim uchun qism-mavzu topilmadi")
            continue
        belgi = ",".join("?" * len(sidlar))
        turlar = db.execute(
            f"SELECT m.id AS mid, m.name AS tur, s.name AS qism, "
            f"       COUNT(q.id) AS n "
            f"FROM method_types m "
            f"JOIN subtopics s ON s.id = m.subtopic_id "
            f"LEFT JOIN question_bank_v2 q ON q.method_type_id = m.id "
            f"     AND q.source_kind = 'innova' AND q.status = 'qc_passed' "
            f"WHERE m.subtopic_id IN ({belgi}) "
            f"GROUP BY m.id ORDER BY s.\"order\", m.\"order\"",
            tuple(sidlar)).fetchall()
        for t in turlar:
            if not t["n"]:
                hisob["tashlandi"] += 1
                continue          # Innova'da savoli yo'q -- kesimga kirmaydi
            ws.append([bolim, nom, bet, t["qism"], t["tur"], t["n"]])
            hisob["olindi"] += 1

    for ustun, en in zip("ABCDEF", (14, 44, 7, 40, 62, 12)):
        ws.column_dimensions[ustun].width = en
    ws.freeze_panes = "A2"
    wb.save(CHIQISH)

    print(f"o'qilgan bo'limlar: {sorted(OQILGAN)}")
    print(f"kesimga olingan misol turi: {hisob['olindi']}")
    print(f"Innova'da savoli yo'q (tashlandi): {hisob['tashlandi']}")
    print(f"yozildi: {CHIQISH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
