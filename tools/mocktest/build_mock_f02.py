# -*- coding: utf-8 -*-
"""MS-F-02 «Zirva» — fizika, MURAKKAB daraja.

docs/mocktest/Mocktest-fizika.md §6: 1,3-slotlar `o'rta`, 2,2-slotlar va Y-2 `qiyin`,
O `qiyin`.  Tanlov: `select_fizika.py <urug'> murakkab`.
"""
import sqlite3, json, os, io, sys, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"d:\soxb\testyangiloyiha"
DB = os.path.join(ROOT, "data", "ai_ustoz.db")
SLUG = "ms-f-02-zirva"
NAME = "MS-F-02 «Zirva»"
DARAJA = "murakkab"
SANA = "2026-08-27"
OUTDIR = os.path.join(ROOT, "mocktestlar", "fizika", SLUG)

# 2-slot: manba tanlovi Y-2 bilan bir xil subtopikda (garmonik tebranish,
# 271) edi — massa markaziga oid savolga almashtirildi.
# 6-slot: bazadagi id=33673 da BESHTA variant (A-E) bor edi — rasmiy
# format aniq to'rttani talab qiladi (kalit ham 'E' kelardi).
Y1 = {1: 25391, 2: 35015, 3: 24332, 4: 31346, 5: 22874, 6: 23960, 7: 30492,
      8: 24003, 9: 41784, 10: 33162, 11: 30284, 12: 32631, 13: 24509,
      14: 31161, 15: 39879, 16: 24442, 17: 29088, 18: 25558, 19: 25713,
      20: 24431, 21: 36862, 22: 31777, 23: 31631, 24: 25049, 25: 34766,
      26: 25871, 27: 24946, 28: 25785, 29: 36734, 30: 24441, 31: 25369,
      32: 23939}

# ── Y-2: bitta mayatnikdan uchta kattalik (manba id=31100) ──
# Chetki vaziyatdan boshlangan: x=A·cos(ωt). t=0,5 s da A/2 yo'l bosilgan,
# ya'ni x=A/2 -> cos(0,5ω)=1/2 -> ω=2π/3 -> T=3 s, ν=1/3 Hz.
# 4,5 s = 1,5T -> yo'l = 1,5·4A = 6·12 = 72 sm.
Y2_SRC = 31100
Y2_INTRO = ("Chetki vaziyatdan tebranishni boshlagan matematik mayatnikning "
            "tebranish amplitudasi $12$ sm ga teng. Mayatnik ilk $0{,}5$ s "
            "da amplitudaning yarmini bosib o'tdi.")
# Har bir birlik IKKI marta uchraydi — javobni birlikdan taxmin qilib
# bo'lmasligi uchun (docs/mocktest/Mocktest-fizika.md §8).
Y2_POOL = ["$\\dfrac13$ Hz", "$\\dfrac23$ Hz", "$1{,}5$ s", "$3$ s",
           "$48$ sm", "$72$ sm"]
Y2 = {33: ("Tebranish davrini toping.", "D"),
      34: ("Tebranish chastotasini toping.", "A"),
      35: ("Mayatnik keyingi $4{,}5$ s da qancha yo'l bosadi?", "F")}
Y2_SOLUTION = (
    "Chetki vaziyatdan boshlangani uchun $x=A\\cos\\omega t$.\n\n"
    "$t=0{,}5$ s da amplitudaning yarmi bosilgan, ya'ni $x=\\dfrac{A}{2}$:\n\n"
    "$$\\cos(0{,}5\\,\\omega)=\\tfrac12\\ \\Rightarrow\\ "
    "0{,}5\\,\\omega=\\tfrac{\\pi}{3}\\ \\Rightarrow\\ "
    "\\omega=\\tfrac{2\\pi}{3}\\ \\text{rad/s}.$$\n\n"
    "Davr $T=\\dfrac{2\\pi}{\\omega}=3$ s, chastota "
    "$\\nu=\\dfrac1T=\\dfrac13$ Hz.\n\n"
    "$4{,}5$ s $=1{,}5\\,T$. Bir davrda mayatnik $4A$ yo'l bosadi, demak\n\n"
    "$$S=1{,}5\\cdot 4A=6A=6\\cdot 12=72\\ \\text{sm}.$$\n")

