# -*- coding: utf-8 -*-
"""11-bo‘lim. TURLI MUHITLARDA ELEKTR TOKI — audit, takomillashtirish va chizmalar."""
from k import *

B = Bolim(11)
TO = "Tekshiruv ifodasi qayta hisoblandi"

# ------------------------------------------------------------------ rangli uslub (TEST_SPEC «RANGLI USLUB»)
I_ = U2              # tok
E_ = "#0E8C8C"       # elektr maydon
V_ = "#1F6FD1"       # tezlik, elektronlar oqimi
NUR = "#E8590C"      # nurlanish
SUYUQ = "#CFE6FA"    # suyuqlik
JISM = "#E8ECF8"     # jism ichi
MET = "#8A8FB0"      # metall elektrod
SHISHA = "#F7F8FC"   # shisha ballon


def svg2(w, h, *q):
    """k.svg + qo‘shimcha rangli strelka markerlari."""
    qo = "".join(f"<marker id='m{n}' viewBox='0 0 10 10' refX='9' refY='5' markerWidth='7' markerHeight='7' "
                 f"orient='auto-start-reverse'><path d='M0 0 L10 5 L0 10 z' fill='{c}'/></marker>"
                 for n, c in (("e", E_), ("v", V_), ("n", NUR)))
    return svg(w, h, *q).replace("</defs>", qo + "</defs>", 1)


def Ar(x1, y1, x2, y2, rang, matn=None, dx=0, dy=-8, anc="middle", w=2, dash=None):
    m = {E_: "me", V_: "mv", NUR: "mn"}.get(rang)
    if m is None:
        return A(x1, y1, x2, y2, rang=rang, w=w, matn=matn, dx=dx, dy=dy, anc=anc, dash=dash)
    s = (f"<line x1='{x1:g}' y1='{y1:g}' x2='{x2:g}' y2='{y2:g}' stroke='{rang}' stroke-width='{w}' "
         f"marker-end='url(#{m})'" + (f" stroke-dasharray='{dash}'" if dash else "") + "/>")
    if matn:
        s += T(x2 + dx, y2 + dy, matn, anc=anc, rang=rang)
    return s


def diod(x1, y1, x2, y2, nom=None, d=(0, -18), teskari=False):
    """Diod belgisi: uchburchak (tok o‘tadigan yo‘nalish) va to‘siq chizig‘i. Yo‘nalish (x1,y1) → (x2,y2)."""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    if y1 == y2:
        k = -1 if teskari else 1
        s = (L(x1, y1, mx - 9, y1) + L(mx + 9, y1, x2, y2)
             + PG([(mx - 9 * k, my - 10), (mx - 9 * k, my + 10), (mx + 9 * k, my)], fill=S)
             + L(mx + 9 * k, my - 11, mx + 9 * k, my + 11, w=2.5) + L(mx - 9 * k, my, mx - 9, my))
    else:
        k = -1 if teskari else 1
        s = (L(x1, y1, x1, my - 9) + L(x1, my + 9, x2, y2)
             + PG([(mx - 10, my - 9 * k), (mx + 10, my - 9 * k), (mx, my + 9 * k)], fill=S)
             + L(mx - 11, my + 9 * k, mx + 11, my + 9 * k, w=2.5))
    if nom:
        s += T(mx + d[0], my + d[1] + 5, nom)
    return s


def termistor(x1, y, x2, nom=None):
    mx = (x1 + x2) / 2
    s = (L(x1, y, mx - 22, y) + L(mx + 22, y, x2, y) + R(mx - 22, y - 9, 44, 18)
         + L(mx - 28, y + 16, mx + 20, y - 16, w=1.5) + L(mx + 20, y - 16, mx + 32, y - 16, w=1.5)
         + T(mx - 34, y + 26, "t°", fs=13, anc="end"))
    if nom:
        s += T(mx, y - 24, nom, fs=14)
    return s


def elz(eritma, anod="anod", katod="katod", ml="", al=None, qosh="", W=470, H=278):
    """Elektroliz vannasi: chapda anod (+), o‘ngda katod (−); tepada manba va (ixtiyoriy) ampermetr."""
    s = idish(100, 110, 260, 130, 100, fill=SUYUQ)
    s += R(155, 90, 10, 135, fill=MET, sw=1.5) + R(295, 90, 10, 135, fill=MET, sw=1.5)
    s += L(160, 90, 160, 50) + L(300, 90, 300, 50)
    if al is not None:
        s += manba(160, 50, 240, 50) + L(240, 50, 256, 50) + asbob(270, 50, "A") + L(284, 50, 300, 50)
        if al:
            s += T(290, 28, al, anc="start", fs=14)
        mx = 200
    else:
        s += manba(160, 50, 300, 50); mx = 230
    if ml:
        s += T(mx, 28, ml, fs=14)
    s += A(150, 58, 150, 86, rang=I_, matn="I", dx=-6, dy=-4, anc="end")
    s += T(230, 212, eritma, fs=14, rang=U1)
    s += T(160, 264, anod, fs=13) + T(300, 264, katod, fs=13)
    return svg2(W, H, s, qosh)


def vdiod(Ua, qosh="", mA="mA", W=470, H=262):
    """Vakuumli diod: qizdiriladigan katod, anod, anod batareyasi va milliampermetr."""
    s = C(190, 125, 75, fill=SHISHA, w=1.5)
    s += L(150, 85, 230, 85, w=5) + L(190, 85, 190, 30)
    s += P("M165 175 L178 158 L190 172 L202 158 L215 175", rang=S, w=2.5)
    s += L(165, 175, 165, 215) + L(215, 175, 215, 215) + manba(165, 215, 215, 215)
    s += L(190, 30, 283, 30) + asbob(300, 30, mA, r=17) + L(317, 30, 400, 30)
    s += manba(400, 30, 400, 230) + T(384, 140, Ua, anc="end", fs=14)
    s += L(400, 230, 250, 230) + L(250, 230, 250, 195) + L(250, 195, 215, 195) + tugun(215, 195)
    s += Ar(180, 150, 180, 98, V_) + Ar(200, 150, 200, 98, V_) + T(172, 128, "e", anc="end", fs=14, rang=V_)
    s += T(272, 88, "anod", anc="start", fs=13) + T(120, 178, "katod", anc="end", fs=13)
    s += T(190, 254, "qizdirish", fs=12)
    return svg2(W, H, s, qosh)


def ent(qosh="", W=480, H=240):
    """Elektron-nur trubkasi: katod K, teshikli anod A, ekran."""
    s = P("M30 95 L190 95 L420 40 L420 200 L190 145 L30 145 Z", fill=SHISHA, w=1.5)
    s += L(420, 40, 420, 200, rang=U1, w=5) + T(445, 32, "ekran", fs=13)
    s += R(38, 108, 8, 24, fill=MET, sw=1.5) + T(42, 86, "K", fs=14)
    s += L(80, 95, 80, 113, w=4) + L(80, 127, 80, 145, w=4) + T(80, 86, "A", fs=14)
    return svg2(W, H, s, qosh)


def zanjir_lampa(Unom, qosh="", kalit=False):
    s = manba(70, 50, 70, 200, nom=Unom, d=(-40, 0))
    if kalit:
        s += L(70, 50, 160, 50) + kalit_g(160, 50, 210, ochiq=False, nom="K") + L(210, 50, 330, 50)
    else:
        s += L(70, 50, 330, 50)
    s += L(330, 50, 330, 108) + lampa(330, 125, r=17) + L(330, 142, 330, 200) + L(330, 200, 70, 200)
    return svg2(440, 240, s, qosh)


# ================================================================== asosiy blok
# ------------------------------------------------------------------ 1 — tahrirlandi
B.asl(1, "tahrirlandi", 4, "fzi_098", ["K1", "K2", "K8"], asl_daraja=4,
      t2="50*(1+0.004*320)/(1+0.004*20)",
      sabab="Asl A variant (50 Ω — qarshilik o‘zgarmaydi) hech qanday hisob xatosidan kelib chiqmaydi; o‘rniga R₀ ni to‘g‘ri topib, temperatura farqini 300 K deb olish xatosi (102 Ω) qo‘yildi.",
      fizik="Model to‘g‘ri: α 0 °C ga nisbatan berilgan, shuning uchun avval R₀ topiladi.",
      mat=f"{TO}: 105,6 Ω; ikkinchi usul — R₂/R₁ = (1 + αt₂)/(1 + αt₁) = 2,28/1,08.",
      var={"A": "102 Ω"},
      y=Y("R₁ = 50 Ω (t₁ = 20 °C), t₂ = 320 °C, α = 0,004 K⁻¹ (0 °C ga nisbatan).",
          "320 °C dagi qarshilik R₂.",
          "Metallning qarshiligi temperatura bilan chiziqli ortadi: R = R₀(1 + αt), bu yerda R₀ — aynan 0 °C dagi qarshilik.",
          "R₁ = R₀(1 + αt₁), R₂ = R₀(1 + αt₂) ⇒ R₂ = R₁(1 + αt₂)/(1 + αt₁).",
          "R₀ = 50/1,08 ≈ 46,3 Ω; R₂ = 46,3·(1 + 0,004·320) = 46,3·2,28 ≈ 106 Ω.",
          "α qaysi temperaturaga nisbatan berilganini doim tekshiring: 20 °C dagi qarshilikni R₀ deb olish katta temperatura farqlarida sezilarli xato beradi."),
      xato={"A": "R₀ ni to‘g‘ri topib, temperaturani 0 °C dan emas, 20 °C dan hisoblash: 46,3·(1 + 0,004·300)",
            "C": "20 °C dagi qarshilikni R₀ deb, temperatura farqi 300 K ni olish: 50·(1 + 0,004·300)",
            "D": "20 °C dagi qarshilikni R₀ deb olish: 50·(1 + 0,004·320)"},
      rasm=ch(svg2(460, 240,
                   R(140, 60, 200, 100, fill=JISM, rx=6), T(240, 50, "pech: 20 °C → 320 °C", fs=14),
                   galtak(170, 115, 310, 115, nom="mis sim", d=(0, -26)),
                   L(170, 115, 90, 115), L(90, 115, 90, 205), L(90, 205, 224, 205), asbob(240, 205, "Ω", r=16),
                   L(256, 205, 390, 205), L(390, 205, 390, 115), L(390, 115, 310, 115),
                   T(240, 235, "20 °C da R₁ = 50 Ω;  320 °C da R₂ ?", fs=13))))

# ------------------------------------------------------------------ 2 — tahrirlandi
B.asl(2, "tahrirlandi", 4, "fzi_098", ["K1", "K6", "K2"], asl_daraja=4,
      integ="Metall qarshiligining temperaturaga bog‘liqligi + elektr quvvati (fzi_093)",
      t2="(220**2/100*(1+0.0048*20)/40-1)/0.0048",
      sabab="Asl A variant (1 280 °C) hech qanday tipik xatoga mos kelmaydi; o‘rniga α ta’rifida maxrajga issiq holatdagi qarshilikni qo‘yish xatosi (193 °C) qo‘yildi.",
      fizik="Model to‘g‘ri: ishchi qarshilik nominal ma’lumotlardan R = U²/P; α 0 °C ga nisbatan.",
      mat=f"{TO}: 2 554 °C; ikkinchi usul — 1 + αt = (R/R₂₀)(1 + α·20).",
      var={"A": "193 °C"},
      y=Y("R₂₀ = 40 Ω (20 °C da), U = 220 V, P = 100 W, α = 0,0048 K⁻¹ (0 °C ga nisbatan).",
          "Ishchi holatdagi tola temperaturasi t.",
          "Ishchi holatdagi qarshilik nominal kuchlanish va quvvatdan topiladi; qizigan tola qarshiligi R = R₀(1 + αt) qonun bo‘yicha ortadi.",
          "R = U²/P; R₀ = R₂₀/(1 + α·20); t = (R/R₀ − 1)/α.",
          "R = 220²/100 = 484 Ω; R₀ = 40/1,096 ≈ 36,5 Ω; R/R₀ ≈ 13,26; t = 12,26/0,0048 ≈ 2 550 °C.",
          "Javobni volframning erish temperaturasi (≈ 3 400 °C) bilan solishtiring: tola erimaydi, lekin juda qizigan — natija fizik jihatdan mantiqli."),
      xato={"A": "α ta’rifida maxrajga issiq qarshilikni qo‘yish: t = (R − R₀)/(Rα)",
            "B": "20 °C dagi qarshilikni R₀ deb olish: (484/40 − 1)/0,0048",
            "D": "to‘g‘ri natijani Kelvinga o‘tkazib (≈ 2 830 K), selsiyda deb yozish"},
      rasm=ch(zanjir_lampa("220 V", T(305, 115, "100 W", anc="end", fs=14)
                           + T(305, 140, "R₂₀ = 40 Ω", anc="end", fs=14))))

