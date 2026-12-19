# -*- coding: utf-8 -*-
"""IDC "1-kitob" 26-mavzusining ASL KO'CHIRMASINI (.tex) yasaydi.

Mavzu: "Arifmetik kvadrat ildiz va uning xossalari", 314--328-bet.

Manba: `IDC - 1.pdf` skani; PDF beti = kitob beti - 30.
Ko'chirma KITOBDAGIDEK: shart o'zgartirilmaydi, son qo'shilmaydi.

DIQQAT: kitobning 314-beti (mavzu sarlavhasi va 1--18-masalalar)
SKANGA TUSHMAGAN. Ular to'qilmaydi; javob kalitida bor, shart yo'q.

    python tools/materials/andoza/idc_alg_bob26_asl.py
"""
from __future__ import annotations

from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
CHIQISH = (ILDIZ / "oquv_materiallari" / "matematika"
           / "IDC_alg_26-mavzu_asl.tex")

MAVZU, BET_BOSH, BET_OXIR, JAMI = 26, 314, 328, 142
NOM = "Arifmetik kvadrat ildiz va uning xossalari"

SARLAVHA: dict[int, str] = {}

# Skanga tushmagan 314-betdagi masalalar.
MANBA_YOQ = tuple(range(1, 19))
YOQ_MATN = (r"\textit{\small(kitobning 314-beti skanga tushmagan --- "
            r"shart yo'q; javobi kalitda bor)}")


def r_(ich: str) -> str:
    return r"\sqrt{" + ich + "}"


MASALALAR: list[str] = [YOQ_MATN] * 18

# ── 315-bet, 19--32 ───────────────────────────────────────────
# Barcha ifodalar javob kaliti bilan hisoblab tekshirildi.
MASALALAR += [
    r"$\sqrt{2^{4}\cdot 5^{6}}$",
    r"$\sqrt{7^{4}\cdot 5^{2}\cdot 3^{4}}$",
    r"$\sqrt{49}\cdot(\sqrt{4}+\sqrt{16})$",
    r"$(\sqrt{4}+\sqrt{81}):\sqrt{121}$",
    r"$(\sqrt{169}+\sqrt{121}):\sqrt{64}$",
    r"$\sqrt{8^{2}+15^{2}}$",
    r"$\sqrt{\dfrac{1}{3^{2}}+\dfrac{1}{4^{2}}}$",
    r"$\dfrac{\sqrt{32}+\sqrt{72}}{\sqrt{50}}$",
    r"$\dfrac{\sqrt{45}+\sqrt{20}}{\sqrt{125}}$",
    r"$\dfrac{\sqrt{8}+\sqrt{2}+\sqrt{18}}{\sqrt{32}}$",
    r"$\dfrac{\sqrt{12}+\sqrt{27}+\sqrt{75}}{\sqrt{108}+\sqrt{48}}$",
    r"$\dfrac{\sqrt{20}+\sqrt{45}+\sqrt{125}}{\sqrt{180}}$",
    r"$\sqrt{3}\,(2\sqrt{3}+2\sqrt{12})$",
    r"$\sqrt{2}\,(\sqrt{8}+3\sqrt{2})$",
]

# ── 316-bet, 33--45 ───────────────────────────────────────────
MASALALAR += [
    r"$\sqrt{5}\,(5\sqrt{20}+\sqrt{5})$",
    r"$\sqrt{7}\,(2\sqrt{7}+\sqrt{28})$",
    r"$\sqrt{2}\,(\sqrt{8}+3\sqrt{2}+5\sqrt{18})$",
    r"$(\sqrt{3}+2)^{2}-(\sqrt{3}+1)^{2}$",
    r"$(\sqrt{2}+1)^{2}-(\sqrt{2}+2)^{2}$",
    r"$(\sqrt{3}+1)(\sqrt{3}-1)+(\sqrt{3}-1)^{2}$",
    r"$(\sqrt{5}-\sqrt{2})^{2}+(\sqrt{10}+1)^{2}$",
    r"$(\sqrt{3}+\sqrt{2})^{2}-(\sqrt{6}+1)^{2}$",
    r"$\sqrt{4-\sqrt{7}}\cdot\sqrt{4+\sqrt{7}}$",
    r"$\sqrt{3-2\sqrt{2}}\cdot\sqrt{3+2\sqrt{2}}$",
    r"$\sqrt{8-\sqrt{15}}\cdot\sqrt{8+\sqrt{15}}$",
    r"$\sqrt{3}\cdot\sqrt{6-2\sqrt{6}}\cdot\sqrt{6+2\sqrt{6}}$",
    r"$\sqrt{5}\cdot\sqrt{8-\sqrt{19}}\cdot\sqrt{8+\sqrt{19}}$",
]

