# -*- coding: utf-8 -*-
"""Yakuniy hisobotlar: B audit jadvali, C qamrov matritsasi, E o‘zgarishlar (xlsx), A audit hisoboti va
D yakuniy testlar (docx; PDF — soffice bilan). Ishga tushirish: .venv/bin/python gen/hisobot.py [bo‘lim raqamlari]"""
import json, sys, difflib, collections, subprocess, re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from k import MV, KOMP, ASL  # noqa: E402

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ILDIZ = Path(__file__).resolve().parent.parent
J = ILDIZ / "natija" / "msplus" / "fizika" / "json"
RASM = ILDIZ / "natija" / "msplus" / "fizika" / "rasm"
AUD = ILDIZ / "natija" / "audit"
HIS = ILDIZ / "natija" / "hisobot"
HIS.mkdir(parents=True, exist_ok=True)

TANLOV = {int(x) for x in sys.argv[1:]} or set(range(1, 16))
BOL = []
for p in sorted(J.glob("*.json")):
    d = json.load(open(p, encoding="utf-8"))
    if d["bolim_no"] in TANLOV:
        d["_chiq"] = json.load(open(AUD / f"{d['bolim_no']:02d}_chiqarilgan.json", encoding="utf-8")) \
            if (AUD / f"{d['bolim_no']:02d}_chiqarilgan.json").exists() else []
        BOL.append(d)
ASLLAR = {}
for p in ASL.glob("*.json"):
    a = json.load(open(p, encoding="utf-8"))
    ASLLAR[a["bolim_no"]] = a
IZOH = json.load(open(AUD / "izohlar.json", encoding="utf-8")) if (AUD / "izohlar.json").exists() else {}

HOLAT_NOM = {"saqlandi": "Saqlandi", "tahrirlandi": "Tahrirlandi", "murakkablashtirildi": "Murakkablashtirildi",
             "ko‘chirildi": "Boshqa bo‘limga ko‘chirildi", "almashtirildi": "Almashtirildi", "yangi": "Yangi",
             "chiqarib tashlandi": "Chiqarib tashlandi"}
BLOK_NOM = {"asosiy": "Asosiy blok", "qoshimcha": "Qo‘shimcha MS+", "diagnostik": "Diagnostik"}
# rasmiy spetsifikatsiya bo‘limlari (ikkilamchi manba bo‘yicha, RASMIY_TALABLAR.md)
SPEK = {1: "Mexanika", 2: "Mexanika", 3: "Mexanika", 4: "Mexanika", 5: "Mexanika", 6: "Mexanika (tebranish va to‘lqinlar)",
        7: "Molekulyar fizika va termodinamika", 8: "Molekulyar fizika va termodinamika", 9: "Elektr va magnitizm",
        10: "Elektr va magnitizm", 11: "Elektr va magnitizm", 12: "Elektr va magnitizm", 13: "Elektr va magnitizm",
        14: "Optika, nisbiylik nazariyasi asoslari", 15: "Kvant fizikasi, atom va yadro fizikasi"}


def var_matn(t):
    return " | ".join(f"{h}) {t[h]}" for h in "ABCD")


def rasm_fayl(d, i):
    p = RASM / f"MSP_{d['bolim_no']:02d}-{i:03d}.png"
    return p if p.exists() else None


# ================================================================ Excel uslubi
SAR = PatternFill("solid", fgColor="2B2E83")
OCH = PatternFill("solid", fgColor="EEF0FA")
CH = Border(*(Side(style="thin", color="C8CBE0"),) * 4)