# ------------------------------------------------------------------ 3 — murakkablashtirildi
B.asl(3, "murakkablashtirildi", 4, "fzi_098", ["K1", "K3", "K6", "K8"], asl_daraja=3,
      integ="Metall qarshiligining temperaturaga bog‘liqligi + elektr quvvati (fzi_093)",
      sabab="Asl savol bitta bo‘lish amalidan iborat edi (220/40), 3-daraja. Endi ishchi qarshilikni nominal ma’lumotdan topish va yoqilish paytidagi quvvatni baholash talab etiladi.",
      fizik="Asl javob (5,5 A) to‘g‘ri edi. Yangi model: yoqilish paytida tola sovuq, qarshiligi 40 Ω; nominal quvvat esa issiq holatga tegishli.",
      mat="Yangi javob 1 210 W ikki usulda hisoblandi: U²/R_sov va P_nom·R_iss/R_sov.",
      savol=("Volfram tolali lampa 220 V, 100 W ga mo‘ljallangan; tolaning sovuq holatdagi qarshiligi 40 Ω. "
             "Lampa kalit orqali 220 V tarmoqqa ulandi. Kalit ulangan ondayoq lampada qanday quvvat ajraladi?"),
      ifoda="220**2/40", birlik="W",
      xatolar=[("100", "nominal quvvat — u qizigan tolaga tegishli"),
               ("(100/220)**2*40", "ishchi tok I = P/U ni sovuq qarshilikka qo‘yish: I²R_sov"),
               ("(220/40)**2*(220**2/100)", "yoqilish paytidagi tokni issiq qarshilikka qo‘yish: I_sov²·R_iss")],
      t2="100*(220**2/100)/40",
      y=Y("U = 220 V, P_nom = 100 W, sovuq qarshilik R_s = 40 Ω.",
          "Kalit ulangan paytdagi quvvat P₀.",
          "Kalit ulangan ondayoq tola hali qizimagan, qarshiligi 40 Ω; tok va quvvat shu qarshilik bilan aniqlanadi. Nominal quvvat qizigan tolaga (R = U²/P) tegishli.",
          "P₀ = U²/R_s; solishtirish uchun R_iss = U²/P_nom.",
          "P₀ = 220²/40 = 48 400/40 = 1 210 W. R_iss = 484 Ω, demak P₀/P_nom = 484/40 ≈ 12 marta katta; tok esa 5,5 A.",
          "Bir xil kuchlanishda quvvat qarshilikka teskari proporsional: P₀ = P_nom·R_iss/R_s. Shu sababli lampalar ko‘pincha aynan yoqilgan paytda kuyadi."),
      rasm=ch(zanjir_lampa("220 V", T(305, 115, "220 V, 100 W", anc="end", fs=14)
                           + T(305, 140, "sovuq: 40 Ω", anc="end", fs=14), kalit=True)))

# ------------------------------------------------------------------ 4 — murakkablashtirildi
B.asl(4, "murakkablashtirildi", 5, "fzi_101", ["K3", "K1", "K7", "K8"], asl_daraja=2,
      sabab="Asl savol bitta formulaga qo‘yishdan iborat edi (m = kIt), 2-daraja. Endi mis anodning erishi va katodning o‘sishi birga ko‘riladi.",
      fizik="Asl javob (2,38 g) to‘g‘ri edi. Yangi model: mis anodli vannada anod qancha massa yo‘qotsa, katod shuncha massa oladi (eritma konsentratsiyasi o‘zgarmaydi).",
      mat="Yangi javob 2,10 soat Python bilan ikki usulda hisoblandi.",
      savol=("Mis kuporosi eritmasi solingan vannada ikkala elektrod ham misdan. Boshida anod massasi 60 g, katod massasi 50 g. "
             "Vannadan 2 A tok o‘tkazildi. Qancha vaqtdan keyin elektrodlar massasi tenglashadi? "
             "Misning elektrokimyoviy ekvivalenti 3,3·10⁻⁷ kg/C."),
      ifoda="5e-3/(3.3e-7*2)/3600", birlik="soat",
      xatolar=[("10e-3/(3.3e-7*2)/3600", "anod erimaydi deb, katodga 10 g mis o‘tirishini kutish"),
               ("5e-3/(3.3e-7*2)/60", "sekundlarni 60 ga bo‘lib, minutni soat deb yozish"),
               ("5e-3/(3.3e-7*4)/3600", "zaryadni ikki elektrod uchun alohida, ikki marta hisoblash")],
      t2="(60-50)/2*1e-3/(3.3e-7*2*3600)",
      y=Y("m_A = 60 g, m_K = 50 g, I = 2 A, k = 3,3·10⁻⁷ kg/C; elektrodlar misdan.",
          "Massalar tenglashadigan vaqt t.",
          "Mis anodli vannada anoddagi mis atomlari ionga aylanib eritmaga o‘tadi, katodda esa shuncha ion neytrallanib o‘tiradi: anod Δm yo‘qotadi, katod Δm oladi (Faradeyning birinchi qonuni).",
          "Δm = kIt; 60 − Δm = 50 + Δm ⇒ Δm = 5 g; t = Δm/(kI).",
          "Δm = (60 − 50)/2 = 5 g = 5·10⁻³ kg. t = 5·10⁻³/(3,3·10⁻⁷·2) ≈ 7 576 s ≈ 2,10 soat.",
          "Massalar farqi ikki tomonlama kamayadi — har bir elektron o‘tishi farqni ikki ion massasi qadar o‘zgartiradi. Misni elektrolitik tozalash ham aynan shu jarayonga asoslangan."),
      rasm=ch(elz("CuSO₄", "anod (Cu)", "katod (Cu)", al="I = 2 A",
                  qosh=T(178, 165, "60 g", anc="start", fs=14) + T(282, 165, "50 g", anc="end", fs=14))))

# ------------------------------------------------------------------ 5 — murakkablashtirildi
B.asl(5, "murakkablashtirildi", 5, "fzi_101", ["K6", "K1", "K2"], asl_daraja=2,
      integ="Faradeyning ikkinchi qonuni + zichlik (fzi_015); tok zichligi",
      sabab="Asl savol k = M/(nF) formulasiga to‘g‘ridan to‘g‘ri qo‘yish edi (2-daraja); asl A variant (1,52·10⁻⁷) asoslanmagan. Endi k tok zichligi va zichlik bilan birlashtirilib, qoplama o‘sish tezligi so‘raladi.",
      fizik="Asl javob (3,04·10⁻⁷ kg/C) to‘g‘ri edi. Yangi model: qatlam qalinligining o‘sish tezligi v = kj/ρ — sirt yuzasiga bog‘liq emas.",
      mat="Yangi javob 12,3 μm/soat ikki usulda hisoblandi.",
      savol=("Buyum nikel tuzi eritmasida nikellanmoqda; katoddagi tok zichligi 100 A/m². Qoplama qalinligi bir soatda qanchaga ortadi? "
             "Nikelning molyar massasi 58,7 g/mol, valentligi 2, zichligi 8 900 kg/m³, F = 96 500 C/mol."),
      ifoda="0.0587/(2*96500)*100/8900*3600*1e6", birlik="μm", r=3,
      xatolar=[("0.0587/96500*100/8900*3600*1e6", "valentlikni hisobga olmaslik: k = M/F"),
               ("0.0587*2/96500*100/8900*3600*1e6", "valentlikni suratga qo‘yish: k = Mn/F"),
               ("0.0587/(2*96500)*100/8900*60*1e6", "bir soatni 60 s deb olish")],
      t2="(100*3600/(2*96500))*58.7e-3/8900*1e6",
      y=Y("j = 100 A/m², M = 58,7 g/mol, n = 2, ρ = 8 900 kg/m³, F = 96 500 C/mol, t = 1 soat.",
          "Qoplama qalinligining bir soatdagi ortishi d.",
          "Faradeyning ikkinchi qonuni elektrokimyoviy ekvivalentni beradi; 1 m² yuzaga t vaqtda ajralgan massa — kjt, u ρ·d hajmli qatlam hosil qiladi.",
          "k = M/(nF); m = kjSt = ρSd ⇒ d = kjt/ρ.",
          "k = 0,0587/(2·96 500) ≈ 3,04·10⁻⁷ kg/C. d = 3,04·10⁻⁷·100·3 600/8 900 ≈ 1,23·10⁻⁵ m ≈ 12,3 μm.",
          "S qisqarib ketadi: qalinlik faqat tok zichligiga bog‘liq. Amalda notekis qoplama aynan tok zichligi notekis bo‘lgan joylarda (qirralarda) paydo bo‘ladi."),
      rasm=ch(elz("NiSO₄", "anod (Ni)", "buyum", ml="j = 100 A/m²")))

# ------------------------------------------------------------------ 6 — tahrirlandi
B.asl(6, "tahrirlandi", 4, "fzi_101", ["K6", "K2", "K3"], asl_daraja=4,
      integ="Faradey qonuni + zichlik va hajm (fzi_015)",
      t2="8900*(100e-4)*(50e-6)/(3.04e-7*2*3600)",
      sabab="Asl B variant (1,02 soat) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga sekundda chiqqan natijani 60 ga bo‘lib, «soat» deb yozish xatosi (122 soat) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: m = ρSd = kIt. Bir tomon qoplanadi (shartda yuz 100 sm² deb berilgan).",
      mat=f"{TO}: 2,03 soat; ikkinchi usul — m/(kI) ni to‘g‘ridan to‘g‘ri soatga aylantirish.",
      var={"A": "0,203 soat", "B": "2,03 soat", "C": "4,07 soat", "D": "122 soat"}, kalit="B",
      y=Y("S = 100 sm² = 10⁻² m², d = 50 μm = 5·10⁻⁵ m, I = 2 A, k = 3,04·10⁻⁷ kg/C, ρ = 8 900 kg/m³.",
          "Qoplash vaqti t.",
          "Kerakli nikel massasi qatlam hajmidan topiladi; u Faradeyning birinchi qonuni bo‘yicha o‘tgan zaryadga proporsional.",
          "m = ρSd; m = kIt ⇒ t = ρSd/(kI).",
          "m = 8 900·10⁻²·5·10⁻⁵ = 4,45·10⁻³ kg. t = 4,45·10⁻³/(3,04·10⁻⁷·2) ≈ 7 320 s ≈ 2,03 soat.",
          "Yuza birliklarini o‘tkazishda kvadratni unutmang: 1 sm² = 10⁻⁴ m². Birlik xatosi natijani 10 yoki 100 marta o‘zgartiradi."),
      xato={"A": "100 sm² ni 10⁻³ m² deb olish (natija 10 marta kichik)",
            "C": "tok kuchini hisobga olmaslik: t = m/k",
            "D": "7 320 s ni 60 ga bo‘lib (122 min), «soat» deb yozish"},
      rasm=ch(elz("NiSO₄", "anod (Ni)", "buyum", al="I = 2 A",
                  qosh=T(372, 150, "S = 100 sm²", anc="start", fs=14) + T(372, 175, "d = 50 μm", anc="start", fs=14))))

# ------------------------------------------------------------------ 7 — murakkablashtirildi
B.asl(7, "murakkablashtirildi", 5, "fzi_101", ["K6", "K3", "K8"], asl_daraja=3,
      integ="Faradeyning birlashgan qonuni + elektr energiyasi (fzi_093) + FIK",
      sabab="Asl savol tayyor k bilan ikki qadamli hisob edi (3-daraja); asl A va C variantlar (7,47 va 29,9 kW·soat) asoslanmagan. Endi k ni valentlikdan topish va tok bo‘yicha FIK ni hisobga olish talab etiladi.",
      fizik="Asl javob (14,9 kW·soat) to‘g‘ri edi. Yangi model: tokning faqat 90 % i alyuminiy ajratadi, demak kerakli zaryad 1/0,9 marta ko‘p.",
      mat="Yangi javob 16,5 MW·soat ikki usulda hisoblandi.",
      savol=("Alyuminiy alyuminiy oksidining suyuq eritmasini 5 V kuchlanishda elektroliz qilib olinadi; tokning 90 % i alyuminiy ajratishga sarflanadi. "
             "1 t alyuminiy olish uchun qancha elektr energiya kerak? Alyuminiyning molyar massasi 27 g/mol, valentligi 3, F = 96 500 C/mol."),
      ifoda="1000/(0.027/(3*96500))/0.9*5/3.6e9", birlik="MW·soat",
      xatolar=[("1000/(0.027/(3*96500))*5/3.6e9", "FIK ni hisobga olmaslik"),
               ("1000/(0.027/(3*96500))*0.9*5/3.6e9", "FIK ga bo‘lish o‘rniga ko‘paytirish"),
               ("1000/(0.027/96500)/0.9*5/3.6e9", "valentlikni hisobga olmaslik: k = M/F")],
      t2="(1e6/27)*3*96500*5/0.9/3.6e9",
      y=Y("m = 1 t = 1 000 kg, U = 5 V, η = 0,9, M = 27 g/mol, n = 3, F = 96 500 C/mol.",
          "Sarflanadigan elektr energiya W.",
          "Faradeyning birlashgan qonuni foydali zaryadni beradi; to‘liq zaryad undan 1/η marta ko‘p. Energiya vannadagi kuchlanishga va to‘liq zaryadga bog‘liq.",
          "q_f = mnF/M; q = q_f/η; W = qU.",
          "q_f = 1 000·3·96 500/0,027 ≈ 1,07·10¹⁰ C; q ≈ 1,19·10¹⁰ C; W = 5·1,19·10¹⁰ ≈ 5,96·10¹⁰ J ≈ 16,5 MW·soat (1 MW·soat = 3,6·10⁹ J).",
          "Bir tonna alyuminiy uchun ~16 MW·soat — shu sababli alyuminiy zavodlari arzon elektr energiyasi bor joylarda (GES yonida) quriladi."),
      rasm=ch(elz("Al₂O₃ eritmasi", "anod (grafit)", "katod (Al)", ml="U = 5 V")))