# ── 317-bet, 46--55 ───────────────────────────────────────────
# 47-masalada tashqi ildiz butun ko'paytmani qamraydi (kitobdagi
# vinkulum tekshirildi; kalit $\frac53$ shu o'qishni tasdiqlaydi).
# 51-masalada daraja 3 (kalit $25$ shuni tasdiqlaydi).
MASALALAR += [
    r"$\sqrt{5+\sqrt{\dfrac{98^{2}-23^{2}}{75}}}$",
    r"$\sqrt{\dfrac{50}{9}\cdot\sqrt{\dfrac{96}{22^{2}-10^{2}}}}$",
    r"$\sqrt{30+\sqrt{\dfrac{44^{2}-26^{2}}{35}}}$",
    r"$\sqrt{18+\sqrt{\dfrac{31}{59}}\,\sqrt{45^{2}-14^{2}}}$",
    r"$\dfrac{(4\sqrt{7}-4)(\sqrt{7}+1)}{6}$",
    r"$\dfrac{(\sqrt{13}-2\sqrt{2})^{3}(2\sqrt{2}+\sqrt{13})^{3}}{5}$",
    r"$\dfrac{(7\sqrt{2}+2\sqrt{20})(7-\sqrt{40})}{3\sqrt{2}}$",
    r"$\dfrac{(\sqrt{2}+\sqrt{3})^{2}}{5+\sqrt{24}}$",
    r"$\dfrac{(5\sqrt{17}+10\sqrt{2})^{2}}{125+20\sqrt{34}}$",
    r"$\dfrac{28-12\sqrt{5}}{(\sqrt{18}-\sqrt{10})^{2}}$",
]

# ── 318-bet, 56--64 ───────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{(\sqrt{5}-1)(\sqrt{15}+\sqrt{5}+\sqrt{3}+1)}"
    r"{\sqrt{3}+1}$",
    r"$\dfrac{(\sqrt{7}+1)(\sqrt{21}+\sqrt{7}-\sqrt{3}-1)}"
    r"{\sqrt{3}+1}$",
    r"$\dfrac{(\sqrt{5}+\sqrt{3})(\sqrt{35}-\sqrt{21}-2\sqrt{5}"
    r"+2\sqrt{3})}{\sqrt{7}-2}$",
    r"$\dfrac{(\sqrt{11}+3)(\sqrt{22}-3\sqrt{2}+5\sqrt{11}-15)}"
    r"{\sqrt{2}+5}$",
    r"$\dfrac{(5-\sqrt{13})(15+5\sqrt{7}+3\sqrt{13}+\sqrt{91})}"
    r"{3+\sqrt{7}}$",
    r"$a=2\sqrt{3}$; $b=3\sqrt{2}$; $c=4$",
    r"$a=3\sqrt{3}$; $b=5$; $c=2\sqrt{7}$",
    r"$a=4\sqrt{2}$; $b=2\sqrt{10}$; $c=6$",
    r"$a=7$; $b=4\sqrt{3}$; $c=5\sqrt{2}$",
]
SARLAVHA[61] = "61-65. Sonlarni o'sish tartibida yozing."

# ── 319-bet, 65--75 ───────────────────────────────────────────
MASALALAR += [
    r"$a=8$; $b=2\sqrt{15}$; $c=3\sqrt{7}$",
    r"$\sqrt{(2-\sqrt{3})^{2}}$",
    r"$\sqrt{(3-2\sqrt{2})^{2}}$",
    r"$\sqrt{(4-3\sqrt{2})^{2}}$",
    r"$\sqrt{(5\sqrt{2}-8)^{2}}$",
    r"$\sqrt{(\sqrt{3}+2)^{2}}-3$",
    r"$\sqrt{(4\sqrt{3}-8)^{2}}+2\sqrt{3}$",
    r"$\sqrt{(7\sqrt{2}-10)^{2}}+\sqrt{(4+\sqrt{2})^{2}}$",
    r"$\sqrt{(5\sqrt{2}-8)^{2}}+\sqrt{(2+5\sqrt{2})^{2}}$",
    r"$\sqrt{(15-10\sqrt{2})^{2}}+\sqrt{(-2)^{2}}$",
    r"$\sqrt{(17+\sqrt{3})^{2}}-\sqrt{(\sqrt{3}-1)^{2}}$",
]
SARLAVHA[66] = "66-85. Hisoblang."

