# -*- coding: utf-8 -*-
"""Infografika betlari sahifa chetidan chiqib ketmaganini tekshiradi.

NEGA KERAK. Infografika TikZ da qo'lda joylashtiriladi: har quti
`at (x,y)` va `text width` bilan qo'yiladi. Ikkisi qo'shilib 198 mm
dan oshsa, LaTeX XATO BERMAYDI -- quti shunchaki qog'oz chetidan
chiqib ketadi va bosmada kesiladi. Buni faqat ko'z bilan yoki shu
tekshiruv bilan ko'rish mumkin (2026-09-05).

Bet rasmga aylantirilib, chekka yo'lakda oq bo'lmagan piksel
qidiriladi. Suv belgisi ochiq kulrang -- u chegaradan past.

    venv/Scripts/python.exe tools/materials/infografika_nazorat.py
    venv/Scripts/python.exe tools/materials/infografika_nazorat.py 1 2
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

INNOVA = Path("oquv_materiallari/fizika/innova")
TIKZ = Path("materials/tikz")
DPI = 100
# Chekka yo'lak. Infografika ramkasi 198 mm, chapdan 5 mm tashlab
# qo'yiladi -- demak siyoh 203 mm da tugashi, o'ngda 7 mm bo'sh
# qolishi kerak. 5 mm lik yo'lak 2 mm chiqishni ham tutadi; 3 mm
# bo'lganda esa sezilarli oshib ketish ham sezilmay qolardi.
YOLAK_MM = 5.0
# Suv belgisi kulrangi 0.90 (230). Undan quyuq piksel -- haqiqiy siyoh.
QORA = 200


ULASH = re.compile(r"\\input\{infografika_(\d+)\.tex\}")


def _manba(bolim: int) -> str:
    """Bo'limning infografika matni. Ulashgan fayl ochib o'qiladi.

    `infografika_3.tex` -- bir qatorlik ulash: u 2-bo'limnikini
    kiritadi. Betlar sonini shu yerdan sanamasa, tekshiruv faqat
    birinchi betni ko'rib qolardi.
    """
    matn = (TIKZ / ("infografika_%d.tex" % bolim)).read_text(
        encoding="utf-8", errors="replace")
    m = ULASH.search(matn)
    if m:
        return (TIKZ / ("infografika_%s.tex" % m.group(1))).read_text(
            encoding="utf-8", errors="replace")
    return matn


def _betlar(pdf: Path, nechta: int, papka: Path):
    subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-f", "1",
                    "-l", str(nechta), str(pdf), str(papka / "b")],
                   check=True, capture_output=True)
    return sorted(papka.glob("b*.png"))


def _chetda_siyoh(rasm: Path):
    """Chap va o'ng yo'lakdagi eng quyuq piksel qiymati."""
    im = Image.open(rasm).convert("L")
    en, bal = im.size
    yolak = max(1, int(YOLAK_MM / 25.4 * DPI))
    chap = im.crop((0, 0, yolak, bal)).getextrema()[0]
    ong = im.crop((en - yolak, 0, en, bal)).getextrema()[0]
    return chap, ong


def main():
    sonlar = [int(a) for a in sys.argv[1:] if a.isdigit()]
    bor = sorted(int(p.stem.split("_")[1])
                 for p in TIKZ.glob("infografika_*.tex"))
    korish = sonlar or bor
    nuqson = 0
    print("%-8s%-46s%9s%9s" % ("BO'LIM", "PDF", "CHAP", "O'NG"))
    print("-" * 74)
    for b in korish:
        if b not in bor:
            print("%-8d(infografika fayli yo'q)" % b)
            continue
        papka = sorted(INNOVA.glob("%02d-mavzu_*" % b))
        pdf = next((p for p in papka[0].glob("*.pdf")
                    if "yechim" not in p.name), None) if papka else None
        if pdf is None:
            print("%-8d(terilmagan)" % b)
            continue
        # Infografika nechta bet -- `\newpage` soni + 1.
        matn = _manba(b)
        nechta = matn.count("\\newpage") + 1
        with tempfile.TemporaryDirectory() as t:
            for i, rasm in enumerate(_betlar(pdf, nechta, Path(t)), 1):
                chap, ong = _chetda_siyoh(rasm)
                yomon = chap < QORA or ong < QORA
                nuqson += yomon
                print("%s%-7d%-46s%9d%9d"
                      % ("!" if yomon else " ", b,
                         "%s (%d-bet)" % (pdf.name[:38], i), chap, ong))
    print("-" * 74)
    print("%d bet chetdan chiqqan" % nuqson)
    return 1 if nuqson else 0


if __name__ == "__main__":
    sys.exit(main())