# ------------------------------------------------------------------ 8
B.asl(8, "saqlandi", 4, "fzi_101", ["K6", "K1", "K5"], asl_daraja=4, t2="(0.108/1.118e-6)/1.6e-19",
      integ="Elektroliz + molekulyar fizika (fzi_057): Avogadro soni",
      fizik="Model to‘g‘ri: 1 mol bir valentli ion ajratadigan zaryad F = N_A·e.",
      mat=f"{TO}: 6,04·10²³ mol⁻¹; ikkinchi usul — F = M/k ≈ 96 600 C/mol, N_A = F/e.",
      y=Y("Har 1 C zaryad k = 1,118 mg = 1,118·10⁻⁶ kg kumush ajratadi; M = 108 g/mol, n = 1, e = 1,6·10⁻¹⁹ C.",
          "Avogadro soni N_A.",
          "Har bir Ag⁺ ioni katodda bitta elektron oladi; bir mol kumush ajralishi uchun N_A ta elektron, ya’ni F = N_A·e zaryad kerak.",
          "k = M/(nF) ⇒ F = M/k; N_A = F/e.",
          "F = 0,108/1,118·10⁻⁶ ≈ 9,66·10⁴ C/mol; N_A = 9,66·10⁴/1,6·10⁻¹⁹ ≈ 6,04·10²³ mol⁻¹.",
          "Elektroliz tarixan zaryadning diskretligini ko‘rsatgan birinchi tajribalardan: modda massasi zaryadga emas, «zaryad ulushlari» soniga bog‘liq."),
      xato={"A": "molyar massani grammda qoldirish (1 000 marta katta)",
            "B": "valentlikni maxrajga emas, suratga 2 deb qo‘yish: N_A = 2M/(ke)",
            "D": "kumushni ikki valentli deb olish: N_A = M/(2ke)"},
      rasm=ch(elz("AgNO₃", "anod (Ag)", "katod", al="q = 1 C",
                  qosh=T(372, 160, "m = 1,118 mg", anc="start", fs=14))))

# ------------------------------------------------------------------ 9 — murakkablashtirildi
B.asl(9, "murakkablashtirildi", 4, "fzi_100", ["K1", "K3", "K8"], asl_daraja=2,
      sabab="Asl savol N = I/e ga qo‘yishdan iborat edi (2-daraja). Endi to‘yinish tokining fizik ma’nosi — anod kuchlanishiga emas, katod emissiyasiga bog‘liqligi tekshiriladi.",
      fizik="Asl javob (6,25·10¹⁶) to‘g‘ri edi. Yangi model: to‘yinishda katoddan chiqqan barcha elektronlar anodga yetadi; kuchlanishni oshirish tokni oshirmaydi.",
      mat="Yangi javob 9,38·10¹⁶ ta Python bilan hisoblandi; ikkinchi usul — 1,5·N₀.",
      savol=("Vakuumli diodda anod kuchlanishi 50 V dan oshganda anod toki 10 mA da to‘xtab qoladi. Keyin qizdirish toki oshirilib, "
             "katodning termoelektron emissiyasi 1,5 marta kuchaytirildi, anod kuchlanishi esa 200 V ga yetkazildi; diod yana to‘yinish rejimida. "
             "Endi anodga har sekundda nechta elektron yetib boradi? e = 1,6·10⁻¹⁹ C."),
      ifoda="1.5*0.01/1.6e-19", birlik="ta",
      xatolar=[("0.01/1.6e-19", "emissiya o‘zgarganini hisobga olmaslik"),
               ("4*0.01/1.6e-19", "to‘yinish tokini anod kuchlanishiga proporsional deb olish (Om qonuni)"),
               ("6*0.01/1.6e-19", "tokni ham kuchlanishga, ham emissiyaga proporsional deb olish")],
      t2="1.5*(10e-3/1.6e-19)",
      y=Y("To‘yinish toki I₀ = 10 mA; emissiya 1,5 marta ortdi; U: 50 V → 200 V (to‘yinish saqlangan), e = 1,6·10⁻¹⁹ C.",
          "Sekundiga anodga yetadigan elektronlar soni N.",
          "To‘yinish rejimida katoddan uchib chiqqan har bir elektron anodga yetadi; tok faqat katod har sekundda chiqaradigan elektronlar soni bilan aniqlanadi, anod kuchlanishiga bog‘liq emas.",
          "I_t = Ne; N ∝ emissiya.",
          "N = 1,5·I₀/e = 1,5·0,01/1,6·10⁻¹⁹ ≈ 9,38·10¹⁶ ta.",
          "Vakuumli diod Om qonuniga bo‘ysunmaydi: VAX ning to‘yinish qismida kuchlanishni 4 marta oshirish tokni o‘zgartirmaydi, katod temperaturasini oshirish esa o‘zgartiradi."),
      rasm=ch(vdiod("Uₐ = 200 V")))

# ------------------------------------------------------------------ 10 — murakkablashtirildi
B.asl(10, "murakkablashtirildi", 5, "fzi_100", ["K3", "K6", "K7", "K8"], asl_daraja=2,
      integ="Vakuumdagi tok + zaryadning elektr maydondagi harakati (elektrostatika) + kinematika",
      sabab="Asl savol W = UIt formulasiga qo‘yish edi (2-daraja); asl A va C variantlar (6 000 J, 60 J) asoslanmagan. Endi elektron-nur trubkasidagi nurning og‘diruvchi plastinkalarda burilishi so‘raladi.",
      fizik="Asl javob (600 J) to‘g‘ri edi. Yangi model: plastinkalar ichida elektron gorizontal tekis, tik tekis tezlanuvchan harakatlanadi; chiqqach to‘g‘ri chiziq bo‘ylab uchadi, bu chiziq plastinkalar o‘rtasidan chiqqandek bo‘ladi. Plastinka ichidagi og‘ish 1 mm < d/2, elektron plastinkaga tegmaydi.",
      mat="Yangi javob 1 sm ikki usulda hisoblandi: y = y₁ + tg θ·L va y = (Ul/(2dUₐ))(l/2 + L).",
      savol=("Elektron-nur trubkasida katoddan tezliksiz chiqqan elektronlar 2 kV kuchlanishda tezlashtiriladi. So‘ng nur uzunligi 4 sm, oralig‘i 1 sm "
             "bo‘lgan og‘diruvchi plastinkalar orasidan o‘tadi; plastinkalarga 50 V kuchlanish berilgan. Ekran plastinkalarning chiqish chetidan 18 sm uzoqlikda. "
             "Ekrandagi nuqta qanchaga siljiydi?"),
      ifoda="50*0.04/(2*0.01*2000)*(0.02+0.18)*100", birlik="sm",
      xatolar=[("50*0.04**2/(4*0.01*2000)*100", "faqat plastinkalar ichidagi og‘ishni olish"),
               ("50*0.04/(2*0.01*2000)*0.18*100", "nurni plastinkalar chetidan burilgandek, l/2 ni unutib hisoblash"),
               ("50*0.04/(0.01*2000)*(0.02+0.18)*100", "eUₐ = mv²/2 dagi 2 ni unutish (mv² = eUₐ)")],
      t2="(50*0.04**2/(4*0.01*2000) + 50*0.04/(2*0.01*2000)*0.18)*100",
      y=Y("Uₐ = 2 kV, l = 4 sm, d = 1 sm, U = 50 V, plastinkalar chetidan ekrangacha L = 18 sm.",
          "Ekrandagi nuqtaning siljishi y.",
          "Elektron tezlashtiruvchi maydonda eUₐ = mv²/2 energiya oladi. Plastinkalar orasida tik yo‘nalishda E = U/d maydon ta’sirida tekis tezlanuvchan, gorizontal yo‘nalishda tekis harakatlanadi; chiqqach to‘g‘ri chiziq bo‘ylab ekranga uchadi.",
          "y₁ = eEl²/(2mv²) = Ul²/(4dUₐ); tg θ = Ul/(2dUₐ); y = y₁ + L·tg θ = (Ul/(2dUₐ))(l/2 + L).",
          "tg θ = 50·0,04/(2·0,01·2 000) = 0,05; y₁ = 0,05·0,02 = 0,001 m; y = 0,05·(0,02 + 0,18) = 0,01 m = 1 sm.",
          "Natijada e va m qisqarib ketadi — og‘ish faqat kuchlanishlar va o‘lchamlarga bog‘liq. Shu sababli trubka ekranidagi siljish o‘lchanayotgan U ga chiziqli proporsional (ossillograf g‘oyasi)."),
      rasm=ch(ent(L(120, 108, 160, 108, w=4) + L(120, 132, 160, 132, w=4)
                  + olcham(120, 78, 160, 78, "l", d=(0, -6)) + olcham(176, 108, 176, 132, "d", d=(14, -10))
                  + P("M46 120 L120 120 Q142 120 160 117 L420 75", rang=V_, w=2, dash="6 4")
                  + nuqtali(160, 120, 440, 120) + olcham(450, 120, 450, 75, "y", d=(14, 4))
                  + olcham(160, 222, 420, 222, "L = 18 sm", d=(0, -6))
                  + T(62, 172, "Uₐ = 2 kV", fs=14) + T(140, 172, "U = 50 V", fs=14))))

# ------------------------------------------------------------------ 11 — murakkablashtirildi
B.asl(11, "murakkablashtirildi", 5, "fzi_102", ["K3", "K6", "K7"], asl_daraja=3,
      integ="Gazlarda tok + molekulyar fizika: erkin yugurish yo‘lining bosimga bog‘liqligi",
      sabab="Asl savol bitta bo‘lishdan iborat edi (3-daraja); asl C variant (1,5·10⁶ V/m) asoslanmagan edi. Endi trubka o‘lchami va bosim o‘zgarishi orqali mustaqil razryad kuchlanishi so‘raladi.",
      fizik="Asl javob (3·10⁶ V/m) to‘g‘ri edi. Yangi model: zarbli ionlash sharti eEλ ≥ Wᵢ (soddalashtirilgan); o‘zgarmas temperaturada λ ∝ 1/p.",
      mat="Yangi javob 120 kV ikki usulda hisoblandi.",
      savol=("Gaz razryad trubkasida yassi elektrodlar orasidagi masofa 2 sm. Gazda elektronning erkin yugurish yo‘li 5 μm, molekulaning ionlanish energiyasi 15 eV. "
             "Temperatura o‘zgarmagan holda trubkadagi bosim 2 marta oshirildi. Endi zarbli ionlash boshlanishi uchun elektrodlarga kamida qanday kuchlanish berish kerak? "
             "Maydon bir jinsli deb hisoblansin."),
      ifoda="15/(2.5e-6)*0.02/1000", birlik="kV",
      xatolar=[("15/5e-6*0.02/1000", "bosim o‘zgarganini hisobga olmaslik"),
               ("15/10e-6*0.02/1000", "erkin yugurish yo‘lini bosimga to‘g‘ri proporsional deb olish"),
               ("15/(2.5e-6)*0.2/1000", "2 sm ni 0,2 m deb olish")],
      t2="2*15*0.02/5e-6/1000",
      y=Y("d = 2 sm, λ₁ = 5 μm, Wᵢ = 15 eV, p₂ = 2p₁, T = const.",
          "Zarbli ionlash boshlanadigan eng kichik kuchlanish U.",
          "Elektron bir erkin yugurish yo‘lida maydondan eEλ energiya oladi; ionlash uchun u Wᵢ dan kam bo‘lmasligi kerak. O‘zgarmas temperaturada molekulalar konsentratsiyasi bosimga proporsional, λ esa unga teskari proporsional.",
          "λ₂ = λ₁p₁/p₂; E = Wᵢ/(eλ₂); U = Ed.",
          "λ₂ = 2,5 μm; E = 15 V/2,5·10⁻⁶ m = 6·10⁶ V/m; U = 6·10⁶·0,02 = 1,2·10⁵ V = 120 kV.",
          "Bosim ortishi bilan razryad kuchlanishi ortadi — shu sababli yuqori bosimli gaz yaxshi izolyator. Juda past bosimda esa elektronlar urilishga molekula topa olmay, kuchlanish yana ortadi (Pashen qonuniyati)."),
      rasm=ch(svg2(460, 210,
                   R(60, 60, 340, 70, rx=35, fill=SHISHA, sw=1.5), L(110, 72, 110, 118, w=6), L(350, 72, 350, 118, w=6),
                   L(110, 95, 40, 95), L(350, 95, 420, 95), L(40, 95, 40, 175), L(420, 95, 420, 175),
                   manba(40, 175, 420, 175, nom="U ?", d=(0, -22)), olcham(110, 42, 350, 42, "d = 2 sm", d=(0, -8)),
                   Ar(175, 95, 285, 95, E_, matn="E", dx=10, dy=5, anc="start"), T(230, 122, "gaz: p → 2p", fs=13),
                   T(110, 152, "+", fs=16), T(350, 152, "−", fs=16))))

