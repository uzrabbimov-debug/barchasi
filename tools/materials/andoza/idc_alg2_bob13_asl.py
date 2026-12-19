# -*- coding: utf-8 -*-
"""IDC "2-kitob" 13-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Geometrik progressiya", 177--191-bet (javob kaliti
192--193-betda, 194-bet -- "Qaydlar uchun" bo'sh varaq).

Manba: `IDC 2.pdf` skani; PDF beti = kitob beti (surilish yo'q).
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

CHIZMA: 5 ta (96 -- ichma-ich kvadratlar; 97, 98 -- ichma-ich
uchburchaklar; 99, 100 -- ichma-ich urinma aylanalar). Chizmalar
skandan qayta chizildi (`RECONSTRUCTED_VECTOR`): shakl soni,
joylashuvi va o'lchov yozuvi skandagidek.

MANBA HOLATI. 125 masalaning 125 tasi ham skandan o'qildi va
kitobning 192--193-betidagi javob kaliti bilan hisoblab
tekshirildi. 124 tasi mos --- `SOURCE_VERIFIED`.

  * 63-masala. Skanda "$S_5-S_2$" dagi 5 raqami 6 ga o'xshab
    ko'rinadi (bu skanda ko'p uchraydigan holat). 600 dpi da
    qayta o'qildi va kalit bilan solishtirildi: $S_3=16$,
    $S_5-S_2=b_3+b_4+b_5=S_3\cdot q^2=16q^2=64$ dan $q=\pm2$ ---
    kalitdagi $\pm2$ aynan shu. $S_6-S_2$ da esa kalit chiqmaydi.
    Ya'ni matn SKANDAN o'qildi, kalit faqat TASDIQ uchun.

  * 45-masala. Xuddi shunday: $S_5$ (kalit $\tfrac{484}{27}$),
    $S_6$ EMAS.

  * 120-masala. SOURCE BUG -- kalit shart bilan mos EMAS.
    Shart: $\left[\tfrac32\right]+\left[\tfrac92\right]+\ldots
    +\left[\tfrac{3^{100}}2\right]$. $3^k$ toq bo'lgani uchun
    $\left[\tfrac{3^k}2\right]=\tfrac{3^k-1}2$, demak yig'indi
    $=\tfrac{3^{101}-3-2n}4$ (bunda $n$ -- qo'shiluvchilar soni).
      119-masala ($n=10$): $\tfrac{3^{11}-23}4$ -- kitob kaliti
      TO'G'RI (3+20=23).
      120-masala ($n=100$): to'g'ri javob $\tfrac{3^{101}-203}4$
      (3+200=203), kitob kaliti esa $\tfrac{3^{101}-23}4$.
      118-masala (xuddi shu tuzilishdagi 2 li variant, $n=100$)
      kaliti $\tfrac{2^{101}-152}3$ -- TO'G'RI. Ya'ni bu 120 dagi
      yakka terish xatosi.
    Kalit KITOBDAGIDEK qoldirildi (o'zgartirilmadi). Masala
    `KEY_MISMATCH` deb belgilanadi va HECH QACHON
    `ANSWER_KEY_ALIGNMENT_VERIFIED` bo'lmaydi.

116--125-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.

    python tools/materials/andoza/idc_alg2_bob13_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_13-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 13, 177, 191, 125
NOM = "Geometrik progressiya"

IQTIDORLI = 116
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    11: "11-20. Geometrik progressiyaning maxrajini toping.",
    46: "46-50. Yig'indini hisoblang.",
}


def bersa(berilgan: str, soralgan: str) -> str:
    return r"Agar $%s$ bo'lsa, $%s$ ni toping." % (berilgan, soralgan)


def maxraj(berilgan: str, oxiri: str = ";") -> str:
    return r"Agar $%s$ bo'lsa%s" % (berilgan, oxiri)


def kamayuvchi(mx: str, had: str) -> str:
    return (r"Maxraji $%s$ ga teng bo'lgan cheksiz kamayuvchi "
            r"geometrik progressiyaning %s. Shu progressiyaning "
            r"yig'indisini toping." % (mx, had))


def formula_yig(bn: str, soni: int) -> str:
    return (r"$n$-hadining formulasi $b_n=%s$ bo'lgan geometrik "
            r"progressiyaning dastlabki %d ta hadi yig'indisini "
            r"toping." % (bn, soni))


def formula_cheksiz(bn: str) -> str:
    return (r"$n$-hadining formulasi $b_n=%s$ bo'lgan cheksiz "
            r"kamayuvchi geometrik progressiyaning yig'indisini "
            r"toping." % bn)


def uch_ap(ayirma: str, ozgarish: str, soraladi: str) -> str:
    return (r"Uchta son ayirmasi %s ga teng bo'lgan arifmetik "
            r"progressiyani tashkil etadi. Agar %s, geometrik "
            r"progressiya hosil bo'ladi. %s" % (ayirma, ozgarish,
                                                soraladi))


def orasiga(a: str, b: str, nechta: str, jami: str,
            soraladi: str) -> str:
    return (r"$%s$ va $%s$ sonlari orasiga %s son shunday "
            r"qo'yildiki, natijada bu %s son geometrik "
            r"progressiyani tashkil qildi. %s" % (a, b, nechta,
                                                  jami, soraladi))


def butun_qism(oxirgi: str) -> str:
    return (r"Hisoblang: $\left[\dfrac23\right]+"
            r"\left[\dfrac43\right]+\left[\dfrac83\right]+\ldots+"
            r"\left[\dfrac{%s}3\right]$ (bunda $[x]-x$ ning butun "
            r"qismi)." % oxirgi)


def butun_qism3(oxirgi: str) -> str:
    return (r"Hisoblang: $\left[\dfrac32\right]+"
            r"\left[\dfrac92\right]+\left[\dfrac{27}2\right]+"
            r"\ldots+\left[\dfrac{%s}2\right]$ (bunda $[x]-x$ "
            r"ning butun qismi)." % oxirgi)


# ── chizmalar ────────────────────────────────────────────────

def kvadratlar() -> str:
    """Bir uchi umumiy, har biri oldingisining markazidan
    o'tadigan kvadratlar (tomoni har safar 2 marta kichrayadi)."""
    p = [r"\begin{tikzpicture}[x=1mm,y=1mm,line width=0.6pt]"]
    yon = 26.0
    for _ in range(4):
        p.append(r"\draw (0,0) rectangle (%.2f,%.2f);" % (yon, yon))
        yon /= 2.0
    p.append(r"\node[font=\tiny] at (13,28.4) {12\,cm};")
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


