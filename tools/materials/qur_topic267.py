# materials/qoshimcha/topic-267.json ni yasaydi.
# LaTeX kodli matn JSON ga qo'lda ekranlanmasin -- xom satr sifatida
# yoziladi va json.dump o'zi ekranlaydi.
import json
import re
from pathlib import Path

CHIQISH = Path(r"D:/soxb/testyangiloyiha/materials/qoshimcha/topic-267.json")

MANBA = "Muallif - chizmali misol (07-qism, erkin tushish)"

# Qadamlar qo'lda, o'qishga qulay sodda yozuvda yoziladi (`v0`, `t^2`,
# `10*2`). Generatorning import normalizatori qo'lda qo'shilgan
# misollarga tegmaydi, shuning uchun LaTeX ga o'girishni shu yerda
# oxirigacha bajaramiz -- aks holda PDF da `v0` va `*` shundayligicha
# chiqadi.
_ALMASH = [
    (r"m/s2\b", r"m/s$^{2}$"),
    (r"\btau\b", r"$\\tau$"),
    (r"\bdr\b", r"$\\Delta r$"),
    (r"\bt_ko't\b", r"$t_{\\text{ko't}}$"),
    (r"\bh_max\b", r"$h_{\\max}$"),
    (r"\bS_n\b", r"$S_{n}$"),
    (r"\bS_(\d)\b", r"$S_{\1}$"),
    (r"\b([vhtySd])(\d)\b", r"$\1_{\2}$"),
    (r"\b([a-zA-Z])\^(\d)\b", r"$\1^{\2}$"),
    (r"\(([^()]*)\)\^(\d)", r"$(\1)^{\2}$"),
    (r"\s\*\s|\*", r"$\\cdot$"),
    # Ayirish belgisi: qo'lda yozilgan qadamlarda operandlar son ham,
    # `$...$` bo'lagi ham bo'lishi mumkin.
    (r"(?<=[\d\)\$])\s-\s(?=[\d\(\$a-zA-Z])", r" $-$ "),
    (r"(?<== )-(?=\d)", r"$-$"),
]


def tozala(s: str) -> str:
    for eski, yangi in _ALMASH:
        s = re.sub(eski, yangi, s)
    # Yonma-yon turgan ikki matematika bo'lagi birlashtiriladi:
    # `$v_{0}$$\cdot$t` o'rniga `$v_{0}\cdot t$` toza teriladi.
    s = s.replace("$$\\cdot$", "\\cdot$").replace("$\\cdot$$", "$\\cdot ")
    return s


def variantlar(a, b, c, d):
    return (
        "\n\\par\\medskip\n"
        "\\noindent\\begin{tabular}{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}\n"
        f"A) {a} & B) {b} \\\\[1.6ex]\n"
        f"C) {c} & D) {d}\n"
        "\\end{tabular}"
    )


def misol(mt, ball, matn, shakl, vars_, kalit, izoh, qadamlar):
    tana = matn
    if shakl:
        tana += "\n\\shakl{" + shakl.strip() + "}"
    return {
        "method_type_id": mt,
        "difficulty_ball": ball,
        "latex_body": tana + variantlar(*vars_),
        "answer_key": kalit,
        "answer_explanation": tozala(izoh),
        "manba": MANBA,
        "bet": "-",
        "qadamlar": [tozala(q) for q in qadamlar],
    }


M = []