# ── O: bazadan (a/b bandlari tayyor), matni tuzatilgan ──
# [kirish, a-savol, b-savol, a-javob, b-javob]
OPEN_FIX = {
    36: ["Qiyalik burchagi $45^{\\circ}$ bo'lgan qiya tekislik "
         "etagidan jism yuqoriga qarab turtib yuborildi. Jism bilan "
         "tekislik orasidagi ishqalanish koeffitsiyenti "
         "$\\mu=0{,}8$, $g=10$ m/s$^{2}$.",
         "Jismning ko'tarilishidagi tezlanishi modulini "
         "(m/s$^{2}$) toping.",
         "Jismning tushish va ko'tarilish vaqtlari nisbatini toping.",
         "$9\\sqrt2\\approx12{,}73$ m/s$^{2}$", "$3$"],
    37: ["Kuzatish boshlangandan $0{,}5$ s o'tib, matematik mayatnikning "
         "kinetik energiyasi $3$ mJ dan $1$ mJ gacha kamaydi, potensial "
         "energiyasi esa $1$ mJ dan $3$ mJ gacha ortdi.",
         "Mayatnikning tebranish davrini (s) toping.",
         "Kuzatish boshlangandan $T/6$ vaqt o'tgach, potensial energiya "
         "qancha (mJ) bo'ladi?",
         "$6$ s", "$4$ mJ"],
    38: ["Suvli idishga ipga osilgan alyuminiy sharcha tushirildi. Idish "
         "rasmda ko'rsatilgandek gorizontal $a=7{,}5$ m/s$^{2}$ tezlanish "
         "bilan harakatlana boshladi. Sharcha hajmi $6$ dm$^{3}$. "
         "Suv zichligi $\\rho_{s}=1000$ kg/m$^{3}$, alyuminiyniki "
         "$\\rho_{a}=2700$ kg/m$^{3}$, $g=10$ m/s$^{2}$.",
         "Sharchaga ta'sir etayotgan Arximed kuchini (N) aniqlang.",
         "Ipning taranglik kuchini (N) toping.",
         "$75$ N", "$127{,}5$ N"],
    39: ["Massasi $2$ kg bo'lgan geliy gazining $127\\,^{\\circ}$C "
         "haroratdagi hajmi $4$ m$^{3}$ edi. Uning zichligi izobarik "
         "ravishda $1$ kg/m$^{3}$ gacha ortdi. Geliyning molyar massasi "
         "$M=4$ g/mol, $R=8{,}31$ J/(mol$\\cdot$K).",
         "Gazning oxirgi haroratini (K) toping.",
         "Gazga berilgan issiqlik miqdorini (J) toping.",
         "$200$ K", "$\\approx-2{,}08\\cdot10^{6}$ J"],
    40: ["Massalari teng bo'lgan $0\\,^{\\circ}$C temperaturali muz va "
         "$100\\,^{\\circ}$C temperaturali suv kalorimetrga solindi. "
         "Muzning erish solishtirma issiqligi $\\lambda=3{,}3\\cdot10^{5}$ "
         "J/kg, suvning solishtirma issiqlik sig'imi $c=4200$ "
         "J/(kg$\\cdot$K).",
         "Kalorimetrda qanday harorat ($^{\\circ}$C) qaror topadi? "
         "(javobni butun songacha yaxlitlang)",
         "Natijaviy harorat $50\\,^{\\circ}$C bo'lishi uchun suv massasini "
         "necha marta oshirish kerak?",
         "$11\\,^{\\circ}$C", "$\\approx2{,}57$ marta"],
    41: ["O'zgaruvchan elektr tarmog'iga aktiv, sig'im va induktiv "
         "qarshiliklar rasmda ko'rsatilgandek ulangan.",
         "Zanjirdagi tok kuchining effektiv qiymatini (A) toping.",
         "Zanjirda $5$ s da ajralgan issiqlik miqdorini (J) toping.",
         "$3\\sqrt2$ A", "$720$ J"],
    42: ["$2$ g suv tarkibidagi atomlarning barcha elektronlari yulib "
         "olindi va $10$ km masofaga uzoqlashtirildi. Suvning molyar "
         "massasi $M=18$ g/mol, $N_{A}=6{,}02\\cdot10^{23}$ 1/mol, "
         "$e=1{,}6\\cdot10^{-19}$ C, $k=9\\cdot10^{9}$ N$\\cdot$m$^{2}$/C$^{2}$.",
         "Yulib olingan elektronlar sonini toping.",
         "Elektronlar va yadrolar orasidagi tortishish kuchini (N) toping.",
         "$\\approx6{,}69\\cdot10^{23}$ ta", "$\\approx1{,}03\\cdot10^{12}$ N"],
    43: ["Ikkita manbadan bir xil $500$ MHz chastotali elektromagnit "
         "to'lqin nurlatildi va ular uchrashib, interferensiya kuzatildi. "
         "Uchrashish nuqtasida to'lqinlarning yo'llar farqi $10$ sm. "
         "Ikkinchi to'lqinning amplitudasi birinchisidan $2$ marta katta "
         "bo'lib, uning intensivligi $8$ mkW/m$^{2}$ ga teng. "
         "$c=3\\cdot10^{8}$ m/s.",
         "Birinchi to'lqinning intensivligini (mkW/m$^{2}$) aniqlang.",
         "To'lqinlar qo'shilishidagi natijaviy intensivlikni "
         "(mkW/m$^{2}$) aniqlang.",
         "$2$ mkW/m$^{2}$", "$14$ mkW/m$^{2}$"],
    44: ["Zarrachaning kinetik energiyasi tinchlikdagi energiyasidan $4$ "
         "marta katta. Yorug'lik tezligi $c=3\\cdot10^{5}$ km/s.",
         "Zarrachaning tezligini (km/s) aniqlang.",
         "Uning harakatdagi zichligining tinchlikdagi zichligiga nisbatini "
         "aniqlang.",
         "$\\approx2{,}94\\cdot10^{5}$ km/s", "$25$"],
    45: ["Birinchi preparatning aktivligi $A=8\\cdot10^{5}$ Bk, "
         "ikkinchisiniki $A/2$ ga teng. Yadrolar soni ikkinchi "
         "preparatda $3$ marta ko'p. "
         "Birinchi preparatning yarim yemirilish davri $2$ soat.",
         "Ikkinchi preparatning yarim yemirilish davrini (soat) toping.",
         "Ikkinchi preparatning $24$ soatdan keyingi aktivligini "
         "(Bk) toping.",
         "$12$ soat", "$10^{5}$ Bk"],
}
# 36-slot: eski id=24401 6-slot bilan bir xil subtopikda (253) edi.
# id=24031 — qiya tekislik + ishqalanish, ikkala band ham sonli javob.
O = {n: v for n, v in
     {36: 24031, 37: 24144, 38: 24317, 39: 32319, 40: 32738, 41: 24150,
      42: 37447, 43: 37263, 44: 24991, 45: 36169}.items()}

