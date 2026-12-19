# -*- coding: utf-8 -*-
"""Excel «Misol turlari» varag'iga Innova qamrovini yozadi.

Nega kerak. Innova bo'limidan qo'llanma yasaganda ba'zi misol turida
«Misol topilmadi» chiqadi. Buning UCH sababi bor va ular bir-biridan
tubdan farq qiladi:

  1. Innova to'plamida shu usulga oid savol UMUMAN YO'Q;
  2. savol bor, lekin noto'g'ri turga biriktirilgan (tasnif xatosi);
  3. savol bor, lekin chizmasi qurilmagan va filtr uni chiqarib
     tashlagan.

Ikkinchi va uchinchisi -- bizning ish, tuzatiladi. Birinchisi esa
o'zgarmas fakt: kitobda yo'q narsani yaratib bo'lmaydi (to'qish man
etilgan). Shu farq Excel'da yozib qo'yilmasa, har safar qaytadan
tekshirishga to'g'ri keladi.

Ikkita ustun qo'shiladi, mavjud kataklarga TEGILMAYDI:
  «Innova bo'limi»  -- shu qism-mavzuni qamragan Innova bo'lim(lar)i;
  «Innova qamrovi»  -- o'sha bo'lim(lar)dan shu turga tushgan savol
                       soni; 0 bo'lsa «yo'q».

    python tools/materials/innova_qamrov.py --quruq
    python tools/materials/innova_qamrov.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
NOM = "Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx"
EXCEL = ILDIZ / "fanlar" / "fizika" / "mavzular" / NOM
# Asl nusxa. `testlar_nazorat.py` ikkala faylni HASH bilan solishtiradi:
# bittasi yangilanib ikkinchisi qolsa nazorat yiqiladi. Shuning uchun
# ikkalasi ham bir vaqtda yoziladi.
ASL = ILDIZ / "mavzularboyicha" / "fizika" / NOM
VARAQ = "Misol turlari"
YANGI = ("Innova bo'limi", "Innova qamrovi")

# Innova PDF idan HAQIQATAN ko'chirib olingan bo'limlar. Faqat shular
# haqida «yo'q» deyish mumkin -- qolgan bo'limlar hali o'qilmagan va
# ularni «yo'q» deb belgilash YOLG'ON bo'lardi: 145 bo'limdan ikkitasi
# o'qilgan holda 2909 qatorga «Innova'da yo'q» deb yozib qo'yish
# butun jadvalni ishonchsiz qiladi.
OQILGAN = {25, 26, 29}


def innova_bolimlari() -> dict[str, list[int]]:
    """Excel qism-mavzu kodi -> uni qamragan Innova bo'limlari."""
    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from innova_mundarija import MOSLIK
    teskari: dict[str, list[int]] = defaultdict(list)
    for bolim, kod in MOSLIK.items():
        if kod is None:
            continue
        for k in ([kod] if isinstance(kod, str) else kod):
            teskari[k].append(bolim)
    return dict(teskari)


def qamrov(db) -> dict[tuple[str, str], int]:
    """(qism-mavzu nomi, usul nomi) -> Innova savollari soni."""
    n: dict[tuple[str, str], int] = defaultdict(int)
    for r in db.execute(
            "SELECT s.name AS qism, m.name AS usul, COUNT(*) AS n "
            "FROM question_bank_v2 q "
            "JOIN method_types m ON m.id = q.method_type_id "
            "JOIN subtopics s ON s.id = m.subtopic_id "
            "WHERE q.source_kind = 'innova' "
            "GROUP BY 1, 2"):
        n[(r["qism"], r["usul"])] = r["n"]
    return n


