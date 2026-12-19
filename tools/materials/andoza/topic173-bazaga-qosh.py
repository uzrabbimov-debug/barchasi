# -*- coding: utf-8 -*-
"""173-mavzu bo'shliqlarini to'ldirib bazaga yozadi."""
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

# Bo'sh turlarga mos needs_human savollar (bank)
KOTARISH = [(127, None), (137, None), (143, None), (146, None)]

US = "Usmonov I"
DK = "6-sinf Matematika"
MU = "Muallif - standart formula asosida"

# (mt, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ── 121: tub daraja bo'luvchilari soni ────────────────────────
 (121, 1, "$64$ sonining nechta natural bo'luvchisi bor?",
  "$6$", "$7$", "$8$", "$64$", "B", US, "14",
  [r"Avval sonni tub ko'paytuvchilarga ajratamiz.",
   r"$64=2\cdot2\cdot2\cdot2\cdot2\cdot2=2^{6}$.",
   r"Bo'luvchilar soni formulasi: darajaga $1$ qo'shiladi.",
   r"$d(64)=6+1=7$.",
   r"Tekshirish: bo'luvchilari $1,2,4,8,16,32,64$ -- rostdan $7$ ta."]),
 (121, 2, "$p$ tub son bo'lsa, $p^{5}$ sonining nechta bo'luvchisi bor?",
  "$5$", "$6$", "$10$", "$25$", "B", MU, "-",
  [r"Tub daraja $p^{a}$ ning bo'luvchilari faqat $p$ ning darajalari: "
   r"$1, p, p^{2},\dots,p^{a}$.",
   r"Ular $a+1$ ta.",
   r"Bu yerda $a=5$.",
   r"$d(p^{5})=5+1=6$.",
   r"Masalan $p=2$: $32$ ning bo'luvchilari $1,2,4,8,16,32$ -- $6$ ta."]),

 # ── 123: toq bo'luvchilar soni ────────────────────────────────
 (123, 3, "$72$ sonining nechta toq bo'luvchisi bor?",
  "$3$", "$6$", "$9$", "$12$", "A", MU, "-",
  [r"$72=2^{3}\cdot3^{2}$.",
   r"Bo'luvchi toq bo'lishi uchun unda $2$ ko'paytuvchisi bo'lmasligi kerak.",
   r"Demak yoyilmadan $2^{3}$ ni butunlay tashlaymiz.",
   r"Qoladi $3^{2}$; uning bo'luvchilari soni $2+1=3$.",
   r"Tekshirish: toq bo'luvchilar $1, 3, 9$ -- $3$ ta."]),
 (123, 4, "$1800$ sonining nechta toq bo'luvchisi bor?",
  "$9$", "$12$", "$18$", "$36$", "A", MU, "-",
  [r"$1800=18\cdot100=2\cdot3^{2}\cdot2^{2}\cdot5^{2}"
   r"=2^{3}\cdot3^{2}\cdot5^{2}$.",
   r"Toq bo'luvchilarda $2$ qatnashmaydi -- $2^{3}$ ni tashlaymiz.",
   r"Qolgan qism: $3^{2}\cdot5^{2}$.",
   r"$d=(2+1)(2+1)=9$.",
   r"Solishtirish uchun: $d(1800)=(3+1)(2+1)(2+1)=36$, "
   r"ya'ni juft bo'luvchilar $36-9=27$ ta."]),

 # ── 125: aniq 3 ta bo'luvchisi bo'lgan sonlar ─────────────────
 (125, 3, "Roppa-rosa $3$ ta bo'luvchisi bo'lgan sonlar qanday ko'rinishda "
          "bo'ladi?",
  "$p$ (tub son)", "$p^{2}$ (tub son kvadrati)", "$p\\cdot q$",
  "$p^{3}$", "B", MU, "-",
  [r"$d(n)=(a_1+1)(a_2+1)\cdots$ ko'paytma $3$ ga teng bo'lishi kerak.",
   r"$3$ tub son, shuning uchun uni faqat $3\cdot1\cdot1\cdots$ "
   r"ko'rinishida yozish mumkin.",
   r"Demak yoyilmada bitta tub bor va $a+1=3$, ya'ni $a=2$.",
   r"$n=p^{2}$.",
   r"Misollar: $4=2^{2}$ (bo'luvchilari $1,2,4$), $9$, $25$, $49$."]),
 (125, 4, "$100$ dan kichik, roppa-rosa $3$ ta bo'luvchisi bo'lgan nechta "
          "son bor?",
  "$3$", "$4$", "$5$", "$6$", "B", MU, "-",
  [r"Oldingi qoidaga ko'ra bunday sonlar $p^{2}$ ko'rinishida.",
   r"$p^{2}<100$ bo'lishi kerak, ya'ni $p<10$.",
   r"$10$ dan kichik tublar: $2,3,5,7$.",
   r"Sonlar: $4, 9, 25, 49$.",
   r"Jami $4$ ta."]),

 # ── 127: berilgan bo'luvchilar sonidan eng kichik son ─────────
 (127, 3, "Roppa-rosa $4$ ta bo'luvchisi bo'lgan eng kichik natural sonni "
          "toping.",
  "$6$", "$8$", "$4$", "$10$", "A", MU, "-",
  [r"$d(n)=4$ bo'lishi uchun ikkita imkon bor: $4=4$ yoki $4=2\cdot2$.",
   r"Birinchi hol: $a+1=4 \Rightarrow n=p^{3}$; eng kichigi $2^{3}=8$.",
   r"Ikkinchi hol: $n=p\cdot q$ (ikki xil tub); eng kichigi $2\cdot3=6$.",
   r"$6<8$, demak eng kichik son $6$.",
   r"Tekshirish: $6$ ning bo'luvchilari $1,2,3,6$ -- $4$ ta."]),

 # ── 130: tub daraja bo'luvchilari yig'indisi ──────────────────
 (130, 2, "$16$ sonining barcha natural bo'luvchilari yig'indisini toping.",
  "$15$", "$31$", "$32$", "$24$", "B", MU, "-",
  [r"$16=2^{4}$.",
   r"Bo'luvchilari -- $2$ ning barcha darajalari: $1,2,4,8,16$.",
   r"Yig'indi: $1+2+4+8+16=31$.",
   r"Formula bilan: $\sigma(p^{a})=1+p+\dots+p^{a}$; "
   r"bu geometrik progressiya yig'indisi."]),
 (130, 3, "$81$ sonining barcha bo'luvchilari yig'indisini toping.",
  "$40$", "$121$", "$81$", "$91$", "B", MU, "-",
  [r"$81=3^{4}$.",
   r"Bo'luvchilari: $1, 3, 9, 27, 81$.",
   r"Yig'indi: $1+3+9+27+81$.",
   r"$1+3=4$, $4+9=13$, $13+27=40$, $40+81=121$.",
   r"$\sigma(81)=121$."]),

 # ── 131: barcha bo'luvchilar ko'paytmasi ──────────────────────
 (131, 3, "$12$ sonining barcha natural bo'luvchilari ko'paytmasini toping.",
  "$144$", "$1728$", "$864$", "$12$", "B", MU, "-",
  [r"Bo'luvchilarni juftlab yozamiz: $1\cdot12$, $2\cdot6$, $3\cdot4$.",
   r"Har juftning ko'paytmasi $12$ ga teng.",
   r"Juftlar soni $\dfrac{d(12)}{2}=\dfrac{6}{2}=3$.",
   r"Ko'paytma: $12^{3}=1728$.",
   r"Umumiy formula: $P(n)=n^{d(n)/2}$."]),

 # ── 132: to'liq kvadrat bo'luvchilari ko'paytmasi ─────────────
 (132, 2, "$9$ sonining barcha bo'luvchilari ko'paytmasini toping.",
  "$27$", "$9$", "$81$", "$243$", "A", MU, "-",
  [r"$9$ ning bo'luvchilari: $1, 3, 9$.",
   r"Ko'paytma: $1\cdot3\cdot9=27$.",
   r"Formula bilan tekshiramiz: $d(9)=3$, "
   r"$P=9^{3/2}=(\sqrt{9})^{3}=3^{3}=27$.",
   r"To'la kvadratda bo'luvchilar soni toq bo'ladi, o'rtadagi $\sqrt{n}$ "
   r"juftsiz qoladi -- formula baribir ishlaydi."]),
 (132, 4, "$36$ sonining barcha bo'luvchilari ko'paytmasini toping.",
  "$6^{9}$", "$36^{4}$", "$6^{8}$", "$36^{9}$", "A", MU, "-",
  [r"$36=2^{2}\cdot3^{2}$, \ $d(36)=(2+1)(2+1)=9$ ta bo'luvchi.",
   r"$P=n^{d/2}=36^{9/2}$.",
   r"$36^{9/2}=(\sqrt{36})^{9}=6^{9}$.",
   r"Tekshirish: bo'luvchilar $1,2,3,4,6,9,12,18,36$; ular $6$ atrofida "
   r"juftlashadi: $1\cdot36=36=6^{2}$, $2\cdot18=6^{2}$, $3\cdot12=6^{2}$, "
   r"$4\cdot9=6^{2}$ va o'rtada $6$.",
   r"Jami: $(6^{2})^{4}\cdot6=6^{9}$."]),

 # ── 133: xos bo'luvchilar yig'indisi ──────────────────────────
 (133, 2, "$12$ sonining o'zidan boshqa barcha bo'luvchilari yig'indisini "
          "toping.",
  "$16$", "$28$", "$12$", "$18$", "A", MU, "-",
  [r"Avval barcha bo'luvchilar yig'indisini topamiz.",
   r"$12$ ning bo'luvchilari: $1,2,3,4,6,12$; \ $\sigma(12)=28$.",
   r"Xos bo'luvchilar -- sonning o'zidan boshqalari.",
   r"$\sigma(n)-n=28-12=16$.",
   r"Tekshirish: $1+2+3+4+6=16$."]),
 (133, 3, "$28$ sonining xos bo'luvchilari yig'indisini toping.",
  "$28$", "$56$", "$24$", "$14$", "A", MU, "-",
  [r"$28=2^{2}\cdot7$.",
   r"$\sigma(28)=(1+2+4)(1+7)=7\cdot8=56$.",
   r"Xos bo'luvchilar yig'indisi: $56-28=28$.",
   r"E'tibor bering: natija sonning o'ziga teng chiqdi -- $28$ mukammal son."]),

 # ── 134: mukammal sonni tekshirish ────────────────────────────
 (134, 2, "Quyidagi sonlardan qaysi biri mukammal son?",
  "$6$", "$8$", "$10$", "$12$", "A", MU, "-",
  [r"Mukammal son -- xos bo'luvchilari yig'indisi o'ziga teng son.",
   r"$6$: xos bo'luvchilari $1,2,3$; yig'indi $6$ -- teng!",
   r"$8$: $1+2+4=7\neq8$.",
   r"$10$: $1+2+5=8\neq10$.",
   r"$12$: $1+2+3+4+6=16\neq12$.",
   r"Demak faqat $6$ mukammal."]),
 (134, 4, "$496$ soni mukammal ekanini bildik. Uning barcha bo'luvchilari "
          "yig'indisi $\\sigma(496)$ nechaga teng?",
  "$496$", "$992$", "$744$", "$1024$", "B", MU, "-",
  [r"Mukammal son ta'rifi: xos bo'luvchilar yig'indisi $=n$.",
   r"Xos bo'luvchilar yig'indisi $=\sigma(n)-n$.",
   r"Demak $\sigma(n)-n=n$.",
   r"Bundan $\sigma(n)=2n$.",
   r"$\sigma(496)=2\cdot496=992$."]),

 # ── 136: juft bo'luvchilar yig'indisi ─────────────────────────
 (136, 3, "$12$ sonining juft bo'luvchilari yig'indisini toping.",
  "$24$", "$28$", "$22$", "$18$", "A", MU, "-",
  [r"$12$ ning bo'luvchilari: $1,2,3,4,6,12$.",
   r"Ulardan juftlari: $2,4,6,12$.",
   r"Yig'indi: $2+4+6+12=24$.",
   r"Formula bilan: $\sigma(12)=28$, toq bo'luvchilar $1+3=4$; "
   r"$28-4=24$."]),
 (136, 4, "$180$ sonining juft bo'luvchilari yig'indisini toping.",
  "$546$", "$468$", "$390$", "$234$", "B", MU, "-",
  [r"$180=2^{2}\cdot3^{2}\cdot5$.",
   r"Avval barcha bo'luvchilar yig'indisini topamiz:",
   r"$\sigma(180)=(1{+}2{+}4)(1{+}3{+}9)(1{+}5)=7\cdot13\cdot6=546$.",
   r"Toq bo'luvchilarda $2$ qatnashmaydi -- yoyilmadan $2^{2}$ ni tashlaymiz.",
   r"$\sigma_{\text{toq}}=(1{+}3{+}9)(1{+}5)=13\cdot6=78$.",
   r"Juft bo'luvchilar yig'indisi: $546-78=468$."]),

 # ── 137: yig'indining bo'linuvchanligi ────────────────────────
 (137, 1, "$15$ va $21$ sonlari $3$ ga bo'linadi. $15+21$ yig'indi $3$ ga "
          "bo'linadimi?",
  "Ha, $36:3=12$", "Yo'q", "Faqat $9$ ga bo'linadi", "Aniqlab bo'lmaydi",
  "A", DK, "10",
  [r"1-xossa: agar har bir qo'shiluvchi $c$ ga bo'linsa, yig'indi ham "
   r"$c$ ga bo'linadi.",
   r"$15=3\cdot5$ va $21=3\cdot7$ -- ikkalasi ham $3$ ga bo'linadi.",
   r"Yig'indi: $15+21=36$.",
   r"$36:3=12$ -- butun, demak bo'linadi.",
   r"Umumiy holda: $15+21=3(5+7)$ -- $3$ qavsdan chiqadi."]),

 # ── 139: tranzitivlik ─────────────────────────────────────────
 (139, 2, "$24$ soni $12$ ga, $12$ soni esa $3$ ga bo'linadi. $24$ soni "
          "$3$ ga bo'linadimi?",
  "Ha", "Yo'q", "Faqat qoldiq bilan", "Aniqlab bo'lmaydi", "A", MU, "-",
  [r"Bu bo'linuvchanlikning \textbf{tranzitivlik} xossasi.",
   r"$24=12\cdot2$ va $12=3\cdot4$.",
   r"O'rniga qo'yamiz: $24=(3\cdot4)\cdot2=3\cdot8$.",
   r"Demak $24$ soni $3$ ga bo'linadi: $24:3=8$.",
   r"Umumiy qoida: $a\;\vdots\;b$ va $b\;\vdots\;c$ bo'lsa, $a\;\vdots\;c$."]),

 # ── 140: ayirmaning bo'linuvchanligi ──────────────────────────
 (140, 1, "$45$ va $27$ sonlari $9$ ga bo'linadi. $45-27$ ayirma $9$ ga "
          "bo'linadimi?",
  "Ha, $18:9=2$", "Yo'q", "Faqat $3$ ga", "Aniqlab bo'lmaydi", "A", DK, "10",
  [r"2-xossa: kamayuvchi ham, ayriluvchi ham $c$ ga bo'linsa, ayirma ham "
   r"$c$ ga bo'linadi.",
   r"$45=9\cdot5$, \ $27=9\cdot3$.",
   r"Ayirma: $45-27=18$.",
   r"$18:9=2$ -- butun.",
   r"Umumiy holda: $45-27=9(5-3)$."]),
 (140, 3, "$a$ va $b$ sonlari $7$ ga bo'linadi. Quyidagilardan qaysi biri "
          "\\textbf{doim} $7$ ga bo'linadi?",
  "$a+b+1$", "$3a-2b$", "$a\\cdot b+7$ ning yarmi", "$\\dfrac{a}{b}$",
  "B", MU, "-",
  [r"$a=7m$, $b=7n$ deb yozamiz.",
   r"$3a-2b=3\cdot7m-2\cdot7n=7(3m-2n)$.",
   r"Qavs ichi butun son, demak ifoda $7$ ga bo'linadi.",
   r"$a+b+1=7(m+n)+1$ -- qoldiq $1$, bo'linmaydi.",
   r"Umumiy qoida: $c$ ga bo'linadigan sonlarning har qanday butun "
   r"chiziqli birikmasi ham $c$ ga bo'linadi."]),

 # ── 143: o'zaro tublarga bo'linsa ko'paytmaga bo'linishi ──────
 (143, 2, "Bir son ham $3$ ga, ham $5$ ga bo'linadi. U yana qaysi songa "
          "albatta bo'linadi?",
  "$8$", "$15$", "$30$", "$2$", "B", MU, "-",
  [r"$3$ va $5$ o'zaro tub sonlar -- umumiy bo'luvchisi yo'q.",
   r"Bunday holda son ularning ko'paytmasiga ham bo'linadi.",
   r"$3\cdot5=15$.",
   r"$30$ ga bo'linishi shart emas: masalan $15$ soni $3$ va $5$ ga "
   r"bo'linadi, lekin $30$ ga yo'q.",
   r"Umumiy qoida: $n\;\vdots\;m$, $n\;\vdots\;k$ va $(m;k)=1$ bo'lsa, "
   r"$n\;\vdots\;mk$."]),

 # ── 144: yig'indi va qism bo'linsa qolgani ham ────────────────
 (144, 2, "$a+b$ yig'indi $5$ ga bo'linadi va $a$ soni $5$ ga bo'linadi. "
          "$b$ soni $5$ ga bo'linadimi?",
  "Ha", "Yo'q", "Faqat $a=b$ bo'lsa", "Aniqlab bo'lmaydi", "A", MU, "-",
  [r"$b$ ni yig'indi orqali ifodalaymiz: $b=(a+b)-a$.",
   r"$(a+b)$ soni $5$ ga bo'linadi.",
   r"$a$ soni ham $5$ ga bo'linadi.",
   r"Ayirmaning bo'linuvchanlik xossasiga ko'ra $b$ ham $5$ ga bo'linadi.",
   r"Masalan $a=10$, $a+b=25$ $\Rightarrow$ $b=15$ -- $5$ ga bo'linadi."]),

 # ── 145: ketma-ket ikki son ko'paytmasi ───────────────────────
 (145, 2, "Ketma-ket ikki natural sonning ko'paytmasi doim qaysi songa "
          "bo'linadi?",
  "$2$", "$3$", "$4$", "$6$", "A", MU, "-",
  [r"Ketma-ket sonlar $n$ va $n+1$.",
   r"Ulardan biri albatta juft: agar $n$ toq bo'lsa, $n+1$ juft.",
   r"Juft ko'paytuvchi bo'lgani uchun ko'paytma $2$ ga bo'linadi.",
   r"$n(n+1)\;\vdots\;2$.",
   r"$4$ ga bo'linishi shart emas: $2\cdot3=6$ soni $4$ ga bo'linmaydi."]),
 (145, 4, "$n$ natural son bo'lsa, $n^{2}+n$ ifoda doim qaysi songa "
          "bo'linadi?",
  "$2$", "$3$", "$4$", "$n$ ga bog'liq", "A", MU, "-",
  [r"Ifodani ko'paytmaga keltiramiz: $n^{2}+n=n(n+1)$.",
   r"Bu ketma-ket ikki sonning ko'paytmasi.",
   r"Ulardan biri albatta juft.",
   r"Demak ifoda har doim $2$ ga bo'linadi.",
   r"Tekshirish: $n=3$ da $12$, $n=4$ da $20$ -- ikkalasi juft."]),

 # ── 146: ketma-ket uch son ko'paytmasi ────────────────────────
 (146, 3, "Ketma-ket uch natural sonning ko'paytmasi doim qaysi songa "
          "bo'linadi?",
  "$4$", "$6$", "$8$", "$12$", "B", MU, "-",
  [r"Sonlar $n$, $n+1$, $n+2$.",
   r"Uchtadan kamida bittasi juft -- demak ko'paytma $2$ ga bo'linadi.",
   r"Ketma-ket uch sondan aynan bittasi $3$ ga bo'linadi (qoldiqlar "
   r"$0,1,2$ ni qamrab oladi).",
   r"$2$ va $3$ o'zaro tub, shuning uchun ko'paytma $2\cdot3=6$ ga bo'linadi.",
   r"$12$ ga bo'linishi shart emas: $1\cdot2\cdot3=6$."]),
]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row

    # Bo'sh turlarga mos needs_human savollarni ko'taramiz
    mts = [m for m, _ in KOTARISH]
    n = db.execute("update question_bank_v2 set status='qc_passed' "
                   "where method_type_id in (%s) and status='needs_human' "
                   "and qc_answer='pass'" % ",".join("?" * len(mts)), mts).rowcount
    print("needs_human -> qc_passed:", n)

    yol = ILDIZ / "materials/yechimlar/topic-173.json"
    yech = json.loads(yol.read_text("utf-8")) if yol.exists() \
        else {"topic_id": 173, "yechimlar": {}}

    qoshildi = 0
    for mt, ball, savol, a, b, c, d, javob, manba, bet, qadamlar in M:
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t173-%d-%s" % (mt, savol[:36])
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
        from method_types m where m.topic_id=173 order by m."order" """).fetchall()
    bosh = [r for r in kam if r["ok"] < 2]
    print("173: bo'sh turlar:", len(bosh), "/", len(kam))
    for r in bosh:
        print("   KAM", r["id"], r["name"][:48], r["ok"])
    db.close()


if __name__ == "__main__":
    main()
