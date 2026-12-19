# -*- coding: utf-8 -*-
"""docs/mocktest/Mocktest-matematika.md §13 pipeline: variant + yechim fayllarini quradi."""
import sqlite3, json, os, io, sys, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"d:\soxb\testyangiloyiha"
DB = os.path.join(ROOT, "data", "ai_ustoz.db")
SLUG = "ms-m-01-poydevor"
NAME = "MS-M-01 «Poydevor»"
DARAJA = "sodda"
SANA = "2026-08-26"
# Konfiguratsiyani argv dagi moduldan olish mumkin (masalan
# `build_mock_m02.py`) — shunda bitta generator barcha darajalarga
# xizmat qiladi. Modul quyidagi nomlarni e'lon qilishi kerak:
# SLUG, NAME, DARAJA, SANA, Y1, Y2_SRC, Y2_INTRO, Y2_POOL, Y2, O
# va ixtiyoriy STEM_FIX, OPT_FIX, CROPPED, PERM.
_CFG = None
if len(sys.argv) > 1:
    import importlib.util
    # Konfiguratsiya moduli ham `sys.stdout` ni o'z o'ramiga almashtiradi.
    # Bizning o'ramimizga HAVOLANI ushlab turmasak, u yig'ishtiriladi va
    # yopilishida ostidagi buferni ham yopadi — keyingi har qanday print
    # «I/O operation on closed file» bilan yiqiladi.
    _oz_stdout = sys.stdout
    _sp = importlib.util.spec_from_file_location("mockcfg", sys.argv[1])
    _CFG = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(_CFG)
    # Modul yasagan o'ramga ham havola saqlanadi — u yig'ishtirilsa,
    # yopilishida AYNI shu buferni yopib qo'yadi.
    _cfg_stdout = sys.stdout
    sys.stdout = _oz_stdout
    SLUG, NAME = _CFG.SLUG, _CFG.NAME
    DARAJA, SANA = _CFG.DARAJA, _CFG.SANA
OUTDIR = os.path.join(ROOT, "mocktestlar", "matematika", SLUG)

# slot -> savol id (Y-1)
Y1 = {
    1: 22368, 2: 20139, 3: 14755, 4: 9856, 5: 2954, 6: 4832, 7: 8686, 8: 3768,
    9: 4459, 10: 4043, 11: 12653, 12: 10925, 13: 12837, 14: 3504, 15: 7166,
    16: 6882, 17: 3719, 18: 3321, 19: 7482, 20: 5649, 21: 14901, 22: 19649,
    23: 10462, 24: 4503, 25: 15941, 26: 6964, 27: 8548, 28: 10917, 29: 6638,
    30: 10947, 31: 4531, 32: 16530,
}

# Ekspert tekshiruvidan keyingi matn tuzatishlari (slot -> yangi shart matni)
STEM_FIX = {
    1: "$n$ — natural son bo'lib, $n^{2}+2n$ soni juft son bo'lsa, quyidagi "
       "ifodalardan qaysi birining qiymati albatta juft son bo'ladi?",
    4: "Avtomobilning narxi $10000$ dollar edi. Narx ketma-ket ikki marta "
       "$15\\%$ ga oshirilgandan keyin avtomobilning narxi necha dollar "
       "bo'ladi?",
    27: "$ABC$ to'g'ri burchakli uchburchakda $C$ to'g'ri burchak, "
        "$AC=3$ va $CB=4$. Chizmadagi $x$ ni toping.",
    29: "Asosi kvadratdan iborat piramidaning bir **yon qirrasi** asos "
        "tekisligiga perpendikulyar. Agar shu yon qirra uzunligi va asosining "
        "tomoni uzunligi $a$ ga teng bo'lsa, piramidaning eng uzun qirrasi "
        "uzunligini toping.",
    # 2-aylanish tuzatishlari
    22: "Quyida keltirilgan nuqtalardan qaysi biri $f(x)=x^3-3x^2+2$ funksiya "
        "grafigiga **abssissasi $x_0=3$ bo'lgan nuqtada** o'tkazilgan urinma "
        "tenglamasiga tegishli?",
    32: "Ikkita o'yin zari tashlandi. Zarlarda tushgan sonlarning ikkalasi "
        "ham juft bo'lish ehtimolini toping.",
}

# Usul nomi savolga mos kelmagan hollar (metadata uchun ko'rsatiladigan nom)
MNAME_FIX = {
    6: "Umumiy asosga keltirib hisoblash",
}

