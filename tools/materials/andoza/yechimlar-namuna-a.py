# -*- coding: utf-8 -*-
"""170-mavzu: bazadagi misollar uchun batafsil yechimlar (1-2-qism)."""
import json
from pathlib import Path

Y = {}

# ── 1-qism ──────────────────────────────────────────────────────
Y["519"] = [
 r"Bu ifoda sonning \textbf{xona qo'shiluvchilari} ko'rinishi. Har ko'paytma bitta xonani beradi.",
 r"$8\cdot10000=80\,000$ - o'n minglar xonasida $8$.",
 r"$5\cdot1000=5000$ - minglar xonasida $5$.",
 r"$3\cdot100=300$ - yuzlar xonasida $3$; $7\cdot10=70$ - o'nlar xonasida $7$; oxirgi $9$ - birlar.",
 r"Raqamlarni chapdan o'ngga terib yozamiz: $8\,5\,3\,7\,9$.",
 r"Tekshirish: $80000+5000+300+70+9=85\,379$.",
]
Y["525"] = [
 r"Yana xona qo'shiluvchilari, faqat bu safar $100$ oldida ko'paytuvchi yozilmagan - u $1\cdot100$ demakdir.",
 r"$6\cdot10000=60\,000$, \ $9\cdot1000=9000$, \ $100=1\cdot100$, \ $5\cdot10=50$, \ $7$ - birlar.",
 r"Demak raqamlar: o'n minglar $6$, minglar $9$, yuzlar $1$, o'nlar $5$, birlar $7$.",
 r"Son: $69\,157$.",
 r"\textbf{Diqqat:} yuzlar xonasi $0$ emas, $1$ - shuning uchun B javobi noto'g'ri.",
]
Y["882"] = [
 r"Ikki xonali sonni $\overline{ab}=10a+b$ deb yozamiz ($a$ - o'nlar, $b$ - birlar).",
 r"Shart: raqamlar yig'indisi sonning $\tfrac14$ qismiga teng, ya'ni $a+b=\dfrac{10a+b}{4}$.",
 r"Maxrajdan qutulamiz - ikkala tomonni $4$ ga ko'paytiramiz: $4a+4b=10a+b$.",
 r"$a$ larni bir tomonga, $b$ larni ikkinchisiga: $3b=6a$, demak $b=2a$.",
 r"Endi $a$ ni birma-bir sinaymiz: $a=1\Rightarrow b=2$ (son $12$), $a=2\Rightarrow 24$, $a=3\Rightarrow 36$, $a=4\Rightarrow 48$.",
 r"$a=5$ bo'lsa $b=10$ chiqadi - raqam $9$ dan katta bo'la olmaydi, to'xtaymiz.",
 r"Eng kattasi $48$; uning birlar raqami $8$.",
]
Y["1214"] = [
 r"Dastlabki sonni $N=\overline{ab}=10a+b$ deylik.",
 r"O'nlar raqamiga $3$ qo'shilsa son $30$ ga ortadi (chunki o'nlar xonasi $10$ marta og'ir), birlarga $1$ qo'shilsa $1$ ga ortadi.",
 r"Demak yangi son $N+31$.",
 r"Shart: $N+(N+31)=135$, ya'ni $2N=104$, $N=52$.",
 r"Tekshiramiz: $52$ dan $83$ hosil bo'ladi ($5{+}3=8$, $2{+}1=3$) va $52+83=135$. To'g'ri.",
]
Y["783"] = [
 r"Uch xonali sonni ochib yozamiz: $\overline{klm}=100k+10l+m$, \ $\overline{mlk}=100m+10l+k$.",
 r"Qo'shamiz: $101k+101m+20l=101(k+m)+20l=746$.",
 r"$l$ raqam, ya'ni $l\leq9$, demak $20l\leq180$.",
 r"U holda $101(k+m)\geq746-180=566$, bundan $k+m\geq6$ (chunki $101\cdot5=505<566$).",
 r"$k+m=6$: $101\cdot6=606$, qolgani $746-606=140=20l\Rightarrow l=7$. Mos keladi.",
 r"$k+m=7$: $746-707=39$, bu $20$ ga bo'linmaydi - mos emas.",
 r"Demak $(m+k)\cdot l=6\cdot7=42$.",
]
Y["797"] = [
 r"$\overline{abc}=100a+10b+c$, \ $\overline{ab}=10a+b$.",
 r"Yig'indisi: $110a+11b+c=1073$.",
 r"$110a+11b=11(10a+b)$ - bu son $11$ ga karrali.",
 r"$1073$ ni $11$ ga bo'lamiz: $1073=11\cdot97+6$. Demak qoldiq $c=6$.",
 r"Qolgani: $11(10a+b)=1067$, ya'ni $10a+b=97$, bundan $a=9$, $b=7$.",
 r"$a+b+c=9+7+6=22$.",
]
Y["13783"] = [
 r"Avval ko'paytmani sodda ko'rinishga keltiramiz - barchasini $2$ va $5$ darajalariga ajratamiz.",
 r"$8^7=(2^3)^7=2^{21}$, \ $25^8=(5^2)^8=5^{16}$, \ $225=9\cdot25=3^2\cdot5^2$.",
 r"Ko'paytma $=2^{21}\cdot3^2\cdot5^{16}\cdot5^2=2^{21}\cdot3^2\cdot5^{18}$.",
 r"$2^{21}=2^3\cdot2^{18}$, shuning uchun $=9\cdot8\cdot(2^{18}5^{18})=72\cdot10^{18}$.",
 r"Ya'ni son $72$ dan keyin $18$ ta nol.",
 r"Unga $1234$ qo'shsak, oxirgi to'rtta nol o'rniga $1234$ turadi: $72\underbrace{0\dots0}_{14}1234$.",
 r"Raqamlar yig'indisi: $7+2+1+2+3+4=19$ (nollar hech narsa qo'shmaydi).",
]
Y["14337"] = [
 r"Uch xonali son $\overline{abc}$, sharti $\overline{abc}<945$. Raqamlar yig'indisi $a+b+c$ ni eng katta qilmoqchimiz.",
 r"Eng katta yig'indi $9+9+9=27$, lekin $999>945$ - yaramaydi.",
 r"Yuzlar raqami $9$ bo'lsa, son $945$ dan kichik bo'lishi uchun $\overline{bc}<45$ kerak. Eng yaxshisi $939$: yig'indi $9+3+9=21$.",
 r"Yuzlar raqami $8$ bo'lsa, son avtomatik $945$ dan kichik. Qolgan ikki xonaga eng kattasi: $899$.",
 r"Yig'indi $8+9+9=26$.",
 r"$26>21$, demak eng katta qiymat $26$.",
]
Y["918"] = [
 r"Berilgan ikki xonali son $N$ bo'lsin.",
 r"O'ng tomoniga $4$ yozilsa son $10$ marta kattalashib, ustiga $4$ qo'shiladi: $10N+4$.",
 r"Shart: $10N+4=\dfrac{N}{4}+511$.",
 r"Kasrdan qutulish uchun ikkala tomonni $4$ ga ko'paytiramiz: $40N+16=N+2044$.",
 r"$39N=2028$, \ $N=52$.",
 r"Tekshirish: $524=\dfrac{52}{4}+511=13+511=524$. To'g'ri.",
]
Y["1390"] = [
 r"To'g'ri ustunli ko'paytirishda ikkinchi qismiy ko'paytma bir xona \textbf{chapga} suriladi, ya'ni aslida $10$ ga ko'paytiriladi.",
 r"To'g'ri natija: $\overline{ab}\cdot23=3\cdot\overline{ab}+20\cdot\overline{ab}$.",
 r"Bu yerda surish yo'qolgan, shuning uchun ikkinchi qismiy ko'paytma $20\cdot\overline{ab}$ emas, $2\cdot\overline{ab}$ holida qo'shilgan.",
 r"Demak xato yig'indi: $3\cdot\overline{ab}+2\cdot\overline{ab}=5\cdot\overline{ab}=285$.",
 r"Bundan $\overline{ab}=57$.",
 r"Tekshirish: $57\cdot3=171$ va $57\cdot2=114$; $171+114=285$ - mos.",
 r"To'g'ri natija: $57\cdot23=1311$.",
]
Y["303"] = [
 r"$\overline{ab}=10a+b$, \ $\overline{ba}=10b+a$.",
 r"Qo'shamiz: $11a+11b=11(a+b)$.",
 r"Demak bunday yig'indi doim $11$ ga bo'linadi.",
 r"Variantlarni tekshiramiz: $44=11\cdot4$, \ $55=11\cdot5$, \ $88=11\cdot8$ - bo'linadi.",
 r"$67:11$ butun emas ($11\cdot6=66$).",
 r"Demak $67$ hech qachon hosil bo'lmaydi.",
]
Y["835"] = [
 r"Son $\overline{ab}=10a+b$, sharti $a+b=10$.",
 r"O'rin almashtirilgan son $10b+a$ va u dastlabkisidan $54$ ga \textbf{kichik}.",
 r"Ayirma: $(10a+b)-(10b+a)=9(a-b)=54$, demak $a-b=6$.",
 r"Ikki tenglama: $a+b=10$ va $a-b=6$. Ularni qo'shsak $2a=16$, $a=8$; u holda $b=2$.",
 r"Son $82$. Tekshirish: $82-28=54$. To'g'ri.",
 r"Raqamlar ko'paytmasi: $8\cdot2=16$.",
]
Y["890"] = [
 r"Son $\overline{abc}=100a+10b+c$; birlar va o'nlar almashsa $\overline{acb}=100a+10c+b$.",
 r"Ayirma: $(100a+10c+b)-(100a+10b+c)=9(c-b)$.",
 r"Shart: $9(c-b)=45$, demak $c-b=5$.",
 r"$b$ va $c$ raqamlar: $b=0,c=5$; $b=1,c=6$; $b=2,c=7$; $b=3,c=8$; $b=4,c=9$ - $5$ ta juftlik.",
 r"$a$ esa bosh raqam, $1$ dan $9$ gacha - $9$ ta imkon.",
 r"Jami: $9\cdot5=45$ ta son.",
]
Y["7649"] = [
 r"Har bir sonni ochib yozamiz:",
 r"$\overline{abc}=100a+10b+c$, \ $\overline{bca}=100b+10c+a$, \ $\overline{cab}=100c+10a+b$.",
 r"Qo'shamiz va bir xil harflarni yig'amiz: $a$ oldida $100+1+10=111$, $b$ oldida ham $111$, $c$ oldida ham $111$.",
 r"Demak yig'indi $=111(a+b+c)$.",
 r"$a+b+c=12$ bo'lgani uchun: $111\cdot12=1332$.",
]

