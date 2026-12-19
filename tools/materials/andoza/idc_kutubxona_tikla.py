# -*- coding: utf-8 -*-
"""`materials/tikz/asosiy.tex` ni bob ko'chirmalaridan qayta tiklaydi.

Umumiy TikZ kutubxonasi yaratilgan qo'llanma va yechim hujjatlariga
`\\input` qilinadi. Agar u yo'qolsa yoki bo'shab qolsa, hamma hujjat
"Undefined control sequence" bilan buziladi.

Har bob ko'chirmasi (`IDC_geometriya_N-mavzu_asl.tex`) o'z chizma
makroslarini preambulasida saqlaydi --- shuning uchun kutubxonani
o'sha manbadan to'liq tiklash mumkin.

    python tools/materials/andoza/idc_kutubxona_tikla.py --tekshir
    python tools/materials/andoza/idc_kutubxona_tikla.py
"""
from __future__ import annotations

import argparse
import io
import re
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
KUT = ILDIZ / "materials" / "tikz" / "asosiy.tex"
MATN = ILDIZ / "oquv_materiallari" / "matematika"

# Hujjat tuzilishiga tegishli makroslar kutubxonaga tushmaydi ---
# ular yaratilgan hujjatning o'z andozasida bor.
TASHLAB = {"masala", "chizma", "javob", "bob"}

CHIZMA_BELGI = ("tikzpicture", "coordinate", "\\draw", "\\path",
                "\\fill", "\\node", "pgfmath", "\\foreach", "pic")


def qavs_oxiri(s: str, i: int) -> int:
    """i --- ochilish qavsi indeksi; yopilish qavsi indeksini beradi."""
    d = 0
    while i < len(s):
        if s[i] == "{":
            d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0:
                return i
        i += 1
    return -1


def makroslar(preambula: str):
    """[(nom, kod)] --- chizmaga tegishli \\newcommand bloklari."""
    res = []
    for m in re.finditer(r"\\newcommand\{\\([A-Za-z]+)\}(\[\d\])*\s*\{",
                         preambula):
        j = qavs_oxiri(preambula, m.end() - 1)
        if j < 0:
            continue
        kod = preambula[m.start():j + 1]
        nom = m.group(1)
        if nom in TASHLAB:
            continue
        if not any(b in kod for b in CHIZMA_BELGI):
            continue
        res.append((nom, kod))
    return res


def ranglar_royxati(preambula: str):
    """\\definecolor qatorlari."""
    return re.findall(r"\\definecolor\{[^}]*\}\{[^}]*\}\{[^}]*\}",
                      preambula)


def uslublar(preambula: str):
    """\\tikzset bloklari (nuq, chiz, belgi, yuza kabi uslublar)."""
    res = []
    for m in re.finditer(r"\\tikzset\s*\{", preambula):
        j = qavs_oxiri(preambula, m.end() - 1)
        if j > 0:
            res.append(preambula[m.start():j + 1])
    return res


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--tekshir", action="store_true")
    a = p.parse_args()

    fayllar = sorted(MATN.glob("IDC_geometriya_*-mavzu_asl.tex"),
                     key=lambda f: int(re.search(r"_(\d+)-mavzu",
                                                 f.name).group(1)))
    korilgan, qismlar, ranglar = set(), [], []
    uslub_royxat = []
    for f in fayllar:
        s = io.open(f, encoding="utf-8").read().split("\\begin{document}")[0]
        for blok in ranglar_royxati(s):
            if blok not in ranglar:
                ranglar.append(blok)
        for blok in uslublar(s):
            if blok not in uslub_royxat:
                uslub_royxat.append(blok)
        yangi = []
        for nom, kod in makroslar(s):
            if nom in korilgan:
                continue
            korilgan.add(nom)
            yangi.append(kod)
        if yangi:
            qismlar.append("%% ── %s ──\n%s" % (f.name, "\n".join(yangi)))
        print("%-34s %3d ta makros" % (f.name, len(yangi)))

    bosh = [
        "% ═══════════════════════════════════════════════════════",
        "%  IDC \"Geometriya\": umumiy TikZ kutubxonasi",
        "%  Bu fayl bob ko'chirmalaridan avtomatik yig'iladi:",
        "%    python tools/materials/andoza/idc_kutubxona_tikla.py",
        "%  Yangilangan: " + datetime.now().strftime("%Y-%m-%d %H:%M"),
        "% ═══════════════════════════════════════════════════════",
        "\\usetikzlibrary{calc,arrows.meta,angles,quotes,"
        "decorations.markings}",
        "\\providecommand{\\tg}{\\operatorname{tg}}",
        "\\providecommand{\\ctg}{\\operatorname{ctg}}",
        "",
        "% Umumiy palitra: matematika va fizika hujjatlari uchun",
        "\\definecolor{tzurg}{HTML}{2A2E7A}",
        "\\definecolor{tzaso}{HTML}{5C6180}",
        "\\definecolor{tzoch}{HTML}{EEF0F9}",
        "\\definecolor{tzyash}{HTML}{15803D}",
        "\\tikzset{",
        "  tzbelgi/.style   = {font=\\scriptsize, text=tzaso},",
        "  tzchiz/.style    = {thick, tzaso},",
        "  tzurgch/.style   = {thick, tzurg},",
        "  tzstrelka/.style = {thick, tzaso, -{Latex[length=1.8mm]}},",
        "  tzurgstr/.style  = {thick, tzurg, -{Latex[length=1.8mm]}},",
        "}",
        "",
    ]
    matn = "\n".join(bosh + ranglar + [""] + uslub_royxat
                     + [""] + qismlar) + "\n"
    print("JAMI: %d ta makros, %d belgi" % (len(korilgan), len(matn)))
    if a.tekshir:
        print("(tekshiruv --- fayl yozilmadi)")
        return
    if KUT.exists() and KUT.stat().st_size > 0:
        zaxira = KUT.with_name("asosiy_zaxira_"
                               + datetime.now().strftime("%Y%m%d_%H%M")
                               + ".tex")
        zaxira.write_bytes(KUT.read_bytes())
        print("Zaxira:", zaxira.name)
    io.open(KUT, "w", encoding="utf-8").write(matn)
    print("Tiklandi:", KUT)


if __name__ == "__main__":
    main()
