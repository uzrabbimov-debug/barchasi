# -*- coding: utf-8 -*-
"""Darslikdan chiqarilgan tarix savollarida to'g'ri javobni A dan ko'chirish.

NEGA. 05.09.2026 da o'lchandi: `source_kind='darslik'` bo'lgan 49 ta tarix
savolining 49 tasida ham `answer_key='A'`. Savollarni chiqarishda to'g'ri
javob birinchi variant qilib yozilgan, qolgan uchtasi keyin qo'shilgan —
ya'ni tartib tasodifiy emas. 289-mavzuda (1.1 Qadimgi Sharq) 17 ta testdan
13 tasi shu sababdan A ga tushardi.

Bu o'quvchi uchun test emas: bilmagan savolida ham A ni bossa to'g'ri
chiqadi va bilim darajasi ham, adaptiv qiyinlik ham yolg'on o'lchanadi.

NIMA QILINADI. Variantlar MATNI o'rin almashtiriladi, savolning o'zi
tegilmaydi. Aralashtirish `random.Random(savol_id)` bilan — lokal bilan serverda bir
xil natija chiqadi.

IKKI MARTA ARALASHTIRMASLIK. Bir marta aralashtirilgan savolni yana
aralashtirish ZARARLI: 05.09.2026 da aynan shu bo'ldi va yaxshi taqsimot
(A=9 B=10 C=16 D=14) yana A ga qiyshaydi (A=22 B=9 C=12 D=6) — o'rin
almashtirish tasodifiy, lekin ikkinchi qatlam birinchisining foydasini
yo'qqa chiqaradi. Shuning uchun bajarilgan savol id lari
`data/darslik_variant_aralashtirildi.json` da saqlanadi va ular
qayta tegilmaydi.

Uch joy birga yangilanadi, aks holda ular bir-biriga zid bo'lib qoladi:
  * `question_bank_v2.options_json` + `answer_key` — bankning o'zi;
  * `question_bank_v2.latex_body` — rasm qayta chizilsa shu matndan chiziladi;
  * `tests.options` + `correct_option_id` — bot kartani AYNAN shundan chizadi.

Ishlatilishi:
    python -m migrations.darslik_variantlarini_aralashtir            # ko'rish
    python -m migrations.darslik_variantlarini_aralashtir --yoz
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
BAZA = ILDIZ / "data" / "ai_ustoz.db"
# Bajarilgan savol id lari — ikki marta aralashtirmaslik uchun.
BAJARILGAN = ILDIZ / "data" / "darslik_variant_aralashtirildi.json"

HARFLAR = ["A", "B", "C", "D", "E", "F"]

# `latex_body` dagi variantlar jadvali: `\par\medskip` dan oxirigacha.
# Savol matni undan oldin turadi va tegilmaydi.
JADVAL = re.compile(r"\\par\\medskip.*\Z", re.S)


def _jadval(variantlar: dict[str, str]) -> str:
    """Variantlarni ikki ustunli LaTeX jadvaliga qaytarish.

    Shakl bank chiqarувchisi yozgani bilan bir xil — faqat matnlar boshqa
    o'rinda turadi.
    """
    harflar = [h for h in HARFLAR if h in variantlar]
    qatorlar = []
    for i in range(0, len(harflar), 2):
        juft = harflar[i:i + 2]
        qator = " & ".join(f"{h}) {variantlar[h]}" for h in juft)
        qatorlar.append(qator)
    ichi = " \\\\[1.6ex]\n".join(qatorlar)
    return (
        "\\par\\medskip\n"
        "\\noindent\\begin{tabular}"
        "{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
        f"{ichi}\n"
        "\\end{tabular}"
    )


def aralashtir(variantlar: dict[str, str], kalit: str,
               urugh: int) -> tuple[dict[str, str], str]:
    """Variant matnlarini o'rin almashtirib, yangi kalitni qaytarish."""
    harflar = [h for h in HARFLAR if h in variantlar]
    matnlar = [variantlar[h] for h in harflar]
    togri = variantlar[kalit]

    random.Random(urugh).shuffle(matnlar)
    yangi = dict(zip(harflar, matnlar))
    # Bir xil matnli ikki variant bo'lsa `index` birinchisini beradi —
    # savol baribir buzuq, lekin kalit hech bo'lmasa to'g'ri matnga tegadi.
    yangi_kalit = harflar[matnlar.index(togri)]
    return yangi, yangi_kalit


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true", help="bazaga yozish")
    args = p.parse_args()

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row
    c = db.cursor()

    savollar = c.execute(
        "SELECT id, answer_key, options_json, latex_body "
        "FROM question_bank_v2 WHERE source_kind='darslik' "
        "AND options_json IS NOT NULL AND answer_key IS NOT NULL"
    ).fetchall()

    bajarilgan = set()
    if BAJARILGAN.exists():
        bajarilgan = set(json.loads(BAJARILGAN.read_text(encoding="utf-8")))

    ozgardi = tegilmadi = testlar = otkazildi = 0
    taqsimot: dict[str, int] = {}

    for s in savollar:
        if s["id"] in bajarilgan:
            otkazildi += 1
            continue
        eski = json.loads(s["options_json"])
        if s["answer_key"] not in eski:
            tegilmadi += 1
            continue

        yangi, kalit = aralashtir(eski, s["answer_key"], s["id"])
        taqsimot[kalit] = taqsimot.get(kalit, 0) + 1
        if yangi == eski:
            tegilmadi += 1
            continue
        ozgardi += 1
        bajarilgan.add(s["id"])

        # `lambda` — o'rin bosuvchi LaTeX bo'lgani uchun: oddiy satrda `\p`
        # kabi ketma-ketliklarni `re` almashtirish belgisi deb o'qiydi.
        matn = JADVAL.sub(lambda _m: _jadval(yangi), s["latex_body"])
        if args.yoz:
            c.execute(
                "UPDATE question_bank_v2 SET options_json=?, answer_key=?, "
                "latex_body=? WHERE id=?",
                (json.dumps(yangi, ensure_ascii=False), kalit, matn, s["id"]))

        # Botdagi nusxa. `tests.source` = 'bank:<id>' — `bank_to_bot.py`
        # shu bog'lanishni ishlatadi.
        variantlar = [{"id": h, "text": yangi[h]} for h in yangi]
        qator = c.execute("SELECT id FROM tests WHERE source=?",
                          (f"bank:{s['id']}",)).fetchone()
        if qator is not None:
            testlar += 1
            if args.yoz:
                c.execute(
                    "UPDATE tests SET options=?, correct_option_id=? WHERE id=?",
                    (json.dumps(variantlar, ensure_ascii=False), kalit,
                     qator["id"]))

    if args.yoz:
        db.commit()
        BAJARILGAN.write_text(json.dumps(sorted(bajarilgan)), encoding="utf-8")
    db.close()

    print(f"Savol: {len(savollar)}, aralashtirildi: {ozgardi}, "
          f"tegilmadi: {tegilmadi}, avval bajarilgan: {otkazildi}, "
          f"botdagi test: {testlar}")
    print("Yangi kalit taqsimoti:",
          ", ".join(f"{h}={taqsimot.get(h, 0)}" for h in HARFLAR
                    if taqsimot.get(h)))
    if not args.yoz:
        print("(ko'rish rejimi — bazaga yozilmadi; --yoz bering)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
