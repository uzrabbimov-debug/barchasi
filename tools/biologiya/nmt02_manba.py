# -*- coding: utf-8 -*-
"""nmt02 savollarini darslikning aniq betiga bog'laydi.

MAQSAD (§8)
`SOURCE_OCR_KERAK` bo'lgan savollar uchun darslikdagi aynan qaysi
§ va bet manba ekanini topish. Topilsa:
`SOURCE_OCR_KERAK -> SOURCE_VERIFIED`, lekin `taxonomy_verified`
baribir `false` bo'lib qoladi — u ekspert ishi.

USUL
Savolning o'ziga xos atamalari (xlamidomonada, qirqquloq, ulotriks
kabi) OCR qilingan bet matnida qidiriladi. Bet qancha ko'p HAR XIL
atamani qamrasa, shuncha kuchli nomzod.

Taqqoslashda barcha tutuq/apostrof belgilari olib tashlanadi:
OCR ularni ba'zan butunlay yo'qotadi («suvo‘t» -> «suvo tlar»),
shuning uchun ular bo'yicha taqqoslash ishonchsiz.

CHEGARA: bu skript BOG'LANISHNI TAKLIF QILADI, tasdiqlamaydi.
Har qator uchun `source_verified` faqat kamida ikkita xos atama
mos kelganda va bet § chegarasiga to'g'ri kelganda `true` bo'ladi;
qolganlari `NEEDS_REVIEW`.

    venv/Scripts/python.exe tools/biologiya/nmt02_manba.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
OCR_PAPKA = FAN / "06_ocr"
MOCK = FAN / "04_mock" / "_mock_savollar.json"
CHIQISH = FAN / "Biology_nmt02_source_mapping_v2.xlsx"

KITOB = "drs06a"
MUNDARIJA = OCR_PAPKA / f"{KITOB}_mundarija.json"

# Savolda uchraydigan, lekin ajratish kuchi yo'q so'zlar
SHOVQIN = {
    "quyida", "berilgan", "berilganlardan", "aniqlang", "javobni", "javobda",
    "qaysi", "uchun", "hamda", "bo‘lgan", "bo‘lib", "ko‘rsatilgan", "haqidagi",
    "to‘g‘ri", "xususiyatlarni", "xususiyatlar", "belgilari", "fikrlar",
    "tartibida", "joylashtiring", "o‘simliklarning", "o‘simliklar",
    "o‘simlik", "mansubligi", "soni", "ortib", "borishi", "xos", "faqat",
    "ular", "hisoblanadi", "ega", "va", "hamma", "biologiya", "sinf",
    "darslik", "toshkent", "boshqalar", "pratov", "o‘quvchilari",
    "o‘zbekiston", "manba",
}

MINIMAL_MOSLIK = 2      # bet nomzod bo'lishi uchun kerakli xos atama soni

# Atama «xos» hisoblanishi uchun OCR qilingan betlarning ko'pi bilan
# shuncha ulushida uchrashi kerak. «hujayra», «hosil», «jinsiy» kabi
# so'zlar deyarli har betda bor va hech narsani ajratmaydi; ular
# chiqarib tashlanmasa, har savol butun kitobga «mos» keladi.
MAKS_TARQALISH = 0.25
# Atama nechta betda uchrasa ham «hal qiluvchi» hisoblanmaydi.
# «qirqquloq» 4-5 betda, «hujayra» esa o'nlab betda — birinchisi
# manbani aniqlaydi, ikkinchisi yo'q.
MAKS_DF = 10

# Mundarija betlari nomzod bo'la olmaydi: ular o'nlab § nomini
# o'z ichiga oladi va har qanday savolga «mos» ko'rinadi.
CHETLATILGAN_BET = {142, 143, 144}


def _yassila(s: str) -> str:
    """Tutuq/apostrof belgilarini olib tashlaydi, kichik harfga o'tadi."""
    s = s.lower()
    for x in "‘’'`´ʻʼ′‵‛^*°“”\"":
        s = s.replace(x, "")
    return s


def _atamalar(matn: str) -> list[str]:
    """Savoldagi o'ziga xos atamalar."""
    matn = re.sub(r"Manba\s*:.*$", "", matn, flags=re.DOTALL)
    sozlar = re.findall(r"[a-zа-яA-ZА-Я‘’']{5,}", matn)
    natija, korilgan = [], set()
    for s in sozlar:
        if s.lower() in SHOVQIN:
            continue
        y = _yassila(s)
        # O'zak: o'zbekcha qo'shimchalar tushib qoladi
        ozak = y[:7]
        if ozak in korilgan:
            continue
        korilgan.add(ozak)
        natija.append(s)
    return natija