# ── 1. y-t grafigidan yerdan balandlik ──────────────────────────
M.append(misol(
    4586, 3,
    "Rasmda tik yuqoriga otilgan jismning yerdan hisoblangan balandligi "
    "$y$ ning vaqtga bog'lanish grafigi keltirilgan. Jism otilgan "
    "boshlang'ich tezlikni toping. $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=9mm, y=1.6mm, >={Stealth[length=1.4mm]}]
  \draw[->] (-0.3,0) -- (4.6,0) node[below right, font=\scriptsize] {$t$, s};
  \draw[->] (0,-3) -- (0,36) node[above left, font=\scriptsize] {$y$, m};
  \draw[kul, very thin] (0,10) -- (4,10);
  \draw[tzaso, very thick] plot[domain=0:4, samples=40] (\x, {10 + 20*\x - 5*\x*\x});
  \fill[tzurg] (0,10) circle (1.6pt);
  \fill[tzurg] (2,30) circle (1.6pt);
  \node[left, font=\scriptsize] at (0,10) {$10$};
  \node[left, font=\scriptsize] at (0,30) {$30$};
  \node[below, font=\scriptsize] at (2,0) {$2$};
  \node[below, font=\scriptsize] at (4,0) {$4$};
  \draw[kul, dashed, very thin] (2,0) -- (2,30);
  \draw[kul, dashed, very thin] (0,30) -- (2,30);
\end{tikzpicture}
""",
    ("$10$ m/s", "$15$ m/s", "$20$ m/s", "$25$ m/s"),
    "C)~$20$ m/s",
    "Grafikda cho'qqi t=2 s da, demak ko'tarilish vaqti 2 s va v0 = g*t = 20 m/s.",
    [
        "Berilgan: grafikdan t_ko't = 2 s (cho'qqi shu paytda), g = 10 m/s2. Topish: v0.",
        "Cho'qqida tezlik nolga aylanadi, shuning uchun ko'tarilish vaqti v0/g ga teng.",
        "v0 = g*t_ko't = 10*2 = 20 m/s.",
        "Tekshirish: h_max = v0^2/(2g) = 400/20 = 20 m, grafikda ham y 10 m dan 30 m gacha ko'tarilgan.",
    ],
))

# ── 2. v-t grafigidan tezlik proyeksiyasi ───────────────────────
M.append(misol(
    4958, 3,
    "Rasmda tik yuqoriga otilgan jism tezligi proyeksiyasining vaqtga "
    "bog'lanish grafigi berilgan. Yuqoriga yo'nalish musbat deb olingan. "
    "Jismning $t=5$ s dagi tezlik proyeksiyasini toping.",
    r"""
\begin{tikzpicture}[x=8mm, y=0.8mm, >={Stealth[length=1.4mm]}]
  \draw[->] (-0.3,0) -- (5.7,0) node[below right, font=\scriptsize] {$t$, s};
  \draw[->] (0,-28) -- (0,36) node[above left, font=\scriptsize] {$v$, m/s};
  \draw[tzaso, very thick] (0,30) -- (5,-20);
  \fill[tzurg] (0,30) circle (1.6pt);
  \fill[tzurg] (3,0) circle (1.6pt);
  \fill[tzurg] (5,-20) circle (1.6pt);
  \node[left, font=\scriptsize] at (0,30) {$30$};
  \node[left, font=\scriptsize] at (0,-20) {$-20$};
  \node[above right, font=\scriptsize] at (3,0) {$3$};
  \node[above left, font=\scriptsize] at (5,0) {$5$};
  \draw[kul, dashed, very thin] (5,0) -- (5,-20);
  \draw[kul, dashed, very thin] (0,-20) -- (5,-20);
\end{tikzpicture}
""",
    ("$20$ m/s", "$-20$ m/s", "$-30$ m/s", "$0$"),
    "B)~$-20$ m/s",
    "v = v0 - g*t = 30 - 10*5 = -20 m/s; ishora jism pastga tushayotganini bildiradi.",
    [
        "Berilgan: grafikdan v0 = 30 m/s, t = 5 s, g = 10 m/s2. Topish: v(5).",
        "Tezlik proyeksiyasi chiziqli kamayadi: v = v0 - g*t.",
        "v = 30 - 10*5 = 30 - 50 = -20 m/s.",
        "Manfiy ishora tezlik pastga yo'nalganini, ya'ni jism allaqachon tushayotganini bildiradi.",
    ],
))

# ── 3. Ikki jism orasidagi masofa ───────────────────────────────
M.append(misol(
    3853, 3,
    "Rasmda ko'rsatilganidek, yerdan tik yuqoriga $v_{0}=20$ m/s tezlik "
    "bilan jism otilgan paytda, uning tepasida $60$ m balandlikdan "
    "ikkinchi jism boshlang'ich tezliksiz qo'yib yuborildi. "
    "$2$ s dan keyin jismlar orasidagi masofani toping. $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.9,0) -- (2.0,0);
  \foreach \x in {-1.7,-1.4,...,1.9}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[kul, dashed, very thin] (0,0) -- (0,4.2);
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.45,0) -- (1.45,4.2)
        node[midway, right, font=\scriptsize] {$60$ m};
  \fill[tzurg] (0,4.2) circle (2.6pt);
  \draw[->, very thick, tzurg] (0,4.0) -- (0,3.4);
  \node[left, font=\scriptsize] at (-0.1,3.7) {$v_{0}=0$};
  \fill[tzaso] (0,0.12) circle (2.6pt);
  \draw[->, very thick, tzaso] (0,0.36) -- (0,1.15);
  \node[left, font=\scriptsize] at (-0.1,0.9) {$v_{0}=20$ m/s};
\end{tikzpicture}
""",
    ("$10$ m", "$20$ m", "$30$ m", "$40$ m"),
    "B)~$20$ m",
    "Ikki jism ham bir xil g bilan harakatlangani uchun masofa s = 60 - v0*t = 60 - 40 = 20 m.",
    [
        "Berilgan: h = 60 m, v0 = 20 m/s, t = 2 s, g = 10 m/s2. Topish: jismlar orasidagi masofa.",
        "Pastdagi jismning balandligi: y1 = v0*t - g*t^2/2 = 20*2 - 5*4 = 40 - 20 = 20 m.",
        "Yuqoridagi jismning balandligi: y2 = 60 - g*t^2/2 = 60 - 20 = 40 m.",
        "Ular orasidagi masofa: s = y2 - y1 = 40 - 20 = 20 m.",
        "Qisqa yo'l: ikkalasining tezlanishi bir xil, shuning uchun s = 60 - v0*t = 60 - 40 = 20 m.",
    ],
))

