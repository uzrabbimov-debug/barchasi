#!/usr/bin/env python3
"""AUDIT va QAMROV Excel fayllari: .venv/bin/python skript/hisobot_xlsx.py
Natija: natija/hisobot/UZZEHN_Tarix_AUDIT.xlsx, natija/hisobot/UZZEHN_Tarix_QAMROV.xlsx, natija/hisobot/statistika.json"""
import json, os, collections
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

ASOS = "/opt/claude-navbat/ish/5"
OUT = f"{ASOS}/natija/hisobot"
SARLAVHA = PatternFill("solid", fgColor="2B2E83")


def varaq(wb, nom, ustunlar, qatorlar, kenglik):
    ws = wb.create_sheet(nom)
    ws.append(ustunlar)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = SARLAVHA
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for q in qatorlar:
        ws.append(["" if v is None else v for v in q])
    for i, w in enumerate(kenglik, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def foiz(a, b):
    return round(100 * a / b, 1) if b else None


audit_q, test_q, el_q, mavzu_q, bank_q, konf_q, naz_q = [], [], [], [], [], [], []
stat = {"mavzular": []}
for n in range(1, 24):
    p = f"{ASOS}/ish_mat/{n:02d}"
    kod = f"trd_11_{n:03d}"
    fn = f"{ASOS}/natija/tarix/json/{kod}.json"
    if not os.path.exists(fn):
        continue
    F = json.load(open(fn, encoding="utf-8"))
    X = json.load(open(f"{p}/xarita.json", encoding="utf-8"))
    A = json.load(open(f"{p}/audit.json", encoding="utf-8"))
    nz = json.load(open(f"{p}/nazorat.json", encoding="utf-8")) if os.path.exists(f"{p}/nazorat.json") else None
    nzm = collections.defaultdict(list)
    for r in (nz or {}).get("tuzatishlar", []):
        nzm[r["id"]].append(f"{r.get('turi', '')}: {r.get('muammo', '')} → {r.get('tuzatish', '')}")
        naz_q.append([n, F["mavzu"], r["id"], r.get("turi"), r.get("muammo"), r.get("tuzatish")])
    mav = F["mavzu"]
    E = {e["id"]: e for e in X["elementlar"]}
    yak = collections.defaultdict(list)
    for t in F["testlar"]:
        for b in t.get("be_idlar") or []:
            yak[b].append(t["id"])
    asl = collections.defaultdict(list)
    for a in A:
        for b in a.get("be_idlar") or []:
            asl[b].append(a["asl_id"])
    byid = {t["id"]: t for t in F["testlar"]}
    for a in A:
        t = byid.get(a.get("yangi_id")) or {}
        tek = "Mustaqil nazoratdan o‘tdi" if nz else "Muallif o‘z-o‘zini tekshirdi"
        if a.get("yangi_id") in nzm:
            tek = "Nazoratda tuzatildi: " + " | ".join(nzm[a["yangi_id"]])
        audit_q.append([a["asl_id"], a.get("yangi_id"), n, mav, a.get("eski_daraja"), a.get("yangi_daraja"),
                        a.get("bilim_elementi"), t.get("bilim_elementi") if a.get("qaror") == "ALMASHTIRISH" else None,
                        a.get("kognitiv_haqiqiy"), t.get("kognitiv"),
                        ", ".join(map(str, a.get("buzilgan_mezonlar") or [])), a.get("muammo"),
                        "ha" if a.get("fakt_xato") else "", ", ".join(a.get("takror_bilan") or []),
                        a.get("qaror"), a.get("sabab"), a.get("manba"), a.get("yakuniy_holat"), tek])
    for t in F["testlar"]:
        test_q.append([t["id"], n, mav, t["daraja"], t.get("tur"), t.get("ms_turi"), t["savol"], t["A"], t["B"], t["C"],
                       t["D"], t["kalit"], t.get("izoh"), t.get("distraktor_izoh"), t.get("bilim_elementi"),
                       ", ".join(t.get("be_idlar") or []), t.get("kognitiv"), t.get("manba_bet"), t.get("audit_holati"),
                       t.get("asl_id")])
    yaroqli = [e for e in E.values() if e.get("testga_yaroqli", True)]
    for e in X["elementlar"]:
        k = len(yak[e["id"]])
        holat = "yaroqsiz" if not e.get("testga_yaroqli", True) else ("qamralmagan" if not k else
                                                                       ("ko‘p takror (≥4)" if k >= 4 else "qamralgan"))
        el_q.append([n, mav, e["id"], e["nom"], e.get("toifa"), e.get("muhimlik"), e.get("paragraf"), e.get("bet"),
                     "ha" if e.get("testga_yaroqli", True) else "yo‘q", ", ".join(asl[e["id"]]), ", ".join(yak[e["id"]]),
                     k, holat, e.get("istisno")])
    for b in X.get("qoshimcha_bank", []):
        e = E.get(b.get("element"), {})
        bank_q.append([n, mav, b.get("element"), e.get("nom"), e.get("muhimlik"), e.get("bet"), b.get("tavsiya")])
    for c in X.get("manba_konflikt", []):
        konf_q.append([n, mav, c.get("masala"), c.get("darslik"), c.get("qollanma_yoki_hozirgi"), c.get("holat")])

    def q(filtr, manba):
        s = [e for e in yaroqli if filtr(e)]
        return len(s), sum(1 for e in s if manba[e["id"]])
    xatosiz_asl = collections.defaultdict(list)
    for a in A:
        if not a.get("fakt_xato"):
            for b in a.get("be_idlar") or []:
                xatosiz_asl[b].append(a["asl_id"])
    r = {"n": n, "kod": kod, "mavzu": mav, "elementlar": len(yaroqli)}
    for nom, fl in [("umumiy", lambda e: True), ("A", lambda e: e["muhimlik"] == "A"), ("B", lambda e: e["muhimlik"] == "B"),
                    ("C", lambda e: e["muhimlik"] == "C"), ("sabab", lambda e: e.get("toifa") == "sabab-oqibat"),
                    ("xronologiya", lambda e: e.get("toifa") in ("sana", "bosqich")),
                    ("manba", lambda e: e.get("toifa") == "hujjat")]:
        jami, oldin = q(fl, xatosiz_asl)
        _, keyin = q(fl, yak)
        r[nom] = {"jami": jami, "oldin": oldin, "keyin": keyin, "oldin_%": foiz(oldin, jami), "keyin_%": foiz(keyin, jami)}
    qc = collections.Counter(a["qaror"] for a in A)
    hc = collections.Counter(t["audit_holati"] for t in F["testlar"])
    r["qarorlar"] = dict(qc)
    r["holatlar"] = dict(hc)
    r["fakt_xato"] = sum(1 for a in A if a.get("fakt_xato"))
    r["takror"] = sum(1 for a in A if a.get("takror_bilan"))
    r["daraja_notogri"] = sum(1 for a in A if a.get("haqiqiy_daraja") != a.get("eski_daraja"))
    r["daraja_kochgan"] = sum(1 for a in A if a.get("yangi_daraja") and a.get("yangi_daraja") != a.get("eski_daraja"))
    r["mezonlar"] = dict(collections.Counter(m for a in A for m in a.get("buzilgan_mezonlar") or []))
    r["manba_tahlili_savol"] = sum(1 for t in F["testlar"] if t.get("tur") == "Manba tahlili")
    r["kognitiv"] = {d: dict(collections.Counter(t["kognitiv"] for t in F["testlar"] if t["daraja"] == d)) for d in range(1, 6)}
    r["ms_turi"] = dict(collections.Counter(t.get("ms_turi") for t in F["testlar"] if t["daraja"] == 5))
    r["kalit"] = dict(collections.Counter(t["kalit"] for t in F["testlar"]))
    r["ortacha_be"] = {d: round(sum(len(t["be_idlar"]) for t in F["testlar"] if t["daraja"] == d) / 20, 2) for d in range(1, 6)}
    r["nazorat_tuzatish"] = len((nz or {}).get("tuzatishlar", []))
    r["nazorat"] = bool(nz)
    r["hal_etilmagan"] = (X.get("mavzu_xulosa") or {}).get("hal_etilmagan")
    r["dastlabki_muammolar"] = (X.get("mavzu_xulosa") or {}).get("dastlabki_muammolar")
    stat["mavzular"].append(r)
    mavzu_q.append([n, mav, len(yaroqli), sum(1 for e in yaroqli if e["muhimlik"] == "A"),
                    sum(1 for e in yaroqli if e["muhimlik"] == "B"), sum(1 for e in yaroqli if e["muhimlik"] == "C"),
                    r["umumiy"]["oldin_%"], r["umumiy"]["keyin_%"], r["A"]["keyin_%"], r["B"]["keyin_%"], r["C"]["keyin_%"],
                    r["sabab"]["keyin_%"], r["xronologiya"]["keyin_%"], r["manba"]["keyin_%"], r["manba_tahlili_savol"],
                    sum(1 for e in yaroqli if not yak[e["id"]]), sum(1 for e in yaroqli if len(yak[e["id"]]) >= 4)])

wb = Workbook(); wb.remove(wb.active)
varaq(wb, "Audit (asl 2300)", ["Test ID (asl)", "Yangi ID", "№", "Mavzu", "Eski daraja", "Yangi daraja", "Bilim elementi (asl)",
      "Bilim elementi (yangi savol)", "Kognitiv (asl, haqiqiy)", "Kognitiv (yakuniy)", "Buzilgan mezonlar (1–12)", "Muammo",
      "Fakt xato", "Takror bilan", "Qaror", "Sabab", "Manba", "Yakuniy holat", "Tekshiruv"], audit_q,
      [16, 11, 4, 28, 7, 7, 34, 34, 11, 11, 10, 40, 6, 18, 16, 45, 10, 12, 40])
varaq(wb, "Yakuniy testlar", ["ID", "№", "Mavzu", "Daraja", "Tur", "MS+ turi", "Savol", "A", "B", "C", "D", "Kalit", "Izoh",
      "Distraktorlar izohi", "Bilim elementi", "Elementlar", "Kognitiv", "Manba (bet)", "Audit holati", "Asl ID"], test_q,
      [11, 4, 24, 6, 12, 10, 60, 25, 25, 25, 25, 5, 50, 40, 30, 16, 10, 8, 11, 16])
varaq(wb, "Mustaqil nazorat", ["№", "Mavzu", "ID", "Turi", "Muammo", "Tuzatish"], naz_q, [4, 28, 11, 12, 60, 60])
mz = [[r["n"], r["mavzu"], r["qarorlar"].get("SAQLASH", 0), r["qarorlar"].get("TAHRIRLASH", 0),
       r["qarorlar"].get("DARAJANI O‘ZGARTIRISH", 0), r["qarorlar"].get("ALMASHTIRISH", 0),
       r["qarorlar"].get("MANBA BILAN TEKSHIRISH", 0), r["fakt_xato"], r["takror"], r["daraja_notogri"], r["daraja_kochgan"],
       r["nazorat_tuzatish"], r["hal_etilmagan"]] for r in stat["mavzular"]]
varaq(wb, "Mavzular bo‘yicha", ["№", "Mavzu", "Saqlash", "Tahrirlash", "Darajani o‘zgartirish", "Almashtirish",
      "Manba bilan tekshirish", "Fakt xato", "Takrorli", "Daraja noto‘g‘ri", "Daraja ko‘chdi", "Nazoratda tuzatildi",
      "Hal etilmagan"], mz, [4, 40, 9, 9, 11, 11, 11, 8, 8, 9, 9, 10, 50])
wb.save(f"{OUT}/UZZEHN_Tarix_AUDIT.xlsx")

wb = Workbook(); wb.remove(wb.active)
varaq(wb, "Mavzular qamrovi", ["№", "Mavzu", "Yaroqli elementlar", "A", "B", "C", "Dastlabki qamrov %", "Yakuniy qamrov %",
      "A qamrov %", "B qamrov %", "C qamrov %", "Sabab-oqibat %", "Xronologiya %", "Hujjat/manba %",
      "Manba tahlili savollari", "Qamralmagan", "Ko‘p takror (≥4)"], mavzu_q,
      [4, 40, 9, 5, 5, 5, 10, 10, 9, 9, 9, 10, 10, 10, 9, 9, 9])
varaq(wb, "Bilim elementlari", ["№", "Mavzu", "Element ID", "Bilim elementi", "Toifa", "Muhimlik", "Paragraf", "Bet",
      "Testga yaroqli", "Asl savollar", "Yakuniy savollar", "Soni", "Holat", "Istisno sababi"], el_q,
      [4, 24, 10, 55, 12, 7, 7, 7, 7, 30, 30, 5, 14, 35])
varaq(wb, "Qo‘shimcha bank", ["№", "Mavzu", "Element", "Bilim elementi", "Muhimlik", "Bet", "Tavsiya"], bank_q,
      [4, 28, 10, 50, 7, 7, 60])
varaq(wb, "Manba ziddiyatlari", ["№", "Mavzu", "Masala", "Darslik (2018)", "Qo‘llanma / hozirgi holat", "Holat"], konf_q,
      [4, 28, 35, 45, 45, 30])
wb.save(f"{OUT}/UZZEHN_Tarix_QAMROV.xlsx")
json.dump(stat, open(f"{OUT}/statistika.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("audit:", len(audit_q), "test:", len(test_q), "element:", len(el_q), "mavzu:", len(mavzu_q))
