# -*- coding: utf-8 -*-
"""Fizika mockidagi Y-2 (moslashtirish) topshiriqlarini qayta chizadi.

33–35-savollar bitta blok: chapda umumiy shart va uchta kichik savol,
o'ngda A–F variantlar ustuni. Umumiy kesuvchi har savolni faqat o'z
qatori bo'yicha kesadi — natijada kartada na shart, na variantlar
qoladi. Bu skript har savol uchun uchta bo'lakni birlashtiradi:

    umumiy shart  →  shu savolning qatori  →  A–F variantlar ustuni

Savol matni ham, javoblar ham o'zgarmaydi — faqat kesish joyi.

    venv/Scripts/python.exe -m tools.mocktest.fizika_y2
"""
from __future__ import annotations

import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import fitz
from PIL import Image

PDF = Path("mocktestlar/fizika/Fizika-MS-F-01-Savollar-tuzatilgan.pdf")
CHIQISH = Path("data/mock_rasm/ms-f-01-tayanch")
BET = 10
DPI = 200

SHART = fitz.Rect(60, 86, 392, 154)          # ko'rsatma + umumiy shart
VARIANTLAR = fitz.Rect(392, 86, 470, 200)    # A–F ustuni
SAVOLLAR = {33: fitz.Rect(60, 154, 392, 187),
            34: fitz.Rect(60, 187, 392, 219),
            35: fitz.Rect(60, 219, 392, 252)}

ORALIQ = 14          # bo'laklar orasidagi oq joy
HOSHIYA = 14


def _kes(bet, quti) -> Image.Image:
    p = bet.get_pixmap(dpi=DPI, clip=quti)
    rasm = Image.frombytes("RGB", (p.width, p.height), p.samples)
    import numpy as np

    a = np.array(rasm.convert("L"))
    siyoh = a < 150
    q = np.where(siyoh.sum(axis=1) >= 1)[0]
    u = np.where(siyoh.sum(axis=0) >= 1)[0]
    if q.size == 0 or u.size == 0:
        return rasm
    return rasm.crop((int(u[0]), int(q[0]), int(u[-1]) + 1, int(q[-1]) + 1))


def main() -> None:
    if not PDF.exists():
        sys.exit(f"topilmadi: {PDF}")
    bet = fitz.open(PDF)[BET]
    shart = _kes(bet, SHART)
    variantlar = _kes(bet, VARIANTLAR)

    for raqam, quti in SAVOLLAR.items():
        savol = _kes(bet, quti)
        bolaklar = [shart, savol, variantlar]
        kenglik = max(b.width for b in bolaklar) + 2 * HOSHIYA
        balandlik = (sum(b.height for b in bolaklar)
                     + ORALIQ * (len(bolaklar) - 1) + 2 * HOSHIYA)
        karta = Image.new("RGB", (kenglik, balandlik), "white")
        y = HOSHIYA
        for b in bolaklar:
            karta.paste(b, (HOSHIYA, y))
            y += b.height + ORALIQ
        yol = CHIQISH / f"{raqam}.png"
        karta.save(yol, optimize=True)
        print(f"✅ {yol} ({karta.width}×{karta.height})")


if __name__ == "__main__":
    main()