def uchburchaklar(yozuv: str) -> str:
    """Uchlari oldingi uchburchak tomonlari o'rtasida yotadigan
    ichma-ich uchburchaklar (o'rta chiziq uchburchaklari)."""
    p = [r"\begin{tikzpicture}[x=1mm,y=1mm,line width=0.6pt]"]
    a, b, c = (0.0, 0.0), (30.0, 0.0), (15.0, 26.0)
    for _ in range(4):
        p.append(r"\draw (%.2f,%.2f) -- (%.2f,%.2f) -- "
                 r"(%.2f,%.2f) -- cycle;"
                 % (a[0], a[1], b[0], b[1], c[0], c[1]))
        a, b, c = (((a[0] + b[0]) / 2, (a[1] + b[1]) / 2),
                   ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2),
                   ((c[0] + a[0]) / 2, (c[1] + a[1]) / 2))
    p.append(r"\node[font=\tiny] at (15,-2.6) {%s};" % yozuv)
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


def aylanalar() -> str:
    """Bir nuqtada urinuvchi, har biri oldingisining markazidan
    o'tadigan aylanalar (radius har safar 2 marta kichrayadi)."""
    p = [r"\begin{tikzpicture}[x=1mm,y=1mm,line width=0.6pt]"]
    r = 13.0
    for i in range(4):
        p.append(r"\draw (%.2f,0) circle (%.2f);" % (r, r))
        p.append(r"\fill (%.2f,0) circle (0.35);" % r)
        if i < 3:                      # kitobda ham 3 ta belgi bor
            dy = (-2.4, 2.4, -2.4)[i]
            p.append(r"\node[font=\tiny] at (%.2f,%.2f) "
                     r"{$O_{%d}$};" % (r, dy, i + 1))
        r /= 2.0
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


