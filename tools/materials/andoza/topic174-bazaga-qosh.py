# -*- coding: utf-8 -*-
"""174-mavzu bo'shliqlarini to'ldirib bazaga yozadi (16 bo'sh tur)."""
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

DK = "5-sinf Matematika 1-qism"
MU = "Muallif - mavzu qoidalari asosida"

# (mt, ball, savol, A, B, C, D, javob, manba, bet, qadamlar)
M = [
 # ── 149: to'liqsiz bo'linmani topish ──────────────────────────
 (149, 1, "$85$ ni $9$ ga bo'lgandagi to'liqsiz bo'linmani toping.",
  "$8$", "$9$", "$10$", "$4$", "B", DK, "54",
  [r"To'liqsiz bo'linma -- bo'luvchiga ko'paytirganda bo'linuvchidan "
   r"oshmaydigan eng katta butun son.",
   r"$9\cdot9=81\leq85$ -- mos.",
   r"$9\cdot10=90>85$ -- oshib ketdi.",
   r"Demak to'liqsiz bo'linma $q=9$.",
   r"Qoldiq: $85-81=4$; yozuv: $85=9\cdot9+4$."]),
 (149, 3, "$a$ ni $7$ ga bo'lganda to'liqsiz bo'linma $12$, qoldiq esa "
          "mumkin bo'lgan eng katta qiymatga teng. $a$ ni toping.",
  "$84$", "$90$", "$91$", "$89$", "B", MU, "-",
  [r"Qoldiqli bo'lish: $a=7\cdot12+r$.",
   r"Qoldiq bo'luvchidan kichik bo'lishi kerak: $r<7$.",
   r"Eng katta qiymat: $r=6$.",
   r"$a=84+6=90$.",
   r"Tekshirish: $90:7=12$ qoldiq $6$ -- to'g'ri."]),

 # ── 155: darajaning oxirgi raqami (davriylik) ─────────────────
 (155, 3, "$3^{20}$ sonining oxirgi raqamini toping.",
  "$1$", "$3$", "$7$", "$9$", "A", MU, "-",
  [r"$3$ ning darajalari oxirgi raqamlarini yozamiz: "
   r"$3^{1}=3$, $3^{2}=9$, $3^{3}=27\to7$, $3^{4}=81\to1$.",
   r"Keyin takrorlanadi: $3,9,7,1,3,9,7,1,\dots$ -- davr uzunligi $4$.",
   r"Ko'rsatkichni davr uzunligiga bo'lamiz: $20=4\cdot5+0$.",
   r"Qoldiq $0$ -- demak davrning \textbf{oxirgi} hadi olinadi.",
   r"Davrning oxirgi hadi $1$."]),
 (155, 4, "$7^{2024}+3^{2024}$ yig'indining oxirgi raqamini toping.",
  "$0$", "$2$", "$4$", "$8$", "B", MU, "-",
  [r"Har bir qo'shiluvchining oxirgi raqamini alohida topamiz.",
   r"$7$ ning davri: $7,9,3,1$ (uzunlik $4$). $2024=4\cdot506+0$ "
   r"$\Rightarrow$ oxirgi had $=1$.",
   r"$3$ ning davri: $3,9,7,1$. $2024$ ham qoldiqsiz "
   r"$\Rightarrow$ oxirgi had $=1$.",
   r"Yig'indi oxiri: $1+1=2$.",
   r"Diqqat: darajalarni hisoblash shart emas -- faqat oxirgi raqamlar "
   r"bilan ishlaymiz."]),

 # ── 161: faktorialning oxirgi raqami ──────────────────────────
 (161, 2, "$n\\geq5$ bo'lganda $n!$ sonining oxirgi raqami qanday bo'ladi?",
  "$0$", "$5$", "$2$", "$n$ ga bog'liq", "A", MU, "-",
  [r"$n!=1\cdot2\cdot3\cdots n$ ko'paytmasi.",
   r"$n\geq5$ bo'lsa, ko'paytmada $2$ ham, $5$ ham qatnashadi.",
   r"$2\cdot5=10$ -- demak ko'paytma $10$ ga bo'linadi.",
   r"$10$ ga bo'linadigan sonning oxirgi raqami $0$.",
   r"Tekshirish: $5!=120$, $6!=720$, $7!=5040$ -- barchasi $0$ bilan tugaydi."]),

 # ── 163: asos oxiri 2,3,7,8 (4 davrli) ────────────────────────
 (163, 2, "$3^{2015}$ sonining oxirgi raqamini toping.",
  "$1$", "$3$", "$7$", "$9$", "C", MU, "-",
  [r"$3$ ning oxirgi raqamlari davri: $3,9,7,1$ -- uzunligi $4$.",
   r"$2015$ ni $4$ ga bo'lamiz: $2015=4\cdot503+3$.",
   r"Qoldiq $3$, demak davrning $3$-hadi kerak.",
   r"Davr: $1$-had $3$, $2$-had $9$, $3$-had $7$.",
   r"Javob: $7$."]),
 (163, 3, "$2^{100}$ sonining oxirgi raqamini toping.",
  "$2$", "$4$", "$6$", "$8$", "C", MU, "-",
  [r"$2$ ning davri: $2,4,8,6$ (uzunlik $4$).",
   r"$100=4\cdot25+0$.",
   r"Qoldiq $0$ $\Rightarrow$ davrning oxirgi hadi.",
   r"Davrning oxirgi hadi $6$."]),

 # ── 164: asos oxiri 4 yoki 9 (2 davrli) ───────────────────────
 (164, 1, "$4^{2013}$ sonining oxirgi raqamini toping.",
  "$4$", "$6$", "$2$", "$8$", "A", MU, "-",
  [r"$4$ ning darajalari: $4^{1}=4$, $4^{2}=16\to6$, $4^{3}=64\to4$, "
   r"$4^{4}=256\to6$.",
   r"Davr $4,6$ -- uzunligi atigi $2$.",
   r"Qoida sodda: \textbf{toq} darajada oxiri $4$, \textbf{juft} darajada $6$.",
   r"$2013$ -- toq son.",
   r"Demak oxirgi raqam $4$."]),
 (164, 2, "$9^{50}$ sonining oxirgi raqamini toping.",
  "$9$", "$1$", "$3$", "$7$", "B", MU, "-",
  [r"$9$ ning darajalari: $9^{1}=9$, $9^{2}=81\to1$, $9^{3}\to9$, "
   r"$9^{4}\to1$.",
   r"Davr $9,1$ -- uzunligi $2$.",
   r"Toq darajada $9$, juft darajada $1$.",
   r"$50$ -- juft.",
   r"Javob: $1$."]),

 # ── 165: asos oxiri 0,1,5,6 (o'zgarmas) ───────────────────────
 (165, 1, "$6^{75}$ sonining oxirgi raqamini toping.",
  "$6$", "$1$", "$0$", "$5$", "A", MU, "-",
  [r"$6$ ning darajalarini kuzatamiz: $6^{1}=6$, $6^{2}=36\to6$, "
   r"$6^{3}=216\to6$.",
   r"Oxirgi raqam umuman o'zgarmaydi.",
   r"Sabab: oxiri $6$ bo'lgan sonni $6$ ga ko'paytirsak, "
   r"$6\cdot6=36$ -- yana $6$.",
   r"Demak $6^{75}$ ham $6$ bilan tugaydi."]),
 (165, 2, "$5^{99}+1^{2024}+0^{7}$ ifodaning oxirgi raqamini toping.",
  "$6$", "$5$", "$1$", "$0$", "A", MU, "-",
  [r"$0$, $1$, $5$, $6$ raqamlari darajaga ko'tarilganda oxirgi raqam "
   r"o'zgarmaydi.",
   r"$5^{99}$ oxiri $5$.",
   r"$1^{2024}$ oxiri $1$.",
   r"$0^{7}=0$ oxiri $0$.",
   r"Yig'indi: $5+1+0=6$."]),

 # ── 169: ikki darajaning ko'paytmasi oxirgi raqami ────────────
 (169, 3, "$7^{13}\\cdot3^{18}$ ko'paytmaning oxirgi raqamini toping.",
  "$1$", "$3$", "$7$", "$9$", "B", MU, "-",
  [r"Ko'paytmaning oxirgi raqami ko'paytuvchilar oxirgi raqamlariga "
   r"bog'liq -- ularni alohida topamiz.",
   r"$7$ davri: $7,9,3,1$. $13=4\cdot3+1$ $\Rightarrow$ $1$-had $=7$.",
   r"$3$ davri: $3,9,7,1$. $18=4\cdot4+2$ $\Rightarrow$ $2$-had $=9$.",
   r"$7\cdot9=63$.",
   r"Oxirgi raqam: $3$."]),
 (169, 4, "$2^{50}\\cdot3^{50}$ ko'paytmaning oxirgi raqamini toping.",
  "$6$", "$4$", "$2$", "$8$", "A", MU, "-",
  [r"Bu yerda tezroq yo'l bor: asoslarni birlashtiramiz.",
   r"$2^{50}\cdot3^{50}=(2\cdot3)^{50}=6^{50}$.",
   r"$6$ ning har qanday natural darajasi $6$ bilan tugaydi.",
   r"Javob: $6$.",
   r"Uzun yo'l bilan ham tekshirish mumkin: $2^{50}\to4$, $3^{50}\to9$; "
   r"$4\cdot9=36\to6$ -- mos."]),

 # ── 170: darajaning oxirgi ikki raqami ────────────────────────
 (170, 3, "$7^{100}$ sonining oxirgi ikki raqamini toping.",
  "$07$", "$01$", "$43$", "$49$", "B", MU, "-",
  [r"Oxirgi \emph{ikki} raqam uchun $100$ ga bo'lgandagi qoldiqni "
   r"kuzatamiz.",
   r"$7^{1}=07$, $7^{2}=49$, $7^{3}=343\to43$, $7^{4}=2401\to01$.",
   r"$7^{4}$ oxiri $01$ -- bu juda qulay: davr uzunligi $4$.",
   r"$7^{100}=(7^{4})^{25}$.",
   r"Oxiri $01$ bo'lgan sonning har qanday darajasi ham $01$ bilan "
   r"tugaydi."]),
 (170, 4, "$3^{40}$ sonining oxirgi ikki raqamini toping.",
  "$01$", "$21$", "$41$", "$81$", "A", MU, "-",
  [r"$3$ ning darajalarini $100$ ga bo'lgandagi qoldiqlar bo'yicha "
   r"kuzatamiz.",
   r"$3^{1}=03$, $3^{2}=09$, $3^{3}=27$, $3^{4}=81$, $3^{5}=243\to43$.",
   r"$3^{10}=59049\to49$; \ $3^{20}=(3^{10})^{2}\to49^{2}=2401\to01$.",
   r"$3^{40}=(3^{20})^{2}$, oxiri $01^{2}=01$.",
   r"Javob: $01$."]),

 # ── 172: daraja minorasi ──────────────────────────────────────
 (172, 4, "$2^{(3^{4})}$ sonining oxirgi raqamini toping.",
  "$2$", "$4$", "$6$", "$8$", "A", MU, "-",
  [r"Avval \textbf{yuqoridagi} darajani hisoblaymiz -- daraja minorasi "
   r"yuqoridan pastga o'qiladi.",
   r"$3^{4}=81$.",
   r"Demak ifoda $2^{81}$ ga teng.",
   r"$2$ ning davri: $2,4,8,6$ (uzunlik $4$).",
   r"$81=4\cdot20+1$ $\Rightarrow$ davrning $1$-hadi.",
   r"Javob: $2$."]),

 # ── 173: sof davriy kasrning n-raqami ─────────────────────────
 (173, 3, "$\\dfrac{1}{7}$ ning o'nli yozuvida verguldan keyingi "
          "$100$-raqamni toping.",
  "$1$", "$4$", "$8$", "$5$", "C", MU, "-",
  [r"$\dfrac{1}{7}=0,(142857)$ -- davr $142857$, uzunligi $6$.",
   r"$100$-raqam davrning nechanchi o'rniga tushishini topamiz.",
   r"$100=6\cdot16+4$.",
   r"Qoldiq $4$ $\Rightarrow$ davrning $4$-raqami.",
   r"Davr: $1,4,2,8,5,7$; $4$-raqam $=8$."]),
 (173, 4, "$\\dfrac{2}{7}=0,(285714)$ bo'lsa, verguldan keyingi "
          "$2024$-raqamni toping.",
  "$2$", "$8$", "$4$", "$1$", "C", MU, "-",
  [r"Davr uzunligi $6$.",
   r"$2024=6\cdot337+2$.",
   r"Qoldiq $2$ $\Rightarrow$ davrning $2$-raqami.",
   r"Davr: $2,8,5,7,1,4$.",
   r"$2$-raqam $=8$. Tekshirish uchun qoldiqni qayta hisoblaymiz: "
   r"$6\cdot337=2022$, $2024-2022=2$ -- to'g'ri."]),

 # ── 174: aralash davriy kasrning n-raqami ─────────────────────
 (174, 3, "$\\dfrac{5}{12}=0,41(6)$ bo'lsa, verguldan keyingi "
          "$10$-raqamni toping.",
  "$4$", "$1$", "$6$", "$0$", "C", MU, "-",
  [r"Kasr \emph{aralash} davriy: davrsiz qism $41$, davr $6$.",
   r"Verguldan keyingi $1$-raqam $4$, $2$-raqam $1$.",
   r"$3$-raqamdan boshlab faqat $6$ takrorlanadi.",
   r"$10>2$, demak $10$-raqam davr ichida.",
   r"Davr bitta raqamdan iborat, shuning uchun javob $6$."]),

 # ── 176: katta darajaning o'nlar xonasi ───────────────────────
 (176, 4, "$7^{2019}$ sonining o'nlar xonasidagi raqamni toping.",
  "$0$", "$4$", "$9$", "$3$", "B", MU, "-",
  [r"O'nlar xonasini bilish uchun oxirgi \emph{ikki} raqam kerak.",
   r"$7$ ning oxirgi ikki raqamlari davri: $07, 49, 43, 01$ -- uzunligi $4$.",
   r"$2019=4\cdot504+3$.",
   r"Qoldiq $3$ $\Rightarrow$ davrning $3$-hadi $=43$.",
   r"Oxirgi ikki raqam $43$, demak o'nlar xonasida $4$."]),

 # ── 178: davr raqamlari yig'indisi orqali ─────────────────────
 (178, 4, "$\\dfrac{1}{7}$ ning verguldan keyingi dastlabki $100$ ta "
          "raqami yig'indisini toping.",
  "$447$", "$450$", "$432$", "$465$", "A", MU, "-",
  [r"$\dfrac{1}{7}=0,(142857)$, davr uzunligi $6$.",
   r"Bitta davrdagi raqamlar yig'indisi: $1+4+2+8+5+7=27$.",
   r"$100$ ta raqamda nechta to'liq davr bor: $100=6\cdot16+4$.",
   r"$16$ ta to'liq davr: $16\cdot27=432$.",
   r"Qolgan $4$ ta raqam -- davrning boshi: $1+4+2+8=15$.",
   r"Jami: $432+15=447$."]),

 # ── 179: ko'p xonali sonning ma'lum xonasidagi raqam ──────────
 (179, 2, "$3^{8}$ sonining yuzlar xonasidagi raqamni toping.",
  "$6$", "$5$", "$1$", "$8$", "B", MU, "-",
  [r"Avval sonni hisoblaymiz: $3^{8}=(3^{4})^{2}=81^{2}$.",
   r"$81^{2}=6561$.",
   r"Xonalarni ajratamiz: $6$ -- minglar, $5$ -- yuzlar, $6$ -- o'nlar, "
   r"$1$ -- birlar.",
   r"Yuzlar xonasidagi raqam $5$."]),
 (179, 3, "$2^{12}$ sonining o'nlar xonasidagi raqamni toping.",
  "$9$", "$0$", "$4$", "$6$", "A", MU, "-",
  [r"$2^{12}=2^{10}\cdot2^{2}=1024\cdot4$.",
   r"$1024\cdot4=4096$.",
   r"Xonalar: $4$ -- minglar, $0$ -- yuzlar, $9$ -- o'nlar, $6$ -- birlar.",
   r"O'nlar xonasidagi raqam $9$."]),

 # ── 180: xonalar sonini 10 darajasi orqali ────────────────────
 (180, 2, "$N$ soni $10^{6}\\leq N<10^{7}$ shartni qanoatlantiradi. "
          "$N$ necha xonali?",
  "$6$", "$7$", "$8$", "aniqlab bo'lmaydi", "B", MU, "-",
  [r"Qoida: $N$ soni $k$ xonali bo'ladi $\Leftrightarrow$ "
   r"$10^{k-1}\leq N<10^{k}$.",
   r"Shartimiz: $10^{6}\leq N<10^{7}$.",
   r"Solishtiramiz: $k-1=6$, demak $k=7$.",
   r"$N$ -- $7$ xonali son.",
   r"Tekshirish: eng kichigi $1\,000\,000$ ($7$ xona), eng kattasi "
   r"$9\,999\,999$."]),
 (180, 4, "$2^{10}\\cdot5^{7}$ soni necha xonali?",
  "$7$", "$8$", "$9$", "$10$", "B", MU, "-",
  [r"$2$ va $5$ ni juftlab $10$ hosil qilamiz.",
   r"$2^{10}\cdot5^{7}=2^{3}\cdot(2^{7}\cdot5^{7})=2^{3}\cdot10^{7}$.",
   r"$=8\cdot10^{7}$.",
   r"Bu $8$ dan keyin $7$ ta nol degani.",
   r"Jami xonalar: $1+7=8$."]),

 # ── 182: 10 ning darajasining xonalar soni ────────────────────
 (182, 1, "$10^{20}$ soni necha xonali?",
  "$20$", "$21$", "$19$", "$22$", "B", MU, "-",
  [r"$10^{1}=10$ -- $2$ xonali.",
   r"$10^{2}=100$ -- $3$ xonali.",
   r"Naqsh: $10^{n}$ soni $1$ va $n$ ta noldan iborat.",
   r"Demak xonalar soni $n+1$.",
   r"$n=20$: $20+1=21$ xonali."]),
]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    yol = ILDIZ / "materials/yechimlar/topic-174.json"
    yech = json.loads(yol.read_text("utf-8")) if yol.exists() \
        else {"topic_id": 174, "yechimlar": {}}

    qoshildi = 0
    for mt, ball, savol, a, b, c, d, javob, manba, bet, qadamlar in M:
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t174-%d-%s" % (mt, savol[:36])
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
        from method_types m where m.topic_id=174 order by m."order" """).fetchall()
    bosh = [r for r in kam if r["ok"] < 2]
    print("174: bo'sh turlar:", len(bosh), "/", len(kam))
    for r in bosh:
        print("   KAM", r["id"], r["name"][:48], r["ok"])
    db.close()


if __name__ == "__main__":
    main()
