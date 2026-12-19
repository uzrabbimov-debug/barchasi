# -*- coding: utf-8 -*-
"""173-mavzu: bazadagi misollarga batafsil yechim."""
import json
from pathlib import Path

Y = {}

# ── 1-qism: bo'luvchilar soni ───────────────────────────────────
Y["162"] = [
 r"Avval $6!$ ni hisoblaymiz: $6!=1\cdot2\cdot3\cdot4\cdot5\cdot6=720$.",
 r"Endi $720$ ni tub ko'paytuvchilarga ajratamiz.",
 r"$720=16\cdot45=2^{4}\cdot3^{2}\cdot5$.",
 r"Bo'luvchilar soni formulasi: har darajaga $1$ qo'shib ko'paytiramiz.",
 r"$d=(4+1)(2+1)(1+1)=5\cdot3\cdot2=30$.",
]
Y["21835"] = [
 r"Har ikkala qavsni to'la kvadrat ko'rinishiga keltiramiz.",
 r"$x^{2}-4x+6=(x-2)^{2}+2\geq2$.",
 r"$x^{4}-8x^{2}+20=(x^{2}-4)^{2}+4\geq4$.",
 r"Ko'paytma $\geq2\cdot4=8$; tenglik faqat ikkala qavs eng kichik "
 r"qiymatini olganda, ya'ni $x=2$ da bo'ladi.",
 r"Demak $x_0=2$ va $40x_0=80$.",
 r"$80=2^{4}\cdot5$, \ $d(80)=(4+1)(1+1)=10$.",
]
Y["1496"] = [
 r"$p$, $q$, $r$ turli tub sonlar, demak kanonik yoyilma "
 r"$p^{1}q^{1}r^{1}$.",
 r"Har bir tubning darajasi $1$.",
 r"$d=(1+1)(1+1)(1+1)$.",
 r"$=2\cdot2\cdot2=8$.",
 r"Masalan $2\cdot3\cdot5=30$: bo'luvchilari $1,2,3,5,6,10,15,30$ -- $8$ ta.",
]
Y["1082"] = [
 r"Avval sonni hisoblaymiz.",
 r"$22^{2}=484$, \ $55^{2}=3025$, \ $66^{2}=4356$.",
 r"Yig'indi: $484+3025+4356=7865$.",
 r"Ajratamiz: $7865=5\cdot1573$; \ $1573=11\cdot143$; \ $143=11\cdot13$.",
 r"$7865=5\cdot11^{2}\cdot13$.",
 r"$d=(1+1)(2+1)(1+1)=2\cdot3\cdot2=12$.",
]
Y["767"] = [
 r"Har bir ko'paytuvchini ajratamiz.",
 r"$48=2^{4}\cdot3$, \ $70=2\cdot5\cdot7$, \ $144=2^{4}\cdot3^{2}$.",
 r"Ko'paytmada bir xil tublarning darajalari qo'shiladi.",
 r"$2$: $4+1+4=9$; \ $3$: $1+2=3$; \ $5$: $1$; \ $7$: $1$.",
 r"Ko'paytma $=2^{9}\cdot3^{3}\cdot5\cdot7$.",
 r"$d=(9+1)(3+1)(1+1)(1+1)=10\cdot4\cdot2\cdot2=160$.",
]
Y["770"] = [
 r"Ko'paytma: $5\cdot10\cdot15\cdots40$ -- bu $5$ ga karralilar, $8$ ta had.",
 r"Har biridan $5$ ni chiqaramiz: $5^{8}\cdot(1\cdot2\cdot3\cdots8)=5^{8}\cdot8!$.",
 r"$8!=40320=2^{7}\cdot3^{2}\cdot5\cdot7$.",
 r"Umumiy yoyilma: $2^{7}\cdot3^{2}\cdot5^{9}\cdot7$.",
 r"$d=(7+1)(2+1)(9+1)(1+1)=8\cdot3\cdot10\cdot2=480$.",
]
Y["1202"] = [
 r"$2016=2^{5}\cdot3^{2}\cdot7$.",
 r"Bo'luvchi juft bo'lishi uchun unda $2$ kamida bir marta bo'lishi kerak.",
 r"$2$ ning darajasi $1$ dan $5$ gacha -- $5$ ta tanlov "
 r"($0$ olinmaydi, aks holda toq bo'ladi).",
 r"$3$: $0..2$ -- $3$ ta; \ $7$: $0..1$ -- $2$ ta.",
 r"Juft bo'luvchilar soni: $5\cdot3\cdot2=30$.",
]
Y["1505"] = [
 r"$1250=2\cdot5^{4}$.",
 r"Juft bo'luvchida $2$ albatta qatnashadi, uning darajasi faqat $1$ "
 r"bo'lishi mumkin ($2$ ning darajasi yoyilmada $1$).",
 r"Qolgan qism $5^{4}$ ning bo'luvchisi: $5$ ta tanlov ($5^0..5^4$).",
 r"Juft bo'luvchilar soni: $1\cdot5=5$.",
 r"Ular: $2, 10, 50, 250, 1250$.",
]
Y["859"] = [
 r"Bo'luvchilar soni \textbf{toq} bo'ladi faqat to'la kvadratlarda.",
 r"Sabab: bo'luvchilar $d$ va $n/d$ juftlashadi; faqat $d=\sqrt{n}$ "
 r"o'ziga juft bo'ladi.",
 r"$100=10^{2}$ -- to'la kvadrat.",
 r"$121=11^{2}$ -- to'la kvadrat. \ $144=12^{2}$ -- to'la kvadrat.",
 r"$120$ va $154$ to'la kvadrat emas.",
 r"Demak $3$ ta son.",
]
Y["860"] = [
 r"Yana to'la kvadratlarni izlaymiz.",
 r"$96$: $9^{2}=81$, $10^{2}=100$ -- oralig'ida, kvadrat emas.",
 r"$125=5^{3}$ -- kvadrat emas.",
 r"$196=14^{2}$, \ $256=16^{2}$, \ $324=18^{2}$ -- uchalasi to'la kvadrat.",
 r"Demak $3$ ta.",
]
Y["22084"] = [
 r"$N=a^{2}b^{3}$, bunda $a$ va $b$ har xil tub sonlar.",
 r"$N$ eng kichik bo'lishi uchun eng kichik tubni eng katta darajaga berish "
 r"kerak.",
 r"Darajalar: $3$ (kattaroq) va $2$. Eng kichik tublar: $2$ va $3$.",
 r"$b=2$ (daraja $3$), $a=3$ (daraja $2$).",
 r"$N=3^{2}\cdot2^{3}=9\cdot8=72$.",
 r"Teskarisi ($a=2$, $b=3$) $4\cdot27=108$ berardi -- kattaroq.",
]
Y["940"] = [
 r"$42=2\cdot3\cdot7$, demak $N$ da $2$, $3$, $7$ darajalari kamida $1$.",
 r"$N=2^{a}3^{b}7^{c}\cdots$ va $d(N)=(a+1)(b+1)(c+1)\cdots=42$.",
 r"$a,b,c\geq1$ bo'lgani uchun har bir qavs kamida $2$.",
 r"$42=2\cdot3\cdot7$ -- uchta ko'paytuvchiga yoyish yagona yo'l "
 r"(qavslar $\geq2$).",
 r"Qavslarni $(a+1,b+1,c+1)$ ga taqsimlash: $3!=6$ ta tartib.",
 r"Demak $6$ ta son.",
]

