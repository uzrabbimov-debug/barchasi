# -*- coding: utf-8 -*-
"""2-bo‘lim. DINAMIKA ASOSLARI — audit, takomillashtirish va rangli chizmalar."""
from k import *
from math import cos, sin, radians

B = Bolim(2)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------ rangli uslub (TEST_SPEC «RANGLI USLUB»)
QZ, KK, YS, ICH = "#D64545", "#1F6FD1", "#1E9E5A", "#E8ECF8"
DEF = "<defs>" + "".join(
    f"<marker id='{i}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
    f"orient='auto-start-reverse'><path d='M0 0 L10 5 L0 10 z' fill='{c}'/></marker>"
    for i, c in (("m2q", QZ), ("m2k", KK), ("m2y", YS))) + "</defs>"


def sv(w, h, *q):
    return svg(w, h, DEF, *q)


def Ar(x1, y1, x2, y2, rang=QZ, matn=None, dx=0, dy=-8, anc="middle", w=2.4, dash=None, fs=15):
    m = {QZ: "m2q", KK: "m2k", YS: "m2y", S: "oq"}[rang]
    s = (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='{w}' "
         f"marker-end='url(#{m})'" + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def jism(x, y, w, h, nom=None, fs=15):
    return R(x, y, w, h, fill=ICH) + (T(x + w / 2, y + h / 2 + 5, nom, fs=fs) if nom else "")


def jq(x, y, alfa, w=56, h=32, nom=None, fs=14):
    """Qiyalikdagi jism: (x,y) — pastki markaz, alfa — sirt burchagi."""
    return (f"<g transform='translate({x:.1f},{y:.1f}) rotate({-alfa:g})'>"
            f"<rect x='{-w / 2:g}' y='{-h:g}' width='{w}' height='{h}' fill='{ICH}' stroke='{S}' stroke-width='2'/>"
            + (T(0, -h / 2 + 5, nom, fs=fs) if nom else "") + "</g>")


def shar(x, y, r, nom=None, fs=14, d=(0, 5)):
    return C(x, y, r, fill=ICH) + (T(x + d[0], y + d[1], nom, fs=fs) if nom else "")


def odam(x, y):
    """Oyoq ostidagi nuqta (x,y) dan chizilgan oddiy odam sxemasi (bo‘yi ≈ 90)."""
    return (C(x, y - 80, 10, fill=ICH) + L(x, y - 70, x, y - 35) + L(x, y - 35, x - 10, y) + L(x, y - 35, x + 10, y))


def Yer(x, y, r, nom="Yer"):
    return C(x, y, r, fill="#CFE6FA") + (T(x, y + 5, nom, fs=14) if nom else "")


# ------------------------------------------------------------------ 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 4, "fzi_029", ["K1", "K3", "K6"], asl_daraja=3,
      integ="Bir necha kuch ta’siridagi harakat + ishqalanish (fzi_028) + kuchlarni vektor qo‘shish",
      sabab="Asl savol (ip tarangligi) — standart ikki tenglamali algoritm, 3-daraja. Blok o‘qiga ta’sir etuvchi kuchni so‘rash taranglikni topgach uni vektor sifatida qo‘shishni talab qiladi.",
      fizik="Asl javob (14,4 N) to‘g‘ri edi. Yangi model: blok o‘qiga ipning ikki tarmog‘i — gorizontal va vertikal — bir xil T bilan ta’sir qiladi, natijaviy kuch T√2.",
      mat="Yangi javob 20,4 N ikki usulda: T = m₁m₂g(1 + μ)/(m₁ + m₂) formulasi va bosqichma-bosqich (a = 5,2 m/s²).",
      savol=("Gorizontal stol ustidagi 2 kg massali brusok stol chetiga mahkamlangan blok orqali o‘tgan ip bilan "
             "osilib turgan 3 kg massali yukka bog‘langan. Ipning brusokkacha qismi gorizontal, yukkacha qismi vertikal. "
             "Brusok va stol orasidagi ishqalanish koeffitsiyenti 0,2. Harakat davomida ip blok o‘qiga qanday kuch bilan "
             "ta’sir qiladi? g = 10 m/s², ip va blok vaznsiz, blokda ishqalanish yo‘q."),
      ifoda="sqrt(2)*3*(10-(3*10-0.2*2*10)/5)", birlik="N",
      xatolar=[("2*3*(10-(3*10-0.2*2*10)/5)", "ipning ikki tarmog‘idagi kuchlarni vektor emas, arifmetik qo‘shish (2T)"),
               ("3*(10-(3*10-0.2*2*10)/5)", "blok o‘qiga ipning faqat bitta tarmog‘i ta’sir qiladi deb, kuchni T ga teng olish"),
               ("sqrt(2)*3*10", "ip tarangligini yuk og‘irligiga teng deb (tizim tezlanishini unutib) T√2 ni hisoblash")],
      t2="sqrt(2)*2*3*10*(1+0.2)/(2+3)",
      y=Y("m₁ = 2 kg (stolda), m₂ = 3 kg (osilgan), μ = 0,2, g = 10 m/s²; ip tarmoqlari o‘zaro perpendikulyar.",
          "Ipning blok o‘qiga ta’sir kuchi F.",
          "Ikkala jism bir xil a tezlanish bilan harakatlanadi (ip cho‘zilmaydi). Vaznsiz blokdan o‘tgan ipning ikki tarmog‘ida taranglik bir xil T. Blok o‘qiga shu ikki tarmoq kuchlarining vektor yig‘indisi ta’sir qiladi.",
          "m₂g − T = m₂a; T − μm₁g = m₁a; F = √(T² + T²) = T√2.",
          "a = (m₂g − μm₁g)/(m₁ + m₂) = (30 − 4)/5 = 5,2 m/s². T = m₂(g − a) = 3·4,8 = 14,4 N. Tarmoqlar 90° ostida bo‘lgani uchun F = 14,4·√2 ≈ 20,4 N (kuch o‘q bilan 45° burchak hosil qilib, pastga va brusok tomonga yo‘nalgan).",
          "Blokka ta’sir etuvchi kuch — ipning ikki tarmog‘i kuchlarining vektor yig‘indisi; uning moduli tarmoqlar orasidagi burchakka bog‘liq: 0° da 2T, 90° da T√2."),
      rasm=ch(sv(440, 260,
                 R(30, 120, 280, 14, fill=FON), L(48, 134, 48, 250), L(292, 134, 292, 250),
                 L(310, 120, 320, 118, w=2), blok_g(320, 118, 18), L(220, 100, 320, 100), L(338, 118, 338, 196),
                 jism(150, 80, 70, 40, "2 kg"), jism(320, 196, 36, 34), T(366, 218, "3 kg", anc="start"),
                 T(90, 112, "μ = 0,2", fs=14), T(388, 112, "blok", fs=14))))

# ------------------------------------------------------------------ 2
B.asl(2, "saqlandi", 5, "fzi_028", ["K3", "K6", "K8"], asl_daraja=5,
      t2="10/(10*(0.5+0.3*sqrt(3)/2))+sqrt(100/((10*(0.5+0.3*sqrt(3)/2))*(10*(0.5-0.3*sqrt(3)/2))))",
      integ="Sirpanish ishqalanishi + tekis o‘zgaruvchan harakat (fzi_007)",
      fizik="Model to‘g‘ri: tg 30° = 0,577 > μ = 0,3 — brusok yuqorida to‘xtab qolmaydi, pastga sirpanadi; ishqalanish yo‘nalishi o‘zgaradi.",
      mat=f"{TO}: 3,66 s; ikkinchi usul — t₂ = √(v₀²/(a₁a₂)), chunki s = v₀²/(2a₁).",
      y=Y("α = 30°, v₀ = 10 m/s (qiyalik bo‘ylab yuqoriga), μ = 0,3, g = 10 m/s².",
          "Brusokning boshlang‘ich nuqtaga qaytish vaqti.",
          "Ikki bosqich: ko‘tarilishda ishqalanish og‘irlikning qiyalik bo‘ylab tashkil etuvchisi bilan bir tomonga (pastga), tushishda esa unga qarshi (yuqoriga) yo‘naladi. Avval brusok to‘xtagach pastga sirpanishini tekshirish kerak: tg α > μ.",
          "a₁ = g(sin α + μ cos α); a₂ = g(sin α − μ cos α); t₁ = v₀/a₁; s = v₀²/(2a₁); t₂ = √(2s/a₂).",
          "a₁ = 10(0,5 + 0,26) ≈ 7,60 m/s², t₁ ≈ 1,32 s, s ≈ 6,58 m. a₂ = 10(0,5 − 0,26) ≈ 2,40 m/s², t₂ = √(13,16/2,40) ≈ 2,34 s. Jami t ≈ 3,66 s.",
          "Ishqalanishli qiyalikda ko‘tarilish va tushish simmetrik emas: tushish sekinroq va uzoqroq davom etadi. Brusok umuman qaytadimi — tg α va μ ni solishtirib tekshiring."),
      xato={"A": "faqat tushish vaqti t₂ — ko‘tarilish bosqichini qo‘shmaslik",
            "B": "tushish vaqtini ko‘tarilish vaqtiga teng deb, 2t₁ olish (ishqalanish yo‘nalishi o‘zgarishini unutish)",
            "D": "ishqalanishni umuman hisobga olmaslik: t = 2v₀/(g sin α)"},
      rasm=ch(sv(400, 230,
                 qiya(40, 210, 300, 30)[0], jq(*qiya(40, 210, 300, 30)[1](110), 30, nom="m"),
                 Ar(40 + 165 * cos(radians(30)) - 9, 210 - 165 * sin(radians(30)) - 16,
                    40 + 225 * cos(radians(30)) - 9, 210 - 225 * sin(radians(30)) - 16, rang=KK,
                    matn="v₀ = 10 m/s", dx=-14, dy=-14, anc="end"),
                 yoy(40, 210, 46, 0, 30, nom="30°", nr=64), T(270, 200, "μ = 0,3", fs=14))))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 5, "fzi_029", ["K3", "K6", "K7"], asl_daraja=3,
      integ="Bir necha kuch ta’siridagi harakat + aylana bo‘ylab harakat (fzi_011)",
      sabab="Asl konus mayatnik — yodlangan formula T = 2π√(L cos α/g), 3-daraja. Ip o‘qdan chetroqqa bog‘langan karusel holati aylanish radiusini mustaqil topishni talab qiladi.",
      fizik="Asl javob (1,40 s) to‘g‘ri edi. Yangi model: aylanish radiusi r = d + L sin α; tg α = ω²r/g.",
      mat="Yangi javob 2,18 s; ikkinchi usul — tg 45° = 1 dan T = 2π√((d + L sin α)/g).",
      savol=("Vertikal o‘q atrofida tekis aylanayotgan karuselning gorizontal sterjeni uchiga (o‘qdan 0,5 m masofada) "
             "uzunligi 1 m bo‘lgan ip bog‘langan, ipning uchida sharcha. Sharcha gorizontal tekislikda aylanmoqda, ip "
             "vertikal bilan 45° burchak hosil qiladi. Karuselning aylanish davrini toping. g = 10 m/s²."),
      ifoda="2*pi/sqrt(10*tan(radians(45))/(0.5+1*sin(radians(45))))", birlik="s",
      xatolar=[("2*pi*sqrt(1*cos(radians(45))/10)", "oddiy konus mayatnik formulasi — ip o‘qdan 0,5 m chetda bog‘langanini unutish"),
               ("2*pi*sqrt(0.5/(10*tan(radians(45))))", "aylanish radiusini faqat sterjen uzunligi d deb olish"),
               ("2*pi*sqrt((0.5+1)/10)", "aylanish radiusini d + L deb, ip og‘maganday hisoblash")],
      t2="2*pi*sqrt((0.5+sqrt(0.5))/10)",
      y=Y("d = 0,5 m (ip bog‘langan nuqtaning o‘qdan uzoqligi), L = 1 m, α = 45°, g = 10 m/s².",
          "Aylanish davri T.",
          "Sharcha radiusi r = d + L sin α bo‘lgan gorizontal aylana chizadi. Unga og‘irlik kuchi va ip taranglik kuchi ta’sir qiladi; ularning teng ta’sir etuvchisi gorizontal va markazga yo‘nalgan.",
          "T_ip cos α = mg; T_ip sin α = mω²r; demak tg α = ω²r/g, ω = 2π/T.",
          "r = 0,5 + 1·0,707 ≈ 1,207 m. ω² = g tg α/r = 10/1,207 ≈ 8,28 s⁻², ω ≈ 2,88 rad/s. T = 2π/ω ≈ 2,18 s.",
          "Bog‘lanish nuqtasi o‘qdan siljisa, burchak va davr bog‘lanishi o‘zgaradi: d → 0 da natija oddiy konus mayatnikka o‘tadi — bu chegaraviy holat yechimni tekshirish uchun qulay."),
      rasm=ch(sv(440, 260,
                 L(110, 25, 110, 235, w=3), zamin(50, 170, 235), L(110, 50, 210, 50, w=4),
                 L(210, 50, 309, 149, w=1.6), shar(309, 149, 10), nuqtali(210, 50, 210, 175),
                 yoy(210, 50, 40, -90, -45, nom="45°", nr=58),
                 olcham(110, 32, 210, 32, "0,5 m", d=(0, -6)), T(278, 92, "L = 1 m", anc="start", fs=14),
                 P("M78 205 A32 9 0 0 0 142 205", rang=S, w=1.6), Ar(142, 205, 146, 200, rang=KK, w=1.6),
                 T(160, 220, "ω", fs=15, rang=S))))