# ── 4. Minoradan tik yuqoriga otish ─────────────────────────────
M.append(misol(
    4961, 4,
    "Rasmda tasvirlangan balandligi $H=75$ m bo'lgan minora tepasidan "
    "sharcha tik yuqoriga $v_{0}=10$ m/s tezlik bilan otildi. Sharcha "
    "yerga qancha vaqtda tushadi? $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.2,0) -- (2.9,0);
  \foreach \x in {-1.0,-0.7,...,2.8}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \fill[tzoch] (-0.4,0) rectangle (0.4,3.4);
  \draw[thick] (-0.4,0) rectangle (0.4,3.4);
  \foreach \y in {0.68,1.36,2.04,2.72}
    \draw[kul, very thin] (-0.4,\y) -- (0.4,\y);
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (2.0,0) -- (2.0,3.4)
        node[midway, right, font=\scriptsize] {$H=75$ m};
  \fill[tzurg] (0,3.55) circle (2.4pt);
  \draw[->, very thick, tzurg] (0,3.75) -- (0,4.5);
  \node[left, font=\scriptsize] at (-0.15,4.15) {$v_{0}=10$ m/s};
  \draw[kul, dashed, very thin] (1.05,4.1) .. controls (1.4,2.3) .. (1.05,0.05);
\end{tikzpicture}
""",
    ("$3$ s", "$4$ s", "$5$ s", "$6$ s"),
    "C)~$5$ s",
    "-75 = 10t - 5t^2 tenglamadan t^2 - 2t - 15 = 0, musbat ildiz t = 5 s.",
    [
        "Berilgan: H = 75 m, v0 = 10 m/s (yuqoriga), g = 10 m/s2. Topish: t.",
        "Sanoq boshini otilgan nuqtada, musbat yo'nalishni yuqoriga olamiz; yer sathi 75 m pastda.",
        "-75 = v0*t - g*t^2/2 = 10t - 5t^2.",
        "5t^2 - 10t - 75 = 0, ikkala tomonni 5 ga bo'lamiz: t^2 - 2t - 15 = 0.",
        "D = 4 + 60 = 64, t = (2 + 8)/2 = 5 s (manfiy ildiz tashlanadi).",
    ],
))

# ── 5. Tomchilar ────────────────────────────────────────────────
M.append(misol(
    3854, 3,
    "Rasmda jo'mrakdan teng $\\tau=0{,}2$ s vaqt oralig'ida uzilib "
    "tushayotgan tomchilar tasvirlangan. To'rtinchi tomchi uzilgan "
    "paytda birinchi tomchi jo'mrakdan qancha pastda bo'ladi? "
    "$g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.4mm]}]
  \draw[thick] (-0.95,4.85) -- (0.2,4.85) -- (0.2,4.55);
  \draw[thick] (-0.95,4.85) -- (-0.95,5.1);
  \node[above, font=\scriptsize] at (-0.45,4.92) {jo'mrak};
  % Holatlar 1:3:5 nisbatda: uzilgandan beri o'tgan vaqt 0, tau, 2tau, 3tau.
  \foreach \y/\n in {4.5/4, 4.15/3, 3.1/2, 1.35/1} {
    \fill[tzaso] (0.2,\y) circle (2.4pt);
    \node[right=4pt, font=\scriptsize] at (0.2,\y) {\n};
  }
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.5,4.5) -- (1.5,1.35)
        node[midway, right, font=\scriptsize] {$h_{1}$};
  \draw[->, very thick, tzurg] (-0.6,3.6) -- (-0.6,2.7);
  \node[left, font=\scriptsize] at (-0.62,3.15) {$g$};
\end{tikzpicture}
""",
    ("$0{,}6$ m", "$1{,}2$ m", "$1{,}8$ m", "$2{,}4$ m"),
    "C)~$1{,}8$ m",
    "Birinchi tomchi 3*tau = 0,6 s tushgan: h = g*t^2/2 = 5*0,36 = 1,8 m.",
    [
        "Berilgan: tau = 0,2 s, tomchilar soni 4, g = 10 m/s2. Topish: h1.",
        "Birinchi tomchi to'rtinchisidan 3 ta oraliq oldin uzilgan, demak u 3*tau vaqt tushgan.",
        "t = 3*0,2 = 0,6 s.",
        "h1 = g*t^2/2 = 10*0,36/2 = 1,8 m.",
    ],
))