# ── 2-qism ──────────────────────────────────────────────────────
Y["380"] = [
 r"Qavs yo'q, lekin ikkala bosqich amali bor.",
 r"Qoida: avval II bosqich (ko'paytirish/bo'lish), keyin I bosqich (qo'shish/ayirish).",
 r"Avval $3\cdot2=6$.",
 r"So'ng $18-6=12$.",
 r"Agar chapdan o'ngga hisoblasak $15\cdot2=30$ chiqardi - bu keng tarqalgan xato.",
]
Y["381"] = [
 r"Ikkita ko'paytma va bitta qo'shish bor. Avval ko'paytmalar.",
 r"$5\cdot6=30$.",
 r"$7\cdot8=56$.",
 r"Endi qo'shamiz: $30+56=86$.",
]
Y["388"] = [
 r"Qavs bor - eng avval qavs ichi hisoblanadi.",
 r"$25-17=8$.",
 r"Keyin ko'paytiramiz: $6\cdot8=48$.",
 r"Taqsimot qonuni bilan tekshirish mumkin: $6\cdot25-6\cdot17=150-102=48$.",
]
Y["389"] = [
 r"Avval qavs ichi: $12-5=7$.",
 r"Endi ifoda $18\cdot7-13\cdot7$ ko'rinishida.",
 r"Ikkala qo'shiluvchida $7$ umumiy - uni qavsdan chiqaramiz: $(18-13)\cdot7$.",
 r"$=5\cdot7=35$.",
 r"Oddiy yo'l bilan ham xuddi shu: $126-91=35$.",
]
Y["410"] = [
 r"«Qulay usul» - yaxlit son ($100$, $1000$) beradigan juftlarni izlash demakdir.",
 r"$28+72=100$ - birinchi juft.",
 r"$148+52=200$ - ikkinchi juft.",
 r"Qo'shishning o'rin almashtirish va guruhlash qonunlari buni ruxsat etadi.",
 r"$100+200=300$.",
]
Y["411"] = [
 r"Yaxlit natija beradigan juftlarni qidiramiz.",
 r"$19+81=100$.",
 r"$32+168=200$.",
 r"$100+200=300$.",
]
Y["387"] = [
 r"Qavs ichini hisoblaymiz: $18+2=20$.",
 r"$23-20=3$.",
 r"Xossa bilan ham bo'ladi: $a-(b+c)=a-b-c$, ya'ni $23-18-2=3$.",
]
Y["396"] = [
 r"Ifodada qavs, ko'paytirish, bo'lish va ayirish bor - tartibga qat'iy amal qilamiz.",
 r"Eng ichkarisi: $3\cdot0=0$ (nolga ko'paytirilgan har narsa nol).",
 r"Qavs: $2+0=2$.",
 r"II bosqich amallari: $48:4=12$ va $15\cdot2=30$.",
 r"I bosqich, chapdan o'ngga: $84-12=72$, keyin $72+30=102$.",
]
Y["1435"] = [
 r"Bu $32$ ta ko'paytuvchidan iborat uzun ko'paytma. Hammasini hisoblash shart emas.",
 r"Ko'paytma nolga teng bo'lishi uchun \textbf{bitta} ko'paytuvchi nol bo'lsa kifoya.",
 r"Qaysi $k$ da $2-\dfrac{32}{k}=0$? Bu $\dfrac{32}{k}=2$, ya'ni $k=16$.",
 r"$k=16$ ko'paytuvchilar orasida bor ($1$ dan $32$ gacha).",
 r"Demak butun ko'paytma $0$ ga teng.",
]
Y["415"] = [
 r"Ikkala qo'shiluvchida $47$ umumiy ko'paytuvchi.",
 r"Taqsimot qonunini teskari yo'nalishda qo'llaymiz: $47\cdot52+47\cdot48=47\cdot(52+48)$.",
 r"Qavs ichi: $52+48=100$.",
 r"$47\cdot100=4700$.",
]
Y["416"] = [
 r"Bu safar umumiy ko'paytuvchi $43$.",
 r"$157\cdot43-147\cdot43=(157-147)\cdot43$.",
 r"$157-147=10$.",
 r"$10\cdot43=430$.",
]
Y["385"] = [
 r"Har ikki ko'paytmani qulay guruhlaymiz.",
 r"$4\cdot25=100$, shuning uchun $4\cdot7\cdot25=(4\cdot25)\cdot7=100\cdot7=700$.",
 r"$5\cdot20=100$, shuning uchun $5\cdot6\cdot20=(5\cdot20)\cdot6=100\cdot6=600$.",
 r"$700-600=100$.",
]
Y["384"] = [
 r"Bo'lish va ko'paytirish - ikkalasi ham II bosqich, ular qo'shishdan oldin bajariladi.",
 r"$27:3=9$.",
 r"$4\cdot7=28$.",
 r"$9+28=37$.",
]
Y["386"] = [
 r"Faqat II bosqich amallari bor, qavs yo'q.",
 r"Bunday holda amallar \textbf{chapdan o'ngga} ketma-ket bajariladi.",
 r"$20:5=4$.",
 r"$4\cdot4=16$.",
 r"Agar avval $5\cdot4=20$ deb hisoblasak $1$ chiqardi - bu xato.",
]
Y["390"] = [
 r"Ichma-ich qavs bo'lsa, eng ichkaridan boshlanadi.",
 r"Ichki qavs: $25-12=13$.",
 r"Tashqi qavs: $83-13=70$.",
 r"$122+70=192$.",
]
Y["1220"] = [
 r"To'rt qavat qavs bor - eng ichkaridan yechamiz.",
 r"$1$-qadam: $5-2=3$.",
 r"$2$-qadam: $5-2\cdot3=5-6=-1$.",
 r"$3$-qadam: $5-2\cdot(-1)=5+2=7$.",
 r"$4$-qadam: $5-2\cdot7=5-14=-9$.",
]
Y["488"] = [
 r"Daraja qo'shish-ayirishdan oldin hisoblanadi.",
 r"$4^2=4\cdot4=16$.",
 r"$2^4=2\cdot2\cdot2\cdot2=16$.",
 r"$16-16=0$.",
 r"Eslatma: $a^b$ va $b^a$ har doim teng bo'lmaydi, bu yerda tasodifan teng chiqdi.",
]
Y["491"] = [
 r"Avval daraja, keyin ko'paytirish.",
 r"$2^3=8$.",
 r"$12\cdot8=96$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-170.json")
eski = json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {}
eski.setdefault("topic_id", 170)
eski.setdefault("yechimlar", {}).update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
