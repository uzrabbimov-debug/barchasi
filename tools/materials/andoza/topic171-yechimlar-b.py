# -*- coding: utf-8 -*-
"""171-mavzu: bazadagi misollarga batafsil yechim (2-4-qism)."""
import json
from pathlib import Path

Y = {}

# ── 2-qism: tub va murakkab sonlar ──────────────────────────────
Y["497"] = [
 r"Ikki shart bir vaqtda bajarilishi kerak: $a$ tub va $\dfrac{a}{5}+2$ tub.",
 r"Avvalo $\dfrac{a}{5}$ natural son bo'lishi kerak, demak $a$ soni $5$ ga bo'linadi.",
 r"Lekin $a$ tub son va uning bo'luvchisi $5$ bor - tub sonning $1$ dan boshqa "
 r"yagona bo'luvchisi o'zi, demak $a=5$.",
 r"Tekshiramiz: $\dfrac{5}{5}+2=1+2=3$ - tub son.",
 r"Demak $a=5$.",
]
Y["578"] = [
 r"Har bir sonni ta'rif bo'yicha tekshiramiz: tub son - aynan ikkita bo'luvchisi bor.",
 r"$1$: yagona bo'luvchisi bor $\Rightarrow$ na tub, na murakkab - ro'yxatga kirmaydi.",
 r"$2,3,5,7,11,13$: har birining bo'luvchilari faqat $1$ va o'zi - tub.",
 r"$9=3\cdot3$ - murakkab. \ $15=3\cdot5$ - murakkab.",
 r"Javob: $2;3;5;7;11;13$.",
]
Y["630"] = [
 r"$x+y=15$, $15$ - toq son.",
 r"Ikki sonning yig'indisi toq bo'lishi uchun ulardan biri juft, ikkinchisi toq "
 r"bo'lishi shart.",
 r"Yagona juft tub son - $2$.",
 r"Demak biri $2$, ikkinchisi $15-2=13$.",
 r"$13$ tub son $\Rightarrow$ javob $2$ va $13$.",
]
Y["634"] = [
 r"$21$ toq, demak qo'shiluvchilardan biri juft bo'lishi kerak.",
 r"Juft tub son faqat bitta - $2$.",
 r"Ikkinchisi: $21-2=19$.",
 r"$19$ tub ($2,3$ ga bo'linmaydi, $\sqrt{19}<5$).",
 r"Javob: $2$ va $19$.",
]
Y["606"] = [
 r"$[15;35]$ kesmadagi sonlarni ko'rib chiqamiz.",
 r"Juftlarni darhol chiqaramiz - ular tub emas (faqat $2$ istisno, u bu yerda yo'q).",
 r"Qolgan toqlar: $15,17,19,21,23,25,27,29,31,33,35$.",
 r"$3$ ga bo'linadiganlar: $15,21,27,33$ - chiqadi.",
 r"$5$ ga bo'linadiganlar: $25,35$ - chiqadi.",
 r"Qoldi: $17,19,23,29,31$ - $5$ ta tub son.",
]
Y["610"] = [
 r"$(10;50)$ - ochiq oraliq, ya'ni $11$ dan $49$ gacha.",
 r"Toq sonlarni tekshiramiz.",
 r"$3$ ga bo'linadiganlarni chiqaramiz: $15,21,27,33,39,45$.",
 r"$5$ ga: $25,35,45$. \ $7$ ga: $49$.",
 r"Qoldi: $11,13,17,19,23,29,31,37,41,43,47$.",
 r"Jami $11$ ta tub son.",
]
Y["638"] = [
 r"$20$ juft son. Uni ikki tub son yig'indisiga yoyamiz.",
 r"Agar bir qo'shiluvchi $2$ bo'lsa, ikkinchisi $18$ - murakkab, yaramaydi.",
 r"Demak ikkala qo'shiluvchi ham toq tub bo'lishi kerak.",
 r"$3+17=20$: ikkalasi tub - mos.",
 r"$7+13=20$: ikkalasi tub - mos.",
 r"$5+15$: $15$ murakkab. Demak ikkita juftlik bor: $(3;17)$ va $(7;13)$.",
]
Y["642"] = [
 r"To'g'ri to'rtburchak perimetri: $P=2(a+b)$.",
 r"$2(a+b)=26 \Rightarrow a+b=13$.",
 r"$13$ toq, demak tomonlardan biri juft bo'lishi kerak; juft tub son faqat $2$.",
 r"Ikkinchi tomon: $13-2=11$ - tub.",
 r"Yuzi: $S=a\cdot b=2\cdot11=22$.",
]
Y["898"] = [
 r"Egizak tub sonlar - ayirmasi $2$ bo'lgan \emph{ikkala} tub juftlik.",
 r"$(7;8)$: $8=2^3$ murakkab - yo'q.",
 r"$(8;9)$: ikkalasi ham murakkab - yo'q.",
 r"$(9;10)$: ikkalasi ham murakkab - yo'q.",
 r"$(11;13)$: $11$ tub, $13$ tub, ayirma $2$ - ha.",
]

