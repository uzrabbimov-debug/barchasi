# -*- coding: utf-8 -*-
"""Innova 29-bo'lim 4-savoliga tushib qolgan chizmani qaytaradi.

Savol (bank id 35749) manbada RASM bilan berilgan: uchta sisternada
suv sathi har xil qiyalikda turadi va o'quvchi shu shakldan mashinaning
tezlanuvchan / sekinlanuvchan / tekis harakatlanishini aniqlaydi.

Ko'chirishda rasm tushib qolgan, uning o'rniga suv sathi SO'Z bilan
tasvirlangan. Bu savolni buzadi: masalaning butun mohiyati shaklni
KO'RIB xulosa chiqarishda, matndan o'qishda emas. Matn bilan berilsa
savol «o'qib tushun» mashqiga aylanadi va tekshirmoqchi bo'lgan
ko'nikma yo'qoladi.

Chizma TikZ da quriladi, rasm fayli emas: o'zbek yozuvi va formulalar
vektor grafikada aniq chiqadi, hujjat istalgan o'lchamda toza qoladi.

Suv sathi qoidasi (kabina o'ngda, harakat o'ngga):
  * tezlanuvchan   -- suv ORQAGA siljiydi, orqa (chap) devorda balandroq;
  * sekinlanuvchan -- suv OLDINGA siljiydi, old (o'ng) devorda balandroq;
  * tekis          -- sath gorizontal.

    venv/Scripts/python.exe migrations/innova29_sistern_chizma.py --quruq
    venv/Scripts/python.exe migrations/innova29_sistern_chizma.py
"""
from __future__ import annotations

import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"
SAVOL = 35749

# (raqam, chap devordagi suv balandligi, o'ng devordagi)
# Sisterna ichki bo'shlig'i: y = 4.9 dan 15.2 gacha.
MASHINALAR = [(1, 12.2, 8.4), (2, 8.4, 12.2), (3, 10.3, 10.3)]

SISTERNA = r"""\begin{scope}[shift={(%(dx)d,0)}]
  \fill[blue!18] (1.6,4.9) -- (22.4,4.9) -- (22.4,%(ong).1f)
        -- (1.6,%(chap).1f) -- cycle;
  \draw[blue!60, line width=0.5pt] (1.6,%(chap).1f) -- (22.4,%(ong).1f);
  \draw[black, line width=0.6pt] (1.4,4.7) rectangle (22.6,15.2);
  \draw[black, line width=0.6pt] (22.6,4.7) -- (29.6,4.7) -- (29.6,11.4)
        -- (25.4,11.4) -- (22.6,13.6) -- cycle;
  \draw[black, line width=0.4pt] (23.7,8.6) rectangle (26.4,11.0);
  \fill[black] (6.2,2.4) circle (2.3mm);
  \fill[black] (17.4,2.4) circle (2.3mm);
  \fill[black] (26.6,2.4) circle (2.3mm);
  \fill[white] (6.2,2.4) circle (0.9mm);
  \fill[white] (17.4,2.4) circle (0.9mm);
  \fill[white] (26.6,2.4) circle (0.9mm);
  \node[font=\small] at (15.5,-3.0) {%(raqam)d};
\end{scope}"""

# Yo'l chizig'i va harakat yo'nalishi. Yo'nalish SHART: «old devor»
# qaysi tomon ekani faqat shundan bilinadi.
YOL = r"""  \draw[gray, line width=0.5pt] (-1,0.2) -- (101,0.2);
  \draw[-{Latex[length=2.4mm]}, black, line width=0.7pt]
        (36,19.2) -- (54,19.2);
  \node[font=\small, anchor=south] at (45,19.8) {harakat};"""

MATN = ("Uchta avtomashina shaffof sisternada suv tashimoqda; uchalasi ham "
        "gorizontal yo'lda to'g'ri chiziqli traektoriya bo'yicha, kabina "
        "tomonga (o'ngga) harakatlanadi. Suvning rasmda ko'rsatilgan "
        "shakliga qarab, avtomashinalarning qanday harakatlanishini "
        "aniqlang.")


def chizma() -> str:
    qismlar = [SISTERNA % {"dx": i * 36, "raqam": n, "chap": chap, "ong": ong}
               for i, (n, chap, ong) in enumerate(MASHINALAR)]
    return ("\\shakl{\\begin{tikzpicture}[x=1mm, y=1mm]\n"
            + "\n".join(qismlar) + "\n" + YOL + "\n\\end{tikzpicture}}")


def main() -> int:
    quruq = "--quruq" in sys.argv
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    r = db.execute("SELECT latex_body, figure_kind FROM question_bank_v2 "
                   "WHERE id=?", (SAVOL,)).fetchone()
    if r is None:
        print(f"{SAVOL}: savol topilmadi")
        return 1
    tana = r["latex_body"] or ""
    if "tikzpicture" in tana:
        print("chizma allaqachon bor -- o'zgarish yo'q")
        return 0
    yangi = MATN + "\n" + chizma() + "\n" + tana[tana.index("\\par\\medskip"):]
    print(yangi[:600])
    print("...")
    if quruq:
        print("\nquruq -- bazaga yozilmadi")
        return 0
    zaxira = BAZA.with_name(f"ai_ustoz.{datetime.now():%Y%m%d_%H%M%S}.zaxira.db")
    shutil.copy2(BAZA, zaxira)
    print("\nzaxira:", zaxira.name)
    db.execute("UPDATE question_bank_v2 SET latex_body=?, stem_text=?, "
               "figure_kind='tikz' WHERE id=?", (yangi, MATN, SAVOL))
    db.commit()
    print("chizma qo'shildi")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