def chizmali(matn: str, tikz: str) -> str:
    return matn + "\n\\chizma{%%\n%s}\n" % tikz


# ── 177-bet, 1--10 ───────────────────────────────────────────
MASALALAR: list[str] = [
    bersa(r"b_1=1;\ q=3", "b_3"),
    bersa(r"b_1=1;\ q=2", "b_5"),
    bersa(r"q=2;\ b_1=\dfrac1{32}", "b_6"),
    bersa(r"b_1=2;\ q=2", "b_4"),
    bersa(r"b_1=12;\ q=0{,}5", "b_4"),
    bersa(r"q=-0{,}5;\ b_2=32", "b_{11}"),
    bersa(r"b_4=100;\ q=0{,}1", "b_8"),
    bersa(r"q=-2;\ b_7=16", "b_3"),
    bersa(r"q=\dfrac14;\ b_3=2", "b_5+b_1"),
    bersa(r"b_3=\dfrac38;\ q=2", "b_7"),
]

# ── 178-bet, 11--20: maxrajni toping ─────────────────────────
MASALALAR += [
    maxraj(r"b_1=2\ \text{va}\ b_5=32"),
    maxraj(r"b_7=-1\ \text{va}\ b_4=-27"),
    maxraj(r"b_5=-\dfrac12\ \text{va}\ b_8=32"),
    maxraj(r"b_8=1{,}5\ \text{va}\ b_{11}=12"),
    maxraj(r"b_{10}=-\dfrac23\ \text{va}\ b_7=-18"),
    maxraj(r"b_4=-2\ \text{va}\ b_9=64"),
    maxraj(r"b_2=2\ \text{va}\ b_5=128"),
    maxraj(r"b_7=3\ \text{va}\ b_5=27"),
    maxraj(r"b_4=-\dfrac12\ \text{va}\ b_7=4"),
    maxraj(r"b_5=0{,}5\ \text{va}\ b_7=32", "."),
]

# ── 179-bet, 21--30 ──────────────────────────────────────────
MASALALAR += [
    bersa(r"b_4b_8=36", "b_6"),
    bersa(r"b_{12}b_{18}=256", "b_{15}"),
    bersa(r"b_3=12\ \text{va}\ b_7=27", "b_5"),
    bersa(r"b_8=-2\ \text{va}\ b_{16}=-72", "b_{12}"),
    bersa(r"b_8=3\ \text{va}\ b_{20}=27", "b_{14}"),
    bersa(r"b_3\cdot b_8=36\ \text{va}\ b_4=3", "b_7"),
    bersa(r"b_8\cdot b_6=40\ \text{va}\ b_{12}=8", "b_2"),
    bersa(r"b_7\cdot b_{21}=120\ \text{va}\ b_3=48", "b_{25}"),
    bersa(r"b_8\cdot b_6=36\ \text{va}\ b_{20}\cdot b_6=9",
          r"b_7\cdot b_{13}"),
    bersa(r"b_8\cdot b_2=3\ \text{va}\ b_{12}\cdot b_6=12",
          r"b_5\cdot b_9"),
]

