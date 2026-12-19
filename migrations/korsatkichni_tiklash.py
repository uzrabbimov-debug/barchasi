# -*- coding: utf-8 -*-
"""Tushib qolgan KO'RSATKICHNI tiklaydi: `m/s2` -> `m/s²`, `mv2` -> `mv²`.

MUAMMO. Ko'chirmada ustki indeks tekislanib qolgan: `10 m/s2`,
`F = mv2/R`, `F = mω2R`. Varaqda bu «s karra 2», «v karra 2» bo'lib
o'qiladi. Mutaxassis buni 3 va 5-savolda belgilagan edi (N-009);
o'shanda ikkita savol tuzatilgan, bank bo'ylab esa yuzlab qolgan.

NEGA OMMAVIY ALMASHTIRIB BO'LMAYDI. Bitta naqsh -- `<harf><raqam>` --
uchta butunlay boshqa narsani bildiradi:

    m/s2, mv2/R        ->  KO'RSATKICH  (s², v²)      tuzatiladi
    F1=F2, v1+v2, R2   ->  INDEKS       (F₁, F₂)      TEGILMAYDI
    (P2), coordinate(T2) -> TikZ nuqta nomi           TEGILMAYDI

Shuning uchun faqat IKKI ANIQ holat olinadi:

  1. BIRLIK MAXRAJI: `/` dan keyin kelgan birlik (`m/s2`, `kg/m3`,
     `mm/yil2`). Maxrajda indeks bo'lishi mumkin emas.
  2. FORMULA: raqamdan oldingi harf bevosita BOSHQA HARFGA yopishgan
     (`mv2`, `at2`, `gt2`, `mc2`, `mω2R`). Indeksli o'zgaruvchi
     yolg'iz turadi (`v1`, `F2`) -- oldida bo'shliq, `$`, `(` yoki
     amal belgisi bo'ladi, harf emas.

TikZ bloklariga umuman tegilmaydi: u yerdagi `P2`, `T3` -- nuqta nomi,
o'zgartirilsa chizma buziladi.

    venv/Scripts/python.exe migrations/korsatkichni_tiklash.py --quruq
    venv/Scripts/python.exe migrations/korsatkichni_tiklash.py --quruq --hammasi
    venv/Scripts/python.exe migrations/korsatkichni_tiklash.py
"""
from __future__ import annotations

import re
import shutil
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
FAN = 4

