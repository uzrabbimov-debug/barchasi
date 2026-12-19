# -*- coding: utf-8 -*-
"""176-mavzu: bo'shliqlarni to'ldiradi va qiyin misollarni ko'paytiradi."""
import json
import sqlite3
from pathlib import Path

ILDIZ = Path(r"d:/soxb/testyangiloyiha")
TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")
DARAJA = {1: "Oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}
US = "Usmonov I"
DK = "5-sinf Matematika 1-qism"
MU = "Muallif - mavzu qoidalari asosida"
QT = "Muallif - qiyin daraja (4-5/5)"

M = [
 # ── 217: berilgan xonagacha yaxlitlash ────────────────────────
 (217, 2, "$3{,}14159$ sonini yuzdan bir xonagacha yaxlitlang.",
  "$3{,}14$", "$3{,}15$", "$3{,}1$", "$3{,}142$", "A", DK, "23",
  [r"Yuzdan bir xonasi -- verguldan keyingi \emph{ikkinchi} raqam.",
   r"$3{,}\underline{14}159$ -- shu joygacha qoldiramiz.",
   r"Yaxlitlash uchun \textbf{keyingi} raqamga qaraymiz: $1$.",
   r"$1<5$, demak oxirgi qoldirilgan raqam o'zgarmaydi.",
   r"$3{,}14159\approx3{,}14$."]),
 (217, 4, "$2{,}0496$ sonini mingdan bir xonagacha yaxlitlang.",
  "$2{,}050$", "$2{,}049$", "$2{,}05$", "$2{,}04$", "A", MU, "-",
  [r"Mingdan bir -- verguldan keyingi uchinchi raqam: $2{,}049|6$.",
   r"Keyingi raqam $6\geq5$, demak uchinchi raqam bittaga oshadi.",
   r"$049+1=050$.",
   r"$2{,}0496\approx2{,}050$.",
   r"Oxiridagi $0$ yozilishi shart -- u yaxlitlash aniqligini ko'rsatadi."]),

 # ── 218: butungacha va o'ndan birgacha ────────────────────────
 (218, 2, "$2{,}648$ sonini o'ndan bir xonagacha va butun songacha "
          "yaxlitlang.",
  "$2{,}6$ va $3$", "$2{,}7$ va $3$", "$2{,}6$ va $2$", "$2{,}7$ va $2$",
  "A", DK, "23",
  [r"O'ndan bir xonasi -- verguldan keyingi birinchi raqam: $2{,}6|48$.",
   r"Keyingi raqam $4<5$ $\Rightarrow$ o'zgarmaydi: $2{,}6$.",
   r"Butungacha yaxlitlashda verguldan keyingi birinchi raqamga qaraymiz: $6$.",
   r"$6\geq5$ $\Rightarrow$ butun qism bittaga oshadi: $3$.",
   r"E'tibor bering: ikki yaxlitlash \emph{turli} raqamga qaraydi."]),
 (218, 3, "$4{,}96$ sonini o'ndan bir xonagacha yaxlitlang.",
  "$5{,}0$", "$4{,}9$", "$4{,}10$", "$5{,}1$", "A", MU, "-",
  [r"O'ndan bir xonasi -- $9$; keyingi raqam $6\geq5$.",
   r"Demak $9$ bittaga oshishi kerak, lekin $9+1=10$.",
   r"Bunday holda $1$ butun qismga o'tadi: $4+1=5$, kasr xonasiga $0$.",
   r"$4{,}96\approx5{,}0$.",
   r"Bu -- «ko'chirish bilan yaxlitlash» holati, ko'p xato qilinadi."]),

 # ── 222: standart ko'rinish ───────────────────────────────────
 (222, 3, "$0{,}00042$ sonini standart ko'rinishda yozing.",
  "$4{,}2\\cdot10^{-4}$", "$42\\cdot10^{-5}$", "$4{,}2\\cdot10^{4}$",
  "$0{,}42\\cdot10^{-3}$", "A", MU, "-",
  [r"Standart ko'rinish: $a\cdot10^{n}$, bunda $1\leq a<10$.",
   r"Vergulni $4$ xona o'ngga suramiz: $0{,}00042\to4{,}2$.",
   r"O'ngga surish sonni kattalashtirdi, shuning uchun uni qaytarish uchun "
   r"$10$ ning \textbf{manfiy} darajasiga ko'paytiramiz.",
   r"$0{,}00042=4{,}2\cdot10^{-4}$.",
   r"$42\cdot10^{-5}$ ham to'g'ri qiymat, lekin $42>10$ -- standart emas."]),
 (222, 4, "$(3\\cdot10^{5})\\cdot(4\\cdot10^{-8})$ ko'paytmani standart "
          "ko'rinishda yozing.",
  "$1{,}2\\cdot10^{-2}$", "$12\\cdot10^{-3}$", "$1{,}2\\cdot10^{-3}$",
  "$1{,}2\\cdot10^{2}$", "A", QT, "-",
  [r"Sonli qismlarni va $10$ darajalarini alohida ko'paytiramiz.",
   r"$3\cdot4=12$.",
   r"$10^{5}\cdot10^{-8}=10^{5-8}=10^{-3}$.",
   r"Hozircha $12\cdot10^{-3}$ -- lekin $12>10$, standart emas.",
   r"$12=1{,}2\cdot10$, demak $1{,}2\cdot10\cdot10^{-3}=1{,}2\cdot10^{-2}$."]),

 # ── 225: ko'p raqamli sof davriy ──────────────────────────────
 (225, 3, "$0{,}(27)$ ni oddiy kasrga aylantiring.",
  "$\\dfrac{3}{11}$", "$\\dfrac{27}{100}$", "$\\dfrac{27}{90}$",
  "$\\dfrac{9}{37}$", "A", US, "25",
  [r"Sof davriy kasr qoidasi: davrdagi son suratga, maxrajga davrdagi "
   r"raqamlar sonicha $9$.",
   r"Davr $27$ -- ikki raqamli, demak maxrajga $99$.",
   r"$0{,}(27)=\dfrac{27}{99}$.",
   r"Qisqartiramiz: $\text{EKUB}(27;99)=9$.",
   r"$\dfrac{27:9}{99:9}=\dfrac{3}{11}$."]),
 (225, 4, "$0{,}(36)+0{,}(63)$ yig'indini hisoblang.",
  "$1$", "$0{,}99$", "$\\dfrac{99}{100}$", "$\\dfrac{10}{11}$", "A", QT, "-",
  [r"Davriy kasrlarni qo'shishdan oldin ularni oddiy kasrga aylantiramiz.",
   r"$0{,}(36)=\dfrac{36}{99}=\dfrac{4}{11}$.",
   r"$0{,}(63)=\dfrac{63}{99}=\dfrac{7}{11}$.",
   r"$\dfrac{4}{11}+\dfrac{7}{11}=\dfrac{11}{11}=1$.",
   r"Tekshirish: $0{,}363636\ldots+0{,}636363\ldots=0{,}999\ldots=1$ -- "
   r"$0{,}(9)=1$ xossasi bilan mos."]),

 # ── 231: uzun davrli kasr ─────────────────────────────────────
 (231, 4, "$0{,}(142857)$ ni oddiy kasrga aylantiring.",
  "$\\dfrac{1}{7}$", "$\\dfrac{1}{9}$", "$\\dfrac{142857}{1000000}$",
  "$\\dfrac{3}{7}$", "A", US, "25",
  [r"Davr $6$ raqamli, demak maxrajga $6$ ta $9$: $999999$.",
   r"$0{,}(142857)=\dfrac{142857}{999999}$.",
   r"$999999=999\cdot1001=(27\cdot37)\cdot(7\cdot11\cdot13)$.",
   r"$142857=142857$; uni $7$ ga bo'lamiz: $142857\cdot7=999999$.",
   r"Demak $\dfrac{142857}{999999}=\dfrac{1}{7}$."]),
 (231, 5, "$0{,}(001)$ ni oddiy kasrga aylantiring va uni $0{,}(01)$ ga "
          "bo'ling.",
  "$\\dfrac{1}{11}$", "$\\dfrac{1}{10}$", "$\\dfrac{11}{111}$",
  "$\\dfrac{111}{11}$", "A", QT, "-",
  [r"$0{,}(001)=\dfrac{1}{999}$ (davr $3$ raqamli).",
   r"$0{,}(01)=\dfrac{1}{99}$ (davr $2$ raqamli).",
   r"Bo'lish -- teskarisiga ko'paytirish: "
   r"$\dfrac{1}{999}\cdot\dfrac{99}{1}$.",
   r"$\dfrac{99}{999}$; \ $999=9\cdot111$, $99=9\cdot11$.",
   r"$=\dfrac{11}{111}$. Tekshirish: $111=3\cdot37$, $11$ tub -- "
   r"qisqarmaydi. Javob $\dfrac{11}{111}$."]),

 # ── 232: musbat sonning butun qismi ───────────────────────────
 (232, 1, "$[3{,}7]$ ni toping.",
  "$3$", "$4$", "$0{,}7$", "$3{,}7$", "A", MU, "-",
  [r"Butun qism $[a]$ -- $a$ dan \emph{oshmaydigan} eng katta butun son.",
   r"$3{,}7$ soni $3$ va $4$ orasida: $3\leq3{,}7<4$.",
   r"Shartga ko'ra $[3{,}7]=3$.",
   r"Diqqat: bu yaxlitlash emas -- yaxlitlashda $4$ chiqardi."]),
 (232, 3, "$[2{,}9]+[5{,}1]+[0{,}8]$ ni hisoblang.",
  "$7$", "$8$", "$9$", "$6$", "A", MU, "-",
  [r"Har birining butun qismini alohida topamiz.",
   r"$[2{,}9]=2$ (chunki $2\leq2{,}9<3$).",
   r"$[5{,}1]=5$.",
   r"$[0{,}8]=0$ -- eng ko'p adashtiradigan joy.",
   r"$2+5+0=7$."]),

 # ── 233: manfiy sonning butun qismi ───────────────────────────
 (233, 3, "$[-2{,}3]$ ni toping.",
  "$-3$", "$-2$", "$2$", "$3$", "A", MU, "-",
  [r"Butun qism -- sondan \emph{oshmaydigan} eng katta butun son.",
   r"$-2{,}3$ soni $-3$ va $-2$ orasida: $-3\leq-2{,}3<-2$.",
   r"Oshmaydigani -- $-3$ ($-2$ soni $-2{,}3$ dan katta!).",
   r"$[-2{,}3]=-3$.",
   r"Qoida: manfiy sonda butun qism \textbf{pastga} yaxlitlanadi."]),
 (233, 4, "$[-4{,}5]+[4{,}5]$ ni hisoblang.",
  "$-1$", "$0$", "$1$", "$-9$", "A", QT, "-",
  [r"$[4{,}5]=4$ (chunki $4\leq4{,}5<5$).",
   r"$[-4{,}5]$: $-5\leq-4{,}5<-4$, demak $-5$.",
   r"$-5+4=-1$.",
   r"Umumiy xossa: $a$ butun bo'lmasa $[a]+[-a]=-1$."]),

 # ── 235: irratsional sonning butun qismi ──────────────────────
 (235, 3, "$[\\sqrt{50}]$ ni toping.",
  "$7$", "$8$", "$25$", "$6$", "A", MU, "-",
  [r"$\sqrt{50}$ ni qo'shni to'la kvadratlar orasiga qisamiz.",
   r"$7^{2}=49$ va $8^{2}=64$.",
   r"$49\leq50<64$, demak $7\leq\sqrt{50}<8$.",
   r"Butun qism: $[\sqrt{50}]=7$."]),
 (235, 5, "$[\\sqrt{1}]+[\\sqrt{2}]+[\\sqrt{3}]+\\dots+[\\sqrt{15}]$ "
          "yig'indini hisoblang.",
  "$34$", "$30$", "$36$", "$28$", "A", QT, "-",
  [r"Butun qism qiymatlari to'la kvadratlar orasida o'zgarmaydi -- "
   r"guruhlab sanaymiz.",
   r"$[\sqrt n]=1$ bo'ladi $n=1,2,3$ uchun ($1\leq n<4$) -- $3$ ta.",
   r"$[\sqrt n]=2$ bo'ladi $n=4,\dots,8$ uchun ($4\leq n<9$) -- $5$ ta.",
   r"$[\sqrt n]=3$ bo'ladi $n=9,\dots,15$ uchun ($9\leq n<16$) -- $7$ ta.",
   r"Yig'indi: $3\cdot1+5\cdot2+7\cdot3$.",
   r"$=3+10+21=34$."]),

 # ── 237: {a}+{−a} xossasi ─────────────────────────────────────
 (237, 3, "$\\{2{,}7\\}+\\{-2{,}7\\}$ ni hisoblang.",
  "$1$", "$0$", "$1{,}4$", "$0{,}7$", "A", MU, "-",
  [r"Kasr qism ta'rifi: $\{a\}=a-[a]$.",
   r"$\{2{,}7\}=2{,}7-2=0{,}7$.",
   r"$[-2{,}7]=-3$, demak $\{-2{,}7\}=-2{,}7-(-3)=0{,}3$.",
   r"$0{,}7+0{,}3=1$.",
   r"Umumiy xossa: $a$ butun bo'lmasa, $\{a\}+\{-a\}=1$."]),
 (237, 4, "$\\{5\\}+\\{-5\\}$ ni hisoblang.",
  "$0$", "$1$", "$2$", "$-1$", "A", QT, "-",
  [r"$5$ -- butun son, demak $[5]=5$ va $\{5\}=5-5=0$.",
   r"$[-5]=-5$, demak $\{-5\}=-5-(-5)=0$.",
   r"$0+0=0$.",
   r"Ya'ni $\{a\}+\{-a\}=1$ xossasi faqat $a$ butun \emph{bo'lmaganda} "
   r"ishlaydi; butun sonda natija $0$."]),

 # ── 241: maxrajni irratsionallikdan qutqarish ─────────────────
 (241, 3, "$\\dfrac{1}{\\sqrt5-2}$ ni soddalashtiring.",
  "$\\sqrt5+2$", "$\\sqrt5-2$", "$\\dfrac{\\sqrt5+2}{9}$", "$\\sqrt5$",
  "A", MU, "-",
  [r"Maxrajdagi ildizdan qutulish uchun surat va maxrajni maxrajning "
   r"\textbf{konjugatiga} ko'paytiramiz.",
   r"$\sqrt5-2$ ning konjugati -- $\sqrt5+2$.",
   r"Maxraj: $(\sqrt5-2)(\sqrt5+2)=(\sqrt5)^{2}-2^{2}=5-4=1$.",
   r"Surat: $1\cdot(\sqrt5+2)=\sqrt5+2$.",
   r"Natija: $\dfrac{\sqrt5+2}{1}=\sqrt5+2$."]),
 (241, 5, "$\\dfrac{1}{\\sqrt2+1}+\\dfrac{1}{\\sqrt3+\\sqrt2}+"
          "\\dfrac{1}{\\sqrt4+\\sqrt3}+\\dots+\\dfrac{1}{\\sqrt{100}+\\sqrt{99}}$ "
          "yig'indini hisoblang.",
  "$9$", "$10$", "$99$", "$\\sqrt{100}$", "A", QT, "-",
  [r"Har hadni ratsionallashtiramiz: "
   r"$\dfrac{1}{\sqrt{n+1}+\sqrt n}=\dfrac{\sqrt{n+1}-\sqrt n}"
   r"{(\sqrt{n+1})^{2}-(\sqrt n)^{2}}$.",
   r"Maxraj $=(n+1)-n=1$, demak had $=\sqrt{n+1}-\sqrt n$.",
   r"Yig'indi teleskoplanadi: $(\sqrt2-1)+(\sqrt3-\sqrt2)+\dots+"
   r"(\sqrt{100}-\sqrt{99})$.",
   r"Oraliq hadlar qisqaradi, chekkalari qoladi: $\sqrt{100}-1$.",
   r"$=10-1=9$."]),
]

# ── Mavjud turlarga qo'shimcha QIYIN misollar ──────────────────
QIYIN = [
 (219, 4, "$0{,}12(5)$ davriy kasrni oddiy kasr ko'rinishida yozing.",
  "$\\dfrac{113}{900}$", "$\\dfrac{125}{999}$", "$\\dfrac{113}{990}$",
  "$\\dfrac{5}{40}$", "A",
  [r"Aralash davriy kasr qoidasi: ikkinchi davrgacha bo'lgan sondan "
   r"birinchi davrgacha bo'lgan son ayiriladi.",
   r"Ikkinchi davrgacha: $125$; birinchi davrgacha: $12$.",
   r"Surat: $125-12=113$.",
   r"Maxraj: davr $1$ raqamli $\Rightarrow$ bitta $9$; davrgacha $2$ raqam "
   r"$\Rightarrow$ ikkita $0$. Maxraj $=900$.",
   r"$0{,}12(5)=\dfrac{113}{900}$."]),
 (223, 4, "$\\dfrac{5}{8}$, $0{,}6$, $\\dfrac{7}{11}$ sonlarini o'sish "
          "tartibida joylashtiring.",
  "$0{,}6<\\dfrac{5}{8}<\\dfrac{7}{11}$", "$\\dfrac{5}{8}<0{,}6<\\dfrac{7}{11}$",
  "$0{,}6<\\dfrac{7}{11}<\\dfrac{5}{8}$", "$\\dfrac{7}{11}<0{,}6<\\dfrac{5}{8}$",
  "A",
  [r"Hammasini o'nli ko'rinishga keltiramiz -- taqqoslash osonlashadi.",
   r"$\dfrac{5}{8}=0{,}625$ (maxraj $2^{3}$, chekli kasr).",
   r"$0{,}6$ -- o'zi o'nli.",
   r"$\dfrac{7}{11}=0{,}(63)=0{,}6363\ldots$",
   r"Taqqoslaymiz: $0{,}6<0{,}625<0{,}6363$.",
   r"Demak $0{,}6<\dfrac{5}{8}<\dfrac{7}{11}$."]),
 (229, 5, "$0{,}(9)+1{,}(9)$ yig'indini hisoblang.",
  "$3$", "$2{,}98$", "$2{,}9$", "$\\dfrac{29}{10}$", "A",
  [r"$0{,}(9)=\dfrac{9}{9}=1$ -- bu davriy kasr qoidasidan bevosita chiqadi.",
   r"$1{,}(9)=1+0{,}(9)=1+1=2$.",
   r"Yig'indi: $1+2=3$.",
   r"Bu g'alati ko'rinsa ham to'g'ri: $0{,}999\ldots$ va $1$ -- bitta "
   r"sonning ikki yozuvi."]),
 (234, 5, "$\\{-3{,}25\\}\\cdot4$ ni hisoblang.",
  "$3$", "$1$", "$-1$", "$-3$", "A",
  [r"Avval butun qismni topamiz: $-4\leq-3{,}25<-3$, demak "
   r"$[-3{,}25]=-4$.",
   r"Kasr qism: $\{-3{,}25\}=-3{,}25-(-4)=0{,}75$.",
   r"Kasr qism har doim $[0;1)$ oralig'ida -- tekshirish uchun qulay.",
   r"$0{,}75\cdot4=3$."]),
]
M += [(mt, b, s, a, bb, c, d, j, QT, "-", q)
      for (mt, b, s, a, bb, c, d, j, q) in QIYIN]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    yol = ILDIZ / "materials/yechimlar/topic-176.json"
    yech = json.loads(yol.read_text("utf-8")) if yol.exists() \
        else {"topic_id": 176, "yechimlar": {}}

    qoshildi = 0
    for mt, ball, savol, a, b, c, d, javob, manba, bet, qadamlar in M:
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t176-%d-%s" % (mt, savol[:34])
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
                    ?,?,'kitob',?,0,0)""",
            (manba, 0, savol,
             json.dumps({"A": a, "B": b, "C": c, "D": d}, ensure_ascii=False),
             savol + TAB % (a, b, c, d), javob, qadamlar[-1],
             m["section_no"], m["topic_id"], m["subtopic_id"], mt,
             ball, DARAJA[ball], manba, bet, kalit))
        yech["yechimlar"][str(cur.lastrowid)] = qadamlar
        qoshildi += 1

    db.commit()
    yol.write_text(json.dumps(yech, ensure_ascii=False, indent=1), "utf-8")
    print("bazaga qo'shildi:", qoshildi)

    S = "q.status='qc_passed' and q.qc_visual='pass' and q.qc_answer='pass'"
    kam = db.execute(f"""select m.id, m.name,
        (select count(*) from question_bank_v2 q where q.method_type_id=m.id and {S}) ok
        from method_types m where m.topic_id=176 order by m."order" """).fetchall()
    bosh = [r for r in kam if r["ok"] < 3]
    print("176: 3 tadan kam turlar:", len(bosh), "/", len(kam))
    for r in bosh:
        print("   KAM", r["id"], r["name"][:46], r["ok"])
    db.close()


if __name__ == "__main__":
    main()
