# -*- coding: utf-8 -*-
"""`source_pdf` qiymatini diskdagi HAQIQIY yo'lga aylantiradi.

NEGA KERAK: bazada manba nomi ikki xil ko'rinishda saqlangan —

    fizika importlari : `mavzularboyicha/fizika/.../Innova_AzerUz (2).pdf`
    eski matematika   : `IDC - 1.pdf`          <- faqat fayl nomi

Ikkinchisi ish papkasidan ochilmaydi. Natijada savolni manbadan
tekshirmoqchi bo'lgan agent «manba topilmadi» degan XATO xulosaga
keladi va savolni `needs_human` ga o'tkazib yuboradi — holbuki fayl
diskda bor, boshqa papkada. 2026-08-19 da aynan shu yuz berdi.

O'lchandi: 247 noyob manba nomidan 18 tasi ochilmasdi; ulardan 17 tasi
`mavzularboyicha/` ichida topildi, faqat 1 tasi haqiqatan yo'q.

    from manba_yol import yechim
    yol = yechim(row["source_pdf"])      # Path yoki None

CLI — butun bankni tekshirish:

    python tools/qbank/manba_yol.py            # xulosa
    python tools/qbank/manba_yol.py --toliq    # har bir nomni ko'rsat

Yechib bo'lmagan nom qolsa `exit 1`.
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
QIDIRUV = ILDIZ / "mavzularboyicha"
KENGAYTMA = (".pdf", ".docx", ".doc", ".xlsx")

_XARITA: dict[str, list[Path]] | None = None


def _xarita() -> dict[str, list[Path]]:
    """Fayl nomi -> diskdagi yo'l(lar). Bir marta quriladi."""
    global _XARITA
    if _XARITA is None:
        x: dict[str, list[Path]] = {}
        if QIDIRUV.exists():
            for p in QIDIRUV.rglob("*"):
                if p.is_file() and p.suffix.lower() in KENGAYTMA:
                    x.setdefault(p.name, []).append(p)
        _XARITA = x
    return _XARITA


def fayl_nomimi(qiymat: str | None) -> bool:
    """Qiymat fayl nomimi yoki erkin matnli manba tavsifimi.

    Bazada `Muallif - Excel kanonik shabloni asosida` kabi FAYLGA
    tegishli bo'lmagan nomlar ham bor — ular uchun yo'l izlash mantiqsiz.
    """
    return bool(qiymat) and qiymat.lower().endswith(KENGAYTMA)


def yechim(qiymat: str | None) -> Path | None:
    """`source_pdf` ni haqiqiy yo'lga aylantiradi.

    Tartib:
      1. qiymatning o'zi (nisbiy va loyiha ildiziga nisbatan) mavjudmi
      2. `mavzularboyicha/` ichida SHU NOM bilan fayl bormi

    Bir nechta mos kelsa BIRINCHISI qaytariladi — chaqiruvchi noaniqlikni
    bilishi kerak bo'lsa `nomzodlar()` ni ishlatsin.
    """
    if not fayl_nomimi(qiymat):
        return None
    p = Path(qiymat)
    if p.exists():
        return p
    q = ILDIZ / qiymat
    if q.exists():
        return q
    mos = _xarita().get(os.path.basename(qiymat), [])
    return mos[0] if mos else None


def nomzodlar(qiymat: str | None) -> list[Path]:
    """Nom bo'yicha mos kelgan BARCHA fayllar (noaniqlikni ko'rish uchun)."""
    if not fayl_nomimi(qiymat):
        return []
    return list(_xarita().get(os.path.basename(qiymat), []))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--toliq", action="store_true")
    a = p.parse_args()

    con = sqlite3.connect(BAZA)
    con.row_factory = sqlite3.Row
    nomlar = [r["source_pdf"] for r in con.execute(
        "SELECT DISTINCT source_pdf FROM question_bank_v2"
        " WHERE source_pdf IS NOT NULL AND source_pdf <> ''")]
    con.close()

    togri, tuzatildi, yoq, matnli, noaniq = [], [], [], [], []
    for nom in sorted(nomlar):
        if not fayl_nomimi(nom):
            matnli.append(nom)
            continue
        if Path(nom).exists():
            togri.append(nom)
            continue
        y = yechim(nom)
        if y is None:
            yoq.append(nom)
        else:
            tuzatildi.append((nom, y))
            if len(nomzodlar(nom)) > 1:
                noaniq.append(nom)

    print("noyob manba nomi        :", len(nomlar))
    print("  fayl nomi emas (matn) :", len(matnli))
    print("  yo'li to'g'ri         :", len(togri))
    print("  qidirib topildi       :", len(tuzatildi))
    print("  TOPILMADI             :", len(yoq))
    if noaniq:
        print("  bir nechta mos keldi  :", len(noaniq))

    if a.toliq:
        print()
        for nom, y in tuzatildi:
            print("  topildi : %-46s -> %s" % (nom[:46], y.relative_to(ILDIZ)))
    if yoq:
        print()
        for nom in yoq:
            print("  YO'QOLGAN:", nom)
        print("\nBu manbalardagi savollarni manbadan TEKSHIRIB BO'LMAYDI.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
