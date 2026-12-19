# -*- coding: utf-8 -*-
"""13-bo‘lim. ELEKTROMAGNIT TEBRANISHLAR VA TO‘LQINLAR — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(13)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------------ rangli uslub (TEST_SPEC, 15.11)
QIZ = "#D64545"; KOK = "#1F6FD1"; YASH = "#1E9E5A"; TOK = "#D99B1F"; BIN = "#7A4DD8"; FER = "#0E8C8C"
NUR = "#E8590C"; ICH = "#E8ECF8"; SUYUQ = "#CFE6FA"; KUL = "#8A8FB0"


def Ar(x1, y1, x2, y2, rang=KOK, w=2.2, matn=None, dx=0, dy=-8, anc="middle", fs=15, dash=None):
    """Rangli strelka (uchi poligon — marker rangiga bog‘liq emas)."""
    a = math.atan2(y2 - y1, x2 - x1); u = 11
    bx, by = x2 - u * math.cos(a), y2 - u * math.sin(a)
    px, py = 4.5 * math.sin(a), -4.5 * math.cos(a)
    s = L(x1, y1, bx, by, rang=rang, w=w, dash=dash) + PG([(x2, y2), (bx + px, by + py), (bx - px, by - py)], rang=rang, w=1, fill=rang)
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang, fs=fs)
    return s


def gal(x1, y1, x2, y2, nom=None, d=(0, -18), n=4, uz=48, tomon=1, fs=15):
    """G‘altak (yarim aylanalar); tomon=-1 — teskari tomonga bo‘rtgan."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    r = uz / n / 2; sw = 1 if tomon > 0 else 0
    if y1 == y2:
        dd = f"M{mx - uz / 2:g} {my:g} " + " ".join(f"a{r:g} {r:g} 0 0 {sw} {2 * r:g} 0" for _ in range(n))
        s = L(x1, y1, mx - uz / 2, y1) + L(mx + uz / 2, y1, x2, y2) + P(dd)
    else:
        dd = f"M{mx:g} {my - uz / 2:g} " + " ".join(f"a{r:g} {r:g} 0 0 {sw} 0 {2 * r:g}" for _ in range(n))
        s = L(x1, y1, x1, my - uz / 2) + L(x1, my + uz / 2, x2, y2) + P(dd)
    if nom:
        s += T(mx + d[0], my + d[1] + 5, nom, fs=fs)
    return s


def ozg(x1, y1, x2, y2, nom=None, d=(0, -24), r=15, fs=15):
    """O‘zgaruvchan tok manbai (doira ichida «~»)."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:
        s = L(x1, y1, mx - r, y1) + L(mx + r, y1, x2, y2)
    else:
        s = L(x1, y1, x1, my - r) + L(x1, my + r, x2, y2)
    s += C(mx, my, r) + P(f"M{mx - 9:g} {my:g} Q{mx - 4.5:g} {my - 9:g} {mx:g} {my:g} T{mx + 9:g} {my:g}")
    if nom:
        s += T(mx + d[0], my + d[1] + 5, nom, fs=fs)
    return s


def diod(x1, y, x2, nom=None, ong=True):
    """Diod (gorizontal): uchburchak tok o‘tadigan yo‘nalishni ko‘rsatadi."""
    mx = (x1 + x2) / 2; k = 1 if ong else -1
    s = L(x1, y, x2, y) + PG([(mx - 9 * k, y - 10), (mx - 9 * k, y + 10), (mx + 9 * k, y)], fill=S, w=1.5)
    s += L(mx + 9 * k, y - 10, mx + 9 * k, y + 10, w=2.5)
    if nom:
        s += T(mx, y - 18, nom, fs=14)
    return s


def okond(x1, y1, x2, y2, nom=None, d=(0, -20)):
    """O‘zgaruvchan sig‘imli kondensator."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return kondensator(x1, y1, x2, y2, nom, d) + Ar(mx - 20, my + 20, mx + 20, my - 20, rang=S, w=1.4)


def ampv(x, y, harf, r=14):
    return C(x, y, r) + T(x, y + 5, harf, b=True)


def antenna(x, y):
    return L(x, y, x, y - 40) + PL([(x - 13, y - 62), (x, y - 40), (x + 13, y - 62)]) + L(x, y - 40, x, y - 62)


def yer(x, y):
    return L(x, y, x, y + 8) + L(x - 12, y + 8, x + 12, y + 8) + L(x - 7, y + 13, x + 7, y + 13) + L(x - 3, y + 18, x + 3, y + 18)


def transformator(x, y, h=110, n1="N₁", n2="N₂"):
    """Transformator: ikki chulg‘am va o‘zak (x — o‘zak o‘rtasi, y — yuqori)."""
    s = L(x - 5, y, x - 5, y + h, w=2.5) + L(x + 5, y, x + 5, y + h, w=2.5)
    s += gal(x - 22, y + h / 2 - 34, x - 22, y + h / 2 + 34, n=5, uz=60, tomon=-1)
    s += gal(x + 22, y + h / 2 - 34, x + 22, y + h / 2 + 34, n=5, uz=60, tomon=1)
    s += T(x - 50, y + h / 2 + 5, n1, anc="end", fs=14) + T(x + 50, y + h / 2 + 5, n2, anc="start", fs=14)
    return s


def chiz(w, h, *q):
    return ch(svg(w, h, *q))


# ================================================================== 1 — murakkablashtirildi
B.asl(1, "murakkablashtirildi", 4, "fzi_113", ["K1", "K6", "K8"], asl_daraja=1,
      integ="Tomson formulasi + kondensator sig‘imi (dielektrik) + g‘altak induktivligi (o‘ramlar soni)",
      sabab="Asl savol bitta formulaga son qo‘yishdan iborat (1-daraja). Endi L va C bir vaqtda o‘zgaradi: o‘quvchi L ∝ N², C ∝ ε bog‘lanishlarini birlashtirib, ta’sirlar o‘zaro kompensatsiyalanishini ko‘rishi kerak.",
      fizik="Asl kalit to‘g‘ri edi (1,59 kHz). Yangi model: L ∝ N² (uzunlik o‘zgarmaydi), C ∝ ε; LC ko‘paytma o‘zgarmaydi.",
      mat="Yangi javob 1,59 kHz Python bilan ikki usulda hisoblandi; adashtiruvchilar 3,18; 0,796; 1,13 kHz.",
      savol=("Tebranish konturi induktivligi 10 mH bo‘lgan g‘altak va sig‘imi 1 μF bo‘lgan havo kondensatoridan iborat. "
             "Kondensator qoplamalari orasi dielektrik singdiruvchanligi 4 bo‘lgan dielektrik bilan to‘ldirildi, g‘altak esa "
             "uzunligi va ko‘ndalang kesimi saqlangan holda o‘ramlari soni 2 marta kamroq g‘altakka almashtirildi. "
             "Konturning yangi xususiy tebranishlar chastotasini toping."),
      ifoda="1/(2*pi*sqrt(10e-3/4*1e-6*4))/1000", birlik="kHz",
      xatolar=[("1/(2*pi*sqrt(10e-3/4*1e-6))/1000", "faqat induktivlik o‘zgarishini hisobga olib, dielektrikni unutish"),
               ("1/(2*pi*sqrt(10e-3*1e-6*4))/1000", "faqat sig‘im o‘zgarishini hisobga olib, g‘altakni unutish"),
               ("1/(2*pi*sqrt(10e-3/2*1e-6*4))/1000", "induktivlikni o‘ramlar soniga chiziqli bog‘liq (L ∝ N) deb olish")],
      t2="1/(2*pi*sqrt(1e-8))/1000",
      y=Y("L₀ = 10 mH, C₀ = 1 μF; dielektrik ε = 4; o‘ramlar soni N/2, g‘altak uzunligi va kesimi o‘zgarmagan.",
          "Konturning yangi xususiy chastotasi ν.",
          "Ideal tebranish konturi; xususiy chastota Tomson formulasidan topiladi. Yassi kondensator sig‘imi dielektrik singdiruvchanlikka, solenoid induktivligi o‘ramlar soni kvadratiga proporsional.",
          "ν = 1/(2π√(LC)); C = εε₀S/d ⇒ C ∝ ε; L = μ₀N²S/l ⇒ L ∝ N².",
          "C = 4C₀ = 4 μF; L = L₀/2² = 2,5 mH. LC = 2,5·10⁻³·4·10⁻⁶ = 10⁻⁸ s² = L₀C₀. Demak ν = 1/(2π·10⁻⁴) ≈ 1 590 Hz ≈ 1,59 kHz — chastota o‘zgarmaydi.",
          "Tomson formulasida faqat LC ko‘paytma qatnashadi: L va C ning qarama-qarshi o‘zgarishlari bir-birini yo‘qotishi mumkin. Har bir kattalikning qurilma parametrlariga bog‘liqligini (C ∝ ε, L ∝ N²) aniq yozib oling."),
      rasm=chiz(440, 230,
                L(140, 50, 320, 50), L(140, 190, 320, 190),
                kondensator(140, 50, 140, 190, "C = 1 μF", d=(-62, 0)), T(78, 145, "ε = 4", fs=14, rang=FER),
                gal(320, 50, 320, 190, "L = 10 mH", d=(62, 0)), T(382, 145, "N → N/2", fs=14, rang=QIZ),
                T(230, 215, "Ideal tebranish konturi", fs=14)))

# ================================================================== 2 — murakkablashtirildi
B.asl(2, "murakkablashtirildi", 4, "fzi_122", ["K1", "K6", "K7"], asl_daraja=3,
      integ="Tomson formulasi (fzi_113) + kondensatorlarni ulash (elektrostatika)",
      sabab="Asl savol (parallel ulashda qo‘shimcha sig‘im) ikki qadamli. Endi qo‘shimcha kondensator avval parallel ulanish natijasidan topiladi, so‘ng ketma-ket ulanganda yangi to‘lqin uzunligi hisoblanadi — ikki ulanish turini va λ ∝ √C ni birlashtiradi.",
      fizik="Asl kalit to‘g‘ri edi (300 pF). Yangi model: C₂ = 300 pF; ketma-ket ulanganda C = C₁C₂/(C₁ + C₂) = 75 pF; λ ∝ √C.",
      mat="Yangi javob 260 m Python bilan hisoblandi; ikkinchi usul — λ = 300·√(3/4).",
      savol=("Radiopriyomnik konturi 300 m to‘lqin uzunligiga sozlangan, konturdagi kondensator sig‘imi C₁ = 100 pF. "
             "Unga C₂ kondensator parallel ulanganda kontur 600 m to‘lqinga sozlandi. Agar C₂ kondensator C₁ ga "
             "ketma-ket ulansa, kontur qanday to‘lqin uzunligiga sozlanadi?"),
      ifoda="300*sqrt((100*300/(100+300))/100)", birlik="m", r=3,
      xatolar=[("300*(100*300/(100+300))/100", "to‘lqin uzunligini sig‘imga to‘g‘ri proporsional (λ ∝ C) deb olish"),
               ("300*sqrt(100/(100*300/(100+300)))", "sig‘imlar nisbatini teskari olish — ketma-ket ulashda sig‘im kamayadi, λ ham kamayishi kerak"),
               ("600", "ketma-ket ulashda ham sig‘imlar qo‘shiladi deb, parallel ulash natijasini takrorlash")],
      t2="300*sqrt(3)/2",
      y=Y("λ₁ = 300 m, C₁ = 100 pF; C₁ ∥ C₂ da λ₂ = 600 m; so‘ng C₁ va C₂ ketma-ket.",
          "Ketma-ket ulashdagi to‘lqin uzunligi λ₃.",
          "Priyomnik kontur xususiy chastotasi to‘lqin chastotasiga teng bo‘lganda (rezonans) sozlangan bo‘ladi; g‘altak o‘zgarmaydi.",
          "λ = 2πc√(LC) ⇒ λ ∝ √C; parallel: C = C₁ + C₂; ketma-ket: C = C₁C₂/(C₁ + C₂).",
          "λ ikki marta oshgani uchun C₁ + C₂ = 4C₁ = 400 pF ⇒ C₂ = 300 pF. Ketma-ket: C = 100·300/400 = 75 pF. λ₃ = 300·√(75/100) = 300·0,866 ≈ 260 m.",
          "Ketma-ket ulangan kondensatorlar sig‘imi eng kichigidan ham kichik — shuning uchun λ₃ < 300 m bo‘lishi kerak. Javobni shu chegaraviy mulohaza bilan tekshiring."),
      rasm=chiz(460, 240,
                antenna(70, 70), L(70, 70, 70, 60), L(70, 70, 150, 70), yer(70, 190), L(70, 190, 150, 190),
                kondensator(150, 70, 150, 190, "C₁ = 100 pF", d=(-2, -78)), L(150, 70, 250, 70),
                kondensator(250, 70, 370, 70, "C₂", d=(0, -22)), L(150, 190, 370, 190),
                gal(370, 70, 370, 190, "L", d=(26, 0)), T(260, 228, "C₁ va C₂ ketma-ket", fs=14)))

# ================================================================== 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 5, "fzi_114", ["K1", "K3", "K6", "K8"], asl_daraja=2,
      integ="Energiyaning saqlanishi (fzi_114) + zaryad va tok garmonik bog‘lanishi (fzi_112)",
      sabab="Asl savol energiya saqlanishidan I_max ni topish (2-daraja). Endi chorak davrdagi o‘rtacha tok so‘raladi: o‘quvchi oqib o‘tgan zaryadni, chorak davrni va natijani I_max bilan solishtirishi kerak.",
      fizik="Asl kalit to‘g‘ri edi (0,2 A). Yangi model: chorak davrda g‘altakdan q₀ = CU₀ zaryad o‘tadi; ⟨i⟩ = q₀/(T/4) = 2I_max/π.",
      mat="Yangi javob 0,127 A ikki usulda: q₀/(T/4) va 2I_max/π.",
      savol=("Sig‘imi 2 μF bo‘lgan kondensator 100 V gacha zaryadlanib, kalit yordamida induktivligi 0,5 H bo‘lgan g‘altakka "
             "ulandi. Kalit ulangan paytdan tok kuchi birinchi marta eng katta qiymatga erishguncha o‘tgan vaqt ichida "
             "g‘altakdan o‘tgan tokning o‘rtacha qiymatini toping. Konturda qarshilik yo‘q."),
      ifoda="2e-6*100/(pi/2*sqrt(0.5*2e-6))", birlik="A",
      xatolar=[("100*sqrt(2e-6/0.5)", "o‘rtacha tok o‘rniga tokning eng katta qiymatini olish"),
               ("100*sqrt(2e-6/0.5)/sqrt(2)", "o‘rtacha qiymatni ta’sir etuvchi qiymat (I_max/√2) bilan adashtirish"),
               ("100*sqrt(2e-6/0.5)/2", "tok chiziqli o‘sadi deb, 0 va I_max ning arifmetik o‘rtachasini olish")],
      t2="2/pi*100*sqrt(2e-6/0.5)",
      y=Y("C = 2 μF, U₀ = 100 V, L = 0,5 H, R = 0.",
          "Kalit ulangandan tok birinchi marta eng katta bo‘lguncha o‘rtacha tok ⟨i⟩.",
          "Ideal LC konturda zaryad q = q₀cos ωt qonuni bo‘yicha o‘zgaradi. Tok eng katta bo‘lganda kondensator to‘liq zaryadsizlangan bo‘ladi — bu T/4 dan keyin sodir bo‘ladi.",
          "q₀ = CU₀; T = 2π√(LC); ⟨i⟩ = Δq/Δt = q₀/(T/4); tekshirish uchun I_max = U₀√(C/L).",
          "q₀ = 2·10⁻⁶·100 = 2·10⁻⁴ C. √(LC) = √(10⁻⁶) = 10⁻³ s, T/4 = (π/2)·10⁻³ ≈ 1,571·10⁻³ s. ⟨i⟩ = 2·10⁻⁴/1,571·10⁻³ ≈ 0,127 A. Tekshirish: I_max = 100·√(4·10⁻⁶) = 0,2 A, ⟨i⟩ = 2I_max/π ≈ 0,127 A.",
          "Garmonik tebranishda chorak davrdagi o‘rtacha qiymat amplitudaning 2/π ≈ 0,64 qismiga teng; ta’sir etuvchi qiymat (0,71) bilan adashtirmang — ular turli ma’noga ega."),
      rasm=chiz(440, 230,
                L(130, 60, 200, 60), kalit_g(200, 60, 250, ochiq=True, nom="K"), L(250, 60, 320, 60), L(130, 190, 320, 190),
                kondensator(130, 60, 130, 190, "C = 2 μF", d=(-62, 0)), T(108, 113, "+", fs=16, rang=QIZ), T(108, 143, "−", fs=16, rang=KOK),
                T(68, 165, "U₀ = 100 V", fs=14), gal(320, 60, 320, 190, "L = 0,5 H", d=(62, 0))))

