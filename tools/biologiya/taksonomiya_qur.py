# -*- coding: utf-8 -*-
"""Biologiya kanonik taksonomiyasi — Excel.

KIRISH MANBALARI (ikkalasi ham rasmiy, ikkalasi ham parser chiqargan)
  * `_spec_taksonomiya.json`  — spec01.pdf, V bo'lim (mazmun tarkibi)
    va IV bo'lim (imtihon matritsasi). `spec_parser.py`.
  * `_dastur_boblar.json`     — dast06..dast11.pdf bob tuzilmasi.
    `dastur_parser.py`.

CHIQISH: `fanlar/biologiya/Biologiya_taksonomiya.xlsx`
  Taksonomiya         bir qator = bir qismiy mavzu, birlashtirilgan
                      katak YO'Q
  Dastur_boblari      rasmiy dasturlardagi boblar va soatlar
  Sinf_taklifi        bo'lim va dastur bobi mosligi (TAKLIF, dalil emas)

CHIQISH: `fanlar/biologiya/Biologiya_MS_matrix.xlsx`
  Imtihon_Matritsasi  spec01 IV bo'limi (43 topshiriq)

QOIDA: hech bir katak model bilimidan to'ldirilmaydi. Manbada
yo'q ma'lumot BO'SH qoladi va `Holat` ustuni NEEDS_REVIEW bo'ladi.
Shu sababli quyidagilar ataylab bo'sh:
  Sinf, Darslik, Boshlanish beti, Tugash beti — darslik bet
  inventarizatsiyasi hali qilinmagan (`Biologiya_content_mapping`
  bosqichi). Taxmin qilib yozish taqiqlangan.

    venv/Scripts/python.exe tools/biologiya/taksonomiya_qur.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
PAPKA = FAN / "05_taksonomiya"
CHIQISH = FAN / "Biologiya_taksonomiya.xlsx"
CHIQISH_MS = FAN / "Biologiya_MS_matrix.xlsx"

SPEC = PAPKA / "_spec_taksonomiya.json"
DASTUR = PAPKA / "_dastur_boblar.json"

# Nomlar mosligini tasdiqlangan deb hisoblash uchun eng kam ball.
# Pastroq bo'lsa — natija saqlanadi, lekin NEEDS_REVIEW deb belgilanadi.
MOSLIK_CHEGARA = 0.55

# Deyarli har bandda uchraydigan, ajratish kuchi yo'q o'zaklar
SHOVQIN = {"asosl", "haqid", "umumi", "hayot", "qonun", "topsh",
           "daraj", "biolo", "uning", "ularn"}

# So'zning taqqoslashda ishlatiladigan qismi. Manba matnida bir xil
# tushuncha turlicha turlanadi («hujayra», «hujayraning»,
# «hujayralarda») va turlicha yoziladi («populyatsiya» /
# «populatsiya»). Besh harflik o'zak shu farqlarni yo'q qiladi.
OZAK = 5


def _me_yorla(matn: str) -> str:
    """Apostrof va harf variantlarini bir xilga keltiradi.

    Manbada bir xil so'z turlicha yozilgan: «populyatsiya» va
    «populatsiya», «o‘» / «oʻ» / «o'». Taqqoslash uchun tenglashtiramiz.
    """
    matn = matn.lower()
    for x in ("‘", "’", "ʻ", "`"):
        matn = matn.replace(x, "'")
    return re.sub(r"\s+", " ", matn).strip()


def _kalitlar(matn: str) -> set[str]:
    sozlar = re.findall(r"[a-zа-я']{4,}", _me_yorla(matn))
    return {s[:OZAK] for s in sozlar} - SHOVQIN


def _tasdiq(band: str, bolim_matni: str) -> float:
    """Band shu bo'limga tegishliligini tasdiqlovchi ball, 0..1.

    Imtihon matritsasidagi band nomi — o'sha bo'limdagi mavzu
    nomlarining ketma-ket yozilishi. Shuning uchun o'lchov
    YO'NALTIRILGAN: band kalit so'zlarining qanchasi bo'lim matnida
    uchraydi. Bu bog'lashni O'ZI belgilamaydi (bog'lash tartib
    bo'yicha, `_bandlar` ga qarang) — faqat tekshiradi va ballni
    QA ustuniga yozadi.
    """
    x, y = _kalitlar(band), _kalitlar(bolim_matni)
    return len(x & y) / len(x) if x else 0.0


def _bandlar(taks: list, matritsa: list) -> dict[int, list]:
    """Bo'lim indeksi -> unga tegishli imtihon bandlari.

    spec01 da IV bo'lim (imtihon matritsasi) va V bo'lim (mazmun
    tarkibi) BIR XIL TARTIBDA yozilgan: 9 ta bo'lim, 10 ta band.
    Oxirgi bo'lim — «Biologiya faniga oid masala va test
    topshiriqlari» — ikkita bandga (O1 №36-40 va O2 №41-43) to'g'ri
    keladi, chunki ikkalasining nomi ham bir xil.

    Tuzilma kutilganidan boshqacha bo'lsa (spec yangilansa), hech
    narsa bog'lanmaydi — taxmin qilinmaydi.
    """
    if len(taks) != 9 or len(matritsa) != 10:
        return {}
    return {i: [matritsa[i]] for i in range(8)} | {8: matritsa[8:10]}


def _oxshashlik(a: str, b: str) -> float:
    x, y = _kalitlar(a), _kalitlar(b)
    # Bitta o'zak ustida qurilgan moslik ishonchsiz: «Ko'payish.» ham
    # 9-sinfdagi ko'payish bobiga, ham 8-sinfdagi «Ko'payish va
    # rivojlanish» bobiga 1.00 ball beradi. Kamida ikkita o'zak kerak.
    if len(x) < 2 or len(y) < 2:
        return 0.0
    # Simmetrik (Jaccard) o'lchov: qamrov o'lchovi «Hujayrada modda va
    # energiya almashinuvi» ni 8-sinfdagi «Moddalar va energiya
    # almashinuvi» boblga ham to'liq mos deb topadi. Simmetrik o'lchov
    # 9-sinfdagi «Hujayralarda...» bobini to'g'ri ustun qo'yadi.
    return len(x & y) / len(x | y)


def _eng_yaqin(nom: str, nomzodlar):
    """(ball, obyekt) — eng mos nomzod yoki (0.0, None)."""
    eng = (0.0, None)
    for matn, obj in nomzodlar:
        b = _oxshashlik(nom, matn)
        if b > eng[0]:
            eng = (b, obj)
    return eng


def qur() -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    spec = json.loads(SPEC.read_text(encoding="utf-8"))
    dastur = json.loads(DASTUR.read_text(encoding="utf-8"))
    matritsa = spec["imtihon_matritsasi"]
    taks = spec["taksonomiya"]
    jami_savol = sum(m["savol_soni"] for m in matritsa)

    wb = Workbook()
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="2F5597")
    ogohlantirish = PatternFill("solid", fgColor="FFF2CC")

    def jadval(ws, ustunlar, kengliklar):
        ws.append(ustunlar)
        for k in ws[1]:
            k.font, k.fill = sarlavha, fon
            k.alignment = Alignment(vertical="center", wrap_text=True)
        for harf, w in zip("ABCDEFGHIJKLMNO", kengliklar):
            ws.column_dimensions[harf].width = w
        ws.freeze_panes = "A2"

    # ---------------- 1. Taksonomiya ----------------
    ws = wb.active
    ws.title = "Taksonomiya"
    jadval(ws, ["N", "Bo'lim", "Mavzu", "Qismiy mavzu", "Sinf", "Darslik",
                "Boshlanish beti", "Tugash beti", "MS bo'limi",
                "MS taxminiy ulushi", "Source", "QA", "Holat"],
           [5, 34, 40, 52, 6, 10, 9, 9, 34, 10, 26, 34, 15])

    bogliq = _bandlar(taks, matritsa)
    n = 0
    for i, bolim in enumerate(taks):
        bandlar = bogliq.get(i, [])
        matn = bolim["nom"] + " " + " ".join(m["nom"] for m in bolim["mavzular"])
        tasdiq = max((_tasdiq(b["bolim"], matn) for b in bandlar), default=0.0)
        ms_nom = " + ".join(b["bolim"] for b in bandlar) or None
        ms_savol = sum(b["savol_soni"] for b in bandlar)

        for mavzu in bolim["mavzular"]:
            qismlar = mavzu["qismiy"] or [""]
            for q in qismlar:
                n += 1
                qa, holat = [], "OK"
                if mavzu.get("qalinsiz"):
                    # spec01 da bu bo'limlarda mavzu nomi qalin emas,
                    # shuning uchun mavzu/qismiy chegarasi ishonchsiz
                    qa.append("spec01 da qalin ajratish yo'q")
                    holat = "NEEDS_REVIEW"
                if not q:
                    qa.append("qismiy mavzu manbada berilmagan")
                    holat = "NEEDS_REVIEW"
                if not bandlar:
                    qa.append("MS bandiga bog'lanmadi")
                    holat = "NEEDS_REVIEW"
                else:
                    qa.append(f"MS bandi tartib bo'yicha, matn tasdig'i "
                              f"{tasdiq:.2f}")
                    if tasdiq < MOSLIK_CHEGARA:
                        # Tartib mos, lekin nomlar bir-birini takrorlamaydi
                        qa.append("nom tasdig'i past — qo'lda tekshirilsin")
                        holat = "NEEDS_REVIEW"
                # Sinf/darslik/bet — content mapping bosqichida to'ladi
                qa.append("darslik beti aniqlanmagan")
                ws.append([
                    n, bolim["nom"], mavzu["nom"], q,
                    None, None, None, None, ms_nom,
                    round(ms_savol / jami_savol * 100, 1) if bandlar else None,
                    f"spec01.pdf, {mavzu['bet']}-bet",
                    "; ".join(qa),
                    holat,
                ])
                if holat != "OK":
                    for k in ws[ws.max_row]:
                        k.fill = ogohlantirish
    # Bo'sh ustunlar ataylab — sababi varaqning o'zida yozib qo'yiladi
    ws.append([])
    ws.append([None, "IZOH: Sinf / Darslik / Boshlanish beti / Tugash beti "
                     "ataylab bo'sh — darslik bet inventarizatsiyasi "
                     "keyingi bosqichda. Taxmin qilib to'ldirilmaydi."])

    # ---------------- 2. Imtihon matritsasi (alohida fayl) ----------------
    wb2 = Workbook()
    ws = wb2.active
    ws.title = "Imtihon_Matritsasi"
    jadval(ws, ["N", "Bo'lim", "Spetsifikatsiyadagi nom", "Savol soni",
                "Ulushi %", "Savol turi", "Kompetensiya", "Source",
                "Source page", "QA status"],
           [5, 40, 40, 11, 9, 10, 16, 16, 12, 30])
    for i, m in enumerate(matritsa, 1):
        ws.append([i, m["bolim"], m["bolim"], m["savol_soni"],
                   round(m["savol_soni"] / jami_savol * 100, 1), m["turi"],
                   None, "spec01.pdf", m.get("bet"),
                   "kompetensiya spec01 da bandga biriktirilmagan"])
    ws.append([])
    ws.append([None, f"JAMI: {jami_savol} topshiriq. "
                     "Kompetensiya ustuni bo'sh — spec01 kompetensiyalarni "
                     "VII bo'limda umumiy sanaydi, bandlarga biriktirmaydi."])
    wb2.save(CHIQISH_MS)

    # ---------------- 3. Dastur boblari ----------------
    ws = wb.create_sheet("Dastur_boblari")
    jadval(ws, ["N", "Sinf", "Bob belgisi", "Bob nomi", "Soat",
                "Kengaytirilgan soat", "Source", "Source page", "QA"],
           [5, 7, 12, 56, 7, 18, 14, 12, 30])
    for i, b in enumerate(dastur, 1):
        ws.append([i, b["sinf"], b["belgi"], b["nom"], b["soat"],
                   b["soat_kengaytirilgan"], b["manba"], b["bet"],
                   "; ".join(b["izoh"])])

    # ---------------- 4. Sinf taklifi ----------------
    ws = wb.create_sheet("Sinf_taklifi")
    jadval(ws, ["Bo'lim (spec01)", "Mavzu (spec01)", "Taklif: sinf",
                "Taklif: dastur bobi", "Moslik balli", "Holat"],
           [34, 44, 12, 46, 12, 16])
    bob_nomzod = [(b["nom"], b) for b in dastur]
    for bolim in taks:
        for mavzu in bolim["mavzular"]:
            ball, bob = _eng_yaqin(mavzu["nom"], bob_nomzod)
            mos = ball >= MOSLIK_CHEGARA
            ws.append([bolim["nom"], mavzu["nom"],
                       bob["sinf"] if mos else None,
                       f"{bob['belgi']} {bob['nom']}" if mos else None,
                       round(ball, 2),
                       "TAKLIF" if mos else "BOG'LANMADI"])
    ws.append([])
    ws.append([None, "IZOH: bu varaq DALIL EMAS. Nom o'xshashligi bo'yicha "
                     "avtomatik taklif. Taksonomiyaning «Sinf» ustuniga "
                     "faqat qo'lda tasdiqlangandan keyin ko'chiriladi."])

    wb.save(CHIQISH)
    return CHIQISH, CHIQISH_MS


def main() -> int:
    yollar = qur()
    from openpyxl import load_workbook
    for yol in yollar:
        print(f"Yozildi: {yol.relative_to(ILDIZ)}")
        for ws in load_workbook(yol):
            print(f"   {ws.title:22s} {ws.max_row - 1:4d} qator")
    ws = load_workbook(yollar[0])["Taksonomiya"]
    holat = [ws.cell(r, 13).value for r in range(2, ws.max_row + 1)]
    print(f"   NEEDS_REVIEW: {holat.count('NEEDS_REVIEW')} / "
          f"{sum(1 for h in holat if h)} qismiy mavzu")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