def varaq(wb, nom, ustun, qatorlar, en=None, birinchi=False):
    ws = wb.active if birinchi else wb.create_sheet()
    ws.title = nom
    ws.append(ustun)
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = SAR
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    for q in qatorlar:
        ws.append(q)
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top"); c.border = CH
    for i, w in enumerate(en or [], 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


# ================================================================ B. Audit jadvali
def B_audit():
    ust = ["ID", "Bo‘lim", "Mavzu", "Kichik mavzu", "Kompetensiya", "Dastlabki daraja", "Yakuniy daraja",
           "Dastlabki savol", "Yangi savol", "O‘zgarish sababi", "To‘g‘ri javob", "Fizik tekshiruv",
           "Matematik tekshiruv", "Holat", "Asl ID", "Blok", "Integratsiya", "Chizma"]
    Q = []
    for d in BOL:
        for t in d["testlar"]:
            a = t["audit"]
            asl = (a["asl_savol"] + "\n" + var_matn({h: a["asl_variantlar"][h] for h in "ABCD"}) +
                   f"\nKalit: {a['asl_kalit']}") if a.get("asl_savol") else "—"
            yangi_t = t["savol"] + "\n" + var_matn(t)
            ozg = t["holat"] in ("saqlandi",) and a.get("asl_savol") == t["savol"]
            Q.append([t["id"], d["bolim"], d["bolim"].split(". ", 1)[-1], f"{t['kichik_mavzu']} {t['kichik_mavzu_nomi']}",
                      "; ".join(t["kompetensiya"]), a.get("asl_daraja") or "—", t["daraja"], asl,
                      "o‘zgarmagan (yechim va chizma yangilandi)" if ozg else yangi_t,
                      a.get("sabab") or ("—" if t["holat"] == "saqlandi" else ""), f"{t['kalit']}) {t[t['kalit']]}",
                      a.get("fizik_tekshiruv", ""), a.get("matematik_tekshiruv", ""), HOLAT_NOM[t["holat"]],
                      t.get("asl_id") or "—", BLOK_NOM[t["blok"]], t.get("integratsiya") or "—",
                      {"qo‘shildi": "qo‘shildi", "yangi": "yangi"}.get(a.get("chizma"), "bor (asl)" if t.get("rasm") else "—")
                      if (t.get("rasm") or {}).get("tur") == "chizma" else ((t.get("rasm") or {}).get("tur") or "—")])
        for c in d["_chiq"]:
            Q.append(["—", d["bolim"], d["bolim"].split(". ", 1)[-1], "—", "—", c.get("asl_daraja") or "—", "—",
                      c["asl_savol"] + "\n" + var_matn(c["asl_variantlar"]) + f"\nKalit: {c['asl_kalit']}", "—",
                      c["sabab"], "—", c.get("fizik_tekshiruv", ""), c.get("matematik_tekshiruv", ""),
                      HOLAT_NOM.get(c["holat"], c["holat"]), c["asl_id"], "—", "—", "—"])
    wb = Workbook()
    varaq(wb, "Audit jadvali", ust, Q, [10, 22, 18, 26, 30, 9, 9, 60, 60, 40, 18, 40, 40, 16, 13, 14, 30, 12], birinchi=True)
    wb.save(HIS / "Audit_jadvali.xlsx")
    return Q


# ================================================================ C. Qamrov matritsasi
def kompetensiya_kodlari(t):
    return {c.split()[0] for c in t["kompetensiya"]}


def qamrov():
    """Har kichik mavzu bo‘yicha qamrov. Mezon (hisobotda ham yoziladi):
    To‘liq — yakuniy bankda kamida 2 ta savol (asosiy kichik mavzu sifatida) va ular birgalikda kamida 3 xil
    kompetensiyani, shu jumladan K1 yoki K6 dan birini tekshiradi; Qisman — 1 ta savol yoki 3 tadan kam
    kompetensiya; Integratsiya orqali — faqat boshqa savollarning integratsiya qismida; Yo‘q — umuman yo‘q."""
    R = []
    for d in BOL:
        no = d["bolim_no"]
        asl = ASLLAR[no]["testlar"]
        kodlar = [k for k, m in MV.items() if m["bolim_no"] == no]
        for k in kodlar:
            mav = sum(1 for t in asl if (t.get("mavzular") or [None])[0] == k)
            mav_ikk = sum(1 for t in asl if k in (t.get("mavzular") or [])[1:])
            yak = [t for t in d["testlar"] if t["kichik_mavzu"] == k]
            yangi = [t for t in yak if t["holat"] == "yangi"]
            integ = [t for t in d["testlar"] if t["kichik_mavzu"] != k and k in (t.get("integratsiya") or "")]
            K = set().union(*[kompetensiya_kodlari(t) for t in yak]) if yak else set()
            if len(yak) >= 2 and len(K) >= 3 and (K & {"K1", "K6"}):
                h = "To‘liq"
            elif yak:
                h = "Qisman"
            elif integ:
                h = "Integratsiya orqali"
            else:
                h = "Yo‘q"
            asl_h = "To‘liq" if mav >= 2 else ("Qisman" if mav or mav_ikk else "Yo‘q")
            dalil = ", ".join(t["id"] for t in yak) + ((" · integratsiya: " + ", ".join(t["id"] for t in integ)) if integ else "")
            R.append(dict(no=no, bolim=d["bolim"], kod=k, nom=MV[k]["mavzu"], spek=SPEK[no], mav=mav, mav_ikk=mav_ikk,
                          asl_h=asl_h, yak=len(yak), yangi=len(yangi), K=sorted(K), h=h, dalil=dalil or "—"))
    return R


def C_qamrov(R):
    ust = ["Bo‘lim", "Kichik mavzu", "Rasmiy talab", "Mavjud savollar", "Yangi savollar", "Kompetensiyalar qamrovi",
           "Qamrov holati", "Dalil", "Dastlabki qamrov", "Yakuniy savollar (jami)"]
    Q = [[r["bolim"], f"{r['kod']} {r['nom']}",
          f"Spetsifikatsiya bo‘limi: {r['spek']} (ikkilamchi manba bo‘yicha); mazmun elementi — darslik va UZZEHN mavzular xaritasi",
          f"{r['mav']} (asosiy) + {r['mav_ikk']} (yondosh)", r["yangi"],
          ", ".join(f"{k} {KOMP[k]}" for k in r["K"]) or "—", r["h"], r["dalil"], r["asl_h"], r["yak"]] for r in R]
    wb = Workbook()
    ws = varaq(wb, "Qamrov matritsasi", ust, Q, [22, 34, 40, 14, 10, 50, 14, 40, 12, 12], birinchi=True)
    for row in ws.iter_rows(min_row=2):
        rang = {"To‘liq": "D9F2DF", "Qisman": "FFF1CC", "Integratsiya orqali": "FFE3C2", "Yo‘q": "F8D0D0"}.get(row[6].value)
        if rang:
            row[6].fill = PatternFill("solid", fgColor=rang)
    # bo‘limlar bo‘yicha foiz
    S = []
    for d in BOL:
        rr = [r for r in R if r["no"] == d["bolim_no"]]
        n = len(rr)
        tol = sum(r["h"] == "To‘liq" for r in rr); qis = sum(r["h"] == "Qisman" for r in rr)
        itg = sum(r["h"] == "Integratsiya orqali" for r in rr)
        a_tol = sum(r["asl_h"] == "To‘liq" for r in rr); a_qis = sum(r["asl_h"] == "Qisman" for r in rr)
        S.append([d["bolim"], n, a_tol, a_qis, round(100 * (a_tol + 0.5 * a_qis) / n, 1), tol, qis, itg,
                  round(100 * (tol + 0.5 * qis + 0.25 * itg) / n, 1)])
    varaq(wb, "Bo‘limlar bo‘yicha", ["Bo‘lim", "Kichik mavzular", "Dastlab to‘liq", "Dastlab qisman", "Dastlabki qamrov, %",
                                     "Yakunda to‘liq", "Yakunda qisman", "Faqat integratsiya", "Yakuniy qamrov, %"], S,
          [26, 12, 12, 12, 14, 12, 12, 12, 14])
    ws = wb.create_sheet("Mezon")
    for s in ["Qamrov holatini aniqlash mezoni (hisoblash usuli):",
              "To‘liq — yakuniy bankda kamida 2 ta savol shu kichik mavzuni asosiy mavzu sifatida tekshiradi va ular birgalikda kamida 3 xil kompetensiyani (K1 yoki K6 albatta) qamraydi.",
              "Qisman — 1 ta savol yoki 3 tadan kam kompetensiya.",
              "Integratsiya orqali — kichik mavzu faqat boshqa savollarning integratsiya qismida ishlatiladi.",
              "Yo‘q — yakuniy bankda umuman tekshirilmaydi.",
              "Dastlabki qamrov — asl to‘plamdagi «mavzular» belgisi bo‘yicha: ≥2 asosiy savol — to‘liq, 1 ta yoki faqat yondosh — qisman.",
              "Qamrov foizi = (to‘liq + 0,5·qisman + 0,25·faqat integratsiya) / kichik mavzular soni · 100 %.",
              "Kompetensiyalar: " + "; ".join(f"{k} — {v}" for k, v in KOMP.items()),
              "Rasmiy spetsifikatsiya matni rasmiy saytdan olinmadi (natija/manba/RASMIY_TALABLAR.md) — kichik mavzular xaritasi darslik va UZZEHN mavzular ro‘yxatiga tayanadi."]:
        ws.append([s])
    ws.column_dimensions["A"].width = 160
    wb.save(HIS / "Qamrov_matritsasi.xlsx")
    return S


# ================================================================ E. O‘zgarishlar
def E_ozgarish():
    Q, Y, S = [], [], []
    for d in BOL:
        c = collections.Counter()
        for t in d["testlar"]:
            a = t["audit"]
            if t["holat"] == "yangi":
                Y.append([t["id"], d["bolim"], f"{t['kichik_mavzu']} {t['kichik_mavzu_nomi']}", BLOK_NOM[t["blok"]],
                          t["daraja"], a.get("sabab") or "Qamrovni to‘ldirish", t["savol"]])
            else:
                Q.append([t["asl_id"], d["bolim"], HOLAT_NOM[t["holat"]], t["id"], a.get("sabab") or "—",
                          a.get("asl_daraja") or "—", t["daraja"], {"qo‘shildi": "qo‘shildi"}.get(a.get("chizma"), "—")])
            c[t["holat"]] += 1
        for x in d["_chiq"]:
            Q.append([x["asl_id"], d["bolim"], HOLAT_NOM.get(x["holat"], x["holat"]), "—", x["sabab"], x.get("asl_daraja") or "—", "—", "—"])
            c[x["holat"]] += 1
        ch = sum(1 for t in d["testlar"] if t["audit"].get("chizma") in ("qo‘shildi", "yangi"))
        S.append([d["bolim"], c["saqlandi"], c["tahrirlandi"], c["murakkablashtirildi"], c["ko‘chirildi"],
                  c["almashtirildi"], c["chiqarib tashlandi"], c["yangi"], len(d["testlar"]), ch])
    Q.sort(key=lambda r: r[0])
    wb = Workbook()
    varaq(wb, "Asl savollar", ["Asl ID", "Bo‘lim", "Holat", "Yangi ID", "Sabab", "Dastlabki daraja", "Yakuniy daraja", "Chizma"],
          Q, [14, 26, 22, 12, 80, 10, 10, 12], birinchi=True)
    varaq(wb, "Yangi savollar", ["Yangi ID", "Bo‘lim", "Kichik mavzu", "Blok", "Daraja", "Sabab", "Savol"], Y,
          [12, 26, 30, 16, 8, 50, 80])
    varaq(wb, "Jamlanma", ["Bo‘lim", "Saqlandi", "Tahrirlandi", "Murakkablashtirildi", "Ko‘chirildi", "Almashtirildi",
                           "Chiqarib tashlandi", "Yangi", "Yakuniy bankda", "Yangi chizma"], S, [26] + [12] * 9)
    wb.save(HIS / "Ozgarishlar.xlsx")
    return S


# ================================================================ Word yordamchilari
def hujjat(sarlavha):
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    for s in doc.sections:
        s.left_margin = s.right_margin = Mm(18); s.top_margin = s.bottom_margin = Mm(16)
    h = doc.add_heading(sarlavha, 0)
    return doc


def jadval(doc, ust, qatorlar, en=None):
    t = doc.add_table(rows=1, cols=len(ust)); t.style = "Light Grid Accent 1"
    for i, u in enumerate(ust):
        t.rows[0].cells[i].text = str(u)
    for q in qatorlar:
        r = t.add_row().cells
        for i, v in enumerate(q):
            r[i].text = str(v)
    for row in t.rows:
        for c in row.cells:
            for p in c.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(8.5)
    if en:
        t.autofit = False
        for i, w in enumerate(en):
            t.columns[i].width = Mm(w)
        for row in t.rows:
            for i, w in enumerate(en):
                row.cells[i].width = Mm(w)
    return t


def pdfga(p):
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(p.parent), str(p)],
                   capture_output=True, timeout=1800)


