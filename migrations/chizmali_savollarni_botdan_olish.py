# -*- coding: utf-8 -*-
"""Chizmaga tayangan savollarni BOTDAN olib tashlaydi (bankda qoladi).

Nuqson (2026-08-22). Bankdan botga ko'chirish `figure_kind='none'`
belgisiga tayanadi. Bu belgi ISHONCHSIZ: 11 942 ta ko'chirilgan fizika
savolidan 99 tasi matnida chizmaga murojaat qiladi —

    «Jism K nuqtadan tezlik bilan otildi (rasmga qarang)…»
    «Rasmda aylanayotgan disk ustida olingan ikkita nuqta…»

`tests` jadvalida rasm maydoni yo'q, ya'ni o'quvchi savolni ko'radi,
chizmani KO'RMAYDI va uni yechishning imkoni bo'lmaydi.

Savolning O'Z matni `figure_kind` dan ishonchliroq manba, shuning uchun
`bank_to_bot.CHIZMAGA_TAYANADI` endi shu matnga qaraydi. Bu skript esa
ilgari o'tib ketganlarini tozalaydi.

BANKDAN O'CHIRILMAYDI — savol o'z rasmi bilan birga saqlanib qoladi va
chizma qo'llab-quvvatlanganda qaytadan chiqariladi.

MATEMATIKA CHETLAB O'TILADI (foydalanuvchi qarori, 2026-08-22).
Birinchi ishga tushirishda 482 qator o'chgan edi, ulardan 301 tasi
matematika; ular zaxiradan qaytarildi. Matematika korpusi muzlatilgan —
unga faqat aniq ko'rsatma bilan tegiladi. Shuning uchun `--fan` majburiy
va matematika (1, 3) uchun qo'shimcha tasdiq talab qilinadi.

    python migrations/chizmali_savollarni_botdan_olish.py --fan 4
    python migrations/chizmali_savollarni_botdan_olish.py --fan 4 --yoz
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ILDIZ / "tools"))

from bank_to_bot import CHIZMAGA_TAYANADI  # noqa: E402

BAZA = ILDIZ / "data" / "ai_ustoz.db"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--fan", type=int, required=True,
                   help="subject_id (majburiy — butun bazaga tasodifan "
                        "qo'llanmasligi uchun)")
    p.add_argument("--matematikaga-ruxsat", action="store_true",
                   help="matematika (1, 3) uchun ochiq tasdiq")
    a = p.parse_args()

    if a.fan in (1, 3) and not a.matematikaga_ruxsat:
        print("TO'XTATILDI: matematika korpusi muzlatilgan.")
        print("Foydalanuvchi qarori (2026-08-22): chizmali savollar")
        print("matematikada BOTDA QOLADI. Chindan kerak bo'lsa:")
        print("   --fan %d --matematikaga-ruxsat" % a.fan)
        return 1

    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    sorov = ("SELECT t.id, t.question_text, t.options, t.source,"
             " tp.subject_id FROM tests t JOIN topics tp ON tp.id = t.topic_id")
    parametrlar: list = []
    if a.fan:
        sorov += " WHERE tp.subject_id = ?"
        parametrlar.append(a.fan)

    tegishli = []
    for r in db.execute(sorov, parametrlar):
        if CHIZMAGA_TAYANADI.search(r["question_text"] or "") or \
                CHIZMAGA_TAYANADI.search(r["options"] or ""):
            tegishli.append(r)

    fanlar: dict = {}
    for r in tegishli:
        fanlar[r["subject_id"]] = fanlar.get(r["subject_id"], 0) + 1
    print("Chizmaga tayangan savollar botda: %d" % len(tegishli))
    print("Fan bo'yicha:", fanlar)

    if not tegishli:
        return 0
    for r in tegishli[:5]:
        print("   id=%s [%s] %s"
              % (r["id"], r["source"], (r["question_text"] or "")[:80]))

    if not a.yoz:
        print("\nQURUQ YURISH — o'chirish uchun: --yoz")
        return 0

    # Faqat BANKDAN kelgan qatorlar o'chiriladi. Qo'lda yoki AI bilan
    # yaratilgan savolni o'chirish ma'lumot yo'qotish bo'lardi — ular
    # bankda nusxasi bo'lmasligi mumkin.
    bankdan = [r for r in tegishli if (r["source"] or "").startswith("bank:")]
    boshqa = len(tegishli) - len(bankdan)
    for r in bankdan:
        db.execute("DELETE FROM tests WHERE id=?", (r["id"],))
    db.commit()
    print("\nO'chirildi: %d (bankdan kelganlar)" % len(bankdan))
    if boshqa:
        print("TEGILMADI: %d ta savol bankdan kelmagan — qo'lda ko'rilsin"
              % boshqa)
    db.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
