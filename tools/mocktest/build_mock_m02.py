# -*- coding: utf-8 -*-
"""MS-M-02 «Cho'qqi» — matematika, MURAKKAB daraja.

docs/mocktest/Mocktest-matematika.md §5: 1,3-slotlar `o'rta`, 2,2-slotlar va Y-2 `qiyin`,
O `qiyin`.  Tanlov: `select.py <urug'> murakkab` -> candidates_murakkab.json
"""
import sqlite3, json, os, io, sys, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"d:\soxb\testyangiloyiha"
DB = os.path.join(ROOT, "data", "ai_ustoz.db")
SLUG = "ms-m-02-choqqi"
NAME = "MS-M-02 «Cho'qqi»"
DARAJA = "murakkab"
SANA = "2026-08-27"
OUTDIR = os.path.join(ROOT, "mocktestlar", "matematika", SLUG)

Y1 = {1: 22622, 2: 22597, 3: 14436, 4: 13468, 5: 15563, 6: 9524, 7: 3509,
      8: 10203, 9: 18271, 10: 3290, 11: 11257, 12: 7854, 13: 13649, 14: 3978,
      15: 4556, 16: 4104, 17: 140, 18: 6472, 19: 9540, 20: 19893, 21: 4233,
      22: 10724, 23: 3818, 24: 7946, 25: 17076, 26: 3588, 27: 21602,
      28: 3617, 29: 6622, 30: 6254, 31: 14297, 32: 333}

# ── Y-2: bitta piramidadan uchta kattalik (manba id=138) ──
# Tekshirildi: apofema l=6√3, ichki shar hajmi 36π -> r=3.
#   m² + h² = l² = 108  va  r = m·h/(m+l)  ->  h=9, m=3√3, r=3  ✓
Y2_SRC = 138
Y2_INTRO = ("Muntazam oltiburchakli piramidaning apofemasi $6\\sqrt{3}$ ga "
            "teng. Piramidaga hajmi $36\\pi$ bo'lgan shar ichki chizilgan. "
            "Piramidaning balandligi asos apofemasidan katta.")
Y2_POOL = ["$3$", "$3\\sqrt{3}$", "$6$", "$9$", "$4\\sqrt{3}$", "$12$"]
Y2 = {33: ("Ichki chizilgan sharning radiusini toping.", "A"),
      34: ("Piramidaning balandligini toping.", "D"),
      35: ("Asos apofemasini toping.", "B")}
Y2_SOLUTION = (
    "Shar hajmidan radius: $\\dfrac{4}{3}\\pi r^{3}=36\\pi\\Rightarrow "
    "r^{3}=27\\Rightarrow r=3$.\n\n"
    "Asos apofemasi $m$, balandlik $h$ bo'lsin. Yon yoq balandligi "
    "(apofema) $l=6\\sqrt3$ uchun $m^{2}+h^{2}=l^{2}=108$.\n\n"
    "O'q orqali o'tgan kesim — asosi $2m$, balandligi $h$, yon tomonlari "
    "$l$ bo'lgan teng yonli uchburchak; unga ichki chizilgan aylana radiusi\n\n"
    "$$r=\\dfrac{mh}{m+l}=3.$$\n\n"
    "Ikki tenglamadan $h=9$, $m=3\\sqrt3$. Tekshirish: "
    "$27+81=108$ ✓ va $\\dfrac{3\\sqrt3\\cdot 9}{3\\sqrt3+6\\sqrt3}"
    "=\\dfrac{27\\sqrt3}{9\\sqrt3}=3$ ✓\n\n"
    "Sistema formal ravishda ikkinchi ildizga ham ega "
    "($m\\approx7{,}57$, $h\\approx7{,}12$), lekin shartdagi "
    "$h>m$ talabi uni chiqarib tashlaydi — yechim yagona.\n")