# ── 2-qism: bo'luvchilar yig'indisi ─────────────────────────────
Y["702"] = [
 r"$60=2^{2}\cdot3\cdot5$.",
 r"Har bir tub uchun yig'indi tuzamiz.",
 r"$2$: $1+2+4=7$; \ $3$: $1+3=4$; \ $5$: $1+5=6$.",
 r"$\sigma(60)=7\cdot4\cdot6=168$.",
]
Y["1407"] = [
 r"$120=2^{3}\cdot3\cdot5$.",
 r"$2$: $1+2+4+8=15$.",
 r"$3$: $1+3=4$; \ $5$: $1+5=6$.",
 r"$\sigma(120)=15\cdot4\cdot6=360$.",
]
Y["700"] = [
 r"$40=2^{3}\cdot5$.",
 r"$2$ uchun: $1+2+4+8=15$.",
 r"$5$ uchun: $1+5=6$.",
 r"$\sigma(40)=15\cdot6=90$.",
]
Y["19483"] = [
 r"$\sigma(2^{2}\cdot3^{m})=(1+2+4)\cdot(1+3+\dots+3^{m})$.",
 r"Birinchi qavs: $7$.",
 r"Demak $7\cdot(1+3+\dots+3^{m})=91$, ya'ni "
 r"$1+3+\dots+3^{m}=13$.",
 r"$m=1$: $1+3=4$; \ $m=2$: $1+3+9=13$ -- mos!",
 r"$m=2$.",
]
Y["1226"] = [
 r"Bo'luvchilar $d$ va $\dfrac{A}{d}$ juft-juft bo'lib keladi.",
 r"Har juftning ko'paytmasi $A$ ga teng.",
 r"Juftlar soni $\dfrac{d(A)}{2}$.",
 r"Demak barcha bo'luvchilar ko'paytmasi $A^{d(A)/2}$.",
 r"Bu formula $d(A)$ toq bo'lganda ham ishlaydi -- o'rtada $\sqrt{A}$ qoladi.",
]

