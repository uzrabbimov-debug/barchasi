# -*- coding: utf-8 -*-
"""`fanlar/fizika/nazariya/` ni Excel mavzular ketma-ketligida ochadi.

Manba -- `mavzularboyicha/fizika/Fizika_Milliy_Sertifikat_Mavzular
(misol turlari 1692).xlsx`, `Mavzular` varag'i: 5 bo'lim, 22 mavzu,
134 qism-mavzu. Papka tuzilmasi aynan shu tartibda:

    nazariya/
      01-kinematika/
        INDEKS.md
        011-mexanik-harakat-sanoq-sistemasi/
        012-togri-chiziqli-tekis-harakat/
        ...
      02-dinamika-nyuton-qonunlari-va-kuchlar/
      ...

DTM 2019 to'plamining yechimsiz qo'llanmalari mos mavzu papkasiga
ko'chiriladi. Bitta qo'llanma bir necha mavzuni qamrasa (masalan
«Kvant fizikasi. Atom va yadro fizikasi» -- 20, 21, 22-mavzular),
u ASOSIY mavzuga qo'yiladi, qolganlarining INDEKS.md sida havola
turadi.

Idempotent: qayta ishga tushirilsa mavjud papkalar buzilmaydi,
faqat yetishmaganlari ochiladi.

    python tools/materials/nazariya_papkalar.py --quruq
    python tools/materials/nazariya_papkalar.py
"""
from __future__ import annotations

import re
import shutil
import sys
import unicodedata
from collections import OrderedDict
from pathlib import Path

import openpyxl

ILDIZ = Path(__file__).resolve().parents[2]
EXCEL = (ILDIZ / "mavzularboyicha" / "fizika" /
         "Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx")
NAZARIYA = ILDIZ / "fanlar" / "fizika" / "nazariya"

# DTM 2019 to'plami bo'limi -> Excel mavzu raqamlari.
# Birinchi raqam ASOSIY: qo'llanma PDF o'sha papkaga tushadi.
# To'plam bo'limlari va Excel mavzulari 1:1 mos EMAS -- kitob
# «Magnit maydon. Elektromagnit induksiya» ni bitta bo'lim qilgan,
# Excel esa ikkiga ajratgan; teskarisi ham bor.
QOLLANMA_MOSLIGI = {
    "kinematika": [1],
    "dinamika": [2, 4],          # kitobda «Dinamika. Statika»
    "saqlanish": [3],
    "tebranishlar": [5],
    "gidrostatika": [4],          # gidro-aerostatika 4-mavzuda
    "mkn": [7, 6],                # «MKN asoslari. Ideal gaz holat tenglamasi»
    "suyuqlik": [10, 9],
    # Kitobning termodinamika bo'limida bir nechta SOF gaz qonuni
    # masalasi bor (`pV/T = const`) -- Excel ularni 7-mavzuga qo'ygan.
    # Shuning uchun 7 ham ruxsat etilgan.
    "termodinamika": [8, 9, 7],
    "elektrostatika": [11],
    "ozgarmas_tok": [12],
    "muhitlarda_tok": [13],
    "magnit": [14, 15],
    "em_tebranish": [16],
    "nisbiylik": [19],
    "optika": [17, 18],
    "kvant": [20, 21, 22],
}


def slug(matn: str) -> str:
    """O'zbek lotin matnidan papka nomi. Apostrof va belgilar tushadi."""
    matn = matn.replace("'", "").replace("'", "").replace("`", "")
    matn = unicodedata.normalize("NFKD", matn)
    matn = "".join(c for c in matn if not unicodedata.combining(c))
    matn = re.sub(r"[^0-9A-Za-z]+", "-", matn).strip("-").lower()
    return re.sub(r"-{2,}", "-", matn)[:58]


def mavzular() -> "OrderedDict[int, dict]":
    """Excel dan: {mavzu_raqami: {bolim, nom, qismlar: [...]}}"""
    w = openpyxl.load_workbook(EXCEL, read_only=True, data_only=True)
    natija: OrderedDict[int, dict] = OrderedDict()
    for _, bolim, mavzu, qism in w["Mavzular"].iter_rows(min_row=2,
                                                         values_only=True):
        if not mavzu:
            continue
        m = re.match(r"\s*(\d+)\.\s*(.+)", str(mavzu))
        if not m:
            continue
        raqam, nom = int(m.group(1)), m.group(2).strip()
        yozuv = natija.setdefault(raqam, {"bolim": str(bolim).strip(),
                                          "nom": nom, "qismlar": []})
        if qism:
            yozuv["qismlar"].append(str(qism).strip())
    return natija