# ================================================================== 4 — murakkablashtirildi
B.asl(4, "murakkablashtirildi", 5, "fzi_114", ["K1", "K3", "K6", "K7"], asl_daraja=3,
      integ="Konturda energiya (fzi_114) + zaryadning garmonik qonuni (fzi_112) + Tomson formulasi (fzi_113)",
      sabab="Asl savol (W_e = 3W_m dagi zaryad) uch qadamli, 3-daraja. Endi shu holat yuz beradigan birinchi payt so‘raladi: energiya ulushi → zaryad ulushi → faza → vaqt zanjiri tuziladi.",
      fizik="Asl kalit to‘g‘ri edi (17,3 μC). Yangi model: q = q_m cos ωt, W_e/W = cos²ωt = 3/4 ⇒ ωt = π/6 ⇒ t = T/12.",
      mat="Yangi javob 82,8 μs: T = 2π√(LC) ≈ 993 μs, t = T/12.",
      savol=("Ideal tebranish konturida g‘altak induktivligi 25 mH, kondensator sig‘imi 1 μF. t = 0 paytda kondensator zaryadi "
             "eng katta. Kondensator elektr maydon energiyasi g‘altak magnit maydon energiyasidan 3 marta katta bo‘ladigan "
             "birinchi paytni toping."),
      ifoda="2*pi*sqrt(25e-3*1e-6)/12*1e6", birlik="μs",
      xatolar=[("2*pi*sqrt(25e-3*1e-6)/8*1e6", "energiyalar teng bo‘lgan paytni (T/8) olish"),
               ("2*pi*sqrt(25e-3*1e-6)/6*1e6", "nisbatni teskari olish: magnit energiya elektr energiyadan 3 marta katta bo‘lgan payt"),
               ("2*pi*sqrt(25e-3*1e-6)/24*1e6", "energiya tebranishlari davri T/2 ekanini zaryad davri o‘rniga qo‘yib, vaqtni yana ikkiga bo‘lish")],
      t2="acos(sqrt(3)/2)*sqrt(25e-9)*1e6",
      y=Y("L = 25 mH, C = 1 μF; t = 0 da q = q_m; shart W_e = 3W_m.",
          "Shu shart birinchi marta bajariladigan payt t.",
          "Ideal konturda to‘liq energiya saqlanadi: W = W_e + W_m. Zaryad q = q_m cos ωt qonuni bo‘yicha o‘zgaradi.",
          "W_e = q²/(2C), W = q_m²/(2C); W_e = 3W_m ⇒ W_e = 3W/4; ω = 1/√(LC), T = 2π√(LC).",
          "cos²ωt = 3/4 ⇒ cos ωt = √3/2 ⇒ ωt = π/6 ⇒ t = T/12. T = 2π√(25·10⁻³·10⁻⁶) = 2π·1,58·10⁻⁴ ≈ 993 μs; t ≈ 993/12 ≈ 82,8 μs. Tekshirish: t = (π/6)/ω = 0,5236·1,58·10⁻⁴ ≈ 82,8 μs.",
          "Energiya ulushidan avval zaryad (yoki tok) ulushiga o‘ting, keyin fazaga: W_e/W = cos²φ. Energiyalar T/2 davr bilan tebranadi, zaryad esa T davr bilan — bu ikki davrni aralashtirmang."),
      rasm=chiz(440, 230,
                L(140, 50, 320, 50), L(140, 190, 320, 190),
                kondensator(140, 50, 140, 190, "C = 1 μF", d=(-62, 0)), T(80, 150, "q(0) = q_m", fs=14),
                gal(320, 50, 320, 190, "L = 25 mH", d=(64, 0)),
                T(230, 120, "W_e = 3W_m ?", fs=15, rang=KOK)))

# ================================================================== 5 — murakkablashtirildi (diod)
B.asl(5, "murakkablashtirildi", 4, "fzi_112", ["K1", "K3", "K7"], asl_daraja=2,
      integ="Konturda zaryad va tok (fzi_112) + diodning bir tomonlama o‘tkazuvchanligi (fzi_099)",
      sabab="Asl savol (zaryad nolgacha kamayish vaqti T/4) ikki qadamli. Konturga diod qo‘shildi: o‘quvchi tok yo‘nalishi o‘zgarmaguncha jarayon davom etishini va tok yarim davrdan keyin to‘xtashini modellashtirishi kerak. Asl variantlar saqlandi, kalit C ga o‘tdi.",
      fizik="Diod tokni faqat bir yo‘nalishda o‘tkazadi. t = 0 dan T/2 gacha tok bir yo‘nalishda oqadi va T/2 da nolga tushadi; shu paytda kondensator teskari ishorada to‘liq zaryadlangan, keyin diod yopiladi.",
      mat=f"{TO}: T/2 = π√(LC) ≈ 199 μs; ikkinchi usul — T = 2π·2·10⁻⁴ ≈ 397 μs ning yarmi.",
      savol=("Ideal tebranish konturi induktivligi 1 mH bo‘lgan g‘altak va sig‘imi 4 μF bo‘lgan kondensatordan iborat; konturga "
             "ideal diod ketma-ket ulangan. Zaryadlangan kondensator kalit orqali konturga ulandi, diod hosil bo‘ladigan "
             "tokni o‘tkazadi. Kalit ulangandan qancha vaqt o‘tgach konturdagi tok butunlay to‘xtaydi?"),
      var={"A": "49,7 μs", "B": "99,3 μs", "C": "199 μs", "D": "397 μs"}, kalit="C",
      tekshiruv="pi*sqrt(1e-3*4e-6)*1e6", t2="2*pi*sqrt(4e-9)/2*1e6",
      y=Y("L = 1 mH, C = 4 μF; diod tokni faqat bir yo‘nalishda o‘tkazadi; t = 0 da kondensator zaryadlangan.",
          "Tok butunlay to‘xtaydigan payt.",
          "Diod ochiq bo‘lgan vaqtda kontur oddiy ideal LC kontur kabi ishlaydi: i = I_m sin ωt. Tok yo‘nalishini o‘zgartirmoqchi bo‘lgan paytda diod yopiladi va tebranish to‘xtaydi.",
          "T = 2π√(LC); i = I_m sin(2πt/T) ≥ 0 bo‘ladigan oraliq 0 ≤ t ≤ T/2.",
          "√(LC) = √(4·10⁻⁹) = 2·10⁻⁴ s, T = 2π·2·10⁻⁴ ≈ 397 μs. Tok T/4 da eng katta bo‘ladi va T/2 ≈ 199 μs da nolga tushadi; shu paytda kondensator teskari ishorada to‘liq qayta zaryadlangan (q = −q₀). Keyin tok teskari yo‘nalishda oqishi kerak edi, ammo diod uni o‘tkazmaydi — tok to‘xtaydi.",
          "Nochiziqli element (diod) bo‘lganda jarayonni bosqichlarga ajrating: har bir bosqichda tok yo‘nalishini kuzating. Energiya yo‘qolmaydi — u kondensatorda teskari ishorali zaryad ko‘rinishida «qamalib» qoladi."),
      xato={"A": "T/8 — energiyalar tenglashgan payt, tok hali oqmoqda",
            "B": "T/4 — kondensator zaryadsizlangan payt; bu paytda tok eng katta, to‘xtamaydi",
            "D": "diodni hisobga olmay, tok to‘liq davrdan keyin to‘xtaydi deb olish (aslida diodsiz kontur to‘xtamaydi)"},
      rasm=chiz(460, 230,
                L(140, 60, 190, 60), kalit_g(190, 60, 240, ochiq=True, nom="K"), diod(240, 60, 330, nom="diod"),
                L(140, 190, 330, 190),
                kondensator(140, 60, 140, 190, "C = 4 μF", d=(-62, 0)), T(118, 113, "+", fs=16, rang=QIZ), T(118, 143, "−", fs=16, rang=KOK),
                gal(330, 60, 330, 190, "L = 1 mH", d=(60, 0))))

# ================================================================== 6 — murakkablashtirildi
B.asl(6, "murakkablashtirildi", 4, "fzi_112", ["K1", "K3", "K6"], asl_daraja=2,
      integ="Zaryad tenglamasi (fzi_112) + konturda energiya (fzi_114) + Tomson formulasi (fzi_113)",
      sabab="Asl savol I_m = q_mω ni topish (2-daraja). Endi berilgan paytdagi magnit energiya so‘raladi: fazani hisoblash, energiya taqsimoti va (yoki) L ni Tomson formulasidan topish kerak.",
      fizik="Asl kalit to‘g‘ri edi (6,28 mA). Yangi model: W = q_m²/(2C) = 2 μJ; W_m = W sin²ωt; ωt = π/3.",
      mat="Yangi javob 1,5 μJ ikki usulda: W sin²(π/3) va Li²/2 (L = 1/(ω²C) ≈ 0,101 H).",
      savol=("Tebranish konturida kondensator zaryadi q = 2·10⁻⁶ cos(1000πt) qonun bo‘yicha o‘zgaradi (XBS da). Kondensator "
             "sig‘imi 1 μF. t = 1/3 ms paytda g‘altak magnit maydonining energiyasini toping."),
      ifoda="(2e-6)**2/(2*1e-6)*sin(pi/3)**2*1e6", birlik="μJ",
      xatolar=[("(2e-6)**2/(2*1e-6)*cos(pi/3)**2*1e6", "shu paytdagi kondensator elektr maydon energiyasini olish"),
               ("(2e-6)**2/(2*1e-6)*1e6", "konturning to‘liq energiyasi — vaqt hisobga olinmagan"),
               ("(2e-6)**2/(2*1e-6)*sin(pi/3)*1e6", "energiya tokning kvadratiga proporsional ekanini unutib, sinusni kvadratga oshirmaslik")],
      t2="(1/((1000*pi)**2*1e-6))*(2e-6*1000*pi*sin(pi/3))**2/2*1e6",
      y=Y("q = 2·10⁻⁶ cos(1000πt) C, C = 1 μF, t = 1/3 ms.",
          "Shu paytdagi magnit energiya W_m.",
          "Ideal konturda to‘liq energiya saqlanadi va elektr hamda magnit energiyalar orasida taqsimlanadi.",
          "W = q_m²/(2C); W_e = q²/(2C) = W cos²ωt; W_m = W − W_e = W sin²ωt.",
          "ωt = 1000π·(1/3)·10⁻³ = π/3. W = (2·10⁻⁶)²/(2·10⁻⁶) = 2·10⁻⁶ J = 2 μJ. W_m = 2·sin²60° = 2·0,75 = 1,5 μJ. Tekshirish: L = 1/(ω²C) ≈ 0,101 H, i = q_mω sin 60° ≈ 5,44 mA, Li²/2 ≈ 1,5 μJ.",
          "Energiya taqsimoti faqat fazaga bog‘liq: W_m/W = sin²φ. L ni topish shart emas — u faqat tekshiruv uchun."),
      rasm=chiz(440, 230,
                L(140, 50, 320, 50), L(140, 190, 320, 190),
                kondensator(140, 50, 140, 190, "C = 1 μF", d=(-62, 0)), gal(320, 50, 320, 190, "L", d=(26, 0)),
                Ar(200, 190, 260, 190, rang=TOK, matn="i", dx=0, dy=22),
                T(168, 125, "q = 2·10⁻⁶ cos(1000πt)", anc="start", fs=13), T(230, 30, "t = 1/3 ms", fs=14, rang=KOK)))

# ================================================================== 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 4, "fzi_116", ["K1", "K6", "K2"], asl_daraja=2,
      integ="O‘zgaruvchan tokda aktiv qarshilik (fzi_116) + Joul–Lens qonuni (fzi_094) + issiqlik miqdori va FIK",
      sabab="Asl savol (o‘rtacha quvvat) ikki qadamli. Endi isitgich suvni qizdirish vaqti so‘raladi: ta’sir etuvchi qiymat → quvvat → issiqlik balansi → FIK zanjiri.",
      fizik="Asl kalit to‘g‘ri edi (484 W). Yangi model: P = U_m²/(2R) ≈ 484 W; ηPt = cmΔT.",
      mat="Yangi javob 14,5 min: t = cmΔT/(ηP) = 336 000/(0,8·483,6) ≈ 868 s.",
      savol=("Qarshiligi 100 Ω bo‘lgan isitgichga u = 311 sin(100πt) qonun bo‘yicha o‘zgaruvchan kuchlanish berilgan (XBS da). "
             "Isitgich 1 kg suvni 20 °C dan 100 °C gacha isitadi; ajralgan issiqlikning 80 % i suvga beriladi. "
             "Isitish qancha vaqt davom etadi? Suvning solishtirma issiqlik sig‘imi 4200 J/(kg·K)."),
      ifoda="4200*1*80/(0.8*311**2/(2*100))/60", birlik="min",
      xatolar=[("4200*1*80/(0.8*311**2/100)/60", "quvvatni amplituda kuchlanish bo‘yicha (U_m²/R) hisoblash"),
               ("4200*1*80/(311**2/(2*100))/60", "FIK ni hisobga olmaslik"),
               ("4200*1*80*0.8/(311**2/(2*100))/60", "FIK ga bo‘lish o‘rniga ko‘paytirish")],
      t2="(4200*80)/(0.8*(311/sqrt(2))**2/100)/60",
      y=Y("R = 100 Ω, U_m = 311 V, ω = 100π rad/s; m = 1 kg, ΔT = 80 K, c = 4200 J/(kg·K), η = 0,8.",
          "Isitish vaqti t.",
          "Aktiv qarshilikda o‘zgaruvchan tok issiqlik ajratadi; o‘rtacha quvvat ta’sir etuvchi kuchlanish orqali hisoblanadi. Issiqlikning bir qismi suvga o‘tadi.",
          "U = U_m/√2; P = U²/R; ηPt = cmΔT.",
          "U = 311/√2 ≈ 220 V, P = 220²/100 ≈ 484 W. Kerakli issiqlik Q = 4200·1·80 = 336 000 J. t = Q/(ηP) = 336 000/(0,8·484) ≈ 868 s ≈ 14,5 min.",
          "Issiqlik effektini hisoblashda doim ta’sir etuvchi qiymatni oling: aynan u o‘zgarmas tokning bir xil issiqlik beruvchi ekvivalenti."),
      rasm=chiz(460, 260,
                ozg(60, 50, 60, 240), T(40, 28, "u = 311 sin(100πt)", anc="start", fs=14),
                idish(220, 110, 190, 120, suv_h=90, fill=SUYUQ),
                L(60, 50, 260, 50), L(260, 50, 260, 160), rezistor(260, 160, 360, 160), L(360, 160, 360, 70),
                L(360, 70, 440, 70), L(440, 70, 440, 240), L(60, 240, 440, 240),
                T(310, 145, "R = 100 Ω", fs=14), T(310, 210, "1 kg suv", fs=14), T(330, 35, "20 °C → 100 °C", fs=14, rang=QIZ)))

