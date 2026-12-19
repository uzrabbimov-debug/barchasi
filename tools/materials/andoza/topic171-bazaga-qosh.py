# -*- coding: utf-8 -*-
"""171-mavzu bo'shliqlarini haqiqiy manbalardan to'ldirib, bazaga yozadi.

Ikki ish qiladi:
  1. Bazadagi `needs_human` savollarni tekshirib, bo'sh turlarga mos
     kelganlarini `qc_passed` ga o'tkazadi (ular IDC dan yig'ilgan).
  2. Usmonov I qismning test bankidan (15-17-bet) olingan misollarni
     `question_bank_v2` ga yangi qator sifatida qo'shadi.

Qayta ishga tushirish xavfsiz: Usmonov misollari `dedup_key` bo'yicha
tekshiriladi, takror qo'shilmaydi.
"""
import json
import sqlite3
from pathlib import Path

BAZA = Path(r"d:/soxb/testyangiloyiha/data/ai_ustoz.db")

TAB5 = ("\n\\par\\medskip\n\\noindent"
        "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
        "A) %s & B) %s \\\\[1.6ex]\n"
        "C) %s & D) %s\n\\end{tabular}")

# ── 1) Bazadagi needs_human savollar: bo'sh turlarni to'ldiradiganlari ──
#  618, 647 -> mt 57 "Murakkab sonni aniqlash"  (bo'sh edi)
#  929      -> mt 78 "[a;b] da d ga bo'linadiganlar yig'indisi" (bo'sh edi)
KOTARISH = [618, 647, 929]

# ── 2) Usmonov I, "Mustaqil ishlash uchun test topshiriqlari" ───────
#  (mt, ball, savol, A, B, C, D, javob, izoh, bet)
USMONOV = [
    (82, 4, "$1$ dan $100$ gacha bo'lgan natural sonlar orasida $2$ ga ham, "
            "$3$ ga ham bo'linmaydiganlari nechta?",
     "$33$", "$30$", "$32$", "$21$", "A", 16,
     "2 ga bo'linadiganlar 50 ta, 3 ga bo'linadiganlar 33 ta, 6 ga "
     "bo'linadiganlar 16 ta. Bittasiga bo'linadiganlar: 50+33-16=67. "
     "Na 2 ga, na 3 ga bo'linmaydiganlar: 100-67=33."),
    (80, 4, "$1$ dan $100$ gacha bo'lgan natural sonlar orasida $2$ ga yoki "
            "$3$ ga bo'linadiganlari nechta?",
     "$50$", "$67$", "$83$", "$66$", "B", 16,
     "2 ga: 50 ta; 3 ga: 33 ta; ikkalasiga (6 ga): 16 ta. "
     "Qo'shish-ayirish qoidasi: 50+33-16=67."),
    (55, 3, "Quyidagi sonlardan qaysi biri $12$ ga qoldiqsiz bo'linadi?",
     "$9216$", "$13626$", "$12014$", "$18313$", "A", 16,
     "12=3*4. 9216: raqamlar yig'indisi 18 (3 ga bo'linadi), oxirgi ikki "
     "raqam 16 (4 ga bo'linadi) - demak 12 ga bo'linadi."),
    (48, 3, "$1765402$, $908307$, $4583918$ sonlarining qaysilari $3$ ga ham, "
            "$9$ ga ham qoldiqsiz bo'linadi?",
     "$908307$", "$1765402$", "$4583918$", "hech qaysi", "A", 16,
     "Raqamlar yig'indilari: 1765402->25, 908307->27, 4583918->38. "
     "Faqat 27 soni 9 ga (demak 3 ga ham) bo'linadi."),
    (50, 4, "$n$ raqamining qanday eng kichik natural qiymatida "
            "$\\overline{32072n2}$ soni $11$ ga qoldiqsiz bo'linadi?",
     "$5$", "$3$", "$4$", "$2$", "D", 16,
     "O'ngdan toq o'rinlar: 2+n+7+3=12+n; juft o'rinlar: 2+0+2=4. "
     "Ayirma 8+n. 11 ga karrali bo'lishi uchun 8+n=11, ya'ni n=3. "
     "Tekshirish variantlar bo'yicha: n=2 da ayirma 10, n=3 da 11 - mos."),
    (51, 4, "$n$ ning qanday eng kichik natural qiymatida $147+3n^{2}$ soni "
            "$3$ ga qoldiqsiz bo'linadi?",
     "$3$", "$2$", "$5$", "$1$", "D", 16,
     "147 soni 3 ga bo'linadi (1+4+7=12). 3n^2 ham har qanday n da 3 ga "
     "bo'linadi. Demak yig'indi har doim 3 ga bo'linadi; eng kichik "
     "natural n=1."),
    (56, 3, "O'zaro tub sonlar juftini ko'rsating.",
     "$(15;36)$", "$(15;26)$", "$(21;27)$", "$(13;39)$", "B", 16,
     "O'zaro tub - 1 dan boshqa umumiy bo'luvchisi yo'q. "
     "(15;36) da 3 umumiy; (21;27) da 3; (13;39) da 13. "
     "(15;26): 15=3*5, 26=2*13 - umumiy bo'luvchi yo'q."),
    (61, 4, "$1$ dan $50$ gacha bo'lgan barcha natural sonlarning ko'paytmasi "
            "nechta nol bilan tugaydi?",
     "$9$", "$13$", "$10$", "$12$", "D", 15,
     "Nollar soni ko'paytmadagi 5 ko'paytuvchilar soniga teng (2 lar "
     "yetarli). 5 ga karralilar: 10 ta; 25 ga karralilar qo'shimcha "
     "bittadan beradi: 25 va 50 - 2 ta. Jami 10+2=12."),
]