# ------------------------------------------------------------------ 12 — murakkablashtirildi
B.asl(12, "murakkablashtirildi", 5, "fzi_102", ["K5", "K3", "K8"], asl_daraja=3,
      integ="Nomustaqil gaz razryadi; ionlash kamerasi tajribasi",
      sabab="Asl savol bitta ko‘paytmadan iborat edi (3-daraja). Endi kamera hajmini o‘lchamlardan topish va to‘yinmagan rejimdagi tokdan rekombinatsiya ulushini baholash talab etiladi (tajriba izohi).",
      fizik="Asl javob (16 nA) to‘g‘ri edi. Yangi model: to‘yinish toki I_t = n₀Ve; kichik kuchlanishda ionlarning bir qismi elektrodga yetmay rekombinatsiyalanadi.",
      mat="Yangi javob 75 % ikki usulda hisoblandi.",
      savol=("Ionlash kamerasi yuzi 50 sm² bo‘lgan ikki parallel plastinkadan iborat, ular orasi 2 sm. Nurlanish havoning har sm³ ida har sekundda 10⁹ juft ion hosil qiladi. "
             "Plastinkalarga kichik kuchlanish berilganda zanjirdagi tok 4 nA bo‘ldi. Hosil bo‘lgan ion juftlarining necha foizi rekombinatsiyalanadi? e = 1,6·10⁻¹⁹ C."),
      ifoda="(1-4/(1e9*50*2*1.6e-19*1e9))*100", birlik="%",
      xatolar=[("4/(1e9*50*2*1.6e-19*1e9)*100", "plastinkalarga yetib kelgan ionlar ulushi — rekombinatsiya emas"),
               ("(1-4/(1e9*50*1.6e-19*1e9))*100", "hajmni hisoblashda plastinkalar orasini unutish (V = 50 sm³)"),
               ("(1-4/(2*1e9*50*2*1.6e-19*1e9))*100", "har juft ionni zanjirdan 2e zaryad o‘tkazadi deb olish")],
      t2="100-100*4e-9/(1e9*100*1.6e-19)",
      y=Y("S = 50 sm², d = 2 sm, n₀ = 10⁹ juft/(sm³·s), I = 4 nA, e = 1,6·10⁻¹⁹ C.",
          "Rekombinatsiyalanadigan ion juftlari ulushi.",
          "Har bir hosil bo‘lgan juft elektrodlarga yetib borsa, zanjirdan bitta elementar zaryad o‘tadi (musbat ion bir plastinkaga, manfiy ion ikkinchisiga). To‘yinish toki — barcha juftlar yetib borgandagi tok; undan kichik tok yetib bormaganlar rekombinatsiyalanganini bildiradi.",
          "V = Sd; I_t = n₀Ve; ulush = 1 − I/I_t.",
          "V = 50·2 = 100 sm³; I_t = 10⁹·100·1,6·10⁻¹⁹ = 1,6·10⁻⁸ A = 16 nA. I/I_t = 4/16 = 0,25 ⇒ 75 % rekombinatsiyalanadi.",
          "Kuchlanish oshirilsa, ionlar tezroq yig‘iladi va rekombinatsiyaga ulgurmaydi — tok 16 nA gacha o‘sib to‘xtaydi. Ionlash kameralari dozimetrlarda aynan shu to‘yinish rejimida ishlaydi."),
      rasm=ch(svg2(460, 240,
                   R(140, 60, 200, 8, fill=MET, sw=1.5), R(140, 170, 200, 8, fill=MET, sw=1.5),
                   L(320, 60, 320, 30), L(320, 30, 60, 30), L(320, 178, 320, 210), L(320, 210, 60, 210),
                   manba(60, 30, 60, 210, nom="U", d=(-28, 0)), L(176, 210, 176, 210), asbob(190, 210, "G", r=14),
                   olcham(118, 68, 118, 170, "d", d=(-14, 4)), T(230, 52, "S = 50 sm²", fs=14),
                   *[T(x, y, z, fs=16, rang=S) for x, y, z in ((175, 105, "+"), (205, 140, "−"), (245, 100, "−"),
                                                                (270, 135, "+"), (305, 110, "+"), (220, 160, "+"))],
                   Ar(440, 85, 352, 100, NUR), Ar(440, 120, 352, 120, NUR), Ar(440, 155, 352, 140, NUR),
                   T(405, 72, "nurlanish", fs=13, rang=NUR))))

# ------------------------------------------------------------------ 13 — murakkablashtirildi
B.asl(13, "murakkablashtirildi", 5, "fzi_099", ["K3", "K7", "K8"], asl_daraja=3,
      integ="Yarimo‘tkazgichli diod + tarmoqlangan zanjir (fzi_091)",
      sabab="Asl savol (5 − 0,7)/100 ayirma-bo‘lishdan iborat edi (3-daraja). Endi diodga parallel rezistor qo‘shildi: diod ochiqmi-yo‘qmi, avval tekshirish va tokni tarmoqlarga to‘g‘ri taqsimlash kerak.",
      fizik="Asl javob (43 mA) to‘g‘ri edi. Yangi model: diodsiz R₂ dagi kuchlanish 1,67 V > 0,7 V — demak diod ochiq, uning uchlaridagi kuchlanish 0,7 V da qoladi.",
      mat="Yangi javob 29 mA ikki usulda hisoblandi.",
      savol=("Sxemadagi zanjirda manba kuchlanishi 5 V (ichki qarshiligi hisobga olinmaydi), R₁ = 100 Ω, R₂ = 50 Ω. "
             "Kremniy diodning ochilish kuchlanishi 0,7 V, ochiq holatdagi qarshiligi hisobga olinmaydi. Diod orqali o‘tayotgan tokni toping."),
      ifoda="((5-0.7)/100-0.7/50)*1000", birlik="mA",
      xatolar=[("(5-0.7)/100*1000", "R₂ tarmog‘ini unutib, butun tokni diodga berish"),
               ("5/100*1000", "diodni oddiy sim deb (0 V) olish — R₂ qisqa tutashadi"),
               ("0.7/50*1000", "R₂ dagi tokni diod toki deb olish")],
      t2="(5-0.7)/100*1000-14",
      y=Y("U = 5 V, R₁ = 100 Ω, R₂ = 50 Ω (diodga parallel), U_och = 0,7 V.",
          "Diod toki I_D.",
          "Avval diod ochiqligini tekshiramiz: diod bo‘lmasa R₂ dagi kuchlanish 5·50/150 ≈ 1,67 V > 0,7 V, demak diod ochiladi va R₂ hamda diod uchlaridagi kuchlanish 0,7 V ga «qisiladi».",
          "I = (U − 0,7)/R₁; I₂ = 0,7/R₂; I_D = I − I₂.",
          "I = 4,3/100 = 43 mA; I₂ = 0,7/50 = 14 mA; I_D = 43 − 14 = 29 mA.",
          "Diodli zanjirda avval «diod yopiq» deb faraz qilib, uning uchlaridagi kuchlanishni toping; u ochilish kuchlanishidan katta bo‘lsa — diod ochiq va kuchlanish 0,7 V da qoladi."),
      rasm=ch(svg2(480, 240,
                   manba(60, 50, 60, 200, nom="5 V", d=(-36, 0)), rezistor(60, 50, 240, 50, nom="R₁ = 100 Ω", d=(0, -20)),
                   L(240, 50, 380, 50), diod(240, 50, 240, 200, nom="D", d=(-26, 0)),
                   rezistor(380, 50, 380, 200, nom="R₂ = 50 Ω", d=(48, 0)), L(380, 200, 60, 200),
                   tugun(240, 50), tugun(240, 200),
                   A(255, 145, 255, 175, rang=I_, matn="I", dx=8, dy=-6, anc="start"))))

# ------------------------------------------------------------------ 14 — murakkablashtirildi
B.asl(14, "murakkablashtirildi", 4, "fzi_099", ["K1", "K3", "K8"], asl_daraja=2,
      sabab="Asl savol bitta bo‘lish edi (2-daraja); asl A va D variantlar asoslanmagan. Endi toza kremniydagi ikki xil tashuvchi (elektron va kovak) va kirishmali kremniy o‘tkazuvchanligi solishtiriladi.",
      fizik="Asl javob (5·10²² m⁻³) to‘g‘ri edi. Yangi model: σ = e(nμₙ + pμₚ); harakatchanliklar teng deb olingan; kirishmali kristallda kovaklar ulushi juda kichik.",
      mat="Yangi javob 2,5·10⁶ ikki usulda hisoblandi.",
      savol=("Toza kremniyda erkin elektronlar konsentratsiyasi ham, kovaklar konsentratsiyasi ham 10¹⁶ m⁻³ ga teng; kremniy atomlari konsentratsiyasi 5·10²⁸ m⁻³. "
             "Kremniyning har million atomiga bitta mishyak atomi kiritildi; har mishyak atomi bitta erkin elektron beradi. "
             "Kristallning solishtirma o‘tkazuvchanligi necha marta ortadi? Elektron va kovaklarning harakatchanligi bir xil deb hisoblansin."),
      ifoda="(5e28/1e6)/(2*1e16)", birlik="marta",
      xatolar=[("(5e28/1e6)/1e16", "toza kremniyda kovaklarning ham tok tashishini unutish"),
               ("1e6", "«million» ni o‘tkazuvchanlik nisbati deb olish"),
               ("5e28/(2*1e16)", "kremniyning barcha atomlari elektron beradi deb olish")],
      t2="5e22/(1e16+1e16)",
      y=Y("nᵢ = pᵢ = 10¹⁶ m⁻³, N_Si = 5·10²⁸ m⁻³, kirishma ulushi 10⁻⁶, har As atomi 1 elektron beradi, μₙ = μₚ.",
          "Solishtirma o‘tkazuvchanlikning ortishi σ₂/σ₁.",
          "Toza yarimo‘tkazgichda tokni elektronlar va kovaklar teng miqdorda tashiydi. Besh valentli mishyak — donor kirishma: n-tur yarimo‘tkazgich hosil bo‘ladi, erkin elektronlar soni keskin ortadi.",
          "σ = e(nμₙ + pμₚ); n_d = N_Si·10⁻⁶; σ₂/σ₁ ≈ n_d/(nᵢ + pᵢ).",
          "n_d = 5·10²⁸/10⁶ = 5·10²² m⁻³. σ₁ ∝ 10¹⁶ + 10¹⁶ = 2·10¹⁶; σ₂ ∝ 5·10²². Nisbat 5·10²²/2·10¹⁶ = 2,5·10⁶ marta.",
          "Atomlarning milliondan bir qismi o‘tkazuvchanlikni millionlab marta oshiradi — yarimo‘tkazgich texnikasi aynan shu sezgirlikka asoslangan. Kirishmali kristallda kovaklar soni hatto kamayadi, ularning hissasi e’tiborga olinmaydi."),
      rasm=ch(svg2(460, 230,
                   *[L(80 + 90 * i, 50, 80 + 90 * i, 190, w=1.5, rang=MET) for i in range(4)],
                   *[L(80, 50 + 70 * j, 350, 50 + 70 * j, w=1.5, rang=MET) for j in range(3)],
                   *[C(80 + 90 * i, 50 + 70 * j, 20, fill=JISM) + T(80 + 90 * i, 55 + 70 * j, "Si", fs=14)
                     for i in range(4) for j in range(3) if (i, j) != (2, 1)],
                   C(260, 120, 20, fill="#FDF1DC", rang=U2) + T(260, 125, "As", fs=14, b=True),
                   C(298, 96, 6, fill=V_, rang=V_), T(312, 92, "e", anc="start", fs=14, rang=V_),
                   T(395, 120, "n-tur", anc="start", fs=14))))

