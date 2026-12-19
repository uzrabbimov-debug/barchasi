# -*- coding: utf-8 -*-
"""5-bo‘lim. SUYUQLIK VA GAZLAR MEXANIKASI — audit, takomillashtirish va chizmalar (rangli uslub)."""
from k import *

B = Bolim(5)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ---------------------------------------------------------------- rangli uslub (TEST_SPEC «RANGLI USLUB»)
KU = "#D64545"   # kuch
TZ = "#1F6FD1"   # tezlik
TL = "#1E9E5A"   # tezlanish
SY = "#CFE6FA"   # suyuqlik
JS = "#E8ECF8"   # jism ichi
KL = "#8A8FB0"   # yordamchi chiziq
SIM = "#B9BDC9"  # simob
YOG = "#F6E3A6"  # yog‘ / kerosin
SPR = "#F3D9E8"  # spirt
TOSH = "#9A9488"


def st(x1, y1, x2, y2, rang=KU, matn=None, dx=0, dy=-8, anc="middle", w=2.2, fs=15):
    """Rangli strelka: uchi ko‘pburchak bilan chiziladi (marker rangiga bog‘liq emas)."""
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - 11 * math.cos(a), y2 - 11 * math.sin(a)
    px, py = -math.sin(a), math.cos(a)
    s = L(x1, y1, bx, by, rang=rang, w=w) + PG([(x2, y2), (bx + 5 * px, by + 5 * py), (bx - 5 * px, by - 5 * py)],
                                              rang=rang, w=1, fill=rang)
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def suyuq(x, y, w, h, fill=SY):
    return suv(x, y, w, h, fill=fill)


def idsh(x, y, w, h, sh, fill=SY):
    return idish(x, y, w, h, sh, fill=fill)


def jism(x, y, w, h, nom=None, fill=JS, fs=14):
    return R(x, y, w, h, fill=fill) + (T(x + w / 2, y + h / 2 + 5, nom, fs=fs) if nom else "")


def tarozi(x, y, w, matn):
    """Tarozi: platforma (yuqori chap burchak x, y) va ko‘rsatkich oynasi."""
    return (R(x, y, w, 10, fill=JS) + R(x + 10, y + 10, w - 20, 34, fill="#fff")
            + R(x + w / 2 - 34, y + 16, 68, 22, fill="#fff", sw=1.5) + T(x + w / 2, y + 32, matn, fs=14, b=True))


def dinamometr(x, y1, y2, matn=None):
    """Prujinali dinamometr: korpus va ilgak (x — o‘q, y1 — ilinish, y2 — ilgak uchi)."""
    s = L(x, y1 - 12, x, y1) + R(x - 11, y1, 22, y2 - y1 - 16, fill="#fff") + prujina(x, y1 + 4, x, y2 - 22, n=6, a=5)
    s += L(x, y2 - 16, x, y2)
    if matn:
        s += T(x + 16, y1 + (y2 - y1) / 2, matn, anc="start", fs=14, b=True)
    return s


# =================================================================== 1 — tahrirlandi (adashtiruvchi)
B.asl(1, "tahrirlandi", 4, "fzi_047", ["K1", "K3", "K2"], asl_daraja=4,
      t2="2700*(1/1000-1/900)/(1-2700/900)",
      integ="Arximed kuchi + zichlik va massa (fzi_015)",
      sabab="Asl A variant (0,037 kg) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga «muzning ortiqcha hajmi tosh hajmiga teng» xatosi (0,3 kg) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: to‘liq botib suzish — o‘rtacha zichlik suv zichligiga teng.",
      mat=f"{TO}: 0,15 kg; ikkinchi usul — hajm ulushi x = (1000 − 900)/(2700 − 900) = 1/18, m_t = x·V·ρ_t = (1/18)·10⁻³·2700 = 0,15 kg.",
      var={"A": "0,0556 kg", "B": "0,15 kg", "C": "0,3 kg", "D": "0,85 kg"}, kalit="B",
      y=Y("Umumiy massa m = 1 kg; ρ_muz = 900 kg/m³, ρ_tosh = 2700 kg/m³, ρ_suv = 1000 kg/m³; bo‘lak suvda to‘liq botib suzadi.",
          "Toshning massasi m_t.",
          "Jism suvda to‘liq botgan holda muvozanatda turishi uchun Arximed kuchi og‘irlikka teng: ρ_suv·g·V = m·g. Demak bo‘lakning umumiy hajmi V = m/ρ_suv, ya’ni o‘rtacha zichligi suvnikiga teng.",
          "V = m_t/ρ_t + (m − m_t)/ρ_muz = m/ρ_suv.",
          "V = 1/1000 m³. m_t/2700 + (1 − m_t)/900 = 1/1000 ⇒ m_t(1/900 − 1/2700) = 1/900 − 1/1000 ⇒ m_t·7,41·10⁻⁴ = 1,11·10⁻⁴ ⇒ m_t = 0,15 kg.",
          "Aralashma (qotishma) masalalarida tenglamani hajmlar bo‘yicha tuzing: massalar emas, hajmlar qo‘shiladi. Hajm ulushi va massa ulushi turli kattaliklar."),
      xato={"A": "tosh hajmining ulushini (1/18) massa deb olish — hajm ulushi massa ulushiga teng emas",
            "C": "1 kg muzning ortiqcha hajmini (1/900 − 1/1000 m³) tosh hajmi deb olish: tosh muzning bir qismini egallashini unutish",
            "D": "muz massasi (1 − 0,15) — so‘ralgan kattalik emas"},
      rasm=ch(svg(480, 245,
                  idsh(60, 30, 360, 185, 160),
                  PG([(170, 78), (300, 70), (330, 120), (310, 172), (190, 178), (150, 130)], rang=S, fill="#F7FBFF"),
                  PG([(225, 112), (262, 104), (272, 136), (240, 150), (220, 135)], rang=S, fill=TOSH),
                  L(262, 125, 340, 140, rang=KL, w=1.2), T(344, 144, "tosh", anc="start", fs=13),
                  T(200, 98, "muz", fs=13),
                  T(240, 236, "ρ(muz) = 900, ρ(tosh) = 2700, ρ(suv) = 1000 kg/m³", fs=12),
                  T(80, 200, "suv", anc="start", fs=13), T(240, 22, "m = 1 kg", fs=14, b=True))))

# =================================================================== 2
B.asl(2, "saqlandi", 4, "fzi_047", ["K1", "K3", "K8"], asl_daraja=4, t2="((10+2)/(10+2))",
      integ="Arximed kuchi + noinersial sanoq sistemasi (fzi_022)",
      fizik="Model to‘g‘ri: tezlanuvchi idishda g o‘rniga g + a; suzish shartida u qisqaradi. Shartdagi «10 sm» javobga ta’sir qilmaydi (keraksiz, lekin chalg‘ituvchi ma’lumot sifatida qoldirildi).",
      mat="V₂/V₁ = 1 — ρ_s(g + a)V_b = m(g + a) dan ikki usulda (inersial va noinersial sistemada) tekshirildi.",
      y=Y("Stakandagi suvda yog‘och suzadi; stakan a = 2 m/s² tezlanish bilan yuqoriga harakatlana boshladi.",
          "Yog‘ochning botgan qismi hajmi qanday o‘zgaradi (V₂/V₁).",
          "Stakan bilan bog‘langan sanoq sistemasida hamma narsa «og‘irlashgan»: samarali erkin tushish tezlanishi g + a. Suyuqlikdagi bosim ham ρ(g + a)h bo‘ladi, shuning uchun Arximed kuchi ρ_s(g + a)V_b.",
          "Inersial sistemada: ρ_s(g + a)V_b − mg = ma.",
          "ρ_s(g + a)V_b = m(g + a) ⇒ V_b = m/ρ_s — tezlanishga bog‘liq emas. Demak V₂/V₁ = 1.",
          "Arximed kuchi ham, og‘irlik ham bir xil ko‘paytuvchi (g + a) ga bog‘liq: shuning uchun liftda, raketada ham suzayotgan jismning botish chuqurligi o‘zgarmaydi (a = −g bo‘lgan vaznsizlik holatidan tashqari)."),
      xato={"A": "faqat og‘irlik oshadi deb, Arximed kuchining ham (g + a)/g marta oshishini unutish",
            "C": "nisbatni teskari olish: g/(g + a)",
            "D": "tezlanish yo‘nalishini teskari olib, (g − a)/g ni hisoblash"},
      rasm=ch(svg(420, 240,
                  idsh(140, 40, 150, 175, 110), R(170, 102, 90, 34, fill="#F1E2C6"), T(215, 125, "yog‘och", fs=13),
                  olcham(122, 105, 122, 215, "10 sm", d=(-26, 4)),
                  st(345, 190, 345, 90, rang=TL, matn="a = 2 m/s²", dx=0, dy=-10),
                  zamin(110, 320, 215))))

# =================================================================== 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 4, "fzi_044", ["K1", "K3", "K6", "K8"], asl_daraja=3,
      integ="Tutash idishlar + gidrostatik bosim (fzi_043)",
      sabab="Asl savol (simob sathlari farqi) bitta tenglamaga son qo‘yishdan iborat — 3-daraja. Endi suyuqliklarning yuqori sathlari farqi so‘raladi: simobning siljishini topib, uni geometriya bilan bog‘lash kerak.",
      fizik="Asl javob (14,1 mm) to‘g‘ri edi. Yangi savolda u oraliq natija: yuqori sathlar farqi = 27,2 − 10 − Δh.",
      mat="Yangi javob 15,8 sm ikki usulda: (1) 17,2 − 1,41; (2) 27,2(1 − ρ_suv/ρ_sim) − 10(1 − ρ_k/ρ_sim).",
      savol=("U simon naychaga simob quyilgan. Bir tirsakka 27,2 sm balandlikda suv, ikkinchisiga 10 sm balandlikda kerosin "
             "quyildi. Suv va kerosin ustunlarining yuqori sathlari orasidagi balandlik farqini toping. Suv, kerosin va simob "
             "zichliklari mos ravishda 1000, 800 va 13 600 kg/m³."),
      ifoda="27.2-10-(1000*27.2-800*10)/13600", birlik="sm",
      xatolar=[("27.2-10", "simob sathlari bir xil qoladi deb, ustunlar balandliklarini ayirish"),
               ("27.2-10+(1000*27.2-800*10)/13600", "simob suv tomonida yuqori turadi deb Δh ni qo‘shish (ishora xatosi)"),
               ("27.2-10-27.2*1000/13600", "simob sathlari farqini topishda kerosin ustunini hisobga olmaslik (Δh = 2 sm)")],
      t2="27.2*(1-1000/13600)-10*(1-800/13600)",
      y=Y("Suv ustuni h_s = 27,2 sm, kerosin ustuni h_k = 10 sm; ρ_s = 1000, ρ_k = 800, ρ_sim = 13 600 kg/m³.",
          "Suv va kerosin yuqori sathlari orasidagi farq x.",
          "Tutash idishlar: simobning pastroq sathi bo‘ylab o‘tkazilgan gorizontal tekislikda ikki tirsakdagi bosimlar teng. Suv ustuni og‘irroq, shuning uchun simob suv tomonda pastroq, kerosin tomonda Δh ga balandroq turadi.",
          "ρ_s·h_s = ρ_k·h_k + ρ_sim·Δh; x = h_s − (h_k + Δh).",
          "Δh = (1000·27,2 − 800·10)/13 600 = 19 200/13 600 ≈ 1,41 sm. Suv sirti simobning pastki sathidan 27,2 sm, kerosin sirti esa shu sathdan 1,41 + 10 = 11,41 sm balandda. x = 27,2 − 11,41 ≈ 15,8 sm.",
          "Avval bosimlar tengligidan simob siljishini toping, so‘ng barcha balandliklarni bitta umumiy sathdan o‘lchang — sathlar farqi masalalarida xatoning asosiy manbai sanoq boshining aralashib ketishi."),
      rasm=ch(svg(480, 270,
                  suyuq(121, 180, 28, 72, SIM), suyuq(151, 222, 118, 30, SIM), suyuq(271, 168, 28, 84, SIM),
                  suyuq(121, 60, 28, 120), suyuq(271, 125, 28, 43, YOG),
                  L(120, 30, 120, 252, w=2.5), L(150, 30, 150, 222, w=2.5), L(270, 30, 270, 222, w=2.5), L(300, 30, 300, 252, w=2.5),
                  L(150, 222, 270, 222, w=2.5), L(120, 252, 300, 252, w=2.5),
                  olcham(100, 60, 100, 180, "27,2 sm", d=(-30, 4)), olcham(320, 125, 320, 168, "10 sm", d=(26, 4)),
                  T(135, 22, "suv", fs=13), T(285, 22, "kerosin", fs=13), T(210, 242, "simob", fs=13),
                  nuqtali(150, 60, 400, 60), nuqtali(300, 125, 400, 125), olcham(390, 60, 390, 125, "x = ?", d=(34, 4)))))

# =================================================================== 4
B.asl(4, "saqlandi", 4, "fzi_046", ["K1", "K6", "K2"], asl_daraja=4, t2="200*5*(500/10)*0.8",
      integ="Gidravlik press + richag (fzi_030) + FIK (fzi_036)",
      fizik="Model to‘g‘ri: richag kuchni 5 marta, press 50 marta oshiradi; FIK foydali kuchni kamaytiradi.",
      mat=f"{TO}: 40 000 N; ikkinchi usul — ishlar orqali: 0,8·200·x = F₂·x/250.",
      y=Y("Richag yelkalari nisbati 1 : 5, odam kuchi F = 200 N; S₁ = 10 sm², S₂ = 500 sm²; FIK η = 80 %.",
          "Katta porshen hosil qiladigan kuch F₂.",
          "Ikki mexanizm ketma-ket: richag (momentlar qoidasi) va gidravlik press (Paskal qonuni). Ishqalanish va sizib chiqish yo‘qotishlari FIK orqali hisobga olinadi.",
          "F₁ = F·5; F₂ = η·F₁·S₂/S₁.",
          "F₁ = 200·5 = 1000 N; ideal press: 1000·500/10 = 50 000 N; FIK bilan F₂ = 0,8·50 000 = 40 000 N. Tekshirish: qo‘l 1 m siljisa, katta porshen 1/250 m ko‘tariladi; 0,8·200·1 = 40 000·0,004 = 160 J.",
          "Har bir oddiy mexanizm kuchdan yutib, yo‘ldan yutqazadi; FIK < 1 bo‘lgani uchun haqiqiy kuch yutug‘i ideal qiymatdan kichik — natija ideal qiymatdan katta chiqsa, xato bor."),
      xato={"A": "richagni hisobga olmaslik: 0,8·200·50",
            "C": "FIK ni hisobga olmaslik (ideal press)",
            "D": "FIK ga ko‘paytirish o‘rniga bo‘lish — yo‘qotish kuchni oshirmaydi"},
      rasm=ch(svg(480, 250,
                  suyuq(131, 112, 28, 98), suyuq(131, 200, 278, 24), suyuq(261, 92, 148, 110),
                  PL([(130, 100), (130, 225), (410, 225), (410, 80)], w=2.5), PL([(160, 100), (160, 200), (260, 200), (260, 80)], w=2.5),
                  R(131, 104, 28, 8, fill=JS), R(261, 84, 148, 8, fill=JS), R(295, 44, 80, 40, fill="#fff"), T(335, 69, "yuk", fs=13),
                  L(145, 104, 145, 72, w=2), L(40, 70, 200, 70, w=4), PG([(190, 72), (182, 92), (198, 92)], fill=S),
                  L(190, 92, 190, 198, w=2), st(40, 18, 40, 66, matn="F = 200 N", dx=8, dy=-34, anc="start"),
                  olcham(40, 54, 190, 54, "5a", d=(0, -6)), olcham(145, 86, 190, 86, "a", d=(4, 18)),
                  T(145, 240, "S₁ = 10 sm²", fs=13), T(335, 150, "S₂ = 500 sm²", fs=13), T(440, 30, "η = 80 %", fs=14, anc="end"))))