# ── O: (manba id, kirish, a-savol, a-javob, b-savol, b-javob) ──
O = {
    36: (15276,
         "Tenglamani yeching:  $\\cos 7x=-\\sin 3x$",
         "Tenglamaning $\\left[0;\\dfrac{\\pi}{2}\\right]$ oraliqdagi "
         "eng kichik ildizini toping.", "$\\dfrac{\\pi}{8}$",
         "Shu oraliqdagi ildizlar sonini toping.", "$3$"),
    37: (16241,
         "Tenglamalar sistemasi berilgan: "
         "$\\begin{cases} ax+3y=7 \\\\ 4x-6y=5 \\end{cases}$",
         "Sistema yechimga ega bo'lmaydigan $a$ ni toping.", "$-2$",
         "$a=-1$ bo'lganda sistema yechimining $x$ koordinatasini "
         "toping.", "$9{,}5$"),
    38: (5815,
         "$\\log_3\\sqrt{29}$ va $\\log_2\\sqrt{7}$ sonlari berilgan.",
         "$\\log_3 29$ sonining butun qismini toping.", "$3$",
         "$\\log_3\\sqrt{29}-\\log_2\\sqrt{7}$ ayirmasining ishorasini "
         "toping ($+1$ yoki $-1$).", "$+1$"),
    39: (12354,
         "Chizmada $y=f(x)$ funksiyaning grafigi tasvirlangan.",
         "$[-3;\\,7]$ oraliqda $f'(x)=0$ bo'ladigan nuqtalar sonini "
         "toping.", "$5$",
         "$[-3;\\,7]$ oraliqda $f'(x)\\le 0$ tengsizlikni yeching.",
         "$[-3;\\,-1]$, $[1;\\,4]$ va $x=7$"),
    # BAZA NUQSONI: id=4588 matni «Rasmda ... tasvirlangan» deydi,
    # lekin bazada chizma YO'Q (figure_kind='none'). Parabola uchi
    # (2;4) va (0;6) nuqtasi bilan to'liq aniqlanadi, shuning uchun
    # shart chizmaga ishora qilmasdan qayta yozildi.
    40: (4588,
         "$y=f(x)$ kvadrat funksiyaning grafigi uchi $(2;4)$ nuqtada "
         "bo'lib, $(0;6)$ nuqtadan o'tadi. $g(x)=(x-4)\\,f(2x+1)$.",
         "$f'(0)$ ning qiymatini toping.", "$-2$",
         "$g'\\left(-\\dfrac12\\right)$ ni toping.", "$24$"),
    41: (4162,
         "$ABCD$ kvadratning $AB$ tomonida $M$, $AD$ tomonida $N$ nuqta "
         "yotadi. $MNC$ uchburchak $N$ uchida to'g'ri burchakli va "
         "$CN=4$, $MN=3$, $CM=5$.",
         "$\\triangle ANM$ va $\\triangle DCN$ o'xshashlik koeffitsientini "
         "toping.", "$\\dfrac34$",
         "$ABCD$ kvadratning yuzini toping.", "$15\\dfrac{1}{17}$"),
    42: (4606,
         "$ABCDEF$ muntazam oltiburchakning $AF$ tomoni o'rtasidan $L$ nuqta "
         "olingan. $BC=12$.",
         "$AC$ kesmaning uzunligini toping.", "$12\\sqrt{3}$",
         "$CL$ kesmaning uzunligini toping.", "$6\\sqrt{13}$"),
    43: (3918,
         "Rasmda barcha qirralari $2$ ga teng bo'lgan muntazam oltiburchakli "
         "$ABCDEF\\!-\\!A_{1}B_{1}C_{1}D_{1}E_{1}F_{1}$ prizma tasvirlangan.",
         "$AC$ kesmaning uzunligini toping.", "$2\\sqrt{3}$",
         "$ACD_{1}F_{1}$ to'rtburchakning yuzini toping.", "$4\\sqrt{6}$"),
    44: (9507,
         "Radiusi $3\\sqrt{6}$ ga teng sharga eng katta hajmli konus ichki "
         "chizilgan ($\\pi=3$ deb oling).",
         "Konusning balandligini toping.", "$4\\sqrt{6}$",
         "Konusning hajmini toping.", "$192\\sqrt{6}$"),
    45: (13661,
         "Chizmada uchburchak va uning tomonlarida yotuvchi nuqtalar "
         "tasvirlangan.",
         "Chizmadagi nuqtalarning umumiy sonini toping.", "$11$",
         "Uchlari shu nuqtalarda bo'lgan nechta uchburchak mavjud?", "$141$"),
}

