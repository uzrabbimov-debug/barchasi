# -*- coding: utf-8 -*-
"""3-bo‘lim. STATIKA — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(3)
TO = "Tekshiruv ifodasi qayta hisoblandi"
KUL = "#8A8FB0"


# ------------------------------------------------------------------ yordamchi chizma elementlari
def sharnir(x, y, r=6):
    return C(x, y, r, fill="#fff", w=2) + C(x, y, 1.8, fill=S, w=0)


def prizma(x, y, s=13, h=20):
    """Uchli tayanch: uchi (x, y) da."""
    return PG([(x, y), (x - s, y + h), (x + s, y + h)])


def yuk(x, y, w, h, nom, fs=13):
    """Ipga osilgan yuk: yuqori markazi (x, y)."""
    return R(x - w / 2, y, w, h, fill=FON) + T(x, y + h / 2 + 5, nom, fs=fs)


def odam(x, y, h=80, rang=S):
    """Oddiy odam qiyofasi: oyoqlari (x, y) da."""
    b = y - h
    return (C(x, b + 8, 8, rang=rang, fill="#fff") + L(x, b + 16, x, y - h * 0.42, rang=rang)
            + L(x, y - h * 0.42, x - 10, y, rang=rang) + L(x, y - h * 0.42, x + 10, y, rang=rang)
            + L(x, b + 26, x - 14, b + 44, rang=rang) + L(x, b + 26, x + 14, b + 44, rang=rang))


def doira_p(x, y, r, dash="5 4", rang=KUL):
    return f"<circle cx='{x:g}' cy='{y:g}' r='{r:g}' stroke='{rang}' stroke-width='1.3' fill='none' stroke-dasharray='{dash}'/>"


def gr(x):
    return f(x) + "°"


# ------------------------------------------------------------------ 1 — tahrirlandi
B.asl(1, "tahrirlandi", 4, "fzi_031", ["K1", "K3", "K8"], asl_daraja=4, t2="90-degrees(atan(2*0.4))",
      sabab="Asl B (45°) va D (78,7°) variantlari hech qanday tipik xatodan kelib chiqmaydi. Ular tg α = 2μ (yelkalarni almashtirish, 38,7°) va tg α = 1/μ (og‘irlikni narvon uchiga qo‘yish, 68,2°) xatolariga almashtirildi.",
      fizik="Model to‘g‘ri: silliq devor reaksiyasi gorizontal, sirpanish chegarasida F_ishq = μN₁ = μmg.",
      mat=f"{TO}: 51,3°; ikkinchi usul — ctg α = 2μ.",
      var={"A": "21,8°", "B": "38,7°", "C": "51,3°", "D": "68,2°"}, kalit="C",
      y=Y("Narvon bir jinsli, devor silliq, pol bilan ishqalanish koeffitsiyenti μ = 0,4.",
          "Narvon sirpanmay turadigan eng kichik burchak α.",
          "Narvonga to‘rtta kuch ta’sir qiladi: og‘irlik mg (o‘rtasida), polning normal reaksiyasi N₁ va ishqalanish kuchi F_ishq (pastki uchda), devorning gorizontal reaksiyasi N₂ (yuqori uchda). Burchak kichraygan sari kerakli ishqalanish ortadi; chegarada F_ishq = μN₁.",
          "Kuchlar: N₁ = mg, N₂ = F_ishq ≤ μmg. Pastki uchga nisbatan momentlar: N₂·L sin α = mg·(L/2) cos α.",
          "N₂ = (mg/2)·ctg α ≤ μmg ⇒ ctg α ≤ 2μ = 0,8 ⇒ tg α ≥ 1/(2μ) = 1,25 ⇒ α_min = arctg 1,25 ≈ 51,3°.",
          "Momentlarni ikki noma’lum kuch (N₁ va F_ishq) qo‘yilgan nuqtaga nisbatan yozsangiz, ular tenglamadan tushib qoladi. Chegaraviy tekshiruv: μ → 0 da α → 90° — silliq polda narvon faqat tik turadi."),
      xato={"A": "tg α = μ — qiya tekislikdagi brusokning sirpanish sharti, narvonga tegishli emas",
            "B": "momentlar tenglamasida sin α va cos α ni almashtirish: tg α = 2μ",
            "D": "og‘irlik kuchini narvonning yuqori uchiga qo‘yilgan deb olish: tg α = 1/μ"},
      rasm=ch(svg(440, 260,
                  zamin(30, 380, 220), devor(380, 20, 230, chap=False), L(265, 220, 380, 56, w=5, rang=U1),
                  yoy(265, 220, 34, 0, 55, nom="α", nr=48), nuqta(322, 138), A(322, 138, 322, 195, rang=S, matn="mg", dx=12, dy=-6, anc="start"),
                  T(120, 248, "μ = 0,4", fs=14), T(372, 40, "silliq devor", anc="end", fs=14))))

# ------------------------------------------------------------------ 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 5, "fzi_031", ["K3", "K6", "K2", "K8"], asl_daraja=3,
      sabab="Asl savol (tros tarangligi) bitta momentlar tenglamasidan iborat — 3-daraja. Sharnir reaksiyasini so‘rash momentlar va kuchlar muvozanatini birga qo‘llashni, reaksiyaning yo‘nalishi sterjen bo‘ylab emasligini tushunishni talab qiladi.",
      fizik="Asl javob (500 N) to‘g‘ri edi. Sterjen va yuk massalari almashtirildi (40 va 10 kg), aks holda reaksiyaning tik tashkil etuvchisi juda kichik bo‘lib, adashtiruvchi to‘g‘ri javobga deyarli teng chiqardi. Yangi model: sharnir reaksiyasining ikki tashkil etuvchisi kuchlar muvozanatidan topiladi.",
      mat="Yangi javob 557 N Python bilan ikki usulda hisoblandi: kuchlar proyeksiyasi va trosning devorga bog‘langan nuqtasiga nisbatan momentlar.",
      savol=("Massasi 40 kg bo‘lgan bir jinsli sterjen bir uchi bilan devorga sharnir orqali mahkamlangan va gorizontal holatda turibdi. "
             "Uning erkin uchiga 10 kg yuk osilgan, shu uchni sterjen bilan 30° burchak hosil qiluvchi tros devorga bog‘lab turadi. "
             "Sharnirning sterjenga ta’sir kuchi modulini toping. g = 10 m/s²."),
      ifoda="hypot(600*cos(radians(30)), 500-600*sin(radians(30)))", birlik="N", r=3,
      xatolar=[("600*cos(radians(30))", "sharnir reaksiyasining faqat gorizontal tashkil etuvchisini olish (tik tashkil etuvchini nol deb hisoblash)"),
               ("1000*cos(radians(30))", "sterjen og‘irligini uning uchiga qo‘yilgan deb T = 1 000 N topish; u holda reaksiya sterjen bo‘ylab yo‘nalgan chiqadi"),
               ("hypot(600*cos(radians(30)), 500)", "trosning tik tashkil etuvchisini unutib, tik reaksiyani butun og‘irlikka (500 N) tenglash")],
      t2="hypot(300/tan(radians(30)), 200)",
      y=Y("Sterjen m₁ = 40 kg, yuk m₂ = 10 kg, trosning sterjen bilan burchagi 30°, g = 10 m/s².",
          "Sharnir reaksiya kuchining moduli R.",
          "Sterjenga to‘rtta kuch ta’sir qiladi: m₁g (o‘rtasida), m₂g va tros tarangligi T (erkin uchida), sharnir reaksiyasi R (yo‘nalishi noma’lum). Avval sharnirga nisbatan momentlardan T topiladi, so‘ng kuchlar muvozanatidan R ning tashkil etuvchilari.",
          "T·L sin 30° = m₁g·L/2 + m₂g·L; R_x = T cos 30°; R_y = (m₁ + m₂)g − T sin 30°; R = √(R_x² + R_y²).",
          "T = (200 + 100)/0,5 = 600 N. R_x = 600·0,866 ≈ 520 N (devorga qarab), R_y = 500 − 300 = 200 N (yuqoriga). R = √(520² + 200²) ≈ 557 N. Tekshirish: tros devorga bog‘langan nuqtaga nisbatan momentlar R_x·L tg 30° = 300L dan R_x ≈ 520 N; erkin uchga nisbatan R_y·L = m₁g·L/2 dan R_y = 200 N.",
          "Sharnir reaksiyasi sterjen bo‘ylab yo‘nalishi shart emas: sterjen vaznsiz bo‘lgandagina reaksiya uning o‘qi bo‘ylab ketadi. Har bir tashkil etuvchini alohida nuqtaga nisbatan momentlardan topish — mustaqil tekshiruvning qulay usuli."),
      rasm=ch(svg(420, 260,
                  devor(60, 20, 245), L(60, 180, 320, 180, w=6, rang=U1), L(320, 180, 60, 30, w=2), sharnir(60, 180),
                  L(320, 180, 320, 205), yuk(320, 205, 50, 28, "10 kg"), yoy(320, 180, 40, 150, 180, nom="30°", nr=58),
                  T(190, 205, "40 kg", fs=14), T(195, 95, "tros", fs=14, anc="start"), T(78, 205, "O", fs=14))))

# ------------------------------------------------------------------ 3
B.asl(3, "saqlandi", 4, "fzi_030", ["K1", "K3", "K2"], asl_daraja=4, t2="(6**2/(12**2-6**2))*6",
      fizik="Model to‘g‘ri: manfiy massa usuli; teshik massasi R²-ga proporsional, ulushi 1/4. Asl izohdagi «3 sm — qolgan massani butun disk massasi deb olish» degan tushuntirish noto‘g‘ri edi (bu xato 1,5 sm beradi) — variantlar tahlili tuzatildi.",
      mat=f"{TO}: 2 sm; ikkinchi usul — x = d·r²/(R² − r²).",
      y=Y("Disk radiusi R = 12 sm, teshik radiusi r = 6 sm, teshik disk chetiga ichkaridan urinadi.",
          "Qolgan qism og‘irlik markazining disk markazidan masofasi x.",
          "Yupqa bir jinsli diskda massa yuzaga proporsional. Teshikli diskni butun disk va «manfiy massali» teshik yig‘indisi deb qarash mumkin.",
          "m_teshik/m_disk = r²/R²; m_qolgan·x = m_teshik·d, d = R − r.",
          "Teshik ulushi 36/144 = 1/4, markazi O dan d = 6 sm da. (3/4)·x = (1/4)·6 ⇒ x = 2 sm, teshikka qarama-qarshi tomonda.",
          "Manfiy massa usuli: butun jismning og‘irlik markazi O da bo‘lgani uchun qolgan qism va kesilgan qism momentlari O ga nisbatan teng va qarama-qarshi."),
      xato={"A": "qolgan qism massasi o‘rniga butun disk massasiga bo‘lish: 1·x = (1/4)·6",
            "C": "massalar nisbatini yuzalar emas, radiuslar nisbati (1/2) deb olib, butun disk massasiga bo‘lish",
            "D": "teshik markazining disk markazidan masofasi"},
      rasm=ch(svg(420, 250,
                  C(200, 125, 96, fill=FON), C(248, 125, 48, fill="#fff"), nuqta(200, 125, "O", (-14, 22)),
                  nuqta(248, 125, "O₁", (0, 24)), olcham(104, 125, 200, 125, "R = 12 sm", d=(0, -10)),
                  olcham(248, 125, 296, 125, "r", d=(0, -10)), T(330, 235, "r = 6 sm", fs=14))))

# ------------------------------------------------------------------ 4
B.asl(4, "saqlandi", 5, "fzi_030", ["K3", "K7", "K6"], asl_daraja=5, integ="Og‘irlik markazi + muvozanat shartlari (fzi_031)",
      t2="24/2+24/4+24/6",
      fizik="Model to‘g‘ri: har bir yuqori to‘plamning umumiy og‘irlik markazi ostidagi g‘isht (yoki stol) chetida.",
      mat=f"{TO}: 22 sm; ikkinchi usul — L/2 + L/4 + L/6 ni alohida qo‘shish.",
      y=Y("Uchta bir xil g‘isht, uzunligi L = 24 sm; stol chetidan pog‘ona qilib terilgan.",
          "Eng yuqori g‘ishtning stol chetidan eng katta chiqishi d.",
          "Har bir pog‘onada yuqoridagi barcha g‘ishtlarning umumiy og‘irlik markazi tayanch chetidan oshmasligi kerak (chegaraviy holatda — aynan chetida).",
          "k ta g‘isht to‘plami ostidagi g‘ishtga nisbatan L/(2k) ga surilishi mumkin; d = (L/2)(1 + 1/2 + 1/3).",
          "Yuqori g‘isht 12 sm, ikkinchi 6 sm, uchinchi 4 sm suriladi: d = 12 + 6 + 4 = 22 sm — bitta g‘isht uzunligidan ham ko‘p.",
          "Pastdan emas, yuqoridan boshlab hisoblang: har yangi g‘isht qo‘shilganda faqat yuqori to‘plamning og‘irlik markazi ko‘chadi. Garmonik qator cheksiz o‘sgani uchun yetarlicha ko‘p g‘isht bilan chiqish istalgancha katta bo‘ladi."),
      xato={"A": "faqat eng yuqori g‘ishtning chiqishi (L/2)",
            "B": "faqat ikki g‘ishtni hisobga olish: L/2 + L/4",
            "D": "har bir g‘ishtni L/2 ga surish — to‘plam ag‘darilib ketadi"},
      rasm=ch(svg(400, 240,
                  R(20, 170, 200, 14, fill=FON), L(40, 184, 40, 232), L(120, 184, 120, 232),
                  R(125, 146, 120, 24, fill="#fff", rang=U1), R(150, 122, 120, 24, fill="#fff", rang=U1), R(175, 98, 120, 24, fill="#fff", rang=U1),
                  nuqtali(220, 80, 220, 170), nuqtali(295, 80, 295, 98), olcham(220, 80, 295, 80, "d = ?", d=(0, -8)),
                  olcham(175, 60, 295, 60, "L = 24 sm", d=(0, -8)), T(70, 160, "stol", fs=14))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 4, "fzi_030", ["K3", "K6", "K8"], asl_daraja=3, integ="Og‘irlik markazi + momentlar qoidasi (fzi_031)",
      sabab="Asl savol (og‘irlik markazini topish) ikki qadamli — 3-daraja. Yangi savolda topilgan og‘irlik markazidan foydalanib, xodaning qaysi uchi atrofida aylanishini o‘zi aniqlash kerak.",
      fizik="Asl javob (2,5 m) to‘g‘ri edi. Yangi model: ko‘tarish nuqtasi A va og‘irlik markazi orasida — xoda B uchi atrofida aylanadi.",
      mat="Yangi javob 400 N Python bilan ikki usulda hisoblandi.",
      savol=("Uzunligi 4 m bo‘lgan bir jinsli bo‘lmagan xoda yerda yotibdi. Uning A uchini tik ko‘tarish uchun 300 N, B uchini "
             "ko‘tarish uchun 500 N kuch kerak. Xodani A uchidan 1 m masofadagi nuqtasidan tik ko‘tarish uchun qanday eng kichik kuch kerak?"),
      ifoda="800*1.5/3", birlik="N",
      xatolar=[("300", "kuchni A uchini ko‘tarish kuchiga teng deb olish — yelka o‘zgarganini hisobga olmaslik"),
               ("800*2/3", "og‘irlik markazini xoda o‘rtasida deb olish"),
               ("800*2.5/1", "xoda A uchi atrofida aylanadi deb olish — bunday kuchdan ancha oldin B atrofidagi aylanish boshlanadi")],
      t2="(300+500)*(4-4*500/800)/(4-1)",
      y=Y("L = 4 m; A uchini ko‘tarish kuchi F_A = 300 N, B uchini F_B = 500 N; ko‘tarish nuqtasi A dan 1 m da.",
          "Xodani shu nuqtadan ko‘tarish uchun eng kichik kuch F.",
          "Bir uchini ko‘targanda xoda ikkinchi uchi atrofida aylanadi. Ikkala tajribadan xoda og‘irligi va og‘irlik markazi topiladi. Ko‘tarish nuqtasi og‘irlik markazidan A tomonda bo‘lsa, xoda B uchi atrofida buriladi.",
          "P = F_A + F_B; B ga nisbatan: F_A·L = P·(L − x); yangi holatda B ga nisbatan: F·(L − 1) = P·(L − x).",
          "P = 800 N; L − x = 300·4/800 = 1,5 m, ya’ni og‘irlik markazi A dan x = 2,5 m da. Ko‘tarish nuqtasi (1 m) undan A tomonda — tayanch B uchi: F·3 = 800·1,5 ⇒ F = 400 N.",
          "Qaysi uch tayanch bo‘lishini kuchni og‘irlik markazi bilan solishtirib aniqlang. Tekshirish: ko‘tarish nuqtasi og‘irlik markaziga yaqinlashgan sari kuch P = 800 N gacha oshadi, A uchiga kelganda 300 N ga tushadi."),
      rasm=ch(svg(440, 250,
                  zamin(20, 420, 190), R(60, 172, 320, 18, fill=FON, rang=U1), T(60, 214, "A", fs=15), T(380, 214, "B", fs=15),
                  A(140, 172, 140, 110, rang=U2, matn="F = ?", dx=10, dy=10, anc="start"), nuqta(140, 181),
                  olcham(60, 150, 140, 150, "1 m", d=(0, -6)), olcham(60, 236, 380, 236, "4 m", d=(0, -6)),
                  T(60, 45, "A ni ko‘tarish: 300 N", fs=13, anc="start"), T(380, 45, "B ni ko‘tarish: 500 N", fs=13, anc="end"))))

# ------------------------------------------------------------------ 6
B.asl(6, "saqlandi", 5, "fzi_031", ["K1", "K3", "K8"], asl_daraja=5, integ="Muvozanat turlari + ishqalanish kuchi",
      t2="degrees(atan(0.8))",
      fizik="Model to‘g‘ri: kub uchun sirpanish sharti tg α = μ, ag‘darilish sharti tg α = 1; μ < 1 bo‘lgani uchun sirpanish oldin.",
      mat=f"{TO}: 38,7°; ag‘darilish burchagi 45° bilan solishtirildi.",
      y=Y("Bir jinsli kub, ishqalanish koeffitsiyenti μ = 0,8; qiyalik burchagi asta oshiriladi.",
          "Kub harakatga keladigan burchak.",
          "Kub ikki xil yo‘l bilan muvozanatni yo‘qotadi: sirpanadi yoki pastki qirrasi atrofida ag‘dariladi. Qaysi shart kichikroq burchakda bajarilsa, o‘sha hodisa ro‘y beradi.",
          "Sirpanish: mg sin α > μmg cos α ⇒ tg α > μ. Ag‘darilish: og‘irlik kuchi chizig‘i pastki qirradan chiqadi ⇒ tg α > a/a = 1.",
          "Sirpanish: α₁ = arctg 0,8 ≈ 38,7°. Ag‘darilish: α₂ = 45°. α₁ < α₂ — kub 38,7° da sirpana boshlaydi.",
          "Har doim ikkala shartni tekshiring: μ > 1 bo‘lganda kub sirpanmasdan 45° da ag‘dariladi; baland va tor jismda ag‘darilish burchagi kichikroq bo‘ladi."),
      xato={"A": "ag‘darilish shartida og‘irlik markazi balandligini a/2 o‘rniga a deb olish: tg α = 1/2",
            "C": "ag‘darilish burchagi — unga yetmasdan kub sirpanib ketadi",
            "D": "tg α ↔ ctg α ni almashtirish: ctg α = 0,8"},
      rasm=(lambda q: ch(svg(420, 250, q[0], brusok(*q[1](185), alfa=30, w=48, h=48, nom=""),
                             yoy(40, 220, 44, 0, 30, nom="α", nr=60), T(300, 244, "μ = 0,8", fs=14))))(qiya(40, 220, 340, 30)))

# ------------------------------------------------------------------ 7
B.asl(7, "saqlandi", 4, "fzi_031", ["K3", "K1", "K2"], asl_daraja=4, t2="200*sqrt(50**2-40**2)/(50-10)",
      fizik="Model to‘g‘ri: aylanish o‘qi — pog‘ona qirrasi; pol reaksiyasi ko‘tarilish paytida nolga teng.",
      mat=f"{TO}: 150 N; ikkinchi usul — yelka uchburchagi 30–40–50 sm.",
      y=Y("R = 50 sm, m = 20 kg, pog‘ona balandligi h = 10 sm, kuch gorizontal, o‘qqa qo‘yilgan; g = 10 m/s².",
          "Eng kichik gorizontal kuch F.",
          "G‘ildirak pol bilan aloqani yo‘qotgan paytda unga uchta kuch ta’sir qiladi: F, mg va pog‘ona qirrasining reaksiyasi. Momentlarni qirraga nisbatan olsak, reaksiya tenglamadan tushadi.",
          "F·(R − h) = mg·√(R² − (R − h)²).",
          "R − h = 40 sm, og‘irlik kuchi yelkasi √(50² − 40²) = 30 sm. F·40 = 200·30 ⇒ F = 150 N.",
          "Yelka — kuch chizig‘idan aylanish o‘qigacha perpendikulyar masofa. Kuch o‘qqa emas, g‘ildirak tepasiga qo‘yilsa yelka 2R − h ga oshib, kuch kamayadi."),
      xato={"A": "yelkalarni almashtirish: 200·40/30",
            "B": "kuchni og‘irlik kuchiga teng deb olish",
            "D": "gorizontal kuch yelkasini R − h o‘rniga R deb olish: 200·30/50"},
      rasm=ch(svg(460, 250,
                  zamin(20, 200, 220), PG([(200, 220), (200, 200), (440, 200), (440, 220)], fill=FON), zamin(200, 440, 220),
                  C(140, 120, 100), C(140, 120, 4, fill=S), L(140, 120, 140, 20, w=1.4), T(150, 72, "R = 50 sm", fs=14, anc="start"),
                  A(146, 120, 230, 120, matn="F", dx=10, dy=5, anc="start"), olcham(452, 220, 452, 200, ""), T(415, 192, "10 sm", fs=14),
                  T(130, 170, "m = 20 kg", fs=14))))

# ------------------------------------------------------------------ 8 — murakkablashtirildi
B.asl(8, "murakkablashtirildi", 4, "fzi_031", ["K3", "K7", "K2"], asl_daraja=3,
      sabab="Asl savolda burchaklar tayyor berilgan — standart ikki tenglama, 3-daraja. Yangi savolda burchaklar yo‘q: arqonlar uzunligi va ilgaklar orasidan uchburchak to‘g‘ri burchakli ekanini (3–4–5) o‘quvchi o‘zi aniqlashi kerak.",
      fizik="Asl javob (17,3 N) to‘g‘ri edi. Yangi model: arqonlar o‘zaro perpendikulyar, shuning uchun har bir taranglik og‘irlikning shu arqonga proyeksiyasi.",
      mat="Yangi javob 16 N; ikkinchi usul — T = mg·cos(arcsin 3/5).",
      savol=("Massasi 2 kg bo‘lgan chiroq shiftdagi orasi 5 m bo‘lgan ikki ilgakka uzunligi 3 m va 4 m bo‘lgan ikki arqon bilan osilgan. "
             "Arqonlardagi kattaroq taranglik kuchini toping. g = 10 m/s²."),
      ifoda="20*4/5", birlik="N",
      xatolar=[("20*3/5", "kattaroq taranglik uzunroq arqonda deb, nisbatlarni almashtirish"),
               ("20/2", "har bir arqon og‘irlikning yarmini ushlaydi deb olish"),
               ("20/(4/5)", "proyeksiyani ko‘paytirish o‘rniga bo‘lish: T = mg/sin β")],
      t2="20*cos(asin(3/5))",
      y=Y("m = 2 kg, ilgaklar orasi d = 5 m, arqonlar l₁ = 3 m va l₂ = 4 m; g = 10 m/s².",
          "Kattaroq taranglik kuchi.",
          "Uch kuch (mg, T₁, T₂) muvozanatda. 3² + 4² = 5² bo‘lgani uchun arqonlar orasidagi burchak 90° — kuchlar uchburchagi to‘g‘ri burchakli.",
          "T₁ = mg cos φ₁, T₂ = mg cos φ₂, bu yerda φ — arqonning tik bilan burchagi; T₁² + T₂² = (mg)².",
          "3 m li arqon shift bilan β₁ burchak hosil qiladi: cos β₁ = 3/5, sin β₁ = 4/5. Arqonlar perpendikulyar bo‘lgani uchun T₁ = mg sin β₁ = 20·0,8 = 16 N, T₂ = mg cos β₁ = 12 N. Tekshirish: 16² + 12² = 20².",
          "Qisqaroq arqon tikroq turadi va ko‘proq yuk ko‘taradi. Uzunliklar berilganda avval uchburchak shaklini aniqlang — ko‘pincha yashirin to‘g‘ri burchak bor."),
      rasm=ch(svg(440, 230,
                  shift(40, 400, 40), L(80, 40, 170, 160, w=1.8), L(330, 40, 170, 160, w=1.8), nuqta(80, 40), nuqta(330, 40),
                  L(170, 160, 170, 176), C(170, 188, 12, fill=U2, rang=U2), T(112, 108, "3 m", fs=14, anc="end"),
                  T(262, 108, "4 m", fs=14, anc="start"), T(205, 64, "5 m", fs=14), nuqtali(96, 56, 186, 56),
                  nuqtali(224, 56, 314, 56), T(200, 216, "m = 2 kg", fs=14, anc="start"))))

# ------------------------------------------------------------------ 9 — tahrirlandi
B.asl(9, "tahrirlandi", 4, "fzi_031", ["K3", "K1", "K2"], asl_daraja=4, t2="800/8+10/2+10/4+10/8",
      sabab="Asl C variant (115 N) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga bloklar og‘irligini yukka qo‘shib 8 ga bo‘lish xatosi (104 N) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: har bir ko‘char blok o‘ziga osilgan kuch va o‘z og‘irligi yig‘indisini ikki tarmoqqa teng bo‘ladi.",
      mat=f"{TO}: 108,75 N ≈ 109 N; ikkinchi usul — F = P/8 + m_b g(1/2 + 1/4 + 1/8).",
      var={"A": "100 N", "B": "104 N", "C": "109 N", "D": "133 N"}, kalit="C",
      y=Y("Yuk P = 800 N, uchta ko‘char blok (Arximed tizimi), har bir blok og‘irligi 10 N; ko‘tarish tekis.",
          "Oxirgi ip uchiga qo‘yiladigan kuch F.",
          "Har bir ko‘char blok muvozanatda: unga pastdan osilgan kuch va o‘z og‘irligi ikki teng ip tarmog‘i bilan muvozanatlanadi. Tarmoqlardan biri shiftga, ikkinchisi keyingi blok o‘qiga bog‘langan.",
          "T_k = (T_(k−1) + m_b g)/2, T₀ = P.",
          "T₁ = (800 + 10)/2 = 405 N; T₂ = (405 + 10)/2 = 207,5 N; T₃ = (207,5 + 10)/2 = 108,75 ≈ 109 N.",
          "Bloklar og‘irligi yuk kabi ikkiga bo‘linmaydi: pastki blok og‘irligi 8 marta, yuqorisiniki esa faqat 2 marta kamayadi. Shuning uchun yengil yuklarda Arximed tizimining yutug‘i keskin kamayadi."),
      xato={"A": "bloklar og‘irligini hisobga olmaslik: 800/8",
            "B": "bloklar og‘irligini yukka qo‘shib, hammasini 8 ga bo‘lish: 830/8",
            "D": "bitta ipli olti tarmoqli polispast formulasini qo‘llash: 800/6"},
      rasm=ch(svg(380, 300,
                  shift(40, 150, 30), blok_g(100, 215, 22), blok_g(122, 150, 22), blok_g(144, 85, 22),
                  L(78, 30, 78, 215), L(100, 30, 100, 150), L(122, 30, 122, 85),
                  L(122, 215, 122, 150), L(144, 150, 144, 85), L(166, 85, 166, 40, rang=U2),
                  A(166, 70, 166, 20, rang=U2, matn="F", dx=10, dy=10, anc="start"),
                  L(100, 237, 100, 248), yuk(100, 248, 52, 28, "80 kg"), T(210, 140, "har bir blok 1 kg", fs=14, anc="start"))))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 5, "fzi_031", ["K1", "K3", "K7", "K8"], asl_daraja=3,
      sabab="Asl savol (ip tarangligi) bitta momentlar tenglamasi — 3-daraja. Sharnir reaksiyasining yo‘nalishi uch kuch teoremasi yoki kuchlar muvozanatini birga qo‘llashni va «reaksiya sterjen bo‘ylab» degan tipik noto‘g‘ri tasavvurni yengishni talab qiladi.",
      fizik="Asl javob (28,9 N) to‘g‘ri edi. Yangi model: uchta nomparallel kuch muvozanatda bo‘lsa, ularning ta’sir chiziqlari bir nuqtada kesishadi.",
      mat="Yangi javob 16,1° Python bilan ikki usulda hisoblandi: tg β = T/mg va ta’sir chiziqlari kesishgan nuqta geometriyasi.",
      savol=("Massasi 10 kg bo‘lgan bir jinsli sterjen pastki uchi bilan polga sharnir orqali mahkamlangan va gorizont bilan 60° "
             "burchak hosil qilib turibdi. Sterjenning yuqori uchi gorizontal ip bilan devorga bog‘langan. Sharnirning sterjenga ta’sir "
             "kuchi vertikal bilan qanday burchak hosil qiladi?"),
      ifoda="degrees(atan(1/(2*tan(radians(60)))))", yoz=gr,
      xatolar=[("30", "sharnir reaksiyasi sterjen bo‘ylab yo‘nalgan deb olish (bu faqat vaznsiz sterjenda to‘g‘ri)"),
               ("60", "reaksiya sterjen bo‘ylab yo‘nalgan deb, burchakni gorizont bilan adashtirish"),
               ("90-degrees(atan(1/(2*tan(radians(60)))))", "reaksiyaning gorizont bilan burchagini topish")],
      t2="degrees(atan2(0.5*cos(radians(60)), sin(radians(60))))",
      y=Y("m = 10 kg, sterjen gorizont bilan α = 60° hosil qiladi, ip gorizontal, g = 10 m/s².",
          "Sharnir reaksiyasining vertikal bilan burchagi β.",
          "Sterjenga uchta kuch ta’sir qiladi: og‘irlik (o‘rtasida, tik), ip tarangligi (yuqori uchida, gorizontal) va sharnir reaksiyasi. Uch kuch muvozanatda bo‘lsa, ularning ta’sir chiziqlari bir nuqtada kesishadi.",
          "Sharnirga nisbatan: T·L sin α = mg·(L/2) cos α; R_x = T, R_y = mg; tg β = R_x/R_y.",
          "T = mg/(2 tg 60°) ≈ 28,9 N, R_y = 100 N. tg β = 28,9/100 ≈ 0,289 ⇒ β ≈ 16,1°. Tekshirish: og‘irlik chizig‘i (x = (L/2)cos 60°) va ip chizig‘i (y = L sin 60°) kesishgan nuqta sharnirdan qaraganda tik yo‘nalishga tg β = 0,25/0,866 ≈ 0,289 burchak ostida.",
          "Uch kuch teoremasi reaksiya yo‘nalishini hisob-kitobsiz, faqat chizma bilan ko‘rsatadi. Reaksiya sterjen bo‘ylab yo‘nalishi uchun og‘irlik ham sterjen uchiga qo‘yilgan bo‘lishi kerak edi."),
      rasm=ch(svg(440, 250,
                  devor(40, 20, 230), zamin(40, 430, 220), L(300, 220, 200, 47, w=5, rang=U1), L(40, 47, 200, 47),
                  sharnir(300, 220), yoy(300, 220, 32, 120, 180, nom="60°", nr=50), nuqtali(300, 220, 300, 120),
                  T(110, 38, "ip", fs=14), T(312, 100, "m = 10 kg", fs=14, anc="start"))))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 5, "fzi_030", ["K3", "K6", "K7"], asl_daraja=3, integ="Og‘irlik markazi + osilgan jismning muvozanati (fzi_031)",
      sabab="Asl savol (teng yarimlar, 5√2) ikki qadamli — 3-daraja. Teng bo‘lmagan bo‘laklar va osilgan holatdagi muvozanat og‘irlik markazini muvozanat sharti bilan bog‘lashni talab qiladi.",
      fizik="Asl javob (7,07 sm) to‘g‘ri edi. Yangi model: osilgan jism muvozanatida og‘irlik markazi osilish nuqtasidan o‘tuvchi tik chiziqda yotadi.",
      mat="Yangi javob 6,34° Python bilan ikki usulda hisoblandi (atan va atan2).",
      savol=("Uzunligi 40 sm bo‘lgan bir jinsli ingichka sim bir uchidan 30 sm masofada to‘g‘ri burchak ostida bukildi. Hosil bo‘lgan "
             "jism bukilish nuqtasidan mixga erkin osib qo‘yildi. Muvozanatda simning uzun bo‘lagi vertikal bilan qanday burchak hosil qiladi?"),
      ifoda="degrees(atan((10*5)/(30*15)))", yoz=gr,
      xatolar=[("degrees(atan(5/15))", "bo‘laklar massasini teng deb olish — massa uzunlikka proporsionalligini unutish"),
               ("45", "sim o‘rtasidan bukilgandek simmetrik holat deb olish"),
               ("90-degrees(atan((10*5)/(30*15)))", "qisqa bo‘lakning vertikal bilan burchagini topish")],
      t2="degrees(atan2(10*5/40, 30*15/40))",
      y=Y("Sim uzunligi 40 sm: bo‘laklar a = 30 sm va b = 10 sm, ular orasida 90°; osilish nuqtasi — bukilish nuqtasi O.",
          "Uzun bo‘lakning vertikal bilan burchagi φ.",
          "Mixga erkin osilgan jism muvozanatda og‘irlik markazi O dan o‘tuvchi tik chiziqda (O dan pastda) bo‘ladi. Bir jinsli simda massa uzunlikka proporsional.",
          "O ni koordinata boshi, uzun bo‘lakni x o‘qi deb olamiz: x_c = a·(a/2)/(a + b), y_c = b·(b/2)/(a + b); tg φ = y_c/x_c.",
          "x_c = 30·15/40 = 11,25 sm, y_c = 10·5/40 = 1,25 sm. tg φ = 1,25/11,25 = 1/9 ⇒ φ ≈ 6,3°.",
          "Osilgan jism doim og‘irlik markazi osilish nuqtasining tagida bo‘ladigan holatga keladi — bu turg‘un muvozanat. Chegaraviy tekshiruv: b = a bo‘lsa φ = 45°, b → 0 da φ → 0."),
      rasm=ch(svg(400, 240,
                  shift(150, 250, 28), L(200, 28, 200, 40, w=1.5), C(200, 40, 4, fill=S),
                  L(200, 40, 261.6, 209.1, w=4, rang=U1), L(200, 40, 143.6, 60.5, w=4, rang=U1), nuqtali(200, 40, 200, 225),
                  yoy(200, 40, 46, -90, -70, nom="φ", nr=62), T(250, 120, "30 sm", fs=14, anc="start"),
                  T(150, 82, "10 sm", fs=14, anc="end"), T(214, 46, "O", fs=14, anc="start"))))

# ------------------------------------------------------------------ 12
B.asl(12, "saqlandi", 4, "fzi_031", ["K5", "K1", "K2"], asl_daraja=4, integ="Momentlar qoidasi; tarozi xatosini yo‘qotish usuli (Gauss usuli)",
      t2="exp((log(2.25)+log(4))/2)",
      fizik="Model to‘g‘ri: ikki tortish tenglamasi ko‘paytirilganda noma’lum yelkalar qisqaradi.",
      mat=f"{TO}: 3 kg; ikkinchi usul — logarifmlar o‘rtachasi orqali geometrik o‘rtacha.",
      y=Y("Yelkalari l₁ ≠ l₂ tarozi; jism chap pallada — 2,25 kg, o‘ng pallada — 4 kg tosh bilan muvozanatlashadi.",
          "Jismning haqiqiy massasi m.",
          "Har bir tortishda momentlar qoidasi bajariladi. Noma’lumlar: m va yelkalar nisbati l₁/l₂.",
          "m·l₁ = m₁·l₂, m₂·l₁ = m·l₂ ⇒ m² = m₁m₂.",
          "m = √(2,25·4) = √9 = 3 kg; yelkalar nisbati l₁/l₂ = 4/3.",
          "Jismni navbat bilan ikki pallada tortish — tarozining tuzilish xatosini yo‘qotishning amaliy usuli. Arifmetik o‘rtacha faqat yelkalar deyarli teng bo‘lganda yaqin natija beradi."),
      xato={"A": "faqat ikkinchi tortishga ishonish (yelkalar teng deb)",
            "B": "ikki natijaning arifmetik o‘rtachasi (2,25 + 4)/2",
            "D": "faqat birinchi tortishga ishonish (yelkalar teng deb)"},
      rasm=ch(svg(480, 260,
                  PG([(220, 80), (210, 96), (230, 96)], fill=S), L(220, 96, 220, 200, w=3), zamin(170, 270, 200),
                  L(100, 80, 380, 80, w=4, rang=U1), nuqta(220, 80),
                  L(100, 80, 75, 140), L(100, 80, 125, 140), L(65, 140, 135, 140, w=3),
                  L(380, 80, 355, 140), L(380, 80, 405, 140), L(345, 140, 415, 140, w=3),
                  R(85, 116, 30, 24, fill=FON), T(100, 133, "m", fs=14), R(358, 116, 44, 24, fill=FON), T(380, 133, "2,25", fs=12),
                  olcham(100, 56, 220, 56, "l₁", d=(0, -8)), olcham(220, 56, 380, 56, "l₂", d=(0, -8)),
                  T(20, 228, "1) m chap pallada — o‘ngda 2,25 kg", fs=13, anc="start"),
                  T(20, 250, "2) m o‘ng pallada — chapda 4 kg", fs=13, anc="start"))))

# ------------------------------------------------------------------ 13
B.asl(13, "saqlandi", 4, "fzi_031", ["K3", "K8", "K2"], asl_daraja=4, t2="20/(2*sin(atan(0.25/5)))",
      fizik="Model to‘g‘ri: kichik burchak — katta taranglik.", mat=f"{TO}: 200 N; ikkinchi usul — sin α ≈ tg α = 0,25/5.",
      y=Y("Ustunlar orasi 10 m, yuk m = 2 kg o‘rtada, osilish chuqurligi h = 25 sm; arqon vaznsiz; g = 10 m/s².",
          "Arqon taranglik kuchi T.",
          "Yuk osilgan nuqtada uchta kuch muvozanatda: mg va arqonning ikki yarmidagi bir xil T kuchlari. Arqon yarimlari gorizont bilan kichik α burchak hosil qiladi.",
          "2T sin α = mg; tg α = h/(d/2).",
          "tg α = 0,25/5 = 0,05, sin α ≈ 0,05. T = 20/(2·0,05) ≈ 200 N — yuk og‘irligidan 10 marta katta.",
          "Chegaraviy holat: h → 0 da T → ∞ — og‘ir yuk osilgan arqonni butunlay to‘g‘ri tortib bo‘lmaydi. Kichik burchaklarda sin α ≈ tg α ≈ α."),
      xato={"A": "taranglikni og‘irlikning yarmiga teng deb olish",
            "B": "taranglikni yuk og‘irligiga teng deb olish",
            "D": "ikki tarmoqni unutish: T sin α = mg"},
      rasm=ch(svg(460, 270,
                  zamin(20, 440, 220), L(40, 60, 40, 220, w=5), L(420, 60, 420, 220, w=5),
                  PL([(40, 70), (230, 102), (420, 70)], w=1.8), nuqtali(40, 70, 420, 70),
                  L(230, 102, 230, 118), yuk(230, 118, 44, 28, "2 kg"), olcham(270, 70, 270, 102, ""), T(300, 60, "25 sm", fs=14),
                  olcham(40, 255, 420, 255, "10 m", d=(0, -6)), T(440, 24, "chizma masshtabsiz", fs=12, anc="end", rang=KUL))))

# ------------------------------------------------------------------ 14
B.asl(14, "saqlandi", 4, "fzi_031", ["K1", "K3", "K2"], asl_daraja=4, t2="(600*(3-1)+800*(2-1))/5",
      fizik="Model to‘g‘ri: o‘ng tayanch reaksiyasini chap tayanchga nisbatan momentlardan to‘g‘ridan to‘g‘ri topish ham mumkin.",
      mat=f"{TO}: 400 N; ikkinchi usul — chap tayanchga nisbatan: R₂·5 = 600·2 + 800·1.",
      y=Y("To‘sin L = 6 m, M = 60 kg; tayanchlar chap uchdan 1 m da va o‘ng uchida; odam m = 80 kg chap uchdan 2 m da; g = 10 m/s².",
          "O‘ng tayanchning reaksiya kuchi R₂.",
          "To‘sin muvozanatda: kuchlar yig‘indisi va istalgan nuqtaga nisbatan momentlar yig‘indisi nolga teng. Noma’lum R₁ tushib qolishi uchun momentlarni chap tayanchga nisbatan olamiz.",
          "R₂·5 = Mg·(3 − 1) + mg·(2 − 1); R₁ + R₂ = (M + m)g.",
          "R₂·5 = 600·2 + 800·1 = 2000 ⇒ R₂ = 400 N. Tekshirish: R₁ = 1400 − 400 = 1000 N; o‘ng tayanchga nisbatan 1000·5 = 600·3 + 800·4 = 5000 ✓.",
          "Yelkalar to‘sin uchidan emas, tanlangan aylanish o‘qidan (tayanchdan) o‘lchanadi. Javobni ikkinchi tayanchga nisbatan momentlar bilan tekshirish qulay."),
      xato={"B": "yelkalarni chap uchdan o‘lchab, to‘sin uzunligi 6 m ga bo‘lish: (600·3 + 800·2)/6",
            "C": "yukni ikki tayanchga teng bo‘lish: 1400/2",
            "D": "chap tayanch reaksiyasi R₁"},
      rasm=ch(svg(440, 250,
                  R(50, 120, 360, 14, fill=FON, rang=U1), prizma(110, 134), prizma(410, 134), zamin(80, 140, 154), zamin(380, 440, 154),
                  odam(170, 120, 70), T(196, 75, "80 kg", fs=14, anc="start"), T(310, 110, "60 kg", fs=14),
                  olcham(50, 185, 110, 185, "1 m", d=(0, -6)), olcham(50, 210, 170, 210, "2 m", d=(0, -6)),
                  olcham(50, 238, 410, 238, "6 m", d=(0, -6)), nuqtali(170, 134, 170, 210), nuqtali(50, 134, 50, 238),
                  nuqtali(110, 154, 110, 185), nuqtali(410, 154, 410, 238))))

# ------------------------------------------------------------------ 15 — murakkablashtirildi
B.asl(15, "murakkablashtirildi", 4, "fzi_031", ["K3", "K6", "K8"], asl_daraja=3, integ="Muvozanat shartlari + og‘irlik markazi (fzi_030)",
      sabab="Asl savol (bolaning eng katta masofasi) bitta momentlar tenglamasi — 3-daraja. Yangi savolda posangi yuk topiladi: taxta og‘irligi momentining yo‘nalishini to‘g‘ri aniqlash kerak.",
      fizik="Asl javob (0,167 m) to‘g‘ri edi. Yangi model: taxta og‘irlik markazi stol ustida — uning momenti posangiga yordam beradi.",
      mat="Yangi javob 32 kg Python bilan ikki usulda hisoblandi.",
      savol=("Uzunligi 4 m, massasi 20 kg bo‘lgan bir jinsli taxta stol ustiga qo‘yilgan bo‘lib, 1,5 m qismi stol chetidan chiqib turibdi. "
             "Massasi 60 kg bo‘lgan bola taxtaning chiqib turgan uchigacha borishi uchun taxtaning stol ustidagi uchiga qanday eng kichik "
             "massali yuk qo‘yish kerak?"),
      ifoda="(60*1.5-20*0.5)/2.5", birlik="kg",
      xatolar=[("60*1.5/2.5", "taxta og‘irligining momentini hisobga olmaslik"),
               ("(60*1.5+20*0.5)/2.5", "taxta og‘irligi momentining yo‘nalishini adashtirish — u bolaga yordam beradi deb olish"),
               ("60", "yelkalarni teng deb, yuk massasini bola massasiga tenglash")],
      t2="(60*10*1.5-20*10*(2-1.5))/(10*(4-1.5))",
      y=Y("Taxta L = 4 m, m = 20 kg; chiqib turgan qism 1,5 m; bola M_b = 60 kg taxta uchida; g = 10 m/s².",
          "Taxtaning stol ustidagi uchiga qo‘yiladigan eng kichik yuk massasi M.",
          "Ag‘darilish xavfi stol cheti atrofida. Chegaraviy holatda taxta stolga faqat chetida tegadi; momentlar shu qirraga nisbatan olinadi.",
          "M·g·2,5 + m·g·0,5 = M_b·g·1,5 (taxta og‘irlik markazi stol chetidan ichkarida 2 − 1,5 = 0,5 m da).",
          "M·2,5 + 20·0,5 = 60·1,5 ⇒ M·2,5 = 90 − 10 = 80 ⇒ M = 32 kg.",
          "Har bir kuch momentining yo‘nalishini aylanish o‘qining qaysi tomonida turganiga qarab aniqlang: taxtaning o‘zi ham posangi vazifasini bajaradi."),
      rasm=ch(svg(440, 240,
                  R(30, 130, 250, 14, fill=FON), L(50, 144, 50, 230), L(260, 144, 260, 230),
                  R(92, 120, 300, 10, fill="#fff", rang=U1), R(94, 94, 28, 26, fill=U2, rang=U2), T(108, 86, "M = ?", fs=14),
                  odam(380, 120, 52), T(364, 84, "60 kg", fs=14, anc="end"), T(200, 112, "20 kg", fs=14),
                  olcham(280, 152, 392, 152, "1,5 m", d=(0, 18)), olcham(92, 48, 392, 48, "4 m", d=(0, -6)),
                  nuqtali(92, 48, 92, 94), nuqtali(392, 48, 392, 66))))

# ------------------------------------------------------------------ 16
B.asl(16, "saqlandi", 4, "fzi_031", ["K3", "K1", "K2"], asl_daraja=4, t2="20*(10/20)/sqrt(1-(10/20)**2)",
      fizik="Model to‘g‘ri: devor silliq — reaksiya gorizontal; ip davomi markazdan o‘tadi, uch kuch shar markazida kesishadi.",
      mat=f"{TO}: 11,5 N; ikkinchi usul — tg α = sin α/√(1 − sin²α).",
      y=Y("m = 2 kg, R = 10 sm, ip uzunligi l = 10 sm, devor silliq, g = 10 m/s².",
          "Sharning devorga bosim kuchi N.",
          "Sharga uch kuch ta’sir qiladi: mg, ip tarangligi T va devorning gorizontal reaksiyasi N. Ip davomi markazdan o‘tgani uchun ip devor bilan sin α = R/(l + R) burchak hosil qiladi.",
          "T cos α = mg, T sin α = N ⇒ N = mg tg α.",
          "sin α = 10/20 = 0,5 ⇒ α = 30°. N = 20·tg 30° ≈ 11,5 N; T = 20/cos 30° ≈ 23,1 N.",
          "Nyutonning uchinchi qonuniga ko‘ra sharning devorga bosim kuchi devor reaksiyasiga teng. Ip qancha uzun bo‘lsa, burchak va bosim kuchi shuncha kichik."),
      xato={"A": "N = mg sin α — proyeksiya burchagini noto‘g‘ri tanlash",
            "C": "bosim kuchini og‘irlikka teng deb olish",
            "D": "ip taranglik kuchi, devorga bosim emas"},
      rasm=ch(svg(320, 250,
                  devor(60, 15, 245), L(60, 30, 90, 82, w=1.8), nuqta(60, 30), C(120, 134, 60, fill=FON, rang=U1), nuqta(120, 134, None),
                  nuqtali(90, 82, 120, 134), L(120, 134, 180, 134, w=1.2), T(150, 126, "R", fs=14),
                  T(80, 50, "l", fs=15, anc="start"), T(200, 60, "l = R = 10 sm", fs=14, anc="start"), T(200, 230, "m = 2 kg", fs=14, anc="start"))))

# ------------------------------------------------------------------ 17
B.asl(17, "saqlandi", 5, "fzi_030", ["K1", "K7", "K2"], asl_daraja=5, t2="1.2*(2/3)",
      fizik="Model to‘g‘ri: λ ∝ x bo‘lsa, massa taqsimoti uchburchak shaklida — og‘irlik markazi uchburchak medianalari kesishgan nuqtasi kabi 2L/3 da.",
      mat=f"{TO}: 0,8 m; ikkinchi usul — uchburchak og‘irlik markazi (asosdan balandlikning 1/3 qismi) bilan.",
      y=Y("L = 1,2 m, chiziqli zichlik λ = kx (x — O uchdan masofa).",
          "Og‘irlik markazining O uchdan masofasi.",
          "Sterjenni ingichka bo‘laklarga bo‘lsak, har bo‘lak massasi x ga proporsional. λ(x) grafigi — uchburchak; og‘irlik markazi uchburchak yuzasining og‘irlik markazi bilan bir xil x da.",
          "x_c = Σxᵢmᵢ/Σmᵢ = ∫x·kx dx/∫kx dx = 2L/3.",
          "x_c = (L³/3)/(L²/2) = 2L/3 = 0,8 m (og‘ir uchdan 0,4 m).",
          "Integralsiz usul: λ(x) uchburchagining og‘irlik markazi uchidan 2/3 balandlikda. Zichlik x² ga proporsional bo‘lganda javob 3L/4 bo‘lardi."),
      xato={"A": "og‘irlik markazining og‘ir uchdan masofasi",
            "B": "bir jinsli sterjen deb L/2 olish",
            "D": "zichlikni x² ga proporsional deb olish: 3L/4"},
      rasm=ch(svg(440, 200,
                  PG([(60, 120), (380, 100), (380, 140)], fill=FON, rang=U1), nuqta(60, 120, "O", (-14, 5)),
                  olcham(60, 165, 380, 165, "1,2 m", d=(0, -6)), T(220, 80, "λ = kx", fs=15), A(60, 190, 420, 190, rang=S, w=1.4),
                  T(420, 182, "x", fs=14))))

# ------------------------------------------------------------------ 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 4, "fzi_030", ["K3", "K6", "K8"], asl_daraja=3, integ="Og‘irlik markazi + muvozanat sharti (fzi_031)",
      sabab="Asl savol bitta o‘rtacha qiymat formulasi — 3-daraja. Yuk ko‘chirilganda osilish nuqtasining siljishi og‘irlik markazi siljishining umumiy qonuniyatini (Δx = mΔl/M) tushunishni talab qiladi.",
      fizik="Asl javob (0,333 m) to‘g‘ri edi. Yangi model: tizim ichida bitta jism ko‘chirilganda og‘irlik markazi Δx = m·Δl/M_umumiy ga siljiydi.",
      mat="Yangi javob 8,33 sm Python bilan ikki usulda hisoblandi.",
      savol=("Uzunligi 1 m, massasi 2 kg bo‘lgan bir jinsli sterjenning chap uchiga 3 kg, o‘ng uchiga 1 kg yuk osilgan va sterjen ipga "
             "osilib, gorizontal muvozanatda turibdi. So‘ng 1 kg li yuk o‘ng uchdan sterjen o‘rtasiga ko‘chirildi. Sterjen yana gorizontal "
             "turishi uchun osilish nuqtasini qancha masofaga surish kerak?"),
      ifoda="((2*0.5+1*1)/6-(2*0.5+1*0.5)/6)*100", birlik="sm",
      xatolar=[("(1*1/4-1*0.5/4)*100", "sterjen massasini hisobga olmaslik: osilish nuqtasi 25 sm dan 12,5 sm ga ko‘chadi deb olish"),
               ("(2*0.5+1*0.5)/6*100", "yangi osilish nuqtasining chap uchdan masofasini siljish deb olish"),
               ("50", "osilish nuqtasini yuk bilan bir xil masofaga surish")],
      t2="1*0.5/(3+2+1)*100",
      y=Y("Sterjen 1 m, 2 kg; chap uchida 3 kg, o‘ng uchida 1 kg; 1 kg li yuk o‘ng uchdan o‘rtaga (0,5 m) ko‘chiriladi.",
          "Osilish nuqtasining siljishi Δx.",
          "Gorizontal muvozanat uchun osilish nuqtasi tizimning og‘irlik markazida bo‘lishi kerak. Yuk ko‘chganda umumiy og‘irlik markazi ham ko‘chadi.",
          "x_c = Σmᵢxᵢ/Σmᵢ; bitta jism Δl ga ko‘chsa, Δx_c = m·Δl/M_umumiy.",
          "Avval: x₁ = (3·0 + 2·0,5 + 1·1)/6 = 0,333 m. Keyin: x₂ = (2·0,5 + 1·0,5)/6 = 0,25 m. Δx = 0,0833 m ≈ 8,3 sm, chapga. Tekshirish: Δx = 1·0,5/6 ≈ 8,3 sm.",
          "Og‘irlik markazining siljishi faqat ko‘chgan jism massasi va ko‘chish masofasiga bog‘liq — qolgan jismlarning joylashuvini qayta hisoblash shart emas."),
      rasm=ch(svg(440, 240,
                  shift(110, 230, 28), L(167, 28, 167, 134, w=1.5), T(152, 70, "ip", fs=14, anc="end"),
                  R(60, 134, 320, 10, fill=FON, rang=U1), T(280, 125, "1 m, 2 kg", fs=14),
                  L(60, 144, 60, 165), yuk(60, 165, 40, 26, "3 kg"), L(380, 144, 380, 165), yuk(380, 165, 40, 26, "1 kg"),
                  L(220, 144, 220, 165, rang=KUL, dash="4 3"), P("M200 165 h40 v26 h-40 Z", rang=KUL, dash="5 4"),
                  A(358, 212, 244, 212, rang=U2, matn="1 kg ko‘chiriladi", dx=57, dy=20))))

# ------------------------------------------------------------------ 19
B.asl(19, "saqlandi", 5, "fzi_031", ["K3", "K6", "K8"], asl_daraja=5,
      t2="(0.4*800*sin(radians(60))*5 - 200*2.5*cos(radians(60)))/(600*cos(radians(60)))",
      fizik="Model to‘g‘ri: odam ko‘tarilgan sari kerakli ishqalanish ortadi; chegarada F_ishq = μ(M + m)g. Topilgan masofa (3,79 m) narvon uzunligidan kichik — shart ma’noli.",
      mat=f"{TO}: 3,79 m; ikkinchi usul — tenglamani 5 ga bo‘lib, ctg 60° bilan yozish: 320·tg 60°·5 = 500 + 600x.",
      y=Y("Narvon L = 5 m, M = 20 kg, pol bilan burchak 60°, μ = 0,4, devor silliq; odam m = 60 kg; g = 10 m/s².",
          "Odam narvon bo‘ylab ko‘tarila oladigan eng katta masofa x.",
          "Narvon + odam tizimi muvozanatda. Pol normal reaksiyasi umumiy og‘irlikka teng; devor reaksiyasi gorizontal va ishqalanish bilan muvozanatlanadi. Odam ko‘tarilgan sari devor reaksiyasi (demak, kerakli ishqalanish) ortadi.",
          "N₁ = (M + m)g; N₂ = F_ishq ≤ μN₁; pastki uchga nisbatan: N₂·L sin 60° = Mg·(L/2) cos 60° + mg·x cos 60°.",
          "N₁ = 800 N, N₂_max = 320 N. 320·5·0,866 = 200·2,5·0,5 + 600·x·0,5 ⇒ 1385,6 = 250 + 300x ⇒ x ≈ 3,79 m.",
          "Natija narvon uzunligidan kichik — odam yuqori qismga chiqsa narvon sirpanadi. Narvonni tikroq qo‘yish yoki pastini mahkamlash xavfni kamaytiradi."),
      xato={"A": "odamni narvon o‘rtasigacha chiqa oladi deb taxmin qilish",
            "C": "narvon og‘irligining momentini unutish",
            "D": "narvon umuman sirpanmaydi deb, uzunlikni javob deb olish"},
      rasm=ch(svg(440, 260,
                  zamin(30, 380, 220), devor(380, 20, 230, chap=False), L(270, 220, 380, 29.5, w=5, rang=U1),
                  yoy(270, 220, 34, 0, 60, nom="60°", nr=52), C(347, 87, 8, fill=U2, rang=U2), T(333, 85, "60 kg", fs=14, anc="end"),
                  T(284, 170, "5 m, 20 kg", fs=14, anc="end"), T(120, 248, "μ = 0,4", fs=14), T(372, 40, "silliq devor", anc="end", fs=14))))

# ------------------------------------------------------------------ 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_030", ["K6", "K3", "K2"], asl_daraja=2, integ="Massa markazi + aylana bo‘ylab tekis harakat (fzi_011)",
      sabab="Asl savol bitta formulaga son qo‘yish — 2-daraja. Yer markazining umumiy massa markazi atrofidagi harakat tezligini so‘rash massa markazi tushunchasini aylanma harakat bilan bog‘laydi.",
      fizik="Asl javob (4 680 km) to‘g‘ri edi. Yangi model: Yer va Oy umumiy massa markazi atrofida bir xil davr bilan aylanadi; Yer markazining orbitasi radiusi 4 680 km.",
      mat="Yangi javob 12,5 m/s Python bilan ikki usulda hisoblandi.",
      savol=("Yer va Oy markazlari orasidagi masofa 384 000 km, Yer massasi Oynikidan 81 marta katta. Yer va Oy umumiy massa markazi "
             "atrofida 27,3 sutka davr bilan aylanadi. Yer markazining shu massa markaziga nisbatan tezligini toping."),
      ifoda="2*pi*384e6/82/(27.3*86400)", birlik="m/s",
      xatolar=[("2*pi*6.4e6/(27.3*86400)", "Yer markazi orbitasining radiusini Yer radiusiga (6 400 km) teng deb olish"),
               ("2*pi*384e6/82/86400", "davr sifatida bir sutkani olish (Yerning o‘z o‘qi atrofida aylanishi bilan adashtirish)"),
               ("2*pi*384e6/(27.3*86400)", "Oyning orbital tezligini Yer markazi tezligi deb olish")],
      t2="(2*pi/(27.3*86400))*(384e6*1/(81+1))",
      y=Y("d = 384 000 km = 3,84·10⁸ m, M = 81m, T = 27,3 sutka = 2,36·10⁶ s.",
          "Yer markazining massa markaziga nisbatan tezligi v.",
          "Ikki jismli tizimda ikkala jism umumiy massa markazi atrofida bir xil burchak tezlik bilan aylanadi. Yer markazi radiusi r = d·m/(M + m) bo‘lgan aylana chizadi.",
          "r = d/(81 + 1); v = 2πr/T.",
          "r = 3,84·10⁸/82 ≈ 4,68·10⁶ m (Yer ichida, sirtdan ~1 700 km chuqurlikda). v = 2π·4,68·10⁶/(27,3·86 400) ≈ 12,5 m/s.",
          "Massa markazi tizimning «muvozanat nuqtasi»: uni momentlar qoidasidagi tayanch kabi topish mumkin (M·r = m·(d − r)). Yerning bu tebranishi kuzatuvlarda sezilarli — shu usul bilan yulduzlar atrofidagi sayyoralar topiladi."),
      rasm=ch(svg(460, 220,
                  C(100, 110, 45, fill="#DCE6F7", rang=U1), C(400, 110, 12, fill=FON), doira_p(125, 110, 25),
                  nuqta(100, 110), nuqta(125, 110, "C", (0, 30), rang=U2), T(100, 45, "Yer, M", fs=14), T(400, 80, "Oy, m", fs=14),
                  olcham(100, 180, 400, 180, "384 000 km", d=(0, -6)), nuqtali(100, 110, 100, 180), nuqtali(400, 122, 400, 180),
                  T(260, 210, "M = 81m,  T = 27,3 sutka", fs=13))))

# ------------------------------------------------------------------ 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 4, "fzi_031", ["K3", "K6", "K8"], asl_daraja=3,
      sabab="Asl savol (yuqori ilgakdagi gorizontal kuch) bitta momentlar tenglamasi — 3-daraja. Pastki ilgakdagi to‘liq kuch momentlar va kuchlar muvozanatini birga qo‘llashni hamda kuchlarni vektor qo‘shishni talab qiladi.",
      fizik="Asl javob (200 N) to‘g‘ri edi. Yangi model: yuqori ilgak faqat gorizontal kuch beradi, shuning uchun butun og‘irlikni pastki ilgak ko‘taradi.",
      mat="Yangi javob 361 N Python bilan ikki usulda hisoblandi.",
      savol=("Eni 2 m, massasi 30 kg bo‘lgan darvoza tavaqasi bir-biridan 1,5 m tik masofadagi ikki ilgakka osilgan; tavaqaning og‘irlik "
             "markazi uning o‘rtasida. Yuqori ilgak tavaqaga faqat gorizontal kuch bilan ta’sir qiladi. Pastki ilgakka tavaqa tomonidan "
             "ta’sir etuvchi kuch modulini toping. g = 10 m/s²."),
      ifoda="hypot(300*1/1.5, 300)", birlik="N",
      xatolar=[("300*1/1.5", "faqat gorizontal tashkil etuvchini olish"),
               ("300", "faqat tik tashkil etuvchini olish"),
               ("300*1/1.5+300", "perpendikulyar tashkil etuvchilarni arifmetik qo‘shish")],
      t2="sqrt((30*10*(2/2)/1.5)**2+(30*10)**2)",
      y=Y("Tavaqa eni b = 2 m, m = 30 kg, ilgaklar orasi h = 1,5 m; yuqori ilgak kuchi gorizontal; g = 10 m/s².",
          "Pastki ilgakka ta’sir etuvchi kuch moduli F.",
          "Tavaqaga og‘irlik (o‘rtasida), yuqori ilgakning gorizontal kuchi va pastki ilgakning gorizontal hamda tik tashkil etuvchilari ta’sir qiladi. Momentlarni pastki ilgakka nisbatan olsak, uning kuchlari tushib qoladi.",
          "F_g·h = mg·(b/2); pastki ilgakda F_x = F_g (teskari yo‘nalishda), F_y = mg; F = √(F_x² + F_y²).",
          "F_g = 300·1/1,5 = 200 N; F_x = 200 N, F_y = 300 N. F = √(200² + 300²) ≈ 361 N.",
          "Yuqori ilgak tavaqani o‘zidan uzoqqa tortadi, pastki ilgakni esa tavaqa ustunga bosadi. Ilgaklar orasini kattalashtirish gorizontal kuchlarni kamaytiradi."),
      rasm=ch(svg(380, 280,
                  devor(60, 25, 265), R(60, 50, 200, 190, fill=FON, rang=U1), R(56, 64, 14, 12, fill=S), R(56, 214, 14, 12, fill=S),
                  nuqta(160, 145), A(160, 145, 160, 205, rang=S, matn="mg", dx=12, dy=-4, anc="start"),
                  nuqtali(70, 70, 300, 70), nuqtali(70, 220, 300, 220), olcham(300, 70, 300, 220, "1,5 m", d=(30, 4)),
                  olcham(60, 258, 260, 258, "2 m", d=(0, -6)), T(160, 40, "30 kg", fs=14))))

# ------------------------------------------------------------------ 22
B.asl(22, "saqlandi", 5, "fzi_031", ["K3", "K7", "K8"], asl_daraja=5, t2="(80+20)*10/2",
      fizik="Model to‘g‘ri: tizimni tanlash — usta va taxta birgalikda, ularni ikki ip tarmog‘i tortadi. Usta taxtaga 300 N bosadi (> 0) — u taxtadan uzilmaydi.",
      mat=f"{TO}: 500 N; ikkinchi usul — usta uchun T + N = 800, taxta uchun T = N + 200 ⇒ T = 500 N.",
      y=Y("Usta m₁ = 80 kg, taxta m₂ = 20 kg, blok qo‘zg‘almas, ko‘tarilish tekis; g = 10 m/s².",
          "Usta arqonni tortish kuchi T.",
          "Tekis harakatda tizim muvozanatda. Usta + taxta tizimiga yuqoriga ikkita arqon tarmog‘i ta’sir qiladi: biri taxtaga bog‘langan, ikkinchisini usta qo‘li bilan ushlaydi.",
          "2T = (m₁ + m₂)g.",
          "T = 1000/2 = 500 N. Tekshirish: usta uchun T + N = 800 ⇒ N = 300 N; taxta uchun T = N + 200 = 500 N ✓.",
          "Tizimni to‘g‘ri tanlash ichki kuchlarni (usta va taxta o‘zaro bosimi) tenglamadan chiqaradi. Usta qanchalik og‘ir bo‘lsa, taxtaga bosimi shunchalik katta."),
      xato={"A": "faqat usta og‘irligining yarmini olish",
            "B": "usta o‘z og‘irligiga teng kuch bilan tortadi deb olish",
            "C": "bitta arqon tarmog‘i butun og‘irlikni ko‘taradi deb olish"},
      rasm=ch(svg(380, 260,
                  shift(140, 280, 26), blok_g(210, 60, 22, osma=(210, 26)), L(188, 60, 188, 200), L(232, 60, 232, 150),
                  R(130, 200, 160, 10, fill=FON, rang=U1), odam(250, 200, 80), T(300, 150, "80 kg", fs=14, anc="start"),
                  T(210, 232, "taxta, 20 kg", fs=14))))

# ------------------------------------------------------------------ 23 — tahrirlandi
B.asl(23, "tahrirlandi", 4, "fzi_030", ["K1", "K3", "K2"], asl_daraja=4, t2="sqrt(2)*(36/(144-36))*3",
      sabab="Asl C variant (2,83 sm) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga qolgan qism massasi o‘rniga butun plastinka massasiga bo‘lish xatosi (1,06 sm) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: manfiy massa usuli; kesilgan kvadrat markazi plastinka markazidan har o‘q bo‘yicha a/4 = 3 sm da.",
      mat=f"{TO}: 1,41 sm; ikkinchi usul — har o‘q bo‘yicha 3·(1/3) = 1 sm, diagonal bo‘yicha √2 marta ko‘p.",
      var={"A": "1 sm", "B": "1,06 sm", "C": "1,41 sm", "D": "4,24 sm"}, kalit="C",
      y=Y("Kvadrat tomoni a = 12 sm, burchagidan tomoni 6 sm bo‘lgan kvadrat kesib olingan.",
          "Og‘irlik markazining kvadrat markazidan siljishi.",
          "Plastinka bir jinsli — massa yuzaga proporsional. Kesilgan qism ulushi 36/144 = 1/4. Qolgan qism og‘irlik markazi kesilgan bo‘lakka qarama-qarshi tomonga siljiydi.",
          "(3/4)·Δx = (1/4)·3 sm (har o‘q bo‘yicha); siljish = √(Δx² + Δy²).",
          "Δx = Δy = 1 sm; siljish = √2 ≈ 1,41 sm, diagonal bo‘ylab kesilgan burchakka qarama-qarshi tomonga.",
          "Simmetriya bor joyda bitta o‘q bo‘yicha hisoblab, natijani vektor sifatida yig‘ing."),
      xato={"A": "siljishning faqat bitta o‘qdagi tashkil etuvchisi",
            "B": "qolgan qism massasi o‘rniga butun plastinka massasiga bo‘lish: 0,75·√2",
            "D": "kesilgan bo‘lak markazining kvadrat markazidan masofasi: 3√2"},
      rasm=ch(svg(380, 240,
                  PG([(100, 40), (184, 40), (184, 124), (268, 124), (268, 208), (100, 208)], fill=FON, rang=U1),
                  P("M184 40 H268 V124", rang=KUL, dash="5 4"), nuqta(184, 124, "O", (-14, 18)),
                  olcham(100, 225, 268, 225, "12 sm", d=(0, -6)), olcham(184, 25, 268, 25, "6 sm", d=(0, -6)))))

# ------------------------------------------------------------------ 24 — murakkablashtirildi
B.asl(24, "murakkablashtirildi", 4, "fzi_031", ["K3", "K6", "K2"], asl_daraja=3,
      sabab="Asl savol (vaznsiz strela) kuchlar uchburchagi bilan yechiladi — 3-daraja. Strela massasi qo‘shilganda reaksiya strela bo‘ylab yo‘nalmaydi, uch kuch usuli yaramaydi va momentlar qoidasi zarur bo‘ladi.",
      fizik="Asl javob (577 N) to‘g‘ri edi. Yangi model: strela og‘irligi uning o‘rtasiga qo‘yilgan; sharnirga nisbatan momentlar.",
      mat="Yangi javob 866 N Python bilan ikki usulda (tg va sin/cos orqali) hisoblandi.",
      savol=("Massasi 100 kg bo‘lgan bir jinsli kran strelasi pastki uchi bilan sharnirga mahkamlangan va gorizont bilan 60° burchak hosil "
             "qiladi. Strelaning yuqori uchiga og‘irligi 1 000 N bo‘lgan yuk osilgan va shu uch gorizontal tros bilan devorga bog‘lab "
             "turiladi. Tros taranglik kuchini toping. g = 10 m/s²."),
      ifoda="(1000+100*10/2)/tan(radians(60))", birlik="N",
      xatolar=[("1000/tan(radians(60))", "strela massasini hisobga olmaslik"),
               ("(1000+100*10)/tan(radians(60))", "strela og‘irligini uning yuqori uchiga qo‘yilgan deb olish"),
               ("(1000+100*10/2)*tan(radians(60))", "momentlar tenglamasida tg ↔ ctg ni almashtirish")],
      t2="(1000*cos(radians(60))+1000*0.5*cos(radians(60)))/sin(radians(60))",
      y=Y("Strela m = 100 kg, burchak 60°, yuk P = 1 000 N, tros gorizontal; g = 10 m/s².",
          "Tros taranglik kuchi T.",
          "Strelaga to‘rtta kuch ta’sir qiladi: P va T (yuqori uchida), mg (o‘rtasida), sharnir reaksiyasi. Momentlarni sharnirga nisbatan olsak, reaksiya tushib qoladi.",
          "T·L sin 60° = P·L cos 60° + mg·(L/2) cos 60°.",
          "T = (1000 + 500)·ctg 60° = 1500·0,577 ≈ 866 N.",
          "Vaznsiz strela uchun «kuchlar uchburchagi» usuli ishlaydi, massali strela uchun esa momentlar qoidasi zarur — chunki sharnir reaksiyasi endi strela bo‘ylab yo‘nalmaydi."),
      rasm=ch(svg(440, 250,
                  devor(40, 20, 230), zamin(40, 430, 220), L(140, 220, 240, 47, w=6, rang=U1), sharnir(140, 220),
                  L(40, 47, 240, 47), L(240, 47, 240, 100), yuk(240, 100, 70, 26, "1 000 N"),
                  yoy(140, 220, 34, 0, 60, nom="60°", nr=52), T(205, 150, "100 kg", fs=14, anc="start"), T(110, 38, "tros", fs=14))))

# ------------------------------------------------------------------ 25
B.asl(25, "saqlandi", 5, "fzi_031", ["K3", "K6", "K8"], asl_daraja=5, integ="Inersial bo‘lmagan sanoq sistemasi (dinamika) + ag‘darilish sharti",
      t2="10/5*0.6",
      fizik="Model to‘g‘ri: mashina sistemasida inersiya kuchi og‘irlik markaziga qo‘yiladi; sirpanmaslik μ ≥ a/g = 0,5 ni talab qiladi — shartda «sirpanmaydi» deyilgan.",
      mat=f"{TO}: 1,2 m; ikkinchi usul — H/b ≤ g/a.",
      y=Y("Yashik asosi b = 0,6 m, bir jinsli, tormozlanish tezlanishi a = 5 m/s², yashik sirpanmaydi; g = 10 m/s².",
          "Yashikning eng katta balandligi H.",
          "Mashina bilan bog‘langan sistemada yashikka oldinga yo‘nalgan inersiya kuchi ma (og‘irlik markazida) ta’sir qiladi. Ag‘darilish old pastki qirra atrofida bo‘ladi.",
          "ma·(H/2) ≤ mg·(b/2) ⇒ H ≤ g·b/a.",
          "H ≤ 10·0,6/5 = 1,2 m.",
          "Tezlanuvchi sanoq sistemasida inersiya kuchi og‘irlik kuchi kabi og‘irlik markaziga qo‘yiladi. Natija massaga bog‘liq emas, faqat nisbatlarga bog‘liq."),
      xato={"B": "nisbatni teskari olish: H = b·a/g",
            "C": "og‘irlik markazining eng katta balandligi — yashik balandligi undan ikki baravar ko‘p",
            "D": "og‘irlik kuchi yelkasini b/2 o‘rniga b deb olish"},
      rasm=ch(svg(460, 220,
                  zamin(20, 450, 196), R(60, 150, 300, 20, fill=FON), R(360, 100, 60, 70, fill=FON), C(110, 180, 16), C(330, 180, 16),
                  C(390, 180, 16), R(180, 50, 50, 100, fill="#fff", rang=U1), olcham(180, 36, 230, 36, "0,6 m", d=(0, -6)),
                  olcham(162, 50, 162, 150, "H", d=(-12, 4)), A(370, 70, 420, 70, rang=S, matn="v", dx=8, dy=5, anc="start"),
                  A(330, 85, 270, 85, rang=U2, matn="a = 5 m/s²", dx=30, dy=-10))))

# ------------------------------------------------------------------ 26 — tahrirlandi
B.asl(26, "tahrirlandi", 5, "fzi_031", ["K3", "K7", "K8"], asl_daraja=5, t2="(0.5/2)/0.5",
      sabab="Asl C variant (2 m) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga og‘irlik kuchi yelkasini b/2 o‘rniga b deb olish xatosi (1 m) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: ag‘darilish sirpanishdan oldin bo‘lishi uchun ag‘darish uchun kerakli kuch μmg dan oshmasligi kerak.",
      mat=f"{TO}: 0,5 m; ikkinchi usul — h = (b/2)/μ.",
      var={"A": "0,125 m", "B": "0,25 m", "C": "0,5 m", "D": "1 m"}, kalit="C",
      y=Y("Yashik asosi b = 0,5 m, μ = 0,5; kuch gorizontal, h balandlikda qo‘yilgan.",
          "Yashik sirpanmasdan ag‘dariladigan eng kichik h.",
          "Yashik ikki yo‘l bilan harakatga keladi: sirpanadi (F > μmg) yoki old pastki qirrasi atrofida ag‘dariladi (F·h > mg·b/2). Ag‘darilish birinchi bo‘lishi uchun ag‘darish kuchi sirpanish kuchidan kichik bo‘lishi kerak.",
          "F_ag‘ = mg·b/(2h) ≤ μmg ⇒ h ≥ b/(2μ).",
          "h ≥ 0,5/(2·0,5) = 0,5 m.",
          "Natija yashik balandligiga bog‘liq emas (yashik h dan baland bo‘lishi kerak, xolos). Ikki hodisa «musobaqasi»da qaysi biri kichikroq kuch talab qilsa, o‘sha ro‘y beradi."),
      xato={"A": "μ ni suratga qo‘yish: h = μb/2",
            "B": "kuchni og‘irlik markazi balandligida deb h = b/2 olish",
            "D": "og‘irlik kuchi yelkasini b/2 o‘rniga b deb olish: h = b/μ"},
      rasm=ch(svg(420, 250,
                  zamin(40, 400, 200), R(200, 40, 90, 160, fill=FON, rang=U1), A(110, 110, 198, 110, matn="F", dx=-40, dy=-10),
                  nuqtali(290, 110, 318, 110), olcham(310, 200, 310, 110, "h", d=(14, 4)), olcham(200, 226, 290, 226, "0,5 m", d=(0, 14)),
                  T(110, 188, "μ = 0,5", fs=14))))

# ------------------------------------------------------------------ 27 — murakkablashtirildi
B.asl(27, "murakkablashtirildi", 4, "fzi_031", ["K1", "K7", "K8"], asl_daraja=3,
      sabab="Asl savol (gorizontal kuch) bitta momentlar tenglamasi — 3-daraja. Kuch yo‘nalishi berilmagan holda eng kichik kuchni topish yelka tushunchasini chuqur tushunishni talab qiladi.",
      fizik="Asl javob (11,5 N) to‘g‘ri edi. Yangi model: berilgan nuqtaga qo‘yilgan kuchning momenti yelka eng katta (kuch sterjenga perpendikulyar) bo‘lganda eng katta.",
      mat="Yangi javob 10 N Python bilan ikki usulda hisoblandi.",
      savol=("Massasi 4 kg bo‘lgan bir jinsli sterjen yuqori uchi bilan sharnirga osilgan. Sterjenni vertikaldan 30° ga og‘dirib "
             "ushlab turish uchun uning pastki uchiga qo‘yiladigan eng kichik kuchni toping. g = 10 m/s²."),
      ifoda="4*10/2*sin(radians(30))", birlik="N",
      xatolar=[("4*10/2*tan(radians(30))", "kuchni gorizontal yo‘naltirish — bu eng kichik kuch emas"),
               ("4*10*sin(radians(30))", "og‘irlik kuchini sterjen uchiga qo‘yilgan deb olish"),
               ("4*10*tan(radians(30))", "og‘irlikni uchga qo‘yib, kuchni gorizontal deb olish")],
      t2="40*0.5*0.5",
      y=Y("m = 4 kg, sterjen vertikaldan 30° og‘dirilgan, kuch pastki uchga qo‘yiladi; g = 10 m/s².",
          "Eng kichik kuch F_min.",
          "Sharnirga nisbatan og‘irlik momenti o‘zgarmas. Pastki uchga qo‘yilgan kuch uni muvozanatlaydi; kuch eng kichik bo‘lishi uchun uning yelkasi eng katta, ya’ni L bo‘lishi kerak — kuch sterjenga perpendikulyar.",
          "F·L = mg·(L/2) sin 30°.",
          "F_min = 40·0,5·0,5 = 10 N. Gorizontal kuch bilan solishtirish: F_g = (mg/2) tg 30° ≈ 11,5 N > 10 N.",
          "Berilgan nuqtaga qo‘yilgan kuchning momenti F·L sin β ga teng; β = 90° da yelka eng katta — eng tejamkor yo‘nalish. Eshikni dastasidan perpendikulyar itarish ham shu sababdan oson."),
      rasm=ch(svg(380, 240,
                  shift(140, 260, 40), sharnir(200, 40), L(200, 40, 290, 196, w=5, rang=U1), nuqtali(200, 40, 200, 215),
                  yoy(200, 40, 44, -90, -60), T(184, 104, "30°", fs=14, anc="end"), nuqta(245, 118), A(245, 118, 245, 172, rang=S, matn="mg", dx=-10, dy=-4, anc="end"),
                  A(290, 196, 334, 168, rang=U2, matn="F", dx=10, dy=0, anc="start"), T(300, 80, "m = 4 kg", fs=14, anc="start"))))

# ------------------------------------------------------------------ 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 5, "fzi_030", ["K3", "K7", "K2"], asl_daraja=3,
      sabab="Asl savol (og‘irlik markazi koordinatasi) to‘g‘ridan to‘g‘ri o‘rtacha formulasi — 3-daraja. Teskari masala: og‘irlik markazi tutashgan joyda bo‘lishi uchun qism uzunligini topish momentlarning uzunlikka kvadratik bog‘liqligini sezishni talab qiladi.",
      fizik="Asl javob (0,379 m) to‘g‘ri edi. Yangi model: har qism momenti λ·l²/2 — uzunlik kvadratiga proporsional.",
      mat="Yangi javob 0,370 m Python bilan ikki usulda hisoblandi.",
      savol=("Uzunligi 1 m bo‘lgan sterjen bir qismi po‘latdan (7,8 g/sm³), qolgan qismi alyuminiydan (2,7 g/sm³) yasalgan, ko‘ndalang "
             "kesimi bir xil. Sterjen materiallar tutashgan joyda tayanchga qo‘yilganda gorizontal muvozanatda turadi. Po‘lat qismining "
             "uzunligini toping."),
      ifoda="sqrt(2.7)/(sqrt(2.7)+sqrt(7.8))", birlik="m",
      xatolar=[("2.7/(2.7+7.8)", "momentlar o‘rniga ikki qism massalarini tenglash"),
               ("0.5", "tayanch sterjen o‘rtasida bo‘ladi deb olish"),
               ("sqrt(7.8)/(sqrt(2.7)+sqrt(7.8))", "alyuminiy qismining uzunligi")],
      t2="1/(1+sqrt(7.8/2.7))",
      y=Y("L = 1 m; ρ₁ = 7,8 g/sm³ (po‘lat), ρ₂ = 2,7 g/sm³ (alyuminiy); kesim bir xil; tayanch tutashgan joyda.",
          "Po‘lat qismning uzunligi x.",
          "Tayanchga nisbatan har qism o‘z og‘irlik markazida (o‘rtasida) qo‘yilgan og‘irlik bilan moment hosil qiladi. Qism massasi ρ·S·l, yelkasi l/2 — moment l² ga proporsional.",
          "ρ₁·S·x·g·(x/2) = ρ₂·S·(L − x)·g·((L − x)/2) ⇒ x/(L − x) = √(ρ₂/ρ₁).",
          "√(2,7/7,8) ≈ 0,588; x = 0,588/(1 + 0,588) ≈ 0,370 m. Tekshirish: 7,8·0,370² ≈ 1,07 va 2,7·0,630² ≈ 1,07 ✓.",
          "Qismlar massalari teng emas: po‘lat qismi alyuminiynikidan √(7,8/2,7) ≈ 1,7 marta og‘ir, lekin yelkasi shuncha marta qisqa. Momentlar tengligini massalar tengligi bilan adashtirmang."),
      rasm=ch(svg(440, 220,
                  R(60, 110, 120, 24, fill="#8A8FB0", rang=S), R(180, 110, 200, 24, fill=FON, rang=S), prizma(180, 134), zamin(150, 210, 154),
                  T(120, 98, "po‘lat, 7,8 g/sm³", fs=13), T(290, 98, "alyuminiy, 2,7 g/sm³", fs=13),
                  olcham(60, 180, 180, 180, "x = ?", d=(0, -6)), olcham(60, 208, 380, 208, "1 m", d=(0, -6)),
                  nuqtali(60, 134, 60, 208), nuqtali(380, 134, 380, 208))))

# ------------------------------------------------------------------ 29 — murakkablashtirildi
_v = (220, 210); _r = 40
_u1 = (-math.cos(math.radians(30)), -math.sin(math.radians(30))); _u2 = (math.cos(math.radians(45)), -math.sin(math.radians(45)))
_bs = (_u1[0] + _u2[0], _u1[1] + _u2[1]); _bn = math.hypot(*_bs); _dd = _r / math.sin(math.radians(52.5))
_cx, _cy = _v[0] + _bs[0] / _bn * _dd, _v[1] + _bs[1] / _bn * _dd
B.asl(29, "murakkablashtirildi", 4, "fzi_031", ["K3", "K1", "K2"], asl_daraja=3,
      sabab="Asl savol simmetrik novda (ikkala tekislik 45°) — javob simmetriyadan bevosita chiqadi, 3-daraja. Nosimmetrik novdada ikki noma’lum reaksiya ikki proyeksiya tenglamasidan topiladi.",
      fizik="Asl javob (7,07 N) to‘g‘ri edi. Yangi model: reaksiyalar tekisliklarga perpendikulyar, vertikal bilan 30° va 45° burchak hosil qiladi.",
      mat="Yangi javob 7,32 N Python bilan ikki usulda (Lami teoremasi va proyeksiyalar) hisoblandi.",
      savol=("Og‘irligi 10 N bo‘lgan shar gorizont bilan 30° va 45° burchak hosil qiluvchi ikki silliq qiya tekislik orasidagi novda "
             "yotibdi. Sharning 30° li tekislikka bosim kuchini toping."),
      ifoda="10*sin(radians(45))/sin(radians(75))", birlik="N",
      xatolar=[("10*sin(radians(30))/sin(radians(75))", "reaksiyalarni almashtirish — 45° li tekislikka bosim kuchi"),
               ("10/(2*cos(radians(30)))", "novdani simmetrik deb, P/(2cos α) formulasini qo‘llash"),
               ("10*cos(radians(30))", "ikkinchi tekislikni unutib, og‘irlikni normalga proyeksiyalash (bitta qiya tekislikdagi kabi)")],
      t2="10/(cos(radians(30))+sin(radians(30)))",
      y=Y("P = 10 N; tekisliklar gorizont bilan α₁ = 30° va α₂ = 45° hosil qiladi; ishqalanish yo‘q.",
          "30° li tekislikka bosim kuchi N₁.",
          "Sharga uchta kuch ta’sir qiladi: P va ikkita normal reaksiya. Har bir reaksiya o‘z tekisligiga perpendikulyar, ya’ni vertikal bilan shu tekislikning qiyalik burchagini hosil qiladi.",
          "Gorizontal: N₁ sin 30° = N₂ sin 45°; tik: N₁ cos 30° + N₂ cos 45° = P.",
          "N₂ = N₁ sin 30°/sin 45°; N₁(cos 30° + sin 30°) = P ⇒ N₁ = 10/1,366 ≈ 7,32 N; N₂ ≈ 5,18 N. Lami teoremasi bilan: N₁ = P sin 45°/sin 75° ≈ 7,32 N.",
          "Yotiqroq tekislik ko‘proq yuk ko‘taradi. Umumiy formula N₁ = P sin α₂/sin(α₁ + α₂). Chegaraviy tekshiruv: α₁ = α₂ = 45° da P/(2cos 45°) = 7,07 N (asl simmetrik holat); α₂ = 90° (tik devor) da N₁ = P/cos 30° — devor faqat gorizontal itaradi."),
      rasm=ch(svg(420, 240,
                  PG([(60, 117.6), (220, 210), (370, 60), (370, 225), (60, 225)], fill=FON), C(_cx, _cy, _r, fill="#fff", rang=U1),
                  nuqta(_cx, _cy), nuqtali(220, 210, 300, 210), nuqtali(140, 210, 220, 210),
                  yoy(220, 210, 46, 0, 45, nom="45°", nr=64), yoy(220, 210, 46, 150, 180, nom="30°", nr=66),
                  T(_cx, _cy - _r - 10, "P = 10 N", fs=14))))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 5, "fzi_031", ["K3", "K7", "K8"], asl_daraja=3,
      sabab="Asl savol (posangi massasi) bitta momentlar tenglamasi — 3-daraja. Kran yukli va yuksiz ishlashi kerakligi — ikkala holatdagi ag‘daruvchi momentlarni optimallashtirish real muhandislik masalasi.",
      fizik="Asl javob (9 t) to‘g‘ri edi. Yangi model: yukli holatda moment yuk tomonga, yuksiz holatda posangi tomonga; eng katta modul ular teng bo‘lganda eng kichik.",
      mat="Yangi javob 5 t Python bilan ikki usulda hisoblandi: |45 − 5m| = |5 − 5m| va ikki muvozanat massasining o‘rtachasi.",
      savol=("Minorali kranning gorizontal strelasi tayanch ustunga nisbatan ikki tomonga chiqqan. Strela massasi 1 t, uning og‘irlik markazi "
             "ustundan 5 m uzoqlikda. Shu tomonda ustundan 20 m masofaga 2 t gacha yuk osiladi; qarama-qarshi tomonda ustundan 5 m masofada "
             "posangi o‘rnatilgan. Posangi massasi qanday bo‘lsa, kran yukli va yuksiz holatlarda ustunga ta’sir etuvchi eng katta "
             "ag‘daruvchi moment eng kichik bo‘ladi?"),
      ifoda="(2*20+2*1*5)/(2*5)", birlik="t",
      xatolar=[("(2*20+1*5)/5", "faqat yukli holatni muvozanatlash — yuksiz kran posangi tomonga ag‘dariladi"),
               ("1*5/5", "faqat yuksiz holatni muvozanatlash"),
               ("2*20/2/5", "yuk momentini ikkiga bo‘lib, strela og‘irligini unutish")],
      t2="((2*20+1*5)/5 + (1*5)/5)/2",
      y=Y("Strela 1 t (og‘irlik markazi ustundan 5 m da), yuk 0 dan 2 t gacha (20 m da), posangi m (5 m da, qarama-qarshi tomonda).",
          "Posangi massasi m.",
          "Ustunga nisbatan natijaviy moment yukli va yuksiz holatda har xil yo‘nalgan bo‘lishi mumkin. Ikkala holatda ham eng katta moment iloji boricha kichik bo‘lishi uchun ular modul bo‘yicha teng va qarama-qarshi bo‘lishi kerak.",
          "Yukli: M₁ = (2·20 + 1·5 − 5m)g; yuksiz: M₂ = (1·5 − 5m)g; shart: M₁ = −M₂.",
          "45 − 5m = 5m − 5 ⇒ 10m = 50 ⇒ m = 5 t. Ikkala holatda moment 20 t·m·g ga teng (yo‘nalishlari qarama-qarshi). Tekshirish: yukli holatdagi muvozanat massasi 9 t, yuksiz holatdagi 1 t, ularning o‘rtachasi 5 t.",
          "Real kranlarda posangi aynan shunday tanlanadi: 9 t li posangi bilan yuksiz kran 40 t·m moment bilan orqaga ag‘darilishga intilardi. Chegaraviy holatlarni (yuk eng katta va nol) birga ko‘rib chiqing."),
      rasm=ch(svg(480, 250,
                  zamin(150, 250, 232), L(200, 232, 200, 60, w=6), L(130, 60, 440, 60, w=5, rang=U1), R(125, 64, 30, 30, fill=U2, rang=U2),
                  T(140, 112, "m = ?", fs=14), nuqta(260, 60), T(260, 50, "1 t", fs=13), L(440, 60, 440, 140), yuk(440, 140, 40, 28, "2 t"),
                  olcham(200, 30, 440, 30, "20 m", d=(0, -6)), olcham(140, 30, 200, 30, "5 m", d=(0, -6)),
                  olcham(200, 90, 260, 90, "5 m", d=(0, 18)), nuqtali(140, 30, 140, 64), nuqtali(440, 30, 440, 60))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Uzunligi 2 m bo‘lgan bir jinsli to‘sin ikki tayanchda yotibdi: biri to‘sinning chap uchida, ikkinchisi chap uchidan 1,5 m "
         "uzoqlikda. To‘sin ustidagi kichik yuk chap uchdan o‘ng uchgacha asta surildi. Grafikda o‘ng tayanch reaksiya kuchining yukning "
         "chap uchdan masofasi x ga bog‘liqligi berilgan. To‘sin massasini toping. g = 10 m/s²."),
        "fzi_031", ["K4", "K6", "K8"], daraja=5, ifoda="200*1.5/(10*1)", birlik="kg",
        xatolar=[("200/10", "x = 0 dagi reaksiyani to‘sin og‘irligiga teng deb olish"),
                 ("2*200/10", "tayanchlarni to‘sin uchlarida deb, Mg/2 = R(0) olish"),
                 ("(400-200)/2*1.5/10", "grafik qiyaligidan yuk massasini topib, uni to‘sin massasi deb olish")],
        t2="(400*1.5-(400-200)/2*1.5*2)/10", integ="Grafik tahlil + momentlar qoidasi",
        sabab="Bo‘limda grafik/jadval tahliliga (K4) tayangan birorta ham savol yo‘q edi.",
        y=Y("To‘sin L = 2 m, tayanchlar x = 0 va x = 1,5 m da; grafik: R(0) = 200 N, R(2) = 400 N, bog‘liqlik chiziqli; g = 10 m/s².",
            "To‘sin massasi M.",
            "Har bir x da to‘sin muvozanatda. Chap tayanchga nisbatan momentlar R ni to‘sin og‘irligi va yuk og‘irligi bilan bog‘laydi; grafikning boshlang‘ich qiymati to‘sinni, qiyaligi yukni tavsiflaydi.",
            "R·d = Mg·(L/2) + mg·x, d = 1,5 m ⇒ R(x) = Mg·L/(2d) + (mg/d)·x.",
            "x = 0: 200·1,5 = M·10·1 ⇒ M = 30 kg. Qiyalik (400 − 200)/2 = 100 N/m = mg/1,5 ⇒ m = 15 kg. Tekshirish: x = 2 m da R = (300 + 150·2)/1,5 = 400 N ✓; chap reaksiya 450 − R ≥ 50 N > 0 — to‘sin ag‘darilmaydi.",
            "Chiziqli grafikda kesma (x = 0 dagi qiymat) va qiyalik ikki xil fizik ma’noga ega — ularni ajrating. Yelkalar tayanchdan o‘lchanadi, to‘sin uchidan emas."),
        rasm={"tur": "grafik", "x": "x, m", "y": "R, N", "x_min": 0, "x_max": 2, "y_min": 0, "y_max": 450, "qadam_x": 0.5,
              "qadam_y": 50, "chiziqlar": [{"nuqtalar": [[0, 200], [2, 400]], "nom": "R"}]})

B.yangi(("O‘quvchi lineykaning massasini aniqlash uchun uni qalam ustida muvozanatladi: yuksiz lineyka 49 sm belgisida muvozanatda turdi. "
         "So‘ng lineykaning 0 belgisiga 50 g li tosh qo‘yildi va muvozanat nuqtasi 20 sm belgisiga ko‘chdi. Lineyka massasini toping."),
        "fzi_031", ["K5", "K3", "K8"], daraja=4, ifoda="50*20/(49-20)", birlik="g",
        xatolar=[("50*20/(50-20)", "og‘irlik markazini lineyka o‘rtasida (50 sm) deb olish — birinchi o‘lchovni e’tiborsiz qoldirish"),
                 ("50*20/49", "lineyka og‘irligi yelkasini tayanchdan emas, lineyka uchidan o‘lchash"),
                 ("50*(49-20)/20", "momentlar tenglamasida yelkalarni almashtirish")],
        t2="50/((49-20)/20)", integ="Laboratoriya ishi: richag yordamida massani aniqlash; og‘irlik markazi (fzi_030)",
        sabab="Eksperimental kompetensiya (K5) bo‘limda deyarli yo‘q edi; lineyka va qalam — oddiy maktab tajribasi.",
        y=Y("Yuksiz lineyka 49 sm belgisida muvozanatlashadi; 0 belgisida m = 50 g tosh bilan — 20 sm belgisida.",
            "Lineyka massasi M.",
            "Birinchi tajriba lineykaning og‘irlik markazini beradi (49 sm — lineyka to‘liq bir jinsli emas). Ikkinchi tajribada lineyka richag: tayanch 20 sm da, tosh bir tomonda, lineyka og‘irligi ikkinchi tomonda.",
            "m·g·(20 − 0) = M·g·(49 − 20).",
            "M = 50·20/29 ≈ 34,5 g.",
            "Tajribada og‘irlik markazini taxmin qilmasdan o‘lchash muhim: 1 sm lik farq natijani taxminan 3,5 % ga o‘zgartiradi. Yelkalar har doim tayanch nuqtasidan o‘lchanadi."),
        rasm=ch(svg(460, 220,
                    R(40, 110, 400, 18, fill=FON, rang=U1), *[L(40 + 40 * i, 110, 40 + 40 * i, 118, w=1.2) for i in range(11)],
                    prizma(120, 128), zamin(90, 150, 148), R(40, 82, 40, 28, fill=U2, rang=U2), T(60, 101, "50 g", fs=12),
                    T(40, 148, "0", fs=13), T(120, 172, "20 sm", fs=13), nuqta(236, 119, None, rang=U2),
                    A(236, 70, 236, 104, rang=U2), T(236, 62, "49 sm", fs=13),
                    T(230, 205, "yuksiz lineyka 49 sm belgisida muvozanatda", fs=13))))

B.yangi(("O‘yinchoq radiusi 10 sm bo‘lgan bir jinsli yarim shar va unga yassi sirti bilan yopishtirilgan, xuddi shu materialdan yasalgan "
         "radiusi 10 sm li silindrdan iborat; yarim shar pastda. Yarim shar og‘irlik markazi uning yassi sirti markazidan 3R/8 masofada. "
         "Silindr balandligi ko‘pi bilan qancha bo‘lsa, o‘yinchoq stol ustida tik holatda turg‘un muvozanatda bo‘ladi?"),
        "fzi_030", ["K3", "K7", "K8"], daraja=5, ifoda="10/sqrt(2)", birlik="sm",
        xatolar=[("10*sqrt(2/3)", "yarim shar og‘irlik markazini markazdan R/2 masofada deb olish"),
                 ("2*3*10/8", "massalarni hisobga olmay, og‘irlik markazlari masofalarini tenglash: h/2 = 3R/8"),
                 ("10", "yarim shar hajmini butun shar hajmi (4/3)πR³ deb olish")],
        t2="sqrt(2*(2/3)*(3/8))*10", integ="Og‘irlik markazi + muvozanat turlari (fzi_031)",
        sabab="Muvozanat turlari (turg‘un/noturg‘un) va og‘irlik markazi balandligining roli asl to‘plamda tekshirilmagan.",
        y=Y("Yarim shar va silindr radiusi R = 10 sm, material bir xil; yarim shar og‘irlik markazi yassi sirtdan 3R/8 da; silindr balandligi h.",
            "Turg‘un muvozanat uchun eng katta h.",
            "Yarim shar stolga qaysi nuqtasi bilan tegmasin, tayanch reaksiyasi shar markazi O dan o‘tadi. O‘yinchoq og‘ganda og‘irlik kuchi O ga nisbatan uni qaytaruvchi moment hosil qilishi uchun umumiy og‘irlik markazi O dan pastda bo‘lishi kerak.",
            "m_ys·(3R/8) ≥ m_s·(h/2); m_ys ∝ (2/3)πR³, m_s ∝ πR²h.",
            "(2/3)R³·(3R/8) ≥ R²h·(h/2) ⇒ R²/4 ≥ h²/2 ⇒ h ≤ R/√2 ≈ 7,07 sm.",
            "Turg‘unlik mezoni — og‘irlik markazining tayanch sirti egrilik markaziga nisbatan holati. Chegaraviy holatda (h = R/√2) muvozanat befarq: og‘irlik markazi aynan O da."),
        rasm=ch(svg(400, 250,
                    P("M120 150 A80 80 0 0 0 280 150 Z", fill=FON, rang=U1), R(120, 90, 160, 60, fill="#fff", rang=U1),
                    zamin(60, 340, 230), nuqta(200, 150, "O", (-14, 18)), L(200, 150, 280, 150, w=1.2, dash="5 4"), T(244, 168, "R", fs=14),
                    olcham(300, 90, 300, 150, "h = ?", d=(30, 4)), T(200, 125, "silindr", fs=13), T(200, 196, "yarim shar", fs=13))))

B.yoz()