# ── 180-bet, 31--40 ──────────────────────────────────────────
MASALALAR += [
    bersa(r"b_6\cdot b_7\cdot b_8=216", "b_7"),
    bersa(r"b_{12}\cdot b_5\cdot b_7=-8", "b_8"),
    bersa(r"b_3\cdot b_5\cdot b_{10}=27", "b_6"),
    bersa(r"b_2\cdot b_{10}\cdot b_{15}=-343", "b_9"),
    bersa(r"b_1\cdot b_7\cdot b_{22}=1000", "b_{10}"),
    r"$x,\,12,\,3x+6$ sonlari geometrik progressiyaning "
    r"ketma-ket hadlari bo'lsa, $x$ ni toping.",
    r"$2,\,a-3,\,8$ sonlari qandaydir geometrik progressiyaning "
    r"ketma-ket hadlari bo'lsa, $a$ ning manfiy qiymatini toping.",
    r"$x-4,\,x-1,\,x+4$ sonlari geometrik progressiyaning "
    r"ketma-ket hadlari bo'lsa, $x$ ni toping.",
    r"Geometrik progressiyaning birinchi uchta hadi mos ravishda "
    r"$x-3,\,2x-6,\,x+6$ ga teng bo'lsa, progressiyaning "
    r"to'rtinchi hadini toping.",
    r"$1,\,\sqrt x,\,3\sqrt x+4$ sonlari qandaydir geometrik "
    r"progressiyaning ketma-ket hadlari bo'lsa, $x$ ning "
    r"qiymatini toping.",
]

# ── 181-bet, 41--50 ──────────────────────────────────────────
MASALALAR += [
    bersa(r"b_1=1\ \text{va}\ q=2", "S_9"),
    bersa(r"b_1=2\ \text{va}\ q=3", "S_5"),
    bersa(r"b_1=0{,}5\ \text{va}\ q=-2", "S_8"),
    bersa(r"b_1=-8\ \text{va}\ q=0{,}5", "S_7"),
    bersa(r"b_1=12\ \text{va}\ q=\dfrac13", "S_5"),
    r"$0{,}25+0{,}5+1+2+\ldots+64$",
    r"$\dfrac19+\dfrac13+1+3+9+\ldots+81$",
    r"$96+48+24+\ldots+\dfrac32+\dfrac34$",
    r"$1-2+4-8+\ldots+1024-2048$",
    r"$\dfrac38+\dfrac34+\dfrac32+\ldots+48$",
]

# ── 182-bet, 51--58 ──────────────────────────────────────────
MASALALAR += [
    formula_yig(r"2\cdot3^{n}", 5),
    formula_yig(r"3\cdot2^{\,n-1}", 8),
    formula_yig(r"\dfrac5{2^{n}}", 4),
    formula_yig(r"\left(\dfrac32\right)^{n}", 4),
    formula_yig(r"\dfrac{2^{n}}{3^{\,n-1}}", 5),
    r"Maxraji 2 ga teng bo'lgan geometrik progressiyaning "
    r"dastlabki 5 ta hadi yig'indisi 248 ga teng. Geometrik "
    r"progressiyaning 3-hadini toping.",
    r"Maxraji 3 ga teng bo'lgan geometrik progressiyaning "
    r"dastlabki 4 ta hadi yig'indisi 40 ga teng. Bu "
    r"progressiyaning dastlabki 7 ta hadi yig'indisini toping.",
    r"Maxraji $\dfrac13$ ga teng bo'lgan geometrik "
    r"progressiyaning dastlabki 5 ta hadi yig'indisi 484 ga teng. "
    r"Bu progressiyaning 6-hadini toping.",
]

# ── 183-bet, 59--66 ──────────────────────────────────────────
MASALALAR += [
    r"Maxraji $-\dfrac12$ ga teng bo'lgan geometrik "
    r"progressiyaning dastlabki 7 ta hadi yig'indisi $-21{,}5$ "
    r"ga teng. Bu progressiyaning 4-hadini toping.",
    r"Maxraji $-5$ ga teng bo'lgan geometrik progressiyaning "
    r"dastlabki 4 ta hadi yig'indisi $20{,}8$ ga teng bo'lsa, bu "
    r"progressiyaning 2-hadini toping.",
    bersa(r"S_3=12\ \text{va}\ S_6=108", "q"),
    bersa(r"S_4=5\ \text{va}\ S_8=130", "q"),
    bersa(r"S_3=16\ \text{va}\ S_5-S_2=64", "q"),
    bersa(r"S_2=3\ \text{va}\ S_6=63", "q"),
    bersa(r"S_3=112\ \text{va}\ S_6=126", "q"),
    bersa(r"S_{20}-S_{19}=128\ \text{va}\ b_8=2", "b_{14}"),
]

