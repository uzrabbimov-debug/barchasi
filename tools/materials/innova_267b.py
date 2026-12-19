# Innova to'plam 2023, 58- va 61-betlar: tik yuqoriga otilgan jism va
# ikki jismli masalalar. Format va tanlov qoidasi innova_267.py bilan bir xil.

MANBA = "Innova to'plam 2023, 23-bo'lim (55-62-bet)"


def qur(misol):
    M = []

    # ── 2230: Ko'tarilishning maksimal balandligi ──────────────
    M.append(misol(
        2230, 4,
        "Rasmda ko'rsatilganidek, tik yuqoriga otilgan jism maksimal "
        "ko'tarilish balandligining ikkinchi yarmini $1$ s da o'tdi. Jism "
        "qanday balandlikka ko'tariladi va necha sekund davomida "
        "ko'tariladi? $g=10$ m/s$^{2}$.",
        r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.2,0) -- (2.6,0);
  \foreach \x in {-1.0,-0.7,...,2.5}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[kul, dashed, very thin] (0,0) -- (0,4.4);
  \fill[tzurg] (0,4.4) circle (2.4pt);
  \node[right, font=\scriptsize] at (0.12,4.5) {$v=0$};
  \fill[tzaso] (0,2.2) circle (2.4pt);
  \fill[tzaso] (0,0.06) circle (2.4pt);
  \draw[->, very thick, tzaso] (0,0.28) -- (0,1.05);
  \node[right, font=\scriptsize] at (0.12,0.62) {$v_{0}$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.5,4.4) -- (1.5,2.2)
        node[midway, right, font=\scriptsize] {$h/2$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.5,2.2) -- (1.5,0)
        node[midway, right, font=\scriptsize] {$h/2$};
  \node[left, font=\scriptsize] at (-0.15,3.3) {$1$ s};
\end{tikzpicture}
""",
        ("$10$ m; $\\sqrt{2}$ s", "$40$ m; $2\\sqrt{2}$ s",
         "$30$ m; $\\sqrt{6}$ s", "$20$ m; $2$ s"),
        "A)~$10$ m; $\\sqrt{2}$ s",
        "Cho'qqidan pastga 1 s tushish h/2 = 5 m beradi, demak h = 10 m; t = ildiz(2h/g) = ildiz(2) s.",
        [
            "Berilgan: ko'tarilishning ikkinchi (yuqorigi) yarmi 1 s da o'tilgan, g = 10 m/s2. Topish: h va t.",
            "Ko'tarilishning yuqorigi yarmi cho'qqidan boshlanadigan 1 s lik erkin tushishga teng.",
            "h/2 = g*t^2/2 = 10*1/2 = 5 m, demak h = 10 m.",
            "Butun ko'tarilish vaqti: h = g*t^2/2 dan t = ildiz(2h/g) = ildiz(2) s.",
        ],
    ))
    M.append(misol(
        2230, 4,
        "Vertikal yuqoriga otilgan jism maksimal ko'tarilish balandligining "
        "oxirgi $1/4$ qismini $1$ s da o'tsa, u qanday (m) balandlikka "
        "ko'tariladi va necha sekund davomida ko'tariladi? "
        "$g=10$ m/s$^{2}$.",
        None,
        ("$10$ m; $\\sqrt{2}$ s", "$40$ m; $2\\sqrt{2}$ s",
         "$30$ m; $\\sqrt{6}$ s", "$20$ m; $2$ s"),
        "D)~$20$ m; $2$ s",
        "h/4 = 5 m dan h = 20 m; t = ildiz(2*20/10) = 2 s.",
        [
            "Berilgan: ko'tarilishning oxirgi 1/4 qismi 1 s da o'tilgan. Topish: h va t.",
            "Oxirgi 1/4 qism - cho'qqiga eng yaqin bo'lak, u cho'qqidan 1 s tushishga teng.",
            "h/4 = g*t^2/2 = 5 m, demak h = 20 m.",
            "t = ildiz(2h/g) = ildiz(40/10) = 2 s.",
        ],
    ))

    # ── 2232: Berilgan balandlikdagi tezlik ────────────────────
    M.append(misol(
        2232, 3,
        "Yuqoriga tik $40$ m/s tezlik bilan otilgan jism qanday (m) "
        "balandlikda $10$ m/s tezlikka ega bo'ladi? $g=10$ m/s$^{2}$.",
        None,
        ("$32$", "$16$", "$24$", "$75$"),
        "D)~$75$",
        "h = (v0^2 - v^2)/(2g) = (1600 - 100)/20 = 75 m.",
        [
            "Berilgan: v0 = 40 m/s, v = 10 m/s, g = 10 m/s2. Topish: h.",
            "Yuqoriga harakatda: v^2 = v0^2 - 2*g*h.",
            "h = (v0^2 - v^2)/(2*g) = (1600 - 100)/20 = 75 m.",
        ],
    ))
    M.append(misol(
        2232, 3,
        "$4$ m/s tezlik bilan yuqoriga tik otilgan jismning tezligi necha "
        "metr balandlikda $2$ marta kamayadi? $g=10$ m/s$^{2}$.",
        None,
        ("$4$", "$0{,}4$", "$0{,}6$", "$2$"),
        "C)~$0{,}6$",
        "v = 2 m/s; h = (16 - 4)/20 = 0,6 m.",
        [
            "Berilgan: v0 = 4 m/s, tezlik 2 marta kamaygan, g = 10 m/s2. Topish: h.",
            "Tezlik 2 marta kamaysa v = v0/2 = 2 m/s.",
            "h = (v0^2 - v^2)/(2*g) = (16 - 4)/20 = 0,6 m.",
        ],
    ))

    # ── 2235: Berilgan tezlikka mos ko'tarilish balandligi ─────
    M.append(misol(
        2235, 4,
        "Yuqoriga tik otilgan jism maksimal ko'tarilish balandligining "
        "yarmiga yetganda tezligi necha marta kamayadi?",
        None,
        ("$\\sqrt{2}$", "$2$", "$\\sqrt{3}$", "$4$"),
        "A)~$\\sqrt{2}$",
        "v^2 = v0^2 - 2g(h/2) = v0^2/2, demak v = v0/ildiz(2).",
        [
            "Berilgan: h_max = v0^2/(2g), qaralayotgan balandlik h_max/2. Topish: v0/v.",
            "v^2 = v0^2 - 2*g*(h_max/2) = v0^2 - g*h_max.",
            "g*h_max = v0^2/2 bo'lgani uchun v^2 = v0^2 - v0^2/2 = v0^2/2.",
            "v = v0/ildiz(2), ya'ni tezlik ildiz(2) marta kamayadi.",
        ],
    ))
    M.append(misol(
        2235, 4,
        "Yuqoriga $v_{0}$ tezlik bilan otilgan jismning maksimal "
        "ko'tarilish balandligi $h$ ga teng. Qanday balandlikda jismning "
        "tezligi $v_{0}$ dan $2$ marta kichik bo'ladi?",
        None,
        ("$h/4$", "$3h/4$", "$2h/3$", "$h/2$"),
        "B)~$3h/4$",
        "v = v0/2 bo'lganda h' = 3v0^2/(8g) = 3h/4.",
        [
            "Berilgan: h = v0^2/(2g), v = v0/2. Topish: h'.",
            "v^2 = v0^2 - 2*g*h' dan h' = (v0^2 - v^2)/(2*g).",
            "v = v0/2 bo'lgani uchun v^2 = v0^2/4.",
            "h' = (v0^2 - v0^2/4)/(2*g) = 3*v0^2/(8*g).",
            "h = v0^2/(2*g) bo'lgani uchun h' = 3h/4.",
        ],
    ))

    # ── 2237: Berilgan balandlikdan yuqorida bo'lish vaqti ─────
    M.append(misol(
        2237, 4,
        "Jism $30$ m/s tezlik bilan yuqoriga tik otildi. U $25$ m "
        "balandlikdan yuqorida necha sekund bo'ladi? $g=10$ m/s$^{2}$.",
        None,
        ("$6$", "$4$", "$3$", "$2$"),
        "B)~$4$",
        "25 = 30t - 5t^2 dan t1 = 1 s, t2 = 5 s; ayirma 4 s.",
        [
            "Berilgan: v0 = 30 m/s, h = 25 m, g = 10 m/s2. Topish: 25 m dan yuqorida turgan vaqt.",
            "Jism 25 m sathidan ikki marta o'tadi: ko'tarilayotganda va tushayotganda.",
            "25 = 30t - 5t^2, ya'ni t^2 - 6t + 5 = 0.",
            "D = 36 - 20 = 16, t1 = 1 s, t2 = 5 s.",
            "Jism shu ikki payt orasida 25 m dan yuqorida bo'ladi: 5 - 1 = 4 s.",
        ],
    ))

    # ── 4046: Uchrashuv / bir xil balandlikdan ikki jism ───────
    M.append(misol(
        4046, 4,
        "Bir xil balandlikdan birinchi jism $10$ m/s tezlik bilan yuqoriga "
        "otildi, ikkinchisi esa erkin tusha boshladi. Birinchi jism "
        "boshlang'ich holatga qaytganda ikkinchisi yerga tushgan bo'lsa, "
        "jismlar boshida qanday (m) balandlikda bo'lgan? $g=10$ m/s$^{2}$.",
        None,
        ("$20$", "$30$", "$22{,}5$", "$15$"),
        "A)~$20$",
        "Birinchi jism 2 s da qaytadi; shu 2 s da ikkinchisi h = 5*4 = 20 m tushadi.",
        [
            "Berilgan: v0 = 10 m/s (yuqoriga), ikkinchi jism v0 = 0, g = 10 m/s2. Topish: h.",
            "Birinchi jismning otilgan nuqtaga qaytish vaqti: t = 2*v0/g = 20/10 = 2 s.",
            "Ikkinchi jism aynan shu 2 s da butun balandlikni tushib bo'lgan.",
            "h = g*t^2/2 = 10*4/2 = 20 m.",
        ],
    ))

    # ── 4048: Ko'tarilayotgan shardan tashlangan jism ──────────
    M.append(misol(
        4048, 4,
        "Havo shari yuqoriga $5$ m/s tezlik bilan ko'tarilmoqda. Yerdan "
        "$100$ m balandlikda shardan ballast tashlansa, u yerga necha "
        "sekundda tushadi? $g=10$ m/s$^{2}$.",
        None,
        ("$1$", "$2$", "$3$", "$5$"),
        "D)~$5$",
        "-100 = 5t - 5t^2 dan t^2 - t - 20 = 0, t = 5 s.",
        [
            "Berilgan: h = 100 m, v0 = 5 m/s (shar bilan birga yuqoriga), g = 10 m/s2. Topish: t.",
            "Ballast tashlangan paytda sharning tezligini saqlab qoladi - 5 m/s yuqoriga.",
            "Musbat yo'nalish yuqoriga, yer sathi 100 m pastda: -100 = 5t - 5t^2.",
            "5t^2 - 5t - 100 = 0, 5 ga bo'lamiz: t^2 - t - 20 = 0.",
            "D = 1 + 80 = 81, t = (1 + 9)/2 = 5 s.",
        ],
    ))

    # ── 4467: Yo'lning yarmini o'tish vaqti ────────────────────
    M.append(misol(
        4467, 4,
        "Jism erkin tushmoqda. Tushish balandligining birinchi yarmini "
        "o'tish uchun ketadigan vaqt butun balandlikni o'tish uchun "
        "ketadigan vaqtning qanday qismini tashkil etadi?",
        None,
        ("$1/\\sqrt{2}$", "$1/2$", "$\\sqrt{2}$", "$1/4$"),
        "A)~$1/\\sqrt{2}$",
        "t ~ ildiz(h), demak t1/T = ildiz(1/2) = 1/ildiz(2).",
        [
            "Berilgan: v0 = 0, birinchi yarim h/2, butun yo'l h. Topish: t1/T.",
            "Boshlang'ich tezliksiz tushishda h = g*t^2/2, ya'ni t ~ ildiz(h).",
            "t1/T = ildiz((h/2)/h) = ildiz(1/2) = 1/ildiz(2).",
            "Taxminan 0,71 - ya'ni birinchi yarmiga butun vaqtning 71 foizi ketadi.",
        ],
    ))
    M.append(misol(
        4467, 3,
        "Jism ma'lum bir balandlikdan erkin tushishi uchun $2$ s vaqt "
        "ketdi. O'sha balandlikning birinchi yarmini o'tish uchun qanday "
        "vaqt ketganini toping (s). $\\sqrt{2} \\approx 1{,}41$.",
        None,
        ("$0{,}5$", "$1{,}2$", "$1$", "$1{,}4$"),
        "D)~$1{,}4$",
        "t1 = T/ildiz(2) = 2/1,41 = 1,4 s.",
        [
            "Berilgan: T = 2 s, v0 = 0. Topish: birinchi yarim yo'l vaqti t1.",
            "t ~ ildiz(h) bo'lgani uchun t1 = T*ildiz(1/2) = T/ildiz(2).",
            "t1 = 2/1,41 = 1,4 s.",
            "Ikkinchi yarim esa atigi 0,6 s da o'tiladi - jism tezlashib boradi.",
        ],
    ))

    # ── 4579: Birin-ketin tushayotgan jismlar orasidagi masofa ─
    M.append(misol(
        4579, 3,
        "Bitta vertikal chiziqda joylashgan ikkita nuqtadan bir vaqtda "
        "$2$ ta jism erkin tusha boshladi. Ular orasidagi masofa qanday "
        "o'zgaradi?",
        None,
        ("o'zgarmaydi", "kamayib boradi", "ortib boradi",
         "nuqtalar orasidagi masofaga bog'liq"),
        "A)~o'zgarmaydi",
        "Ikkalasi bir xil g bilan bir vaqtda boshlagani uchun har paytda bir xil masofa tushadi.",
        [
            "Berilgan: ikki jism bir vaqtda, boshlang'ich tezliksiz tushmoqda. Topish: masofaning o'zgarishi.",
            "Ikkala jismning tezlanishi ham g ga teng va ular bir vaqtda boshlagan.",
            "Demak istalgan paytda ikkalasining tezligi ham, o'tgan yo'li ham bir xil.",
            "Bir xil yo'l o'tgani uchun ular orasidagi masofa o'zgarmaydi.",
        ],
    ))
    M.append(misol(
        4579, 4,
        "Ikkita jism bir nuqtadan birin-ketin (turli paytda) tashlandi. "
        "Erkin tushishda ular orasidagi masofa o'zgaradimi?",
        None,
        ("o'zgarmaydi", "kichiklashib boradi",
         "ba'zi holda kichiklashadi va kattalashadi", "kattalashib boradi"),
        "D)~kattalashib boradi",
        "Oldin tashlangan jism doim tezroq harakatlanadi, shuning uchun ayirma o'sadi.",
        [
            "Berilgan: bir nuqtadan tau vaqt oralig'i bilan tashlangan ikki jism. Topish: masofaning o'zgarishi.",
            "Oldin tashlangan jism ko'proq vaqt tezlanadi, ya'ni uning tezligi doim kattaroq.",
            "Ikki jism orasidagi masofa: ds = g*tau*t, bu yerda t - ikkinchisi tashlangandan beri o'tgan vaqt.",
            "Ifodada t o'sib borgani uchun masofa ham kattalashib boradi.",
        ],
    ))

    # ── 4580: Ikki jismning nisbiy harakati ───────────────────
    M.append(misol(
        4580, 4,
        "Rasmda ko'rsatilganidek, ancha baland nuqtadan modullari bir xil "
        "va $5$ m/s ga teng bo'lgan tezliklar bilan ikki jism bir paytda "
        "otildi: biri tik yuqoriga, ikkinchisi tik pastga. $0{,}6$ s dan "
        "so'ng ular orasidagi masofa qanday (m) bo'ladi?",
        r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.8mm]}]
  \draw[kul, dashed, very thin] (0,-1.6) -- (0,2.4);
  \fill[tzaso] (0,0.55) circle (2.6pt);
  \draw[->, very thick, tzaso] (0,0.8) -- (0,1.9);
  \node[left, font=\scriptsize] at (-0.12,1.35) {$v_{0}$};
  \fill[tzurg] (0,0.2) circle (2.6pt);
  \draw[->, very thick, tzurg] (0,-0.05) -- (0,-1.15);
  \node[left, font=\scriptsize] at (-0.12,-0.6) {$v_{0}$};
\end{tikzpicture}
""",
        ("$10$", "$4$", "$6$", "$5$"),
        "C)~$6$",
        "Nisbiy tezlik 10 m/s va o'zgarmaydi: s = 10*0,6 = 6 m.",
        [
            "Berilgan: v0 = 5 m/s (biri yuqoriga, biri pastga), t = 0,6 s. Topish: masofa.",
            "Ikkala jismning tezlanishi bir xil (g, pastga), shuning uchun nisbiy tezlanish nolga teng.",
            "Nisbiy tezlik o'zgarmaydi: v_nisbiy = 5 + 5 = 10 m/s.",
            "s = v_nisbiy*t = 10*0,6 = 6 m.",
        ],
    ))
    M.append(misol(
        4580, 4,
        "Rasmda ko'rsatilganidek, bir nuqtadan ikki jism bir vaqtda "
        "harakat qila boshladi: ulardan biri $40$ m/s tezlik bilan vertikal "
        "yuqoriga otildi, ikkinchisi esa erkin tusha boshladi. Necha "
        "sekunddan so'ng ular orasidagi masofa $120$ m bo'ladi?",
        r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.8mm]}]
  \draw[kul, dashed, very thin] (0,-1.7) -- (0,2.4);
  \fill[tzaso] (0,0.55) circle (2.6pt);
  \draw[->, very thick, tzaso] (0,0.8) -- (0,1.9);
  \node[left, font=\scriptsize] at (-0.12,1.35) {$v_{0}=40$ m/s};
  % Ikkinchi jism boshlang'ich tezliksiz: tezlik strelkasi CHIZILMAYDI,
  % aks holda rasm shartga zid bo'ladi. Harakat yo'nalishi punktir bilan.
  \fill[tzurg] (0,0.2) circle (2.6pt);
  \node[left, font=\scriptsize] at (-0.12,0.2) {$v_{0}=0$};
  \draw[tzurg, dotted, thick] (0,-0.05) -- (0,-1.2);
  \node[right, font=\scriptsize] at (0.12,-0.7) {erkin tushadi};