# =================================================================== 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 5, "fzi_047", ["K1", "K3", "K7", "K8"], asl_daraja=2,
      integ="Arximed kuchi + zichlik (fzi_015); chuchuk va sho‘r suv",
      sabab="Asl savol (chuchuk suvda muz erishi) — mashhur sifat savoli, javobni yodlab olish mumkin (2-daraja). Muz sho‘r suvda suzadi: endi «sath o‘zgarmaydi» degan yodlangan javob ishlamaydi, siqib chiqarilgan hajmni hisoblash kerak.",
      fizik="Asl javob (Δh = 0) chuchuk suv uchun to‘g‘ri edi. Yangi model: muz sho‘r suvda m/ρ_sho‘r hajmni siqib chiqaradi, erigach m/ρ_suv hajmli chuchuk suv hosil bo‘ladi (aralashganda hajmlar qo‘shiladi deb olinadi).",
      mat="Yangi javob 3,64 mm ikki usulda: (1) (200 − 200/1,1)/50; (2) m(1/ρ_suv − 1/ρ_sho‘r)/S.",
      savol=("Silindrsimon idishdagi sho‘r suvda (zichligi 1100 kg/m³) massasi 200 g bo‘lgan muz bo‘lagi suzib yuribdi; "
             "idish tubining yuzi 50 sm². Muz to‘liq erigach, idishdagi suyuqlik sathi qanchaga ko‘tariladi? Muz zichligi "
             "900 kg/m³, chuchuk suvniki 1000 kg/m³; aralashganda suyuqliklar hajmlari qo‘shiladi deb hisoblang."),
      ifoda="(200/1-200/1.1)/50*10", birlik="mm",
      xatolar=[("0", "chuchuk suvdagi natijani yodlab qo‘llash: «muz erisa, sath o‘zgarmaydi»"),
               ("(200/0.9-200/1)/50*10", "muz hajmi bilan erigan suv hajmi farqini sath o‘zgarishi deb olish"),
               ("(200/0.9-200/1.1)/50*10", "muz hajmini erigan suv hajmi deb olish (muz erigach hajmi kamayishini unutish)")],
      t2="200*(1/1-1/1.1)/50*10",
      y=Y("m = 200 g, ρ_sho‘r = 1,1 g/sm³, ρ_suv = 1 g/sm³, ρ_muz = 0,9 g/sm³, S = 50 sm².",
          "Muz erigandan keyingi sath o‘zgarishi Δh.",
          "Suzayotgan jism o‘z massasiga teng massadagi suyuqlikni siqib chiqaradi. Sath o‘zgarishi siqib chiqarilgan hajm bilan erigan suv hajmi farqiga bog‘liq.",
          "V_siq = m/ρ_sho‘r; V_erigan = m/ρ_suv; Δh = (V_erigan − V_siq)/S.",
          "V_siq = 200/1,1 ≈ 181,8 sm³; V_erigan = 200 sm³. Δh = (200 − 181,8)/50 ≈ 0,364 sm = 3,64 mm — sath ko‘tariladi.",
          "Muz zichligi javobga kirmaydi — u faqat muzning suzishini kafolatlaydi. Chegaraviy tekshirish: ρ_sho‘r → ρ_suv bo‘lsa Δh → 0, ya’ni klassik natija hosil bo‘ladi."),
      rasm=ch(svg(440, 250,
                  idsh(60, 30, 200, 180, 120), PG([(110, 82), (190, 76), (208, 100), (190, 126), (126, 128), (100, 104)], rang=S, fill="#F7FBFF"),
                  T(155, 108, "muz", fs=13), T(160, 196, "sho‘r suv, 1100 kg/m³", fs=13),
                  T(280, 60, "m = 200 g", anc="start", fs=14), T(280, 84, "ρ(muz) = 900 kg/m³", anc="start", fs=14),
                  olcham(60, 226, 260, 226, "S = 50 sm²", d=(0, 18)))))

# =================================================================== 6
B.asl(6, "saqlandi", 4, "fzi_047", ["K1", "K3", "K8"], asl_daraja=4, t2="-50*(1/1000-1/2500)/25*1000",
      fizik="Model to‘g‘ri: qayiqda tosh massasiga teng suvni, tubda esa faqat o‘z hajmini siqib chiqaradi.",
      mat=f"{TO}: −1,2 mm; ikkinchi usul — ΔV = 0,05 − 0,02 = 0,03 m³, Δh = 0,03/25.",
      y=Y("Tosh massasi m = 50 kg, zichligi ρ = 2500 kg/m³; hovuz yuzi S = 25 m².",
          "Tosh tashlangandan keyingi sath o‘zgarishi Δh.",
          "Suzayotgan qayiq yuk bilan birga o‘z massasiga teng massadagi suvni siqib chiqaradi; tubga cho‘kkan tosh esa faqat o‘z hajmini siqib chiqaradi.",
          "V₁ = m/ρ_suv; V₂ = m/ρ; Δh = −(V₁ − V₂)/S.",
          "V₁ = 50/1000 = 0,05 m³, V₂ = 50/2500 = 0,02 m³. Siqib chiqarilgan hajm 0,03 m³ ga kamayadi: Δh = −0,03/25 = −1,2·10⁻³ m = −1,2 mm.",
          "Zichligi suvnikidan katta jism qayiqdan suvga tushirilsa, sath doim pasayadi; zichligi kichik (suzuvchi) jism uchun esa sath o‘zgarmaydi."),
      xato={"A": "toshning suvdagi hajmini hisobga olmaslik: −0,05/25",
            "C": "faqat toshning o‘z hajmini olish: −0,02/25",
            "D": "ishora xatosi: tosh suvga tushgani uchun sath ko‘tariladi deb hisoblash"},
      rasm=ch(svg(480, 220,
                  suyuq(20, 80, 440, 125), L(20, 205, 460, 205, w=2.5), L(20, 80, 460, 80, rang=TZ, w=1),
                  P("M120 62 L260 62 L240 96 L140 96 Z", fill=JS), PG([(178, 62), (196, 44), (222, 48), (230, 62)], rang=S, fill=TOSH),
                  T(240, 34, "m = 50 kg, ρ = 2500 kg/m³", anc="start", fs=13),
                  PG([(330, 205), (342, 188), (368, 186), (378, 205)], rang=S, fill="none"), L(332, 196, 376, 196, rang=KL, w=1, dash="4 3"),
                  P("M215 98 Q300 130 345 182", rang=KL, w=1.4, dash="6 4"), T(420, 160, "S = 25 m²", fs=14))))

# =================================================================== 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 5, "fzi_048", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Torichelli formulasi + gorizontal otilgan jism (fzi_010) + chegaraviy holat tahlili",
      sabab="Asl savol ikki formulaga son qo‘yishdan iborat (3-daraja). Endi teshik joyini tanlash so‘raladi: ekstremum shartini va uning bak chegarasida bajarilish-bajarilmasligini tekshirish kerak.",
      fizik="Asl javob (10 m) to‘g‘ri edi. Yangi model: s(y) = 2√((H₀ − y)y), H₀ — suv sirtining yerdan balandligi; maksimum y = H₀/2 da, lekin u bak tubidan pastda — demak eng yaxshi teshik bak tubida.",
      mat="Yangi javob 8 m: s = 2√(2·8); ikkinchi usul — v = √(2g·2) = 6,32 m/s, t = √(2·8/g) = 1,26 s, s = v·t.",
      savol=("Balandligi 8 m bo‘lgan minora tepasida keng ochiq bak turibdi, bakdagi suv chuqurligi 2 m. Bakning minora "
             "chetiga to‘g‘ri keladigan tik devorida kichik teshik ochilmoqchi. Teshik qayerda ochilsa, suv oqimi minora "
             "asosidan eng uzoqqa tushadi va bu eng katta masofa qancha? Havo qarshiligi yo‘q, suv sathi o‘zgarmas deb oling."),
      ifoda="2*sqrt(2*8)", birlik="m",
      xatolar=[("2*sqrt(5*5)", "«teshik suv sirti va yer o‘rtasida bo‘lsin» qoidasini tekshirmay qo‘llash — bu nuqta minora ichida, bak devorida emas"),
               ("2*sqrt(1*9)", "teshikni bakdagi suv ustunining o‘rtasida ochish"),
               ("sqrt(2*2*8)", "Torichelli formulasida 2 ni unutish: v = √(gH)")],
      t2="sqrt(2*10*2)*sqrt(2*8/10)",
      y=Y("Minora balandligi 8 m, bakdagi suv chuqurligi 2 m (suv sirti yerdan H₀ = 10 m); g = 10 m/s².",
          "Oqimning eng katta uchish masofasi s_max.",
          "Teshikdan oqib chiqish tezligi Torichelli formulasi bilan topiladi, so‘ng suv gorizontal otilgan jism kabi harakatlanadi. Teshik balandligi y faqat bak devori oralig‘ida (8 m ≤ y ≤ 10 m) tanlanishi mumkin.",
          "v = √(2g(H₀ − y)); t = √(2y/g); s = v·t = 2√((H₀ − y)·y).",
          "s(y) funksiyasi y = H₀/2 = 5 m da eng katta, lekin bu nuqta bak devorida emas. 8 ≤ y ≤ 10 oraliqda (H₀ − y)y ifoda y ortishi bilan kamayadi, demak eng yaxshi joy — bak tubi (y = 8 m, suv ustuni 2 m): s = 2√(2·8) = 8 m.",
          "Ekstremum formulasini qo‘llashdan oldin topilgan nuqta ruxsat etilgan sohaga tushishini tekshiring; tushmasa, eng katta qiymat soha chegarasida bo‘ladi."),
      rasm=ch(svg(480, 270,
                  zamin(20, 460, 235), R(60, 115, 70, 120, fill=JS), suyuq(61, 85, 69, 30), PL([(60, 70), (60, 115), (130, 115), (130, 70)], w=2.5),
                  C(130, 100, 3.5, fill=S), P("M131 100 Q200 102 300 235", rang=TZ, w=1.6, dash="6 4"),
                  olcham(40, 115, 40, 235, "8 m", d=(-16, 4)), olcham(40, 85, 40, 115, "2 m", d=(-16, 4)),
                  olcham(345, 100, 345, 235, "y", d=(12, 4)), nuqtali(135, 100, 355, 100), T(140, 92, "teshik", anc="start", fs=13),
                  olcham(130, 252, 300, 252, "s", d=(0, -4)))))

# =================================================================== 8 — murakkablashtirildi
B.asl(8, "murakkablashtirildi", 5, "fzi_048", ["K3", "K5", "K6", "K2"], asl_daraja=3,
      integ="Bernulli qonuni + uzluksizlik tenglamasi + tutash idishlar (fzi_044); Venturi sarf o‘lchagichi",
      sabab="Asl savol uzluksizlik va Bernulli tenglamalariga son qo‘yishdan iborat (3-daraja). Endi bosimlar farqi simobli manometrdan topilib, teskari masala — suv sarfi — yechiladi (amaliy o‘lchov asbobi).",
      fizik="Asl javob (7 500 Pa) to‘g‘ri edi. Yangi model: manometrda simob ustida suv turadi, shuning uchun Δp = (ρ_sim − ρ_suv)gΔh.",
      mat="Yangi javob 1,83 l/s: Δp = 6 300 Pa, v₁ = √(2Δp/(ρ((S₁/S₂)² − 1))) = 0,917 m/s, Q = S₁v₁; ikkinchi usul — tor qism tezligi orqali Q = S₂v₂.",
      savol=("Gorizontal Venturi quvurining keng qismi kesimi 20 sm², tor qismi kesimi 5 sm². Keng va tor qismlarga ulangan "
             "simobli U simon manometrda simob sathlari farqi 5 sm. Quvurdagi suv sarfini (sekundiga oqib o‘tadigan hajmni) "
             "toping. Suv zichligi 1000 kg/m³, simobniki 13 600 kg/m³, g = 10 m/s²."),
      ifoda="20e-4*sqrt(2*(13600-1000)*10*0.05/(1000*((20/5)**2-1)))*1000", birlik="l/s",
      xatolar=[("20e-4*sqrt((13600-1000)*10*0.05/(1000*((20/5)**2-1)))*1000", "Bernulli tenglamasida ρv²/2 dagi 1/2 ni unutish"),
               ("5e-4*sqrt(2*(13600-1000)*10*0.05/(1000*((20/5)**2-1)))*1000", "keng qism tezligini tor qism kesimiga ko‘paytirish"),
               ("20e-4*sqrt(2*(13600-1000)*10*0.05/(1000*(20/5-1)))*1000", "uzluksizlik tenglamasidan keyin yuzalar nisbatini kvadratga ko‘tarmaslik")],
      t2="5e-4*sqrt(2*12600*10*0.05/(1000*(1-(5/20)**2)))*1000",
      y=Y("S₁ = 20 sm², S₂ = 5 sm²; simob sathlari farqi Δh = 5 sm; ρ_suv = 1000, ρ_sim = 13 600 kg/m³.",
          "Suv sarfi Q = S₁v₁.",
          "Ideal suyuqlikning statsionar oqimi: uzluksizlik tenglamasi va Bernulli tenglamasi. Tor qismda tezlik katta, bosim kichik — manometrdagi simob tor qism tomonda ko‘tariladi. Manometr naychalarida simob ustida suv turgani uchun bosimlar farqi (ρ_sim − ρ_suv)gΔh ga teng.",
          "S₁v₁ = S₂v₂; p₁ − p₂ = ρ(v₂² − v₁²)/2; p₁ − p₂ = (ρ_sim − ρ_suv)gΔh.",
          "Δp = 12 600·10·0,05 = 6 300 Pa. v₂ = 4v₁ ⇒ Δp = ρ·15v₁²/2 ⇒ v₁² = 2·6 300/15 000 = 0,84 ⇒ v₁ ≈ 0,917 m/s. Q = 20·10⁻⁴·0,917 ≈ 1,83·10⁻³ m³/s = 1,83 l/s.",
          "Venturi o‘lchagichi harakatlanuvchi qismlarsiz sarfni o‘lchaydi. Δp ni ρ_sim·gΔh deb olish (simob ustidagi suvni unutish) natijani 4 % ga oshiradi — aniq o‘lchovda bu sezilarli tizimli xato."),
      rasm=ch(svg(480, 285,
                  P("M30 60 L170 60 L220 88 L280 88 L330 60 L450 60 L450 140 L330 140 L280 112 L220 112 L170 140 L30 140 Z", w=0, fill=SY),
                  PL([(30, 60), (170, 60), (220, 88), (280, 88), (330, 60), (450, 60)], w=2.5),
                  PL([(30, 140), (170, 140), (220, 112), (280, 112), (330, 140), (450, 140)], w=2.5),
                  suyuq(93, 141, 14, 79), suyuq(243, 113, 14, 77), suyuq(93, 220, 14, 50, SIM), suyuq(243, 190, 14, 80, SIM),
                  suyuq(107, 256, 136, 14, SIM),
                  L(92, 140, 92, 270, w=2), L(108, 140, 108, 256, w=2), L(242, 112, 242, 256, w=2), L(258, 112, 258, 270, w=2),
                  L(108, 256, 242, 256, w=2), L(92, 270, 258, 270, w=2),
                  nuqtali(108, 220, 300, 220), nuqtali(258, 190, 300, 190), olcham(290, 190, 290, 220, "5 sm", d=(26, 4)),
                  st(45, 100, 110, 100, rang=TZ, matn="v₁", dx=10, dy=5, anc="start"), T(100, 48, "S₁ = 20 sm²", fs=14),
                  T(250, 76, "S₂ = 5 sm²", fs=14), T(390, 48, "S₁", fs=14), T(175, 250, "simob", fs=13))))