# ── 184-bet, 67--74 ──────────────────────────────────────────
MASALALAR += [
    bersa(r"S_{12}-S_{11}=-243\ \text{va}\ q=3", "b_5"),
    bersa(r"S_9-S_8=768\ \text{va}\ b_1=3", "b_4"),
    bersa(r"S_n-S_{n-1}=343\ \text{va}\ b_1=7\ \text{va}\ q=7",
          "n"),
    bersa(r"S_{n-1}-S_{n-2}=12\ \text{va}\ S_{n+2}-S_{n+1}=96",
          "q"),
    kamayuvchi(r"\dfrac12", "birinchi hadi 2 ga teng"),
    kamayuvchi(r"0{,}2", "birinchi hadi 8 ga teng"),
    kamayuvchi(r"-\dfrac12", "birinchi hadi 6 ga teng"),
    kamayuvchi(r"\dfrac{\sqrt2}2",
               r"birinchi hadi $2-\sqrt2$ ga teng"),
]

# ── 185-bet, 75--82 ──────────────────────────────────────────
MASALALAR += [
    kamayuvchi(r"\dfrac{\sqrt2}2", "birinchi hadi $-2$ ga teng"),
    kamayuvchi(r"\dfrac34", "uchinchi hadi 9 ga teng"),
    kamayuvchi(r"-\dfrac45",
               r"to'rtinchi hadi $\dfrac{64}{25}$ ga teng"),
    kamayuvchi(r"\dfrac23",
               r"beshinchi hadi $\dfrac{32}{81}$ ga teng"),
    kamayuvchi(r"-0{,}6", r"uchinchi hadi $1{,}8$ ga teng"),
    kamayuvchi(r"\dfrac{\sqrt2}2",
               r"to'rtinchi hadi $0{,}5$ ga teng"),
    formula_cheksiz(r"\dfrac{2^{n}}{3^{\,n-1}}"),
    formula_cheksiz(r"\dfrac{3^{\,n+1}}{5^{n}}"),
]

# ── 186-bet, 83--90 ──────────────────────────────────────────
MASALALAR += [
    formula_cheksiz(r"3\cdot\left(\dfrac12\right)^{n}"),
    formula_cheksiz(r"4\cdot0{,}5^{n}"),
    formula_cheksiz(r"3^{n}\cdot0{,}2^{\,n-1}"),
    r"Cheksiz kamayuvchi geometrik progressiyaning yig'indisi 16 "
    r"ga, ikkinchi hadi esa 4 ga teng. Shu geometrik "
    r"progressiyaning dastlabki 6 ta hadi yig'indisini toping.",
    r"Birinchi hadi 3 ga teng bo'lgan cheksiz kamayuvchi "
    r"geometrik progressiyaning yig'indisi dastlabki 2 ta hadi "
    r"yig'indisidan $0{,}5$ ga ko'p. Bu progressiyaning maxrajini "
    r"toping.",
    r"Cheksiz kamayuvchi geometrik progressiyaning yig'indisi 81 "
    r"ga teng. Agar uning dastlabki 3 ta hadi yig'indisi 78 ga "
    r"teng bo'lsa, progressiyaning maxrajini toping.",
    r"Cheksiz kamayuvchi geometrik progressiyaning yig'indisi 80 "
    r"ga teng. Agar uning dastlabki 4 ta hadi yig'indisi 75 ga "
    r"teng bo'lsa, progressiyaning maxrajini toping.",
    r"Cheksiz kamayuvchi geometrik progressiyaning yig'indisi "
    r"$\dfrac{243}2$ ga teng. Agar uning dastlabki 5 ta hadi "
    r"yig'indisi 121 ga teng bo'lsa, progressiyaning maxrajini "
    r"toping.",
]