# ================================================================== 8 — tahrirlandi (adashtiruvchi)
B.asl(8, "tahrirlandi", 4, "fzi_115", ["K1", "K3", "K7"], asl_daraja=4,
      integ="O‘zgaruvchan kuchlanishning oniy qiymati + gazlarda elektr toki (fzi_102)",
      sabab="Asl D variant (16,7 ms) hech qanday tipik xatodan kelib chiqmaydi. O‘rniga ta’sir etuvchi qiymatni amplituda deb olib, faqat bitta yarim davrni hisoblash xatosi (5 ms) qo‘yildi; B (10 ms) — ta’sir etuvchi qiymatni amplituda deb olish xatosi sifatida asoslandi. Variantlar o‘sish tartibida, kalit D.",
      fizik="Model to‘g‘ri: lampa |u| ≥ 156 V bo‘lganda yonadi; U_m = 311 V, sin φ₀ = 0,5 ⇒ φ₀ = 30°.",
      mat=f"{TO}: 13,3 ms; ikkinchi usul — (1 − 2·arcsin(156/311)/π)·20 ms ≈ 13,3 ms.",
      var={"A": "5 ms", "B": "6,67 ms", "C": "10 ms", "D": "13,3 ms"}, kalit="D",
      tekshiruv="(1-2*asin(156/311)/pi)*20", t2="0.02*2/3*1000",
      y=Y("Yonish kuchlanishi U_yo = 156 V; tarmoq: U = 220 V (ta’sir etuvchi), ν = 50 Hz.",
          "Bir davrda lampaning yonib turish vaqti.",
          "Lampa kuchlanish moduli 156 V dan katta bo‘lgan barcha paytlarda yonadi — musbat va manfiy yarim davrlarda ham.",
          "u = U_m sin ωt, U_m = U√2, T = 1/ν; shart |sin ωt| ≥ U_yo/U_m.",
          "U_m = 220·1,414 ≈ 311 V; sin φ₀ = 156/311 ≈ 0,5 ⇒ φ₀ = 30°. Har yarim davrda lampa 30° dan 150° gacha, ya’ni yarim davrning 120/180 = 2/3 qismida yonadi. T = 20 ms, yonish vaqti (2/3)·20 ≈ 13,3 ms.",
          "Bunday masalalarda sinusoida chizib, chegara chizig‘i bilan kesishgan fazalarni toping; ikkala ishorali yarim davrni unutmang."),
      xato={"A": "ta’sir etuvchi qiymatni amplituda deb olib (sin φ₀ = 156/220, φ₀ ≈ 45°), yana faqat bitta yarim davrni hisoblash",
            "B": "faqat bitta (musbat) yarim davrdagi yonishni hisoblash",
            "C": "220 V ni amplituda deb olish: φ₀ ≈ 45°, yonish yarim davrning yarmida — jami T/2"},
      rasm=chiz(460, 220,
                ozg(80, 50, 80, 180, "220 V, 50 Hz", d=(-2, -90)),
                L(80, 50, 300, 50), L(80, 180, 300, 180), L(300, 50, 300, 90), L(300, 140, 300, 180),
                C(300, 115, 26, fill=ICH), L(300, 90, 300, 108, w=2.5), L(300, 122, 300, 140, w=2.5),
                C(300, 108, 3, fill=QIZ, rang=QIZ), C(300, 122, 3, fill=QIZ, rang=QIZ),
                T(340, 112, "neon lampa", anc="start", fs=14), T(340, 134, "U_yo = 156 V", anc="start", fs=14, rang=QIZ)))

# ================================================================== 9 — murakkablashtirildi
B.asl(9, "murakkablashtirildi", 4, "fzi_115", ["K1", "K3", "K6"], asl_daraja=2,
      integ="O‘zgaruvchan tok generatori + Faradey qonuni va magnit oqimi (fzi_109)",
      sabab="Asl savol E_m = NBSω formulasiga son qo‘yish (2-daraja). Endi ramka tekisligining B ga nisbatan berilgan holatidagi oniy EYuK so‘raladi: o‘quvchi magnit oqimi va EYuK fazalarini to‘g‘ri bog‘lashi kerak (tekislik bilan normal orasidagi farq — tipik tuzoq).",
      fizik="Asl kalit to‘g‘ri edi (126 V). Yangi model: Φ = BS cos θ, θ — normal va B orasidagi burchak; e = NBSω sin θ. Tekislik B bilan 30° ⇒ θ = 60°.",
      mat="Yangi javob 109 V: E_m sin 60° = 125,7·0,866; ikkinchi usul — E_m cos 30°.",
      savol=("Generator ramkasi 100 ta o‘ramdan iborat, yuzi 400 sm²; u induksiyasi 0,1 T bo‘lgan bir jinsli magnit maydonda "
             "induksiya chiziqlariga perpendikulyar o‘q atrofida sekundiga 50 marta tekis aylanadi. Ramka tekisligi induksiya "
             "chiziqlari bilan 30° burchak hosil qilgan paytdagi EYuK ning oniy qiymatini toping."),
      ifoda="100*0.1*0.04*2*pi*50*sin(radians(60))", birlik="V",
      xatolar=[("100*0.1*0.04*2*pi*50*sin(radians(30))", "30° ni normal va B orasidagi burchak deb olish (tekislik bilan normalni adashtirish)"),
               ("100*0.1*0.04*2*pi*50", "EYuK amplitudasi — ramka holati hisobga olinmagan"),
               ("100*0.1*0.04*50*sin(radians(60))", "burchak tezlik ω o‘rniga aylanish chastotasi ν ni qo‘yish")],
      t2="100*0.1*0.04*2*pi*50*cos(radians(30))",
      y=Y("N = 100, S = 400 sm² = 0,04 m², B = 0,1 T, ν = 50 ayl/s; ramka tekisligi B bilan 30° burchak hosil qilgan.",
          "Shu paytdagi oniy EYuK e.",
          "Aylanuvchi ramkadagi magnit oqimi garmonik o‘zgaradi; EYuK — oqimning vaqt bo‘yicha o‘zgarish tezligi (Faradey qonuni). Oqim normal va B orasidagi burchak θ ning kosinusiga, EYuK esa sinusiga proporsional.",
          "Φ = NBS cos θ; e = NBSω sin θ; ω = 2πν.",
          "Tekislik B bilan 30° ⇒ normal bilan B orasidagi burchak θ = 90° − 30° = 60°. E_m = 100·0,1·0,04·2π·50 ≈ 125,7 V. e = 125,7·sin 60° ≈ 108,8 ≈ 109 V.",
          "EYuK ramka tekisligi B ga parallel bo‘lganda eng katta (tomonlar chiziqlarni tik kesadi), perpendikulyar bo‘lganda nolga teng (oqim eng katta, lekin o‘zgarmaydi). Shu chegaraviy holatlar bilan javobni tekshiring."),
      rasm=chiz(460, 240,
                *[Ar(40, y, 420, y, rang=BIN, w=1.6) for y in (40, 80, 160)],
                Ar(40, 120, 150, 120, rang=BIN, w=1.6), Ar(310, 120, 420, 120, rang=BIN, w=1.6, matn="B", dx=14, dy=5, anc="start"),
                L(230 - 75 * math.cos(math.radians(30)), 120 + 75 * math.sin(math.radians(30)),
                  230 + 75 * math.cos(math.radians(30)), 120 - 75 * math.sin(math.radians(30)), w=5),
                C(230, 120, 5, fill=S), nuqtali(230, 120, 320, 120, rang=KUL),
                yoy(230, 120, 52, 0, 30, rang=TOK, nom="30°", nr=70),
                P("M200 152 A40 40 0 0 1 198 92", rang=KOK, w=1.6), PG([(198, 92), (192, 103), (204, 101)], rang=KOK, w=1, fill=KOK),
                T(170, 110, "ω", fs=15, rang=KOK), T(230, 232, "ramka (yon ko‘rinish), aylanish o‘qi chizma tekisligiga tik", fs=13),
                T(375, 190, "N = 100, S = 400 sm²", fs=13), T(375, 210, "ν = 50 ayl/s", fs=13)))

# ================================================================== 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 5, "fzi_117", ["K3", "K6", "K7", "K8"], asl_daraja=1,
      integ="Kondensatorning sig‘im qarshiligi (fzi_117) + RC zanjirda kuchlanishlarning vektor yig‘indisi (fzi_119)",
      sabab="Asl savol X_C = 1/(ωC) formulasiga son qo‘yish (1-daraja). Endi lampani tarmoqqa «so‘ndiruvchi» kondensator orqali ulash uchun sig‘im topiladi: nominal tok, kuchlanishlarning faza siljishi va sig‘im qarshiligi birlashtiriladi.",
      fizik="Asl kalit to‘g‘ri edi (318 Ω). Yangi model: lampa — aktiv qarshilik; U_C ⟂ U_R, U_C = √(U² − U_l²).",
      mat="Yangi javob 6,98 μF: I = 50/127 ≈ 0,394 A, U_C ≈ 179,6 V, X_C ≈ 456 Ω.",
      savol=("Nominal kuchlanishi 127 V, quvvati 50 W bo‘lgan cho‘g‘lanma lampa 220 V, 50 Hz li tarmoqqa ketma-ket ulangan "
             "kondensator orqali ulanib, nominal rejimda ishlashi kerak. Kondensator sig‘imi qancha bo‘lishi kerak? "
             "Lampani aktiv qarshilik deb hisoblang."),
      ifoda="1/(2*pi*50*sqrt(220**2-127**2)/(50/127))*1e6", birlik="μF",
      xatolar=[("1/(2*pi*50*(220-127)/(50/127))*1e6", "kuchlanishlarni arifmetik ayirish: U_C = 220 − 127 = 93 V (faza siljishi unutilgan)"),
               ("1/(50*sqrt(220**2-127**2)/(50/127))*1e6", "burchak tezlik ω o‘rniga chastota ν ni qo‘yish"),
               ("1/(2*pi*50*220/(50/127))*1e6", "butun tarmoq kuchlanishini kondensatorga tushadi deb olish")],
      t2="(50/127)/(2*pi*50*sqrt(220**2-127**2))*1e6",
      y=Y("Lampa: U_l = 127 V, P = 50 W; tarmoq: U = 220 V, ν = 50 Hz; lampa va kondensator ketma-ket.",
          "Kondensator sig‘imi C.",
          "Ketma-ket zanjirda tok umumiy. Lampadagi kuchlanish tok bilan bir fazada, kondensatordagi kuchlanish esa tokdan 90° orqada — ular vektor qo‘shiladi.",
          "I = P/U_l; U² = U_l² + U_C²; X_C = U_C/I = 1/(2πνC).",
          "I = 50/127 ≈ 0,394 A. U_C = √(220² − 127²) ≈ 179,6 V. X_C = 179,6/0,394 ≈ 456 Ω. C = 1/(2π·50·456) ≈ 6,98·10⁻⁶ F ≈ 6,98 μF.",
          "Kondensator o‘rtacha quvvat sarflamaydi — rezistor o‘rniga uni qo‘yish energiya tejaydi. Elementlardagi kuchlanishlar yig‘indisi (127 + 179,6) tarmoq kuchlanishidan katta bo‘lishi xato emas: ular vektor qo‘shiladi."),
      rasm=chiz(460, 230,
                ozg(80, 60, 80, 190, "220 V, 50 Hz", d=(-4, -100)),
                L(80, 60, 200, 60), kondensator(200, 60, 280, 60, "C — ?", d=(0, -22)), L(280, 60, 380, 60),
                L(380, 60, 380, 100), lampa(380, 125, r=24), L(380, 149, 380, 190), L(80, 190, 380, 190),
                T(415, 120, "127 V", anc="start", fs=14), T(415, 140, "50 W", anc="start", fs=14)))

# ================================================================== 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 4, "fzi_118", ["K1", "K6", "K8"], asl_daraja=2,
      integ="Induktiv qarshilik (fzi_118) + g‘altak magnit maydoni energiyasi (12-bo‘lim)",
      sabab="Asl savol I = U/(ωL) (2-daraja). Endi magnit maydonning eng katta energiyasi so‘raladi: ta’sir etuvchi qiymatdan amplitudaga o‘tish va energiya formulasi qo‘shiladi.",
      fizik="Asl kalit to‘g‘ri edi (1,4 A). Yangi model: I_m = U√2/(ωL); W_max = LI_m²/2.",
      mat="Yangi javob 0,981 J: I_m ≈ 1,98 A; ikkinchi usul — W = U_m²/(2ω²L).",
      savol=("Induktivligi 0,5 H bo‘lgan, aktiv qarshiligi hisobga olinmaydigan g‘altak 220 V, 50 Hz tarmoqqa ulandi. "
             "G‘altak magnit maydoni energiyasining eng katta qiymatini toping."),
      ifoda="0.5*(220*sqrt(2)/(2*pi*50*0.5))**2/2", birlik="J",
      xatolar=[("0.5*(220/(2*pi*50*0.5))**2/2", "tok amplitudasi o‘rniga ta’sir etuvchi qiymatni qo‘yish"),
               ("0.5*(220*sqrt(2)/(50*0.5))**2/2", "induktiv qarshilikda ω o‘rniga ν ni qo‘yish"),
               ("0.5*(220*sqrt(2)/(2*pi*50*0.5))**2", "energiya formulasida 1/2 ko‘paytuvchini unutish")],
      t2="(220*sqrt(2))**2/(2*(2*pi*50)**2*0.5)",
      y=Y("L = 0,5 H, U = 220 V (ta’sir etuvchi), ν = 50 Hz, R ≈ 0.",
          "Magnit maydon energiyasining eng katta qiymati W_max.",
          "G‘altakdagi tok garmonik o‘zgaradi; magnit energiya tok kvadratiga proporsional va tok amplitudasida eng katta bo‘ladi.",
          "X_L = ωL; I_m = U_m/X_L = U√2/(ωL); W_max = LI_m²/2.",
          "X_L = 314·0,5 ≈ 157 Ω; I = 220/157 ≈ 1,40 A; I_m = 1,40·1,414 ≈ 1,98 A. W_max = 0,5·1,98²/2 ≈ 0,98 J.",
          "G‘altak har chorak davrda energiyani to‘playdi va keyingi chorakda tarmoqqa qaytaradi: o‘rtacha quvvat nolga teng, ammo energiya tebranishi amplitudaviy tok bilan aniqlanadi."),
      rasm=chiz(440, 220,
                ozg(80, 50, 80, 180, "220 V, 50 Hz", d=(-4, -90)),
                L(80, 50, 300, 50), ampv(190, 50, "A"), L(80, 180, 300, 180),
                gal(300, 50, 300, 180, "L = 0,5 H", d=(64, 0)), Ar(130, 180, 180, 180, rang=TOK, matn="i", dy=22)))

