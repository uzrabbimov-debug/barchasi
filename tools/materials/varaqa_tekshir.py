# -*- coding: utf-8 -*-
"""O'quv materiallari (`oquv_materiallari/**/*.tex`) sifat nazorati.

NEGA KERAK: 2026-08-19 da foydalanuvchi ekran yozuvida ko'rsatdiki,
`06-mavzu_oddiy-kasrlar` hujjatida savol variantlari o'rniga LaTeX kodi
bosilib chiqqan:

    oindentegintabular@p0.45p0.45@ A) 12  B) 15
                  1.6ex]C)
    4D)60

Sabab: matn `\\n` va `\\b` ni QOCHISH KETMA-KETLIGI sifatida dekodlagan
bosqichdan o'tgan —
    `\\noindent`       -> `\\n` yeyilgan -> `oindent`
    `\\begin{tabular}` -> `\\b` yeyilgan -> `egin{tabular}`
    `\\\\[1.6ex]`      -> ikkilangan `\\\\` bitta `\\` ga tushgan
`\\linewidth` saqlanib qolgan, chunki `\\l` yaroqli qochish emas — aynan
shu nomutanosiblik tashxisni aniq qiladi.

Keyin bo'g'in ko'chirish vositasi qolgan matnni ODDIY SO'Z deb bo'g'inlab
`oin\\-dentegin{ta\\-bu\\-lar}` hosil qilgan.

Nuqson na LaTeX xatosi beradi, na hujjat kompilyatsiyasini to'xtatadi —
savol chiroyli bosiladi, faqat javob variantlari o'qib bo'lmaydigan
bo'ladi. Shuning uchun uni faqat SHU tekshiruv ushlaydi.

    python tools/materials/varaqa_tekshir.py            # hammasini tekshir
    python tools/materials/varaqa_tekshir.py --fan matematika
    python tools/materials/varaqa_tekshir.py --toliq    # har nuqsonni ko'rsat

Biror nuqson topilsa `exit 1` — CI yoki darvoza sifatida ishlatsa bo'ladi.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ILDIZ = Path(__file__).resolve().parents[2]
MATERIAL = ILDIZ / "oquv_materiallari"

# Bo'g'in belgisi (`\-`) buyruq ichiga tushgan bo'lishi mumkin, shuning
# uchun tekshirishdan oldin olib tashlanadi.
BOGIN = re.compile(r"\\-")


def _tozala(s: str) -> str:
    return BOGIN.sub("", s)


# ── Nuqson naqshlari ────────────────────────────────────────────────
# Har biri: (nom, naqsh, izoh)
#
# DIQQAT — lookbehind SHART. `oindent` ni yalang'och qidirish SOG'
# `\noindent` ning ichidagi `oindent` ni ham ushlaydi va butun korpusni
# yolg'ondan buzuq deb ko'rsatadi (birinchi urinishda 12 954 yolg'on
# ijobiy bergan).
NAQSHLAR = (
    ("noindent buzuq", re.compile(r"(?<!\\n)oindent"),
     r"`\noindent` dan `\n` yeyilgan"),
    ("begin{tabular} buzuq", re.compile(r"(?<!\\b)egin\{tabular\}"),
     r"`\begin{tabular}` dan `\b` yeyilgan"),
    ("qator ajratgich buzuq", re.compile(r"(?<!\\)\\\[1\.6ex\]"),
     r"`\\[1.6ex]` bitta teskari chiziqqa tushgan"),
    ("end{tabular} buzuq", re.compile(r"(?<!\\e)nd\{tabular\}"),
     r"`\end{tabular}` dan `\e` yeyilgan"),
    ("variantlar yopishgan", re.compile(r"^\s*\d+[A-D]\)"),
     "bir variant qiymati keyingisiga yopishgan (`14D)10`)"),
    # `$$$` HECH QACHON to'g'ri emas. U `math_himoya()` displey
    # matematikasini tanimay, ichidagi har hadni alohida `$...$` ga
    # o'raganda paydo bo'ladi:
    #   `$$2^{3215}+9^{326}$$` -> `$$$2^{3215}$+$9^{326}$$$`
    # (`material-1` topdi, 2026-08-19; `_MATH_BLOK` tuzatildi).
    ("uchlangan dollar", re.compile(r"\$\$\$"),
     "`$$$` — displey matematikasi ichida qo'shimcha `$` ochilgan"),
)


# Qochirilgan `\$` pul belgisi — matematika ajratgichi emas.
_QOCHGAN_DOLLAR = re.compile(r"\\\$")
_IZOH = re.compile(r"(?<!\\)%.*$", re.MULTILINE)


def _dollar_muvozanati(matn: str) -> int:
    """Toq qolgan `$` soni. Nol bo'lmasa formula ochiq qolgan.

    `$$` displey ajratgichi ham ikkita `$` sanaladi, shuning uchun
    SOG' hujjatda son doim juft chiqadi. Izohlar va `\$` chiqarib
    tashlanadi.
    """
    t = _IZOH.sub("", matn)
    t = _QOCHGAN_DOLLAR.sub("", t)
    return t.count("$") % 2


def _tabular_muvozanati(matn: str) -> int:
    """`\\begin{tabular}` va `\\end{tabular}` sonining farqi."""
    return matn.count(r"\begin{tabular}") - matn.count(r"\end{tabular}")


def fayl_tekshir(yol: Path) -> list[tuple[str, int, str]]:
    """Bitta faylning nuqsonlari: [(nom, qator, parcha), ...]."""
    try:
        xom = yol.read_text(encoding="utf-8", errors="replace")
    except OSError as xato:
        # Jim `return []` faylni benuqson ko'rsatardi.
        return [("fayl o'qilmadi", 0, str(xato))]
    natija = []
    for i, qator in enumerate(xom.splitlines(), 1):
        t = _tozala(qator)
        for nom, naqsh, _ in NAQSHLAR:
            m = naqsh.search(t)
            if m:
                natija.append((nom, i, t[max(0, m.start() - 24):m.end() + 34]))
    toza = _tozala(xom)
    farq = _tabular_muvozanati(toza)
    if farq:
        natija.append(("tabular muvozanati", 0,
                       "begin va end farqi: %+d" % farq))
    if _dollar_muvozanati(toza):
        natija.append(("dollar muvozanati", 0,
                       "`$` soni toq — formula ochiq qolgan"))
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--fan", default=None,
                   help="faqat shu fan papkasi (matematika / fizika)")
    p.add_argument("--zaxira", action="store_true",
                   help="`_zaxira*` arxiv papkalarini ham tekshir")
    p.add_argument("--toliq", action="store_true",
                   help="har bir nuqsonni alohida ko'rsat")
    a = p.parse_args()

    ildiz = MATERIAL / a.fan if a.fan else MATERIAL
    if not ildiz.exists():
        print("Papka topilmadi:", ildiz)
        return 2

    fayllar = sorted(ildiz.rglob("*.tex"))
    if not a.zaxira:
        # `_zaxira*` — tuzatishdan oldingi buzuq nusxalar ombori.
        oldin = len(fayllar)
        fayllar = [f for f in fayllar
                   if not any(q.startswith("_zaxira") for q in f.parts)]
        chetlangan = oldin - len(fayllar)
        if chetlangan:
            print("chetlangan zaxira fayl :", chetlangan)
    buzuq = {}
    for f in fayllar:
        n = fayl_tekshir(f)
        if n:
            buzuq[f] = n

    print("tekshirilgan .tex fayl :", len(fayllar))
    print("nuqsonli fayl          :", len(buzuq))
    if not buzuq:
        print("\nBarcha materiallar toza.")
        return 0

    jami = sum(len(v) for v in buzuq.values())
    print("jami nuqson            :", jami)
    print()
    for f, n in sorted(buzuq.items(), key=lambda x: -len(x[1])):
        turlar = {}
        for nom, _, _ in n:
            turlar[nom] = turlar.get(nom, 0) + 1
        print("%s" % f.relative_to(ILDIZ))
        print("   %s" % ", ".join("%s×%d" % (k, v) for k, v in turlar.items()))
        if a.toliq:
            for nom, qator, parcha in n:
                print("   %5s  %-22s %r" % (qator or "-", nom, parcha))
    print("\nTUZATISH: mavzuni qayta yasang —")
    print("   python tools/materials/qollanma.py <topic_id>")
    print("Bazadagi `latex_body` SOG' (tekshirilgan), nuqson faqat")
    print("yasalgan hujjatlarda. Qayta yasashdan keyin shu vositani")
    print("yana ishga tushiring.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