# ── 6. Quduq va tovush kechikishi ───────────────────────────────
M.append(misol(
    4053, 5,
    "Rasmda tasvirlangan quduq og'zidan tosh boshlang'ich tezliksiz "
    "tashlandi. Toshning suvga urilish tovushi tashlangandan $3{,}15$ s "
    "keyin eshitildi. Quduq chuqurligini toping. Tovush tezligi "
    "$300$ m/s, $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-2.2,0) -- (-0.75,0);
  \draw[thick] (0.75,0) -- (2.2,0);
  \foreach \x in {-2.0,-1.7,-1.4,-1.1}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \foreach \x in {0.95,1.25,1.55,1.85}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[thick] (-0.75,0) -- (-0.75,-3.3) -- (0.75,-3.3) -- (0.75,0);
  \fill[tzoch] (-0.75,-3.3) rectangle (0.75,-2.95);
  \draw[kul] (-0.75,-2.95) -- (0.75,-2.95);
  \node[font=\scriptsize] at (0,-3.14) {suv};
  % tosh o'ng tomonda tushadi, tovush chap tomonda qaytadi
  \fill[tzurg] (0.35,-0.4) circle (2.2pt);
  \draw[->, very thick, tzurg] (0.35,-0.62) -- (0.35,-1.5);
  \node[right, font=\scriptsize] at (0.42,-1.06) {tosh};
  \draw[->, very thick, tzaso] (-0.35,-2.75) -- (-0.35,-0.35);
  \node[left, font=\scriptsize] at (-0.42,-1.55) {tovush};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.35,0) -- (1.35,-2.95)
        node[midway, right, font=\scriptsize] {$h$};
\end{tikzpicture}
""",
    ("$40$ m", "$45$ m", "$50$ m", "$55$ m"),
    "B)~$45$ m",
    "t_tushish = 3 s, h = 5*9 = 45 m, tovush 45/300 = 0,15 s; jami 3,15 s.",
    [
        "Berilgan: t_jami = 3,15 s, v_tovush = 300 m/s, g = 10 m/s2. Topish: h.",
        "Jami vaqt ikki qismdan iborat: toshning tushish vaqti va tovushning qaytish vaqti.",
        "t_tushish + h/v_tovush = 3,15, bunda h = g*t_tushish^2/2 = 5*t_tushish^2.",
        "t_tushish = 3 s deb sinab ko'ramiz: h = 5*9 = 45 m, tovush vaqti 45/300 = 0,15 s.",
        "3 + 0,15 = 3,15 s - shart bajarildi, demak h = 45 m.",
    ],
))

# ── 7. Berilgan balandlikni ikki marta o'tish ───────────────────
M.append(misol(
    2237, 4,
    "Rasmda tik yuqoriga $v_{0}=30$ m/s tezlik bilan otilgan jism va "
    "$h=25$ m sath ko'rsatilgan. Jism bu sathdan ko'tarilayotganda "
    "$t_{1}$ paytda, tushayotganda $t_{2}$ paytda o'tadi. "
    "$t_{2}-t_{1}$ ayirmani toping. $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.3,0) -- (2.4,0);
  \foreach \x in {-1.1,-0.8,...,2.3}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[kul, dashed] (-0.6,1.7) -- (2.6,1.7);
  \node[above right, font=\scriptsize] at (2.0,1.72) {$h=25$ m};
  \draw[tzaso, very thick] (0,0.05) .. controls (0.6,3.4) and (1.2,3.4) .. (1.8,0.05);
  \fill[tzurg] (0.34,1.7) circle (2.4pt);
  \node[below left, font=\scriptsize] at (0.36,1.66) {$t_{1}$};
  \fill[tzurg] (1.46,1.7) circle (2.4pt);
  \node[below right, font=\scriptsize] at (1.44,1.66) {$t_{2}$};
  \draw[->, very thick, tzaso] (0,0.15) -- (0,1.0);
  \node[left, font=\scriptsize] at (-0.08,0.62) {$v_{0}$};
\end{tikzpicture}
""",
    ("$2$ s", "$3$ s", "$4$ s", "$5$ s"),
    "C)~$4$ s",
    "25 = 30t - 5t^2 dan t1 = 1 s, t2 = 5 s; ayirma 4 s.",
    [
        "Berilgan: v0 = 30 m/s, h = 25 m, g = 10 m/s2. Topish: t2 - t1.",
        "Balandlik tenglamasi: h = v0*t - g*t^2/2, ya'ni 25 = 30t - 5t^2.",
        "5t^2 - 30t + 25 = 0, ikkala tomonni 5 ga bo'lamiz: t^2 - 6t + 5 = 0.",
        "D = 36 - 20 = 16, t1 = (6 - 4)/2 = 1 s, t2 = (6 + 4)/2 = 5 s.",
        "t2 - t1 = 5 - 1 = 4 s.",
    ],
))