# =================================================================== 9 — tahrirlandi + murakkablashtirildi
B.asl(9, "murakkablashtirildi", 5, "fzi_047", ["K1", "K6", "K7", "K8"], asl_daraja=3,
      integ="Arximed kuchi + Nyutonning uchinchi qonuni (fzi_017) + gidrostatik bosim (fzi_043)",
      sabab="Asl A variant (39 N) shartda berilmagan ma’lumotga (metall zichligi) tayangan — asoslanmagan. Savol tarozi ko‘rsatishi orqali ikki holatni solishtirishga kengaytirildi: ip tortib turganda va silindr tubga cho‘kkanda.",
      fizik="Asl javob (5 N) to‘g‘ri edi. Yangi model: ip osib turganda tarozi faqat suvning reaksiyasini (Arximed kuchi) sezadi; ip uzilgach silindrning butun og‘irligi tarozi orqali tayanchga uzatiladi.",
      mat="F_A = 1000·10·5·10⁻⁴ = 5 N; P = 7800·10·5·10⁻⁴ = 39 N; ikkinchi usul — sath ko‘tarilishi Δh = 5 sm, ΔF = ρgΔh·S = 5 N.",
      savol=("Tubining yuzi 100 sm² bo‘lgan silindrsimon idishda 2 kg suv bor, idish tarozida turibdi. Hajmi 500 sm³, "
             "zichligi 7800 kg/m³ bo‘lgan po‘lat silindr ipga osilib suvga to‘liq botirildi (tubga tegmaydi), so‘ng ip uzilib, "
             "silindr tubga cho‘kdi. Silindr botirilmagan holatga nisbatan tarozi ko‘rsatishi (kuch birligida) 1) silindr "
             "ipda osilib turganda, 2) tubga cho‘kkanda qanchaga ortadi? g = 10 m/s²."),
      var={"A": "0 N; 34 N", "B": "5 N; 34 N", "C": "5 N; 39 N", "D": "5 N; 44 N"}, kalit="C",
      tekshiruv="1000*10*500e-6", t2="1000*10*(500/100/100)*0.01",
      y=Y("S = 100 sm², m_suv = 2 kg, V = 500 sm³, ρ = 7800 kg/m³; g = 10 m/s².",
          "Tarozi ko‘rsatishining ortishi: ipda osilganda va tubda yotganda.",
          "Tarozi idish, suv va ular orqali uzatilgan kuchlarni sezadi. Suv silindrni F_A kuch bilan yuqoriga itaradi, Nyutonning uchinchi qonuniga ko‘ra silindr ham suvni (demak tubni) xuddi shunday kuch bilan pastga bosadi. Ip uzilgach silindrni faqat suv va tub ushlab turadi.",
          "F_A = ρ_suv·g·V; P = ρ·g·V; ipda: ΔN₁ = F_A; tubda: ΔN₂ = F_A + (P − F_A) = P.",
          "F_A = 1000·10·5·10⁻⁴ = 5 N. Ipda: tarozi 5 N ga ortadi (bu tubga suv bosim kuchining ortishiga ham teng: sath 5 sm ko‘tariladi, Δp = 500 Pa, ΔF = 500·0,01 = 5 N). Tubda: suv orqali 5 N, tub bilan bevosita tayanish orqali P − F_A = 39 − 5 = 34 N; jami 39 N — silindrning to‘liq og‘irligi.",
          "Tizim ichidagi kuchlar (Arximed kuchi va uning aksi) tarozi ko‘rsatishini o‘zgartirmaydi; tarozi faqat tashqi tayanch (ip) olib turmagan og‘irlikni sezadi. Shuning uchun tubdagi jism uchun javob uning to‘liq og‘irligi."),
      xato={"A": "ipdagi silindr suvga ta’sir qilmaydi deb, Arximed kuchining aksini unutish; tubda esa faqat P − F_A ni olish",
            "B": "tubdagi silindr uchun faqat tub reaksiyasini (P − F_A) olish, suv orqali uzatilgan 5 N ni unutish",
            "D": "tubdagi holatda Arximed kuchini og‘irlikka ikki marta qo‘shish (P + F_A)"},
      rasm=ch(svg(440, 260,
                  shift(140, 300, 22), L(220, 22, 220, 110, w=1.5), idsh(140, 70, 160, 140, 110),
                  R(198, 110, 44, 60, fill=JS), T(220, 145, "1", fs=14, b=True),
                  R(250, 166, 40, 44, fill="none", rang=KL, sw=1.5), T(270, 194, "2", fs=14, rang=KL),
                  tarozi(120, 210, 200, "?"), T(330, 60, "V = 500 sm³", anc="start", fs=14), T(330, 84, "ρ = 7800 kg/m³", anc="start", fs=14),
                  T(330, 120, "S = 100 sm²", anc="start", fs=14), T(330, 144, "2 kg suv", anc="start", fs=14))))

# =================================================================== 10
B.asl(10, "saqlandi", 5, "fzi_045", ["K3", "K6", "K2", "K8"], asl_daraja=5, t2="38-(152-sqrt(152**2-4*(76**2-114*38)))/2",
      integ="Atmosfera bosimi + Boyl–Mariott qonuni (fzi_064)",
      fizik="Model to‘g‘ri: aylantirilgach havo bosimi p₀ − x (x — qolgan simob ustuni).",
      mat=f"{TO}: 27,8 sm; ikkinchi usul — (76 − x)² = 4332, x ≈ 10,18 sm, to‘kilgani 38 − 10,18.",
      y=Y("Naycha uzunligi 76 sm; havo ustuni l₁ = 38 sm, simob 38 sm; p₀ = 76 sm sim. ust.; T = const.",
          "To‘kilgan simob ustuni uzunligi.",
          "Havo izotermik kengayadi. Ochiq uchi yuqorida bo‘lganda havo bosimi p₀ + 38; aylantirilgach naychada x sm simob qolsa, havo bosimi p₀ − x, uzunligi 76 − x.",
          "p₁l₁ = p₂l₂: 114·38 = (76 − x)(76 − x).",
          "(76 − x)² = 4332 ⇒ 76 − x ≈ 65,8 ⇒ x ≈ 10,2 sm qoladi. To‘kilgani 38 − 10,2 ≈ 27,8 sm.",
          "Aylantirilgandan keyingi havo bosimini «atmosfera bosimiga teng» deb olmang: qolgan simob ustuni ham bosimni kamaytiradi — tenglama kvadrat bo‘lishining sababi shu."),
      xato={"A": "naychada qolgan simob ustuni — to‘kilgani emas",
            "B": "aylantirilgach havo bosimini p₀ ga teng deb olish: l₂ = 114·38/76 = 57 sm, qolgani 19 sm",
            "D": "simob butunlay to‘kiladi deb hisoblash"},
      rasm=ch(svg(440, 260,
                  suyuq(81, 30, 22, 95, SIM), PL([(80, 25), (80, 220), (104, 220), (104, 25)], w=2.5),
                  olcham(60, 30, 60, 125, "38 sm", d=(-22, 4)), olcham(60, 125, 60, 220, "38 sm", d=(-22, 4)),
                  T(112, 175, "havo", anc="start", fs=12), T(92, 245, "1", fs=14, b=True),
                  st(150, 120, 230, 120, rang=S, matn="aylantirildi", dy=-12, w=1.6),
                  suyuq(291, 185, 22, 35, SIM), PL([(290, 225), (290, 30), (314, 30), (314, 225)], w=2.5),
                  T(322, 110, "havo", anc="start", fs=12), T(330, 207, "?", anc="start", fs=16, b=True), T(302, 248, "2", fs=14, b=True),
                  T(190, 60, "p₀ = 76 sm sim. ust.", fs=13))))

# =================================================================== 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 4, "fzi_045", ["K1", "K6", "K8", "K7"], asl_daraja=3,
      integ="Atmosfera bosimi + Nyutonning uchinchi qonuni (fzi_017); Magdeburg tajribasi",
      sabab="Asl savol (samarali yuza πr²) bitta formulaga keltiriladi — 3-daraja. Endi yarimsharlardan biri devorga mahkamlangan: kuchni topish, uning faqat bir tomondan qo‘yilishini anglash va butun songa yaxlitlash kerak.",
      fizik="Asl javob (11 300 N) to‘g‘ri edi. Yangi savolda devor ikkinchi ot guruhining vazifasini bajaradi — kerakli tortish kuchi o‘zgarmaydi.",
      mat="F = 0,9·10⁵·π·0,2² ≈ 11 310 N; 11 310/1500 ≈ 7,54 ⇒ 8 ta ot; ikkinchi usul — (p₀ − 0,1p₀)·πr² /1500 ni yuqoriga yaxlitlash.",
      savol=("Ichki radiusi 20 sm bo‘lgan Magdeburg yarimsharlari ichidagi havo bosimi atmosfera bosimining 10 % igacha "
             "kamaytirildi. Yarimsharlardan biri devorga mahkamlangan, ikkinchisiga otlar qo‘shiladi; har bir ot 1500 N kuch "
             "bilan tortadi. Yarimsharlarni ajratish uchun kamida nechta ot kerak? Atmosfera bosimi 10⁵ Pa."),
      var={"A": "16 ta", "B": "9 ta", "C": "8 ta", "D": "4 ta"}, kalit="C",
      tekshiruv="ceil(0.9e5*pi*0.2**2/1500)", t2="ceil((1e5-0.1e5)*pi*0.04/1500)",
      y=Y("r = 0,2 m; ichki bosim 0,1p₀; p₀ = 10⁵ Pa; bitta ot kuchi 1500 N; bir yarimshar devorga mahkamlangan.",
          "Kerakli otlar soni n.",
          "Yarimsharlarni bosim kuchlarining farqi siqib turadi. Bosim kuchlarining yon tashkil etuvchilari o‘zaro yo‘qoladi, o‘q bo‘ylab natijaviy kuch esa ko‘ndalang kesim yuziga (πr²) tegishli. Devor ikkinchi yarimsharni ushlab, ikkinchi ot guruhining o‘rnini bosadi.",
          "F = (p₀ − p_ich)·πr²; n ≥ F/F_ot.",
          "F = 0,9·10⁵·π·0,04 ≈ 11 310 N. n ≥ 11 310/1500 ≈ 7,54 ⇒ kamida 8 ta ot.",
          "Gerike tajribasida har tomonda 8 tadan ot tortgan — bir guruhni devorga almashtirish kuchni kamaytirmaydi, chunki devor ham shuncha kuch bilan qarshi ta’sir qiladi (Nyutonning uchinchi qonuni)."),
      xato={"A": "kuchni yarimshar sirti 2πr² orqali hisoblash: 22 620 N / 1500 ≈ 15,1 ⇒ 16 ta",
            "B": "ichki qoldiq bosimni unutib, p₀·πr² ni olish: 12 570 N / 1500 ≈ 8,4 ⇒ 9 ta",
            "D": "devor kuchning yarmini «o‘ziga oladi» deb, otlar sonini ikkiga bo‘lish"},
      rasm=ch(svg(460, 220,
                  devor(60, 30, 200), P("M150 40 A70 70 0 0 0 150 180 Z", fill=JS), P("M156 40 A70 70 0 0 1 156 180 Z", fill=JS),
                  L(60, 110, 80, 110, w=4), L(226, 110, 260, 110, w=2), st(262, 110, 360, 110, matn="n·1500 N", dx=10, dy=5, anc="start"),
                  L(153, 110, 214, 70, w=1.3), T(196, 104, "r", fs=14), T(118, 150, "0,1p₀", fs=13),
                  T(330, 60, "p₀ = 10⁵ Pa", fs=14), T(330, 180, "r = 20 sm", fs=14))))

