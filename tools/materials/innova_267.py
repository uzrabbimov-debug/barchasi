# Innova to'plam 2023, «23. Jismning og'irlik kuchi ta'siridagi vertikal
# harakati» bo'limi (55-62-bet) dan olingan misollar.
#
# To'plam 5 variantli (A-E), Milliy Sertifikat esa 4 variantli. Shuning
# uchun har misolda eng zaif chalg'ituvchi olib tashlangan va to'g'ri
# javob saqlangan; variant harfi shunga qarab qayta hisoblangan.
#
# PDF ning matn qatlami buzuq (formulalar `?` bo'lib chiqadi), shuning
# uchun misollar sahifa RASMIDAN o'qib ko'chirilgan.

MANBA = "Innova to'plam 2023, 23-bo'lim (55-62-bet)"


def qur(misol):
    """`misol()` yordamchisidan foydalanib misollar ro'yxatini qaytaradi."""
    M = []

    # ── 2225: Erkin tushish balandligini topish ─────────────────
    M.append(misol(
        2225, 2,
        "Balkondan boshlang'ich tezliksiz tashlangan jism $2$ s da yerga "
        "tushdi. Jism necha metr balandlikdan tashlangan? $g=10$ m/s$^{2}$.",
        None,
        ("$5$ m", "$10$ m", "$20$ m", "$25$ m"),
        "C)~$20$ m",
        "h = g*t^2/2 = 5*4 = 20 m.",
        [
            "Berilgan: v0 = 0, t = 2 s, g = 10 m/s2. Topish: h.",
            "Boshlang'ich tezliksiz tushishda balandlik faqat vaqtga bog'liq.",
            "h = g*t^2/2 = 10*2^2/2 = 20 m.",
        ],
    ))
    M.append(misol(
        2225, 3,
        "Jismning yerga urilish paytidagi tezligi $6$ m/s bo'lsa, u necha "
        "metr balandlikdan boshlang'ich tezliksiz tushgan? $g=10$ m/s$^{2}$.",
        None,
        ("$1{,}6$ m", "$1{,}8$ m", "$2$ m", "$2{,}4$ m"),
        "B)~$1{,}8$ m",
        "h = v^2/(2g) = 36/20 = 1,8 m.",
        [
            "Berilgan: v = 6 m/s, v0 = 0, g = 10 m/s2. Topish: h.",
            "Vaqtsiz formula: v^2 = 2*g*h.",
            "h = v^2/(2*g) = 36/20 = 1,8 m.",
        ],
    ))

    # ── 2226: Erkin tushishda tezlikni topish ──────────────────
    M.append(misol(
        2226, 1,
        "Boshlang'ich tezliksiz erkin tushish boshlanganidan $4$ s o'tgan "
        "paytda jism tezligi necha m/s bo'ladi? $g=10$ m/s$^{2}$.",
        None,
        ("$40$", "$30$", "$20$", "$10$"),
        "A)~$40$",
        "v = g*t = 10*4 = 40 m/s.",
        [
            "Berilgan: v0 = 0, t = 4 s, g = 10 m/s2. Topish: v.",
            "Erkin tushishda tezlik chiziqli ortadi: v = g*t.",
            "v = 10*4 = 40 m/s.",
        ],
    ))
    M.append(misol(
        2226, 2,
        "$30$ m/s boshlang'ich tezlik bilan vertikal pastga otilgan "
        "jismning harakat boshidan $5$ s o'tgan paytdagi tezligi qanday "
        "(m/s) bo'ladi? $g=10$ m/s$^{2}$.",
        None,
        ("$30$", "$50$", "$80$", "$150$"),
        "C)~$80$",
        "v = v0 + g*t = 30 + 50 = 80 m/s.",
        [
            "Berilgan: v0 = 30 m/s (pastga), t = 5 s, g = 10 m/s2. Topish: v.",
            "Tezlik va tezlanish bir tomonga yo'nalgan, shuning uchun ular qo'shiladi.",
            "v = v0 + g*t = 30 + 10*5 = 80 m/s.",
        ],
    ))

    # ── 2227: Berilgan balandlikdan tushish vaqti ──────────────
    M.append(misol(
        2227, 2,
        "Boshlang'ich tezliksiz erkin tushayotgan jism $5$ m balandlikdan "
        "qancha vaqtda tushadi (s)? $g=10$ m/s$^{2}$.",
        None,
        ("$5$", "$1$", "$2$", "$3$"),
        "B)~$1$",
        "t = ildiz(2h/g) = ildiz(1) = 1 s.",
        [
            "Berilgan: h = 5 m, v0 = 0, g = 10 m/s2. Topish: t.",
            "h = g*t^2/2 dan t^2 = 2h/g.",
            "t^2 = 2*5/10 = 1, demak t = 1 s.",
        ],
    ))
    M.append(misol(
        2227, 3,
        "Boshlang'ich tezliksiz erkin tushayotgan jismning yerga urilish "
        "paytidagi tezligi $39{,}24$ m/s ga yetgan. Jismning tushish "
        "vaqtini toping (s). $g=9{,}81$ m/s$^{2}$.",
        None,
        ("$4$", "$2$", "$7$", "$5$"),
        "A)~$4$",
        "t = v/g = 39,24/9,81 = 4 s.",
        [
            "Berilgan: v = 39,24 m/s, v0 = 0, g = 9,81 m/s2. Topish: t.",
            "Boshlang'ich tezlik nolga teng, shuning uchun v = g*t.",
            "t = v/g = 39,24/9,81 = 4 s.",
        ],
    ))

    # ── 2228: Yerga urilish tezligini balandlikdan topish ──────
    M.append(misol(
        2228, 2,
        "Ma'lum balandlikdan boshlang'ich tezliksiz tashlangan mis "
        "parchasining yerga tegish paytidagi tezligi $30$ m/s bo'lsa, "
        "tushish balandligini toping (m). $g=10$ m/s$^{2}$.",
        None,
        ("$15$", "$20$", "$40$", "$45$"),
        "D)~$45$",
        "h = v^2/(2g) = 900/20 = 45 m.",
        [
            "Berilgan: v = 30 m/s, v0 = 0, g = 10 m/s2. Topish: h.",
            "v^2 = 2*g*h formulasidan balandlikni ajratamiz.",
            "h = v^2/(2*g) = 900/20 = 45 m.",
        ],
    ))
    M.append(misol(
        2228, 3,
        "Balandligi $20$ m bo'lgan binodan tushayotgan jismning "
        "boshlang'ich tezligi $15$ m/s. Yerga tushish paytida uning "
        "tezligi qanday bo'ladi (m/s)? $g=10$ m/s$^{2}$.",
        None,
        ("$40$", "$30$", "$25$", "$20$"),
        "C)~$25$",
        "v^2 = v0^2 + 2gh = 225 + 400 = 625, v = 25 m/s.",
        [
            "Berilgan: h = 20 m, v0 = 15 m/s (pastga), g = 10 m/s2. Topish: v.",
            "Boshlang'ich tezlik bor, shuning uchun vaqtsiz formuladan foydalanamiz.",
            "v^2 = v0^2 + 2*g*h = 15^2 + 2*10*20 = 225 + 400 = 625.",
            "v = ildiz(625) = 25 m/s.",
        ],
    ))

    # ── 2233: Erkin tushishda oniy tezlik va yo'l ──────────────
    M.append(misol(
        2233, 3,
        "Boshlang'ich tezliksiz erkin tushayotgan jismning $2$- va "
        "$5$-sekundlar oxiridagi tezliklari nisbatini toping.",
        None,
        ("$0{,}216$", "$0{,}4$", "$0{,}6$", "$1{,}67$"),
        "B)~$0{,}4$",
        "v ~ t bo'lgani uchun nisbat 2/5 = 0,4.",
        [
            "Berilgan: v0 = 0, t1 = 2 s, t2 = 5 s. Topish: v1/v2.",
            "Erkin tushishda v = g*t, ya'ni tezlik vaqtga to'g'ri proporsional.",
            "v1/v2 = t1/t2 = 2/5 = 0,4.",
        ],
    ))
    M.append(misol(
        2233, 3,
        "Boshlang'ich tezliksiz erkin tushayotgan jismning uch va to'rt "
        "sekundda o'tgan yo'llari nisbati qanday bo'ladi?",
        None,
        ("$3:4$", "$25:64$", "$9:25$", "$9:16$"),
        "D)~$9:16$",
        "h ~ t^2 bo'lgani uchun nisbat 3^2 : 4^2 = 9:16.",
        [
            "Berilgan: v0 = 0, t1 = 3 s, t2 = 4 s. Topish: h1/h2.",
            "h = g*t^2/2, ya'ni yo'l vaqt kvadratiga proporsional: h ~ t^2.",
            "h1/h2 = t1^2/t2^2 = 9/16.",
            "Diqqat: bu YO'LLAR nisbati; tezliklar nisbati esa 3:4 bo'lardi.",
        ],
    ))

    # ── 2236: Erkin tushishda oxirgi/n-sekunddagi yo'l ─────────
    M.append(misol(
        2236, 3,
        "Boshlang'ich tezliksiz erkin tushayotgan jism $7$-sekundda "
        "qanday masofani o'tadi (m)? $g=10$ m/s$^{2}$.",
        None,
        ("$245$", "$70$", "$65$", "$49$"),
        "C)~$65$",
        "S_7 = g(2*7 - 1)/2 = 10*13/2 = 65 m.",
        [
            "Berilgan: v0 = 0, n = 7, g = 10 m/s2. Topish: S_7.",
            "n-sekundning ICHIDA o'tilgan yo'l: S_n = g*(2n - 1)/2.",
            "S_7 = 10*(14 - 1)/2 = 65 m.",
            "Diqqat: 7 sekundda o'tilgan to'la yo'l 245 m - bu boshqa kattalik.",
        ],
    ))
    M.append(misol(
        2236, 3,
        "Boshlang'ich tezliksiz erkin tushishning $3$-sekundida o'tilgan "
        "yo'lning $4$-sekundda o'tilgan yo'lga nisbati qanday?",
        None,
        ("$3:4$", "$9:16$", "$5:9$", "$5:7$"),
        "D)~$5:7$",
        "S_n ~ (2n-1), demak S_3:S_4 = 5:7.",
        [
            "Berilgan: v0 = 0, n1 = 3, n2 = 4. Topish: S_3/S_4.",
            "S_n = g*(2n - 1)/2, ya'ni yo'l (2n - 1) toq soniga proporsional.",
            "S_3 : S_4 = (2*3 - 1) : (2*4 - 1) = 5 : 7.",
        ],
    ))

    # ── 4045: Ikki jismning bir sathga bir vaqtda yetishi ──────
    M.append(misol(
        4045, 4,
        "Rasmda ko'rsatilganidek, bir jism $80$ m balandlikdan "
        "boshlang'ich tezliksiz tushmoqda. U bilan bir vaqtda boshqa jism "
        "$160$ m balandlikdan boshlang'ich tezlik bilan tusha boshladi. "
        "Ularning ikkalasi yerga bir vaqtda tushishi uchun $2$-jismning "
        "boshlang'ich tezligi necha m/s bo'lishi kerak? $g=10$ m/s$^{2}$.",
        r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.0,0) -- (3.4,0);
  \foreach \x in {-0.8,-0.5,...,3.3}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[kul, dashed, very thin] (0,0) -- (0,2.0);
  \draw[kul, dashed, very thin] (1.7,0) -- (1.7,4.0);
  \fill[tzaso] (0,2.0) circle (2.4pt);
  \node[left, font=\scriptsize] at (-0.08,2.0) {$v_{0}=0$};
  \fill[tzurg] (1.7,4.0) circle (2.4pt);
  \node[above, font=\scriptsize] at (1.7,4.12) {$v_{0}=?$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (0.75,0) -- (0.75,2.0)
        node[midway, right, font=\scriptsize] {$80$ m};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (2.45,0) -- (2.45,4.0)
        node[midway, right, font=\scriptsize] {$160$ m};
\end{tikzpicture}
""",
        ("$80$", "$40$", "$20$", "$10$"),
        "C)~$20$",
        "1-jism 4 s da tushadi; 160 = v0*4 + 80 dan v0 = 20 m/s.",
        [
            "Berilgan: h1 = 80 m (v0 = 0), h2 = 160 m, bir vaqtda tushadi. Topish: v0 (2-jism).",
            "Avval birinchi jismning tushish vaqtini topamiz: 80 = 5*t^2, t^2 = 16, t = 4 s.",
            "Ikkinchi jism ham xuddi shu 4 s da 160 m o'tishi kerak.",
            "160 = v0*4 + 5*4^2 = 4*v0 + 80.",
            "4*v0 = 80, demak v0 = 20 m/s.",
        ],
    ))
    M.append(misol(
        4045, 4,
        "Bir jism $80$ m balandlikdan boshlang'ich tezliksiz, ikkinchi "
        "jism $100$ m balandlikdan qandaydir boshlang'ich tezlik bilan bir "
        "vaqtda tusha boshladi. Ikkala jism bir vaqtda yerga uriladi. "
        "$2$-jismning boshlang'ich tezligi qanday (m/s) bo'lgan? "
        "$g=10$ m/s$^{2}$.",
        None,
        ("$3$", "$4$", "$5$", "$10$"),
        "C)~$5$",
        "t = 4 s; 100 = 4*v0 + 80 dan v0 = 5 m/s.",
        [
            "Berilgan: h1 = 80 m (v0 = 0), h2 = 100 m, vaqtlar teng. Topish: v0.",
            "Birinchi jism uchun: 80 = 5*t^2, t = 4 s.",
            "Ikkinchi jism shu 4 s da 100 m o'tadi: 100 = v0*4 + 5*16 = 4*v0 + 80.",
            "4*v0 = 20, demak v0 = 5 m/s.",
        ],
    ))

    # ── 4582: v0 ni balandlik va vaqtdan topish ────────────────
    M.append(misol(
        4582, 3,
        "$1$ s dan so'ng suvga tegishi uchun toshni balandligi $25$ m "
        "bo'lgan ko'prikdan qanday boshlang'ich tezlik bilan tashlash "
        "kerak (m/s)? $g=10$ m/s$^{2}$.",
        None,
        ("$15$", "$30$", "$25$", "$20$"),
        "D)~$20$",
        "25 = v0*1 + 5*1 dan v0 = 20 m/s.",
        [
            "Berilgan: h = 25 m, t = 1 s, g = 10 m/s2. Topish: v0 (pastga).",
            "h = v0*t + g*t^2/2 formulasiga qiymatlarni qo'yamiz.",
            "25 = v0*1 + 10*1^2/2 = v0 + 5.",
            "v0 = 25 - 5 = 20 m/s.",
        ],
    ))
    M.append(misol(
        4582, 3,
        "Erkin tushayotgan jism $2$ s da $40$ m masofani bosib o'tdi. "
        "Jismning boshlang'ich tezligini toping (m/s). $g=10$ m/s$^{2}$.",
        None,
        ("$50$", "$20$", "$10$", "$25$"),
        "C)~$10$",
        "40 = v0*2 + 5*4 dan v0 = 10 m/s.",
        [
            "Berilgan: h = 40 m, t = 2 s, g = 10 m/s2. Topish: v0.",
            "h = v0*t + g*t^2/2 ga qiymatlarni qo'yamiz.",
            "40 = v0*2 + 10*4/2 = 2*v0 + 20.",
            "2*v0 = 20, demak v0 = 10 m/s.",
        ],
    ))

    # ── 4583: v0 li harakatda n-sekunddagi yo'l ────────────────
    M.append(misol(
        4583, 4,
        "$5$ m/s boshlang'ich tezlik bilan erkin tushayotgan jismning "
        "$3$- va $5$-sekundlardagi ko'chishlari nisbatini toping. "
        "$g=10$ m/s$^{2}$.",
        None,
        ("$29/48$", "$9/25$", "$3/5$", "$29/49$"),
        "C)~$3/5$",
        "S_n = v0 + g(2n-1)/2; S_3 = 30, S_5 = 50, nisbat 3/5.",
        [
            "Berilgan: v0 = 5 m/s, n1 = 3, n2 = 5, g = 10 m/s2. Topish: S_3/S_5.",
            "Boshlang'ich tezlikli harakatda n-sekunddagi yo'l: S_n = v0 + g*(2n - 1)/2.",
            "S_3 = 5 + 10*(6 - 1)/2 = 5 + 25 = 30 m.",
            "S_5 = 5 + 10*(10 - 1)/2 = 5 + 45 = 50 m.",
            "S_3/S_5 = 30/50 = 3/5.",
        ],
    ))

    # ── 4585: g ni balandlik va vaqtdan topish ─────────────────
    M.append(misol(
        4585, 3,
        "Qandaydir sayyorada jism $50$ m balandlikdan boshlang'ich "
        "tezliksiz $5$ s da tushgan. Bu sayyorada erkin tushish tezlanishi "
        "qanday (m/s$^{2}$)?",
        None,
        ("$25$", "$10$", "$4$", "$2$"),
        "C)~$4$",
        "g = 2h/t^2 = 100/25 = 4 m/s2.",
        [
            "Berilgan: h = 50 m, t = 5 s, v0 = 0. Topish: g.",
            "h = g*t^2/2 formulasidan tezlanishni ajratamiz.",
            "g = 2*h/t^2 = 2*50/25 = 4 m/s2.",
        ],
    ))

    # ── 4954: yo'l ulushlari va vaqtlar ────────────────────────
    M.append(misol(
        4954, 5,
        "Rasmda ko'rsatilganidek, biror balandlikdan boshlang'ich "
        "tezliksiz erkin tushayotgan jism yo'lning birinchi $1/9$ qismini "
        "$6$ s da o'tdi. Jism yo'lning qolgan qismini necha sekundda "
        "o'tadi va umumiy tushish vaqti necha sekund?",
        r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.3,0) -- (2.6,0);
  \foreach \x in {-1.1,-0.8,...,2.5}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[kul, dashed, very thin] (0,0) -- (0,4.5);
  \fill[tzaso] (0,4.5) circle (2.4pt);
  \node[right, font=\scriptsize] at (0.1,4.62) {$v_{0}=0$};
  \fill[tzurg] (0,4.0) circle (2.4pt);
  \fill[tzurg] (0,0) circle (2.4pt);
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (-0.55,4.5) -- (-0.55,4.0)
        node[midway, left, font=\scriptsize] {$h/9$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (-0.55,4.0) -- (-0.55,0)
        node[midway, left, font=\scriptsize] {$8h/9$};
  \node[right, font=\scriptsize] at (0.1,4.25) {$t_{1}=6$ s};
  \node[right, font=\scriptsize] at (0.1,2.0) {$t_{2}=?$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.9,4.5) -- (1.9,0)
        node[midway, right, font=\scriptsize] {$h$};
\end{tikzpicture}
""",
        ("$12$ s; $18$ s", "$7$ s; $13$ s", "$8$ s; $14$ s", "$6$ s; $12$ s"),
        "A)~$12$ s; $18$ s",
        "h/9 ni 6 s da o'tsa, butun h ni 18 s da o'tadi; qolgani 12 s.",
        [
            "Berilgan: yo'lning 1/9 qismi t1 = 6 s da o'tilgan, v0 = 0. Topish: t2 va T.",
            "Boshlang'ich tezliksiz tushishda h ~ t^2, ya'ni t ~ ildiz(h).",
            "Yo'l 9 marta katta bo'lsa, vaqt ildiz(9) = 3 marta katta bo'ladi.",
            "T = 3*t1 = 3*6 = 18 s - butun yo'lni o'tish vaqti.",
            "Qolgan qismning vaqti: t2 = T - t1 = 18 - 6 = 12 s.",
        ],
    ))
    M.append(misol(
        4954, 5,
        "Rasmda ko'rsatilganidek, biror balandlikdan boshlang'ich "
        "tezliksiz erkin tushayotgan jism yo'lning birinchi $1/9$ qismi "
        "oxirida $v$ tezlikka erishgan bo'lsa, yo'l oxiridagi tezligi "
        "qanday bo'ladi?",
        r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.3,0) -- (2.6,0);
  \foreach \x in {-1.1,-0.8,...,2.5}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[kul, dashed, very thin] (0,0) -- (0,4.5);
  \fill[tzaso] (0,4.5) circle (2.4pt);
  \node[right, font=\scriptsize] at (0.1,4.62) {$v_{0}=0$};
  \fill[tzurg] (0,4.0) circle (2.4pt);
  \node[right, font=\scriptsize] at (0.1,4.0) {$v_{1}=v$};
  \fill[tzurg] (0,0) circle (2.4pt);
  \node[right, font=\scriptsize] at (0.1,0.3) {$v_{2}=?$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (-0.55,4.5) -- (-0.55,4.0)
        node[midway, left, font=\scriptsize] {$h/9$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (-0.55,4.0) -- (-0.55,0)
        node[midway, left, font=\scriptsize] {$8h/9$};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.9,4.5) -- (1.9,0)
        node[midway, right, font=\scriptsize] {$h$};
\end{tikzpicture}
""",
        ("$8v$", "$3v$", "$2v$", "$1{,}5v$"),
        "B)~$3v$",
        "v ~ ildiz(h); yo'l 9 marta katta, demak tezlik 3 marta katta.",
        [
            "Berilgan: h/9 masofada tezlik v, v0 = 0. Topish: h masofadagi tezlik.",
            "Boshlang'ich tezliksiz tushishda v^2 = 2*g*h, ya'ni v ~ ildiz(h).",
            "Yo'l 9 marta ortsa, tezlik ildiz(9) = 3 marta ortadi.",
            "v2 = 3*v.",
        ],
    ))

    # ── 4956: tezlik n marta ortadigan nuqta ───────────────────
    M.append(misol(
        4956, 4,
        "$30$ m balandlikdan $5$ m/s boshlang'ich tezlik bilan tik pastga "
        "otilgan jismning tezligi yerdan qanday (m) balandlikda $3$ marta "
        "oshadi? $g=10$ m/s$^{2}$.",
        None,
        ("$25$", "$10$", "$15$", "$20$"),
        "D)~$20$",
        "v = 15 m/s bo'lganda 10 m tushgan, ya'ni yerdan 20 m balandlikda.",
        [
            "Berilgan: H = 30 m, v0 = 5 m/s (pastga), g = 10 m/s2. Topish: yerdan balandlik.",
            "Tezlik 3 marta oshgan payt: v = 3*v0 = 15 m/s.",
            "Shu paytgacha tushgan masofa: v^2 = v0^2 + 2*g*h.",
            "225 = 25 + 20*h, demak h = 200/20 = 10 m.",
            "Yerdan balandlik: 30 - 10 = 20 m.",
        ],
    ))

    for m in M:
        m["manba"] = MANBA
    return M