# Javob taqsimotini muvozanatlash. BITTA manba: .tex quruvchisi
# ham, markdown quruvchisi ham shu yerdan o'qiydi (F13).
PERM = {2: ("A", "B"), 3: ("B", "A"), 5: ("D", "B"),
        6: ("D", "C"), 8: ("A", "B"), 16: ("A", "B"),
        31: ("B", "A")}

STEM_FIX = {
    # ── BLOKERLAR ──
    # 13: yonish solishtirma issiqligi butunlay tushib qolgan edi
    #     («ker sin o J q M kg =»), savol yechilmasdi.
    13: "Minutiga $4$ g kerosin sarflaydigan isitgichda harorati "
        "$31\\,^{\\circ}$C bo'lgan $2$ l suv qancha vaqtdan (min) so'ng "
        "qaynaydi? Qurilmaning FIK $25\\%$, kerosinning yonish solishtirma "
        "issiqligi $q=4{,}6\\cdot10^{7}$ J/kg, suvning solishtirma issiqlik "
        "sig'imi $c=4200$ J/(kg$\\cdot$K).",
    # 14: haroratlar «270C» va «90C» deb bosilgan edi (27 va 9 daraja),
    #     bosilgan sonlar bilan hech bir variant chiqmasdi.
    14: "Ingichka rezinadan qilingan shar ko'lga $65{,}2$ m chuqurlikka "
        "botirildi. Uning radiusi necha marta kichrayadi? Suv sirtida "
        "harorat $27\\,^{\\circ}$C, berilgan chuqurlikda esa "
        "$9\\,^{\\circ}$C. Suv sirtidagi bosim $100$ kPa, suvning zichligi "
        "$1000$ kg/m$^{3}$, $g=10$ m/s$^{2}$.",
    # 22: jumla yarim uzilgan edi — «umumiy» dan keyin hech narsa yo'q.
    22: "Zanjirning $K$ va $L$ nuqtalari orasidagi umumiy qarshilikni "
        "($\\Omega$) toping.",
    # 31: qizil chegara «(m)» da so'ralgan, javob esa 800 -> nm.
    #     Yorug'lik tezligi ham berilmagan edi.
    31: "Metall sirtiga $0{,}75\\cdot10^{15}$ Hz chastotali fotonlar oqimi "
        "tushmoqda. Fotonlarning chastotasi $2$ marta ortganda tormozlovchi "
        "kuchlanish $3$ marta ortgan bo'lsa, metall uchun qizil chegarani "
        "(nm) toping. $c=3\\cdot10^{8}$ m/s.",
    # 11: bazada imlo xatosi — «o'zarganini» (bir harf tushib qolgan).
    11: "Bir atomli ideal gaz ichki energiyasining bosimga bog'lanish "
        "grafigidan foydalangan holda, ideal gaz hajmi necha litrga "
        "o'zgarganini aniqlang? $U_{0}=600$ J, $P_{0}=10^{5}$ Pa.",
    # 7: javob (5 kg) faqat g=10 da chiqadi; g=9,8 da 5,07 bo'ladi.
    #    Boshqa topshiriqlarda doimiylar aniq berilgan (§10.1 B).
    7: "Massasi $1{,}5$ kg bo'lgan sharcha va $M$ massali brusok "
       "rasmdagidek ipning uchlariga biriktirilgan. Sharcha gorizontal "
       "tekislikda $2$ m/s tezlik bilan aylanganda, brusok tinch "
       "turishi uchun uning massasi eng kamida qanday (kg) bo'lishi "
       "kerak? Brusok va tekislik orasidagi ishqalanish koeffitsiyenti "
       "$\\mu=0{,}5$, sharcha aylanasining radiusi $R=30$ sm, "
       "$g=10$ m/s$^{2}$.",
    # 16: shartda $E_{1}$, $E_{2}$; chizmada esa $\mathcal{E}_1$,
    #     $\mathcal{E}_2$ — bir kattalik ikki xil belgi bilan.
    #     Chizma bazadan olinadi, shuning uchun SHART unga moslashadi.
    16: "Quyida yig'ilgan elektr zanjir sxemasi berilgan. Kattaliklar: "
        "$R_{1}=6$ Ω, $R_{2}=3$ Ω, $R_{3}=7$ Ω, $r_{1}=2$ Ω, "
        "$r_{2}=1$ Ω, $\\mathcal{E}_{1}=36$ V, "
        "$\\mathcal{E}_{2}=12$ V. Ampermetr va voltmetr ideal. "
        "Ampermetr ko'rsatkichi (A) topilsin.",
    # ── JIDDIY ──
    # 12: «470 mN m» (bo'luvchi chiziqsiz), «kg/m3» (daraja yo'q),
    #     «botirilgan.Kapillyardagi» (nuqtadan keyin probel yo'q).
    12: "Diametri $1$ mm bo'lgan ho'llamaydigan shisha kapillyar nay "
        "simobga botirildi. Kapillyardagi simob sathi idishdagi simob "
        "sathidan qanday farq qiladi (mm)? $\\sigma=470$ mN/m, "
        "$\\rho=13600$ kg/m$^{3}$, $g=10$ m/s$^{2}$.",
    # 23: «37O» (daraja o'rniga bosh O harfi), «jisnli» -> «jinsli»,
    #     maydonning YO'NALISHI ko'rsatilmagan edi (kalit faqat
    #     gorizontal maydonda to'g'ri chiqadi).
    # Qalinlik MARKDOWN sintaksisida yozilsin: `.tex` quruvchisi uni
    # `\textbf{}` ga aylantiradi, markdown esa o'zicha ko'rsatadi.
    # `\textbf{}` to'g'ridan-to'g'ri yozilsa, `.md` da xom LaTeX chiqadi.
    23: "Bir jinsli **gorizontal** elektr maydonda gorizontga og'ish "
        "burchagi $37^{\\circ}$ bo'lgan qiya tekislik joylashgan. Uning "
        "ustiga $+q$ zaryadli, $m$ massali sharcha qo'yilgan. Ishqalanish "
        "bo'lmasa va sharcha muvozanatda tursa, maydon kuchlanganligi $E$ "
        "ni aniqlang. ($\\sin37^{\\circ}=0{,}6$, $\\cos37^{\\circ}=0{,}8$)",
    # 27: «monoxramatik» -> «monoxromatik», «to'lkin» -> «to'lqin»,
    #     so'roq belgisi yo'q edi.
    27: "Suv bilan to'ldirilgan shaffof devorli idishga difraksion panjara "
        "joylashtirilgan bo'lib, unga idishning yon devoridan perpendikulyar "
        "ravishda monoxromatik yorug'lik nurlari tushmoqda. Agar idishdagi "
        "suv sindirish ko'rsatkichi suvnikidan yuqori bo'lgan boshqa "
        "suyuqlikka almashtirilsa, difraksion panjaraga tushayotgan "
        "yorug'likning to'lqin uzunligi ($\\lambda$) va ikkinchi tartibli "
        "maksimumning ko'rinish burchagi ($\\alpha$) qanday o'zgaradi?",
    # 26: shartda $F_{1}/F_{2}$, chizmada esa $f_{1}$, $f_{2}$ —
    #     bir hujjatda ikki xil belgi. Chizma bazadan olinadi,
    #     shuning uchun SHART unga moslashtirildi.
    26: "Linzadan o'tgan nurlardan foydalanib chizmadagi "
        "$f_{1}$ va $f_{2}$ fokus masofalarining "
        "$f_{1}/f_{2}$ nisbatini toping.",
    # 2: massa birligi «gr» deb yozilgan edi (5 marta) — o'zbekchada «g».
    2: "Uzunligi $1{,}2$ m bo'lgan vaznsiz novga $m_{1}=100$ g, "
       "$m_{2}=200$ g, $m_{3}=300$ g, $m_{4}=400$ g, $m_{5}=500$ g bo'lgan "
       "sharlar rasmdagidek mahkamlangan. Sharlar markazlari orasidagi "
       "masofa bir xil bo'lsa, sistemaning massa markazi $100$ g massali "
       "shardan qanday masofada (sm) joylashgan?",
    # 9: «sur'ati» (tezlik) -> «surati» (lahzali tasvir) — ma'no chalkashadi.
    9: "Chizmada ko'ndalang to'lqinning surati berilgan. To'lqin $20$ m/s "
       "tezlik bilan tarqalsa, uning chastotasini (Hz) toping.",
    # 15: «m$m^{-3}$» — «m» matematik muhitdan tashqarida qolgan edi.
    15: "Molekulalarining o'rtacha kvadratik tezligi $1$ km/s, massasi "
        "$3\\cdot10^{-27}$ kg, konsentratsiyasi $10^{11}$ mm$^{-3}$ bo'lgan "
        "ideal gaz idish devoriga qanday bosim ko'rsatadi (Pa)?",
}

