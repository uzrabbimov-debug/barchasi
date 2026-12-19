# -*- coding: utf-8 -*-
"""176-mavzu: har turdan uchtadan misol chiqarish uchun qiyin misollar."""
import json
import sqlite3
from pathlib import Path

ILDIZ = Path(r"d:/soxb/testyangiloyiha")
TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\nC) %s & D) %s\n\\end{tabular}")
DARAJA = {4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}
QT = "Muallif - qiyin daraja (4-5/5)"

M = [
 (232, 4, r"$[\,3{,}9\,]+[\,{-}0{,}5\,]+[\,7\,]$ ni hisoblang.",
  r"$9$", r"$10$", r"$11$", r"$8$", "A",
  [r"Har birini alohida hisoblaymiz.",
   r"$[3{,}9]=3$.",
   r"$[-0{,}5]$: $-1\leq-0{,}5<0$, demak $-1$ (nolga emas, pastga!).",
   r"$[7]=7$ -- butun sonning butun qismi o'zi.",
   r"$3+(-1)+7=9$."]),
 (217, 5, r"$x=0{,}4996$ soni ketma-ket mingdan bir, yuzdan bir va o'ndan "
          r"bir xonagacha yaxlitlansa, oxirgi natija nechaga teng bo'ladi?",
  r"$0{,}5$", r"$0{,}4$", r"$0{,}49$", r"$1$", "A",
  [r"Ketma-ket yaxlitlaymiz -- har qadamda oldingi natijadan boshlanadi.",
   r"Mingdan bir: $0{,}499|6$; \ $6\geq5$ $\Rightarrow$ $0{,}500$.",
   r"Yuzdan bir: $0{,}50|0$; \ $0<5$ $\Rightarrow$ $0{,}50$.",
   r"O'ndan bir: $0{,}5|0$; \ $0<5$ $\Rightarrow$ $0{,}5$.",
   r"Javob: $0{,}5$."]),
 (227, 5, r"$1{,}23(45)$ ni oddiy kasr ko'rinishida yozing.",
  r"$1\dfrac{129}{550}$", r"$\dfrac{12345}{9900}$", r"$1\dfrac{23}{99}$",
  r"$1\dfrac{45}{99}$", "A",
  [r"Butun qism $1$ ni alohida qoldiramiz, kasr qismi $0{,}23(45)$ bilan "
   r"ishlaymiz.",
   r"Aralash davriy qoidasi: ikkinchi davrgacha bo'lgan sondan birinchi "
   r"davrgacha bo'lgani ayiriladi.",
   r"Surat: $2345-23=2322$.",
   r"Maxraj: davr $2$ raqamli $\Rightarrow$ ikkita $9$; davrgacha $2$ raqam "
   r"$\Rightarrow$ ikkita $0$; ya'ni $9900$.",
   r"$\dfrac{2322}{9900}$: $\text{EKUB}=18$ $\Rightarrow$ "
   r"$\dfrac{129}{550}$.",
   r"Javob: $1\dfrac{129}{550}$."]),
 (218, 4, r"$9{,}96$ sonini o'ndan bir xonagacha yaxlitlaganda hosil "
          r"bo'lgan sonning butun qismi nechaga teng?",
  r"$10$", r"$9$", r"$0$", r"$1$", "A",
  [r"Avval yaxlitlaymiz: o'ndan bir xonasida $9$, keyingi raqam $6\geq5$.",
   r"$9$ bittaga oshsa $10$ bo'ladi -- ko'chirish butun qismga o'tadi.",
   r"$9{,}96\approx10{,}0$.",
   r"Endi butun qismini olamiz: $[10{,}0]=10$."]),
 (237, 5, r"$\{3{,}4\}+\{-3{,}4\}+\{2\}+\{-2\}$ ni hisoblang.",
  r"$1$", r"$2$", r"$0$", r"$1{,}8$", "A",
  [r"Xossa: $a$ butun bo'lmasa $\{a\}+\{-a\}=1$; butun bo'lsa $0$.",
   r"$3{,}4$ butun emas $\Rightarrow$ birinchi juftlik $1$ beradi.",
   r"$2$ butun $\Rightarrow$ $\{2\}=0$ va $\{-2\}=0$.",
   r"Yig'indi: $1+0=1$.",
   r"Tekshirish: $\{3{,}4\}=0{,}4$; $[-3{,}4]=-4$, "
   r"$\{-3{,}4\}=-3{,}4+4=0{,}6$; $0{,}4+0{,}6=1$."]),
 (231, 5, r"$\dfrac{1}{7}=0{,}(142857)$ ekanidan foydalanib "
          r"$\dfrac{2}{7}$ ning davrini toping.",
  r"$285714$", r"$142857$", r"$571428$", r"$714285$", "A",
  [r"$\dfrac{2}{7}=2\cdot\dfrac{1}{7}=2\cdot0{,}(142857)$.",
   r"Davriy kasrni $2$ ga ko'paytirish davrni ham $2$ ga ko'paytiradi: "
   r"$142857\cdot2=285714$.",
   r"Davr uzunligi o'zgarmaydi ($6$ raqam), chunki maxraj o'sha $7$.",
   r"Demak $\dfrac{2}{7}=0{,}(285714)$.",
   r"Tekshirish: $\dfrac{285714}{999999}=\dfrac{2}{7}$."]),
 (239, 4, r"$\sqrt{7-4\sqrt{3}}$ ifodani soddalashtiring.",
  r"$2-\sqrt3$", r"$\sqrt3-2$", r"$\sqrt7-2$", r"$2+\sqrt3$", "A",
  [r"Ildiz ostini to'la kvadratga keltirishga urinamiz.",
   r"$(a-b)^{2}=a^{2}-2ab+b^{2}$ bilan solishtiramiz: "
   r"$a^{2}+b^{2}=7$ va $2ab=4\sqrt3$.",
   r"$a=2$, $b=\sqrt3$ sinab ko'ramiz: $4+3=7$ -- mos; "
   r"$2\cdot2\cdot\sqrt3=4\sqrt3$ -- mos.",
   r"Demak ildiz ostida $(2-\sqrt3)^{2}$.",
   r"$\sqrt{(2-\sqrt3)^{2}}=|2-\sqrt3|$.",
   r"$2>\sqrt3\approx1{,}73$, shuning uchun modul $2-\sqrt3$ ga teng."]),
 (240, 5, r"$(\sqrt2+\sqrt3)(\sqrt2-\sqrt3)(\sqrt5+2)(\sqrt5-2)$ "
          r"ko'paytmani hisoblang.",
  r"$-1$", r"$1$", r"$-5$", r"$5$", "A",
  [r"Har juftni konjugat ko'paytma sifatida alohida hisoblaymiz -- "
   r"qavslarni ochish shart emas.",
   r"$(\sqrt2+\sqrt3)(\sqrt2-\sqrt3)=(\sqrt2)^{2}-(\sqrt3)^{2}=2-3=-1$.",
   r"$(\sqrt5+2)(\sqrt5-2)=5-4=1$.",
   r"Ko'paytiramiz: $(-1)\cdot1=-1$."]),
]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    yol = ILDIZ / "materials/yechimlar/topic-176.json"
    y = json.loads(yol.read_text("utf-8"))
    n = 0
    for mt, ball, savol, a, b, c, d, javob, qadamlar in M:
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t176q-%d" % mt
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
    print("qiyin misollar qo'shildi:", n)
    db.close()


if __name__ == "__main__":
    main()