# ================================================================ D. Yakuniy testlar (docx)
def D_testlar(R):
    doc = hujjat("UZZEHN Fizika MS+ — takomillashtirilgan testlar to‘plami")
    doc.add_paragraph("Ekspert audit va takomillashtirish: 15.11.2026. Har bo‘limda: asosiy blok (30 ta), qo‘shimcha MS+ "
                      "masalalar, javob kalitlari, 8 qismli yechimlar va qamrov xaritasi. Daraja — UZZEHN ichki metodik "
                      "shkalasi (4 — yuqori murakkab, 5 — MS+), rasmiy imtihon darajasi emas.")
    for d in BOL:
        doc.add_page_break()
        doc.add_heading(d["bolim"], 1)
        for blok in ("asosiy", "qoshimcha", "diagnostik"):
            T = [(i, t) for i, t in enumerate(d["testlar"], 1) if t["blok"] == blok]
            if not T:
                continue
            doc.add_heading(BLOK_NOM[blok], 2)
            for n, (i, t) in enumerate(T, 1):
                p = doc.add_paragraph()
                r = p.add_run(f"{n}. ({t['id']}) "); r.bold = True
                r = p.add_run(f"[{t['kichik_mavzu_nomi']} · {t['daraja']}-daraja] "); r.italic = True; r.font.size = Pt(8.5)
                p.add_run(t["savol"])
                rs = t.get("rasm") or {}
                if rs.get("tur") in ("chizma", "grafik"):
                    f = rasm_fayl(d, i)
                    if f:
                        doc.add_picture(str(f), width=Mm(95 if rs["tur"] == "chizma" else 110))
                elif rs.get("tur") == "jadval":
                    jadval(doc, rs["ustunlar"], rs["qatorlar"])
                doc.add_paragraph("    ".join(f"{h}) {t[h]}" for h in "ABCD"))
        doc.add_heading("Javob kalitlari", 2)
        jadval(doc, ["ID", "Kalit", "ID", "Kalit", "ID", "Kalit", "ID", "Kalit"],
               [sum(([t["id"], t["kalit"]] for t in d["testlar"][j:j + 4]), []) + [""] * (8 - 2 * len(d["testlar"][j:j + 4]))
                for j in range(0, len(d["testlar"]), 4)])
        doc.add_heading("Yechimlar", 2)
        for t in d["testlar"]:
            y = t["yechim"]
            p = doc.add_paragraph(); r = p.add_run(f"{t['id']} — javob {y['javob']}"); r.bold = True
            for nom, k in (("1. Berilganlar", "berilgan"), ("2. Topilishi kerak", "topish"), ("3. Fizik model", "model"),
                           ("4. Asosiy formulalar", "formula"), ("5. Bosqichma-bosqich yechim", "yechim"),
                           ("6. Yakuniy javob", "javob")):
                p = doc.add_paragraph(); r = p.add_run(nom + ". "); r.bold = True; p.add_run(y[k])
                p.paragraph_format.space_after = Pt(1)
            p = doc.add_paragraph(); r = p.add_run("7. Noto‘g‘ri variantlar tahlili. "); r.bold = True
            p.add_run(" ".join(f"{h}) {v}" + ("" if v.endswith(".") else ".") for h, v in y["variantlar_tahlili"].items()))
            p.paragraph_format.space_after = Pt(1)
            p = doc.add_paragraph(); r = p.add_run("8. Ekspert izohi. "); r.bold = True; p.add_run(y["ekspert"])
            if t.get("integratsiya"):
                p = doc.add_paragraph(); r = p.add_run("Integratsiya: "); r.italic = True; p.add_run(t["integratsiya"])
        doc.add_heading("Qamrov xaritasi", 2)
        jadval(doc, ["Kichik mavzu", "Savollar", "Kompetensiyalar", "Holat"],
               [[f"{r['kod']} {r['nom']}", r["dalil"], ", ".join(r["K"]), r["h"]] for r in R if r["no"] == d["bolim_no"]],
               [50, 60, 35, 25])
    p = HIS / "UZZEHN_Fizika_MSplus_yakuniy_testlar.docx"
    doc.save(p)
    return p