# ── 320-bet, 76--84 ───────────────────────────────────────────
# 84-masalada tashqi ildiz ichki ildizni ham qamraydi
# (kalit $3+\sqrt2$ shu o'qishni tasdiqlaydi).
MASALALAR += [
    r"$\sqrt{4+2\sqrt{3}}-\sqrt{3}$",
    r"$\sqrt{3-2\sqrt{2}}-\sqrt{2}$",
    r"$\sqrt{12+2\sqrt{35}}-\sqrt{7}$",
    r"$\sqrt{5+2\sqrt{6}}-\sqrt{3+2\sqrt{2}}$",
    r"$\sqrt{8+2\sqrt{15}}-\sqrt{8-2\sqrt{15}}$",
    r"$\sqrt{9+4\sqrt{5}}+\sqrt{9-4\sqrt{5}}$",
    r"$\sqrt{17+12\sqrt{2}}+\sqrt{17-12\sqrt{2}}$",
    r"$\sqrt{19-8\sqrt{3}}+\sqrt{19+8\sqrt{3}}$",
    r"$\sqrt{8+7\sqrt{2}+\sqrt{11-6\sqrt{2}}}$",
]

# ── 321-bet, 85--97 ───────────────────────────────────────────
MASALALAR += [
    r"$\sqrt{32+11\sqrt{3}-\sqrt{19+8\sqrt{3}}}$",
    r"$\dfrac{2}{\sqrt{5}}$",
    r"$\dfrac{5}{3\sqrt{2}}$",
    r"$\dfrac{5}{2\sqrt{5}}$",
    r"$\dfrac{1}{3\sqrt{2}}$",
    r"$\dfrac{1}{\sqrt{3}-1}$",
    r"$\dfrac{1}{2-\sqrt{2}}$",
    r"$\dfrac{4}{5-\sqrt{5}}$",
    r"$\dfrac{3}{\sqrt{5}-\sqrt{3}}$",
    r"$\dfrac{32}{8-2\sqrt{7}}$",
    r"$\dfrac{7}{\sqrt{10}-\sqrt{3}}$",
    r"$\dfrac{\sqrt{4-\sqrt{7}}}{\sqrt{4+\sqrt{7}}}"
    r"+\dfrac{\sqrt{4+\sqrt{7}}}{\sqrt{4-\sqrt{7}}}$",
    r"$\dfrac{\sqrt{5-2\sqrt{6}}}{\sqrt{5+2\sqrt{6}}}"
    r"+\dfrac{\sqrt{5+2\sqrt{6}}}{\sqrt{5-2\sqrt{6}}}$",
]
SARLAVHA[86] = "86-95. Kasr maxrajini irratsionallikdan qutqaring."
SARLAVHA[96] = "96-110. Hisoblang."

# ── 322-bet, 98--105 ──────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{\sqrt{8-\sqrt{15}}}{\sqrt{8+\sqrt{15}}}"
    r"-\dfrac{\sqrt{8+\sqrt{15}}}{\sqrt{8-\sqrt{15}}}$",
    r"$\dfrac{2}{\sqrt{3}-1}+\dfrac{1}{\sqrt{3}-2}$",
    r"$\dfrac{6}{\sqrt{7}-2}+\dfrac{2}{3-\sqrt{7}}"
    r"-\dfrac{18}{\sqrt{7}-1}$",
    r"$\left(\dfrac{3}{3-\sqrt{3}}-\dfrac{11}{5-\sqrt{3}}"
    r"+\dfrac{1}{2-\sqrt{3}}\right)\cdot(2\sqrt{3}-1)$",
    r"$\left(\dfrac{3}{3-\sqrt{3}}+\dfrac{11}{5+\sqrt{3}}"
    r"+\dfrac{1}{2-\sqrt{3}}\right)\cdot(6-\sqrt{3})$",
    r"$\left(\dfrac{2}{\sqrt{3}-1}+\dfrac{3}{\sqrt{3}-2}"
    r"+\dfrac{15}{3-\sqrt{3}}\right)\cdot\left(\sqrt{3}+5\right)^{-1}$",
    r"$\left(\dfrac{15}{\sqrt{6}+1}+\dfrac{4}{\sqrt{6}-2}"
    r"-\dfrac{12}{3-\sqrt{6}}\right)\cdot(\sqrt{6}+11)$",
    r"$\left(\dfrac{2}{\sqrt{19}+\sqrt{17}}"
    r"+\dfrac{2}{\sqrt{17}+\sqrt{15}}+\sqrt{15}\right)\sqrt{19}$",
]

