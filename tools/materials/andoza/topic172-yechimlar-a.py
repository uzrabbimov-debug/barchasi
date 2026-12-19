# -*- coding: utf-8 -*-
"""172-mavzu: bazadagi misollarga batafsil yechim (1-2-qism)."""
import json
from pathlib import Path

Y = {}

# ── 1-qism: kanonik yoyilma ─────────────────────────────────────
Y["622"] = [
 r"$xy=14$ va ikkala son ham tub bo'lishi kerak.",
 r"$14$ ni ko'paytuvchilarga yoyamiz: $1\cdot14$ yoki $2\cdot7$.",
 r"$1$ tub son emas (bitta bo'luvchisi bor), $14$ ham tub emas -- A yaramaydi.",
 r"$2$ va $7$ -- ikkalasi ham tub.",
 r"$3+11=14$, lekin bu \emph{yig'indi}; savolda ko'paytma so'ralgan -- "
 r"C varianti shu bilan chalg'itadi.",
]
Y["752"] = [
 r"$10\,000=10^4=(2\cdot5)^4=2^4\cdot5^4$.",
 r"Son $10$ ga bo'linishi uchun unda ham $2$, ham $5$ bo'lishi kerak.",
 r"Ikkala ko'paytuvchi ham $10$ ga bo'linmasligi shart, demak biri barcha "
 r"ikkilarni, ikkinchisi barcha beshliklarni olishi kerak.",
 r"$2^4=16$ va $5^4=625$.",
 r"Tekshirish: $16\cdot625=10\,000$; $16$ va $625$ $10$ ga bo'linmaydi.",
 r"Yig'indi: $16+625=641$.",
]
Y["528"] = [
 r"$72$ ni ustun usuli bilan ajratamiz.",
 r"$72:2=36$, \ $36:2=18$, \ $18:2=9$, \ $9:3=3$, \ $3:3=1$.",
 r"$72=2\cdot2\cdot2\cdot3\cdot3$.",
 r"Darajaga yig'amiz: $72=2^{3}\cdot3^{2}$.",
 r"$8\cdot9$ ham to'g'ri qiymat beradi, lekin bu \emph{tub} ko'paytuvchilarga "
 r"yoyilma emas -- B yaramaydi.",
]
Y["1637"] = [
 r"Avval sonni hisoblaymiz.",
 r"$5^{6}=15\,625$, \ $6^{4}=1296$.",
 r"$15\,625+1296-223=16\,698$.",
 r"Endi ajratamiz: $16\,698=2\cdot8349$; \ $8349=3\cdot2783$; "
 r"\ $2783=11\cdot253=11\cdot11\cdot23$.",
 r"Demak $16\,698=2\cdot3\cdot11^{2}\cdot23$.",
 r"$22=2\cdot11$ -- ikkala ko'paytuvchi yoyilmada bor, demak son $22$ ga bo'linadi.",
]
Y["32"] = [
 r"$2^{a}\cdot3^{b}=72$ tenglikni yechish uchun $72$ ni ajratamiz.",
 r"$72=8\cdot9$.",
 r"$8=2^{3}$, \ $9=3^{2}$, demak $72=2^{3}\cdot3^{2}$.",
 r"Kanonik yoyilma yagona bo'lgani uchun $a=3$, $b=2$.",
 r"$a+b=3+2=5$.",
]
Y["893"] = [
 r"$4200$ ni ajratamiz: $4200=42\cdot100$.",
 r"$42=2\cdot3\cdot7$, \ $100=2^{2}\cdot5^{2}$.",
 r"Demak $4200=2^{3}\cdot3\cdot5^{2}\cdot7$.",
 r"\textbf{Tub} bo'luvchilari (turli tublar): $2$, $3$, $5$, $7$.",
 r"Yig'indi: $2+3+5+7=17$.",
 r"Diqqat: savolda barcha bo'luvchilar emas, faqat tublari so'ralgan.",
]
Y["1045"] = [
 r"Umumiy ko'paytuvchini qavsdan chiqaramiz -- bu hisobni ancha yengillashtiradi.",
 r"$7^{6}+7^{4}=7^{4}(7^{2}+1)=2401\cdot50=120\,050$.",
 r"Son: $120\,050-86=119\,964$.",
 r"Ajratamiz: $119\,964=2^{2}\cdot29\,991=2^{2}\cdot3\cdot9997$; "
 r"$9997=13\cdot769$.",
 r"$119\,964=2^{2}\cdot3\cdot13\cdot769$.",
 r"$26=2\cdot13$ -- ikkalasi ham yoyilmada bor, demak son $26$ ga bo'linadi.",
]
Y["522"] = [
 r"$32$ ni ketma-ket $2$ ga bo'lamiz.",
 r"$32:2=16$, $16:2=8$, $8:2=4$, $4:2=2$, $2:2=1$ -- besh marta.",
 r"Demak $32=2^{5}$.",
 r"$2^{3}\cdot4$ va $4\cdot8$ ham $32$ beradi, lekin ularda $4$ va $8$ tub emas.",
]
Y["567"] = [
 r"$900$ to'la kvadrat: $900=30^{2}$.",
 r"$30=2\cdot3\cdot5$.",
 r"Darajaga ko'taramiz: $900=(2\cdot3\cdot5)^{2}=2^{2}\cdot3^{2}\cdot5^{2}$.",
 r"To'la kvadratning yoyilmasida barcha darajalar juft bo'ladi -- "
 r"bu tez tekshirish usuli.",
]
Y["989"] = [
 r"Sonni qulay bo'laklarga ajratamiz: $26\,100=261\cdot100$.",
 r"$261=9\cdot29=3^{2}\cdot29$.",
 r"$100=2^{2}\cdot5^{2}$.",
 r"$26\,100=2^{2}\cdot3^{2}\cdot5^{2}\cdot29$.",
 r"Turli tub bo'luvchilar: $2$, $3$, $5$, $29$.",
 r"Yig'indi: $2+3+5+29=39$.",
]
Y["10591"] = [
 r"$2321$ ni tublarga bo'lib sinaymiz.",
 r"$2$, $3$, $5$, $7$ ga bo'linmaydi (toq; $2{+}3{+}2{+}1=8$; oxiri $1$; "
 r"$2321:7$ qoldiqli).",
 r"$11$: $2321:11=211$ -- butun!",
 r"$211$ tub ekanini tekshiramiz: $\sqrt{211}<15$, u $2,3,5,7,11,13$ ga "
 r"bo'linmaydi -- demak tub.",
 r"Tub bo'luvchilar: $11$ va $211$.",
 r"Yig'indi: $11+211=222$.",
]
Y["754"] = [
 r"Murakkab son $n$ ning eng kichik tub bo'luvchisi $p$ uchun $p^{2}\leq n$.",
 r"Ikki xonali sonlarda $n\leq99$, demak $p\leq9$: mumkin bo'lgan eng kichik "
 r"tub bo'luvchilar faqat $2,3,5,7$.",
 r"Beshta son o'zaro juft-juft tub bo'lsa, ularning eng kichik tub "
 r"bo'luvchilari ham har xil bo'lishi kerak.",
 r"Lekin bunday tublar atigi $4$ ta ($2,3,5,7$).",
 r"Beshta songa besh xil tub yetmaydi -- demak bunday beshlik yo'q.",
]
Y["7291"] = [
 r"$15!=1\cdot2\cdot3\cdots15$ -- ko'paytmaga $1$ dan $15$ gacha barcha "
 r"sonlar kiradi.",
 r"Demak $15$ dan oshmaydigan har bir tub son $15!$ ning bo'luvchisi.",
 r"$15$ gacha tublar: $2,3,5,7,11,13$.",
 r"Ularni sanaymiz: $6$ ta.",
 r"$15$ dan katta tublar ($17,19,\dots$) ko'paytmada qatnashmaydi.",
]
Y["1524"] = [
 r"Umumiy ko'paytuvchini chiqaramiz: $30!=30\cdot29!$.",
 r"$29!+30!=29!(1+30)=29!\cdot31$.",
 r"$23\leq29$ bo'lgani uchun $23$ soni $29!$ ning ko'paytuvchisi -- bo'linadi.",
 r"$31$ ham alohida ko'paytuvchi sifatida bor -- bo'linadi.",
 r"$41>31$ va $29!$ da ham yo'q... lekin savolda \emph{eng kichik} "
 r"bo'linmaydigan son so'ralgan.",
 r"$37$: u $29!$ da yo'q ($37>29$) va $31$ ga ham teng emas -- "
 r"demak $37$ ga bo'linmaydi, va u $41$ dan kichik.",
]