def _betlar() -> dict[int, str]:
    """OCR qilingan betlar: pdf_bet -> yassilangan matn."""
    natija = {}
    for yol in sorted((OCR_PAPKA / KITOB).glob("p*.json")):
        y = json.loads(yol.read_text(encoding="utf-8"))
        if y["pdf_bet"] in CHETLATILGAN_BET:
            continue
        matn = " ".join(b["normal_text"] for b in y["bloklar"])
        natija[y["pdf_bet"]] = _yassila(matn)
    return natija


def _xosmi(ozak: str, betlar: dict[int, str]) -> bool:
    """Atama betlarning kichik ulushida uchrasa — xos atama."""
    uchradi = sum(1 for m in betlar.values() if ozak in m)
    return 0 < uchradi <= max(1, int(len(betlar) * MAKS_TARQALISH))


def _paragraf(bet: int, mund: list[dict]) -> dict | None:
    """Shu betni qamrab olgan §."""
    nomzod = None
    for b in mund:
        if b["kitob_bet"] and b["kitob_bet"] <= bet:
            if nomzod is None or b["kitob_bet"] >= nomzod["kitob_bet"]:
                nomzod = b
    return nomzod


def _chegara_beti(bet: int, mund: list[dict]) -> dict | None:
    """Agar bet yangi § boshlanadigan bet bo'lsa, oldingi § ni qaytaradi.

    Darslikda § bet o'rtasidan boshlanadi: 100-betning yuqori yarmi
    41-§ (suvo'tlar) davomi, pastki yarmi 42-§ (yo'sinlar) boshi.
    Mundarija faqat boshlanish betini beradi, shuning uchun bunday
    betda ikkala § ham manba bo'lishi mumkin.
    """
    shu = [b for b in mund if b["kitob_bet"] == bet]
    if not shu:
        return None
    oldingi = [b for b in mund if b["kitob_bet"] and b["kitob_bet"] < bet]
    return max(oldingi, key=lambda b: b["kitob_bet"]) if oldingi else None


def tahlil() -> list[dict]:
    mock = json.loads(MOCK.read_text(encoding="utf-8"))
    mund = json.loads(MUNDARIJA.read_text(encoding="utf-8"))
    betlar = _betlar()

    natija = []
    for s in mock:
        manba = s.get("darslik_manbasi") or ""
        if not re.search(r"6\s*[-–]\s*sinf", manba, re.I):
            continue
        hammasi = _atamalar(s["matn_toliq"])
        ozaklar, ogirlik = {}, {}
        for a in hammasi:
            o = _yassila(a)[:7]
            df = sum(1 for m in betlar.values() if o in m)
            chegara = min(MAKS_DF, max(1, int(len(betlar) * MAKS_TARQALISH)))
            if 0 < df <= chegara:
                ozaklar[a] = o
                # Nodir atama ko'proq ishonch beradi: «xlamidomonada»
                # bitta betda, «jinsiy» esa o'nlab betda uchraydi.
                ogirlik[a] = 1.0 / df
        atamalar = list(ozaklar)
        umumiy = [a for a in hammasi if a not in ozaklar]

        ballar = []
        for bet, matn in betlar.items():
            mos = [a for a, o in ozaklar.items() if o in matn]
            if mos:
                # Ball — nodirlik bo'yicha, atama soni bo'yicha emas
                ballar.append((round(sum(ogirlik[a] for a in mos), 3),
                               bet, mos))
        ballar.sort(key=lambda x: (-x[0], x[1]))
        eng = ballar[:3]

        # Savol bir nechta § ga tegishli bo'lishi mumkin: masalan
        # to'rt xil oiladagi o'simlikni taqqoslash. Shuning uchun
        # chegaradan o'tgan HAMMA bet yig'iladi va ular qaysi § ga
        # tushishi ko'rsatiladi.
        # Faqat ENG kuchli betlar olinadi: eng yaxshi natijadan bir
        # atama pastgacha. Aks holda ro'yxatga zaif mos kelgan o'nlab
        # bet tushib, foydasiz bo'lib qoladi.
        eng_ball = ballar[0][0] if ballar else 0
        # Eng kuchli natijaning kamida yarmiga yetgan betlar
        chegara = eng_ball * 0.5
        yetarli = [(n, b, m) for n, b, m in ballar
                   if n >= chegara and len(m) >= MINIMAL_MOSLIK]
        paragraflar = []
        korilgan = set()
        for _, b, _ in yetarli:
            pr = _paragraf(b, mund)
            if pr and pr["belgi"] not in korilgan:
                korilgan.add(pr["belgi"])
                paragraflar.append(pr)

        yaxshi = eng[0] if eng else None
        par = _paragraf(yaxshi[1], mund) if yaxshi else None
        chegara_par = _chegara_beti(yaxshi[1], mund) if yaxshi else None
        if chegara_par and chegara_par["belgi"] not in korilgan:
            paragraflar.append(chegara_par)
        tasdiq = bool(yaxshi and len(yaxshi[2]) >= MINIMAL_MOSLIK and par)
        natija.append({
            "question_id": f"NMT02-Q{s['raqam']:02d}",
            "savol": s["matn_boshi"][:110],
            "atamalar": atamalar,
            "umumiy_atamalar": umumiy,
            "nomzodlar": eng,
            "bet": yaxshi[1] if yaxshi else None,
            "paragraf": par,
            "mos_atama": yaxshi[2] if yaxshi else [],
            "yetarli_betlar": [(b, n) for n, b, _ in yetarli],
            "paragraflar": paragraflar,
            "koplab_manba": len(paragraflar) > 1,
            "chegara_beti": chegara_par["belgi"] if chegara_par else None,
            "source_verified": tasdiq,
        })
    return natija