# ── 323-bet, 106--114 ─────────────────────────────────────────
MASALALAR += [
    r"$\left(\dfrac{2}{\sqrt{3}-1}+\dfrac{3}{\sqrt{3}-2}"
    r"+\dfrac{6}{3-\sqrt{3}}-3\right)\cdot\dfrac{2}{\sqrt{3}+5}$",
    r"$\dfrac{1}{1+\sqrt{2}}+\dfrac{1}{\sqrt{2}+\sqrt{3}}"
    r"+\dfrac{1}{\sqrt{3}+\sqrt{4}}+\ldots"
    r"+\dfrac{1}{\sqrt{99}+10}$",
    r"$\dfrac{1}{3+\sqrt{10}}+\dfrac{1}{\sqrt{10}+\sqrt{11}}"
    r"+\dfrac{1}{\sqrt{11}+\sqrt{12}}+\ldots"
    r"+\dfrac{1}{\sqrt{120}+11}$",
    r"$\dfrac{1}{5+\sqrt{27}}+\dfrac{1}{\sqrt{27}+\sqrt{29}}"
    r"+\dfrac{1}{\sqrt{29}+\sqrt{31}}+\ldots"
    r"+\dfrac{1}{\sqrt{223}+15}$",
    r"$\dfrac{1}{1+\sqrt{6}}+\dfrac{1}{\sqrt{6}+\sqrt{11}}"
    r"+\dfrac{1}{\sqrt{11}+\sqrt{16}}+\ldots"
    r"+\dfrac{1}{\sqrt{956}+31}$",
    r"$n$ natural sonning nechta qiymatida $6<\sqrt{n}<7$ "
    r"tengsizlik o'rinli bo'ladi?",
    r"$n$ natural sonning nechta qiymatida $10<\sqrt{n}<11$ "
    r"tengsizlik o'rinli bo'ladi?",
    r"$n$ natural sonning nechta qiymatida $15\le \sqrt{n}<16$ "
    r"tengsizlik o'rinli bo'ladi?",
    r"Agar $n=\sqrt{2}$ va $m=\sqrt{3}$ bo'lsa, $\sqrt{726}$ ni "
    r"$m$ va $n$ orqali ifodalang.",
]

# ── 324-bet, 115--124 ─────────────────────────────────────────
MASALALAR += [
    r"Agar $n=\sqrt{3}$ va $m=\sqrt{5}$ bo'lsa, $\sqrt{3375}$ ni "
    r"$m$ va $n$ orqali ifodalang.",
    r"Agar $n=\sqrt{5}$ va $m=\sqrt{7}$ bo'lsa, $\sqrt{8960}$ ni "
    r"$m$ va $n$ orqali ifodalang.",
    r"Agar $\sqrt{a+\sqrt{a+\sqrt{a+\sqrt{a+\ldots}}}}=5$ bo'lsa, "
    r"$a$ ning qiymatini toping.",
    r"Agar $\sqrt{a-\sqrt{a-\sqrt{a-\sqrt{a-\ldots}}}}=5$ bo'lsa, "
    r"$a$ ning qiymatini toping.",
    r"Agar $\sqrt{a\sqrt{a\sqrt{a\sqrt{a\ldots}}}}=11$ bo'lsa, "
    r"$a$ ning qiymatini toping.",
    r"Agar $\sqrt{a:\sqrt{a:\sqrt{a:\sqrt{a:\ldots}}}}=5$ bo'lsa, "
    r"$a$ ning qiymatini toping.",
    r"$\dfrac{11}{\sqrt{5-\sqrt{3}}}$ kasr maxrajini "
    r"irratsionallikdan qutqaring.",
    r"$\dfrac{21}{\sqrt{5+3\sqrt{2}}}$ kasr maxrajini "
    r"irratsionallikdan qutqaring.",
    r"$\sqrt{n-3}+\sqrt{5-n}$ ifoda ma'noga ega bo'ladigan natural "
    r"sonlarni yozing.",
    r"$\sqrt{n-4}+\sqrt{20-3n}$ ifoda ma'noga ega bo'ladigan natural "
    r"sonlarni yozing.",
]