# ── Shart matni tuzatishlari (baza nuqsonlari) ──
SOL_FIX = {
    # Yechim 33 belgilik bir qator edi: modulni ochish ASOSI yo'q.
    1: "Modulni ochish uchun ichidagi ifodalarning ISHORASINI "
       "aniqlaymiz. $4<7<9$ bo'lgani uchun $2<\\sqrt7<3$.\n\n"
       "Demak $\\sqrt7-2>0$ va $3-\\sqrt7>0$, ya'ni ikkala modul ham "
       "o'z ifodasi bilan ochiladi:\n\n"
       "$$|\\sqrt7-2|+|3-\\sqrt7|=(\\sqrt7-2)+(3-\\sqrt7)"
       "=\\sqrt7-\\sqrt7-2+3=1.$$\n",
    # b) bandi (a=-1 da x) umuman chiqarilmagan edi.
    37: "**a)** Sistema yechimga ega bo'lmasligi uchun koeffitsiyentlar "
        "proporsional, ozod hadlar esa proporsional BO'LMASLIGI kerak:\n\n"
        "$$\\frac{a}{4}=\\frac{3}{-6}\\ \\Rightarrow\\ a=-2.$$\n\n"
        "Tekshirish: $a=-2$ da birinchi tenglama $-2x+3y=7$, ikkinchisi "
        "$4x-6y=5$, ya'ni $-2(-2x+3y)=4x-6y$ chap tomonlar "
        "proporsional, o'ng tomonlar esa $-14\\neq5$ — yechim yo'q.\n\n"
        "**b)** $a=-1$ bo'lganda sistema:\n\n"
        "$$\\begin{cases} -x+3y=7 \\\\ 4x-6y=5 \\end{cases}$$\n\n"
        "Birinchi tenglamani $2$ ga ko'paytiramiz va qo'shamiz:\n\n"
        "$$-2x+6y=14,\\qquad 4x-6y=5\\ \\Rightarrow\\ 2x=19"
        "\\ \\Rightarrow\\ x=9{,}5.$$\n",
    # a) bandi (AC) umuman chiqarilmagan edi.
    42: "Muntazam oltiburchakning markazini koordinata boshiga "
        "qo'yamiz. Tomoni $a=12$ bo'lgani uchun uchlari:\n\n"
        "$$A(-12;0),\\ B(-6;6\\sqrt3),\\ C(6;6\\sqrt3),\\ D(12;0),"
        "\\ E(6;-6\\sqrt3),\\ F(-6;-6\\sqrt3).$$\n\n"
        "**a)** $AC$ — bitta uchni oshirib o'tuvchi diagonal:\n\n"
        "$$AC=\\sqrt{(6-(-12))^{2}+(6\\sqrt3)^{2}}"
        "=\\sqrt{324+108}=\\sqrt{432}=12\\sqrt3.$$\n\n"
        "(Umumiy qoida: muntazam oltiburchakda bunday diagonal "
        "$a\\sqrt3$ ga teng.)\n\n"
        "**b)** $L$ — $AF$ tomonining o'rtasi:\n\n"
        "$$L\\left(\\frac{-12+(-6)}{2};\\ \\frac{0+(-6\\sqrt3)}{2}\\right)"
        "=L(-9;-3\\sqrt3).$$\n\n"
        "$$CL=\\sqrt{(6-(-9))^{2}+(6\\sqrt3+3\\sqrt3)^{2}}"
        "=\\sqrt{225+243}=\\sqrt{468}=6\\sqrt{13}.$$\n",
    # Bazadagi butun «yechim» — «Javob: 0,5». Yaxlitlash zanjiri
    # ko'rsatilmagan, holbuki savolning butun mohiyati shunda.
    2: "Yaxlitlash KETMA-KET bajariladi: har bir qadam OLDINGI "
       "natijadan olinadi.\n\n"
       "**1) Mingdan bir xonagacha.** To'rtinchi kasr raqami $6\\ge5$, "
       "shuning uchun uchinchisi bittaga ortadi:\n\n"
       "$$0{,}4996\\ \\rightarrow\\ 0{,}500.$$\n\n"
       "**2) Yuzdan bir xonagacha.** Endi $0{,}500$ dan: uchinchi kasr "
       "raqami $0<5$, ya'ni ikkinchisi o'zgarmaydi:\n\n"
       "$$0{,}500\\ \\rightarrow\\ 0{,}50.$$\n\n"
       "**3) O'ndan bir xonagacha.** $0{,}50$ dan: ikkinchi kasr raqami "
       "$0<5$:\n\n"
       "$$0{,}50\\ \\rightarrow\\ 0{,}5.$$\n\n"
       "Chalg'ituvchi B) $0{,}4$ — yaxlitlash o'rniga kasrni shunchaki "
       "KESIB tashlaganda chiqadi.\n",
    # Bazadagi izoh xom ASCII: «ozaro», «boyicha», «=>», «!=», «^»,
    # formulalar matematik muhitsiz. Qolgan 44 ta yechimdan keskin
    # farq qilardi. Mazmuni o'zgarmadi, faqat terildi.
    17: "$x^{2}+6x=x(x+6)$, demak "
        "$\\log_x\\bigl(x(x+6)\\bigr)=1+\\log_x(x+6)$.\n\n"
        "$t=\\log_x(x+6)$ deb belgilaymiz. O'zaro teskari logarifmlar "
        "xossasiga ko'ra $\\log_{x+6}x=\\dfrac1t$, shuning uchun\n\n"
        "$$1+t+\\frac1t=\\frac{13}{3}\\ \\Rightarrow\\ t+\\frac1t="
        "\\frac{10}{3}\\ \\Rightarrow\\ 3t^{2}-10t+3=0\\ \\Rightarrow\\ "
        "t=3\\ \\text{yoki}\\ t=\\tfrac13.$$\n\n"
        "**1) $t=3$:** $x+6=x^{3}\\Rightarrow x^{3}-x-6=0\\Rightarrow "
        "(x-2)(x^{2}+2x+3)=0\\Rightarrow x=2$ "
        "(ikkinchi ko'paytuvchining ildizlari haqiqiy emas).\n\n"
        "ODZ: $x>0$, $x\\neq1$, $x+6>0$, $x+6\\neq1$ — $x=2$ mos.\n\n"
        "**2) $t=\\tfrac13$:** $x+6=x^{1/3}$. $u=x^{1/3}$ desak "
        "$u^{3}-u+6=0\\Rightarrow(u+2)(u^{2}-2u+3)=0\\Rightarrow u=-2$, "
        "ya'ni $x=-8<0$ — ODZ ga zid.\n\n"
        "Demak tenglama **bitta** haqiqiy ildizga ega.\n",
    # Bazadagi izoh «Grafikdan f(0)=6 …» deydi, holbuki bu topshiriqda
    # grafik YO'Q — funksiya uchi va bir nuqtasi bilan berilgan. Yana:
    # a) bandi endi f(0) emas, f'(0) ni so'raydi.
    40: "Uchi $(2;4)$ bo'lgani uchun $f(x)=a(x-2)^{2}+4$.\n\n"
        "$(0;6)$ nuqtadan o'tishidan $4a+4=6\\Rightarrow a=\\dfrac12$, "
        "ya'ni $f(x)=\\dfrac12(x-2)^{2}+4$.\n\n"
        "**a)** $f'(x)=x-2$, demak $f'(0)=-2$.\n\n"
        "**b)** $g(x)=(x-4)f(2x+1)$ uchun ko'paytma va zanjir qoidasi:\n\n"
        "$$g'(x)=f(2x+1)+2(x-4)f'(2x+1).$$\n\n"
        "$x=-\\dfrac12$ da $2x+1=0$, shuning uchun $f(0)=6$ va "
        "$f'(0)=-2$:\n\n"
        "$$g'\\left(-\\tfrac12\\right)=6+2\\left(-\\tfrac12-4\\right)(-2)"
        "=6+18=24.$$\n",
}