# ── 187-bet, 91--97 ──────────────────────────────────────────
MASALALAR += [
    r"Agar $x\in(-1;1)$ bo'lsa $1+x+x^{2}\ldots$ yig'indini "
    r"toping.",
    r"Agar $x\in(-1;1)$ bo'lsa $-1+x-x^{2}+x^{3}-\ldots$ "
    r"yig'indini toping.",
    r"Agar $x\in(0;2)$ bo'lsa, $(1-x)+(1-x)^{2}+\ldots$ "
    r"yig'indini toping.",
    r"Agar $|x|>1$ bo'lsa, $(x-1)\left(1+\dfrac1x+"
    r"\dfrac1{x^{2}}+\ldots\right)$ ifodani toping.",
    r"$|x|>1$ bo'lsa, $(x+1)\left(1-\dfrac1x+\dfrac1{x^{2}}-"
    r"\ldots\right)$ ifodani soddalashtiring.",
    chizmali(
        r"Agar har bir yangi kvadrat o'zidan oldingi kvadrat "
        r"bilan umumiy uchga ega bo'lib, uning markazidan o'tsa, "
        r"barcha kvadratlar yuzalari yig'indisini toping.",
        kvadratlar()),
    chizmali(
        r"Katta uchburchakning tomonlari 12 cm. Agar har bir "
        r"yangi uchburchak uchlari oldingi uchburchak "
        r"tomonlarining o'rtasida yotsa, barcha uchburchaklar "
        r"perimetrlari yig'indisini toping (uchburchaklar soni "
        r"cheksiz ko'p).",
        uchburchaklar(r"12\,cm")),
]

# ── 188-bet, 98--104 ─────────────────────────────────────────
MASALALAR += [
    chizmali(
        r"Katta uchburchak tomonlari 6 cm. Agar har bir yangi "
        r"uchburchak uchlari o'zidan oldingi uchburchak "
        r"tomonlarining o'rtasida yotsa, barcha uchburchaklar "
        r"perimetrlari yig'indisini toping (uchburchaklar cheksiz "
        r"ko'p).",
        uchburchaklar(r"6\,cm")),
    chizmali(
        r"Katta aylana radiusi 10 cm. Agar har bir yangi aylana "
        r"o'zidan oldingi aylana markazidan o'tsa va unga urinsa, "
        r"aylanalar uzunliklari yig'indisini toping (aylanalar "
        r"cheksiz ko'p).",
        aylanalar()),
    chizmali(
        r"Katta aylana radiusi 24 cm. Agar har bir yangi aylana "
        r"o'zidan oldingi aylana markazidan o'tsa va unga urinsa, "
        r"aylanalar uzunliklari yig'indisini toping (aylanalar "
        r"cheksiz ko'p)",
        aylanalar()),
    orasiga("3", "243", "bitta", "uchta", "Bu sonni toping."),
    orasiga("2", "16", "ikkita", "to'rtta", "Bu sonlarni toping."),
    orasiga("3", "81", "ikkita", "to'rtta", "Bu sonlarni toping."),
    orasiga("1", "243", "to'rtta", "oltita",
            "Bu sonlarni toping."),
]

# ── 189-bet, 105--111 ────────────────────────────────────────
MASALALAR += [
    r"$160$ va $5$ sonlari orasiga to'rtta son shunday "
    r"joylashtirildiki, natijada bu oltita son geometrik "
    r"progressiyani tashkil qildi. Geometrik progressiyaning "
    r"maxrajini toping.",
    uch_ap("3", "ikkinchi sondan 1 ni ayirsak",
           "Birinchi sonni toping."),
    uch_ap("4", "uchinchi songa 4 ni qo'shsak",
           "Hosil bo'lgan geometrik progressiyaning maxrajini "
           "toping."),
    uch_ap("5", "ikkinchi songa 1 ni, uchinchi songa 8 ni "
           "qo'shsak",
           "Hosil bo'lgan geometrik progressiyaning maxrajini "
           "toping."),
    uch_ap("7", "birinchi sondan 4 ni, ikkinchi sondan 1 ni "
           "ayirsak",
           "Hosil bo'lgan sonlar yig'indisini toping."),
    uch_ap("10", "ikkinchi sondan 4 ni, uchinchi sondan 5 ni "
           "ayirsak",
           "Hosil bo'lgan sonlar yig'indisini toping."),
    r"Uchta son maxraji 2 ga teng bo'lgan geometrik "
    r"progressiyani tashkil etadi. Agar birinchi va ikkinchi "
    r"songa 1 ni qo'shsak arifmetik progressiya hosil bo'ladi. "
    r"Hosil bo'lgan arifmetik progressiyaning ayirmasini toping.",
]