# ================================================================== 12 — murakkablashtirildi
B.asl(12, "murakkablashtirildi", 4, "fzi_119", ["K1", "K3", "K6", "K8"], asl_daraja=2,
      integ="Reaktiv qarshiliklarning chastotaga bog‘liqligi (fzi_117, fzi_118) + to‘liq qarshilik (fzi_119)",
      sabab="Asl savol Z = √(R² + (X_L − X_C)²) ga son qo‘yish (2-daraja). Endi chastota o‘zgaradi: o‘quvchi X_L ∝ ν va X_C ∝ 1/ν ni bilib, yangi to‘liq qarshilikni hisoblashi kerak.",
      fizik="Asl kalit to‘g‘ri edi (2 A). Yangi model: 2ν da X_L = 160 Ω, X_C = 25 Ω, Z ≈ 140,8 Ω.",
      mat="Yangi javob 0,710 A; ikkinchi usul — Z² = 40² + 135².",
      savol=("Ketma-ket RLC zanjirda ν chastotada R = 40 Ω, X_L = 80 Ω, X_C = 50 Ω. Ta’sir etuvchi kuchlanish 100 V da "
             "o‘zgarmagan holda chastota 2 marta oshirildi. Endi zanjirdagi tok kuchining ta’sir etuvchi qiymati qancha bo‘ladi?"),
      ifoda="100/sqrt(40**2+(160-25)**2)", birlik="A",
      xatolar=[("100/sqrt(40**2+(160-100)**2)", "sig‘im qarshiligi ham chastotaga to‘g‘ri proporsional deb olish"),
               ("100/(40+160-25)", "qarshiliklarni arifmetik qo‘shish — faza siljishi unutilgan"),
               ("100/sqrt(40**2+(80-50)**2)", "reaktiv qarshiliklar chastotaga bog‘liq emas deb, eski tokni qoldirish")],
      t2="100/sqrt(1600+18225)",
      y=Y("R = 40 Ω, X_L = 80 Ω, X_C = 50 Ω (ν da); U = 100 V; yangi chastota 2ν.",
          "Yangi tok I'.",
          "Aktiv qarshilik chastotaga bog‘liq emas, induktiv qarshilik chastotaga to‘g‘ri, sig‘im qarshiligi esa teskari proporsional.",
          "X_L = 2πνL, X_C = 1/(2πνC), Z = √(R² + (X_L − X_C)²), I = U/Z.",
          "2ν da X_L' = 160 Ω, X_C' = 25 Ω. Z' = √(40² + 135²) = √19 825 ≈ 140,8 Ω. I' = 100/140,8 ≈ 0,710 A (avval 2 A edi).",
          "Zanjir allaqachon induktiv xarakterda (X_L > X_C) edi — chastota oshirilsa rezonansdan uzoqlashadi va tok kamayadi. Bu sifat xulosa javob yo‘nalishini oldindan tekshirishga imkon beradi."),
      rasm=chiz(460, 220,
                ozg(60, 60, 60, 180, "U = 100 V", d=(-2, -84)), L(60, 60, 110, 60),
                rezistor(110, 60, 200, 60, "R = 40 Ω", d=(0, -20)), gal(200, 60, 300, 60, "X_L = 80 Ω", d=(0, -22)),
                kondensator(300, 60, 400, 60, "X_C = 50 Ω", d=(0, -24)), L(400, 60, 400, 180),
                L(60, 180, 400, 180), ampv(230, 180, "A"), T(320, 210, "ν → 2ν", fs=14, rang=QIZ)))

# ================================================================== 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 4, "fzi_119", ["K3", "K6", "K7"], asl_daraja=1,
      integ="Kuchlanishlar rezonansi (fzi_054) + kondensatorlarni parallel ulash",
      sabab="Asl savol rezonans chastotasini Tomson formulasidan topish (1-daraja). Endi berilgan tarmoq chastotasida rezonans hosil qilish uchun qo‘shimcha kondensator tanlanadi — teskari masala va ulash usuli birlashtiriladi.",
      fizik="Asl kalit to‘g‘ri edi (159 Hz). Yangi model: 50 Hz da rezonans uchun C = 1/(ω²L) ≈ 101,3 μF; parallel ulashda C_x = C − 10 μF.",
      mat="Yangi javob 91,3 μF ikki usulda hisoblandi.",
      savol=("Induktivligi 0,1 H bo‘lgan g‘altak va sig‘imi 10 μF bo‘lgan kondensator ketma-ket ulanib, 50 Hz chastotali "
             "o‘zgaruvchan kuchlanishga ulangan. Zanjirda kuchlanishlar rezonansi kuzatilishi uchun kondensatorga qanday "
             "sig‘imli qo‘shimcha kondensatorni parallel ulash kerak?"),
      ifoda="1/((2*pi*50)**2*0.1)*1e6-10", birlik="μF",
      xatolar=[("1/((2*pi*50)**2*0.1)*1e6", "rezonans uchun kerak bo‘lgan umumiy sig‘imni qo‘shimcha kondensator sig‘imi deb olish"),
               ("10*(1/(2*pi*sqrt(0.1*10e-6)))/50-10", "sig‘imni chastotaga teskari proporsional (C ∝ 1/ν) deb olish — kvadrat unutilgan"),
               ("1/(50**2*0.1)*1e6-10", "ω o‘rniga ν ni qo‘yish")],
      t2="(1/(0.1*(100*pi)**2) - 10e-6)*1e6",
      y=Y("L = 0,1 H, C = 10 μF, ν = 50 Hz; qo‘shimcha C_x parallel ulanadi.",
          "Rezonans uchun kerakli C_x.",
          "Ketma-ket LC zanjirda rezonans X_L = X_C bo‘lganda kuzatiladi. Xususiy chastota 159 Hz > 50 Hz, demak sig‘imni oshirish kerak — buning uchun kondensator parallel ulanadi.",
          "ω²LC_um = 1 ⇒ C_um = 1/(ω²L); parallel: C_um = C + C_x.",
          "ω = 2π·50 ≈ 314,2 rad/s. C_um = 1/(314,2²·0,1) ≈ 1,013·10⁻⁴ F = 101,3 μF. C_x = 101,3 − 10 ≈ 91,3 μF.",
          "Avval sig‘imni oshirish yoki kamaytirish kerakligini aniqlang: ν < ν₀ bo‘lsa C (yoki L) oshirilishi kerak. Ketma-ket ulash sig‘imni kamaytiradi va bu holda yordam bermaydi."),
      rasm=chiz(460, 230,
                ozg(60, 60, 60, 190, "50 Hz", d=(-2, -86)), L(60, 60, 120, 60),
                gal(120, 60, 220, 60, "L = 0,1 H", d=(0, -22)), L(220, 60, 260, 60), kondensator(260, 60, 340, 60, "C = 10 μF", d=(0, -24)),
                L(340, 60, 400, 60), L(400, 60, 400, 190), L(60, 190, 400, 190),
                L(260, 60, 260, 120, dash="5 4"), L(340, 60, 340, 120, dash="5 4"),
                L(260, 120, 295, 120, dash="5 4"), L(305, 120, 340, 120, dash="5 4"),
                L(295, 106, 295, 134, rang=QIZ), L(305, 106, 305, 134, rang=QIZ), T(300, 156, "C_x — ?", fs=14, rang=QIZ)))

# ================================================================== 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 4, "fzi_119", ["K1", "K6", "K7"], asl_daraja=3,
      integ="RLC zanjirda quvvat va quvvat koeffitsiyenti (fzi_119, fzi_116)",
      sabab="Asl savol Z → I → P zanjiri (3-daraja). Endi qo‘shimcha kondensator bilan quvvat koeffitsiyenti oshirilganda yangi quvvat so‘raladi: P = U²cos²φ/R munosabatini mustaqil keltirib chiqarish kerak.",
      fizik="Asl kalit to‘g‘ri edi (290 W). Yangi model: R o‘zgarmaydi; cos φ = R/Z ⇒ Z = 75 Ω; P = I²R = U²R/Z².",
      mat="Yangi javob 516 W; ikkinchi usul — I = 220/75 ≈ 2,93 A, P = UI cos φ.",
      savol=("Ketma-ket zanjirda aktiv qarshilik 60 Ω, induktiv qarshilik sig‘im qarshiligidan 80 Ω ga katta; zanjirga 220 V "
             "ta’sir etuvchi kuchlanish berilgan. Zanjirga ketma-ket yana bitta kondensator ulanib, quvvat koeffitsiyenti "
             "cos φ = 0,8 ga yetkazildi. Endi zanjirda ajraladigan o‘rtacha quvvatni toping."),
      ifoda="220**2*0.8**2/60", birlik="W",
      xatolar=[("(220/sqrt(60**2+80**2))*220*0.8", "yangi cos φ ni eski tokka ko‘paytirish: tok ham o‘zgarishini unutish"),
               ("220**2*0.8/60", "P = U²cos φ/R — cos φ ning ikkinchi marta (tok orqali) kirishini unutish"),
               ("(220/sqrt(60**2+80**2))**2*60", "kondensator quvvatga ta’sir qilmaydi deb, eski quvvatni qoldirish")],
      t2="(220/(60/0.8))*220*0.8",
      y=Y("R = 60 Ω, X_L − X_C = 80 Ω, U = 220 V; qo‘shimcha kondensatordan keyin cos φ = 0,8.",
          "Yangi o‘rtacha quvvat P.",
          "O‘rtacha quvvat faqat aktiv qarshilikda ajraladi. Qo‘shimcha kondensator reaktiv qarshiliklar farqini kamaytiradi, to‘liq qarshilik kamayadi, tok va quvvat ortadi.",
          "cos φ = R/Z; I = U/Z; P = I²R = UI cos φ = U²cos²φ/R.",
          "Z = 60/0,8 = 75 Ω; I = 220/75 ≈ 2,93 A; P = 2,93²·60 ≈ 516 W. Tekshirish: P = 220·2,93·0,8 ≈ 516 W. Avval (cos φ = 0,6) quvvat 290 W edi.",
          "Quvvat koeffitsiyentini oshirish — elektr tarmoqlarida reaktiv qarshilikni kondensator bilan kompensatsiyalashning fizik asosi. cos φ quvvatga ikki marta kiradi: tok orqali va UI cos φ ko‘paytuvchi orqali."),
      rasm=chiz(480, 220,
                ozg(60, 60, 60, 180, "220 V", d=(-2, -84)), L(60, 60, 90, 60),
                rezistor(90, 60, 170, 60, "R = 60 Ω", d=(0, -20)), gal(170, 60, 260, 60, "L", d=(0, -22)),
                kondensator(260, 60, 330, 60, "C", d=(0, -24)), L(330, 60, 360, 60), kondensator(360, 60, 430, 60, "C_q (qo‘shimcha)", d=(0, -24)),
                L(430, 60, 430, 180), L(60, 180, 430, 180), T(245, 150, "X_L − X_C = 80 Ω", fs=14)))

# ================================================================== 15 — tahrirlandi (adashtiruvchi)
B.asl(15, "tahrirlandi", 4, "fzi_119", ["K1", "K6", "K8"], asl_daraja=4,
      integ="Kuchlanishlar rezonansi (fzi_054) + induktiv qarshilik (fzi_118)",
      sabab="Asl B variant (10 V) tipik xatodan kelib chiqmaydi; o‘rniga X_L ni ω o‘rniga ν bilan hisoblash xatosi (31,8 V) qo‘yildi.",
      fizik="Model to‘g‘ri: rezonansda Z = R, U_L = IX_L = U·X_L/R (sifatlilik Q = 10).",
      mat=f"{TO}: 200 V; ikkinchi usul — U_L = U·√(L/C)/R = 20·100/10.",
      var={"A": "0 V", "B": "20 V", "C": "31,8 V", "D": "200 V"}, kalit="D", t2="20*sqrt(0.1/10e-6)/10",
      y=Y("R = 10 Ω, L = 0,1 H, C = 10 μF; rezonans chastotasida U = 20 V.",
          "G‘altakdagi kuchlanish U_L.",
          "Rezonansda X_L = X_C, reaktiv kuchlanishlar o‘zaro kompensatsiyalanadi, zanjir qarshiligi R ga teng va tok eng katta bo‘ladi.",
          "ω₀ = 1/√(LC); I = U/R; U_L = Iω₀L.",
          "ω₀ = 1/√(10⁻⁶) = 1000 rad/s; X_L = 1000·0,1 = 100 Ω; I = 20/10 = 2 A; U_L = 2·100 = 200 V.",
          "Rezonansda element kuchlanishi manba kuchlanishidan Q = √(L/C)/R marta katta bo‘lishi mumkin — bu kuchlanishlar rezonansi; amalda kondensator teshilishiga olib kelishi mumkin."),
      xato={"A": "U_L va U_C yig‘indisi nolga tengligini g‘altakning o‘z kuchlanishi bilan adashtirish",
            "B": "rezonansda butun kuchlanish g‘altakka tushadi deb olish",
            "C": "X_L ni ω₀ o‘rniga ν₀ ≈ 159 Hz bilan hisoblash: 2·0,1·159"},
      rasm=chiz(460, 230,
                ozg(60, 80, 60, 200, "20 V", d=(-2, -84)), L(60, 80, 100, 80),
                rezistor(100, 80, 190, 80, "R = 10 Ω", d=(0, 30)), gal(190, 80, 290, 80, "L = 0,1 H", d=(0, 32)),
                kondensator(290, 80, 390, 80, "C = 10 μF", d=(0, 34)), L(390, 80, 390, 200), L(60, 200, 390, 200),
                L(200, 80, 200, 30), L(280, 80, 280, 30), L(200, 30, 226, 30), L(254, 30, 280, 30), ampv(240, 30, "V"),
                tugun(200, 80), tugun(280, 80), T(225, 185, "rezonans", fs=14, rang=KOK)))

