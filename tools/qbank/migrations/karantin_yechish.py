# -*- coding: utf-8 -*-
"""Tasdiqlangan usulga bog'langan savollarni karantindan chiqaradi.

NUQSON (2026-08-19): 1161 ta fizika savoli `needs_human` bo'lib turardi,
`needs_human_reason` esa BO'SH edi — ya'ni savol muomaladan chiqqan,
lekin nima qilish kerakligi hech qayerda yozilmagan.

Haqiqiy sabab `qc_classify = 'fail'` bayrog'ida yashiringan edi: bu
savollar uchun YANGI usul taklif qilingan va ular karantinda kutgan.
Takliflar allaqachon TASDIQLANGAN (`method_type_proposals.status =
'merged'`), usullar `method_types` ga qo'shilgan, savollarning
`method_type_id` si taklifning `merged_into` si bilan aynan mos —
ya'ni ish bajarilgan, faqat savollar chiqarilmay qolib ketgan.

`usul_karantin._usulni_yechish()` aynan shu ishni qiladi, lekin u
`birlashtir`/`mavjudga` buyruqlari ichidan chaqiriladi. Bu savollar
uchun u ishlamagan (taklif eskiroq kod yo'li bilan `merged` qilingan
ko'rinadi). Migratsiya SHU FUNKSIYANING mantig'ini takrorlaydi —
yangi qoida O'YLAB TOPMAYDI.

Natija:
  * `qc_classify` -> 'pass', `classify_level` -> 'method'
  * `needs_human_reason` dan `usul_yoq` olib tashlanadi
  * sabab bo'sh VA `qc_visual`/`qc_answer` toza bo'lsa -> `qc_passed`
  * visual yoki answer buzuq bo'lsa savol `needs_human` bo'lib QOLADI,
    lekin endi sababi YOZILADI (ilgari bo'sh edi — asosiy nuqson shu)

    python tools/qbank/migrations/karantin_yechish.py --sinov   # o'zgartirmaydi
    python tools/qbank/migrations/karantin_yechish.py
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BAZA = Path(__file__).resolve().parents[3] / "data" / "ai_ustoz.db"
PARTIYA = 100

TANLASH = """
    SELECT q.id, q.qc_visual, q.qc_answer,
           COALESCE(q.needs_human_reason,'') sabab
      FROM question_bank_v2 q
      JOIN method_type_proposals p ON p.id = q.method_proposal_id
     WHERE q.subject_id = 4
       AND q.qc_classify = 'fail'
       AND p.status = 'merged'
       AND p.merged_into IS NOT NULL
       AND q.method_type_id = p.merged_into
"""


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--sinov", action="store_true",
                   help="hech narsa yozmaydi, faqat hisobot")
    a = a.parse_args()

    con = sqlite3.connect(BAZA)
    con.execute("PRAGMA busy_timeout=120000")
    con.row_factory = sqlite3.Row

    matem_oldin = con.execute(
        "SELECT COUNT(*) FROM question_bank_v2 WHERE subject_id IN (1,3)"
    ).fetchone()[0]
    jami_oldin = con.execute(
        "SELECT COUNT(*) FROM question_bank_v2").fetchone()[0]

    # Id ro'yxatini QOTIRAMIZ — boshqa agentlar ayni paytda yozayotgan
    # bo'lishi mumkin.
    ishlar = [(r["id"], r["qc_visual"], r["qc_answer"], r["sabab"])
              for r in con.execute(TANLASH)]
    chiqadi = [i for i, v, j, s in ishlar
               if v == "pass" and j == "pass" and s.strip(" ;") == ""]
    qoladi = [(i, v, j) for i, v, j, s in ishlar if i not in set(chiqadi)]

    print("karantindagi savol      :", len(ishlar))
    print("  qc_passed ga chiqadi  :", len(chiqadi))
    print("  needs_human qoladi    :", len(qoladi))
    if a.sinov:
        print("\n--sinov: hech narsa yozilmadi.")
        return 0

    yozildi = 0
    for b in range(0, len(ishlar), PARTIYA):
        bolak = [x[0] for x in ishlar[b:b + PARTIYA]]
        qm = ",".join("?" * len(bolak))
        # 1) Karantin bayrog'ini ochamiz.
        con.execute(
            f"""UPDATE question_bank_v2
                   SET qc_classify = 'pass', classify_level = 'method',
                       needs_human_reason = NULLIF(TRIM(REPLACE(
                           REPLACE(COALESCE(needs_human_reason,''),
                                   'usul_yoq', ''), '; ;', ';')), '')
                 WHERE id IN ({qm})""", bolak)
        # 2) Boshqa nuqsoni yo'qlarini muomalaga qaytaramiz.
        con.execute(
            f"""UPDATE question_bank_v2
                   SET status = 'qc_passed'
                 WHERE id IN ({qm}) AND status = 'needs_human'
                   AND (needs_human_reason IS NULL
                        OR TRIM(needs_human_reason) IN ('', ';'))
                   AND qc_visual = 'pass' AND qc_answer = 'pass'""", bolak)
        # 3) Qolganlarining sababini YOZAMIZ — bo'sh qoldirmaymiz.
        con.execute(
            f"""UPDATE question_bank_v2
                   SET needs_human_reason =
                       CASE WHEN qc_visual <> 'pass' AND qc_answer <> 'pass'
                                 THEN 'qc_visual va qc_answer o''tmadi'
                            WHEN qc_visual <> 'pass' THEN 'qc_visual o''tmadi'
                            ELSE 'qc_answer o''tmadi' END
                 WHERE id IN ({qm}) AND status = 'needs_human'
                   AND (needs_human_reason IS NULL
                        OR TRIM(needs_human_reason) IN ('', ';'))""", bolak)
        con.commit()                    # har partiyada qulfni bo'shatamiz
        yozildi += len(bolak)
        print("  ishlandi:", yozildi)

    qolgan = con.execute(
        "SELECT COUNT(*) FROM question_bank_v2 WHERE subject_id=4"
        " AND status <> 'qc_passed'"
        " AND (needs_human_reason IS NULL OR TRIM(needs_human_reason) IN ('',';'))"
    ).fetchone()[0]
    matem_keyin = con.execute(
        "SELECT COUNT(*) FROM question_bank_v2 WHERE subject_id IN (1,3)"
    ).fetchone()[0]
    jami_keyin = con.execute(
        "SELECT COUNT(*) FROM question_bank_v2").fetchone()[0]
    con.close()

    print("\nsababsiz needs_human qoldi :", qolgan)
    print("matematika : %d -> %d" % (matem_oldin, matem_keyin))
    print("jami       : %d -> %d" % (jami_oldin, jami_keyin))
    if matem_keyin != matem_oldin or jami_keyin != jami_oldin:
        print("OGOHLANTIRISH: sonlar o'zgardi!")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
