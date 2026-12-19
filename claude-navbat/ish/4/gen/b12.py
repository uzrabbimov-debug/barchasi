# -*- coding: utf-8 -*-
"""12-bo‘lim. ELEKTROMAGNIT HODISALAR — audit, takomillashtirish va chizmalar (rangli uslub)."""
from k import *

B = Bolim(12)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------------ rangli uslub (TEST_SPEC «RANGLI USLUB»)
KR, VK, AY, TK, BM, EF, ICH = "#D64545", "#1F6FD1", "#1E9E5A", "#D99B1F", "#7A4DD8", "#0E8C8C", "#E8ECF8"
RANG = {"F": KR, "v": VK, "a": AY, "I": TK, "B": BM, "E": EF, "S": S}
DEFS = "<defs>" + "".join(
    f"<marker id='m{k}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' orient='auto-start-reverse'>"
    f"<path d='M0 0 L10 5 L0 10 z' fill='{r}'/></marker>" for k, r in RANG.items()) + "</defs>"


def SV(w, h, *q):
    return svg(w, h, DEFS, *q)


def AR(x1, y1, x2, y2, k="v", matn=None, dx=0, dy=-8, anc="middle", w=2.2, dash=None):
    r = RANG[k]
    s = (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{r}' stroke-width='{w}' marker-end='url(#m{k})'"
         + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=r)
    return s


def sim(x, y, chiq=True, r=12):
    """Kesimi ko‘rinayotgan sim: • — tok bizga qarab, × — tok bizdan uzoqlashadi."""
    s = C(x, y, r, rang=S, fill="#fff")
    return s + (C(x, y, 3.5, rang=TK, fill=TK, w=0) if chiq else maydon_x(x, y, r=8, rang=TK))


def xm(x0, y0, nx, ny, q=40):
    return tor(x0, y0, nx, ny, q, lambda x, y: maydon_x(x, y, r=6, rang=BM))


def nm(x0, y0, nx, ny, q=40):
    return tor(x0, y0, nx, ny, q, lambda x, y: maydon_n(x, y, rang=BM))


def gal(x1, x2, y, ry=36, n=12, rang=S):
    """Yon tomondan ko‘rinayotgan g‘altak o‘ramlari (ellipslar)."""
    d = (x2 - x1) / (n - 1)
    return "".join(f"<ellipse cx='{x1 + i * d:g}' cy='{y:g}' rx='6' ry='{ry}' stroke='{rang}' stroke-width='1.8' fill='none'/>"
                   for i in range(n))


def Bstr(x1, y1, x2, y2, matn=None, **kw):
    return AR(x1, y1, x2, y2, "B", matn, **kw)


# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 4, "fzi_104", ["K1", "K3", "K8"], asl_daraja=3,
      integ="Toklar maydonining superpozitsiyasi + parma qoidasi",
      sabab="Asl savol (bir yo‘nalishli toklar, nol nuqta oraliqda) bitta proporsiyadan iborat, 3-daraja. Toklar qarama-qarshi qilindi: nol nuqta simlar orasida emas, tashqarida — kuchsiz tok tomonida ekanini o‘quvchi yo‘nalishlardan o‘zi topishi kerak.",
      fizik="Asl javob (3,33 sm) to‘g‘ri edi; asl D (10 sm) asoslanmagan edi. Yangi modelda oraliqda maydonlar qo‘shiladi, kuchli tok tomonida esa kuchli tok yaqin — nol faqat kuchsiz tok tashqarisida.",
      mat="Yangi javob 10 sm: 10/x = 20/(x + 10). Ikkinchi usul — x = d/(I₂/I₁ − 1).",
      savol=("Bir-biridan 10 sm masofada joylashgan ikki uzun parallel simdan qarama-qarshi yo‘nalishda 10 A va 20 A tok "
             "o‘tmoqda. Simlar yotgan tekislikda magnit induksiya nolga teng bo‘lgan nuqta 10 A li simdan qanday masofada?"),
      ifoda="10*10/(20-10)", birlik="sm",
      xatolar=[("10*10/(10+20)", "toklarni bir yo‘nalishda deb, nolinchi nuqtani simlar orasidan izlash"),
               ("20*10/(20-10)", "masofani 10 A li simdan emas, 20 A li simdan o‘lchash"),
               ("10/2", "nuqtani simlar o‘rtasida deb olish — bu faqat teng toklar bir yo‘nalishda bo‘lganda to‘g‘ri")],
      t2="10/(20/10-1)",
      y=Y("d = 10 sm, I₁ = 10 A, I₂ = 20 A; toklar qarama-qarshi yo‘nalishda.",
          "B = 0 bo‘lgan nuqtaning 10 A li simdan masofasi x.",
          "To‘g‘ri tok maydoni B = μ₀I/(2πr), yo‘nalishi parma qoidasi bilan aniqlanadi. Qarama-qarshi toklar orasida ikkala maydon bir tomonga yo‘nalib qo‘shiladi, simlardan tashqarida esa qarama-qarshi yo‘naladi. Modullar teng bo‘lishi uchun nuqta kuchsiz tokka yaqin bo‘lishi kerak — demak, 10 A li sim tashqarisida.",
          "μ₀I₁/(2πx) = μ₀I₂/(2π(x + d)).",
          "10/x = 20/(x + 10) ⇒ 10x + 100 = 20x ⇒ x = 10 sm. Nuqta 10 A li simdan 10 sm, 20 A li simdan 20 sm uzoqda (tekshirish: 10/10 = 20/20).",
          "Nol nuqtani izlashdan oldin maydon yo‘nalishlarini sxemada belgilab chiqing: bir yo‘nalishli toklarda nol oraliqda, qarama-qarshi toklarda — tashqarida, kuchsiz tok tomonida."),
      rasm=ch(SV(480, 180,
                 nuqtali(30, 90, 450, 90), sim(190, 90, True), sim(290, 90, False),
                 T(190, 58, "I₁ = 10 A", rang=TK), T(290, 58, "I₂ = 20 A", rang=TK),
                 olcham(190, 135, 290, 135, "10 sm", d=(0, 22))), "1-rasm"))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 5, "fzi_104", ["K1", "K3", "K6", "K8"], asl_daraja=2,
      integ="Toklar maydoni + vektorlarni qo‘shish (geometriya)",
      sabab="Asl savol (o‘rta nuqta) — ikki teng qiymatni qo‘shish, 2-daraja. Nuqta teng tomonli uchburchak uchiga ko‘chirildi: endi maydonlar vektor sifatida qo‘shiladi va javob toklar yo‘nalishiga sezgir.",
      fizik="Asl javob (40 μT) to‘g‘ri edi; asl D (80 μT) asoslanmagan edi. Yangi model: har bir sim maydoni radiusga perpendikulyar, ikkala vektor 10 μT dan, ular orasidagi burchak 120°.",
      mat="Yangi javob 10 μT koordinatalar orqali hisoblandi: B_x tashkil etuvchilar yo‘qoladi, B_y = 2·10·sin 30° = 10 μT.",
      savol=("Bir-biridan 10 sm masofadagi ikki uzun parallel simdan qarama-qarshi yo‘nalishda 5 A dan tok o‘tmoqda. "
             "Ikkala simdan 10 sm uzoqlikda joylashgan P nuqtadagi magnit induksiyani toping. μ₀ = 4π·10⁻⁷ H/m."),
      ifoda="2*(2e-7*5/0.1)*sin(radians(30))*1e6", birlik="μT",
      xatolar=[("0", "nuqta simlardan teng uzoqlikda va toklar qarama-qarshi bo‘lgani uchun maydonlar yo‘qoladi deb o‘ylash"),
               ("2*(2e-7*5/0.1)*cos(radians(30))*1e6", "toklarni bir yo‘nalishda deb vektorlarni qo‘shish"),
               ("2*2e-7*5/0.1*1e6", "induksiyalarni skalyar qo‘shish")],
      t2="hypot(10*cos(radians(30))-10*cos(radians(30)), 10*sin(radians(30))+10*sin(radians(30)))",
      y=Y("d = 10 sm, I = 5 A (qarama-qarshi), P nuqta har bir simdan r = 10 sm uzoqda (teng tomonli uchburchak uchi).",
          "P nuqtadagi natijaviy induksiya B.",
          "Har bir sim P nuqtada B₁ = μ₀I/(2πr) maydon hosil qiladi; vektor simdan P ga o‘tkazilgan radiusga perpendikulyar. Natija — ikki vektorning geometrik yig‘indisi.",
          "B₁ = B₂ = μ₀I/(2πr) = 2·10⁻⁷·I/r; B = 2B₁ sin 30° (qarama-qarshi toklar uchun).",
          "B₁ = 2·10⁻⁷·5/0,1 = 10 μT. Radiuslar gorizontga 60° va 120° qiya, maydonlar ularga tik. Qarama-qarshi toklarda gorizontal tashkil etuvchilar (10·cos 30°) bir-birini yo‘qotadi, vertikallari qo‘shiladi: B = 2·10·sin 30° = 10 μT.",
          "Vektorlar orasidagi burchak 120° bo‘lsa, ikki teng vektor yig‘indisi bitta vektorga teng. Toklar bir yo‘nalishda bo‘lganda burchak 60° bo‘lib, natija √3 marta katta (17,3 μT) chiqadi."),
      rasm=ch(SV(480, 250,
                 L(170, 200, 240, 79, w=1.3, dash="5 4", rang="#8A8FB0"), L(310, 200, 240, 79, w=1.3, dash="5 4", rang="#8A8FB0"),
                 sim(170, 200, True), sim(310, 200, False), nuqta(240, 79, "P", (0, -12)),
                 T(150, 238, "I = 5 A", rang=TK), T(330, 238, "I = 5 A", rang=TK),
                 T(186, 132, "10 sm", anc="end", fs=14), T(294, 132, "10 sm", anc="start", fs=14),
                 olcham(182, 200, 298, 200, "10 sm", d=(0, -10))), "1-rasm"))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 4, "fzi_104", ["K1", "K3", "K6"], asl_daraja=1,
      integ="Aylanma tok maydoni + to‘g‘ri tok maydoni (superpozitsiya)",
      sabab="Asl savol bitta formulaga son qo‘yish (1-daraja). Endi halqa uzun to‘g‘ri simning bir qismi: ikki xil tok elementining maydonini yo‘nalishi bilan qo‘shish kerak.",
      fizik="Asl javob (31,4 μT) to‘g‘ri edi. Yangi model: urinish nuqtasida halqadagi tok to‘g‘ri qismdagi tok bilan bir yo‘nalishda, shuning uchun markazda ikkala maydon bir tomonga yo‘naladi.",
      mat="Yangi javob 41,4 μT = (μ₀I/2R)(1 + 1/π); ikki usulda hisoblandi.",
      savol=("Uzun to‘g‘ri sim bir joyida radiusi 10 sm bo‘lgan bitta to‘liq halqa hosil qilib, so‘ng yana o‘sha to‘g‘ri chiziq "
             "bo‘ylab davom etadi; halqa va to‘g‘ri qism bir tekislikda, sim tutashgan joyda izolyatsiyalangan. Simdan 5 A tok "
             "o‘tmoqda. Halqa markazidagi magnit induksiyani toping. μ₀ = 4π·10⁻⁷ H/m."),
      ifoda="(4*pi*1e-7*5/(2*0.1) + 2e-7*5/0.1)*1e6", birlik="μT",
      xatolar=[("4*pi*1e-7*5/(2*0.1)*1e6", "faqat halqa maydonini olish, to‘g‘ri qism maydonini unutish"),
               ("(4*pi*1e-7*5/(2*0.1) - 2e-7*5/0.1)*1e6", "to‘g‘ri qism va halqa maydonlarini qarama-qarshi yo‘nalgan deb ayirish"),
               ("2e-7*5/0.1*1e6", "faqat to‘g‘ri sim maydonini olish (halqa formulasi o‘rniga to‘g‘ri tok formulasi)")],
      t2="(4*pi*1e-7*5/(2*0.1))*(1+1/pi)*1e6",
      y=Y("R = 10 sm, I = 5 A; halqa to‘g‘ri simga urinib turadi, hammasi bir tekislikda.",
          "Halqa markazidagi natijaviy induksiya B.",
          "Markazdagi maydon — halqa maydoni va markazdan R masofadagi uzun to‘g‘ri tok maydonining yig‘indisi. Urinish nuqtasida halqadagi tok to‘g‘ri qismdagi bilan bir yo‘nalishda, shuning uchun parma qoidasi ikkala maydonni ham bir tomonga (chizma tekisligidan bizga qarab) yo‘naltiradi.",
          "B_halqa = μ₀I/(2R); B_sim = μ₀I/(2πR); B = B_halqa + B_sim.",
          "B_halqa = 4π·10⁻⁷·5/0,2 ≈ 31,4 μT; B_sim = 2·10⁻⁷·5/0,1 = 10 μT. B = 41,4 μT.",
          "Murakkab shakldagi tok maydonini oddiy bo‘laklar (to‘g‘ri tok, halqa) maydonlariga ajratib, har birining yo‘nalishini alohida aniqlang."),
      rasm=ch(SV(480, 240,
                 L(30, 200, 450, 200), C(240, 120, 80, rang=S, fill="none"), nuqta(240, 120, "O", (-14, 18)),
                 L(240, 120, 297, 63, w=1.3), T(282, 104, "R", fs=14, anc="start"),
                 AR(60, 218, 140, 218, "I", "I = 5 A", dy=-24, dx=-40),
                 AR(250, 40, 230, 40, "I"), AR(380, 218, 430, 218, "I")), "1-rasm"))