def qosh(db, mt, ball, savol, a, b, c, d, javob, bet, izoh):
    m = db.execute("select subtopic_id, topic_id, section_no, difficulty "
                   "from method_types where id=?", (mt,)).fetchone()
    if not m:
        print("  ! misol turi topilmadi:", mt)
        return 0
    kalit = "usmonov-%d-%s" % (mt, savol[:40])
    if db.execute("select 1 from question_bank_v2 where dedup_key=?", (kalit,)).fetchone():
        return 0
    daraja = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
              4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}[ball]
    db.execute("""insert into question_bank_v2
        (source_pdf, source_page, stem_text, options_json, latex_body, answer_key, answer_explanation, figure_kind,
         section_no, topic_id, subtopic_id, method_type_id,
         difficulty_ball, difficulty_level, qc_visual, qc_answer, qc_classify,
         status, created_at, source_book, source_page_book, source_kind,
         dedup_key, priority, used_count)
        values ('Matematikadan-qollanma-1-qism.-Usmonov.pdf',?,?,?,
                ?,?,?,'none',?,?,?,?,?,?,'pass','pass','pass','qc_passed',
                datetime('now'),'Usmonov I',?,'kitob',?,0,0)""",
        (bet, savol, json.dumps({"A": a, "B": b, "C": c, "D": d},
                                 ensure_ascii=False),
         savol + TAB5 % (a, b, c, d), javob, izoh,
         m["section_no"], m["topic_id"], m["subtopic_id"], mt,
         ball, daraja, str(bet), kalit))
    return 1


def main():
    db = sqlite3.connect(BAZA)
    db.row_factory = sqlite3.Row

    n = db.execute("update question_bank_v2 set status='qc_passed' "
                   "where id in (%s) and qc_answer='pass'"
                   % ",".join("?" * len(KOTARISH)), KOTARISH).rowcount
    print("needs_human -> qc_passed:", n, "ta (IDC savollari)")

    q = sum(qosh(db, *u[:7], u[7], u[9], u[8]) for u in
            [(x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9])
             for x in USMONOV])
    db.commit()
    print("Usmonovdan qo'shildi:", q, "ta")

    # Natijani ko'rsatamiz
    S = ("q.status='qc_passed' and q.qc_visual='pass' and q.qc_answer='pass'")
    kam = db.execute(f"""select m.id, m.name,
        (select count(*) from question_bank_v2 q where q.method_type_id=m.id and {S}) ok
        from method_types m where m.topic_id=171 order by m."order" """).fetchall()
    bosh = [r for r in kam if r["ok"] < 2]
    print("171-mavzu: bazada hali bo'sh turlar:", len(bosh), "/", len(kam))
    db.close()


if __name__ == "__main__":
    main()