# Qirqilgan chizmalar (manba skrinshoti o'rniga) — §7
CROPPED = {26, 27, 38, 39, 41, 45}

# Y-2 bloki — bitta jismdan uchta kattalik (manba savol: 6442)
Y2_SRC = 6442
Y2_INTRO = (
    "Muntazam uchburchakli prizma asosining tomoni $6$ ga, balandligi esa "
    "$3\\sqrt{3}$ ga teng."
)
Y2_POOL = [  # A..F
    "$9\\sqrt{3}$", "$18\\sqrt{3}$", "$54\\sqrt{3}$",
    "$63\\sqrt{3}$", "$72\\sqrt{3}$", "$96\\sqrt{3}$",
]
Y2 = {
    33: ("Prizma asosining yuzini toping.", "A"),
    34: ("Prizmaning yon sirtini toping.", "C"),
    35: ("Prizmaning to'la sirtini toping.", "E"),
}

# O bloki — (manba id, kirish matni yoki None, a-savol, a-javob, b-savol, b-javob)
O = {
    36: (15369, "Tenglamani yeching:  $\\sqrt{4-2\\sin^2x}=\\sin x+2$",
         "Tenglamaning $[0;\\,2\\pi]$ kesmadagi ildizlari sonini toping.", "$3$",
         "Tenglamaning umumiy yechimini toping.", "$x=\\pi n,\\ n\\in\\mathbb{Z}$"),
    37: (18364, "Kinoteatrda har bir qatordagi o'rindiqlar soni qatorlar "
         "sonidan $4$ taga ko'p. Jami o'rindiqlar soni $60$ ta va har bir "
         "qatordagi o'rindiqlar soni teng.",
         "Kinoteatrdagi qatorlar sonini toping.", "$6$",
         "Agar har bir qatorga yana $2$ tadan o'rindiq qo'shilsa, kinoteatrda "
         "jami nechta o'rindiq bo'ladi?", "$72$"),
    38: (13997, "Rasmda $y=f(x)$ funksiyaning grafigi tasvirlangan.",
         "$f(0)$ ning qiymatini toping.", "$1$",
         "Grafik qaysi funksiyaga tegishli?", "$y=2^{x}$"),
    39: (12025, "Chizmada $f(x)$ funksiya hosilasining grafigi tasvirlangan.",
         "$f'(x)=0$ bo'ladigan nuqtalar sonini toping.", "$2$",
         "$[-3;\\,3]$ kesmada $f(x)$ funksiyaning o'sish oralig'ini toping.",
         "$[-3;\\,-2]$ va $[2;\\,3]$"),
    40: (20182, "$y=\\left|4x^{2}-3\\right|$ funksiya berilgan.",
         "$4x^{2}-3=0$ tenglamaning ildizlarini toping.",
         "$x=\\pm\\dfrac{\\sqrt3}{2}$",
         "Funksiya nechta nuqtada hosilaga ega emasligini toping.", "$2$"),
    41: (20577, "Chizmada $AC=4$, $BC=2\\sqrt7$, $AD=4$, $BD=2$ va $D$ "
         "nuqta $AB$ kesmada yotadi.",
         "$AB$ kesmaning uzunligini toping.", "$6$",
         "$CD=x$ kesmaning uzunligini toping.", "$4$"),
    42: (4133, "Tomoni $8$ ga teng kvadratga aylana ichki chizilgan.",
         "Ichki chizilgan aylananing radiusini toping.", "$4$",
         "Kvadrat perimetrining aylana uzunligiga nisbatini toping.",
         "$\\dfrac{4}{\\pi}$"),
    43: (22435, "Radiusi $25$ cm bo'lgan sharning markazidan $15$ cm "
         "uzoqlikda kesim o'tkazilgan.",
         "Kesimda hosil bo'lgan doiraning radiusini (cm) toping.", "$20$",
         "Kesimda hosil bo'lgan doiraning yuzini (cm$^2$) toping.", "$400\\pi$"),
    44: (6477, "Uchburchakli to'g'ri prizma asosining tomonlari $3,\\ 4$ va "
         "$5$ ga, balandligi esa $6$ ga teng.",
         "Prizma asosining yuzini toping.", "$6$",
         "Prizmaning hajmini toping.", "$36$"),
    45: (14520, "Rasmdagi $ABCD$ to'g'ri to'rtburchakning tomonlari $8$ va "
         "$12$ ga, $EFGH$ to'g'ri to'rtburchak tomonlari esa $4$ va $6$ ga "
         "teng. $ABCD$ ichida tasodifiy nuqta olingan.",
         "$EFGH$ to'g'ri to'rtburchakning yuzini toping.", "$24$",
         "Tanlangan nuqtaning $EFGH$ ichida bo'lish ehtimolini toping.",
         "$\\dfrac14$"),
}

