# -*- coding: utf-8 -*-
"""170-mavzu: qo'shimcha (kitoblardan olingan) misollarga batafsil yechim.

Kalit: "<misol_turi_id>-<shu turdagi tartib raqami>".
"""
import json
from pathlib import Path

Q = {
"4-1": [
 r"Sonni xonalarga ajratib chiqamiz - o'ngdan chapga: birlar, o'nlar, yuzlar, minglar, o'n minglar.",
 r"$58\,347$: birlar $7$, o'nlar $4$, yuzlar $3$, minglar $8$, o'n minglar $5$.",
 r"Savolda yuzlar xonasi so'ralgan - bu o'ngdan uchinchi raqam.",
 r"Demak javob $3$.",
],
"4-2": [
 r"Katta sonni o'qish uchun uni xona qo'shiluvchilariga yoyish qulay.",
 r"$2\,406\,935=2\cdot10^6+4\cdot10^5+0\cdot10^4+6\cdot10^3+9\cdot10^2+3\cdot10+5$.",
 r"Minglar xonasi - $10^3$ oldidagi raqam, ya'ni $6$.",
 r"Yuzlar xonasi - $10^2$ oldidagi raqam, ya'ni $9$.",
 r"Yig'indi: $6+9=15$.",
],
"5-1": [
 r"«Xona qiymati» - raqamning o'zi emas, raqam $\times$ o'sha xona birligi.",
 r"$27\,650=2\cdot10\,000+7\cdot1000+6\cdot100+5\cdot10+0$.",
 r"$7$ minglar xonasida turibdi.",
 r"Demak xona qiymati $7\cdot1000=7000$.",
 r"Diqqat: savol «qaysi raqam» emas, «qancha qiymat» - shuning uchun javob $7$ emas.",
],
"5-2": [
 r"Avval sonni yoyamiz: $483\,912=4\cdot10^5+8\cdot10^4+3\cdot10^3+9\cdot10^2+1\cdot10+2$.",
 r"$8$ o'n minglar xonasida: qiymati $8\cdot10\,000=80\,000$.",
 r"$9$ yuzlar xonasida: qiymati $9\cdot100=900$.",
 r"Ayirma: $80\,000-900=79\,100$.",
],
"7-1": [
 r"$47$ ni ochib yozamiz: $47=10\cdot4+7$ (o'nlar $4$, birlar $7$).",
 r"Raqamlar almashsa: $74=10\cdot7+4$.",
 r"Ortish: $74-47=27$.",
 r"Umumiy qoida: $\overline{ba}-\overline{ab}=9(b-a)$; bu yerda $9\cdot(7-4)=27$.",
],
"7-2": [
 r"Sonni $\overline{ab}=10a+b$ deb belgilaymiz.",
 r"Almashtirilgan son $\overline{ba}=10b+a$.",
 r"Ayirma: $(10b+a)-(10a+b)=9b-9a=9(b-a)$.",
 r"Shart: $9(b-a)=36$, demak $b-a=4$.",
 r"Ya'ni raqamlar ayirmasi $4$ (masalan $15\to51$: $51-15=36$).",
],
"14-1": [
 r"Uchta sonni ko'paytirish kerak. Tartibni o'zgartirish mumkin - bu guruhlash xossasi.",
 r"$4$ va $25$ ni juftlasak yaxlit son chiqadi: $4\cdot25=100$.",
 r"Demak $4\cdot17\cdot25=(4\cdot25)\cdot17$.",
 r"$100\cdot17=1700$.",
],
"16-1": [
 r"Qavs ichini oldin hisoblash mumkin: $245+300=545$, so'ng $845-545=300$.",
 r"Lekin xossadan foydalanish tezroq: $a-(b+c)=a-b-c$.",
 r"$845-245=600$, keyin $600-300=300$.",
 r"Ikkala yo'l bir xil natija beradi.",
],
"19-1": [
 r"Qavs yo'q, faqat bo'lish - chapdan o'ngga bajariladi.",
 r"$720:8=90$.",
 r"$90:9=10$.",
 r"Qisqa yo'l: $a:b:c=a:(b\cdot c)$, ya'ni $720:(8\cdot9)=720:72=10$.",
],
"19-2": [
 r"Uchta bo'lish ketma-ket. Bo'luvchilarni birlashtiramiz: $a:b:c:d=a:(b\cdot c\cdot d)$.",
 r"$25\cdot8=200$, so'ng $200\cdot9=1800$.",
 r"$12\,600:1800=7$.",
 r"Tekshirish: $7\cdot1800=12\,600$. To'g'ri.",
],
"23-1": [
 r"Son eng kichik bo'lishi uchun eng og'ir xonaga eng kichik raqam tushishi kerak.",
 r"Raqamlarni o'sish tartibida terib chiqamiz: $1<3<5<7$.",
 r"Shu tartibda yozamiz: $1357$.",
 r"Nega shunday: minglar xonasidagi farq yuzlar xonasidagi har qanday farqdan kattaroq ta'sir qiladi.",
],
"23-2": [
 r"Raqamlar: $0,2,4,6$. O'sish tartibi $0,2,4,6$ bo'lardi.",
 r"Lekin son $0$ bilan boshlana olmaydi - $0246$ to'rt xonali son emas.",
 r"Shuning uchun boshga eng kichik \textbf{nolmas} raqamni qo'yamiz: $2$.",
 r"Qolgan $0,4,6$ ni o'sish tartibida yozamiz.",
 r"Son: $2046$.",
],
"25-1": [
 r"Bir xil uchta raqamdan ikkita son tuzamiz.",
 r"Eng katta son - raqamlar kamayish tartibida: $8>5>2$, ya'ni $852$.",
 r"Eng kichik son - o'sish tartibida: $258$.",
 r"Ayirma: $852-258=594$.",
],
"26-1": [
 r"Uchta raqamdan uch xonali son tuzamiz, har raqam bir marta ishlatiladi.",
 r"Birinchi xonaga $3$ ta raqamdan istalganini qo'yish mumkin - $3$ ta yo'l.",
 r"Uni qo'ygach $2$ ta raqam qoladi, ikkinchi xona uchun $2$ ta yo'l.",
 r"Uchinchi xonaga qolgan bitta raqam - $1$ ta yo'l.",
 r"Jami: $3\cdot2\cdot1=6$ ta son ($123,132,213,231,312,321$).",
],
"26-2": [
 r"Beshta raqam bor, uch xonali son tuzamiz, takrorlanmasin.",
 r"Birinchi xona: $5$ ta imkon.",
 r"Ikkinchi xona: bittasi band, $4$ ta qoldi.",
 r"Uchinchi xona: $3$ ta qoldi.",
 r"Jami: $5\cdot4\cdot3=60$ ta.",
],
"27-1": [
 r"Raqamlar $0,1,2,3$. Uch xonali son tuzamiz, takrorlanmasin.",
 r"Muhim shart: bosh raqam $0$ bo'la olmaydi.",
 r"Birinchi xona: $0$ dan boshqa $3$ ta imkon.",
 r"Ikkinchi xona: endi $0$ ham mumkin, bitta raqam band - $3$ ta imkon.",
 r"Uchinchi xona: $2$ ta imkon.",
 r"Jami: $3\cdot3\cdot2=18$ ta.",
],
"27-2": [
 r"O'nta raqam ($0$-$9$), uch xonali son, raqamlar takrorlanmasin.",
 r"Birinchi xona: $0$ dan tashqari $9$ ta imkon.",
 r"Ikkinchi xona: $0$ qaytadi, lekin bitta raqam band - $10-1=9$ ta imkon.",
 r"Uchinchi xona: ikkitasi band - $8$ ta imkon.",
 r"Jami: $9\cdot9\cdot8=648$ ta.",
],
"28-1": [
 r"Son juft bo'lishi uchun \textbf{oxirgi} raqam juft bo'lishi shart. Juft raqamlar: $4$ va $2$.",
 r"Son eng katta bo'lishi uchun katta raqamlar boshda turishi kerak.",
 r"Shuning uchun oxirga kichikroq juft raqamni - $2$ ni qo'yamiz, $4$ ni yuqori xonaga saqlaymiz.",
 r"Qolgan $9,7,4$ ni kamayish tartibida yozamiz: $974$.",
 r"Son: $9742$. \ ($9724$ dan katta, chunki o'nlar xonasida $4>2$.)",
],
"29-1": [
 r"Ikki shart bor: raqamlar yig'indisi $20$ va son eng kichik.",
 r"Avval xona sonini aniqlaymiz: ikki xonada eng ko'pi $9+9=18$, bu $20$ dan kichik - demak kamida $3$ xona kerak.",
 r"Uch xonali sonlar orasida eng kichigi uchun \textbf{bosh} raqam eng kichik bo'lishi kerak.",
 r"Buning uchun quyi xonalarga imkon qadar ko'p «yuk» beramiz: $9$ va $9$.",
 r"Bosh raqamga $20-9-9=2$ qoladi.",
 r"Son: $299$.",
],
"30-1": [
 r"Avval jami ikki xonali sonlar sonini topamiz: $10$ dan $99$ gacha, ya'ni $99-10+1=90$ ta.",
 r"Endi raqamlari \textbf{bir xil} bo'lganlarini sanaymiz: $11,22,33,\dots,99$ - $9$ ta.",
 r"Qolganlarida raqamlar har xil.",
 r"$90-9=81$ ta.",
],
"30-2": [
 r"Xonalar bo'yicha sanaymiz.",
 r"Yuzlar xonasi: $0$ bo'la olmaydi - $9$ ta imkon.",
 r"O'nlar xonasi: $0$ mumkin, lekin yuzlardagi raqam band - $9$ ta imkon.",
 r"Birlar xonasi: ikkita raqam band - $8$ ta imkon.",
 r"Jami: $9\cdot9\cdot8=648$ ta.",
],
"32-1": [
 r"Bu ketma-ket sonlar yig'indisi, boshi $20$, oxiri $30$.",
 r"Avval hadlar sonini topamiz: $n=30-20+1=11$ ta.",
 r"(«$+1$» ni unutmaslik kerak - ikkala chekka ham hisobga olinadi.)",
 r"Yig'indi $=\dfrac{(\text{birinchi}+\text{oxirgi})\cdot n}{2}=\dfrac{(20+30)\cdot11}{2}$.",
 r"$=\dfrac{550}{2}=275$.",
],
"33-1": [
 r"$2+4+6+\dots+40$ - har hadda $2$ umumiy ko'paytuvchi.",
 r"Qavsdan chiqaramiz: $2(1+2+3+\dots+20)$.",
 r"Ichkarisi Gauss yig'indisi: $\dfrac{20\cdot21}{2}=210$.",
 r"$2\cdot210=420$.",
 r"Formula ko'rinishida: $2+4+\dots+2n=n(n+1)=20\cdot21=420$.",
],
"33-2": [
 r"Juft sonlar: $50,52,54,\dots,100$. Qadam $2$.",
 r"Hadlar soni: $n=\dfrac{100-50}{2}+1=25+1=26$ ta.",
 r"Yig'indi $=\dfrac{\text{birinchi}+\text{oxirgi}}{2}\cdot n=\dfrac{50+100}{2}\cdot26$.",
 r"$=75\cdot26=1950$.",
],
"34-1": [
 r"$1+3+5+\dots+19$ - dastlabki toq sonlar.",
 r"Nechta had bor? Oxirgi had $2n-1=19$, demak $n=10$.",
 r"Muhim qoida: dastlabki $n$ ta toq son yig'indisi $n^2$ ga teng.",
 r"$10^2=100$.",
 r"Nega: $1{+}19=20$, $3{+}17=20$, \dots\ - $5$ ta juft, har biri $20$; $5\cdot20=100$.",
],
"34-2": [
 r"$21+23+\dots+99$ to'g'ridan-to'g'ri formulaga tushmaydi - $1$ dan boshlanmagan.",
 r"Hiyla: to'liq yig'indidan keraksiz boshini ayiramiz.",
 r"$1+3+\dots+99$: oxirgi had $99=2n-1\Rightarrow n=50$, yig'indi $50^2=2500$.",
 r"$1+3+\dots+19$: $n=10$, yig'indi $10^2=100$.",
 r"Ayiramiz: $2500-100=2400$.",
],
"35-1": [
 r"Ikki xonali sonlar $10$ dan $99$ gacha.",
 r"Hadlar soni: $99-10+1=90$ ta.",
 r"Yig'indi $=\dfrac{(10+99)\cdot90}{2}$.",
 r"$=109\cdot45=4905$.",
],
"35-2": [
 r"Ikki bosqichli masala: avval yig'indi, keyin uning raqamlari yig'indisi.",
 r"Uch xonali sonlar $100$ dan $999$ gacha, hadlar soni $999-100+1=900$.",
 r"Yig'indi $=\dfrac{(100+999)\cdot900}{2}=1099\cdot450$.",
 r"$1099\cdot450=494\,550$.",
 r"Endi raqamlarini qo'shamiz: $4+9+4+5+5+0=27$.",
],
"38-1": [
 r"$5$ dan boshlab $6$ ta son: $5,6,7,8,9,10$.",
 r"To'g'ridan-to'g'ri qo'shsak: $5+6+7+8+9+10=45$.",
 r"Formula bilan: $S=n\cdot a+\dfrac{n(n-1)}{2}$, bunda $a=5$, $n=6$.",
 r"$S=6\cdot5+\dfrac{6\cdot5}{2}=30+15=45$.",
 r"Formula qayerdan: har had $a$ dan $0,1,2,\dots,(n-1)$ ga ko'p, ularning yig'indisi $\dfrac{n(n-1)}{2}$.",
],
"38-2": [
 r"Boshlanishi noma'lum - uni $n$ deymiz. Sonlar: $n,n+1,\dots,n+9$ ($10$ ta).",
 r"Yig'indi: $10n+(0+1+2+\dots+9)=10n+45$.",
 r"Shart: $10n+45=205$.",
 r"$10n=160$, demak $n=16$.",
 r"Tekshirish: $16+17+\dots+25=\dfrac{(16+25)\cdot10}{2}=205$. To'g'ri.",
],
"39-1": [
 r"Son $\overline{ab}$, sharti $a+b=5$. Bunda $a\geq1$ (bosh raqam), $b\geq0$.",
 r"$a=1\Rightarrow b=4$: son $14$.",
 r"$a=2\Rightarrow23$, \ $a=3\Rightarrow32$, \ $a=4\Rightarrow41$, \ $a=5\Rightarrow50$.",
 r"$a=6$ bo'lsa $b=-1$ - bo'lmaydi.",
 r"Jami $5$ ta son.",
],
"39-2": [
 r"Shart: $a+b=12$, bunda $1\leq a\leq9$ va $0\leq b\leq9$.",
 r"$b=12-a$; $b\leq9$ shartidan $12-a\leq9$, ya'ni $a\geq3$.",
 r"Demak $a$ $3$ dan $9$ gacha - $9-3+1=7$ ta qiymat.",
 r"Sonlar: $39,48,57,66,75,84,93$.",
 r"Jami $7$ ta.",
],
"40-1": [
 r"$1+2+\dots+n=\dfrac{n(n+1)}{2}$ formulasini qo'yamiz.",
 r"$\dfrac{n(n+1)}{2}=210$, demak $n(n+1)=420$.",
 r"Ketma-ket ikki sonning ko'paytmasi $420$: taxminan $\sqrt{420}\approx20{,}5$.",
 r"$20\cdot21=420$ - mos keladi.",
 r"Demak $n=20$.",
],
}

yol = Path(r"d:/soxb/testyangiloyiha/materials/qoshimcha/topic-170.json")
d = json.loads(yol.read_text(encoding="utf-8"))
hisob = {}
qoyilgan = 0
for x in d["misollar"]:
    mt = int(x["method_type_id"])
    hisob[mt] = hisob.get(mt, 0) + 1
    kalit = f"{mt}-{hisob[mt]}"
    if kalit in Q:
        x["qadamlar"] = Q[kalit]
        qoyilgan += 1
    else:
        print("YECHIM YO'Q:", kalit)
yol.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
print("qadamlar qo'yildi:", qoyilgan, "/", len(d["misollar"]))
