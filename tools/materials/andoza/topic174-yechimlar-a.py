# -*- coding: utf-8 -*-
"""174-mavzu: bazadagi misollarga batafsil yechim (1-qism)."""
import json
from pathlib import Path

Y = {}

Y["1022"] = [
 r"Qoldiqli bo'lish formulasi: $a=b\cdot q+r$.",
 r"Berilgan: bo'luvchi $b=15$, bo'linma $q=17$, qoldiq $r=4$.",
 r"$a=15\cdot17+4$.",
 r"$15\cdot17=255$; \ $255+4=259$.",
 r"Tekshirish: $r=4<15=b$ -- qoldiq sharti bajarildi.",
]
Y["1097"] = [
 r"Qoldiqli bo'lish formulasini yozamiz: $x+y=x\cdot y+(x-2y)$.",
 r"O'ng tomonni ochamiz: $x+y=xy+x-2y$.",
 r"$x$ larni qisqartiramiz: $y=xy-2y$.",
 r"$y$ ni qavsga chiqaramiz: $y=y(x-2)$, demak $x-2=1$.",
 r"$x=3$.",
]
Y["1009"] = [
 r"$235$ ichida $16$ necha marta borligini topamiz.",
 r"$16\cdot14=224\leq235$; \ $16\cdot15=240>235$.",
 r"Demak bo'linma $q=14$.",
 r"Qoldiq: $235-224=11$.",
 r"$11<16$ -- shart bajarildi: $235=16\cdot14+11$.",
]
Y["1085"] = [
 r"Qoldiq ta'rifi manfiy sonlar uchun ham bir xil: $a=bq+r$, "
 r"bunda $0\leq r<b$.",
 r"$-143$ dan kichik yoki teng bo'lgan $69$ ning karralisini izlaymiz.",
 r"$69\cdot(-2)=-138>-143$ -- yaramaydi; $69\cdot(-3)=-207\leq-143$.",
 r"$r=-143-(-207)=-143+207=64$.",
 r"$0\leq64<69$ -- shart bajarildi. Qoldiq manfiy bo'lmaydi.",
]
Y["1180"] = [
 r"Ko'paytmaning oxirgi raqami faqat ko'paytuvchilar oxirgi raqamlariga "
 r"bog'liq.",
 r"$36$ ning oxiri $6$, $57$ ning oxiri $7$.",
 r"$6\cdot7=42$.",
 r"Oxirgi raqam: $2$.",
]
Y["1516"] = [
 r"Har bir ko'paytmaning oxirgi raqamini alohida topamiz.",
 r"Birinchi: $6\cdot7=42\to2$; $2\cdot8=16\to6$; $6\cdot9=54\to4$.",
 r"Ikkinchi: $2\cdot3=6$; $6\cdot3=18\to8$; $8\cdot6=48\to8$.",
 r"Ayirma oxiri: $4-8$ -- yetmaydi, $14-8=6$.",
 r"Javob: $6$.",
]
Y["990"] = [
 r"Qoldiqli bo'lishda $r<b$ bo'lishi \textbf{shart}.",
 r"Bu yerda $b=17$, lekin $r=21>17$.",
 r"Demak shart buzilgan -- bunday bo'lish noto'g'ri yozilgan.",
 r"Aslida $21=17+4$, ya'ni yana bitta $17$ ajratish mumkin edi.",
 r"Shuning uchun bunday son mavjud emas.",
]
Y["1091"] = [
 r"Sonni $\overline{ab}=10a+b$ deb belgilaymiz.",
 r"Birinchi shart: $10a+b=8(a+b)+2$, bundan $2a-7b=2$.",
 r"Ikkinchi shart: $10a+b=5ab+2$.",
 r"Birinchi tenglamadan $b$ ni sinab ko'ramiz: $b=2$ da $2a=16$, $a=8$.",
 r"Son $82$; tekshiramiz: $82:(8+2)=8$ qoldiq $2$ -- to'g'ri; "
 r"$82:(8\cdot2)=5$ qoldiq $2$ -- to'g'ri.",
]
Y["923"] = [
 r"Ikki yo'l bor: to'g'ridan-to'g'ri qo'shish yoki qoldiqlar arifmetikasi.",
 r"To'g'ridan-to'g'ri: $25+35+40+70+95=265$.",
 r"$265=6\cdot44+1$ $\Rightarrow$ qoldiq $1$.",
 r"Qoldiqlar bilan: $25\to1$, $35\to5$, $40\to4$, $70\to4$, $95\to5$.",
 r"$1+5+4+4+5=19$; $19$ ni $6$ ga bo'lganda qoldiq $1$ -- bir xil natija.",
]
Y["1095"] = [
 r"$2017$ toq son, shuning uchun $r^{2017}$ va $(-r)^{2017}$ qarama-qarshi.",
 r"$13$ ga bo'lganda $13-r\equiv-r$, demak "
 r"$r^{2017}+(13-r)^{2017}\equiv0$.",
 r"Hadlarni shunday juftlaymiz -- har juft $13$ ga bo'linadi.",
 r"$2003=13\cdot154+1$, ya'ni to'liq juftlanmagan qoldiq hadlar qoladi.",
 r"Qolgan hadlarni sanab qoldiq topiladi.",
]
Y["1003"] = [
 r"«$427$ ta $427$ ning yig'indisi» -- bu $427\cdot427$ demakdir.",
 r"$9$ ga bo'lgandagi qoldiq raqamlar yig'indisi orqali topiladi.",
 r"$4+2+7=13$; $1+3=4$ $\Rightarrow$ $427\equiv4$.",
 r"Ko'paytma qoldig'i: $4\cdot4=16$; $16$ ni $9$ ga bo'lganda qoldiq $7$.",
 r"Javob: $7$.",
]
Y["964"] = [
 r"$2014$ moduli bo'yicha qaraymiz -- variantlar ichida shunga yaqin son bor.",
 r"$2015\equiv1$, $2016\equiv2$, $2017\equiv3$, $2018\equiv4$.",
 r"Ko'paytma: $1\cdot2\cdot3\cdot4=24$.",
 r"$24-24=0$ -- demak ifoda $2014$ ga qoldiqsiz bo'linadi.",
]
Y["1258"] = [
 r"$5$ ning darajalari: $5, 25, 125, 625,\dots$",
 r"Har birining oxirgi raqami $5$.",
 r"Sabab: oxiri $5$ bo'lgan sonni $5$ ga ko'paytirsak, $5\cdot5=25$ -- yana $5$.",
 r"Demak $5^{2222}$ ham $5$ bilan tugaydi.",
]
Y["1259"] = [
 r"$6$ ning darajalari: $6, 36, 216, 1296,\dots$",
 r"Oxirgi raqam har doim $6$.",
 r"$6\cdot6=36$ -- oxiri yana $6$, shuning uchun naqsh buzilmaydi.",
 r"Javob: $6$.",
]
Y["1250"] = [
 r"Yig'indining har bir qismini alohida ko'ramiz.",
 r"$22!$ ichida $2$ ham, $5$ ham bor, demak $10$ ga bo'linadi -- oxiri $0$.",
 r"$3\cdot7=21\to1$; $1\cdot11=11\to1$; $1\cdot19=19\to9$.",
 r"Yig'indi oxiri: $0+9=9$.",
]
Y["986"] = [
 r"$3^{4}=81$, uning $10$ ga bo'lgandagi qoldig'i $1$.",
 r"Demak $3^{4n}=(3^{4})^{n}$ ning qoldig'i ham $1$.",
 r"$3^{4n+2}=3^{4n}\cdot3^{2}$.",
 r"Qoldiq: $1\cdot9=9$.",
]
Y["1083"] = [
 r"Avval asosni soddalashtiramiz: $2222=7\cdot317+3$, demak $2222\equiv3$.",
 r"$2222^{7777}\equiv3^{7777}\pmod 7$.",
 r"$3$ ning $7$ ga bo'lgandagi darajalari: $3,2,6,4,5,1$ -- davr uzunligi $6$.",
 r"$7777=6\cdot1296+1$.",
 r"Qoldiq $1$ $\Rightarrow$ davrning $1$-hadi $=3$.",
]
Y["1199"] = [
 r"$2$ ning oxirgi raqamlari davri: $2,4,8,6$ (uzunlik $4$).",
 r"$1001=4\cdot250+1$.",
 r"Qoldiq $1$ $\Rightarrow$ davrning $1$-hadi.",
 r"Javob: $2$.",
]
Y["1201"] = [
 r"Davr: $2,4,8,6$.",
 r"$1502=4\cdot375+2$.",
 r"Qoldiq $2$ $\Rightarrow$ davrning $2$-hadi.",
 r"Javob: $4$.",
]
Y["1243"] = [
 r"Har bir qo'shiluvchining oxirgi raqamini alohida topamiz.",
 r"$2$ davri $(2,4,8,6)$: $3215=4\cdot803+3$ $\Rightarrow$ $3$-had $=8$.",
 r"$9$ davri $(9,1)$: $326$ juft $\Rightarrow$ $1$.",
 r"$7$ davri $(7,9,3,1)$: $425=4\cdot106+1$ $\Rightarrow$ $7$.",
 r"Yig'indi: $8+1+7=16$ $\Rightarrow$ oxirgi raqam $6$.",
]
Y["1295"] = [
 r"Qavs ichini avval hisoblaymiz.",
 r"$3^{21}$: davr $(3,9,7,1)$, $21=4\cdot5+1$ $\Rightarrow$ $3$.",
 r"$79^{97}\to9^{97}$: $9$ davri $(9,1)$, $97$ toq $\Rightarrow$ $9$.",
 r"Qavs oxiri: $3+9=12\to2$.",
 r"$4\cdot2=8$; $8+7=15$ $\Rightarrow$ oxirgi raqam $5$.",
]
Y["1010"] = [
 r"Son $87$ juftligining $40$ marta takrori.",
 r"$4$ ga: oxirgi ikki raqam $87$; $87=4\cdot21+3$ $\Rightarrow$ qoldiq $3$.",
 r"$5$ ga: oxirgi raqam $7$ $\Rightarrow$ qoldiq $2$.",
 r"$9$ ga: raqamlar yig'indisi $(8+7)\cdot40=600$; "
 r"$6+0+0=6$ $\Rightarrow$ qoldiq $6$.",
 r"Yig'indi: $3+2+6=11$.",
]
Y["1530"] = [
 r"Son $10,11,\dots,99$ ikki xonali sonlarni ketma-ket yozishdan hosil "
 r"bo'lgan -- jami $90$ ta juftlik.",
 r"$99$ ga bo'lishda ikki xonali guruhlar yig'indisi qaraladi "
 r"($100\equiv1\pmod{99}$).",
 r"Guruhlar yig'indisi: $10+11+\dots+99=\dfrac{(10+99)\cdot90}{2}=4905$.",
 r"$4905$ ni $99$ ga bo'lamiz: $99\cdot49=4851$, qoldiq $54$.",
 r"Javob: $54$.",
]
Y["1006"] = [
 r"Har bir bo'lishda qoldiq $7$ bo'lsa, $x-7$ soni uchala songa ham "
 r"bo'linadi.",
 r"$x-7$ soni $\text{EKUK}(20;24;32)$ ga karrali.",
 r"$20=2^{2}\cdot5$, $24=2^{3}\cdot3$, $32=2^{5}$; "
 r"$\text{EKUK}=2^{5}\cdot3\cdot5=480$.",
 r"Eng kichik musbat holat: $x-7=480$.",
 r"$x=487$.",
]
Y["1303"] = [
 r"Har safar $1$ ta yetmasa, yana $1$ ta qo'shsak to'liq bo'linadi.",
 r"Demak $n+1$ soni $3$, $4$, $5$, $6$ ning har biriga bo'linadi.",
 r"$\text{EKUK}(3;4;5;6)=60$.",
 r"$n+1$ soni $60$ ga karrali: $60, 120, 180,\dots$",
 r"Shartga mos eng kichik $n$: $n=59$.",
]
Y["1256"] = [
 r"$4$ ning oxirgi raqamlari: $4,6,4,6,\dots$ -- davr uzunligi $2$.",
 r"Toq darajada $4$, juft darajada $6$.",
 r"$1000$ -- juft.",
 r"Javob: $6$.",
]
Y["1209"] = [
 r"$3$ ning davri: $3,9,7,1$.",
 r"$180=4\cdot45+0$.",
 r"Qoldiq $0$ $\Rightarrow$ davrning oxirgi (4-) hadi.",
 r"Javob: $1$.",
]
Y["1246"] = [
 r"Har bir sonning oxiri $8$, ular $27$ ta.",
 r"Ko'paytmaning oxirgi raqami $8^{27}$ nikiga teng.",
 r"$8$ ning davri: $8,4,2,6$ (uzunlik $4$).",
 r"$27=4\cdot6+3$ $\Rightarrow$ davrning $3$-hadi.",
 r"Javob: $2$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-174.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