def qur(qatorlar: list[dict]) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill

    wb = Workbook()
    ws = wb.active
    ws.title = "nmt02_source_mapping"
    sarlavha = Font(bold=True, color="FFFFFF")
    fon = PatternFill("solid", fgColor="1F4E79")
    yashil = PatternFill("solid", fgColor="C6EFCE")
    sariq = PatternFill("solid", fgColor="FFEB9C")

    ustunlar = ["question_id", "question_preview", "textbook", "edition",
                "paragraph", "paragraph_nom", "page", "pdf_page",
                "barcha_paragraflar", "paragraf_aniqligi", "qamragan_betlar",
                "mos_atama_soni", "mos_atamalar", "boshqa_nomzod_betlar",
                "source_verified", "taxonomy_verified", "ocr_status",
                "izoh"]
    ws.append(ustunlar)
    for k in ws[1]:
        k.font, k.fill = sarlavha, fon
        k.alignment = Alignment(vertical="center", wrap_text=True)
    for i, w in enumerate([14, 62, 10, 9, 11, 34, 8, 10, 30, 20, 30, 15, 46,
                           24, 15, 16, 13, 52]):
        ws.column_dimensions[chr(ord("A") + i)].width = w
    ws.freeze_panes = "C2"

    for q in qatorlar:
        par = q["paragraf"]
        boshqa = "; ".join(f"{b}-bet ({n} atama)" for n, b, _ in
                           q["nomzodlar"][1:])
        izoh = []
        if q["chegara_beti"]:
            izoh.append(f"{q['bet']}-bet yangi § boshlanadigan bet: matn "
                        f"{q['chegara_beti']} davomi ham bo'lishi mumkin")
        if q["koplab_manba"]:
            izoh.append(f"savol {len(q['paragraflar'])} ta § ga tegishli — "
                        f"bittasini emas, barchasini manba deb olish kerak")
        if not q["source_verified"]:
            izoh.append("kamida 2 xos atama mos kelmadi — qo'lda tekshirilsin")
        izoh.append("OCR_DRAFT asosida; matn kanonik emas")
        ws.append([q["question_id"], q["savol"], KITOB, 2017,
                   par["belgi"] if par else None,
                   par["nom"] if par else None,
                   q["bet"], q["bet"],
                   ", ".join(p["belgi"] for p in q["paragraflar"]),
                   "BET DARAJASIDA" if not q["chegara_beti"]
                   else "CHEGARA BETI — § aniq emas",
                   ", ".join(f"{b}({n:.2f})" for b, n in q["yetarli_betlar"]),
                   len(q["mos_atama"]),
                   ", ".join(q["mos_atama"][:12]), boshqa,
                   q["source_verified"], False, "OCR_DRAFT",
                   "; ".join(izoh)])
        for k in ws[ws.max_row]:
            k.fill = yashil if q["source_verified"] else sariq

    wb.save(CHIQISH)
    return CHIQISH


def main() -> int:
    q = tahlil()
    yol = qur(q)
    print(f"Yozildi: {yol.relative_to(ILDIZ)}")
    for x in q:
        par = x["paragraf"]
        print(f"   {x['question_id']}  bet {x['bet']}  "
              f"{'+'.join(p['belgi'] for p in x['paragraflar']) or '—'}  "
              f"{'TASDIQ' if x['source_verified'] else 'TEKSHIRILSIN'}  "
              f"{len(x['mos_atama'])} atama: {', '.join(x['mos_atama'][:6])}")
    print(f"\nsource_verified: {sum(1 for x in q if x['source_verified'])}"
          f"/{len(q)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