# ------------------------------------------------------------------ 4 — murakkablashtirildi
_N = "(0.5/0.5e-3)"
_Rsim = f"(1.7e-8*{_N}*pi*0.04/(pi*0.25e-3**2))"
B.asl(4, "murakkablashtirildi", 5, "fzi_104", ["K3", "K6", "K2", "K8"], asl_daraja=1,
      integ="Solenoid maydoni + o‘tkazgich qarshiligi + Om qonuni (11-bo‘lim)",
      sabab="Asl savol (B = μ₀NI/l ga son qo‘yish) 1-daraja; asl A (0,4 mT) asoslanmagan edi. Endi o‘ramlar soni ham, tok ham sim o‘lchamlaridan topiladi — solenoid real qurilma sifatida modellashtiriladi.",
      fizik="Asl javob (2,51 mT) to‘g‘ri edi. Yangi model: bir qatlam zich o‘ramda N = l/d; sim uzunligi NπD; qarshilik ρL/S_sim; tok U/R.",
      mat="Yangi javob 2,77 mT; ikkinchi usul — umumiy formula B = μ₀Ud²/(4ρlD).",
      savol=("Uzunligi 50 sm, diametri 4 sm bo‘lgan karkasga diametri 0,5 mm bo‘lgan mis sim bir qatlam qilib zich o‘ralgan. "
             "Sim uchlariga 12 V kuchlanish berildi. Misning solishtirma qarshiligi 1,7·10⁻⁸ Ω·m. Solenoid ichidagi magnit "
             "induksiyani toping. μ₀ = 4π·10⁻⁷ H/m."),
      ifoda=f"4*pi*1e-7*(1/0.5e-3)*12/{_Rsim}*1e3", birlik="mT",
      xatolar=[(f"4*pi*1e-7*(1/0.5e-3)*12/{_Rsim}*1e3/2", "bir o‘ram uzunligini πD o‘rniga 2πD deb olish (qarshilik 2 marta ortadi)"),
               (f"4*pi*1e-7*(1/0.5e-3)*12/{_Rsim}*1e3*4", "sim kesimini πd²/4 o‘rniga πd² deb olish"),
               (f"4*pi*1e-7*{_N}*12/{_Rsim}/0.04*1e3", "solenoidni N ta alohida halqa deb, B = Nμ₀I/(2R) formulasini qo‘llash")],
      t2="4*pi*1e-7*12*(0.5e-3)**2/(4*1.7e-8*0.5*0.04)*1e3",
      y=Y("l = 0,5 m, D = 0,04 m, sim diametri d = 0,5·10⁻³ m, U = 12 V, ρ = 1,7·10⁻⁸ Ω·m.",
          "Solenoid ichidagi induksiya B.",
          "Uzun solenoid ichida maydon bir jinsli: B = μ₀nI, n = N/l. Bir qatlam zich o‘ramda qo‘shni o‘ramlar markazlari orasidagi masofa sim diametriga teng. Tok sim qarshiligi bilan cheklanadi (Om qonuni).",
          "N = l/d; L_sim = NπD; R = ρL_sim/(πd²/4); I = U/R; B = μ₀(N/l)I.",
          "N = 0,5/0,0005 = 1 000; L_sim = 1 000·π·0,04 ≈ 125,7 m; S_sim = π·(0,25·10⁻³)² ≈ 1,96·10⁻⁷ m²; R ≈ 1,7·10⁻⁸·125,7/1,96·10⁻⁷ ≈ 10,9 Ω; I ≈ 1,10 A. B = 4π·10⁻⁷·2 000·1,10 ≈ 2,77·10⁻³ T = 2,77 mT.",
          "Umumiy ko‘rinishda B = μ₀Ud²/(4ρlD): ingichka sim bilan o‘ralganda o‘ramlar ko‘payadi-yu, tok kamayadi — natijada maydon d² ga proporsional kamayadi. Bunday tahlil formulani qurilma bilan bog‘lashni o‘rgatadi."),
      rasm=ch(SV(480, 255,
                 gal(90, 390, 95, ry=34, n=16), L(90, 129, 90, 190), L(390, 129, 390, 190),
                 manba(90, 190, 390, 190, "U = 12 V", d=(0, 22)),
                 olcham(90, 40, 390, 40, "l = 50 sm"), olcham(420, 61, 420, 129, "D", d=(14, 4)),
                 T(240, 243, "karkas diametri D = 4 sm, sim diametri d = 0,5 mm", fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 4, "fzi_105", ["K1", "K3", "K7"], asl_daraja=1,
      integ="Amper kuchi + vektorlarni qo‘shish (simmetriya)",
      sabab="Asl savol F = BIl sin α ga son qo‘yish (1-daraja); asl A (0,1 N) asoslanmagan edi. Yarim halqa shaklidagi o‘tkazgich olinsa, o‘quvchi kuchlarni vektor qo‘shib, natija vatarga ta’sir etuvchi kuchga tengligini ko‘rishi kerak.",
      fizik="Asl javob (0,2 N) to‘g‘ri edi. Yangi model: bir jinsli maydonda egri o‘tkazgichga ta’sir etuvchi natijaviy kuch uning uchlarini tutashtiruvchi to‘g‘ri kesmaga ta’sir etuvchi kuchga teng.",
      mat="Yangi javob 0,4 N; ikkinchi usul — elementar kuchlarning simmetriya o‘qiga proyeksiyalari yig‘indisi BIR(cos 0 − cos π).",
      savol=("Radiusi 25 sm bo‘lgan yarim halqa shaklidagi o‘tkazgich induksiyasi 0,2 T bo‘lgan bir jinsli magnit maydonda "
             "joylashgan; induksiya halqa tekisligiga perpendikulyar. O‘tkazgichdan 4 A tok o‘tmoqda (ulovchi simlar maydondan "
             "tashqarida). Yarim halqaga ta’sir etuvchi natijaviy Amper kuchini toping."),
      ifoda="0.2*4*2*0.25", birlik="N",
      xatolar=[("0.2*4*pi*0.25", "o‘tkazgich uzunligini yoy uzunligi πR deb olib, barcha elementar kuchlarni skalyar qo‘shish"),
               ("0.2*4*0.25", "samarali uzunlikni R deb olish"),
               ("0.2*4*0.25*(1-1)", "elementar kuchlar har xil yo‘nalgani uchun ular to‘liq yo‘qoladi deb o‘ylash")],
      t2="0.2*4*0.25*(cos(0)-cos(pi))",
      y=Y("R = 0,25 m, B = 0,2 T (halqa tekisligiga tik), I = 4 A.",
          "Yarim halqaga ta’sir etuvchi natijaviy kuch F.",
          "Har bir kichik bo‘lakka dF = BIΔl kuch ta’sir etadi, u radius bo‘ylab yo‘nalgan. Simmetriya o‘qiga perpendikulyar tashkil etuvchilar juft-juft yo‘qoladi, o‘q bo‘ylabgilari qo‘shiladi. Natija — uchlarni tutashtiruvchi diametr (2R) ga ta’sir etuvchi kuch.",
          "F = BI·l_eff, l_eff = 2R (bir jinsli maydonda).",
          "F = 0,2·4·2·0,25 = 0,4 N; kuch yarim halqa tekisligida, diametrga perpendikulyar.",
          "Bir jinsli maydonda istalgan egri o‘tkazgich uchun kuch faqat boshlanish va tugash nuqtalariga bog‘liq; yopiq kontur uchun natijaviy kuch nolga teng."),
      rasm=ch(SV(480, 250,
                 R(60, 20, 360, 175, rang="#B9A6EE", fill="none", sw=1.2), xm(80, 40, 9, 4, q=40),
                 P("M120 175 A120 120 0 0 1 360 175", rang=S, w=3.5), L(120, 175, 120, 235, w=3), L(360, 175, 360, 235, w=3),
                 L(240, 175, 240, 55, w=1.3, dash="5 4", rang="#8A8FB0"), T(250, 120, "R", fs=14, anc="start"),
                 AR(128, 120, 150, 90, "I"), AR(330, 90, 352, 120, "I"), T(55, 150, "I = 4 A", rang=TK, anc="end"),
                 AR(360, 225, 360, 245, "I"), AR(120, 245, 120, 225, "I"), T(445, 45, "B", rang=BM),
                 T(395, 235, "B = 0,2 T", fs=14, rang=BM, anc="start"), T(240, 235, "R = 25 sm", fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 6 — murakkablashtirildi
B.asl(6, "murakkablashtirildi", 4, "fzi_105", ["K3", "K6", "K2"], asl_daraja=2, integ="Amper kuchi + muvozanat sharti (fzi_019)",
      sabab="Asl savol BIl = mg tengligi (2-daraja); asl A (0,02 A) va C (8 A) asoslanmagan edi. Maydon vertikal qilindi: Amper kuchi gorizontal, iplar og‘adi va taranglik vektor muvozanatdan topiladi.",
      fizik="Asl javob (2 A) to‘g‘ri edi. Yangi model: sterjenga mg (pastga), Amper kuchi BIl (gorizontal) va ikki ip tarangligi ta’sir etadi.",
      mat="Yangi javob 0,141 N; ikkinchi usul — og‘ish burchagi tg α = BIl/(mg) = 1, T = mg/(2cos α).",
      savol=("Massasi 20 g, uzunligi 40 sm bo‘lgan gorizontal metall sterjen ikki yengil vertikal o‘tkazuvchi ipga osilgan. "
             "Tizim vertikal yuqoriga yo‘nalgan, induksiyasi 0,25 T bo‘lgan bir jinsli magnit maydonda joylashgan. Sterjendan "
             "2 A tok o‘tkazilganda iplar vertikaldan og‘ib, yangi muvozanat qaror topdi. Har bir ipning taranglik kuchini toping. g = 10 m/s²."),
      ifoda="hypot(0.25*2*0.4, 0.02*10)/2", birlik="N",
      xatolar=[("0.02*10/2", "Amper kuchini hisobga olmaslik (tok yo‘q holatdagi taranglik)"),
               ("(0.25*2*0.4+0.02*10)/2", "perpendikulyar kuchlarni skalyar qo‘shish"),
               ("hypot(0.25*2*0.4, 0.02*10)", "natijaviy kuchni ikki ipga bo‘lishni unutish")],
      t2="0.02*10/(2*cos(atan(0.25*2*0.4/(0.02*10))))",
      y=Y("m = 0,02 kg, l = 0,4 m, B = 0,25 T (vertikal), I = 2 A, g = 10 m/s²; iplar ikkita.",
          "Har bir ipning tarangligi T.",
          "Maydon vertikal, tok gorizontal — Amper kuchi gorizontal va sterjenga perpendikulyar. Sterjen og‘irlik kuchi va Amper kuchining teng ta’sir etuvchisi bo‘ylab og‘adi; iplar shu natijaviy kuchni muvozanatlaydi.",
          "F_A = BIl; 2T = √((mg)² + F_A²).",
          "F_A = 0,25·2·0,4 = 0,2 N, mg = 0,2 N. 2T = √(0,04 + 0,04) ≈ 0,283 N, T ≈ 0,141 N. Iplar vertikaldan 45° ga og‘adi.",
          "Amper kuchining yo‘nalishini avval aniqlang (chap qo‘l qoidasi): vertikal maydonda u har doim gorizontal, shuning uchun taranglik kuchlarning vektor yig‘indisidan topiladi."),
      rasm=ch(SV(480, 240,
                 shift(110, 370, 30), L(150, 30, 150, 150, w=1.6), L(330, 30, 330, 150, w=1.6),
                 R(130, 150, 220, 14, fill=ICH), AR(190, 180, 290, 180, "I", "I = 2 A", dy=22, dx=-50),
                 *[Bstr(x, 220, x, 70) for x in (50, 80, 400, 430)], T(65, 60, "B", rang=BM), T(415, 60, "B", rang=BM),
                 T(240, 140, "l = 40 sm, m = 20 g", fs=14), T(415, 235, "B = 0,25 T", fs=14, rang=BM)), "1-rasm"))

# ------------------------------------------------------------------ 7 — saqlandi
B.asl(7, "saqlandi", 4, "fzi_105", ["K3", "K6", "K1"], asl_daraja=4, t2="0.1*10*sin(radians(30))/(0.5*0.2*cos(radians(30)))",
      integ="Amper kuchi + qiya tekislikda muvozanat (fzi_031)",
      fizik="Model to‘g‘ri: vertikal maydonda Amper kuchi gorizontal; qiyalik bo‘ylab proyeksiyalar tengligi BIl cos α = mg sin α. Chizmada tok yo‘nalishi kuch qiyalikka qarab yo‘naladigan qilib tanlangan.",
      mat=f"{TO}: 5,77 A; ikkinchi usul — I = mg sin α/(Bl cos α).",
      y=Y("α = 30°, m = 0,1 kg, l = 0,2 m, B = 0,5 T (vertikal), relslar silliq.",
          "Muvozanat uchun tok I.",
          "O‘tkazgichga mg, relslar reaksiyasi N va gorizontal Amper kuchi ta’sir etadi. Ishqalanish yo‘q, demak qiyalik bo‘ylab tashkil etuvchilar teng bo‘lishi kerak.",
          "F_A = BIl; F_A cos α = mg sin α.",
          "I = mg tg α/(Bl) = 1·0,577/0,1 ≈ 5,77 A.",
          "Kuchni qiyalik bo‘ylab va unga tik yo‘nalishlarga ajrating; reaksiya kuchi faqat tik yo‘nalishda ishlaydi, shuning uchun bitta tenglama yetarli."),
      xato={"A": "tg α o‘rniga ctg α ni olish",
            "B": "Amper kuchini og‘irlik kuchiga teng deb olish: BIl = mg",
            "D": "Amper kuchini qiyalik bo‘ylab yo‘nalgan deb olish: BIl = mg sin α"},
      rasm=ch(SV(480, 245,
                 qiya(40, 210, 300, 30)[0], yoy(40, 210, 46, 0, 30, nom="30°", nr=66),
                 C(198, 108, 11, fill="#fff"), maydon_x(198, 108, r=7, rang=TK), T(178, 92, "I", rang=TK, anc="end"),
                 *[Bstr(x, 215, x, 50) for x in (390, 425, 460)], T(425, 40, "B = 0,5 T", rang=BM, fs=14),
                 T(200, 232, "m = 0,1 kg, l = 0,2 m", fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 8 — murakkablashtirildi
B.asl(8, "murakkablashtirildi", 4, "fzi_105", ["K1", "K3", "K6"], asl_daraja=2, integ="Toklarning o‘zaro ta’siri + kuchlarni vektor qo‘shish (fzi_104)",
      sabab="Asl savol bitta formula (2-daraja); asl A (0,6 mN) va C (2,4 mN) asoslanmagan edi. Uchinchi sim qo‘shildi: kuchlar yo‘nalishi (tortishish/itarilish) va vektor qo‘shish talab etiladi.",
      fizik="Asl javob (1,2 mN) to‘g‘ri edi. Yangi model: qarama-qarshi toklar itariladi; C ga ta’sir etuvchi ikki kuch AC va BC bo‘ylab, ular orasidagi burchak 60°.",
      mat="Yangi javob 2,08 mN; ikkinchi usul — koordinatalarda: F_x = 0, F_y = 2·1,2·sin 60°.",
      savol=("Uchta uzun parallel sim kesimlari tomoni 10 sm bo‘lgan teng tomonli uchburchak uchlarida joylashgan. A va B "
             "simlardan bir yo‘nalishda 20 A dan, C simdan esa ularga qarama-qarshi yo‘nalishda 30 A tok o‘tmoqda. C simning "
             "har 1 m uzunligiga ta’sir etuvchi natijaviy kuchni toping. μ₀ = 4π·10⁻⁷ H/m."),
      ifoda="2*2e-7*20*30/0.1*cos(radians(30))*1e3", birlik="mN",
      xatolar=[("2*2e-7*20*30/0.1*1e3", "kuchlarni skalyar qo‘shish"),
               ("2*2e-7*20*30/0.1*cos(radians(60))*1e3", "kuchlar orasidagi burchakni 120° deb olish (tortishish va itarilishni adashtirish)"),
               ("2*2e-7*20*30/0.1**2*cos(radians(30))*1e3", "Kulon qonuniga o‘xshatib masofani kvadratga oshirish")],
      t2="1.2*(sin(radians(60))+sin(radians(60)))",
      y=Y("a = 0,1 m; I_A = I_B = 20 A (bir yo‘nalishda), I_C = 30 A (teskari).",
          "C simning 1 m uzunligiga ta’sir etuvchi natijaviy kuch F.",
          "Parallel toklar bir yo‘nalishda bo‘lsa tortishadi, qarama-qarshi bo‘lsa itariladi. C ni A ham, B ham itaradi: kuchlar AC va BC davomi bo‘ylab yo‘nalgan, ular orasidagi burchak 60°.",
          "F₁ = μ₀I₁I₂l/(2πa); F = 2F₁ cos 30°.",
          "F₁ = 2·10⁻⁷·20·30/0,1 = 1,2·10⁻³ N. F = 2·1,2·0,866 ≈ 2,08 mN; kuch AB ga tik, C dan tashqariga yo‘nalgan.",
          "Toklar o‘zaro ta’sirida kuch yo‘nalishini avval aniqlang: kuchlar orasidagi burchak (60° yoki 120°) javobni √3 marta o‘zgartiradi."),
      rasm=ch(SV(480, 240,
                 L(170, 195, 310, 195, w=1.2, dash="5 4", rang="#8A8FB0"), L(170, 195, 240, 74, w=1.2, dash="5 4", rang="#8A8FB0"),
                 L(310, 195, 240, 74, w=1.2, dash="5 4", rang="#8A8FB0"),
                 sim(170, 195, True), sim(310, 195, True), sim(240, 74, False),
                 T(150, 200, "A", anc="end"), T(330, 200, "B", anc="start"), T(220, 64, "C", anc="end"),
                 T(170, 228, "20 A", rang=TK), T(310, 228, "20 A", rang=TK), T(262, 64, "30 A", rang=TK, anc="start"),
                 T(190, 130, "10 sm", fs=14, anc="end"), T(240, 188, "10 sm", fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 9 — murakkablashtirildi
_r9 = "(sqrt(2*9.1e-31*1.6e-19*100)/(1.6e-19*1e-3))"
B.asl(9, "murakkablashtirildi", 5, "fzi_106", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Elektr maydonda tezlanish (fzi_082) + Lorens kuchi + geometriya",
      sabab="Asl savol (r = √(2meU)/(eB)) 3-daraja. Endi maydon chegaralangan qatlam: radiusni topgach, o‘quvchi traektoriya geometriyasidan og‘ish burchagini topishi va d < r shartini tekshirishi kerak.",
      fizik="Asl javob (3,37 sm) to‘g‘ri edi. Yangi model: elektron qatlamga tik kiradi, r > d bo‘lgani uchun qarama-qarshi chegaradan chiqadi; sin φ = d/r.",
      mat="Yangi javob 36,4°; ikkinchi usul — v = √(2eU/m), r = mv/(eB), so‘ng arcsin(d/r).",
      savol=("100 V potensiallar farqida tezlatilgan elektron kengligi 2 sm bo‘lgan, chegaralari parallel qatlam shaklidagi "
             "magnit maydon sohasiga chegaraga tik uchib kirdi. Induksiya 1 mT, u elektron tezligiga va chegaralarga parallel "
             "tekislikka perpendikulyar. Elektron maydondan chiqqanda dastlabki yo‘nalishidan qanday burchakka og‘adi? "
             "e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg."),
      ifoda=f"degrees(asin(0.02/{_r9}))", yoz=lambda x: f(x) + "°",
      xatolar=[(f"degrees(atan(0.02/{_r9}))", "sin φ = d/r o‘rniga tg φ = d/r deb olish"),
               (f"degrees(asin(0.02/(2*{_r9})))", "radius o‘rniga diametrni (2r) olish"),
               ("degrees(asin(0.02/(sqrt(9.1e-31*1.6e-19*100)/(1.6e-19*1e-3))))", "kinetik energiyada 1/2 ni unutish: v = √(eU/m)")],
      t2="degrees(asin(0.02/(9.1e-31*sqrt(2*1.6e-19*100/9.1e-31)/(1.6e-19*1e-3))))",
      y=Y("U = 100 V, d = 0,02 m, B = 10⁻³ T, e = 1,6·10⁻¹⁹ C, m = 9,1·10⁻³¹ kg; elektron chegaraga tik kiradi.",
          "Elektronning og‘ish burchagi φ.",
          "Elektr maydon ishi kinetik energiyaga aylanadi. Magnit maydonda Lorens kuchi markazga intilma kuch vazifasini bajaradi — elektron radiusi r bo‘lgan aylana yoyi bo‘ylab harakatlanadi. Aylana markazi kirish chegarasida yotadi; r > d bo‘lsa, elektron ikkinchi chegaradan chiqadi.",
          "eU = mv²/2; r = mv/(eB) = √(2meU)/(eB); sin φ = d/r.",
          "r = √(2·9,1·10⁻³¹·1,6·10⁻¹⁹·100)/(1,6·10⁻²²) ≈ 3,37·10⁻² m. sin φ = 2/3,37 ≈ 0,593, φ ≈ 36,4°.",
          "Avval r va d ni solishtiring: d ≥ r bo‘lsa elektron qatlamdan o‘tolmay orqaga qaytadi va og‘ish 180° bo‘ladi. Chegaraviy holat d = r — og‘ish aynan 90°."),
      rasm=ch(SV(480, 240,
                 R(200, 20, 100, 180, rang="#B9A6EE", fill="none", sw=1.2), xm(225, 50, 2, 3, q=50),
                 L(200, 20, 200, 200, w=1.5, dash="6 4"), L(300, 20, 300, 200, w=1.5, dash="6 4"),
                 C(110, 80, 7, rang=VK, fill=VK), T(110, 62, "e⁻", fs=14), AR(125, 80, 190, 80, "v", "v", dx=-10, dy=-8),
                 T(60, 140, "U = 100 V", fs=14), olcham(200, 210, 300, 210, "d = 2 sm", d=(0, 22)),
                 T(390, 50, "B = 1 mT", rang=BM, fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
_T10 = "(2*pi*1.67e-27/(1.6e-19*0.1)*1e6)"
B.asl(10, "murakkablashtirildi", 5, "fzi_106", ["K1", "K3", "K7", "K8"], asl_daraja=1,
      integ="Lorens kuchi yo‘nalishi (chap qo‘l qoidasi) + aylana geometriyasi",
      sabab="Asl savol T = 2πm/(eB) ga son qo‘yish (1-daraja); asl B (0,328 μs) va D (1,31 μs) asoslanmagan edi. Endi proton chegarali maydonga burchak ostida kiradi: maydondagi vaqt yoy burchagiga bog‘liq, u esa Lorens kuchining yo‘nalishiga qarab 60° yoki 300° bo‘ladi.",
      fizik="Asl javob (0,656 μs) to‘g‘ri edi. Yangi model: chizmadagi yo‘nalishlarda (B bizdan uzoqlashadi, proton musbat) Lorens kuchi kirish paytida yuqori-chapga, proton soat miliga teskari buriladi va 300° li yoy chizadi.",
      mat="Yangi javob 5T/6 ≈ 0,547 μs; ikkinchi usul — t = (2π − 2α)m/(eB).",
      savol=("Chizmada ko‘rsatilganidek, chegaradan yuqoridagi sohada induksiyasi 0,1 T bo‘lgan bir jinsli magnit maydon bor. "
             "Proton maydonga chegara bilan 30° burchak hosil qiluvchi tezlik bilan O nuqtadan uchib kirdi. Proton maydonda "
             "qancha vaqt bo‘ladi? m_p = 1,67·10⁻²⁷ kg, e = 1,6·10⁻¹⁹ C."),
      ifoda=f"5/6*{_T10}", birlik="μs",
      xatolar=[(f"1/6*{_T10}", "Lorens kuchi yo‘nalishini teskari aniqlash: 60° li kichik yoyni olish"),
               (f"{_T10}", "maydondagi vaqtni to‘liq aylanish davriga teng deb olish"),
               (f"1/2*{_T10}", "kirish burchagidan qat’i nazar proton yarim aylana chizadi deb o‘ylash")],
      t2="(2*pi-2*radians(30))*1.67e-27/(1.6e-19*0.1)*1e6",
      y=Y("B = 0,1 T (chizma tekisligidan bizdan uzoqlashadi), proton chegaraga α = 30° burchak ostida kiradi.",
          "Protonning maydonda bo‘lish vaqti t.",
          "Lorens kuchi tezlikka tik — proton aylana yoyi bo‘ylab harakatlanadi, davr T = 2πm/(eB) tezlikka bog‘liq emas. Yoy burchagi Lorens kuchi yo‘nalishiga bog‘liq: chap qo‘l qoidasi bo‘yicha kirish paytida kuch yuqoriga-chapga yo‘nalgan, proton soat miliga teskari buriladi va chegaraga simmetrik 30° burchak bilan qaytadi.",
          "T = 2πm/(eB); yoy burchagi φ = 360° − 2α; t = (φ/360°)·T.",
          "T = 2π·1,67·10⁻²⁷/(1,6·10⁻²⁰) ≈ 0,656 μs. φ = 360° − 60° = 300°, t = (5/6)·0,656 ≈ 0,547 μs.",
          "Chegarali maydonda zarra kirish burchagiga simmetrik burchak bilan chiqadi. Kuch yo‘nalishiga qarab yoy 2α yoki 360° − 2α bo‘ladi — shuning uchun avval chap qo‘l qoidasini qo‘llang."),
      rasm=ch(SV(480, 230,
                 xm(60, 40, 10, 2, q=40), L(30, 160, 450, 160, w=2.5),
                 T(440, 120, "B = 0,1 T", rang=BM, fs=14, anc="end"),
                 nuqta(300, 160, "O", (-12, 20)), L(231, 200, 300, 160, w=1.5, rang=VK, dash="6 4"),
                 AR(300, 160, 360, 125, "v", "v", dx=8, dy=5, anc="start"), yoy(300, 160, 40, 0, 30, nom="30°", nr=60),
                 C(231, 200, 7, rang=KR, fill=KR), T(215, 218, "p", fs=15, rang=KR)), "1-rasm"))

# ------------------------------------------------------------------ 11 — saqlandi
B.asl(11, "saqlandi", 4, "fzi_106", ["K1", "K3", "K2"], asl_daraja=4, t2="2*pi*1e7*cos(pi/6)/(1.76e11*0.01)*100",
      fizik="Model to‘g‘ri: tezlik maydon bo‘ylab (o‘zgarmas) va unga tik (aylanma) tashkil etuvchilarga ajraladi; qadam = v∥·T.",
      mat=f"{TO}: 3,09 sm; ikkinchi usul — h = 2πv cos α/((e/m)B).",
      y=Y("v = 10⁷ m/s, α = 30° (tezlik va B orasida), B = 0,01 T, e/m = 1,76·10¹¹ C/kg.",
          "Vint chizig‘ining qadami h.",
          "Lorens kuchi faqat tezlikning maydonga tik tashkil etuvchisiga ta’sir qiladi: v sin α bo‘yicha aylanma harakat, v cos α bo‘yicha tekis harakat — natijada vint chizig‘i.",
          "T = 2πm/(eB); h = v cos α·T.",
          "T = 2π/(1,76·10¹¹·0,01) ≈ 3,57·10⁻⁹ s; h = 10⁷·0,866·3,57·10⁻⁹ ≈ 3,09·10⁻² m = 3,09 sm.",
          "Qadam uchun maydon bo‘ylab tashkil etuvchi (cos), radius uchun unga tik tashkil etuvchi (sin) kerak — burchak qaysi vektorlar orasida berilganini aniqlang."),
      xato={"A": "tezlikni ajratmay h = v·T deb olish",
            "C": "v cos α o‘rniga v sin α ni olish",
            "D": "vint radiusi r = mv sin α/(eB), qadam emas"},
      rasm=ch(SV(480, 200,
                 Bstr(30, 110, 450, 110, "B = 0,01 T", dx=0, dy=-56, anc="end"),
                 *[f"<ellipse cx='{x}' cy='110' rx='14' ry='42' stroke='{VK}' stroke-width='1.4' fill='none' stroke-dasharray='5 4'/>"
                   for x in (200, 260, 320, 380)],
                 C(90, 110, 7, rang=VK, fill=VK), T(90, 140, "e⁻", fs=14),
                 AR(90, 110, 160, 70, "v", "v = 10⁷ m/s", dx=-10, dy=-10), yoy(90, 110, 40, 0, 30, nom="30°", nr=62)), "1-rasm"))

# ------------------------------------------------------------------ 12 — tahrirlandi
B.asl(12, "tahrirlandi", 4, "fzi_106", ["K3", "K6", "K2"], asl_daraja=4, t2="2*10*(sqrt(1.1)-1)",
      integ="Elektr maydonda tezlanish (fzi_082) + Lorens kuchi; mass-spektrometr",
      sabab="Asl D variant (4 sm) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga r ∝ m deb olib radiuslar farqini hisoblash xatosi (1 sm) qo‘yildi.",
      fizik="Model to‘g‘ri: r = √(2mU/q)/B ∝ √m; izlar orasidagi masofa diametrlar farqi.",
      mat=f"{TO}: 0,976 sm; ikkinchi usul — Δx = 2r₁(√(m₂/m₁) − 1).",
      var={"A": "0,488 sm", "B": "0,976 sm", "C": "1 sm", "D": "2 sm"}, kalit="B",
      y=Y("²⁰Ne⁺ va ²²Ne⁺, bir xil U, r₁ = 10 sm; ionlar yarim aylana chizadi.",
          "Fotoplastinkadagi izlar orasidagi masofa Δx.",
          "Ion avval elektr maydonda tezlanadi (qU = mv²/2), so‘ng magnit maydonda yarim aylana chizib, kirish nuqtasidan 2r masofaga tushadi.",
          "r = mv/(qB) = √(2mU/q)/B ⇒ r ∝ √m; Δx = 2(r₂ − r₁).",
          "r₂ = 10·√(22/20) ≈ 10,488 sm; Δx = 2·0,488 ≈ 0,976 sm.",
          "Tezlik ham massaga bog‘liq (v ∝ 1/√m), shuning uchun r ∝ √m, m ga emas. Izlar orasidagi masofa — diametrlar farqi."),
      xato={"A": "diametrlar o‘rniga radiuslar farqini olish",
            "C": "r ∝ m deb olib, radiuslar farqini hisoblash",
            "D": "r ∝ m deb olish (tezlikning massaga bog‘liqligini unutish)"},
      rasm=ch(SV(480, 240,
                 xm(60, 40, 10, 4, q=40), f"<rect x='60' y='200' width='300' height='10' fill='url(#sht)'/>", L(60, 200, 470, 200, w=2.5),
                 T(200, 228, "fotoplastinka", fs=14), P("M380 200 A120 120 0 0 0 140 200", rang=VK, w=2, dash="7 5"),
                 P("M380 200 A126 126 0 0 0 128 200", rang=VK, w=2, dash="2 4"),
                 AR(380, 238, 380, 206, "v"), T(392, 232, "ionlar", fs=14, anc="start"),
                 L(260, 200, 260, 80, w=1.2), T(268, 145, "r", fs=14, anc="start"), T(460, 30, "B", rang=BM, fs=15)), "1-rasm"))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_106", ["K3", "K6", "K7"], asl_daraja=1,
      integ="Tezlik selektori (fzi_079) + mass-spektrometr: elektr va magnit maydonlar birgalikda",
      sabab="Asl savol v = E/B ga son qo‘yish (1-daraja); asl D (10⁶ m/s) asoslanmagan edi. Bainbridj mass-spektrometri olindi: selektor tezlikni tanlaydi, ikkinchi maydonda ion massasi aniqlanadi.",
      fizik="Asl javob (5·10⁵ m/s) to‘g‘ri edi. Yangi model: selektorda qE = qvB₁; ikkinchi sohada faqat B₂, ion yarim aylana chizib, kirish teshigidan 2r masofaga tushadi. Natija 7 m.a.b. — ⁷Li⁺ ioni.",
      mat="Yangi javob 1,16·10⁻²⁶ kg; ikkinchi usul — m = qB₁B₂(2r)/(2E); tekshiruv ifodalari 10⁻²⁶ kg birligida.",
      savol=("Bir zaryadli musbat ionlar dastasi avval tezlik selektoridan o‘tadi: unda kuchlanganligi 2·10⁴ V/m bo‘lgan elektr "
             "maydon va induksiyasi B₁ = 0,1 T bo‘lgan magnit maydon o‘zaro perpendikulyar. Selektordan og‘masdan chiqqan ionlar "
             "induksiyasi B₂ = 0,25 T bo‘lgan magnit maydonga kirib, yarim aylana chizadi va kirish teshigidan 11,6 sm masofada "
             "fotoplastinkaga tushadi. Ion massasini toping. e = 1,6·10⁻¹⁹ C."),
      ifoda="1.6e-19*0.25*0.058/(2e4/0.1)*1e26", yoz=lambda x: f(x * 1e-26) + " kg",
      xatolar=[("1.6e-19*0.1*0.058/(2e4/0.1)*1e26", "radius formulasiga selektordagi B₁ ni qo‘yish"),
               ("1.6e-19*0.25*0.116/(2e4/0.1)*1e26", "teshikdan tushish nuqtasigacha masofani radius deb olish"),
               ("1.6e-19*0.25*0.058/(2e4*0.1)*1e26", "selektordan o‘tish tezligini v = EB deb olish")],
      t2="1.6e-19*0.1*0.25*0.116/(2*2e4)*1e26",
      y=Y("E = 2·10⁴ V/m, B₁ = 0,1 T, B₂ = 0,25 T, 2r = 0,116 m, q = e.",
          "Ion massasi m.",
          "Selektorda elektr kuchi Lorens kuchini muvozanatlasa ion og‘maydi — faqat bitta tezlikdagi ionlar o‘tadi. Ikkinchi sohada faqat magnit maydon: Lorens kuchi markazga intilma kuch, ion yarim aylana chizadi.",
          "qE = qvB₁ ⇒ v = E/B₁; qvB₂ = mv²/r ⇒ m = qB₂r/v.",
          "v = 2·10⁴/0,1 = 2·10⁵ m/s; r = 0,058 m; m = 1,6·10⁻¹⁹·0,25·0,058/2·10⁵ ≈ 1,16·10⁻²⁶ kg ≈ 7 m.a.b. (litiy-7 ioni).",
          "Javobni atom massa birligiga o‘tkazib tekshiring: butun songa yaqin chiqishi (7,0) model va hisob to‘g‘riligining yaxshi belgisi."),
      rasm=ch(SV(480, 260,
                 R(40, 140, 150, 8, fill=ICH), R(40, 202, 150, 8, fill=ICH), T(30, 150, "+", anc="end"), T(30, 212, "−", anc="end"),
                 AR(70, 152, 70, 196, "E"), AR(160, 152, 160, 196, "E"), T(58, 180, "E", rang=EF, anc="end", fs=14),
                 maydon_x(115, 162, r=6, rang=BM), maydon_x(115, 190, r=6, rang=BM), T(115, 128, "B₁", rang=BM, fs=14),
                 AR(10, 176, 34, 176, "v"), L(190, 176, 236, 176, rang=VK, w=1.6),
                 f"<rect x='232' y='20' width='8' height='230' fill='url(#sht)'/>", L(240, 20, 240, 166, w=2.5), L(240, 186, 240, 250, w=2.5),
                 xm(290, 50, 5, 5, q=36), T(450, 245, "B₂", rang=BM, fs=14),
                 T(225, 105, "fotoplastinka", fs=13, anc="end"), nuqta(240, 176, None)), "1-rasm"))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 4, "fzi_108", ["K1", "K3", "K8"], asl_daraja=2, integ="Magnit oqimi ishorasi + fazoviy tasavvur",
      sabab="Asl savol Φ = BS cos α ni ikki marta qo‘llash (2-daraja). Endi burchak kontur tekisligidan berilgan va kontur 180° ga buriladi: o‘quvchi normal burchagini topishi va oqim ishorasi o‘zgarishini hisobga olishi kerak.",
      fizik="Asl javob (5 mWb) to‘g‘ri edi. Yangi model: o‘q kontur tekisligida va B ga tik — 180° burilishda normal teskari yo‘nalishga o‘tadi, Φ₂ = −Φ₁.",
      mat="Yangi javob 10 mWb; ikkinchi usul — kontur tekisligi va B orasidagi burchak orqali: ΔΦ = 2BS sin 30°.",
      savol=("Yuzi 200 sm² bo‘lgan yassi kontur induksiyasi 0,5 T bo‘lgan bir jinsli magnit maydonda turibdi; kontur tekisligi "
             "induksiya chiziqlari bilan 30° burchak hosil qiladi. Kontur o‘z tekisligida yotgan va induksiyaga perpendikulyar "
             "o‘q atrofida 180° ga burildi. Kontur orqali o‘tuvchi magnit oqimi o‘zgarishining modulini toping."),
      ifoda="2*0.5*0.02*cos(radians(60))*1e3", birlik="mWb",
      xatolar=[("2*0.5*0.02*cos(radians(30))*1e3", "30° ni normal va induksiya orasidagi burchak deb olish"),
               ("0.5*0.02*cos(radians(60))*1e3", "oqim ishorasi o‘zgarishini hisobga olmay, faqat boshlang‘ich oqimni olish"),
               ("0.5*0.02*(cos(radians(60))-cos(radians(60)))*1e3", "oqim modullari teng bo‘lgani uchun o‘zgarish nol deb hisoblash")],
      t2="abs(0.5*0.02*sin(radians(30))-0.5*0.02*sin(radians(-30)))*1e3",
      y=Y("S = 0,02 m², B = 0,5 T, kontur tekisligi va B orasidagi burchak 30°, burilish 180°.",
          "Magnit oqimi o‘zgarishining moduli |ΔΦ|.",
          "Oqim Φ = BS cos α, α — normal va B orasidagi burchak. Tekislik B bilan 30° hosil qilsa, normal B bilan 60° hosil qiladi. Kontur tekisligidagi va B ga tik o‘q atrofida 180° burilishda normal aynan teskari yo‘nalishga o‘tadi.",
          "Φ₁ = BS cos 60°; Φ₂ = BS cos 120° = −Φ₁; |ΔΦ| = 2BS cos 60°.",
          "Φ₁ = 0,5·0,02·0,5 = 5 mWb, Φ₂ = −5 mWb, |ΔΦ| = 10 mWb.",
          "Oqim — ishorali kattalik: kontur «ag‘darilganda» chiziqlar uni teskari tomondan kesib o‘tadi. Burchak tekislikdan yoki normaldan berilganini doim aniqlang."),
      rasm=ch(SV(480, 230,
                 *[Bstr(30, y, 450, y) for y in (40, 190)], T(455, 30, "B", rang=BM, anc="end"),
                 L(240 - 90 * 0.866, 115 + 90 * 0.5, 240 + 90 * 0.866, 115 - 90 * 0.5, w=5, rang=U1),
                 nuqtali(130, 115, 350, 115), yoy(240, 115, 50, 0, 30, nom="30°", nr=72), nuqta(240, 115, "O", (-14, 20)),
                 P("M200 70 A60 60 0 0 0 186 150", rang=S, w=1.4), AR(190, 145, 186, 152, "S", w=1.4),
                 T(330, 95, "S = 200 sm²", fs=14, anc="start"), T(360, 215, "B = 0,5 T", rang=BM, fs=14)), "1-rasm"),
      chizma_izoh="qo‘shildi: kontur yon tomondan (tekisligi chiziq bo‘lib ko‘rinadi), O — chizma tekisligiga tik aylanish o‘qi")

# ------------------------------------------------------------------ 15 — murakkablashtirildi
_E15 = "100*0.005*cos(radians(60))*0.4/0.1"
B.asl(15, "murakkablashtirildi", 4, "fzi_109", ["K1", "K6", "K2"], asl_daraja=2,
      integ="Faradey qonuni + to‘liq zanjir uchun Om qonuni (11-bo‘lim) + magnit oqimi (fzi_108)",
      sabab="Asl savol E = NSΔB/Δt ga son qo‘yish (2-daraja); asl A (4 V) asoslanmagan edi. Endi g‘altak o‘qi B ga qiya va u ichki qarshilikli manba sifatida rezistorga ulangan.",
      fizik="Asl javob (2 V) to‘g‘ri edi. Yangi model: oqim BS cos 60°; g‘altak — EYuK manbai, ichki qarshiligi r.",
      mat="Yangi javob 0,8 V; ikkinchi usul — U = E·R/(R + r).",
      savol=("100 o‘ramli, yuzi 50 sm² va chulg‘am qarshiligi 2 Ω bo‘lgan g‘altak uchlari 8 Ω li rezistorga ulangan. G‘altak o‘qi "
             "bir jinsli magnit maydon induksiya chiziqlari bilan 60° burchak hosil qiladi. Induksiya 0,1 s davomida 0,2 T dan "
             "0,6 T gacha tekis ortdi. Shu vaqtda rezistordagi kuchlanishni toping."),
      ifoda=f"{_E15}/(8+2)*8", birlik="V",
      xatolar=[(f"{_E15}", "rezistordagi kuchlanishni EYuK ga teng deb, g‘altak qarshiligini unutish"),
               ("100*0.005*0.4/0.1/(8+2)*8", "o‘q va B orasidagi burchakni hisobga olmaslik (cos 60° ni unutish)"),
               ("100*0.005*sin(radians(60))*0.4/0.1/(8+2)*8", "oqim formulasida cos o‘rniga sin olish")],
      t2="8*(100*0.005*0.5*4)/10",
      y=Y("N = 100, S = 5·10⁻³ m², r = 2 Ω, R = 8 Ω, o‘q va B orasida 60°, ΔB = 0,4 T, Δt = 0,1 s.",
          "Rezistordagi kuchlanish U.",
          "Bir o‘ram orqali oqim Φ = BS cos α, α — o‘q (normal) va B orasidagi burchak. Oqim o‘zgarganda g‘altakda EYuK hosil bo‘ladi; g‘altak ichki qarshilikli manba vazifasini bajaradi.",
          "E = NS cos α·ΔB/Δt; I = E/(R + r); U = IR.",
          "E = 100·0,005·0,5·4 = 1 V; I = 1/10 = 0,1 A; U = 0,1·8 = 0,8 V.",
          "Induksiyalangan EYuK manbaning EYuK i kabi ishlaydi: chulg‘am qarshiligi «ichki qarshilik» bo‘lib, tashqi zanjirdagi kuchlanish EYuK dan kichik."),
      rasm=ch(SV(480, 240,
                 gal(110, 250, 80, ry=34, n=9), nuqtali(60, 80, 300, 80),
                 L(110, 114, 110, 190), L(250, 114, 250, 160), L(250, 160, 250, 190), rezistor(110, 190, 250, 190, "R = 8 Ω", d=(0, 26)),
                 T(180, 30, "N = 100, S = 50 sm²", fs=14), T(180, 140, "r = 2 Ω", fs=14),
                 *[Bstr(330 + dx, 200, 330 + dx + 80, 200 - 138.6) for dx in (0, 30, 60)],
                 nuqtali(330, 200, 450, 200), yoy(330, 200, 36, 0, 60, nom="60°", nr=54), T(445, 50, "B", rang=BM),
                 T(305, 215, "o‘qqa parallel", fs=13, anc="start")), "1-rasm"))

# ------------------------------------------------------------------ 16 — saqlandi
B.asl(16, "saqlandi", 4, "fzi_109", ["K1", "K3", "K8"], asl_daraja=4, t2="(0.4*0.01-(-0.4*0.01))/2*1000",
      integ="Faradey qonuni + zaryad (q = ΔΦ/R) + magnit oqimi (fzi_108)",
      fizik="Model to‘g‘ri: o‘tgan zaryad burish tezligiga bog‘liq emas; 180° burilishda oqim ishorasini o‘zgartiradi.",
      mat=f"{TO}: 4 mC; ikkinchi usul — q = (Φ₁ − Φ₂)/R = 2BS/R.",
      y=Y("R = 2 Ω, S = 10⁻² m², B = 0,4 T, halqa tekisligi B ga tik, burilish 180°.",
          "Halqadan o‘tgan zaryad q.",
          "Oqim o‘zgarganda halqada induksiya toki hosil bo‘ladi; I = E/R = (ΔΦ/Δt)/R, demak q = IΔt = ΔΦ/R — burish tezligiga bog‘liq emas.",
          "q = |ΔΦ|/R; ΔΦ = Φ₂ − Φ₁ = −BS − BS.",
          "|ΔΦ| = 2·0,4·0,01 = 8·10⁻³ Wb; q = 8·10⁻³/2 = 4·10⁻³ C = 4 mC.",
          "Zaryad faqat oqimning boshlang‘ich va oxirgi qiymatiga bog‘liq — bu ballistik usulda magnit maydonni o‘lchash asosidir."),
      xato={"A": "oqim modullari teng bo‘lgani uchun o‘zgarish yo‘q deb hisoblash",
            "B": "oqim ishorasi o‘zgarishini unutib, ΔΦ = BS deb olish",
            "D": "oqim o‘zgarishini (8 mWb) qarshilikka bo‘lishni unutish"},
      rasm=ch(SV(480, 230,
                 xm(40, 30, 11, 5, q=40), C(240, 115, 80, rang=U1, fill="none", w=3.5),
                 L(240, 20, 240, 210, w=1.4, dash="6 4", rang=S), P("M215 22 A30 10 0 1 0 265 22", rang=S, w=1.4),
                 AR(258, 26, 266, 22, "S", w=1.4), T(160, 225, "S = 100 sm², R = 2 Ω", fs=14), T(400, 225, "B = 0,4 T", rang=BM, fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 5, "fzi_109", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Elektromagnit induksiya + Amper kuchi (fzi_105) + impuls o‘zgarishi (kuch impulsi)",
      sabab="Asl savol (F = B²l²v/R) 3-daraja; asl A (1 N) va C (0,1 N) asoslanmagan edi. Endi o‘tkazgich o‘z holiga qo‘yiladi: tormozlovchi kuch tezlikka bog‘liq, shuning uchun yo‘lni impuls va o‘tgan zaryad orqali topish kerak.",
      fizik="Asl javob (0,05 N) to‘g‘ri edi. Yangi model: F = BIl, umumiy kuch impulsi BlΣIΔt = Blq, q = ΔΦ/R = Blx/R; mv₀ = B²l²x/R.",
      mat="Yangi javob 2,5 m; ikkinchi usul — x = v₀τ, τ = mR/(B²l²) = 0,625 s.",
      savol=("Gorizontal silliq parallel relslar orasidagi masofa 25 sm, ular bir uchida 0,5 Ω li rezistor bilan tutashtirilgan. "
             "Tizim relslar tekisligiga perpendikulyar, induksiyasi 0,8 T bo‘lgan bir jinsli magnit maydonda. Relslar ustida "
             "yotgan massasi 50 g li o‘tkazgichga relslar bo‘ylab 4 m/s tezlik berildi va qo‘yib yuborildi. O‘tkazgich "
             "to‘xtaguncha qancha masofa o‘tadi? Relslar va o‘tkazgich qarshiligi, ishqalanish hisobga olinmaydi."),
      ifoda="0.05*4*0.5/(0.8**2*0.25**2)", birlik="m",
      xatolar=[("0.05*4*0.5/(2*0.8**2*0.25**2)", "tormozlovchi kuchni boshlang‘ich qiymatida o‘zgarmas deb, energiya (yoki kinematika) orqali hisoblash"),
               ("0.05*4*0.5/(0.8*0.25**2)", "Amper kuchida B ni kvadratga oshirmaslik"),
               ("0.05*4*0.5/(0.8**2*0.25)", "Amper kuchida l ni kvadratga oshirmaslik")],
      t2="4*(0.05*0.5/(0.8*0.25)**2)",
      y=Y("l = 0,25 m, R = 0,5 Ω, B = 0,8 T, m = 0,05 kg, v₀ = 4 m/s; ishqalanish yo‘q.",
          "To‘xtaguncha o‘tilgan masofa x.",
          "Harakatlanayotgan o‘tkazgichda E = Blv, zanjirda I = Blv/R tok hosil bo‘ladi; unga harakatga qarshi F = BIl = B²l²v/R kuch ta’sir etadi. Kuch tezlik bilan kamayadi, shuning uchun kinematik formulalar ishlamaydi — kuch impulsidan foydalanamiz.",
          "mv₀ = Σ BIlΔt = Bl·q; q = ΔΦ/R = Blx/R ⇒ x = mv₀R/(B²l²).",
          "B²l² = 0,64·0,0625 = 0,04; x = 0,05·4·0,5/0,04 = 2,5 m.",
          "Tezlikka proporsional tormozlovchi kuchda o‘tilgan yo‘l boshlang‘ich tezlikka proporsional (x = v₀τ). Kuchni o‘zgarmas deb olish natijani ikki marta kamaytiradi."),
      rasm=ch(SV(480, 220,
                 xm(150, 60, 8, 3, q=40), L(60, 40, 460, 40, w=3), L(60, 180, 460, 180, w=3),
                 rezistor(60, 40, 60, 180, "R = 0,5 Ω", d=(48, 0)), L(240, 30, 240, 190, w=5, rang=U1),
                 AR(250, 120, 320, 120, "v", "v₀ = 4 m/s", dx=6, dy=5, anc="start"),
                 olcham(470, 40, 470, 180, "l", d=(-10, 4)), T(240, 210, "m = 50 g", fs=14), T(400, 210, "B = 0,8 T", rang=BM, fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 18 — tahrirlandi
B.asl(18, "tahrirlandi", 4, "fzi_109", ["K3", "K6", "K8"], asl_daraja=4,
      integ="Elektromagnit induksiya + Amper kuchi (fzi_105) + Nyutonning II qonuni (fzi_016)",
      sabab="Asl C (2 m/s) va D (10 m/s) variantlari tipik xatodan kelib chiqmaydi; ular B ni yoki l ni kvadratga oshirmaslik xatolariga (0,5 va 0,2 m/s) almashtirildi.",
      fizik="Model to‘g‘ri: barqaror harakatda B²l²v/R = mg.",
      mat=f"{TO}: 1 m/s; ikkinchi usul — quvvatlar balansi mgv = (Blv)²/R.",
      ifoda="0.01*10*0.1/(0.5**2*0.2**2)", birlik="m/s",
      xatolar=[("0.01*10*0.1/(0.5*0.2)", "Amper kuchida ham B, ham l ni kvadratga oshirmaslik"),
               ("0.01*10*0.1/(0.5**2*0.2)", "l ni kvadratga oshirmaslik"),
               ("0.01*10*0.1/(0.5*0.2**2)", "B ni kvadratga oshirmaslik")],
      t2="(0.01*10)/((0.5*0.2)**2/0.1)",
      y=Y("m = 0,01 kg, l = 0,2 m, R = 0,1 Ω, B = 0,5 T, g = 10 m/s².",
          "Barqaror tezlik v.",
          "Tezlik ortgan sari EYuK, tok va tormozlovchi Amper kuchi ortadi; Amper kuchi og‘irlik kuchiga tenglashganda tezlanish nolga aylanadi.",
          "E = Blv; I = E/R; F = BIl = B²l²v/R = mg.",
          "v = mgR/(B²l²) = 0,01·10·0,1/(0,25·0,04) = 1 m/s. Tekshirish: quvvat mgv = 0,1 W, issiqlik quvvati (Blv)²/R = 0,01/0,1 = 0,1 W.",
          "Barqaror rejimda og‘irlik kuchi quvvati to‘liq issiqlikka aylanadi — quvvatlar balansi tekshiruvning ikkinchi usuli."),
      rasm=ch(SV(480, 240,
                 xm(140, 50, 5, 3, q=40), xm(140, 195, 2, 1, q=40), xm(300, 195, 1, 1), L(160, 30, 160, 230, w=3), L(320, 30, 320, 230, w=3),
                 rezistor(160, 30, 320, 30, "R = 0,1 Ω", d=(0, -22)), L(150, 150, 330, 150, w=5, rang=U1),
                 AR(400, 120, 400, 180, "v", "v", dx=12, dy=0, anc="start"), AR(240, 156, 240, 200, "F", "mg", dx=10, dy=14, anc="start"),
                 olcham(160, 238, 320, 238, "l = 0,2 m", d=(0, -6)), T(420, 70, "B = 0,5 T", rang=BM, fs=14),
                 T(60, 150, "m = 10 g", fs=14)), "1-rasm"),
      chizma_izoh="qo‘shildi; asl variantlar qayta qurildi")

# ------------------------------------------------------------------ 19 — murakkablashtirildi
B.asl(19, "murakkablashtirildi", 4, "fzi_109", ["K1", "K3", "K8"], asl_daraja=2,
      integ="Harakatlanuvchi o‘tkazgichdagi EYuK + Yer magnit maydoni (fzi_104)",
      sabab="Asl savolda vertikal tashkil etuvchi tayyor berilgan edi (2-daraja); asl B (0 V) javobi asoslanmagan edi. Endi to‘liq induksiya va magnit qiyalik burchagi berilgan: qaysi tashkil etuvchi EYuK hosil qilishini o‘quvchi o‘zi aniqlaydi.",
      fizik="Asl javob (0,5 V) to‘g‘ri edi. Yangi model: gorizontal qanot gorizontal uchganda EYuK faqat B ning vertikal tashkil etuvchisidan hosil bo‘ladi (u uchish yo‘nalishiga bog‘liq emas).",
      mat="Yangi javob 0,416 V; ikkinchi usul — B sin 60° = B cos 30°.",
      savol=("Samolyot 720 km/soat tezlik bilan gorizontal uchmoqda, qanotlari uchlari orasidagi masofa 40 m. Shu joyda Yer "
             "magnit maydoni induksiyasi 6·10⁻⁵ T, induksiya vektori gorizont bilan 60° burchak hosil qiladi. Qanot uchlari "
             "orasidagi potensiallar farqini toping."),
      ifoda="6e-5*sin(radians(60))*40*720/3.6", birlik="V",
      xatolar=[("6e-5*cos(radians(60))*40*720/3.6", "gorizontal tashkil etuvchini olish"),
               ("6e-5*40*720/3.6", "to‘liq induksiyani olish — tashkil etuvchiga ajratmaslik"),
               ("6e-5*sin(radians(60))*40*720", "tezlikni km/soat da qoldirish")],
      t2="6e-5*cos(radians(30))*40*200",
      y=Y("v = 720 km/soat = 200 m/s, l = 40 m, B = 6·10⁻⁵ T, B va gorizont orasida 60°.",
          "Qanot uchlari orasidagi potensiallar farqi U.",
          "Qanot — maydonda harakatlanayotgan o‘tkazgich. Gorizontal tezlik va gorizontal qanot faqat B ning vertikal tashkil etuvchisi bilan EYuK hosil qiladi; gorizontal tashkil etuvchi qanot tekisligida yotgan v va l bilan ishtirok etmaydi.",
          "B_v = B sin 60°; U = B_v·l·v.",
          "B_v = 6·10⁻⁵·0,866 ≈ 5,2·10⁻⁵ T; U = 5,2·10⁻⁵·40·200 ≈ 0,416 V.",
          "EYuK = (v⃗ × B⃗)·l⃗ ko‘rinishida yozilsa, gorizontal parvoz uchun natija qaysi tomonga uchishdan qat’i nazar bir xil chiqadi — faqat vertikal tashkil etuvchi ishlaydi."),
      rasm=ch(SV(480, 220,
                 PG([(120, 92), (220, 84), (250, 92), (220, 100)], fill=ICH), PG([(150, 92), (185, 70), (200, 92)], fill=ICH),
                 AR(260, 92, 340, 92, "v", "v = 720 km/soat", dx=-30, dy=-12),
                 nuqtali(300, 150, 460, 150), Bstr(300, 150, 360, 150 + 103.9, None), yoy(300, 150, 40, -60, 0, nom="60°", nr=62),
                 T(370, 210, "B", rang=BM, anc="start"), T(150, 140, "qanotlar uchlari orasi 40 m", fs=14),
                 T(150, 165, "B = 6·10⁻⁵ T", fs=14, rang=BM), T(60, 30, "yon tomondan ko‘rinish", fs=13, anc="start")), "1-rasm"))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 5, "fzi_109", ["K3", "K7", "K8"], asl_daraja=3,
      integ="Aylanayotgan o‘tkazgichdagi EYuK + aylanma harakat kinematikasi (1-bo‘lim)",
      sabab="Asl savol (uchi atrofida aylanuvchi sterjen, E = BωL²/2) 3-daraja. Aylanish o‘qi sterjen uchidan 25 sm ga ko‘chirildi: ikkala yelka EYuK i bir-biriga qarshi ulanishini ko‘rish kerak.",
      fizik="Asl javob (3,14 V) to‘g‘ri edi. Yangi model: o‘qdan r masofadagi uchning o‘qqa nisbatan potensiali Bωr²/2; ikki uch potensiallari bir xil ishorali, farqi Bω(r₂² − r₁²)/2.",
      mat="Yangi javob 1,57 V; ikkinchi usul — Bω(r₂ − r₁)(r₂ + r₁)/2 = Bω·L·(sterjen o‘rtasining o‘qdan masofasi).",
      savol=("Uzunligi 1 m bo‘lgan metall sterjen induksiyasi 0,1 T bo‘lgan bir jinsli magnit maydonda, induksiya chiziqlariga "
             "perpendikulyar tekislikda sekundiga 10 marta aylanmoqda. Aylanish o‘qi sterjenga perpendikulyar va uning bir uchidan "
             "25 sm masofadan o‘tadi. Sterjen uchlari orasidagi potensiallar farqini toping."),
      ifoda="0.1*2*pi*10*(0.75**2-0.25**2)/2", birlik="V",
      xatolar=[("0.1*2*pi*10*(0.75**2+0.25**2)/2", "ikki yelka EYuK larini ketma-ket qo‘shiluvchi deb olish"),
               ("0.1*2*pi*10*1**2/2", "o‘q holatini hisobga olmay, uchi atrofida aylanish formulasini qo‘llash"),
               ("0.1*2*pi*10*(0.75-0.25)**2/2", "yelkalar farqini kvadratga oshirish: (r₂ − r₁)²")],
      t2="0.1*2*pi*10*(0.75-0.25)*(0.75+0.25)/2",
      y=Y("L = 1 m, B = 0,1 T, n = 10 ayl/s, o‘q bir uchdan r₁ = 0,25 m, ikkinchi uchdan r₂ = 0,75 m.",
          "Sterjen uchlari orasidagi potensiallar farqi U.",
          "Sterjen nuqtalari tezligi v = ωr. O‘qdan r masofagacha bo‘lgan kesmada EYuK E = Bωr²/2. Ikki yelka ham o‘qdan tashqariga qarab bir xil yo‘nalishda «haydaydi», shuning uchun ikkala uch o‘qqa nisbatan bir xil ishorali potensialga ega.",
          "ω = 2πn; E(r) = Bωr²/2; U = Bω(r₂² − r₁²)/2.",
          "ω ≈ 62,8 rad/s; E₂ = 0,1·62,8·0,5625/2 ≈ 1,767 V; E₁ = 0,1·62,8·0,0625/2 ≈ 0,196 V; U = 1,767 − 0,196 ≈ 1,57 V.",
          "Chegaraviy holatlar: o‘q sterjen o‘rtasida bo‘lsa U = 0, uchida bo‘lsa U = BωL²/2. Javob shu ikki qiymat orasida bo‘lishi kerak."),
      rasm=ch(SV(480, 240,
                 xm(40, 40, 11, 2, q=40), L(90, 130, 390, 130, w=5, rang=U1), nuqta(165, 130, "O", (0, 24)),
                 T(80, 136, "A", anc="end"), T(400, 136, "C", anc="start"), xm(40, 220, 11, 1, q=40),
                 olcham(90, 170, 165, 170, "25 sm", d=(0, 22)), olcham(165, 170, 390, 170, "75 sm", d=(0, 22)),
                 P("M262 62 A110 110 0 0 1 302 96", rang=S, w=1.6), AR(298, 92, 304, 100, "S", w=1.6),
                 T(330, 70, "n = 10 ayl/s", fs=14, anc="start"), T(470, 196, "B = 0,1 T", rang=BM, fs=14, anc="end")), "1-rasm"))

# ------------------------------------------------------------------ 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 4, "fzi_110", ["K1", "K3", "K6", "K8"], asl_daraja=1,
      integ="O‘zinduksiya + Om qonuni (zanjir qismi uchun)",
      sabab="Asl savol E = LΔI/Δt ga son qo‘yish (1-daraja); asl C (10 V) asoslanmagan edi. Endi g‘altak qarshilikli: voltmetr ham omik kuchlanishni, ham o‘zinduksiya EYuK ini «sezadi», ishoralarni to‘g‘ri qo‘shish kerak.",
      fizik="Asl javob (100 V) to‘g‘ri edi. Yangi model: g‘altak uchlaridagi kuchlanish U = Ir + L·ΔI/Δt (tok ortganda o‘zinduksiya EYuK i tokka qarshi).",
      mat="Yangi javob 14 V; tok o‘sish tezligi 10 A/s o‘zgarmas.",
      savol=("Induktivligi 0,2 H va chulg‘am qarshiligi 4 Ω bo‘lgan g‘altak reostat orqali manbaga ulangan. Reostat surgichini "
             "siljitib, g‘altakdagi tok 0,5 s davomida 0 dan 5 A gacha tekis oshirildi. Tok 3 A bo‘lgan paytda g‘altak uchlariga "
             "ulangan ideal voltmetr nimani ko‘rsatadi?"),
      ifoda="3*4+0.2*5/0.5", birlik="V",
      xatolar=[("3*4", "o‘zinduksiya EYuK ini hisobga olmay, faqat Ir ni olish"),
               ("0.2*5/0.5", "chulg‘am qarshiligini unutib, faqat o‘zinduksiya EYuK ini olish"),
               ("3*4-0.2*5/0.5", "o‘zinduksiya EYuK i ishorasini xato olish (tok ortganda ham ayirish)")],
      t2="4*3+0.2*(5-0)/0.5",
      y=Y("L = 0,2 H, r = 4 Ω, tok 0,5 s da 0 dan 5 A gacha tekis ortadi, I = 3 A.",
          "Voltmetr ko‘rsatishi U.",
          "Tok ortganda g‘altakda o‘zinduksiya EYuK i hosil bo‘ladi va Lens qoidasiga ko‘ra tok ortishiga qarshilik qiladi. Manba tomonidan g‘altakka berilgan kuchlanish chulg‘am qarshiligidagi tushuvni ham, o‘zinduksiya EYuK ini ham yengishi kerak.",
          "U = Ir + L·ΔI/Δt.",
          "ΔI/Δt = 5/0,5 = 10 A/s; L·ΔI/Δt = 2 V; Ir = 3·4 = 12 V; U = 14 V.",
          "Tok kamayayotgan bo‘lsa U = Ir − L|ΔI/Δt| bo‘lardi. G‘altak uchlaridagi kuchlanish tokka emas, uning o‘zgarish tezligiga ham bog‘liq ekanini unutmang."),
      rasm=ch(SV(480, 230,
                 manba(60, 40, 60, 190, "ε", d=(-30, 0)), L(60, 40, 120, 40), rezistor(120, 40, 260, 40, None),
                 AR(160, 64, 222, 18, "S", w=1.6), T(190, 82, "reostat", fs=13),
                 L(260, 40, 330, 40), galtak(330, 40, 330, 190, "L, r", d=(-36, 0)), L(60, 190, 330, 190),
                 tugun(330, 40), tugun(330, 190), L(330, 40, 420, 40), L(330, 190, 420, 190), L(420, 40, 420, 101), L(420, 129, 420, 190),
                 asbob(420, 115, "V"), AR(80, 205, 140, 205, "I", "I", dx=12, dy=5, anc="start"),
                 T(330, 220, "L = 0,2 H, r = 4 Ω", fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 22 — murakkablashtirildi
_Ik = "(12/(1+2*6/(2+6))*6/(2+6))"
B.asl(22, "murakkablashtirildi", 5, "fzi_111", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Magnit maydon energiyasi + parallel ulanish va Om qonuni (11-bo‘lim) + energiya saqlanishi",
      sabab="Asl savol ΔW = L(I₂² − I₁²)/2 (2-daraja). Endi g‘altak toki zanjirdan topiladi va kalit uzilgach energiya rezistor bilan chulg‘am o‘rtasida taqsimlanadi.",
      fizik="Asl javob (8 J) to‘g‘ri edi. Yangi model: barqaror holatda g‘altak faqat r_L qarshilik; kalit uzilgach g‘altak toki R va r_L orqali (ketma-ket) o‘tadi, issiqlik qarshiliklarga proporsional taqsimlanadi.",
      mat="Yangi javob 2,43 J; ikkinchi usul — W = LI²/2 = 3,24 J, Q_R = W·R/(R + r_L).",
      savol=("Chizmadagi zanjirda manba EYuK i 12 V, ichki qarshiligi 1 Ω; rezistor qarshiligi R = 6 Ω; g‘altak induktivligi "
             "0,5 H, chulg‘am qarshiligi 2 Ω. Kalit uzoq vaqt yopiq turgandan so‘ng uzildi. Kalit uzilgandan keyin rezistorda "
             "qancha issiqlik ajraladi?"),
      ifoda=f"0.5*{_Ik}**2/2*6/(6+2)", birlik="J",
      xatolar=[(f"0.5*{_Ik}**2/2", "g‘altakning butun energiyasi rezistorda ajraladi deb, chulg‘am qarshiligini unutish"),
               (f"0.5*{_Ik}**2/2*2/(6+2)", "energiya ulushini teskari olish — bu chulg‘amdagi issiqlik"),
               ("0.5*(12/(1+1.5))**2/2*6/8", "g‘altak toki o‘rniga manbadan o‘tuvchi umumiy tokni olish")],
      t2="(0.5*3.6**2/2)*6/(6+2)",
      y=Y("ε = 12 V, r = 1 Ω, R = 6 Ω, L = 0,5 H, r_L = 2 Ω; kalit manba zanjirida.",
          "Kalit uzilgandan keyin rezistorda ajralgan issiqlik Q_R.",
          "O‘zgarmas tokda g‘altak oddiy r_L qarshilik kabi; R va g‘altak parallel. Kalit uzilganda manba ajraladi, g‘altak toki sakramasdan R va r_L dan iborat berk zanjirda so‘nadi; magnit maydon energiyasi issiqlikka aylanadi.",
          "R_par = Rr_L/(R + r_L); I = ε/(R_par + r); I_L = U/r_L; W = LI_L²/2; Q_R = W·R/(R + r_L).",
          "R_par = 1,5 Ω, I = 12/2,5 = 4,8 A, U = 7,2 V, I_L = 3,6 A. W = 0,5·12,96/2 = 3,24 J. Q_R = 3,24·6/8 ≈ 2,43 J.",
          "Ketma-ket qarshiliklarda tok bir xil, shuning uchun issiqlik qarshiliklarga proporsional taqsimlanadi. Kalit uzilganda rezistordagi tok yo‘nalishi teskariga o‘zgaradi, kattaligi esa sakrab 3,6 A bo‘ladi."),
      rasm=ch(SV(480, 240,
                 manba(70, 50, 70, 200, "ε, r", d=(-36, 0)), L(70, 50, 140, 50), kalit_g(140, 50, 190, ochiq=False, nom="K"),
                 L(190, 50, 400, 50), L(70, 200, 400, 200), tugun(260, 50), tugun(260, 200),
                 rezistor(260, 50, 260, 200, "R", d=(24, 0)), galtak(400, 50, 400, 200, "L", d=(-28, -14)),
                 T(420, 130, "2 Ω", fs=14, anc="start"), T(240, 232, "ε = 12 V, r = 1 Ω, R = 6 Ω, L = 0,5 H", fs=13)), "1-rasm"))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
_L23 = "(4*pi*1e-7*500**2*1e-3/0.25*1e3)"
B.asl(23, "murakkablashtirildi", 5, "fzi_110", ["K1", "K3", "K7", "K8"], asl_daraja=1,
      integ="Solenoid induktivligi + geometrik bog‘lanishlar (o‘ramlar soni, uzunlik, yuz)",
      sabab="Asl savol L = μ₀N²S/l ga son qo‘yish (1-daraja); asl C (0,314 mH) va D (5,03 mH) asoslanmagan edi. Endi sim qayta o‘raladi: N, S va l bir vaqtda o‘zgaradi, o‘quvchi ularning bog‘lanishini topishi kerak.",
      fizik="Asl javob (1,26 mH) to‘g‘ri edi. Yangi model: sim uzunligi o‘zgarmas, o‘ram uzunligi πD — diametr 2 marta kichik bo‘lsa N 2 marta ortadi; qadam o‘zgarmagani uchun l ham 2 marta ortadi; S 4 marta kamayadi.",
      mat="Yangi javob 0,628 mH; ikkinchi usul — L₂/L₁ = 2²·(1/4)/2 = 1/2.",
      savol=("Uzunligi 25 sm, ko‘ndalang kesim yuzi 10 sm² bo‘lgan o‘zaksiz solenoidda 500 ta o‘ram bor. Solenoid simi yechib "
             "olinib, diametri 2 marta kichik karkasga bir qatlam qilib, o‘ramlar qadamini o‘zgartirmasdan qayta o‘raldi. "
             "Yangi solenoid induktivligini toping. μ₀ = 4π·10⁻⁷ H/m."),
      ifoda=f"{_L23}/2", birlik="mH",
      xatolar=[(f"{_L23}", "o‘ramlar soni va kesim yuzi o‘zgarishlari bir-birini yo‘qotadi deb, uzunlik ortishini unutish"),
               (f"{_L23}*2", "kesim yuzi kamayishini hisobga olmaslik"),
               (f"{_L23}/4", "induktivlikni N ga (N² ga emas) proporsional deb olish")],
      t2="4*pi*1e-7*1000**2*(1e-3/4)/0.5*1e3",
      y=Y("l₁ = 0,25 m, S₁ = 10⁻³ m², N₁ = 500; sim o‘sha, diametr 2 marta kichik, qadam o‘zgarmagan.",
          "Yangi solenoid induktivligi L₂.",
          "Solenoid induktivligi L = μ₀N²S/l. Sim uzunligi Nπ D o‘zgarmaydi — diametr kamaysa o‘ramlar soni ortadi; qadam o‘zgarmasa solenoid uzunligi o‘ramlar soniga proporsional.",
          "N₂ = 2N₁; S₂ = S₁/4; l₂ = 2l₁; L₂/L₁ = (N₂/N₁)²·(S₂/S₁)/(l₂/l₁).",
          "L₁ = 4π·10⁻⁷·250 000·10⁻³/0,25 ≈ 1,26 mH. L₂/L₁ = 4·(1/4)/2 = 1/2; L₂ ≈ 0,628 mH.",
          "Qayta o‘rash masalalarida o‘zgarmas kattalikni (sim uzunligi, qadam) toping va qolganlarini unga bog‘lang. Induktivlik N² ga proporsional: har bir o‘ram maydonni ham hosil qiladi, ham undan o‘tuvchi oqimni sezadi."),
      rasm=ch(SV(480, 230,
                 gal(40, 180, 90, ry=46, n=10), olcham(40, 30, 180, 30, "l₁ = 25 sm"), T(110, 165, "N₁ = 500, S₁ = 10 sm²", fs=14),
                 AR(205, 90, 255, 90, "S"), T(230, 75, "sim", fs=13),
                 gal(275, 465, 90, ry=23, n=19), olcham(275, 45, 465, 45, "l₂ = ?"), T(370, 140, "diametr 2 marta kichik", fs=14),
                 T(370, 165, "qadam o‘sha", fs=14)), "1-rasm"))

# ------------------------------------------------------------------ 24 — murakkablashtirildi (grafik saqlandi)
B.asl(24, "murakkablashtirildi", 5, "fzi_109", ["K4", "K6", "K2"], asl_daraja=3,
      integ="Grafik tahlil + Faradey qonuni + Joul–Lens qonuni (11-bo‘lim)",
      sabab="Asl savol (grafikdan eng katta qiyalik) 3-daraja; asl A (0 V) asoslanmagan edi. Grafik saqlanib, rezistorda ajraladigan to‘liq issiqlik so‘raldi: har bir bosqich EYuK i alohida topilib, issiqliklar qo‘shiladi.",
      fizik="Asl javob (0,2 V) to‘g‘ri edi. Yangi model: 0–2 s da E = 0,1 V, 2–4 s da 0, 4–5 s da 0,2 V, 5–6 s da 0; issiqlik ishorasiz qo‘shiladi.",
      mat="Yangi javob 6 mJ; ikkinchi usul — Σ(E²/R)Δt bo‘laklarga ajratib qayta hisoblandi.",
      savol=("50 o‘ramli g‘altak uchlari 10 Ω li rezistorga ulangan (g‘altak qarshiligi hisobga olinmaydi). G‘altakning har bir "
             "o‘rami orqali o‘tayotgan magnit oqimining vaqtga bog‘liqlik grafigi berilgan. 0–6 s davomida rezistorda qancha "
             "issiqlik ajraladi?"),
      ifoda="((50*2e-3)**2*2+(50*4e-3)**2*1)/10*1e3", birlik="mJ",
      xatolar=[("(50*4e-3)**2*1/10*1e3", "faqat EYuK eng katta bo‘lgan 4–5 s oralig‘ini hisobga olish"),
               ("(50*4e-3)**2*3/10*1e3", "eng katta EYuK ni oqim o‘zgargan butun vaqt (3 s) davomida o‘zgarmas deb olish"),
               ("abs((50*2e-3)**2*2-(50*4e-3)**2*1)/10*1e3", "teskari yo‘nalishdagi tok issiqligini ayirish (issiqlikni ishorali qo‘shish)")],
      t2="(0.1**2/10*2+0.2**2/10*1)*1000",
      y=Y("N = 50, R = 10 Ω; grafik: 0–2 s da Φ 0 dan 4 mWb gacha, 2–4 s da 4 mWb, 4–5 s da 4 dan 0 gacha, 5–6 s da 0.",
          "0–6 s da rezistorda ajralgan issiqlik Q.",
          "EYuK oqim grafigining qiyaligiga proporsional: E = N|ΔΦ/Δt|. Har bir bosqichda EYuK o‘zgarmas; issiqlik Joul–Lens qonuni bilan topiladi va tok yo‘nalishidan qat’i nazar qo‘shiladi.",
          "E = N|ΔΦ/Δt|; Q = (E²/R)·Δt.",
          "0–2 s: E = 50·2·10⁻³ = 0,1 V, Q₁ = 0,01/10·2 = 2 mJ. 2–4 s va 5–6 s: E = 0. 4–5 s: E = 50·4·10⁻³ = 0,2 V, Q₂ = 0,04/10·1 = 4 mJ. Q = 6 mJ.",
          "Issiqlik E² ga proporsional: oqim ikki marta tez o‘zgarsa, bir xil oqim o‘zgarishida ham issiqlik ikki marta ko‘p ajraladi (vaqt yarmiga qisqarsa ham)."))

# ------------------------------------------------------------------ 25 — murakkablashtirildi (grafik saqlandi)
B.asl(25, "murakkablashtirildi", 5, "fzi_110", ["K4", "K3", "K8"], asl_daraja=3,
      integ="Grafik tahlil + o‘zinduksiya + Om qonuni (zanjir qismi)",
      sabab="Asl savol (eng katta qiyalikni topish) 3-daraja; asl B (0,333 V) asoslanmagan edi. Chulg‘am qarshiligi qo‘shildi: kuchlanish Ir va L·ΔI/Δt yig‘indisi, ishoralar bosqichlarda turlicha — eng katta qiymat eng tik qiyalikda emas.",
      fizik="Asl javob (2 V) to‘g‘ri edi. Yangi model: U = Ir + L·ΔI/Δt; 0–2 s oxirida 3 V, 2–6 s da 2 V, 6–7 s da 0 dan −2 V gacha.",
      mat="Yangi javob 3 V; har bir bosqich chegaralarida qayta hisoblandi.",
      savol=("Induktivligi 0,5 H va chulg‘am qarshiligi 0,5 Ω bo‘lgan g‘altakdagi tok kuchining vaqtga bog‘liqlik grafigi "
             "berilgan. 0–8 s oralig‘ida g‘altak uchlaridagi kuchlanishning eng katta modulini toping."),
      ifoda="4*0.5+0.5*4/2", birlik="V",
      xatolar=[("0.5*4/1", "faqat o‘zinduksiya EYuK ini olib, eng tik qiyalikni (6–7 s) tanlash"),
               ("4*0.5+0.5*4/1", "6–7 s boshida Ir va o‘zinduksiya EYuK ini ishorasini hisobga olmay qo‘shish"),
               ("0.5*4/2", "faqat 0–2 s dagi o‘zinduksiya EYuK ini olish, chulg‘am qarshiligini unutish")],
      t2="max(abs(4*0.5+0.5*2), abs(0*0.5-0.5*4), abs(4*0.5))",
      y=Y("L = 0,5 H, r = 0,5 Ω; grafik: 0–2 s da I 0 dan 4 A gacha, 2–6 s da 4 A, 6–7 s da 4 dan 0 gacha, 7–8 s da 0.",
          "G‘altak uchlaridagi kuchlanishning eng katta moduli |U|_max.",
          "Real g‘altak — induktivlik va qarshilikning ketma-ket ulanishi: U = Ir + L·ΔI/Δt. Tok ortganda ikki had qo‘shiladi, kamayganda o‘zinduksiya hadi manfiy.",
          "U = Ir + L·ΔI/Δt.",
          "0–2 s: ΔI/Δt = 2 A/s, U = 0,5I + 1, t = 2 s da 3 V. 2–6 s: U = 4·0,5 = 2 V. 6–7 s: ΔI/Δt = −4 A/s, U = 0,5I − 2, ya’ni 0 dan −2 V gacha. 7–8 s: 0. |U|_max = 3 V.",
          "Eng tik qiyalik eng katta o‘zinduksiya EYuK ini beradi, lekin kuchlanish modulining eng kattasi ishoralarga bog‘liq: tok kamayayotganda Ir va L·ΔI/Δt bir-birini qisman yo‘qotadi."))

# ------------------------------------------------------------------ 26 — murakkablashtirildi
B.asl(26, "murakkablashtirildi", 4, "fzi_107", ["K1", "K3", "K2"], asl_daraja=1,
      integ="Moddaning magnit xossalari + solenoid maydoni (fzi_104)",
      sabab="Asl savol μ = B/B₀ bitta bo‘lish (1-daraja); asl C (2 400) asoslanmagan edi. Endi B₀ berilmagan: uni solenoid parametrlaridan hisoblash va ferromagnetik o‘zak rolini tushunish kerak.",
      fizik="Asl javob (600) to‘g‘ri edi. Yangi model: o‘zaksiz solenoidda B₀ = μ₀NI/l, o‘zak bilan B = μB₀.",
      mat="Yangi javob ≈ 477; ikkinchi usul — μ = Bl/(μ₀NI).",
      savol=("Uzunligi 50 sm, 500 o‘ramli uzun solenoid ichiga temir o‘zak kiritilgan. Chulg‘amdan 2 A tok o‘tganda o‘zak ichidagi "
             "magnit induksiya 1,2 T bo‘ldi. Shu holatda temirning magnit singdiruvchanligini toping. μ₀ = 4π·10⁻⁷ H/m."),
      ifoda="1.2/(4*pi*1e-7*500*2/0.5)", birlik="",
      xatolar=[("1.2/(4*pi*1e-7*500*2)", "B₀ ni hisoblashda solenoid uzunligiga bo‘lishni unutish"),
               ("(4*pi*1e-7*500*2/0.5)/1.2", "nisbatni teskari olish: B₀/B"),
               ("1.2/(4*pi*1e-7)", "B ni μ₀ ga bo‘lish — o‘ramlar zichligi va tokni unutish")],
      t2="1.2*0.5/(4*pi*1e-7*1000)",
      y=Y("l = 0,5 m, N = 500, I = 2 A, o‘zak bilan B = 1,2 T.",
          "Temirning magnit singdiruvchanligi μ.",
          "Magnit singdiruvchanlik moddadagi induksiya xuddi shu tokdagi vakuumdagi induksiyadan necha marta katta ekanini ko‘rsatadi. Vakuumdagi (o‘zaksiz) maydon solenoid formulasidan topiladi.",
          "B₀ = μ₀NI/l; μ = B/B₀.",
          "B₀ = 4π·10⁻⁷·500·2/0,5 ≈ 2,51·10⁻³ T; μ = 1,2/2,51·10⁻³ ≈ 477.",
          "Ferromagnetiklarda μ yuzlab-minglab marta katta, lekin o‘zgarmas emas — tok ortishi bilan to‘yinish tufayli kamayadi. Shuning uchun «shu holatda» degan aniqlik muhim."),
      rasm=ch(SV(480, 220,
                 R(70, 75, 340, 50, fill="#C9CCD8", rang=S), T(240, 210, "kulrang — temir o‘zak", fs=14),
                 gal(85, 395, 100, ry=42, n=16, rang=S), L(85, 142, 85, 185), L(395, 142, 395, 185), L(85, 185, 210, 185), L(270, 185, 395, 185),
                 AR(270, 185, 222, 185, "I", "I = 2 A", dx=0, dy=-10),
                 olcham(85, 28, 395, 28, "l = 50 sm, N = 500")), "1-rasm"))

# ------------------------------------------------------------------ 27 — murakkablashtirildi
_W27 = "((1.6e-19*1*0.5)**2/(2*1.67e-27))"
B.asl(27, "murakkablashtirildi", 5, "fzi_106", ["K3", "K6", "K7"], asl_daraja=3,
      integ="Lorens kuchi + elektr maydon ishi (fzi_082) + siklotron ishlash tamoyili",
      sabab="Asl savol (E = (eBR)²/(2m)) 3-daraja; asl B (5,99 MeV) asoslanmagan edi. Endi tezlatuvchi kuchlanish berilib, aylanishlar soni so‘raladi: o‘quvchi bir aylanishda proton tirqishdan ikki marta o‘tishini tushunishi kerak.",
      fizik="Asl javob (12 MeV) to‘g‘ri edi. Yangi model: chiqishdagi energiya (eBR)²/(2m) ≈ 12 MeV; har aylanishda energiya 2eU = 40 keV ga ortadi.",
      mat="Yangi javob 299 (299,4); ikkinchi usul — N = B²R²e/(4mU).",
      savol=("Siklotron magnit maydoni induksiyasi 1 T, duantlar radiusi 0,5 m, duantlar orasidagi tezlatuvchi kuchlanish "
             "amplitudasi 20 kV. Proton har safar tirqishdan kuchlanish amplitudasida o‘tadi deb hisoblab, u siklotrondan "
             "chiqquncha nechta to‘liq aylanish qilishini toping (boshlang‘ich energiya hisobga olinmaydi). "
             "e = 1,6·10⁻¹⁹ C, m_p = 1,67·10⁻²⁷ kg."),
      ifoda=f"{_W27}/(2*1.6e-19*2e4)", yoz=lambda x: f"{int(x)}",
      xatolar=[(f"{_W27}/(1.6e-19*2e4)", "bir aylanishda proton tirqishdan bir marta o‘tadi deb olish"),
               (f"4*{_W27}/(2*1.6e-19*2e4)", "duant radiusi o‘rniga diametrini qo‘yish"),
               (f"{_W27}/(4*1.6e-19*2e4)", "bir aylanishda proton to‘rt marta tezlanadi deb hisoblash")],
      t2="(1*0.5)**2*1.6e-19/(4*1.67e-27*2e4)",
      y=Y("B = 1 T, R = 0,5 m, U = 2·10⁴ V, e = 1,6·10⁻¹⁹ C, m = 1,67·10⁻²⁷ kg.",
          "To‘liq aylanishlar soni N.",
          "Duantlar ichida proton faqat magnit maydonda yarim aylana chizadi (Lorens kuchi ish bajarmaydi), tirqishda esa elektr maydon uni tezlatadi. Bir aylanishda proton tirqishdan ikki marta o‘tadi. Eng katta radius — duant radiusi.",
          "R = mv/(eB) ⇒ W = (eBR)²/(2m); bir aylanishda ΔW = 2eU; N = W/(2eU).",
          "W = (1,6·10⁻¹⁹·1·0,5)²/(2·1,67·10⁻²⁷) ≈ 1,92·10⁻¹² J ≈ 12 MeV. ΔW = 2·20 keV = 40 keV. N = 12 000/40 ≈ 299,4 — demak 299 ta to‘liq aylanish.",
          "Yakuniy energiya tezlatuvchi kuchlanishga bog‘liq emas — kuchlanish faqat aylanishlar sonini belgilaydi: U kamaysa, proton ko‘proq aylanadi, lekin chiqishdagi energiya o‘sha."),
      rasm=ch(SV(480, 240,
                 P("M230 30 A90 90 0 0 0 230 210 Z", fill=ICH), P("M250 30 A90 90 0 0 1 250 210 Z", fill=ICH),
                 nm(175, 75, 2, 3, q=45), nm(285, 75, 2, 3, q=45),
                 P("M240 120 A10 10 0 0 1 240 140 A20 20 0 0 1 240 100 A30 30 0 0 1 240 160 A40 40 0 0 1 240 80 A50 50 0 0 1 240 180 A60 60 0 0 1 240 60",
                   rang=VK, w=1.6, dash="5 3"),
                 olcham(250, 225, 340, 225, "R = 0,5 m", d=(0, -6)), T(80, 40, "B = 1 T", rang=BM, fs=14, anc="start"),
                 T(400, 120, "U = 20 kV", fs=14, anc="start"),
                 T(80, 210, "duantlar", fs=13, anc="start")), "1-rasm"))

# ------------------------------------------------------------------ 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 5, "fzi_105", ["K1", "K3", "K6", "K7"], asl_daraja=2,
      integ="Tokli ramkaga ta’sir (aylantiruvchi moment) + Amper kuchi ishi A = IΔΦ (fzi_108)",
      sabab="Asl savol M = NBIS (2-daraja); asl B (0,01 N·m) va C (0,04 N·m) asoslanmagan edi. Endi ramka burchak ostida qo‘yib yuboriladi: barqaror muvozanat holatini tok yo‘nalishidan aniqlab, Amper kuchlari ishini oqim o‘zgarishi orqali topish kerak.",
      fizik="Asl javob (0,02 N·m) to‘g‘ri edi. Yangi model: chizmadagi tok yo‘nalishi bo‘yicha (o‘ng parma) ramka normali B bilan 60° hosil qiladi; barqaror muvozanatda normal B bo‘ylab yo‘naladi; A = NIΔΦ.",
      mat="Yangi javob 0,01 J; ikkinchi usul — A = NIBS(1 − cos 60°).",
      savol=("100 o‘ramli, yuzi 20 sm² bo‘lgan ramkadan 0,5 A tok o‘tmoqda. Ramka induksiyasi 0,2 T bo‘lgan gorizontal bir jinsli "
             "magnit maydonda induksiyaga perpendikulyar o‘q atrofida erkin aylana oladi. Boshlang‘ich holatda ramka tekisligi "
             "induksiya chiziqlari bilan 30° burchak hosil qiladi, tok yo‘nalishi chizmada ko‘rsatilgan. Ramka qo‘yib yuborilib, "
             "barqaror muvozanat holatiga kelguncha Amper kuchlari qancha ish bajaradi?"),
      ifoda="100*0.5*0.2*20e-4*(1-cos(radians(60)))", birlik="J",
      xatolar=[("100*0.2*0.5*20e-4*sin(radians(60))", "boshlang‘ich aylantiruvchi moment qiymatini ish deb olish"),
               ("100*0.5*0.2*20e-4", "ramka parallel holatdan perpendikulyar holatga buriladi deb, ΔΦ = BS olish"),
               ("100*0.5*0.2*20e-4*(1-cos(radians(120)))", "normal yo‘nalishini teskari aniqlash: B bilan 120° deb olish")],
      t2="100*0.5*(0.2*20e-4-0.2*20e-4*cos(pi/3))",
      y=Y("N = 100, S = 2·10⁻³ m², I = 0,5 A, B = 0,2 T; ramka tekisligi B bilan 30°, tok yo‘nalishi chizmada.",
          "Barqaror muvozanatgacha Amper kuchlari ishi A.",
          "Ramka normalining yo‘nalishi tok yo‘nalishidan o‘ng parma qoidasi bilan aniqlanadi; chizmada normal B bilan 60° hosil qiladi. Aylantiruvchi moment normalni B tomonga buradi; barqaror muvozanatda normal B bo‘ylab yo‘nalgan va ramka orqali oqim eng katta. Tok o‘zgarmas bo‘lsa, Amper kuchlari ishi A = NIΔΦ.",
          "Φ = BS cos α; A = NI(Φ₂ − Φ₁) = NIBS(1 − cos 60°).",
          "BS = 0,2·0,002 = 4·10⁻⁴ Wb; Φ₁ = 2·10⁻⁴ Wb, Φ₂ = 4·10⁻⁴ Wb; A = 100·0,5·2·10⁻⁴ = 0,01 J.",
          "Tokli ramka magnit maydonda o‘zidan o‘tuvchi oqim eng katta bo‘ladigan holatga intiladi. Tok yo‘nalishi teskari bo‘lsa, normal 120° da bo‘lib, ramka boshqa tomonga buriladi va ish 0,03 J bo‘lardi."),
      rasm=ch(SV(480, 230,
                 *[Bstr(30, y, 450, y) for y in (30, 200)], T(455, 20, "B", rang=BM, anc="end"),
                 L(240 - 80 * 0.866, 115 + 80 * 0.5, 240 + 80 * 0.866, 115 - 80 * 0.5, w=4, rang=U1),
                 sim(240 + 80 * 0.866, 115 - 80 * 0.5, True, r=11), sim(240 - 80 * 0.866, 115 + 80 * 0.5, False, r=11),
                 nuqtali(240, 115, 380, 115), yoy(240, 115, 50, 0, 30, nom="30°", nr=72), nuqta(240, 115, "O", (-6, 22)),
                 T(320, 75, "I", rang=TK, anc="start"), T(160, 175, "I", rang=TK, anc="end"),
                 T(70, 90, "N = 100", fs=14, anc="start"), T(70, 112, "S = 20 sm²", fs=14, anc="start"),
                 T(330, 170, "I = 0,5 A", fs=14, anc="start"), T(330, 192, "B = 0,2 T", fs=14, anc="start", rang=BM)), "1-rasm"),
      chizma_izoh="qo‘shildi: ramka yon tomondan; • — tok bizga qarab, × — bizdan uzoqlashadi; O — aylanish o‘qi")

# ------------------------------------------------------------------ 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 4, "fzi_111", ["K1", "K3", "K2", "K8"], asl_daraja=1,
      integ="Magnit maydon energiyasi zichligi + hajm (geometriya); MRT tomografi — hayotiy vaziyat",
      sabab="Asl savol w = B²/(2μ₀) ga son qo‘yish (1-daraja); asl C (1,99·10⁵ J/m³) asoslanmagan edi. Real qurilma — MRT magniti olindi: energiya zichligidan to‘liq energiyaga o‘tish va natijani baholash talab etiladi.",
      fizik="Asl javob (3,98·10⁵ J/m³) to‘g‘ri edi. Yangi model: g‘altak ichida maydon bir jinsli, tashqarisidagi maydon hisobga olinmaydi.",
      mat="Yangi javob 3,04·10⁵ J; ikkinchi usul — B²R²l/(8·10⁻⁷).",
      savol=("Tibbiy MRT tomografi o‘ta o‘tkazuvchan g‘altagi ichida induksiyasi 1,5 T bo‘lgan bir jinsli magnit maydon hosil "
             "qilinadi. Maydon sohasini diametri 60 sm va uzunligi 1,2 m bo‘lgan silindr deb hisoblab, unda to‘plangan magnit "
             "maydon energiyasini toping. μ₀ = 4π·10⁻⁷ H/m."),
      ifoda="1.5**2/(2*4*pi*1e-7)*pi*0.3**2*1.2", birlik="J",
      xatolar=[("1.5**2/(4*pi*1e-7)*pi*0.3**2*1.2", "energiya zichligi formulasida 1/2 ni unutish"),
               ("1.5**2/(2*4*pi*1e-7)*pi*0.6**2*1.2", "silindr hajmida diametrni radius o‘rniga qo‘yish"),
               ("1.5/(2*4*pi*1e-7)*pi*0.3**2*1.2", "induksiyani kvadratga oshirmaslik")],
      t2="1.5**2/(8e-7)*0.3**2*1.2",
      y=Y("B = 1,5 T, D = 0,6 m (R = 0,3 m), l = 1,2 m, μ₀ = 4π·10⁻⁷ H/m.",
          "Maydon energiyasi W.",
          "Magnit maydon energiyasi maydon egallagan hajmda taqsimlangan; bir jinsli maydonda W = w·V.",
          "w = B²/(2μ₀); V = πR²l; W = wV.",
          "w = 2,25/(2·4π·10⁻⁷) ≈ 8,95·10⁵ J/m³; V = π·0,09·1,2 ≈ 0,339 m³; W ≈ 3,04·10⁵ J.",
          "Bu taxminan 300 kJ — ikki tonnalik avtomobilni 15 m balandlikka ko‘tarishga yetadi. Shuning uchun o‘ta o‘tkazuvchanlik yo‘qolganda (kvench) energiya xavfsiz chiqarilishi kerak."),
      rasm=ch(SV(480, 210,
                 "<ellipse cx='100' cy='105' rx='28' ry='75' stroke='#1C1F3A' stroke-width='2' fill='#E8ECF8'/>",
                 L(100, 30, 380, 30), L(100, 180, 380, 180),
                 "<ellipse cx='380' cy='105' rx='28' ry='75' stroke='#1C1F3A' stroke-width='2' fill='none' stroke-dasharray='5 4'/>",
                 *[Bstr(140, y, 340, y) for y in (75, 105, 135)], T(240, 64, "B = 1,5 T", rang=BM, fs=14),
                 olcham(100, 200, 380, 200, "1,2 m", d=(0, -6)), olcham(440, 30, 440, 180, "60 sm", d=(-4, -82))), "1-rasm"))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 5, "fzi_109", ["K3", "K7", "K8"], asl_daraja=4,
      integ="Elektromagnit induksiya + Joul–Lens qonuni (fzi_094) + harakatni bosqichlarga ajratish",
      sabab="Asl savol (ramkani maydondan chiqarish) 4-daraja, ammo asl A (0,01 J) va B (0,2 J) asoslanmagan edi. Maydon ramkadan tor tasma qilindi: o‘quvchi qaysi bosqichlarda oqim o‘zgarishini o‘zi aniqlashi kerak — o‘rta bosqichda ramka maydonda bo‘lsa ham tok yo‘q.",
      fizik="Asl javob (0,1 J) to‘g‘ri edi. Yangi model: a > d; oqim faqat ramkaning oldingi tomoni tasmada bo‘lganda (kirish, d yo‘l) va orqa tomoni tasmada bo‘lganda (chiqish, d yo‘l) o‘zgaradi; oraliqda oqim Bad o‘zgarmas.",
      mat="Yangi javob 0,12 J; ikkinchi usul — Q = B²a²v·2d/R.",
      savol=("Tomoni 10 sm, qarshiligi 0,01 Ω bo‘lgan kvadrat ramka kengligi 6 sm bo‘lgan, chegaralari parallel tasma "
             "shaklidagi magnit maydon sohasidan 1 m/s o‘zgarmas tezlik bilan to‘liq o‘tkazildi. Induksiya 1 T, u ramka "
             "tekisligiga perpendikulyar; ramka tomonlari maydon chegaralariga parallel. Ramkada jami qancha issiqlik ajraladi?"),
      ifoda="(1*0.1*1)**2/0.01*(2*0.06/1)", birlik="J",
      xatolar=[("(1*0.1*1)**2/0.01*(2*0.1/1)", "kirish va chiqish bosqichlari ramka tomoni a ga teng yo‘lda davom etadi deb olish"),
               ("(1*0.1*1)**2/0.01*((0.1+0.06)/1)", "ramka maydonga kirgandan to‘liq chiqquncha butun vaqt davomida tok bor deb hisoblash"),
               ("(1*0.1*1)**2/0.01*(0.06/1)", "faqat kirish bosqichini hisobga olish")],
      t2="1**2*0.1**2*1*2*0.06/0.01",
      y=Y("a = 0,1 m, R = 0,01 Ω, tasma kengligi d = 0,06 m, B = 1 T, v = 1 m/s.",
          "Ramkada ajralgan to‘liq issiqlik Q.",
          "Induksiya toki faqat ramka orqali oqim o‘zgarganda bor. Ramka tasmadan keng (a > d): oldingi tomoni tasmani kesib o‘tayotganda oqim ortadi; oldingi tomon chiqib, orqa tomon hali kirmaganda oqim Bad o‘zgarmas — tok yo‘q; orqa tomon tasmani kesib o‘tganda oqim kamayadi.",
          "E = Bav; P = E²/R; tokli bosqichlar vaqti t = 2d/v; Q = Pt.",
          "E = 1·0,1·1 = 0,1 V; P = 0,01/0,01 = 1 W; t = 2·0,06/1 = 0,12 s; Q = 0,12 J.",
          "Har doim «oqim qachon o‘zgaradi?» deb so‘rang: maydon ichida turgan ramkada ham oqim o‘zgarmasa, tok bo‘lmaydi. Tekshiruv: tashqi kuch ishi F·2d = (B²a²v/R)·2d = 0,12 J — issiqlikka teng."),
      rasm=ch(SV(480, 240,
                 R(270, 20, 60, 180, rang="#B9A6EE", fill="none", sw=1.2), *[maydon_x(300, y, r=6, rang=BM) for y in (45, 85, 125, 165)],
                 L(270, 20, 270, 200, w=1.5, dash="6 4"), L(330, 20, 330, 200, w=1.5, dash="6 4"),
                 R(80, 60, 100, 100, rang=U1, fill="none", sw=3), AR(190, 110, 245, 110, "v", "v = 1 m/s", dx=-26, dy=-12),
                 olcham(80, 178, 180, 178, "a = 10 sm", d=(0, 18)), olcham(270, 214, 330, 214, "d = 6 sm", d=(0, 20)),
                 T(130, 50, "R = 0,01 Ω", fs=14), T(400, 110, "B = 1 T", rang=BM, fs=14, anc="start")), "1-rasm"))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Tajribada neodim magnit N qutbini pastga qaratib vertikal mis quvur ichiga tashlandi; u quvurda bir xil plastik "
         "quvurdagidan ancha sekin, deyarli tekis tushdi. Magnitdan yuqoridagi va pastdagi quvur kesimlarida (yuqoridan "
         "qaralganda) induksiya toklari qanday yo‘nalgan?"),
        "fzi_109", ["K5", "K1", "K3"], daraja=5,
        var={"A": "yuqorida — soat mili bo‘yicha, pastda — soat miliga teskari",
             "B": "yuqorida — soat miliga teskari, pastda — soat mili bo‘yicha",
             "C": "ikkalasida ham soat mili bo‘yicha",
             "D": "ikkalasida ham soat miliga teskari"}, kalit="A",
        xato={"B": "Lens qoidasini teskari qo‘llash: induksiya toki maydoni oqim o‘zgarishiga emas, oqimning o‘ziga qarshi deb olish",
              "C": "pastdagi kesimda ham oqim kamayadi deb o‘ylash — magnit yaqinlashayotganini hisobga olmaslik",
              "D": "yuqoridagi kesimda ham oqim ortadi deb o‘ylash — magnit uzoqlashayotganini hisobga olmaslik"},
        t2=None, integ="Lens qoidasi + o‘ng parma qoidasi + tajriba (mis quvurda magnitning sekin tushishi)",
        sabab="fzi_109 dagi savollarda Lens qoidasi bo‘yicha induksiya toki yo‘nalishi hech tekshirilmagan edi; K5 (tajriba) kompetensiyasi bo‘limda yo‘q edi.",
        y=Y("Magnit N qutbi pastda, mis quvurda pastga tushmoqda; kesimlar yuqoridan kuzatiladi.",
            "Magnitdan yuqoridagi va pastdagi kesimlardagi induksiya toklarining yo‘nalishi.",
            "Mis quvurni ko‘plab halqalar to‘plami deb qaraymiz. Magnit maydon chiziqlari N qutbdan chiqib S qutbga kiradi: magnit o‘qi yaqinida ham ostida, ham ustida chiziqlar pastga yo‘nalgan. Magnit yaqinlashayotgan (pastdagi) halqada pastga yo‘nalgan oqim ortadi, uzoqlashayotgan (yuqoridagi) halqada kamayadi.",
            "Lens qoidasi: induksiya toki maydoni oqim o‘zgarishiga qarshilik qiladi. O‘ng parma: yuqoridan qaraganda soat miliga teskari tok yuqoriga yo‘nalgan maydon hosil qiladi.",
            "Pastda: pastga yo‘nalgan oqim ortadi → induksiya maydoni yuqoriga → tok yuqoridan qaraganda soat miliga teskari. Yuqorida: pastga yo‘nalgan oqim kamayadi → induksiya maydoni pastga (kamayishni to‘ldiradi) → tok soat mili bo‘yicha.",
            "Ikki halqadagi qarama-qarshi toklar magnitni pastdan itaradi va yuqoridan tortadi — ikkalasi ham tushishga qarshi. Shu tormozlanish tufayli magnit tez orada barqaror tezlikka chiqadi; plastik quvurda induksiya toki yo‘q."),
        rasm=ch(SV(480, 260,
                    L(190, 15, 190, 245, w=3), L(290, 15, 290, 245, w=3),
                    "<ellipse cx='240' cy='50' rx='50' ry='10' stroke='#8A8FB0' stroke-width='1.4' fill='none' stroke-dasharray='5 4'/>",
                    "<ellipse cx='240' cy='210' rx='50' ry='10' stroke='#8A8FB0' stroke-width='1.4' fill='none' stroke-dasharray='5 4'/>",
                    R(222, 95, 36, 35, fill="#fff"), R(222, 130, 36, 35, fill="#C9CCD8"),
                    T(240, 118, "S", b=True), T(240, 153, "N", b=True),
                    AR(330, 110, 330, 160, "v", "v", dx=12, dy=0, anc="start"),
                    T(310, 55, "yuqoridagi kesim", fs=13, anc="start"), T(310, 215, "pastdagi kesim", fs=13, anc="start"),
                    T(170, 135, "mis quvur", fs=13, anc="end")), "1-rasm"))

B.yangi(("Temir o‘zakli uzun solenoid (o‘ramlar zichligi 1 000 m⁻¹) ichidagi magnit induksiyaning chulg‘amdagi tok kuchiga "
         "bog‘liqlik grafigi berilgan. Tok 1 A dan 4 A gacha oshirilganda temirning magnit singdiruvchanligi necha marta "
         "kamayadi?"),
        "fzi_107", ["K4", "K1", "K8"], daraja=4, ifoda="(1.0/1)/(1.5/4)", birlik="marta",
        xatolar=[("1.0/1.5", "singdiruvchanlikni B ga proporsional deb, B lar nisbatini olish (tokni hisobga olmaslik)"),
                 ("4/1", "faqat toklar nisbatini olish — B ning ortishini unutish"),
                 ("1.5/1.0", "B ning ortishini singdiruvchanlik o‘zgarishi deb olish")],
        t2="(1.0/(4*pi*1e-7*1000*1))/(1.5/(4*pi*1e-7*1000*4))",
        integ="Grafik tahlil + ferromagnetiklarning magnitlanish egri chizig‘i (to‘yinish) + solenoid maydoni (fzi_104)",
        sabab="fzi_107 (moddaning magnit xossalari) bo‘yicha faqat bitta savol bor edi; ferromagnetikda μ ning maydonga bog‘liqligi (to‘yinish) va K4 (grafik) ko‘nikmasi tekshirilmagan edi.",
        y=Y("Grafikdan: I = 1 A da B = 1,0 T, I = 4 A da B = 1,5 T; n = 1 000 m⁻¹.",
            "μ(1 A)/μ(4 A) nisbat.",
            "O‘zaksiz solenoidda B₀ = μ₀nI tokka proporsional. Temir o‘zak bilan B = μB₀, lekin ferromagnetik to‘yinadi: tok ortgani sari B sekin o‘sadi va μ kamayadi.",
            "μ = B/(μ₀nI); μ₁/μ₄ = (B₁/I₁)/(B₄/I₄).",
            "μ₁ = 1,0/(4π·10⁻⁷·1 000·1) ≈ 796; μ₄ = 1,5/(4π·10⁻⁷·1 000·4) ≈ 298. Nisbat (1,0/1)/(1,5/4) ≈ 2,67 — singdiruvchanlik 2,67 marta kamayadi.",
            "Grafikda μ koordinata boshidan nuqtagacha o‘tkazilgan to‘g‘ri chiziqning qiyaligiga proporsional (B/I). Egri chiziq yotiqlashgani sari bu qiyalik kamayadi — to‘yinishning grafik belgisi."),
        rasm={"tur": "grafik", "x": "I, A", "y": "B, T", "x_min": 0, "x_max": 4, "y_min": 0, "y_max": 1.6, "qadam_x": 0.5,
              "qadam_y": 0.2, "chiziqlar": [{"nuqtalar": [[0, 0], [0.5, 0.6], [1, 1.0], [2, 1.3], [3, 1.42], [4, 1.5]], "nom": "B"}]})

B.yangi(("Tangens-galvanometr tajribasi: radiusi 10 sm bo‘lgan 5 o‘ramli vertikal halqa tekisligi magnit meridiani bo‘ylab "
         "joylashtirilgan, uning markazida kichik kompas strelkasi bor. Halqadan tok o‘tkazilganda strelka 30° ga burildi. Yer "
         "magnit maydonining gorizontal tashkil etuvchisi 20 μT. Halqadagi tok kuchini toping. μ₀ = 4π·10⁻⁷ H/m."),
        "fzi_104", ["K5", "K3", "K6"], daraja=5, ifoda="2*0.1*2e-5*tan(radians(30))/(4*pi*1e-7*5)", birlik="A",
        xatolar=[("2*0.1*2e-5*sin(radians(30))/(4*pi*1e-7*5)", "maydonlar nisbatini tg o‘rniga sin orqali yozish"),
                 ("2*0.1*2e-5*tan(radians(60))/(4*pi*1e-7*5)", "burchakni halqa maydonidan o‘lchab, tg 60° ni olish"),
                 ("2*0.1*2e-5*tan(radians(30))/(4*pi*1e-7)", "o‘ramlar sonini hisobga olmaslik")],
        t2="2e-5/sqrt(3)*2*0.1/(4*pi*1e-7*5)",
        integ="Aylanma tok maydoni + Yer magnit maydoni + vektorlarni qo‘shish; tok kuchini magnit usulda o‘lchash tajribasi",
        sabab="fzi_104 da doimiy magnit (kompas) va Yer magnit maydoni bilan bog‘liq savol yo‘q edi; tajriba (K5) kompetensiyasi uchun klassik laboratoriya qurilmasi olindi.",
        y=Y("R = 0,1 m, N = 5, B_Y = 2·10⁻⁵ T (gorizontal), strelka burilishi φ = 30°.",
            "Halqadagi tok I.",
            "Halqa meridian tekisligida bo‘lgani uchun uning markazdagi maydoni meridianga perpendikulyar (sharq–g‘arb yo‘nalishida). Kompas strelkasi Yer maydoni va halqa maydonining teng ta’sir etuvchisi bo‘ylab joylashadi.",
            "B_h = μ₀NI/(2R); tg φ = B_h/B_Y ⇒ I = 2RB_Y tg φ/(μ₀N).",
            "I = 2·0,1·2·10⁻⁵·0,577/(4π·10⁻⁷·5) ≈ 2,31·10⁻⁶/6,28·10⁻⁶ ≈ 0,368 A.",
            "Tok tg φ ga proporsional — asbob nomi shundan. Eng aniq o‘lchash φ ≈ 45° atrofida bo‘ladi: u yerda burchak xatosi tok xatosiga eng kam ta’sir qiladi."),
        rasm=ch(SV(480, 250,
                    "<ellipse cx='200' cy='125' rx='14' ry='95' stroke='#1C1F3A' stroke-width='3' fill='none'/>",
                    nuqtali(200, 20, 200, 235), C(200, 125, 4, fill=S),
                    PG([(200 - 5.2, 125 - 3), (235, 64.4), (200 + 5.2, 125 + 3)], rang=KR, w=1, fill=KR),
                    yoy(200, 125, 50, 90, 60, rang=U2),
                    AR(380, 200, 380, 120, "B", "B (Yer) = 20 μT", dx=0, dy=-12), T(380, 225, "shimol (Sh)", fs=13),
                    T(40, 40, "yuqoridan ko‘rinish", fs=13, anc="start"), T(80, 210, "R = 10 sm, N = 5", fs=14),
                    T(250, 80, "φ = 30°", fs=14, anc="start"), T(150, 125, "halqa", fs=13, anc="end")), "1-rasm"))

B.yoz()
