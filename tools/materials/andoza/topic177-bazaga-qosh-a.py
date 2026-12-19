# -*- coding: utf-8 -*-
"""177-mavzu (Ratsional sonlar va modul): 1-2-qism bo'shliqlari.

Misol turlari 242-255. Har turda soddadan qiyinga qarab.
"""
import json
import sqlite3
from pathlib import Path

ILDIZ = Path(r"d:/soxb/testyangiloyiha")
TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\nC) %s & D) %s\n\\end{tabular}")
DARAJA = {1: "Juda oson (1/5)", 2: "Oson (2/5)", 3: "O'rta (3/5)",
          4: "Qiyin (4/5)", 5: "Qiyin (5/5)"}
QT = "Muallif - 8-mavzu bo'shliqlari"

M = [
 # ── 242: ratsional yoki irratsional ────────────────────────────
 (242, 4, r"$\sqrt{6+\sqrt{11}}\cdot\sqrt{6-\sqrt{11}}$ ko'paytma qanday "
          r"son?",
  r"$5$ -- ratsional", r"$\sqrt{11}$ -- irratsional", r"$25$ -- ratsional",
  r"$6$ -- ratsional", "A",
  [r"Ikki ildizning ko'paytmasini bitta ildiz ostiga yig'amiz: "
   r"$\sqrt{a}\cdot\sqrt{b}=\sqrt{a\cdot b}$.",
   r"$\sqrt{(6+\sqrt{11})(6-\sqrt{11})}$ hosil bo'ladi.",
   r"Qavs ichida qo'shmalar ko'paytmasi turibdi: "
   r"$(a-b)(a+b)=a^{2}-b^{2}$.",
   r"$6^{2}-(\sqrt{11})^{2}=36-11=25$.",
   r"$\sqrt{25}=5$.",
   r"$5$ ni $\dfrac{5}{1}$ ko'rinishida yozish mumkin, demak u "
   r"ratsional son."]),
 # ── 244: irratsionallar ko'paytmasi ratsional ──────────────────
 (244, 2, r"$\sqrt3\cdot\sqrt{12}$ ko'paytmani hisoblang.",
  r"$6$", r"$36$", r"$3\sqrt{12}$", r"$\sqrt{15}$", "A",
  [r"Ikkala ildiz ham irratsional, lekin ko'paytma ratsional chiqishi "
   r"mumkin -- tekshiramiz.",
   r"Qoida: $\sqrt{a}\cdot\sqrt{b}=\sqrt{ab}$.",
   r"$\sqrt3\cdot\sqrt{12}=\sqrt{3\cdot12}=\sqrt{36}$.",
   r"$36=6^{2}$, demak $\sqrt{36}=6$.",
   r"Javob: $6$ -- ratsional son."]),
 (244, 3, r"$\sqrt8\cdot\sqrt{18}$ ko'paytmani hisoblang.",
  r"$12$", r"$144$", r"$26$", r"$6\sqrt2$", "A",
  [r"Ildizlarni bitta ildiz ostiga birlashtiramiz.",
   r"$\sqrt8\cdot\sqrt{18}=\sqrt{8\cdot18}$.",
   r"$8\cdot18=144$.",
   r"$\sqrt{144}=12$, chunki $12^{2}=144$.",
   r"Ikkinchi yo'l: $\sqrt8=2\sqrt2$, $\sqrt{18}=3\sqrt2$; "
   r"$2\sqrt2\cdot3\sqrt2=6\cdot2=12$."]),
 (244, 4, r"$(\sqrt7-\sqrt3)(\sqrt7+\sqrt3)\cdot\sqrt2\cdot\sqrt8$ "
          r"ni hisoblang.",
  r"$16$", r"$8$", r"$4\sqrt2$", r"$32$", "A",
  [r"Ifodani ikki bo'lakka ajratamiz va har birini alohida hisoblaymiz.",
   r"Birinchi bo'lak -- qo'shmalar ko'paytmasi: "
   r"$(\sqrt7)^{2}-(\sqrt3)^{2}=7-3=4$.",
   r"Ikkinchi bo'lak: $\sqrt2\cdot\sqrt8=\sqrt{16}=4$.",
   r"Ikkalasini ko'paytiramiz: $4\cdot4=16$.",
   r"Barcha ko'paytuvchilar irratsional bo'lsa ham, natija ratsional "
   r"son -- $16$."]),
 # ── 245: soddalashtirib ratsionallikni aniqlash ────────────────
 (245, 2, r"$(\sqrt5-1)(\sqrt5+1)$ ifoda qanday son?",
  r"$4$ -- ratsional", r"$4$ -- irratsional", r"$6$ -- ratsional",
  r"$2\sqrt5$ -- irratsional", "A",
  [r"Qavslarni ochish uchun $(a-b)(a+b)=a^{2}-b^{2}$ formulasidan "
   r"foydalanamiz.",
   r"Bu yerda $a=\sqrt5$, $b=1$.",
   r"$(\sqrt5)^{2}-1^{2}$.",
   r"$(\sqrt5)^{2}=5$ -- ildiz va kvadrat bir-birini yo'qotadi.",
   r"$5-1=4$.",
   r"$4$ butun son, demak ratsional."]),
 (245, 4, r"$(\sqrt3+\sqrt2)^{2}+(\sqrt3-\sqrt2)^{2}$ ni hisoblang.",
  r"$10$", r"$5$", r"$4\sqrt6$", r"$2$", "A",
  [r"Har bir qavsni $(a\pm b)^{2}=a^{2}\pm2ab+b^{2}$ bo'yicha ochamiz.",
   r"$(\sqrt3+\sqrt2)^{2}=3+2\sqrt3\cdot\sqrt2+2=5+2\sqrt6$.",
   r"$(\sqrt3-\sqrt2)^{2}=3-2\sqrt6+2=5-2\sqrt6$.",
   r"Qo'shamiz: $(5+2\sqrt6)+(5-2\sqrt6)$.",
   r"$2\sqrt6$ va $-2\sqrt6$ qisqaradi.",
   r"$5+5=10$ -- ratsional son."]),
 # ── 246: ikki nuqta orasidagi masofa ───────────────────────────
 (246, 4, r"Son o'qida $A(-3{,}5)$ nuqtadan $7{,}5$ birlik uzoqlikda "
          r"joylashgan nuqtalar koordinatalarining yig'indisini toping.",
  r"$-7$", r"$7$", r"$-11$", r"$4$", "A",
  [r"Berilgan nuqtadan bir xil masofada \emph{ikkita} nuqta bo'ladi: "
   r"biri o'ngda, biri chapda.",
   r"O'ngdagisi: $-3{,}5+7{,}5=4$.",
   r"Chapdagisi: $-3{,}5-7{,}5=-11$.",
   r"Yig'indi: $4+(-11)=-7$.",
   r"Tekshirish: $|4-(-3{,}5)|=7{,}5$ va $|-11-(-3{,}5)|=7{,}5$ -- "
   r"ikkalasi ham to'g'ri."]),
 # ── 247: ikki son orasidagi ratsional son ──────────────────────
 (247, 2, r"$\dfrac13$ va $\dfrac12$ sonlari orasida yotuvchi bir "
          r"ratsional sonni toping.",
  r"$\dfrac{5}{12}$", r"$\dfrac{1}{6}$", r"$\dfrac{1}{4}$",
  r"$\dfrac{2}{3}$", "A",
  [r"Ikki son orasidagi sonni topishning eng oson yo'li -- ularning "
   r"o'rta arifmetigini olish.",
   r"O'rta arifmetik $=\dfrac{a+b}{2}$.",
   r"$\dfrac13+\dfrac12$: umumiy maxraj $6$; "
   r"$\dfrac26+\dfrac36=\dfrac56$.",
   r"Ikkiga bo'lamiz: $\dfrac56:2=\dfrac{5}{12}$.",
   r"Tekshirish: $\dfrac13=\dfrac{4}{12}$, $\dfrac12=\dfrac{6}{12}$; "
   r"$\dfrac{4}{12}<\dfrac{5}{12}<\dfrac{6}{12}$ -- to'g'ri."]),
 (247, 3, r"$\dfrac37$ va $\dfrac47$ sonlari orasida yotuvchi, maxraji "
          r"$14$ bo'lgan kasrni toping.",
  r"$\dfrac{7}{14}$", r"$\dfrac{5}{14}$", r"$\dfrac{9}{14}$",
  r"$\dfrac{6}{14}$", "A",
  [r"Berilgan kasrlarni maxraji $14$ bo'lgan ko'rinishga keltiramiz.",
   r"$\dfrac37=\dfrac{3\cdot2}{7\cdot2}=\dfrac{6}{14}$.",
   r"$\dfrac47=\dfrac{8}{14}$.",
   r"Endi $\dfrac{6}{14}$ va $\dfrac{8}{14}$ orasidagi kasr kerak -- "
   r"surati $6$ va $8$ orasida bo'lsin.",
   r"Bu $7$: ya'ni $\dfrac{7}{14}$ (qisqartirilsa $\dfrac12$).",
   r"Tekshirish: $\dfrac{6}{14}<\dfrac{7}{14}<\dfrac{8}{14}$ -- to'g'ri."]),
 # ── 248: kesma o'rtasi ─────────────────────────────────────────
 (248, 4, r"Son o'qida $A(-3)$ va $B(b)$ nuqtalar berilgan. $AB$ "
          r"kesmaning o'rtasi $C$, $CB$ kesmaning o'rtasi esa $4{,}5$ "
          r"koordinatali nuqta bo'lsa, $b$ ni toping.",
  r"$7$", r"$6$", r"$9$", r"$12$", "A",
  [r"O'rta nuqta formulasi: ikki nuqtaning koordinatalari yig'indisini "
   r"$2$ ga bo'lamiz.",
   r"$C=\dfrac{-3+b}{2}$.",
   r"$CB$ kesmaning o'rtasi: $\dfrac{C+b}{2}=4{,}5$.",
   r"Demak $C+b=9$.",
   r"$C$ ning o'rniga ifodasini qo'yamiz: $\dfrac{-3+b}{2}+b=9$.",
   r"Ikkala tomonni $2$ ga ko'paytiramiz: $-3+b+2b=18$, ya'ni $3b=21$.",
   r"$b=7$. Tekshirish: $C=\dfrac{-3+7}{2}=2$; "
   r"$\dfrac{2+7}{2}=4{,}5$ -- to'g'ri."]),
 # ── 249: o'qda tartiblash ──────────────────────────────────────
 (249, 2, r"$\sqrt2$; \ $1{,}5$; \ $\sqrt3$ sonlarini o'sish tartibida "
          r"joylashtiring.",
  r"$\sqrt2<1{,}5<\sqrt3$", r"$1{,}5<\sqrt2<\sqrt3$",
  r"$\sqrt3<1{,}5<\sqrt2$", r"$\sqrt2<\sqrt3<1{,}5$", "A",
  [r"Uchala son ham musbat, shuning uchun ularni kvadratga ko'tarib "
   r"taqqoslash mumkin -- tartib o'zgarmaydi.",
   r"$(\sqrt2)^{2}=2$.",
   r"$1{,}5^{2}=2{,}25$.",
   r"$(\sqrt3)^{2}=3$.",
   r"Kvadratlarni tartiblaymiz: $2<2{,}25<3$.",
   r"Demak $\sqrt2<1{,}5<\sqrt3$."]),
 (249, 3, r"$-\sqrt5$; \ $-2$; \ $-\sqrt3$ sonlarini o'sish tartibida "
          r"joylashtiring.",
  r"$-\sqrt5<-2<-\sqrt3$", r"$-\sqrt3<-2<-\sqrt5$",
  r"$-2<-\sqrt3<-\sqrt5$", r"$-\sqrt5<-\sqrt3<-2$", "A",
  [r"Avval modullarini (ishorasiz qiymatlarini) taqqoslaymiz.",
   r"$\sqrt3$, $2$, $\sqrt5$ ni kvadratga ko'taramiz: $3$, $4$, $5$.",
   r"Demak $\sqrt3<2<\sqrt5$.",
   r"Manfiy sonlarda tartib \emph{teskarilanadi}: moduli katta bo'lgan "
   r"manfiy son kichik.",
   r"Shuning uchun $-\sqrt5<-2<-\sqrt3$.",
   r"Taqriban: $-2{,}24<-2<-1{,}73$ -- to'g'ri."]),
 (249, 4, r"$\pi$; \ $\sqrt{10}$; \ $\dfrac{22}{7}$ sonlarini o'sish "
          r"tartibida joylashtiring.",
  r"$\pi<\dfrac{22}{7}<\sqrt{10}$", r"$\pi<\sqrt{10}<\dfrac{22}{7}$",
  r"$\dfrac{22}{7}<\pi<\sqrt{10}$", r"$\sqrt{10}<\pi<\dfrac{22}{7}$", "A",
  [r"Uchala sonni ham o'nli kasr ko'rinishida taqqoslaymiz -- ular "
   r"juda yaqin, shuning uchun ko'p xona kerak.",
   r"$\pi=3{,}14159\ldots$",
   r"$\dfrac{22}{7}=22:7=3{,}142857\ldots$",
   r"$\sqrt{10}$: $3{,}16^{2}=9{,}9856<10$, $3{,}17^{2}=10{,}0489>10$ "
   r"$\Rightarrow$ $\sqrt{10}\approx3{,}162$.",
   r"Uchinchi xonagacha solishtiramiz: $3{,}1415<3{,}1428<3{,}162$.",
   r"Demak $\pi<\dfrac{22}{7}<\sqrt{10}$."]),
 # ── 250: sonning modulini topish ───────────────────────────────
 (250, 1, r"$|-5|$ ni toping.",
  r"$5$", r"$-5$", r"$0$", r"$25$", "A",
  [r"Modul -- bu sonning son o'qida noldan qanchalik uzoqligi.",
   r"$-5$ noldan $5$ birlik chapda joylashgan.",
   r"Masofa hech qachon manfiy bo'lmaydi.",
   r"Demak $|-5|=5$.",
   r"Qoida bilan: $-5<0$ bo'lgani uchun $|-5|=-(-5)=5$."]),
 (250, 2, r"$|-3{,}7|+|2{,}7|$ ni hisoblang.",
  r"$6{,}4$", r"$-1$", r"$1$", r"$6{,}5$", "A",
  [r"Har bir modulni alohida ochamiz.",
   r"$-3{,}7$ manfiy, demak $|-3{,}7|=3{,}7$.",
   r"$2{,}7$ musbat, demak $|2{,}7|=2{,}7$.",
   r"Endi qo'shamiz: $3{,}7+2{,}7$.",
   r"Vergullarni ustma-ust qo'yib qo'shamiz: $6{,}4$."]),
 (250, 3, r"Moduli $4$ dan kichik bo'lgan butun sonlar nechta?",
  r"$7$", r"$8$", r"$6$", r"$9$", "A",
  [r"Shart: $|x|<4$, ya'ni $x$ noldan $4$ birlikdan kam uzoqlikda.",
   r"Bu $-4<x<4$ degani.",
   r"Butun sonlarni sanaymiz: $-3,\,-2,\,-1,\,0,\,1,\,2,\,3$.",
   r"$-4$ va $4$ kirmaydi, chunki ularning moduli aynan $4$ ga teng.",
   r"Jami $3+3+1=7$ ta son."]),
 # ── 251: modulli sonli ifoda (qiyin qo'shimcha) ────────────────
 (251, 4, r"$|2-\sqrt5|+|\sqrt5-3|$ ni hisoblang.",
  r"$1$", r"$2\sqrt5-5$", r"$5-2\sqrt5$", r"$-1$", "A",
  [r"Har bir modul ostidagi ifodaning ishorasini aniqlaymiz.",
   r"$\sqrt5\approx2{,}24$ (chunki $2{,}2^{2}=4{,}84$, "
   r"$2{,}3^{2}=5{,}29$).",
   r"$2-\sqrt5\approx2-2{,}24=-0{,}24<0$ $\Rightarrow$ "
   r"$|2-\sqrt5|=\sqrt5-2$ (ishorani almashtiramiz).",
   r"$\sqrt5-3\approx-0{,}76<0$ $\Rightarrow$ $|\sqrt5-3|=3-\sqrt5$.",
   r"Qo'shamiz: $(\sqrt5-2)+(3-\sqrt5)$.",
   r"$\sqrt5$ va $-\sqrt5$ qisqaradi: $-2+3=1$."]),
 # ── 252: ildizli sondan modulni ochish ─────────────────────────
 (252, 2, r"$|\sqrt5-3|$ ni modul belgisisiz yozing.",
  r"$3-\sqrt5$", r"$\sqrt5-3$", r"$\sqrt5+3$", r"$3+\sqrt5$", "A",
  [r"Modulni ochish uchun ichidagi ifoda musbatmi yoki manfiymi -- "
   r"shuni bilish kerak.",
   r"$\sqrt5$ ni baholaymiz: $2^{2}=4<5<9=3^{2}$, demak "
   r"$2<\sqrt5<3$.",
   r"Shuning uchun $\sqrt5-3<0$.",
   r"Manfiy sonning moduli unga qarama-qarshi songa teng: "
   r"$|a|=-a$.",
   r"$|\sqrt5-3|=-(\sqrt5-3)=3-\sqrt5$."]),
 (252, 3, r"$|\sqrt7-2|+|3-\sqrt7|$ ni hisoblang.",
  r"$1$", r"$5-2\sqrt7$", r"$2\sqrt7-5$", r"$\sqrt7-1$", "A",
  [r"$\sqrt7$ qaysi butun sonlar orasida ekanini aniqlaymiz: "
   r"$4<7<9$ $\Rightarrow$ $2<\sqrt7<3$.",
   r"$\sqrt7-2>0$ $\Rightarrow$ $|\sqrt7-2|=\sqrt7-2$ (o'zgarmaydi).",
   r"$3-\sqrt7>0$ $\Rightarrow$ $|3-\sqrt7|=3-\sqrt7$ (o'zgarmaydi).",
   r"Qo'shamiz: $(\sqrt7-2)+(3-\sqrt7)$.",
   r"$\sqrt7-\sqrt7=0$, qoladi $-2+3=1$."]),
 (252, 4, r"$\sqrt{(\sqrt5-3)^{2}}+\sqrt{(2-\sqrt5)^{2}}$ ni hisoblang.",
  r"$1$", r"$5-2\sqrt5$", r"$2\sqrt5-5$", r"$-1$", "A",
  [r"Asosiy qoida: $\sqrt{a^{2}}=|a|$ -- ildiz ostidan chiqqan son "
   r"modul ichida bo'ladi.",
   r"$\sqrt{(\sqrt5-3)^{2}}=|\sqrt5-3|$; \ $2<\sqrt5<3$ "
   r"$\Rightarrow$ ichi manfiy $\Rightarrow$ $=3-\sqrt5$.",
   r"$\sqrt{(2-\sqrt5)^{2}}=|2-\sqrt5|$; \ $2<\sqrt5$ $\Rightarrow$ "
   r"ichi manfiy $\Rightarrow$ $=\sqrt5-2$.",
   r"Qo'shamiz: $(3-\sqrt5)+(\sqrt5-2)$.",
   r"$-\sqrt5+\sqrt5=0$; \ $3-2=1$.",
   r"Diqqat: javob $\sqrt5-3+2-\sqrt5=-1$ emas -- modul manfiy "
   r"natija bermaydi."]),
 # ── 253: sqrt(a^2)=|a| ─────────────────────────────────────────
 (253, 2, r"$\sqrt{(-7)^{2}}$ ni hisoblang.",
  r"$7$", r"$-7$", r"$49$", r"$\pm7$", "A",
  [r"Avval ildiz ostidagi amalni bajaramiz.",
   r"$(-7)^{2}=(-7)\cdot(-7)=49$ -- ikki manfiy sonning ko'paytmasi "
   r"musbat.",
   r"$\sqrt{49}=7$.",
   r"Qoida bilan ham xuddi shu chiqadi: $\sqrt{a^{2}}=|a|$, ya'ni "
   r"$|-7|=7$.",
   r"Kvadrat ildiz hech qachon manfiy qiymat bermaydi, shuning uchun "
   r"$-7$ javob emas."]),
 (253, 3, r"$x<0$ bo'lsa, $\sqrt{x^{2}}+|x|$ ifodani soddalashtiring.",
  r"$-2x$", r"$2x$", r"$0$", r"$x^{2}$", "A",
  [r"$\sqrt{x^{2}}=|x|$ qoidasidan foydalanamiz.",
   r"Demak ifoda $|x|+|x|=2|x|$ ga aylanadi.",
   r"$x<0$ bo'lgani uchun $|x|=-x$ (masalan $x=-3$ da $|-3|=3=-(-3)$).",
   r"$2|x|=2\cdot(-x)=-2x$.",
   r"Tekshirish: $x=-3$ da ifoda $\sqrt9+3=3+3=6$; "
   r"$-2x=-2\cdot(-3)=6$ -- mos."]),
 (253, 4, r"$x<3$ bo'lsa, $\sqrt{x^{2}-6x+9}$ ifodani soddalashtiring.",
  r"$3-x$", r"$x-3$", r"$x+3$", r"$|x|-3$", "A",
  [r"Ildiz ostini to'la kvadratga keltiramiz.",
   r"$x^{2}-6x+9$ ni $(a-b)^{2}=a^{2}-2ab+b^{2}$ bilan solishtiramiz: "
   r"$a=x$, $b=3$.",
   r"Demak $x^{2}-6x+9=(x-3)^{2}$.",
   r"$\sqrt{(x-3)^{2}}=|x-3|$.",
   r"$x<3$ shartidan $x-3<0$ kelib chiqadi.",
   r"Manfiy ifodaning moduli: $|x-3|=-(x-3)=3-x$.",
   r"Tekshirish: $x=1$ da $\sqrt{1-6+9}=\sqrt4=2$ va $3-1=2$ -- mos."]),
 # ── 254: ichma-ich modul (qiyin qo'shimcha) ────────────────────
 (254, 4, r"$x=-2$ bo'lsa, $\bigl||x|-|x-3|\bigr|+|x+1|$ ifodaning "
          r"qiymatini toping.",
  r"$4$", r"$2$", r"$6$", r"$8$", "A",
  [r"$x$ ning o'rniga $-2$ ni qo'yamiz va ichkaridagi modullardan "
   r"boshlaymiz.",
   r"$|x|=|-2|=2$.",
   r"$x-3=-2-3=-5$ $\Rightarrow$ $|x-3|=5$.",
   r"Ichki ayirma: $2-5=-3$; uning moduli $|-3|=3$.",
   r"$x+1=-2+1=-1$ $\Rightarrow$ $|x+1|=1$.",
   r"Yig'indi: $3+1=4$."]),
 # ── 255: |a*b|=|a|*|b| ────────────────────────────────────────
 (255, 1, r"$|-2\cdot5|$ ni hisoblang.",
  r"$10$", r"$-10$", r"$7$", r"$3$", "A",
  [r"Ikki yo'l bilan hisoblash mumkin -- ikkalasi ham bir xil "
   r"natija beradi.",
   r"1-yo'l: avval qavs ichini hisoblaymiz: $-2\cdot5=-10$; "
   r"so'ng $|-10|=10$.",
   r"2-yo'l: $|a\cdot b|=|a|\cdot|b|$ xossasidan "
   r"$|-2|\cdot|5|=2\cdot5=10$.",
   r"Javob: $10$."]),
 (255, 2, r"$|-3|\cdot|-4|-|-12|$ ni hisoblang.",
  r"$0$", r"$24$", r"$-24$", r"$12$", "A",
  [r"Har bir modulni alohida ochamiz.",
   r"$|-3|=3$, \ $|-4|=4$, \ $|-12|=12$.",
   r"Amal tartibi: avval ko'paytirish. $3\cdot4=12$.",
   r"So'ng ayirish: $12-12=0$.",
   r"Bu $|a\cdot b|=|a|\cdot|b|$ xossasini tasdiqlaydi: "
   r"$|-3\cdot(-4)|=|12|=12$."]),
 (255, 4, r"$|a|=3$, $|b|=5$ va $a\cdot b<0$ bo'lsa, $a+b$ ning barcha "
          r"mumkin bo'lgan qiymatlari yig'indisini toping.",
  r"$0$", r"$2$", r"$-2$", r"$8$", "A",
  [r"$|a|=3$ dan $a=3$ yoki $a=-3$.",
   r"$|b|=5$ dan $b=5$ yoki $b=-5$.",
   r"$a\cdot b<0$ sharti ikkalasining ishorasi \emph{har xil} "
   r"bo'lishini talab qiladi.",
   r"1-hol: $a=3$, $b=-5$ $\Rightarrow$ $a+b=-2$.",
   r"2-hol: $a=-3$, $b=5$ $\Rightarrow$ $a+b=2$.",
   r"Qolgan ikki juftlik ($3$ va $5$; $-3$ va $-5$) shartni "
   r"qanoatlantirmaydi.",
   r"Qiymatlar yig'indisi: $-2+2=0$."]),
]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    yol = ILDIZ / "materials/yechimlar/topic-177.json"
    if yol.exists():
        y = json.loads(yol.read_text("utf-8"))
    else:
        y = {"topic_id": 177, "yechimlar": {}}
    n = 0
    for i, (mt, ball, savol, a, b, c, d, javob, qadamlar) in enumerate(M):
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t177a-%d-%d" % (mt, i)
        bor = db.execute("select id from question_bank_v2 where dedup_key=?",
                         (kalit,)).fetchone()
        if bor:
            y["yechimlar"][str(bor["id"])] = qadamlar
            continue
        cur = db.execute("""insert into question_bank_v2
            (source_pdf, source_page, stem_text, options_json, latex_body,
             answer_key, answer_explanation, figure_kind, section_no, topic_id,
             subtopic_id, method_type_id, difficulty_ball, difficulty_level,
             qc_visual, qc_answer, qc_classify, status, created_at,
             source_book, source_page_book, source_kind, dedup_key,
             priority, used_count)
            values (?,?,?,?,?,?,?,'none',?,?,?,?,?,?,'pass','pass','pass',
                    'qc_passed',datetime('now'),?,'-','kitob',?,0,0)""",
            (QT, 0, savol,
             json.dumps({"A": a, "B": b, "C": c, "D": d}, ensure_ascii=False),
             savol + TAB % (a, b, c, d), javob, qadamlar[-1],
             m["section_no"], m["topic_id"], m["subtopic_id"], mt, ball,
             DARAJA[ball], QT, kalit))
        y["yechimlar"][str(cur.lastrowid)] = qadamlar
        n += 1
    db.commit()
    yol.write_text(json.dumps(y, ensure_ascii=False, indent=1), "utf-8")
    print("A qismi: qo'shildi", n, "/", len(M))
    db.close()


if __name__ == "__main__":
    main()
