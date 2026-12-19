#!/usr/bin/env python3
"""JSON fayllardan ustoz tekshiruvi uchun Excel: python3 yig.py natija/<fan>
Har bo'lim (sinf/bo'lim) uchun bitta fayl, jamoaning 5 darajali test banki formatida."""
import collections, json, sys
from pathlib import Path
try:
    import openpyxl
except ImportError:
    sys.exit("openpyxl kerak: vazifa papkasida venv yarating va o'rnating (.venv/bin/pip install openpyxl)")
from openpyxl.styles import Font, PatternFill, Alignment
DAR = {1: "Juda oson", 2: "Oson", 3: "O‘rta", 4: "Qiyin", 5: "Juda qiyin"}
d = Path(sys.argv[1]); (d / "excel").mkdir(parents=True, exist_ok=True)
gr = collections.defaultdict(list)
for f in sorted((d / "json").glob("*.json")):
    j = json.load(open(f, encoding="utf-8")); gr[j.get("bolim") or "Boshqa"].append(j)
for bolim, mv in gr.items():
    wb = openpyxl.Workbook(); y = wb.active; y.title = "Yoriqnoma"
    y.append([f"UZZEHN · {bolim} · 5 DARAJALI TEST BANKI (yangi, tekshiruvda)"]); y["A1"].font = Font(bold=True, size=13)
    y.append([]); y.append(["Ko‘rsatkich", "Qiymat"])
    y.append(["Mavzular", len(mv)]); y.append(["Mavzu boshiga", "100 ta (5 daraja × 20)"])
    y.append(["Status", "TEKSHIRUVDA — ustoz tasdiqlagach import qilinadi"])
    m = wb.create_sheet("Mavzular"); m.append(["Mavzu kodi", "Nomi", "Manba", *DAR.values(), "Jami"])
    t = wb.create_sheet("Testlar")
    t.append(["ID", "Mavzu kodi", "Mavzu nomi", "Qiyinlik", "Savol turi", "Savol", "A", "B", "C", "D", "Kalit", "Izoh", "Manba bet", "Status", "Rasm"])
    k = wb.create_sheet("Kalitlar"); k.append(["ID", "Mavzu kodi", "Qiyinlik", "Kalit"])
    jami = 0
    for j in mv:
        sanoq = collections.Counter(x["daraja"] for x in j["testlar"])
        m.append([j["mavzu_kodi"], j["mavzu"], j.get("manba", ""), *[sanoq.get(i, 0) for i in DAR], len(j["testlar"])])
        for n, x in enumerate(sorted(j["testlar"], key=lambda x: x["daraja"]), 1):
            i = f"{j['mavzu_kodi']}-Y{n:03d}"
            t.append([i, j["mavzu_kodi"], j["mavzu"], DAR[x["daraja"]], x.get("tur", ""), x["savol"], x["A"], x["B"], x["C"], x["D"],
                      x["kalit"], x.get("izoh", ""), x.get("manba_bet", ""), "TEKSHIRUVDA",
                      json.dumps(x["rasm"], ensure_ascii=False) if x.get("rasm") else ""])
            k.append([i, j["mavzu_kodi"], DAR[x["daraja"]], x["kalit"]]); jami += 1
    q = wb.create_sheet("QA"); q.append(["Tekshiruv", "Natija", "Holat"])
    q.append(["Mavzular soni", len(mv), "PASS"]); q.append(["Jami test", jami, "PASS" if jami == 100 * len(mv) else "TEKSHIR"])
    for ws in (m, t, k, q):
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2A2E7A")
        ws.freeze_panes = "A2"
    for col, w in zip("ABCDEFGHIJKLMN", (16, 14, 30, 11, 14, 60, 28, 28, 28, 28, 7, 50, 10, 13)):
        t.column_dimensions[col].width = w
    for row in t.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    nom = "".join(ch if ch.isalnum() else "_" for ch in bolim)[:60]
    wb.save(d / "excel" / f"{nom}.xlsx"); print("✓", nom, jami)