# ================================================================ A. Ekspert audit hisoboti
def oxshash(asl):
    J2 = []
    for i in range(len(asl)):
        for j in range(i + 1, len(asl)):
            r = difflib.SequenceMatcher(None, asl[i]["savol"], asl[j]["savol"]).ratio()
            if r > 0.7:
                J2.append((i + 1, j + 1, r))
    return J2


def A_hisobot(R, S_qam, S_ozg):
    doc = hujjat("UZZEHN Fizika MS+ — ekspert audit hisoboti")
    doc.add_paragraph("Sana: 15.11.2026. Ob’ekt: «UZZEHN Fizika MS+ — 15 bo‘lim» to‘plami (450 savol). "
                      "Natija: takomillashtirilgan bank, chizmalar, 8 qismli yechimlar va hisobot jadvallari.")
    doc.add_heading("1. Rasmiy talablar va cheklovlar", 1)
    for s in ["Rasmiy manba: Vazirlar Mahkamasining 12.10.2020-yildagi 646-son qarori va unga ilova Nizom (lex.uz/docs/-5044726): "
              "test savollari davlat ta’lim standarti va o‘quv dasturiga muvofiq Agentlik tomonidan ishlab chiqiladi; "
              "darajalar A+ (70 dan yuqori) … C (46–49,9).",
              "Fizika spetsifikatsiyasining rasmiy matni uzbmb.uz dan yuklab olinmadi (sahifalar JavaScript bilan chiziladi yoki 403/404). "
              "Variant tuzilishi (45 topshiriq, 150 daqiqa; 1–32 yopiq, 33–35 moslashtirish, 36–45 ochiq) va bo‘limlar taqsimoti "
              "infoedu.uz dagi ikkilamchi ma’lumotdan olindi va rasmiy deb taqdim etilmaydi.",
              "Rasmiy hujjatlarda «5-daraja» yoki «MS+» atamasi yo‘q: bu hisobotdagi 1–5-daraja — UZZEHN ichki metodik shkalasi.",
              "Bank faqat yopiq (4 variantli) topshiriqlardan iborat; moslashtirish va ochiq javobli formatlar bu ish doirasiga kirmadi."]:
        doc.add_paragraph(s, style="List Bullet")
    doc.add_heading("2. Usul", 1)
    for s in ["Har bir asl savol mustaqil yechildi: asl tekshiruv ifodasi qayta hisoblandi va ikkinchi, boshqa usuldagi mustaqil "
              "ifoda (tekshiruv2) bilan solishtirildi; ikkalasi kalit variant bilan 2 % aniqlikda mos kelishi avtomatik tekshirildi.",
              "Har bir noto‘g‘ri variant uchun xato manbai yozildi; manbasi aniqlanmagan adashtiruvchilar tipik xatolarga almashtirildi.",
              "Daraja ichki 5 pog‘onali shkala bo‘yicha baholandi; 1–3-darajali savollar fizik fikrlash chuqurligi hisobiga murakkablashtirildi.",
              "Qamrov kichik mavzu × kompetensiya (K1–K8) bo‘yicha baholandi; bo‘shliqlar yangi savollar bilan to‘ldirildi.",
              "Egasining talabi bo‘yicha fizik qurilma yoki vaziyatni tasvirlagan savollarga SVG chizmalar qo‘shildi; har bo‘limda "
              "chizmalar PNG va PDF ko‘rinishida vizual tekshirildi.",
              "Sifat nazorati (10-bosqich): imlo (‘ ’ belgilari, kirill yo‘qligi), bitta to‘g‘ri javob, variantlar takrorlanmasligi, "
              "chizma xavfsizligi (chizma.py) avtomatik; mazmuniy mos kelish — qo‘lda."]:
        doc.add_paragraph(s, style="List Bullet")
    doc.add_heading("3. Umumiy natijalar", 1)
    jadval(doc, ["Bo‘lim", "Saql.", "Tahr.", "Murak.", "Ko‘ch.", "Alm.", "Chiq.", "Yangi", "Jami", "Yangi chizma"], S_ozg,
           [46] + [14] * 9)
    doc.add_paragraph()
    jadval(doc, ["Bo‘lim", "Kichik mavzu", "Dastl. to‘liq", "Dastl. qisman", "Dastl. %", "Yak. to‘liq", "Yak. qisman",
                 "Integr.", "Yak. %"], S_qam, [46] + [15.5] * 8)
    doc.add_paragraph("Qamrov foizi = (to‘liq + 0,5·qisman + 0,25·faqat integratsiya)/kichik mavzular soni. Mezon to‘liq "
                      "ko‘rinishda Qamrov_matritsasi.xlsx ning «Mezon» varag‘ida.")
    doc.add_heading("Asosiy xulosalar", 2)
    TT = [t for d in BOL for t in d["testlar"]]
    hc = collections.Counter(t["holat"] for t in TT)
    kc = collections.Counter(t["kalit"] for t in TT)
    for s_ in [f"450 ta asl savolning barchasi mustaqil yechildi; asl kalitlarning birortasida xato topilmadi.",
               "Shart ikki ma’noli yoki yetarli bo‘lmagan savollar tuzatildi: F04-20 («urilgan shar» — tinch sharni ham anglatishi mumkin edi, unda boshqa variant to‘g‘ri chiqardi), "
               "F07-12 (xona germetikligi aytilmagan), F08-21 (sikl yo‘nalishi berilmagan), F15-20 (kalit va adashtiruvchi 2 % dan kam farq qilgan), "
               "F15-23 (noto‘g‘ri usul ham kalitni berardi), F02-19 (ishqalanish javobga ta’sir qilmagan).",
               f"Eng ko‘p uchragan nuqson — hech qanday tipik xatodan kelib chiqmaydigan adashtiruvchilar; ular asoslangan xatolarga almashtirildi.",
               f"Yakuniy bank: {len(TT)} ta savol (asosiy blok 450, qo‘shimcha MS+ {sum(t['blok']=='qoshimcha' for t in TT)}); "
               f"saqlandi {hc['saqlandi']}, tahrirlandi {hc['tahrirlandi']}, murakkablashtirildi {hc['murakkablashtirildi']}, yangi {hc['yangi']}.",
               f"Murakkablashtirilgan {hc['murakkablashtirildi']} ta savolning asl ichki darajasi 1–3 edi (bitta-ikkita formulaga son qo‘yish). Ular hisobni uzaytirish orqali emas, "
               "fizik model chuqurligi orqali 4–5-darajaga ko‘tarildi; asl matn, variantlar va kalit Audit_jadvali.xlsx da saqlangan. "
               "Agar egasi asl sodda savollarni ham qoldirishni xohlasa, ular diagnostik blok sifatida qaytarilishi mumkin.",
               f"Chizmalar: {sum((t.get('rasm') or {}).get('tur')=='chizma' for t in TT)} ta savolda SVG chizma (TEST_SPEC rangli uslubida); "
               f"grafik {sum((t.get('rasm') or {}).get('tur')=='grafik' for t in TT)}, jadval {sum((t.get('rasm') or {}).get('tur')=='jadval' for t in TT)} ta saqlandi yoki qo‘shildi; "
               f"chizmasiz {sum(not t.get('rasm') for t in TT)} ta — ularda fizik qurilma tasvirlanmagan.",
               "Kalit harflari taqsimoti: " + ", ".join(f"{h} — {kc[h]}" for h in "ABCD") + ".",
               "Ish taqsimoti: 1-bo‘limni bosh ekspert to‘liq bajardi; 2–15-bo‘limlarni yordamchi ekspert-agentlar bir xil qo‘llanma bo‘yicha ishladi. Bosh ekspert 2–15-bo‘limlarning har biridan 2–4 tadan (jami 40 ta) murakkablashtirilgan yoki yangi savolni qayta mustaqil yechdi — barchasi tasdiqlandi; chizmalar varag‘i va PDF sahifalari ko‘rib chiqildi, aniqlangan nuqsonlar (ikki ma’noli shartlar, ustma-ust tushgan yozuvlar) tuzatildi. Qolgan savollar har birida ikki mustaqil Python hisobi (tekshiruv va tekshiruv2) bilan avtomatik tasdiqlangan."]:
        doc.add_paragraph(s_, style="List Bullet")
    doc.add_heading("4. Bo‘limlar bo‘yicha audit", 1)
    for d in BOL:
        no = d["bolim_no"]; asl = ASLLAR[no]["testlar"]
        rr = [r for r in R if r["no"] == no]
        doc.add_heading(d["bolim"], 2)
        T = d["testlar"]
        darr = collections.Counter(t["audit"].get("asl_daraja") for t in T if t["holat"] != "yangi")
        darr.update(c.get("asl_daraja") for c in d["_chiq"])
        doc.add_paragraph("Dastlabki mavzu qamrovi: " + "; ".join(f"{r['kod']} {r['nom']} — {r['asl_h'].lower()} ({r['mav']}+{r['mav_ikk']})" for r in rr))
        yo = [f"{r['kod']} {r['nom']}" for r in rr if r["asl_h"] == "Yo‘q"]
        doc.add_paragraph("Yetishmayotgan kichik mavzular (asl to‘plamda): " + ("; ".join(yo) if yo else "yo‘q"))
        doc.add_paragraph("Mavjud savollarning dastlabki darajalari (ichki shkala): " +
                          ", ".join(f"{k}-daraja — {v} ta" for k, v in sorted(darr.items(), key=lambda z: z[0] or 0)))
        xat = [t for t in T if t["holat"] in ("tahrirlandi", "almashtirildi", "ko‘chirildi")] + \
              [c for c in d["_chiq"]]
        doc.add_paragraph("Aniqlangan xatolar va tahrirlar:")
        for t in xat:
            doc.add_paragraph(f"{t.get('id', t.get('asl_id'))} ({t.get('asl_id') or ''}): " +
                              (t["audit"]["sabab"] if "audit" in t else t["sabab"]), style="List Bullet")
        if not xat:
            doc.add_paragraph("yo‘q", style="List Bullet")
        ox = oxshash(asl)
        konts = collections.Counter((t.get("mavzular") or ["?"])[0] for t in asl)
        doc.add_paragraph("Takroriy savollar (asl matnlar o‘xshashligi ≥ 70 %): " + (", ".join(f"#{a} va #{b} ({r:.0%})" for a, b, r in ox) if ox else "matn bo‘yicha takror topilmadi")
                          + ". Bir kichik mavzuga to‘planish: " + ", ".join(f"{k} — {v} ta" for k, v in konts.most_common(3)) + ".")
        mur = [t for t in T if t["holat"] == "murakkablashtirildi"]
        doc.add_paragraph("Qayta ishlangan (murakkablashtirilgan) savollar: " +
                          ("; ".join(f"{t['id']} — {t['audit']['sabab']}" for t in mur) if mur else "yo‘q"))
        yn = [t for t in T if t["holat"] == "yangi"]
        doc.add_paragraph("Yangi qo‘shilgan savollar: " + ("; ".join(f"{t['id']} ({t['kichik_mavzu']} {t['kichik_mavzu_nomi']}, {BLOK_NOM[t['blok']]})" for t in yn) if yn else "yo‘q"))
        doc.add_paragraph("Yakuniy mavzu qamrovi: " + "; ".join(f"{r['kod']} — {r['h'].lower()} ({r['yak']} ta; {', '.join(r['K'])})" for r in rr))
        ch = sum(1 for t in T if (t.get("rasm") or {}).get("tur") == "chizma")
        doc.add_paragraph(f"Chizmalar: yakuniy bankda {ch} ta savol chizma bilan; grafik/jadval saqlangan.")
        iz = IZOH.get(str(no), {})
        doc.add_paragraph("Hal etilmagan kamchiliklar: " + (iz.get("hal_etilmagan") or "aniqlanmadi") + ".")
    doc.add_heading("5. Umumiy hal etilmagan cheklovlar", 1)
    for s in ["Rasmiy fizika spetsifikatsiyasi matni bilan bevosita solishtirish imkoni bo‘lmadi (yuqoriga qarang).",
              "Moslashtirish va ochiq javobli topshiriq formatlari bankda yo‘q.",
              "Daraja baholari ekspert bahosi; psixometrik (empirik) qiyinlik ko‘rsatkichlari sinovdan keyin aniqlanadi."]:
        doc.add_paragraph(s, style="List Bullet")
    p = HIS / "Ekspert_audit_hisoboti.docx"
    doc.save(p)
    return p


if __name__ == "__main__":
    B_audit()
    R = qamrov()
    Sq = C_qamrov(R)
    So = E_ozgarish()
    a = A_hisobot(R, Sq, So)
    dd = D_testlar(R)
    if "--pdf" in sys.argv or True:
        pdfga(a); pdfga(dd)
    print("OK", [p.name for p in sorted(HIS.iterdir())])
