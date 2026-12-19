# -*- coding: utf-8 -*-
"""170-mavzu: bazadagi misollar uchun batafsil yechimlar (3-4-qism)."""
import json
from pathlib import Path

Y = {}

# ── 3-qism ──────────────────────────────────────────────────────
Y["580"] = [
 r"«Turli raqamlar bilan yozilgan» degani ikki raqam bir xil bo'lmasin.",
 r"Son eng katta bo'lishi uchun eng og'ir xona - o'nlar xonasi - eng katta bo'lsin: $9$.",
 r"Endi birlar xonasiga $9$ dan boshqa eng katta raqam: $8$.",
 r"Son $98$.",
 r"$99$ yaramaydi - raqamlari bir xil.",
]
Y["590"] = [
 r"Uch xona bor, raqamlar takrorlanmasin, son eng katta bo'lsin.",
 r"Eng og'ir xonadan boshlab eng katta raqamni qo'yamiz: yuzlar $9$.",
 r"O'nlar: qolganlarning eng kattasi $8$.",
 r"Birlar: $7$.",
 r"Son $987$.",
]
Y["595"] = [
 r"Eng kichik uch xonali sonni qidiryapmiz, raqamlari har xil bo'lsin.",
 r"Yuzlar xonasi imkon qadar kichik, lekin $0$ bo'la olmaydi - $1$.",
 r"O'nlar xonasi endi $0$ bo'lishi mumkin, bu eng kichigi - $0$.",
 r"Birlar: qolganlarning eng kichigi $2$ ($1$ va $0$ band).",
 r"Son $102$. \ $100$ yaramaydi - ikkita $0$ takrorlangan.",
]
Y["608"] = [
 r"$0$ dan $9$ gacha o'nta raqamning hammasi bir martadan ishlatiladi.",
 r"Eng katta son: raqamlar kamayish tartibida - $9876543210$.",
 r"Eng kichik son: o'sish tartibi $0123456789$ bo'lardi, lekin son $0$ bilan boshlanmaydi.",
 r"Shuning uchun boshiga eng kichik nolmas raqam $1$ ni qo'yamiz, keyin $0$, keyin qolganlari o'sish tartibida.",
 r"Eng kichigi: $1023456789$.",
]
Y["11997"] = [
 r"Raqamlar: $2,4,5,6,0$; ulardan \textbf{to'rt xonali} son tuziladi, takrorlanmasin.",
 r"Eng katta son: eng katta to'rtta raqamni kamayish tartibida - $6542$.",
 r"Eng kichik son: bosh raqam $0$ bo'lmasligi kerak, shuning uchun $2$; keyin $0$, so'ng $4$, $5$.",
 r"Eng kichigi: $2045$.",
 r"Ayirma: $6542-2045=4497$.",
]
Y["18899"] = [
 r"Eng katta to'rt xonali son $9999$, lekin u toq.",
 r"Juft bo'lishi uchun oxirgi raqam juft bo'lishi kerak. Sonni imkon qadar kam kamaytiramiz - faqat birlar xonasini o'zgartiramiz.",
 r"$9999\to9998$: bu juft va eng katta juft to'rt xonali son.",
 r"Raqamlar yig'indisi: $9+9+9+8=35$.",
]
Y["1077"] = [
 r"Avval raqamlari yig'indisi $20$ bo'lgan eng kichik sonni topamiz.",
 r"Ikki xonada maksimal yig'indi $9+9=18<20$, demak kamida uch xona kerak.",
 r"Son eng kichik bo'lishi uchun bosh raqam eng kichik bo'lsin - quyi xonalarga $9$ va $9$ yozamiz, boshiga $20-18=2$ qoladi.",
 r"Son $299$.",
 r"Endi $299$ ni $4$ ga bo'lamiz: $299=4\cdot74+3$.",
 r"Qoldiq $3$.",
]

# ── 4-qism ──────────────────────────────────────────────────────
Y["648"] = [
 r"Har kuni yechilgan masalalar: $1,2,3,\dots,20$ - bu ketma-ket natural sonlar.",
 r"Jami $=1+2+\dots+20$.",
 r"Gauss formulasi: $1+2+\dots+n=\dfrac{n(n+1)}{2}$.",
 r"$n=20$: \ $\dfrac{20\cdot21}{2}=\dfrac{420}{2}=210$.",
 r"Nega ishlaydi: chekkadan juftlaymiz - $1{+}20=21$, $2{+}19=21$, \dots; $10$ ta juft, har biri $21$; $10\cdot21=210$.",
]
Y["657"] = [
 r"Yana $1$ dan $n$ gacha yig'indi, $n=200$.",
 r"$S=\dfrac{200\cdot201}{2}$.",
 r"Avval $200:2=100$, keyin $100\cdot201=20\,100$.",
]
Y["12988"] = [
 r"Izlanayotgan son $n$ bo'lsin.",
 r"«O'zidan oldin kelgan barcha natural sonlar» - bu $1,2,\dots,n-1$; ularning yig'indisi $\dfrac{(n-1)n}{2}$.",
 r"Shart: $n=\dfrac{2}{51}\cdot\dfrac{(n-1)n}{2}=\dfrac{n(n-1)}{51}$.",
 r"$n\neq0$ bo'lgani uchun ikkala tomonni $n$ ga bo'lamiz: $1=\dfrac{n-1}{51}$.",
 r"$n-1=51$, demak $n=52$.",
 r"Tekshirish: $1+2+\dots+51=\dfrac{51\cdot52}{2}=1326$ va $\dfrac{2}{51}\cdot1326=52$. To'g'ri.",
]
Y["16390"] = [
 r"Ketma-ket uchta sonni o'rtadagisi orqali belgilash qulay: $n-1,\ n,\ n+1$.",
 r"Yig'indisi: $(n-1)+n+(n+1)=3n$.",
 r"$3n=150\Rightarrow n=50$ - bu o'rtadagi son.",
 r"Sonlar: $49,50,51$; eng kattasi $51$.",
 r"Foydali kuzatuv: uchta ketma-ket sonning yig'indisi doim o'rtadagisining uch barobari.",
]
Y["16392"] = [
 r"Sonlarni $n-1,\ n,\ n+1$ deb olamiz.",
 r"Yig'indi $3n=210$, demak $n=70$.",
 r"Sonlar: $69,70,71$.",
 r"Eng kichigi $69$.",
]
Y["914"] = [
 r"Ketma-ket toq sonlar $2$ qadam bilan o'sadi.",
 r"$a$ dan boshlasak: $b=a+2$, \ $c=a+4$.",
 r"Suratni hisoblaymiz: $2b-c=2(a+2)-(a+4)=2a+4-a-4=a$.",
 r"Demak kasr $\dfrac{a}{a}=1$.",
 r"Javob $a$ ning qiymatiga bog'liq emas - har qanday uchta ketma-ket toq son uchun $1$.",
]
Y["16393"] = [
 r"Uchta ketma-ket toq son: $n-2,\ n,\ n+2$ (o'rtadagisi $n$).",
 r"Yig'indi: $(n-2)+n+(n+2)=3n$.",
 r"$3n=51\Rightarrow n=17$.",
 r"Sonlar: $15,17,19$; eng kichigi $15$.",
]
Y["757"] = [
 r"Yig'indida nechta son borligini $k$ deylik.",
 r"Har bir songa $3$ qo'shilsa, yig'indi $3$ ni $k$ marta oladi, ya'ni $3k$ ga ortadi.",
 r"Ortish: $73-46=27$.",
 r"Demak $3k=27$, \ $k=9$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-170.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