# ------------------------------------------------------------------ 15 — tahrirlandi
B.asl(15, "tahrirlandi", 4, "fzi_098", ["K4", "K1", "K8"], asl_daraja=4, t2="(56-40)/100/40",
      sabab="Asl B variant (0,04 K⁻¹) hech qanday tipik xatoga mos kelmaydi; o‘rniga temperatura farqiga bo‘lishni unutish xatosi (0,4 K⁻¹) qo‘yildi; variantlar kamayish tartibida.",
      fizik="Grafik va javob mos: R(0) = 40 Ω, R(100) = 56 Ω, R(120) = 59,2 Ω — chiziqli bog‘lanish, α = 0,004 K⁻¹.",
      mat=f"{TO}: 0,004 K⁻¹; ikkinchi usul — boshqa nuqtadan: (59,2 − 40)/(40·120) = 0,004.",
      var={"A": "0,4 K⁻¹", "B": "0,16 K⁻¹", "C": "4·10⁻³ K⁻¹", "D": "2,86·10⁻³ K⁻¹"}, kalit="C",
      y=Y("Grafikdan: t = 0 °C da R₀ = 40 Ω, t = 100 °C da R = 56 Ω.",
          "Qarshilikning temperatura koeffitsiyenti α.",
          "Metall qarshiligi temperaturaga chiziqli bog‘liq: R = R₀(1 + αt); α — qarshilikning 1 K ga nisbiy o‘zgarishi.",
          "α = (R − R₀)/(R₀t).",
          "α = (56 − 40)/(40·100) = 16/4 000 = 0,004 K⁻¹.",
          "Grafik qiyaligi (ΔR/Δt = 0,16 Ω/K) — bu R₀α ko‘paytma; α ni olish uchun uni R₀ ga bo‘lish kerak. Ikkinchi nuqta bilan tekshirish grafik chiziqli ekanini ham tasdiqlaydi."),
      xato={"A": "qarshilikning nisbiy o‘zgarishi (56 − 40)/40 ni temperatura farqiga bo‘lmaslik",
            "B": "grafik qiyaligi ΔR/Δt ni α deb olish",
            "D": "maxrajga boshlang‘ich emas, oxirgi qarshilikni qo‘yish: 16/(56·100)"})

# ------------------------------------------------------------------ 16 — tahrirlandi
B.asl(16, "tahrirlandi", 4, "fzi_101", ["K4", "K1", "K2"], asl_daraja=4, t2="3.3e-7*(4*2*3600/2)*1000",
      integ="Grafik tahlil: zaryad — I(t) grafigi ostidagi yuza (fzi_089)",
      sabab="Asl B variant (2,38 g) aniq xatoga mos kelmaydi; o‘rniga grafikning butun oralig‘i (2,5 soat) bo‘yicha o‘rtacha tokni 2 A deb olish xatosi (5,94 g) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Grafik va javob mos: tok 2 soatda 4 A dan 0 gacha chiziqli kamayadi, keyin nol.",
      mat=f"{TO}: 4,75 g; ikkinchi usul — o‘rtacha tok 2 A × 7 200 s.",
      var={"A": "0,0792 g", "B": "4,75 g", "C": "5,94 g", "D": "9,5 g"}, kalit="B",
      y=Y("I(t) grafigi: t = 0 da 4 A, t = 2 soatda 0 (chiziqli), keyin 0; k = 3,3·10⁻⁷ kg/C.",
          "Katodda ajralgan mis massasi m.",
          "O‘zgaruvchan tokda o‘tgan zaryad I(t) grafigi ostidagi yuzaga teng; massa zaryadga proporsional (Faradeyning birinchi qonuni).",
          "q = ½·I₀·t; m = kq.",
          "q = ½·4·7 200 = 14 400 C; m = 3,3·10⁻⁷·14 400 ≈ 4,75·10⁻³ kg = 4,75 g.",
          "Tok nolga tushgandan keyingi oraliq zaryad qo‘shmaydi — o‘rtacha tokni faqat tok oqqan vaqt bo‘yicha olish kerak."),
      xato={"A": "vaqtni sekund o‘rniga minutda olish (120 min)",
            "C": "o‘rtacha tokni 2 A deb, uni grafikning butun oralig‘iga (2,5 soat) ko‘paytirish",
            "D": "boshlang‘ich tokni (4 A) butun 2 soatga ko‘paytirish"})

# ------------------------------------------------------------------ 17 — murakkablashtirildi
B.asl(17, "murakkablashtirildi", 5, "fzi_101", ["K5", "K6", "K3", "K8"], asl_daraja=3,
      integ="Elektroliz + ideal gaz (fzi_061) + suvning kimyoviy tarkibi; Gofman apparati tajribasi",
      sabab="Asl savol bitta formulaga qo‘yish edi (3-daraja); asl D variant (4,18 l) asoslanmagan. Endi o‘lchangan umumiy gaz hajmidan tok kuchini tiklash talab etiladi — vodorod va kislorod ulushlari, molekulalar va elektronlar soni birga ko‘riladi.",
      fizik="Asl javob (0,418 l) to‘g‘ri edi. Yangi model: 2H₂O → 2H₂ + O₂; har H₂ molekulasi uchun 2 elektron, gazlar hajmi 2 : 1.",
      mat="Yangi javob 1,61 A ikki usulda hisoblandi (vodorod va kislorod bo‘yicha).",
      savol=("Suv elektrolizi Gofman apparatida o‘tkazildi. 10 minutda ikkala naychada jami 168 ml gaz (normal sharoitga keltirilgan) yig‘ildi. "
             "Zanjirdagi tok kuchini toping. F = 96 500 C/mol, normal sharoitda 1 mol gaz hajmi 22,4 l."),
      ifoda="0.168/22.4*2/3*2*96500/600", birlik="A",
      xatolar=[("0.168/22.4*2*96500/600", "umumiy hajmni faqat vodorod deb olish"),
               ("0.168/22.4*2/3*96500/600", "vodorodni bir valentli atom deb, H₂ molekula ekanini unutish"),
               ("0.168/22.4*96500/600", "umumiy gaz miqdorining har moliga bitta mol elektron deb olish")],
      t2="(0.168/3/22.4)*4*96500/600",
      y=Y("V = 168 ml = 0,168 l (H₂ + O₂, n.sh.), t = 10 min = 600 s, F = 96 500 C/mol, V_m = 22,4 l/mol.",
          "Tok kuchi I.",
          "Suv parchalanganda vodorod hajmi kisloroddan 2 marta ko‘p (2H₂O → 2H₂ + O₂). Katodda har H₂ molekulasi uchun 2 elektron kerak (2H⁺ + 2e → H₂).",
          "ν = V/V_m; ν(H₂) = (2/3)ν; q = 2ν(H₂)F; I = q/t.",
          "ν = 0,168/22,4 = 7,5·10⁻³ mol; ν(H₂) = 5·10⁻³ mol; q = 2·5·10⁻³·96 500 = 965 C; I = 965/600 ≈ 1,61 A. Tekshirish: O₂ — 2,5·10⁻³ mol, har molekula 4 elektron: 4·2,5·10⁻³·96 500 = 965 C.",
          "Tokni ikki gaz bo‘yicha alohida hisoblab, natijalar mos kelishini tekshiring — bu stexiometriyani to‘g‘ri tushunganingizni tasdiqlaydi."),
      rasm=ch(svg2(460, 300,
                   idish(100, 110, 260, 130, 120, fill=SUYUQ),
                   R(140, 50, 40, 170, fill=SUYUQ, sw=1.5), R(141, 51, 38, 50, fill="#fff", sw=0),
                   R(280, 50, 40, 170, fill=SUYUQ, sw=1.5), R(281, 51, 38, 90, fill="#fff", sw=0),
                   R(155, 180, 10, 40, fill=MET, sw=1.5), R(295, 180, 10, 40, fill=MET, sw=1.5),
                   L(160, 220, 160, 270), L(300, 220, 300, 270), manba(160, 270, 300, 270),
                   T(160, 42, "1", fs=14), T(300, 42, "2", fs=14), T(160, 80, "gaz", fs=12), T(300, 100, "gaz", fs=12),
                   T(400, 200, "t = 10 min", fs=13), T(400, 150, "V₁ + V₂ =", anc="middle", fs=13),
                   T(400, 170, "168 ml", fs=13), A(110, 262, 140, 262, rang=I_, matn="I", dx=6, dy=-6, anc="start"))))

# ------------------------------------------------------------------ 18 — murakkablashtirildi
B.asl(18, "murakkablashtirildi", 5, "fzi_101", ["K5", "K4", "K3", "K8"], asl_daraja=3,
      integ="Elektroliz + to‘liq zanjir uchun Om qonuni (fzi_096); o‘lchov natijalarini tahlil qilish",
      sabab="Asl savol tayyor qutblanish EYuK i bilan bitta bo‘lishdan iborat edi (3-daraja). Endi vanna parametrlari ikki o‘lchovdan tiklanadi: VAX chiziqli, lekin koordinata boshidan o‘tmaydi.",
      fizik="Asl javob (9 A) to‘g‘ri edi. Yangi model: vanna uchun U = ε_q + IR; ikki o‘lchovdan R = ΔU/ΔI = 0,5 Ω, ε_q = 1,5 V.",
      mat="Yangi javob 9 A ikki usulda hisoblandi.",
      savol=("Elektrolitik vannaga 2 V kuchlanish berilganda ampermetr 1 A, 4 V berilganda 5 A ko‘rsatdi. "
             "Vannaga 6 V kuchlanish berilsa, ampermetr qanday tokni ko‘rsatadi? Vanna qarshiligi va qutblanish EYuK i o‘zgarmas deb hisoblansin."),
      ifoda="(6-(2-1*(4-2)/(5-1)))/((4-2)/(5-1))", birlik="A",
      xatolar=[("6/2*1", "vannani oddiy rezistor deb, birinchi o‘lchovdan R = 2 Ω olish"),
               ("6/(4/5)", "vannani oddiy rezistor deb, ikkinchi o‘lchovdan R = 0,8 Ω olish"),
               ("6/((4-2)/(5-1))", "qarshilikni ΔU/ΔI dan to‘g‘ri topib, qutblanish EYuK ini unutish")],
      t2="5+(6-4)/((4-2)/(5-1))",
      y=Y("U₁ = 2 V da I₁ = 1 A; U₂ = 4 V da I₂ = 5 A; U₃ = 6 V.",
          "U₃ dagi tok I₃.",
          "Elektroliz paytida elektrodlarda tokka qarshi qutblanish EYuK i ε_q hosil bo‘ladi; vanna uchun U = ε_q + IR — chiziqli, lekin koordinata boshidan o‘tmaydigan bog‘lanish.",
          "R = (U₂ − U₁)/(I₂ − I₁); ε_q = U₁ − I₁R; I₃ = (U₃ − ε_q)/R.",
          "R = 2/4 = 0,5 Ω; ε_q = 2 − 0,5 = 1,5 V; I₃ = (6 − 1,5)/0,5 = 9 A. Tekshirish: har 2 V qo‘shilganda tok 4 A ortadi: 5 + 4 = 9 A.",
          "U/I nisbati har o‘lchovda har xil chiqsa (2 Ω va 0,8 Ω), element Om qonuniga sof bo‘ysunmaydi — qiyalik R ni, chiziqning U o‘qini kesishi esa ε_q ni beradi. 1,5 V dan kichik kuchlanishda elektroliz bormaydi."),
      rasm=ch(svg2(460, 260,
                   L(60, 50, 60, 120), manba(60, 50, 200, 50, nom="U", d=(0, -28)), L(200, 50, 286, 50), asbob(300, 50, "A"),
                   L(314, 50, 420, 50), L(420, 50, 420, 120), L(60, 120, 200, 120), L(420, 120, 280, 120),
                   L(200, 120, 200, 150), L(280, 120, 280, 150), tugun(200, 120), tugun(280, 120),
                   L(200, 85, 226, 85), asbob(240, 85, "V"), L(254, 85, 280, 85), L(200, 85, 200, 120), L(280, 85, 280, 120),
                   idish(170, 160, 140, 80, 62, fill=SUYUQ), R(195, 150, 10, 80, fill=MET, sw=1.5), R(275, 150, 10, 80, fill=MET, sw=1.5),
                   T(240, 232, "vanna", fs=13, rang=U1), A(70, 60, 70, 100, rang=I_, matn="I", dx=8, dy=0, anc="start"))))