OPT_FIX = {
    # 6: kasrlar matn sifatida terilgan edi — «(3)/(4)mg».
    #    Qiymatlar bazadagidek, faqat terish o'zgardi (kalit D = 8mg/9).
    6: {"A": "$\\dfrac{3}{4}mg$", "B": "$\\dfrac{5}{3}mg$",
        "C": "$\\dfrac{3}{5}mg$", "D": "$\\dfrac{8}{9}mg$"},
    # 30: bazada minus tire (–) bilan yozilgan, matematik minus emas.
    30: {"A": "$81$", "B": "$-81$", "C": "$40{,}5$", "D": "$-40{,}5$"},
}

SOL_FIX = {
    # Yechim tanasi bir qatordan iborat edi — hisob ko'rsatilmagan.
    5: "Yo'lning to'liq uzunligini $S$ deb olamiz. Poyezd birinchi "
       "$\\dfrac{S}{3}$ ni $v$ tezlik bilan, qolgan "
       "$\\dfrac{2S}{3}$ ni $2v$ tezlik bilan o'tadi:\n\n"
       "$$t=\\frac{S/3}{v}+\\frac{2S/3}{2v}"
       "=\\frac{S}{3v}+\\frac{S}{3v}=\\frac{2S}{3v}.$$\n\n"
       "O'rtacha tezlik yo'llar bo'yicha emas, TO'LIQ yo'lning "
       "TO'LIQ vaqtga nisbati sifatida topiladi:\n\n"
       "$$v_{\\text{o'r}}=\\frac{S}{t}"
       "=\\frac{S}{\\dfrac{2S}{3v}}=\\frac{3v}{2}=1{,}5v.$$\n",
    # Bazadagi yechim sxema topologiyasini noto'g'ri tavsiflardi
    # («diod IKKITA R ni qisqartiradi»). Aslida o'rta sim faqat
    # birinchi va ikkinchi shoxni birlashtiradi.
    18: "Diodlar to'g'ri yo'nalishda qarshiliksiz, teskari "
        "yo'nalishda esa zanjirni UZADI.\n\n"
        "O'rta gorizontal sim birinchi va ikkinchi shoxning "
        "o'rta nuqtalarini birlashtiradi — ularni bitta $M$ "
        "tuguni deb qaraymiz.\n\n"
        "**3-shox:** ketma-ket $R$ va TESKARI diod. Diod "
        "bekitadi va bu shox umuman tok o'tkazmaydi — uni "
        "chiqarib tashlaymiz.\n\n"
        "**Manba ($+$) bilan $M$ orasida** ikkita yo'l bor: "
        "birinchi shoxdagi O'TKAZUVCHI diod ($0$ Ω) va "
        "ikkinchi shoxdagi $R$. Ular PARALLEL, shuning uchun\n\n"
        "$$R_{+M}=\\frac{0\\cdot R}{0+R}=0.$$\n\n"
        "**$M$ bilan manba ($-$) orasida** esa faqat bitta yo'l "
        "qolgan: birinchi shoxning pastki $R$ i (ikkinchi "
        "shoxdagi teskari diod bekitadi).\n\n"
        "$$R_{\\text{um}}=R_{+M}+R=0+R=R.$$\n",
    # Chizmadan to'lqin uzunligini O'QISH qadami tushib qolgan edi.
    9: "Chizmadagi ko'ndalang to'lqin suratidan to'lqin uzunligi "
       "o'qiladi: qo'shni ikki cho'qqi orasidagi masofa "
       "$\\lambda=4$ m.\n\n"
       "To'lqinning tarqalish tezligi $v=20$ m/s bo'lgani uchun\n\n"
       "$$f=\\frac{v}{\\lambda}=\\frac{20}{4}=5\\ \\text{Hz}.$$\n",
    # «10-savoldagidek» havolasi ESKIRGAN: 10-topshiriq devorlar
    # orasidagi elastik to'qnashuv haqida, magnit maydonga aloqasi yo'q.
    25: "Magnit maydonda zaryadli zarra aylana bo'ylab harakatlanadi va "
        "Lorens kuchi markazga intilma kuch vazifasini bajaradi:\n\n"
        "$$qvB=\\frac{mv^{2}}{r}\\ \\Rightarrow\\ r=\\frac{mv}{qB}"
        "\\ \\Rightarrow\\ mv=qBr.$$\n\n"
        "Kinetik energiya\n\n"
        "$$E=\\frac{mv^{2}}{2}=\\frac{(mv)\\,v}{2}=\\frac{qBrv}{2}"
        "=\\frac{F\\,r}{2},$$\n\n"
        "chunki $F=qvB$.\n\n"
        "Shart bo'yicha $E_{1}=E_{2}$, demak "
        "$F_{1}r_{1}=F_{2}r_{2}$ va\n\n"
        "$$\\frac{F_{1}}{F_{2}}=\\frac{r_{2}}{r_{1}}=\\frac{3r}{2r}"
        "=\\frac{3}{2}.$$\n",
    # Shart sonli qilingach (A = 8*10^5 Bk), bazadagi yechim hamon
    # "A/8" da to'xtardi — javob satri esa 10^5 Bk. Darvoza buni
    # "javob yechimda topilmadi" deb ushladi.
    45: "Aktivlik yemirilish doimiysi va yadrolar soniga bog'liq:\n\n"
        "$$A=\\lambda N=\\frac{\\ln 2\\cdot N}{T}.$$\n\n"
        "Berilgan: $A_{1}=A=8\\cdot10^{5}$ Bk, $A_{2}=A/2$, "
        "$N_{2}=3N_{1}$, $T_{1}=2$ soat.\n\n"
        "**a)** Ikki preparat uchun nisbatni olamiz:\n\n"
        "$$\\frac{A_{2}}{A_{1}}=\\frac{N_{2}}{N_{1}}\\cdot"
        "\\frac{T_{1}}{T_{2}}\\ \\Rightarrow\\ "
        "\\frac12=3\\cdot\\frac{2}{T_{2}}=\\frac{6}{T_{2}}"
        "\\ \\Rightarrow\\ T_{2}=12\\ \\text{soat}.$$\n\n"
        "**b)** $24$ soat ikkinchi preparat uchun $24/12=2$ ta yarim "
        "yemirilish davri:\n\n"
        "$$A_{2}(24)=\\frac{A}{2}\\cdot 2^{-2}=\\frac{A}{8}"
        "=\\frac{8\\cdot10^{5}}{8}=10^{5}\\ \\text{Bk}.$$\n",
    # Bazadagi izoh jumla o'rtasida uzilib qolgan va eng muhimi —
    # ishqalanish koeffitsiyentini grafikdan O'QISH usulini TESKARI
    # ko'rsatgan. Chizmada F_ish gorizontal, N vertikal o'qda, demak
    # mu = F/N koordinata boshiga tutashtiruvchi kesma qiyaligining
    # TESKARISI. Eski izohga amal qilgan o'quvchi tik chiziqni katta
    # mu deb olib, noto'g'ri variantni tanlardi.
    1: "Chizmada gorizontal o'qda ishqalanish kuchi $F_{ish}$, "
       "vertikal o'qda normal bosim kuchi $N$ berilgan.\n\n"
       "$$\\mu=\\frac{F_{ish}}{N}.$$\n\n"
       "Demak nuqtaning koordinata boshi bilan tutashtiruvchi "
       "kesmasi qanchalik TIK bo'lsa, $N$ shunchalik katta va "
       "$\\mu$ shunchalik KICHIK bo'ladi — ya'ni $\\mu$ qiyalikning "
       "teskarisiga teng.\n\n"
       "$1$ va $3$-nuqtalar bitta tik chiziqda yotadi: "
       "$\\mu_{1}=\\mu_{3}=\\dfrac{2}{3}$.\n\n"
       "$2$-nuqta yotiqroq chiziqda: $\\mu_{2}=\\dfrac{4}{3}$.\n\n"
       "Demak $\\mu_{2}>\\mu_{1}=\\mu_{3}$.\n",
}