# =================================================================== 12
B.asl(12, "saqlandi", 5, "fzi_045", ["K3", "K5", "K6", "K8"], asl_daraja=5, t2="66+(76-70)*6/(6+70-66)",
      integ="Atmosfera bosimi + Boyl–Mariott qonuni (fzi_064); o‘lchov asbobining tizimli xatosi",
      fizik="Model to‘g‘ri: naycha uzunligi o‘zgarmas, simob 4 sm pasayganda havo ustuni 10 sm bo‘ladi.",
      mat=f"{TO}: 69,6 sm sim. ust.; ikkinchi usul — havo bosimi 6·6/10 = 3,6 sm, p = 66 + 3,6.",
      y=Y("Birinchi holat: p₀ = 76 sm, ko‘rsatish 70 sm, havo ustuni 6 sm; ikkinchi holat: ko‘rsatish 66 sm; T = const.",
          "Ikkinchi holatdagi haqiqiy bosim.",
          "Haqiqiy bosim simob ustuni bosimi va naycha tepasidagi havo bosimi yig‘indisiga teng; havo izotermik kengayadi.",
          "p = h + p_h; p_h1·l₁ = p_h2·l₂.",
          "p_h1 = 76 − 70 = 6 sm; simob 4 sm pasayganda l₂ = 6 + 4 = 10 sm; p_h2 = 6·6/10 = 3,6 sm. p = 66 + 3,6 = 69,6 sm sim. ust.",
          "Bunday barometrning tuzatmasi o‘zgarmas emas: bosim kamaygan sari havo kengayadi va tuzatma kichrayadi — asbobni bitta nuqtada kalibrlash yetarli emas."),
      xato={"A": "tuzatmani o‘zgarmas 6 sm deb olish — havo kengayishini unutish",
            "C": "kirib qolgan havoni umuman hisobga olmaslik",
            "D": "havo bosimini qo‘shish o‘rniga ayirish (ishora xatosi)"},
      rasm=ch(svg(420, 260,
                  P("M100 225 L100 250 L320 250 L320 225", w=2.5), suyuq(101, 228, 218, 21, SIM),
                  suyuq(181, 55, 22, 180, SIM), PL([(180, 238), (180, 40), (204, 40), (204, 238)], w=2.5),
                  olcham(225, 40, 225, 55, "6 sm", d=(28, 6)), olcham(150, 55, 150, 228, "70 sm", d=(-26, 4)),
                  nuqtali(204, 228, 250, 228), T(240, 35, "havo", anc="start", fs=13), L(205, 47, 236, 35, rang=KL, w=1),
                  T(300, 120, "p₀ = 76 sm sim. ust.", fs=13), T(300, 145, "(1-holat)", fs=13))))

# =================================================================== 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 4, "fzi_043", ["K1", "K3", "K6", "K2"], asl_daraja=2,
      integ="Gidrostatik bosim + bosim kuchi (fzi_042); ikki tomonlama yuklanish",
      sabab="Asl savol (bir tomonlama to‘g‘on) ikki formulali standart masala — 2-daraja. To‘g‘onning ikkala tomonida suv bor: natijaviy kuchni topish uchun bosimlar epyurasini to‘g‘ri ayirish kerak.",
      fizik="Asl javob (10⁷ N) to‘g‘ri edi; asl A variant (5·10⁶ N) asoslanmagan edi. Yangi model: F = ρgL(H² − h²)/2.",
      mat="Yangi javob 8,4·10⁶ N ikki usulda: (1) kuchlar ayirmasi 10⁷ − 1,6·10⁶; (2) ρgL(H − h)(H + h)/2.",
      savol=("Eni 20 m bo‘lgan tik to‘g‘onning bir tomonida suv chuqurligi 10 m, ikkinchi tomonida 4 m. Suvning to‘g‘onga "
             "ta’sir etuvchi natijaviy bosim kuchini toping. g = 10 m/s², atmosfera bosimi ikkala tomonda bir xil."),
      ifoda="1000*10*20*(10**2-4**2)/2", birlik="N",
      xatolar=[("1000*10*20*(10-4)**2/2", "faqat sathlar farqi (6 m) dagi suv ustunini hisobga olish"),
               ("1000*10*20*10**2/2", "pastki befdagi suvni hisobga olmaslik"),
               ("1000*10*20*(10**2-4**2)", "bosimni chuqurlik bo‘yicha o‘rtalashtirmaslik (1/2 ni unutish)")],
      t2="1000*10*20*10**2/2-1000*10*20*4**2/2",
      y=Y("To‘g‘on eni L = 20 m; yuqori befda H = 10 m, pastki befda h = 4 m; ρ = 1000 kg/m³, g = 10 m/s².",
          "Natijaviy gorizontal bosim kuchi F.",
          "Gidrostatik bosim chuqurlik bilan chiziqli ortadi, shuning uchun tik devorga bosim kuchi o‘rtacha bosim × yuza. Ikki tomondagi kuchlar qarama-qarshi yo‘nalgan; atmosfera bosimi ikkala tomonda qisqaradi.",
          "F₁ = ρgH²L/2; F₂ = ρgh²L/2; F = F₁ − F₂.",
          "F₁ = 1000·10·100·20/2 = 10⁷ N; F₂ = 1000·10·16·20/2 = 1,6·10⁶ N; F = 8,4·10⁶ N.",
          "F ∝ H² − h², (H − h)² ga emas: chuqurlikdagi bosim ikkala tomonda ham katta, faqat farqi qoladi. Shu sababli suv ustunlari farqi bir xil bo‘lsa ham, chuqur suvli to‘g‘on ko‘proq yuklanadi."),
      rasm=ch(svg(480, 230,
                  zamin(20, 460, 200), suyuq(20, 50, 200, 150), suyuq(280, 140, 180, 60),
                  PG([(220, 30), (260, 30), (290, 200), (220, 200)], fill="#E3E1DA"),
                  olcham(40, 50, 40, 200, "10 m", d=(22, 4)), olcham(440, 140, 440, 200, "4 m", d=(-20, 4)),
                  T(240, 22, "to‘g‘on, eni 20 m", fs=13))))

# =================================================================== 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 5, "fzi_043", ["K3", "K6", "K7", "K2"], asl_daraja=3,
      integ="Gidrostatik bosim + kuch momenti va og‘irlik markazi (fzi_030)",
      sabab="Asl savol (uchburchak epyuraning og‘irlik markazi H/3) yodlangan natijani talab qiladi — 3-daraja. Endi chuqurlikda joylashgan darvoza olinadi: epyura trapetsiya, natijani superpozitsiya yoki moment orqali mustaqil topish kerak.",
      fizik="Asl javob (3,33 m) to‘g‘ri edi. Yangi model: trapetsiya epyurasi = to‘g‘ri to‘rtburchak (ρg·3) + uchburchak (ρg·2).",
      mat="Yangi javob 0,917 m ikki usulda: (1) trapetsiya og‘irlik markazi formulasi h(b + 2a)/(3(a + b)); (2) to‘rtburchak va uchburchak momentlari yig‘indisi.",
      savol=("To‘g‘ondagi tik to‘g‘ri to‘rtburchak shaklidagi darvozaning balandligi 2 m, uning yuqori qirrasi suv sirtidan 3 m "
             "chuqurlikda. Suv bosim kuchlarining teng ta’sir etuvchisi qo‘yilgan nuqta darvozaning pastki qirrasidan qanday "
             "balandlikda joylashgan? Atmosfera bosimini hisobga olmang."),
      ifoda="2*(5+2*3)/(3*(3+5))", birlik="m",
      xatolar=[("2/2", "bosimni darvoza bo‘ylab bir xil deb, kuchni o‘rtaga qo‘yish"),
               ("2/3", "epyurani uchburchak deb, «balandlikning 1/3 qismi» qoidasini qo‘llash"),
               ("2-2*(5+2*3)/(3*(3+5))", "masofani darvozaning yuqori qirrasidan o‘lchab qo‘yish")],
      t2="(1000*10*3*2*1+1000*10*2*2/2*(2/3))/(1000*10*3*2+1000*10*2*2/2)",
      y=Y("Darvoza balandligi h = 2 m; yuqori qirra chuqurligi 3 m, pastki qirra chuqurligi 5 m.",
          "Teng ta’sir etuvchi kuch qo‘yilgan nuqtaning pastki qirradan balandligi y.",
          "Bosim chuqurlik bilan chiziqli ortadi: yuqori qirrada ρg·3, pastki qirrada ρg·5. Bosim kuchlari epyurasi — trapetsiya. Uni to‘g‘ri to‘rtburchak (o‘zgarmas ρg·3) va uchburchak (0 dan ρg·2 gacha) yig‘indisi sifatida qarab, momentlar qoidasini qo‘llaymiz.",
          "F = F₁ + F₂; F·y = F₁y₁ + F₂y₂; y₁ = h/2, y₂ = h/3 (pastdan).",
          "Darvozaning 1 m eniga: F₁ ∝ 3·2 = 6, y₁ = 1 m; F₂ ∝ 2·2/2 = 2, y₂ = 2/3 m. y = (6·1 + 2·2/3)/(6 + 2) = 7,33/8 ≈ 0,917 m.",
          "Chegaraviy tekshirish: darvoza juda chuqurda bo‘lsa, bosim deyarli bir xil va y → h/2 = 1 m; darvoza sirtdan boshlansa y → h/3 = 0,667 m. Javob shu ikki qiymat orasida bo‘lishi shart."),
      rasm=ch(svg(440, 240,
                  suyuq(20, 40, 260, 180), L(20, 40, 280, 40, rang=TZ, w=1), zamin(20, 300, 220),
                  R(280, 20, 60, 200, fill="#E3E1DA"), R(276, 130, 10, 60, fill=JS), T(346, 165, "darvoza", anc="start", fs=13),
                  olcham(250, 40, 250, 130, "3 m", d=(-16, 4)), olcham(250, 130, 250, 190, "2 m", d=(-16, 4)),
                  nuqtali(250, 190, 276, 190), nuqtali(250, 130, 276, 130), T(380, 200, "y = ?", fs=14, anc="start"))))

# =================================================================== 15
B.asl(15, "saqlandi", 4, "fzi_044", ["K1", "K3", "K2"], asl_daraja=4, t2="(800*20/1000)/(1+2/6)*(2/6)",
      integ="Tutash idishlar + gidrostatik bosim (fzi_043) + suyuqlik hajmining saqlanishi",
      fizik="Model to‘g‘ri: tor tirsakdagi suv tushishi x, keng tirsakdagi ko‘tarilish x/3; chegara sathida bosimlar teng.",
      mat=f"{TO}: 4 sm; ikkinchi usul — sathlar farqi 4x/3 = 16 sm, x = 12 sm, ko‘tarilish 12/3.",
      y=Y("S₁ = 2 sm², S₂ = 6 sm²; yog‘ hajmi 40 sm³, ρ_y = 800 kg/m³, ρ_s = 1000 kg/m³.",
          "Keng tirsakdagi suv sathining ko‘tarilishi.",
          "Suyuqlik siqilmaydi: tor tirsakdan siqib chiqarilgan suv hajmi keng tirsakka o‘tadi. Yog‘–suv chegarasi sathida ikki tirsakdagi bosimlar teng.",
          "h_y = V/S₁; S₁x = S₂y; ρ_y·h_y = ρ_s(x + y).",
          "h_y = 40/2 = 20 sm; y = x/3. 800·20 = 1000·(x + x/3) ⇒ x = 12 sm; y = 4 sm.",
          "Tirsaklar kesimi har xil bo‘lsa, sathlar bir xil masofaga siljimaydi: hajm saqlanishi tenglamasini albatta qo‘shing."),
      xato={"B": "tirsaklar kesimini bir xil deb, sathlar farqini teng bo‘lish: 16/2",
            "C": "tor tirsakdagi suv sathining tushishini javob deb olish",
            "D": "suv sathlari farqini (16 sm) ko‘tarilish deb olish"},
      rasm=ch(svg(440, 250,
                  suyuq(101, 120, 16, 115), suyuq(117, 205, 163, 30), suyuq(281, 80, 48, 155),
                  suyuq(101, 55, 16, 65, YOG),
                  L(100, 30, 100, 236, w=2.5), L(118, 30, 118, 205, w=2.5), L(280, 30, 280, 205, w=2.5), L(330, 30, 330, 236, w=2.5),
                  L(118, 205, 280, 205, w=2.5), L(100, 236, 330, 236, w=2.5),
                  nuqtali(60, 90, 380, 90), T(200, 84, "dastlabki sath", fs=12),
                  T(90, 66, "yog‘", anc="end", fs=13), T(109, 22, "S₁ = 2 sm²", fs=13), T(305, 22, "S₂ = 6 sm²", fs=13),
                  T(200, 150, "suv", fs=13), T(345, 160, "yog‘: 40 sm³", anc="start", fs=13), T(345, 184, "800 kg/m³", anc="start", fs=13))))

# =================================================================== 16 — murakkablashtirildi
B.asl(16, "murakkablashtirildi", 5, "fzi_047", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Arximed kuchi (gazlarda) + ideal gaz holat tenglamasi (molekulyar fizika)",
      sabab="Asl savol (geliyli shar) bitta ayirish amali — 2-daraja; asl B variant (11,1 kg) ham, C (10,9 kg) ham asoslangan edi. Issiq havo shari olinib, Arximed qonuni ideal gaz qonuni bilan tabiiy birlashtirildi.",
      fizik="Asl javob (9,1 kg) to‘g‘ri edi. Yangi model: shar pastdan ochiq — ichki bosim tashqi bosimga teng, shuning uchun ρ_ich = ρ₀T₀/T.",
      mat="Yangi javob 102 °C: T = 300/(1 − 120/600) = 375 K; ikkinchi usul — ρ_ich = ρ₀ − M/V = 0,96 kg/m³, T = T₀ρ₀/ρ_ich.",
      savol=("Hajmi 500 m³ bo‘lgan issiq havo sharining qobig‘i, savati va yuki bilan birga massasi 120 kg. Shar pastdan "
             "ochiq. Tashqi havo temperaturasi 27 °C, zichligi 1,2 kg/m³. Shar ko‘tarila boshlashi uchun undagi havoni kamida "
             "qanday temperaturagacha qizdirish kerak? Qobiq hajmini hisobga olmang."),
      ifoda="300/(1-120/(500*1.2))-273", birlik="°C",
      xatolar=[("27/(1-120/(500*1.2))", "gaz qonunida Selsiy temperaturasidan foydalanish"),
               ("300*(1+120/(500*1.2))-273", "zichlikni temperaturaga chiziqli kamayadi deb olish: ρ = ρ₀(2 − T/T₀)"),
               ("300/(1-120/(500*1.2))", "kelvindagi javobni Selsiy shkalasiga o‘tkazmaslik")],
      t2="300*1.2/(1.2-120/500)-273",
      y=Y("V = 500 m³, M = 120 kg, t₀ = 27 °C (T₀ = 300 K), ρ₀ = 1,2 kg/m³; shar pastdan ochiq (p_ich = p₀).",
          "Ichki havoning eng kichik temperaturasi t.",
          "Havo ham suyuqlik kabi Arximed kuchi bilan ta’sir qiladi. Shar ko‘tarilishi uchun Arximed kuchi qobiq-yuk og‘irligi va ichki issiq havo og‘irligi yig‘indisidan katta bo‘lishi kerak. Bosim o‘zgarmas bo‘lgani uchun ideal gaz zichligi temperaturaga teskari proporsional.",
          "ρ₀gV ≥ Mg + ρ_ich·gV; ρ_ich = ρ₀T₀/T (p = const).",
          "ρ_ich ≤ ρ₀ − M/V = 1,2 − 0,24 = 0,96 kg/m³. T ≥ T₀ρ₀/ρ_ich = 300·1,2/0,96 = 375 K, ya’ni t ≈ 102 °C.",
          "Gaz qonunlarida faqat absolut temperatura ishlatiladi. Natija real: issiq havo sharlarida havo taxminan 100 °C gacha isitiladi; M/(ρ₀V) → 1 bo‘lsa, T → ∞ — bunday sharni issiq havo ko‘tara olmaydi."),
      rasm=ch(svg(420, 260,
                  P("M210 30 C120 30 110 120 175 168 L245 168 C310 120 300 30 210 30 Z", fill=JS),
                  L(178, 168, 195, 200, w=1.5), L(242, 168, 225, 200, w=1.5), R(190, 200, 40, 26, fill="#F1E2C6"),
                  T(210, 100, "t = ?", fs=15, b=True), T(210, 125, "V = 500 m³", fs=13),
                  T(320, 60, "t₀ = 27 °C", anc="start", fs=14), T(320, 84, "ρ₀ = 1,2 kg/m³", anc="start", fs=14),
                  T(320, 200, "M = 120 kg", anc="start", fs=14), T(210, 250, "pastdan ochiq", fs=12))))