# ── 8. Ko'tarilayotgan shardan tashlangan jism ──────────────────
M.append(misol(
    4048, 5,
    "Rasmda tasvirlangan havo shari tik yuqoriga $15$ m/s o'zgarmas "
    "tezlik bilan ko'tarilmoqda. Yerdan $90$ m balandlikda shardan yuk "
    "qo'yib yuborildi. Yuk yerga qancha vaqtda tushadi? $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.3,0) -- (2.5,0);
  \foreach \x in {-1.1,-0.8,...,2.4}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[tzaso, thick] (0,4.35) ellipse (0.42 and 0.52);
  \draw[tzaso] (-0.17,3.93) -- (-0.1,3.55);
  \draw[tzaso] (0.17,3.93) -- (0.1,3.55);
  \draw[tzaso, thick] (-0.16,3.55) rectangle (0.16,3.35);
  \draw[->, very thick, tzaso] (0.75,3.9) -- (0.75,4.7);
  \node[right, font=\scriptsize] at (0.78,4.3) {$15$ m/s};
  \fill[tzurg] (0,3.2) circle (2.4pt);
  \node[left, font=\scriptsize] at (-0.25,3.14) {yuk};
  \draw[kul, dashed, very thin] (0,3.15) -- (0,0.05);
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.75,0) -- (1.75,3.35)
        node[midway, right, font=\scriptsize] {$90$ m};
\end{tikzpicture}
""",
    ("$4$ s", "$5$ s", "$6$ s", "$7$ s"),
    "C)~$6$ s",
    "Yuk shar bilan birga 15 m/s yuqoriga harakatlanayotgan edi: -90 = 15t - 5t^2, t = 6 s.",
    [
        "Berilgan: h = 90 m, v0 = 15 m/s (yuqoriga, shar tezligi), g = 10 m/s2. Topish: t.",
        "Qo'yib yuborilgan payt yuk sharning tezligini saqlab qoladi - u ham 15 m/s yuqoriga.",
        "Sanoq boshi qo'yib yuborilgan nuqtada, musbat yo'nalish yuqoriga: -90 = 15t - 5t^2.",
        "5t^2 - 15t - 90 = 0, 5 ga bo'lamiz: t^2 - 3t - 18 = 0.",
        "D = 9 + 72 = 81, t = (3 + 9)/2 = 6 s.",
    ],
))

# ── 9. Vagondan tik otilgan jism ────────────────────────────────
M.append(misol(
    4057, 4,
    "Rasmda tasvirlangan vagon gorizontal yo'lda $6$ m/s o'zgarmas "
    "tezlik bilan harakatlanmoqda. Vagon polidan tik yuqoriga "
    "$v_{0}=20$ m/s tezlik bilan sharcha otildi. Sharcha vagon polining "
    "qayeriga tushadi? Havo qarshiligi hisobga olinmasin.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.7,0) -- (2.7,0);
  \foreach \x in {-1.5,-1.2,...,2.6}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[thick] (-1.2,0.28) rectangle (1.9,1.75);
  \fill[tzoch] (-1.2,0.28) rectangle (1.9,1.75);
  \draw[thick] (-1.2,0.28) rectangle (1.9,1.75);
  \draw[thick] (-0.75,0.28) circle (0.28);
  \draw[thick] (1.45,0.28) circle (0.28);
  \node[font=\scriptsize] at (1.2,1.35) {vagon};
  \draw[->, very thick, tzaso] (2.05,1.0) -- (2.75,1.0);
  \node[above, font=\scriptsize] at (2.4,1.02) {$6$ m/s};
  \fill[tzurg] (-0.25,0.42) circle (2.2pt);
  \draw[->, very thick, tzurg] (-0.25,0.6) -- (-0.25,1.6);
  \node[left, font=\scriptsize] at (-0.3,1.1) {$v_{0}$};
\end{tikzpicture}
""",
    ("otilgan nuqtadan $24$ m orqada",
     "otilgan nuqtadan $24$ m oldinda",
     "aynan otilgan nuqtaga",
     "otilgan nuqtadan $12$ m orqada"),
    "C)~aynan otilgan nuqtaga",
    "Sharcha vagonning 6 m/s gorizontal tezligini saqlaydi, shuning uchun vagonga nisbatan faqat vertikal harakatlanadi.",
    [
        "Berilgan: vagon tezligi 6 m/s (gorizontal), v0 = 20 m/s (vertikal). Topish: tushish nuqtasi.",
        "Otilish paytida sharcha vagonning gorizontal tezligini ham olgan bo'ladi: 6 m/s.",
        "Gorizontal yo'nalishda sharchaga kuch ta'sir qilmaydi, demak u 6 m/s ni saqlaydi.",
        "Uchish vaqti t = 2*v0/g = 40/10 = 4 s; shu vaqtda sharcha ham, vagon ham 6*4 = 24 m yuradi.",
        "Gorizontal ko'chishlari teng bo'lgani uchun sharcha aynan otilgan nuqtaga tushadi.",
    ],
))