MAVZU_FIX = {}

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=4 ORDER BY slot_no")}

CROPPED = set()          # .tex da TikZ ishlatiladi, qirqish yo'q


def q(qid):
    return c.execute("""SELECT q.*, t.name_uz_lat AS topic, st.name AS subtopic
                        FROM question_bank_v2 q
                        LEFT JOIN topics t ON t.id=q.topic_id
                        LEFT JOIN subtopics st ON st.id=q.subtopic_id
                        WHERE q.id=?""", (qid,)).fetchone()


def strip_macro(t, name):
    out, i, tag = [], 0, "\\" + name + "{"
    while True:
        j = t.find(tag, i)
        if j < 0:
            out.append(t[i:])
            break
        out.append(t[i:j])
        k, depth = j + len(tag), 1
        while k < len(t) and depth:
            if t[k] == "{":
                depth += 1
            elif t[k] == "}":
                depth -= 1
            k += 1
        i = k
    return "".join(out)


def clean(t):
    if not t:
        return ""
    t = strip_macro(t, "shakl")
    NCMD = ("noindent|newline|newpage|nonumber|newcommand|nolimits|nabla|"
            "natural|negthinspace|neq|not|nu|ne")
    S = "\x00"
    t = re.sub(r"\\(" + NCMD + r")\b", lambda m: S + m.group(1) + S, t)
    t = t.replace("\\n", "\n")
    t = re.sub(S + r"(\w+)" + S, r"\\\1", t)
    t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{center\}.*?\\end\{center\}", " ", t, flags=re.S)
    t = re.sub(r"\\par\b|\\medskip\b|\\noindent\b", " ", t)
    t = re.sub(r"\\(quad|qquad)\b", " ", t)
    return re.sub(r"\s{2,}", " ", t).strip()


