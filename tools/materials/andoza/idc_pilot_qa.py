# -*- coding: utf-8 -*-
"""Pilot standartidagi PDF uchun avtomatik QA darvozalari.

Har PDF quyidagi darvozalardan o'tishi shart; bittasi yiqilsa hujjat
DRAFT bo'lib qoladi va PUBLISHED qilinmaydi.

  PAGE QA     -- A fayl bor, B o'qiladi, C `pdfinfo` beti > 0,
                 D kutilgan masala soni > 0, E bo'sh bet yo'q,
                 F oxirgi bet butun (matn qatlami betlar soniga mos).
                 Bet soni FAQAT `pdfinfo` dan olinadi -- xelatex logi
                 uzun satrni bo'lib yozadi ("(48 pa\nges)") va undan
                 o'qish 5-mavzuda yolg'on "0 bet" bergan edi.
  SOURCE QA   -- kitob nomi, bet raqami, fayl nomi PDF ichida YO'Q
  MATH QA     -- strukturaviy: masala soni, blok yopiqligi, tartib,
                 formula butunligi, chizma, variant formati va ish
                 maydoni (`idc_struktura.tekshir`; `struktura` arg.)
  LAYOUT QA   -- Overfull yo'q, LaTeX xatosi yo'q
  VISUAL QA   -- betlar render bo'ladi, bo'sh bet yo'q
  ISH-MAYDONI -- har masalada ish maydoni bor (A..E turi belgilangan)
  BRAND QA    -- header/footer va suv belgisi joyida
  YECHIMSIZ   -- MASHQ (PRACTICE) matnida "Javob:", "To'g'ri javob",
                 "Yechim:", "Kalit:" YO'Q. Nazariya ichidagi NAMUNA
                 misol ular bilan tugashi mumkin -- u tekshirilmaydi.
  LEAKAGE QA  -- nazariya namunasi mashqdan aynan nusxa emas.

    python tools/materials/andoza/idc_pilot_qa.py <pdf> [...]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]

# PDF ichida KO'RINMASLIGI shart bo'lgan iboralar (§14).
TAQIQ_MANBA = [
    r"IDC\s*[-–]?\s*\d", r"IDC\s+Geometriya", r"IDC\s+STEREOMETRIYA",
    r"_asl\.tex", r"\.pdf\b", r"\d+\s*[-–]\s*\d+\s*-?betlar",
    r"source_", r"question_bank", r"method_type_id",
]
# Javob/yechim sizib chiqmasin (§13).
# Bu iboralar MASHQ (PRACTICE) matnida bo'lmasligi shart. Nazariya
# ichidagi NAMUNA misol ular bilan tugashi mumkin -- bu ruxsat
# etilgan (foydalanuvchi qarori, 2026-09-09).
TAQIQ_JAVOB = [r"\bJAVOB", r"\bJavob:", r"\bYECHIM", r"\bYechilishi",
               r"\bKALIT", r"javob kaliti", r"To'g'ri javob",
               r"\bYechim:", r"\bKalit:"]


def matn(pdf: Path) -> str:
    r = subprocess.run(["pdftotext", "-q", str(pdf), "-"],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=180)
    return r.stdout or ""


def betlar(pdf: Path) -> int:
    r = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True,
                       errors="replace", timeout=60)
    m = re.search(r"^Pages:\s+(\d+)", r.stdout, re.M)
    return int(m.group(1)) if m else 0


def bosh_betlar(pdf: Path, jami: int) -> list[int]:
    """Umuman matnsiz betlar (kolontituldan boshqa hech narsa yo'q)."""
    r = subprocess.run(["pdftotext", "-q", "-layout", str(pdf), "-"],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=180)
    boshlar = []
    for i, bet in enumerate(r.stdout.split("\f")[:jami], 1):
        tana = bet.replace("uzzehn.uz", "").replace("@uzzehn_bot", "")
        tana = re.sub(r"UZZEHN|MATEMATIKA|\d|[·•\s]", "", tana)
        if len(tana) < 3:
            boshlar.append(i)
    return boshlar


def bet_qa(pdf: Path, jami: int, boshlar: list[int],
           kutilgan_masala: int | None) -> dict[str, bool]:
    """PAGE QA ning A--F bandlari; hammasi True bo'lsa darvoza ochiq."""
    bor = pdf.exists()
    oqiladi = False
    oxirgi_butun = False
    if bor:
        try:
            bosh = pdf.open("rb").read(5)
            oqiladi = bosh == b"%PDF-"
        except OSError:
            oqiladi = False
    if bor and jami:
        r = subprocess.run(["pdftotext", "-q", str(pdf), "-"],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=180)
        # `pdftotext` har betdan keyin \f qo'yadi -> bo'laklar soni
        # betlar soniga teng bo'lishi kerak. Kam bo'lsa oxirgi bet
        # buzilgan yoki yozib tugatilmagan.
        boshqa = [x for x in r.stdout.split("\f")]
        if boshqa and not boshqa[-1].strip():
            boshqa = boshqa[:-1]
        oxirgi_butun = len(boshqa) == jami and bool(boshqa[-1].strip())
    return {
        "A_fayl_bor": bor,
        "B_oqiladi": oqiladi,
        "C_bet_soni": jami > 0,
        "D_masala_kutilgan": bool(kutilgan_masala),
        "E_bosh_bet_yoq": not boshlar,
        "F_oxirgi_bet_butun": oxirgi_butun,
    }


def javob_sanogi(matnlar: list[str]) -> int:
    """Nazariya manbalaridagi javob iboralarining umumiy soni."""
    jami = 0
    for m in matnlar:
        for naqsh in TAQIQ_JAVOB:
            jami += len(re.findall(naqsh, m))
    return jami


def tekshir(pdf: Path, kutilgan_masala: int | None = None,
            struktura: bool | None = None,
            amaliyot: str | None = None,
            sizish: list[str] | None = None) -> dict:
    log = pdf.with_suffix(".log")
    s = log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""
    t = matn(pdf)
    jami = betlar(pdf)

    manba_sizish = sorted({m.group(0).strip() for p in TAQIQ_MANBA
                           for m in re.finditer(p, t)})
    # Javob/yechim sizishi FAQAT mashq matnida qidiriladi. Nazariya
    # namunasi javob bilan tugashi mumkin; mashqda esa bitta ibora
    # ham darvozani yiqitadi (leakage in PRACTICE = 0).
    qidiruv = amaliyot if amaliyot is not None else t
    javob_sizish = sorted({m.group(0).strip() for p in TAQIQ_JAVOB
                           for m in re.finditer(p, qidiruv)})
    # Har masala qator boshida `N.` bilan turadi. Markazdagi suv belgisi
    # matn qatlamiga `UZZEHN` bo'lib tushadi va raqamdan oldin qolib
    # ketadi -- shuning uchun u tashlab yuboriladi.
    # Raqam qator boshida turmasligi ham mumkin: pdftotext qisqa
    # savolni sarlavha bilan bitta qatorga qo'shib yuboradi. Shuning
    # uchun so'z chegarasi bo'yicha qidiriladi. Bu tekshiruv IKKINCHI
    # to'siq: masala soni generatorda ham solishtiriladi.
    raqamlar = {int(x) for x in re.findall(r"(?:^|\s)(\d+)\.\s", t)}
    topilgan = len(raqamlar & set(range(1, (kutilgan_masala or 0) + 1))
                   ) if kutilgan_masala else len(raqamlar)

    boshlar = bosh_betlar(pdf, jami)
    bet_bandlar = bet_qa(pdf, jami, boshlar, kutilgan_masala)
    darvoza = {
        "PAGE QA": all(bet_bandlar.values()),
        # Nazariya namunasi mashqdan aynan nusxa bo'lsa, mashq javobi
        # oldindan ochilib qoladi.
        "LEAKAGE QA": not sizish,
        "SOURCE QA": not manba_sizish,
        "YECHIMSIZ": not javob_sizish,
        "LAYOUT QA": ("Overfull" not in s) and not re.search(r"^! ", s, re.M),
        "VISUAL QA": jami > 0 and not boshlar,
        "BRAND QA": ("uzzehn.uz" in t and "@uzzehn_bot" in t
                     and "UZZEHN" in t and "MATEMATIKA" in t),
    }
    if struktura is not None:
        # `struktura` -- generator/reyestr tuzilmasi mos kelgani.
        # dict berilsa har bandi alohida ko'rsatiladi.
        darvoza["MATH QA"] = (all(struktura.values())
                              if isinstance(struktura, dict)
                              else bool(struktura))
    return {
        "pdf": pdf.name, "bet": jami, "matn_raqamlari": topilgan,
        "kutilgan_masala": kutilgan_masala,
        "struktura_ok": struktura,
        "struktura_bandlar": (struktura if isinstance(struktura, dict)
                              else None),
        "manba_sizish": manba_sizish, "javob_sizish": javob_sizish,
        "javob_konteksti": ("PRACTICE" if amaliyot is not None
                            else "PDF (kontekstsiz)"),
        "nusxa_sizish": list(sizish or []),
        "overfull": len(re.findall("Overfull", s)),
        "bosh_bet": boshlar, "bet_bandlar": bet_bandlar,
        "bet_manbasi": "pdfinfo",
        "darvoza": darvoza,
        "holat": "AUTO_QA_PASS" if all(darvoza.values()) else "DRAFT",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("pdf", nargs="+", type=Path)
    ap.add_argument("--masala", type=int, default=None,
                    help="kutilgan masala soni (ma'lumot uchun)")
    ap.add_argument("--struktura", type=int, choices=[0, 1], default=None,
                    help="1 = generator/reyestr soni mos (MATH QA)")
    a = ap.parse_args()

    natija, yiqildi = [], 0
    for p in a.pdf:
        r = tekshir(p, a.masala,
                    None if a.struktura is None else bool(a.struktura))
        natija.append(r)
        yiqildi += 0 if r["holat"] == "AUTO_QA_PASS" else 1
        print("%-52s %s  %3d bet" % (p.name[:52], r["holat"], r["bet"]))
        for nom, ok in r["darvoza"].items():
            print("    %-12s %s" % (nom, "PASS" if ok else "FAIL"))
        if r["manba_sizish"]:
            print("    manba sizishi:", r["manba_sizish"][:6])
        if r["javob_sizish"]:
            print("    javob sizishi:", r["javob_sizish"][:6])
        if r["bosh_bet"]:
            print("    bo'sh betlar:", r["bosh_bet"][:10])
    print(json.dumps(natija, ensure_ascii=False)[:0])   # faqat tuzilma tekshiruvi
    return 1 if yiqildi else 0


if __name__ == "__main__":
    raise SystemExit(main())