# ── 10. Interval bilan otilgan ikki jism ────────────────────────
M.append(misol(
    4578, 5,
    "Rasmda bitta nuqtadan tik yuqoriga bir xil $v_{0}=30$ m/s tezlik "
    "bilan, $2$ s oraliq bilan otilgan ikki jismning traektoriyalari "
    "keltirilgan. Jismlar qanday balandlikda uchrashadi? $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1.05cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-0.5,0) -- (2.9,0);
  \foreach \x in {-0.3,0.0,...,2.8}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[tzaso, very thick] (0,0.05) .. controls (0.5,2.9) and (1.0,2.9) .. (1.5,0.05);
  \draw[tzurg, very thick, dashed] (0.62,0.05) .. controls (1.12,2.9) and (1.62,2.9) .. (2.12,0.05);
  \node[tzaso, font=\scriptsize] at (0.3,2.35) {1};
  \node[tzurg, font=\scriptsize] at (2.0,2.35) {2};
  \draw[kul, dashed, very thin] (-0.25,1.55) -- (2.6,1.55);
  \node[right, font=\scriptsize] at (2.6,1.55) {$h$};
  \fill[black] (1.31,1.55) circle (2.2pt);
  \draw[->, very thick, tzaso] (0,0.12) -- (0,0.85);
  \node[left, font=\scriptsize] at (-0.06,0.5) {$v_{0}$};
\end{tikzpicture}
""",
    ("$25$ m", "$40$ m", "$45$ m", "$60$ m"),
    "B)~$40$ m",
    "Balandliklar tenglashishidan t = 4 s, h = 30*4 - 5*16 = 40 m.",
    [
        "Berilgan: v0 = 30 m/s, oraliq tau = 2 s, g = 10 m/s2. Topish: uchrashuv balandligi h.",
        "Vaqtni birinchi jism otilgan paytdan hisoblaymiz; ikkinchi jismning harakat vaqti (t - 2).",
        "Uchrashuv sharti - balandliklar teng: 30t - 5t^2 = 30(t-2) - 5(t-2)^2.",
        "O'ng tomonni ochamiz: 30t - 60 - 5t^2 + 20t - 20; 30t va -5t^2 hadlari qisqaradi.",
        "0 = -80 + 20t, demak t = 4 s.",
        "h = 30*4 - 5*4^2 = 120 - 80 = 40 m. Tekshirish (2-jism, 2 s): 30*2 - 5*4 = 40 m.",
    ],
))

# ── 11. Oxirgi sekunddagi yo'l ──────────────────────────────────
M.append(misol(
    2236, 4,
    "Rasmda $80$ m balandlikdan boshlang'ich tezliksiz erkin tushayotgan "
    "jismning har sekunddagi holatlari ko'rsatilgan. Jism tushishining "
    "oxirgi sekundi ichida qancha yo'l o'tadi? $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.4mm]}]
  % Yer sathi nuqtadan sal pastda: aks holda "4 s" yorlig'i shtrixlar
  % ostida qolib ketadi.
  \draw[thick] (-1.0,-0.3) -- (3.4,-0.3);
  \foreach \x in {-0.8,-0.5,...,3.3}
    \draw[thick] (\x,-0.3) -- ++(-0.16,-0.16);
  \draw[kul, dashed, very thin] (0,-0.3) -- (0,5.05);
  % 1:3:5:7 nisbat -- 0, 5, 20, 45, 80 m ga mos
  \foreach \y/\n in {5.0/0, 4.6875/1, 3.75/2, 2.1875/3, 0.0/4} {
    \fill[tzaso] (0,\y) circle (2.4pt);
    \node[left=4pt, font=\scriptsize] at (0,\y) {\n\,s};
  }
  \draw[tzurg, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (0.9,2.1875) -- (0.9,0.0);
  \node[right, font=\scriptsize, align=left] at (0.98,1.1) {oxirgi\\sekund};
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (2.7,5.0) -- (2.7,0.0)
        node[midway, right, font=\scriptsize] {$80$ m};
\end{tikzpicture}
""",
    ("$20$ m", "$25$ m", "$35$ m", "$40$ m"),
    "C)~$35$ m",
    "T = 4 s, S_4 = g(2*4 - 1)/2 = 35 m.",
    [
        "Berilgan: h = 80 m, v0 = 0, g = 10 m/s2. Topish: oxirgi sekunddagi yo'l.",
        "Avval to'la tushish vaqtini topamiz: 80 = 5*T^2, T^2 = 16, T = 4 s.",
        "n-sekunddagi yo'l formulasi: S_n = g*(2n - 1)/2.",
        "n = 4 uchun: S_4 = 10*(8 - 1)/2 = 35 m.",
        "Tekshirish: h(4) - h(3) = 80 - 45 = 35 m.",
    ],
))

