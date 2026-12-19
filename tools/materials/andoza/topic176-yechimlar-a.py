# -*- coding: utf-8 -*-
"""176-mavzu: bazadagi misollarga batafsil yechim (1-qism)."""
import json
from pathlib import Path

Y = {}

Y["1798"] = [
 r"O'nli kasrlarni qo'shishda vergullar ustma-ust qo'yiladi.",
 r"Butun qismlar: $2+3=5$.",
 r"O'ndan bir xonalar: $1+7=8$.",
 r"$2{,}1+3{,}7=5{,}8$.",
]
Y["2284"] = [
 r"Uch kunlik o'zgarishlarni qo'shamiz -- hammasi manfiy.",
 r"$13{,}7+17{,}2+7{,}9=38{,}8$.",
 r"Demak narx $38{,}8$ ga kamaydi.",
 r"$2300-38{,}8=2261{,}2$ dollar.",
]
Y["2020"] = [
 r"Hadlarni juftlab guruhlaymiz: har juft $90{,}0-89{,}5$ ko'rinishida.",
 r"Har juftning qiymati $0{,}5$.",
 r"Juftlar soni: birinchi had $90$, oxirgisi $40{,}5$, qadam $0{,}5$ "
 r"$\Rightarrow$ jami hadlar $\dfrac{90-40{,}5}{0{,}5}+1=100$.",
 r"$100$ ta had $\Rightarrow$ $50$ ta juft.",
 r"Yig'indi: $50\cdot0{,}5=25$.",
]
Y["1808"] = [
 r"Vergulga qaramay ko'paytiramiz: $12\cdot15=180$.",
 r"Ko'paytuvchilardagi kasr xonalar soni: $1{,}2$ da bitta, $15$ da yo'q.",
 r"Demak natijada bitta kasr xona ajratamiz: $18{,}0$.",
 r"$=18$.",
]
Y["1854"] = [
 r"$100$ ga ko'paytirish -- vergulni $2$ xona o'ngga surish demakdir.",
 r"$0{,}047\to0{,}47\to4{,}7$.",
 r"$0{,}047\cdot100=4{,}7$.",
]
Y["1819"] = [
 r"Vergullarni hisobga olmay ko'paytiramiz: $215\cdot124$.",
 r"$215\cdot124=215\cdot100+215\cdot24=21500+5160=26660$.",
 r"Kasr xonalar: $2{,}15$ da ikkita, $1{,}24$ da ikkita -- jami to'rtta.",
 r"O'ngdan to'rtta raqam ajratamiz: $2{,}6660=2{,}666$.",
]
Y["1669"] = [
 r"Har bo'linmani alohida hisoblaymiz -- bo'luvchini butunlab.",
 r"$\dfrac{0{,}19}{0{,}0019}=\dfrac{1900}{19}=100$.",
 r"$\dfrac{0{,}5}{0{,}025}=\dfrac{500}{25}=20$.",
 r"$\dfrac{0{,}1}{0{,}0008}=\dfrac{1000}{8}=125$.",
 r"$100-20-125=-45$.",
]
Y["1850"] = [
 r"Bo'luvchining verguli bitta xona, uni tashlaymiz.",
 r"Bo'linuvchining vergulini ham bitta xona o'ngga suramiz.",
 r"$27{,}15:0{,}6=271{,}5:6$.",
 r"$271{,}5:6=45{,}25$.",
]
Y["1814"] = [
 r"Butun songa bo'lishda vergul joyida qoladi.",
 r"Vergulsiz bo'lamiz: $12474:9=1386$.",
 r"Bo'linuvchida ikkita kasr xona bor edi.",
 r"$124{,}74:9=13{,}86$.",
]
Y["1773"] = [
 r"Verguldan keyingi raqamlar suratga yoziladi: $5$.",
 r"Maxrajga $1$ va bitta nol ($1$ ta kasr xona): $10$.",
 r"$0{,}5=\dfrac{5}{10}$.",
 r"Qisqartiramiz: $\dfrac{1}{2}$.",
]
Y["1781"] = [
 r"Butun qismni ham qo'shib yozamiz: $2{,}15=\dfrac{215}{100}$.",
 r"$\text{EKUB}(215;100)=5$.",
 r"$\dfrac{215:5}{100:5}=\dfrac{43}{20}$.",
]
Y["1720"] = [
 r"Qisqarmas kasr chekli o'nli kasrga aylanadi $\Leftrightarrow$ maxrajning "
 r"tub yoyilmasida faqat $2$ va $5$ bo'ladi.",
 r"$128=2^{7}$ -- faqat ikkilar, chekli bo'ladi.",
 r"$\dfrac{13}{40}$: $40=2^{3}\cdot5$ -- chekli.",
 r"Maxrajida $3$, $7$ yoki boshqa tub bo'lgan kasr cheksiz davriy bo'ladi.",
 r"Shuni topib javob beramiz.",
]
Y["1796"] = [
 r"Maxrajni $10$ ning darajasiga keltiramiz.",
 r"$200\cdot5=1000$, demak surat ham $5$ ga ko'paytiriladi.",
 r"$\dfrac{77\cdot5}{1000}=\dfrac{385}{1000}$.",
 r"$=0{,}385$.",
]
Y["871"] = [
 r"$\overline{a{,}b}$ yozuvi $a+\dfrac{b}{10}$ demakdir.",
 r"Shart: $\dfrac{b}{a}=a+\dfrac{b}{10}$.",
 r"Ikkala tomonni $10a$ ga ko'paytiramiz: $10b=10a^{2}+ab$.",
 r"$10b-ab=10a^{2}$, ya'ni $b(10-a)=10a^{2}$.",
 r"Raqamlarni sinab ko'ramiz: $a=5$ da $5b=250$ $\Rightarrow$ $b=50$ -- "
 r"raqam emas; $a=2$ da $8b=40$ $\Rightarrow$ $b=5$ -- mos!",
 r"$a+b=2+5=7$.",
]
Y["5809"] = [
 r"Har uchtasini alohida hisoblaymiz.",
 r"$x=(0{,}7-0{,}4)^{2}=(0{,}3)^{2}=0{,}09$.",
 r"$y=0{,}7^{2}-0{,}4^{2}=0{,}49-0{,}16=0{,}33$.",
 r"$z=0{,}7-0{,}4=0{,}3$.",
 r"Taqqoslaymiz: $0{,}09<0{,}3<0{,}33$, ya'ni $x<z<y$.",
]
Y["1847"] = [
 r"Har birini yetarlicha uzun yoyib yozamiz -- shundagina farq ko'rinadi.",
 r"$a=0{,}(5544)=0{,}55445544\ldots$",
 r"$b=0{,}5(544)=0{,}5544544\ldots$",
 r"$c=0{,}55(44)=0{,}554444\ldots$; \ $d=0{,}554(4)=0{,}55444\ldots$",
 r"Xona-xona solishtiramiz: $5$-xonadan boshlab farq chiqadi.",
 r"Shu tartibda o'sish ketma-ketligi aniqlanadi.",
]
Y["1719"] = [
 r"Avval qavs ichi: $1{,}8-2{,}5=-0{,}7$.",
 r"Endi ko'paytiramiz: $2{,}4\cdot(-0{,}7)$.",
 r"$24\cdot7=168$; kasr xonalar jami ikkita.",
 r"$=-1{,}68$.",
]
Y["1899"] = [
 r"Birinchi qavs: $7{,}2:2{,}4=3$; \ $3+0{,}4=3{,}4$.",
 r"Ikkinchi qavs: $20\cdot0{,}045=0{,}9$; \ $1{,}2-0{,}9=0{,}3$.",
 r"Ko'paytiramiz: $3{,}4\cdot0{,}3$.",
 r"$34\cdot3=102$, kasr xonalar ikkita $\Rightarrow$ $1{,}02$.",
]
Y["2140"] = [
 r"Birinchi qavsni hisoblaymiz.",
 r"$0{,}6:(-5)=-0{,}12$; \ $0{,}6\cdot(-1{,}2)=-0{,}72$.",
 r"Yig'indi: $-0{,}12+(-0{,}72)=-0{,}84$.",
 r"Ikkinchi qavs: $-0{,}08+0{,}24=0{,}16$.",
 r"$-0{,}84:0{,}16=-84:16=-5{,}25$.",
]
Y["1754"] = [
 r"Ko'paytmani hisoblaymiz: $26\cdot25=650$.",
 r"Kasr xonalar: $0{,}26$ da ikkita, $0{,}00025$ da beshta -- jami yettita.",
 r"$0{,}26\cdot0{,}00025=0{,}000065$.",
 r"Standart ko'rinish: $6{,}5\cdot10^{-5}$.",
 r"Variantlarni tekshirib, shunga teng bo'lmaganini tanlaymiz.",
]
Y["1757"] = [
 r"$0{,}(6)=\dfrac{6}{9}=\dfrac{2}{3}$.",
 r"$0{,}(666)$ -- davri $666$, lekin yozuv baribir $0{,}666\ldots$ ya'ni "
 r"$\dfrac23$.",
 r"$\dfrac{2}{3}$ ham teng.",
 r"Teng bo'lmagan variantni topib javob beramiz.",
]
Y["1947"] = [
 r"Sof davriy kasr qoidasi: davr suratga, davr uzunligi qadar $9$ maxrajga.",
 r"Davr $7$ -- bir raqamli.",
 r"$0{,}(7)=\dfrac{7}{9}$.",
 r"$7$ va $9$ o'zaro tub -- qisqarmaydi.",
]
Y["2026"] = [
 r"$0{,}(a)=\dfrac{a}{9}$ va $0{,}(b)=\dfrac{b}{9}$.",
 r"Shart: $\sqrt{\dfrac{a}{9}}=\dfrac{b}{9}$.",
 r"Ikkala tomonni kvadratga ko'taramiz: $\dfrac{a}{9}=\dfrac{b^{2}}{81}$.",
 r"$9a=b^{2}$, ya'ni $b^{2}$ soni $9$ ga bo'linadi $\Rightarrow$ $b$ ham "
 r"$3$ ga karrali.",
 r"$b=3$: $a=1$; \ $b=6$: $a=4$; \ $b=9$: $a=9$ -- raqam shartiga mos "
 r"juftliklarni tanlaymiz.",
]
Y["1949"] = [
 r"Davr $45$ -- ikki raqamli, demak maxrajga $99$.",
 r"$0{,}(45)=\dfrac{45}{99}$.",
 r"$\text{EKUB}(45;99)=9$.",
 r"$\dfrac{45:9}{99:9}=\dfrac{5}{11}$.",
]
Y["1829"] = [
 r"Aralash davriy kasr formulasi bilan ishlaymiz.",
 r"Ikkinchi davrgacha: $712$; birinchi davrgacha: $7$.",
 r"Surat: $712-7=705$; maxraj: davr $2$ raqamli, davrgacha $1$ raqam "
 r"$\Rightarrow$ $990$.",
 r"$\dfrac{705}{990}$: $\text{EKUB}=15$ $\Rightarrow$ $\dfrac{47}{66}$.",
 r"$b-a=66-47=19$.",
]
Y["1952"] = [
 r"Butun qismni ham qo'shib formulani qo'llaymiz.",
 r"Ikkinchi davrgacha: $246$; birinchi davrgacha: $24$.",
 r"Surat: $246-24=222$; maxraj: davr $1$ raqamli, davrgacha $1$ raqam "
 r"$\Rightarrow$ $90$.",
 r"$\dfrac{222}{90}=\dfrac{37}{15}$.",
]
Y["1879"] = [
 r"$0{,}3(1)=\dfrac{31-3}{90}=\dfrac{28}{90}=\dfrac{14}{45}$.",
 r"$a=1-\dfrac{14}{45}=\dfrac{31}{45}$.",
 r"$0{,}6(7)=\dfrac{67-6}{90}=\dfrac{61}{90}$.",
 r"$c=\dfrac{61}{90}\cdot\dfrac{31}{45}$ -- $a$ dan kichik, chunki "
 r"$\dfrac{61}{90}<1$.",
 r"$b=\dfrac23=\dfrac{30}{45}$ va $a=\dfrac{31}{45}$, demak $b<a$.",
 r"Munosabat: $c<b<a$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-176.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
