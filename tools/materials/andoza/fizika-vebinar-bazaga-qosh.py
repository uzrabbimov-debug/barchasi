# -*- coding: utf-8 -*-
"""Fizika vebinari uchun 16 ta misol — bazaga qo'shadi.

8 mavzu x (1 oson + 1 qiyin). Har biri bazadagi usul turining
`sample_solved` namunasiga tayanadi, raqamlar o'zgartirilgan.
Javoblar qo'lda qayta hisoblab tekshirilgan.
"""
import json
import sqlite3
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\nC) %s & D) %s\n\\end{tabular}")
DARAJA = {1: "Juda oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}
QT = "Muallif - fizika vebinari"

# (method_type_id, ball, savol, A, B, C, D, javob)
M = [
 # ── KINEMATIKA ───────────────────────────────────────────────
 (2142, 2, r"Jism to'g'ri chiziq bo'ylab oldinga $80$ m, so'ng orqaga "
           r"$30$ m yurdi. Bosib o'tgan yo'li va ko'chish moduli qanday?",
  r"$110$ m; $50$ m", r"$110$ m; $110$ m", r"$50$ m; $110$ m",
  r"$50$ m; $50$ m", "A"),
 (2194, 4, r"Jism yo'lning birinchi yarmini $10$ m/s, ikkinchi yarmini "
           r"$15$ m/s tezlik bilan bosib o'tdi. O'rtacha tezligini toping.",
  r"$12$ m/s", r"$12{,}5$ m/s", r"$25$ m/s", r"$6$ m/s", "A"),

 # ── DINAMIKA ─────────────────────────────────────────────────
 (2315, 1, r"Massasi $5$ kg jismga $20$ N natijaviy kuch ta'sir etmoqda. "
           r"Jismning tezlanishini toping.",
  r"$4$ m/s$^{2}$", r"$100$ m/s$^{2}$", r"$0{,}25$ m/s$^{2}$",
  r"$25$ m/s$^{2}$", "A"),
 (2335, 4, r"Massasi $60$ kg odam massasi $140$ kg qayiqdan $2$ m/s$^{2}$ "
           r"tezlanish bilan sakradi. Qayiq qanday tezlanish oladi?",
  r"$\approx0{,}86$ m/s$^{2}$", r"$\approx4{,}67$ m/s$^{2}$",
  r"$2$ m/s$^{2}$", r"$\approx1{,}4$ m/s$^{2}$", "A"),

 # ── SAQLANISH QONUNLARI ──────────────────────────────────────
 (2431, 2, r"Massasi $3$ kg jism $8$ m/s tezlik bilan tinch turgan "
           r"massasi $5$ kg jismga urilib, ular birga harakatlandi. "
           r"Umumiy tezlikni toping.",
  r"$3$ m/s", r"$4{,}8$ m/s", r"$8$ m/s", r"$1{,}6$ m/s", "A"),
 (2469, 4, r"Massasi $2$ kg jism $37^\circ$ qiyalik bo'ylab $5$ m "
           r"tortildi ($\sin37^\circ=0{,}6$; $\cos37^\circ=0{,}8$), "
           r"ishqalanish koeffitsienti $\mu=0{,}1$, $g=10$ m/s$^{2}$. "
           r"Bajarilgan to'liq ishni toping.",
  r"$68$ J", r"$60$ J", r"$100$ J", r"$52$ J", "A"),

 # ── IDEAL GAZ ────────────────────────────────────────────────
 (2820, 1, r"O'zgarmas hajmda gaz $T_1=300$ K dan $T_2=450$ K gacha "
           r"isitildi. Boshlang'ich bosim $p_1=10^{5}$ Pa bo'lsa, "
           r"yangi bosimni toping.",
  r"$1{,}5\cdot10^{5}$ Pa", r"$0{,}67\cdot10^{5}$ Pa",
  r"$4{,}5\cdot10^{5}$ Pa", r"$10^{5}$ Pa", "A"),
 (2793, 4, r"Ko'l tubidan ($p_1=3\cdot10^{5}$ Pa, $T_1=280$ K) havo "
           r"pufagi sirtga ($p_2=10^{5}$ Pa, $T_2=300$ K) ko'tarildi. "
           r"Uning hajmi necha marta ortadi?",
  r"$\approx3{,}2$ marta", r"$3$ marta", r"$\approx2{,}8$ marta",
  r"$\approx1{,}07$ marta", "A"),

 # ── TERMODINAMIKA ────────────────────────────────────────────
 (2937, 1, r"Issiqlik dvigateli isitgichdan $1200$ J issiqlik oldi va "
           r"$300$ J foydali ish bajardi. Uning FIK ini toping.",
  r"$25\%$", r"$40\%$", r"$75\%$", r"$4\%$", "A"),
 (2915, 4, r"Izobarik jarayonda $1$ mol bir atomli gazga $500$ J "
           r"issiqlik berildi. Bajarilgan ish va ichki energiya "
           r"o'zgarishini toping.",
  r"$A=200$ J, $\Delta U=300$ J", r"$A=300$ J, $\Delta U=200$ J",
  r"$A=250$ J, $\Delta U=250$ J", r"$A=500$ J, $\Delta U=0$", "A"),

 # ── ELEKTROSTATIKA ───────────────────────────────────────────
 (3130, 2, r"Kondensatorga $8\cdot10^{-4}$ C zaryad berilganda uning "
           r"kuchlanishi $200$ V bo'ldi. Sig'imini toping.",
  r"$4$ $\mu$F", r"$0{,}16$ $\mu$F", r"$40$ $\mu$F", r"$2$ $\mu$F", "A"),
 (3112, 4, r"Elektron $200$ V potensiallar farqida tezlashdi. Uning "
           r"tezligini toping. ($m=9{,}1\cdot10^{-31}$ kg, "
           r"$e=1{,}6\cdot10^{-19}$ C)",
  r"$\approx8{,}4\cdot10^{6}$ m/s", r"$\approx4{,}2\cdot10^{6}$ m/s",
  r"$\approx7\cdot10^{13}$ m/s", r"$\approx8{,}4\cdot10^{3}$ m/s", "A"),

 # ── O'ZGARMAS TOK ────────────────────────────────────────────
 (3200, 2, r"EYK $\varepsilon=12$ V, tashqi qarshilik $R=5$ $\Omega$, "
           r"ichki qarshilik $r=1$ $\Omega$. Zanjirdagi tok kuchini "
           r"toping.",
  r"$2$ A", r"$2{,}4$ A", r"$12$ A", r"$1{,}7$ A", "A"),
 (3209, 5, r"Manbaga $R_1=4$ $\Omega$ ulanganda $I_1=1{,}2$ A, "
           r"$R_2=9$ $\Omega$ ulanganda $I_2=0{,}6$ A tok o'tdi. "
           r"EYK va ichki qarshilikni toping.",
  r"$\varepsilon=6$ V, $r=1$ $\Omega$",
  r"$\varepsilon=4{,}8$ V, $r=0$", r"$\varepsilon=6$ V, $r=2$ $\Omega$",
  r"$\varepsilon=5{,}4$ V, $r=1$ $\Omega$", "A"),

 # ── GEOMETRIK OPTIKA ─────────────────────────────────────────
 (3506, 2, r"Buyum yassi ko'zgudan $40$ sm oldida turibdi. Buyum bilan "
           r"uning tasviri orasidagi masofani toping.",
  r"$80$ sm", r"$40$ sm", r"$20$ sm", r"$160$ sm", "A"),
 (3582, 4, r"Buyum bilan ekran orasidagi masofa $L=90$ sm. Fokus "
           r"masofasi $F=20$ sm bo'lgan linza ekranda aniq tasvir "
           r"berishi uchun buyumdan qanday masofada turishi kerak?",
  r"$30$ sm yoki $60$ sm", r"$45$ sm", r"$20$ sm yoki $70$ sm",
  r"$18$ sm", "A"),
]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    n = yangilandi = 0
    for i, (mt, ball, savol, a, b, c, d, javob) in enumerate(M):
        m = db.execute("select subtopic_id, topic_id, section_no, name from "
                       "method_types where id=?", (mt,)).fetchone()
        if not m:
            raise SystemExit("usul turi topilmadi: %d" % mt)
        kalit = "fizvebinar-%d" % mt
        tana = savol + TAB % (a, b, c, d)
        opt = json.dumps({"A": a, "B": b, "C": c, "D": d}, ensure_ascii=False)
        bor = db.execute("select id from question_bank_v2 where dedup_key=?",
                         (kalit,)).fetchone()
        if bor:
            db.execute("""update question_bank_v2 set stem_text=?, latex_body=?,
                options_json=?, answer_key=?, difficulty_ball=?,
                difficulty_level=? where id=?""",
                (savol, tana, opt, javob, ball, DARAJA[ball], bor["id"]))
            yangilandi += 1
            continue
        db.execute("""insert into question_bank_v2
            (source_pdf, source_page, stem_text, options_json, latex_body,
             answer_key, answer_explanation, figure_kind, section_no, topic_id,
             subtopic_id, method_type_id, difficulty_ball, difficulty_level,
             qc_visual, qc_answer, qc_classify, status, created_at,
             source_book, source_page_book, source_kind, dedup_key,
             priority, used_count)
            values (?,?,?,?,?,?,?,'none',?,?,?,?,?,?,'pass','pass','pass',
                    'qc_passed',datetime('now'),?,'-','muallif',?,0,0)""",
            (QT, 0, savol, opt, tana, javob, "", m["section_no"],
             m["topic_id"], m["subtopic_id"], mt, ball, DARAJA[ball],
             QT, kalit))
        n += 1
    db.commit()
    print("qo'shildi: %d | yangilandi: %d" % (n, yangilandi))
    db.close()


if __name__ == "__main__":
    main()