# ------------------------------------------------------------------ 4 — murakkablashtirildi
B.asl(4, "murakkablashtirildi", 5, "fzi_027", ["K3", "K6", "K8"], asl_daraja=3,
      integ="Tinchlikdagi ishqalanish + aylana bo‘ylab harakat (fzi_011) + qiya sirt",
      sabab="Asl savol (ishqalanishsiz burilish, v = √(gR tg α)) bitta formulaga keladi. Ishqalanish qo‘shilib, eng katta tezlik so‘raldi: ishqalanish yo‘nalishini (qiyalik bo‘ylab pastga) aniqlash kerak.",
      fizik="Asl javob (58,9 km/soat) to‘g‘ri edi. Yangi model: sirpanish chegarasida tinchlikdagi ishqalanish μN ga teng va qiyalik bo‘ylab pastga yo‘nalgan.",
      mat="Yangi javob 98,5 km/soat; ikkinchi usul — v² = gR·tg(α + φ), tg φ = μ.",
      savol=("Radiusi 100 m bo‘lgan burilishda yo‘l gorizontga 15° burchak ostida qiya qilib qurilgan (ichki cheti pastroq). "
             "Shinalar va yo‘l orasidagi ishqalanish koeffitsiyenti 0,4. Avtomobil burilishda yon tomonga sirpanmasdan "
             "harakatlana oladigan eng katta tezlikni toping. g = 10 m/s²."),
      ifoda="sqrt(10*100*(sin(radians(15))+0.4*cos(radians(15)))/(cos(radians(15))-0.4*sin(radians(15))))*3.6",
      birlik="km/soat",
      xatolar=[("sqrt(10*100*tan(radians(15)))*3.6", "ishqalanishni hisobga olmaslik — bu ishqalanish kerak bo‘lmaydigan tezlik"),
               ("sqrt(0.4*10*100)*3.6", "yo‘l qiyaligini unutib, gorizontal burilish formulasi √(μgR) ni qo‘llash"),
               ("sqrt(10*100*(tan(radians(15))+0.4))*3.6", "qiyalik va ishqalanish hissasini oddiy qo‘shish: v² = gR(tg α + μ)")],
      t2="sqrt(10*100*tan(radians(15)+atan(0.4)))*3.6",
      y=Y("R = 100 m, α = 15°, μ = 0,4, g = 10 m/s².",
          "Sirpanmasdan o‘tish mumkin bo‘lgan eng katta tezlik v_max.",
          "Tezlik katta bo‘lsa, avtomobil tashqariga (qiyalik bo‘ylab yuqoriga) sirpanishga intiladi, shuning uchun tinchlikdagi ishqalanish qiyalik bo‘ylab pastga yo‘naladi. Chegarada F_ishq = μN. N, mg va F_ishq ning teng ta’sir etuvchisi gorizontal bo‘lib, markazga yo‘nalgan.",
          "Gorizontal: N sin α + μN cos α = mv²/R; vertikal: N cos α − μN sin α = mg.",
          "v² = gR(sin α + μ cos α)/(cos α − μ sin α) = 1000·(0,259 + 0,386)/(0,966 − 0,104) ≈ 748 m²/s². v ≈ 27,4 m/s ≈ 98,5 km/soat.",
          "Ishqalanish qiyalik burchagiga φ = arctg μ «qo‘shilgandek» ta’sir qiladi: v² = gR tg(α + φ). μ = 0 da natija ishqalanishsiz formula bilan mos — chegaraviy tekshiruv."),
      rasm=ch(sv(440, 230,
                 qiya(60, 190, 320, 15)[0], jq(*qiya(60, 190, 320, 15)[1](210), 15, w=76, h=34),
                 C(*[v for v in qiya(60, 190, 320, 15)[1](185)], 7, fill=S), C(*[v for v in qiya(60, 190, 320, 15)[1](240)], 7, fill=S),
                 yoy(60, 190, 70, 0, 15, nom="15°", nr=90),
                 A(160, 60, 40, 60, rang=S, w=1.6), T(100, 48, "burilish markazi tomon", fs=13),
                 T(330, 60, "R = 100 m", fs=14), T(330, 82, "μ = 0,4", fs=14))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 5, "fzi_018", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Butun olam tortishish qonuni + og‘irlik kuchi (fzi_019) + aylana bo‘ylab harakat",
      sabab="Asl savol M = 4π²r³/(GT²) formulasiga son qo‘yishdan iborat (3-daraja); asl D variant (7,81·10²⁵ kg) hech qanday tipik xatodan kelib chiqmaydi. Nyutonning «Oy testi» G ni ishlatmasdan Oy tezlanishini g bilan bog‘lashni talab qiladi.",
      fizik="Asl kalit (6,0·10²⁴ kg) to‘g‘ri edi. Yangi model: Oyning markazga intilma tezlanishi Yer sirtidagi g dan (R/r)² marta kichik.",
      mat="Yangi javob ≈ 6 340 km (haqiqiy 6 371 km ga yaqin — model to‘g‘riligining fizik dalili); ikkinchi usul — Oy tezligi v = 2πr/T orqali R = v√(r/g).",
      savol=("Nyuton butun olam tortishish qonunini Oy harakati orqali tekshirgan. Oy Yer atrofida radiusi 3,84·10⁵ km "
             "bo‘lgan aylana orbita bo‘ylab 27,3 sutkada bir marta aylanadi, Yer sirtida g = 10 m/s². Tortishish kuchi "
             "masofa kvadratiga teskari proporsional deb hisoblab, faqat shu ma’lumotlardan (G va Yer massasini bilmasdan) "
             "Yer radiusini baholang."),
      ifoda="sqrt(4*pi**2*(3.84e8)**3/(10*(27.3*86400)**2))/1000", birlik="km",
      xatolar=[("sqrt((3.84e8)**3/(10*(27.3*86400)**2))/1000", "markazga intilma tezlanishda 4π² ko‘paytuvchisini unutish"),
               ("sqrt(2*pi*(3.84e8)**3/(10*(27.3*86400)**2))/1000", "ω = 2π/T ni kvadratga oshirmay, 4π² o‘rniga 2π yozish"),
               ("4*pi**2*(3.84e8)**2/(10*(27.3*86400)**2)/1000", "tortishishni masofaga teskari (kvadratsiz) proporsional deb olish")],
      t2="(2*pi*3.84e8/(27.3*86400))*sqrt(3.84e8/10)/1000",
      y=Y("Oy orbitasi radiusi r = 3,84·10⁸ m, aylanish davri T = 27,3·86 400 s ≈ 2,36·10⁶ s, Yer sirtida g = 10 m/s².",
          "Yer radiusi R.",
          "Oyni orbitada Yerning tortish kuchi ushlab turadi, uning tezlanishi markazga intilma tezlanish 4π²r/T². Tortishish 1/r² qonuni bo‘yicha kamaygani uchun Oy orbitasidagi tezlanish Yer sirtidagi g dan (R/r)² marta kichik: GM = gR².",
          "a_Oy = 4π²r/T²; a_Oy = g(R/r)² ⇒ R² = 4π²r³/(gT²).",
          "4π²r³ = 39,48·5,66·10²⁵ ≈ 2,24·10²⁷ m³; gT² = 10·5,56·10¹² ≈ 5,56·10¹³ m·s⁻²·s². R² ≈ 4,02·10¹³ m², R ≈ 6,34·10⁶ m ≈ 6 340 km.",
          "GM = gR² almashtirishi G ni bilmasdan kosmik masalalarni yechish imkonini beradi. Natijaning haqiqiy Yer radiusiga yaqinligi — 1/r² qonunining eng qadimgi tasdig‘i."),
      rasm=ch(sv(440, 250,
                 P("M145 125 m-115 0 a115 115 0 1 0 230 0 a115 115 0 1 0 -230 0", rang="#8A8FB0", w=1.4, dash="6 5"),
                 Yer(145, 125, 34), L(145, 125, 260, 125, w=1.4), shar(260, 125, 11), T(286, 130, "Oy", anc="start", fs=14),
                 T(200, 116, "r", fs=15), Ar(232, 60, 196, 30, rang=KK, w=1.8, matn="", dx=0, dy=0),
                 T(300, 40, "r = 3,84·10⁵ km", anc="start", fs=14), T(300, 64, "T = 27,3 sutka", anc="start", fs=14),
                 T(300, 205, "Yer sirtida", anc="start", fs=14), T(300, 228, "g = 10 m/s²", anc="start", fs=14))))

# ------------------------------------------------------------------ 6
B.asl(6, "saqlandi", 4, "fzi_021", ["K1", "K3", "K6"], asl_daraja=4, t2="4*(4/(10-480/60))/2",
      integ="Vazn + tekis sekinlanuvchan harakat (fzi_007)",
      fizik="Model to‘g‘ri: P < mg ⇒ tezlanish pastga, yuqoriga harakatda bu sekinlanish.",
      mat=f"{TO}: 4 m; ikkinchi usul — to‘xtash vaqti t = v/a = 2 s, s = vt/2 = 4 m.",
      y=Y("m = 60 kg, v₀ = 4 m/s (yuqoriga), tarozi ko‘rsatishi P = 480 N, g = 10 m/s².",
          "Lift to‘xtaguncha o‘tadigan masofa.",
          "Tarozi odam vaznini ko‘rsatadi. Vazn og‘irlik kuchidan kichik — tezlanish pastga yo‘nalgan; lift yuqoriga harakatlanayotgani uchun bu sekinlanish.",
          "P = m(g − a); s = v₀²/(2a).",
          "a = g − P/m = 10 − 8 = 2 m/s². s = 16/(2·2) = 4 m.",
          "Tarozi ko‘rsatishidan tezlanishni topish — vazn tushunchasining asosiy qo‘llanishi: vazn tezlanish yo‘nalishiga bog‘liq, harakat yo‘nalishiga emas."),
      xato={"A": "sekinlanishni g ga teng deb olish: v₀²/(2g)",
            "B": "tezlanish o‘rniga P/m = 8 m/s² ni olish",
            "D": "to‘xtash yo‘li formulasida 2 ni unutish"},
      rasm=ch(sv(430, 260,
                 L(90, 10, 90, 250, w=3), L(290, 10, 290, 250, w=3), R(110, 60, 160, 180, fill="#fff"),
                 L(190, 10, 190, 60, w=2), R(140, 222, 70, 12, fill=FON), T(242, 233, "tarozi", anc="start", fs=13),
                 odam(175, 222), Ar(320, 170, 320, 100, rang=KK, matn="v = 4 m/s", dx=10, dy=24, anc="start"),
                 T(205, 110, "60 kg", anc="start", fs=14), T(205, 205, "480 N", anc="start", fs=14))))

# ------------------------------------------------------------------ 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 5, "fzi_022", ["K3", "K6", "K7"], asl_daraja=3,
      integ="Vazn va vaznsizlik + markazga intilma tezlanish + kuchlarni proyeksiyalash",
      sabab="Asl savol eng yuqori nuqtadagi N = m(g − v²/R) formulasiga keladi (3-daraja). Avtomobil cho‘qqidan 30° pastda olinib, og‘irlik kuchini radius bo‘ylab proyeksiyalash talab qilindi.",
      fizik="Asl javob (93,5 km/soat) to‘g‘ri edi. Yangi model: radius bo‘ylab mg cos θ − N = mv²/R; urinma bo‘ylab kuchlar (tortish/tormoz) normal bosimga ta’sir qilmaydi.",
      mat="Yangi javob 84,8 km/soat; ikkinchi usul — v² = R(g cos θ − N/m).",
      savol=("Avtomobil radiusi 90 m bo‘lgan qavariq ko‘prik bo‘ylab harakatlanmoqda; u cho‘qqidan o‘tib, pastga tushmoqda. "
             "Avtomobil turgan nuqtaga ko‘prikning egrilik markazidan o‘tkazilgan radius vertikal bilan 30° burchak hosil qiladi. "
             "Shu nuqtada avtomobilning ko‘prikka bosim kuchi uning og‘irlik kuchidan 4 marta kichik bo‘lishi uchun avtomobil "
             "tezligi qanday bo‘lishi kerak? g = 10 m/s²."),
      ifoda="sqrt(10*90*(cos(radians(30))-0.25))*3.6", birlik="km/soat",
      xatolar=[("sqrt(0.75*10*90)*3.6", "cho‘qqidagi formulani qo‘llab, og‘irlik kuchini radius bo‘ylab proyeksiyalashni unutish"),
               ("sqrt(10*90*(sin(radians(30))-0.25))*3.6", "proyeksiyada cos θ o‘rniga sin θ olish"),
               ("sqrt(10*90*cos(radians(30)))*3.6", "bosim kuchini nolga teng deb olish — bu ko‘prikdan uzilish tezligi")],
      t2="sqrt(90*(10*sqrt(3)/2-2.5))*3.6",
      y=Y("R = 90 m, radius vertikal bilan θ = 30°, N = mg/4, g = 10 m/s².",
          "Avtomobil tezligi v.",
          "Avtomobil aylana yoyi bo‘ylab harakatlanadi: radius bo‘ylab markazga yo‘nalgan natijaviy kuch mv²/R ga teng. Radius yo‘nalishida og‘irlik kuchining tashkil etuvchisi mg cos θ (markazga) va normal reaksiya N (markazdan tashqariga) ta’sir qiladi.",
          "mg cos θ − N = mv²/R; N = mg/4 ⇒ v² = gR(cos θ − 1/4).",
          "v² = 10·90·(0,866 − 0,25) ≈ 554 m²/s², v ≈ 23,5 m/s ≈ 84,8 km/soat.",
          "Qavariq sirtda bosim kuchi tezlik ortishi bilan kamayadi va cho‘qqidan uzoqlashgan sari og‘irlikning normal tashkil etuvchisi ham kamayadi; N = 0 bo‘ladigan tezlik — jismning sirtdan uzilish chegarasi."),
      rasm=ch(sv(460, 280,
                 P("M67 141 A200 200 0 0 1 373 141", rang=S, w=3), zamin(20, 90, 141 + 60, 8), L(67, 141, 67, 201, w=2),
                 L(373, 141, 373, 201, w=2), nuqta(220, 270, "O", (14, -2)), nuqtali(220, 270, 220, 70),
                 L(220, 270, 320, 96.8, rang="#8A8FB0", w=1.3), jq(320, 96.8, -30, w=60, h=26),
                 yoy(220, 270, 46, 90, 60, nom="30°", nr=64), T(290, 190, "R = 90 m", anc="start", fs=14),
                 Ar(352, 86, 392, 109, rang=KK, matn="v", dx=8, dy=0, anc="start"))))