# ------------------------------------------------------------------ 19 — tahrirlandi
B.asl(19, "tahrirlandi", 4, "fzi_098", ["K1", "K6", "K8"], asl_daraja=4,
      integ="Qarshilik (fzi_090) + zichlik (fzi_015); texnik qo‘llanish",
      t2="10*(2700/8900)*(2.8/1.7)",
      sabab="Asl C variant (10 kg — massalar teng) asoslanmagan; o‘rniga kesim yuzalari nisbatini teskari olish xatosi (1,84 kg) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: R va l teng ⇒ S ∝ ρ_el; m = dSl.",
      mat=f"{TO}: 5,0 kg; ikkinchi usul — m_Al/m_Cu = (ρ_Al·d_Al)/(ρ_Cu·d_Cu) ≈ 0,4997.",
      var={"A": "1,84 kg", "B": "3,03 kg", "C": "5 kg", "D": "16,5 kg"}, kalit="C",
      y=Y("l va R bir xil; m_Cu = 10 kg; ρ_Cu = 1,7·10⁻⁸ Ω·m, ρ_Al = 2,8·10⁻⁸ Ω·m; d_Cu = 8 900 kg/m³, d_Al = 2 700 kg/m³.",
          "Alyuminiy sim massasi m_Al.",
          "R = ρl/S: uzunlik va qarshilik teng bo‘lsa, kesim yuzasi solishtirma qarshilikka proporsional. Massa — zichlik × hajm (S·l).",
          "S_Al/S_Cu = ρ_Al/ρ_Cu; m_Al/m_Cu = (d_Al·S_Al)/(d_Cu·S_Cu).",
          "S_Al/S_Cu = 2,8/1,7 ≈ 1,65; m_Al = 10·(2 700/8 900)·1,65 ≈ 5,0 kg.",
          "Alyuminiy sim 1,65 marta yo‘g‘on, lekin 2 marta yengil — elektr uzatish liniyalarida alyuminiy ishlatilishining fizik sababi."),
      xato={"A": "kesim yuzalari nisbatini teskari olish: S_Al/S_Cu = 1,7/2,8",
            "B": "faqat zichliklar nisbatini olish — kesim yuzalari farqini unutish",
            "D": "faqat solishtirma qarshiliklar nisbatini olish — zichlikni unutish"},
      rasm=ch(svg2(460, 210,
                   R(60, 52, 240, 10, fill="#E9B98F", sw=1.5), R(60, 112, 240, 16, fill=JISM, sw=1.5),
                   T(312, 62, "mis, 10 kg", anc="start", fs=14), T(312, 125, "alyuminiy, m ?", anc="start", fs=14),
                   olcham(60, 165, 300, 165, "l (bir xil)", d=(0, -8)), T(180, 195, "R bir xil", fs=14))))

# ------------------------------------------------------------------ 20
B.asl(20, "saqlandi", 5, "fzi_100", ["K6", "K3", "K7"], asl_daraja=5,
      t2="(0.01/1.6e-19)*sqrt(2*9.1e-31*1.6e-19*100)",
      integ="Vakuumdagi tok + impuls (fzi_032) + energiya",
      fizik="Model to‘g‘ri: noelastik yutilishda kuch = sekundiga keladigan impuls; relyativistik tuzatish 100 V da ahamiyatsiz.",
      mat=f"{TO}: 3,37·10⁻⁷ N; ikkinchi usul — F = I√(2mU/e).",
      y=Y("U = 100 V, I = 10 mA, e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg; elektronlar anodda yutiladi.",
          "Elektronlar oqimining anodga bosim kuchi F.",
          "Elektron maydonda eU energiya olib anodga uriladi; to‘liq yutilganda impulsi nolga tushadi. Kuch — vaqt birligida anodga uzatilgan impuls.",
          "p = √(2meU); N = I/e; F = Np = I√(2mU/e).",
          "p = √(2·9,1·10⁻³¹·1,6·10⁻¹⁹·100) ≈ 5,40·10⁻²⁴ kg·m/s; N = 6,25·10¹⁶ s⁻¹; F ≈ 3,37·10⁻⁷ N.",
          "Bosim kuchi juda kichik, lekin anodning qizishi (P = UI = 1 W) sezilarli — elektron oqimi energiyani impulsga nisbatan ancha samarali uzatadi."),
      xato={"A": "impulsni √(meU) deb, formuladagi 2 ni unutish",
            "B": "elektronlarni anoddan elastik qaytadi deb, impuls o‘zgarishini 2p olish",
            "C": "quvvat UI = 1 W ni kuch deb yozish"},
      rasm=ch(vdiod("Uₐ = 100 V", T(300, 64, "10 mA", fs=14, rang=I_))))

# ------------------------------------------------------------------ 21
B.asl(21, "saqlandi", 4, "fzi_101", ["K1", "K6", "K2"], asl_daraja=4, t2="(6.35/(63.5/2))*108",
      fizik="Model to‘g‘ri: ketma-ket vannalardan bir xil zaryad o‘tadi; massalar kimyoviy ekvivalentlarga proporsional.",
      mat=f"{TO}: 21,6 g; ikkinchi usul — q = 6,35·2·96 500/63,5 = 19 300 C, m_Ag = 108·19 300/96 500 = 21,6 g.",
      y=Y("Vannalar ketma-ket; m_Cu = 6,35 g; Cu: 63,5 g/mol, n = 2; Ag: 108 g/mol, n = 1.",
          "Ajralgan kumush massasi m_Ag.",
          "Ketma-ket ulangan vannalardan bir xil zaryad o‘tadi; Faradeyning ikkinchi qonuniga ko‘ra ajralgan massalar kimyoviy ekvivalentlar (M/n) nisbatida bo‘ladi.",
          "m_Ag/m_Cu = (M_Ag/n_Ag)/(M_Cu/n_Cu).",
          "m_Ag = 6,35·108/31,75 = 21,6 g. Tekshirish: 6,35 g mis 0,2 mol ekvivalent, kumush ham 0,2 mol: 0,2·108 = 21,6 g.",
          "Kumushli vanna (kulonmetr) tarixan zaryadni o‘lchash etaloni bo‘lgan — ketma-ket ulangan har qanday vannadagi massani shu bilan solishtirish mumkin."),
      xato={"B": "nisbatni teskari olish: 6,35·31,75/108",
            "C": "valentlikni hisobga olmay, faqat molyar massalar nisbatini olish",
            "D": "valentlik bilan ikki marta tuzatish kiritish (6,35·108·2/31,75)"},
      rasm=ch(svg2(480, 270,
                   idish(40, 110, 160, 120, 92, fill=SUYUQ), idish(280, 110, 160, 120, 92, fill=SUYUQ),
                   R(75, 95, 10, 120, fill=MET, sw=1.5), R(155, 95, 10, 120, fill=MET, sw=1.5),
                   R(315, 95, 10, 120, fill=MET, sw=1.5), R(395, 95, 10, 120, fill=MET, sw=1.5),
                   L(80, 95, 80, 40), L(400, 95, 400, 40), manba(80, 40, 400, 40),
                   L(160, 95, 160, 75), L(160, 75, 320, 75), L(320, 75, 320, 95),
                   T(120, 210, "CuSO₄", fs=14, rang=U1), T(360, 210, "AgNO₃", fs=14, rang=U1),
                   T(120, 258, "1-vanna: 6,35 g Cu", fs=13), T(360, 258, "2-vanna", fs=13),
                   A(90, 48, 90, 80, rang=I_, matn="I", dx=6, dy=-4, anc="start"))))

# ------------------------------------------------------------------ 22 — murakkablashtirildi
B.asl(22, "murakkablashtirildi", 5, "fzi_101", ["K5", "K6", "K8"], asl_daraja=3,
      integ="Faradeyning birlashgan qonuni + tok bo‘yicha FIK; texnologik jarayon (xromlash)",
      sabab="Asl savol m = MIt/(nF) ga qo‘yish edi (3-daraja). Endi o‘lchangan massadan tok bo‘yicha FIK topiladi: xromlashda tokning katta qismi vodorod ajralishiga sarflanadi — real texnologik holat.",
      fizik="Asl javob (3,23 g) to‘g‘ri edi. Yangi model: nazariy massa m_n = MIt/(nF); η = m/m_n.",
      mat="Yangi javob 15 % ikki usulda hisoblandi.",
      savol=("Xromlash vannasidan 30 minut davomida 10 A tok o‘tib, katodda 0,485 g xrom ajraldi. Tokning necha foizi xrom ajratishga sarflangan? "
             "Xromning molyar massasi 52 g/mol, valentligi 3, F = 96 500 C/mol."),
      ifoda="0.485e-3/(0.052/(3*96500)*10*1800)*100", birlik="%",
      xatolar=[("0.485e-3/(0.052/(2*96500)*10*1800)*100", "xromni ikki valentli deb olish"),
               ("0.485e-3/(0.052/96500*10*1800)*100", "valentlikni hisobga olmaslik"),
               ("100-0.485e-3/(0.052/(3*96500)*10*1800)*100", "foydali emas, isrof bo‘lgan ulushni topish")],
      t2="(0.485e-3*3*96500/0.052)/(10*1800)*100",
      y=Y("t = 30 min = 1 800 s, I = 10 A, m = 0,485 g, M = 52 g/mol, n = 3, F = 96 500 C/mol.",
          "Tok bo‘yicha FIK η.",
          "Faradeyning birlashgan qonuni butun zaryad xrom ajratganda chiqadigan nazariy massani beradi; amalda zaryadning bir qismi katodda vodorod ajratishga ketadi.",
          "m_n = MIt/(nF); η = m/m_n (yoki η = q_f/q, q_f = mnF/M).",
          "m_n = 0,052·10·1 800/(3·96 500) ≈ 3,23·10⁻³ kg = 3,23 g. η = 0,485/3,23 ≈ 0,15 = 15 %.",
          "FIK ni ikki usulda — massalar va zaryadlar nisbati orqali — tekshiring. Xromlashda FIK haqiqatan 10–20 % atrofida bo‘ladi; nikellash va mislashda esa 90 % dan yuqori."),
      rasm=ch(elz("xromlash eritmasi", "anod", "buyum (katod)", al="I = 10 A",
                  qosh=T(372, 150, "t = 30 min", anc="start", fs=14) + T(372, 175, "m = 0,485 g", anc="start", fs=14))))

# ------------------------------------------------------------------ 23
B.asl(23, "saqlandi", 5, "fzi_103", ["K6", "K3", "K7"], asl_daraja=5, t2="(1e-3/(1e-3/96500))/((12-2)/(1+2))/3600",
      integ="Elektroliz (fzi_101) + to‘liq zanjir uchun Om qonuni (fzi_096) + qutblanish EYuK i",
      fizik="Model to‘g‘ri: qutblanish EYuK i manba EYuK iga qarshi; 1 g vodorod — 1 mol H atomi — 1 mol elektron.",
      mat=f"{TO}: 8,04 soat; ikkinchi usul — m = MIt/(nF), M(H₂) = 2 g/mol, n = 2.",
      y=Y("ε = 12 V, r = 1 Ω, vanna: R = 2 Ω, ε_q = 2 V; m = 1 g H₂; F = 96 500 C/mol.",
          "Elektroliz vaqti t.",
          "Zanjirda manba EYuK iga vannadagi qutblanish EYuK i qarshi ta’sir qiladi; vodorod miqdori o‘tgan zaryad bilan aniqlanadi.",
          "I = (ε − ε_q)/(r + R); q = mnF/M; t = q/I.",
          "I = 10/3 ≈ 3,33 A; q = 1·2·96 500/2 = 96 500 C; t = 96 500/3,33 ≈ 28 950 s ≈ 8,04 soat.",
          "Qutblanish EYuK i tokni kamaytiradi va vaqtni uzaytiradi; uni hisobga olmaslik javobni 17 % ga noto‘g‘ri qiladi."),
      xato={"B": "1 g ni 0,5 mol H₂ deb olib, har molekula 2 elektron talab qilishini unutish",
            "C": "qutblanish EYuK ini hisobga olmaslik: I = 12/3 = 4 A",
            "D": "1 g vodorodni 1 mol H₂ deb, 2 mol elektron hisoblash"},
      rasm=ch(elz("H₂O (+ H₂SO₄)", "anod", "katod", ml="ε = 12 V, r = 1 Ω",
                  qosh=T(372, 150, "R = 2 Ω", anc="start", fs=14) + T(372, 175, "qutblanish", anc="start", fs=13) + T(372, 193, "EYuK: 2 V", anc="start", fs=13))))