# =================================================================== 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 4, "fzi_047", ["K5", "K1", "K2", "K8"], asl_daraja=3,
      integ="Arximed kuchi + gidrostatik tortish tajribasi (zichlikni o‘lchash)",
      sabab="Asl savol (uchta o‘lchovdan zichlik) — standart algoritm, 3-daraja. Tajriba sharti real xato manbai bilan boyitildi: suyuqlikda jism to‘liq botmagan, botgan ulushni hisobga olish kerak.",
      fizik="Asl javob (800 kg/m³) to‘g‘ri edi. Yangi model: F_A suyuqlikda faqat botgan qism hajmiga mos (0,8V).",
      mat="Yangi javob 800 kg/m³: V = 5 N/(ρ_suv g) = 5·10⁻⁴ m³, F_A = 3,2 N = ρ·g·0,8V; ikkinchi usul — ρ = ρ_suv·(15 − 11,8)/(15 − 10)/0,8.",
      savol=("Jism dinamometrga osilgan. Havoda dinamometr 15 N, suvga to‘liq botirilganda 10 N ko‘rsatdi. Noma’lum "
             "suyuqlikda jism hajmining faqat 4/5 qismi botganda dinamometr 11,8 N ni ko‘rsatdi. Suyuqlik zichligini toping. "
             "Suv zichligi 1000 kg/m³, g = 10 m/s²."),
      ifoda="(15-11.8)/(10*0.8*(15-10)/(1000*10))", birlik="kg/m³",
      xatolar=[("(15-11.8)/(10*(15-10)/(1000*10))", "jism to‘liq botgan deb, botgan ulushni hisobga olmaslik"),
               ("(15-11.8)/(10*(15-10)/(1000*10))*0.8", "botgan ulushga bo‘lish o‘rniga ko‘paytirish"),
               ("11.8/10*1000", "dinamometr ko‘rsatishlari nisbatini zichliklar nisbati deb olish")],
      t2="1000*(15-11.8)/(15-10)/0.8",
      y=Y("P = 15 N (havoda), P_s = 10 N (suvda, to‘liq botgan), P_x = 11,8 N (suyuqlikda, 4/5 qismi botgan); ρ_suv = 1000 kg/m³.",
          "Suyuqlik zichligi ρ.",
          "Dinamometr ko‘rsatishlari farqi — Arximed kuchi. Suvdagi to‘liq botish jism hajmini beradi; suyuqlikda Arximed kuchi faqat botgan qism hajmi bilan aniqlanadi.",
          "F_A = P − P_ko‘rs; F_A = ρ·g·V_bot.",
          "Suvda F_A = 5 N ⇒ V = 5/(1000·10) = 5·10⁻⁴ m³. Suyuqlikda F_A = 15 − 11,8 = 3,2 N, V_bot = 0,8·5·10⁻⁴ = 4·10⁻⁴ m³. ρ = 3,2/(10·4·10⁻⁴) = 800 kg/m³.",
          "Gidrostatik tortishda jism to‘liq botirilganini va idish devoriga tegmasligini tekshirish — tajribaning asosiy sharti; aks holda natija tizimli xatoga ega bo‘ladi."),
      rasm=ch(svg(480, 250,
                  shift(20, 460, 18),
                  dinamometr(80, 30, 110, "15 N"), jism(62, 110, 36, 40), T(80, 230, "havoda", fs=13),
                  dinamometr(240, 30, 110, "10 N"), idsh(195, 95, 90, 120, 100), jism(222, 125, 36, 40), T(240, 238, "suvda", fs=13),
                  dinamometr(400, 30, 110, "11,8 N"), idsh(355, 95, 90, 120, 82, fill=YOG), jism(382, 125, 36, 40), T(400, 238, "suyuqlikda", fs=13),
                  T(452, 150, "4/5", anc="start", fs=12))))

# =================================================================== 18
B.asl(18, "saqlandi", 4, "fzi_047", ["K1", "K3", "K2"], asl_daraja=4, t2="890/(1/2)/1-890/8.9",
      integ="Arximed kuchi + zichlik (fzi_015)",
      fizik="Model to‘g‘ri: yarmi botgan suzish sharti V = 2m/ρ_suv; bo‘shliq = umumiy hajm − mis hajmi.",
      mat=f"{TO}: 1 680 sm³; ikkinchi usul — V = 1 780 sm³, V_mis = 100 sm³.",
      y=Y("m = 890 g, ρ_mis = 8,9 g/sm³, ρ_suv = 1 g/sm³; shar yarmigacha botgan.",
          "Bo‘shliq hajmi V_b.",
          "Suzish sharti: Arximed kuchi og‘irlikka teng; botgan hajm shar hajmining yarmi.",
          "ρ_suv·V/2 = m; V_b = V − m/ρ_mis.",
          "V = 2·890/1 = 1 780 sm³; V_mis = 890/8,9 = 100 sm³; V_b = 1 680 sm³.",
          "Suzish shartidan har doim jismning tashqi (umumiy) hajmi topiladi — ichki tuzilishi (bo‘shliq) esa material zichligidan alohida aniqlanadi."),
      xato={"A": "shar to‘liq botgan deb V = 890 sm³ olib, mis hajmini ayirish",
            "B": "shar to‘liq botgan deb, umumiy hajmni bo‘shliq deb olish",
            "D": "umumiy hajmni bo‘shliq deb olish — mis devorlar hajmini unutish"},
      rasm=ch(svg(420, 220,
                  suyuq(40, 110, 340, 95), L(40, 205, 380, 205, w=2.5), L(40, 110, 380, 110, rang=TZ, w=1),
                  C(210, 110, 62, fill="#E9B98F"), C(210, 110, 50, fill="#fff"), T(210, 115, "bo‘shliq", fs=13),
                  T(300, 50, "m = 890 g", anc="start", fs=14), T(300, 74, "mis, 8900 kg/m³", anc="start", fs=14), T(70, 190, "suv", fs=13))))

# =================================================================== 19 — murakkablashtirildi
B.asl(19, "murakkablashtirildi", 5, "fzi_048", ["K5", "K6", "K2", "K8"], asl_daraja=1,
      integ="Bernulli qonuni + tutash idishlar (fzi_044) + ideal gaz holat tenglamasi; Pito–Prandtl naychasi",
      sabab="Asl savol bitta formulaga son qo‘yish (1-daraja); asl D variant (80 m/s) asoslanmagan edi. Endi dinamik bosim spirtli manometrdan, havo zichligi esa balandlikdagi bosim va temperaturadan topiladi.",
      fizik="Asl javob (56,6 m/s) to‘g‘ri edi. Yangi model: Δp = ρ_sp·g·Δh (havo zichligi spirtnikiga nisbatan e’tiborsiz), ρ_havo = pM/(RT).",
      mat="Yangi javob 61,0 m/s: ρ = 0,8·10⁵·0,029/(8,31·260) ≈ 1,074 kg/m³, Δp = 2 000 Pa; ikkinchi usul — v = √(2ρ_sp gΔh·RT/(pM)).",
      savol=("Samolyotdagi Pito–Prandtl naychasi spirtli U simon manometrga ulangan; manometrdagi spirt sathlari farqi 25 sm. "
             "Uchish balandligida havo bosimi 0,8·10⁵ Pa, temperaturasi −13 °C. Samolyotning havoga nisbatan tezligini toping. "
             "Spirt zichligi 800 kg/m³, havoning molyar massasi 0,029 kg/mol, R = 8,31 J/(mol·K), g = 10 m/s²."),
      ifoda="sqrt(2*800*10*0.25/(0.8e5*0.029/(8.31*260)))", birlik="m/s",
      xatolar=[("sqrt(2*800*10*0.25/1.29)", "havo zichligini normal sharoitdagi 1,29 kg/m³ deb olish"),
               ("sqrt(800*10*0.25/(0.8e5*0.029/(8.31*260)))", "dinamik bosimda 1/2 ni unutish: Δp = ρv²"),
               ("sqrt(2*1000*10*0.25/(0.8e5*0.029/(8.31*260)))", "manometrda suv bor deb, suv zichligini qo‘yish")],
      t2="sqrt(2*800*10*0.25*8.31*260/(0.8e5*0.029))",
      y=Y("Δh = 0,25 m, ρ_sp = 800 kg/m³; p = 0,8·10⁵ Pa, T = 260 K, M = 0,029 kg/mol.",
          "Samolyot tezligi v.",
          "Naychaning old teshigida oqim to‘xtaydi — u yerda to‘liq bosim p + ρv²/2; yon teshiklar statik bosim p ni oladi. Bosimlar farqini manometr o‘lchaydi. Havo zichligi uchish balandligidagi bosim va temperaturaga bog‘liq.",
          "ρv²/2 = ρ_sp·g·Δh; ρ = pM/(RT).",
          "ρ = 0,8·10⁵·0,029/(8,31·260) ≈ 1,074 kg/m³. Δp = 800·10·0,25 = 2 000 Pa. v = √(2·2 000/1,074) ≈ 61,0 m/s.",
          "Pito naychasi «havoga nisbatan» tezlikni beradi va havo zichligiga sezgir: balandlikda zichlik kamaygani uchun bir xil manometr ko‘rsatishi kattaroq tezlikka mos keladi."),
      rasm=ch(svg(510, 250,
                  L(60, 70, 360, 70, w=2.5), L(60, 90, 360, 90, w=2.5), L(60, 70, 60, 90, w=0.1), L(120, 76, 360, 76, w=1.4),
                  C(60, 80, 3, fill=S), T(60, 112, "old teshik", fs=12), L(200, 66, 200, 70, w=3), L(200, 90, 200, 94, w=3),
                  T(200, 56, "yon teshiklar", fs=12),
                  L(330, 90, 330, 220, w=2), L(346, 90, 346, 205, w=2), L(410, 90, 410, 205, w=2), L(426, 90, 426, 220, w=2),
                  L(360, 76, 418, 76, w=2), L(418, 76, 418, 90, w=2), L(346, 205, 410, 205, w=2), L(330, 220, 426, 220, w=2),
                  suyuq(331, 150, 14, 69, SPR), suyuq(346, 206, 64, 13, SPR), suyuq(411, 175, 14, 44, SPR),
                  nuqtali(345, 150, 450, 150), nuqtali(426, 175, 450, 175), olcham(445, 150, 445, 175, "", d=(0, 0)), T(455, 167, "25 sm", anc="start", fs=13),
                  st(20, 150, 110, 150, rang=TZ, matn="havo oqimi", dx=8, dy=5, anc="start"),
                  T(150, 200, "p = 0,8·10⁵ Pa", fs=13), T(150, 224, "t = −13 °C", fs=13), T(378, 240, "spirt", fs=12))))

# =================================================================== 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_048", ["K3", "K6", "K2", "K8"], asl_daraja=2,
      integ="Bernulli qonuni + kuchlar muvozanati (dinamika)",
      sabab="Asl savol Bernulli formulasiga son qo‘yish — 2-daraja; asl C variant (7 800 N) asoslanmagan edi. Teskari masala: samolyotning tekis gorizontal uchishi shartidan qanot ostidagi oqim tezligi topiladi.",
      fizik="Asl javob (15 600 N) to‘g‘ri edi. Yangi model: ko‘taruvchi kuch = og‘irlik, Δp = mg/S, v_ost² = v_ust² − 2Δp/ρ.",
      mat="Yangi javob 59,7 m/s ikki usulda: (1) √(4900 − 1333); (2) √(v_ust² − 2mg/(ρS)).",
      savol=("Massasi 1600 kg bo‘lgan samolyot gorizontal tekis uchmoqda. Qanotlar yuzi 20 m², qanot ustidagi havo oqimining "
             "tezligi 70 m/s. Ko‘taruvchi kuch faqat qanot ustidagi va ostidagi bosimlar farqidan hosil bo‘ladi deb hisoblab, "
             "qanot ostidagi oqim tezligini toping. Havo zichligi 1,2 kg/m³, g = 10 m/s²."),
      ifoda="sqrt(70**2-2*1600*10/(20*1.2))", birlik="m/s",
      xatolar=[("sqrt(70**2-1600*10/(20*1.2))", "Bernulli tenglamasida 1/2 ni unutish"),
               ("70-sqrt(2*1600*10/(20*1.2))", "kvadratlar ayirmasi o‘rniga tezliklar ayirmasining kvadratini olish"),
               ("sqrt(70**2+2*1600*10/(20*1.2))", "qanot ostida tezlik katta deb, ishorani teskari olish")],
      t2="sqrt(4900-2*800/1.2)",
      y=Y("m = 1600 kg, S = 20 m², v_ust = 70 m/s, ρ = 1,2 kg/m³; gorizontal tekis uchish.",
          "Qanot ostidagi oqim tezligi v_ost.",
          "Tekis gorizontal uchishda ko‘taruvchi kuch og‘irlikni muvozanatlaydi. Bernulli tenglamasiga ko‘ra tezlik katta joyda bosim kichik: qanot ustida bosim pastroq, ostida yuqoriroq.",
          "(p_ost − p_ust)S = mg; p_ost − p_ust = ρ(v_ust² − v_ost²)/2.",
          "Δp = 16 000/20 = 800 Pa. v_ost² = 4 900 − 2·800/1,2 = 4 900 − 1 333 = 3 567 ⇒ v_ost ≈ 59,7 m/s.",
          "Ko‘taruvchi kuch tezliklar kvadratlari ayirmasiga bog‘liq: kichik tezlik farqi ham katta kuch beradi, chunki u (v₁ + v₂) ga ko‘paytiriladi."),
      rasm=ch(svg(480, 200,
                  P("M90 110 C120 60 260 50 400 105 C300 112 160 125 90 110 Z", fill=JS),
                  P("M30 85 C140 45 280 45 460 95", rang=KL, w=1.2, dash="5 4"), P("M30 140 C150 140 300 140 460 120", rang=KL, w=1.2, dash="5 4"),
                  st(150, 22, 230, 22, rang=TZ, matn="v_ust = 70 m/s", dx=10, dy=5, anc="start"),
                  st(150, 160, 230, 160, rang=TZ, matn="v_ost = ?", dx=10, dy=5, anc="start"),
                  T(440, 185, "S = 20 m², m = 1600 kg", anc="end", fs=13))))

