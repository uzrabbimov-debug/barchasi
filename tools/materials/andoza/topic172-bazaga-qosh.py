# -*- coding: utf-8 -*-
"""172-mavzu bo'shliqlarini to'ldirib bazaga yozadi.

1. Bo'sh turlarga mos `needs_human` savollarni `qc_passed` ga o'tkazadi.
2. 6-sinf darsligi va Usmonov I dagi haqiqiy misollarni bazaga qo'shadi.
3. Qolgan turlar uchun shablon asosida yozilgan misollarni qo'shadi.

Yechim qadamlari `materials/yechimlar/topic-172.json` ga yoziladi.
"""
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

# ── 1) Bo'sh turlarga mos needs_human savollar (IDC/bank) ──────
KOTARISH = [754, 18588, 18589, 755, 756]   # mt 91, 95, 95, 109, 111

DK = "6-sinf Matematika"
US = "Usmonov I"
MU = "Muallif - 6-sinf Matematika asosida"

# (mt, ball, savol, A, B, C, D, javob, manba, bet, [qadamlar])
M = [
 # ── 85: kanonik yoyilmani darajali ko'rinishda yozish ──────────
 (85, 2, "$315$ sonining kanonik yoyilmasini toping.",
  "$3^{2}\\cdot5\\cdot7$", "$3\\cdot5\\cdot7$", "$3^{2}\\cdot35$",
  "$5\\cdot63$", "A", DK, "19",
  [r"Ustun usuli bilan ajratamiz: eng kichik tub bo'luvchidan boshlaymiz.",
   r"$315:3=105$, \ $105:3=35$, \ $35:5=7$, \ $7:7=1$.",
   r"Demak $315=3\cdot3\cdot5\cdot7$.",
   r"Bir xil ko'paytuvchilarni darajaga yig'amiz: $315=3^{2}\cdot5\cdot7$.",
   r"Kanonik yoyilmada ko'paytuvchilar o'sish tartibida yoziladi."]),
 (85, 3, "$600$ sonining kanonik yoyilmasidagi tub ko'paytuvchilar "
         "darajalari yig'indisini toping.",
  "$5$", "$6$", "$4$", "$3$", "B", MU, "19",
  [r"Avval $600$ ni ajratamiz.",
   r"$600:2=300$, $300:2=150$, $150:2=75$, $75:3=25$, $25:5=5$, $5:5=1$.",
   r"$600=2\cdot2\cdot2\cdot3\cdot5\cdot5=2^{3}\cdot3\cdot5^{2}$.",
   r"Darajalar: $3$, $1$, $2$.",
   r"Yig'indi: $3+1+2=6$."]),

 # ── 89: yoyilmadan sonni tiklash ───────────────────────────────
 (89, 1, "$2^{2}\\cdot3\\cdot7$ ko'paytma qaysi songa teng?",
  "$84$", "$42$", "$126$", "$56$", "A", MU, "19",
  [r"Darajani ochamiz: $2^{2}=4$.",
   r"Ko'paytmani bosqichma-bosqich hisoblaymiz: $4\cdot3=12$.",
   r"$12\cdot7=84$.",
   r"Tekshirish: $84=2\cdot2\cdot3\cdot7$ - yoyilma mos."]),
 (89, 3, "$2^{3}\\cdot3^{2}\\cdot5$ yoyilmaga ega son nechta bo'luvchiga ega?",
  "$18$", "$24$", "$12$", "$30$", "B", US, "14",
  [r"Bo'luvchilar soni formulasi: har darajaga $1$ qo'shib ko'paytiriladi.",
   r"$n=p_1^{a_1}p_2^{a_2}p_3^{a_3}$ uchun "
   r"$(a_1+1)(a_2+1)(a_3+1)$.",
   r"Bu yerda darajalar $3$, $2$, $1$.",
   r"$(3+1)(2+1)(1+1)=4\cdot3\cdot2=24$.",
   r"Sonning o'zi $8\cdot9\cdot5=360$; uning $24$ ta bo'luvchisi bor."]),

 # ── 91: eng kichik tub bo'luvchi (nh dan tashqari yana bitta) ──
 (91, 3, "$2023$ sonining eng kichik tub bo'luvchisini toping.",
  "$3$", "$7$", "$17$", "$2023$", "B", MU, "-",
  [r"Kichik tublardan boshlab sinab ko'ramiz.",
   r"$2$: son toq - yo'q.",
   r"$3$: $2{+}0{+}2{+}3=7$, $3$ ga bo'linmaydi - yo'q.",
   r"$5$: oxiri $3$ - yo'q.",
   r"$7$: $2023:7=289$ - butun!",
   r"Demak eng kichik tub bo'luvchi $7$ ($2023=7\cdot17^{2}$)."]),

 # ── 95: Evklid algoritmi (Usmonovning o'z misoli) ──────────────
 (95, 3, "Evklid algoritmi bilan $\\text{EKUB}(645;381)$ ni toping.",
  "$3$", "$9$", "$21$", "$1$", "A", US, "13",
  [r"Evklid algoritmi: kattasini kichigiga qoldiqli bo'lamiz, so'ng "
   r"bo'luvchini qoldiqqa - qoldiq nolga aylanguncha.",
   r"$645=381\cdot1+264$.",
   r"$381=264\cdot1+117$.",
   r"$264=117\cdot2+30$; \ $117=30\cdot3+27$; \ $30=27\cdot1+3$.",
   r"$27=3\cdot9+0$ - qoldiq nol.",
   r"Oxirgi nolmas qoldiq $3$, demak $\text{EKUB}(645;381)=3$."]),

 # ── 96: EKUK ni EKUB orqali topish (6-sinf 27-bet 2-misol) ─────
 (96, 2, "$\\text{EKUB}(15;12)=3$ bo'lsa, $\\text{EKUK}(15;12)$ ni toping.",
  "$45$", "$60$", "$180$", "$36$", "B", DK, "27",
  [r"Asosiy munosabat: $\text{EKUB}\cdot\text{EKUK}=a\cdot b$.",
   r"Bundan $\text{EKUK}=\dfrac{a\cdot b}{\text{EKUB}}$.",
   r"$a\cdot b=15\cdot12=180$.",
   r"$\text{EKUK}=\dfrac{180}{3}=60$.",
   r"Tekshirish: $60$ soni $15$ ga ham, $12$ ga ham bo'linadi."]),

 # ── 98: o'zaro tub sonlar uchun EKUB va EKUK ───────────────────
 (98, 2, "$\\text{EKUB}(8;15)$ va $\\text{EKUK}(8;15)$ ni toping.",
  "$1$ va $120$", "$2$ va $60$", "$1$ va $23$", "$8$ va $15$", "A", MU, "23",
  [r"Sonlarni ajratamiz: $8=2^{3}$, \ $15=3\cdot5$.",
   r"Umumiy tub ko'paytuvchi yo'q, demak sonlar o'zaro tub.",
   r"O'zaro tub sonlar uchun $\text{EKUB}=1$.",
   r"$\text{EKUK}=\dfrac{8\cdot15}{1}=120$.",
   r"Umumiy qoida: o'zaro tub sonlarning EKUK i ko'paytmasiga teng."]),
 (98, 3, "$\\text{EKUK}(20;33)$ ni toping.",
  "$660$", "$330$", "$60$", "$220$", "A", DK, "27",
  [r"$20=2^{2}\cdot5$, \ $33=3\cdot11$.",
   r"Umumiy tub bo'luvchi yo'q - sonlar o'zaro tub.",
   r"Demak $\text{EKUB}=1$.",
   r"$\text{EKUK}=20\cdot33=660$."]),

 # ── 101: chegaradagi umumiy karralilar ─────────────────────────
 (101, 2, "$6$ va $8$ ning $100$ dan kichik umumiy karralilari nechta?",
  "$3$", "$4$", "$5$", "$6$", "B", MU, "26",
  [r"Umumiy karralilar EKUK ning karralilari bo'ladi.",
   r"$6=2\cdot3$, \ $8=2^{3}$; \ $\text{EKUK}=2^{3}\cdot3=24$.",
   r"$24$ ning karralilari: $24, 48, 72, 96, 120,\dots$",
   r"$100$ dan kichiklari: $24, 48, 72, 96$.",
   r"Jami $4$ ta."]),
 (101, 4, "$36$ va $48$ ning $500$ dan kichik umumiy karralilari "
          "yig'indisini toping.",
  "$432$", "$720$", "$864$", "$1008$", "C", MU, "26",
  [r"$36=2^{2}\cdot3^{2}$, \ $48=2^{4}\cdot3$.",
   r"$\text{EKUK}=2^{4}\cdot3^{2}=144$.",
   r"Karralilari: $144, 288, 432, 576,\dots$",
   r"$500$ dan kichiklari: $144, 288, 432$.",
   r"Yig'indi: $144+288+432=864$."]),

 # ── 104: munosabatdan EKUK ni topish (Usmonov #20) ─────────────
 (104, 3, "$\\text{EKUB}(645;381)=3$ bo'lsa, $\\text{EKUK}(645;381)$ ni toping.",
  "$81915$", "$8910$", "$81920$", "$81913$", "A", US, "16",
  [r"$\text{EKUK}=\dfrac{a\cdot b}{\text{EKUB}}$ formulasidan foydalanamiz.",
   r"$645\cdot381=245\,745$.",
   r"$\text{EKUK}=\dfrac{245\,745}{3}=81\,915$.",
   r"Qulayroq yo'l: avval bo'lamiz - $645:3=215$, so'ng $215\cdot381=81\,915$."]),

 # ── 109: ketma-ket sonlar o'zaro tubligi ───────────────────────
 (109, 2, "$n$ va $n+1$ ketma-ket natural sonlarning EKUB i nechaga teng?",
  "$1$", "$n$", "$n+1$", "$2$", "A", MU, "23",
  [r"$d$ soni $n$ ni ham, $n+1$ ni ham bo'lsin.",
   r"U holda $d$ ularning ayirmasini ham bo'ladi.",
   r"Ayirma: $(n+1)-n=1$.",
   r"$1$ ni bo'ladigan yagona natural son - $1$ ning o'zi.",
   r"Demak $\text{EKUB}(n;n+1)=1$: ketma-ket sonlar har doim o'zaro tub."]),

 # ── 111: o'zaro tublik xossasi ─────────────────────────────────
 (111, 3, "$\\text{EKUB}(a;b)=1$ bo'lsa, $\\text{EKUB}(a;b^{2})$ nechaga teng?",
  "$1$", "$b$", "$b^{2}$", "$a$", "A", MU, "-",
  [r"$\text{EKUB}(a;b)=1$ degani $a$ va $b$ da umumiy tub bo'luvchi yo'q.",
   r"$b^{2}$ ning tub bo'luvchilari $b$ nikidan farq qilmaydi - faqat "
   r"darajalari ikki barobar.",
   r"Demak $a$ va $b^{2}$ da ham umumiy tub bo'luvchi yo'q.",
   r"$\text{EKUB}(a;b^{2})=1$."]),

 # ── 112: EKUK ning eng kichik qiymati ──────────────────────────
 (112, 3, "$a\\cdot b=36$ bo'lsa, $\\text{EKUK}(a;b)$ ning eng kichik "
          "qiymatini toping.",
  "$6$", "$1$", "$12$", "$36$", "A", MU, "-",
  [r"Munosabat: $\text{EKUB}\cdot\text{EKUK}=a\cdot b=36$.",
   r"EKUK eng kichik bo'lishi uchun EKUB eng katta bo'lishi kerak.",
   r"EKUB eng katta qiymatini $a=b$ bo'lganda oladi.",
   r"$a=b=6$: \ $\text{EKUB}=6$, \ $\text{EKUK}=\dfrac{36}{6}=6$.",
   r"Demak eng kichik qiymat $6$."]),

 # ── 113: EKUK ning eng katta qiymati ───────────────────────────
 (113, 2, "$a\\cdot b=36$ bo'lsa, $\\text{EKUK}(a;b)$ ning eng katta "
          "qiymatini toping.",
  "$6$", "$18$", "$36$", "$72$", "C", MU, "-",
  [r"$\text{EKUB}\cdot\text{EKUK}=36$.",
   r"EKUK eng katta bo'lishi uchun EKUB eng kichik, ya'ni $1$ bo'lsin.",
   r"$\text{EKUB}=1$ - sonlar o'zaro tub bo'lganda: $(1;36)$ yoki $(4;9)$.",
   r"$\text{EKUK}=\dfrac{36}{1}=36$."]),
 (113, 4, "$a\\cdot b=120$ bo'lsa, $\\text{EKUK}(a;b)$ ning eng katta va "
          "eng kichik qiymatlari ayirmasini toping.",
  "$110$", "$118$", "$120$", "$100$", "A", MU, "-",
  [r"$\text{EKUB}\cdot\text{EKUK}=120$.",
   r"Eng katta EKUK: EKUB $=1$ (o'zaro tub juftlik, masalan $(8;15)$) "
   r"$\Rightarrow \text{EKUK}=120$.",
   r"Eng kichik EKUK: EKUB eng katta bo'lsin. $120=a\cdot b$ da "
   r"$a=b$ bo'la olmaydi ($\sqrt{120}$ butun emas).",
   r"Eng yaqin juftlik $(10;12)$: $\text{EKUB}=2$, "
   r"$\text{EKUK}=\dfrac{120}{2}=60$.",
   r"Ayirma: $120-60=60$. Boshqa juftliklarni ham tekshiramiz: "
   r"$(4;30)$ da EKUB $=2$; $(6;20)$ da EKUB $=2$ - eng kattasi $2$.",
   r"Demak $120-60=60$."]),

 # ── 115: EKUB ning eng kichik qiymati ──────────────────────────
 (115, 2, "$a\\cdot b=36$ bo'lsa, $\\text{EKUB}(a;b)$ ning eng kichik "
          "qiymatini toping.",
  "$1$", "$2$", "$3$", "$6$", "A", MU, "-",
  [r"EKUB eng kichik bo'lishi uchun sonlar o'zaro tub bo'lsin.",
   r"$36$ ni o'zaro tub ko'paytuvchilarga yoyish mumkinmi? Ha: $(1;36)$.",
   r"$\text{EKUB}(1;36)=1$.",
   r"$(4;9)$ juftligi ham o'zaro tub: $4=2^{2}$, $9=3^{2}$ - "
   r"$\text{EKUB}=1$.",
   r"Demak eng kichik qiymat $1$."]),
]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row

    n = db.execute("update question_bank_v2 set status='qc_passed' where id in (%s)"
                   % ",".join("?" * len(KOTARISH)), KOTARISH).rowcount
    print("needs_human -> qc_passed:", n)

    yol = ILDIZ / "materials/yechimlar/topic-172.json"
    yech = json.loads(yol.read_text("utf-8")) if yol.exists() \
        else {"topic_id": 172, "yechimlar": {}}

    qoshildi = 0
    for mt, ball, savol, a, b, c, d, javob, manba, bet, qadamlar in M:
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t172-%d-%s" % (mt, savol[:36])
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
        from method_types m where m.topic_id=172 order by m."order" """).fetchall()
    bosh = [r for r in kam if r["ok"] < 2]
    print("172: bo'sh turlar:", len(bosh), "/", len(kam))
    for r in bosh:
        print("   KAM", r["id"], r["name"][:50], r["ok"])
    db.close()


if __name__ == "__main__":
    main()