# ── 3-qism: tublikka tekshirish ─────────────────────────────────
Y["588"] = [
 r"Har birini $\sqrt{n}$ gacha tublarga bo'lib tekshiramiz. $\sqrt{53}<8$, "
 r"demak $2,3,5,7$ yetarli.",
 r"$39$: $3{+}9=12 \Rightarrow 3$ ga bo'linadi, $39=3\cdot13$ - murakkab.",
 r"$49=7^2$ - murakkab.",
 r"$37$: toq, $3{+}7=10$, oxiri $7$, $37:7$ qoldiqli - tub.",
 r"$41,43,47,53$ ham xuddi shunday tekshiriladi - barchasi tub.",
 r"Javob: $37;41;43;47;53$.",
]
Y["687"] = [
 r"$\sqrt{77}<9$, demak $2,3,5,7$ ga tekshirish yetarli.",
 r"$57$: $5{+}7=12 \Rightarrow 3$ ga bo'linadi, $57=3\cdot19$ - murakkab.",
 r"$77=7\cdot11$ - murakkab.",
 r"$59,61,67,71,73$: hech biri $2,3,5,7$ ga bo'linmaydi.",
 r"Javob: $59;61;67;71;73$.",
]
Y["1206"] = [
 r"Eratosfen g'alviri - algoritm: $2$ dan $N$ gacha sonlar yoziladi, "
 r"har bir tubning karralilari o'chiriladi.",
 r"O'chirilmay qolganlari tub bo'ladi.",
 r"Demak usul \emph{berilgan chegaragacha tub sonlar ro'yxatini tuzish} uchun "
 r"ishlatiladi.",
 r"U tub sonlarning cheksizligini isbotlamaydi va sonni ko'paytuvchilarga "
 r"ajratmaydi - shuning uchun boshqa variantlar noto'g'ri.",
]
Y["502"] = [
 r"$a$, $a+2$, $a+10$ - uchalasi ham tub bo'lishi kerak.",
 r"$3$ ga bo'lgandagi qoldiq bo'yicha tahlil qilamiz.",
 r"Agar qoldiq $1$ bo'lsa: $a+2$ soni $3$ ga bo'linadi $\Rightarrow$ tub emas "
 r"(agar $a+2>3$).",
 r"Agar qoldiq $2$ bo'lsa: $a+10$ soni $3$ ga bo'linadi $\Rightarrow$ tub emas.",
 r"Demak $a$ ning o'zi $3$ ga bo'linishi kerak; tub bo'lgani uchun $a=3$.",
 r"Tekshirish: $3$, $5$, $13$ - uchalasi tub.",
]
Y["643"] = [
 r"$p$ va $p^2+2$ ikkalasi ham tub bo'lsin.",
 r"$p=2$: $p^2+2=6=2\cdot3$ - murakkab, yaramaydi.",
 r"$p=3$: $p^2+2=11$ - tub, mos keladi.",
 r"$p>3$ tub bo'lsa, $p$ soni $3$ ga bo'linmaydi, demak $p=3k\pm1$.",
 r"U holda $p^2=9k^2\pm6k+1$, ya'ni $p^2$ ni $3$ ga bo'lganda qoldiq $1$.",
 r"Demak $p^2+2$ soni $3$ ga bo'linadi va $3$ dan katta $\Rightarrow$ murakkab.",
 r"Yagona javob: $p=3$.",
]

