# -*- coding: utf-8 -*-
"""Rasmiy namunaviy testlarni savol darajasida ro'yxatga oladi.

MANBA: `fanlar/biologiya/04_mock/nmt01.pdf`, `nmt02.pdf`
(UzBMB, «Biologiya fanidan namunaviy test topshiriqlari»).

IKKI FAYL — IKKI XIL QIYMAT
  nmt02  har savolda izoh, «To'g'ri javob: X» va «Manba: <darslik,
         sinf, yil>» bor. Ya'ni javob kaliti ham, darslik havolasi
         ham rasmiy manbadan keladi.
  nmt01  faqat savol va variantlar. JAVOB KALITI YO'Q. Shuning
         uchun bu fayldagi savollar test bankiga kiritilmaydi —
         ular faqat imtihon tuzilmasini o'lchash uchun.

Skript savol matnini bankka KO'CHIRMAYDI. U faqat inventarizatsiya
qiladi: raqam, ball, turi, rasm bor-yo'qligi, javob, manba. Savolni
bankka kiritish alohida, tekshirilgan bosqich.

SAHIFA TUZILMASI
Ikki ustunli maket, ustunlar chegarasi x≈290. Bloklar avval chap
ustun yuqoridan pastga, keyin o'ng ustun tartibida o'qiladi.

    venv/Scripts/python.exe tools/biologiya/mock_parser.py
    venv/Scripts/python.exe tools/biologiya/mock_parser.py --json
"""
from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass, asdict, field
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
PAPKA = ILDIZ / "fanlar" / "biologiya" / "04_mock"
CHIQISH = PAPKA / "_mock_savollar.json"

FAYLLAR = ("nmt01", "nmt02")

USTUN_X = 290.0          # ikki ustun chegarasi
SARLAVHA_Y = 40.0        # kolontitul shu chiziqdan yuqorida

SAVOL = re.compile(r"^\s*(\d{1,2})\s*\.\s*", re.MULTILINE)
BALL = re.compile(r"\[\s*(\d+(?:[.,]\d+)?)\s*ball\s*\]", re.IGNORECASE)
JAVOB = re.compile(r"To[‘'`]g[‘'`]ri\s+javob\s*[:\-]?\s*([A-D])", re.IGNORECASE)
MANBA = re.compile(r"Manba\s*:\s*(.+?)(?=\n\s*\d{1,2}\s*\.|\Z)", re.DOTALL)
VARIANT = re.compile(r"(?m)^\s*([A-D])\s*\)")
# «A) 1-b; 2-a; 3-e» — moslashtirish savoli (Y2)
MOSLASH = re.compile(r"\d\s*[-–]\s*[a-eA-E]\s*;")
OCHIQ = re.compile(r"Javob\s*:\s*[ab]\s*\)", re.IGNORECASE)


@dataclass
class Savol:
    manba_fayl: str
    raqam: int
    bet: int
    ball: float | None
    turi: str
    variant_soni: int
    rasm_yoki_jadval: bool
    togri_javob: str | None
    darslik_manbasi: str | None
    matn_boshi: str
    matn_toliq: str
    qa: list[str] = field(default_factory=list)


def _bloklar(sahifa):
    """Ikki ustunli matnni to'g'ri tartibda qaytaradi."""
    bl = [b for b in sahifa.get_text("blocks") if b[4].strip()
          and b[1] > SARLAVHA_Y]
    bl.sort(key=lambda b: (0 if b[0] < USTUN_X else 1, b[1]))
    return bl


# Chizmalar birlashmasi rasm/jadval hisoblanishi uchun: har ikkala
# o'lchami shundan katta va yuzasi shundan katta bo'lsin. Sahifa
# ajratgichi (1x708) va kolontitul chizig'i (524x0) shu bilan
# chiqib ketadi, Eyler-Venn diagrammasi (181x57) esa qoladi.
CHIZMA_ENG = 30.0
CHIZMA_YUZA = 3000.0


def _rasm_joylari(sahifa):
    """Sahifadagi rasm va chizma to'rtburchaklari.

    Skanerlangan rasm `get_image_info` da, vektor diagramma va jadval
    chiziqlari `get_drawings` da bo'ladi. Bu testlarda diagrammalar
    vektor — shuning uchun ikkala manba ham olinadi va o'lchov keyin,
    bitta savolga tegishli chiziqlar BIRLASHMASI bo'yicha qilinadi.
    Alohida chiziqni o'lchash diagrammani yo'qotardi.
    """
    joylar = [tuple(r["bbox"]) for r in sahifa.get_image_info()]
    joylar += [tuple(ch["rect"]) for ch in sahifa.get_drawings()]
    return joylar


def _chizma_bormi(rects) -> bool:
    """Savolga biriktirilgan chiziqlar birlashmasi rasm/jadvalmi."""
    if not rects:
        return False
    x0 = min(r[0] for r in rects)
    y0 = min(r[1] for r in rects)
    x1 = max(r[2] for r in rects)
    y1 = max(r[3] for r in rects)
    en, boy = x1 - x0, y1 - y0
    return min(en, boy) >= CHIZMA_ENG and en * boy >= CHIZMA_YUZA


