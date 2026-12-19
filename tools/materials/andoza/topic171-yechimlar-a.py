# -*- coding: utf-8 -*-
"""171-mavzu: bazadagi misollarga batafsil yechim (1-2-qism)."""
import json
from pathlib import Path

Y = {}

# ── 1-qism: bo'linish belgilari ─────────────────────────────────
Y["480"] = [
 r"$\overline{239a}$ da $a$ - birlar xonasidagi noma'lum raqam.",
 r"$2$ ga bo'linish faqat oxirgi raqamga bog'liq: u juft bo'lishi kerak.",
 r"Yuqori xonalar ($2$, $3$, $9$) hech qanday rol o'ynamaydi - $10$, $100$, $1000$ "
 r"ning o'zi $2$ ga bo'linadi.",
 r"Juft raqamlar: $0;2;4;6;8$.",
 r"\textbf{Diqqat:} $0$ ham juft raqam - uni tushirib qoldirmang.",
]
Y["483"] = [
 r"Yana oxirgi raqamga qaraymiz: $a$ juft bo'lsa kifoya.",
 r"$458$ qismi natijaga ta'sir qilmaydi.",
 r"$a\in\{0;2;4;6;8\}$ - $5$ ta qiymat.",
 r"Masalan $4580$, $4582$, $4584$, $4586$, $4588$ - barchasi $2$ ga bo'linadi.",
]
Y["366"] = [
 r"Son $\overline{4abcd}$ - besh xonali, birinchi raqami $4$ o'zgarmas.",
 r"$5$ ga bo'linish sharti: $d=0$ yoki $d=5$.",
 r"$a+b+c+d$ ni eng katta qilmoqchimiz, shuning uchun $d$ ni kattarog'i - $5$ olamiz.",
 r"$a$, $b$, $c$ larga cheklov yo'q, demak har biri $9$ bo'lishi mumkin.",
 r"$a+b+c+d=9+9+9+5=32$.",
]
Y["501"] = [
 r"$5$ ga bo'linish belgisi oxirgi raqamga qaraydi.",
 r"Oxirgi raqam $0$ yoki $5$ bo'lishi kerak.",
 r"Demak $a\in\{0;5\}$.",
 r"Tekshirish: $1290:5=258$, \ $1295:5=259$ - ikkalasi ham butun.",
]
Y["547"] = [
 r"$10$ ga bo'linish belgisi eng qat'iy: son $0$ bilan tugashi shart.",
 r"$5$ dan farqi shu - $5$ ga bo'linishda $5$ ham mumkin edi.",
 r"Demak $a=0$, boshqa qiymat yo'q.",
 r"$4560:10=456$.",
]
Y["553"] = [
 r"$10$ ga bo'linish uchun oxirgi raqam faqat $0$ bo'ladi.",
 r"$a=0$.",
 r"$8290:10=829$ - to'g'ri.",
]
Y["520"] = [
 r"$4$ ga bo'linish belgisi: oxirgi \textbf{ikki} raqamdan tuzilgan son $4$ ga "
 r"bo'linsa, butun son ham bo'linadi.",
 r"Sabab: $100$ soni $4$ ga bo'linadi, shuning uchun yuqori xonalar ta'sir qilmaydi.",
 r"$2457\to57$: $4$ ga bo'linmaydi. \ $54878\to78$: yo'q.",
 r"$65428\to28$: $28:4=7$ - ha. \ $30196\to96$: $96:4=24$ - ha.",
 r"$52784\to84$: $84:4=21$ - ha. \ $26198\to98$: yo'q.",
 r"Demak $65428$, $30196$, $52784$.",
]
Y["526"] = [
 r"Har bir sonning oxirgi ikki raqamiga qaraymiz.",
 r"$9872\to72$: $72:4=18$ - bo'linadi.",
 r"$3686\to86$: yo'q. \ $7462\to62$: yo'q.",
 r"$87964\to64$: $64:4=16$ - bo'linadi.",
 r"$56872\to72$ - bo'linadi. \ $99846\to46$: yo'q.",
 r"Javob: $9872$, $87964$, $56872$.",
]
Y["509"] = [
 r"$3$ ga bo'linish belgisi: raqamlar yig'indisi $3$ ga bo'linsin.",
 r"$5019$: $5{+}0{+}1{+}9=15$, \ $15:3=5$ - bo'linadi.",
 r"$2978$: $2{+}9{+}7{+}8=26$ - yo'q.",
 r"$30459$: $3{+}0{+}4{+}5{+}9=21$ - bo'linadi.",
 r"$83423$: $20$ - yo'q. \ $49871$: $29$ - yo'q.",
 r"$22257$: $2{+}2{+}2{+}5{+}7=18$ - bo'linadi.",
 r"Javob: $5019$, $30459$, $22257$.",
]
Y["514"] = [
 r"Har bir sonning raqamlar yig'indisini hisoblaymiz.",
 r"$5891\to23$ (yo'q), \ $77139\to27$ (ha), \ $12987\to27$ (ha).",
 r"$25489\to28$ (yo'q), \ $98701\to25$ (yo'q), \ $54630\to18$ (ha).",
 r"$3$ ga bo'linadiganlar: $77139$, $12987$, $54630$.",
]
Y["579"] = [
 r"$5019$ ni $n$ marta ketma-ket yozsak, hosil bo'lgan sonning raqamlari "
 r"aynan $n$ marta takrorlanadi.",
 r"Bitta nusxaning raqamlar yig'indisi: $5{+}0{+}1{+}9=15$.",
 r"$n$ nusxada yig'indi $15n$ bo'ladi.",
 r"$9$ ga bo'linish uchun $15n$ soni $9$ ga karrali bo'lsin.",
 r"$15n=3\cdot5n$; $9=3^2$, demak $5n$ soni $3$ ga bo'linishi kerak, ya'ni $n$ $3$ ga karrali.",
 r"Eng kichigi $n=3$.",
]
Y["584"] = [
 r"$1010$ ning raqamlar yig'indisi: $1{+}0{+}1{+}0=2$.",
 r"$n$ marta yozilsa yig'indi $2n$ bo'ladi.",
 r"$9$ ga bo'linishi uchun $2n$ soni $9$ ga karrali bo'lsin.",
 r"$2$ va $9$ o'zaro tub, shuning uchun $n$ ning o'zi $9$ ga karrali bo'lishi kerak.",
 r"Eng kichigi $n=9$.",
]
Y["453"] = [
 r"$8$ ga bo'linish belgisi: oxirgi \textbf{uch} raqamdan tuzilgan son $8$ ga bo'linsin.",
 r"Sabab: $1000$ soni $8$ ga bo'linadi.",
 r"$8654\to654$: $654:8$ butun emas. \ $54248\to248$: $248:8=31$ - ha.",
 r"$65844\to844$: yo'q. \ $36546\to546$: yo'q. \ $25478\to478$: yo'q.",
 r"$89600\to600$: $600:8=75$ - ha.",
 r"Javob: $54248$ va $89600$.",
]
Y["523"] = [
 r"$8$ ga bo'linish uchun oxirgi uch raqam $\overline{34a}$ $8$ ga bo'linishi kerak.",
 r"$\overline{34a}$ soni $340$ dan $349$ gacha oraliqda.",
 r"Shu oraliqdagi $8$ ga karralilarni izlaymiz: $8\cdot42=336$, $8\cdot43=344$, "
 r"$8\cdot44=352$.",
 r"Faqat $344$ oraliqqa tushadi.",
 r"Demak $a=4$.",
]
Y["511"] = [
 r"$6=2\cdot3$, va $2$ bilan $3$ o'zaro tub. Demak son $6$ ga bo'linishi uchun "
 r"$2$ ga ham, $3$ ga ham bo'linishi kerak.",
 r"$3$ ga: $4{+}8{+}7{+}a=19+a$ soni $3$ ga karrali bo'lsin.",
 r"$19+a\in\{21;24;27\}$ $\Rightarrow$ $a\in\{2;5;8\}$.",
 r"$2$ ga: $a$ juft bo'lsin.",
 r"Ikkala shartni birga bajaradiganlari: $a\in\{2;8\}$.",
]
Y["518"] = [
 r"$6$ ga bo'linish = $2$ ga va $3$ ga birga bo'linish.",
 r"$3$ ga: $9{+}7{+}5{+}a=21+a$ karrali bo'lsin. $21$ ning o'zi $3$ ga karrali, "
 r"demak $a$ ham $3$ ga karrali: $a\in\{0;3;6;9\}$.",
 r"$2$ ga: $a$ juft bo'lsin.",
 r"Kesishma: $a\in\{0;6\}$.",
]
Y["486"] = [
 r"$3$ ga bo'linish uchun raqamlar yig'indisi $3$ ga karrali bo'lsin.",
 r"$6{+}7{+}4=17$, demak $17+a$ ni tekshiramiz.",
 r"$17+a$ $3$ ga karrali bo'lishi uchun $17+a\in\{18;21;24\}$.",
 r"Bundan $a\in\{1;4;7\}$.",
 r"Boshqacha aytganda, $17$ ni $3$ ga bo'lganda qoldiq $2$, uni $3$ ga to'ldirish "
 r"uchun $a$ ning qoldig'i $1$ bo'lishi kerak.",
]
Y["489"] = [
 r"$6{+}4{+}5=15$ - bu allaqachon $3$ ga karrali.",
 r"Demak $15+a$ karrali bo'lishi uchun $a$ ning o'zi $3$ ga karrali bo'lsin.",
 r"$a\in\{0;3;6;9\}$.",
 r"($0$ ham $3$ ga karrali - $0:3=0$.)",
]
Y["535"] = [
 r"$9$ ga bo'linish uchun raqamlar yig'indisi $9$ ga karrali bo'lsin.",
 r"$6{+}6{+}2=14$.",
 r"$14+a$ $9$ ga karrali: mumkin bo'lgan qiymatlar $18$ ($27$ uchun $a=13$ kerak, "
 r"bu raqam emas).",
 r"$14+a=18 \Rightarrow a=4$.",
 r"Tekshirish: $6624:9=736$.",
]
Y["541"] = [
 r"$2{+}1{+}0=3$.",
 r"$3+a$ $9$ ga karrali bo'lishi kerak.",
 r"Yagona imkon: $3+a=9 \Rightarrow a=6$.",
 r"($3+a=18$ bo'lsa $a=15$ - raqam emas.)",
 r"Tekshirish: $2106:9=234$.",
]
Y["492"] = [
 r"$4$ ga bo'linish oxirgi ikki raqamga bog'liq: $\overline{2a}$ soni $4$ ga bo'linsin.",
 r"$\overline{2a}$ - $20$ dan $29$ gacha.",
 r"Shu oraliqdagi $4$ ga karralilar: $20$, $24$, $28$.",
 r"Demak $a\in\{0;4;8\}$.",
]
Y["496"] = [
 r"Oxirgi ikki raqam $\overline{4a}$, ya'ni $40$-$49$ oralig'ida.",
 r"$4$ ga karralilar: $40$, $44$, $48$.",
 r"$a\in\{0;4;8\}$.",
]
Y["974"] = [
 r"Har bir tasdiqni alohida tekshiramiz.",
 r"A) Oxirgi raqam $2$ ga bo'linsa (juft bo'lsa), son ham $2$ ga bo'linadi - to'g'ri.",
 r"B va C variantlari ham bo'linish belgilaridan bevosita kelib chiqadi.",
 r"D) «Oxirgi raqami $5$ ga bo'linsa, son $10$ ga bo'linadi» - bu noto'g'ri.",
 r"Qarshi misol: $15$ ning oxirgi raqami $5$, u $5$ ga bo'linadi, lekin "
 r"$15$ soni $10$ ga bo'linmaydi.",
 r"$10$ ga bo'linish uchun oxirgi raqam aynan $0$ bo'lishi shart.",
]
Y["512"] = [
 r"$11$ ga bo'linish belgisi: o'ngdan boshlab toq o'rindagi raqamlar yig'indisidan "
 r"juft o'rindagilarnikini ayiramiz; natija $0$ yoki $11$ ga karrali bo'lsin.",
 r"$\overline{12a478}$ raqamlari (o'ngdan): $8,7,4,a,2,1$.",
 r"Toq o'rinlar ($1$-, $3$-, $5$-): $8+4+2=14$.",
 r"Juft o'rinlar ($2$-, $4$-, $6$-): $7+a+1=8+a$.",
 r"Ayirma: $14-(8+a)=6-a$.",
 r"$6-a$ $11$ ga karrali bo'lishi uchun $6-a=0$, ya'ni $a=6$.",
]
Y["558"] = [
 r"O'ngdan almashinuvchi yig'indi tuzamiz: $+,-,+,-,\dots$",
 r"$\overline{3654a}$ uchun: $a-4+5-6+3=a-2$.",
 r"Bu ifoda $11$ ga karrali bo'lishi kerak.",
 r"$a$ raqam bo'lgani uchun $a-2$ qiymati $-2$ dan $7$ gacha.",
 r"Bu oraliqda $11$ ga karrali son faqat $0$.",
 r"$a-2=0 \Rightarrow a=2$. Tekshirish: $36542:11=3322$.",
]
Y["548"] = [
 r"Ikki shart bor - $3$ ga va $4$ ga bo'linish; ularni alohida qo'yamiz.",
 r"$4$ ga: oxirgi ikki raqam $\overline{3y}=30+y$ soni $4$ ga bo'linsin.",
 r"$30$-$39$ oralig'ida $4$ ga karralilar: $32$ va $36$, demak $y\in\{2;6\}$.",
 r"$3$ ga: $7+x+3+y$ soni $3$ ga karrali bo'lsin.",
 r"$y=2$ bo'lsa $12+x$ karrali $\Rightarrow x\in\{0;3;6;9\}$; "
 r"$y=6$ bo'lsa $16+x$ karrali $\Rightarrow x\in\{2;5;8\}$.",
 r"Raqamlar turli bo'lishi sharti bilan mos $x$ qiymatlarini sanaganda $6$ ta chiqadi.",
]
Y["554"] = [
 r"Uchta shart: $5$ ga bo'linish, toqlik va $3$ ga bo'linish.",
 r"$5$ ga: $y\in\{0;5\}$.",
 r"Son toq bo'lishi kerak, $0$ juft - demak $y=5$.",
 r"$3$ ga: $3+8+x+4+5=20+x$ soni $3$ ga karrali bo'lsin.",
 r"$20+x\in\{21;24;27\}$ $\Rightarrow$ $x\in\{1;4;7\}$.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-171.json")
yol.parent.mkdir(parents=True, exist_ok=True)
eski = json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else {"topic_id": 171}
eski.setdefault("yechimlar", {}).update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