# ── 4-qism: oraliqdagi bo'linadiganlar ──────────────────────────
Y["478"] = [
 r"$5$ ga karrali sonlar: $5\cdot1, 5\cdot2, \dots$",
 r"$25$ dan oshmasligi kerak: $25:5=5$, demak $5$ ta son.",
 r"$5, 10, 15, 20, 25$.",
 r"$0$ natural son emas, shuning uchun ro'yxatga kirmaydi.",
 r"«Oshmaydigan» degani $25$ ning o'zi ham kiradi.",
]
Y["481"] = [
 r"$3$ ga karralilar: $3, 6, 9, \dots$",
 r"$20$ dan oshmasligi kerak: $\left\lfloor 20/3 \right\rfloor=6$.",
 r"Demak $6$ ta son: $3,6,9,12,15,18$.",
 r"$21>20$ - kirmaydi; $0$ natural son emas.",
]
Y["484"] = [
 r"Ikki xonali sonlar $[10;99]$ oralig'ida.",
 r"$8$ ga karralilar: $8,16,24,\dots$ - lekin $8$ bir xonali, kirmaydi.",
 r"Birinchi mos son $16$.",
 r"Oxirgisi: $8\cdot12=96$ ($8\cdot13=104>99$).",
 r"Ro'yxat: $16,24,32,\dots,96$.",
]
Y["494"] = [
 r"Ikki xonali sonlar $[10;99]$.",
 r"$\left\lfloor 99/12 \right\rfloor=8$ - $99$ gacha $8$ ta karrali.",
 r"$\left\lfloor 9/12 \right\rfloor=0$ - $10$ dan kichiklarida yo'q.",
 r"$8-0=8$ ta.",
 r"Ro'yxat: $12,24,36,48,60,72,84,96$.",
]
Y["842"] = [
 r"Avval bo'linadiganlarni sanaymiz, keyin jamidan ayiramiz.",
 r"$3$ ga bo'linadiganlar: $\left\lfloor 60/3 \right\rfloor=20$ ta.",
 r"Jami sonlar: $60$ ta.",
 r"Bo'linmaydiganlar: $60-20=40$.",
]
Y["844"] = [
 r"$5$ ga bo'linadiganlar: $\left\lfloor 40/5 \right\rfloor=8$ ta.",
 r"Jami $40$ ta son.",
 r"Bo'linmaydiganlar: $40-8=32$.",
]
Y["851"] = [
 r"«Ham $4$ ga, ham $6$ ga bo'linadi» degani - ikkalasining umumiy karralisi.",
 r"Eng kichik umumiy karrali: $\text{EKUK}(4;6)=12$.",
 r"Diqqat: $4\cdot6=24$ emas - $4$ va $6$ o'zaro tub emas, umumiy $2$ ko'paytuvchisi bor.",
 r"$\left\lfloor 200/12 \right\rfloor=16$.",
]
Y["852"] = [
 r"Uchala songa ham bo'linish - ularning EKUK iga bo'linish demakdir.",
 r"$6=2\cdot3$, \ $9=3^2$, \ $10=2\cdot5$.",
 r"EKUK har bir tub ko'paytuvchini eng katta darajada oladi: "
 r"$2\cdot3^2\cdot5=90$.",
 r"$\left\lfloor 200/90 \right\rfloor=2$.",
 r"Bular $90$ va $180$ - $2$ ta son.",
]
Y["862"] = [
 r"Bir vaqtda $2,3,4,5$ ga bo'linish - ularning EKUK iga bo'linish.",
 r"$\text{EKUK}(2;3;4;5)=2^2\cdot3\cdot5=60$.",
 r"$60$ ning karralilari: $60, 120, 180, \dots$",
 r"Uch xonali bo'lishi kerak, demak $60$ yaramaydi.",
 r"Eng kichigi: $120$.",
]
Y["652"] = [
 r"$21=3\cdot7$. Son $21$ bilan o'zaro tub bo'lishi uchun na $3$ ga, na $7$ ga "
 r"bo'linmasligi kerak.",
 r"$[8;25]$ da jami $25-8+1=18$ ta son.",
 r"$3$ ga bo'linadiganlar: $9,12,15,18,21,24$ - $6$ ta.",
 r"$7$ ga bo'linadiganlar: $14,21$ - $2$ ta.",
 r"$21$ ikkala ro'yxatda ham bor - ikki marta sanaldi, bir marta ayiramiz.",
 r"Bo'linadiganlar: $6+2-1=7$ ta. O'zaro tublar: $18-7=11$ ta.",
]
Y["655"] = [
 r"$15=3\cdot5$, demak son na $3$ ga, na $5$ ga bo'linmasligi kerak.",
 r"$[3;18]$ da jami $18-3+1=16$ ta son.",
 r"$3$ ga bo'linadiganlar: $3,6,9,12,15,18$ - $6$ ta.",
 r"$5$ ga: $5,10,15$ - $3$ ta.",
 r"$15$ ga (ikkalasiga ham): $15$ - $1$ ta, u ikki marta sanaldi.",
 r"Bo'linadiganlar: $6+3-1=8$. O'zaro tublar: $16-8=8$ ta.",
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/yechimlar/topic-171.json")
eski = json.loads(yol.read_text(encoding="utf-8"))
eski["yechimlar"].update(Y)
yol.write_text(json.dumps(eski, ensure_ascii=False, indent=1), encoding="utf-8")
print("yozildi:", len(Y), "| jami:", len(eski["yechimlar"]))