STEM_FIX = {
    # 4: R4 — pul birligi `\$` belgisi bilan emas, so'z bilan yozilsin.
    4: "Kema harakatga kelishi uchun ishchilarga soatiga $250$ dollar, "
       "yoqilg'iga esa soatiga $v^{3}$ dollar sarflanadi; $v$ — kemaning "
       "o'rtacha tezligi (km/soat). $10$ km masofani bosib o'tish uchun "
       "eng kam pul sarflansa, $v$ ning qiymati qanday bo'ladi?",
    # 17: «Tenglamani yeching:» va «nechta haqiqiy ildizga ega?» —
    #     qo'sh so'roq, bir-biriga zid ko'rsatma.
    17: "Quyidagi tenglama nechta haqiqiy ildizga ega?\n"
        "\\[ \\log_x\\left(x^{2}+6x\\right)+\\log_{x+6} x=\\frac{13}{3} \\]",
    # 26: «kvadrat uchlarida yotgan 4 ta nuqta» — qaysi kvadratning
    #     uchlari ekani noaniq edi; bo'yalgan soha ham bog'lanmagan.
    26: "Rasmda tomoni $1$ ga teng $11$ ta kvadratdan tuzilgan shakl "
        "tasvirlangan. Bo'yalgan sohaning uchlari shu kvadratlarning "
        "uchlarida yotadi. Bo'yalgan soha yuzini toping.",
}

