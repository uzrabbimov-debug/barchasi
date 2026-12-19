# -*- coding: utf-8 -*-
"""175-mavzu: bazadagi misollarga batafsil yechim."""
import json
from pathlib import Path

Y = {}

# ── 1-qism: qisqartirish, umumiy maxraj, taqqoslash ─────────────
Y["1481"] = [
 r"Surat va maxrajning umumiy bo'luvchisini izlaymiz.",
 r"$10=2\cdot5$, \ $24=2^{3}\cdot3$.",
 r"Umumiy ko'paytuvchi faqat $2$, ya'ni $\text{EKUB}(10;24)=2$.",
 r"$\dfrac{10:2}{24:2}=\dfrac{5}{12}$.",
 r"$5$ va $12$ o'zaro tub -- kasr qisqarmas holga keldi.",
]
Y["2824"] = [
 r"Berilgan kasrni qisqarmas holga keltiramiz.",
 r"$120=2^{3}\cdot3\cdot5$, \ $168=2^{3}\cdot3\cdot7$; $\text{EKUB}=24$.",
 r"$\dfrac{120}{168}=\dfrac{5}{7}$.",
 r"Endi variantlarni tekshiramiz: qaysi biri $\dfrac{5}{7}$ ga teng emas.",
 r"$\dfrac{30}{42}=\dfrac{5}{7}$ (bo'ldi $6$ ga); $\dfrac{60}{84}=\dfrac{5}{7}$.",
 r"Teng bo'lmagani javob bo'ladi.",
]
Y["1489"] = [
 r"Ikkala sonni tub ko'paytuvchilarga ajratamiz.",
 r"$248=2^{3}\cdot31$.",
 r"$930=2\cdot3\cdot5\cdot31$.",
 r"Umumiy: $2\cdot31=62$, ya'ni $\text{EKUB}=62$.",
 r"$\dfrac{248:62}{930:62}=\dfrac{4}{15}$.",
]
Y["1497"] = [
 r"$2160=2^{4}\cdot3^{3}\cdot5$.",
 r"$2520=2^{3}\cdot3^{2}\cdot5\cdot7$.",
 r"Umumiy tublarning eng kichik darajalari: $2^{3}\cdot3^{2}\cdot5=360$.",
 r"$\dfrac{2160:360}{2520:360}=\dfrac{6}{7}$.",
]
Y["1543"] = [
 r"Umumiy maxraj -- maxrajlarning EKUKi.",
 r"$6=2\cdot3$, \ $8=2^{3}$; \ $\text{EKUK}=2^{3}\cdot3=24$.",
 r"Qo'shimcha ko'paytuvchilar: $24:6=4$ va $24:8=3$.",
 r"$\dfrac{5}{6}=\dfrac{5\cdot4}{24}=\dfrac{20}{24}$; "
 r"\ $\dfrac{7}{8}=\dfrac{7\cdot3}{24}=\dfrac{21}{24}$.",
]
Y["20253"] = [
 r"Avval qavs ichini bitta kasrga keltiramiz.",
 r"$\text{EKUK}(4;6;15)=60$.",
 r"$\dfrac14+\dfrac16+\dfrac1{15}=\dfrac{15+10+4}{60}=\dfrac{29}{60}$.",
 r"$\dfrac{29}{60}\cdot A$ butun bo'lishi kerak.",
 r"$29$ tub va $60$ bilan o'zaro tub, shuning uchun $A$ soni $60$ ga "
 r"bo'linishi shart.",
 r"Eng kichigi: $A=60$.",
]
Y["1581"] = [
 r"Maxrajlar $3$ va $6$; $6$ soni $3$ ga bo'linadi, demak umumiy maxraj $6$.",
 r"$\dfrac{2}{3}=\dfrac{4}{6}$.",
 r"Endi suratlarni solishtiramiz: $4<5$.",
 r"Demak $a<b$.",
]
Y["1587"] = [
 r"Maxrajlar katta, umumiy maxrajga keltirish uzoq -- krest-nakrest "
 r"usulidan foydalanamiz.",
 r"$\dfrac{a}{b}$ va $\dfrac{c}{d}$ uchun $ad$ bilan $bc$ taqqoslanadi.",
 r"$6\cdot21=126$ va $2\cdot49=98$.",
 r"$126>98$, demak $a>b$.",
 r"(Bu usul faqat musbat kasrlar uchun ishlaydi.)",
]
Y["1445"] = [
 r"Kasr $\dfrac{n}{4}$ ko'rinishida bo'lsin.",
 r"Shart: $1<\dfrac{n}{4}<4$.",
 r"Barcha tomonni $4$ ga ko'paytiramiz: $4<n<16$.",
 r"$n$ butun: $5,6,\dots,15$ -- jami $11$ ta.",
]
Y["1711"] = [
 r"Kasr $\dfrac{9}{n}$ ko'rinishida.",
 r"Birinchi shart: $\dfrac{9}{n}>\dfrac{11}{28}$ $\Rightarrow$ "
 r"$252>11n$ $\Rightarrow$ $n<22{,}9$.",
 r"Ikkinchi shart: $\dfrac{9}{n}<\dfrac{26}{3}$ $\Rightarrow$ $27<26n$ "
 r"$\Rightarrow$ $n>1{,}03$.",
 r"Demak $n=2,3,\dots,22$.",
 r"Qisqarmas bo'lishi uchun $n$ soni $9$ bilan o'zaro tub, ya'ni $3$ ga "
 r"bo'linmasligi kerak -- $3,6,9,12,15,18,21$ chiqadi.",
 r"$21-7=14$ ta kasr qoladi.",
]
Y["1307"] = [
 r"Manfiy kasrlarni taqqoslashda moduli katta bo'lgani \emph{kichik} bo'ladi.",
 r"Modullarni solishtiramiz: $\dfrac{3}{5}=0{,}6$; "
 r"$\dfrac{6}{9}=\dfrac{2}{3}\approx0{,}667$; $\dfrac{5}{8}=0{,}625$.",
 r"Modul bo'yicha o'sish: $0{,}6<0{,}625<0{,}667$.",
 r"Manfiylarda tartib teskarilanadi: $-0{,}667<-0{,}625<-0{,}6$.",
 r"Demak $b<c<a$.",
]
Y["1611"] = [
 r"Avval $c$ ni soddalashtiramiz: surat va maxraj bir xil, demak $c=1$.",
 r"$a$ va $b$ da surat maxrajdan kichik, demak ikkalasi ham $1$ dan kichik.",
 r"$a$ va $b$ ni taqqoslash uchun har birini $1$ ga to'ldirib ko'ramiz.",
 r"Maxraj kattalashganda $\dfrac{10^{n}+1}{10^{n+1}+1}$ ko'rinishdagi kasr "
 r"$\dfrac{1}{10}$ ga yaqinlashadi va ortadi.",
 r"Demak $a<b<c$.",
]

