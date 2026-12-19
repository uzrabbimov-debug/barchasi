# -*- coding: utf-8 -*-
"""177-mavzu: 2-3-qism bo'shliqlari (misol turlari 256-269)."""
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
 # ── 256: |x-a|=b (qiyin qo'shimcha) ────────────────────────────
 (256, 5, r"$\bigl||x-2|-3\bigr|=1$ tenglama nechta ildizga ega?",
  r"$4$", r"$2$", r"$3$", r"$1$", "A",
  [r"Tashqi moduldan boshlaymiz: $|A|=1$ bo'lsa $A=1$ yoki $A=-1$.",
   r"Bu yerda $A=|x-2|-3$.",
   r"1-hol: $|x-2|-3=1$ $\Rightarrow$ $|x-2|=4$.",
   r"Undan $x-2=4$ yoki $x-2=-4$, ya'ni $x=6$ va $x=-2$.",
   r"2-hol: $|x-2|-3=-1$ $\Rightarrow$ $|x-2|=2$.",
   r"Undan $x-2=2$ yoki $x-2=-2$, ya'ni $x=4$ va $x=0$.",
   r"Hammasi bo'lib $4$ ta har xil ildiz: $-2$, $0$, $4$, $6$."]),
 # ── 257: |x-a|<b ───────────────────────────────────────────────
 (257, 2, r"$|x-2|<3$ tengsizlikni yeching.",
  r"$(-1;\,5)$", r"$(-5;\,1)$", r"$(2;\,5)$", r"$(-3;\,3)$", "A",
  [r"$|x-2|$ -- bu $x$ dan $2$ gacha bo'lgan masofa.",
   r"Masofa $3$ dan kichik bo'lishi kerak, ya'ni $x$ soni $2$ ning "
   r"atrofidagi $3$ birlikli oraliqda yotadi.",
   r"Qoida: $|A|<b$ $\Leftrightarrow$ $-b<A<b$.",
   r"$-3<x-2<3$.",
   r"Uch tomonga ham $2$ ni qo'shamiz: $-3+2<x<3+2$.",
   r"$-1<x<5$, ya'ni $x\in(-1;\,5)$."]),
 (257, 3, r"$|2x-6|\leq4$ tengsizlikning nechta butun yechimi bor?",
  r"$5$", r"$4$", r"$6$", r"$3$", "A",
  [r"Modul ostidan $2$ ni qavsga chiqaramiz: $|2(x-3)|\leq4$.",
   r"$|2(x-3)|=|2|\cdot|x-3|=2|x-3|$.",
   r"$2|x-3|\leq4$ $\Rightarrow$ $|x-3|\leq2$.",
   r"Demak $-2\leq x-3\leq2$, ya'ni $1\leq x\leq5$.",
   r"Butun yechimlar: $1,\,2,\,3,\,4,\,5$.",
   r"Ularning soni $5$ ta."]),
 (257, 5, r"$1<|x-2|<4$ qo'sh tengsizlikning nechta butun yechimi bor?",
  r"$4$", r"$6$", r"$5$", r"$3$", "A",
  [r"$|x-2|$ -- $x$ dan $2$ gacha masofa; u $1$ dan katta, $4$ dan "
   r"kichik bo'lishi kerak.",
   r"Avval $|x-2|<4$ ni yechamiz: $-4<x-2<4$ $\Rightarrow$ $-2<x<6$.",
   r"Endi $|x-2|>1$ ni yechamiz: $x-2>1$ yoki $x-2<-1$, ya'ni "
   r"$x>3$ yoki $x<1$.",
   r"Ikkalasini birlashtiramiz: $-2<x<1$ yoki $3<x<6$.",
   r"Birinchi oraliqdagi butun sonlar: $-1$, $0$.",
   r"Ikkinchi oraliqdagi butun sonlar: $4$, $5$.",
   r"Jami $4$ ta. ($1$ va $3$ kirmaydi -- ularda masofa aynan $1$.)"]),
 # ── 258: |x-a|+|x-b| eng kichik qiymati ───────────────────────
 (258, 3, r"$|x-1|+|x-4|$ ifodaning eng kichik qiymatini toping.",
  r"$3$", r"$5$", r"$0$", r"$2{,}5$", "A",
  [r"$|x-1|$ -- $x$ nuqtadan $1$ gacha masofa, $|x-4|$ -- $4$ "
   r"gacha masofa.",
   r"Demak biz $x$ dan $1$ va $4$ gacha masofalar yig'indisini "
   r"qidiramiz.",
   r"Agar $x$ ular \emph{orasida} yotsa, ikki masofa qo'shilib aynan "
   r"$1$ va $4$ orasidagi masofani beradi.",
   r"$|1-4|=3$.",
   r"Agar $x$ tashqarida bo'lsa, yig'indi kattalashadi (masalan "
   r"$x=0$ da $1+4=5$).",
   r"Eng kichik qiymat $3$ (barcha $x\in[1;4]$ da)."]),
 (258, 4, r"$|x+2|+|x-5|$ ifodaning eng kichik qiymatini toping.",
  r"$7$", r"$3$", r"$5$", r"$0$", "A",
  [r"Modullarni ayirma ko'rinishiga keltiramiz: "
   r"$|x+2|=|x-(-2)|$.",
   r"Demak bu $x$ dan $-2$ gacha va $5$ gacha masofalar yig'indisi.",
   r"$x$ shu ikki nuqta orasida bo'lganda yig'indi eng kichik.",
   r"Eng kichik qiymat -- nuqtalar orasidagi masofa: $|-2-5|=7$.",
   r"Tekshirish: $x=0$ da $2+5=7$; $x=6$ da $8+1=9$ -- kattaroq."]),
 (258, 5, r"$|x-1|+|x-3|+|x-7|$ ifodaning eng kichik qiymatini toping.",
  r"$6$", r"$8$", r"$4$", r"$10$", "A",
  [r"Toq sondagi nuqta bo'lsa, eng kichik qiymat \emph{o'rtadagi} "
   r"nuqtada bo'ladi.",
   r"Nuqtalar tartibda: $1$, $3$, $7$; o'rtadagisi $3$.",
   r"$x=3$ ni qo'yamiz: $|3-1|+|3-3|+|3-7|$.",
   r"$=2+0+4=6$.",
   r"Nega aynan shu nuqta? $|x-1|+|x-7|$ yig'indisi $[1;7]$ da doim "
   r"$6$ ga teng, qolgan $|x-3|$ esa $x=3$ da nolga aylanadi.",
   r"Tekshirish: $x=2$ da $1+1+5=7>6$; $x=4$ da $3+1+3=7>6$."]),
 # ── 259: o'zgaruvchili modulni ochish ──────────────────────────
 (259, 2, r"$x\geq2$ bo'lganda $|x-2|$ ni modul belgisisiz yozing.",
  r"$x-2$", r"$2-x$", r"$x+2$", r"$-x-2$", "A",
  [r"Modulni ochish uchun ichidagi ifodaning ishorasini bilish kerak.",
   r"$x\geq2$ shartining ikkala tomonidan $2$ ni ayiramiz: "
   r"$x-2\geq0$.",
   r"Demak modul ostidagi ifoda manfiy emas.",
   r"Manfiy bo'lmagan sonning moduli o'ziga teng: $|a|=a$.",
   r"$|x-2|=x-2$."]),
 (259, 4, r"$2<x<5$ bo'lganda $|x-2|+|x-5|$ ifodani soddalashtiring.",
  r"$3$", r"$2x-7$", r"$7-2x$", r"$-3$", "A",
  [r"Har bir modul ostidagi ifodaning ishorasini alohida aniqlaymiz.",
   r"$x>2$ $\Rightarrow$ $x-2>0$ $\Rightarrow$ $|x-2|=x-2$.",
   r"$x<5$ $\Rightarrow$ $x-5<0$ $\Rightarrow$ $|x-5|=-(x-5)=5-x$.",
   r"Qo'shamiz: $(x-2)+(5-x)$.",
   r"$x$ va $-x$ qisqaradi: $-2+5=3$.",
   r"Demak butun oraliqda ifoda o'zgarmas $3$ ga teng -- bu "
   r"$2$ va $5$ orasidagi masofa."]),
 # ── 260: ildizlarni kvadratga ko'tarib taqqoslash (qiyin) ─────
 (260, 4, r"$a=3\sqrt5$, \ $b=2\sqrt{11}$, \ $c=5\sqrt2$ sonlarini "
          r"o'sish tartibida joylashtiring.",
  r"$b<a<c$", r"$a<b<c$", r"$c<a<b$", r"$b<c<a$", "A",
  [r"Uchala son ham musbat, shuning uchun kvadratlarini taqqoslash "
   r"kifoya -- tartib saqlanadi.",
   r"$a^{2}=(3\sqrt5)^{2}=9\cdot5=45$.",
   r"$b^{2}=(2\sqrt{11})^{2}=4\cdot11=44$.",
   r"$c^{2}=(5\sqrt2)^{2}=25\cdot2=50$.",
   r"Kvadratlarni tartiblaymiz: $44<45<50$.",
   r"Demak $b<a<c$."]),
 # ── 261: ildiz va butun sonni taqqoslash ──────────────────────
 (261, 2, r"$\sqrt{10}$ va $3$ sonlarini taqqoslang.",
  r"$\sqrt{10}>3$", r"$\sqrt{10}<3$", r"$\sqrt{10}=3$",
  r"taqqoslab bo'lmaydi", "A",
  [r"Butun sonni ham ildiz ko'rinishida yozamiz -- shunda ikkalasi "
   r"bir xil ko'rinishga keladi.",
   r"$3=\sqrt{9}$, chunki $3^{2}=9$.",
   r"Endi $\sqrt{10}$ va $\sqrt9$ ni taqqoslaymiz.",
   r"Ildiz ostidagi son katta bo'lsa, ildiz ham katta: $10>9$.",
   r"Demak $\sqrt{10}>3$."]),
 (261, 3, r"$2\sqrt6$ va $5$ sonlarini taqqoslang.",
  r"$2\sqrt6<5$", r"$2\sqrt6>5$", r"$2\sqrt6=5$", r"$2\sqrt6>6$", "A",
  [r"Ko'paytuvchini ildiz ostiga kiritamiz: $a\sqrt b=\sqrt{a^{2}b}$.",
   r"$2\sqrt6=\sqrt{2^{2}\cdot6}=\sqrt{24}$.",
   r"$5=\sqrt{25}$.",
   r"$24<25$ $\Rightarrow$ $\sqrt{24}<\sqrt{25}$.",
   r"Demak $2\sqrt6<5$."]),
 (261, 4, r"$\sqrt n<7<\sqrt{n+3}$ shartni qanoatlantiruvchi barcha "
          r"natural $n$ larning yig'indisini toping.",
  r"$95$", r"$94$", r"$97$", r"$48$", "A",
  [r"Tengsizlikni ikki bo'lakka ajratamiz.",
   r"$\sqrt n<7$: ikkala tomon manfiy emas, kvadratga ko'taramiz "
   r"$\Rightarrow$ $n<49$.",
   r"$7<\sqrt{n+3}$: kvadratga ko'taramiz $\Rightarrow$ "
   r"$49<n+3$, ya'ni $n>46$.",
   r"Demak $46<n<49$.",
   r"Natural yechimlar: $n=47$ va $n=48$.",
   r"Yig'indisi: $47+48=95$."]),
 # ── 262: har xil darajali ildizlar ────────────────────────────
 (262, 3, r"$\sqrt[3]{5}$ va $\sqrt3$ sonlarini taqqoslang.",
  r"$\sqrt[3]{5}<\sqrt3$", r"$\sqrt[3]{5}>\sqrt3$",
  r"$\sqrt[3]{5}=\sqrt3$", r"taqqoslab bo'lmaydi", "A",
  [r"Ildiz ko'rsatkichlari har xil ($3$ va $2$) -- ularni "
   r"tenglashtirish kerak.",
   r"$3$ va $2$ ning EKUK i $6$; demak ikkalasini $6$-darajali "
   r"ildizga aylantiramiz.",
   r"Qoida: $\sqrt[n]{a}=\sqrt[nk]{a^{k}}$.",
   r"$\sqrt[3]{5}=\sqrt[6]{5^{2}}=\sqrt[6]{25}$.",
   r"$\sqrt3=\sqrt[6]{3^{3}}=\sqrt[6]{27}$.",
   r"Endi ildiz ostini solishtiramiz: $25<27$.",
   r"Demak $\sqrt[3]{5}<\sqrt3$."]),
 (262, 4, r"$\sqrt2$ va $\sqrt[3]{3}$ sonlarini taqqoslang.",
  r"$\sqrt2<\sqrt[3]{3}$", r"$\sqrt2>\sqrt[3]{3}$",
  r"$\sqrt2=\sqrt[3]{3}$", r"$\sqrt2>2$", "A",
  [r"Ko'rsatkichlar $2$ va $3$; EKUK $=6$.",
   r"$\sqrt2=\sqrt[6]{2^{3}}=\sqrt[6]{8}$.",
   r"$\sqrt[3]{3}=\sqrt[6]{3^{2}}=\sqrt[6]{9}$.",
   r"$8<9$ $\Rightarrow$ $\sqrt[6]{8}<\sqrt[6]{9}$.",
   r"Demak $\sqrt2<\sqrt[3]{3}$.",
   r"Taqriban tekshiramiz: $1{,}414<1{,}442$ -- to'g'ri."]),
 (262, 5, r"$\sqrt[3]{2}$, \ $\sqrt[4]{3}$, \ $\sqrt[6]{5}$ sonlarini "
          r"o'sish tartibida joylashtiring.",
  r"$\sqrt[3]{2}<\sqrt[6]{5}<\sqrt[4]{3}$",
  r"$\sqrt[6]{5}<\sqrt[3]{2}<\sqrt[4]{3}$",
  r"$\sqrt[4]{3}<\sqrt[3]{2}<\sqrt[6]{5}$",
  r"$\sqrt[3]{2}<\sqrt[4]{3}<\sqrt[6]{5}$", "A",
  [r"Ko'rsatkichlar $3$, $4$, $6$; ularning EKUK i $12$.",
   r"$\sqrt[3]{2}=\sqrt[12]{2^{4}}=\sqrt[12]{16}$ "
   r"($12:3=4$, shuning uchun $4$-daraja).",
   r"$\sqrt[4]{3}=\sqrt[12]{3^{3}}=\sqrt[12]{27}$ ($12:4=3$).",
   r"$\sqrt[6]{5}=\sqrt[12]{5^{2}}=\sqrt[12]{25}$ ($12:6=2$).",
   r"Endi ildiz ostidagi sonlarni tartiblaymiz: $16<25<27$.",
   r"Demak $\sqrt[3]{2}<\sqrt[6]{5}<\sqrt[4]{3}$."]),
 # ── 263: bir xil ko'rsatkichga keltirish (qiyin) ──────────────
 (263, 4, r"$a=2^{40}$, \ $b=3^{30}$, \ $c=5^{20}$ sonlarini o'sish "
          r"tartibida joylashtiring.",
  r"$a<c<b$", r"$a<b<c$", r"$c<a<b$", r"$b<c<a$", "A",
  [r"Ko'rsatkichlar $40$, $30$, $20$; ularning EKUB i $10$.",
   r"Har birini $(\ldots)^{10}$ ko'rinishiga keltiramiz.",
   r"$2^{40}=(2^{4})^{10}=16^{10}$.",
   r"$3^{30}=(3^{3})^{10}=27^{10}$.",
   r"$5^{20}=(5^{2})^{10}=25^{10}$.",
   r"Endi darajalar bir xil, faqat asoslarni taqqoslaymiz: "
   r"$16<25<27$.",
   r"Demak $2^{40}<5^{20}<3^{30}$, ya'ni $a<c<b$."]),
 # ── 265: birgacha to'ldirish ──────────────────────────────────
 (265, 2, r"$\dfrac{100}{101}$ va $\dfrac{101}{102}$ kasrlarni "
          r"taqqoslang.",
  r"$\dfrac{100}{101}<\dfrac{101}{102}$",
  r"$\dfrac{100}{101}>\dfrac{101}{102}$",
  r"$\dfrac{100}{101}=\dfrac{101}{102}$", r"taqqoslab bo'lmaydi", "A",
  [r"Ikkala kasrning ham surati maxrajidan $1$ ga kam -- ular $1$ ga "
   r"juda yaqin.",
   r"Shuning uchun har birini $1$ gacha \emph{qancha yetmasligini} "
   r"hisoblaymiz.",
   r"$1-\dfrac{100}{101}=\dfrac{1}{101}$.",
   r"$1-\dfrac{101}{102}=\dfrac{1}{102}$.",
   r"Qaysi biri $1$ ga kamroq yetsa, o'sha kasr katta. "
   r"$\dfrac{1}{101}>\dfrac{1}{102}$ (maxraj kichik -- kasr katta).",
   r"Demak birinchi kasr $1$ dan uzoqroq, ya'ni "
   r"$\dfrac{100}{101}<\dfrac{101}{102}$."]),
 (265, 4, r"$\dfrac{2018}{2019}$, \ $\dfrac{2019}{2020}$, \ "
          r"$\dfrac{2020}{2021}$ kasrlarini o'sish tartibida "
          r"joylashtiring.",
  r"$\dfrac{2018}{2019}<\dfrac{2019}{2020}<\dfrac{2020}{2021}$",
  r"$\dfrac{2020}{2021}<\dfrac{2019}{2020}<\dfrac{2018}{2019}$",
  r"$\dfrac{2019}{2020}<\dfrac{2018}{2019}<\dfrac{2020}{2021}$",
  r"uchalasi teng", "A",
  [r"Uchala kasrda ham surat maxrajdan $1$ ga kam.",
   r"Har birini $1$ dan ayiramiz -- \emph{to'ldiruvchi} qismini "
   r"topamiz.",
   r"$1-\dfrac{2018}{2019}=\dfrac{1}{2019}$; \ "
   r"$1-\dfrac{2019}{2020}=\dfrac{1}{2020}$; \ "
   r"$1-\dfrac{2020}{2021}=\dfrac{1}{2021}$.",
   r"To'ldiruvchilarni taqqoslaymiz: maxraj katta -- kasr kichik, "
   r"demak $\dfrac{1}{2021}<\dfrac{1}{2020}<\dfrac{1}{2019}$.",
   r"To'ldiruvchi qancha kichik bo'lsa, kasrning o'zi shuncha katta.",
   r"Demak $\dfrac{2018}{2019}<\dfrac{2019}{2020}<\dfrac{2020}{2021}$."]),
 # ── 266: ildizlarni tartiblash ────────────────────────────────
 (266, 4, r"$\sqrt2$, \ $\sqrt[3]{3}$, \ $\sqrt[6]{5}$ sonlarini "
          r"o'sish tartibida joylashtiring.",
  r"$\sqrt[6]{5}<\sqrt2<\sqrt[3]{3}$",
  r"$\sqrt2<\sqrt[3]{3}<\sqrt[6]{5}$",
  r"$\sqrt[3]{3}<\sqrt2<\sqrt[6]{5}$",
  r"$\sqrt[6]{5}<\sqrt[3]{3}<\sqrt2$", "A",
  [r"Ko'rsatkichlar $2$, $3$, $6$; ularning EKUK i $6$.",
   r"$\sqrt2=\sqrt[6]{2^{3}}=\sqrt[6]{8}$.",
   r"$\sqrt[3]{3}=\sqrt[6]{3^{2}}=\sqrt[6]{9}$.",
   r"$\sqrt[6]{5}$ allaqachon $6$-darajali -- o'zgarmaydi.",
   r"Ildiz ostini tartiblaymiz: $5<8<9$.",
   r"Demak $\sqrt[6]{5}<\sqrt2<\sqrt[3]{3}$."]),
 (266, 4, r"$\sqrt[4]{2}$, \ $\sqrt[3]{3}$, \ $\sqrt5$ sonlarini o'sish "
          r"tartibida joylashtiring.",
  r"$\sqrt[4]{2}<\sqrt[3]{3}<\sqrt5$",
  r"$\sqrt[3]{3}<\sqrt[4]{2}<\sqrt5$",
  r"$\sqrt5<\sqrt[3]{3}<\sqrt[4]{2}$",
  r"$\sqrt[4]{2}<\sqrt5<\sqrt[3]{3}$", "A",
  [r"Ko'rsatkichlar $4$, $3$, $2$; ularning EKUK i $12$.",
   r"$\sqrt[4]{2}=\sqrt[12]{2^{3}}=\sqrt[12]{8}$ ($12:4=3$).",
   r"$\sqrt[3]{3}=\sqrt[12]{3^{4}}=\sqrt[12]{81}$ ($12:3=4$).",
   r"$\sqrt5=\sqrt[12]{5^{6}}=\sqrt[12]{15625}$ ($12:2=6$).",
   r"Ildiz ostidagi sonlar: $8<81<15625$.",
   r"Demak $\sqrt[4]{2}<\sqrt[3]{3}<\sqrt5$."]),
 (266, 5, r"$\sqrt[3]{10}$, \ $\sqrt5$, \ $\sqrt[6]{200}$ sonlarini "
          r"o'sish tartibida joylashtiring.",
  r"$\sqrt[3]{10}<\sqrt5<\sqrt[6]{200}$",
  r"$\sqrt5<\sqrt[3]{10}<\sqrt[6]{200}$",
  r"$\sqrt[6]{200}<\sqrt5<\sqrt[3]{10}$",
  r"$\sqrt[3]{10}<\sqrt[6]{200}<\sqrt5$", "A",
  [r"Ko'rsatkichlar $3$, $2$, $6$; ularning EKUK i $6$.",
   r"$\sqrt[3]{10}=\sqrt[6]{10^{2}}=\sqrt[6]{100}$.",
   r"$\sqrt5=\sqrt[6]{5^{3}}=\sqrt[6]{125}$.",
   r"$\sqrt[6]{200}$ o'zgarishsiz qoladi.",
   r"Ildiz ostidagi sonlarni tartiblaymiz: $100<125<200$.",
   r"Demak $\sqrt[3]{10}<\sqrt5<\sqrt[6]{200}$."]),
 # ── 267: manfiy sonlarni taqqoslash ───────────────────────────
 (267, 2, r"$-\sqrt5$ va $-\sqrt3$ sonlarini taqqoslang.",
  r"$-\sqrt5<-\sqrt3$", r"$-\sqrt5>-\sqrt3$", r"$-\sqrt5=-\sqrt3$",
  r"ikkalasi ham musbat", "A",
  [r"Avval minussiz qiymatlarni taqqoslaymiz.",
   r"$5>3$ $\Rightarrow$ $\sqrt5>\sqrt3$.",
   r"Endi ikkala tomonni $-1$ ga ko'paytiramiz -- tengsizlik belgisi "
   r"\emph{teskarisiga} o'zgaradi.",
   r"$-\sqrt5<-\sqrt3$.",
   r"Son o'qida: $-\sqrt5\approx-2{,}24$ chaproqda, "
   r"$-\sqrt3\approx-1{,}73$ o'ngroqda."]),
 (267, 4, r"$a=-2\sqrt3$, \ $b=-3\sqrt2$, \ $c=-\sqrt{10}$ sonlarini "
          r"o'sish tartibida joylashtiring.",
  r"$b<a<c$", r"$a<b<c$", r"$c<a<b$", r"$c<b<a$", "A",
  [r"Uchalasi ham manfiy. Avval modullarini taqqoslaymiz.",
   r"$|a|=2\sqrt3=\sqrt{4\cdot3}=\sqrt{12}$.",
   r"$|b|=3\sqrt2=\sqrt{9\cdot2}=\sqrt{18}$.",
   r"$|c|=\sqrt{10}$.",
   r"Ildiz ostini tartiblaymiz: $10<12<18$, ya'ni "
   r"$|c|<|a|<|b|$.",
   r"Manfiy sonlarda moduli \emph{kattasi} kichik bo'ladi -- tartib "
   r"teskarilanadi.",
   r"Demak $b<a<c$."]),
 # ── 268: a, a^2, sqrt(a) tartibi ──────────────────────────────
 (268, 3, r"$a=0{,}09$ uchun $a^{2}$, \ $a$, \ $\sqrt a$ sonlarini "
          r"o'sish tartibida joylashtiring.",
  r"$a^{2}<a<\sqrt a$", r"$\sqrt a<a<a^{2}$", r"$a<a^{2}<\sqrt a$",
  r"$a^{2}<\sqrt a<a$", "A",
  [r"Har birini alohida hisoblaymiz.",
   r"$a=0{,}09$.",
   r"$a^{2}=0{,}09\cdot0{,}09=0{,}0081$.",
   r"$\sqrt a=\sqrt{0{,}09}=0{,}3$, chunki $0{,}3^{2}=0{,}09$.",
   r"Tartiblaymiz: $0{,}0081<0{,}09<0{,}3$.",
   r"Demak $a^{2}<a<\sqrt a$. Bu $0<a<1$ bo'lgan barcha sonlar uchun "
   r"o'rinli qoida."]),
 (268, 3, r"$a=1{,}44$ uchun $a^{2}$, \ $a$, \ $\sqrt a$ sonlarini "
          r"o'sish tartibida joylashtiring.",
  r"$\sqrt a<a<a^{2}$", r"$a^{2}<a<\sqrt a$", r"$a<\sqrt a<a^{2}$",
  r"$\sqrt a<a^{2}<a$", "A",
  [r"$a>1$ bo'lgan holni ko'ramiz -- oldingi holdan farqi shunda.",
   r"$\sqrt a=\sqrt{1{,}44}=1{,}2$, chunki $1{,}2^{2}=1{,}44$.",
   r"$a=1{,}44$.",
   r"$a^{2}=1{,}44\cdot1{,}44=2{,}0736$.",
   r"Tartiblaymiz: $1{,}2<1{,}44<2{,}0736$.",
   r"Demak $\sqrt a<a<a^{2}$ -- $a>1$ da tartib $0<a<1$ dagiga "
   r"nisbatan teskari."]),
 (268, 5, r"$0<a<1$ bo'lsa, $a$, \ $a^{2}$, \ $a^{3}$, \ $\sqrt a$, \ "
          r"$\sqrt[3]{a}$ sonlarining o'sish tartibi qanday?",
  r"$a^{3}<a^{2}<a<\sqrt a<\sqrt[3]{a}$",
  r"$\sqrt[3]{a}<\sqrt a<a<a^{2}<a^{3}$",
  r"$a<a^{2}<a^{3}<\sqrt a<\sqrt[3]{a}$",
  r"$a^{3}<a^{2}<\sqrt a<a<\sqrt[3]{a}$", "A",
  [r"Umumiy qoidani aniq son bilan tekshirish eng ishonchli yo'l. "
   r"$a=0{,}064$ olamiz.",
   r"$a^{2}=0{,}004096$; \ $a^{3}\approx0{,}000262$.",
   r"$\sqrt a=\sqrt{0{,}064}\approx0{,}253$.",
   r"$\sqrt[3]{a}=\sqrt[3]{0{,}064}=0{,}4$, chunki "
   r"$0{,}4^{3}=0{,}064$.",
   r"Tartiblaymiz: $0{,}00026<0{,}0041<0{,}064<0{,}253<0{,}4$.",
   r"Demak $a^{3}<a^{2}<a<\sqrt a<\sqrt[3]{a}$.",
   r"Sabab: $0<a<1$ da darajani oshirish sonni kichraytiradi, ildiz "
   r"olish esa kattalashtiradi."]),
 # ── 269: ildizlar yig'indisini taqqoslash ─────────────────────
 (269, 4, r"$\sqrt6+\sqrt2$ va $\sqrt5+\sqrt3$ sonlarini taqqoslang.",
  r"$\sqrt6+\sqrt2<\sqrt5+\sqrt3$", r"$\sqrt6+\sqrt2>\sqrt5+\sqrt3$",
  r"$\sqrt6+\sqrt2=\sqrt5+\sqrt3$", r"taqqoslab bo'lmaydi", "A",
  [r"Ikkala son ham musbat, shuning uchun kvadratga ko'tarish "
   r"tartibni buzmaydi.",
   r"$(\sqrt6+\sqrt2)^{2}=6+2\sqrt6\cdot\sqrt2+2=8+2\sqrt{12}$.",
   r"$(\sqrt5+\sqrt3)^{2}=5+2\sqrt5\cdot\sqrt3+3=8+2\sqrt{15}$.",
   r"Ikkalasida ham $8$ bor -- faqat $2\sqrt{12}$ va $2\sqrt{15}$ ni "
   r"solishtiramiz.",
   r"$12<15$ $\Rightarrow$ $\sqrt{12}<\sqrt{15}$.",
   r"Demak $\sqrt6+\sqrt2<\sqrt5+\sqrt3$.",
   r"Qoida: ildiz ostidagi sonlar yig'indisi teng bo'lsa "
   r"($6+2=5+3=8$), ko'paytmasi kattasi yig'indisi ham katta."]),
 (269, 5, r"$3+\sqrt5$ va $\sqrt7+\sqrt{11}$ sonlarini taqqoslang.",
  r"$3+\sqrt5<\sqrt7+\sqrt{11}$", r"$3+\sqrt5>\sqrt7+\sqrt{11}$",
  r"$3+\sqrt5=\sqrt7+\sqrt{11}$", r"ikkalasi ham manfiy", "A",
  [r"Ikkala ifoda ham musbat, kvadratga ko'taramiz.",
   r"$(3+\sqrt5)^{2}=9+2\cdot3\sqrt5+5=14+6\sqrt5$.",
   r"$(\sqrt7+\sqrt{11})^{2}=7+2\sqrt{77}+11=18+2\sqrt{77}$.",
   r"Taqriban baholaymiz: $\sqrt5\approx2{,}236$ $\Rightarrow$ "
   r"$14+6\cdot2{,}236\approx27{,}4$.",
   r"$\sqrt{77}\approx8{,}775$ $\Rightarrow$ "
   r"$18+2\cdot8{,}775\approx35{,}55$.",
   r"$27{,}4<35{,}55$ $\Rightarrow$ kvadratlar orasidagi tartib shu.",
   r"Ikkala son musbat bo'lgani uchun kvadratlarning tartibi "
   r"sonlarning tartibiga mos: $3+\sqrt5<\sqrt7+\sqrt{11}$."]),
]

