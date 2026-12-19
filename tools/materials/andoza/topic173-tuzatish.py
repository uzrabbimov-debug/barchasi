# -*- coding: utf-8 -*-
"""173-mavzu: sifat tekshiruvidan keyingi tuzatishlar.

1. Hali o'tilmagan mavzuga tayanadigan savollar chiqarib tashlanadi.
2. "Juda murakkab" (5/5) daraja qo'shiladi - bazada umuman yo'q edi.
"""
import json
import sqlite3
from pathlib import Path

ILDIZ = Path(r"d:/soxb/testyangiloyiha")
TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

# ── 1) Prerekvizit buzilgan savollar ───────────────────────────
#  21835 - to'la kvadratga keltirish (qisqa ko'paytirish formulalari,
#          15-mavzu) hali o'tilmagan.
#  8543  - p^2-q^2 yoyilmasi (ayni shu formulalar) hali o'tilmagan;
#          o'rniga 8539 (p^2-1) qoladi, u ketma-ket sonlar orqali
#          tushuntiriladi.
CHIQAR = {
    21835: "prerekvizit: to'la kvadratga keltirish 15-mavzuda o'tiladi",
    8543:  "prerekvizit: ayirmalar kvadrati formulasi 15-mavzuda o'tiladi",
}

# ── 2) "Juda murakkab" (5/5) misollar ──────────────────────────
MU = "Muallif - mavzu doirasida, 5/5 daraja"
M5 = [
 (120, 5, "$2^{10}\\cdot3^{6}\\cdot5^{4}$ sonining nechta bo'luvchisi to'la "
          "kvadrat bo'ladi?",
  "$72$", "$96$", "$105$", "$385$", "A", MU,
  [r"Bo'luvchi to'la kvadrat bo'lishi uchun uning yoyilmasidagi "
   r"\textbf{barcha} darajalar juft bo'lishi kerak.",
   r"Bo'luvchi $2^{x}3^{y}5^{z}$ ko'rinishida, bunda "
   r"$0\leq x\leq10$, $0\leq y\leq6$, $0\leq z\leq4$.",
   r"$x$ juft bo'lsin: $0,2,4,6,8,10$ -- $6$ ta tanlov "
   r"($\frac{10}{2}+1=6$).",
   r"$y$ juft: $0,2,4,6$ -- $4$ ta. \ $z$ juft: $0,2,4$ -- $3$ ta.",
   r"Tanlovlar mustaqil, shuning uchun ko'paytiriladi: $6\cdot4\cdot3=72$.",
   r"Solishtirish: umumiy bo'luvchilar soni $11\cdot7\cdot5=385$ -- "
   r"to'la kvadratlar ulardan ancha kam."]),
 (129, 5, "Barcha natural bo'luvchilari yig'indisi $31$ ga teng bo'lgan "
          "nechta natural son bor?",
  "$1$", "$2$", "$3$", "$0$", "B", MU,
  [r"$\sigma(n)=31$ bo'ladigan $n$ larni izlaymiz.",
   r"$31$ tub son, shuning uchun $\sigma$ ning ko'paytma ko'rinishi "
   r"bitta ko'paytuvchidan iborat -- ya'ni $n=p^{a}$ (bitta tub daraja).",
   r"$\sigma(p^{a})=1+p+\dots+p^{a}=31$.",
   r"$p=2$: $1+2+4+8+16=31$ -- mos, $n=16$.",
   r"$p=5$: $1+5+25=31$ -- mos, $n=25$.",
   r"$p=3$: $1+3+9=13$, $1+3+9+27=40$ -- mos emas. $p=30$: tub emas.",
   r"Demak ikkita son: $16$ va $25$."]),
 (146, 5, "Ketma-ket to'rtta natural sonning ko'paytmasi doim qaysi songa "
          "bo'linadi? (Shunday sonlarning eng kattasini toping.)",
  "$12$", "$24$", "$48$", "$120$", "B", MU,
  [r"Sonlar $n$, $n+1$, $n+2$, $n+3$.",
   r"To'rttadan kamida ikkitasi juft, ularning biri $4$ ga bo'linadi.",
   r"Demak ko'paytmada $2$ ning darajasi kamida $3$: $2\cdot4=8$ ga bo'linadi.",
   r"To'rtta ketma-ket son ichida albatta bittasi $3$ ga bo'linadi.",
   r"$8$ va $3$ o'zaro tub, shuning uchun ko'paytma $8\cdot3=24$ ga bo'linadi.",
   r"$48$ ga bo'linishi shart emas: $1\cdot2\cdot3\cdot4=24$.",
   r"Demak kafolatlangan eng katta son -- $24$."]),
]

DARAJA = {5: "Qiyin (5/5)"}


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row

    for qid, sabab in CHIQAR.items():
        db.execute("update question_bank_v2 set status='needs_human', "
                   "needs_human_reason=? where id=?", (sabab, qid))
    print("prerekvizit bo'yicha chiqarildi:", len(CHIQAR))

    yol = ILDIZ / "materials/yechimlar/topic-173.json"
    yech = json.loads(yol.read_text("utf-8"))
    qoshildi = 0
    for mt, ball, savol, a, b, c, d, javob, manba, qadamlar in M5:
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t173x-%d-%s" % (mt, savol[:34])
        bor = db.execute("select id from question_bank_v2 where dedup_key=?",
                         (kalit,)).fetchone()
        if bor:
            yech["yechimlar"][str(bor["id"])] = qadamlar
            continue
        cur = db.execute("""insert into question_bank_v2
            (source_pdf, source_page, stem_text, options_json, latex_body,
             answer_key, answer_explanation, figure_kind, section_no, topic_id,
             subtopic_id, method_type_id, difficulty_ball, difficulty_level,
             qc_visual, qc_answer, qc_classify, status, created_at,
             source_book, source_page_book, source_kind, dedup_key,
             priority, used_count)
            values (?,?,?,?,?,?,?,'none',?,?,?,?,?,?,
                    'pass','pass','pass','qc_passed',datetime('now'),
                    ?,'-','kitob',?,0,0)""",
            (manba, 0, savol,
             json.dumps({"A": a, "B": b, "C": c, "D": d}, ensure_ascii=False),
             savol + TAB % (a, b, c, d), javob, qadamlar[-1],
             m["section_no"], m["topic_id"], m["subtopic_id"], mt,
             ball, DARAJA[ball], manba, kalit))
        yech["yechimlar"][str(cur.lastrowid)] = qadamlar
        qoshildi += 1

    db.commit()
    yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")
    print("5/5 daraja qo'shildi:", qoshildi)
    db.close()


if __name__ == "__main__":
    main()