# ── 2-qism: EKUB va EKUK ────────────────────────────────────────
Y["515"] = [
 r"Ikkala sonni tub ko'paytuvchilarga ajratamiz.",
 r"$1440=2^{5}\cdot3^{2}\cdot5$.",
 r"$1200=2^{4}\cdot3\cdot5^{2}$.",
 r"EKUB uchun \emph{umumiy} tublarning \textbf{eng kichik} darajalarini olamiz.",
 r"$2$: $\min(5,4)=4$; \ $3$: $\min(2,1)=1$; \ $5$: $\min(1,2)=1$.",
 r"$\text{EKUB}=2^{4}\cdot3\cdot5=16\cdot15=240$.",
]
Y["1186"] = [
 r"$1001$ mashhur yoyilmaga ega: $1001=7\cdot11\cdot13$.",
 r"$111111$ ni ham shu orqali yoyamiz: $111111=111\cdot1001$.",
 r"$111=3\cdot37$, demak $111111=3\cdot37\cdot7\cdot11\cdot13$.",
 r"Umumiy ko'paytuvchilar: $7$, $11$, $13$.",
 r"$\text{EKUB}=7\cdot11\cdot13=1001$.",
 r"Boshqacha aytganda $111111$ soni $1001$ ga bo'linadi, shuning uchun "
 r"EKUB kichik sonning o'ziga teng.",
]
Y["545"] = [
 r"$6=2\cdot3$, \ $28=2^{2}\cdot7$.",
 r"EKUK uchun barcha tublarning \textbf{eng katta} darajalari olinadi.",
 r"$2$: $\max(1,2)=2$; \ $3$: faqat birinchisida; \ $7$: faqat ikkinchisida.",
 r"$\text{EKUK}=2^{2}\cdot3\cdot7=84$.",
 r"$168=6\cdot28$ -- bu ko'paytma; sonlar o'zaro tub emas, "
 r"shuning uchun EKUK ko'paytmadan kichik.",
]
Y["1327"] = [
 r"$N$ soni $\dfrac{a}{b}$ ga qoldiqsiz bo'linishi uchun "
 r"$N:\dfrac{a}{b}=\dfrac{Nb}{a}$ butun bo'lishi kerak.",
 r"Demak $N$ soni $a$ ga bo'linishi kerak (maxrajlar muhim emas).",
 r"Suratlar: $10$, $8$, $15$.",
 r"$N$ ularning umumiy karralisi bo'lsin, eng kichigi -- EKUK.",
 r"$10=2\cdot5$, $8=2^{3}$, $15=3\cdot5$.",
 r"$\text{EKUK}=2^{3}\cdot3\cdot5=120$.",
]
Y["1192"] = [
 r"Shart: $a=n\cdot b$, ya'ni $a$ soni $b$ ga bo'linadi.",
 r"Bir son ikkinchisiga bo'linsa, kichigi EKUB, kattasi EKUK bo'ladi.",
 r"$\text{EKUB}(a;b)=b$, \ $\text{EKUK}(a;b)=a=nb$.",
 r"Nisbat: $\dfrac{\text{EKUK}}{\text{EKUB}}=\dfrac{nb}{b}=n$.",
]
Y["527"] = [
 r"Uchala sonni ajratamiz.",
 r"$24=2^{3}\cdot3$, \ $36=2^{2}\cdot3^{2}$, \ $80=2^{4}\cdot5$.",
 r"EKUB uchun \emph{uchalasida ham} bor tublarni olamiz.",
 r"$3$ soni $80$ da yo'q, $5$ soni $24$ va $36$ da yo'q -- faqat $2$ qoladi.",
 r"$2$ ning eng kichik darajasi: $\min(3,2,4)=2$.",
 r"$\text{EKUB}=2^{2}=4$.",
]
Y["533"] = [
 r"$120=2^{3}\cdot3\cdot5$, \ $96=2^{5}\cdot3$, \ $180=2^{2}\cdot3^{2}\cdot5$.",
 r"Uchalasida bor tublar: $2$ va $3$ ($5$ soni $96$ da yo'q).",
 r"$2$: $\min(3,5,2)=2$; \ $3$: $\min(1,1,2)=1$.",
 r"$\text{EKUB}=2^{2}\cdot3=12$.",
]
Y["613"] = [
 r"Do'stlar soni kitoblarni ham, daftarlarni ham teng bo'lishi kerak.",
 r"Demak bu son $16$ ni ham, $24$ ni ham qoldiqsiz bo'lishi shart -- "
 r"ya'ni umumiy bo'luvchi.",
 r"«Eng ko'pi bilan» so'ralgani uchun \emph{eng katta} umumiy bo'luvchi kerak.",
 r"$16=2^{4}$, \ $24=2^{3}\cdot3$.",
 r"$\text{EKUB}(16;24)=2^{3}=8$.",
 r"Har bir do'st $2$ ta kitob va $3$ ta daftar oladi.",
]
Y["629"] = [
 r"Guruh hajmi o'g'il bolalar sonini ham, qizlar sonini ham teng bo'lishi kerak.",
 r"Demak guruh hajmi $16$ va $12$ ning umumiy bo'luvchisi.",
 r"Eng katta guruh uchun EKUB olamiz.",
 r"$16=2^{4}$, \ $12=2^{2}\cdot3$; \ $\text{EKUB}=2^{2}=4$.",
 r"Guruhlar soni: $16:4+12:4=4+3=7$ ta.",
]
Y["633"] = [
 r"Ikkala qatordagi birinchi umumiy son -- eng kichik umumiy karrali.",
 r"$18=2\cdot3^{2}$, \ $15=3\cdot5$.",
 r"EKUK: barcha tublarning eng katta darajalari.",
 r"$2^{1}\cdot3^{2}\cdot5=2\cdot9\cdot5=90$.",
 r"Tekshirish: $90:18=5$, \ $90:15=6$ -- ikkalasi ham butun.",
]
Y["21829"] = [
 r"Kub yasash uchun uning qirrasi har bir g'isht o'lchamiga bo'linishi kerak.",
 r"Demak qirra $8$, $12$ va $15$ ning umumiy karralisi; eng kichik kub uchun "
 r"EKUK olamiz.",
 r"$8=2^{3}$, \ $12=2^{2}\cdot3$, \ $15=3\cdot5$.",
 r"$\text{EKUK}=2^{3}\cdot3\cdot5=120$ sm.",
 r"Kub hajmi: $120^{3}=1\,728\,000$ sm$^3$; bitta g'isht hajmi "
 r"$8\cdot12\cdot15=1440$ sm$^3$.",
 r"G'ishtlar soni: $1\,728\,000:1440=1200$ dona.",
]
Y["591"] = [
 r"$12=2^{2}\cdot3$, \ $16=2^{4}$.",
 r"$\text{EKUB}$: umumiy tub $2$, eng kichik daraja $2^{2}=4$.",
 r"$\text{EKUK}$: $2^{4}\cdot3=48$.",
 r"Yig'indi: $4+48=52$.",
 r"Tekshirish: $\text{EKUB}\cdot\text{EKUK}=4\cdot48=192=12\cdot16$ -- to'g'ri.",
]
Y["10775"] = [
 r"Uchala sonni ajratamiz.",
 r"$180=2^{2}\cdot3^{2}\cdot5$, \ $420=2^{2}\cdot3\cdot5\cdot7$, "
 r"\ $630=2\cdot3^{2}\cdot5\cdot7$.",
 r"$\text{EKUK}$ -- har tubning eng katta darajasi: "
 r"$2^{2}\cdot3^{2}\cdot5\cdot7=1260$.",
 r"$\text{EKUB}$ -- uchalasida bor tublarning eng kichik darajasi: "
 r"$2\cdot3\cdot5=30$.",
 r"Nisbat: $\dfrac{1260}{30}=42$.",
]
Y["18589"] = [
 r"Kesmadagi butun koordinatali nuqtalar soni koordinata farqlarining EKUBi "
 r"orqali topiladi.",
 r"$\Delta x=43-3=40$, \ $\Delta y=27-2=25$.",
 r"$\text{EKUB}(40;25)=5$.",
 r"Kesma ichida $5$ ta teng bo'lak hosil bo'ladi, bo'linish nuqtalari "
 r"$5+1=6$ ta (ikkala uch ham hisobga olinadi).",
 r"Demak $6$ ta butun koordinatali nuqta.",
]
Y["18588"] = [
 r"$\Delta x=34-2=32$, \ $\Delta y=31-7=24$.",
 r"$\text{EKUB}(32;24)=8$.",
 r"Kesma $8$ ta teng bo'lakka bo'linadi.",
 r"Butun koordinatali nuqtalar: $8+1=9$ ta.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-172.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