# ── Konfiguratsiya moduli berilgan bo'lsa, yuqoridagi MS-M-01
#    qiymatlari ustidan yoziladi ──
PERM = {}
if _CFG is not None:
    Y1 = _CFG.Y1
    Y2_SRC, Y2_INTRO = _CFG.Y2_SRC, _CFG.Y2_INTRO
    Y2_POOL, Y2 = _CFG.Y2_POOL, _CFG.Y2
    O = _CFG.O
    STEM_FIX = getattr(_CFG, 'STEM_FIX', {})
    CROPPED = getattr(_CFG, 'CROPPED', set())
    PERM = getattr(_CFG, 'PERM', {})
OPT_FIX = globals().get('OPT_FIX', {})
# Ochiq topshiriq yechimini ustidan yozish: {slot: "matn"}
SOL_FIX = getattr(_CFG, 'SOL_FIX', {}) if _CFG is not None else {}
if _CFG is not None:
    OPT_FIX = getattr(_CFG, 'OPT_FIX', {})


def perm_opts(o, slot):
    """Variantlarni PERM bo'yicha almashtiradi."""
    if slot in PERM:
        o = dict(o)
        a, b = PERM[slot]
        o[a], o[b] = o[b], o[a]
    return o


def perm_kalit(k, slot):
    """To'g'ri javob harfi PERM dan keyin.

    `.tex` quruvchisidagi PERM bilan AYNAN bir xil bo'lishi shart —
    aks holda variant fayli PDF javoblar jadvaliga zid chiqadi
    (MS-F-01 da aynan shu sodir bo'lgan edi: 4 ta kalit zid).
    """
    if slot in PERM:
        a, b = PERM[slot]
        if k == a:
            return b
        if k == b:
            return a
    return k


c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=1 ORDER BY slot_no")}


def q(qid):
    return c.execute(
        """SELECT q.*, m.name AS mname, m.cognitive_level AS mcog,
                  m.ball_official AS mball
           FROM question_bank_v2 q LEFT JOIN method_types m ON m.id=q.method_type_id
           WHERE q.id=?""", (qid,)).fetchone()


def stem_of(row, slot=None):
    """latex_body dan faqat savol matnini ajratadi (variantlar jadvali,
    tikz chizmasi va LaTeX bo'shliq buyruqlarisiz)."""
    if slot is not None and slot in STEM_FIX:
        return STEM_FIX[slot]
    lb = row["latex_body"]
    for marker in ("\\medskip", "\\begin{tabular}", "\nA)"):
        i = lb.find(marker)
        if i > 0:
            lb = lb[:i]
    # xom tikzpicture markdown da render qilinmaydi — olib tashlanadi
    lb = re.sub(r"\\begin\{center\}.*?\\end\{center\}", " ", lb, flags=re.S)
    lb = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", lb,
                flags=re.S)
    # `\par` va `\noindent` ro'yxatda yo'q edi — natijada markdown da
    # yolg'iz `\par` qatori chop etilardi (1 va 2-topshiriqlar).
    lb = re.sub(r"\\(quad|qquad|medskip|smallskip|bigskip|par|noindent)\b",
                " ", lb)
    lb = re.sub(r"[ \t]{2,}", " ", lb)
    lb = re.sub(r"\n[ \t]*\n[ \t]*\n+", "\n\n", lb)
    return to_md_math(lb).strip()


def to_md_math(t):
    """LaTeX \[..\] va \(..\) ni markdown $$..$$ / $..$ ga o'giradi."""
    t = re.sub(r"\\\[(.*?)\\\]",
               lambda m: "\n\n$$" + m.group(1).strip() + "$$\n\n",
               t, flags=re.S)
    t = re.sub(r"\\\((.*?)\\\)", lambda m: "$" + m.group(1).strip() + "$",
               t, flags=re.S)
    return t