# ── 325-bet, 125--132 ─────────────────────────────────────────
# Kitobda "Iqtidorli o'quvchilar uchun" sarlavhasi 127-masaladan
# oldin turadi; uning ostidagi "121-127. Hisoblang." yozuvi
# kitobning o'zida raqamga mos kelmaydi (aynan ko'chirildi).
MASALALAR += [
    r"$x=2-\sqrt{5}$ va $y=\sqrt{5}-2$ bo'lsa, $x^{2}-xy-2y^{2}$ "
    r"ning qiymatini toping.",
    r"$x=4+\sqrt{3}$ va $y=2-\sqrt{3}$ bo'lsa, $x^{2}-xy-2y^{2}$ "
    r"ning qiymatini toping.",
    r"$\sqrt{2+\sqrt{2}}$ $\sqrt{2+\sqrt{2+\sqrt{2}}}$ "
    r"$\sqrt{2+\sqrt{2+\sqrt{2+\sqrt{2}}}}$ "
    r"$\sqrt{2-\sqrt{2+\sqrt{2+\sqrt{2}}}}$",
    r"$\sqrt{2+\sqrt{3}}$ $\sqrt{2+\sqrt{2+\sqrt{3}}}$ "
    r"$\sqrt{2+\sqrt{2+\sqrt{2+\sqrt{3}}}}$ "
    r"$\sqrt{2-\sqrt{2+\sqrt{2+\sqrt{3}}}}$",
    r"$(\sqrt{6}-\sqrt{2})\cdot(2+\sqrt{3})\cdot\sqrt{2-\sqrt{3}}$",
    r"$(\sqrt{14}-\sqrt{2})\cdot(4+\sqrt{7})\cdot\sqrt{4-\sqrt{7}}$",
    r"$(\sqrt{10}-\sqrt{6})\cdot(4+\sqrt{15})\cdot"
    r"\sqrt{4-\sqrt{15}}$",
    r"$(\sqrt{22}-\sqrt{2})\cdot(6+\sqrt{11})\cdot"
    r"\sqrt{6-\sqrt{11}}$",
]
SARLAVHA[127] = "121-127. Hisoblang."
IQTIDORLI = 127

# ── 326-bet, 133--140 ─────────────────────────────────────────
MASALALAR += [
    r"$\dfrac{\sqrt{3}-14}{\sqrt{\sqrt{3}+2}-4}"
    r"-\dfrac{\sqrt{3}-7}{\sqrt{\sqrt{3}+2}+3}$ ifodaning qiymatini "
    r"toping.",
    r"$\dfrac{\sqrt{3}-23}{\sqrt{\sqrt{3}+2}-5}"
    r"-\dfrac{\sqrt{3}-14}{\sqrt{\sqrt{3}+2}+4}$ ifodaning qiymatini "
    r"toping.",
    r"Kasr maxrajini irratsionallikdan qutqaring:" + chr(92)*2 + "[0.6mm]"
    r"$\dfrac{1}{\sqrt{5}+\sqrt{7}+\sqrt{12}}$",
    r"Kasr maxrajini irratsionallikdan qutqaring:" + chr(92)*2 + "[0.6mm]"
    r"$\dfrac{1}{\sqrt{3}+\sqrt{7}+\sqrt{10}}$",
    r"$a$; $b$ natural sonlari uchun $a>b$ va "
    r"$(2-\sqrt{2})^{8}=\sqrt{a}-\sqrt{b}$ bo'lsa, $a-b$ ifodaning "
    r"qiymatini toping.",
    r"$a$; $b$ natural sonlari uchun $a>b$ va "
    r"$(\sqrt{3}+1)^{8}=\sqrt{a}+\sqrt{b}$ bo'lsa, $a-b$ ifodaning "
    r"qiymatini toping.",
    r"$\sqrt{1+\dfrac{1}{1^{2}}+\dfrac{1}{2^{2}}}"
    r"+\sqrt{1+\dfrac{1}{2^{2}}+\dfrac{1}{3^{2}}}+\ldots"
    r"+\sqrt{1+\dfrac{1}{99^{2}}+\dfrac{1}{100^{2}}}$ ning qiymatini "
    r"toping.",
    r"$\sqrt{1+\dfrac{1}{1^{2}}+\dfrac{1}{2^{2}}}"
    r"+\sqrt{1+\dfrac{1}{2^{2}}+\dfrac{1}{3^{2}}}+\ldots"
    r"+\sqrt{1+\dfrac{1}{999^{2}}+\dfrac{1}{1000^{2}}}$ ning "
    r"qiymatini toping.",
]

