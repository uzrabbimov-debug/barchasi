# -*- coding: utf-8 -*-
"""172-mavzu: bazadagi misollarga batafsil yechim (3-4-qism)."""
import json
from pathlib import Path

Y = {}

# ── 3-qism: EKUB*EKUK munosabati, o'zaro tub sonlar ─────────────
Y["884"] = [
 r"$15=3\cdot5$, demak $15$ bilan o'zaro tub bo'lish uchun son na $3$ ga, "
 r"na $5$ ga bo'linmasligi kerak.",
 r"$1$ dan $14$ gacha sonlarni ko'ramiz.",
 r"$3$ ga bo'linadiganlar: $3,6,9,12$ -- chiqadi.",
 r"$5$ ga bo'linadiganlar: $5,10$ -- chiqadi.",
 r"Qoladi: $1,2,4,7,8,11,13,14$.",
 r"Yig'indi: $1+2+4+7+8+11+13+14=60$.",
]
Y["21767"] = [
 r"O'zaro tub -- $\text{EKUB}=1$, ya'ni umumiy tub bo'luvchi yo'q.",
 r"$(132;55)$: $132=2^{2}\cdot3\cdot11$, $55=5\cdot11$ -- umumiy $11$.",
 r"$(169;182)$: $169=13^{2}$, $182=2\cdot7\cdot13$ -- umumiy $13$.",
 r"$(141;177)$: $141=3\cdot47$, $177=3\cdot59$ -- umumiy $3$.",
 r"$(77;19)$: $77=7\cdot11$, $19$ -- tub va $77$ ni bo'lmaydi.",
 r"Demak faqat $(77;19)$ o'zaro tub.",
]
Y["731"] = [
 r"Asosiy munosabat: $\text{EKUB}\cdot\text{EKUK}=a\cdot b$.",
 r"Sonlar o'zaro tub bo'lgani uchun $\text{EKUB}=1$.",
 r"Demak $a\cdot b=1\cdot\text{EKUK}$.",
 r"$a\cdot b=84$.",
]
Y["1182"] = [
 r"O'zaro tub sonlar uchun $\text{EKUK}=a\cdot b$, demak $ab=225$.",
 r"$225=3^{2}\cdot5^{2}$. O'zaro tub juftliklar: $(1;225)$ va $(9;25)$.",
 r"$(1;225)$: $1$ ga $3$ qo'shsak $4$, $225$ ga $3$ qo'shsak $228$; "
 r"$\text{EKUK}(4;228)=228$.",
 r"$(9;25)$: yangi sonlar $12$ va $28$; $12=2^{2}\cdot3$, $28=2^{2}\cdot7$.",
 r"$\text{EKUK}(12;28)=2^{2}\cdot3\cdot7=84$.",
 r"Savol shartiga mos javob -- $84$.",
]
Y["722"] = [
 r"Munosabatni to'g'ridan-to'g'ri qo'llaymiz: "
 r"$\text{EKUB}(a;b)\cdot\text{EKUK}(a;b)=a\cdot b$.",
 r"Alohida hisoblash shart emas.",
 r"$12\cdot8=96$.",
 r"Tekshirish: $\text{EKUB}(12;8)=4$, $\text{EKUK}(12;8)=24$; "
 r"$4\cdot24=96$ -- mos.",
]
Y["1113"] = [
 r"Yana o'sha munosabat: ko'paytma sonlarning ko'paytmasiga teng.",
 r"$24\cdot30=720$.",
 r"Tekshirish: $24=2^{3}\cdot3$, $30=2\cdot3\cdot5$; "
 r"$\text{EKUB}=6$, $\text{EKUK}=120$.",
 r"$6\cdot120=720$ -- to'g'ri.",
]
Y["1122"] = [
 r"$\text{EKUB}(a;b)\cdot\text{EKUK}(a;b)=a\cdot b$ munosabatidan boshlaymiz.",
 r"Shartga ko'ra $\text{EKUB}=c$.",
 r"$c\cdot\text{EKUK}=a\cdot b$.",
 r"Bundan $\text{EKUK}=\dfrac{ab}{c}$.",
]
Y["729"] = [
 r"$\text{EKUB}=\dfrac{a\cdot b}{\text{EKUK}}$ formulasidan foydalanamiz.",
 r"$a\cdot b=2400$, \ $\text{EKUK}=120$.",
 r"$\text{EKUB}=\dfrac{2400}{120}=20$.",
]
Y["730"] = [
 r"$\text{EKUB}=\dfrac{a\cdot b}{\text{EKUK}}$.",
 r"$\text{EKUB}=\dfrac{864}{72}=12$.",
]
Y["755"] = [
 r"$d=\text{EKUB}(2n+3;\,3n+4)$ deylik.",
 r"$d$ ikkala sonni ham bo'lgani uchun ularning istalgan butun chiziqli "
 r"birikmasini ham bo'ladi.",
 r"Birikma tuzamiz: $3(2n+3)-2(3n+4)=6n+9-6n-8=1$.",
 r"Demak $d$ soni $1$ ni bo'ladi.",
 r"Bu faqat $d=1$ da mumkin -- sonlar har qanday $n$ da o'zaro tub.",
]
Y["1100"] = [
 r"Munosabatdan ko'paytmani topamiz: $a\cdot b=\text{EKUB}\cdot\text{EKUK}$.",
 r"$a\cdot b=5\cdot75=375$.",
 r"Bir son ma'lum: $a=15$.",
 r"$b=\dfrac{375}{15}=25$.",
 r"Tekshirish: $\text{EKUB}(15;25)=5$, $\text{EKUK}(15;25)=75$ -- mos.",
]
Y["1119"] = [
 r"$34=2\cdot17$, \ $51=3\cdot17$.",
 r"Bu ikkisining EKUKi: $2\cdot3\cdot17=102$.",
 r"Talab qilingan umumiy EKUK $510=2\cdot3\cdot5\cdot17$ -- unda qo'shimcha "
 r"$5$ ko'paytuvchi bor.",
 r"Demak $x$ da $5$ bo'lishi shart; EKUB $17$ bo'lishi uchun $x$ da $17$ ham kerak.",
 r"Eng kichik shunday son: $x=5\cdot17=85$.",
]
Y["1196"] = [
 r"Sonlar o'zaro tub, demak $\text{EKUB}=1$.",
 r"Shart: $\text{EKUB}+\text{EKUK}=197$, bundan $\text{EKUK}=196$.",
 r"O'zaro tub sonlar uchun $\text{EKUK}=ab$, demak $ab=196=2^{2}\cdot7^{2}$.",
 r"Ikkalasi ham $1$ dan farqli va o'zaro tub bo'lishi kerak: $a=4$, $b=49$.",
 r"($2$ va $98$ bo'lmaydi -- ular o'zaro tub emas.)",
 r"Yig'indi: $4+49=53$.",
]
Y["746"] = [
 r"$\text{EKUB}=\dfrac{xy}{\text{EKUK}}=\dfrac{1920}{240}=8$.",
 r"$x=8a$, $y=8b$ deb yozamiz, bunda $(a;b)=1$.",
 r"$xy=64ab=1920$, demak $ab=30$.",
 r"$30$ ni o'zaro tub juftlikka yoyamiz: $(1;30)$, $(2;15)$, $(3;10)$, $(5;6)$.",
 r"Mos sonlar: $(8;240)$, $(16;120)$, $(24;80)$, $(40;48)$.",
]
Y["756"] = [
 r"$7a=8b$ dan $\dfrac{a}{b}=\dfrac{8}{7}$.",
 r"$(8;7)=1$, ya'ni kasr qisqarmaydi.",
 r"$a$ va $b$ ham o'zaro tub bo'lgani uchun ular aynan $a=8$, $b=7$.",
 r"(Agar $a=16$, $b=14$ bo'lsa, ular o'zaro tub bo'lmasdi.)",
 r"$a+b=8+7=15$.",
]

