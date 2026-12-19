# -*- coding: utf-8 -*-
"""Bankdan BOTGA chiqish darvozasi — har fan bo'yicha, sababi bilan.

Nega kerak. `tools/qbank/bank_to_bot.py` ko'prigining filtri JIM ishlaydi: u
faqat o'ziga mos qatorlarni oladi va nima uchun qolganini aytmaydi.
Natijada 2026-08-22 da quyidagi holat SEZILMAY qolgan edi:

    fizika:  bankda 13 839, botga tayyor 10 761, BOTDA atigi 29

Ya'ni o'n ming tekshirilgan savol bankda yotgan, foydalanuvchi esa 29 ta
savolni aylantirib yurgan. Hech bir darvoza buni ko'rsatmasdi, chunki
darvozalar bank ICHIDAGI butunlikni tekshiradi — bank bilan bot orasidagi
bo'shliqni emas.

Bu darvoza aynan o'sha bo'shliqni o'lchaydi va HAR savolni bir sababga
biriktiradi. Sabablar yig'indisi jami bilan teng bo'lishi shart — aks
holda darvozaning o'zi sinadi (`--qatiy`).

    python tools/qbank/bot_darvoza.py            # hisobot
    python tools/qbank/bot_darvoza.py --qatiy    # tayyor-lekin-ko'chirilmagan
                                                 # bo'lsa exit 1

`--qatiy` CI/relizdan oldin ishlatiladi: botga chiqishi kerak bo'lgan
savol chiqmay qolgan bo'lsa reliz to'xtaydi.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Sabablar TARTIBI muhim: har savol BIRINCHI mos kelgan sababga
# biriktiriladi, shuning uchun ro'yxat `bank_to_bot.nomzodlar()` dagi
# shartlar tartibini takrorlaydi. Tartib buzilsa hisobot chalkashadi
# (masalan chizmali VA variantsiz savol ikki marta sanaladi).
#
# (kalit, izoh, SQL sharti) — shart TRUE bo'lsa savol botga CHIQMAYDI.
SABABLAR: list[tuple[str, str, str]] = [
    ("qc_otmagan", "QC dan o'tmagan (status yoki uch bayroqdan biri)",
     "NOT (q.status = 'qc_passed' AND q.qc_visual = 'pass'"
     " AND q.qc_answer = 'pass' AND q.qc_classify = 'pass')"),
    ("mavzusiz", "mavzuga biriktirilmagan",
     "q.topic_id IS NULL"),
    ("usul_ziddiyat", "usul turi savol mavzusiga tegishli emas",
     "q.method_type_id IS NOT NULL AND NOT EXISTS ("
     " SELECT 1 FROM method_types mt WHERE mt.id = q.method_type_id"
     " AND mt.topic_id = q.topic_id)"),
    ("chizmali", "chizma/rasm talab qiladi (tests jadvali rasmni bermaydi)",
     "q.figure_kind IS NOT NULL AND q.figure_kind NOT IN ('', 'none')"),
    # `figure_kind` YOLG'IZ yetarli emas. `bank_to_bot` savolning O'Z
    # MATNIDA rasmga murojaat qidiradi (`CHIZMAGA_TAYANADI`) va topsa
    # ko'chirmaydi — `figure_kind='none'` bo'lsa ham. Bu shart shu
    # yerda yo'q edi va ikki vosita bir-biriga ZID javob berardi:
    # darvoza «157 fizika savoli botga chiqishi kerak» der, ko'chiruvchi
    # esa ularni to'g'ri rad etardi. Buyruqni bajargan odam hech narsa
    # o'zgarmaganini ko'rardi va darvoza abadiy shikoyat qilaverardi
    # (2026-08-26 da topildi).
    #
    # Matematika (1, 3) ATAYLAB chetda — `bank_to_bot` da ham shunday:
    # muzlatilgan korpusdagi chizmali savollar botda QOLADI.
    ("matnda_chizma", "matnida chizmaga murojaat bor (bot rasm bermaydi)",
     "t.subject_id NOT IN (1, 3) AND ("
     + " OR ".join(
         "COALESCE(q.stem_text,'') || ' ' || COALESCE(q.options_json,'')"
         " LIKE '%%%s%%'" % o
         for o in ("rasm", "rasim", "grafik", "grafig", "chizma",
                   "sxema", "diagramma", "surat"))
     + ")"),
    ("ochiq_javob", "ochiq javobli — botda javob matnini tekshirish oqimi yo'q",
     "COALESCE(q.answer_kind, 'mcq') <> 'mcq'"),
    ("variantsiz", "variantlar yo'q (options_json bo'sh)",
     "q.options_json IS NULL OR q.options_json IN ('', '{}')"),
    ("kalitsiz", "javob kaliti yo'q",
     "q.answer_key IS NULL OR q.answer_key = ''"),
]

TAYYOR = " AND ".join("NOT (%s)" % s for _, _, s in SABABLAR)


def kochirilgan_idlar(db: sqlite3.Connection) -> None:
    """`tests.source = 'bank:<id>'` ni bir marta ajratib vaqtinchalik
    jadvalga yozadi.

    Nega. To'g'ridan-to'g'ri `EXISTS (SELECT 1 FROM tests x WHERE
    x.source = 'bank:' || q.id)` yozilsa `tests.source` ustunida indeks
    yo'qligi sababli har bank qatori uchun 18 740 qator skanlanadi —
    34 000 x 18 740 solishtiruv, darvoza daqiqalab ishlaydi. Bir martalik
    ajratish 18 740 qatorni bir marta o'qiydi.
    """
    db.execute("CREATE TEMP TABLE kochgan (bank_id INTEGER PRIMARY KEY)")
    db.execute(
        "INSERT OR IGNORE INTO kochgan (bank_id)"
        " SELECT CAST(SUBSTR(source, 6) AS INTEGER) FROM tests"
        " WHERE source LIKE 'bank:%'")


def hisobot(db: sqlite3.Connection) -> list[dict]:
    kochirilgan_idlar(db)
    fanlar = db.execute(
        "SELECT id, code, name_uz_lat FROM subjects ORDER BY \"order\"").fetchall()
    natija = []
    for sid, kod, nom in fanlar:
        jami = db.execute(
            "SELECT COUNT(*) FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id"
            " WHERE t.subject_id = ?", (sid,)).fetchone()[0]
        if not jami:
            continue

        botda = db.execute(
            "SELECT COUNT(*) FROM tests x JOIN topics t ON t.id = x.topic_id"
            " WHERE t.subject_id = ?", (sid,)).fetchone()[0]

        # Har savol BIRINCHI mos sababga tushadi: `oldingi` shartlar inkor
        # qilinadi, shunda sanoq bir-birining ustiga chiqmaydi.
        chetda = {}
        oldingi: list[str] = []
        for kalit, _, shart in SABABLAR:
            band = "".join(" AND NOT (%s)" % s for s in oldingi)
            n = db.execute(
                "SELECT COUNT(*) FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id"
                " WHERE t.subject_id = ? AND (%s)%s" % (shart, band), (sid,)).fetchone()[0]
            chetda[kalit] = n
            oldingi.append(shart)

        tayyor = db.execute(
            "SELECT COUNT(*) FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id"
            " WHERE t.subject_id = ? AND %s" % TAYYOR, (sid,)).fetchone()[0]

        kochirilgan = db.execute(
            "SELECT COUNT(*) FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id"
            " WHERE t.subject_id = ? AND %s AND q.id IN (SELECT bank_id FROM kochgan)"
            % TAYYOR, (sid,)).fetchone()[0]

        natija.append({
            "id": sid, "kod": kod, "nom": nom, "jami": jami, "botda": botda,
            "tayyor": tayyor, "kochirilgan": kochirilgan,
            "kutmoqda": tayyor - kochirilgan, "chetda": chetda,
        })
    return natija


def chop(natija: list[dict]) -> None:
    print("%-14s %8s %8s %9s %10s" % ("FAN", "BANKDA", "TAYYOR", "KO'CHGAN", "KUTMOQDA"))
    print("-" * 54)
    for r in natija:
        print("%-14s %8d %8d %9d %10d"
              % (r["kod"], r["jami"], r["tayyor"], r["kochirilgan"], r["kutmoqda"]))

    for r in natija:
        print("\n%s — chetda qolganlar:" % r["nom"])
        jami_chet = 0
        for kalit, izoh, _ in SABABLAR:
            n = r["chetda"][kalit]
            jami_chet += n
            if n:
                print("   %-14s %6d   %s" % (kalit, n, izoh))
        # Butunlik: tayyor + chetda = jami. Teng bo'lmasa sabablar
        # ro'yxati savollarning bir qismini qamramagan degani.
        if jami_chet + r["tayyor"] != r["jami"]:
            print("   XATO: %d + %d != %d — sabablar ro'yxati to'liq emas"
                  % (jami_chet, r["tayyor"], r["jami"]))


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--qatiy", action="store_true",
                   help="tayyor-lekin-ko'chirilmagan savol bo'lsa exit 1")
    a = p.parse_args()

    db = sqlite3.connect(BAZA)
    natija = hisobot(db)
    chop(natija)

    xato = False
    for r in natija:
        if r["tayyor"] + sum(r["chetda"].values()) != r["jami"]:
            print("\nDARVOZA SINDI: %s — sanoq jamiga teng emas" % r["kod"])
            xato = True

    kutayotgan = [r for r in natija if r["kutmoqda"] > 0]
    if kutayotgan:
        print("\nDIQQAT — botga chiqishi kerak, lekin chiqmagan:")
        for r in kutayotgan:
            print("   %-14s %6d savol   ->  python tools/qbank/bank_to_bot.py --yoz --fan %d"
                  % (r["kod"], r["kutmoqda"], r["id"]))
        if a.qatiy:
            xato = True
    else:
        print("\nBankdagi barcha tayyor savollar botda.")

    db.close()
    return 1 if xato else 0


if __name__ == "__main__":
    sys.exit(main())
