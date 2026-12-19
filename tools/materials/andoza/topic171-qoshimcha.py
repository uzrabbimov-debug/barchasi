# -*- coding: utf-8 -*-
"""171-mavzu bo'shliqlarini to'ldiruvchi misollar + batafsil yechimlar."""
import json
from pathlib import Path

TAB = ("\n\\par\\medskip\n\\noindent"
       "\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
       "A) %s & B) %s \\\\[1.6ex]\n"
       "C) %s & D) %s\n\\end{tabular}")

DK = "6-sinf Matematika"
US = "Usmonov, Matematikadan qo'llanma I"


def m(mt, ball, savol, a, b, c, d, javob, qadamlar, manba, bet):
    return {"method_type_id": mt, "difficulty_ball": ball,
            "latex_body": savol + TAB % (a, b, c, d),
            "answer_key": javob, "answer_explanation": qadamlar[-1],
            "qadamlar": qadamlar, "manba": manba, "bet": bet}


M = [
 # ── 45: 25 ga bo'linish belgisi ────────────────────────────────
 m(45, 2, "Quyidagi sonlardan qaysi biri $25$ ga bo'linadi?",
   "$13\\,775$", "$13\\,760$", "$13\\,730$", "$13\\,715$", "A)~$13\\,775$",
   [r"$25$ ga bo'linish belgisi faqat \textbf{oxirgi ikki} raqamga qaraydi.",
    r"Sabab: $1000$, $100$ - barchasi $25$ ga bo'linadi, shuning uchun yuqori "
    r"xonalar hech narsani buzmaydi.",
    r"Oxirgi ikki raqam $00$, $25$, $50$ yoki $75$ bo'lishi kerak.",
    r"$75$ - mos; $60$, $30$, $15$ - mos emas.",
    r"Demak $13\,775$ bo'linadi ($13\,775:25=551$)."], DK, "13"),
 m(45, 3, "$\\overline{47a5}$ soni $25$ ga bo'linadi. $a$ ning eng katta "
          "qiymatini toping.",
   "$2$", "$5$", "$7$", "$9$", "C)~$7$",
   [r"$25$ ga bo'linish oxirgi ikki raqamga bog'liq: $\overline{a5}$.",
    r"$25$ ga karrali ikki xonali sonlar: $25$, $50$, $75$.",
    r"Ulardan $5$ bilan tugaydiganlari: $25$ va $75$.",
    r"Demak $a=2$ yoki $a=7$; eng kattasi $a=7$.",
    r"Tekshirish: $4775:25=191$ - butun."], DK, "13"),

 # ── 54: 2 va 5 ga birga (10 ga) ────────────────────────────────
 m(54, 2, "$2$ ga ham, $5$ ga ham bo'linadigan sonning oxirgi raqami "
          "qanday bo'ladi?",
   "$0$", "$5$", "$2$", "$0$ yoki $5$", "A)~$0$",
   [r"$2$ ga bo'linsa oxirgi raqam juft: $0,2,4,6,8$.",
    r"$5$ ga bo'linsa oxirgi raqam $0$ yoki $5$.",
    r"Ikkala shart bir vaqtda bajarilishi kerak - umumiy raqamni izlaymiz.",
    r"Faqat $0$ ikkala ro'yxatda ham bor.",
    r"Demak son $10$ ga bo'linadi va oxiri $0$."], DK, "11"),

 # ── 57: Murakkab sonni aniqlash ────────────────────────────────
 m(57, 1, "Quyidagi sonlardan qaysi biri murakkab son?",
   "$21$", "$23$", "$29$", "$31$", "A)~$21$",
   [r"Murakkab son - ikkitadan ortiq bo'luvchisi bor son.",
    r"$21=3\cdot7$, demak bo'luvchilari: $1,3,7,21$ - to'rtta.",
    r"$23$, $29$, $31$ ni $2,3,5$ ga bo'lib ko'ramiz - hech biriga bo'linmaydi.",
    r"Ularning kvadrat ildizi $6$ dan kichik, shuning uchun tekshirish tugadi: "
    r"uchalasi ham tub.",
    r"Demak faqat $21$ murakkab."], DK, "16"),
 m(57, 3, "$1$ dan $20$ gacha (chegaralar ham kiradi) nechta murakkab son bor?",
   "$10$", "$11$", "$12$", "$9$", "B)~$11$",
   [r"$1$ dan $20$ gacha jami $20$ ta son.",
    r"Ular uchta guruhga bo'linadi: $1$ (na tub, na murakkab), tublar, murakkablar.",
    r"Tublar: $2,3,5,7,11,13,17,19$ - $8$ ta.",
    r"Murakkablar $=20-1-8=11$ ta.",
    r"Tekshirish: $4,6,8,9,10,12,14,15,16,18,20$ - rostdan $11$ ta."], DK, "16"),

 # ── 58: 1 sonining maxsus holati ───────────────────────────────
 m(58, 2, "$1$ soni haqida qaysi tasdiq to'g'ri?",
   "Tub son", "Murakkab son", "Na tub, na murakkab", "Ham tub, ham murakkab",
   "C)~Na tub, na murakkab",
   [r"Tub son ta'rifi: \emph{aynan ikkita} bo'luvchisi bor ($1$ va o'zi).",
    r"Murakkab son ta'rifi: \emph{ikkitadan ortiq} bo'luvchisi bor.",
    r"$1$ ning bo'luvchisi esa faqat bitta - $1$ ning o'zi.",
    r"Bitta bo'luvchi na «aynan ikkita», na «ikkitadan ortiq».",
    r"Shuning uchun $1$ - na tub, na murakkab."], DK, "16"),
 m(58, 3, "$1$ dan $10$ gacha bo'lgan natural sonlar orasida nechtasi "
          "na tub, na murakkab?",
   "$0$", "$1$", "$2$", "$4$", "B)~$1$",
   [r"Tublar: $2,3,5,7$ - $4$ ta.",
    r"Murakkablar: $4,6,8,9,10$ - $5$ ta.",
    r"Jami $4+5=9$ ta son tasniflandi.",
    r"$1$ dan $10$ gacha $10$ ta son bor, demak bittasi ortib qoldi - bu $1$.",
    r"Demak faqat $1$ ta son na tub, na murakkab."], DK, "16"),

 # ── 60: Oraliqdagi tub sonlarni yozish ─────────────────────────
 m(60, 2, "$10$ va $20$ orasidagi tub sonlar yig'indisini toping.",
   "$60$", "$50$", "$41$", "$36$", "A)~$60$",
   [r"$10$ va $20$ orasidagi sonlar: $11,12,\dots,19$.",
    r"Juftlarini darhol chiqarib tashlaymiz ($12,14,16,18$) - ular $2$ ga bo'linadi.",
    r"$15$ soni $5$ ga bo'linadi, chiqadi.",
    r"Qolganlari: $11,13,17,19$. Ularni $3$ ga tekshiramiz - hech biri bo'linmaydi "
    r"($\sqrt{19}<5$, shuning uchun $2$ va $3$ yetarli).",
    r"Yig'indi: $11+13+17+19=60$."], DK, "17"),
 m(60, 3, "$30$ va $50$ orasida nechta tub son bor?",
   "$4$", "$5$", "$6$", "$7$", "B)~$5$",
   [r"$30$ dan $50$ gacha bo'lgan toq sonlarni ko'ramiz (juftlar tub emas).",
    r"$31,33,35,37,39,41,43,45,47,49$.",
    r"$3$ ga bo'linadiganlarni chiqaramiz: $33$ ($3{+}3=6$), $39$ ($3{+}9=12$), $45$.",
    r"$5$ ga bo'linadiganlar: $35$, $45$.",
    r"$7$ ga: $49=7\cdot7$.",
    r"Qoldi: $31,37,41,43,47$ - $5$ ta tub son."], DK, "17"),

 # ── 63: Egizak tub sonlar ──────────────────────────────────────
 m(63, 3, "Quyidagi juftliklardan qaysi biri egizak tub sonlar?",
   "$(11;13)$", "$(13;15)$", "$(21;23)$", "$(23;25)$", "A)~$(11;13)$",
   [r"Egizak tub sonlar - ayirmasi $2$ bo'lgan \emph{ikkala} tub juftlik.",
    r"$(11;13)$: $11$ tub, $13$ tub, ayirma $2$ - mos.",
    r"$(13;15)$: $15=3\cdot5$ murakkab - mos emas.",
    r"$(21;23)$: $21=3\cdot7$ murakkab - mos emas.",
    r"$(23;25)$: $25=5^2$ murakkab - mos emas.",
    r"Demak faqat $(11;13)$."], DK, "17"),

 # ── 64: Eng katta ikki xonali tub son ──────────────────────────
 m(64, 3, "Eng katta ikki xonali tub sonni toping.",
   "$99$", "$98$", "$97$", "$91$", "C)~$97$",
   [r"$99$ dan pastga qarab tekshiramiz.",
    r"$99$: raqamlar yig'indisi $18$, $9$ ga bo'linadi - murakkab.",
    r"$98$: juft - murakkab.",
    r"$97$: $\sqrt{97}<10$, demak $2,3,5,7$ ga bo'lib ko'rish kifoya.",
    r"$97$ toq ($2$ ga yo'q), $9{+}7=16$ ($3$ ga yo'q), oxiri $7$ ($5$ ga yo'q), "
    r"$97:7=13$ qoldiq $6$ ($7$ ga yo'q).",
    r"Demak $97$ - tub."], DK, "17"),
 m(64, 4, "Eng kichik uch xonali tub sonni toping.",
   "$100$", "$101$", "$103$", "$107$", "B)~$101$",
   [r"$100$ dan yuqoriga qarab tekshiramiz.",
    r"$100$ juft - murakkab.",
    r"$101$: $\sqrt{101}\approx10{,}05$, demak $2,3,5,7$ ga bo'lib ko'ramiz.",
    r"Toq; $1{+}0{+}1=2$ ($3$ ga yo'q); oxiri $1$ ($5$ ga yo'q); "
    r"$101:7=14$ qoldiq $3$.",
    r"Bo'luvchi topilmadi $\Rightarrow$ $101$ tub."], DK, "17"),

 # ── 65: eng kichik bo'luvchi tub bo'ladi ───────────────────────
 m(65, 3, "$91$ sonining $1$ dan katta eng kichik bo'luvchisini toping.",
   "$3$", "$7$", "$13$", "$91$", "B)~$7$",
   [r"Kichik tub sonlardan boshlab tekshiramiz.",
    r"$2$: $91$ toq - yo'q.",
    r"$3$: $9{+}1=10$, $3$ ga bo'linmaydi - yo'q.",
    r"$5$: oxiri $1$ - yo'q.",
    r"$7$: $91:7=13$ - ha!",
    r"Demak eng kichik bo'luvchi $7$. E'tibor bering: u tub son - bu tasodif emas, "
    r"$1$ dan katta eng kichik bo'luvchi har doim tub bo'ladi."], DK, "16"),
 m(65, 4, "$323$ sonining $1$ dan katta eng kichik bo'luvchisini toping.",
   "$7$", "$11$", "$17$", "$19$", "C)~$17$",
   [r"$\sqrt{323}\approx18$, demak $18$ gacha tublarga bo'lib ko'ramiz.",
    r"$2$ - toq, yo'q. $3$: $3{+}2{+}3=8$, yo'q. $5$: oxiri $3$, yo'q.",
    r"$7$: $323:7=46$ qoldiq $1$ - yo'q.",
    r"$11$: $(3{+}3)-2=4$, $11$ ga karrali emas - yo'q.",
    r"$13$: $13\cdot24=312$, $323-312=11$ - yo'q.",
    r"$17$: $17\cdot19=323$ - ha! Eng kichik bo'luvchi $17$."], US, "-"),

 # ── 67: kichik tub bo'luvchi bilan murakkablikni ko'rsatish ────
 m(67, 2, "$91$ soni haqida to'g'ri tasdiqni tanlang.",
   "Tub son", "Murakkab, $91=7\\cdot13$", "Murakkab, $91=3\\cdot31$",
   "Na tub, na murakkab", "B)~Murakkab, $91=7\\cdot13$",
   [r"Murakkablikni isbotlash uchun \emph{bitta} bo'luvchi topish kifoya.",
    r"$2,3,5$ ga bo'linmaydi (toq; $9{+}1=10$; oxiri $1$).",
    r"$7$ ni sinaymiz: $91:7=13$ - butun.",
    r"Demak $91=7\cdot13$, bo'luvchilari $1,7,13,91$ - ikkitadan ortiq.",
    r"$91$ murakkab son. ($3\cdot31=93$, bu noto'g'ri yoyilma.)"], DK, "17"),
 m(67, 3, "$3302$ sonining murakkab ekanini eng tez qanday ko'rsatish mumkin?",
   "Oxirgi raqami juft", "Raqamlar yig'indisi $3$ ga bo'linadi",
   "Oxirgi raqami $5$", "$11$ ga bo'linadi", "A)~Oxirgi raqami juft",
   [r"Bo'linish belgilarini eng arzonidan boshlab qo'llaymiz.",
    r"$3302$ ning oxirgi raqami $2$ - juft.",
    r"Demak son $2$ ga bo'linadi: $3302=2\cdot1651$.",
    r"$1$ va $3302$ dan boshqa bo'luvchi topildi $\Rightarrow$ murakkab.",
    r"Raqamlar yig'indisi $3{+}3{+}0{+}2=8$ - $3$ ga bo'linmaydi, "
    r"shuning uchun B varianti noto'g'ri."], DK, "17"),

 # ── 68: Eratosfen g'alviri ─────────────────────────────────────
 m(68, 2, "Eratosfen g'alviri bilan $2$ dan $10$ gacha tub sonlar topildi. "
          "Nechta son o'chirildi?",
   "$4$", "$5$", "$6$", "$3$", "B)~$5$",
   [r"$2$ dan $10$ gacha jami $9$ ta son bor.",
    r"$2$ ni qoldirib uning karralilarini o'chiramiz: $4,6,8,10$ - $4$ ta.",
    r"$3$ ni qoldirib uning karralilarini o'chiramiz: $9$ (chunki $6$ allaqachon "
    r"o'chgan) - $1$ ta.",
    r"$5$ va $7$ ning karralilari $10$ gacha yo'q.",
    r"Jami o'chirilgan: $4+1=5$ ta. Qolgani $2,3,5,7$ - $4$ ta tub."], DK, "16-17"),
 m(68, 3, "Eratosfen g'alviri bilan $25$ gacha tub sonlar topilmoqda. "
          "Nechta tub son qoladi?",
   "$8$", "$9$", "$10$", "$11$", "B)~$9$",
   [r"$2$ dan $25$ gacha sonlarni yozamiz.",
    r"$2$ ning karralilarini o'chiramiz: $4,6,8,\dots,24$.",
    r"$3$ ning qolgan karralilari: $9,15,21$.",
    r"$5$ ning qolgan karralisi: $25$.",
    r"$\sqrt{25}=5$, demak tekshirish tugadi.",
    r"Qolganlar: $2,3,5,7,11,13,17,19,23$ - $9$ ta tub son."], DK, "17"),

 # ── 69: Tekshirish chegarasi ───────────────────────────────────
 m(69, 3, "$100$ dan kichik sonni tublikka tekshirishda qaysi tub sonlarga "
          "bo'lib ko'rish kifoya?",
   "$2,3,5$", "$2,3,5,7$", "$2,3,5,7,11$", "$2$ dan $99$ gacha barchasiga",
   "B)~$2,3,5,7$",
   [r"Agar $n=a\cdot b$ va $a\leq b$ bo'lsa, $a\cdot a\leq a\cdot b=n$, "
    r"demak $a\leq\sqrt{n}$.",
    r"Ya'ni bo'luvchi bo'lsa, ulardan kichigi $\sqrt{n}$ dan oshmaydi.",
    r"$n<100$ uchun $\sqrt{n}<10$.",
    r"$10$ dan kichik tub sonlar: $2,3,5,7$.",
    r"Shu to'rttasiga bo'lib ko'rish yetarli."], DK, "17"),
 m(69, 4, "$500$ dan kichik sonni tublikka tekshirishda eng katta qaysi tub "
          "songacha bo'lib ko'rish kerak?",
   "$17$", "$19$", "$23$", "$29$", "B)~$19$",
   [r"Tekshirish chegarasi $\sqrt{n}$ ga teng.",
    r"$\sqrt{500}\approx22{,}4$.",
    r"Demak $22{,}4$ dan oshmaydigan tub sonlarga bo'lib ko'rish kerak.",
    r"Bunday tublar: $2,3,5,7,11,13,17,19$.",
    r"Eng kattasi - $19$. Keyingi tub $23$ bo'lib, $23^2=529>500$, "
    r"shuning uchun unga bo'lish shart emas."], US, "-"),

 # ── 70: Bo'linish belgisi bilan tublikni rad etish ─────────────
 m(70, 2, "$111$ soni tubmi?",
   "Ha, tub", "Yo'q, $111=3\\cdot37$", "Yo'q, $111=7\\cdot16$",
   "Aniqlab bo'lmaydi", "B)~Yo'q, $111=3\\cdot37$",
   [r"Eng arzon tekshiruv - raqamlar yig'indisi.",
    r"$1+1+1=3$, bu $3$ ga bo'linadi.",
    r"Demak $111$ ham $3$ ga bo'linadi.",
    r"$111:3=37$.",
    r"$111=3\cdot37$ $\Rightarrow$ murakkab."], DK, "17"),
 m(70, 3, "Quyidagi sonlardan qaysi biri tub?",
   "$117$", "$119$", "$121$", "$127$", "D)~$127$",
   [r"Har birini bo'linish belgilari bilan tez tekshiramiz.",
    r"$117$: $1{+}1{+}7=9 \Rightarrow 3$ ga bo'linadi - murakkab.",
    r"$119$: $119=7\cdot17$ - murakkab.",
    r"$121=11^2$ - murakkab.",
    r"$127$: toq; $1{+}2{+}7=10$ ($3$ ga yo'q); oxiri $7$ ($5$ ga yo'q); "
    r"$127:7$ qoldiqli; $127:11$ qoldiqli.",
    r"$\sqrt{127}<12$, tekshirish tugadi $\Rightarrow$ $127$ tub."], DK, "17"),

 # ── 71: Ketma-ket sonlar orasidan tubni tanlash ────────────────
 m(71, 3, "$51$, $53$, $55$ sonlaridan qaysi biri tub?",
   "$51$", "$53$", "$55$", "Hech qaysi", "B)~$53$",
   [r"$51$: raqamlar yig'indisi $5{+}1=6$, $3$ ga bo'linadi $\Rightarrow$ "
    r"$51=3\cdot17$ murakkab.",
    r"$55$: oxiri $5$ $\Rightarrow$ $55=5\cdot11$ murakkab.",
    r"$53$: $\sqrt{53}<8$, demak $2,3,5,7$ ga tekshiramiz.",
    r"Toq; $5{+}3=8$ ($3$ ga yo'q); oxiri $3$ ($5$ ga yo'q); "
    r"$53:7=7$ qoldiq $4$.",
    r"Bo'luvchi yo'q $\Rightarrow$ $53$ tub."], DK, "17"),
 m(71, 4, "$91$, $93$, $95$, $97$ sonlaridan nechtasi tub?",
   "$0$", "$1$", "$2$", "$3$", "B)~$1$",
   [r"$91=7\cdot13$ - murakkab.",
    r"$93$: $9{+}3=12$, $3$ ga bo'linadi $\Rightarrow$ $93=3\cdot31$ murakkab.",
    r"$95$: oxiri $5$ $\Rightarrow$ murakkab.",
    r"$97$: $2,3,5,7$ ga bo'linmaydi, $\sqrt{97}<10$ $\Rightarrow$ tub.",
    r"Demak faqat bittasi - $97$ tub."], DK, "17"),

 # ── 72: Uch xonali sonning tubligi ─────────────────────────────
 m(72, 3, "$143$ soni tubmi?",
   "Ha", "Yo'q, $143=11\\cdot13$", "Yo'q, $143=3\\cdot47$", "Yo'q, $143=7\\cdot19$",
   "B)~Yo'q, $143=11\\cdot13$",
   [r"$\sqrt{143}\approx11{,}9$, demak $2,3,5,7,11$ ga tekshiramiz.",
    r"Toq; $1{+}4{+}3=8$ ($3$ ga yo'q); oxiri $3$ ($5$ ga yo'q).",
    r"$143:7=20$ qoldiq $3$ - yo'q.",
    r"$11$ ga bo'linish belgisi: $(1{+}3)-4=0$ $\Rightarrow$ bo'linadi!",
    r"$143:11=13$, demak $143=11\cdot13$ - murakkab."], DK, "17"),
 m(72, 4, "$211$ soni tubmi?",
   "Ha, tub", "Yo'q, $211=7\\cdot31$", "Yo'q, $211=11\\cdot19$",
   "Yo'q, $211=13\\cdot17$", "A)~Ha, tub",
   [r"$\sqrt{211}\approx14{,}5$, demak $2,3,5,7,11,13$ ga tekshiramiz.",
    r"Toq - $2$ ga yo'q. $2{+}1{+}1=4$ - $3$ ga yo'q. Oxiri $1$ - $5$ ga yo'q.",
    r"$211:7=30$ qoldiq $1$ - yo'q.",
    r"$11$: $(2{+}1)-1=2$, $11$ ga karrali emas - yo'q.",
    r"$13$: $13\cdot16=208$, $211-208=3$ - yo'q.",
    r"Bo'luvchi topilmadi $\Rightarrow$ $211$ tub."], US, "-"),

 # ── 73: G'alvir bilan oraliqdagi tublar soni ───────────────────
 m(73, 3, "$1$ dan $30$ gacha nechta tub son bor?",
   "$9$", "$10$", "$11$", "$12$", "B)~$10$",
   [r"$1$ tub emas - uni sanamaymiz.",
    r"Juft tublar faqat $2$.",
    r"Toq sonlarni tekshiramiz: $3,5,7$ - tub; $9=3^2$ - yo'q.",
    r"$11,13$ - tub; $15=3\cdot5$ - yo'q; $17,19$ - tub; $21=3\cdot7$ - yo'q; "
    r"$23$ - tub; $25=5^2$ - yo'q; $27=3^3$ - yo'q; $29$ - tub.",
    r"Ro'yxat: $2,3,5,7,11,13,17,19,23,29$ - $10$ ta."], DK, "17"),

 # ── 77: [1;n] da d ga bo'linadiganlar yig'indisi ───────────────
 m(77, 3, "$1$ dan $100$ gacha $10$ ga bo'linadigan sonlar yig'indisini toping.",
   "$550$", "$500$", "$505$", "$450$", "A)~$550$",
   [r"Bunday sonlar: $10,20,30,\dots,100$.",
    r"Nechta? $\left\lfloor 100/10 \right\rfloor=10$ ta.",
    r"Har biridan $10$ ni qavsga chiqaramiz: $10(1+2+\dots+10)$.",
    r"Qavs ichi Gauss yig'indisi: $\dfrac{10\cdot11}{2}=55$.",
    r"$10\cdot55=550$."], US, "232-233"),
 m(77, 4, "$1$ dan $200$ gacha $7$ ga bo'linadigan sonlar yig'indisini toping.",
   "$2842$", "$2800$", "$2856$", "$2793$", "A)~$2842$",
   [r"Sonlar: $7,14,\dots$; oxirgisi $200$ dan oshmasligi kerak.",
    r"$\left\lfloor 200/7 \right\rfloor=28$, demak oxirgi had $7\cdot28=196$.",
    r"Yig'indi $=7(1+2+\dots+28)$.",
    r"$1+2+\dots+28=\dfrac{28\cdot29}{2}=406$.",
    r"$7\cdot406=2842$."], US, "232-233"),

 # ── 78: [a;b] da d ga bo'linadiganlar yig'indisi ───────────────
 m(78, 3, "$20$ dan $60$ gacha (chegaralar kiradi) $4$ ga bo'linadigan sonlar "
          "yig'indisini toping.",
   "$400$", "$440$", "$480$", "$420$", "B)~$440$",
   [r"Birinchi mos son $20$ ($4$ ga bo'linadi), oxirgisi $60$.",
    r"Ular $4$ qadam bilan o'sadi: $20,24,28,\dots,60$.",
    r"Hadlar soni: $\dfrac{60-20}{4}+1=10+1=11$.",
    r"Arifmetik progressiya yig'indisi: $\dfrac{(20+60)\cdot11}{2}$.",
    r"$=\dfrac{80\cdot11}{2}=440$."], US, "232-233"),
 m(78, 4, "$100$ dan $300$ gacha $9$ ga bo'linadigan sonlar yig'indisini toping.",
   "$4455$", "$4400$", "$4320$", "$4500$", "A)~$4455$",
   [r"$100$ dan katta birinchi karrali: $9\cdot12=108$.",
    r"$300$ dan kichik oxirgi karrali: $9\cdot33=297$.",
    r"Hadlar soni: $33-12+1=22$.",
    r"Yig'indi $=\dfrac{(108+297)\cdot22}{2}=\dfrac{405\cdot22}{2}=405\cdot11$.",
    r"$405\cdot11=4455$.",
    r"Tekshirish: $9(12+13+\dots+33)=9\cdot\dfrac{(12+33)\cdot22}{2}"
    r"=9\cdot495=4455$."], US, "232-233"),

 # ── 80: d1 yoki d2 ga bo'linadiganlar soni ─────────────────────
 m(80, 3, "$1$ dan $30$ gacha nechta son $2$ ga yoki $3$ ga bo'linadi?",
   "$20$", "$25$", "$15$", "$18$", "A)~$20$",
   [r"Alohida sanaymiz, keyin ikki marta sanalganini ayiramiz.",
    r"$2$ ga bo'linadiganlar: $\left\lfloor 30/2 \right\rfloor=15$ ta.",
    r"$3$ ga bo'linadiganlar: $\left\lfloor 30/3 \right\rfloor=10$ ta.",
    r"Ikkalasiga ham bo'linadiganlar $6$ ga bo'linadi: "
    r"$\left\lfloor 30/6 \right\rfloor=5$ ta - ular ikki marta sanaldi.",
    r"$15+10-5=20$."], US, "-"),
 m(80, 4, "$1$ dan $200$ gacha nechta son $4$ ga yoki $6$ ga bo'linadi?",
   "$66$", "$67$", "$83$", "$50$", "B)~$67$",
   [r"$4$ ga: $\left\lfloor 200/4 \right\rfloor=50$ ta.",
    r"$6$ ga: $\left\lfloor 200/6 \right\rfloor=33$ ta.",
    r"Kesishma - ham $4$ ga, ham $6$ ga bo'linadiganlar, ya'ni "
    r"$\text{EKUK}(4,6)=12$ ga bo'linadiganlar.",
    r"$\left\lfloor 200/12 \right\rfloor=16$ ta.",
    r"$50+33-16=67$.",
    r"Diqqat: EKUK $24$ emas, $12$ - $4$ va $6$ o'zaro tub emas."], US, "-"),

 # ── 83: Oraliqdagi eng kichik karrali ──────────────────────────
 m(83, 3, "$200$ dan katta, $13$ ga bo'linadigan eng kichik sonni toping.",
   "$208$", "$205$", "$213$", "$195$", "A)~$208$",
   [r"$200$ ni $13$ ga bo'lamiz: $200:13=15$ qoldiq $5$.",
    r"Demak $13\cdot15=195$ - bu $200$ dan kichik, yaramaydi.",
    r"Keyingi karrali: $13\cdot16$.",
    r"$13\cdot16=208$.",
    r"$208>200$ va $13$ ga bo'linadi - eng kichigi shu."], US, "-"),
]

yol = Path(r"d:/soxb/testyangiloyiha/materials/qoshimcha/topic-171.json")
yol.parent.mkdir(parents=True, exist_ok=True)
yol.write_text(json.dumps({
    "topic_id": 171,
    "izoh": "Bazada yetishmagan misol turlari uchun to'ldiruvchi misollar.",
    "misollar": M,
}, ensure_ascii=False, indent=1), encoding="utf-8")
print("saqlandi:", len(M), "misol")