def savollar(yol: Path) -> list[Savol]:
    import fitz

    d = fitz.open(yol)
    xom: list[dict] = []
    for i in range(d.page_count):
        sahifa = d[i]
        rasmlar = _rasm_joylari(sahifa)
        for b in _bloklar(sahifa):
            x0, y0, _, y1, matn = b[0], b[1], b[2], b[3], b[4]
            ustun = 0 if x0 < USTUN_X else 1
            # Savol raqami har doim blok boshida turavermaydi: PyMuPDF
            # «34.» kabi kichkina blokni oldingi blok oxiriga qo'shib
            # yuboradi. Shuning uchun blok ICHIDAGI hamma raqam
            # bo'yicha bo'lamiz.
            # Jadval ichidagi «1.», «2.» qatorlari ham shu naqshga
            # tushadi. Savol raqamlari faqat ketma-ket o'sadi, shuning
            # uchun navbatdagi raqamdan boshqasi savol emas.
            kesimlar = []
            kutilgan = len(xom) + 1
            for m in SAVOL.finditer(matn):
                if int(m.group(1)) != kutilgan:
                    continue
                # Blok o'rtasidagi raqam jadval qatori bo'lishi mumkin
                # (nmt02, 3-savol jadvalida «4. shizogoniya»). Haqiqiy
                # savol yo blok boshida turadi, yo darhol keyin ball
                # ko'rsatkichi keladi.
                if m.start() and not BALL.match(matn, m.end()):
                    continue
                kesimlar.append(m)
                kutilgan += 1
            if kesimlar and kesimlar[0].start() > 0 and xom:
                xom[-1]["matn"].append(matn[:kesimlar[0].start()])
            elif not kesimlar:
                if xom:
                    xom[-1]["matn"].append(matn)
            for k, mk in enumerate(kesimlar):
                oxir = (kesimlar[k + 1].start() if k + 1 < len(kesimlar)
                        else len(matn))
                xom.append({"raqam": int(mk.group(1)), "bet": i + 1,
                            "ustun": ustun, "y0": y0,
                            "matn": [matn[mk.start():oxir]],
                            "chizmalar": []})
        # Chizmalar matn bloklari ORASIDA turadi, shuning uchun ularni
        # blok bo'yicha emas, savolning ustundagi vertikal oralig'i
        # bo'yicha taqsimlaymiz: savol o'z boshlanishidan keyingi
        # savol boshlanishigacha bo'lgan joyni egallaydi.
        balandlik = sahifa.rect.height
        for ustun in (0, 1):
            shu = [q for q in xom if q["bet"] == i + 1 and q["ustun"] == ustun]
            shu.sort(key=lambda q: q["y0"])
            for k, q in enumerate(shu):
                tepa = q["y0"] - 5
                past = shu[k + 1]["y0"] - 5 if k + 1 < len(shu) else balandlik
                for r in rasmlar:
                    if (r[0] < USTUN_X) != (ustun == 0):
                        continue
                    if tepa <= (r[1] + r[3]) / 2 <= past:
                        q["chizmalar"].append(r)
    d.close()

    natija: list[Savol] = []
    for s in xom:
        matn = "\n".join(s["matn"])
        qa: list[str] = []
        mb = BALL.search(matn)
        variantlar = len(set(VARIANT.findall(matn)))
        javob = JAVOB.search(matn)
        manba = MANBA.search(matn)

        if OCHIQ.search(matn):
            turi = "O1/O2"          # qisqa yoki kengaytirilgan ochiq javob
        elif MOSLASH.search(matn):
            turi = "Y2"
        elif variantlar >= 4:
            turi = "Y1"
        else:
            turi = "?"
            qa.append("savol turi aniqlanmadi")

        if javob is None and turi != "?":
            qa.append("javob kaliti yo'q — bankka kiritilmaydi")
        if manba is None:
            qa.append("darslik manbasi ko'rsatilmagan")

        natija.append(Savol(
            manba_fayl=yol.name, raqam=s["raqam"], bet=s["bet"],
            ball=float(mb.group(1).replace(",", ".")) if mb else None,
            turi=turi, variant_soni=variantlar,
            rasm_yoki_jadval=_chizma_bormi(s["chizmalar"]),
            togri_javob=javob.group(1).upper() if javob else None,
            darslik_manbasi=(re.sub(r"\s+", " ", manba.group(1)).strip()
                             if manba else None),
            matn_boshi=re.sub(r"\s+", " ", matn)[:160],
            # To'liq matn faqat ekspert taklifini hisoblash uchun
            # saqlanadi. Savol banki uchun manba emas.
            matn_toliq=re.sub(r"\s+", " ", matn),
            qa=qa,
        ))
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    hammasi: list[Savol] = []
    for nom in FAYLLAR:
        yol = PAPKA / f"{nom}.pdf"
        if not yol.exists():
            print(f"[!] topilmadi: {yol.name}")
            continue
        s = savollar(yol)
        hammasi += s
        kalitli = sum(1 for x in s if x.togri_javob)
        manbali = sum(1 for x in s if x.darslik_manbasi)
        rasmli = sum(1 for x in s if x.rasm_yoki_jadval)
        turlar = {}
        for x in s:
            turlar[x.turi] = turlar.get(x.turi, 0) + 1
        print(f"\n== {nom}.pdf — {len(s)} savol")
        print(f"   javob kaliti bor : {kalitli}")
        print(f"   darslik manbasi  : {manbali}")
        print(f"   rasm/jadvalli    : {rasmli}")
        print(f"   turlari          : {turlar}")
        raqamlar = [x.raqam for x in s]
        if raqamlar != sorted(set(raqamlar)):
            print("   OGOHLANTIRISH: savol raqamlari ketma-ket emas — "
                  f"{raqamlar}")

    if a.json:
        CHIQISH.write_text(json.dumps([asdict(x) for x in hammasi],
                                      ensure_ascii=False, indent=2),
                           encoding="utf-8")
        print(f"\nJSON: {CHIQISH.relative_to(ILDIZ)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