# =================================================================== 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 4, "fzi_043", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Gidrostatika noinersial sanoq sistemasida (fzi_016) + suyuqlik hajmining saqlanishi",
      sabab="Asl savol (to‘la sisternada sathlar farqi) bitta formula — 3-daraja; asl C variant (0,4 m) aslida g + a xatosiga mos edi. Endi qisman to‘ldirilgan sisternada suv to‘kilmaydigan eng katta tezlanish so‘raladi: sirt o‘rtadan buriladi (hajm saqlanadi).",
      fizik="Asl javob (0,5 m) to‘g‘ri edi. Yangi model: sirt tg θ = a/g qiyalikda, idish o‘rtasi atrofida buriladi; orqa devorda ko‘tarilish L·a/(2g).",
      mat="Yangi javob 2 m/s² ikki usulda: a = 2g(H − h₀)/L va tg θ = 0,2/1.",
      savol=("Uzunligi 2 m, balandligi 1,2 m bo‘lgan ochiq to‘g‘ri burchakli sisternada suv chuqurligi 1 m. Sisterna gorizontal "
             "yo‘lda tekis tezlanuvchan harakat qila boshladi. Suv to‘kilmasligi uchun tezlanish eng ko‘pi bilan qancha bo‘lishi "
             "mumkin? g = 10 m/s²."),
      ifoda="2*10*(1.2-1)/2", birlik="m/s²",
      xatolar=[("10*(1.2-1)/2", "sirt old devor tubi atrofida buriladi deb, ko‘tarilishni butun uzunlikka bog‘lash (hajm saqlanishini unutish)"),
               ("10*(1.2-1)/(1-(1.2-1))", "samarali tortilishni g + a deb olish: tg θ = a/(g + a)"),
               ("2*2*10*(1.2-1)/2", "sathlar farqini 2(H − h₀) deb olib, uni yarim uzunlikka bo‘lish")],
      t2="10*tan(atan((1.2-1)/(2/2)))",
      y=Y("L = 2 m, H = 1,2 m, h₀ = 1 m; g = 10 m/s².",
          "Suv to‘kilmaydigan eng katta tezlanish a.",
          "Sisterna bilan bog‘langan sistemada suvga g va −a inersiya tezlanishlarining yig‘indisi ta’sir qiladi; suv sirti shu natijaviy vektorga tik bo‘lib, gorizontga tg θ = a/g burchak ostida qiyalanadi. Suv hajmi saqlangani uchun sirt idish o‘rtasi atrofida buriladi: orqa devorda ko‘tarilish, old devorda shuncha pasayish.",
          "Δh_orqa = (L/2)·tg θ = La/(2g) ≤ H − h₀.",
          "a ≤ 2g(H − h₀)/L = 2·10·0,2/2 = 2 m/s².",
          "Qisman to‘ldirilgan idishda qiyalangan sirt o‘rtadagi o‘q atrofida aylanadi — bu hajm saqlanishining natijasi. Shu bilan birga suv old devor tubini ochib qo‘ymasligini ham tekshiring: old devorda chuqurlik 0,8 m > 0."),
      rasm=ch(svg(480, 230,
                  zamin(20, 460, 200), suyuq(101, 80, 278, 98), PL([(100, 50), (100, 178), (380, 178), (380, 50)], w=2.5),
                  C(150, 188, 11), C(330, 188, 11), L(100, 178, 380, 178, w=4),
                  olcham(100, 30, 380, 30, "L = 2 m", d=(0, -6)), olcham(70, 50, 70, 178, "1,2 m", d=(-24, 4)),
                  olcham(400, 80, 400, 178, "1 m", d=(16, 4)), st(250, 120, 330, 120, rang=TL, matn="a", dx=10, dy=5, anc="start"))))

# =================================================================== 22 — murakkablashtirildi
B.asl(22, "murakkablashtirildi", 4, "fzi_048", ["K3", "K6", "K1"], asl_daraja=2,
      integ="Torichelli formulasi + noinersial sanoq sistemasi (fzi_021); gidrostatik bosim (fzi_043)",
      sabab="Asl savol (liftdagi bosim) ρ(g + a)h ga son qo‘yish — 2-daraja. Endi liftdagi bakdan oqib chiqish tezligi so‘raladi: Torichelli formulasini «og‘irlashgan» sistemaga ko‘chirish kerak.",
      fizik="Asl javob (24 kPa) to‘g‘ri edi. Yangi model: bakka nisbatan oqim uchun samarali tezlanish g + a; v = √(2(g + a)h).",
      mat="Yangi javob 6,57 m/s ikki usulda: (1) √(2·12·1,8); (2) tubdagi bosim ρ(g + a)h = 21,6 kPa = ρv²/2.",
      savol=("Lift yuqoriga 2 m/s² tezlanish bilan ko‘tarilmoqda. Liftdagi keng bakda suv chuqurligi 1,8 m; bak tubidagi kichik "
             "teshikdan suv oqib chiqmoqda. Suvning bakka nisbatan oqib chiqish tezligini toping. g = 10 m/s²."),
      ifoda="sqrt(2*(10+2)*1.8)", birlik="m/s",
      xatolar=[("sqrt(2*10*1.8)", "liftning tezlanishini hisobga olmaslik"),
               ("sqrt(2*(10-2)*1.8)", "tezlanish yo‘nalishini teskari olish: g − a"),
               ("sqrt((10+2)*1.8)", "Torichelli formulasida 2 ni unutish")],
      t2="sqrt(2*1000*(10+2)*1.8/1000)",
      y=Y("a = 2 m/s² (yuqoriga), h = 1,8 m, g = 10 m/s²; bak keng (sath sekin pasayadi).",
          "Suvning bakka nisbatan oqib chiqish tezligi v.",
          "Lift bilan bog‘langan noinersial sistemada suyuqlikka g ga qo‘shimcha ravishda pastga yo‘nalgan a inersiya tezlanishi ta’sir qiladi: samarali tezlanish g + a. Bu sistemada Bernulli tenglamasi va Torichelli formulasi g o‘rniga g + a bilan o‘rinli.",
          "p_tub = ρ(g + a)h; ρv²/2 = ρ(g + a)h ⇒ v = √(2(g + a)h).",
          "Tubdagi ortiqcha bosim 1000·12·1,8 = 21,6 kPa. v = √(2·12·1,8) = √43,2 ≈ 6,57 m/s.",
          "Noinersial sistemadagi gidrostatika va gidrodinamika uchun yagona qoida: g ni samarali tezlanish g − a⃗ bilan almashtiring. Vaznsizlikda (a = −g) suv teshikdan umuman oqmaydi."),
      rasm=ch(svg(420, 260,
                  R(40, 20, 260, 220, fill="#fff"), L(170, 0, 170, 20, w=2),
                  idsh(150, 80, 130, 130, 110), L(215, 210, 215, 214, rang="#fff", w=6),
                  P("M215 211 Q216 225 213 238", rang=TZ, w=2), olcham(128, 100, 128, 210, "1,8 m", d=(-24, 4)),
                  st(360, 170, 360, 80, rang=TL, matn="a = 2 m/s²", dx=0, dy=-12), T(225, 232, "teshik", anc="start", fs=12))))

# =================================================================== 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 5, "fzi_047", ["K3", "K7", "K8", "K1"], asl_daraja=3,
      integ="Arximed kuchi ikki suyuqlikda + suzish rejimini tekshirish",
      sabab="Asl savol (ikki suyuqlik chegarasidagi kub) standart tenglama — 3-daraja; asl C variant (7,5 sm) asoslanmagan edi. Yog‘ qatlami yupqa qilib berildi: kub yog‘dan chiqib turadimi-yo‘qmi, avval rejimni aniqlash kerak.",
      fizik="Asl javob (5 sm) to‘g‘ri edi. Yangi holatda «to‘liq botgan» farazi qarama-qarshilikka olib keladi (5 + 5 > 3 + 5), demak kub havoga chiqib turadi.",
      mat="Yangi javob 6,6 sm: 900·10 = 1000x + 800·3; tekshirish x + 3 = 9,6 sm < 10 sm.",
      savol=("Keng idishdagi suv ustiga qalinligi 3 sm bo‘lgan yog‘ qatlami (zichligi 800 kg/m³) quyilgan. Unga qirrasi 10 sm, "
             "zichligi 900 kg/m³ bo‘lgan kub qo‘yildi va u muvozanatda suzib qoldi. Kubning suvga botgan qismining "
             "balandligini toping."),
      ifoda="(900*10-800*3)/1000", birlik="sm",
      xatolar=[("10*(900-800)/(1000-800)", "kubni yog‘ bilan to‘liq qoplangan deb olish — qatlam qalinligi 3 sm ekanini tekshirmaslik"),
               ("900*10/1000", "yog‘ qatlamining Arximed kuchini hisobga olmaslik"),
               ("(900*3-800*3)/(1000-900)", "faqat botgan qism og‘irligini Arximed kuchiga tenglash")],
      t2="10*0.9-3*0.8",
      y=Y("Yog‘ qatlami d = 3 sm, ρ_y = 800 kg/m³; kub a = 10 sm, ρ_k = 900 kg/m³; ρ_s = 1000 kg/m³.",
          "Kubning suvdagi qismi balandligi x.",
          "Kub og‘irligini suv va yog‘ning Arximed kuchlari muvozanatlaydi. Avval rejimni aniqlash kerak: «kub to‘liq yog‘ ostida» farazi x = 5 sm beradi, lekin unda yog‘ qatlami 5 sm bo‘lishi kerak edi — bizda esa 3 sm. Demak kubning yuqori qismi havoda, yog‘da esa uning to‘liq 3 sm li qismi turadi.",
          "ρ_k·a = ρ_s·x + ρ_y·d (1 sm² asosga nisbatan).",
          "900·10 = 1000x + 800·3 ⇒ x = (9 000 − 2 400)/1 000 = 6,6 sm. Tekshirish: x + d = 9,6 sm < 10 sm — kub 0,4 sm havoga chiqib turadi, rejim to‘g‘ri tanlangan.",
          "Ko‘p qatlamli suzish masalalarida avval qaysi qatlamlar jismni kesib o‘tishini aniqlang va natijani geometrik shart bilan tekshiring."),
      rasm=ch(svg(480, 230,
                  suyuq(41, 110, 278, 95), suyuq(41, 86, 278, 24, YOG), PL([(40, 50), (40, 205), (320, 205), (320, 50)], w=2.5),
                  olcham(340, 86, 340, 110, "3 sm", d=(22, 4)), T(70, 104, "yog‘", anc="start", fs=13), T(70, 190, "suv", anc="start", fs=13),
                  jism(390, 60, 60, 60), olcham(390, 135, 450, 135, "10 sm", d=(0, 16)), T(420, 95, "900", fs=12),
                  st(380, 70, 270, 70, rang=KL, w=1.5), T(420, 50, "kub", fs=13))))

# =================================================================== 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 4, "fzi_045", ["K3", "K6", "K2", "K8"], asl_daraja=2,
      integ="Atmosfera va gidrostatik bosim (fzi_043) + ideal gaz birlashgan gaz qonuni",
      sabab="Asl savol izotermik jarayonda ikki bosim nisbati — 2-daraja; asl A variant (1,5 marta) asoslanmagan edi. Ko‘l tubi sovuqroq: birlashgan gaz qonuni va bosimlarni birga qo‘llash talab etiladi.",
      fizik="Asl javob (3 marta) to‘g‘ri edi. Yangi model: pV/T = const; p₁ = p₀ + ρgh, T₁ = 280 K, T₂ = 300 K.",
      mat="Yangi javob 3,21 marta: (3·10⁵/10⁵)·(300/280); ikkinchi usul — (1 + ρgh/p₀)·T₂/T₁.",
      savol=("Ko‘lning 20 m chuqurligidagi tubidan havo pufakchasi ko‘tarilib, sirtga chiqdi. Tubdagi suv temperaturasi 7 °C, "
             "sirtdagisi 27 °C; pufakchadagi havo temperaturasi suvnikiga teng bo‘lib boradi. Pufakcha hajmi necha marta ortadi? "
             "Atmosfera bosimi 10⁵ Pa, g = 10 m/s², sirt taranglikni hisobga olmang."),
      ifoda="(1e5+1000*10*20)/1e5*300/280", birlik="marta",
      xatolar=[("(1e5+1000*10*20)/1e5", "temperatura o‘zgarishini hisobga olmaslik (izotermik deb olish)"),
               ("(1000*10*20)/1e5*300/280", "chuqurlikdagi bosimda atmosfera bosimini unutish"),
               ("(1e5+1000*10*20)/1e5*27/7", "gaz qonunida Selsiy temperaturasidan foydalanish")],
      t2="(1+1000*10*20/1e5)*(273+27)/(273+7)",
      y=Y("h = 20 m, p₀ = 10⁵ Pa, t₁ = 7 °C (280 K), t₂ = 27 °C (300 K), ρ = 1000 kg/m³.",
          "Hajmlar nisbati V₂/V₁.",
          "Pufakchadagi havo miqdori o‘zgarmaydi; uning bosimi atrofdagi suv bosimiga teng. Ham bosim, ham temperatura o‘zgaradi — birlashgan gaz qonuni qo‘llanadi.",
          "p₁V₁/T₁ = p₂V₂/T₂; p₁ = p₀ + ρgh; p₂ = p₀.",
          "p₁ = 10⁵ + 2·10⁵ = 3·10⁵ Pa. V₂/V₁ = (p₁/p₂)·(T₂/T₁) = 3·300/280 ≈ 3,21 marta.",
          "Har 10 m suv ustuni taxminan bir atmosferaga teng. Bosim va temperatura bir yo‘nalishda ta’sir qiladi: pasaygan bosim ham, isish ham hajmni oshiradi."),
      rasm=ch(svg(420, 240,
                  suyuq(30, 50, 360, 160), L(30, 50, 390, 50, rang=TZ, w=1), zamin(30, 390, 210),
                  C(200, 190, 6, fill="#fff"), C(200, 56, 11, fill="#fff", rang=KL, w=1.4),
                  st(200, 176, 200, 74, rang=KL, w=1.4), olcham(80, 50, 80, 210, "h = 20 m", d=(36, -40)),
                  T(250, 196, "t₁ = 7 °C", anc="start", fs=14), T(250, 80, "t₂ = 27 °C", anc="start", fs=14),
                  T(390, 34, "p₀ = 10⁵ Pa", anc="end", fs=14))))

