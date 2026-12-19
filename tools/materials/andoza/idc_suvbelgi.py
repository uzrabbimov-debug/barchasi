# -*- coding: utf-8 -*-
"""IDC bob ko'chirmalariga suv belgisini qo'shadi va qayta yig'adi.

    venv/Scripts/python.exe tools/materials/andoza/idc_suvbelgi.py
    venv/Scripts/python.exe tools/materials/andoza/idc_suvbelgi.py --bob 18

Ko'chirma `.tex` fayllari `qollanma.py` dan alohida yig'iladi, shuning
uchun ulardagi suv belgisi ham alohida qo'yiladi --- lekin uslub bir
xil: markazda och kulrang qiya `@uzzehn_bot`, pastki o'ng burchakda
kichik yozuv.

Skript idempotent: preambulada suv belgisi bo'lsa qayta qo'shmaydi.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[3]
PAPKA = ILDIZ / "oquv_materiallari" / "matematika"

BELGI = r"""
% ─── Suv belgisi (savol rasmlaridagi uslubda) ──────────────────
\usepackage{eso-pic}
\definecolor{suvoch}{gray}{0.90}
\definecolor{suvkul}{gray}{0.62}
\AddToShipoutPictureBG{%
  \AtPageCenter{\makebox(0,0){%
    \rotatebox{30}{\color{suvoch}%
      \fontsize{60}{60}\selectfont @uzzehn\_bot}}}}
\AddToShipoutPictureFG{%
  \AtPageLowerLeft{\raisebox{5mm}{%
    \makebox[\paperwidth][r]{%
      \color{suvkul}\scriptsize @uzzehn\_bot\hspace{6mm}}}}}
"""


def yig(tex: Path) -> bool:
    """xelatex bilan ikki marta yig'adi, PDF ni tex yoniga qo'yadi."""
    if not shutil.which("xelatex"):
        print("  xelatex topilmadi")
        return False
    with tempfile.TemporaryDirectory() as vaqt:
        ish = Path(vaqt) / tex.name
        ish.write_text(tex.read_text(encoding="utf-8"), encoding="utf-8")
        for _ in range(2):
            subprocess.run(["xelatex", "-interaction=nonstopmode", ish.name],
                           cwd=vaqt, capture_output=True, text=True,
                           errors="replace")
        pdf = ish.with_suffix(".pdf")
        if not pdf.exists():
            return False
        shutil.copy2(pdf, tex.with_suffix(".pdf"))
    return True


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bob", type=int, default=None)
    a = p.parse_args()

    fayllar = sorted(PAPKA.glob("IDC_geometriya_*-mavzu_asl.tex"),
                     key=lambda f: int(re.search(r"_(\d+)-mavzu", f.name)
                                       .group(1)))
    if a.bob:
        fayllar = [f for f in fayllar
                   if re.search(r"_(\d+)-mavzu", f.name).group(1)
                   == str(a.bob)]
    print("Ko'chirma fayllari: %d" % len(fayllar))

    tayyor = xato = 0
    for f in fayllar:
        s = f.read_text(encoding="utf-8")
        if "Suv belgisi" not in s:
            s = s.replace("\\begin{document}", BELGI + "\n\\begin{document}",
                          1)
            f.write_text(s, encoding="utf-8")
        if yig(f):
            tayyor += 1
            print("  OK   %s" % f.name)
        else:
            xato += 1
            print("  XATO %s" % f.name)
    print("\nTayyor: %d, xato: %d" % (tayyor, xato))
    return 1 if xato else 0


if __name__ == "__main__":
    raise SystemExit(main())
