# -*- coding: utf-8 -*-
"""170-mavzu bo'shliqlarini to'ldiruvchi misollar JSON faylini yasaydi."""
import json
from pathlib import Path

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")


def m(mt, ball, savol, a, b, c, d, javob, yechim, manba, bet):
    return {
        "method_type_id": mt,
        "difficulty_ball": ball,
        "latex_body": savol + TAB % (a, b, c, d),
        "answer_key": javob,
        "answer_explanation": yechim,
        "manba": manba,
        "bet": bet,
    }


DK = "5-sinf Matematika 1-qism"          # maktab darsligi
US = "Usmonov, Matematikadan qo'llanma I"

M = [
    # ── 1.4 Berilgan xonadagi raqamni aniqlash ──────────────────
    m(4, 1, "$58\\,347$ sonining yuzlar xonasidagi raqamni toping.",
      "$3$", "$4$", "$8$", "$5$", "A)~$3$",
      "Sonni xonalarga ajratamiz: $5$~- o'n minglar, $8$~- minglar, "
      "$3$~- yuzlar, $4$~- o'nlar, $7$~- birlar. Demak yuzlar "
      "xonasida $3$ turibdi.", DK, "6-7"),
    m(4, 2, "$2\\,406\\,935$ sonida minglar xonasidagi raqam bilan yuzlar "
            "xonasidagi raqam yig'indisini toping.",
      "$15$", "$9$", "$13$", "$11$", "A)~$15$",
      "Sonni xona qo'shiluvchilariga yoyamiz: "
      "$2\\cdot10^6+4\\cdot10^5+0\\cdot10^4+6\\cdot10^3+9\\cdot10^2"
      "+3\\cdot10+5$. Demak minglar xonasida $6$, yuzlar xonasida $9$. "
      "Yig'indi: $6+9=15$.", DK, "6-7"),

    # ── 1.5 Raqamning xona qiymatini topish ─────────────────────
    m(5, 2, "$27\\,650$ sonida $7$ raqamining xona qiymatini toping.",
      "$700$", "$7000$", "$70$", "$70\\,000$", "B)~$7000$",
      "$27\\,650=2\\cdot10\\,000+7\\cdot1000+6\\cdot100+5\\cdot10+0$. "
      "$7$ minglar xonasida turibdi, demak uning xona qiymati "
      "$7\\cdot1000=7000$.", DK, "25"),
    m(5, 3, "$483\\,912$ sonida $8$ va $9$ raqamlarining xona qiymatlari "
            "ayirmasini toping.",
      "$79\\,100$", "$80\\,900$", "$79\\,000$", "$71\\,000$", "A)~$79\\,100$",
      "$483\\,912=4\\cdot10^5+8\\cdot10^4+3\\cdot10^3+9\\cdot10^2+1\\cdot10+2$. "
      "$8$ ning xona qiymati $8\\cdot10\\,000=80\\,000$, $9$ niki "
      "$9\\cdot100=900$. Ayirma: $80\\,000-900=79\\,100$. "
      "Tekshiramiz: $80\\,000-900=79\\,100$.", DK, "25"),

    # ── 1.7 Raqamlar o'rnini almashtirish ───────────────────────
    m(7, 1, "$47$ sonining raqamlari o'rni almashtirilsa, hosil bo'lgan son "
            "dastlabki sondan qanchaga ortadi?",
      "$27$", "$36$", "$18$", "$9$", "A)~$27$",
      "$47=10\\cdot4+7$, o'rin almashtirilgan son $74=10\\cdot7+4$. "
      "Ayirma: $74-47=27$.", DK, "6-7"),
    m(7, 3, "Ikki xonali sonning raqamlari o'rni almashtirilganda son $36$ ga "
            "ortdi. Sonning raqamlari ayirmasi nechaga teng?",
      "$2$", "$3$", "$4$", "$6$", "C)~$4$",
      "Son $\\overline{ab}=10a+b$, almashtirilgani $10b+a$. "
      "$(10b+a)-(10a+b)=9(b-a)=36 \\Rightarrow b-a=4$.", DK, "6-7"),

    # ── 2.4 Assotsiativlik bilan qulay guruhlash ────────────────
    m(14, 2, "Qulay usulda hisoblang: $4\\cdot17\\cdot25$.",
      "$1700$", "$1400$", "$680$", "$425$", "A)~$1700$",
      "Ko'paytirishning guruhlash xossasidan foydalanamiz: "
      "$4\\cdot17\\cdot25=(4\\cdot25)\\cdot17=100\\cdot17=1700$.", DK, "45-46"),

    # ── 2.6 Yig'indini ayirish xossasi ──────────────────────────
    m(16, 2, "Hisoblang: $845-(245+300)$.",
      "$400$", "$300$", "$500$", "$600$", "B)~$300$",
      "$a-(b+c)=(a-b)-c$ xossasidan: "
      "$845-(245+300)=(845-245)-300=600-300=300$.", DK, "28"),

    # ── 2.9 Ketma-ket bo'lish ───────────────────────────────────
    m(19, 2, "Hisoblang: $720:8:9$.",
      "$10$", "$90$", "$80$", "$8$", "A)~$10$",
      "Qavssiz ifodada bir bosqich amallari chapdan o'ngga bajariladi: "
      "$720:8=90$, \\ $90:9=10$. "
      "Yoki $a:b:c=a:(b\\cdot c)=720:72=10$.", DK, "70"),
    m(19, 3, "Hisoblang: $12\\,600:25:8:9$.",
      "$7$", "$9$", "$14$", "$6$", "A)~$7$",
      "$a:b:c:d=a:(b\\cdot c\\cdot d)$. Maxraj: "
      "$25\\cdot8\\cdot9=200\\cdot9=1800$. "
      "Demak $12\\,600:1800=7$.", DK, "70"),

    # ── 3.2 Raqamlardan eng kichik sonni tuzish ─────────────────
    m(23, 1, "$3$, $7$, $1$, $5$ raqamlaridan (takrorlanmasin) eng kichik "
             "to'rt xonali sonni tuzing.",
      "$1357$", "$1375$", "$3157$", "$1537$", "A)~$1357$",
      "Eng kichik son uchun raqamlar o'sish tartibida joylashtiriladi: "
      "$1<3<5<7$. Demak son $1357$.", DK, "6-7"),
    m(23, 3, "$0$, $4$, $6$, $2$ raqamlaridan (takrorlanmasin) eng kichik "
             "to'rt xonali sonni tuzing.",
      "$0246$", "$2046$", "$2064$", "$2406$", "B)~$2046$",
      "Bosh raqam $0$ bo'la olmaydi, shuning uchun eng kichik nolmas "
      "raqam $2$ ni boshga qo'yamiz. Qolgan $0$, $4$, $6$ raqamlarini "
      "o'sish tartibida yozamiz: $2046$.", DK, "6-7"),

    # ── 3.4 Eng katta va eng kichik son ayirmasi ────────────────
    m(25, 3, "$5$, $2$, $8$ raqamlaridan tuzilgan eng katta va eng kichik "
             "uch xonali sonlar ayirmasini toping (raqamlar takrorlanmasin).",
      "$594$", "$495$", "$693$", "$396$", "A)~$594$",
      "Eng katta son - raqamlar kamayish tartibida: $852$. "
      "Eng kichik son - o'sish tartibida: $258$. "
      "Ayirma: $852-258=594$.", DK, "6-7"),

    # ── 3.5 Takrorlanmas raqamli sonlar sonini sanash ───────────
    m(26, 2, "$1$, $2$, $3$ raqamlaridan nechta uch xonali son tuzish mumkin "
             "(raqamlar takrorlanmasin)?",
      "$3$", "$6$", "$9$", "$27$", "B)~$6$",
      "Birinchi xonaga $3$ ta, ikkinchisiga qolgan $2$ ta, uchinchisiga "
      "$1$ ta raqam mos keladi: $3\\cdot2\\cdot1=6$ ta.", US, "-"),
    m(26, 3, "$1$, $3$, $5$, $7$, $9$ raqamlaridan nechta uch xonali son "
             "tuzish mumkin (raqamlar takrorlanmasin)?",
      "$125$", "$60$", "$120$", "$15$", "B)~$60$",
      "Har xona bittadan raqam «yo'qotadi»: "
      "$5\\cdot4\\cdot3=60$ ta son.", US, "-"),

    # ── 3.6 Nol bilan takrorlanmas raqamli sonlar soni ──────────
    m(27, 3, "$0$, $1$, $2$, $3$ raqamlaridan nechta uch xonali son tuzish "
             "mumkin (raqamlar takrorlanmasin)?",
      "$24$", "$18$", "$27$", "$12$", "B)~$18$",
      "Bosh xona $0$ bo'la olmaydi - unga $3$ ta imkon. "
      "Ikkinchi xonaga qolgan $3$ ta (endi $0$ ham mumkin), "
      "uchinchisiga $2$ ta. Jami $3\\cdot3\\cdot2=18$ ta.", US, "-"),
    m(27, 4, "$0$-$9$ raqamlaridan nechta uch xonali son tuzish mumkin "
             "(raqamlar takrorlanmasin)?",
      "$720$", "$648$", "$900$", "$1000$", "B)~$648$",
      "Bosh xona uchun $0$ dan boshqa $9$ ta imkon. Ikkinchi xona uchun "
      "$0$ ni qo'shib, ishlatilganidan boshqa $9$ ta. Uchinchisiga $8$ ta. "
      "Jami $9\\cdot9\\cdot8=648$ ta.", US, "-"),

    # ── 3.7 Shartli (juft) eng katta sonni tuzish ───────────────
    m(28, 3, "$4$, $7$, $2$, $9$ raqamlaridan eng katta juft to'rt xonali "
             "sonni tuzing (raqamlar takrorlanmasin).",
      "$9742$", "$9724$", "$7942$", "$9472$", "A)~$9742$",
      "Son juft bo'lishi uchun oxirgi raqam juft bo'lishi kerak: $4$ yoki $2$. "
      "Son eng katta bo'lishi uchun kichikroq juft raqam - $2$ oxirga "
      "qo'yiladi. Qolgan $9$, $7$, $4$ kamayish tartibida: $9742$.", US, "-"),

    # ── 3.8 Raqamlar yig'indisi berilgan eng kichik son ─────────
    m(29, 4, "Raqamlari yig'indisi $20$ ga teng bo'lgan eng kichik natural "
             "sonni toping.",
      "$992$", "$389$", "$299$", "$488$", "C)~$299$",
      "Son eng kichik bo'lishi uchun xonalar soni minimal bo'lsin. "
      "Ikki xonada eng ko'pi $9+9=18<20$, demak kamida uch xona kerak. "
      "Uch xonali sonlar orasida eng kichigi uchun bosh raqam minimal "
      "bo'lsin: quyi ikki xonaga $9$ va $9$ yozamiz, bosh raqamga "
      "$20-18=2$ qoladi. Son: $299$.", US, "-"),

    # ── 3.9 Raqamlari har xil ikki xonali sonlar soni ───────────
    m(30, 3, "Nechta ikki xonali sonda raqamlar bir-biridan farq qiladi?",
      "$81$", "$90$", "$72$", "$89$", "A)~$81$",
      "Ikki xonali sonlar $10$ dan $99$ gacha - jami $90$ ta. "
      "Raqamlari teng bo'lganlari: $11,22,\\dots,99$ - $9$ ta. "
      "Demak $90-9=81$ ta.", US, "-"),
    m(30, 4, "Nechta uch xonali sonda barcha raqamlar bir-biridan farq "
             "qiladi?",
      "$720$", "$648$", "$900$", "$504$", "B)~$648$",
      "Bosh xonaga $0$ dan boshqa $9$ ta raqam, ikkinchi xonaga "
      "(endi $0$ ham mumkin) qolgan $9$ ta, uchinchisiga $8$ ta raqam "
      "mos keladi: $9\\cdot9\\cdot8=648$ ta.", US, "-"),

    # ── 4.2 a dan b gacha ketma-ket sonlar yig'indisi ───────────
    m(32, 3, "$20+21+22+\\dots+30$ yig'indisini toping.",
      "$250$", "$275$", "$300$", "$255$", "B)~$275$",
      "Hadlar soni: $30-20+1=11$. "
      "$S=\\dfrac{(20+30)\\cdot11}{2}=\\dfrac{50\\cdot11}{2}=275$.", US, "232-233"),

    # ── 4.3 Juft sonlar yig'indisi ──────────────────────────────
    m(33, 2, "$2+4+6+\\dots+40$ yig'indisini toping.",
      "$400$", "$420$", "$440$", "$380$", "B)~$420$",
      "Bu $2(1+2+\\dots+20)$ ko'rinishida. $n=20$ bo'lgani uchun "
      "$S=n(n+1)=20\\cdot21=420$.", US, "232-233"),
    m(33, 4, "$50$ dan $100$ gacha bo'lgan barcha juft sonlar yig'indisini "
             "toping.",
      "$1950$", "$2000$", "$1900$", "$2050$", "A)~$1950$",
      "Juft sonlar: $50,52,\\dots,100$. Hadlar soni "
      "$n=\\dfrac{100-50}{2}+1=26$. "
      "$S=\\dfrac{50+100}{2}\\cdot26=75\\cdot26=1950$.", US, "232-233"),

    # ── 4.4 Toq sonlar yig'indisi ───────────────────────────────
    m(34, 2, "$1+3+5+\\dots+19$ yig'indisini toping.",
      "$81$", "$90$", "$100$", "$121$", "C)~$100$",
      "Dastlabki $n$ ta toq son yig'indisi $n^2$ ga teng. "
      "$19=2n-1 \\Rightarrow n=10$, demak $S=10^2=100$.", US, "232-233"),
    m(34, 4, "$21+23+25+\\dots+99$ yig'indisini toping.",
      "$2400$", "$2500$", "$2600$", "$2401$", "A)~$2400$",
      "$1+3+\\dots+99=50^2=2500$ va $1+3+\\dots+19=10^2=100$. "
      "Ayiramiz: $2500-100=2400$.", US, "232-233"),

    # ── 4.5 Barcha ikki xonali sonlar yig'indisi ────────────────
    m(35, 3, "Barcha ikki xonali sonlar yig'indisini toping.",
      "$4905$", "$4950$", "$5050$", "$4455$", "A)~$4905$",
      "Sonlar $10$ dan $99$ gacha, hadlar soni $99-10+1=90$. "
      "$S=\\dfrac{(10+99)\\cdot90}{2}=109\\cdot45=4905$.", US, "232-233"),
    m(35, 4, "Barcha uch xonali sonlar yig'indisining raqamlari yig'indisini "
             "toping.",
      "$18$", "$27$", "$24$", "$21$", "B)~$27$",
      "Uch xonali sonlar $100$ dan $999$ gacha, hadlar soni $900$. "
      "$S=\\dfrac{(100+999)\\cdot900}{2}=1099\\cdot450=494\\,550$. "
      "Raqamlari yig'indisi: $4+9+4+5+5+0=27$.", US, "232-233"),

    # ── 4.8 Berilgan sondan boshlab n ta ketma-ket son ──────────
    m(38, 2, "$5$ dan boshlab $6$ ta ketma-ket natural sonning yig'indisini "
             "toping.",
      "$40$", "$45$", "$50$", "$55$", "B)~$45$",
      "$5+6+7+8+9+10=45$. Formulaga ko'ra: "
      "$S=n\\cdot a+\\dfrac{n(n-1)}{2}=6\\cdot5+\\dfrac{6\\cdot5}{2}=30+15=45$.",
      US, "232-233"),
    m(38, 3, "$n$ dan boshlab $10$ ta ketma-ket natural sonning yig'indisi "
             "$205$ ga teng. $n$ ni toping.",
      "$14$", "$16$", "$18$", "$20$", "B)~$16$",
      "$S=10n+\\dfrac{10\\cdot9}{2}=10n+45$. "
      "$10n+45=205 \\Rightarrow 10n=160 \\Rightarrow n=16$.", US, "232-233"),

    # ── 4.9 Raqamlari yig'indisi berilgan ikki xonali sonlar ────
    m(39, 3, "Raqamlari yig'indisi $5$ ga teng bo'lgan nechta ikki xonali "
             "son bor?",
      "$4$", "$5$", "$6$", "$9$", "B)~$5$",
      "$\\overline{ab}$ da $a+b=5$, bunda $a\\geq1$: "
      "$14,\\ 23,\\ 32,\\ 41,\\ 50$ - jami $5$ ta.", US, "-"),
    m(39, 4, "Raqamlari yig'indisi $12$ ga teng bo'lgan nechta ikki xonali "
             "son bor?",
      "$6$", "$7$", "$8$", "$9$", "B)~$7$",
      "$a+b=12$, $1\\leq a\\leq9$, $0\\leq b\\leq9$. "
      "$b=12-a\\leq9 \\Rightarrow a\\geq3$. Demak $a=3,4,\\dots,9$ - "
      "$7$ ta son: $39,48,57,66,75,84,93$.", US, "-"),

    # ── 4.10 Yig'indi berilgan - hadlar sonini topish ───────────
    m(40, 3, "$1+2+3+\\dots+n=210$ bo'lsa, $n$ ni toping.",
      "$18$", "$20$", "$21$", "$24$", "B)~$20$",
      "$\\dfrac{n(n+1)}{2}=210 \\Rightarrow n(n+1)=420$. "
      "$20\\cdot21=420$, demak $n=20$.", US, "232-233"),
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/qoshimcha/topic-170.json")
yol.parent.mkdir(parents=True, exist_ok=True)
yol.write_text(json.dumps({
    "topic_id": 170,
    "izoh": ("Bazada yetishmagan misol turlari uchun to'ldiruvchi misollar. "
             "Manba ustuni: qaysi kitobning qaysi bo'limi asos qilib olingani. "
             "Misollar shu bo'limlardagi qoida va mashq uslubida yozilgan."),
    "misollar": M,
}, ensure_ascii=False, indent=1), encoding="utf-8")
print("saqlandi:", yol, "| misollar:", len(M))