# ------------------------------------------------------------------ 8 — murakkablashtirildi
B.asl(8, "murakkablashtirildi", 4, "fzi_020", ["K1", "K3", "K8"], asl_daraja=2,
      integ="Elastiklik kuchi + jismlar muvozanati (Nyutonning birinchi qonuni, fzi_014)",
      sabab="Asl savol (ketma-ket ulangan ikki prujinaga bitta yuk) 2-daraja: bitta formula. Prujinalar orasiga ikkinchi yuk qo‘yilib, har prujinadagi kuchni alohida topish talab qilindi.",
      fizik="Asl javob (25 sm) to‘g‘ri edi. Yangi model: yuqori prujinaga ikkala yuk og‘irligi, pastkisiga faqat pastki yuk og‘irligi ta’sir qiladi.",
      mat="Yangi javob 21,7 sm; ikkinchi usul — har prujina uchun Guk qonunini alohida yozish.",
      savol=("Shiftga bikrligi 200 N/m bo‘lgan prujina osilgan, uning uchiga 1 kg massali yuk, bu yukka esa bikrligi 300 N/m "
             "bo‘lgan ikkinchi prujina orqali 2 kg massali yuk osilgan. Muvozanat holatida ikkala prujina cho‘zilishlarining "
             "yig‘indisini toping. Prujinalar vaznsiz, g = 10 m/s²."),
      ifoda="((1+2)*10/200+2*10/300)*100", birlik="sm",
      xatolar=[("3*10*(1/200+1/300)*100", "ikkala prujinaga ham butun tizim og‘irligi (30 N) ta’sir qiladi deb olish"),
               ("3*10/(200+300)*100", "prujinalarni parallel ulangan deb bikrliklarni qo‘shish"),
               ("(1*10/200+2*10/300)*100", "har bir prujinani faqat bevosita unga osilgan yuk cho‘zadi deb olish")],
      t2="(30/200+20/300)*100",
      y=Y("k₁ = 200 N/m (yuqorida), m₁ = 1 kg; k₂ = 300 N/m, m₂ = 2 kg (pastda); g = 10 m/s².",
          "Cho‘zilishlar yig‘indisi x₁ + x₂.",
          "Har bir jism muvozanatda — unga ta’sir etuvchi kuchlar yig‘indisi nol. Pastki prujina m₂ ni ushlaydi; yuqori prujina m₁ ni va m₁ ga pastki prujina orqali uzatilgan m₂g kuchini ushlaydi.",
          "k₂x₂ = m₂g; k₁x₁ = (m₁ + m₂)g.",
          "x₂ = 20/300 ≈ 6,67 sm; x₁ = 30/200 = 15 sm. Yig‘indi ≈ 21,7 sm.",
          "Vaznsiz prujina ikki uchiga bir xil kuch uzatadi; har prujina «o‘zidan pastdagi hamma narsa»ning og‘irligini ushlaydi. Ketma-ket ulash formulasi faqat oraliqda yuk bo‘lmaganda ishlaydi."),
      rasm=ch(sv(360, 270,
                 shift(110, 250, 22), prujina(180, 22, 180, 100), jism(155, 100, 50, 34, "1 kg"),
                 prujina(180, 134, 180, 205), jism(150, 205, 60, 40, "2 kg"),
                 T(200, 64, "k₁ = 200 N/m", anc="start", fs=14), T(200, 174, "k₂ = 300 N/m", anc="start", fs=14))))

# ------------------------------------------------------------------ 9 — tahrirlandi
B.asl(9, "tahrirlandi", 4, "fzi_020", ["K1", "K3", "K2"], asl_daraja=4, t2="400/0.25+400/0.75",
      sabab="Asl A variant (100 N/m) hech qanday asoslangan xatodan kelib chiqmaydi (izohda ham tushuntirilmagan). O‘rniga «1 : 3 nisbatni 1/3 va 2/3 ulush deb olish» xatosi (1 800 N/m) qo‘yildi.",
      fizik="Model to‘g‘ri: bikrlik uzunlikka teskari proporsional (k·l = const), parallel ulashda bikrliklar qo‘shiladi.",
      mat=f"{TO}: 2 133 N/m ≈ 2 130 N/m; ikkinchi usul — k = 400/0,25 + 400/0,75.",
      var={"A": "1 800 N/m"},
      y=Y("k = 400 N/m, bo‘laklar uzunliklari nisbati 1 : 3 (ya’ni l/4 va 3l/4), bo‘laklar parallel ulangan.",
          "Tizim bikrligi.",
          "Bir xil kuch ostida prujinaning har bir bo‘lagi bir xil nisbiy cho‘ziladi, shuning uchun bikrlik uzunlikka teskari proporsional. Parallel ulashda cho‘zilishlar teng, kuchlar qo‘shiladi.",
          "k_i = k·l/l_i; k_par = k₁ + k₂.",
          "k₁ = 400·4 = 1 600 N/m, k₂ = 400·4/3 ≈ 533 N/m. k = 1 600 + 533 ≈ 2 130 N/m.",
          "Tekshirish: bo‘laklarni ketma-ket ulasak, 1/1 600 + 1/533 = 1/400 — asl prujina tiklanadi. Bu k ∝ 1/l qonunining eng qisqa isboti."),
      xato={"A": "1 : 3 nisbatni 1/3 va 2/3 ulush deb olish: 1 200 + 600",
            "B": "bikrlikni uzunlikka to‘g‘ri proporsional deb (100 + 300) olish yoki bo‘laklarni ketma-ket ulangan deb hisoblash",
            "C": "kesish bikrlikni o‘zgartirmaydi deb, 400 + 400 ni olish"},
      rasm=ch(sv(440, 230,
                 devor(40, 20, 70), prujina(40, 45, 400, 45, n=16), nuqta(130, 45), olcham(40, 78, 130, 78, "l/4", d=(0, 18)),
                 olcham(130, 78, 400, 78, "3l/4", d=(0, 18)), T(260, 22, "k = 400 N/m", fs=14),
                 devor(40, 125, 215), prujina(40, 145, 180, 145, n=8), prujina(40, 195, 330, 195, n=12),
                 L(180, 145, 330, 145, w=2), L(330, 135, 330, 205, w=4), Ar(338, 170, 400, 170, rang=QZ, matn="F", dx=8, dy=5, anc="start"),
                 T(110, 130, "1-bo‘lak", fs=13), T(200, 222, "2-bo‘lak", fs=13))))

# ------------------------------------------------------------------ 10
B.asl(10, "saqlandi", 5, "fzi_027", ["K3", "K7", "K8"], asl_daraja=5, t2="100*sin(atan(0.5))",
      integ="Tinchlikdagi ishqalanish + kuchlarni proyeksiyalash + ekstremum",
      fizik="Model to‘g‘ri: kuchni yuqoriga burchak ostida qo‘yish normal bosimni va ishqalanishni kamaytiradi; tg α = μ da kuch eng kichik.",
      mat=f"{TO}: 44,7 N; ikkinchi usul — F_min = mg sin φ, tg φ = μ.",
      y=Y("m = 10 kg, μ = 0,5, g = 10 m/s²; kuchning gorizontga burchagi α tanlanadi.",
          "Yashikni siljitish uchun eng kichik kuch.",
          "Siljish chegarasida F cos α = μN, bu yerda N = mg − F sin α (kuchning tik tashkil etuvchisi yashikni yengillashtiradi).",
          "F = μmg/(cos α + μ sin α); maxraj eng katta qiymati √(1 + μ²) ga tg α = μ da erishadi.",
          "F_min = 0,5·100/√1,25 ≈ 44,7 N, bunda α = arctg 0,5 ≈ 26,6°.",
          "Bunday masalalarda reaksiya kuchi va ishqalanishni bitta «to‘liq reaksiya» kuchiga birlashtiring: u normaldan φ = arctg μ burchakka og‘adi, F esa unga perpendikulyar bo‘lganda eng kichik."),
      xato={"A": "maxrajni √(1 + μ²) o‘rniga 1 + μ² deb olish (ildizni unutish)",
            "C": "kuchni gorizontal qo‘yish: μmg — bu eng kichik qiymat emas",
            "D": "μmg ni √(1 + μ²) ga bo‘lish o‘rniga ko‘paytirish"},
      rasm=ch(sv(420, 200,
                 zamin(20, 400, 160), jism(150, 100, 100, 60, "10 kg"), Ar(250, 130, 340, 85, rang=QZ, matn="F", dx=10, dy=0, anc="start"),
                 nuqtali(250, 130, 350, 130), yoy(250, 130, 50, 0, 27, nom="α", nr=64), T(80, 150, "μ = 0,5", fs=14))))

# ------------------------------------------------------------------ 11
B.asl(11, "saqlandi", 5, "fzi_027", ["K3", "K6", "K8"], asl_daraja=4, t2="(3+1)*(0.4*1*10/3)",
      integ="Tinchlikdagi ishqalanish + Nyutonning uchinchi qonuni (fzi_017) + ikki jism tizimi",
      fizik="Model to‘g‘ri: taxtani faqat brusok tomonidagi ishqalanish tezlatadi, uning eng katta qiymati μmg.",
      mat=f"{TO}: 5,33 N; ikkinchi usul — brusok uchun F − μmg = m·a_max, a_max = μmg/M: F = 4 + 4/3.",
      y=Y("Taxta M = 3 kg (silliq polda), brusok m = 1 kg, μ = 0,4, kuch brusokka qo‘yilgan, g = 10 m/s².",
          "Brusok taxtaga nisbatan sirpanmaydigan eng katta kuch.",
          "Sirpanish bo‘lmaguncha ikkala jism bir xil tezlanishda. Taxtaga gorizontal yo‘nalishda faqat brusok tomonidan tinchlikdagi ishqalanish kuchi ta’sir qiladi (uchinchi qonun); u μmg dan oshmaydi.",
          "a_max = μmg/M; F_max = (M + m)a_max.",
          "a_max = 4/3 m/s²; F_max = 4·4/3 ≈ 5,33 N.",
          "Qaysi jismga kuch qo‘yilganini aniqlang: tashqi kuch qo‘yilmagan jism tezlanishi ishqalanish bilan cheklanadi — chegaraviy tezlanish shu jismdan topiladi."),
      xato={"A": "nisbatni teskari tuzish: F = μmg·M/(M + m)",
            "B": "taxta ham tezlanishi kerakligini unutib, F = μmg deb olish",
            "D": "kuch taxtaga qo‘yilgan holat uchun javob: μg(M + m)"},
      rasm=ch(sv(420, 200,
                 zamin(20, 400, 165), jism(90, 135, 250, 30, "3 kg"), jism(170, 95, 60, 40, "1 kg"),
                 Ar(230, 115, 300, 115, rang=QZ, matn="F", dx=10, dy=5, anc="start"),
                 T(275, 152, "μ = 0,4", anc="start", fs=13), T(360, 190, "silliq pol", fs=13))))

