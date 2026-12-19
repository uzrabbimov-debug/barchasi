"""VISUAL QA — PDF betlarini rasm qilib ko'zdan kechirish uchun.

Matn qatlami tekshiruvi yetarli emas: `10⁶` va `106` matn qatlamida
bir xil chiqadi, variantlar bir-birining ustiga chiqib qolgani esa
umuman ko'rinmaydi. Shuning uchun betlarning bir qismi rasm qilib
saqlanadi va ko'z bilan tekshiriladi.

Namuna olish qoidasi (foydalanuvchi talabi):
  - formula bor betlar          — 100%
  - chizma bor betlar           — 100%
  - qolgan betlardan            — kamida 10%

Ishlatish:  python tools/materials/fizika/inova_vizual.py 10
            python tools/materials/fizika/inova_vizual.py 10 1 7 11
"""
from __future__ import annotations

import sys
from pathlib import Path

import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

import inova_formula as formula  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[3]
FIZIKA = ILDIZ / "fanlar" / "fizika"
DPI = 150
ENG_KAM_ULUSH = 0.10


def namuna_betlari(pdf: Path) -> list[int]:
    """Vizual ko'rikka tushadigan bet raqamlari (1 dan boshlab)."""
    hujjat = fitz.open(pdf)
    formulali, chizmali, oddiy = [], [], []
    for raqam, bet in enumerate(hujjat, start=1):
        if bet.get_images():
            chizmali.append(raqam)
        elif formula.ogirmi(bet.get_text()):
            formulali.append(raqam)
        else:
            oddiy.append(raqam)
    # Qolgan betlardan teng oraliqda namuna — birinchi bet doim kiradi
    # (sarlavha, nazariya bloki va branding shu yerda).
    kerak = max(1, round(len(oddiy) * ENG_KAM_ULUSH))
    qadam = max(1, len(oddiy) // kerak) if oddiy else 1
    tanlangan = set(chizmali + formulali + oddiy[::qadam][:kerak] + [1])
    return sorted(tanlangan)


def chiqar(raqam: int, betlar: list[int] | None = None) -> list[Path]:
    pdf = FIZIKA / "workbook" / f"{raqam:03d}" / f"{raqam:03d}_workbook.pdf"
    hujjat = fitz.open(pdf)
    papka = FIZIKA / "workbook" / f"{raqam:03d}" / "vizual"
    papka.mkdir(parents=True, exist_ok=True)
    for eski in papka.glob("*.png"):
        eski.unlink()
    fayllar = []
    for bet in betlar or namuna_betlari(pdf):
        yol = papka / f"{raqam:03d}_bet{bet:02d}.png"
        hujjat[bet - 1].get_pixmap(dpi=DPI).save(yol)
        fayllar.append(yol)
    return fayllar


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    mavzu = int(sys.argv[1])
    qol = [int(a) for a in sys.argv[2:]]
    for yol in chiqar(mavzu, qol or None):
        print(yol)