# ── 190-bet, 112--118 ────────────────────────────────────────
MASALALAR += [
    r"Uchta son maxraji 3 ga teng bo'lgan geometrik "
    r"progressiyani tashkil etadi. Agar ikkinchi songa 4 "
    r"qo'shilsa, arifmetik progressiya hosil bo'ladi. Hosil "
    r"bo'lgan arifmetik progressiyaning ayirmasini toping.",
    r"Uchta son maxraji 2 ga teng bo'lgan geometrik "
    r"progressiyani tashkil etadi. Agar uchinchi sondan 18 "
    r"ayrilsa, arifmetik progressiya hosil bo'ladi. Hosil bo'lgan "
    r"sonlar yig'indisini toping.",
    r"Uchta son maxraji 5 ga teng bo'lgan geometrik "
    r"progressiyani tashkil etadi. Agar ikkinchi songa 16 "
    r"qo'shilsa, arifmetik progressiya hosil bo'ladi. Hosil "
    r"bo'lgan arifmetik progressiyaning hadlarini toping.",
    r"Uchta son maxraji $-2$ ga teng bo'lgan geometrik "
    r"progressiyani tashkil etadi. Agar ikkinchi songa 18 "
    r"qo'shilsa, arifmetik progressiya hosil bo'ladi. Hosil "
    r"bo'lgan arifmetik progressiyaning hadlarini toping.",
    r"$x^{3}-(a+3)x^{2}+(3a+2)x-8=0$ tenglamaning ildizlari "
    r"turli va haqiqiy bo'lib, geometrik progressiyani tashkil "
    r"etsa, $a$ ning qiymatini toping.",
    butun_qism(r"2^{12}"),
    butun_qism(r"2^{100}"),
]

# ── 191-bet, 119--125 ────────────────────────────────────────
MASALALAR += [
    butun_qism3(r"3^{10}"),
    butun_qism3(r"3^{100}"),
    r"$x,y,z$ sonlari o'suvchi geometrik progressiyani tashkil "
    r"etadi. Agar $3x,2y,z$ sonlari arifmetik progressiyani "
    r"tashkil etsa, geometrik progressiyaning maxrajini toping.",
    r"Agar $|x|>1$ bo'lsa, $\dfrac1x+\dfrac2{x^{2}}+"
    r"\dfrac3{x^{3}}+\ldots$ cheksiz ifoda yig'indisini toping.",
    r"$\dfrac1{100}+\dfrac2{100^{2}}+\dfrac3{100^{3}}+\ldots$ "
    r"cheksiz ifoda yig'indisini toping.",
    r"$\dfrac34+\dfrac5{16}+\dfrac9{64}+\dfrac{17}{256}+\ldots$ "
    r"cheksiz ifoda yig'indisini toping.",
    r"$b_1,b_2,b_3,\ldots b_n$ --- geometrik progressiyaning "
    r"hadlari bo'lsin. Agar $a=b_1+b_2+b_3+\ldots b_{100}$ va "
    r"$b=\dfrac1{b_1}+\dfrac1{b_2}+\dfrac1{b_3}+\ldots+"
    r"\dfrac1{b_{100}}$ bo'lsa, "
    r"$b_1\cdot b_2\cdot b_3\cdot\ldots\cdot b_{100}$ ni $a$ va "
    r"$b$ orqali ifodalang.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    list(range(56, 59)) + list(range(59, 61)) + list(range(71, 81))
    + list(range(86, 91)) + list(range(96, 101))
    + list(range(101, 116)) + list(range(116, 126)))}