# ── 12. Cho'qqidagi tezlanish (sifat) ───────────────────────────
M.append(misol(
    4054, 2,
    "Rasmda tik yuqoriga otilgan jismning traektoriyasi va cho'qqi "
    "nuqtasi ko'rsatilgan. Cho'qqi nuqtada jismning tezligi va "
    "tezlanishi haqida qaysi javob to'g'ri?",
    r"""
\begin{tikzpicture}[x=1.1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-0.4,0) -- (2.4,0);
  \foreach \x in {-0.2,0.1,...,2.3}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[tzaso, very thick] (0,0.05) .. controls (0.66,2.9) and (1.34,2.9) .. (2.0,0.05);
  \fill[tzurg] (1.0,2.18) circle (2.6pt);
  \node[above, font=\scriptsize] at (1.0,2.3) {cho'qqi: $v=0$};
  \draw[->, very thick, tzurg] (1.0,2.05) -- (1.0,1.35);
  \node[right, font=\scriptsize] at (1.05,1.7) {$g$};
  \draw[->, very thick, tzaso] (0,0.12) -- (0,0.9);
  \node[left, font=\scriptsize] at (-0.06,0.55) {$v_{0}$};
\end{tikzpicture}
""",
    ("$v=0$, $a=0$",
     "$v=0$, $a=10$ m/s$^{2}$ pastga",
     "$v=0$, $a=10$ m/s$^{2}$ yuqoriga",
     "$v=v_{0}$, $a=0$"),
    "B)~$v=0$, $a=10$ m/s$^{2}$ pastga",
    "Cho'qqida tezlik nolga aylanadi, lekin og'irlik kuchi yo'qolmaydi - tezlanish g ga teng va pastga yo'nalgan.",
    [
        "Berilgan: tik yuqoriga otilgan jism, cho'qqi nuqta. Topish: v va a.",
        "Cho'qqida harakat yo'nalishi almashadi, shuning uchun vertikal tezlik nolga aylanadi: v = 0.",
        "Tezlanish esa og'irlik kuchidan kelib chiqadi, u butun harakat davomida o'zgarmaydi.",
        "Demak cho'qqida ham a = g = 10 m/s2 va pastga yo'nalgan.",
        "Tezlik nolga teng bo'lishi tezlanish nolga teng degani emas - bu eng ko'p uchraydigan xato.",
    ],
))