# ================================================================== 16 — saqlandi
B.asl(16, "saqlandi", 4, "fzi_120", ["K1", "K3", "K6"], asl_daraja=4, t2="(220/22)*4.8/(4.8+0.2)",
      integ="Transformator + to‘liq zanjir uchun Om qonuni (fzi_096)",
      fizik="Model to‘g‘ri: ikkilamchi chulg‘am ichki qarshilikli manba kabi.",
      mat=f"{TO}: 9,6 V; ikkinchi usul — U = E₂ − I·r = 10 − 2·0,2.",
      y=Y("N₁ = 1100, N₂ = 50, U₁ = 220 V; ikkilamchi chulg‘am qarshiligi r = 0,2 Ω, yuklama R = 4,8 Ω.",
          "Yuklamadagi kuchlanish U.",
          "Ikkilamchi chulg‘am EYuK manbai vazifasini bajaradi; uning qarshiligi ichki qarshilik kabi ishlaydi (birlamchi chulg‘am ideal deb olinadi).",
          "E₂ = U₁N₂/N₁; I = E₂/(R + r); U = IR.",
          "E₂ = 220·50/1100 = 10 V; I = 10/5 = 2 A; U = 2·4,8 = 9,6 V.",
          "Transformatsiya koeffitsiyenti EYuK ni beradi; yuklama ostidagi kuchlanish har doim undan kichik — farq chulg‘am qarshiligidagi kuchlanish tushuvi."),
      xato={"A": "chulg‘am qarshiligidagi kuchlanish tushuvini (I·r) olish",
            "C": "salt yurish EYuK sini yuklamadagi kuchlanish deb olish",
            "D": "transformatsiya nisbatini teskari olish (220·1100/50 ning 0,96 qismi)"},
      rasm=chiz(460, 220,
                ozg(50, 50, 50, 170, "220 V", d=(-2, -78)), L(50, 50, 188, 50), L(50, 170, 188, 170),
                L(188, 50, 188, 76), L(188, 144, 188, 170),
                transformator(210, 40, 140, n1="1100", n2="50"),
                L(232, 50, 232, 76), L(232, 144, 232, 170), L(232, 50, 330, 50), L(232, 170, 400, 170),
                rezistor(330, 50, 400, 50, "r = 0,2 Ω", d=(0, -20)), rezistor(400, 50, 400, 170, "R = 4,8 Ω", d=(-4, 72))))

# ================================================================== 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 5, "fzi_120", ["K3", "K6", "K7", "K8"], asl_daraja=1,
      integ="Transformator (fzi_120) + to‘liq zanjir uchun Om qonuni (fzi_096) + FIK (fzi_041)",
      sabab="Asl savol η = U₂I₂/(U₁I₁) ga son qo‘yish (1-daraja). Endi ikkilamchi tok va foydali quvvat transformatsiya koeffitsiyenti, chulg‘am qarshiligi va yuklama orqali topiladi; noto‘g‘ri modellar 100 % dan katta FIK berishi orqali fizik mantiq tekshiriladi.",
      fizik="Asl kalit to‘g‘ri edi (81,8 %). Yangi model: E₂ = U₁/k, I₂ = E₂/(r + R), P_foyd = I₂²R; η = P_foyd/(U₁I₁).",
      mat="Yangi javob 78,2 %: E₂ ≈ 14,67 V, I₂ ≈ 29,3 A, P ≈ 344 W, P₁ = 440 W.",
      savol=("Transformatorning birlamchi chulg‘amiga 220 V kuchlanish berilgan, undan 2 A tok o‘tmoqda. Ikkilamchi chulg‘am "
             "o‘ramlari soni birlamchinikidan 15 marta kam, uning qarshiligi 0,1 Ω; ikkilamchi chulg‘amga 0,4 Ω li yuklama "
             "ulangan. Ikkilamchi chulg‘am EYuK i transformatsiya koeffitsiyenti bilan aniqlanadi deb hisoblab, transformatorning FIK ini toping."),
      ifoda="(220/15/0.5)**2*0.4/(220*2)*100", birlik="%",
      xatolar=[("(220/15)*(220/15/0.5)/(220*2)*100", "ikkilamchi chulg‘am qizishini ham foydali quvvat deb olish (E₂I₂)"),
               ("(220/15/0.4)**2*0.4/(220*2)*100", "chulg‘am qarshiligini unutish — natija 100 % dan katta, ya’ni mumkin emas"),
               ("(220/15)/220*100", "FIK ni kuchlanishlar nisbati deb olish")],
      t2="(220/15)**2*0.4/0.5**2/440*100",
      y=Y("U₁ = 220 V, I₁ = 2 A; N₁/N₂ = 15; ikkilamchi chulg‘am r = 0,1 Ω, yuklama R = 0,4 Ω.",
          "Transformator FIK i η.",
          "Ikkilamchi chulg‘am EYuK manbai (ichki qarshiligi r) sifatida yuklamani ta’minlaydi. Foydali quvvat — yuklamada ajralgan quvvat, sarflangan quvvat — tarmoqdan olingan quvvat.",
          "E₂ = U₁N₂/N₁; I₂ = E₂/(R + r); P_foyd = I₂²R; P₁ = U₁I₁; η = P_foyd/P₁.",
          "E₂ = 220/15 ≈ 14,67 V; I₂ = 14,67/0,5 ≈ 29,3 A; P_foyd = 29,3²·0,4 ≈ 344 W; P₁ = 440 W; η = 344/440 ≈ 78,2 %. Yo‘qotishlar: chulg‘amda I₂²r ≈ 86 W va o‘zakda ≈ 10 W.",
          "FIK hech qachon 100 % dan oshmaydi — bu natijani tekshirishning eng tez usuli. Yo‘qotishlarni manbalari bo‘yicha (chulg‘am, o‘zak) ajratib ko‘rish modelni tekshirishga yordam beradi."),
      rasm=chiz(480, 220,
                ozg(50, 50, 50, 170, "220 V", d=(-2, -78)), L(50, 50, 188, 50), ampv(120, 50, "A"), L(50, 170, 188, 170),
                T(120, 88, "2 A", fs=14, rang=TOK), L(188, 50, 188, 76), L(188, 144, 188, 170),
                transformator(210, 40, 140, n1="N₁", n2="N₂ = N₁/15"),
                L(232, 50, 232, 76), L(232, 144, 232, 170), L(232, 50, 340, 50), L(232, 170, 420, 170),
                rezistor(340, 50, 420, 50, "r = 0,1 Ω", d=(0, -20)), rezistor(420, 50, 420, 170, "R = 0,4 Ω", d=(-4, 72))))

# ================================================================== 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 4, "fzi_120", ["K3", "K6", "K8"], asl_daraja=1,
      integ="Transformator (fzi_120) + Joul–Lens qonuni (fzi_094): elektr energiyasini uzatish",
      sabab="Asl savol ideal transformatorda I₁ = I₂U₂/U₁ (1-daraja). Endi kuchaytiruvchi transformator orqali liniyaga uzatishda yo‘qotish quvvati so‘raladi: o‘quvchi liniyadan qaysi tok o‘tishini aniqlab, yo‘qotishni to‘g‘ri formula bilan hisoblashi kerak.",
      fizik="Asl kalit to‘g‘ri edi (25 A). Yangi model: I₂ = I₁U₁/U₂ = 10 A; ΔP = I₂²R_l.",
      mat="Yangi javob 2 kW; ikkinchi usul — ΔP = (P/U₂)²R, P = 110 kW.",
      savol=("Elektr stansiyasidagi ideal kuchaytiruvchi transformator 220 V kuchlanishni 11 kV ga oshiradi; birlamchi "
             "chulg‘amdagi tok 500 A. Ikkilamchi chulg‘amdan energiya umumiy qarshiligi 20 Ω bo‘lgan liniya orqali "
             "iste’molchiga uzatiladi. Liniyada issiqlikka aylanadigan quvvatni toping."),
      ifoda="(500*220/11000)**2*20/1000", birlik="kW",
      xatolar=[("500**2*20/1000", "liniyadan birlamchi chulg‘am toki o‘tadi deb olish"),
               ("11000**2/20/1000", "ΔP = U²/R formulasiga liniyaning boshidagi to‘liq kuchlanishni qo‘yish"),
               ("(500*220/11000)*20*500/1000", "liniyadagi kuchlanish tushuvini birlamchi tokka ko‘paytirish")],
      t2="(220*500/11000)**2*20/1e3",
      y=Y("U₁ = 220 V, U₂ = 11 kV, I₁ = 500 A; liniya qarshiligi R_l = 20 Ω; transformator ideal.",
          "Liniyadagi issiqlik yo‘qotish quvvati ΔP.",
          "Ideal transformatorda quvvat saqlanadi; liniyadan ikkilamchi chulg‘am toki o‘tadi. Liniyada issiqlik Joul–Lens qonuni bo‘yicha ajraladi.",
          "U₁I₁ = U₂I₂; ΔP = I₂²R_l.",
          "P = 220·500 = 110 kW; I₂ = 110 000/11 000 = 10 A; ΔP = 10²·20 = 2 000 W = 2 kW (uzatilayotgan quvvatning ≈ 1,8 % i).",
          "U²/R formulasi faqat R ga tushgan kuchlanish uchun to‘g‘ri; liniyaga tushgan kuchlanish (ΔU = I₂R_l = 200 V) tarmoq kuchlanishidan ancha kichik. Kuchlanishni k marta oshirish yo‘qotishni k² marta kamaytiradi."),
      rasm=chiz(480, 220,
                ozg(50, 50, 50, 170, "220 V", d=(-2, -78)), L(50, 50, 128, 50), L(50, 170, 128, 170),
                T(92, 150, "500 A", fs=13, rang=TOK), L(128, 50, 128, 76), L(128, 144, 128, 170),
                transformator(150, 40, 140, n1="", n2=""), T(150, 205, "220 V → 11 kV", fs=13),
                L(172, 50, 172, 76), L(172, 144, 172, 170),
                rezistor(172, 50, 330, 50, "liniya", d=(0, -20)), rezistor(172, 170, 330, 170, None),
                T(250, 115, "R_l = 20 Ω (jami)", fs=14), L(330, 50, 420, 50), L(330, 170, 420, 170),
                R(385, 80, 82, 60, fill=ICH), L(420, 50, 420, 80), L(420, 140, 420, 170), T(426, 115, "iste’molchi", fs=12)))

# ================================================================== 19 — murakkablashtirildi (radiolokator)
B.asl(19, "murakkablashtirildi", 4, "fzi_122", ["K1", "K3", "K8"], asl_daraja=2,
      integ="Radiolokatsiya: impulslar takrorlanishi va davomiyligi; EM to‘lqinlar tezligi (fzi_121)",
      sabab="Asl savol (eng katta masofa c/(2f)) ikki qadamli. Endi impuls davomiyligi ham berilgan: o‘quvchi «ko‘r zona» (eng kichik masofa) va eng katta masofani alohida modellashtirib, ishlash oralig‘ini aniqlashi kerak.",
      fizik="Asl kalit to‘g‘ri edi (150 km). Yangi model: R_min = cτ/2 (aks signal impuls tugamasdan qaytsa qabul qilinmaydi), R_max = c/(2f).",
      mat="Yangi javob 300 m – 75 km: cτ/2 = 3·10⁸·2·10⁻⁶/2, c/(2f) = 3·10⁸/4000.",
      savol=("Radiolokator sekundiga 2000 ta impuls yuboradi, har bir impulsning davomiyligi 2 μs. Lokator bitta antenna bilan "
             "ishlaydi: impuls yuborilayotgan vaqtda u qabul qila olmaydi, aks signal esa keyingi impuls yuborilguncha qaytishi "
             "kerak. Lokator aniqlay oladigan nishonlar masofalari oralig‘ini toping. c = 3·10⁸ m/s."),
      var={"A": "600 m – 150 km", "B": "300 m – 75 km", "C": "300 m – 150 km", "D": "600 m – 75 km"}, kalit="B",
      tekshiruv="3e8/(2*2000)/1000", t2="3e8*(1/2000)/2/1e3",
      y=Y("Impulslar takrorlanish chastotasi f = 2000 1/s, impuls davomiyligi τ = 2 μs, c = 3·10⁸ m/s.",
          "Aniqlanadigan masofalar oralig‘i R_min … R_max.",
          "Radioimpuls nishongacha borib qaytadi (2R yo‘l). Aks signal impuls yuborilib bo‘lgach qaytishi va keyingi impulsdan oldin kelishi kerak.",
          "2R_min = cτ; 2R_max = c·T_imp, T_imp = 1/f.",
          "R_min = 3·10⁸·2·10⁻⁶/2 = 300 m. T_imp = 1/2000 = 5·10⁻⁴ s; R_max = 3·10⁸·5·10⁻⁴/2 = 75 000 m = 75 km.",
          "Ikkala chegarada ham «borib-qaytish» omili 2 bir xil qatnashadi. Impulsni qisqartirish ko‘r zonani kamaytiradi, takrorlanish chastotasini kamaytirish esa uzoqlikni oshiradi."),
      xato={"A": "ikkala chegarada borib-qaytishni unutish (cτ va c/f)",
            "C": "eng katta masofada borib-qaytishni unutish",
            "D": "eng kichik masofada borib-qaytishni unutish"},
      rasm=chiz(480, 210,
                zamin(20, 200, 180), L(70, 180, 70, 130, w=3), P("M40 95 Q60 140 105 140", w=3, fill=ICH), L(72, 128, 100, 100, w=1.5),
                T(70, 205, "lokator", fs=13),
                *[P(f"M{x} 95 q4 -8 8 0 t8 0 t8 0", rang=NUR, w=2) for x in (130, 180)],
                Ar(230, 92, 340, 72, rang=NUR, w=1.6, matn="impulslar", dx=-50, dy=-14),
                PG([(370, 60), (420, 52), (440, 58), (420, 64)], fill=ICH), L(398, 56, 390, 40), L(398, 60, 392, 74),
                T(410, 90, "nishon", fs=13), T(300, 150, "f = 2000 impuls/s", fs=14), T(300, 172, "τ = 2 μs", fs=14)))