# ------------------------------------------------------------------ 12 — murakkablashtirildi
B.asl(12, "murakkablashtirildi", 5, "fzi_018", ["K1", "K3", "K7", "K8"], asl_daraja=3,
      integ="Butun olam tortishish qonuni + vektorlar yo‘nalishi (kuchlar modullari va muvozanat farqi)",
      sabab="Asl savol bitta tenglamaga keladi (3-daraja). Endi kuchlar modullari teng bo‘ladigan BARCHA nuqtalarni topish kerak: ikkinchi nuqta Oy orqasida yotadi va u yerda kuchlar bir tomonga yo‘nalgan — yashirin ikkinchi yechim.",
      fizik="Asl javob (3,46·10⁵ km) to‘g‘ri edi. Yangi model: |x − d|/x = 1/9 tenglamasi ikki yechimga ega — x = 0,9d (kuchlar qarama-qarshi) va x = 9d/8 (kuchlar bir tomonga). Yer orqasida yechim yo‘q.",
      mat="Yangi javob 86 400 km; ikkinchi usul — x = d/(1 ∓ 1/9) ifodalari ayirmasi.",
      savol=("Yer va Oy markazlari orasidagi masofa 3,84·10⁵ km, Yer massasi Oy massasidan 81 marta katta. Yer va Oy "
             "markazlari orqali o‘tuvchi to‘g‘ri chiziqda jismga ta’sir etuvchi Yer va Oy tortish kuchlarining modullari teng "
             "bo‘ladigan nuqtalar orasidagi masofani toping."),
      ifoda="3.84e5*(9/8-9/10)", birlik="km",
      xatolar=[("0.1*3.84e5", "faqat Yer va Oy orasidagi nuqtani topib, undan Oygacha masofani olish"),
               ("3.84e5/8", "Oy orqasidagi nuqtadan Oygacha masofani javob deb olish"),
               ("0.2*3.84e5", "ikkinchi nuqtani Oyga nisbatan birinchisiga simmetrik deb taxmin qilish")],
      t2="3.84e5/(1-1/9)-3.84e5/(1+1/9)",
      y=Y("d = 3,84·10⁵ km, M_Yer = 81·M_Oy.",
          "Tortish kuchlari modullari teng bo‘lgan nuqtalar orasidagi masofa.",
          "Kuch masofa kvadratiga teskari proporsional. Modullar tengligi sharti yo‘nalishga bog‘liq emas, shuning uchun to‘g‘ri chiziqning uch qismini — Yer orqasini, Yer va Oy orasini, Oy orqasini — alohida ko‘rish kerak.",
          "GM/x² = G(M/81)/(x − d)² ⇒ |x − d| = x/9 (x — Yer markazidan masofa).",
          "Oraliqda: d − x = x/9 ⇒ x₁ = 0,9d = 3,456·10⁵ km. Oy orqasida: x − d = x/9 ⇒ x₂ = 9d/8 = 4,32·10⁵ km. Yer orqasida |x − d| > x, yechim yo‘q. Masofa x₂ − x₁ = 0,225d = 86 400 km.",
          "Modullar tengligi muvozanatni anglatmaydi: Oy orqasidagi nuqtada ikkala kuch bir tomonga — Yerga qarab yo‘nalgan va qo‘shiladi. Modulli tenglamada barcha sohalarni tekshirish — yashirin yechimni topish usuli."),
      rasm=ch(sv(460, 170,
                 L(20, 90, 440, 90, rang="#8A8FB0", w=1.3, dash="6 4"), Yer(80, 90, 36), shar(360, 90, 12),
                 T(360, 125, "Oy", fs=14), olcham(80, 40, 360, 40, "d = 3,84·10⁵ km", d=(0, -8)),
                 T(80, 155, "M_Yer = 81·M_Oy", fs=14))))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_019", ["K1", "K6", "K8"], asl_daraja=3,
      integ="Og‘irlik kuchining balandlikka bog‘liqligi + sun’iy yo‘ldosh harakati (fzi_026)",
      sabab="Asl savol bitta munosabatdan (g ∝ 1/r²) balandlikni topish edi (3-daraja). Endi o‘sha orbitadagi yo‘ldosh davri so‘raladi: orbita radiusi va undagi g ni birga to‘g‘ri olish kerak.",
      fizik="Asl javob (711 km) to‘g‘ri edi. Yangi model: orbitada g_h = v²/r, r = R/0,9.",
      mat="Yangi javob 98,1 min; ikkinchi usul — Kepler qonuni T = T₀(r/R)^(3/2).",
      savol=("Sun’iy yo‘ldosh Yer atrofida shunday balandlikda aylana orbita bo‘ylab harakatlanmoqdaki, u yerda erkin tushish "
             "tezlanishi Yer sirtidagidan 19 % kichik. Yo‘ldoshning aylanish davrini toping. Yer radiusi 6 400 km, sirtda g = 10 m/s²."),
      ifoda="2*pi*sqrt(6.4e6/(0.9*0.81*10))/60", birlik="min",
      xatolar=[("2*pi*sqrt(6.4e6/10)/60", "sirt yonidagi orbita davrini olish — balandlikni hisobga olmaslik"),
               ("2*pi*sqrt(6.4e6/0.9/10)/60", "orbita radiusini to‘g‘ri olib, tezlanishni sirtdagi g deb qoldirish"),
               ("2*pi*sqrt(6.4e6/(0.81*10))/60", "orbitadagi g ni to‘g‘ri olib, radiusni Yer radiusi deb qoldirish")],
      t2="2*pi*sqrt(6.4e6/10)*(1/0.9)**1.5/60",
      y=Y("g_h = 0,81g, R = 6,4·10⁶ m, g = 10 m/s².",
          "Yo‘ldoshning aylanish davri T.",
          "Orbitada yo‘ldoshga faqat Yerning tortish kuchi ta’sir qiladi va u markazga intilma tezlanish beradi: g_h = 4π²r/T². g ∝ 1/r² dan r = R/√0,81 = R/0,9.",
          "g_h = g(R/r)²; T = 2π√(r/g_h).",
          "r = 6 400/0,9 ≈ 7 111 km (balandlik 711 km). T = 2π√(7,111·10⁶/8,1) ≈ 2π·937 ≈ 5 887 s ≈ 98,1 min.",
          "Yo‘ldosh orbitasidagi «erkin tushish tezlanishi» — aynan uning markazga intilma tezlanishi; radius ham, tezlanish ham bir nuqta uchun olinishi kerak."),
      rasm=ch(sv(400, 260,
                 C(200, 135, 108, rang="#8A8FB0", fill="none", w=1.4), Yer(200, 135, 84, nom=None), T(200, 175, "Yer", fs=14),
                 L(200, 135, 284, 135, w=1.4), T(242, 128, "R", fs=14), C(200, 27, 6, fill=S),
                 olcham(214, 51, 214, 27, "h", d=(14, 5)), T(330, 40, "g_h = 0,81g", fs=14),
                 T(330, 235, "R = 6 400 km", fs=14))))

# ------------------------------------------------------------------ 14
B.asl(14, "saqlandi", 4, "fzi_019", ["K1", "K3", "K8"], asl_daraja=4, t2="6400*(1-1/(1+1)**2)",
      integ="Og‘irlik kuchi: sharning tashqarisi va ichi",
      fizik="Model to‘g‘ri: bir jinsli shar ichida g = g₀(1 − d/R), tashqarida g = g₀R²/r².",
      mat=f"{TO}: 4 800 km; ikkinchi usul — 1 − d/R = 1/4.",
      y=Y("R = 6 400 km, balandlik h = R; Yer bir jinsli shar.",
          "g balandlikdagi bilan bir xil bo‘ladigan chuqurlik d.",
          "Tashqarida g masofa kvadratiga teskari kamayadi; bir jinsli shar ichida esa faqat ichki shar tortadi va g markazgacha bo‘lgan masofaga chiziqli bog‘liq.",
          "g(h) = g₀R²/(R + h)²; g(d) = g₀(1 − d/R).",
          "h = R da g = g₀/4. 1 − d/R = 1/4 ⇒ d = 3R/4 = 4 800 km.",
          "g(r) grafigi: markazdan sirtgacha chiziqli o‘sadi, sirtdan keyin 1/r² bo‘yicha kamayadi; bir xil g ga ichkarida va tashqarida bittadan nuqta mos keladi."),
      xato={"A": "g = g₀/4 shartidan d/R = 1/4 deb noto‘g‘ri tenglash",
            "B": "balandlikda ham g chiziqli kamayadi deb, h = R da g = g₀/2 olish",
            "D": "chuqurlikni balandlikka teng deb simmetrik taxmin qilish"},
      rasm=ch(sv(400, 250,
                 Yer(150, 140, 90, nom=None), C(150, 140, 3, fill=S), L(150, 140, 240, 140, w=1.4), T(195, 132, "R", fs=14),
                 nuqta(150, 50 + 40, "?", (-14, 4)), nuqtali(150, 50, 150, 90), T(110, 72, "d", fs=14),
                 nuqta(330, 140), olcham(240, 165, 330, 165, "h = R", d=(0, 20)), T(330, 125, "h = 6 400 km", fs=13),
                 T(150, 245, "bir jinsli Yer", fs=13))))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 5, "fzi_024", ["K3", "K7", "K8"], asl_daraja=3,
      integ="Gorizontal otilgan jism + elastik urilish (ko‘zgu usuli)",
      sabab="Asl savol (bitta devordan bitta qaytish) 3-daraja. Ikki devor orasidagi ko‘p marta qaytish «yoyib chizish» (ko‘zgu) usulini va oxirgi urilish qaysi devorda bo‘lganini aniqlashni talab qiladi.",
      fizik="Asl javob (6 m) to‘g‘ri edi. Yangi model: elastik urilishda gorizontal tezlik ishorasini almashtiradi, tik harakat o‘zgarmaydi — tushish vaqti 1 s, gorizontal yo‘l 10 m.",
      mat="Yangi javob 2 m: 10 m yo‘l — 3 ta to‘liq kenglik (9 m, oxirgi urilish qarama-qarshi devorda) va 1 m orqaga.",
      savol=("Kengligi 3 m bo‘lgan vertikal shaxtaning bir devori yonidan, tubidan 5 m balandlikdan sharcha qarama-qarshi "
             "devorga qarab gorizontal yo‘nalishda 10 m/s tezlik bilan otildi. Devorlarga urilishlar elastik, havo qarshiligi "
             "yo‘q. Sharcha shaxta tubiga otilgan devordan qanday masofada tushadi? g = 10 m/s²."),
      var={"A": "1 m", "B": "2 m", "C": "3 m", "D": "10 m"}, kalit="B", tekshiruv="3-(10*sqrt(2*5/10)-3*3)",
      t2="6-(10*sqrt(1))%6",
      y=Y("Shaxta kengligi d = 3 m, balandlik h = 5 m, v₀ = 10 m/s (gorizontal), urilishlar elastik, g = 10 m/s².",
          "Tushish nuqtasining otilgan devordan masofasi.",
          "Elastik urilishda tezlikning devorga tik (gorizontal) tashkil etuvchisi ishorasini almashtiradi, tik tashkil etuvchisi o‘zgarmaydi. Shuning uchun tushish vaqti devorlar bo‘lmagandagidek, gorizontal harakatni esa devorlarda «aks ettirilgan» to‘g‘ri chiziq sifatida yoyib hisoblash mumkin.",
          "t = √(2h/g); s = v₀t (yoyilgan yo‘l); har 3 m da bitta urilish.",
          "t = √(2·5/10) = 1 s; s = 10 m. 0–3 m: qarama-qarshi devorga, 3–6 m: orqaga, 6–9 m: yana qarama-qarshi devorga (3-urilish), qolgan 1 m — undan orqaga. Sharcha qarama-qarshi devordan 1 m, otilgan devordan 3 − 1 = 2 m da tushadi.",
          "Ko‘zgu usuli: devorlarni ko‘zgu deb, traektoriyani to‘g‘ri chiziq bo‘ylab davom ettiring; oxirida urilishlar soni toq yoki juftligiga qarab qaysi devordan o‘lchashni aniqlang."),
      xato={"A": "qolgan 1 m ni otilgan devordan o‘lchash — oxirgi urilish qarama-qarshi devorda bo‘lganini e’tiborsiz qoldirish",
            "C": "qoldiq 1 m ni tashlab yuborib, 9 m = 3 kenglik deb sharcha qarama-qarshi devor tagiga tushadi deyish",
            "D": "devorlarni umuman hisobga olmaslik (v₀t) — natija shaxta kengligidan katta, fizik ma’nosiz"},
      rasm=ch(sv(360, 260,
                 devor(110, 20, 240), devor(230, 20, 240, chap=False), zamin(110, 230, 240),
                 shar(118, 40, 7), Ar(128, 40, 175, 40, rang=KK, matn="v₀ = 10 m/s", dx=0, dy=-10),
                 olcham(110, 228, 230, 228, "3 m", d=(0, -6)), olcham(270, 40, 270, 240, "5 m", d=(18, 4)))))