def clean_sol(txt):
    """Yechim matnidagi nuqsonlar: o'zbekcha so'z matematik muhitga o'ralgan."""
    # Bazada `…0{,}9$$=0{,}072…` kabi yozuvlar bor: inline math
    # yopilib, darhol qaytadan ochiladi. Markdown buni BO'SH
    # display-math deb o'qiydi va formulani uzadi. Jumla
    # o'rtasidagi bunday `$$` ni olib tashlaymiz (haqiqiy
    # display-math bo'sh joy yoki qator boshida turadi).
    txt = re.sub(r"(?<=[^\s$])\$\$(?=[^\s$])", "", txt)
    if not txt:
        return "_(yechim bazada yo'q)_"
    txt = re.sub(r"\$(grafik|chizma|rasm|bunda|demak)\$", r"\1", txt)
    # \quad / \qquad matematik muhitdan TASHQARIDA bo'lsa render qilinmaydi.
    # Matnni $$...$$ va $...$ bo'laklariga ajratib, faqat matn qismini tozalaymiz.
    parts = re.split(r"(\$\$.*?\$\$|\$[^$]*\$)", txt, flags=re.S)
    for i in range(0, len(parts), 2):          # juft indekslar — matn qismlari
        parts[i] = re.sub(r"\\(qquad|quad)\b", " ", parts[i])
        # matematik muhitdan tashqaridagi \\ markdown da qator ko'chirmaydi
        parts[i] = re.sub(r"\\\\+", "\n\n", parts[i])
        parts[i] = re.sub(r"[ \t]{2,}", " ", parts[i])
    return to_md_math("".join(parts))


def img_md(row, slot):
    """Qirqilgan chizmani afzal ko'radi (manba skrinshotida A-D variantlari
    ko'rinib qoladi — ochiq topshiriqlarda javobni fosh qiladi)."""
    # `CROPPED` ro'yxatiga TAYANMAYDI — u savol almashtirilganda eskiradi.
    # Fayl diskda bo'lsa, o'sha ishlatiladi.
    for ext in ("jpg", "png"):
        p = os.path.join(OUTDIR, "rasm", f"{slot:02d}-chizma.{ext}")
        if os.path.exists(p):
            return f"rasm/{slot:02d}-chizma.{ext}"
    if row["figure_kind"] in (None, "none"):
        return None
    # MANBA SKRINSHOTIGA QAYTMAYDI (R2). Unda savol matni ham, A-D
    # variantlari ham ko'rinadi va ochiq topshiriqda javobni FOSH
    # qiladi — MS-M-02 ning 39, 41, 42, 43, 45-topshiriqlarida aynan
    # shunday bo'lgan edi. Rasm yo'q bo'lsa, quruvchi TO'XTAYDI.
    raise SystemExit(
        f"slot {slot}: chizma renderlanmagan (rasm/{slot:02d}-chizma.jpg).\n"
        f"Avval `render_fig_matematika.py` ni ishga tushiring.")


def manba(row):
    s = f"{row['source_pdf']}, {row['source_page']}-bet"
    if row["source_number"]:
        s += f", №{row['source_number']}"
    return s


os.makedirs(OUTDIR, exist_ok=True)
V, S, META = [], [], []
BALL_O_A, BALL_O_B = "1,5", "1,7"

hdr = f"""# {NAME}

**Fan:** Matematika (Milliy Sertifikat) · **Qiyinlik darajasi:** {DARAJA} ·
**Topshiriqlar:** 45 ta · **Vaqt:** 150 daqiqa · **Jami ball:** 100,0
**Versiya:** 1 · **Sana:** {SANA}

> Topshiriqlar rasmiy spetsifikatsiya (`Matematika-Milliy-test-tizimi-
> spetsifikatsiyasi`) va namunaviy variant (`matem-3`) tuzilmasiga muvofiq
> joylashtirilgan. 1–32 — Y-1, 33–35 — Y-2 (moslashtirish), 36–45 — O (ochiq).

---
"""
V.append(hdr)
S.append(f"# {NAME} — TO'LIQ YECHIMLAR\n\n**Fan:** Matematika · "
         f"**Daraja:** {DARAJA} · **Sana:** {SANA}\n\n---\n")