def tipografiya(t):
    t = t.replace("\u2019", "'").replace("\u2018", "'")
    return re.sub(r"\$([a-zA-Z]{1,3})\^\{(\d)\}\$", r"\1$^{\2}$", t)


def stem_mcq(row, slot):
    if slot in STEM_FIX:
        return tipografiya(STEM_FIX[slot])
    t = row["latex_body"]
    i = t.find("\\begin{tabular}")
    if i > 0:
        t = t[:i]
    return tipografiya(clean(t))


def opts_of(row, slot):
    o = json.loads(row["options_json"])
    for k, v in OPT_FIX.get(slot, {}).items():
        o[k] = v
    return o


def split_open(row, slot):
    return tuple(OPEN_FIX[slot])


def sol_of(row, slot):
    if slot in SOL_FIX:
        return SOL_FIX[slot]
    return clean(row["answer_explanation"]) or "(yechim bazada yo'q)"


def mavzu_of(row, slot):
    if slot in MAVZU_FIX:
        return MAVZU_FIX[slot]
    return f"{row['topic']} / {row['subtopic']}"


if __name__ == "__main__":
    ids = [Y1[n] for n in range(1, 33)] + [O[n] for n in range(36, 46)]
    ids.append(Y2_SRC)
    sub = [q(i)["subtopic_id"] for i in ids]
    s = [x for x in sub if x]
    tot = 10 * 1.3 + 22 * 2.2 + 3 * 2.2 + 10 * 3.2
    print("=" * 60)
    print(f"MS-F-02 «Zirva» — {DARAJA}")
    print(f"  savollar         : {len(ids)}")
    print(f"  takroriy savol   : {len(ids) - len(set(ids))}")
    print(f"  takroriy subtopik: {len(s) - len(set(s))}")
    print(f"  jami ball        : {tot:.1f}")
    print("=" * 60)