# ── 3-qism: bo'linuvchanlik xossalari ───────────────────────────
Y["11872"] = [
 r"$2m+3n=72$ tenglikdan $3n=72-2m$.",
 r"$72$ soni $3$ ga bo'linadi va $3n$ ham $3$ ga bo'linadi.",
 r"Demak $2m$ ham $3$ ga bo'linishi kerak; $2$ va $3$ o'zaro tub, "
 r"shuning uchun $m$ soni $3$ ga karrali.",
 r"$n$ eng katta bo'lishi uchun $m$ eng kichik bo'lsin: $m=3$.",
 r"$3n=72-6=66 \Rightarrow n=22$.",
]
Y["18351"] = [
 r"Tenglamani ochamiz: $m+n=2(m-n)$.",
 r"$m+n=2m-2n$.",
 r"$3n=m$, ya'ni $m=3n$.",
 r"Demak $m$ har doim $3$ ga bo'linadi.",
 r"Tekshirish: $n=2$ da $m=6$; $\dfrac{6+2}{6-2}=2$ -- to'g'ri.",
]
Y["867"] = [
 r"Sonni ochib yozamiz: $\overline{abcabc}=\overline{abc}\cdot1000+\overline{abc}$.",
 r"Umumiy ko'paytuvchini chiqaramiz: $=\overline{abc}\cdot1001$.",
 r"$1001=7\cdot11\cdot13$.",
 r"Demak son $7$ ga ham, $11$ ga ham, $13$ ga ham bo'linadi.",
 r"Masalan $123123=123\cdot1001$.",
]
Y["1184"] = [
 r"EKUB $=30$ bo'lsa, har bir son $30$ ga bo'linadi.",
 r"Tranzitivlik: $30$ ning har bir bo'luvchisiga ham bo'linadi.",
 r"$30=2\cdot3\cdot5$; bo'luvchilari $1,2,3,5,6,10,15,30$.",
 r"Bu ro'yxatda bo'lmagan son -- masalan $4$ yoki $9$ -- ga bo'linishi "
 r"shart emas.",
 r"Demak javob $30$ ning bo'luvchisi bo'lmagan variant.",
]
Y["952"] = [
 r"Har bir mulohazani tekshiramiz.",
 r"A) «Har bir qo'shiluvchi $37$ ga bo'linmasa, yig'indi ham bo'linmaydi» "
 r"-- bu \textbf{noto'g'ri}.",
 r"Qarshi misol: $36+1=37$; na $36$, na $1$ soni $37$ ga bo'linmaydi, "
 r"lekin yig'indi bo'linadi.",
 r"Qolgan variantlar bo'linuvchanlik xossalaridan bevosita kelib chiqadi.",
 r"Muhim: xossa faqat bir yo'nalishda ishlaydi -- «bo'linsa $\Rightarrow$ "
 r"yig'indi bo'linadi», teskarisi emas.",
]
Y["975"] = [
 r"A) «Har bir qo'shiluvchi $17$ ga bo'linmasa, yig'indi ham bo'linmaydi».",
 r"Qarshi misol: $10+7=17$.",
 r"Na $10$, na $7$ soni $17$ ga bo'linadi, lekin yig'indi $17$ ga teng.",
 r"Demak A noto'g'ri.",
]
Y["921"] = [
 r"A) «Son $4$ ga va $2$ ga bo'linsa, $8$ ga bo'linadi».",
 r"Qarshi misol: $4$ soni $4$ ga ham, $2$ ga ham bo'linadi, lekin $8$ ga yo'q.",
 r"Sabab: $4$ va $2$ o'zaro tub emas -- ularning EKUKi $8$ emas, $4$.",
 r"To'g'ri qoida: son $\text{EKUK}(4;2)=4$ ga bo'linadi.",
 r"Demak A noto'g'ri.",
]
Y["931"] = [
 r"C) «$15$ ga va $9$ ga bo'linsa, $105$ ga bo'linadi».",
 r"$15=3\cdot5$ va $9=3^{2}$ -- umumiy ko'paytuvchi $3$ bor, o'zaro tub emas.",
 r"Shuning uchun ko'paytmaga emas, EKUK ga bo'linadi: "
 r"$\text{EKUK}(15;9)=45$.",
 r"$105=3\cdot5\cdot7$ -- bunda $7$ qayerdan chiqdi? Hech qayerdan.",
 r"Demak C noto'g'ri.",
]
Y["949"] = [
 r"Har bir mulohazani alohida tekshiramiz.",
 r"1) Ikkita ketma-ket toq son: $2k+1$ va $2k+3$.",
 r"$(2k+3)^{2}-(2k+1)^{2}=(4k+4)\cdot2=8(k+1)$ -- $8$ ga bo'linadi, to'g'ri.",
 r"2) Ketma-ket uch son ko'paytmasi $4$ ga bo'linadi -- noto'g'ri: "
 r"$1\cdot2\cdot3=6$.",
 r"Faqat $6$ ga bo'linishi kafolatlangan.",
 r"To'g'ri mulohazalar sonini sanaymiz.",
]
Y["9497"] = [
 r"Tenglikdan: $2x+3y=6z$.",
 r"$x$ ni ajratamiz: $2x=6z-3y=3(2z-y)$.",
 r"O'ng tomon $3$ ga bo'linadi, demak $2x$ ham $3$ ga bo'linadi.",
 r"$2$ va $3$ o'zaro tub, shuning uchun $x$ ning o'zi $3$ ga bo'linadi.",
]
Y["8543"] = [
 r"$p^{2}-q^{2}=(p^{2}-1)-(q^{2}-1)$ ko'rinishida yozamiz.",
 r"$p$ toq bo'lgani uchun $p^{2}-1=(p-1)(p+1)$ -- ketma-ket ikki juft son "
 r"ko'paytmasi, ulardan biri $4$ ga bo'linadi $\Rightarrow$ $8$ ga bo'linadi.",
 r"$p$ soni $3$ ga bo'linmagani uchun $(p-1)(p+1)$ da biri $3$ ga bo'linadi.",
 r"Demak $p^{2}-1$ soni $24$ ga bo'linadi; $q^{2}-1$ ham shunday.",
 r"Ayirma ham $24$ ga bo'linadi.",
 r"Eng katta kafolatlangan bo'luvchi -- $24$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-173.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