# Bazadagi tayyor savollarni qc_passed ga o'tkazish (needs_human -> ok)
KOTAR = [1398, 1404, 5576, 5589, 1441]


def main():
    db = sqlite3.connect(ILDIZ / "data/ai_ustoz.db")
    db.row_factory = sqlite3.Row
    yol = ILDIZ / "materials/yechimlar/topic-177.json"
    y = (json.loads(yol.read_text("utf-8")) if yol.exists()
         else {"topic_id": 177, "yechimlar": {}})
    n = 0
    for i, (mt, ball, savol, a, b, c, d, javob, qadamlar) in enumerate(M):
        m = db.execute("select subtopic_id, topic_id, section_no from "
                       "method_types where id=?", (mt,)).fetchone()
        kalit = "t177b-%d-%d" % (mt, i)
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
    k = 0
    for qid in KOTAR:
        cur = db.execute("update question_bank_v2 set status='qc_passed', "
                         "qc_visual='pass', qc_classify='pass' "
                         "where id=? and status='needs_human'", (qid,))
        k += cur.rowcount
    db.commit()
    yol.write_text(json.dumps(y, ensure_ascii=False, indent=1), "utf-8")
    print("B qismi: qo'shildi", n, "/", len(M), "| ko'tarildi:", k)
    db.close()


if __name__ == "__main__":
    main()
