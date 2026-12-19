# -*- coding: utf-8 -*-
"""Excelni baza bilan parallel yangilaydi: 168-qism mavzu usullari.

Har usul qatoriga kitobning 14-bobidan nechta masala tegishli ekani va
ularning tartib raqamlari yoziladi -- shunda Excel va baza bir xil
manzarani ko'rsatadi. 1-bob uchun ishlatilgan skript bilan bir xil
uslubda ishlaydi.
"""
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Alignment, Font, PatternFill

ILDIZ = Path(__file__).resolve().parents[3]
XLS = (ILDIZ / "mavzularboyicha" / "matematika" /
       "Matematika_Milliy_Sertifikat_Mavzular_misol_turlari_2140++.xlsx")
SUBTOPIC = 168
USTUN_NOM = "IDC 14-bobdagi masalalar"

db = sqlite3.connect(f"file:{ILDIZ / 'data' / 'ai_ustoz.db'}?mode=ro", uri=True)
db.text_factory = lambda b: b.decode("utf-8", "replace")
db.row_factory = sqlite3.Row

holat = {}
for r in db.execute("""
        SELECT m.name, m."order" o,
               GROUP_CONCAT(x.source_number) raqamlar, COUNT(x.id) n
        FROM method_types m
        LEFT JOIN question_bank_v2 x
               ON x.method_type_id = m.id
              AND x.dedup_key LIKE 'idcgeo-b14-kitob-%'
        WHERE m.subtopic_id = ?
        GROUP BY m.id ORDER BY m."order" """, (SUBTOPIC,)):
    raqamlar = sorted(int(v) for v in (r["raqamlar"] or "").split(",") if v)
    holat[r["name"]] = (r["o"], r["n"], raqamlar)

zaxira = XLS.with_name(XLS.stem + "_zaxira_b14kitob_"
                       + datetime.now().strftime("%Y%m%d_%H%M") + XLS.suffix)
shutil.copyfile(XLS, zaxira)
wb = openpyxl.load_workbook(XLS)
ws = wb["Misol turlari"]

# Ustunlar 1-bobda qo'shilgan edi; bu safar faqat 13-bob ustuni qo'shiladi.
bosh = {}
for i in range(1, ws.max_column + 1):
    nom = ws.cell(1, i).value
    if nom in ("Usul №", USTUN_NOM):
        bosh[nom] = i
if "Usul №" not in bosh:
    i = ws.max_column + 1
    c = ws.cell(1, i, "Usul №")
    c.fill = PatternFill("solid", fgColor="1F4E78")
    c.font = Font(bold=True, color="FFFFFF")
    c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.column_dimensions[get_column_letter(i)].width = 9
    bosh["Usul №"] = i
if USTUN_NOM not in bosh:
    i = ws.max_column + 1
    c = ws.cell(1, i, USTUN_NOM)
    c.fill = PatternFill("solid", fgColor="1F4E78")
    c.font = Font(bold=True, color="FFFFFF")
    c.alignment = Alignment(wrap_text=True, vertical="center")
    ws.column_dimensions[get_column_letter(i)].width = 42
    bosh[USTUN_NOM] = i

yangilandi = 0
for r in ws.iter_rows(min_row=2):
    if r[1].value != SUBTOPIC:
        continue
    nom = r[5].value
    if nom not in holat:
        continue
    o, n, raqamlar = holat[nom]
    r[bosh["Usul №"] - 1].value = o
    r[bosh[USTUN_NOM] - 1].value = (
        "%d ta: %s" % (n, ", ".join(str(x) for x in raqamlar))
        if raqamlar else "0 ta")
    yangilandi += 1

wb.save(XLS)
print("Excel zaxirasi:", zaxira.name)
print(f"Yangilangan usul qatori: {yangilandi}")
print(f"Bazadagi usullar: {len(holat)}")
print(f"Usullarga biriktirilgan masalalar: "
      f"{sum(n for _, n, _ in holat.values())}")
for nom, (o, n, raqamlar) in sorted(holat.items(), key=lambda x: x[1][0]):
    print(f"  u{o:<3} {n:>2} ta  {nom}")