# ── 327-bet, 141--142 ─────────────────────────────────────────
MASALALAR += [
    r"Agar $\sqrt{a+2+\sqrt{a+2+\sqrt{a+2+\ldots}}}=7$ bo'lsa, "
    r"$\sqrt{a-10+\sqrt{a-10+\sqrt{a-10+\ldots}}}$ ifodaning "
    r"qiymatini toping.",
    r"$a=\sqrt{7}-\sqrt{3}$, $b=\sqrt{11}-\sqrt{7}$, "
    r"$c=\sqrt{3}-\sqrt{11}$ bo'lsa, "
    r"$\dfrac{a^{2}+b^{2}+c^{2}}{ab+bc+ac}$ ni toping.",
]


def masalalar() -> list[tuple[int, str]]:
    return list(enumerate(MASALALAR, 1))


# Kitobning 327--328-betlaridagi JAVOBLAR bo'limi.
KALIT = [
    r"$11$", r"$16$", r"$0{,}15$", r"$2{,}2$", r"$30$", r"$70$",
    r"$110$", r"$42$", r"$24$", r"$36$",
    r"$\tfrac{3}{10}$", r"$\tfrac{8}{9}$", r"$\tfrac{7}{4}$",
    r"$\tfrac{8}{3}$", r"$8$", r"$9$", r"$101$", r"$125$",
    r"$500$", r"$2205$", r"$42$", r"$1$", r"$3$", r"$17$",
    r"$\tfrac{5}{12}$", r"$2$", r"$1$", r"$\tfrac{3}{2}$", r"$1$",
    r"$\tfrac{5}{3}$", r"$18$", r"$10$", r"$55$", r"$28$", r"$40$",
    r"$3+2\sqrt{3}$", r"$-3-2\sqrt{2}$", r"$6-2\sqrt{3}$", r"$18$",
    r"$-2$", r"$3$", r"$1$", r"$7$", r"$6$", r"$15$",
    r"$4$", r"$\tfrac{5}{3}$", r"$6$", r"$7$", r"$4$", r"$25$",
    r"$3$", r"$1$", r"$5$", r"$1$", r"$4$", r"$6$", r"$2$", r"$2$",
    r"$12$",
    r"$a<c<b$", r"$b<a<c$", r"$a<c<b$", r"$b<a<c$", r"$b<c<a$",
    r"$2-\sqrt{3}$", r"$3-2\sqrt{2}$", r"$3\sqrt{2}-4$",
    r"$8-5\sqrt{2}$", r"$\sqrt{3}-1$", r"$8-2\sqrt{3}$",
    r"$14-6\sqrt{2}$", r"$10$", r"$17-10\sqrt{2}$", r"$18$",
    r"$1$", r"$-1$", r"$\sqrt{5}$", r"$\sqrt{3}-1$", r"$2\sqrt{3}$",
    r"$2\sqrt{5}$", r"$6$", r"$8$", r"$3+\sqrt{2}$", r"$5+\sqrt{3}$",
    r"$\tfrac{2\sqrt{5}}{5}$", r"$\tfrac{5\sqrt{2}}{6}$",
    r"$\tfrac{\sqrt{5}}{2}$", r"$\tfrac{\sqrt{2}}{6}$",
    r"$\tfrac{\sqrt{3}+1}{2}$", r"$\tfrac{2+\sqrt{2}}{2}$",
    r"$\tfrac{5+\sqrt{5}}{5}$", r"$\tfrac{3(\sqrt{5}+\sqrt{3})}{2}$",
    r"$\tfrac{16(4+\sqrt{7})}{9}$", r"$\sqrt{10}+\sqrt{3}$",
    r"$\tfrac{8}{3}$", r"$10$", r"$-\tfrac{2\sqrt{15}}{7}$", r"$-1$",
    r"$4$",
    r"$5+\sqrt{3}$", r"$33$", r"$\tfrac{1}{2}$", r"$-115$", r"$19$",
    r"$-2$", r"$9$", r"$8$", r"$5$", r"$6$", r"$12$ ta", r"$20$ ta",
    r"$31$ ta", r"$11nm$", r"$15nm$", r"$16nm$", r"$20$", r"$30$",
    r"$11$", r"$125$",
    r"$\tfrac{\sqrt{5+\sqrt{3}}\cdot\sqrt{22}}{2}$",
    r"$3\sqrt{7}\cdot\sqrt{5-3\sqrt{2}}$",
    r"$3;4;5$", r"$4;5;6$", r"$0$", r"$18\sqrt{3}$", r"$\sqrt{2}$",
    r"$1$", r"$2$", r"$18$", r"$2$", r"$50$",
    r"$7$", r"$9$",
    r"$\tfrac{(\sqrt{5}+\sqrt{7}-\sqrt{12})\cdot\sqrt{35}}{70}$",
    r"$\tfrac{(\sqrt{3}+\sqrt{7}-\sqrt{10})\sqrt{21}}{42}$",
    r"$256$", r"$256$", r"$99{,}99$", r"$999{,}999$", r"$6$", r"$-2$",
]