def main() -> int:
    quruq = "--quruq" in sys.argv
    import openpyxl

    # Qulf fayli qolib ketgan bo'lishi mumkin (Excel to'satdan yopilsa).
    # Shuning uchun faylning O'ZI yozish uchun ochiladimi -- shuni
    # tekshiramiz, `~$` fayli borligi o'zi yetarli dalil emas.
    for y in (EXCEL, ASL):
        if not y.exists():
            print(f"XATO: topilmadi -- {y}")
            return 1
        try:
            with open(y, "r+b"):
                pass
        except OSError as e:
            print(f"BAND: {y.name} boshqa dasturda ochiq ({e}). Yoping.")
            return 1

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    bolimlar = innova_bolimlari()
    sanoq = qamrov(db)

    # Excel qism-mavzu NOMI -> kodi
    sys.path.insert(0, str(ILDIZ / "tools" / "materials"))
    from qism_mavzular import royxat
    kod_nomdan = {q["nom"]: q["id"] for q in royxat()}

    wb = openpyxl.load_workbook(EXCEL)
    ws = wb[VARAQ]
    sarlavha = [c.value for c in ws[1]]
    for nom in YANGI:
        if nom in sarlavha:
            print(f"«{nom}» ustuni allaqachon bor -- qayta yoziladi")
    ustun = {}
    for nom in YANGI:
        ustun[nom] = (sarlavha.index(nom) + 1 if nom in sarlavha
                      else ws.max_column + 1)
        ws.cell(row=1, column=ustun[nom], value=nom)
        sarlavha = [c.value for c in ws[1]]

    qism_ust = sarlavha.index("Qism mavzu") + 1
    usul_ust = sarlavha.index("Usul nomi (misol turi)") + 1

    hisob = {"bor": 0, "yo'q": 0, "tekshirilmagan": 0,
             "bog'lanmagan": 0, "nomsiz": 0}
    yoqlar: list[tuple[str, str]] = []
    for i in range(2, ws.max_row + 1):
        qism = ws.cell(row=i, column=qism_ust).value
        usul = ws.cell(row=i, column=usul_ust).value
        if not qism or not usul:
            hisob["nomsiz"] += 1
            continue
        kod = kod_nomdan.get(str(qism).strip())
        bl = bolimlar.get(kod or "", [])
        ws.cell(row=i, column=ustun[YANGI[0]],
                value=", ".join(str(b) for b in bl) if bl else "—")
        if not bl:
            hisob["bog'lanmagan"] += 1
            ws.cell(row=i, column=ustun[YANGI[1]], value="Innova qamramaydi")
            continue
        n = sanoq.get((str(qism).strip(), str(usul).strip()), 0)
        if n:
            ws.cell(row=i, column=ustun[YANGI[1]], value=n)
            hisob["bor"] += 1
        elif set(bl) & OQILGAN:
            # Bo'lim o'qilgan, savol topilmadi -- bu HAQIQIY yo'qlik
            ws.cell(row=i, column=ustun[YANGI[1]], value="yo'q")
            hisob["yo'q"] += 1
            yoqlar.append((str(qism).strip(), str(usul).strip()))
        else:
            ws.cell(row=i, column=ustun[YANGI[1]], value="tekshirilmagan")
            hisob["tekshirilmagan"] += 1

    # Hisobot Excel dan MUSTAQIL yoziladi: fayl Excel'da ochiq
    # bo'lsa ham ma'lumot yo'qolmasin.
    hisobot = EXCEL.parent / "INNOVA-QAMROV.md"
    satr = ["# Innova qamrovi", "",
            f"O'qilgan Innova bo'limlari: {sorted(OQILGAN)}", "",
            "| Holat | Soni | Ma'nosi |", "|---|---|---|",
            f"| bor | {hisob['bor']} | Innova'dan savol topildi |",
            f"| yo'q | {hisob[chr(121)+chr(111)+chr(39)+chr(113)]} | "
            "bo'lim o'qilgan, bunday savol yo'q |",
            f"| tekshirilmagan | {hisob['tekshirilmagan']} | "
            "Innova bo'limi hali ko'chirilmagan |",
            f"| Innova qamramaydi | "
            f"{hisob['bog' + chr(39) + 'lanmagan']} | "
            "bu qism-mavzuga mos Innova bo'limi yo'q |",
            "", "## O'qilgan bo'limlarda topilmagan usullar", ""]
    for (q, u) in sorted(yoqlar):
        satr.append(f"- **{q}** — {u}")
    hisobot.write_text("\n".join(satr) + "\n", encoding="utf-8")
    print(f"hisobot: {hisobot}")

    print(f"qatorlar: {ws.max_row - 1}")
    for k, v in hisob.items():
        print(f"   {k}: {v}")
    if quruq:
        print("(quruq -- Excel ga yozilmadi)")
        return 0

    vaqt = f"{datetime.now():%Y%m%d_%H%M%S}"
    for y in (EXCEL, ASL):
        zaxira = y.with_name(f"{y.stem}.{vaqt}.zaxira.xlsx")
        shutil.copy2(y, zaxira)
        wb.save(y)
        print(f"yozildi: {y}  (zaxira: {zaxira.name})")
    import hashlib
    imzo = {y.name: hashlib.md5(y.read_bytes()).hexdigest()[:12]
            for y in (EXCEL, ASL)}
    print("imzo:", set(imzo.values()))
    if len(set(imzo.values())) != 1:
        print("XATO: ikki nusxa bir xil bo'lmadi")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
