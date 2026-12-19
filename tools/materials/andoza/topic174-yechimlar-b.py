# -*- coding: utf-8 -*-
"""174-mavzu: bazadagi misollarga batafsil yechim (2-qism)."""
import json
from pathlib import Path

Y = {}

Y["304"] = [
 r"Avval faktoriallarni hisoblaymiz: $4!=24$, \ $5!=120$.",
 r"Demak ifoda $24^{120}$ ga teng.",
 r"Oxirgi raqam faqat asosning oxirgi raqamiga bog'liq: $24\to4$.",
 r"$4$ ning davri: toq darajada $4$, juft darajada $6$.",
 r"$120$ -- juft $\Rightarrow$ oxirgi raqam $6$.",
]
Y["1269"] = [
 r"$29^{30}$ va $9^{30}$ bir xil raqam bilan tugaydi.",
 r"$9$ ning davri uzunligi $2$: toq darajada $9$, juft darajada $1$.",
 r"$30$ -- juft.",
 r"Javob: $1$.",
]
Y["1272"] = [
 r"Har bir qo'shiluvchini alohida ko'ramiz.",
 r"$34^{43}\to4^{43}$: $4$ ning davri $2$; $43$ toq $\Rightarrow$ $4$.",
 r"$43^{34}\to3^{34}$: $3$ davri $(3,9,7,1)$; "
 r"$34=4\cdot8+2$ $\Rightarrow$ $9$.",
 r"Yig'indi: $4+9=13$.",
 r"Oxirgi raqam: $3$.",
]
Y["1358"] = [
 r"To'rtinchi darajaning oxirgi raqamlarini ro'yxatlaymiz.",
 r"$1^{4}=1$, $2^{4}=16\to6$, $3^{4}=81\to1$, $4^{4}=256\to6$, "
 r"$5^{4}\to5$.",
 r"$6^{4}\to6$, $7^{4}=2401\to1$, $8^{4}=4096\to6$, $9^{4}\to1$, $0^{4}=0$.",
 r"Demak $x^{4}$ faqat $0,1,5,6$ bilan tugaydi.",
 r"Ikkita shunday sonning yig'indisi mumkin bo'lgan oxirgi raqamlarni "
 r"beradi -- variantlardan mos keladigani tanlanadi.",
]
Y["1291"] = [
 r"$21^{2121}\to1^{2121}$: $1$ ning har qanday darajasi $1$ bilan tugaydi.",
 r"$17^{1717}\to7^{1717}$: $7$ davri $(7,9,3,1)$.",
 r"$1717=4\cdot429+1$ $\Rightarrow$ $1$-had $=7$.",
 r"Ayirma: $1-7$ -- yetmaydi, $11-7=4$.",
 r"Javob: $4$.",
]
Y["908"] = [
 r"Faqat asoslarning oxirgi raqamlari muhim.",
 r"$2017^{2018}\to7^{2018}$: $2018=4\cdot504+2$ $\Rightarrow$ $9$.",
 r"$2018^{2017}\to8^{2017}$: $2017=4\cdot504+1$ $\Rightarrow$ $8$.",
 r"Birinchi ko'paytma: $9\cdot8=72\to2$.",
 r"$2016^{2016}\to6$ (har doim $6$); $2015^{2019}\to5$; "
 r"ikkinchi ko'paytma $6\cdot5=30\to0$.",
 r"Ayirma: $2-0=2$.",
]
Y["1338"] = [
 r"$n\geq5$ da $n!$ ichida $2$ va $5$ bor, demak $0$ bilan tugaydi.",
 r"Shuning uchun $5!$ dan boshlab barcha hadlar oxirgi raqamga ta'sir "
 r"qilmaydi.",
 r"Faqat $1!+2!+3!+4!$ ni hisoblaymiz.",
 r"$1+2+6+24=33$.",
 r"Oxirgi raqam: $3$.",
]
Y["1349"] = [
 r"Hadlar $T_k=1\cdot3\cdot5\cdots(2k-1)$ ko'rinishida -- faqat toq sonlar "
 r"ko'paytmasi.",
 r"$5$ ko'paytuvchi paydo bo'lgach ($T_3=1\cdot3\cdot5=15$), keyingi barcha "
 r"hadlar $5$ ga bo'linadi va toq bo'lgani uchun $5$ bilan tugaydi.",
 r"Demak $T_3$ dan boshlab har hadning oxiri $5$.",
 r"Hadlar soni: $2k-1=49$ dan $k=25$; ya'ni $T_3$ dan $T_{25}$ gacha "
 r"$23$ ta had.",
 r"$T_1=1$, $T_2=3$; yig'indi oxiri: $1+3+23\cdot5=4+115=119\to9$.",
]
Y["1270"] = [
 r"Daraja minorasi qanchalik baland bo'lmasin, asosga qaraymiz.",
 r"Asos $16$, uning oxirgi raqami $6$.",
 r"$6$ ning har qanday natural darajasi $6$ bilan tugaydi.",
 r"Demak yuqoridagi darajani hisoblash shart emas.",
 r"Javob: $6$.",
]
Y["1244"] = [
 r"$25$ dan kichik ikki xonali sonlar: $10, 11, \dots, 24$.",
 r"Hadlar soni: $24-10+1=15$.",
 r"Yig'indi: $S=\dfrac{(10+24)\cdot15}{2}=\dfrac{34\cdot15}{2}=255$.",
 r"Oxirgi raqam: $5$.",
]
Y["1197"] = [
 r"Kamayuvchining oxirgi raqami: $8\cdot6=48\to8$; $8\cdot6=48\to8$.",
 r"Ayiruvchining oxirgi raqami: $9\cdot7=63\to3$; $3\cdot6=18\to8$.",
 r"Ayirma: $8-8=0$.",
 r"Javob: $0$.",
]
Y["1736"] = [
 r"Kasrni qulay ko'rinishga keltiramiz: "
 r"$\dfrac{994}{49995}=\dfrac{1988}{99990}=\dfrac{1}{10}\cdot\dfrac{1988}{9999}$.",
 r"Maxraji $9999$ bo'lgan kasr $4$ uzunlikdagi davr beradi: "
 r"$\dfrac{1988}{9999}=0,(1988)$.",
 r"$\dfrac{1}{10}$ ga ko'paytirish vergulni bir xona suradi: "
 r"$0,0(1988)$.",
 r"Demak $1$-raqam $0$, keyin $1988$ takrorlanadi.",
 r"$2010$-raqam: $2010-1=2009$; $2009=4\cdot502+1$ $\Rightarrow$ davrning "
 r"$1$-raqami $=1$.",
]
Y["636"] = [
 r"Raqamlarni guruhlab sanaymiz.",
 r"Bir xonali sonlar $1$--$9$: $9$ ta son, $9$ ta raqam.",
 r"Ikki xonali sonlar $10$--$20$: $11$ ta son, $11\cdot2=22$ ta raqam.",
 r"Jami: $9+22=31$ raqam.",
 r"Demak hosil bo'lgan son $31$ xonali.",
]
Y["463"] = [
 r"Avval umumiy raqamlar sonini topamiz.",
 r"$1$--$9$: $9$ ta; $10$--$99$: $90\cdot2=180$ ta; $100$: $3$ ta.",
 r"Jami: $9+180+3=192$ raqam.",
 r"Har bosqichda toq o'rindagilar o'chirilsa, qolganlar soni yarmiga tushadi.",
 r"$192\to96\to48\to24\to12\to6\to3\to1$ -- ketma-ket yarimlaymiz.",
 r"Oxirgi qolgan raqam qidiriladi.",
]
Y["14604"] = [
 r"O'nlar xonasi uchun oxirgi \emph{ikki} raqam kerak.",
 r"$7$ ning $100$ ga bo'lgandagi qoldiqlari: $07, 49, 43, 01$ -- davr $4$.",
 r"$2023=4\cdot505+3$.",
 r"Qoldiq $3$ $\Rightarrow$ davrning $3$-hadi $=43$.",
 r"O'nlar xonasi: $4$.",
]
Y["1255"] = [
 r"Har bir ko'paytuvchini tub ko'paytuvchilarga ajratamiz.",
 r"$15=3\cdot5$, $8=2^{3}$, $50=2\cdot5^{2}$, $27=3^{3}$, "
 r"$14=2\cdot7$, $125=5^{3}$.",
 r"$2$ larni sanaymiz: $3+1+1=5$.",
 r"$5$ larni sanaymiz: $1+2+3=6$.",
 r"Nollar soni $=\min(5;6)=5$.",
]
Y["16148"] = [
 r"Nollar soni $=\min$($2$ lar darajasi, $5$ lar darajasi); $2$ lar ko'p, "
 r"shuning uchun $5$ larni sanaymiz.",
 r"$k^{k}$ ko'paytuvchi $5$ ning $k\cdot v_5(k)$ darajasini beradi, bunda "
 r"$v_5(k)$ -- $k$ dagi $5$ lar soni.",
 r"$5$ ga karralilar: $5,10,\dots,100$ -- har biri $k$ ta $5$ beradi.",
 r"$25$ ga karralilar qo'shimcha yana $k$ ta beradi.",
 r"Yig'indini hisoblab nollar soni topiladi.",
]
Y["3298"] = [
 r"Asoslarni birlashtiramiz: $25^{10}=(5^{2})^{10}=5^{20}$.",
 r"Son: $2^{19}\cdot5^{20}=5\cdot(2^{19}\cdot5^{19})=5\cdot10^{19}$.",
 r"Bu $5$ dan keyin $19$ ta nol degani.",
 r"Xonalar soni: $1+19=20$.",
 r"Raqamlar yig'indisi: $5+0+\dots+0=5$.",
]
Y["12137"] = [
 r"$48^{8}=(2^{4}\cdot3)^{8}=2^{32}\cdot3^{8}$.",
 r"$250^{16}=(2\cdot5^{3})^{16}=2^{16}\cdot5^{48}$.",
 r"Ko'paytma: $2^{48}\cdot5^{48}\cdot3^{8}=10^{48}\cdot3^{8}$.",
 r"$3^{8}=6561$ -- $4$ xonali.",
 r"Xonalar soni: $4+48=52$.",
]
Y["808"] = [
 r"Nollar soni $100!$ dagi $5$ ning darajasiga teng ($2$ lar ko'proq).",
 r"Lejandr formulasi: $\left\lfloor\frac{100}{5}\right\rfloor+"
 r"\left\lfloor\frac{100}{25}\right\rfloor+\dots$",
 r"$\left\lfloor\frac{100}{5}\right\rfloor=20$.",
 r"$\left\lfloor\frac{100}{25}\right\rfloor=4$; "
 r"$\left\lfloor\frac{100}{125}\right\rfloor=0$.",
 r"Jami: $20+4=24$ ta nol.",
]
Y["2870"] = [
 r"Ko'paytuvchilar: $0{,}1$ dan $9{,}9$ gacha, qadam $0{,}1$ -- $99$ ta.",
 r"Har biri $\dfrac{k}{10}$ ko'rinishida, demak ko'paytma "
 r"$\dfrac{99!}{10^{99}}$.",
 r"Verguldan keyingi raqamlar soni $=99-(\text{oxiridagi nollar soni})$.",
 r"$99!$ oxiridagi nollar: $19+3=22$.",
 r"$99-22=77$.",
]
Y["805"] = [
 r"Barcha asoslarni $2$ va $5$ ga keltiramiz.",
 r"$32^{4}=2^{20}$, \ $8^{6}=2^{18}$, \ $125^{13}=5^{39}$.",
 r"Ko'paytma: $2^{38}\cdot5^{39}=(2\cdot5)^{38}\cdot5=10^{38}\cdot5$.",
 r"Bu $5$ dan keyin $38$ ta nol.",
 r"Xonalar soni: $1+38=39$.",
]
Y["13331"] = [
 r"Har bir ko'paytuvchini yoyamiz.",
 r"$8=2^{3}$, $40^{45}=2^{135}\cdot5^{45}$, $36^{2}=2^{4}\cdot3^{4}$, "
 r"$625^{25}=5^{100}$, $216=2^{3}\cdot3^{3}$.",
 r"$2$ lar: $3+135+4+3=145$; \ $5$ lar: $45+100=145$; \ $3$ lar: $4+3=7$.",
 r"Ko'paytma $=10^{145}\cdot3^{7}=10^{145}\cdot2187$.",
 r"$2187$ -- $4$ xonali; xonalar soni $4+145=149$.",
]
Y["18116"] = [
 r"Xonalar soni $=\lfloor\lg N\rfloor+1$.",
 r"$\lg2^{200}=200\cdot\lg2\approx200\cdot0{,}30103=60{,}206$.",
 r"$\lfloor60{,}206\rfloor=60$.",
 r"Xonalar soni: $60+1=61$.",
]
Y["1656"] = [
 r"$\lg2^{32}=32\cdot0{,}30103\approx9{,}633$.",
 r"Demak $10^{9}<2^{32}<10^{10}$.",
 r"$10^{9}$ -- $10$ xonali chegara; son $10$ xonali.",
 r"Formula bilan: $\lfloor9{,}633\rfloor+1=10$.",
]
Y["18119"] = [
 r"$\lg5=1-\lg2\approx1-0{,}30103=0{,}69897$.",
 r"$\lg5^{800}=800\cdot0{,}69897=559{,}176$.",
 r"$\lfloor559{,}176\rfloor=559$.",
 r"Xonalar soni: $559+1=560$.",
]
Y["3120"] = [
 r"$2^{100}\cdot5^{100}=(2\cdot5)^{100}=10^{100}$ -- bu $101$ xonali son.",
 r"$2^{100}$ $31$ xonali deb berilgan.",
 r"Ikki sonning ko'paytmasi xonalar soni taxminan yig'indiga teng "
 r"(bir xona farq bilan).",
 r"$101=31+x$ yoki $101=31+x-1$.",
 r"Bu yerda $x=70$: $31+70=101$ -- mos.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-174.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
