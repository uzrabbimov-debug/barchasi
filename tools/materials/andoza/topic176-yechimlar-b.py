# -*- coding: utf-8 -*-
"""176-mavzu: bazadagi misollarga batafsil yechim (2-qism)."""
import json
from pathlib import Path

Y = {}

Y["1948"] = [
 r"Butun qismni alohida qoldiramiz: $1{,}(15)=1+0{,}(15)$.",
 r"$0{,}(15)=\dfrac{15}{99}=\dfrac{5}{33}$.",
 r"$1+\dfrac{5}{33}=\dfrac{38}{33}$.",
]
Y["1766"] = [
 r"Diqqat: $2{,}44(44)$ aslida $2{,}(4)$ -- davr bir raqamli.",
 r"$2{,}(4)=2+\dfrac49=\dfrac{22}{9}$; \ $3{,}(3)=\dfrac{10}{3}=\dfrac{30}{9}$.",
 r"Surat: $\dfrac{22+30}{9}=\dfrac{52}{9}$.",
 r"$5{,}(5)=\dfrac{50}{9}$; \ $2{,}(2)=\dfrac{20}{9}$; "
 r"maxraj $=\dfrac{30}{9}$.",
 r"$\dfrac{52/9}{30/9}=\dfrac{52}{30}=\dfrac{26}{15}$.",
]
Y["1771"] = [
 r"$a{,}(a)=a+\dfrac{a}{9}=\dfrac{10a}{9}$; xuddi shunday "
 r"$b{,}(b)=\dfrac{10b}{9}$.",
 r"Surat: $\dfrac{10(a+b)}{9}$.",
 r"$a{,}(0a)=a+\dfrac{0a}{99}=a+\dfrac{a}{99}=\dfrac{100a}{99}$.",
 r"Maxraj: $\dfrac{100(a+b)}{99}$.",
 r"Nisbat: $\dfrac{10/9}{100/99}=\dfrac{10\cdot99}{9\cdot100}=\dfrac{11}{10}$.",
]
Y["1763"] = [
 r"$0{,}(3)=\dfrac{3}{9}=\dfrac{1}{3}$.",
 r"$0{,}(333)=0{,}333\ldots$ -- xuddi shu son, $\dfrac13$.",
 r"$\dfrac{1}{3}$ ham teng.",
 r"Teng bo'lmagan variant javob bo'ladi (masalan $0{,}33$ -- chekli kasr).",
]
Y["2013"] = [
 r"$0{,}(9)=1$ xossasidan foydalanamiz: $1{,}(9)=2$, \dots, $9{,}(9)=10$.",
 r"Surat: $1+2+\dots+10=\dfrac{10\cdot11}{2}=55$.",
 r"$0{,}(09)=\dfrac{9}{99}=\dfrac{1}{11}$.",
 r"Maxraj: $4\cdot\dfrac{1}{11}:\dfrac{8}{11}"
 r"=\dfrac{4}{11}\cdot\dfrac{11}{8}=\dfrac12$.",
 r"$\dfrac{55}{1/2}\cdot0{,}1=110\cdot0{,}1=11$.",
]
Y["1853"] = [
 r"Ikkala davriy kasrni oddiy kasrga aylantiramiz.",
 r"$0{,}5(1)=\dfrac{51-5}{90}=\dfrac{46}{90}=\dfrac{23}{45}$.",
 r"$0{,}1(5)=\dfrac{15-1}{90}=\dfrac{14}{90}=\dfrac{7}{45}$.",
 r"«Necha marta katta» -- bo'lish: "
 r"$\dfrac{23/45}{7/45}=\dfrac{23}{7}$.",
 r"$=3\dfrac{2}{7}$.",
]
Y["12671"] = [
 r"$4{,}(36)=4+\dfrac{36}{99}=4+\dfrac{4}{11}=\dfrac{48}{11}$.",
 r"$3{,}1(9)$: bu yerda davr $9$ -- ya'ni $3{,}1999\ldots=3{,}2$.",
 r"$3{,}2=\dfrac{16}{5}$.",
 r"$\dfrac{48}{11}:\dfrac{16}{5}=\dfrac{48}{11}\cdot\dfrac{5}{16}"
 r"=\dfrac{15}{11}$.",
 r"$3\tfrac17=\dfrac{22}{7}$, demak $\dfrac{1}{22/7}=\dfrac{7}{22}$.",
 r"$\dfrac{15}{11}+\dfrac{7}{22}=\dfrac{30+7}{22}=\dfrac{37}{22}$.",
]
Y["2015"] = [
 r"Suratni hisoblaymiz: $\dfrac{0{,}75}{0{,}25}=3$ va "
 r"$\dfrac{0{,}48}{0{,}16}=3$; yig'indi $6$.",
 r"$0{,}(77)=\dfrac{77}{99}=\dfrac{7}{9}$; "
 r"\ $0{,}(21)=\dfrac{21}{99}=\dfrac{7}{33}$.",
 r"Nisbat: $\dfrac{7/9}{7/33}=\dfrac{33}{9}=\dfrac{11}{3}$.",
 r"Maxraj: $\dfrac{3}{22}\cdot\dfrac{11}{3}=\dfrac12$.",
 r"$\dfrac{6}{1/2}=12$.",
]
Y["1955"] = [
 r"Davr $2$ raqamli ($09$), davrgacha $1$ raqam ($5$).",
 r"Surat: $1509-15=1494$.",
 r"Maxraj: ikkita $9$ va bitta $0$ $\Rightarrow$ $990$.",
 r"$\dfrac{1494}{990}$: $\text{EKUB}=6$ $\Rightarrow$ $\dfrac{249}{165}"
 r"=\dfrac{83}{55}$.",
]
Y["1956"] = [
 r"Ikkinchi davrgacha: $2809$; birinchi davrgacha: $28$.",
 r"Surat: $2809-28=2781$.",
 r"Maxraj: $990$.",
 r"$\dfrac{2781}{990}$: $\text{EKUB}=9$ $\Rightarrow$ $\dfrac{309}{110}$.",
]
Y["4706"] = [
 r"Kasr qism ta'rifi: $\{x\}=x-[x]$, va u har doim $[0;1)$ oralig'ida.",
 r"Demak $\{x\}$ hech qachon manfiy bo'lmaydi.",
 r"Shuning uchun $|\{x\}|=\{x\}$, ya'ni shart $\{x\}=0{,}3$ ga aylanadi.",
 r"$x=[x]+0{,}3$, bunda $[x]$ butun.",
 r"$x\in[-4;5]$ shartiga mos butun qismlar: $-4,-3,\dots,4$ -- $9$ ta yechim.",
]
Y["18822"] = [
 r"$[\sqrt n]$ qiymatlarini ketma-ket yozamiz: $n=1,2,3$ da $1$; "
 r"$n=4,\dots,8$ da $2$; $n=9,\dots$ da $3$.",
 r"Qismiy yig'indilar: $1, 2, 3$ (bu yerda $n=3$), so'ng $5,7,9,11,13$.",
 r"$13$ ga yetganda $n$ ni sanaymiz: $n=3$ dan keyin har qadam $2$ qo'shadi.",
 r"$3+2\cdot5=13$ $\Rightarrow$ $n=3+5=8$.",
 r"Demak $a=8$.",
]
Y["1872"] = [
 r"Davriy kasrlarni oddiy kasrga aylantiramiz: $0{,}(6)=\dfrac23$, "
 r"$0{,}(4)=\dfrac49$.",
 r"$A\cdot B=81\left(m+\dfrac23\right)\left(m-\dfrac23\right)"
 r"\left(m^{2}+\dfrac49\right)$.",
 r"Birinchi juft -- konjugat ko'paytma: "
 r"$\left(m+\dfrac23\right)\left(m-\dfrac23\right)=m^{2}-\dfrac49$.",
 r"Endi yana konjugat: $\left(m^{2}-\dfrac49\right)"
 r"\left(m^{2}+\dfrac49\right)=m^{4}-\dfrac{16}{81}$.",
 r"$81\left(m^{4}-\dfrac{16}{81}\right)=81m^{4}-16$.",
]
Y["1878"] = [
 r"$0{,}(3)=\dfrac13$, \ $0{,}1(1)=0{,}111\ldots=\dfrac19$.",
 r"$A\cdot B=81\left(m+\dfrac13\right)\left(m-\dfrac13\right)"
 r"\left(m^{2}+\dfrac19\right)$.",
 r"Konjugat: $m^{2}-\dfrac19$.",
 r"Yana konjugat: $m^{4}-\dfrac{1}{81}$.",
 r"$81\left(m^{4}-\dfrac{1}{81}\right)=81m^{4}-1$.",
]
Y["2275"] = [
 r"$[-1{,}2]$: $-2\leq-1{,}2<-1$, demak $-2$.",
 r"$\{3{,}5\}=3{,}5-3=0{,}5$ (yoki berilgan ifodadagi kasr qism).",
 r"Qiymatlarni qo'shamiz.",
 r"Manfiy sonda butun qism pastga yaxlitlanishini unutmaslik kerak.",
]
Y["1377"] = [
 r"$\dfrac{1}{25}=0{,}04$.",
 r"$x+0{,}04$ butun bo'lishi uchun $x$ ning kasr qismi $0{,}04$ ni "
 r"$1$ gacha to'ldirishi kerak.",
 r"$1-0{,}04=0{,}96$.",
 r"Demak $\{x\}=0{,}96$.",
]
Y["18862"] = [
 r"Ildiz ostini baholaymiz: $6\sqrt2\approx6\cdot1{,}414=8{,}485$.",
 r"$3+8{,}485=11{,}485$.",
 r"$\sqrt{11{,}485}$ qaysi butunlar orasida? $3^{2}=9$, $4^{2}=16$.",
 r"$9<11{,}485<16$, demak $3<\sqrt{11{,}485}<4$.",
 r"Shartga ko'ra $a=3$.",
]
Y["2274"] = [
 r"$[2{,}4]=2$ (butun qism).",
 r"$\{0{,}2\}=0{,}2-0=0{,}2$ (kasr qism).",
 r"Qo'shamiz: $2+0{,}2$.",
 r"$=2{,}2$.",
]
Y["18362"] = [
 r"$[-1{,}6]$: $-2\leq-1{,}6<-1$ $\Rightarrow$ $-2$.",
 r"$\{-1{,}6\}=-1{,}6-(-2)=0{,}4$.",
 r"$[6{,}6]=6$; \ $\{6{,}6\}=0{,}6$.",
 r"Berilgan ifodaga qo'yib hisoblaymiz.",
]
Y["18816"] = [
 r"Umumiy hadni baholaymiz: $n\geq2$ uchun "
 r"$(n-1)^{2}=n^{2}-2n+1\leq n^{2}-n<n^{2}$.",
 r"Demak $n-1\leq\sqrt{n^{2}-n}<n$, ya'ni $[\sqrt{n^{2}-n}]=n-1$.",
 r"Yig'indi: $n=2$ dan $100$ gacha $(n-1)$ larning yig'indisi.",
 r"$=1+2+\dots+99=\dfrac{99\cdot100}{2}$.",
 r"$=4950$.",
]
Y["20437"] = [
 r"Ikkinchi qavsni guruhlab soddalashtiramiz.",
 r"$\sqrt{34}=\sqrt{17}\cdot\sqrt2$, \ $\sqrt8=2\sqrt2$.",
 r"$\sqrt{34}+\sqrt8+\sqrt{17}+2=\sqrt2(\sqrt{17}+2)+(\sqrt{17}+2)"
 r"=(\sqrt2+1)(\sqrt{17}+2)$.",
 r"Ifoda: $\dfrac{(\sqrt{17}-2)(\sqrt2+1)(\sqrt{17}+2)}{\sqrt2+1}$.",
 r"$(\sqrt2+1)$ qisqaradi; qolgani konjugat ko'paytma: $17-4=13$.",
]
Y["9861"] = [
 r"Ichki ildizdan boshlaymiz: $4-2\sqrt3=(\sqrt3-1)^{2}$ "
 r"(chunki $3+1=4$ va $2\cdot\sqrt3\cdot1=2\sqrt3$).",
 r"$\sqrt{4-2\sqrt3}=\sqrt3-1$ ($\sqrt3>1$).",
 r"Endi $22-30(\sqrt3-1)=22-30\sqrt3+30=52-30\sqrt3$.",
 r"Buni ham to'la kvadratga keltiramiz: $52-30\sqrt3=(5\sqrt3-3)^{2}$? "
 r"Tekshiramiz: $75+9=84$ -- mos emas.",
 r"$(3\sqrt3-5)^{2}=27+25-30\sqrt3=52-30\sqrt3$ -- mos!",
 r"$\sqrt{52-30\sqrt3}=|3\sqrt3-5|=3\sqrt3-5$; "
 r"ifoda: $3\sqrt3-5+5+3\sqrt3=6\sqrt3$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-176.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