# ================================================================== 20 — murakkablashtirildi
B.asl(20, "murakkablashtirildi", 4, "fzi_113", ["K1", "K3", "K6"], asl_daraja=2,
      integ="Priyomnik konturi (fzi_122) + Tomson formulasi (fzi_113) + diapazon tahlili",
      sabab="Asl savol λ = 2πc√(LC) ga son qo‘yish (2-daraja). Endi o‘zgaruvchan kondensatorli priyomnikning chastotalar diapazoni kengligi so‘raladi: chastotaning sig‘imga √ bog‘lanishini ikki chegarada qo‘llash kerak.",
      fizik="Asl kalit to‘g‘ri edi (18,8 m). Yangi model: ν ∝ 1/√C; C 9 marta o‘zgarganda ν 3 marta o‘zgaradi.",
      mat="Yangi javob 10,6 MHz: ν_max ≈ 15,92 MHz, ν_min ≈ 5,31 MHz.",
      savol=("Priyomnik konturidagi g‘altak induktivligi 2 μH, o‘zgaruvchan kondensator sig‘imi 50 pF dan 450 pF gacha "
             "o‘zgaradi. Priyomnik qabul qila oladigan eng katta va eng kichik chastotalar ayirmasini toping."),
      ifoda="(1/(2*pi*sqrt(2e-6*50e-12))-1/(2*pi*sqrt(2e-6*450e-12)))/1e6", birlik="MHz",
      xatolar=[("(1/(2*pi*sqrt(2e-6*50e-12)))*(1-1/9)/1e6", "chastotani sig‘imga teskari proporsional (ν ∝ 1/C) deb olish"),
               ("(1/sqrt(2e-6*50e-12)-1/sqrt(2e-6*450e-12))/1e6", "chastota ν o‘rniga siklik chastota ω ni hisoblash (2π unutilgan)"),
               ("1/(2*pi*sqrt(2e-6*(450e-12-50e-12)))/1e6", "chastotalar ayirmasi o‘rniga sig‘imlar ayirmasidan chastota hisoblash")],
      t2="1/(2*pi*sqrt(1e-16))*(1-1/3)/1e6",
      y=Y("L = 2 μH, C_min = 50 pF, C_max = 450 pF.",
          "ν_max − ν_min.",
          "Priyomnik kontur xususiy chastotasiga teng chastotali to‘lqinni qabul qiladi (rezonans). Eng katta chastota eng kichik sig‘imga mos.",
          "ν = 1/(2π√(LC)); C_max/C_min = 9 ⇒ ν_max/ν_min = 3.",
          "√(LC_min) = √(2·10⁻⁶·5·10⁻¹¹) = 10⁻⁸ s; ν_max = 1/(2π·10⁻⁸) ≈ 15,92 MHz. ν_min = ν_max/3 ≈ 5,31 MHz. Ayirma ≈ 10,6 MHz (to‘lqin uzunliklari 18,8 m dan 56,5 m gacha).",
          "Sig‘im nisbati 9 bo‘lsa chastota nisbati 3: √ bog‘lanish diapazon kengligini cheklaydi. Shuning uchun priyomniklarda diapazonlar g‘altaklarni almashtirish bilan o‘zgartiriladi."),
      rasm=chiz(440, 230,
                antenna(80, 70), L(80, 70, 80, 60), L(80, 70, 200, 70), L(80, 70, 80, 120), yer(80, 190), L(80, 190, 200, 190),
                gal(200, 70, 200, 190, "L = 2 μH", d=(-56, 0), tomon=-1), L(200, 70, 330, 70), L(200, 190, 330, 190),
                okond(330, 70, 330, 190, "50…450 pF", d=(66, 0)), tugun(200, 70), tugun(200, 190)))

# ================================================================== 21 — murakkablashtirildi
B.asl(21, "murakkablashtirildi", 4, "fzi_121", ["K1", "K3", "K6"], asl_daraja=2,
      integ="EM to‘lqinning muhitdagi tezligi + to‘lqin fazasi (mexanik to‘lqinlar, 7-bo‘lim)",
      sabab="Asl savol λ = c/(ν√ε) (2-daraja). Endi suvda bir-biridan berilgan masofadagi nuqtalar tebranishlari fazalari farqi so‘raladi: chastota saqlanishi, muhitdagi λ va faza tushunchasi birlashtiriladi.",
      fizik="Asl kalit to‘g‘ri edi (11,1 sm). Yangi model: Δφ = 2πd/λ_suv, λ_suv = c/(ν√ε) ≈ 0,111 m.",
      mat="Yangi javob 5,65 rad; ikkinchi usul — Δφ = 2πν√ε·d/c.",
      savol=("Chastotasi 300 MHz bo‘lgan elektromagnit to‘lqin havodan suvga o‘tdi; shu chastotada suvning dielektrik "
             "singdiruvchanligi 81, magnit singdiruvchanligi 1. Suvda to‘lqin tarqalish yo‘nalishi bo‘ylab bir-biridan 10 sm "
             "uzoqlikda yotgan ikki nuqtadagi elektr maydon tebranishlari fazalari farqini toping."),
      ifoda="2*pi*0.1/(3e8/300e6/sqrt(81))", birlik="rad",
      xatolar=[("2*pi*0.1/(3e8/300e6)", "vakuumdagi to‘lqin uzunligini olish — muhit ta’siri unutilgan"),
               ("2*pi*0.1/(3e8/300e6/81)", "tezlikni √ε ga emas, ε ga bo‘lish"),
               ("pi*0.1/(3e8/300e6/sqrt(81))", "faza farqini π·d/λ deb olish (2π o‘rniga π)")],
      t2="2*pi*300e6*9*0.1/3e8",
      y=Y("ν = 300 MHz, ε = 81, μ = 1, d = 10 sm = 0,1 m.",
          "Fazalar farqi Δφ.",
          "To‘lqin muhitga o‘tganda chastota o‘zgarmaydi, tezlik esa n = √(εμ) marta kamayadi; to‘lqin uzunligi ham shuncha kamayadi. Tarqalish yo‘nalishida bir to‘lqin uzunligi masofa 2π fazaga mos.",
          "v = c/√(εμ); λ = v/ν; Δφ = 2πd/λ.",
          "v = 3·10⁸/9 ≈ 3,33·10⁷ m/s; λ = 3,33·10⁷/3·10⁸ ≈ 0,111 m. Δφ = 2π·0,1/0,111 ≈ 5,65 rad (≈ 0,9·2π).",
          "Muhit chegarasida chastota saqlanadi, chunki chegara nuqtasidagi tebranishlar ikkala tomonda bir xil; o‘zgaradigan — tezlik va to‘lqin uzunligi."),
      rasm=chiz(460, 230,
                suv(230, 30, 210, 192, fill=SUYUQ), L(230, 30, 230, 222, w=2), T(130, 25, "havo", fs=14), T(335, 25, "suv (ε = 81)", fs=14),
                P("M30 115 " + " ".join(f"L{30 + i * 2} {115 - 30 * math.sin(2 * math.pi * i * 2 / 100):.1f}" for i in range(1, 101)), rang=NUR, w=2),
                P("M230 115 " + " ".join(f"L{230 + i * 2} {115 - 30 * math.sin(2 * math.pi * i * 2 / 155):.1f}" for i in range(1, 101)), rang=NUR, w=2),
                Ar(60, 180, 140, 180, rang=NUR, matn="ν = 300 MHz", dx=0, dy=-10),
                nuqta(270, 115, "1", (-12, -6), rang=S), nuqta(410, 115, "2", (12, -6), rang=S), nuqtali(270, 115, 270, 170), nuqtali(410, 115, 410, 170), olcham(270, 170, 410, 170, "10 sm", d=(0, 18)), T(335, 212, "masshtabsiz", fs=12, rang=KUL)))

# ================================================================== 22 — saqlandi (grafik)
B.asl(22, "saqlandi", 4, "fzi_112", ["K4", "K1", "K2"], asl_daraja=4, t2="2*pi*4e-6/2e-3*1000",
      integ="q(t) grafigi + konturda energiya (fzi_114)",
      fizik="Grafik va javob mos: q_m = 4 μC, T = 2 ms (grafikda 2 ta to‘liq davr 4 ms ichida).",
      mat=f"{TO}: 12,6 mA; ikkinchi usul — q(t) ning eng katta qiyaligi grafikda nol kesishishlarda.",
      y=Y("q(t) grafigi: amplituda q_m = 4 μC, davr T = 2 ms.",
          "Tok kuchining eng katta qiymati I_m.",
          "Tok — zaryadning vaqt bo‘yicha o‘zgarish tezligi; garmonik tebranishda I_m = q_mω.",
          "ω = 2π/T; I_m = q_mω.",
          "ω = 2π/(2·10⁻³) ≈ 3142 rad/s; I_m = 4·10⁻⁶·3142 ≈ 1,26·10⁻² A = 12,6 mA.",
          "Tok eng katta bo‘lgan paytlarda q(t) grafigi vaqt o‘qini eng tik kesib o‘tadi; zaryad eng katta bo‘lganda esa tok nolga teng."),
      xato={"A": "zaryad amplitudasini davrga bo‘lish — 2π ko‘paytuvchi unutilgan",
            "B": "grafikdan davrni ikki baravar katta (4 ms) o‘qish",
            "C": "zaryadning cho‘qqidan cho‘qqigacha qiymatini (8 μC) amplituda deb olish"})

# ================================================================== 23 — murakkablashtirildi (yangi grafik)
_ucb = [[t, round((t % 20) / 5 * 2 if (t % 20) <= 5 else (2 - ((t % 20) - 5) / 5 * 2 if (t % 20) <= 15 else -2 + ((t % 20) - 15) / 5 * 2), 3)]
        for t in range(0, 41)]
B.asl(23, "murakkablashtirildi", 5, "fzi_116", ["K4", "K1", "K7", "K8"], asl_daraja=2,
      integ="Ta’sir etuvchi qiymat ta’rifi + Joul–Lens qonuni (fzi_094) + grafik tahlil",
      sabab="Asl savol sinusoidal tok uchun I = I_m/√2 ni qo‘llash (2-daraja). Tok shakli uchburchak (arra) shaklga almashtirildi: o‘quvchi ta’sir etuvchi qiymatning ta’rifidan (i² ning o‘rtachasi) foydalanishi va sinusoidal formulani mexanik qo‘llamasligi kerak.",
      fizik="Asl kalit sinusoidal tok uchun to‘g‘ri edi (100 W). Yangi model: chiziqli o‘zgaruvchi tokda ⟨i²⟩ = I_m²/3.",
      mat="Yangi javob 66,7 W: ⟨i²⟩ = 4/3 A²; ikkinchi usul — sonli integrallash (Python).",
      savol=("50 Ω li rezistordan o‘tayotgan tok kuchining vaqtga bog‘liqlik grafigi berilgan: tok bo‘laklarda chiziqli "
             "o‘zgaradi. Rezistorda ajraladigan o‘rtacha quvvatni toping."),
      ifoda="2**2/3*50", birlik="W",
      xatolar=[("2**2/2*50", "sinusoidal tok formulasini (I = I_m/√2) uchburchak shaklli tokka qo‘llash"),
               ("2**2*50", "amplituda tokni qo‘yish — eng katta oniy quvvat"),
               ("(2/2)**2*50", "ta’sir etuvchi qiymat o‘rniga tok modulining o‘rtacha qiymatini (I_m/2) olish")],
      t2="(2/sqrt(3))**2*50",
      y=Y("Grafik: tok 0 dan 2 A gacha chiziqli o‘sadi, so‘ng −2 A gacha chiziqli kamayadi va hokazo (davr 20 ms); R = 50 Ω.",
          "O‘rtacha quvvat P.",
          "O‘rtacha quvvat P = ⟨i²⟩R; ta’sir etuvchi qiymat — issiqlik ta’siri bo‘yicha ekvivalent o‘zgarmas tok: I² = ⟨i²⟩. U tok shakliga bog‘liq.",
          "Chiziqli bo‘lakda i = I_m·s (s 0 dan 1 gacha) ⇒ ⟨i²⟩ = I_m²⟨s²⟩ = I_m²/3; P = I_m²R/3.",
          "Har bir chorak davrda |i| 0 va 2 A orasida chiziqli o‘zgaradi, shuning uchun butun davr bo‘yicha ⟨i²⟩ = 2²/3 ≈ 1,33 A². P = 1,33·50 ≈ 66,7 W. Ta’sir etuvchi tok I = 2/√3 ≈ 1,15 A.",
          "I = I_m/√2 faqat sinusoidal tok uchun to‘g‘ri. Uchburchak tok uchun I_m/√3, to‘g‘ri burchakli (meandr) tok uchun I_m — shakl qancha «to‘la» bo‘lsa, ta’sir etuvchi qiymat amplitudaga shuncha yaqin."),
      rasm={"tur": "grafik", "x": "t, ms", "y": "i, A", "x_min": 0, "x_max": 40, "y_min": -3, "y_max": 3, "qadam_x": 5,
            "qadam_y": 1, "chiziqlar": [{"nuqtalar": _ucb}]})

# ================================================================== 24 — saqlandi
B.asl(24, "saqlandi", 4, "fzi_118", ["K5", "K3", "K6"], asl_daraja=4, t2="sqrt(5**2-3**2)/(100*pi)*1000",
      integ="O‘zgarmas va o‘zgaruvchan tok zanjirlari; g‘altak parametrlarini tajribada aniqlash",
      fizik="Model to‘g‘ri: o‘zgarmas tokda faqat R, o‘zgaruvchan tokda Z = √(R² + X_L²).",
      mat=f"{TO}: 12,7 mH; ikkinchi usul — X_L = √(Z² − R²) = 4 Ω.",
      y=Y("O‘zgarmas: U = 12 V, I = 4 A; o‘zgaruvchan: U = 12 V, ν = 50 Hz, I = 2,4 A.",
          "G‘altak induktivligi L.",
          "Real g‘altak — ketma-ket ulangan aktiv qarshilik va induktivlik. O‘zgarmas tokda induktiv qarshilik yo‘q.",
          "R = U/I₀; Z = U/I; X_L = √(Z² − R²); L = X_L/(2πν).",
          "R = 12/4 = 3 Ω; Z = 12/2,4 = 5 Ω; X_L = √(25 − 9) = 4 Ω; L = 4/314 ≈ 12,7 mH.",
          "Ikki xil tokda o‘lchash — g‘altakning R va L ini ajratib aniqlashning oddiy laboratoriya usuli."),
      xato={"A": "aktiv qarshilikni (3 Ω) induktiv qarshilik deb olish",
            "B": "to‘liq qarshilikni (5 Ω) induktiv qarshilik deb olish — aktiv qarshilik unutilgan",
            "C": "X_L = ωL da ω o‘rniga ν ni qo‘yish: 4/50"},
      rasm=chiz(480, 210,
                manba(40, 60, 40, 160, "12 V", d=(34, -2)), L(40, 60, 190, 60), ampv(100, 60, "A"), L(40, 160, 190, 160),
                rezistor(190, 60, 190, 110, None), gal(190, 110, 190, 160, None, uz=40),
                T(205, 90, "R", anc="start", fs=14), T(205, 140, "L", anc="start", fs=14), T(120, 195, "4 A", fs=14, rang=TOK),
                ozg(270, 60, 270, 160, "~12 V, 50 Hz", d=(-2, -70)), L(270, 60, 420, 60), ampv(330, 60, "A"), L(270, 160, 420, 160),
                rezistor(420, 60, 420, 110, None), gal(420, 110, 420, 160, None, uz=40),
                T(435, 90, "R", anc="start", fs=14), T(435, 140, "L", anc="start", fs=14), T(350, 195, "2,4 A", fs=14, rang=TOK)))

