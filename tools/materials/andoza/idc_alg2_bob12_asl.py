# -*- coding: utf-8 -*-
"""IDC "2-kitob" 12-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Arifmetik progressiya yig'indisi", 162--174-bet
(javob kaliti 174--175-betda, 176-bet -- "Qaydlar uchun"
bo'sh varaq).

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA: 6 ta (72, 73, 74, 75 -- katakli kvadratlar ketma-ketligi;
76, 77 -- uchburchak shaklidagi aylanalar).

MANBA HOLATI. 121 masalaning 121 tasi ham skandan o'qildi va
kitobning 174--175-betidagi javob kaliti bilan hisoblab
tekshirildi (121/121 mos) --- `SOURCE_VERIFIED`.

  * 104-masala. Shartning OXIRI kitobning o'ng chetida qirqilgan
    (skanda ham, betning o'zida ham). Ko'rinib turgan qism:
    "... = 15 bo'lsa, $x^{2}-$" va undan keyin bitta harfning
    boshlanishi. Harf shakli "x" ga mos; kalit (930) ham buni
    bir qiymatli tasdiqlaydi: $x=31$ da $x^{2}-x=930$.
    Ya'ni matn SKANDAN o'qildi, kalit faqat TASDIQ uchun
    ishlatildi.

  * 72--75-masalalardagi BO'YALGAN kataklar. 3x3 shaklda
    bo'yalgan kataklar skanda aniq ko'rinadi: yuqoridan
    1-qatorda 1 ta, 2-qatorda 2 ta, 3-qatorda 3 ta (chapdan).
    1x1, 2x2 va 4x4 shakllarda bo'yov skanda so'nib ketgan,
    lekin uchta kalit ham xuddi shu qonuniyatni bir qiymatli
    tasdiqlaydi: bo'yalgan kataklar soni = 1+2+...+n.
      72: 50-shaklda bo'yalgan = 1275 = 50*51/2
      73: 40-shaklda bo'yalmagan = 780 = 40^2 - 40*41/2
      74: 15-shaklda bo'yalmagan = 105 = 15^2 - 15*16/2

112--121-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.

    python tools/materials/andoza/idc_alg2_bob12_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_12-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 12, 162, 174, 121
NOM = "Arifmetik progressiya yig'indisi"

IQTIDORLI = 112
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    36: "36-45. Yig'indini hisoblang.",
    105: "105-111. Yig'indini hisoblang.",
}


def bersa(berilgan: str, soralgan: str) -> str:
    return r"Agar $%s$ bo'lsa, $%s$ ni toping." % (berilgan, soralgan)


# ── chizmalar ────────────────────────────────────────────────

def kataklar() -> str:
    """1x1, 2x2, 3x3, 4x4 kataklar; pog'onali bo'yov (1+2+...+n)."""
    p = [r"\begin{tikzpicture}[x=3.2mm,y=3.2mm,line width=0.6pt]"]
    x0 = 0.0
    for n in (1, 2, 3, 4):
        for r in range(n):                 # r = pastdan qator
            yuq = n - r                    # yuqoridan qator raqami
            for c in range(n):
                if c < yuq:
                    p.append(r"\fill[black!14] (%.2f,%d) rectangle "
                             r"(%.2f,%d);" % (x0 + c, r, x0 + c + 1,
                                              r + 1))
                p.append(r"\draw (%.2f,%d) rectangle (%.2f,%d);"
                         % (x0 + c, r, x0 + c + 1, r + 1))
        x0 += n + 1.2
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


def aylanalar() -> str:
    """Uchburchak: 1, 2, 3 qator; nuqtalar; oxirgi qator 2 ... 2."""
    p = [r"\begin{tikzpicture}[x=3.0mm,y=3.0mm,line width=0.6pt]"]
    for qator in range(3):                 # 0 -- yuqori qator
        soni = qator + 1
        y = -qator * 1.74
        for i in range(soni):
            x = (i - (soni - 1) / 2.0) * 2.0
            p.append(r"\draw (%.2f,%.2f) circle (1);" % (x, y))
    p.append(r"\node at (0,-6.4) {$\cdot$};")
    p.append(r"\node at (-1.4,-6.4) {$\cdot$};")
    p.append(r"\node at (1.4,-6.4) {$\cdot$};")
    for x in (-4.0, -2.0, 2.0, 4.0):
        p.append(r"\draw (%.2f,-8.6) circle (1);" % x)
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


def chizmali(matn: str, tikz: str) -> str:
    return matn + "\n\\chizma{%%\n%s}\n" % tikz


# ── 162--164-bet, 1--34 ───────────────────────────────────────
MASALALAR: list[str] = [
    bersa(r"a_1=4\ \text{va}\ d=3", "S_7"),
    bersa(r"a_1=1\ \text{va}\ d=2", "S_{10}"),
    bersa(r"a_1=3\ \text{va}\ d=5", "S_{12}"),
    bersa(r"a_1=-5\ \text{va}\ d=4", "S_{15}"),
    bersa(r"a_1=1\ \text{va}\ d=-2", "S_{10}"),
    bersa(r"a_1=2\ \text{va}\ a_5=8", "S_5"),
    bersa(r"a_1=1{,}5\ \text{va}\ a_{10}=12{,}75", "S_{10}"),
    bersa(r"a_1=5\ \text{va}\ a_{12}=12", "S_{12}"),
    bersa(r"a_1=4\ \text{va}\ a_4=12", "S_4"),
    bersa(r"a_1=3\ \text{va}\ a_{12}=17", "S_{12}"),
    bersa(r"a_5=12\ \text{va}\ a_8=18", "S_{12}"),
    bersa(r"a_4=8\ \text{va}\ a_7=13", "S_{10}"),
    bersa(r"a_9=1\ \text{va}\ a_{15}=21", "S_{23}"),
    bersa(r"a_{12}=12", "S_{23}"),
    bersa(r"a_7=12", "S_{13}"),
    bersa(r"S_{21}=231\ \text{va}\ a_1=11", "a_{21}"),
    bersa(r"S_9=72\ \text{va}\ a_1=3", "a_9"),
    bersa(r"S_{13}=156\ \text{va}\ a_{13}=20", "a_1"),
    bersa(r"S_5=20\ \text{va}\ a_5=12", "a_1"),
    bersa(r"S_n=98,\ a_1=1\ \text{va}\ a_n=27", "n"),
    bersa(r"S_{12}=168\ \text{va}\ a_1=3", "d"),
    bersa(r"S_5=55\ \text{va}\ a_1=3", "d"),
    bersa(r"S_7=154\ \text{va}\ d=6", "a_1"),
    bersa(r"S_9=153\ \text{va}\ d=4", "a_1"),
    bersa(r"S_n=132,\ a_1=0\ \text{va}\ d=2", "n"),
    bersa(r"a_3=11\ \text{va}\ a_{12}=38", "S_{10}"),
    bersa(r"a_7=22\ \text{va}\ a_{14}=43", "S_9"),
    bersa(r"a_5=6\ \text{va}\ a_{10}=16", "S_{23}"),
    bersa(r"a_9=55\ \text{va}\ a_{12}=61", "S_5"),
    bersa(r"a_6=1\ \text{va}\ a_9=-5", "S_{16}"),
    bersa(r"S_5=30\ \text{va}\ a_4=8", "a_9"),
    bersa(r"S_9=36\ \text{va}\ a_7=24", "a_{10}"),
    bersa(r"S_5=40\ \text{va}\ a_2=6", "a_{12}"),
    bersa(r"S_8=200\ \text{va}\ a_3=19", "a_{17}"),
    bersa(r"S_{10}=250\ \text{va}\ a_4=21", "a_{12}"),
]

# ── 165-bet, 36--45: yig'indini hisoblang ─────────────────────
MASALALAR += [
    r"$4{,}5+5{,}2+5{,}9+\ldots+18{,}5$.",
    r"$95{,}1+94{,}5+93{,}9+\ldots+64{,}5$.",
    r"$\dfrac27+\dfrac{11}{14}+\dfrac97+\ldots+\dfrac{142}{7}$.",
    r"$-13{,}1-12{,}7-12{,}3-\ldots+6{,}9$.",
    r"$5+6\tfrac13+7\tfrac23+\ldots+71\tfrac23$.",
    r"$17+13+9+\ldots-63$.",
    r"$0{,}(2)+0{,}(5)+0{,}(8)+\ldots+5{,}(8)$.",
    r"$100+95+90+\ldots-75$.",
    r"$96+91+86+\ldots+6$.",
    r"$-23-19-15+\ldots+165$.",
]

# ── 166-bet, 46--54 ───────────────────────────────────────────
MASALALAR += [
    r"Umumiy hadi $a_n=2n-3$ formula bilan berilgan "
    r"ketma-ketlikning dastlabki 5 ta hadi yig'indisini toping.",
    r"Umumiy hadi $a_n=n+7$ formula bilan berilgan "
    r"ketma-ketlikning dastlabki 10 ta hadi yig'indisini toping.",
    r"Umumiy hadi $a_n=4n-2$ formula bilan berilgan "
    r"ketma-ketlikning dastlabki 15 ta hadi yig'indisini toping.",
    r"Umumiy hadi $a_n=5n-1$ formula bilan berilgan "
    r"ketma-ketlikning dastlabki 12 ta hadi yig'indisini toping.",
    r"Umumiy hadi $a_n=2n+1$ formula bilan berilgan "
    r"ketma-ketlikning dastlabki 30 ta hadi yig'indisini toping.",
    bersa(r"S_n=2n^{2}+n", "d"),
    bersa(r"S_n=3n^{2}-n", "a_1"),
    bersa(r"S_n=n^{2}", "a_5"),
    bersa(r"S_n=n^{2}-n", "d+a_1"),
]

# ── 167-bet, 55--65 ───────────────────────────────────────────
MASALALAR += [
    bersa(r"S_n=2n^{2}-3n", "a_{17}"),
    r"Dastlabki 35 ta natural son yig'indisini hisoblang.",
    r"1 dan 96 gacha bo'lgan toq sonlar yig'indisini toping.",
    r"1 dan 100 gacha bo'lgan juft natural sonlar yig'indisini "
    r"hisoblang.",
    r"150 dan katta bo'lmagan 5 ga karrali natural sonlar "
    r"yig'indisini toping.",
    r"5 ga bo'lganda 2 qoldiq qoladigan dastlabki 23 ta natural "
    r"sonlar yig'indisini toping.",
    r"13 ga karrali 3 xonali sonlar yig'indisini toping.",
    r"7 ga bo'lganda 3 qoldiq qoladigan barcha ikki xonali sonlar "
    r"yig'indisini toping.",
    r"375 dan katta bo'lmagan 4 ga karrali uch xonali sonlar "
    r"yig'indisini toping.",
    r"Barcha 4 xonali sonlar yig'indisi qanday raqam bilan "
    r"tugaydi?",
    r"$48<n<272$ oraliqdagi 3 ga bo'linadigan butun sonlar "
    r"yig'indisini toping.",
]

# ── 168--169-bet, 66--82 ──────────────────────────────────────
MASALALAR += [
    r"$-133<n\le217$ oraliqdagi 7 ga bo'linadigan butun sonlar "
    r"yig'indisini toping.",
    r"$-150<n\le156$ oraliqdagi 2 ga bo'linadigan butun sonlar "
    r"yig'indisini toping.",
    r"30 ta ketma-ket natural sonlar yig'indisi 1215 ga teng. "
    r"Bu sonlarning eng kichigi nechaga teng bo'ladi?",
    r"$(a_n)$ arifmetik progressiyada $a_1=20$ va $a_{40}=120$ "
    r"bo'lsa, progressiyaning dastlabki 40 ta hadi yig'indisini "
    r"toping.",
    r"Dastlabki 500 ta natural sonlarning o'rta arifmetigini "
    r"toping.",
    r"Dastlabki 200 ta juft natural sonlarning o'rta arifmetigini "
    r"toping.",
    chizmali(r"Quyidagi rasmdagi ketma-ketlik bo'yicha "
             r"50-o'rinda turgan shaklda nechta birlik kvadrat "
             r"bo'yalganini toping.", kataklar()),
    chizmali(r"Quyidagi rasmdagi ketma-ketlik bo'yicha "
             r"40-o'rinda turgan shaklda nechta birlik kvadrat "
             r"bo'yalmaganini toping.", kataklar()),
    chizmali(r"Quyidagi rasmdagi ketma-ketlik bo'yicha "
             r"15-o'rinda turgan shaklda nechta birlik kvadrat "
             r"bo'yalmagani toping.", kataklar()),
    chizmali(r"Quyidagi rasmdagi ketma-ketlik bo'yicha qaysi "
             r"o'rinda turgan shaklda 210 ta birlik kvadrat "
             r"bo'yalganini toping.", kataklar()),
    chizmali(r"Chizmada birinchi qatorda bitta, ikkinchi qatorda "
             r"ikkita, uchinchi qatorda uchta va hokozo aylanalar "
             r"chizilgan. Ushbu qonuniyatga ko'ra oxirgi "
             r"qatordagi aylanalar soni 40 ta bo'lsa, jami nechta "
             r"aylana mavjud?", aylanalar()),
    chizmali(r"Chizmada birinchi qatorda bitta, ikkinchi qatorda "
             r"ikkita, uchinchi qatorda uchta va hokozo aylanalar "
             r"chizilgan. Ushbu qonuniyatga ko'ra jami aylanalar "
             r"soni 325 ta bo'lsa, oxirgi qatorda nechta aylana "
             r"bor?", aylanalar()),
    r"Abbos birinchi kuni 10 ming so'm pul sarfladi. Agar u har "
    r"kuni oldingi kundagidan 2 ming so'm ko'proq pul sarflasa, "
    r"15 kunda jami qancha pul sarflaydi?",
    r"Abbos birinchi kun 20 ming so'm pul sarfladi. Agar u har "
    r"kuni oldingi kundagidan 2 ming so'm kam pul sarflasa, "
    r"10 kunda qancha pul sarflaydi?",
    r"Sotuvchi birinchi kuni 100 ta daftar sotdi. Agar u har kuni "
    r"oldingiga qaraganda 10 ta ko'proq daftar sotsa, bir haftada "
    r"qancha daftar sotadi?",
    r"Sotuvchi birinchi kuni 120 ta daftar sotdi. Agar u har kuni "
    r"oldingi kundagiga qaraganda 20 ta ko'p daftar sotsa, "
    r"1520 ta daftarni necha kunda sotib bo'ladi?",
    r"Sotuvchi har kuni oldingi kundagiga qaraganda 5 ta ko'p "
    r"daftar sotadi. Agar sotuvchi 10 kunda 525 ta daftar sotsa, "
    r"birinchi kunda nechta daftar sotgan?",
]

# ── 170--171-bet, 83--99 ──────────────────────────────────────
MASALALAR += [
    r"Arifmetik progressiyaning yettinchi hadi to'rtinchi hadidan "
    r"9 ga ortiq va ularning yig'indisi 27 ga teng. "
    r"Progressiyaning dastlabki 10 ta hadi yig'indisini toping.",
    r"Arifmetik progressiyaning dastlabki o'nta hadi yig'indisi "
    r"80 ga teng. Progressiyaning to'qqizinchi va to'rtinchi "
    r"hadlari ayirmasi 10 ga teng bo'lsa, uning beshinchi hadini "
    r"toping.",
    r"Arifmetik progressiyaning dastlabki 17 ta hadining "
    r"yig'indisi 51 ga teng. Progressiyaning to'qqizinchi "
    r"hadining kubini toping.",
    r"Arifmetik progressiyaning ikkinchi va uchinchi hadlari "
    r"yig'indisi 0,5 ga teng. Progressiyaning dastlabki to'rtta "
    r"hadi yig'indisini toping.",
    r"Beshinchi hadi $\dfrac{11}{18}$ ga teng bo'lgan arifmetik "
    r"progressiyaning dastlabki to'qqizta hadi yig'indisini "
    r"toping.",
    r"Arifmetik progressiyaning oltinchi va sakkizinchi hadlari "
    r"yig'indisi 2,5 ga teng. Bu progressiyaning dastlabki o'n "
    r"uchta hadi yig'indisini toping.",
    r"Arifmetik progressiya 35 haddan iborat. Agar $a_{19}=25$ va "
    r"$a_{17}=13$ bo'lsa, uning barcha hadlari yig'indisini "
    r"toping.",
    r"Arifmetik progressiyaning to'rtinchi va to'qqizinchi hadlari "
    r"yig'indisi 12,5 ga teng. Bu progressiyaning dastlabki o'n "
    r"ikkita hadi yig'indisini toping.",
    r"Arifmetik progressiyada $a_3+a_{38}=56$ bo'lsa, shu "
    r"progressiyaning dastlabki 40 ta hadi yig'indisini toping.",
    r"Arifmetik progressiyada $a_1+a_2+\ldots+a_{35}=150$ bo'lsa, "
    r"$a_{15}+a_{21}$ ni hisoblang.",
    r"Ikkinchi va to'rtinchi hadlari yig'indisi 2,6 ga teng "
    r"bo'lgan arifmetik progressiyaning dastlabki beshta hadi "
    r"yig'inidisini toping.",
    r"Arifmetik progressiyaning dastlabki $n$ ta hadi yig'indisi "
    r"280 ga teng. Agar $a_5+a_{n-4}=10$ bo'lsa, $n$ ni toping.",
    r"$2y-5$; $3y$; $4y+5$; $5y+10\ldots$ arifmetik "
    r"progressiyaning dastlabki 8 ta hadi yig'indisi 792 ga teng "
    r"bo'lsa, $y$ ning qiymatini toping.",
    r"$3x-1$; $4x+3$; $5x+7$; $6x+11\ldots$ arifmetik "
    r"progressiyaning dastlabki 10 ta hadi yig'indisi 495 ga teng "
    r"bo'lsa, $x$ ning qiymatini toping.",
    r"$x-y$; $x+y$; $3x-y$; 14 sonlari arifmetik progressiyaning "
    r"dastlabki to'rtta hadi bo'lsa, arifmetik progressiyaning "
    r"dastlabki 10 ta hadi yig'indisini toping.",
    r"$x+2$; $2x+4$; $3x+6$ ketma-ketlikning dastlabki 16 ta hadi "
    r"yig'indisi 480 ga teng bo'lsa, $x$ ni toping.",
    r"$x-5$; $2x-2$; $3x+1$ ketma-ketlikning dastlabki 20 ta hadi "
    r"yig'indisi 2780 ga teng bo'lsa, $x$ ni toping.",
]

# ── 172-bet, 100--104 ─────────────────────────────────────────
MASALALAR += [
    r"$\dfrac1x+\dfrac2x+\dfrac3x+\ldots+\dfrac{x-1}{x}"
    r"+\dfrac{x}{x}=100x$ bo'lsa, $x$ ni toping.",
    r"$1+3+5+\ldots+x=361$ tenglamani yeching.",
    r"$(x-3)+x+(x+3)+\ldots+(x+57)=357$ tenglamani yeching.",
    r"$\dfrac{x+1}{x}+\dfrac{x+3}{x}+\dfrac{x+5}{x}+\ldots"
    r"+\dfrac{x+97}{x}=343$ bo'lsa, $\dfrac{x+2}{x-3}$ ni toping.",
    r"$\dfrac{x-1}{x}+\dfrac{x-2}{x}+\dfrac{x-3}{x}+\ldots"
    r"+\dfrac1x=15$ bo'lsa, $x^{2}-x$ ni toping.",
]

# ── 172--173-bet, 105--111: yig'indini hisoblang ──────────────
MASALALAR += [
    r"$1^{2}+2^{2}+3^{2}+\ldots+10^{2}$",
    r"$1^{2}+2^{2}+3^{2}+\ldots+25^{2}$",
    r"$10^{2}+11^{2}+12^{2}+\ldots+25^{2}$",
    r"$17^{2}+18^{2}+19^{2}+\ldots+40^{2}$",
    r"$20^{2}+21^{2}+22^{2}+\ldots+39^{2}$",
    r"$1^{3}+2^{3}+3^{3}+\ldots+20^{3}$",
    r"$8^{3}+9^{3}+10^{3}+\ldots+25^{3}$",
]

# ── 173--174-bet, 112--121: iqtidorli o'quvchilar uchun ───────
MASALALAR += [
    r"$(x^{2}-x)+(x^{2}-x+2)+(x^{2}-x+4)+\ldots+(x^{2}-x+14)=104$ "
    r"bo'lsa, $x^{3}-x^{2}$ ni toping (bunda $x$ --- natural son).",
    r"$1\cdot2+2\cdot3+3\cdot4+\ldots+24\cdot25$",
    r"$1\cdot2+2\cdot5+3\cdot8+4\cdot11+\ldots+15\cdot44$",
    r"$1\cdot20+2\cdot19+3\cdot18+\ldots+18\cdot3+19\cdot2"
    r"+20\cdot1$",
    r"$1\cdot4+2\cdot8+3\cdot12+\ldots+30\cdot120$ yig'indida har "
    r"bir qo'shiluvchining ikkinchi ko'paytuvchisi bittaga "
    r"kamaytirilsa, yig'indi qanchaga kamayadi?",
    r"$3\cdot4+4\cdot5+5\cdot6+\ldots+21\cdot22$ yig'indining har "
    r"bir hadini birinchi ko'paytuvchisini ikkiga orttirib, "
    r"ikkinchi ko'paytuvchisini uchtaga kamaytirsak, qanday "
    r"o'zgarish hosil bo'ladi?",
    r"Agar $S_{100}=200$ va $S_{200}=100$ bo'lsa, $S_{300}$ ni "
    r"toping.",
    r"Agar $S_n=m$ va $S_m=n$ bo'lsa, $S_{m+n}$ ni toping "
    r"(bu yerda $m\ne n$).",
    r"Doskaga sonli qatorlar yozilgan. Bunda: birinchi qatorda "
    r"1 soni, 2-qatorda 3 va 5 sonlari, 3-qatorda 7, 9 va 11 "
    r"sonlari, 4-qatorda esa 13, 15, 17, 19 sonlari yozilgan va "
    r"bu ketma-ketlik cheksiz davom etadi. $x$ soni "
    r"$n$-qatordagi eng kichik son, $y$ soni esa $n+1$-qatordagi "
    r"elementlar soni. Agar $xy=730$ bo'lsa, $n$ ni toping.",
    r"Doskaga sonli qatorlar yozilgan. Bunda: birinchi qatorda "
    r"1 soni, 2-qatorda 3 va 5 sonlari, 3-qatorda 7, 9 va 11 "
    r"sonlari, 4-qatorda esa 13, 15, 17, 19 sonlari yozilgan va "
    r"bu ketma-ketlik cheksiz davom etadi. $x$ soni "
    r"$n$-qatordagi eng kichik son, $y$ soni esa $n+1$-qatordagi "
    r"elementlar soni. Agar $xy=1332$ bo'lsa, $n$ ni toping.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    list(range(46, 51)) + list(range(56, 66)) + list(range(66, 83))
    + list(range(83, 100)) + list(range(100, 105))
    + list(range(112, 122)))}


# Kitobning 174--175-betidagi javoblar bo'limi (121/121).
KALIT = [
    r"$91$", r"$100$", r"$366$", r"$345$", r"$-80$", r"$25$",
    r"$71{,}25$", r"$102$", r"$32$", r"$120$", r"$180$", r"$105$",
    r"$253$", r"$276$", r"$156$", r"$11$", r"$13$", r"$4$",
    r"$-4$", r"$7$", r"$2$", r"$4$", r"$4$", r"$1$", r"$12$",
    r"$185$", r"$144$", r"$460$", r"$215$", r"$-64$", r"$18$",
    r"$54$", r"$26$", r"$75$", r"$\tfrac{127}{3}$", r"$241{,}5$",
    r"$4149{,}6$", r"$\tfrac{2952}{7}$", r"$-158{,}1$", r"$1955$",
    r"$-483$", r"$55$", r"$450$", r"$969$", r"$3408$", r"$15$",
    r"$125$", r"$450$", r"$378$", r"$960$", r"$4$", r"$2$",
    r"$9$", r"$2$", r"$63$", r"$630$", r"$2304$", r"$2550$",
    r"$2325$", r"$1311$", r"$37674$", r"$676$", r"$16284$",
    r"$0$", r"$11877$", r"$2275$", r"$612$", r"$26$", r"$2800$",
    r"$250{,}5$", r"$201$", r"$1275$", r"$780$", r"$105$",
    r"$20$", r"$820$", r"$25$", r"360 ming", r"110 ming",
    r"$910$", r"$8$", r"$30$", r"$135$", r"$7$", r"$27$", r"$1$",
    r"$\tfrac{11}{2}$", r"$16{,}25$", r"$665$", r"$75$",
    r"$1120$", r"$\tfrac{60}{7}$", r"$6{,}5$", r"$56$",
    r"$\tfrac{173}{11}$", r"$\tfrac{13}{3}$", r"$200$",
    r"$\tfrac{26}{17}$", r"$11$", r"$\tfrac{1}{199}$", r"$37$",
    r"$-10$", r"$\tfrac{61}{31}$", r"$930$", r"$385$", r"$5525$",
    r"$5240$", r"$20644$", r"$18070$", r"$44100$", r"$104841$",
    r"$18$", r"$5200$", r"$3600$", r"$1540$", r"$465$",
    r"304 ga kamayadi", r"$-300$", r"$-n-m$", r"$9$", r"$11$",
]

BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 12-MAVZU
%%  "Arifmetik progressiya yig'indisi"
%%  (162-174-betlar, 121 masala, 6 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob12_asl.py
%%
%%  112--121-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_12-mavzu_asl.tex
%% ===============================================================
\documentclass[11pt]{article}
\usepackage[a4paper,left=12mm,right=12mm,top=16mm,bottom=16mm,
            footskip=10mm]{geometry}
\usepackage{fontspec}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{enumitem}
\usepackage{array}
\usepackage{graphicx}
\usepackage{fancyhdr}
\usepackage{multicol}
\usepackage{needspace}
\usepackage{tikz}

\setmainfont{Latin Modern Roman}
\newfontfamily\naz{Latin Modern Sans}

\definecolor{brand}{HTML}{2A2E7A}
\definecolor{kul}{HTML}{5C6180}

\setlength{\parindent}{0pt}
\linespread{1.06}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\sloppy
\emergencystretch=3em
\raggedbottom

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[L]{\color{brand}\naz\footnotesize
  12.\ ARIFMETIK PROGRESSIYA YIG'INDISI}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

\newcommand{\chizma}[1]{\par\vspace{1.4mm}\centerline{%
  \raisebox{0pt}{#1}}\par\vspace{1.0mm}}

\begin{document}
\raggedcolumns
\begin{multicols}{2}
"""

OXIR = r"""
\end{multicols}

\vspace{3mm}
{\centering{\color{brand}\naz\large\textbf{JAVOBLAR}}\par\vspace{1.5mm}}

{\footnotesize
\begin{multicols}{4}
\raggedcolumns
\begin{enumerate}[leftmargin=*,itemsep=1.2pt,topsep=0pt]
%s
\end{enumerate}
\end{multicols}}

\end{document}
"""


def main() -> int:
    m = masalalar()
    if [x[0] for x in m] != list(range(1, JAMI + 1)):
        raise SystemExit("XATO: masala tartibi uzilgan.")
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    chizmali_soni = sum(1 for _, t in m if "tikzpicture" in t)
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizmali: %d" % chizmali_soni)
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