# ------------------------------------------------------------------ 24
B.asl(24, "saqlandi", 4, "fzi_098", ["K1", "K3", "K8"], asl_daraja=4, t2="100*(110/220)**2/0.7",
      integ="Metall qarshiligining temperaturaga bog‘liqligi + quvvat (fzi_095)",
      fizik="Model to‘g‘ri: past kuchlanishda tola sovuqroq, qarshilik kichik — quvvat U² ga proporsional emas.",
      mat=f"{TO}: 35,7 W; ikkinchi usul — P = P_nom(U/U_nom)²/0,7.",
      y=Y("U_nom = 220 V, P_nom = 100 W, U = 110 V, R = 0,7·R_nom.",
          "110 V dagi quvvat P.",
          "Quvvat P = U²/R; tolaning qarshiligi temperatura bilan o‘zgaradi, shuning uchun nominal qarshilikni o‘zgarmas deb olib bo‘lmaydi.",
          "R_nom = U_nom²/P_nom; R = 0,7R_nom; P = U²/R.",
          "R_nom = 484 Ω; R = 338,8 Ω; P = 12 100/338,8 ≈ 35,7 W.",
          "Kuchlanish ikki marta kamayganda quvvat 4 marta emas, taxminan 2,8 marta kamayadi — metall qarshiligining temperaturaga bog‘liqligi natijasi."),
      xato={"A": "qarshilik kamayganda quvvat ham kamayadi deb, 25 W ni 0,7 ga ko‘paytirish",
            "B": "qarshilikni o‘zgarmas deb olish: 100/4",
            "C": "quvvatni kuchlanishga chiziqli proporsional deb olish"},
      rasm=ch(zanjir_lampa("110 V", T(305, 115, "220 V, 100 W", anc="end", fs=14)
                           + T(305, 140, "R = 0,7·R(nom)", anc="end", fs=14))))

# ------------------------------------------------------------------ 25 — tahrirlandi
B.asl(25, "tahrirlandi", 4, "fzi_103", ["K6", "K1", "K2"], asl_daraja=4, t2="(100*5e-3)*60/(400*0.01)",
      integ="Vakuumdagi tok (fzi_100) + issiqlik miqdori (fzi_073)",
      sabab="Asl C variant (15 K) hech qanday tipik xatodan kelib chiqmaydi; o‘rniga massani grammda qoldirish xatosi (0,0075 K) qo‘yildi; variantlar o‘sish tartibida.",
      fizik="Model to‘g‘ri: elektronlarning kinetik energiyasi anodda to‘liq issiqlikka aylanadi.",
      mat=f"{TO}: 7,5 K; ikkinchi usul — sekundiga N = I/e ta elektron, har biri eU energiya: P = UI.",
      var={"A": "0,0075 K", "B": "0,125 K", "C": "7,5 K", "D": "450 K"}, kalit="C",
      y=Y("Uₐ = 100 V, I = 5 mA, m = 10 g, c = 400 J/(kg·K), t = 1 min; issiqlik uzatilmaydi.",
          "Anodning qizish ΔT.",
          "Anodga urilgan elektronlar maydondan olgan kinetik energiyasini anodga beradi; bu energiya anodni isitadi.",
          "P = UI; Q = Pt = cmΔT.",
          "P = 100·5·10⁻³ = 0,5 W; Q = 0,5·60 = 30 J; ΔT = 30/(400·0,01) = 7,5 K.",
          "Kuchli lampalarda anod qizib ketmasligi uchun u qoraytiriladi va qanotchalar bilan ta’minlanadi — nurlanish orqali sovitish kuchayadi."),
      xato={"A": "massani grammda qoldirish: 30/(400·10)",
            "B": "bir minut o‘rniga bir sekunddagi qizish",
            "D": "bir minut o‘rniga bir soatdagi qizish"},
      rasm=ch(vdiod("Uₐ = 100 V", T(300, 64, "5 mA", fs=14, rang=I_) + T(272, 108, "m = 10 g", anc="start", fs=13))))

# ------------------------------------------------------------------ 26 — tahrirlandi
B.asl(26, "tahrirlandi", 4, "fzi_101", ["K3", "K1", "K8"], asl_daraja=4, t2="(5.59e-3/1.118e-6)/(0.8*5)/60",
      integ="Faradey qonuni + tok bo‘yicha FIK (fzi_041)",
      sabab="Asl C variant (26 min) tipik xatoga mos kelmaydi; o‘rniga sekundda chiqqan natijani minut deb yozish xatosi (1 250 min) qo‘yildi.",
      fizik="Model to‘g‘ri: foydali tok 0,8·5 = 4 A.", mat=f"{TO}: 20,8 min; ikkinchi usul — q = m/k = 5 000 C, t = q/(ηI).",
      var={"C": "20,8 min", "D": "1 250 min"}, kalit="C",
      y=Y("η = 0,8, I = 5 A, m = 5,59 g, k = 1,118·10⁻⁶ kg/C.",
          "Kumushlash vaqti t.",
          "Massa faqat foydali zaryadga proporsional (Faradeyning birinchi qonuni); tokning qolgan qismi yon jarayonlarga sarflanadi.",
          "m = kηIt ⇒ t = m/(kηI).",
          "q_f = 5,59·10⁻³/1,118·10⁻⁶ = 5 000 C; t = 5 000/(0,8·5) = 1 250 s ≈ 20,8 min.",
          "FIK < 1 bo‘lsa, kerakli vaqt doim ortadi: unga bo‘lish kerak, ko‘paytirish emas."),
      xato={"A": "FIK ga bo‘lish o‘rniga ko‘paytirish: 16,7·0,8",
            "B": "FIK ni hisobga olmaslik",
            "D": "1 250 s ni minut deb yozish"},
      rasm=ch(elz("AgNO₃", "anod (Ag)", "buyum", al="I = 5 A",
                  qosh=T(372, 150, "η = 80 %", anc="start", fs=14) + T(372, 175, "m = 5,59 g", anc="start", fs=14))))

# ------------------------------------------------------------------ 27 — murakkablashtirildi
B.asl(27, "murakkablashtirildi", 5, "fzi_100", ["K3", "K6", "K7"], asl_daraja=2,
      integ="Vakuumdagi tok + elektronning energiyasi; tok kuchining mikroskopik ma’nosi (fzi_089)",
      sabab="Asl savol N = I/e ga qo‘yish edi (2-daraja). Endi nurning ma’lum uzunlikdagi qismida bir paytda turgan elektronlar soni so‘raladi: tok, tezlik va uchish vaqti birlashtiriladi.",
      fizik="Asl javob (2·10¹⁵) to‘g‘ri edi. Yangi model: N = I·τ/e, τ = L/v; v = √(2eU/m) (2,5 kV da relyativistik tuzatish < 0,5 %).",
      mat="Yangi javob 1,35·10⁷ ta ikki usulda hisoblandi.",
      savol=("Elektron-nur trubkasida elektronlar katoddan tezliksiz chiqib, 2,5 kV kuchlanishda tezlashtiriladi; nur toki 0,32 mA. "
             "Anoddan ekrangacha masofa 20 sm, bu oraliqda elektronlar tekis harakatlanadi. Shu oraliqda har onda nechta elektron bo‘ladi? "
             "e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg."),
      ifoda="0.32e-3*0.2/(1.6e-19*sqrt(2*1.6e-19*2500/9.1e-31))", birlik="ta",
      xatolar=[("0.32e-3*0.2/(1.6e-19*sqrt(1.6e-19*2500/9.1e-31))", "tezlikni topishda eU = mv²/2 dagi 2 ni unutish"),
               ("0.32e-3/1.6e-19", "sekundiga ekranga uriladigan elektronlar soni — so‘ralgan kattalik emas"),
               ("0.32e-3*0.2/(1.6e-19*3e8)", "elektronlarni yorug‘lik tezligida harakatlanadi deb olish")],
      t2="(0.32e-3/1.6e-19)*(0.2/sqrt(2*1.6e-19*2500/9.1e-31))",
      y=Y("U = 2,5 kV, I = 0,32 mA, L = 20 sm, e = 1,6·10⁻¹⁹ C, mₑ = 9,1·10⁻³¹ kg.",
          "Anod va ekran orasidagi nurdagi elektronlar soni N.",
          "Sekundiga ekranga I/e ta elektron keladi; har bir elektron anoddan ekrangacha τ = L/v vaqt uchadi. Shu vaqt ichida anoddan o‘tganlarning hammasi bir paytda oraliqda bo‘ladi.",
          "eU = mv²/2 ⇒ v = √(2eU/m); N = (I/e)·(L/v).",
          "v = √(2·1,6·10⁻¹⁹·2 500/9,1·10⁻³¹) ≈ 2,97·10⁷ m/s; I/e = 2·10¹⁵ s⁻¹; τ = 0,2/2,97·10⁷ ≈ 6,7·10⁻⁹ s; N ≈ 2·10¹⁵·6,7·10⁻⁹ ≈ 1,35·10⁷ ta.",
          "Bu — I = nevS formulasining boshqa ko‘rinishi: nurning birlik uzunligidagi elektronlar soni I/(ev). Tezlik oshsa, bir xil tokda nur «siyraklashadi»."),
      rasm=ch(ent(Ar(46, 120, 418, 120, V_) + olcham(80, 222, 420, 222, "L = 20 sm", d=(0, -6))
                  + T(62, 172, "U = 2,5 kV", fs=14) + T(250, 105, "I = 0,32 mA", fs=14, rang=I_))))

# ------------------------------------------------------------------ 28 — murakkablashtirildi
B.asl(28, "murakkablashtirildi", 5, "fzi_099", ["K3", "K7", "K8"], asl_daraja=3,
      integ="Yarimo‘tkazgichli diod + tarmoqlangan zanjir (fzi_091) + quvvat (fzi_093)",
      sabab="Asl savol bir tarmoqda Om qonuni edi (3-daraja). Endi manba qutblari davriy almashadi: har yarim davrda boshqa diod ochiladi va o‘rtacha quvvat ikki holat bo‘yicha hisoblanadi.",
      fizik="Asl javob (2 A) to‘g‘ri edi. Yangi model: ideal diodlar; bir yarim davrda faqat 5 Ω li, ikkinchisida faqat 10 Ω li tarmoq ishlaydi.",
      mat="Yangi javob 15 W ikki usulda hisoblandi.",
      savol=("Sxemadagi zanjirda ideal diodlar qarama-qarshi yo‘nalishda ulangan, R₁ = 5 Ω, R₂ = 10 Ω. Manba kuchlanishining moduli doim 10 V, "
             "lekin uning qutblari har 1 ms da almashinib turadi; ichki qarshiligi hisobga olinmaydi. Manbadan olinadigan o‘rtacha quvvatni toping."),
      ifoda="(10**2/5+10**2/10)/2", birlik="W",
      xatolar=[("10**2/5+10**2/10", "ikkala tarmoqni doim ochiq deb olish"),
               ("10**2/5", "qutblar almashinishini unutib, faqat birinchi tarmoqni hisoblash"),
               ("10**2/15", "rezistorlarni ketma-ket ulangan deb olish")],
      t2="0.5*10*2+0.5*10*1",
      y=Y("|U| = 10 V, qutblar har 1 ms da almashadi; 1-tarmoq: ideal diod + R₁ = 5 Ω; 2-tarmoq: teskari diod + R₂ = 10 Ω.",
          "Manbaning o‘rtacha quvvati P̄.",
          "Ideal diod bir yo‘nalishda tokni to‘siqsiz o‘tkazadi, teskari yo‘nalishda umuman o‘tkazmaydi. Birinchi yarim davrda faqat 1-tarmoq, ikkinchisida faqat 2-tarmoq ishlaydi; yarim davrlar teng.",
          "P₁ = U²/R₁; P₂ = U²/R₂; P̄ = (P₁ + P₂)/2.",
          "P₁ = 100/5 = 20 W (tok 2 A); P₂ = 100/10 = 10 W (tok 1 A); P̄ = (20 + 10)/2 = 15 W.",
          "Diodli zanjirda har bir qutblanish holatini alohida chizing: qaysi diod ochiq, qaysi biri «uzilgan sim». O‘rtacha qiymat — vaqt ulushlari bo‘yicha o‘rtacha."),
      rasm=ch(svg2(480, 250,
                   L(60, 40, 60, 107), C(60, 125, 18), P("M47 131 L47 119 L60 119 L60 131 L73 131 L73 119", w=1.6),
                   L(60, 143, 60, 210), T(60, 26, "|U| = 10 V", fs=14), L(60, 40, 380, 40), L(60, 210, 380, 210),
                   diod(220, 40, 220, 125, nom="D₁", d=(-30, 0)), rezistor(220, 125, 220, 210, nom="R₁ = 5 Ω", d=(46, 0)),
                   diod(380, 125, 380, 40, nom="D₂", d=(-30, 0)), rezistor(380, 125, 380, 210, nom="R₂ = 10 Ω", d=(50, 0)),
                   tugun(220, 40), tugun(220, 210))))