# ================================================================== 25 — murakkablashtirildi
B.asl(25, "murakkablashtirildi", 4, "fzi_117", ["K1", "K6", "K8"], asl_daraja=2,
      integ="Sig‘im qarshiligining chastotaga bog‘liqligi (fzi_117) + RC zanjirda to‘liq qarshilik (fzi_119)",
      sabab="Asl savol X_C ∝ 1/ν dan foydalangan proporsiya (2-daraja). Kondensatorga ketma-ket rezistor qo‘shildi: endi tok chastotaga proporsional emas — avval X_C ni o‘lchov natijasidan tiklash kerak.",
      fizik="Asl kalit to‘g‘ri edi (2 A). Yangi model: 50 Hz da Z = 200 Ω ⇒ X_C = 160 Ω; 200 Hz da X_C = 40 Ω.",
      mat="Yangi javob 0,791 A; ikkinchi usul — Z² = 120² + 40².",
      savol=("Kondensator va 120 Ω li rezistor ketma-ket ulanib, ta’sir etuvchi qiymati 100 V bo‘lgan o‘zgaruvchan kuchlanishli "
             "manbaga ulangan. Chastota 50 Hz bo‘lganda zanjirdan 0,5 A tok o‘tadi. Kuchlanish o‘zgarmagan holda chastota "
             "200 Hz ga oshirildi. Endi tok qancha bo‘ladi?"),
      ifoda="100/sqrt(120**2+(sqrt((100/0.5)**2-120**2)*50/200)**2)", birlik="A",
      xatolar=[("0.5*200/50", "rezistorni unutib, tokni chastotaga proporsional deb olish"),
               ("0.5*50/200", "kondensatorni g‘altak bilan adashtirish: qarshilik chastota bilan ortadi deb olish"),
               ("100/(120+(100/0.5-120)*50/200)", "qarshiliklarni arifmetik qo‘shish (Z = R + X_C)")],
      t2="100/sqrt(14400+1600)",
      y=Y("R = 120 Ω, U = 100 V; ν₁ = 50 Hz da I₁ = 0,5 A; ν₂ = 200 Hz.",
          "ν₂ dagi tok I₂.",
          "Ketma-ket RC zanjirda U_R va U_C 90° ga siljigan; to‘liq qarshilik Z = √(R² + X_C²). Sig‘im qarshiligi chastotaga teskari proporsional, R esa o‘zgarmaydi.",
          "Z = U/I; X_C = √(Z² − R²); X_C ∝ 1/ν.",
          "Z₁ = 100/0,5 = 200 Ω; X_C1 = √(200² − 120²) = 160 Ω. X_C2 = 160·50/200 = 40 Ω. Z₂ = √(120² + 40²) ≈ 126,5 Ω; I₂ = 100/126,5 ≈ 0,791 A.",
          "Chastota cheksiz oshirilganda tok U/R = 0,83 A ga intiladi — javob shu chegaradan oshmasligi kerak. Bu tezkor fizik tekshiruv."),
      rasm=chiz(440, 210,
                ozg(70, 60, 70, 170, "100 V", d=(-2, -80)), L(70, 60, 130, 60),
                rezistor(130, 60, 230, 60, "R = 120 Ω", d=(0, -20)), kondensator(230, 60, 330, 60, "C", d=(0, -24)),
                L(330, 60, 360, 60), L(360, 60, 360, 170), L(70, 170, 360, 170), ampv(215, 170, "A"),
                T(215, 205, "50 Hz → 200 Hz", fs=14, rang=QIZ)))

# ================================================================== 26 — murakkablashtirildi
B.asl(26, "murakkablashtirildi", 4, "fzi_114", ["K3", "K6", "K2"], asl_daraja=2,
      integ="Konturda energiya (fzi_114) + Tomson formulasi (fzi_113) + Joul–Lens qonuni (fzi_094)",
      sabab="Asl savol ΔW = C(U₁² − U₂²)/2 (2-daraja). Endi so‘nish davomiyligi tebranishlar soni orqali berilgan: o‘quvchi davrni hisoblab, issiqlik ajralishining o‘rtacha quvvatini topishi kerak.",
      fizik="Asl kalit to‘g‘ri edi (18 mJ). Yangi model: ΔW = 18 mJ; t = 20T, T = 2π√(LC) ≈ 6,28 ms; P = ΔW/t.",
      mat="Yangi javob 143 mW; ikkinchi usul — P = C(U₁² − U₂²)/(2·20·2π√(LC)).",
      savol=("Real tebranish konturida kondensator sig‘imi 10 μF, g‘altak induktivligi 0,1 H. Boshida kondensatordagi "
             "kuchlanish amplitudasi 100 V edi; 20 ta to‘liq tebranishdan keyin u 80 V gacha kamaydi. Shu vaqt ichida konturda "
             "issiqlik ajralishining o‘rtacha quvvatini toping. So‘nish kuchsiz, davrni Tomson formulasi bilan hisoblang."),
      ifoda="10e-6*(100**2-80**2)/2/(20*2*pi*sqrt(0.1*10e-6))*1000", birlik="mW",
      xatolar=[("10e-6*(100-80)**2/2/(20*2*pi*sqrt(0.1*10e-6))*1000", "energiya o‘zgarishini (U₁ − U₂)² orqali hisoblash"),
               ("10e-6*(100**2-80**2)/2/(20*sqrt(0.1*10e-6))*1000", "davrni √(LC) deb olish — 2π unutilgan"),
               ("10e-6*(100**2-80**2)/2/(2*pi*sqrt(0.1*10e-6))*1000", "energiya bir davrda yo‘qolgan deb, tebranishlar sonini hisobga olmaslik")],
      t2="0.018/(20*0.0062832)*1000",
      y=Y("C = 10 μF, L = 0,1 H; U₁ = 100 V, U₂ = 80 V; N = 20 tebranish.",
          "Issiqlik ajralishining o‘rtacha quvvati P.",
          "Kuchsiz so‘nuvchi konturda energiya qarshilikda asta-sekin issiqlikka aylanadi; davr deyarli ideal kontur davriga teng. Kontur energiyasi kuchlanish amplitudasi orqali ifodalanadi.",
          "W = CU_m²/2; ΔW = C(U₁² − U₂²)/2; T = 2π√(LC); P = ΔW/(NT).",
          "ΔW = 10⁻⁵·(10 000 − 6 400)/2 = 0,018 J. T = 2π√(10⁻⁶) ≈ 6,28·10⁻³ s; t = 20T ≈ 0,1257 s. P = 0,018/0,1257 ≈ 0,143 W = 143 mW.",
          "Kvadratlar ayirmasi (U₁² − U₂²) ni (U₁ − U₂)² bilan adashtirmang. So‘nishni kompensatsiyalash uchun generator konturga xuddi shu o‘rtacha quvvatni berishi kerak."),
      rasm=chiz(440, 230,
                L(130, 50, 220, 50), rezistor(220, 50, 320, 50, "R", d=(0, -20)), L(130, 190, 320, 190),
                kondensator(130, 50, 130, 190, "C = 10 μF", d=(-64, 0)), gal(320, 50, 320, 190, "L = 0,1 H", d=(62, 0)),
                T(225, 115, "U_m: 100 V → 80 V", fs=14, rang=KOK), T(225, 140, "20 ta tebranish", fs=14)))

# ================================================================== 27 — saqlandi
B.asl(27, "saqlandi", 4, "fzi_114", ["K1", "K2", "K6"], asl_daraja=3, t2="sqrt(1e-6/10e-3)*sqrt(100-36)*1000",
      fizik="Model to‘g‘ri: energiya saqlanishi CU_m²/2 = Cu²/2 + Li²/2. Daraja 4 deb baholandi: oniy holatdagi energiya taqsimoti va uchta adashtiruvchi real xatolarga asoslangan.",
      mat=f"{TO}: 80 mA; ikkinchi usul — i = I_m√(1 − (u/U_m)²) = 100·0,8.",
      y=Y("U_m = 10 V, C = 1 μF, L = 10 mH; u = 6 V.",
          "Shu paytdagi tok i.",
          "Ideal konturda to‘liq energiya saqlanadi va elektr hamda magnit energiyalar orasida taqsimlanadi.",
          "CU_m²/2 = Cu²/2 + Li²/2 ⇒ i = √(C(U_m² − u²)/L).",
          "i = √(10⁻⁶·(100 − 36)/10⁻²) = √(6,4·10⁻³) = 0,08 A = 80 mA. Tekshirish: I_m = U_m√(C/L) = 0,1 A, i = 0,1·√(1 − 0,36) = 0,08 A.",
          "u/U_m va i/I_m nisbatlari birlik aylanadagi nuqtaning koordinatalari kabi: (u/U_m)² + (i/I_m)² = 1."),
      xato={"B": "tokni kuchlanishlar farqiga proporsional deb olish: √(C/L)·(10 − 6)",
            "C": "kvadratlar ayirmasi o‘rniga u ning o‘zini qo‘yish: √(C/L)·6",
            "D": "eng katta tok — u kondensator zaryadsiz bo‘lgan paytga tegishli"},
      rasm=chiz(440, 230,
                L(150, 50, 320, 50), L(150, 190, 320, 190), kondensator(150, 50, 150, 190, "C = 1 μF", d=(54, 0)),
                L(150, 50, 70, 50), L(150, 190, 70, 190), L(70, 50, 70, 106), L(70, 134, 70, 190), ampv(70, 120, "V"),
                gal(320, 50, 320, 190, "L = 10 mH", d=(64, 0)), T(235, 30, "U_m = 10 V", fs=14), T(235, 215, "u = 6 V paytda i — ?", fs=14, rang=TOK)))

# ================================================================== 28 — saqlandi
B.asl(28, "saqlandi", 4, "fzi_116", ["K1", "K3", "K8"], asl_daraja=4, t2="(220*sqrt(2))**2/2/100/2",
      integ="Aktiv qarshilikda o‘zgaruvchan tok quvvati + yarimo‘tkazgichli diod (fzi_099)",
      fizik="Model to‘g‘ri: diod har davrning yarmida tok o‘tkazadi; ⟨P⟩ = (U²/R)/2.",
      mat=f"{TO}: 242 W; ikkinchi usul — U_m²/(4R).",
      y=Y("U = 220 V, ν = 50 Hz, R = 100 Ω; ideal diod.",
          "Rezistordagi o‘rtacha quvvat.",
          "Diod ochiq yarim davrda rezistorga to‘liq kuchlanish tushadi, yopiq yarim davrda tok yo‘q.",
          "Diodsiz: P₀ = U²/R; diod bilan: P = P₀/2 = U_m²/(4R).",
          "P₀ = 220²/100 = 484 W; P = 484/2 = 242 W. Tekshirish: U_m²/(4R) = 311²/400 ≈ 242 W.",
          "Yarim davrli to‘g‘rilagichda ta’sir etuvchi kuchlanish U/√2 ga teng bo‘ladi — quvvat esa ikki baravar kamayadi, √2 marta emas."),
      xato={"A": "kuchlanishni ikki marta kamaygan deb olish: (220/2)²/100",
            "B": "quvvatni √2 ga bo‘lish — ta’sir etuvchi kuchlanish bilan adashtirish",
            "C": "diodni hisobga olmaslik"},
      rasm=chiz(440, 200,
                ozg(70, 50, 70, 170, "220 V, 50 Hz", d=(-2, -84)), L(70, 50, 160, 50), diod(160, 50, 260, nom="D"),
                L(260, 50, 340, 50), rezistor(340, 50, 340, 170, "R = 100 Ω", d=(54, 0)), L(70, 170, 340, 170)))

# ================================================================== 29 — murakkablashtirildi
B.asl(29, "murakkablashtirildi", 5, "fzi_119", ["K3", "K6", "K7", "K8"], asl_daraja=3,
      integ="Kuchlanishlar vektor diagrammasi (fzi_119) + rezonans (fzi_054) + reaktiv qarshiliklarning chastotaga bog‘liqligi",
      sabab="Asl savol U = √(U_R² + (U_L − U_C)²) (3-daraja). Endi voltmetr ko‘rsatishlaridan rezonans chastotasi topiladi: o‘quvchi kuchlanishlar nisbati qarshiliklar nisbatiga tengligini va X_L ∝ ν, X_C ∝ 1/ν ni birlashtirishi kerak.",
      fizik="Asl kalit to‘g‘ri edi (50 V). Yangi model: X_L/X_C = U_L/U_C = 7/3; X_L/X_C = ν²/ν₀² ⇒ ν₀ = ν√(3/7).",
      mat="Yangi javob 32,7 Hz; ikkinchi usul — ν₀ = 1/(2π√(LC)) dan, L va C ni I = 0,5 A deb tiklab.",
      savol=("Ketma-ket RLC zanjir 50 Hz chastotali o‘zgaruvchan kuchlanishga ulangan. Voltmetrlar rezistorda 30 V, "
             "g‘altakda 70 V, kondensatorda 30 V ni ko‘rsatdi. Zanjirda rezonans qanday chastotada kuzatiladi? "
             "Elementlar parametrlari chastotaga bog‘liq emas."),
      ifoda="50*sqrt(30/70)", birlik="Hz",
      xatolar=[("50*30/70", "X_L/X_C = ν²/ν₀² dagi kvadratni unutish"),
               ("50*sqrt(70/30)", "nisbatni teskari olish: zanjir induktiv bo‘lsa ham chastotani oshirish kerak deb o‘ylash"),
               ("50*70/30", "nisbatni teskari olish va kvadratni unutish")],
      t2="1/(2*pi*sqrt((70/0.5/(2*pi*50))*(1/(2*pi*50*30/0.5))))",
      y=Y("ν = 50 Hz; U_R = 30 V, U_L = 70 V, U_C = 30 V.",
          "Rezonans chastotasi ν₀.",
          "Ketma-ket zanjirda tok umumiy, shuning uchun elementlardagi kuchlanishlar ularning qarshiliklariga proporsional. Rezonansda X_L = X_C.",
          "U_L/U_C = X_L/X_C = ω²LC = (ν/ν₀)²; ν₀ = ν√(U_C/U_L).",
          "X_L/X_C = 70/30 = 7/3 > 1 — zanjir induktiv, rezonans 50 Hz dan pastda. ν₀ = 50·√(3/7) ≈ 50·0,655 ≈ 32,7 Hz.",
          "Tok kuchini bilmasdan ham rezonans chastotani topish mumkin: kerakli ma’lumot kuchlanishlar nisbatida. Avval sifat bo‘yicha (U_L > U_C ⇒ ν₀ < ν) yo‘nalishni aniqlang."),
      rasm=chiz(460, 230,
                ozg(50, 100, 50, 210, "50 Hz", d=(-2, -70)), L(50, 100, 100, 100),
                rezistor(100, 100, 180, 100, None), gal(180, 100, 280, 100, None), kondensator(280, 100, 380, 100, None),
                L(380, 100, 410, 100), L(410, 100, 410, 210), L(50, 210, 410, 210),
                *[L(a, 100, a, 45) + L(b, 100, b, 45) + L(a, 45, (a + b) / 2 - 14, 45) + L((a + b) / 2 + 14, 45, b, 45)
                  + ampv((a + b) / 2, 45, "V") + tugun(a, 100) + tugun(b, 100) for a, b in ((104, 176), (192, 268), (300, 360))],
                T(140, 130, "R", fs=14), T(230, 132, "L", fs=14), T(330, 134, "C", fs=14),
                T(140, 20, "30 V", fs=14, rang=KOK), T(230, 20, "70 V", fs=14, rang=KOK), T(330, 20, "30 V", fs=14, rang=KOK)))