# ---------- Y-1 ----------
V.append("## I qism. Yopiq test topshiriqlari (Y-1) — 1–32\n")
S.append("## I qism. Y-1 (1–32)\n")
used_mt, used_q = [], []
for n in range(1, 33):
    row = q(Y1[n])
    sl = slots[n]
    ball = sl["ball"].replace(".", ",")
    o = json.loads(row["options_json"])
    for _k, _v in OPT_FIX.get(n, {}).items():
        o[_k] = _v
    # PERM variantlar RO'YXATIGA ham qo'llanishi SHART. Faqat kalit
    # harfini almashtirish kalitni boshqa javobga ishora qildiradi:
    # `.tex` da «29) B = 2√3», `.md` da esa «29) B = √3».
    # `kalit_mosligi.py` buni ko'rmaydi — u faqat harflarni solishtiradi.
    o = perm_opts(o, n)
    V.append(f"\n**{n}.** `[{ball} ball]`\n")
    V.append(stem_of(row, n) + "\n")
    im = img_md(row, n)
    if im:
        V.append(f"\n![{n}-savol chizmasi]({im})\n")
    for k in "ABCD":
        V.append(f"- {k}) {o[k]}")
    V.append("")
    kal = perm_kalit(row["answer_key"], n)
    S.append(f"\n### {n}. ({ball} ball) — javob: **{kal}) "
             f"{o[kal]}**\n")
    S.append(f"*Usul:* {MNAME_FIX.get(n, row['mname'])}\n")
    # Y-1 uchun ham SOL_FIX: bazadagi ba'zi izohlar xom ASCII bilan
    # yozilgan (17-topshiriq: «ozaro», «boyicha», «=>», «!=»).
    S.append((SOL_FIX.get(n) or clean_sol(row["answer_explanation"])) + "\n")
    META.append((n, sl["section"], "Y-1", ball,
                 row["mcog"] or sl["cognitive_level"],
                 row["difficulty_level"], kal, row["id"],
                 row["method_type_id"], manba(row)))
    used_mt.append(row["method_type_id"])
    used_q.append(row["id"])

# ---------- Y-2 ----------
src = q(Y2_SRC)
V.append("\n---\n\n## II qism. Moslashtirish topshiriqlari (Y-2) — 33–35\n")
V.append("\n**Topshiriqlar (33–35) va javob variant (A–F) larini o'zaro "
         "moslashtiring.**\n")
V.append(Y2_INTRO + "\n")
V.append("\n| Javob variantlari |")
V.append("|---|")
for i, val in enumerate(Y2_POOL):
    V.append(f"| {chr(65+i)}) {val} |")
V.append("")
S.append("\n---\n\n## II qism. Y-2 (33–35)\n")
S.append(f"\n**Umumiy shart.** {Y2_INTRO}\n")
# Y-2 blokining CHIQARILISHI mockka xos. Konfiguratsiya moduli uni
# bersa — o'shani ishlatamiz; aks holda quyidagi MS-M-01 matni.
# MS-M-02 da bu yerda MS-M-01 ning prizma hisobi chop etilib, butunlay
# BOSHQA masalaning yechimi ko'rsatilgan edi (teng tomonli uchburchak
# asosli prizma, S_to'la=72√3) — hozirgi masala esa oltiburchakli
# piramida, javoblari r=3, h=9, m=3√3.
_y2sol = getattr(_CFG, "Y2_SOLUTION", None) if _CFG is not None else None
if _y2sol:
    S.append(_y2sol + "\n")
else:
    S.append("Asos — tomoni $6$ bo'lgan muntazam (teng tomonli) uchburchak.\n")
    S.append("$$S_{\\text{asos}}=\\frac{\\sqrt3}{4}a^{2}"
             "=\\frac{\\sqrt3}{4}\\cdot 36=9\\sqrt3.$$\n")
    S.append("$$P_{\\text{asos}}=3\\cdot 6=18,\\qquad "
             "S_{\\text{yon}}=P\\cdot h=18\\cdot 3\\sqrt3=54\\sqrt3.$$\n")
    S.append("$$S_{\\text{to'la}}=2S_{\\text{asos}}+S_{\\text{yon}}"
             "=18\\sqrt3+54\\sqrt3=72\\sqrt3.$$\n")
for n in (33, 34, 35):
    text, key = Y2[n]
    V.append(f"\n**{n}.** `[2,2 ball]`\n")
    V.append(f"**{text}**\n")
    S.append(f"\n### {n}. (2,2 ball) — javob: **{key}) "
             f"{Y2_POOL[ord(key)-65]}**\n\n{text}\n")
    META.append((n, slots[n]["section"], "Y-2", "2,2",
                 src["mcog"] or "yuqori", src["difficulty_level"], key,
                 src["id"], src["method_type_id"], manba(src)))
used_mt.append(src["method_type_id"])
used_q.append(src["id"])