# =================================================================== 25 — murakkablashtirildi
B.asl(25, "murakkablashtirildi", 4, "fzi_045", ["K1", "K6", "K2", "K8"], asl_daraja=1,
      integ="Atmosfera bosimi (birliklar) + gidrostatik bosim (fzi_043); tog‘ sharoitida nasos",
      sabab="Asl savol bitta formulaga son qo‘yish (1-daraja); asl B variant (6,25 m) asoslanmagan edi. Endi atmosfera bosimi tog‘da simob ustuni bilan berilgan: birliklarni simob → kerosin ustuniga o‘tkazish talab etiladi.",
      fizik="Asl javob (12,5 m) to‘g‘ri edi. Yangi model: ρ_k·g·h = ρ_sim·g·H, H = 0,6 m.",
      mat="Yangi javob 10,2 m ikki usulda: (1) 0,6·13 600/800; (2) p = 13 600·10·0,6 = 81 600 Pa, h = p/(ρ_k g).",
      savol=("Tog‘da barometr 60 sm sim. ust. bosimni ko‘rsatmoqda. Shu yerda porshenli so‘rish nasosi quduqdan kerosinni qanday "
             "eng katta balandlikka ko‘tara oladi? Kerosin zichligi 800 kg/m³, simobniki 13 600 kg/m³."),
      ifoda="0.6*13600/800", birlik="m",
      xatolar=[("1e5/(800*10)", "tog‘dagi bosim o‘rniga normal atmosfera bosimi 10⁵ Pa ni olish"),
               ("0.6*13600/1000", "kerosin o‘rniga suv zichligini qo‘yish"),
               ("60*1000/(800*10)", "1 sm sim. ust. ni 1000 Pa deb olish (birliklarni noto‘g‘ri o‘tkazish)")],
      t2="13600*10*0.6/(800*10)",
      y=Y("H = 60 sm sim. ust. = 0,6 m simob ustuni; ρ_k = 800 kg/m³, ρ_sim = 13 600 kg/m³.",
          "Kerosin ustunining eng katta balandligi h.",
          "So‘rish nasosi porshen ostida bosimni kamaytiradi; suyuqlikni atmosfera bosimi itarib chiqaradi. Ideal holda porshen ostida bosim nolga teng, shuning uchun ustun bosimi atmosfera bosimidan oshmaydi.",
          "ρ_k·g·h = p₀ = ρ_sim·g·H ⇒ h = H·ρ_sim/ρ_k.",
          "h = 0,6·13 600/800 = 10,2 m. (Paskalda: p₀ = 13 600·10·0,6 = 81 600 Pa.)",
          "Ustunlar balandligi zichliklarga teskari proporsional — bosimni Paskalga o‘tkazmasdan ham hisoblash mumkin. Tog‘da so‘rish nasoslarining imkoniyati pasayadi."),
      rasm=ch(svg(420, 260,
                  zamin(20, 400, 60), L(150, 60, 150, 230, w=2), L(166, 60, 166, 230, w=2),
                  R(130, 20, 56, 40, fill=JS), T(158, 45, "nasos", fs=12), suyuq(120, 200, 76, 40, YOG),
                  PL([(110, 180), (110, 245), (206, 245), (206, 180)], w=2.5), suyuq(151, 130, 14, 70, YOG),
                  olcham(230, 60, 230, 200, "h = ?", d=(24, 4)), T(330, 100, "barometr:", fs=13), T(330, 124, "60 sm sim. ust.", fs=14),
                  T(310, 225, "kerosin", fs=13))))

# =================================================================== 26 — murakkablashtirildi
B.asl(26, "murakkablashtirildi", 4, "fzi_046", ["K1", "K6", "K3", "K8"], asl_daraja=3,
      integ="Gidravlik press + gidrostatik bosim (fzi_043) + atmosfera bosimi (fzi_045)",
      sabab="Asl savol (yuzalar nisbati ko‘chishlardan) 3-daraja. Porshenlar turli balandlikda joylashgan pressda Paskal qonuni gidrostatik tuzatma bilan qo‘llanadi.",
      fizik="Asl javob (5 000 N) to‘g‘ri edi. Yangi model: katta porshen ostidagi bosim p₁ − ρgh; atmosfera bosimi ikkala porshenning tashqi tomonida bir xil.",
      mat="Yangi javob 4 100 N ikki usulda: (1) (10⁵ − 18 000)·0,05; (2) 100·500/10 − 900·10·2·0,05.",
      savol=("Gidravlik press porshenlarining yuzalari 10 sm² va 500 sm²; katta porshen kichigidan 2 m yuqorida joylashgan. "
             "Press moy (zichligi 900 kg/m³) bilan to‘ldirilgan. Kichik porshenga 100 N kuch qo‘yilganda katta porshen qanday "
             "yukni muvozanatda tuta oladi? Porshenlar vaznsiz, ishqalanish yo‘q, g = 10 m/s²."),
      ifoda="(100/10e-4-900*10*2)*500e-4", birlik="N",
      xatolar=[("100*500/10", "porshenlar balandliklari farqini hisobga olmaslik"),
               ("(100/10e-4+900*10*2)*500e-4", "yuqoridagi porshen ostida bosim ortadi deb, ρgh ni qo‘shish (ishora xatosi)"),
               ("(1e5+100/10e-4-900*10*2)*500e-4", "atmosfera bosimini faqat kichik porshen tomonda hisobga olish")],
      t2="100*500/10-900*10*2*500e-4",
      y=Y("S₁ = 10 sm², S₂ = 500 sm², h = 2 m, ρ = 900 kg/m³, F₁ = 100 N.",
          "Katta porshen ushlab turadigan yuk og‘irligi F₂.",
          "Paskal qonuni: tashqi bosim suyuqlikning har bir nuqtasiga o‘zgarishsiz uzatiladi. Lekin og‘irlik kuchi tufayli yuqoriroqdagi nuqtada bosim ρgh ga kichik. Atmosfera bosimi ikkala porshenning tashqi tomoniga bir xil ta’sir qiladi va qisqaradi.",
          "p₁ = F₁/S₁; p₂ = p₁ − ρgh; F₂ = p₂·S₂.",
          "p₁ = 100/10⁻³ = 10⁵ Pa; ρgh = 900·10·2 = 18 000 Pa; p₂ = 82 000 Pa; F₂ = 82 000·0,05 = 4 100 N.",
          "Ideal press formulasi F₂/F₁ = S₂/S₁ porshenlar bir sathda bo‘lganda aniq. Balandliklar farqi kuch yutug‘ini kamaytiradi; bu tuzatma kichik porshendagi bosim ρgh ga yaqin bo‘lganda hal qiluvchi bo‘ladi."),
      rasm=ch(svg(480, 250,
                  suyuq(81, 152, 28, 70), suyuq(81, 222, 330, 18), suyuq(231, 70, 180, 152),
                  PL([(80, 140), (80, 240), (412, 240), (412, 50)], w=2.5), PL([(110, 140), (110, 222), (230, 222), (230, 50)], w=2.5),
                  R(81, 144, 28, 8, fill=JS), R(231, 62, 180, 8, fill=JS), R(286, 26, 70, 36, fill="#fff"), T(321, 49, "F₂ = ?", fs=13),
                  st(95, 100, 95, 141, matn="F₁ = 100 N", dx=10, dy=-36, anc="start"),
                  nuqtali(110, 148, 450, 148), nuqtali(412, 66, 450, 66), olcham(445, 66, 445, 148, "2 m", d=(-18, 4)),
                  T(95, 175, "S₁", fs=13), T(321, 140, "S₂ = 500 sm²", fs=13), T(150, 210, "moy", fs=13), T(40, 132, "10 sm²", fs=12))))

# =================================================================== 27
B.asl(27, "saqlandi", 4, "fzi_048", ["K3", "K6", "K2", "K8"], asl_daraja=4, t2="sqrt(1**2*1/sqrt(1+2*10*0.2))",
      integ="Uzluksizlik tenglamasi + erkin tushish (fzi_008)",
      fizik="Model to‘g‘ri: oqim erkin tushadi, sarf o‘zgarmaydi, d ∝ v^(−1/2).",
      mat=f"{TO}: 0,669 sm; ikkinchi usul — v = √5 m/s, S/S₀ = 1/√5, d = √(1/√5).",
      y=Y("d₀ = 1 sm, v₀ = 1 m/s, h = 0,2 m, g = 10 m/s².",
          "20 sm pastdagi oqim diametri d.",
          "Suv zarralari erkin tushadi va tezlashadi; oqim uzilmasligi uchun sarf S·v har bir kesimda bir xil. Shuning uchun oqim pastga torayadi.",
          "v² = v₀² + 2gh; S·v = S₀·v₀; d = d₀√(v₀/v).",
          "v = √(1 + 4) ≈ 2,24 m/s; d = 1·√(1/2,24) ≈ 0,669 sm.",
          "Yuza diametr kvadratiga proporsional — shuning uchun diametr tezlikning kvadrat ildiziga teskari proporsional o‘zgaradi."),
      xato={"B": "diametrni tezlik kvadratiga teskari proporsional deb olish: d₀v₀²/v²",
            "C": "diametrni tezlikka teskari proporsional deb olish (yuza o‘rniga diametr)",
            "D": "oqim kesimi o‘zgarmaydi deb hisoblash"},
      rasm=ch(svg(400, 250,
                  P("M60 40 L200 40 L200 60 L215 60 L215 80 L185 80 L185 70 L60 70 Z", fill=JS),
                  P("M188 80 C190 140 194 180 194 230 L206 230 C206 180 210 140 212 80 Z", w=0, fill=SY),
                  P("M188 80 C190 140 194 180 194 230", w=1.5), P("M212 80 C210 140 206 180 206 230", w=1.5),
                  olcham(188, 92, 212, 92, "", d=(0, 0)), T(240, 96, "d₀ = 1 sm", anc="start", fs=14),
                  st(160, 90, 160, 130, rang=TZ, matn="v₀ = 1 m/s", dx=-12, dy=0, anc="end"),
                  nuqtali(212, 80, 345, 80), nuqtali(206, 210, 345, 210), olcham(335, 80, 335, 210, "20 sm", d=(28, 4)),
                  T(240, 236, "d = ?", anc="start", fs=14))))

# =================================================================== 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 5, "fzi_047", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Arximed kuchi + Guk qonuni (fzi_018) + geometrik bog‘lanish",
      sabab="Asl savol (yarmi botgan kub va dinamometr) ikki amal — 2-daraja. Endi kub prujinaga osilgan: suv ko‘tarilganda Arximed kuchi prujinani qisqartiradi va kub ko‘tariladi — botish chuqurligi sath ko‘tarilishidan kichik bo‘ladi.",
      fizik="Asl javob (22 N) to‘g‘ri edi. Yangi model: botish chuqurligi x, kub ko‘tarilishi F_A/k; x + F_A/k = Δh.",
      mat="Yangi javob 20,3 N: F_A = 100x (N, x — m), x + 0,2x = 0,08 ⇒ x = 0,0667 m; ikkinchi usul — F_A = kρga²Δh/(k + ρga²) = 6,67 N.",
      savol=("Qirrasi 10 sm bo‘lgan alyuminiy kub (zichligi 2700 kg/m³) bikirligi 500 N/m bo‘lgan prujinaga osilgan; kubning "
             "pastki yuzi keng idishdagi suv sirtiga tegib turibdi. Idishga asta-sekin suv quyilib, suv sathi 8 sm ko‘tarildi. "
             "Prujinaning taranglik kuchi qancha bo‘lib qoladi? g = 10 m/s²."),
      ifoda="2700*10*1e-3-500*1000*10*0.01*0.08/(500+1000*10*0.01)", birlik="N",
      xatolar=[("2700*10*1e-3-1000*10*0.01*0.08", "prujina qisqarib, kub ko‘tarilishini hisobga olmaslik (botish 8 sm deb olish)"),
               ("2700*10*1e-3-1000*10*0.01*0.1", "kub pastga tushadi deb, botish chuqurligini ortiq olish (kub to‘liq botadi)"),
               ("2700*10*1e-3", "Arximed kuchini umuman hisobga olmaslik")],
      t2="27-1000*10*0.01*(0.08/(1+1000*10*0.01/500))",
      y=Y("a = 0,1 m, ρ_Al = 2700 kg/m³, k = 500 N/m, sath ko‘tarilishi Δh = 0,08 m; ρ_s = 1000 kg/m³.",
          "Prujinaning yangi taranglik kuchi T.",
          "Suv kubni F_A kuch bilan yuqoriga itaradi, prujina taranglik kuchi shuncha kamayadi va prujina F_A/k ga qisqaradi — kub ko‘tariladi. Shuning uchun kubning botish chuqurligi x sath ko‘tarilishidan kichik.",
          "F_A = ρ_s·g·a²·x; x + F_A/k = Δh; T = mg − F_A.",
          "ρ_s g a² = 1000·10·0,01 = 100 N/m. x + 100x/500 = 0,08 ⇒ 1,2x = 0,08 ⇒ x ≈ 0,0667 m. F_A ≈ 6,67 N; mg = 27 N; T = 27 − 6,67 ≈ 20,3 N.",
          "Bu ikki «prujina»ning ketma-ket ulanishi: suv k_s = ρga² = 100 N/m bikirlikli prujina kabi ishlaydi. Chegaraviy holatlar: k → ∞ bo‘lsa x = Δh, k → 0 bo‘lsa kub suv bilan birga ko‘tariladi."),
      rasm=ch(svg(440, 250,
                  shift(140, 280, 20), idsh(100, 70, 220, 160, 80), prujina(210, 20, 210, 90, n=8, a=7), jism(180, 90, 60, 60, "Al"),
                  L(100, 102, 320, 102, rang=TZ, w=1.5, dash="6 4"), nuqtali(320, 102, 360, 102), nuqtali(320, 150, 360, 150),
                  olcham(345, 102, 345, 150, "8 sm", d=(24, 4)), T(108, 96, "yangi sath", anc="start", fs=12),
                  T(258, 55, "k = 500 N/m", anc="start", fs=14), olcham(255, 90, 255, 150, "10 sm", d=(26, 4)))))