# ── 4-qism: ko'paytmasi/yig'indisi berilgan holatlar ────────────
Y["14608"] = [
 r"$d=\text{EKUB}(A;B)$ bo'lsa, $d$ soni $A$ ni ham, $B$ ni ham bo'ladi.",
 r"Demak $d^{2}$ soni $A\cdot B$ ni bo'ladi.",
 r"$AB=3^{4}\cdot5^{2}\cdot7^{3}\cdot11$.",
 r"$d^{2}$ da har bir tubning darajasi juft bo'lishi kerak va $AB$ dagidan "
 r"oshmasligi shart.",
 r"$3$: $4/2=2$; \ $5$: $2/2=1$; \ $7$: $3/2$ dan butun qismi $1$; "
 r"\ $11$: $1/2$ dan $0$.",
 r"$d=3^{2}\cdot5\cdot7=315$.",
]
Y["13351"] = [
 r"Xuddi shu mulohaza: $d=\text{EKUB}$ bo'lsa $d^{2}\mid ab$.",
 r"$ab=3^{4}\cdot5^{2}\cdot7^{3}\cdot11$.",
 r"Har tubning darajasini ikkiga bo'lib, butun qismini olamiz.",
 r"$3^{2}\cdot5^{1}\cdot7^{1}=9\cdot5\cdot7=315$.",
 r"$11$ ning darajasi $1$, ikkiga bo'linmaydi -- kirmaydi.",
]
Y["3521"] = [
 r"EKUB eng kichik bo'lishi uchun sonlarda umumiy tub bo'lmasin.",
 r"Buning uchun har bir tubning butun darajasini bitta songa beramiz.",
 r"$ab=2^{3}\cdot5^{3}\cdot7^{2}$; masalan $a=2^{3}\cdot5^{3}\cdot7^{2}$, $b=1$.",
 r"U holda $\text{EKUB}(a;1)=1$.",
 r"Demak eng kichik qiymat $1$.",
]
Y["727"] = [
 r"$\text{EKUK}=\dfrac{a\cdot b}{\text{EKUB}}$.",
 r"$\text{EKUK}=\dfrac{720}{12}=60$.",
]
Y["728"] = [
 r"$\text{EKUK}=\dfrac{a\cdot b}{\text{EKUB}}$.",
 r"$\text{EKUK}=\dfrac{7200}{10}=720$.",
]
Y["725"] = [
 r"Munosabat: $a\cdot b=\text{EKUB}\cdot\text{EKUK}$.",
 r"$a\cdot b=6\cdot72=432$.",
]
Y["1190"] = [
 r"$d=\text{EKUB}$, $K=\text{EKUK}$ deylik; shartga ko'ra $K=6d$.",
 r"Yig'indi: $d+6d=84$, ya'ni $7d=84$.",
 r"$d=12$, demak $K=72$.",
 r"$a\cdot b=d\cdot K=12\cdot72=864$.",
]
Y["4035"] = [
 r"Har bir tub $p$ uchun $a$ va $b$ dagi darajalar yig'indisi berilgan "
 r"darajaga teng: $e_1+e_2=e$.",
 r"EKUK da esa $\max(e_1,e_2)$ olinadi.",
 r"$\max$ eng kichik bo'lishi uchun darajani ikkiga teng bo'lish kerak.",
 r"$ab=2^{3}\cdot3^{5}\cdot7^{2}$: $2$ uchun $\max$ eng kamida $2$; "
 r"$3$ uchun $3$; $7$ uchun $1$.",
 r"$\text{EKUK}_{\min}=2^{2}\cdot3^{3}\cdot7=4\cdot27\cdot7=756$.",
]
Y["1012"] = [
 r"Yig'indi qat'iy bo'lganda ko'paytma sonlar bir-biriga yaqinlashganda kattalashadi.",
 r"$m+n=20$ va $(m;n)=1$ bo'lishi kerak.",
 r"$10+10$: ko'paytma $100$, lekin $(10;10)=10\neq1$ -- yaramaydi.",
 r"$9+11$: $(9;11)=1$ -- mos; ko'paytma $99$.",
 r"Demak eng katta qiymat $99$.",
]
Y["1115"] = [
 r"O'zaro tub sonlar uchun $\text{EKUK}=ab$.",
 r"$a+b=36$ da ko'paytma sonlar yaqinlashganda kattalashadi.",
 r"$18+18$: $(18;18)=18$ -- o'zaro tub emas.",
 r"$17+19$: $(17;19)=1$ -- mos.",
 r"$\text{EKUK}=17\cdot19=323$.",
]
Y["161"] = [
 r"$\text{EKUB}(x;y)=12$ bo'lgani uchun $x=12m$, $y=12n$, bunda $(m;n)=1$.",
 r"Yig'indi: $12m+12n=144$, demak $m+n=12$.",
 r"Endi $m+n=12$ va $(m;n)=1$ shartini qanoatlantiruvchi juftliklarni sanaymiz.",
 r"$(1;11)$, $(5;7)$, $(7;5)$, $(11;1)$ -- $m$ va $n$ ning ikkalasi ham "
 r"$12$ bilan umumiy bo'luvchiga ega bo'lmasligi kerak.",
 r"Tartiblangan juftliklar $4$ ta.",
]
Y["741"] = [
 r"$x=9a$, $y=9b$, bunda $(a;b)=1$.",
 r"$x+y=99$ dan $9a+9b=99$, ya'ni $a+b=11$.",
 r"$11$ tub son, shuning uchun $a$ va $b$ ning har qanday juftligi o'zaro tub.",
 r"$a=1,\dots,10$ va $b=11-a$.",
 r"Sonlar: $\{9;90\}$, $\{18;81\}$, $\{27;72\}$, $\{36;63\}$, $\{45;54\}$ "
 r"va ularning o'rin almashgan variantlari.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-172.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
