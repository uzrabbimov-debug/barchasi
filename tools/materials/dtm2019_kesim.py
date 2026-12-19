# -*- coding: utf-8 -*-
"""DTM 2019 betidan chizma sohasini yuqori aniqlikda kesib beradi.

Skanerlangan kitobda chizmalar kichik: 100 dpi da tayanch nuqtasi
qayerda turgani, katakchalar soni ko'rinmaydi. Chizmani TikZ ga
to'g'ri o'girish uchun uni 300 dpi da kesib olish kerak.

    python tools/materials/dtm2019_kesim.py 20 --ustun chap --yuqori 0.08 --past 0.30
    python tools/materials/dtm2019_kesim.py 20 --dpi 400 --x 0.06 --y 0.14 --w 0.40 --h 0.12
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from PIL import Image

ILDIZ = Path(__file__).resolve().parents[2]
PDF = (ILDIZ / "mavzularboyicha" / "fizika" / "yangi"
       / "Fizika DTM 2019 Baza.pdf")
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad")


def kes(bet: int, dpi: int, x: float, y: float, w: float, h: float,
        nom: str) -> Path:
    asos = ISH / f"_kes{bet}"
    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), "-f", str(bet),
                    "-l", str(bet), str(PDF), str(asos)], capture_output=True)
    fayllar = sorted(ISH.glob(f"_kes{bet}*.png"))
    if not fayllar:
        raise SystemExit(f"bet {bet} render bo'lmadi")
    im = Image.open(fayllar[0])
    quti = (int(im.width * x), int(im.height * y),
            int(im.width * (x + w)), int(im.height * (y + h)))
    chiqish = ISH / nom
    im.crop(quti).save(chiqish)
    fayllar[0].unlink()
    print(f"{bet}-bet, {dpi} dpi, soha {quti} -> {chiqish.name} "
          f"({quti[2]-quti[0]}x{quti[3]-quti[1]})")
    return chiqish


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("bet", type=int)
    p.add_argument("--dpi", type=int, default=300)
    p.add_argument("--ustun", choices=["chap", "ong", "toliq"], default="toliq")
    p.add_argument("--yuqori", type=float, default=0.0, help="0..1 ulush")
    p.add_argument("--past", type=float, default=1.0, help="0..1 ulush")
    p.add_argument("--x", type=float)
    p.add_argument("--y", type=float)
    p.add_argument("--w", type=float)
    p.add_argument("--h", type=float)
    p.add_argument("--nom", default=None)
    a = p.parse_args()

    if a.x is not None:
        x, y, w, h = a.x, a.y, a.w, a.h
    else:
        x, w = {"chap": (0.04, 0.46), "ong": (0.50, 0.46),
                "toliq": (0.0, 1.0)}[a.ustun]
        y, h = a.yuqori, a.past - a.yuqori
    nom = a.nom or f"kesim{a.bet}.png"
    kes(a.bet, a.dpi, x, y, w, h, nom)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
