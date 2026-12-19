# -*- coding: utf-8 -*-
"""IDC "2-kitob" 16-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Funksiya (1-qism)", 228--240-bet (117--120-masalalar
240-betning YUQORI qismida, javob kaliti esa shu betning
pastidan boshlanib 241-betda tugaydi).

Manba: `IDC 2.pdf` skani. DIQQAT: bu skanda 227-betdan boshlab
varaqlar juft-juft o'rin almashgan, ya'ni PDF beti kitob betiga
TENG EMAS. Moslik (o'ziga teskari):

    m = (kitob_beti - 227) % 8
    m in (0,1) -> pdf = kitob + 2
    m in (2,3) -> pdf = kitob - 2
    aks holda  -> pdf = kitob

Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

UCHTA CHIZMA bor (71--75, 76--80 va 81--85-masalalar uchun).
Ularning hech biri taxmin qilinmadi --- har biri skandan
RAQAMLASHTIRILDI (piksel -> koordinata), so'ng kitobning javob
kaliti bilan mustaqil tekshirildi:

  * 1-chizma (71--75). O'q kalibrlashi: (0,0) = piksel (672, 964),
    birlik 122 px. Raqamlashtirish natijasi kalit bilan mos:
    f(2)=-1, f(-1)=3, f(x)=-1 yechimlari x=-1{,}98 va 2{,}01
    (kalit: -2; 2), f(x)=1 ning to'rtta yechimi (-1{,}82;
    -0{,}16; 0{,}27; 1{,}77), OY bilan kesishish (0;1).

  * 2-chizma (76--80). (0,0) = (1778, 960), birlik 87{,}5 px.
    Ildizlari -2{,}99; 0{,}98; ~4{,}05 (kalit: -3; 1; 4);
    f(x)=1 uchta yechim; f(x)<=-1 oralig'i [1{,}98; 3{,}39],
    undagi natural sonlar --- 2 va 3 (kalit: 2 ta).

  * 3-chizma (81--85). Skan 1{,}31 gradusga qiyshaygani uchun
    x o'qi to'g'ri chiziq sifatida moslandi:
    qator(j)=0{,}02282j+1039{,}02; (0,0)=(668{,}0; 1054{,}3),
    birlik 105{,}2 px. Raqamlangan nuqtalarga eng kichik
    kvadratlar usuli qo'llanib:
        f(x) = 0{,}10 (x+2)(x-2)(x-3)     [a: 0,0983 / 0,0935 /
                                           0,1072, maxrez 0,026]
        g(x) = 0{,}195 (x+1)^2 (x-1)(x-2) [b: 0,1937 / 0,1929]
    Beshta kalit (81--85) ham shu ikki egriga mos tushdi.

Chizmalar `RECONSTRUCTED_VECTOR` + `ANSWER_KEY_ALIGNMENT_VERIFIED`
deb belgilanadi (skanning o'zi qo'llanmaga qo'yilmaydi).

MANBA HOLATI. 120 masalaning 120 tasi ham skandan o'qildi va
kitobning 240--241-betlaridagi javob kaliti bilan hisoblab
tekshirildi. HAMMASI mos --- `SOURCE_VERIFIED`. Ziddiyat yo'q.

106--120-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.

    python tools/materials/andoza/idc_alg2_bob16_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC2_alg_16-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 16, 228, 240, 120
NOM = "Funksiya (1-qism)"

IQTIDORLI = 106
MANBA_YOQ: tuple[int, ...] = ()

SARLAVHA: dict[int, str] = {
    31: "31-40. Funksiyaning aniqlanish sohasini toping.",
    41: "41-60. Funksiyani juft-toqlikka tekshiring.",
}


# ── yordamchi matn qoliplari ─────────────────────────────────

def qiymat(ifoda: str, soraladi: str, fe: str = "ni toping") -> str:
    return r"$%s$ bo'lsa, $%s$ %s." % (ifoda, soraladi, fe)


def shart_qiymat(shart: str, soraladi: str) -> str:
    return (r"$%s$ bo'lsa, $%s$ ning qiymatini toping."
            % (shart, soraladi))


def bolakli(qatorlar: list[tuple[str, str]], soraladi: str,
            bosh: str = "Agar") -> str:
    ichi = r"\\".join(r"%s,&%s" % (q, s) for q, s in qatorlar)
    return (r"%s $f(x)=\begin{cases}%s\end{cases}$ bo'lsa, "
            r"$%s$ ni toping." % (bosh, ichi, soraladi))


def zanjir(fx: str, gx: str, ichki: str, nechta: str) -> str:
    return (r"$f(x)=%s$ va $g(x)=%s$ bo'lsa, "
            r"$\underbrace{f(g(g(g(\ldots(g(%s))\ldots))))}"
            r"_{g\text{ lar soni }%s\text{ ta}}$ ni toping."
            % (fx, gx, ichki, nechta))


def yigindi(asos: str, qoshiluvchi: str, maxraj: str,
            oxirgi: str) -> str:
    return (r"$f(x)=\dfrac{%s^{x}}{%s^{x}+%s}$ bo'lsa, "
            r"$f\left(\dfrac1{%s}\right)+f\left(\dfrac2{%s}"
            r"\right)+\ldots+f\left(\dfrac{%d}{%s}\right)+"
            r"f\left(\dfrac{%s}{%s}\right)$ ni toping."
            % (asos, asos, qoshiluvchi, maxraj, maxraj,
               int(oxirgi) - 1, maxraj, oxirgi, maxraj))


def kn_zanjir(daraja: int, soraladi: str) -> str:
    return (r"$k\ne n$ soni uchun $f\left(\dfrac{kx-n}{nx-k}"
            r"\right)=x^{%d}+x^{%d}+\ldots+x+1$ bo'lsa, $f(%s)$ "
            r"ning qiymatini toping." % (daraja, daraja - 1,
                                         soraladi))


def aniqlanish(kasr: str) -> str:
    return (r"$a$ ning qanday qiymatlarida $f(x)=%s$ funksiya "
            r"barcha haqiqiy sonlarda aniqlangan bo'ladi?" % kasr)


# ── chizmalar ────────────────────────────────────────────────
#
# Nuqtalar skandan RAQAMLASHTIRILGAN (moduldagi izohga qarang).
# Birlik = 5,6 mm; chizma kitobdagi kattalikka yaqin.

_G1 = (
    "(-2.02,-1.35) (-1.98,-1.00) (-1.94,-0.50) (-1.90,0.00) "
    "(-1.86,0.50) (-1.82,1.00) (-1.76,1.50) (-1.68,2.05) "
    "(-1.57,2.70) (-1.49,2.96) (-1.42,3.13) (-1.30,3.27) "
    "(-1.11,3.18) (-0.97,2.94) (-0.82,2.61) (-0.67,2.24) "
    "(-0.52,1.90) (-0.38,1.57) (-0.23,1.30) (-0.08,1.10) "
    "(0.00,1.00) (0.20,0.97) (0.35,1.04) (0.50,1.19) "
    "(0.65,1.41) (0.80,1.66) (0.94,1.91) (1.09,2.12) "
    "(1.24,2.25) (1.31,2.25) (1.39,2.22) (1.46,2.12) "
    "(1.53,1.98) (1.61,1.77) (1.68,1.48) (1.75,1.09) "
    "(1.83,0.61) (1.90,0.14) (1.96,-0.50) (2.01,-1.00) "
    "(2.04,-1.35)")

_G2 = (
    "(-3.63,-2.41) (-3.46,-1.72) (-3.29,-1.05) (-3.12,-0.45) "
    "(-2.91,0.15) (-2.74,0.59) (-2.57,0.97) (-2.40,1.26) "
    "(-2.23,1.52) (-2.06,1.72) (-1.89,1.87) (-1.71,1.97) "
    "(-1.54,2.03) (-1.37,2.04) (-1.20,2.02) (-1.03,1.98) "
    "(-0.86,1.90) (-0.69,1.78) (-0.51,1.66) (-0.34,1.50) "
    "(-0.17,1.33) (0.00,1.15) (0.19,0.94) (0.37,0.74) "
    "(0.54,0.54) (0.71,0.32) (0.88,0.11) (1.10,-0.14) "
    "(1.27,-0.34) (1.44,-0.52) (1.61,-0.69) (1.78,-0.85) "
    "(1.95,-0.99) (2.13,-1.10) (2.30,-1.20) (2.47,-1.26) "
    "(2.64,-1.30) (2.81,-1.29) (2.98,-1.26) (3.15,-1.18) "
    "(3.33,-1.05) (3.50,-0.90) (3.67,-0.69) (3.84,-0.41) "
    "(4.01,-0.11) (4.18,0.30) (4.35,0.73) (4.53,1.25) "
    "(4.71,1.88) (4.87,2.44)")

_G3F = (
    "(-2.82,-2.30) (-2.66,-1.73) (-2.50,-1.22) (-2.33,-0.77) "
    "(-2.17,-0.37) (-2.01,-0.02) (-1.85,0.29) (-1.68,0.55) "
    "(-1.52,0.76) (-1.36,0.94) (-1.20,1.08) (-1.03,1.18) "
    "(-0.87,1.25) (-0.71,1.30) (-0.55,1.31) (-0.38,1.30) "
    "(-0.22,1.27) (-0.06,1.22) (0.10,1.16) (0.27,1.07) "
    "(0.43,0.98) (0.59,0.88) (0.75,0.77) (0.92,0.66) "
    "(1.08,0.55) (1.24,0.43) (1.40,0.32) (1.56,0.22) "
    "(1.73,0.13) (1.89,0.05) (2.05,-0.02) (2.21,-0.07) "
    "(2.38,-0.10) (2.54,-0.11) (2.70,-0.10) (2.86,-0.06) "
    "(3.03,0.01) (3.19,0.12) (3.35,0.25) (3.51,0.43) "
    "(3.68,0.64) (3.84,0.90) (4.00,1.20) (4.16,1.55) "
    "(4.33,1.95) (4.49,2.40) (4.65,2.91)")

_G3G = (
    "(-2.32,4.87) (-2.21,3.83) (-2.09,2.96) (-1.98,2.23) "
    "(-1.87,1.63) (-1.75,1.15) (-1.64,0.77) (-1.53,0.49) "
    "(-1.42,0.28) (-1.30,0.14) (-1.19,0.05) (-1.08,0.01) "
    "(-0.96,0.00) (-0.85,0.02) (-0.74,0.06) (-0.62,0.12) "
    "(-0.51,0.18) (-0.40,0.24) (-0.29,0.29) (-0.17,0.34) "
    "(-0.06,0.38) (0.05,0.40) (0.17,0.41) (0.28,0.40) "
    "(0.39,0.37) (0.51,0.33) (0.62,0.27) (0.73,0.20) "
    "(0.85,0.12) (0.96,0.03) (1.07,-0.06) (1.18,-0.14) "
    "(1.30,-0.22) (1.41,-0.27) (1.52,-0.31) (1.64,-0.31) "
    "(1.75,-0.28) (1.86,-0.19) (1.98,-0.04) (2.09,0.18) "
    "(2.20,0.48) (2.31,0.89) (2.43,1.40) (2.54,2.04) "
    "(2.65,2.82) (2.77,3.75) (2.88,4.86)")


def _oq(xmin: float, xmax: float, ymin: float, ymax: float,
        xbelgi: list[int], ybelgi: list[int]) -> list[str]:
    """Kitobdagidek: och punktir to'r, o'qlar, raqamlar."""
    p = [r"\draw[black!35,dashed,line width=0.2pt]"]
    bolak = []
    for n in xbelgi + [0]:
        bolak.append(r"(%d,%.2f) -- (%d,%.2f)" % (n, ymin, n, ymax))
    for n in ybelgi + [0]:
        bolak.append(r"(%.2f,%d) -- (%.2f,%d)" % (xmin, n, xmax, n))
    p.append(" ".join(bolak) + ";")
    p.append(r"\draw[->,line width=0.5pt] (%.2f,0) -- (%.2f,0) "
             r"node[below right,font=\tiny] {$x$};" % (xmin, xmax))
    p.append(r"\draw[->,line width=0.5pt] (0,%.2f) -- (0,%.2f) "
             r"node[above right,font=\tiny] {$y$};" % (ymin, ymax))
    for n in xbelgi:
        p.append(r"\node[font=\tiny,below,inner sep=1pt,"
                 r"fill=white] at (%d,-0.04) {$%d$};" % (n, n))
    for n in ybelgi:
        p.append(r"\node[font=\tiny,left,inner sep=1pt,"
                 r"fill=white] at (-0.04,%d) {$%d$};" % (n, n))
    return p


def chizma1() -> str:
    p = [r"\begin{tikzpicture}[x=5.6mm,y=5.6mm]"]
    p += _oq(-2.7, 3.3, -1.7, 3.7, [-2, -1, 1, 2, 3], [-1, 1, 2, 3])
    p.append(r"\draw[line width=0.7pt,smooth] plot coordinates "
             r"{%s};" % _G1)
    p.append(r"\node[font=\tiny,anchor=west,inner sep=1pt,"
             r"fill=white] at (2.15,0.75) {$y=f(x)$};")
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


def chizma2() -> str:
    p = [r"\begin{tikzpicture}[x=4.3mm,y=4.3mm]"]
    p += _oq(-4.2, 5.4, -2.7, 2.9, [-3, -2, -1, 1, 2, 3, 4],
             [-2, -1, 1, 2])
    p.append(r"\draw[line width=0.7pt,smooth] plot coordinates "
             r"{%s};" % _G2)
    p.append(r"\node[font=\tiny,anchor=east,inner sep=1pt,"
             r"fill=white] at (-2.55,1.35) {$y=f(x)$};")
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


def chizma3() -> str:
    p = [r"\begin{tikzpicture}[x=4.3mm,y=4.3mm]"]
    p += _oq(-3.3, 5.2, -2.6, 5.3, [-3, -2, -1, 1, 2, 3, 4],
             [-2, -1, 1, 2, 3, 4])
    p.append(r"\draw[line width=0.7pt,smooth] plot coordinates "
             r"{%s};" % _G3F)
    p.append(r"\draw[line width=0.7pt,smooth] plot coordinates "
             r"{%s};" % _G3G)
    p.append(r"\node[font=\tiny,anchor=east,inner sep=1pt,"
             r"fill=white] at (1.75,4.35) {$y=g(x)$};")
    p.append(r"\node[font=\tiny,anchor=west,inner sep=1pt,"
             r"fill=white] at (3.25,4.35) {$y=f(x)$};")
    p.append(r"\end{tikzpicture}")
    return "\n".join(p)


GRAFIK_SARLAVHA = (r"%s-%s. $f(x)$ funksiyaning grafigidan "
                   r"foydalanib mashqlarni bajaring.")

# LAYOUT IZOHI (mazmun o'zgarmaydi). Kitobda guruh chizmasi
# bitta marta --- 71, 76 va 81-masalalardan YUQORIDA --- beriladi.
# Ko'chirmada esa chizma shu guruhga kiruvchi HAR BIR masala
# matnining ichiga qo'yiladi. Ikki sabab bor:
#   1) qo'llanma generatori `\masala{N}` dan keyingi matnni oladi;
#      masala tashqarisidagi chizma hujjatga TUSHMAYDI (yoki
#      oldingi masala bilan boshqa hujjatga o'tib ketadi);
#   2) qo'llanmada masalalar usul bo'yicha qayta tartiblanadi va
#      betlarga bo'linadi --- o'quvchi har bir masalada chizmani
#      ko'rib turishi shart.
# Shart, son, egri --- hech biri o'zgarmadi; faqat joylashuv.
GRAFIK = {}


MASALALAR: list[str] = [
    # 1--10
    qiymat(r"f(x)=x^{3}+x^{2}", r"f(2)"),
    qiymat(r"f(x)=x^{3}+|x|", r"f(-2)"),
    qiymat(r"f(x)=\dfrac{2x-5}{x+3}", r"f(-2)"),
    qiymat(r"f(x)=2^{x}+\sqrt[3]{x+5}", r"f(3)"),
    qiymat(r"f(x)=\dfrac1x+x", r"f(5)"),
    qiymat(r"f(x)=x^{2}$ va $g(x)=5x+1", r"g(f(2))"),
    qiymat(r"f(x)=2x$ va $g(x)=x^{2}", r"f(g(2))"),
    qiymat(r"f(x)=x$ va $g(x)=\dfrac1x", r"f(g(2)+2)"),
    qiymat(r"f(x)=x+1$ va $g(x)=x^{2}", r"f(g(1))"),
    qiymat(r"f(x)=x^{2}$ va $g(x)=x+2", r"f(g(2))+g(f(2))"),
    # 11--15 bo'lakli funksiyalar
    bolakli([(r"6x", r"x\ge0"), (r"x^{2}+3", r"x<0")],
            r"f(1)+f(-2)"),
    bolakli([(r"x^{2}", r"x\ge2"), (r"x-1", r"x<2")],
            r"f(1)+f(3)"),
    bolakli([(r"\sqrt{x+3}", r"x\ge2"), (r"|x-10|", r"x<2")],
            r"f(6)+f(0)"),
    bolakli([(r"\sqrt{9-x}", r"x\ge2"), (r"|x^{2}-2|", r"x<2")],
            r"f(5)-f(1)"),
    bolakli([(r"x^{2}", r"x\ge4"), (r"|x+1|", r"1<x<4"),
             (r"x", r"x\le1")], r"f(1)+f(5)+f(3)"),
    # 16--22
    qiymat(r"f(2x)=x^{2}+2x", r"f(4)"),
    qiymat(r"f(x-2)=2^{x}+|x|", r"f(-3)"),
    qiymat(r"f\left(\dfrac{12}x\right)=x^{3}+x", r"f(6)"),
    qiymat(r"f\left(\dfrac{15}x\right)=2x+\dfrac3x", r"f(5)"),
    qiymat(r"f\left(\dfrac{2x}{x-3}\right)=\sqrt x+\dfrac8x",
           r"f(8)"),
    qiymat(r"f(\sqrt{2x}-1)=x^{2}", r"f(3)+f(1)"),
    qiymat(r"f(x^{2})=|x|+1", r"f(4)-f(9)"),
    # 23--30
    qiymat(r"f(x)=x+2x^{2}+3x^{3}+\ldots100x^{100}", r"f(1)"),
    qiymat(r"f(x)=1+3x^{3}+5x^{5}+\ldots99x^{99}", r"f(-1)"),
    qiymat(r"f(x)=2^{x}", r"f(1)+f(2)+f(3)\ldots+f(10)"),
    qiymat(r"f(x)=x^{2}-2x+1", r"f(\sqrt5+1)"),
    qiymat(r"f(x)=x^{2}-4x+5", r"f(\sqrt3+2)"),
    qiymat(r"f(x)=x^{2}+2x-1", r"f(\sqrt2-1)"),
    qiymat(r"f(x)=x^{3}+3x^{2}+3x", r"f(\sqrt[3]3-1)"),
    qiymat(r"f(x)=x^{3}-3x^{2}+3x+2", r"f(\sqrt[3]5+1)"),
    # 31--40  aniqlanish sohasi
    r"$f(x)=\dfrac{x+3}{x^{2}-4}$",
    r"$f(x)=\dfrac1{|x|-1}$",
    r"$f(x)=\dfrac2{x+3}+\dfrac1{|x|-2}$",
    r"$f(x)=\dfrac4{x-7}+\sqrt x$",
    r"$f(x)=\dfrac{x+2}{x(x-1)}-\sqrt{x-1}$",
    r"$f(x)=\sqrt{\dfrac{x-3}{1-3x+2x^{2}}}$",
    r"$f(x)=\sqrt{x^{2}-1}+\sqrt[3]{x+2}$",
    r"$f(x)=\dfrac1{x-3}+\sqrt{4-|x|}$",
    r"$f(x)=\sqrt{5-\sqrt x}$",
    r"$f(x)=\sqrt{20-x-x^{2}}+\dfrac1{|x|-2}$",
    # 41--60  juft-toqlik
    r"$y=x^{2}+|x|$",
    r"$y=x^{3}+x^{5}$",
    r"$y=x^{3}|x|+x$",
    r"$y=|x|\left(x^{2}+1\right)$",
    r"$y=2^{x}+\dfrac1{2^{x}}$",
    r"$y=2^{x}-\dfrac1{2^{x}}$",
    r"$y=\dfrac{2^{x}-2^{-x}}x$",
    r"$y=\dfrac{2^{x}+2^{-x}}{x^{2}}$",
    r"$y=3^{x^{3}}-3^{-x^{3}}$",
    r"$y=\dfrac{2^{x}-2^{-x}}{x^{3}+3x}$",
    r"$y=\left(x^{2}-x\right)\left(x^{2}+x\right)$",
    r"$y=\left|x^{2}+x-4\right|+\left|x^{2}-x-4\right|$",
    r"$y=|x+2|+|x-2|$",
    r"$y=|2x-1|+|2x+1|$",
    r"$y=(x+2)\sqrt{x^{2}+1}$",
    r"$y=x\cdot2^{x}+x^{2}$",
    r"$y=\sqrt[3]{2+|x+3|}$",
    r"$y=\dfrac{x^{4}(x-2)}{x-2}$",
    r"$y=\dfrac{x^{3}(x-5)(x+5)}{x^{2}-25}$",
    r"$y=\sqrt x+\dfrac1x$",
    # 61--70
    r"$a$ ning qanday qiymatida $f(x)=ax^{4}+(a-3)x+5$ funksiya "
    r"juft funksiya bo'ladi?",
    r"$a$ ning qanday qiymatida $f(x)=(a-2)x^{2}+(a-5)x$ "
    r"funksiya toq funksiya bo'ladi?",
    r"$f(x)$ toq funksiya bo'lib, $f(2)=3$ bo'lsa, $f(-2)$ ni "
    r"toping.",
    r"$f(x)$ toq funksiya bo'lib, $f(3)-f(-3)=8$ bo'lsa $f(3)$ "
    r"ni toping.",
    r"$f(x)$ toq, $g(x)$ esa juft funksiya bo'lib, $f(2)=3$ "
    r"$g(4)=4$ bo'lsa, $f(-2)+g(-4)$ ning qiymatini toping.",
    r"$f(x)$ toq funksiya va ixtiyoriy $x\in R$ da "
    r"$5f(x)=f(-x)+24x^{3}+12x$ bo'lsa, $f(x)$ ni toping.",
    r"$f(x)$ juft funksiya va ixtiyoriy $x\in R$ da "
    r"$4f(x)=f(-x)+15x^{4}+30x^{2}+45$ bo'lsa, $f(x)$ ni toping.",
    r"$f(x)$ juft va $g(x)$ toq funksiyalar berilgan. Agar "
    r"$h(x)=\dfrac{3f(x)-g(x)}2$, $f(-2)=6$ va $g(-2)=-4$ "
    r"bo'lsa, $h(2)$ ning qiymatini toping.",
    r"$f(x)$ juft va $g(x)$ toq funksiyalar berilgan. Agar "
    r"$h(x)=\dfrac{3f(x)+g(x)}2$, $f(-3)=8$ va $g(-3)=-6$ "
    r"bo'lsa, $h(3)$ ning qiymatini toping.",
    r"$f(x)$ juft va $g(x)$ toq funksiyalar berilgan. Agar "
    r"$h(x)=\dfrac{2f(x+1)+3g(x-2)}2$, $f(-5)=8$ va $g(-2)=-6$ "
    r"bo'lsa, $h(4)$ ning qiymatini toping.",
    # 71--75  (1-chizma)
    r"$f(2)$ ni toping.",
    r"$f(-1)$ ni toping.",
    r"$f(x)=-1$ bo'ladigan $x$ larni toping.",
    r"$f(x)=1$ tenglamaning yechimlari sonini toping.",
    r"Funksiyaning $OY$ o'qi bilan kesishgan nuqtasi "
    r"koordinatasini toping.",
    # 76--80  (2-chizma)
    r"$f(x)=0$ tenglamani yeching.",
    r"$f(x)=1$ tenglamaning yechimlari sonini toping.",
    r"$f(x)\ge0$ tengsizlikni yeching.",
    r"$f(x)+1\le0$ tengsizlikning natural yechimlari sonini "
    r"toping.",
    r"$f(x)\cdot(x-2)>0$ tengsizlikni yeching.",
    # 81--85  (3-chizma)
    r"$f(x)=g(x)$ tenglama nechta yechimga ega?",
    r"$f(x)\cdot g(x)=0$ tenglama nechta yechimga ega?",
    r"$f(x)\cdot g(x)>0$ tengsizlikni yeching.",
    r"$\dfrac{f(x)}{g(x)}\le0$ tengsizlikning natural yechimlari "
    r"sonini toping.",
    r"$f(x)\cdot g(x)\ge0$ tengsizlikning manfiy yechimlari "
    r"yig'indisini toping.",
    # 86--89
    shart_qiymat(r"f(x)=2^{x}$ va $f(x+4)=kf(x-1)", r"k"),
    shart_qiymat(r"f(x)=3^{x}$ va $f(x+5)=kf(x+1)", r"k"),
    shart_qiymat(r"f(x)=5^{x+2}$ va $f(x+2)=nf(x-1)", r"n"),
    shart_qiymat(r"f(x+2)=2f(x)+3$ va $f(2)=4", r"f(6)"),
    # 90--94
    shart_qiymat(r"f(x+3)=2f(x)+3$ va $f(1)=1", r"f(7)"),
    shart_qiymat(r"f(2x)=2f(x)+1$ va $f(3)=5", r"f(12)"),
    qiymat(r"f(x+y)=f(x)\cdot f(y)$ va $f(2)=5", r"f(8)"),
    qiymat(r"f(x+y)=f(x)\cdot f(y)$ va $f(3)=4", r"f(12)"),
    qiymat(r"f(x+y)=2\cdot f(x)\cdot f(y)$ va $f(4)=2", r"f(16)"),
    # 95--105
    shart_qiymat(r"f(x)=f(3)\cdot x-12", r"f(2)"),
    shart_qiymat(r"f(x)=f(5)\cdot x-20", r"f(4)"),
    shart_qiymat(r"f(x)=2\cdot f(1)\cdot x-20", r"f(3)"),
    shart_qiymat(r"f\left(\dfrac xy\right)=\dfrac{f(x)}{f(y)}$ "
                 r"va $f(2)=5", r"f(4)"),
    shart_qiymat(r"f\left(\dfrac xy\right)=\dfrac{3f(x)}{f(y)}$ "
                 r"va $f(3)=6", r"f(9)"),
    shart_qiymat(r"f\left(\dfrac xy\right)=\dfrac{f(x)}{f(y)}$ "
                 r"va $f(5)=2", r"f(25)"),
    shart_qiymat(r"f(x-y)=f(x)-f(y)$ va $f(8)=10", r"f(16)"),
    shart_qiymat(r"f(x-y)=f(x)-f(y)$ va $f(7)=3", r"f(14)"),
    shart_qiymat(r"f(x-y)=f(x)-f(y)$ va $f(5)=12", r"f(10)"),
    shart_qiymat(r"f(x+1)=f(x)+2$ va $f(1)=1", r"f(100)"),
    shart_qiymat(r"f(x+1)=f(x)+3$ va $f(1)=3", r"f(1000)"),
    # 106--120  Iqtidorli o'quvchilar uchun
    r"$f(x)=1+ax+bx^{3}+cx^{5}$ funksiya uchun $f(2)=4$ bo'lsa, "
    r"$f(-2)$ ning qiymatini toping.",
    r"$f(x)=3+ax+bx^{3}+cx^{5}$ funksiya uchun $f(1)=7$ bo'lsa, "
    r"$f(-1)$ ning qiymatini toping.",
    zanjir(r"x", r"x+1", r"-100", r"99"),
    zanjir(r"x", r"x-1", r"0", r"1000"),
    r"$f(x)=\dfrac{4^{x}}{4^{x}+2}$ bo'lsa, "
    r"$f\left(\dfrac14\right)+f\left(\dfrac34\right)$ ni toping.",
    yigindi("9", "3", "100", "99"),
    yigindi("25", "5", "49", "48"),
    r"$f(x)=\dfrac1{x^{2}+3x+2}$ bo'lsa, $f(1)+f(2)+\ldots+"
    r"f(17)+f(18)$ ifodaning qiymatini toping.",
    r"$f(x)=\dfrac1{x^{2}-4x+3}$ bo'lsa, $f(4)+f(6)+\ldots+"
    r"f(98)+f(100)$ ifodaning qiymatini toping.",
    kn_zanjir(100, "1"),
    kn_zanjir(500, "-1"),
    aniqlanish(r"\dfrac{x+2}{x^{2}-ax+9}"),
    aniqlanish(r"\dfrac{x+5}{x^{2}-4x+a}"),
    (r"$f(x)=\begin{cases}x-1,&x>3\\x^{2}-2x-3,&1<x\le3\\"
     r"x+4,&x\le1\end{cases}$ bo'lsa, "
     r"$\underbrace{f(f(f(\ldots(f(0))\ldots)))}"
     r"_{f\text{ lar soni }1000\text{ ta}}$ ni toping."),
    (r"$f(x)=\begin{cases}32^{x},&x\le1\\x+3,&1<x\le2\\"
     r"\dfrac1x,&x>2\end{cases}$ bo'lsa, "
     r"$\underbrace{f(f(f(\ldots(f(2))\ldots)))}"
     r"_{f\text{ lar soni }50\text{ ta}}$ ni toping."),
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


KICHIK: dict[int, str] = {n: r"\small" for n in (
    [11, 12, 13, 14, 15] + list(range(106, 121)))}


# Kitobning 240--241-betidagi javoblar bo'limi (120/120).
KALIT = [
    r"$12$", r"$-6$", r"$-9$", r"$10$", r"$5\tfrac15$",
    r"$21$", r"$8$", r"$2{,}5$", r"$2$", r"$22$",
    r"$13$", r"$9$", r"$13$", r"$1$", r"$30$",
    r"$8$", r"$1{,}5$", r"$10$", r"$7$", r"$4$",
    r"$68$", r"$-1$", r"$5050$", r"$-2498$", r"$2046$",
    r"$5$", r"$4$", r"$0$", r"$2$", r"$8$",
    r"$(-\infty;-2)\cup(-2;2)\cup(2;\infty)$",
    r"$(-\infty;-1)\cup(-1;1)\cup(1;\infty)$",
    r"$(-\infty;-3)\cup(-3;-2)\cup(-2;2)\cup(2;\infty)$",
    r"$[0;7)\cup(7;\infty)$",
    r"$(1;\infty)$",
    r"$\left(\tfrac12;1\right)\cup[3;\infty)$",
    r"$(-\infty;-1]\cup[1;\infty)$",
    r"$[-4;3)\cup(3;4]$",
    r"$[0;25]$",
    r"$[-5;-2)\cup(-2;2)\cup(2;4]$",
    r"juft", r"toq", r"toq", r"juft", r"juft",
    r"toq", r"juft", r"juft", r"toq", r"juft",
    r"juft", r"juft", r"juft", r"juft",
    r"juft ham, toq ham emas", r"juft ham, toq ham emas",
    r"juft ham, toq ham emas", r"juft ham, toq ham emas",
    r"toq", r"juft ham toq ham emas",
    r"$3$", r"$2$", r"$-3$", r"$4$", r"$1$",
    r"$4x^{3}+2x$", r"$5x^{4}+10x^{2}+15$", r"$7$", r"$15$",
    r"$17$",
    r"$-1$", r"$3$", r"$-2;2$", r"$4$", r"$(0;1)$",
    r"$-3;1;4$", r"$3$ ta", r"$[-3;1]\cup[4;\infty)$",
    r"$2$ ta", r"$(-\infty;-3)\cup(1;2)\cup(4;\infty)$",
    r"$2$ ta", r"$5$ ta",
    r"$(-2;-1)\cup(-1;1)\cup(3;\infty)$", r"$1$ ta", r"$-3$",
    r"$32$", r"$81$", r"$125$", r"$25$",
    r"$13$", r"$23$", r"$625$", r"$256$", r"$128$",
    r"$0$", r"$0$", r"$100$", r"$25$", r"$12$",
    r"$4$", r"$20$", r"$6$", r"$24$", r"$199$",
    r"$3000$", r"$-2$", r"$-1$", r"$-1$", r"$-1000$",
    r"$1$", r"$49{,}5$", r"$24$", r"$\tfrac9{20}$",
    r"$\tfrac{49}{99}$",
    r"$1$", r"$501$", r"$(-6;6)$", r"$(4;\infty)$", r"$4$",
    r"$\tfrac15$",
]


BOSH = r"""%% ===============================================================
%%  IDC "2-KITOB" - 16-MAVZU
%%  "Funksiya (1-qism)"
%%  (228-240-betlar, 120 masala, 3 chizma)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg2_bob16_asl.py
%%
%%  106--120-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%  Uchala chizma skandan raqamlashtirilgan va javob kaliti
%%  bilan tekshirilgan (generator faylidagi izohga qarang).
%%
%%  Kompilyatsiya:  xelatex IDC2_alg_16-mavzu_asl.tex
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
\definecolor{kulrang}{HTML}{9AA0B5}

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
  16.\ FUNKSIYA (1-QISM)}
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

{\centering{\color{brand}\naz\Large\textbf{16.\ Funksiya
(1-qism)}}\par\vspace{1mm}}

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

    guruh = {(71, 75): chizma1(), (76, 80): chizma2(),
             (81, 85): chizma3()}
    chizmasi: dict[int, str] = {}
    sarlavhasi: dict[int, str] = {}
    for (a, b), ch in guruh.items():
        sarlavhasi[a] = GRAFIK_SARLAVHA % (a, b)
        for n in range(a, b + 1):
            chizmasi[n] = ch

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no in chizmasi:
            matn = "%s\\chizma{%s}" % (matn, chizmasi[no])
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        if no in sarlavhasi:
            tana.append("\n\\guruh{%s}\n" % sarlavhasi[no])
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  chizma: %d ta joy (3 xil)" % len(chizmasi))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
