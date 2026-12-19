# -*- coding: utf-8 -*-
"""LaTeX o'ramlarini EKRAN uchun tozalaydi.

Savol matni ikki xil ishlatiladi:

* BOT — `latex_render` uni haqiqiy LaTeX bilan rasm qilib chizadi,
  o'sha yerda `\\resizebox`, `\\medskip` kabi buyruqlar O'RINLI;
* MINI APP — matn brauzerga boradi va KaTeX bilan chiziladi. KaTeX
  matematik formulani biladi, sahifa MAKETI buyruqlarini emas —
  natijada o'quvchi ekranda `\\resizebox{\\linewidth}{!}{` degan xom
  matnni ko'rardi (20.09.2026, 16 ta savolda).

Shuning uchun EKRANGA berishdan oldin maket buyruqlari olib
tashlanadi. Formulaning O'ZIGA tegilmaydi: ichidagi ifoda butunicha
qoladi, ya'ni savol mazmuni o'zgarmaydi.
"""
from __future__ import annotations

import re

#: Argumentsiz maket buyruqlari — o'rniga bo'sh joy qo'yiladi.
BOSH_BUYRUQLAR = ("medskip", "smallskip", "bigskip", "noindent",
                  "centering")

#: Bitta argumentli, faqat maketga taalluqli buyruqlar (argumenti
#: butunlay tashlanadi).
TASHLANADI = ("vspace", "hspace", "setlength", "rightskip", "raggedright")


def _ichini_ol(matn: str, buyruq: str) -> str:
    """`\\buyruq{..}{..}{ICHI}` → `ICHI` (qavslarni sanab).

    Oddiy regexp yetmaydi: ichida yana `{}` bor.
    """
    while True:
        boshi = matn.find("\\" + buyruq)
        if boshi < 0:
            return matn
        i = boshi + len(buyruq) + 1
        arglar = []
        while i < len(matn) and matn[i] == "{":
            chuqur, j = 0, i
            while j < len(matn):
                if matn[j] == "{":
                    chuqur += 1
                elif matn[j] == "}":
                    chuqur -= 1
                    if chuqur == 0:
                        break
                j += 1
            if j >= len(matn):          # yopilmagan qavs — tegmaymiz
                return matn
            arglar.append(matn[i + 1:j])
            i = j + 1
        if not arglar:
            return matn
        # Oxirgi argument — chiziladigan MAZMUN, oldingilari o'lchov.
        matn = matn[:boshi] + arglar[-1] + matn[i:]


def tozala(matn: str | None) -> str:
    """Ekranga (Mini App, HTML) beriladigan matn."""
    if not matn:
        return matn or ""
    for buyruq in ("resizebox", "scalebox", "makebox", "parbox"):
        matn = _ichini_ol(matn, buyruq)
    for buyruq in TASHLANADI:
        matn = re.sub(r"\\" + buyruq + r"\s*\{[^{}]*\}", " ", matn)
    for buyruq in BOSH_BUYRUQLAR:
        matn = re.sub(r"\\" + buyruq + r"(?![A-Za-z])", " ", matn)
    # Ketma-ket bo'sh joylar bitta bo'ladi, lekin qator tuzilmasi qoladi.
    matn = re.sub(r"[ \t]{2,}", " ", matn)
    return matn.strip()