def main() -> int:
    quruq = "--quruq" in sys.argv
    if not EXCEL.exists():
        sys.exit(f"Excel topilmadi: {EXCEL}")
    mv = mavzular()

    # Qaysi mavzuga qaysi qo'llanma tegishli (teskari xarita)
    asosiy: dict[int, str] = {}
    qoshimcha: dict[int, list[str]] = {}
    for kalit, raqamlar in QOLLANMA_MOSLIGI.items():
        asosiy.setdefault(raqamlar[0], kalit)
        for r in raqamlar[1:]:
            qoshimcha.setdefault(r, []).append(kalit)

    # Mavjud qo'llanmalar: nazariya ildizidagi NN-kalit.pdf
    mavjud = {p.stem.split("-", 1)[1]: p
              for p in NAZARIYA.glob("*.pdf") if "-" in p.stem}

    print(f"{'MAVZU':<52}{'QISM':>5}{'PDF':>6}")
    print("-" * 63)
    kochirilgan = 0
    for raqam, d in mv.items():
        papka_nomi = f"{raqam:02d}-{slug(d['nom'])}"
        papka = NAZARIYA / papka_nomi
        pdf_kalit = asosiy.get(raqam)
        belgi = "PDF" if pdf_kalit else "-"
        print(f" {papka_nomi[:50]:<51}{len(d['qismlar']):>5}{belgi:>6}")
        if quruq:
            continue

        papka.mkdir(parents=True, exist_ok=True)
        for i, qism in enumerate(d["qismlar"], 1):
            q = papka / f"{raqam:02d}{i:02d}-{slug(qism)}"
            q.mkdir(exist_ok=True)
            saqlagich = q / ".gitkeep"
            if not saqlagich.exists():
                saqlagich.write_text("", encoding="utf-8")

        if pdf_kalit and pdf_kalit in mavjud:
            manba = mavjud[pdf_kalit]
            nishon = papka / manba.name
            if not nishon.exists():
                try:
                    shutil.move(str(manba), nishon)
                    kochirilgan += 1
                except OSError as x:
                    print(f"      ko'chirib bo'lmadi ({x.strerror}): "
                          f"{manba.name}")
        (papka / "INDEKS.md").write_text(
            indeks(raqam, d, asosiy.get(raqam), qoshimcha.get(raqam, []),
                   mavjud), encoding="utf-8")

    if not quruq:
        (NAZARIYA / "INDEKS.md").write_text(bosh_indeks(mv, asosiy),
                                            encoding="utf-8")
    print("-" * 63)
    print(f"{len(mv)} mavzu, {sum(len(d['qismlar']) for d in mv.values())} "
          f"qism-mavzu"
          + ("  (quruq -- yozilmadi)" if quruq
             else f", {kochirilgan} PDF ko'chirildi"))
    return 0


def indeks(raqam: int, d: dict, pdf_kalit: str | None,
           qoshimcha: list[str], mavjud: dict) -> str:
    qatorlar = "\n".join(
        f"| {raqam:02d}{i:02d} | {q} | `{raqam:02d}{i:02d}-{slug(q)}/` |"
        for i, q in enumerate(d["qismlar"], 1))
    pdf_qism = ""
    if pdf_kalit and pdf_kalit in mavjud:
        pdf_qism = (f"\n## Savollar to'plami\n\n"
                    f"`{mavjud[pdf_kalit].name}` -- DTM 2019 to'plamining shu "
                    f"mavzuga tegishli savollari, yechimsiz. Qadamli yechimi: "
                    f"`fanlar/fizika/yechimlar/{mavjud[pdf_kalit].name}`\n")
    if qoshimcha:
        # Havola qo'llanma HAQIQATDA turgan mavzuga ko'rsatishi kerak --
        # o'z mavzusiga emas.
        havolalar = "\n".join(
            f"- `{mavjud[k].name}` -- {QOLLANMA_MOSLIGI[k][0]}-mavzu "
            f"papkasida" for k in qoshimcha if k in mavjud)
        pdf_qism += (f"\n## Bu mavzu boshqa qo'llanmada ham bor\n\n"
                     f"DTM 2019 to'plami bu mavzuni alohida bo'lim qilib "
                     f"ajratmagan, qo'shni bo'lim ichida bergan:\n"
                     f"{havolalar}\n")
    return f"""# {raqam}. {d['nom']}

**{d['bolim']}**

> Papkalar `tools/materials/nazariya_papkalar.py` bilan Excel
> (`Fizika_Milliy_Sertifikat_Mavzular`) tartibida ochilgan.
> Nazariya matnini qism-mavzu papkasining ichiga yozing.

## Qism mavzular ({len(d['qismlar'])} ta)

| ID | Qism mavzu | Papka |
|---|---|---|
{qatorlar}
{pdf_qism}"""


def bosh_indeks(mv: "OrderedDict[int, dict]", asosiy: dict) -> str:
    satrlar, oldingi = [], None
    for raqam, d in mv.items():
        if d["bolim"] != oldingi:
            oldingi = d["bolim"]
            satrlar.append(f"\n### {d['bolim']}\n")
            satrlar.append("| # | Mavzu | Qism | Papka |")
            satrlar.append("|---|---|---|---|")
        nomi = f"{raqam:02d}-{slug(d['nom'])}"
        satrlar.append(f"| {raqam} | {d['nom']} | {len(d['qismlar'])} "
                       f"| [`{nomi}/`]({nomi}/) |")
    return f"""# Fizika — nazariya

> Yasalgan: `tools/materials/nazariya_papkalar.py`. Qo'lda tahrirlamang.

Papkalar Excel (`Fizika_Milliy_Sertifikat_Mavzular`) dagi mavzular
ketma-ketligida: **{len(set(d['bolim'] for d in mv.values()))} bo'lim,
{len(mv)} mavzu, {sum(len(d['qismlar']) for d in mv.values())} qism-mavzu**.

Har mavzu papkasida qism-mavzular uchun alohida papka bor -- nazariya
matni, formulalar va misollarni o'sha yerga yozing.

DTM 2019 to'plamining **yechimsiz** savollar qo'llanmasi mos mavzu
papkasida turadi. Qadamli yechimlisi `fanlar/fizika/yechimlar/` da.
Testlar bazasi va savol rasmlari `fanlar/fizika/testlar/` da.
{chr(10).join(satrlar)}
"""


if __name__ == "__main__":
    raise SystemExit(main())