# ── Variant matni tuzatishlari ──
OPT_FIX = {
    # 27: shartda burchak $70^\circ$ deb berilgan, variantlarda esa
    #     daraja belgisi umuman yo'q edi.
    27: {"A": "$25^{\\circ}$", "B": "$42^{\\circ}$", "C": "$35^{\\circ}$"},
    # 30: D) $160^\circ$ — to'g'ri chiziqning tekislik bilan burchagi
    #     $90^\circ$ dan katta bo'lolmaydi, ya'ni distraktor bo'sh
    #     (hech kim tanlamaydi). $60^\circ$ haqiqiy chalg'ituvchi.
    30: {"D": "$60^{\\circ}$"},
}


# Javob taqsimotini muvozanatlash. `build_tex_m02.py` dagi PERM bilan
# AYNAN bir xil bo'lishi SHART — aks holda variant/yechim fayllarining
# kaliti PDF javoblar jadvaliga zid chiqadi.
PERM = {
    1: ("A", "D"), 7: ("A", "D"), 13: ("A", "B"), 15: ("A", "C"),
    17: ("A", "C"), 19: ("A", "D"), 21: ("C", "D"), 25: ("C", "D"),
    29: ("A", "B"),
}

CROPPED = set()          # chizma qirqilmaydi — .tex da TikZ ishlatiladi

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=1 ORDER BY slot_no")}


def q(qid):
    return c.execute(
        """SELECT q.*, m.name AS mname, m.cognitive_level AS mcog
           FROM question_bank_v2 q LEFT JOIN method_types m
             ON m.id=q.method_type_id WHERE q.id=?""", (qid,)).fetchone()


def opts_of(row, slot):
    o = json.loads(row["options_json"])
    for k, v in OPT_FIX.get(slot, {}).items():
        o[k] = v
    return o


def stem_mcq(row, slot):
    if slot in STEM_FIX:
        return STEM_FIX[slot]
    t = row["latex_body"]
    i = t.find("\\begin{tabular}")
    if i > 0:
        t = t[:i]
    t = re.sub(r"\\begin\{center\}.*?\\end\{center\}", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", t, flags=re.S)
    t = re.sub(r"\\(par|medskip|noindent|quad|qquad)\b", " ", t)
    return re.sub(r"[ \t]{2,}", " ", t).strip()


def split_open(row, slot):
    _, intro, qa, ka, qb, kb = O[slot]
    return intro, qa, qb, ka, kb


if __name__ == "__main__":
    ids = [Y1[n] for n in range(1, 33)] + [O[n][0] for n in range(36, 46)]
    ids.append(Y2_SRC)
    mt, sub = [], []
    for i in ids:
        r = q(i)
        mt.append(r["method_type_id"])
        sub.append(r["subtopic_id"])
    tot = 10 * 1.3 + 22 * 2.2 + 3 * 2.2 + 10 * 3.2
    print("=" * 60)
    print(f"MS-M-02 «Cho'qqi» — {DARAJA}")
    print(f"  savollar      : {len(ids)}  (32 + 10 + 1)")
    print(f"  takroriy savol: {len(ids) - len(set(ids))}")
    print(f"  takroriy usul : {len(mt) - len(set(x for x in mt if x))}"
          f"  (bo'sh: {sum(1 for x in mt if not x)})")
    print(f"  takroriy subtopik: {len(sub) - len(set(x for x in sub if x))}")
    print(f"  jami ball     : {tot:.1f}")
    print("=" * 60)