# ---------- O ----------
V.append("\n---\n\n## III qism. Ochiq test topshiriqlari (O) — 36–45\n")
S.append("\n---\n\n## III qism. O (36–45)\n")
for n in range(36, 46):
    qid, intro, qa, aa, qb, ab = O[n]
    row = q(qid)
    sl = slots[n]
    V.append(f"\n**{n}.** {intro or stem_of(row, n)}\n")
    im = img_md(row, n)
    if im:
        V.append(f"\n![{n}-savol chizmasi]({im})\n")
    V.append(f"\n`[{BALL_O_A} ball]`\n")
    V.append(f"**a)** {qa}\n")
    V.append("*Javob:* a) ______________________\n")
    V.append(f"\n`[{BALL_O_B} ball]`\n")
    V.append(f"**b)** {qb}\n")
    V.append("*Javob:* b) ______________________\n")
    V.append("\n**Diqqat!** Javoblaringizni javoblar varaqasiga ko'chirib "
             "yozing.\n")
    S.append(f"\n### {n}. (1,5 + 1,7 = 3,2 ball)\n")
    S.append(f"*Usul:* {row['mname']}\n")
    S.append(f"**a)** {qa} → **{aa}**\n")
    S.append(f"**b)** {qb} → **{ab}**\n")
    S.append("**Yechim:**\n")
    # Ochiq topshiriq qayta yozilgan bo'lsa, bazadagi izoh ESKI savolga
    # tegishli bo'lib qoladi (40-topshiriqda «Grafikdan f(0)=6» deyilgan,
    # holbuki endi grafik yo'q — shart uch va bir nuqta bilan berilgan).
    S.append((SOL_FIX.get(n) or clean_sol(row["answer_explanation"])) + "\n")
    META.append((n, sl["section"], "O", "1,5+1,7", "quyi/yuqori",
                 row["difficulty_level"], f"a) {aa}; b) {ab}", row["id"],
                 row["method_type_id"], manba(row)))
    used_mt.append(row["method_type_id"])
    used_q.append(row["id"])

# ---------- METADATA ----------
V.append("\n---\n\n## Metadata (to'liq)\n")
V.append("| № | Bo'lim | Tur | Ball | Kognitiv | Qiyinlik | Kalit | Savol ID | "
         "Usul ID | Manba |")
V.append("|---|---|---|---|---|---|---|---|---|---|")
for m in META:
    V.append("| " + " | ".join(str(x) if x is not None else "—" for x in m) + " |")

# ---------- INVARIANT ----------
tot = sum(1.3 if m[3] == "1,3" else 2.2 if m[3] == "2,2" else 3.2 for m in META)
n13 = sum(1 for m in META if m[3] == "1,3")
n22 = sum(1 for m in META if m[3] == "2,2" and m[2] == "Y-1")
dup_q = len(used_q) - len(set(used_q))
dup_mt = len(used_mt) - len(set(used_mt))
V.append(f"\n**Nazorat:** jami ball **{tot:.1f}** · 1,3-ballik **{n13}** · "
         f"Y-1 2,2-ballik **{n22}** · takroriy savol **{dup_q}** · "
         f"takroriy usul **{dup_mt}**\n")

open(os.path.join(OUTDIR, f"{SLUG}-variant.md"), "w", encoding="utf-8").write(
    "\n".join(V))
open(os.path.join(OUTDIR, f"{SLUG}-yechim.md"), "w", encoding="utf-8").write(
    "\n".join(S))

print("=" * 60)
print("STRUKTURA DARVOZASI")
print(f"  topshiriqlar : {len(META)}   (kerak 45)")
print(f"  jami ball    : {tot:.1f}     (kerak 100.0)")
print(f"  1,3 ball     : {n13}         (kerak 10)")
print(f"  Y-1 2,2 ball : {n22}         (kerak 22)")
print(f"  Y-1/Y-2/O    : {sum(1 for m in META if m[2]=='Y-1')}/"
      f"{sum(1 for m in META if m[2]=='Y-2')}/"
      f"{sum(1 for m in META if m[2]=='O')}  (kerak 32/3/10)")
print(f"  takroriy savol: {dup_q}      (kerak 0)")
print(f"  takroriy usul : {dup_mt}     (kerak 0)")
if dup_mt:
    from collections import Counter
    print("   ->", [k for k, v in Counter(used_mt).items() if v > 1])
print("=" * 60)
print("fayllar:", OUTDIR)
