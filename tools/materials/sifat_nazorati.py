# -*- coding: utf-8 -*-
"""Taqdimot sifat nazorati: joylashuv, matn, imlo, javob to'g'riligi.

    python tools/materials/sifat_nazorati.py <fayl.pptx>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

# ── imlo: o'zbek lotinida tez-tez uchraydigan xatolar ────────────
IMLO = [
    (r"\bo['`]zbek", "o'zbek"),          # apostrof turi
    (r"\bkopaytir", "ko'paytir"),
    (r"\bkorsat", "ko'rsat"),
    (r"\btogri\b", "to'g'ri"),
    (r"\byigindi", "yig'indi"),
    (r"\bbolsa\b", "bo'lsa"),
    (r"\bboladi\b", "bo'ladi"),
    (r"\bqiymati ni\b", "qiymatini"),
    (r"\bnite\b", "nechta"),
    (r"\s+,", "vergul oldidan bo'shliq"),
    (r"\s+\.", "nuqta oldidan bo'shliq"),
    (r"[а-яА-Я]", "kirill harfi"),
    (r"\bva va\b|\bbir bir\b|\bning ning\b", "so'z takrori"),
]

# noto'g'ri apostrof: faqat ` yoki ' (to'g'risi — o'ng qo'shtirnoq yoki ')
EGRI_APOSTROF = re.compile(r"[`‘‛]")

LATEX_QOLDIQ = re.compile(r"\\[a-zA-Z]{2,}|dfrac|\\sqrt|cdot|&amp;nbsp|&nbsp;|<[a-z/]+>")


def tekshir(yol: Path) -> int:
    prs = Presentation(yol)
    W, H = prs.slide_width, prs.slide_height
    xato = 0
    jami_matn = []

    for i, sl in enumerate(prs.slides, 1):
        # 1) chegaradan chiqish
        for sh in sl.shapes:
            if sh.left is None:
                continue
            r, b = sh.left + sh.width, sh.top + sh.height
            if (sh.left < -Inches(0.03) or sh.top < -Inches(0.03)
                    or r > W + Inches(0.06) or b > H + Inches(0.06)):
                nom = (sh.text_frame.text[:30] if sh.has_text_frame
                       else "rasm/shakl")
                print("  [%02d] chetdan chiqdi: %s" % (i, nom))
                xato += 1

        # 2) matn tekshiruvi
        for sh in sl.shapes:
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text
            if not t.strip():
                continue
            jami_matn.append((i, t))
            if LATEX_QOLDIQ.search(t):
                print("  [%02d] LaTeX/HTML qoldig'i: %s"
                      % (i, LATEX_QOLDIQ.search(t).group()))
                xato += 1
            if EGRI_APOSTROF.search(t):
                print("  [%02d] noto'g'ri apostrof: %s" % (i, t[:44]))
                xato += 1
            for naqsh, izoh in IMLO:
                m = re.search(naqsh, t)
                if m and not (naqsh == r"\bo['`]zbek" and "o'zbek" in t):
                    print("  [%02d] imlo (%s): ...%s..."
                          % (i, izoh, t[max(0, m.start() - 18):m.end() + 18]))
                    xato += 1

        # 3) notiq eslatmasi — mavjudligi va imlosi
        izoh = (sl.notes_slide.notes_text_frame.text
                if sl.has_notes_slide else "")
        if not izoh.strip():
            print("  [%02d] notiq eslatmasi yo'q" % i)
            xato += 1
        else:
            if LATEX_QOLDIQ.search(izoh):
                print("  [%02d] eslatmada LaTeX/HTML qoldig'i: %s"
                      % (i, LATEX_QOLDIQ.search(izoh).group()))
                xato += 1
            if EGRI_APOSTROF.search(izoh):
                print("  [%02d] eslatmada noto'g'ri apostrof" % i)
                xato += 1
            for naqsh, tavsif in IMLO:
                m = re.search(naqsh, izoh)
                if m:
                    print("  [%02d] eslatma imlo (%s): ...%s..."
                          % (i, tavsif,
                             izoh[max(0, m.start() - 18):m.end() + 18]))
                    xato += 1

    print("\nfayl: %s" % yol.name)
    print("slayd: %d | matn bloklari: %d | muammo: %d"
          % (len(prs.slides._sldIdLst), len(jami_matn), xato))
    return xato


if __name__ == "__main__":
    yollar = [Path(a) for a in sys.argv[1:]]
    if not yollar:
        papka = Path(__file__).resolve().parents[2] / "brand" / "vebinar"
        yollar = sorted(papka.glob("*.pptx"))
    jami = 0
    for y in yollar:
        if y.name.startswith("~$"):
            continue
        print("=" * 60)
        jami += tekshir(y)
    print("=" * 60)
    print("UMUMIY MUAMMO:", jami)
    sys.exit(1 if jami else 0)