# =================================================================== 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 4, "fzi_045", ["K5", "K6", "K2", "K8"], asl_daraja=1,
      integ="Atmosfera bosimining balandlik bilan o‘zgarishi + ideal gaz holat tenglamasi; barometr bilan balandlik o‘lchash",
      sabab="Asl savol bitta formulaga son qo‘yish — 1-daraja. Endi bino balandligi ikki barometr ko‘rsatishidan topiladi; havo zichligi berilmagan — uni holat tenglamasidan hisoblash kerak.",
      fizik="Asl javob (10,3 m) to‘g‘ri edi. Yangi model: kichik balandlikda ρ = pM/(RT) o‘zgarmas; Δp = ρgH.",
      mat="Yangi javob 57,2 m: ρ = 10⁵·0,029/(8,31·300) ≈ 1,163 kg/m³, Δp = 5·133 = 665 Pa; ikkinchi usul — H = ΔpRT/(pMg).",
      savol=("Bino ostida barometr 760 mm sim. ust., tomida 755 mm sim. ust. bosimni ko‘rsatdi. Havo temperaturasi 27 °C, "
             "bosimni taxminan 10⁵ Pa deb oling; 1 mm sim. ust. = 133 Pa, havoning molyar massasi 0,029 kg/mol, "
             "R = 8,31 J/(mol·K), g = 10 m/s². Bino balandligini toping."),
      ifoda="5*133/(1e5*0.029/(8.31*300)*10)", birlik="m",
      xatolar=[("5*133/(1.29*10)", "havo zichligini normal sharoit (0 °C) uchun 1,29 kg/m³ deb olish"),
               ("5*133/(1e5*0.029/(8.31*27)*10)", "holat tenglamasida Selsiy temperaturasidan foydalanish"),
               ("133/(1e5*0.029/(8.31*300)*10)", "bosimlar farqini 5 mm emas, 1 mm deb olish (har 1 mm ga mos balandlik)")],
      t2="5*133*8.31*300/(1e5*0.029*10)",
      y=Y("p₁ = 760 mm, p₂ = 755 mm sim. ust.; T = 300 K, p ≈ 10⁵ Pa, M = 0,029 kg/mol.",
          "Bino balandligi H.",
          "Kichik balandlik farqida havo zichligini o‘zgarmas deb olish mumkin; unda atmosfera bosimi suyuqlikdagidek chiziqli kamayadi. Zichlik holat tenglamasidan topiladi.",
          "ρ = pM/(RT); Δp = ρgH.",
          "Δp = 5·133 = 665 Pa. ρ = 10⁵·0,029/(8,31·300) ≈ 1,163 kg/m³. H = 665/(1,163·10) ≈ 57,2 m.",
          "Iliq havo siyrakroq: 27 °C da har 1 mm sim. ust. ga ≈ 11,4 m to‘g‘ri keladi, 0 °C da esa ≈ 10,3 m. Barometrik balandlik o‘lchashda temperaturani hisobga olish shart."),
      rasm=ch(svg(420, 250,
                  zamin(20, 400, 225), R(140, 40, 110, 185, fill=JS),
                  *[R(158 + 40 * i, 60 + 40 * j, 22, 24, fill="#fff", sw=1.5) for i in range(2) for j in range(4)],
                  C(195, 30, 9, fill="#fff"), T(212, 22, "755 mm sim. ust.", anc="start", fs=13),
                  C(110, 215, 9, fill="#fff"), T(20, 192, "760 mm sim. ust.", anc="start", fs=13),
                  olcham(285, 40, 285, 225, "H = ?", d=(30, 4)), T(390, 120, "t = 27 °C", anc="end", fs=14))))

# =================================================================== 30
B.asl(30, "saqlandi", 4, "fzi_043", ["K4", "K1", "K3"], asl_daraja=4, t2="((10.4-3.2)/(1.0-0.4))*1000/10",
      integ="Grafik tahlil + gidrostatik bosim ikki qatlamda (fzi_015)",
      fizik="Grafik va javob mos: sinish nuqtasi (0,4 m; 3,2 kPa) yog‘ uchun 800·10·0,4 = 3,2 kPa ga mos.",
      mat=f"{TO}: 1 200 kg/m³; ikkinchi usul — grafikning ikkinchi bo‘lagi qiyaligi 12 kPa/m = ρg.",
      y=Y("Grafik: p(0) = 0, p(0,4 m) = 3,2 kPa, p(1,0 m) = 10,4 kPa; yuqori qatlam — yog‘ (800 kg/m³).",
          "Pastki suyuqlik zichligi ρ₂.",
          "Har bir qatlamda gidrostatik bosim chuqurlik bilan chiziqli ortadi; grafik qiyaligi ρg. Sinish nuqtasi — suyuqliklar chegarasi.",
          "Δp = ρgΔh ⇒ ρ = Δp/(gΔh).",
          "Pastki qatlamda Δp = 10,4 − 3,2 = 7,2 kPa, Δh = 0,6 m: ρ₂ = 7 200/(10·0,6) = 1 200 kg/m³. Tekshirish: yuqori qatlam qiyaligi 3,2/0,4 = 8 kPa/m ⇒ 800 kg/m³ — shart bilan mos.",
          "p(h) grafigining har bir to‘g‘ri chiziqli bo‘lagi alohida qatlam: zichlikni qiyalikdan oling, umumiy nuqtalardan emas."),
      xato={"A": "yuqori qatlam (yog‘) zichligi — so‘ralgan suyuqlik emas",
            "B": "umumiy bosimni umumiy chuqurlikka bo‘lish: o‘rtacha zichlik 10,4/(10·1,0)",
            "C": "umumiy bosimni faqat pastki qatlam qalinligiga bo‘lish: 10,4/(10·0,6)"})

# ================================================================== yangi savollar (qamrov)
B.yangi(("Gorizontal quvurning ikki kesimiga tik shisha naychalar (pyezometrlar) ulangan. Jadvalda kesim yuzlari va "
         "naychalardagi suv ustunlarining balandliklari berilgan. Quvurning kesimi 4 sm² bo‘lgan uchinchi joyiga ulangan "
         "naychadagi suv ustuni balandligini toping. Suv ideal suyuqlik, g = 10 m/s²."),
        "fzi_048", ["K4", "K6", "K3", "K2"], daraja=5, ifoda="40-((10/4)**2-1)*1**2/(2*10)*100", birlik="sm",
        xatolar=[("25-(25-40)/(5-10)*(5-4)", "jadvaldagi h(S) bog‘lanishni chiziqli deb davom ettirish"),
                 ("40-(10/4)**2*1**2/(2*10)*100", "birinchi kesimdagi tezlikni hisobga olmaslik: h₃ = h₁ − v₃²/(2g)"),
                 ("40-((10/4)-1)**2*1**2/(2*10)*100", "kvadratlar ayirmasi o‘rniga tezliklar ayirmasining kvadratini olish")],
        t2="25-((10/4)**2-(10/5)**2)/(2*10)*100", integ="Jadval tahlili + uzluksizlik tenglamasi + Bernulli qonuni (pyezometrik balandlik)",
        sabab="fzi_048 da jadval/grafik ma’lumotiga tayangan savol yo‘q edi (K4); pyezometrik naychalar — Bernulli qonunining klassik namoyishi.",
        y=Y("Jadval: S₁ = 10 sm², h₁ = 40 sm; S₂ = 5 sm², h₂ = 25 sm; S₃ = 4 sm².",
            "Uchinchi naychadagi suv ustuni h₃.",
            "Pyezometr suvning statik bosimini ko‘rsatadi: p = p₀ + ρgh. Bernulli tenglamasini ρg ga bo‘lsak, h + v²/(2g) = const. Uzluksizlik tenglamasi tezliklarni yuzalar bilan bog‘laydi. Birinchi ikki qatordan noma’lum oqim tezligi topiladi.",
            "S₁v₁ = S₂v₂ = S₃v₃; h₁ − h₂ = (v₂² − v₁²)/(2g); h₃ = h₁ − (v₃² − v₁²)/(2g).",
            "v₂ = 2v₁: 0,40 − 0,25 = 3v₁²/20 ⇒ v₁ = 1 m/s (Q = 1 l/s). v₃ = 2,5 m/s; h₃ = 0,40 − (6,25 − 1)/20 = 0,40 − 0,2625 ≈ 0,138 m = 13,8 sm.",
            "Jadvaldagi ikki nuqta orqali «to‘g‘ri chiziq» o‘tkazish fizik bog‘lanishni almashtira olmaydi: h kesimga S⁻² ko‘rinishida bog‘liq. Avval modeldan noma’lum parametrni (v₁) toping, keyin bashorat qiling."),
        rasm={"tur": "jadval", "ustunlar": ["Naycha", "S, sm²", "h, sm"], "qatorlar": [["1", 10, 40], ["2", 5, 25]]})

B.yangi(("Toshning zichligini aniqlash uchun suvli stakan elektron tarozi ustiga qo‘yildi: tarozi 500 g ni ko‘rsatdi. Ipga "
         "osilgan tosh suvga to‘liq botirilganda (stakan tubi va devoriga tegmaydi) tarozi 540 g ni, ip bo‘shatilib, tosh "
         "tubga tushganda 600 g ni ko‘rsatdi. Toshning zichligini toping. Suv zichligi 1000 kg/m³."),
        "fzi_047", ["K5", "K1", "K6", "K8"], daraja=4, ifoda="(600-500)/(540-500)*1000", birlik="kg/m³",
        xatolar=[("(600-540)/(540-500)*1000", "uchinchi va ikkinchi ko‘rsatishlar farqini tosh massasi deb olish"),
                 ("(600-500)/(600-540)*1000", "hajmni oxirgi ikki ko‘rsatish farqidan topish"),
                 ("(600-500+540-500)/(540-500)*1000", "tosh massasiga Arximed kuchiga mos massani qo‘shish")],
        t2="1000*0.1/(0.04)", integ="Eksperimental vaziyat: elektron tarozi bilan gidrostatik tortish; Arximed kuchi + Nyutonning uchinchi qonuni",
        sabab="Bo‘limda eksperimental (K5) savol kam edi; tarozi ustidagi stakan usuli — zamonaviy maktab laboratoriya ishi.",
        y=Y("Tarozi ko‘rsatishlari: m₀ = 500 g (suvli stakan), m₁ = 540 g (tosh ipda, to‘liq botgan), m₂ = 600 g (tosh tubda).",
            "Toshning zichligi ρ.",
            "Tosh ipda osilganda suv uni F_A kuch bilan itaradi, tosh esa suvni (va tarozini) shunday kuch bilan bosadi: tarozi F_A/g ga ortadi. Tosh tubda yotganda tarozi uning butun og‘irligini sezadi.",
            "F_A = (m₁ − m₀)g = ρ_suv·g·V; m = m₂ − m₀; ρ = m/V.",
            "V = (540 − 500)/1 = 40 sm³; m = 600 − 500 = 100 g; ρ = 100/40 = 2,5 g/sm³ = 2 500 kg/m³.",
            "Bu usulda dinamometr kerak emas: Nyutonning uchinchi qonuni Arximed kuchini tarozi ko‘rsatishiga aylantiradi. Javob (m₂ − m₀)/(m₁ − m₀)·ρ_suv — faqat farqlar ishlatiladi, stakan massasi qisqaradi."),
        rasm=ch(svg(480, 240,
                    *[idsh(30 + 155 * i, 80, 110, 105, 80) + tarozi(15 + 155 * i, 185, 140, f"{m} g") for i, m in enumerate((500, 540, 600))],
                    L(240, 30, 240, 125, w=1.5), PG([(222, 125), (258, 122), (262, 150), (236, 158), (220, 146)], rang=S, fill=TOSH),
                    PG([(378, 185), (414, 182), (418, 162), (392, 155), (376, 168)], rang=S, fill=TOSH),
                    T(85, 30, "1", fs=15, b=True), T(270, 30, "2", fs=15, b=True), T(395, 30, "3", fs=15, b=True))))

B.yangi(("Yuqoriga torayib boruvchi kesik konus shaklidagi idishga 1,2 kg suv quyilgan; idish tubining yuzi 100 sm², suv "
         "balandligi 20 sm. Suvning idish yon devorlariga ta’sir etuvchi bosim kuchlari vertikal tashkil etuvchilarining "
         "yig‘indisi qanday? g = 10 m/s²."),
        "fzi_042", ["K1", "K3", "K7", "K8"], daraja=5,
        var={"A": "0 (bosim kuchi devorga tik, vertikal tashkil etuvchilar yo‘qoladi)", "B": "8 N, yuqoriga yo‘nalgan",
             "C": "12 N, pastga yo‘nalgan", "D": "20 N, pastga yo‘nalgan"}, kalit="B",
        xato={"A": "devorlar qiya ekanini e’tiborsiz qoldirish — qiya devorga tik bosim kuchining vertikal tashkil etuvchisi bor",
              "C": "suv og‘irligini devorlarga ta’sir deb olish (tub ham, devor ham bir xil yuklanadi degan noto‘g‘ri tasavvur)",
              "D": "tubga ta’sir etuvchi bosim kuchini (ρghS) devorlarga tegishli deb olish"},
        t2="(1000*0.2*0.01-1.2)*10", integ="Paskal qonuni va gidrostatik paradoks + Nyutonning uchinchi qonuni (suvning muvozanati)",
        sabab="fzi_042 (bosim, Paskal qonuni) asosiy kichik mavzu sifatida birorta savolda tekshirilmagan edi; gidrostatik paradoks — chuqur tushuncha savoli.",
        y=Y("m = 1,2 kg, S = 100 sm² = 0,01 m², h = 0,2 m, ρ = 1000 kg/m³; idish yuqoriga torayadi.",
            "Suvning yon devorlarga bosim kuchlari vertikal tashkil etuvchilari yig‘indisi va yo‘nalishi.",
            "Tubdagi bosim faqat suv ustuni balandligiga bog‘liq (Paskal qonuni, gidrostatik paradoks): F_tub = ρghS. Suv muvozanatda: unga og‘irlik, tubning reaksiyasi va devorlarning reaksiyasi ta’sir qiladi. Suvning devorlarga ta’siri — devorlar reaksiyasining aksi (Nyutonning uchinchi qonuni).",
            "F_tub = ρghS; suv muvozanati: F_tub = mg + F_dev (devorlar suvni pastga bosadi).",
            "F_tub = 1000·10·0,2·0,01 = 20 N; mg = 12 N. Devorlar suvni 20 − 12 = 8 N kuch bilan pastga bosadi, demak suv devorlarni 8 N kuch bilan yuqoriga itaradi.",
            "Tubga bosim kuchi suv og‘irligidan katta bo‘lishi mumkin (gidrostatik paradoks), lekin tarozi faqat idish va suvning og‘irligini ko‘rsatadi: «ortiqcha» 8 N suvning devorlarni yuqoriga itarishi bilan muvozanatlanadi."),
        rasm=ch(svg(400, 240,
                    P("M90 210 L150 70 L250 70 L310 210 Z", w=0, fill=SY), PL([(140, 50), (90, 210), (310, 210), (260, 50)], w=2.5),
                    zamin(60, 340, 210), olcham(330, 70, 330, 210, "20 sm", d=(24, 4)), nuqtali(250, 70, 340, 70),
                    T(200, 140, "m = 1,2 kg", fs=14), T(200, 232, "S = 100 sm²", fs=13))))

B.yoz()