# ------------------------------------------------------------------ 16 — murakkablashtirildi
B.asl(16, "murakkablashtirildi", 5, "fzi_025", ["K3", "K6", "K7"], asl_daraja=3,
      integ="Burchak ostida otilgan jism + trigonometrik bog‘lanish (to‘ldiruvchi burchaklar)",
      sabab="Asl savolda burchaklar (30° va 60°) berilgan — ikki formulaga son qo‘yish (3-daraja). Endi faqat uzoqlik beriladi: o‘quvchi burchaklar to‘ldiruvchi ekanini o‘zi topib, vaqtlar farqini burchakni hisoblamasdan ifodalashi mumkin.",
      fizik="Asl javob (1,46 s) to‘g‘ri edi. Yangi model: sin 2α = gL/v₀² = 0,75 ⇒ α₁ ≈ 24,3°, α₂ = 90° − α₁; Δt = (2v₀/g)(cos α₁ − sin α₁).",
      mat="Yangi javob 2 s: (cos α − sin α)² = 1 − sin 2α = 0,25. Ikkinchi usul — burchaklarni topib to‘g‘ridan to‘g‘ri hisoblash.",
      savol=("Bitta nuqtadan ikki tosh bir xil 20 m/s tezlik bilan, lekin gorizontga turli burchaklar ostida otildi; ikkalasi ham "
             "otilish nuqtasi bilan bir sathda, undan 30 m uzoqlikdagi bir nuqtaga tushdi. Toshlarning uchish vaqtlari farqini "
             "toping. g = 10 m/s², havo qarshiligi yo‘q."),
      ifoda="2*20/10*sqrt(1-10*30/20**2)", birlik="s",
      xatolar=[("2*20/10*(1-10*30/20**2)", "(cos α − sin α)² = 1 − sin 2α dan ildiz chiqarishni unutish"),
               ("2*20/10*sqrt(1+10*30/20**2)", "vaqtlar ayirmasi o‘rniga yig‘indisini hisoblash"),
               ("2*20/10*(sin(radians(60))-sin(radians(30)))", "uzoqlik bir xil bo‘lsa burchaklar albatta 30° va 60° deb taxmin qilish")],
      t2="4*(sin(pi/2-asin(0.75)/2)-sin(asin(0.75)/2))",
      y=Y("v₀ = 20 m/s, uzoqlik L = 30 m (ikkala tosh uchun), g = 10 m/s².",
          "Uchish vaqtlari farqi Δt.",
          "Bir xil v₀ da uzoqlik sin 2α ga bog‘liq; sin 2α bir xil bo‘lishi uchun burchaklar α va 90° − α bo‘ladi. Uchish vaqti burchak sinusiga proporsional.",
          "L = v₀² sin 2α/g; t = 2v₀ sin α/g; Δt = (2v₀/g)(cos α − sin α).",
          "sin 2α = 10·30/400 = 0,75. (cos α − sin α)² = 1 − sin 2α = 0,25 ⇒ cos α − sin α = 0,5. Δt = 4·0,5 = 2 s (α₁ ≈ 24,3°, t₁ ≈ 1,65 s; t₂ ≈ 3,65 s).",
          "Burchakni topmasdan trigonometrik ayniyat bilan yechish — fizik simmetriyani ko‘rish belgisi. Tekshirish: L = v₀²/g (45°) bo‘lsa Δt = 0 — ikki trayektoriya ustma-ust tushadi."),
      rasm=ch(sv(440, 270,
                 zamin(20, 420, 220), P("M50 220 Q220 -156 390 220", rang=KK, dash="7 5", w=1.6),
                 P("M50 220 Q220 143 390 220", rang=KK, dash="7 5", w=1.6), nuqta(50, 220, "O", (-12, -4)), nuqta(390, 220),
                 Ar(50, 220, 72, 171, rang=KK, matn="v₀", dx=-6, dy=-2, anc="end"), Ar(50, 220, 104, 196, rang=KK, matn="v₀", dx=6, dy=-6, anc="start"),
                 olcham(50, 244, 390, 244, "30 m", d=(0, 18)), T(370, 30, "v₀ = 20 m/s", fs=14))))

# ------------------------------------------------------------------ 17
B.asl(17, "saqlandi", 4, "fzi_026", ["K1", "K6", "K8"], asl_daraja=4, t2="7.9*sqrt(2**3/2)",
      integ="Birinchi kosmik tezlik + zichlik (fzi_015) + tortishish qonuni (fzi_018)",
      fizik="Model to‘g‘ri: M = ρ·4πR³/3 ⇒ v₁ = R√(4πGρ/3) ∝ R.", mat=f"{TO}: 15,8 km/s; ikkinchi usul — v ∝ √(M/R), M ∝ R³.",
      y=Y("R_s = 2R_Yer, ρ_s = ρ_Yer, v₁(Yer) = 7,9 km/s.",
          "Sayyora uchun birinchi kosmik tezlik.",
          "Birinchi kosmik tezlikda tortish kuchi markazga intilma tezlanish beradi. Zichlik bir xil bo‘lsa, massa radius kubiga proporsional.",
          "v₁ = √(GM/R); M = ρ·(4/3)πR³.",
          "v₁ ∝ √(R³/R) = R. Radius 2 marta katta ⇒ v₁ = 2·7,9 = 15,8 km/s.",
          "Masshtab usuli: kattalikning parametrlarga darajali bog‘liqligini toping va faqat nisbatlarni hisoblang — G va ρ ning qiymati kerak emas."),
      xato={"A": "radius o‘zgarishi tezlikka ta’sir qilmaydi deb olish",
            "B": "massaning ham o‘zgarishini unutib, v ∝ √R deb olish",
            "D": "ildizni unutib, v ∝ M/R ∝ R² deb olish"})

# ------------------------------------------------------------------ 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 5, "fzi_026", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Sun’iy yo‘ldoshlar + harakatning nisbiyligi (fzi_004) + Kepler qonuni",
      sabab="Asl savol (2R radiusli orbita davri) — T ∝ r^(3/2) ga son qo‘yish (3-daraja). Endi aylanuvchi Yerdagi kuzatuvchiga nisbatan takrorlanish davri so‘raladi: burchak tezliklarni ayirish kerak.",
      fizik="Asl javob (3,95 soat) to‘g‘ri edi. Yangi model: Yerga bog‘langan sanoq sistemasida yo‘ldosh burchak tezligi ω_yo‘ld − ω_Yer.",
      mat="Yangi javob 4,73 soat; ikkinchi usul — ω = √(gR²/r³) dan burchak tezliklarni ayirish.",
      savol=("Sun’iy yo‘ldosh Yer sirtidan Yer radiusiga teng balandlikda, ekvator tekisligida Yerning aylanish yo‘nalishida "
             "aylana orbita bo‘ylab harakatlanmoqda. Ekvatordagi kuzatuvchi uni qancha vaqtda bir marta o‘z tepasida ko‘radi? "
             "R = 6 400 km, sirtda g = 10 m/s², Yer o‘z o‘qi atrofida 24 soatda bir marta aylanadi."),
      ifoda="1/(1/(2*pi*sqrt(6.4e6/10)*2**1.5/3600)-1/24)", birlik="soat",
      xatolar=[("2*pi*sqrt(6.4e6/10)*2**1.5/3600", "Yerning o‘z o‘qi atrofida aylanishini hisobga olmaslik"),
               ("1/(1/(2*pi*sqrt(6.4e6/10)*2**1.5/3600)+1/24)", "burchak tezliklarni qo‘shish — yo‘ldosh teskari yo‘nalishda aylangandagi holat"),
               ("1/(1/(2*pi*sqrt(6.4e6/10)*2/3600)-1/24)", "davrni orbita radiusiga to‘g‘ri proporsional deb olish (T ∝ r)")],
      t2="2*pi/(sqrt(10*6.4e6**2/(1.28e7)**3)-2*pi/86400)/3600",
      y=Y("Orbita radiusi r = 2R = 1,28·10⁷ m, R = 6,4·10⁶ m, g = 10 m/s², Yer sutkasi T_Y = 24 soat; yo‘ldosh Yer aylanishi yo‘nalishida.",
          "Kuzatuvchi tepasidan ketma-ket ikki o‘tish orasidagi vaqt τ.",
          "Yo‘ldosh davri GM = gR² va Kepler qonunidan topiladi. Kuzatuvchi Yer bilan birga aylanadi, shuning uchun unga nisbatan yo‘ldosh burchak tezligi ω − ω_Y.",
          "T = 2π√(r³/(gR²)) = 2π√(R/g)·2√2; 1/τ = 1/T − 1/T_Y.",
          "2π√(R/g) ≈ 5 027 s; T ≈ 5 027·2,83 ≈ 14 217 s ≈ 3,95 soat. 1/τ = 1/3,95 − 1/24 ≈ 0,2532 − 0,0417 = 0,2116 soat⁻¹ ⇒ τ ≈ 4,73 soat.",
          "Bu — soat millari uchrashuvi masalasi: aylanish bir yo‘nalishda bo‘lsa burchak tezliklar ayiriladi. Geostatsionar orbitada T = T_Y bo‘lib, τ → ∞ — yo‘ldosh bir joyda «osilib turadi»."),
      rasm=ch(sv(400, 260,
                 C(200, 130, 110, rang="#8A8FB0", fill="none", w=1.4), Yer(200, 130, 55, nom=None), T(200, 135, "Yer", fs=14),
                 nuqta(200, 75, None), T(190, 64, "kuzatuvchi", anc="end", fs=12), C(200, 20, 6, fill=S),
                 olcham(224, 75, 224, 20, "h = R", d=(28, 4)),
                 P("M262 165 A72 72 0 0 1 238 196", rang=S, w=1.6), Ar(250, 187, 238, 196, rang=S, w=1.6),
                 Ar(310, 130, 310, 100, rang=KK, w=2), T(330, 105, "yo‘ldosh", anc="start", fs=12),
                 T(330, 240, "T_Yer = 24 soat", fs=13))))

# ------------------------------------------------------------------ 19 — murakkablashtirildi
B.asl(19, "murakkablashtirildi", 4, "fzi_017", ["K1", "K3", "K6", "K8"], asl_daraja=3,
      integ="Nyutonning uchinchi qonuni + ikkinchi qonuni (fzi_016) + sirpanish ishqalanishi (fzi_028)",
      sabab="Asl savolda ishqalanish koeffitsiyentlari bir xil — javob ishqalanishsiz holdagi F·m₂/(m₁ + m₂) bilan mos keladi, ya’ni ishqalanish faqat chalg‘ituvchi. Koeffitsiyentlar har xil qilinib, ishqalanishning o‘zaro ta’sir kuchiga haqiqiy hissasi tekshiriladi.",
      fizik="Asl javob (8 N) to‘g‘ri edi. Yangi model: N − μ₂m₂g = m₂a; tizim uchun F − μ₁m₁g − μ₂m₂g = (m₁ + m₂)a; F = 12 N > 7 N — tizim harakatlanadi.",
      mat="Yangi javob 9,33 N; ikkinchi usul — birinchi brusok tenglamasidan N = F − μ₁m₁g − m₁a.",
      savol=("Gorizontal sirtda bir-biriga tegib turgan 1 kg va 2 kg massali ikki brusokdan birinchisiga ikkinchisi tomon "
             "12 N gorizontal kuch qo‘yildi. Brusoklar va sirt orasidagi ishqalanish koeffitsiyentlari mos ravishda 0,1 va 0,3. "
             "Brusoklarning o‘zaro ta’sir kuchini toping. g = 10 m/s²."),
      ifoda="2*((12-0.1*1*10-0.3*2*10)/3)+0.3*2*10", birlik="N",
      xatolar=[("12*2/3", "ishqalanish koeffitsiyentlari bir xildagi formula F·m₂/(m₁ + m₂) ni qo‘llash"),
               ("0.3*2*10", "o‘zaro ta’sir kuchini faqat ikkinchi brusokning ishqalanishiga teng deb, uning tezlanishini unutish"),
               ("2*((12-0.3*1*10-0.1*2*10)/3)+0.1*2*10", "ishqalanish koeffitsiyentlarini brusoklar o‘rtasida almashtirib yuborish")],
      t2="12-0.1*1*10-1*((12-1-6)/3)",
      y=Y("m₁ = 1 kg (μ₁ = 0,1), m₂ = 2 kg (μ₂ = 0,3), F = 12 N birinchi brusokka, g = 10 m/s².",
          "Brusoklarning o‘zaro ta’sir kuchi N.",
          "Brusoklar bir xil tezlanish bilan harakatlanadi. Ikkinchi brusokni faqat birinchisining bosim kuchi N tezlatadi; uchinchi qonunga ko‘ra birinchisiga ham xuddi shunday N teskari yo‘nalishda ta’sir qiladi.",
          "F − μ₁m₁g − μ₂m₂g = (m₁ + m₂)a; N − μ₂m₂g = m₂a.",
          "a = (12 − 1 − 6)/3 = 5/3 ≈ 1,67 m/s². N = 2·5/3 + 6 ≈ 9,33 N. Tekshirish: 1-brusok uchun 12 − 1 − 9,33 = 1·1,67 ✓.",
          "μ bir xil bo‘lsa ishqalanish o‘zaro ta’sir kuchiga ta’sir qilmaydi; koeffitsiyentlar farq qilsa, ko‘proq «tormozlanuvchi» jismni itarish uchun kattaroq kuch kerak bo‘ladi."),
      rasm=ch(sv(420, 180,
                 zamin(20, 400, 140), jism(150, 100, 60, 40, "1 kg"), jism(210, 80, 90, 60, "2 kg"),
                 Ar(80, 120, 148, 120, rang=QZ, matn="F = 12 N", dx=-34, dy=-12), T(180, 166, "μ₁ = 0,1", fs=13), T(255, 166, "μ₂ = 0,3", fs=13))))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_016", ["K1", "K3", "K8"], asl_daraja=3,
      integ="Nyutonning ikkinchi qonuni + og‘irlik kuchi (fzi_019); taqsimlangan massa",
      sabab="Asl savol (silliq sirtdagi gorizontal arqon) 3-daraja. Tik arqonda og‘irlik kuchi ham qatnashadi: o‘quvchi uning natijaga ta’sir qilmasligini (g qisqarishini) o‘zi ko‘rishi kerak.",
      fizik="Asl javob (15 N) to‘g‘ri edi. Yangi model: kesimdan pastdagi bo‘lak (3m/4) uchun T − (3m/4)g = (3m/4)a, a = F/m − g.",
      mat="Yangi javob 15 N = 3F/4 — g ga bog‘liq emas; ikkinchi usul — T = F·(pastki bo‘lak massasi)/(butun massa).",
      savol=("Massasi 1 kg bo‘lgan bir jinsli arqon yuqori uchidan 20 N tik kuch bilan yuqoriga tortilmoqda. Arqonning yuqori "
             "uchidan uzunligining to‘rtdan bir qismi pastdagi kesimida taranglik kuchi qancha? g = 10 m/s²."),
      ifoda="0.75*1*(10+(20-1*10)/1)", birlik="N",
      xatolar=[("0.75*(20-10)", "pastki bo‘lak og‘irligini unutib, T = (3m/4)·a deb olish"),
               ("20-0.25*10", "yuqori bo‘lak tezlanishini unutib, T = F − (m/4)g deb olish"),
               ("20", "taranglikni butun arqon bo‘ylab qo‘yilgan kuchga teng deb olish (vaznsiz ip modeli)")],
      t2="20*3/4",
      y=Y("m = 1 kg, F = 20 N (yuqoriga), kesim yuqori uchdan L/4 pastda, g = 10 m/s².",
          "Shu kesimdagi taranglik T.",
          "Arqonning barcha qismlari bir xil a tezlanish bilan harakatlanadi. Kesimdan pastdagi bo‘lakka (massasi 3m/4) faqat yuqoridan T va pastga og‘irlik kuchi ta’sir qiladi.",
          "Butun arqon: F − mg = ma; pastki bo‘lak: T − (3m/4)g = (3m/4)a.",
          "a = (20 − 10)/1 = 10 m/s². T = 0,75·(10 + 10) = 15 N. Umumiy holda T = (3m/4)(g + a) = (3m/4)·F/m = 3F/4.",
          "Bir jinsli tezlanuvchan arqonda taranglik tortilgan uchdan masofa bo‘yicha chiziqli kamayadi va bir jinsli og‘irlik maydoni bu taqsimotni o‘zgartirmaydi — g qisqarib ketadi."),
      rasm=ch(sv(320, 260,
                 L(160, 60, 160, 240, w=5, rang="#8A6D3B"), Ar(160, 60, 160, 15, rang=QZ, matn="F = 20 N", dx=12, dy=12, anc="start"),
                 L(140, 105, 180, 105, rang=S, w=1.6, dash="4 3"), olcham(110, 60, 110, 105, "L/4", d=(-18, 4)),
                 olcham(210, 60, 210, 240, "L", d=(14, 4)), T(250, 170, "m = 1 kg", anc="start", fs=14))))