# ------------------------------------------------------------------ 29 — tahrirlandi
B.asl(29, "tahrirlandi", 4, "fzi_102", ["K6", "K2", "K8"], asl_daraja=4, t2="20*1e9/(4200*(100-20)+2.3e6)",
      integ="Gazlarda tok (chaqmoq) + issiqlik miqdori va bug‘lanish (fzi_073)",
      sabab="Asl B variant (7,59 kg) hech qanday tipik xatoga mos kelmaydi; o‘rniga chaqmoq energiyasini kondensator formulasi W = qU/2 bilan hisoblash xatosi (3 790 kg) qo‘yildi.",
      fizik="Model to‘g‘ri: shartda zaryad o‘zgarmas 10⁹ V potensiallar farqida o‘tadi, demak W = qU.",
      mat=f"{TO}: 7 590 kg; ikkinchi usul — W/(cΔt + r).",
      var={"A": "3 790 kg", "B": "7 590 kg", "C": "8 700 kg", "D": "59 500 kg"}, kalit="B",
      y=Y("q = 20 C, U = 10⁹ V, t₀ = 20 °C, c = 4 200 J/(kg·K), r = 2,3 MJ/kg.",
          "Bug‘latish mumkin bo‘lgan suv massasi m.",
          "Chaqmoq — gazdagi mustaqil razryad; o‘tgan zaryad maydon ishini bajaradi: W = qU. Energiya suvni 100 °C gacha isitish va bug‘latishga sarflanadi.",
          "W = qU; W = m(cΔt + r).",
          "W = 20·10⁹ = 2·10¹⁰ J; 1 kg uchun 4 200·80 + 2,3·10⁶ ≈ 2,64·10⁶ J; m = 2·10¹⁰/2,64·10⁶ ≈ 7 590 kg.",
          "Bir chaqmoq energiyasi ~7,6 t suvni bug‘latishga yetadi, lekin u juda qisqa vaqtda (~10⁻³ s) ajraladi — havoning keskin qizishi momaqaldiroq tovushini beradi."),
      xato={"A": "chaqmoq energiyasini kondensator formulasi W = qU/2 bilan hisoblash",
            "C": "isitish uchun ketgan issiqlikni unutib, faqat bug‘lanishni hisobga olish",
            "D": "bug‘lanish issiqligini unutib, faqat isitishni hisobga olish"},
      rasm=ch(svg2(460, 250,
                   P("M70 70 Q70 40 105 45 Q120 15 160 28 Q190 10 215 35 Q250 30 250 62 Q260 90 225 92 L95 92 Q60 92 70 70 Z",
                     fill=JISM), PL([(160, 92), (140, 140), (165, 140), (140, 215)], rang=U2, w=3),
                   zamin(30, 440, 215), T(270, 55, "q = 20 C", anc="start", fs=14), T(270, 80, "U = 10⁹ V", anc="start", fs=14),
                   idish(320, 140, 100, 75, 55, fill=SUYUQ), T(370, 132, "suv, 20 °C", fs=13), T(370, 192, "m ?", fs=14))))

# ------------------------------------------------------------------ 30 — murakkablashtirildi
B.asl(30, "murakkablashtirildi", 5, "fzi_101", ["K5", "K6", "K8"], asl_daraja=3,
      integ="Elektroliz + molekulyar fizika (Avogadro soni); elementar zaryadni o‘lchash tajribasi",
      sabab="Asl savol F ni bitta formuladan topish edi (3-daraja). Endi tajriba ma’lumotlari (katodning tortilgan massalari, ampermetr, vaqt) qayta ishlanib, elementar zaryad baholanadi.",
      fizik="Asl javob (96 500 C/mol) to‘g‘ri edi. Yangi model: m = MIt/(nF), e = F/N_A; ajralgan massa — katod massalari farqi.",
      mat="Yangi javob 1,60·10⁻¹⁹ C ikki usulda hisoblandi (tekshiruv ifodalari 10⁻¹⁹ C birligida).",
      savol=("Laboratoriya ishida mis kuporosi eritmasi elektroliz qilindi. Katod tajribadan oldin tortilganda 42,30 g, 30 minutdan keyin 43,49 g chiqdi; "
             "ampermetr butun tajriba davomida 2 A ko‘rsatdi. Misning molyar massasi 63,5 g/mol, valentligi 2, N_A = 6,02·10²³ mol⁻¹. "
             "Tajriba natijalaridan elementar zaryadni toping."),
      ifoda="0.0635*2*1800/(2*1.19e-3)/6.02e23*1e19", yoz=lambda x: f(x * 1e-19) + " C",
      xatolar=[("0.0635*2*1800/(1.19e-3)/6.02e23*1e19", "valentlikni hisobga olmaslik"),
               ("0.0635*2*30/(2*1.19e-3)/6.02e23*1e19", "vaqtni sekund o‘rniga minutda olish"),
               ("0.0635*2*1800/(2*43.49e-3)/6.02e23*1e19", "ajralgan massa o‘rniga katodning oxirgi massasini olish")],
      t2="(0.0635/2)/(1.19e-3/(2*1800))/6.02e23*1e19",
      y=Y("m₁ = 42,30 g, m₂ = 43,49 g, t = 30 min = 1 800 s, I = 2 A, M = 63,5 g/mol, n = 2, N_A = 6,02·10²³ mol⁻¹.",
          "Elementar zaryad e.",
          "Katodda ajralgan mis massasi o‘tgan zaryadga proporsional (Faradeyning birlashgan qonuni); Faradey doimiysi — bir mol elementar zaryadlar zaryadi: F = N_A·e.",
          "m = m₂ − m₁; F = MIt/(nm); e = F/N_A.",
          "m = 1,19 g; F = 0,0635·2·1 800/(2·1,19·10⁻³) ≈ 9,61·10⁴ C/mol; e = 9,61·10⁴/6,02·10²³ ≈ 1,60·10⁻¹⁹ C.",
          "Tortish aniqligi 0,01 g bo‘lsa, 1,19 g massada nisbiy xato ~1 % — shu sababli tajribada katta zaryad o‘tkazish va katodni yaxshi quritib tortish kerak."),
      rasm=ch(elz("CuSO₄", "anod (Cu)", "katod", al="I = 2 A",
                  qosh=T(372, 140, "m₁ = 42,30 g", anc="start", fs=13) + T(372, 162, "m₂ = 43,49 g", anc="start", fs=13)
                  + T(372, 184, "t = 30 min", anc="start", fs=13))))

# ================================================================== yangi savollar (qamrov)
B.yangi(("Kremniy diodning volt-amper xarakteristikasi grafikda berilgan. Diod to‘g‘ri yo‘nalishda 25 Ω li rezistor bilan ketma-ket "
         "EYuK i 1,8 V bo‘lgan manbaga ulandi (ichki qarshiligi hisobga olinmaydi). Zanjirdagi tokni toping."),
        "fzi_099", ["K4", "K3", "K7"], daraja=5, ifoda="40", birlik="mA",
        xatolar=[("1.8/25*1000", "diodni oddiy sim deb olish"),
                 ("(1.8-0.7)/25*1000", "diodda doim 0,7 V tushadi deb, grafikdan foydalanmaslik"),
                 ("1.8/(25+0.7/0.015)*1000", "diodni o‘zgarmas qarshilik (0,7 V/15 mA ≈ 47 Ω) deb olish")],
        t2="72-40*(232/290)", integ="Nochiziqli element VAX i + Om qonuni (yuklama chizig‘i usuli)",
        sabab="Yarimo‘tkazgichli diodning nochiziqli VAX i bo‘yicha grafik topshiriq (K4) asl to‘plamda yo‘q edi.",
        y=Y("VAX: (0; 0), (0,4 V; 0), (0,6 V; 4 mA), (0,7 V; 15 mA), (0,8 V; 40 mA), (0,85 V; 60 mA); R = 25 Ω, ε = 1,8 V.",
            "Zanjirdagi tok I.",
            "Diod nochiziqli element: uning qarshiligi tokka bog‘liq, shuning uchun Om qonunini bitta qarshilik bilan yozib bo‘lmaydi. Ketma-ket zanjirda diod kuchlanishi U va tok I bir vaqtda ham VAX ni, ham U = ε − IR shartini qanoatlantiradi.",
            "U = ε − IR (yuklama chizig‘i: I = 0 da U = 1,8 V; U = 0 da I = 72 mA); kesishish nuqtasi — ishchi nuqta.",
            "Yuklama chizig‘i: I = (1,8 − U)/25. U = 0,8 V da I = 1/25 A = 40 mA — bu nuqta VAX da bor. U = 0,7 V da chiziq 44 mA beradi, VAX esa 15 mA — demak kesishish 0,7–0,8 V oralig‘ida va aynan (0,8 V; 40 mA) nuqtada.",
            "Nochiziqli element bor zanjirni grafik usulda yechish: VAX ustiga rezistor va manba uchun to‘g‘ri chiziq chizing — kesishish nuqtasi yagona yechim."),
        rasm={"tur": "grafik", "x": "U, V", "y": "I, mA", "x_min": 0, "x_max": 1, "y_min": 0, "y_max": 70, "qadam_x": 0.1,
              "qadam_y": 10, "chiziqlar": [{"nuqtalar": [[0, 0], [0.4, 0], [0.6, 4], [0.7, 15], [0.8, 40], [0.85, 60]], "nom": "diod"}]})

B.yangi(("Termistor (yarimo‘tkazgichli termorezistor) 1 kΩ li rezistor bilan ketma-ket 9 V li manbaga ulangan; voltmetr rezistorga parallel ulangan. "
         "Xona temperaturasida voltmetr 3 V ko‘rsatdi. Termistor qizdirilgach, voltmetr 6 V ko‘rsatdi. Qizdirilgan termistorning qarshiligini toping. "
         "Manba ichki qarshiligi va voltmetr orqali o‘tadigan tok hisobga olinmasin."),
        "fzi_099", ["K5", "K1", "K8"], daraja=4, ifoda="(9-6)/(6/1000)", birlik="Ω",
        xatolar=[("6/(3/1000)", "voltmetr ko‘rsatishini termistordagi kuchlanish deb olish"),
                 ("(9-6)/(9/1000)", "tokni termistor qarshiligini hisobga olmay 9 V/1 kΩ deb olish"),
                 ("(9-3)/(3/1000)/2", "voltmetr ko‘rsatishi 2 marta ortgani uchun qarshilik 2 marta kamaydi deb olish")],
        t2="1000*(9/6-1)", integ="Yarimo‘tkazgich qarshiligining temperaturaga bog‘liqligi + ketma-ket zanjir; termometr sxemasi tajribasi",
        sabab="Yarimo‘tkazgich qarshiligining temperaturaga bog‘liqligi (termistor) va eksperimental sxema (K5) asl to‘plamda tekshirilmagan edi.",
        y=Y("ε = 9 V, R = 1 kΩ; xona temperaturasida U_R = 3 V, qizdirilgach U_R = 6 V.",
            "Qizdirilgan termistor qarshiligi R_T.",
            "Yarimo‘tkazgichda temperatura ortishi bilan erkin zaryad tashuvchilar soni keskin ortadi, qarshilik kamayadi (metallardan farqli). Ketma-ket zanjirda tok umumiy; voltmetr R dagi kuchlanishni ko‘rsatadi.",
            "I = U_R/R; U_T = ε − U_R; R_T = U_T/I.",
            "Xonada: I = 3 mA, R_T = 6/0,003 = 2 000 Ω. Qizdirilgach: I = 6/1 000 = 6 mA, U_T = 3 V, R_T = 3/0,006 = 500 Ω — qarshilik 4 marta kamaydi.",
            "Voltmetr ko‘rsatishi 2 marta ortgani qarshilik 2 marta kamaydi degani emas — kuchlanish ikki element orasida qayta taqsimlanadi. Bunday sxema elektron termometrlarning asosi."),
        rasm=ch(svg2(460, 240,
                     manba(60, 50, 60, 200, nom="9 V", d=(-36, 0)), termistor(60, 50, 300, nom="termistor"),
                     L(300, 50, 300, 75), rezistor(300, 75, 300, 175, nom="R = 1 kΩ", d=(-54, 0)), L(300, 175, 300, 200),
                     L(300, 200, 60, 200), L(300, 75, 400, 75), L(400, 75, 400, 111), asbob(400, 125, "V"),
                     L(400, 139, 400, 175), L(400, 175, 300, 175), tugun(300, 75), tugun(300, 175))))

B.yoz()