# ================================================================== 30 — murakkablashtirildi
_R, _r = 6400, 42400
_sx, _sy = 410, 125
B.asl(30, "murakkablashtirildi", 4, "fzi_122", ["K3", "K6", "K8"], asl_daraja=1,
      integ="Radioaloqa (fzi_122) + EM to‘lqin tezligi (fzi_121) + geometriya (kosinuslar teoremasi)",
      sabab="Asl savol t = 2h/c (1-daraja). Stansiyalar yo‘ldosh ostida emas, ekvatorda undan 60° uzoqlikda joylashgan: o‘quvchi Yer markazidan yo‘ldoshgacha masofani (R + h) va kosinuslar teoremasini qo‘llab, signal yo‘lini o‘zi qurishi kerak.",
      fizik="Asl kalit to‘g‘ri edi (0,24 s). Yangi model: d² = R² + (R + h)² − 2R(R + h)cos 60°; yo‘ldosh ko‘rinadi (cos θ_max = R/(R + h) ⇒ θ_max ≈ 81°).",
      mat="Yangi javob 0,264 s: d ≈ 39 590 km, t = 2d/c.",
      savol=("Ekvatorda joylashgan ikki stansiya geostatsionar yo‘ldosh orqali bog‘lanadi: birinchi stansiya radiosignal "
             "yuboradi, yo‘ldosh uni darhol ikkinchisiga uzatadi. Yo‘ldoshning Yer sirtidan balandligi 36 000 km, Yer radiusi "
             "6 400 km. Yer markazidan qaraganda har bir stansiya yo‘ldosh ostidagi nuqtadan 60° burchakka uzoqlashgan "
             "(ular yo‘ldosh ostidagi nuqtaning ikki tomonida). Signal qancha vaqtda yetib boradi? c = 3·10⁸ m/s."),
      ifoda="2*sqrt(6400**2+42400**2-2*6400*42400*cos(radians(60)))/3e5", birlik="s",
      xatolar=[("2*36000/3e5", "stansiyalarni yo‘ldosh ostida deb olish"),
               ("sqrt(6400**2+42400**2-2*6400*42400*cos(radians(60)))/3e5", "faqat bir yo‘nalishdagi yo‘lni (stansiya → yo‘ldosh) hisoblash"),
               ("2*sqrt(6400**2+36000**2-2*6400*36000*cos(radians(60)))/3e5", "kosinuslar teoremasida Yer markazidan masofa o‘rniga balandlik h ni qo‘yish")],
      t2="2*sqrt(6400**2+42400**2-6400*42400)/3e5",
      y=Y("h = 36 000 km, R = 6 400 km; har bir stansiya va yo‘ldosh orasidagi markaziy burchak 60°; c = 3·10⁵ km/s.",
          "Signalning stansiyadan stansiyaga yetib borish vaqti t.",
          "Radioto‘lqin to‘g‘ri chiziq bo‘ylab c tezlik bilan tarqaladi. Stansiya, Yer markazi va yo‘ldosh uchburchak hosil qiladi; ikki tomon (R va R + h) va ular orasidagi burchak (60°) ma’lum.",
          "d² = R² + (R + h)² − 2R(R + h)cos 60°; t = 2d/c.",
          "R + h = 42 400 km. d² = 6 400² + 42 400² − 6 400·42 400 = 4,096·10⁷ + 1,7978·10⁹ − 2,7136·10⁸ ≈ 1,567·10⁹ km² ⇒ d ≈ 39 590 km. t = 2·39 590/3·10⁵ ≈ 0,264 s.",
          "Chegaraviy tekshiruv: burchak 0° bo‘lsa d = h va t = 0,24 s (asl masala). Burchak ortsa yo‘l uzayadi, lekin θ ≤ 81° bo‘lishi kerak — aks holda yo‘ldosh ufqdan pastda."),
      rasm=chiz(480, 250,
                C(120, 125, 60, fill=SUYUQ), C(120, 125, 3, fill=S), nuqta(120, 125, "O", (-14, 4)),
                L(120, 125, _sx, _sy, rang=KUL, w=1.2, dash="5 4"),
                L(120, 125, 120 + 60 * math.cos(math.radians(60)), 125 - 60 * math.sin(math.radians(60)), w=1.4),
                L(120, 125, 120 + 60 * math.cos(math.radians(60)), 125 + 60 * math.sin(math.radians(60)), w=1.4),
                yoy(120, 125, 26, 0, 60, rang=TOK, nom="60°", nr=40), yoy(120, 125, 22, -60, 0, rang=TOK, nom="60°", nr=36),
                R(_sx - 10, _sy - 7, 20, 14, fill=ICH), L(_sx, _sy - 7, _sx, _sy - 20), L(_sx - 16, _sy - 20, _sx + 16, _sy - 20, w=3),
                T(_sx + 4, _sy + 34, "yo‘ldosh", fs=14),
                Ar(150, 73, _sx - 12, _sy - 4, rang=NUR, w=1.8), Ar(_sx - 12, _sy + 4, 150, 177, rang=NUR, w=1.8),
                nuqta(150, 73, "1", (-10, -8)), nuqta(150, 177, "2", (-10, 22)),
                T(300, 145, "R + h", fs=14), T(70, 225, "R = 6 400 km", fs=14), T(330, 225, "h = 36 000 km", fs=14)))

# ================================================================== yangi savollar (qamrov)
_L1, _C1, _R1 = 1 / ((2 * math.pi * 500) ** 2 * 1e-5), 1e-5, 5.0
_rez = [[nu, round(10 / math.sqrt(_R1 ** 2 + (2 * math.pi * nu * _L1 - 1 / (2 * math.pi * nu * _C1)) ** 2), 3)]
        for nu in list(range(300, 460, 20)) + list(range(460, 541, 5)) + list(range(560, 801, 20))]
B.yangi(("Ketma-ket RLC zanjirga ta’sir etuvchi qiymati 10 V bo‘lgan, chastotasi o‘zgartiriladigan sinusoidal kuchlanish "
         "berildi. Grafikda tok kuchi ta’sir etuvchi qiymatining chastotaga bog‘liqligi (rezonans egri chizig‘i) berilgan. "
         "Kondensator sig‘imi 10 μF. Rezonans chastotasida kondensatordagi kuchlanishning ta’sir etuvchi qiymatini toping."),
        "fzi_119", ["K4", "K6", "K8"], daraja=5, ifoda="2/(2*pi*500*10e-6)", birlik="V",
        xatolar=[("10", "rezonansda kondensator kuchlanishi manba kuchlanishiga teng deb olish"),
                 ("2/(500*10e-6)", "sig‘im qarshiligida ω o‘rniga ν ni qo‘yish"),
                 ("2/(2*pi*500*10e-6)/sqrt(2)", "grafikdagi ta’sir etuvchi tokni amplituda deb, yana √2 ga bo‘lish")],
        t2="10*(1/(2*pi*500*1e-5))/(10/2)", integ="Rezonans egri chizig‘i (grafik) + kuchlanishlar rezonansi (fzi_054) + sig‘im qarshiligi (fzi_117)",
        sabab="Bo‘limda rezonans egri chizig‘ini (I(ν) grafigi) tahlil qiladigan savol yo‘q edi; K4 kompetensiyasi faqat q(t) va i(t) grafiklarida tekshirilgan.",
        y=Y("U = 10 V; grafikdan: rezonans chastotasi ν₀ = 500 Hz, rezonansdagi tok I₀ = 2 A; C = 10 μF.",
            "Rezonansda kondensatordagi kuchlanish U_C.",
            "Rezonans egri chizig‘ining cho‘qqisi X_L = X_C bo‘lgan chastotaga mos; bu paytda Z = R va tok eng katta. Kondensatordagi kuchlanish tok va sig‘im qarshiligi bilan aniqlanadi.",
            "X_C = 1/(2πν₀C); U_C = I₀X_C; R = U/I₀.",
            "Grafikdan ν₀ = 500 Hz, I₀ = 2 A (demak R = 10/2 = 5 Ω). X_C = 1/(2π·500·10⁻⁵) ≈ 31,8 Ω. U_C = 2·31,8 ≈ 63,7 V.",
            "U_C/U = X_C/R = Q ≈ 6,4 — konturning sifatliligi. Egri chiziq qanchalik o‘tkir bo‘lsa, Q shuncha katta va rezonansdagi kuchlanish shuncha ko‘p oshadi."),
        rasm={"tur": "grafik", "x": "ν, Hz", "y": "I, A", "x_min": 300, "x_max": 800, "y_min": 0, "y_max": 2.5,
              "qadam_x": 50, "qadam_y": 0.5, "chiziqlar": [{"nuqtalar": _rez}]})

B.yangi(("Tajribada induktivligi noma’lum g‘altakka sig‘imlari ma’lum bo‘lgan turli kondensatorlar navbat bilan ulanib, "
         "ossillograf yordamida kontur tebranishlari davri o‘lchandi. Montaj simlari va g‘altakning o‘z sig‘imi C₀ noma’lum, "
         "u har bir kondensatorga parallel qo‘shiladi. Jadvaldagi natijalar asosida g‘altak induktivligini toping."),
        "fzi_113", ["K5", "K4", "K7", "K8"], daraja=5, ifoda="((4e-6)**2-(2e-6)**2)/(4*pi**2*(460e-12-100e-12))*1000", birlik="mH",
        xatolar=[("(2e-6)**2/(4*pi**2*100e-12)*1000", "C₀ ni hisobga olmay, faqat birinchi qatordan hisoblash"),
                 ("(2e-6)**2/(4*pi**2*80e-12)*1000", "C₀ ni to‘g‘ri topib (20 pF), uni sig‘imdan ayirish — parallel sig‘imlar qo‘shiladi"),
                 ("((4e-6)**2-(2e-6)**2)/(2*pi*(460e-12-100e-12))*1000", "T² = 4π²L(C + C₀) da 4π² o‘rniga 2π olish")],
        t2="(3.162e-6**2-2e-6**2)/(4*pi**2*180e-12)*1000", integ="Tajriba ma’lumotlarini chiziqlashtirish (T² ∝ C + C₀) + Tomson formulasi",
        sabab="Eksperimental kompetensiya (K5) bo‘limda yo‘q edi: o‘lchovdagi tizimli xatolikni (parazit sig‘im) chiziqlashtirish orqali yo‘qotish — haqiqiy laboratoriya usuli.",
        y=Y("Jadval: C = 100, 280, 460 pF da T = 2,00; 3,16; 4,00 μs. C₀ — noma’lum parazit sig‘im (parallel).",
            "G‘altak induktivligi L.",
            "Konturning haqiqiy sig‘imi C + C₀. Tomson formulasidan T² = 4π²L(C + C₀) — T² ning C ga bog‘liqligi chiziqli; qiyalik 4π²L ga teng, C₀ esa faqat siljish beradi.",
            "T² = 4π²L·C + 4π²L·C₀ ⇒ L = Δ(T²)/(4π²ΔC).",
            "T² qiymatlari: 4,00; 10,0; 16,0 μs² — C bo‘yicha teng qadamda teng o‘sadi (chiziqli bog‘lanish tasdiqlandi). L = (16 − 4)·10⁻¹²/(4π²·360·10⁻¹²) ≈ 8,44·10⁻⁴ H = 0,844 mH. C₀: 4/16 = (100 + C₀)/(460 + C₀) ⇒ C₀ = 20 pF.",
            "Qiyalik usuli doimiy tizimli xatoni (C₀) avtomatik yo‘qotadi. C₀ ni e’tiborsiz qoldirib har qatordan alohida L hisoblansa, turli qiymatlar chiqadi — bu tizimli xatolik borligining belgisi."),
        rasm={"tur": "jadval", "ustunlar": ["C, pF", "T, μs"], "qatorlar": [[100, "2,00"], [280, "3,16"], [460, "4,00"]]})

B.yangi(("Vakuumda Ox o‘qining musbat yo‘nalishida tarqalayotgan yassi elektromagnit to‘lqinning biror nuqtasida biror "
         "paytda elektr maydon kuchlanganligi 600 V/m ga teng va Oy o‘qining musbat yo‘nalishida. Shu nuqtada shu paytda "
         "magnit induksiya vektori qanday?"),
        "fzi_121", ["K1", "K3", "K8"], daraja=4, t2=None,
        var={"A": "2 μT, Oz o‘qining manfiy yo‘nalishida", "B": "2 μT, Oy o‘qining musbat yo‘nalishida",
             "C": "2 μT, Oz o‘qining musbat yo‘nalishida", "D": "1,8·10¹¹ T, Oz o‘qining musbat yo‘nalishida"}, kalit="C",
        xato={"A": "E, B va v vektorlar uchligining tartibini adashtirish (v⃗ ∥ B⃗ × E⃗ deb olish)",
              "B": "B ni E ga parallel deb olish — EM to‘lqinda ular o‘zaro perpendikulyar",
              "D": "B = E/c o‘rniga B = E·c deb hisoblash"},
        integ="EM to‘lqinning ko‘ndalangligi + E va B orasidagi bog‘lanish (B = E/c)",
        sabab="fzi_121 bo‘yicha faqat to‘lqin tezligi/uzunligi hisoblari bor edi; EM to‘lqinning ko‘ndalangligi va E, B, v vektorlari o‘zaro joylashuvi tekshirilmagan.",
        y=Y("Vakuum; tarqalish +Ox, E = 600 V/m, E⃗ ∥ +Oy; c = 3·10⁸ m/s.",
            "Magnit induksiya B ning moduli va yo‘nalishi.",
            "Yassi EM to‘lqinda E⃗ va B⃗ bir fazada tebranadi, o‘zaro va tarqalish yo‘nalishiga perpendikulyar; E⃗, B⃗, v⃗ o‘ng vintli uchlik hosil qiladi (v⃗ ∥ E⃗ × B⃗).",
            "B = E/c; v⃗ ∥ E⃗ × B⃗.",
            "B = 600/(3·10⁸) = 2·10⁻⁶ T = 2 μT. E⃗ ∥ +y, v⃗ ∥ +x: ŷ × ẑ = x̂, demak B⃗ ∥ +z.",
            "Yo‘nalishni o‘ng vint qoidasi bilan toping: vintni E⃗ dan B⃗ ga burasak, u to‘lqin tarqalish tomoniga harakatlanadi. B = E/c — SI da magnit induksiya son jihatdan juda kichik chiqadi."),
        rasm=chiz(420, 240,
                  Ar(170, 140, 380, 140, rang=S, w=1.6, matn="x", dx=0, dy=22), Ar(170, 140, 170, 30, rang=S, w=1.6, matn="y", dx=-14, dy=10),
                  Ar(170, 140, 90, 210, rang=S, w=1.6, matn="z", dx=-12, dy=4),
                  Ar(170, 140, 170, 62, rang=FER, w=3, matn="E", dx=16, dy=12, anc="start"),
                  Ar(250, 120, 340, 120, rang=KOK, w=2.5, matn="c", dx=0, dy=-10), T(300, 185, "E = 600 V/m", fs=14, rang=FER),
                  T(300, 208, "B — ?", fs=14, rang=BIN)))

B.yoz()
