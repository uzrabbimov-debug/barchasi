# -*- coding: utf-8 -*-
"""`.docx` test to'plamidan matn va rasmlarni ajratib oladi.

Skanerlangan PDF dan farqli o'laroq bu fayllarda MATN QATLAMI bor --
savolni ko'z bilan o'qib xato qilish xavfi yo'q.

DIQQAT -- oldingi versiyaning jim nuqsoni. Ilgari matn oddiy
`<[^>]+>` tozalash bilan olinardi. Word matematikani alohida
XML (OMML) da saqlaydi, daraja/indeksni esa `vertAlign` xossasi
bilan beradi -- ikkalasi ham teg tozalanganda YO'QOLARDI:

    n = sqrt(2)  ->  "n = 2"        (ildiz yo'qoldi)
    v_{0}        ->  "v0"           (indeks yo'qoldi)
    10^{-19}     ->  "10-19"        (daraja yo'qoldi)

Xato belgisi yo'q edi: matn to'g'ri ko'rinardi, savol esa boshqa
masalaga aylanardi. Endi OMML tuguni bo'yicha yuriladi va LaTeX ga
o'giriladi.

Rasm o'rni matnda `[RASM-N]` bilan belgilanadi.

    python tools/materials/docx_ochish.py "<fayl.docx>"
    python tools/materials/docx_ochish.py "<fayl.docx>" --chiqish <papka>
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

ILDIZ = Path(__file__).resolve().parents[2]
ISH = Path(r"C:/Users/acer/AppData/Local/Temp/claude/d--soxb-testyangiloyiha"
           r"/2e5dad86-3863-4d0b-8afa-8f975aaac328/scratchpad/docx")

M = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# Word egri tirnoq va tire ishlatadi -- loyiha standarti ASCII apostrof
ALMASH = {
    "\u2018": "'", "\u2019": "'", "\u02bb": "'", "\u02bc": "'",
    "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-",
    "\u00a0": " ",
}


def _bolalar(e) -> str:
    return "" if e is None else "".join(_tugun(c) for c in e)


def _tugun(e) -> str:
    """Bitta XML tugunini matnga o'giradi. OMML -> LaTeX."""
    t = e.tag
    if t == M + "r":                                  # math run
        return "".join(x.text or "" for x in e.iter(M + "t"))
    if t == W + "r":                                  # oddiy run
        matn = "".join(x.text or "" for x in e.iter(W + "t"))
        rasm = (e.find(f"{W}drawing") is not None
                or e.find(f"{W}pict") is not None)
        va = e.find(f"{W}rPr/{W}vertAlign")
        if va is not None and matn:
            tur = va.get(W + "val")
            if tur == "superscript":
                matn = "^{%s}" % matn
            elif tur == "subscript":
                matn = "_{%s}" % matn
        return matn + ("@@RASM@@" if rasm else "")
    if t == W + "t":
        return e.text or ""
    if t == M + "rad":                                # ildiz
        daraja = _bolalar(e.find(M + "deg")).strip()
        ost = _bolalar(e.find(M + "e"))
        return (r"\sqrt[%s]{%s}" % (daraja, ost) if daraja
                else r"\sqrt{%s}" % ost)
    if t == M + "f":                                  # kasr
        return r"\frac{%s}{%s}" % (_bolalar(e.find(M + "num")),
                                   _bolalar(e.find(M + "den")))
    if t == M + "sSup":
        return "%s^{%s}" % (_bolalar(e.find(M + "e")),
                            _bolalar(e.find(M + "sup")))
    if t == M + "sSub":
        return "%s_{%s}" % (_bolalar(e.find(M + "e")),
                            _bolalar(e.find(M + "sub")))
    if t == M + "sSubSup":
        return "%s_{%s}^{%s}" % (_bolalar(e.find(M + "e")),
                                 _bolalar(e.find(M + "sub")),
                                 _bolalar(e.find(M + "sup")))
    if t == M + "d":                                  # qavs
        return "(%s)" % _bolalar(e)
    if t in (W + "drawing", W + "pict"):
        return "@@RASM@@"
    if t == W + "br":
        return " "
    return _bolalar(e)


def matn(xml_bayt: bytes) -> str:
    ildiz = ET.fromstring(xml_bayt)
    qatorlar = []
    for p in ildiz.iter(W + "p"):
        s = re.sub(r"[ \t]+", " ", _bolalar(p)).strip()
        if s:
            qatorlar.append(s)
    t = "\n".join(qatorlar)
    for a, b in ALMASH.items():
        t = t.replace(a, b)
    return t


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fayl")
    p.add_argument("--chiqish", default=None)
    a = p.parse_args()

    manba = Path(a.fayl)
    if not manba.exists():
        sys.exit(f"topilmadi: {manba}")
    # Chiqish papkasi nomiga ONA PAPKA ham qo'shiladi. Aks holda turli
    # papkadagi bir xil nomli fayllar (`Molekulyar 30 talik/2.3...docx`
    # va `Tayyormas (molekulyar)/2.3...docx`) bitta joyga yozilib,
    # bir-birini JIMGINA bosib ketardi.
    ona = re.sub(r"[^0-9A-Za-z]+", "_", manba.parent.name).strip("_").lower()
    nom = re.sub(r"[^0-9A-Za-z]+", "_", manba.stem).strip("_").lower()
    chiqish = Path(a.chiqish) if a.chiqish else ISH / f"{ona[:28]}__{nom}"
    chiqish.mkdir(parents=True, exist_ok=True)

    z = zipfile.ZipFile(manba)
    t = matn(z.read("word/document.xml"))
    sanoq = [0]

    def raqamla(_m: re.Match) -> str:
        sanoq[0] += 1
        return f"[RASM-{sanoq[0]}]"

    t = re.sub(r"@@RASM@@", raqamla, t)
    (chiqish / "matn.txt").write_text(t, encoding="utf-8")

    rasmlar = sorted(n for n in z.namelist() if n.startswith("word/media/"))
    for i, n in enumerate(rasmlar, 1):
        (chiqish / f"rasm-{i:02d}{Path(n).suffix or '.png'}").write_bytes(
            z.read(n))

    mat = len(re.findall(r"\\sqrt|\\frac|\^\{|_\{", t))
    print(f"matn: {len(t)} belgi, {t.count(chr(10)) + 1} qator")
    print(f"matematik tuzilma (ildiz/kasr/daraja/indeks): {mat}")
    print(f"rasm o'rni matnda: {sanoq[0]} ta [RASM-N] belgisi")
    print(f"ajratilgan rasm fayli: {len(rasmlar)}")
    if sanoq[0] != len(rasmlar):
        print("  DIQQAT: belgilar soni rasm soniga teng emas -- "
              "tartibi siljigan bo'lishi mumkin, ko'z bilan solishtiring")
    print(f"chiqish: {chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