# ------------------------------------------------------------------ 21
B.asl(21, "saqlandi", 5, "fzi_029", ["K3", "K6", "K7"], asl_daraja=5, t2="10*(4-4/2)/(4+4/4)",
      integ="Bloklar tizimi + kinematik bog‘lanish (ip uzunligining saqlanishi)",
      fizik="Model to‘g‘ri: ip uzunligi o‘zgarmasligidan a₂ = a₁/2; ko‘char blokka 2T ta’sir qiladi.",
      mat=f"{TO}: 4 m/s²; ikkinchi usul — «keltirilgan massa»: a₁ = (m₁ − m₂/2)g/(m₁ + m₂/4).",
      y=Y("m₁ = 4 kg (qo‘zg‘almas blokdan osilgan), m₂ = 4 kg (ko‘char blokda), ipning ikkinchi uchi shiftga mahkamlangan; bloklar va ip vaznsiz.",
          "Birinchi yukning tezlanishi a₁.",
          "m₁ tushganda ko‘char blokni ushlab turgan ikki tarmoq birgalikda shuncha qisqaradi, demak blok yarim masofaga ko‘tariladi: a₂ = a₁/2. Ko‘char blokka ipning ikki tarmog‘i 2T kuch bilan ta’sir qiladi.",
          "m₁g − T = m₁a₁; 2T − m₂g = m₂a₁/2.",
          "Ikkinchi tenglamadan T = m₂(g + a₁/2)/2 = 20 + a₁. Birinchisiga qo‘ysak: 40 − 20 − a₁ = 4a₁ ⇒ a₁ = 4 m/s².",
          "Bloklar tizimida avval kinematik bog‘lanishni (ip uzunligi saqlanadi) yozing, keyin dinamik tenglamalarni — noma’lumlar soni tenglamalar soniga tenglashadi."),
      xato={"B": "massalar teng bo‘lgani uchun tizim muvozanatda deb o‘ylash — ko‘char blok kuchni ikki baravar oshirishini unutish",
            "C": "ko‘char blok (ikkinchi yuk) tezlanishini birinchi yuknikiga almashtirish",
            "D": "ikkinchi yukning inertligini hisobga olmay, faqat m₁ ga bo‘lish: (m₁ − m₂/2)g/m₁"},
      rasm=ch(sv(340, 270,
                 shift(60, 280, 22), blok_g(150, 62, 20, osma=(150, 22)), L(130, 62, 130, 170), jism(112, 170, 36, 32, "4 kg"),
                 L(170, 62, 170, 180), blok_g(190, 180, 20), L(210, 180, 210, 22), L(190, 180, 190, 208),
                 jism(170, 208, 40, 32, "4 kg"), T(100, 192, "m₁", anc="end", fs=14), T(220, 230, "m₂", anc="start", fs=14))))

# ------------------------------------------------------------------ 22
B.asl(22, "saqlandi", 5, "fzi_027", ["K3", "K6", "K8"], asl_daraja=5, t2="(50**2*(0.25*100-9))**0.25",
      integ="Tinchlikdagi ishqalanish + notekis aylanma harakat (fzi_013)",
      fizik="Model to‘g‘ri: shinalardagi tinchlikdagi ishqalanish to‘liq tezlanishni (urinma va normal) ta’minlaydi, |a⃗| ≤ μg.",
      mat=f"{TO}: 14,1 m/s; ikkinchi usul — v = (R²((μg)² − aₜ²))^(1/4).",
      y=Y("R = 50 m, aₜ = 3 m/s², μ = 0,5, g = 10 m/s².",
          "Sirpanmasdan erishiladigan eng katta tezlik.",
          "Gorizontal yo‘lda avtomobilga gorizontal yo‘nalishda faqat ishqalanish ta’sir qiladi; u to‘liq tezlanish vektorini beradi va μmg dan oshmaydi.",
          "√(aₜ² + aₙ²) ≤ μg; aₙ = v²/R.",
          "aₙ ≤ √(25 − 9) = 4 m/s² ⇒ v² ≤ 4·50 = 200 m²/s², v_max ≈ 14,1 m/s.",
          "Ishqalanish «resursi» (μg) urinma va normal tezlanish o‘rtasida vektor tarzda taqsimlanadi — burilishda tezlanish berish sirpanish xavfini oshiradi."),
      xato={"A": "tezlanishlarni arifmetik ayirish: aₙ = μg − aₜ = 2 m/s²",
            "B": "urinma tezlanishni hisobga olmaslik: v = √(μgR)",
            "C": "tezlanishlarni arifmetik qo‘shish: aₙ = μg + aₜ"},
      rasm=ch(sv(400, 250,
                 P("M60 230 A190 190 0 0 1 250 40", rang=S, w=10), P("M60 230 A190 190 0 0 1 250 40", rang="#fff", w=1.5, dash="10 8"),
                 nuqta(250, 230, "O", (14, 6)), L(250, 230, 116, 96, rang="#8A8FB0", w=1.3), T(178, 205, "R = 50 m", anc="end", fs=14),
                 R(105, 76, 26, 14, fill=ICH, rx=3), Ar(132, 70, 175, 40, rang=KK, matn="v", dx=8, dy=0, anc="start"),
                 Ar(125, 100, 160, 76, rang=YS, matn="aₜ = 3 m/s²", dx=14, dy=26, anc="start"),
                 T(330, 80, "μ = 0,5", fs=14), T(330, 105, "(yuqoridan ko‘rinish)", fs=12))))

# ------------------------------------------------------------------ 23 — murakkablashtirildi
B.asl(23, "murakkablashtirildi", 5, "fzi_022", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Vaznsizlik + aylanma harakat + kuchlarni vektor qo‘shish",
      sabab="Asl savol (ekvatorda vaznsizlik davri) T = 2π√(R/g) formulasiga keladi va 26-, 29-savollar g‘oyasini takrorlaydi. Yangi savol shu holatda boshqa kenglikdagi vaznni so‘raydi: markazga intilma tezlanish aylanish o‘qiga yo‘nalganini va vektor ayirishni talab qiladi.",
      fizik="Asl javob (83,8 min) to‘g‘ri edi. Yangi model: ω²R = g; φ kenglikda P⃗ = m(g⃗ − a⃗ₙ), aₙ = ω²R cos φ o‘qqa tik; |P| = mg sin φ.",
      mat="Yangi javob 50 N; ikkinchi usul — radial va urinma tashkil etuvchilar: g sin²φ va g sin φ cos φ, natija g sin φ.",
      savol=("Faraz qilaylik, Yer o‘z o‘qi atrofida shunchalik tez aylansinki, ekvatordagi jismlar vaznsiz bo‘lib qolsin. "
             "Shunda 30° shimoliy kenglikda tinch turgan 10 kg massali jismning vazni (tayanchga ta’sir kuchining moduli) "
             "qancha bo‘ladi? Yerni shar deb hisoblang, tortishish tezlanishi sirtda g = 10 m/s²."),
      ifoda="10*10*sin(radians(30))", birlik="N",
      xatolar=[("10*10*sin(radians(30))**2", "vaznning faqat radial tashkil etuvchisini olish, urinma tashkil etuvchisini unutish"),
               ("10*10*(1-cos(radians(30)))", "markazga intilma tezlanishni (g cos φ) g dan vektor emas, arifmetik ayirish"),
               ("10*10*cos(radians(30))", "kenglik burchagi bilan uning to‘ldiruvchisini (sin ↔ cos) almashtirish")],
      t2="100*sqrt((1-cos(radians(30))**2)**2+(cos(radians(30))*sin(radians(30)))**2)",
      y=Y("Ekvatorda vaznsizlik: ω²R = g; kenglik φ = 30°, m = 10 kg, g = 10 m/s².",
          "φ kenglikdagi jism vazni P.",
          "Jism Yer bilan birga radiusi R cos φ bo‘lgan aylana bo‘ylab aylanadi; uning tezlanishi aₙ = ω²R cos φ = g cos φ va aylanish o‘qiga tik yo‘nalgan (Yer markaziga emas). Tayanch reaksiyasi N⃗ = m(a⃗ₙ − g⃗), vazn moduli shunga teng.",
          "P⃗ = m(g⃗ − a⃗ₙ); g⃗ va a⃗ₙ orasidagi burchak φ ga teng.",
          "|g⃗ − a⃗ₙ|² = g² + g²cos²φ − 2g·g cos φ·cos φ = g²(1 − cos²φ) = g²sin²φ. P = mg sin φ = 100·0,5 = 50 N.",
          "Vektorlar uchburchagi: g⃗, a⃗ₙ va ularning ayirmasi — g ga tortilgan to‘g‘ri burchakli uchburchak. Chegaraviy holatlar: ekvatorda (φ = 0) P = 0, qutbda (φ = 90°) P = mg — natija ishonchli."),
      rasm=ch(sv(400, 260,
                 Yer(180, 130, 100, nom=None), L(180, 15, 180, 245, w=1.6, dash="6 4"), L(80, 130, 280, 130, w=1.4, rang="#8A8FB0"),
                 T(300, 135, "ekvator", anc="start", fs=13), L(180, 130, 266.6, 80, w=1.4), nuqta(266.6, 80), T(278, 74, "m = 10 kg", anc="start", fs=13),
                 yoy(180, 130, 40, 0, 30, nom="30°", nr=60), nuqtali(266.6, 80, 180, 80),
                 P("M150 22 A30 8 0 0 0 210 22", rang=S, w=1.6), Ar(205, 26, 212, 21, rang=S, w=1.6), T(222, 20, "ω", anc="start", fs=15))))

# ------------------------------------------------------------------ 24 — tahrirlandi
B.asl(24, "tahrirlandi", 4, "fzi_014", ["K4", "K1", "K6"], asl_daraja=4, t2="9+6*2+(6*4-0.5*1*4**2)",
      integ="F(t) grafigi + Nyutonning birinchi va ikkinchi qonunlari (fzi_016) + kinematika",
      sabab="Asl B variant (29 m) izohsiz va asoslanmagan. O‘rniga izohda tilga olingan eng xavfli xato — «kuch yo‘q oraliqda jism to‘xtaydi» — natijasi (1 m) qo‘yildi.",
      fizik="Grafik va javob mos: 3–5 s da F = 0, jism inersiya bo‘yicha 6 m/s da harakatlanadi; 5–9 s da tezlik 2 m/s gacha kamayadi, ishora o‘zgarmaydi.",
      mat=f"{TO}: 37 m; ikkinchi usul — 5–9 s ko‘chish v₀t + at²/2 = 24 − 8 = 16 m.",
      var={"B": "1 m"},
      y=Y("m = 2 kg, v₀ = 0, F(t) grafigi: 0–3 s da 4 N, 3–5 s da 0, 5–9 s da −2 N; ishqalanish yo‘q.",
          "0–9 s dagi ko‘chish.",
          "Har oraliqda kuch o‘zgarmas — harakat tekis o‘zgaruvchan yoki tekis. F = 0 bo‘lgan oraliqda Nyutonning birinchi qonuniga ko‘ra jism tezligini saqlaydi.",
          "a = F/m; x = v₀t + at²/2.",
          "0–3 s: a = 2 m/s², v = 6 m/s, x₁ = 9 m. 3–5 s: x₂ = 6·2 = 12 m. 5–9 s: a = −1 m/s², v = 6 − 4 = 2 m/s > 0, x₃ = 6·4 − 0,5·16 = 16 m. Jami 37 m.",
          "Teskari kuch ta’sirida tezlik nolga yetadimi — har doim tekshiring: bu yerda tezlik ishorasi o‘zgarmagani uchun yo‘l va ko‘chish teng."),
      xato={"A": "oxirgi bosqichni (5–9 s) hisobga olmaslik: 9 + 12",
            "B": "kuch yo‘q oraliqda (3–5 s) jism to‘xtaydi deb, keyin −2 N ta’sirida orqaga ketadi deb olish: 9 − 8",
            "C": "5–9 s da teskari kuchni e’tiborsiz qoldirib, tekis harakat deb olish: 9 + 12 + 24"})