\end{tikzpicture}
""",
        ("$9$", "$0{,}33$", "$1{,}5$", "$3$"),
        "D)~$3$",
        "Nisbiy tezlik 40 m/s o'zgarmaydi: t = 120/40 = 3 s.",
        [
            "Berilgan: v1 = 40 m/s (yuqoriga), v2 = 0, s = 120 m. Topish: t.",
            "Ikkala jismga ham faqat og'irlik kuchi ta'sir qiladi, tezlanishlari bir xil.",
            "Demak nisbiy tezlanish nolga teng va nisbiy tezlik o'zgarmaydi: 40 m/s.",
            "s = v_nisbiy*t dan t = 120/40 = 3 s.",
        ],
    ))

    # ── 4953: n-sekunddagi yo'llar nisbatidan ──────────────────
    M.append(misol(
        4953, 4,
        "Jism $180$ m balandlikdan boshlang'ich tezliksiz erkin tushmoqda. "
        "Jismning oxirgi sekunddagi ko'chishi birinchi sekunddagi "
        "ko'chishidan necha marta ortiq? $g=10$ m/s$^{2}$.",
        None,
        ("$11$", "$10$", "$9$", "$8$"),
        "A)~$11$",
        "T = 6 s; S_6/S_1 = (2*6 - 1)/1 = 11.",
        [
            "Berilgan: h = 180 m, v0 = 0, g = 10 m/s2. Topish: S_oxirgi/S_1.",
            "Avval to'la tushish vaqtini topamiz: 180 = 5*T^2, T^2 = 36, T = 6 s.",
            "n-sekunddagi yo'l: S_n = g*(2n - 1)/2, ya'ni S_n ~ (2n - 1).",
            "S_6/S_1 = (2*6 - 1)/(2*1 - 1) = 11/1 = 11.",
        ],
    ))

    # ── 4961: Balandlikdan tik yuqoriga otilgan jism ───────────
    M.append(misol(
        4961, 4,
        "Har bir qavatning balandligi $2{,}5$ m bo'lsa, $11$-qavatning "
        "balkonidan $20$ m/s tezlik bilan yuqoriga tik otilgan jism yerga "
        "qancha vaqtda tushadi? $g=10$ m/s$^{2}$.",
        None,
        ("$2$ s", "$4$ s", "$8$ s", "$5$ s"),
        "D)~$5$ s",
        "H = 25 m; -25 = 20t - 5t^2 dan t^2 - 4t - 5 = 0, t = 5 s.",
        [
            "Berilgan: qavat balandligi 2,5 m, 11-qavat balkoni, v0 = 20 m/s. Topish: t.",
            "Balkon balandligi: 11-qavat polidan pastda 10 ta qavat bor, H = 10*2,5 = 25 m.",
            "Musbat yo'nalish yuqoriga, yer 25 m pastda: -25 = 20t - 5t^2.",
            "5t^2 - 20t - 25 = 0, 5 ga bo'lamiz: t^2 - 4t - 5 = 0.",
            "D = 16 + 20 = 36, t = (4 + 6)/2 = 5 s.",
        ],
    ))

    for m in M:
        m["manba"] = MANBA
    return M