# ── 13. Yo'l va ko'chish ────────────────────────────────────────
M.append(misol(
    4055, 3,
    "Rasmda tik yuqoriga $v_{0}=20$ m/s tezlik bilan otilib, yana "
    "otilgan nuqtaga qaytib tushgan jismning harakati ko'rsatilgan. "
    "Jismning to'la yo'li va ko'chish moduli qanday? $g=10$ m/s$^{2}$.",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.7,0) -- (2.6,0);
  \foreach \x in {-1.5,-1.2,...,2.5}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  \draw[tzaso, very thick, ->] (-0.16,0.08) -- (-0.16,2.35);
  \draw[tzurg, very thick, ->] (0.16,2.35) -- (0.16,0.08);
  \draw[kul, dashed] (-0.55,2.35) -- (1.9,2.35);
  \draw[kul, {Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (1.7,0) -- (1.7,2.35)
        node[midway, right, font=\scriptsize] {$h_{\max}$};
  \node[left, font=\scriptsize, tzaso] at (-0.26,1.2) {yuqoriga};
  \node[right, font=\scriptsize, tzurg] at (0.26,1.2) {pastga};
  \fill[black] (0,0) circle (2.4pt);
\end{tikzpicture}
""",
    ("$S=40$ m, $|\\Delta r|=0$",
     "$S=20$ m, $|\\Delta r|=20$ m",
     "$S=40$ m, $|\\Delta r|=40$ m",
     "$S=0$, $|\\Delta r|=0$"),
    "A)~$S=40$ m, $|\\Delta r|=0$",
    "h_max = 20 m, yo'l S = 2h = 40 m, boshlang'ich va oxirgi nuqta ustma-ust tushgani uchun ko'chish nolga teng.",
    [
        "Berilgan: v0 = 20 m/s, jism otilgan nuqtaga qaytdi, g = 10 m/s2. Topish: S va |dr|.",
        "Ko'tarilish balandligi: h_max = v0^2/(2g) = 400/20 = 20 m.",
        "Yo'l - bosib o'tilgan masofa, u ko'tarilish va tushishning yig'indisi: S = 2*h_max = 40 m.",
        "Ko'chish - boshlang'ich nuqtadan oxirgi nuqtaga vektor; ular ustma-ust tushgan.",
        "Demak |dr| = 0. Yo'l va ko'chishni adashtirmaslik kerak.",
    ],
))

# ── 14. Harakat bosqichlari (sifat) ─────────────────────────────
M.append(misol(
    4587, 2,
    "Rasmda tik yuqoriga otilgan jism harakatining ikki bosqichi - "
    "ko'tarilish va tushish - va ularning tezlik hamda tezlanish "
    "vektorlari ko'rsatilgan. Bu harakat haqida qaysi javob to'g'ri?",
    r"""
\begin{tikzpicture}[x=1cm, y=1cm, >={Stealth[length=1.6mm]}]
  \draw[thick] (-1.7,0) -- (4.3,0);
  \foreach \x in {-1.5,-1.2,...,4.2}
    \draw[thick] (\x,0) -- ++(-0.16,-0.16);
  % ko'tarilish bosqichi (chapda)
  \fill[tzaso] (-0.35,1.6) circle (2.4pt);
  \draw[->, very thick, tzaso] (-0.35,1.82) -- (-0.35,2.7);
  \node[left, font=\scriptsize] at (-0.42,2.26) {$v$};
  \draw[->, very thick, tzurg] (0.05,1.82) -- (0.05,0.94);
  \node[right, font=\scriptsize] at (0.12,1.38) {$g$};
  \node[font=\scriptsize, align=center] at (-0.15,3.3)
        {ko'tarilish:\\sekinlanuvchan};
  % tushish bosqichi (o'ngda)
  \fill[tzaso] (2.75,1.6) circle (2.4pt);
  \draw[->, very thick, tzaso] (2.75,1.38) -- (2.75,0.5);
  \node[right, font=\scriptsize] at (2.82,0.94) {$v$};
  \draw[->, very thick, tzurg] (2.35,1.38) -- (2.35,0.5);
  \node[left, font=\scriptsize] at (2.28,0.94) {$g$};
  \node[font=\scriptsize, align=center] at (2.55,3.3)
        {tushish:\\tezlanuvchan};
\end{tikzpicture}
""",
    ("ko'tarilishda $a=g$, tushishda $a=0$",
     "ikkala bosqichda ham $a=g$, pastga yo'nalgan",
     "ko'tarilishda $a$ yuqoriga, tushishda pastga",
     "$a$ tezlik bilan birga o'zgarib boradi"),
    "B)~ikkala bosqichda ham $a=g$, pastga yo'nalgan",
    "Ikkala bosqichda ham jismga faqat og'irlik kuchi ta'sir qiladi, shuning uchun a = g = const va doim pastga yo'nalgan.",
    [
        "Berilgan: tik yuqoriga otilgan jism, ko'tarilish va tushish bosqichlari. Topish: to'g'ri tasnif.",
        "Ikkala bosqichda ham jismga faqat og'irlik kuchi ta'sir qiladi (havo qarshiligi yo'q).",
        "Demak tezlanish o'zgarmaydi: a = g = 10 m/s2 va doimo pastga yo'nalgan.",
        "Ko'tarilishda v yuqoriga, g pastga - qarama-qarshi, shuning uchun harakat sekinlanuvchan.",
        "Tushishda v ham, g ham pastga - bir tomonga, shuning uchun harakat tezlanuvchan.",
        "Harakat turi o'zgargani bilan tezlanish o'zgarmaydi.",
    ],
))

import innova_267
import innova_267b

M.extend(innova_267.qur(misol))
M.extend(innova_267b.qur(misol))

CHIQISH.write_text(
    json.dumps({"topic_id": 267,
                "izoh": "07-qism (erkin tushish) uchun chizmali misollar. "
                        "Bazadagi chizmali savollar 5 variantli yoki "
                        "needs_human bo'lgani uchun qo'llanmaga tushmagan edi.",
                "misollar": M},
               ensure_ascii=False, indent=2),
    encoding="utf-8")
print(f"{len(M)} ta chizmali misol yozildi -> {CHIQISH}")