# Kitobning 192--193-betidagi javoblar bo'limi (125/125).
# DIQQAT: 120-kalit shart bilan mos emas -- yuqoridagi
# izohga qarang (SOURCE BUG, KEY_MISMATCH).
KALIT = [
    r"$9$", r"$16$", r"$1$", r"$16$", r"$1{,}5$",
    r"$-\tfrac1{16}$", r"$\tfrac1{100}$", r"$1$", r"$32\tfrac18$",
    r"$6$",
    r"$\pm2$", r"$\tfrac13$", r"$-4$", r"$2$", r"$\tfrac13$",
    r"$-2$", r"$4$", r"$\pm\tfrac13$", r"$-2$", r"$\pm8$",
    r"$\pm6$", r"$\pm16$", r"$18$", r"$-12$", r"$9$",
    r"$12$", r"$5$", r"$\tfrac52$", r"$18$", r"$6$",
    r"$6$", r"$-2$", r"$3$", r"$-7$", r"$10$",
    r"$6;-8$", r"$-1$", r"$8{,}5$", r"$24$", r"$16$",
    r"$511$", r"$242$", r"$-42{,}5$", r"$-\tfrac{127}8$",
    r"$\tfrac{484}{27}$",
    r"$127{,}75$", r"$\tfrac{1093}9$", r"$\tfrac{765}4$",
    r"$-1365$", r"$\tfrac{765}8$",
    r"$726$", r"$765$", r"$\tfrac{75}{16}$", r"$\tfrac{195}{16}$",
    r"$\tfrac{422}{81}$",
    r"$32$", r"$1093$", r"$\tfrac43$", r"$4$", r"$1$",
    r"$2$", r"$\pm\sqrt5$", r"$\pm2$", r"$\pm2$", r"$\tfrac12$",
    r"$16$", r"$-\tfrac19$", r"$\pm24$", r"$3$", r"$2$",
    r"$4$", r"$10$", r"$4$", r"$2$", r"$-4-2\sqrt2$",
    r"$64$", r"$-\tfrac{25}9$", r"$6$", r"$\tfrac{25}8$",
    r"$2\sqrt2+2$",
    r"$6$", r"$4{,}5$", r"$3$", r"$4$", r"$7{,}5$",
    r"$\tfrac{63}4$", r"$-\tfrac12;\ \tfrac13$", r"$\tfrac13$",
    r"$\pm\tfrac12$", r"$\tfrac13$",
    r"$\tfrac1{1-x}$", r"$-\tfrac1{1+x}$", r"$\tfrac{1-x}x$",
    r"$x$", r"$x$",
    r"$192$", r"$72$", r"$36$", r"$40\pi$", r"$96\pi$",
    r"$\pm27$", r"$4;8$", r"$9;27$", r"$3;9;27;81$", r"$0{,}5$",
    r"$2$", r"$2$", r"$2$", r"$-122$", r"$57$",
    r"$1$", r"$8$", r"$108$", r"$2;26;50$", r"$4;10;16$",
    r"$4$", r"$2724$", r"$\tfrac{2^{101}-152}3$",
    r"$\tfrac{3^{11}-23}4$", r"$\tfrac{3^{101}-23}4$",
    r"$3$", r"$\tfrac x{(x-1)^{2}}$", r"$\tfrac{100}{9801}$",
    r"$1\tfrac13$", r"$\tfrac{a^{50}}{b^{50}}$",
]


BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 13-MAVZU
%%  "Geometrik progressiya"
%%  (177-191-betlar, 125 masala, 5 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob13_asl.py
%%
%%  116--125-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%  120-masala: kitob kaliti shart bilan mos emas (SOURCE BUG).
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_13-mavzu_asl.tex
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
  13.\ GEOMETRIK PROGRESSIYA}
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

{\small $b_n$ --- geometrik progressiyaning $n$-hadi,
$q$ --- mahraji, $S_n$ --- dastlabki $n$ ta hadi yig'indisi,
$S$ --- cheksiz kamayuvchi geometrik progressiya yig'indisi
bo'lsin.\par}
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