# ------------------------------------------------------------------ 25 — tahrirlandi
B.asl(25, "tahrirlandi", 5, "fzi_028", ["K3", "K6", "K8"], asl_daraja=5, t2="100*tan(radians(30)+atan(0.2))",
      integ="Sirpanish ishqalanishi + kuchlarni proyeksiyalash (qiya tekislik)",
      sabab="Asl D variant (100 N) hech qanday tipik xatodan kelib chiqmaydi. O‘rniga eng tipik xato — normal bosimni mg cos α deb olish (F sin α ni unutish) natijasi 77,7 N qo‘yildi.",
      fizik="Model to‘g‘ri: gorizontal kuch normal bosimni F sin α ga oshiradi.",
      mat=f"{TO}: 87,9 N; ikkinchi usul — F = mg·tg(α + φ), tg φ = μ.",
      var={"D": "77,7 N"},
      y=Y("α = 30°, m = 10 kg, μ = 0,2, kuch gorizontal, harakat tekis (yuqoriga), g = 10 m/s².",
          "Gorizontal kuch F.",
          "Tekis harakatda kuchlar yig‘indisi nol. Gorizontal kuch qiyalik bo‘ylab F cos α bilan tortadi va sirtga F sin α bilan bosadi — normal bosim, demak ishqalanish ham ortadi.",
          "Qiyalik bo‘ylab: F cos α = mg sin α + μN; normal bo‘ylab: N = mg cos α + F sin α.",
          "F = mg(sin α + μ cos α)/(cos α − μ sin α) = 100·(0,5 + 0,173)/(0,866 − 0,1) ≈ 87,9 N.",
          "Kuch yo‘nalishi o‘zgarsa, normal bosim ham o‘zgaradi — ishqalanishni hech qachon avtomatik μmg cos α deb yozmang."),
      xato={"B": "ishqalanishni hisobga olmaslik: mg tg α",
            "C": "kuchni qiyalik bo‘ylab qo‘yilgan deb olish: mg(sin α + μ cos α)",
            "D": "normal bosimni mg cos α deb olish — kuchning sirtga bosuvchi tashkil etuvchisini unutish"},
      rasm=ch(sv(420, 230,
                 qiya(100, 210, 290, 30)[0], jq(*qiya(100, 210, 290, 30)[1](150), 30, nom="10 kg", w=60, h=34),
                 Ar(130, 108, 205, 108, rang=QZ, matn="F", dx=-62, dy=-8),
                 yoy(100, 210, 50, 0, 30, nom="30°", nr=68), T(320, 200, "μ = 0,2", fs=14))))

# ------------------------------------------------------------------ 26 — murakkablashtirildi
B.asl(26, "murakkablashtirildi", 5, "fzi_023", ["K3", "K6", "K8"], asl_daraja=3,
      integ="Og‘irlik kuchi ta’siridagi vertikal harakat + birinchi kosmik tezlik (fzi_026)",
      sabab="Asl savol: g ni nisbatlardan topib, h = v₀²/(2g) ga qo‘yish (3-daraja). Yangi savolda g kinematik tajribadan topiladi va kosmik tezlikka bog‘lanadi — ikki mavzu tabiiy birlashadi.",
      fizik="Asl javob (40 m) to‘g‘ri edi. Yangi model: tik otilgan jism uchish vaqti t = 2v₀/g; v₁ = √(gR). Balandlik 40 m ≪ R — g o‘zgarmas deb olish o‘rinli.",
      mat="Yangi javob 4 km/s; ikkinchi usul — v₁ = √(2v₀R/t).",
      savol=("Radiusi 3 200 km bo‘lgan atmosferasiz sayyora sirtidan 20 m/s tezlik bilan tik yuqoriga otilgan jism 8 s dan "
             "keyin qaytib tushdi. Shu sayyora uchun birinchi kosmik tezlikni toping."),
      ifoda="sqrt(2*20/8*3.2e6)/1000", birlik="km/s",
      xatolar=[("sqrt(20/8*3.2e6)/1000", "8 s ni faqat ko‘tarilish vaqti deb, g = v₀/t olish"),
               ("sqrt(2*2*20/8*3.2e6)/1000", "ikkinchi kosmik tezlik √(2gR) ni hisoblash"),
               ("7.9", "Yerning birinchi kosmik tezligini olish — sayyoraning g va R qiymatlari boshqa")],
      t2="sqrt(2*20*3.2e6/8)/1000",
      y=Y("R = 3,2·10⁶ m, v₀ = 20 m/s, uchish vaqti t = 8 s, atmosfera yo‘q.",
          "Sayyora uchun birinchi kosmik tezlik v₁.",
          "Tik otilgan jism og‘irlik kuchi ta’sirida tekis sekinlanuvchan ko‘tariladi va simmetrik tushadi: ko‘tarilish vaqti t/2. Birinchi kosmik tezlikda sirt yonidagi orbitada g markazga intilma tezlanish vazifasini bajaradi.",
          "t = 2v₀/g ⇒ g = 2v₀/t; v₁ = √(gR).",
          "g = 2·20/8 = 5 m/s². v₁ = √(5·3,2·10⁶) = √(1,6·10⁷) = 4 000 m/s = 4 km/s. Ko‘tarilish balandligi v₀²/(2g) = 40 m ≪ R — g o‘zgarmas deyish to‘g‘ri.",
          "Sayyoradagi oddiy kinematik tajriba (otish va soat) uning g sini, g va radius esa orbital tezlikni beradi — G va massa kerak emas."),
      rasm=ch(sv(400, 230,
                 P("M20 200 Q200 150 380 200", rang=S, w=2, fill="#E8E2D0"), C(200, 160, 7, fill=S),
                 Ar(200, 150, 200, 80, rang=KK, matn="v₀ = 20 m/s", dx=10, dy=24, anc="start"), nuqtali(200, 80, 200, 30),
                 T(300, 40, "t = 8 s", fs=14), T(90, 40, "R = 3 200 km", fs=14), T(200, 222, "atmosferasiz sayyora", fs=13))))

# ------------------------------------------------------------------ 27
B.asl(27, "saqlandi", 4, "fzi_020", ["K3", "K6", "K8"], asl_daraja=4, t2="hypot(0.5*10,0.5*4)",
      integ="Elastiklik kuchi + Nyutonning ikkinchi qonuni (fzi_016), tezlanuvchan sanoq sistemasi",
      fizik="Model to‘g‘ri: prujina kuchi ham og‘irlikni muvozanatlaydi, ham ma tezlanish beradi; prujina vertikaldan arctg(a/g) ga og‘adi.",
      mat=f"{TO}: 5,39 sm; ikkinchi usul — F = √((mg)² + (ma)²) = √(25 + 4).",
      y=Y("a = 4 m/s² (gorizontal), k = 100 N/m, m = 0,5 kg, g = 10 m/s²; yuk vagonga nisbatan tinch.",
          "Prujina cho‘zilishi x.",
          "Yuk vagon bilan bir xil tezlanishda harakatlanadi. Unga og‘irlik kuchi va prujina kuchi ta’sir qiladi; ularning yig‘indisi ma ga teng va gorizontal.",
          "F_x = ma, F_y = mg; F = m√(g² + a²) = kx.",
          "F = 0,5·√(100 + 16) ≈ 5,39 N; x = 5,39/100 m ≈ 5,39 sm.",
          "Tezlanuvchan vagonda «effektiv og‘irlik» g⃗ − a⃗ ga mos: uning moduli √(g² + a²), yo‘nalishi esa prujinaning og‘ish yo‘nalishi."),
      xato={"B": "faqat gorizontal tashkil etuvchi: ma/k",
            "C": "tezlanishni hisobga olmaslik: mg/k",
            "D": "tezlanishlarni arifmetik qo‘shish: m(g + a)/k"},
      rasm=ch(sv(420, 240,
                 R(60, 40, 280, 150, fill="#fff"), C(110, 202, 12), C(290, 202, 12), zamin(20, 400, 214),
                 prujina(200, 40, 176, 132, n=8), C(172, 146, 14, fill=ICH), T(140, 150, "0,5 kg", anc="end", fs=13),
                 T(214, 80, "k = 100 N/m", anc="start", fs=13), nuqtali(200, 40, 200, 160),
                 Ar(320, 22, 390, 22, rang=YS), T(310, 27, "a = 4 m/s²", anc="end", rang=YS, fs=14))))

# ------------------------------------------------------------------ 28 — tahrirlandi
B.asl(28, "tahrirlandi", 4, "fzi_015", ["K1", "K3", "K2"], asl_daraja=4, t2="400*19.3*(14-10.5)/(14*(19.3-10.5))",
      integ="Zichlik + aralashma modeli (hajmlar qo‘shiluvchanligi)",
      sabab="Asl C variant (200 g) asoslanmagan. O‘rniga hajm ulushini kumushniki deb, qolganini oltin massasi deb olish xatosi (241 g) qo‘yildi.",
      fizik="Model to‘g‘ri: hajm qo‘shiluvchan, massa qo‘shiluvchan.",
      mat=f"{TO}: 219 g; ikkinchi usul — massa ulushi ρ_o(ρ − ρ_k)/(ρ(ρ_o − ρ_k)) = 0,548.",
      var={"C": "241 g"},
      y=Y("m = 400 g, ρ = 14 g/sm³, ρ_o = 19,3 g/sm³, ρ_k = 10,5 g/sm³; hajm o‘zgarmaydi.",
          "Oltin massasi m_o.",
          "Qotishma hajmi tarkibiy qismlar hajmlari yig‘indisiga teng, massasi — massalar yig‘indisiga.",
          "m_o/ρ_o + (m − m_o)/ρ_k = m/ρ.",
          "V = 400/14 ≈ 28,57 sm³. m_o(1/10,5 − 1/19,3) = 400/10,5 − 28,57 ⇒ m_o·0,04342 = 9,524 ⇒ m_o ≈ 219 g.",
          "Hajm ulushi va massa ulushini farqlang: o‘rtacha zichlik hajm ulushlari bo‘yicha chiziqli, massa ulushlari bo‘yicha emas."),
      xato={"A": "oltinning hajm ulushini (≈ 0,40) massa ulushi deb 400 g ga ko‘paytirish",
            "B": "kumush massasi — so‘ralgan kattalik emas",
            "C": "hajm ulushini kumushniki deb olib, qolgan 60 % massani oltin deb hisoblash"})

# ------------------------------------------------------------------ 29 — tahrirlandi
B.asl(29, "tahrirlandi", 5, "fzi_022", ["K3", "K6", "K7"], asl_daraja=5, t2="3*(2*pi/14400)**2/(2*pi*6.67e-11)",
      integ="Vazn + tortishish qonuni (fzi_018) + zichlik (fzi_015) + aylanma harakat",
      sabab="Asl B (227 kg/m³) va D (2 730 kg/m³) variantlari hech qanday tipik xatodan kelib chiqmaydi. Ular ω = π/T (2 ni unutish) — 341 kg/m³ va shar hajmidagi 4/3 ni unutish — 1 820 kg/m³ xatolariga almashtirildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: ekvatorda P = m(g − ω²R), qutbda P = mg; shart ω²R = g/2.",
      mat=f"{TO}: 1 363 kg/m³; ikkinchi usul — ρ = 3ω²/(2πG).",
      var={"A": "341 kg/m³", "B": "681 kg/m³", "C": "1 360 kg/m³", "D": "1 820 kg/m³"}, kalit="C",
      y=Y("Aylanish davri T = 4 soat = 14 400 s, ekvatordagi vazn qutbdagidan 2 marta kichik, G = 6,67·10⁻¹¹ N·m²/kg².",
          "Sayyoraning o‘rtacha zichligi ρ.",
          "Qutbda jism aylanmaydi, vazn mg. Ekvatorda tortish kuchining bir qismi markazga intilma tezlanish berishga sarflanadi. Bir jinsli shar uchun g = (4/3)πGρR.",
          "mg − mω²R = mg/2 ⇒ ω²R = g/2; g = (4/3)πGρR; ω = 2π/T.",
          "ω² = (2/3)πGρ ⇒ ρ = 3ω²/(2πG) = 6π/(GT²) = 18,85/(6,67·10⁻¹¹·2,07·10⁸) ≈ 1 360 kg/m³.",
          "R qisqarib ketadi: vazn nisbatlari faqat zichlik va davrga bog‘liq. To‘liq vaznsizlik (ω²R = g) chegarasi ρ = 3π/(GT²) beradi — sayyora aylanib parchalanmasligi uchun eng kichik zichlik."),
      xato={"A": "burchak tezlikni ω = π/T deb olish (2 ni unutish)",
            "B": "ekvatorda to‘liq vaznsizlik shartini (ω²R = g) qo‘llash: 3π/(GT²)",
            "D": "shar hajmida 4/3 ni unutish: g = πGρR"},
      rasm=ch(sv(380, 240,
                 Yer(180, 125, 85, nom=None), L(180, 20, 180, 230, w=1.6, dash="6 4"), L(95, 125, 265, 125, w=1.4, rang="#8A8FB0"),
                 nuqta(180, 40, "qutb", (-34, 22)), nuqta(265, 125, "ekvator", (40, -8)),
                 P("M150 26 A30 8 0 0 0 210 26", rang=S, w=1.6), Ar(205, 30, 212, 25, rang=S, w=1.6),
                 T(300, 215, "T = 4 soat", fs=14))))