TIKZ = re.compile(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", re.S)

BIRLIK = r"(?:mm|cm|sm|km|dm|m|s|min|soat|kun|yil|g|kg|mg|t|N|J|W|A|V|C|K)"
# 1) `/s2`, `/m3`, `/yil2` -- maxrajdagi birlik darajasi.
#    `$` bilan o'ralgan shakli ham bor: `Mm/s$2$` -- raqamni `$...$`
#    ga olgan eski vosita uni ko'rsatkich emas, KO'PAYTUVCHI qilib
#    qo'ygan.
MAXRAJ = re.compile(r"(/\s*%s)\$?([23])\$?(?![0-9}])" % BIRLIK)
# 2) `mv2`, `at2`, `mω2` -- harfga yopishgan harf. Indeksli
#    o'zgaruvchi hech qachon boshqa harfga yopishmaydi.
#    `mv$2$` shakli ham shu yerga kiradi: raqamni `$...$` ga olgan
#    vosita uni ko'rsatkich emas, oddiy KO'PAYTUVCHI qilib qo'ygan --
#    varaqda `mv2` bo'lib chiqadi.
FORMULA = re.compile(
    r"(?<=[A-Za-zα-ωΑ-Ω])([A-Za-zα-ωΑ-Ω])\$?([23])\$?(?![0-9}])")
# TRIGONOMETRIYA. `x=0,1sin2t` -- bu sin(2t), «sinus kvadrat» EMAS.
# Yonidagi variant `x=10sin20t` shuni tasdiqlaydi: raqam ARGUMENT.
# Funksiya nomidan keyingi raqamga hech qachon tegilmaydi.
# `ildiz$3$(2/3)` -- bu KUB ILDIZ, «ildiz kubi» emas: raqam ildizning
# DARAJASI. `nu$2$` esa ν₂ (chastota) -- lotincha yozilgan yunon harfi,
# uning raqami pastki indeks. Ikkalasi ham ko'rsatkich emas.
ISTISNO = re.compile(
    r"(?:sin|cos|tg|ctg|tan|cot|sh|ch|th|log|ln|lg|exp|max|min|const|"
    r"ildiz|\bnu|\bmu|\bro|\bpi)$", re.I)
# KIMYO. `CO2` -- karbonat angidrid, u CO₂ (PASTKI indeks). Uni CO²
# ga aylantirish moddani yo'q qiladi. Molekula nomlari ro'yxat bilan
# chetlanadi -- naqsh bilan ajratib bo'lmaydi (`R2` radius kvadrati,
# `O2` esa kislorod).
# Bir tokenda bir nechta guruh bo'lishi mumkin (`CO2CH2`, `AgNO3`),
# shuning uchun tenglik emas, QISM sifatida qidiriladi.
KIMYO = {"O2", "O3", "N2", "H2", "H3", "D2", "CO2", "CO3", "SO2", "SO3",
         "SO4", "NO2", "NO3", "N2O", "PO4", "Cl2", "CL2", "CH2", "CH3",
         "CH4", "C2H2", "C2H4", "C2H6", "C6H6", "H2O", "H2S", "NH3",
         "He3", "HE3", "T2O"}


def bolak_tuzat(s: str, hisob: Counter, kunlik: list) -> str:
    def maxraj(m: re.Match) -> str:
        hisob["birlik maxraji"] += 1
        kunlik.append(("birlik", m.group(0),
                       s[max(0, m.start() - 40):m.end() + 20]))
        return "%s$^{%s}$" % (m.group(1), m.group(2))

    def formula(m: re.Match) -> str:
        if ISTISNO.search(s[max(0, m.start() - 9):m.start() + 1]):
            return m.group(0)
        # Belgi qaysi so'zning ichida turibdi -- molekula emasmi?
        # `$` ni chetlab o'tib yig'iladi: `CO$2$` ham `CO2` bo'lib
        # tanilsin, aks holda kimyo qo'riqchisi ishlamaydi.
        a, b = m.start(), m.end()
        while a > 0 and (s[a - 1].isalnum() or s[a - 1] == "$"):
            a -= 1
        while b < len(s) and (s[b].isalnum() or s[b] == "$"):
            b += 1
        tok = s[a:b].replace("$", "")
        # Ba'zi qatorlarda harflar IKKILANIB ketgan (`NN$2$`, `gg`,
        # `mmmmmm`) -- ko'chirma buzilgan. Ikkilanish yig'ilgach ham
        # molekula bo'lsa, tegilmaydi: buzuq qatorni battar qilmaymiz.
        yigilgan = re.sub(r"(.)\1", r"\1", tok)
        if any(k in tok or k in yigilgan for k in KIMYO):
            return m.group(0)
        hisob["formula darajasi"] += 1
        kunlik.append(("formula", m.group(0),
                       s[max(0, m.start() - 40):m.end() + 20]))
        return "%s$^{%s}$" % (m.group(1), m.group(2))

    return FORMULA.sub(formula, MAXRAJ.sub(maxraj, s))


def _math_bolaklari(s: str):
    """Matnni (bo'lak, math ichidami) juftliklariga ajratadi.

    `\\$` matematikani ochmaydi -- u oddiy dollar belgisi.
    """
    bolaklar, joriy, ichida, i = [], [], False, 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            joriy.append(s[i:i + 2])
            i += 2
            continue
        if s[i] == "$":
            bolaklar.append(("".join(joriy), ichida))
            joriy, ichida = [], not ichida
            i += 1
            continue
        joriy.append(s[i])
        i += 1
    bolaklar.append(("".join(joriy), ichida))
    return bolaklar


def _matn_tuzat(s: str, hisob: Counter, kunlik: list) -> str:
    """Math holatini hisobga olib tuzatadi.

    Ifoda ALLAQACHON math ichida bo'lsa, ko'rsatkich `$^{2}$` emas,
    oddiy `^{2}` bo'lishi kerak: `$30 m/s$^{2}$$` da birinchi `$`
    matematikani erta yopadi va xelatex «Missing $ inserted» beradi.
    """
    chiq = []
    for bolak, ichida in _math_bolaklari(s):
        yangi = bolak_tuzat(bolak, hisob, kunlik)
        if ichida:
            yangi = yangi.replace("$^{", "^{").replace("}$", "}")
        chiq.append(yangi)
    return "$".join(chiq)


def tuzat(matn: str, hisob: Counter, kunlik: list) -> str:
    """TikZ bloklarini CHETLAB o'tib tuzatadi."""
    if not matn:
        return matn
    qismlar, oxir = [], 0
    for m in TIKZ.finditer(matn):
        qismlar.append(_matn_tuzat(matn[oxir:m.start()], hisob, kunlik))
        qismlar.append(m.group(0))          # TikZ -- o'zgarishsiz
        oxir = m.end()
    qismlar.append(_matn_tuzat(matn[oxir:], hisob, kunlik))
    return "".join(qismlar)


def main() -> int:
    quruq = "--quruq" in sys.argv
    hammasi = "--hammasi" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    hisob: Counter = Counter()
    kunlik: list = []
    yozuv = []
    for r in db.execute(
            "SELECT q.id, q.latex_body FROM question_bank_v2 q "
            "JOIN method_types m ON m.id=q.method_type_id "
            "JOIN topics t ON t.id=m.topic_id "
            "WHERE t.subject_id=? AND q.status='qc_passed'", (FAN,)):
        yangi = tuzat(r["latex_body"], hisob, kunlik)
        if yangi != r["latex_body"]:
            yozuv.append((r["id"], yangi))

    for k, v in hisob.most_common():
        print("  %-18s %5d" % (k, v))
    print("\n%d savol" % len(yozuv))
    korish = kunlik if hammasi else kunlik[:50]
    for tur, topilma, ctx in korish:
        print("  %-8s %-6s %s" % (tur, topilma, ctx.replace("\n", " ")))
    if not hammasi and len(kunlik) > 50:
        print("  ... yana %d ta (--hammasi)" % (len(kunlik) - 50))

    if quruq:
        print("\nquruq -- bazaga yozilmadi")
        return 0
    if not yozuv:
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("\nzaxira:", zaxira.name)
    for sid, matn in yozuv:
        db.execute("UPDATE question_bank_v2 SET latex_body=? WHERE id=?",
                   (matn, sid))
    db.commit()
    print("bazaga yozildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