KICHIK = {n: r"\footnotesize" for n in (127, 128)}
KICHIK.update({n: r"\small" for n in (46, 47, 48, 49, 51, 52, 54, 56, 57,
                                 58, 59, 60, 85, 96, 97, 98, 101,
                                 102, 103, 104, 105, 106, 107, 108,
                                 109, 110, 127, 128, 133, 134, 139,
                                 140, 141)})

BOSH = r"""%% ===============================================================
%%  IDC "1-KITOB" - 26-MAVZU
%%  "Arifmetik kvadrat ildiz va uning xossalari"
%%  (314-328-betlar, 142 masala)
%%
%%  BU FAYL AVTOMATIK YASALGAN - qo'lda tahrirlamang.
%%  Qayta yasash: python tools/materials/andoza/idc_alg_bob26_asl.py
%%
%%  1--18-masalalar: kitobning 314-beti SKANGA TUSHMAGAN.
%%  Shart yo'q, to'qilmadi; javobi kalitda bor.
%%  127--142-masalalar "Iqtidorli o'quvchilar uchun" bo'limida.
%%
%%  Kompilyatsiya:  xelatex IDC_alg_26-mavzu_asl.tex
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
              26.\ ARIFMETIK KVADRAT ILDIZ VA UNING XOSSALARI}
\fancyfoot[C]{\color{kul}\naz\footnotesize\thepage}

\newcommand{\masala}[1]{%
  \needspace{4\baselineskip}%
  \par\vspace{1.6mm}\noindent
  {\color{brand}\naz\footnotesize\textbf{#1.}}\ \ignorespaces}

\newcommand{\guruh}[1]{%
  \par\vspace{3mm}\noindent
  {\color{brand}\naz\small\textbf{#1}}\par\vspace{0.5mm}}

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
    raqamlar = [x[0] for x in m]
    if raqamlar != list(range(1, JAMI + 1)):
        yoq = sorted(set(range(1, JAMI + 1)) - set(raqamlar))
        ortiq = sorted(set(raqamlar) - set(range(1, JAMI + 1)))
        raise SystemExit("XATO: masala tartibi uzilgan. Yo'q: %s, ortiq: %s"
                         % (yoq, ortiq))
    if len(KALIT) != JAMI:
        raise SystemExit("XATO: kalitda %d ta javob (kerak %d)"
                         % (len(KALIT), JAMI))

    tana = [BOSH]
    for no, matn in m:
        if no in KICHIK:
            matn = "{%s %s}" % (KICHIK[no], matn)
        if no in SARLAVHA:
            tana.append("\n\\guruh{%s}\n" % SARLAVHA[no])
        if no == IQTIDORLI:
            tana.append("\n\\vspace{2mm}\\par\\noindent"
                        "{\\color{brand}\\naz\\small\\textbf{Iqtidorli "
                        "o'quvchilar uchun}}\\par\n")
        tana.append("\n\\masala{%d} %s\n" % (no, matn))
    tana.append(OXIR % "\n".join("\\item %s" % j for j in KALIT))

    CHIQISH.parent.mkdir(parents=True, exist_ok=True)
    CHIQISH.write_text("".join(tana), encoding="utf-8")
    print("Yozildi: %s" % CHIQISH.relative_to(ILDIZ))
    print("  masala: %d" % len(m))
    print("  manbada yo'q: %d" % len(MANBA_YOQ))
    print("  javob kaliti: %d ta" % len(KALIT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