# ── 2-qism: to'rt amal ──────────────────────────────────────────
Y["1273"] = [
 r"Bir xil maxrajli hadlarni juftlab qo'shamiz -- umumiy maxraj izlash "
 r"shart emas.",
 r"$A+B=\dfrac{2+31}{11}+\dfrac{4+22}{13}-\dfrac{5+12}{17}$.",
 r"$=\dfrac{33}{11}+\dfrac{26}{13}-\dfrac{17}{17}$.",
 r"$=3+2-1$.",
 r"$=4$.",
]
Y["1312"] = [
 r"Har qavs bir xil maxrajli kasrlar yig'indisi.",
 r"Maxraji $n$ bo'lgan qavs: $\dfrac{1+2+\dots+n}{n}=\dfrac{n(n+1)}{2n}"
 r"=\dfrac{n+1}{2}$.",
 r"Demak har qavs $\dfrac{n+1}{2}$ ga teng.",
 r"Qavslarni $n=3$ dan boshlab qo'shamiz.",
 r"Yig'indi arifmetik progressiya bo'lib chiqadi.",
]
Y["1645"] = [
 r"Butun sonni kasrga aylantiramiz: $2=\dfrac{14}{7}$.",
 r"$\dfrac{14}{7}-\dfrac{4}{7}=\dfrac{10}{7}$.",
 r"Noto'g'ri kasrni aralash songa: $10=7\cdot1+3$.",
 r"$\dfrac{10}{7}=1\dfrac{3}{7}$.",
]
Y["2388"] = [
 r"Butun ish $1$ deb olinadi.",
 r"Bajarilgan qism: $\dfrac{1}{3}+\dfrac{1}{4}$.",
 r"Umumiy maxraj $12$: $\dfrac{4}{12}+\dfrac{3}{12}=\dfrac{7}{12}$.",
 r"Qolgan qism: $1-\dfrac{7}{12}=\dfrac{5}{12}$.",
]
Y["1617"] = [
 r"$\text{EKUK}(8;12)=24$.",
 r"$\dfrac{5}{8}=\dfrac{15}{24}$, \ $\dfrac{7}{12}=\dfrac{14}{24}$.",
 r"$\dfrac{15+14}{24}=\dfrac{29}{24}$.",
 r"Aralash songa: $29=24+5$ $\Rightarrow$ $1\dfrac{5}{24}$.",
]
Y["13340"] = [
 r"Maxrajlarni ajratamiz: $30=2\cdot3\cdot5$, $60=2^{2}\cdot3\cdot5$, "
 r"$100=2^{2}\cdot5^{2}$, $150=2\cdot3\cdot5^{2}$, $210=2\cdot3\cdot5\cdot7$.",
 r"$\text{EKUK}=2^{2}\cdot3\cdot5^{2}\cdot7=2100$.",
 r"Qo'shimcha ko'paytuvchilar: $70, 35, 21, 14, 10$.",
 r"Suratlar yig'indisi: $70+35+21+14+10=150$.",
 r"$\dfrac{150}{2100}=\dfrac{1}{14}$.",
]
Y["1618"] = [
 r"$\text{EKUK}(3;40)=120$ (maxrajlar o'zaro tub, ko'paytmasi olinadi).",
 r"$\dfrac{2}{3}=\dfrac{80}{120}$, \ $\dfrac{21}{40}=\dfrac{63}{120}$.",
 r"$\dfrac{80-63}{120}=\dfrac{17}{120}$.",
]
Y["1619"] = [
 r"$5$ va $8$ o'zaro tub, umumiy maxraj $40$.",
 r"$\dfrac{4}{5}=\dfrac{32}{40}$, \ $\dfrac{3}{8}=\dfrac{15}{40}$.",
 r"$\dfrac{32-15}{40}=\dfrac{17}{40}$.",
]
Y["1586"] = [
 r"Ko'paytirishdan \emph{oldin} qisqartirish qulay.",
 r"$\dfrac{5}{12}\cdot\dfrac{28}{75}$: $5$ va $75$ ni $5$ ga qisqartiramiz "
 r"$\Rightarrow$ $\dfrac{1}{12}\cdot\dfrac{28}{15}$.",
 r"$28$ va $12$ ni $4$ ga qisqartiramiz $\Rightarrow$ "
 r"$\dfrac{1}{3}\cdot\dfrac{7}{15}$.",
 r"$=\dfrac{7}{45}$.",
]
Y["11993"] = [
 r"Har qadamda \emph{zarar yetmagan} ulushni ko'paytiramiz.",
 r"$1$-sekund: yarmi ketdi, qoldi $\dfrac{1}{2}$.",
 r"$2$-sekund: qolganining $\dfrac14$ i ketdi, qoldi $\dfrac{3}{4}$ qismi.",
 r"$3$-sekund: qoldi $\dfrac{4}{5}$ qismi -- va hokazo.",
 r"Umumiy qolgan ulush: $\dfrac12\cdot\dfrac34\cdot\dfrac45\cdots$ -- "
 r"ketma-ket qisqarib boradi (teleskopik ko'paytma).",
]
Y["1595"] = [
 r"Bo'lish -- teskarisiga ko'paytirish.",
 r"$\dfrac{6}{25}:\dfrac{12}{35}=\dfrac{6}{25}\cdot\dfrac{35}{12}$.",
 r"$6$ va $12$ ni $6$ ga; $35$ va $25$ ni $5$ ga qisqartiramiz.",
 r"$=\dfrac{1}{5}\cdot\dfrac{7}{2}=\dfrac{7}{10}$.",
]
Y["2131"] = [
 r"Ikkala kasr ham manfiy: $(-):(-)=(+)$, demak natija musbat.",
 r"$\dfrac{5}{4}:\dfrac{11}{8}=\dfrac{5}{4}\cdot\dfrac{8}{11}$.",
 r"$8$ va $4$ ni qisqartiramiz: $\dfrac{5}{1}\cdot\dfrac{2}{11}$.",
 r"$=\dfrac{10}{11}$.",
]
Y["1677"] = [
 r"Qavs ichini hisoblaymiz: butunlar $1+2=3$.",
 r"Kasr qismlar: $\text{EKUK}(20;12)=60$; "
 r"$\dfrac{9}{60}+\dfrac{25}{60}=\dfrac{34}{60}=\dfrac{17}{30}$.",
 r"Qavs: $3\dfrac{17}{30}=\dfrac{107}{30}$.",
 r"$\dfrac{107}{30}\cdot120=107\cdot4=428$.",
]
Y["20456"] = [
 r"Ichkaridan boshlaymiz: $0{,}36:0{,}6=0{,}6$.",
 r"$\dfrac34-0{,}6=0{,}75-0{,}6=0{,}15$.",
 r"$7{,}5\cdot0{,}028=0{,}21$; \ $0{,}21:0{,}15=1{,}4$.",
 r"Ikkinchi qavsni alohida hisoblaymiz va ayiramiz.",
 r"Natija variantlar bilan solishtiriladi.",
]
Y["1449"] = [
 r"Krest-nakrest ko'paytiramiz: $5(a-b)=3(a+b)$.",
 r"Qavslarni ochamiz: $5a-5b=3a+3b$.",
 r"$a$ larni chapga, $b$ larni o'ngga: $2a=8b$.",
 r"$\dfrac{a}{b}=4$.",
]
Y["1675"] = [
 r"Surat va maxrajni alohida hisoblaymiz; umumiy maxraj $199\cdot200=39800$.",
 r"Surat: $\dfrac{200+199}{39800}=\dfrac{399}{39800}$.",
 r"Maxraj: $\dfrac{200-199}{39800}=\dfrac{1}{39800}$.",
 r"Bo'lish: $\dfrac{399}{39800}\cdot\dfrac{39800}{1}=399$.",
 r"Umumiy maxraj qisqarib ketdi -- shuning uchun uni hisoblash ham shart emas.",
]

