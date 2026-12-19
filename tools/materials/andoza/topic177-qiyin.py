# -*- coding: utf-8 -*-
"""177-mavzu: qo'shimcha qiyin misol (243-tur takrorlanmasligi uchun)."""
import json
import sqlite3
from pathlib import Path

ILDIZ = Path(r"d:/soxb/testyangiloyiha")
TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\nC) %s & D) %s\n\\end{tabular}")
DARAJA = {4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}
QT = "Muallif - 8-mavzu bo'shliqlari"

M = [
 (243, 5, r"$a=\sqrt2+\sqrt3$ va $b=\sqrt2-\sqrt3$ bo'lsa, $a+b$ va "
          r"$a\cdot b$ sonlaridan qaysilari ratsional?",
  r"faqat $a\cdot b$", r"faqat $a+b$", r"ikkalasi ham", r"birortasi ham",
  "A",
  [r"Ikkala ifodani alohida hisoblaymiz.",
   r"$a+b=(\sqrt2+\sqrt3)+(\sqrt2-\sqrt3)$.",
   r"$\sqrt3$ va $-\sqrt3$ qisqaradi: $a+b=2\sqrt2$.",
   r"$\sqrt2$ irratsional, uni ratsional songa ko'paytirsak yana "
   r"irratsional bo'ladi $\Rightarrow$ $a+b$ irratsional.",
   r"$a\cdot b=(\sqrt2+\sqrt3)(\sqrt2-\sqrt3)$ -- qo'shmalar "
   r"ko'paytmasi: $(\sqrt2)^{2}-(\sqrt3)^{2}$.",
   r"$=2-3=-1$ -- butun son, demak ratsional.",
   r"Javob: faqat $a\cdot b$ ratsional."]),
]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    yol = ILDIZ / "materials/yechimlar/topic-177.json"
    y = json.loads(yol.read_text("utf-8"))
    n = 0
    for i, (mt, ball, savol, a, b, c, d, javob, qadamlar) in enumerate(M):
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t177q-%d-%d" % (mt, i)
        bor = db.execute("select id from question_bank_v2 where dedup_key=?",
                         (kalit,)).fetchone()
        if bor:
            y["yechimlar"][str(bor["id"])] = qadamlar
            continue
        cur = db.execute("""insert into question_bank_v2
            (source_pdf, source_page, stem_text, options_json, latex_body,
             answer_key, answer_explanation, figure_kind, section_no, topic_id,
             subtopic_id, method_type_id, difficulty_ball, difficulty_level,
             qc_visual, qc_answer, qc_classify, status, created_at,
             source_book, source_page_book, source_kind, dedup_key,
             priority, used_count)
            values (?,?,?,?,?,?,?,'none',?,?,?,?,?,?,'pass','pass','pass',
                    'qc_passed',datetime('now'),?,'-','kitob',?,0,0)""",
            (QT, 0, savol,
             json.dumps({"A": a, "B": b, "C": c, "D": d}, ensure_ascii=False),
             savol + TAB % (a, b, c, d), javob, qadamlar[-1],
             m["section_no"], m["topic_id"], m["subtopic_id"], mt, ball,
             DARAJA[ball], QT, kalit))
        y["yechimlar"][str(cur.lastrowid)] = qadamlar
        n += 1
    db.commit()
    yol.write_text(json.dumps(y, ensure_ascii=False, indent=1), "utf-8")
    print("qo'shildi:", n)
    db.close()


if __name__ == "__main__":
    main()