# ------------------------------------------------------------------ 30 — tahrirlandi
B.asl(30, "tahrirlandi", 4, "fzi_024", ["K3", "K1", "K8"], asl_daraja=4, t2="10/tan(radians(30))/10",
      integ="Gorizontal otilgan jism + tezlik vektori yo‘nalishi (qiya sirtga tiklik)",
      sabab="Asl B variant (1 s) asoslanmagan. O‘rniga v₀ ni to‘liq tezlik deb, v_y = v₀ sin 60° olish xatosi (0,866 s) qo‘yildi.",
      fizik="Model to‘g‘ri: qiyalikka tik tezlik gorizont bilan 90° − 30° = 60° hosil qiladi.",
      mat=f"{TO}: 1,73 s; ikkinchi usul — t = v₀ ctg α/g.",
      var={"B": "0,866 s"},
      y=Y("v₀ = 10 m/s (gorizontal), qiyalik burchagi α = 30°, tezlik qiyalikka perpendikulyar, g = 10 m/s².",
          "Uchish vaqti t.",
          "Gorizontal tezlik o‘zgarmaydi, tik tezlik gt ga teng. Tezlik qiyalikka tik bo‘lishi uchun u gorizont bilan 90° − α burchak hosil qilishi kerak.",
          "tg(90° − α) = v_y/v₀ = gt/v₀.",
          "v_y = v₀ ctg 30° = 10·1,732 ≈ 17,3 m/s; t = 1,73 s.",
          "Qiyalikka tiklik va qiyalikka tushish — har xil shartlar: birinchisi tezlik yo‘nalishini, ikkinchisi koordinatalar nisbatini cheklaydi."),
      xato={"A": "burchakni noto‘g‘ri tanlash: v_y = v₀ tg 30°",
            "B": "v₀ ni to‘liq tezlik deb, tik tashkil etuvchini v₀ sin 60° olish",
            "C": "qiyalik cho‘qqisidan otilib qiyalikka tushish vaqti: 2v₀ tg α/g — boshqa shart"},
      rasm=ch(sv(460, 250,
                 PG([(230, 230), (440, 230), (440, 108.8)]), C(40, 40, 7, fill=S),
                 Ar(48, 40, 110, 40, rang=KK, matn="v₀ = 10 m/s", dx=8, dy=5, anc="start"),
                 P("M40 40 Q144 40 248 220", rang=KK, dash="7 5", w=1.6), nuqta(248, 220),
                 yoy(230, 230, 46, 0, 30, nom="30°", nr=66))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Tajribada taxtacha ustidagi brusok o‘rganildi. Taxtacha qiyaligi asta oshirilganda brusok qiyalik 31° bo‘lganda "
         "sirpana boshladi. So‘ng qiyalik 45° qilib o‘rnatildi; tinch holatdan qo‘yib yuborilgan brusok qiyalik bo‘ylab "
         "1,2 m masofani 0,8 s da o‘tdi. Brusok va taxtacha orasidagi sirpanish ishqalanish koeffitsiyentini toping. g = 10 m/s²."),
        "fzi_028", ["K5", "K6", "K8"], daraja=4, ifoda="tan(radians(45))-2*1.2/0.8**2/(10*cos(radians(45)))", yoz=lambda x: f"{x:.2f}".replace(".", ","),
        xatolar=[("tan(radians(31))", "sirpana boshlash burchagidan topilgan tinchlikdagi ishqalanish koeffitsiyentini olish"),
                 ("tan(radians(45))-2*1.2/0.8**2/10", "a/(g cos α) da cos α ni unutish"),
                 ("tan(radians(45))-1.2/0.8**2/(10*cos(radians(45)))", "tezlanishni s = at²/2 o‘rniga a = s/t² dan topish")],
        t2="(10*sin(radians(45))-2*1.2/0.8**2)/(10*cos(radians(45)))",
        integ="Eksperimental vaziyat: qiya tekislikda ishqalanish koeffitsiyentlarini o‘lchash + tekis tezlanuvchan harakat",
        sabab="Eksperimental kompetensiya (K5) asl bo‘limda yo‘q edi; tinchlikdagi va sirpanish ishqalanishini farqlash ham tekshirilmagan.",
        y=Y("Sirpana boshlash burchagi α₀ = 31°; tajriba: α = 45°, v₀ = 0, s = 1,2 m, t = 0,8 s; g = 10 m/s².",
            "Sirpanish ishqalanish koeffitsiyenti μ.",
            "Birinchi tajriba tinchlikdagi ishqalanishning eng katta qiymatini beradi: μ₀ = tg 31° ≈ 0,60. Harakatdagi brusokka sirpanish ishqalanishi ta’sir qiladi; uni o‘lchangan tezlanishdan topamiz.",
            "s = at²/2; ma = mg sin α − μmg cos α ⇒ μ = tg α − a/(g cos α).",
            "a = 2·1,2/0,64 = 3,75 m/s². μ = 1 − 3,75/(10·0,707) = 1 − 0,53 ≈ 0,47. Tekshirish: μ = 0,47 < μ₀ = 0,60 — sirpanish ishqalanishi tinchlikdagi eng katta ishqalanishdan kichik, natija mantiqiy.",
            "Bir xil sirt uchun ikki xil koeffitsiyent: tinchlikdagi (sirpana boshlash burchagidan) va sirpanish (tezlanishdan). Ikkinchisi doim kichikroq — tajriba natijasini shu bilan tekshiring."),
        rasm=ch(sv(440, 240,
                   qiya(60, 220, 210, 45)[0], jq(*qiya(60, 220, 210, 45)[1](210), 45, w=46, h=30),
                   olcham(*[v - 20 for v in qiya(60, 220, 210, 45)[1](130)], *[v - 20 for v in qiya(60, 220, 210, 45)[1](260)], "1,2 m", d=(-26, -6)),
                   yoy(60, 220, 40, 0, 45, nom="45°", nr=58), T(300, 60, "t = 0,8 s", anc="start", fs=14),
                   T(300, 84, "v₀ = 0", anc="start", fs=14), T(300, 200, "α₀ = 31°", anc="start", fs=14),
                   T(300, 220, "(sirpana boshlash)", anc="start", fs=12))))

B.yangi(("Gorizontal stolda yotgan 0,5 kg massali brusokka gorizontal kuch qo‘yilib, u asta oshirildi; brusokka ta’sir etuvchi "
         "ishqalanish kuchining qo‘yilgan kuchga bog‘liqlik grafigi berilgan. Keyingi tajribada tinch turgan shu brusokka 2 s "
         "davomida 7 N gorizontal kuch ta’sir qildi, so‘ng kuch olib tashlandi. Brusok to‘xtaguncha jami qancha yo‘l o‘tadi?"),
        "fzi_027", ["K4", "K6", "K8"], daraja=5,
        ifoda="(7-4)/0.5*2**2/2+((7-4)/0.5*2)**2/(2*4/0.5)", birlik="m",
        xatolar=[("(7-4)/0.5*2**2/2", "faqat kuch ta’sir qilgan bosqichdagi yo‘l — kuch olingandan keyingi sirpanishni unutish"),
                 ("(7-5)/0.5*2**2/2+((7-5)/0.5*2)**2/(2*5/0.5)", "tinchlikdagi ishqalanishning eng katta qiymatini (5 N) sirpanishda ham ishlatish"),
                 ("(7-4)/0.5*2**2/2+((7-4)/0.5*2)**2/(2*(7-4)/0.5)", "sekinlanishni tezlanuvchan bosqichdagi 6 m/s² ga teng deb olish")],
        t2="7*((7-4)/0.5*2**2/2)/4",
        integ="Grafik tahlil + tinchlikdagi va sirpanish ishqalanishi (fzi_028) + Nyutonning ikkinchi qonuni",
        sabab="fzi_027 bo‘yicha grafik (K4) savol yo‘q edi; tinchlikdagi ishqalanishning o‘zgaruvchanligi va maksimumi tekshirilmagan.",
        y=Y("Grafikdan: F ≤ 5 N da F_ishq = F (tinchlik), siljish boshlangach F_ishq = 4 N (sirpanish). m = 0,5 kg, F = 7 N, t = 2 s.",
            "Brusokning to‘xtaguncha umumiy yo‘li.",
            "Grafikning og‘ma qismi — tinchlikdagi ishqalanish (qo‘yilgan kuchga teng), uning eng katta qiymati 5 N. Gorizontal qismi — sirpanish ishqalanishi 4 N, u kuchga bog‘liq emas. 7 N > 5 N — brusok siljiydi.",
            "a₁ = (F − F_s)/m; s₁ = a₁t²/2; v = a₁t; a₂ = F_s/m; s₂ = v²/(2a₂).",
            "a₁ = (7 − 4)/0,5 = 6 m/s², s₁ = 12 m, v = 12 m/s. a₂ = 4/0,5 = 8 m/s², s₂ = 144/16 = 9 m. Jami 21 m. Tekshirish (ish va energiya): F·s₁ = F_s·s ⇒ s = 7·12/4 = 21 m.",
            "Harakat boshlangach ishqalanish «sakrab» kamayadi — shuning uchun og‘ir jismni joyidan qo‘zg‘atish uni harakatda ushlab turishdan qiyinroq."),
        rasm={"tur": "grafik", "x": "F, N", "y": "F_ishq, N", "x_min": 0, "x_max": 10, "y_min": 0, "y_max": 6, "qadam_x": 1,
              "qadam_y": 1, "chiziqlar": [{"nuqtalar": [[0, 0], [5, 5], [5, 4], [10, 4]], "nom": "F_ishq"}]})

B.yangi(("Massasi 70 kg bo‘lgan odam polga qo‘yilgan tarozida turib, shiftga mahkamlangan qo‘zg‘almas blokdan o‘tkazilgan "
         "ipni tik pastga tortmoqda. Ipning ikkinchi uchiga bog‘langan 20 kg massali yuk 2 m/s² tezlanish bilan yuqoriga "
         "ko‘tarilmoqda. Tarozi qanday kuchni ko‘rsatadi? g = 10 m/s², ip va blok vaznsiz."),
        "fzi_017", ["K1", "K3", "K6"], daraja=4, ifoda="70*10-20*(10+2)", birlik="N",
        xatolar=[("70*10-20*10", "ip tarangligini yuk og‘irligiga teng deb, yuk tezlanishini unutish"),
                 ("70*10+20*(10+2)", "uchinchi qonunda yo‘nalishni adashtirish: ip odamni pastga tortadi deb olish"),
                 ("70*10", "ipni tortish tarozi ko‘rsatishiga ta’sir qilmaydi deb hisoblash")],
        t2="(70-20)*10-20*2",
        integ="Nyutonning uchinchi qonuni + vazn (fzi_021) + ikkinchi qonun (fzi_016)",
        sabab="fzi_017 (Nyutonning uchinchi qonuni) asl to‘plamda faqat yordamchi sifatida qatnashgan; kuchlar juftligining yo‘nalishi alohida tekshirilmagan.",
        y=Y("Odam M = 70 kg, yuk m = 20 kg, yuk tezlanishi a = 2 m/s² (yuqoriga), g = 10 m/s².",
            "Tarozi ko‘rsatishi (odamning tarozi bosim kuchi) P.",
            "Ip yukni T kuch bilan yuqoriga tortadi. Odam ipni pastga tortadi, uchinchi qonunga ko‘ra ip odamni xuddi shunday T kuch bilan yuqoriga tortadi. Odam tinch — unga ta’sir etuvchi kuchlar muvozanatda.",
            "Yuk: T − mg = ma; odam: N + T = Mg; P = N.",
            "T = 20·(10 + 2) = 240 N. N = 700 − 240 = 460 N. Tarozi 460 N ni ko‘rsatadi.",
            "Uchinchi qonun kuchlari har xil jismlarga qo‘yiladi: odam ipni pastga tortsa, ip odamni yuqoriga tortadi — tarozi ko‘rsatishi kamayadi."),
        rasm=ch(sv(400, 260,
                   shift(60, 340, 22), blok_g(200, 60, 22, osma=(200, 22)), L(178, 60, 178, 150), L(222, 60, 222, 170),
                   jism(194, 170, 56, 36, "20 kg", fs=14), Ar(268, 200, 268, 160, rang=YS, matn="a = 2 m/s²", dx=8, dy=10, anc="start"),
                   R(120, 232, 80, 12, fill=FON), zamin(40, 360, 244), odam(160, 232), L(160, 180, 178, 150, w=2),
                   T(115, 170, "70 kg", anc="end", fs=14), T(250, 236, "tarozi", anc="start", fs=13))))

B.yoz()