# ── 3-qism: aralash sonlar va murakkab kasrlar ─────────────────
Y["1502"] = [
 r"Aralash sondan noto'g'ri kasrga: butunni maxrajga ko'paytirib suratga "
 r"qo'shamiz.",
 r"$2\dfrac{1}{8}=\dfrac{2\cdot8+1}{8}$.",
 r"$=\dfrac{17}{8}$.",
]
Y["1521"] = [
 r"$14\dfrac{3}{11}=\dfrac{14\cdot11+3}{11}$.",
 r"$14\cdot11=154$; \ $154+3=157$.",
 r"$=\dfrac{157}{11}$.",
]
Y["1523"] = [
 r"Suratni maxrajga qoldiqli bo'lamiz.",
 r"$41:10=4$, qoldiq $1$.",
 r"To'liqsiz bo'linma -- butun qism, qoldiq -- yangi surat.",
 r"$\dfrac{41}{10}=4\dfrac{1}{10}$.",
]
Y["1541"] = [
 r"$1001$ ni $101$ ga bo'lamiz.",
 r"$101\cdot9=909$; \ $1001-909=92$.",
 r"$101\cdot10=1010>1001$ -- demak butun qism $9$.",
 r"$\dfrac{1001}{101}=9\dfrac{92}{101}$.",
]
Y["1631"] = [
 r"Maxrajlar bir xil, kasr qismlarni qo'shamiz.",
 r"$\dfrac{45}{49}+\dfrac{4}{49}=\dfrac{49}{49}=1$.",
 r"Butun qismga qo'shamiz: $1+1=2$.",
]
Y["1636"] = [
 r"Butun qismlar: $1+3=4$.",
 r"Kasr qismlar: $\dfrac{19}{20}+\dfrac{7}{20}=\dfrac{26}{20}$.",
 r"Noto'g'ri kasr chiqdi -- butun qismini ajratamiz: "
 r"$\dfrac{26}{20}=1\dfrac{6}{20}=1\dfrac{3}{10}$.",
 r"Butunga qo'shamiz: $4+1=5$.",
 r"Natija: $5\dfrac{3}{10}$.",
]
Y["1478"] = [
 r"Eng katta uch xonali natural son -- $999$.",
 r"$2\dfrac{1}{4}+n=999$.",
 r"$n=999-2\dfrac{1}{4}$.",
 r"Butundan qarz olamiz: $999=998\dfrac{4}{4}$.",
 r"$998\dfrac{4}{4}-2\dfrac{1}{4}=996\dfrac{3}{4}$.",
]
Y["1644"] = [
 r"Kasr qismlarni solishtiramiz: $\dfrac{1}{9}<\dfrac{7}{9}$ -- ayirib "
 r"bo'lmaydi.",
 r"Butundan bir birlik qarz olamiz: $12\dfrac{1}{9}=11\dfrac{10}{9}$.",
 r"Butunlar: $11-7=4$.",
 r"Kasrlar: $\dfrac{10}{9}-\dfrac{7}{9}=\dfrac{3}{9}=\dfrac{1}{3}$.",
 r"Natija: $4\dfrac{1}{3}$.",
]
Y["1408"] = [
 r"«$3\dfrac14$ marta ortdi» degani yangi qiymat $3\dfrac14$ ga "
 r"ko'paytirilgan demakdir.",
 r"Aralash sonlarni noto'g'ri kasrga o'tkazamiz: $\dfrac{17}{3}$ va "
 r"$\dfrac{13}{4}$.",
 r"Yangi qiymat: $\dfrac{17}{3}\cdot\dfrac{13}{4}=\dfrac{221}{12}$.",
 r"«Qanchaga ortgan» -- ayirma: $\dfrac{221}{12}-\dfrac{17}{3}"
 r"=\dfrac{221-68}{12}=\dfrac{153}{12}$.",
 r"$=\dfrac{51}{4}=12\dfrac{3}{4}$.",
]
Y["1714"] = [
 r"Aralash sonlarni noto'g'ri kasrga o'tkazamiz (maxraj hamma joyda $9$).",
 r"$102\dfrac49=\dfrac{922}{9}$, $100\dfrac19=\dfrac{901}{9}$, "
 r"$101\dfrac49=\dfrac{913}{9}$, $101\dfrac19=\dfrac{910}{9}$.",
 r"Ifoda: $\dfrac{922\cdot901-913\cdot910}{81}$.",
 r"$922\cdot901=830\,722$; \ $913\cdot910=830\,830$.",
 r"$\dfrac{830\,722-830\,830}{81}=\dfrac{-108}{81}=-\dfrac{4}{3}$.",
]
Y["1599"] = [
 r"Aralash sonlarni noto'g'ri kasrga aylantiramiz.",
 r"$2\dfrac{4}{11}=\dfrac{26}{11}$, \ $1\dfrac{7}{45}=\dfrac{52}{45}$.",
 r"Bo'lish -- teskarisiga ko'paytirish: "
 r"$\dfrac{26}{11}\cdot\dfrac{45}{52}$.",
 r"$26$ va $52$ ni $26$ ga qisqartiramiz: $\dfrac{1}{11}\cdot\dfrac{45}{2}$.",
 r"$=\dfrac{45}{22}=2\dfrac{1}{22}$.",
]
Y["2132"] = [
 r"Ishora: musbatni manfiyga bo'lsak, natija manfiy.",
 r"$28\dfrac{4}{5}=\dfrac{144}{5}$, \ $13\dfrac{5}{7}=\dfrac{96}{7}$.",
 r"$\dfrac{144}{5}\cdot\dfrac{7}{96}$: $144$ va $96$ ni $48$ ga "
 r"qisqartiramiz $\Rightarrow$ $\dfrac{3}{5}\cdot\dfrac{7}{2}$.",
 r"$=\dfrac{21}{10}=2{,}1$.",
 r"Ishora bilan: $-2{,}1$.",
]
Y["1318"] = [
 r"Ko'p qavatli kasr -- bo'lish belgisi.",
 r"$\dfrac{5/4}{3}=\dfrac{5}{4}:3=\dfrac{5}{12}$.",
 r"$\dfrac{5}{4/3}=5:\dfrac{4}{3}=5\cdot\dfrac{3}{4}=\dfrac{15}{4}$.",
 r"Qo'shamiz: umumiy maxraj $12$; $\dfrac{5}{12}+\dfrac{45}{12}"
 r"=\dfrac{50}{12}=\dfrac{25}{6}$.",
]
Y["1440"] = [
 r"Ichkaridan boshlaymiz: $2^{-1}=\dfrac12$, demak $1-2^{-1}=\dfrac12$.",
 r"$\dfrac{1}{1/2}=2$.",
 r"Birinchi had: $\dfrac{1}{1-2}=-1$.",
 r"Ikkinchi had: $\dfrac{1}{1+2}=\dfrac13$.",
 r"$-1-\dfrac13+\dfrac{14}{15}=-\dfrac{15+5-14}{15}=-\dfrac{6}{15}"
 r"=-\dfrac{2}{5}$.",
]
Y["10781"] = [
 r"Surat va maxrajni alohida hisoblaymiz.",
 r"Surat: $\dfrac{2+4+6+8+10+12}{7}=\dfrac{42}{7}=6$.",
 r"Maxraj: $1+2+3+4=10$.",
 r"Katta kasr: $\dfrac{6}{10}=\dfrac{3}{5}$.",
 r"$\dfrac{3}{5}:\dfrac{3}{5}=1$.",
]
Y["1716"] = [
 r"Eng ichkaridan boshlaymiz: $1+\dfrac15=\dfrac65$.",
 r"$\dfrac{6/5}{2}=\dfrac{6}{10}=\dfrac35$.",
 r"$\dfrac47+\dfrac35=\dfrac{20+21}{35}=\dfrac{41}{35}$.",
 r"Katta maxraj: $\dfrac{41/35}{3/70}=\dfrac{41}{35}\cdot\dfrac{70}{3}"
 r"=\dfrac{82}{3}$.",
 r"$\dfrac57:\dfrac{82}{3}=\dfrac57\cdot\dfrac{3}{82}=\dfrac{15}{574}$.",
]
Y["1308"] = [
 r"Uzluksiz kasr pastdan yuqoriga hisoblanadi.",
 r"Eng quyi qavat: $3-\dfrac{3}{5}=\dfrac{12}{5}$.",
 r"$\dfrac{4}{12/5}=4\cdot\dfrac{5}{12}=\dfrac{5}{3}$.",
 r"Keyingi qavat: $2+\dfrac53=\dfrac{11}{3}$.",
 r"$\dfrac{2}{11/3}=\dfrac{6}{11}$; \ $2+\dfrac{6}{11}=2\dfrac{6}{11}$.",
]
Y["15056"] = [
 r"Cheksiz uzluksiz kasrda ichki qism butun ifodaga teng bo'ladi.",
 r"Butun ifoda $9$ ga teng, demak ichki maxraj ham $9$.",
 r"$x+\dfrac{18}{9}=9$.",
 r"$x+2=9$.",
 r"$x=7$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-175.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
