# -*- coding: utf-8 -*-
"""docs/mocktest/Mocktest-fizika.md §12 — fizika mock testining variant va yechim fayllari.

Matematikadan farqlar:
  - `\\shakl{...}` makrosi tozalanadi (fizikaga xos, ichma-ich qavsli)
  - O topshiriqlari BAZADAN olinadi: latex_body da a)/b) bandlari bor,
    answer_key `a) X; b) Y` ko'rinishida
  - `method_type_id` yo'q -> takrorlanish `subtopic_id` bilan tekshiriladi
"""
import sqlite3, json, os, io, sys, re

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"d:\soxb\testyangiloyiha"
DB = os.path.join(ROOT, "data", "ai_ustoz.db")
SLUG = "ms-f-01-tayanch"
NAME = "MS-F-01 «Tayanch»"
DARAJA = "sodda"
SANA = "2026-08-26"

# slot -> savol id.  select_fizika.py tanlovidan (cands[0]).
Y1 = {}
Y2_SRC = None
O = {}
# Konfiguratsiya yo'lini argv dan olish mumkin — shunda bitta generator
# barcha darajalarga (sodda / o'rta / murakkab) xizmat qiladi.
_cfg = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "config_fizika.json")

if _cfg.endswith(".py"):
    # Konfiguratsiyani TO'G'RIDAN-TO'G'RI moduldan o'qiymiz.
    #
    # Ilgari `build_mock_f02.py` dan JSON «surat» olinardi va shu JSON
    # markdown quruvchisiga berilardi. Modul o'zgarganda suratni QAYTA
    # olish esdan chiqsa, `.tex` yangi matnni, `-variant.md` esa ESKI
    # matnni chop etardi — 26, 23, 28-topshiriqlarda aynan shu bo'ldi
    # ("tuzatildi" deb e'lon qilingan nuqson md da saqlanib qolgan).
    # Endi ikkala quruvchi ham BIR manbadan o'qiydi.
    import importlib.util
    _oz = sys.stdout
    _sp = importlib.util.spec_from_file_location("fzcfg", _cfg)
    _m = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(_m)
    _m_out = sys.stdout          # modul yasagan o'ramga havola (GC uni yopmasin)
    sys.stdout = _oz
    _oid = (lambda v: v if isinstance(v, int) else v[0])
    _c = {
        "SLUG": _m.SLUG, "NAME": _m.NAME, "DARAJA": _m.DARAJA,
        "SANA": getattr(_m, "SANA", "2026-08-27"),
        "Y1": {str(k): v for k, v in _m.Y1.items()},
        "O": {str(k): _oid(v) for k, v in _m.O.items()},
        "Y2_SRC": _m.Y2_SRC, "Y2_INTRO": _m.Y2_INTRO,
        "Y2_POOL": list(_m.Y2_POOL),
        "Y2": {str(k): list(v) for k, v in _m.Y2.items()},
        "STEM_FIX": {str(k): v for k, v in getattr(_m, "STEM_FIX", {}).items()},
        "OPT_FIX": {str(k): v for k, v in getattr(_m, "OPT_FIX", {}).items()},
        "OPEN_FIX": {str(k): v for k, v in getattr(_m, "OPEN_FIX", {}).items()},
        "SOL_FIX": {str(k): v for k, v in getattr(_m, "SOL_FIX", {}).items()},
        "MAVZU_FIX": {str(k): v for k, v in getattr(_m, "MAVZU_FIX", {}).items()},
        "CROPPED": sorted(getattr(_m, "CROPPED", set())),
        "PERM": {str(k): list(v) for k, v in getattr(_m, "PERM", {}).items()},
        "Y2_SOLUTION": getattr(_m, "Y2_SOLUTION", ""),
    }
elif os.path.exists(_cfg):
    _c = json.load(open(_cfg, encoding="utf-8"))
else:
    _c = None
if _c is not None:
    SLUG = _c.get("SLUG", SLUG)
    NAME = _c.get("NAME", NAME)
    DARAJA = _c.get("DARAJA", DARAJA)
    SANA = _c.get("SANA", SANA)
    Y1 = {int(k): v for k, v in _c["Y1"].items()}
    Y2 = {int(k): tuple(v) for k, v in _c["Y2"].items()}
    Y2_SRC = _c["Y2_SRC"]
    Y2_INTRO = _c["Y2_INTRO"]
    Y2_POOL = _c["Y2_POOL"]
    O = {int(k): v for k, v in _c["O"].items()}
    STEM_FIX = {int(k): v for k, v in _c.get("STEM_FIX", {}).items()}
    # variant matnini tuzatish: {slot: {"A": "...", ...}}
    OPT_FIX = {int(k): v for k, v in _c.get("OPT_FIX", {}).items()}
    # ochiq topshiriqni to'liq qayta yozish:
    #   {slot: [kirish, a-savol, b-savol, a-javob, b-javob]}
    OPEN_FIX = {int(k): v for k, v in _c.get("OPEN_FIX", {}).items()}
    # yechim matnini ustidan yozish: {slot: "..."}
    SOL_FIX = {int(k): v for k, v in _c.get("SOL_FIX", {}).items()}
    # chiqishda ko'rsatiladigan mavzu nomi (bazadagi subtopik nomi
    # savolga mos kelmagan hollar uchun)
    MAVZU_FIX = {int(k): v for k, v in _c.get("MAVZU_FIX", {}).items()}
    CROPPED = set(_c.get("CROPPED", []))
    # Javob taqsimotini muvozanatlash: {slot: [harf_a, harf_b]}.
    # `.tex` quruvchisi bilan AYNAN bir xil bo'lishi shart, aks holda
    # variant faylining kaliti PDF javoblar jadvaliga zid chiqadi.
    PERM = {int(k): tuple(v) for k, v in _c.get("PERM", {}).items()}
else:
    raise SystemExit(f"konfiguratsiya topilmadi: {_cfg}")

OUTDIR = os.path.join(ROOT, "mocktestlar", "fizika", SLUG)

c = sqlite3.connect(DB)
c.row_factory = sqlite3.Row
slots = {r["slot_no"]: r for r in c.execute(
    "SELECT * FROM exam_slots WHERE subject_id=4 ORDER BY slot_no")}


def q(qid):
    return c.execute("""SELECT q.*, t.name_uz_lat AS topic, st.name AS subtopic
                        FROM question_bank_v2 q
                        LEFT JOIN topics t ON t.id=q.topic_id
                        LEFT JOIN subtopics st ON st.id=q.subtopic_id
                        WHERE q.id=?""", (qid,)).fetchone()


def strip_macro(t, name):
    """\\name{...} ni ichma-ich qavslarni hisobga olib olib tashlaydi."""
    out, i = [], 0
    tag = "\\" + name + "{"
    while True:
        j = t.find(tag, i)
        if j < 0:
            out.append(t[i:])
            break
        out.append(t[i:j])
        k = j + len(tag)
        depth = 1
        while k < len(t) and depth:
            if t[k] == "{":
                depth += 1
            elif t[k] == "}":
                depth -= 1
            k += 1
        i = k
    return "".join(out)


# Bazadagi izohlarda qurilish paytidagi ichki eslatmalar bor
# («Manba kaliti D — mos», «MANBA ESLATMASI: …», «ESLATMA: rasm TikZ da
# hali yo'q»). Ular o'quvchiga mo'ljallanmagan va shart tuzatilgach
# eskirib qoladi — 39-topshiriqda «manba xatosi: zichlik kamaydi»
# izohi shart «ortdi» ga tuzatilgandan keyin ham qolib ketgan edi.
# Qurilish paytidagi ichki eslatmalarni olib tashlaydi. Ular ikki
# ko'rinishda uchraydi:
#   1) qavs ichida — «(DIQQAT: manba matnida … manba xatosi)»
#   2) jumla boshida — «MANBA ESLATMASI: …», «Manba kaliti D — mos»
# Qavsli shakl AVVAL olinadi, aks holda jumla naqshi qavsni o'rtasidan
# kesib, tugallanmagan qator qoldiradi («Javob a) 9√2 —»).
_QAVS = re.compile(r"\s*\((?:DIQQAT|MANBA|ESLATMA|IZOH|PDF\s+da|Kalit)[^()]*\)", re.I)
# DIQQAT: `\b` ni butun alternatsiyadan keyin qo'yish XATO edi —
# «Kalit:» dan keyin bo'sh joy keladi va ikkalasi ham so'z belgisi
# emas, ya'ni so'z chegarasi YO'Q, naqsh esa mos kelmaydi.
# Shuning uchun `\b` faqat harf bilan tugaydigan variantlarga tegishli.
_JUMLA = re.compile(
    r"\s*(?:\b(?:MANBA\s+ESLATMASI|Manba\s+kalit\w*"
    r"|ESLATMA|DIQQAT|IZOH)\b|Kalit\s*:)[^.!?]*[.!?]?", re.I)


def _izoh_tozala(t):
    t = _QAVS.sub("", t)
    t = _JUMLA.sub("", t)
    # tozalashdan keyin osilib qolgan tinish belgilari
    t = re.sub(r"[ \t]*[\u2014\u2013-]+[ \t]*$", "", t,
               flags=re.M)          # har qator oxirida
    t = re.sub(r"\n[ \t]*[\u2014\u2013-][ \t]*\n", "\n\n", t)
    t = re.sub(r"[ \t]{2,}", " ", t)
    return t


def sol_harf(t, slot):
    """Yechim tanasidagi javob harfini PERM ga moslaydi.

    Faqat javobga ishora qiluvchi TOR kontekstlarda almashtiriladi:
    yolg'iz turgan «A» fizikada amper birligi ham, nuqta belgisi ham
    bo'lishi mumkin — ularga tegib bo'lmaydi.
    """
    t = _izoh_tozala(t)
    if slot not in PERM:
        return t.strip()
    a, b = PERM[slot]

    def swap(m):
        h = m.group(1)
        return m.group(0).replace(h, b if h == a else a, 1)

    # Naqshlar TOR bo'lishi shart: 22-topshiriqning yechimidagi
    # «diagonal K -> C» zanjir TUGUNI kengroq naqshga tushib qolardi.
    for pat in (r"[Jj]avob:?\s*([A-D])\b",
                r"[Jj]avob:?[^.]{0,60}?\(([A-D])\)",
                r"[Jj]avob:?[^.]{0,60}?->\s*([A-D])\b",
                r"[Kk]alit(?:i)?(?:\s+ham)?\s*([A-D])\b"):
        t = re.sub(pat, swap, t)
    return t.strip()


def sol_of(row, slot):
    """Yechim matni; SOL_FIX bo'lsa ustidan yoziladi.

    SOL_FIX kerak bo'ladigan hol: OPEN_FIX savolni almashtirgan, lekin
    bazadagi `answer_explanation` hali ham ESKI savolniki.
    """
    if slot in SOL_FIX:
        return SOL_FIX[slot]
    # Yechim matni ham shart va variantlar bilan BIR XIL terilsin —
    # aks holda yechimda `\upsilon`, shartda esa `v` chiqadi.
    t = tipografiya(sol_harf(clean(row["answer_explanation"]) or "", slot))
    return t or "_(yechim bazada yo'q)_"


def clean(t):
    if not t:
        return ""
    t = strip_macro(t, "shakl")
    # Bazada ba'zi izohlarda HAQIQIY `\n` belgilar ketma-ketligi bor
    # (ikkita belgi, qator uzilishi emas) — markdown da ham, LaTeX da ham
    # buzuq chiqadi.
    #
    # DIQQAT: sodda `replace("\\n", "\n")` `\noindent` ni ham parchalaydi va
    # matnda yetim `oindent` qoldiradi (bu 15 ta savolga tarqalib, PDF ga ham
    # chop etilgan edi). Shuning uchun avval haqiqiy LaTeX buyruqlari
    # himoyalanadi.
    NCMD = ("noindent|newline|newpage|nonumber|newcommand|nolimits|nabla|"
            "natural|negthinspace|neq|not|nu|ne")
    SENTINEL = "\x00"
    t = re.sub(r"\\(" + NCMD + r")\b",
               lambda m: SENTINEL + m.group(1) + SENTINEL, t)
    t = t.replace("\\n", "\n")
    t = re.sub(SENTINEL + r"(\w+)" + SENTINEL, r"\\\1", t)
    t = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", t, flags=re.S)
    t = re.sub(r"\\begin\{center\}.*?\\end\{center\}", " ", t, flags=re.S)
    t = re.sub(r"\\par\b|\\medskip\b|\\noindent\b", " ", t)
    t = re.sub(r"\\(quad|qquad)\b", " ", t)
    t = re.sub(r"\s{2,}", " ", t)
    return t.strip()


def tipografiya(t):
    """Butun mock bo'ylab bir xil terish (ekspert topgan nomuvofiqliklar)."""
    # egri apostroflar -> tik (matn bo'ylab aralashib ketgan edi)
    t = t.replace("’", "'").replace("‘", "'")
    t = t.replace("„", "'").replace("‟", "'").replace("‛", "'")
    # Bazada ba'zi so'zlar kirill harflari bilan aralashib
    # ketgan («bo'lib turганда»). Ular lotinga o'giriladi.
    for _a, _b in (("г", "g"), ("а", "a"), ("н", "n"),
                   ("д", "d"), ("о", "o"), ("е", "e"),
                   ("р", "r"), ("с", "s"), ("т", "t"),
                   ("и", "i"), ("к", "k"), ("м", "m"),
                   ("п", "p"), ("у", "u"), ("х", "x"),
                   ("б", "b"), ("в", "v"), ("л", "l")):
        t = t.replace(_a, _b)
    # Tezlik belgisi butun hujjatda bir xil bo'lsin: `.tex` quruvchisi
    # uni `v` ga keltiradi, bu yerda ham shunday bo'lmasa variant va
    # yechim fayllari PDF dan farq qiladi.
    t = t.replace("\\upsilon", "v").replace("\\vartheta", "v")
    t = t.replace("υ", "v").replace("ϑ", "v")
    # Tezlik birligi: bazada kirillcha «с» bilan ham, lotincha «c»
    # bilan ham yozilgan. `.tex` quruvchisining `uz()` sida bu bor edi,
    # bu yerda esa yo'q — natijada PDF «m/s», variant fayli «m/c»
    # ko'rsatardi (28-topshiriq).
    t = t.replace("m/с", "m/s")
    t = re.sub(r"\bm/c\b", "m/s", t)
    # `$m^{2}$` -> `m$^{2}$`: birlik harfi kursiv o'zgaruvchi bo'lib qolmasin
    t = re.sub(r"\$([a-zA-Z]{1,3})\^\{(\d)\}\$", r"\1$^{\2}$", t)
    return t


def stem_mcq(row, slot):
    if slot in STEM_FIX:
        return tipografiya(STEM_FIX[slot])
    t = row["latex_body"]
    i = t.find("\\begin{tabular}")
    if i > 0:
        t = t[:i]
    return tipografiya(clean(t))


def opts_of(row, slot):
    """Variantlar; OPT_FIX bo'lsa ustidan yoziladi. PERM qo'LLANMAYDI."""
    o = json.loads(row["options_json"])
    for k, v in OPT_FIX.get(slot, {}).items():
        o[k] = v
    # Variantlar ham shart matni bilan bir xil terilsin (tezlik belgisi,
    # apostrof) — aks holda `.md` PDF dan farq qiladi.
    o = {k: tipografiya(str(v)) for k, v in o.items()}
    return o


def opts_perm(row, slot):
    """Variantlar PERM dan KEYIN — faqat markdown chiqishi uchun.

    DIQQAT: `opts_of` ning O'ZI PERM ni qo'llamasligi SHART. `.tex`
    quruvchisi uni chaqirib, so'ng o'zining `perm_apply` sini yuritadi;
    ikkalasi ham almashtirsa, variantlar joyiga QAYTIB keladi, kalit
    esa bir marta almashgan bo'lib qoladi — PDF noto'g'ri javobga
    ishora qiladi.
    """
    o = opts_of(row, slot)
    if slot in PERM:
        a, b = PERM[slot]
        o = dict(o)
        o[a], o[b] = o[b], o[a]
    return o


def kalit_of(row, slot):
    """To'g'ri javob harfi PERM dan KEYIN.

    Bu `.tex` quruvchisi bilan bir xil bo'lishi SHART — aks holda
    variant faylining kaliti PDF ning javoblar jadvaliga zid chiqadi.
    """
    k = row["answer_key"]
    if slot in PERM:
        a, b = PERM[slot]
        if k == a:
            k = b
        elif k == b:
            k = a
    return k


def split_open(row, slot):
    """latex_body dan (kirish, a-savol, b-savol); answer_key dan (a-javob, b-javob).

    OPEN_FIX bo'lsa — butunlay qo'lda yozilgan variant ishlatiladi (ekspert
    tuzatishlari: birlik so'rash, doimiylarni berish, b) ni a) dan qiyinroq
    qilish).
    """
    if slot in OPEN_FIX:
        return tuple(OPEN_FIX[slot])
    t = clean(row["latex_body"])
    t = re.sub(r"Javob\s*[ab]\)\s*", " ", t)  # bo'sh joy egallovchilarni olib tashlash
    m = re.search(r"\ba\)", t)
    n = re.search(r"\bb\)", t)
    if not m or not n or n.start() <= m.start():
        return None
    intro = t[:m.start()].strip()
    qa = t[m.end():n.start()].strip()
    qb = t[n.end():].strip()
    key = row["answer_key"] or ""
    ka = re.sub(r"^\s*a\)\s*", "", key.split(";")[0]).strip()
    kb = re.sub(r"^\s*b\)\s*", "", key.split(";")[1]).strip() if ";" in key else ""
    return intro, qa.rstrip("?. ") + "?", qb.rstrip("?. ") + "?", ka, kb


def mavzu_of(row, slot):
    """Chiqishda ko'rsatiladigan mavzu nomi.

    Bazadagi subtopik nomi savolga mos kelmagan hollar bor (masalan vektor
    qo'shish masalasi «Kuchlanish va kuchlanganlik bog'lanishi» deb
    yorliqlangan) — MAVZU_FIX ular ustidan yozadi.
    """
    if slot in MAVZU_FIX:
        return MAVZU_FIX[slot]
    return f"{row['topic']} / {row['subtopic']}"


def img(slot):
    """Chizma `\\shakl` manbasidan qayta renderlangan (render_fig_fizika.py).

    DIQQAT: `CROPPED` ro'yxatiga TAYANMAYDI — u savol almashtirilganda
    eskirib qoladi. Fayl diskda bo'lsa, havola beriladi. MS-F-02 da
    `CROPPED` bo'sh qolgani uchun `-variant.md` da 22 chizmaning
    birortasi chiqmagan va 17 ta topshiriqni yechib bo'lmasdi.
    """
    for ext in ("jpg", "png"):
        if os.path.exists(os.path.join(OUTDIR, "rasm", f"{slot:02d}-chizma.{ext}")):
            return f"rasm/{slot:02d}-chizma.{ext}"
    return None


os.makedirs(OUTDIR, exist_ok=True)
V, S, META = [], [], []

V.append(f"""# {NAME}

**Fan:** Fizika (Milliy Sertifikat) · **Qiyinlik darajasi:** {DARAJA} ·
**Topshiriqlar:** 45 ta · **Vaqt:** 150 daqiqa · **Jami ball:** 100,0
**Versiya:** 1 · **Sana:** {SANA}

> Tuzilma `docs/mocktest/Mocktest-fizika.md` §3 ga muvofiq. 1–32 — Y-1, 33–35 — Y-2
> (moslashtirish), 36–45 — O (ochiq).
> **Diqqat:** fizika uchun rasmiy spetsifikatsiya hujjati mavjud emas —
> struktura 11 ta amaldagi mockdan chiqarilgan (`docs/mocktest/Mocktest-fizika.md` §0).

---
""")
S.append(f"# {NAME} — TO'LIQ YECHIMLAR\n\n**Fan:** Fizika · "
         f"**Daraja:** {DARAJA} · **Sana:** {SANA}\n\n---\n")

used_ids, used_sub = [], []

# ── Y-1 ──
V.append("## I qism. Yopiq test topshiriqlari (Y-1) — 1–32\n")
S.append("## I qism. Y-1 (1–32)\n")
for n in range(1, 33):
    row = q(Y1[n])
    sl = slots[n]
    ball = sl["ball"].replace(".", ",")
    o = opts_perm(row, n)
    V.append(f"\n**{n}.** `[{ball} ball]`\n")
    V.append(stem_mcq(row, n) + "\n")
    im = img(n)
    if im:
        V.append(f"\n![{n}-savol chizmasi]({im})\n")
    for k in "ABCD":
        V.append(f"- {k}) {o[k]}")
    V.append("")
    kal = kalit_of(row, n)
    S.append(f"\n### {n}. ({ball} ball) — javob: **{kal}) "
             f"{o[kal]}**\n")
    S.append("*Mavzu:* " + mavzu_of(row, n) + "\n")
    S.append(sol_of(row, n))
    META.append((n, sl["section"], "Y-1", ball, sl["cognitive_level"],
                 row["difficulty_level"], kal, row["id"],
                 row["subtopic_id"],
                 f"{os.path.basename(row['source_pdf'] or '')}, "
                 f"{row['source_page']}-bet"))
    used_ids.append(row["id"])
    used_sub.append(row["subtopic_id"])

# ── Y-2 ──
src = q(Y2_SRC)
V.append("\n---\n\n## II qism. Moslashtirish topshiriqlari (Y-2) — 33–35\n")
V.append("\n**Topshiriqlar (33–35) va javob variant (A–F) larini o'zaro "
         "moslashtiring.**\n")
V.append(Y2_INTRO + "\n")
V.append("\n| Javob variantlari |")
V.append("|---|")
for i, v in enumerate(Y2_POOL):
    V.append(f"| {chr(65+i)}) {v} |")
V.append("")
S.append("\n---\n\n## II qism. Y-2 (33–35)\n")
S.append(f"\n**Umumiy shart.** {Y2_INTRO}\n")
S.append(_c["Y2_SOLUTION"])
for n in (33, 34, 35):
    text, key = Y2[n]
    V.append(f"\n**{n}.** `[2,2 ball]`\n")
    V.append(f"**{text}**\n")
    S.append(f"\n### {n}. (2,2 ball) — javob: **{key}) "
             f"{Y2_POOL[ord(key)-65]}**\n\n{text}\n")
    META.append((n, slots[n]["section"], "Y-2", "2,2", "yuqori",
                 src["difficulty_level"], key, src["id"], src["subtopic_id"],
                 f"{os.path.basename(src['source_pdf'] or '')}, "
                 f"{src['source_page']}-bet"))
used_ids.append(src["id"])
# XATO TUZATILDI: Y-2 manba savolining subtopigi ham hisobga olinishi shart —
# aks holda «takroriy subtopik 0» darvozasi yolg'on PASS beradi (ekspert topdi:
# 4 va 34 ikkalasi ham subtopik 271, garmonik tebranish chastotasi).
used_sub.append(src["subtopic_id"])

# ── O ──
V.append("\n---\n\n## III qism. Ochiq test topshiriqlari (O) — 36–45\n")
S.append("\n---\n\n## III qism. O (36–45)\n")
for n in range(36, 46):
    row = q(O[n])
    sl = slots[n]
    parsed = split_open(row, n)
    if not parsed:
        raise SystemExit(f"slot {n}: ochiq savol a)/b) ga ajratilmadi (id={O[n]})")
    intro, qa, qb, ka, kb = parsed
    V.append(f"\n**{n}.** {intro}\n")
    im = img(n)
    if im:
        V.append(f"\n![{n}-savol chizmasi]({im})\n")
    V.append("\n`[1,5 ball]`\n")
    V.append(f"**a)** {qa}\n")
    V.append("*Javob:* a) ______________________\n")
    V.append("\n`[1,7 ball]`\n")
    V.append(f"**b)** {qb}\n")
    V.append("*Javob:* b) ______________________\n")
    V.append("\n**Diqqat!** Javoblaringizni javoblar varaqasiga ko'chirib "
             "yozing.\n")
    S.append(f"\n### {n}. (1,5 + 1,7 = 3,2 ball)\n")
    S.append("*Mavzu:* " + mavzu_of(row, n) + "\n")
    S.append(f"**a)** {qa} → **{ka}**\n")
    S.append(f"**b)** {qb} → **{kb}**\n")
    S.append("**Yechim:**\n")
    S.append(sol_of(row, n))
    META.append((n, sl["section"], "O", "1,5+1,7", "quyi/yuqori",
                 row["difficulty_level"], f"a) {ka}; b) {kb}", row["id"],
                 row["subtopic_id"],
                 f"{os.path.basename(row['source_pdf'] or '')}, "
                 f"{row['source_page']}-bet"))
    used_ids.append(row["id"])
    used_sub.append(row["subtopic_id"])

# ── Metadata ──
V.append("\n---\n\n## Metadata (to'liq)\n")
V.append("| № | Bo'lim | Tur | Ball | Kognitiv | Qiyinlik | Kalit | Savol ID | "
         "Subtopik ID | Manba |")
V.append("|---|---|---|---|---|---|---|---|---|---|")
for m in META:
    V.append("| " + " | ".join(str(x) if x is not None else "—" for x in m) + " |")

# ── DARVOZA: javob satri va yechim tanasi mos keladimi ───────────
# Ekspert topgan «ko'rlik nuqtasi»: OPEN_FIX savolni almashtirganda javob
# satri yangilanadi, lekin yechim tanasi bazadagi ESKI izohdan olinadi.
# Render xatosi bermaydi, ko'z bilan ham sezilmaydi — shuning uchun
# dasturiy darvoza kerak: har bir javobning SONI yechim matnida uchrasin.
SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")


def sonlar(t):
    """Matndagi sonlar to'plami.

    Unicode yuqori indekslar (`5·10¹³`) oddiy shaklga keltiriladi — aks holda
    ular LaTeX yozuvi (`$5\\cdot10^{13}$`) bilan mos kelmay, darvoza SOXTA
    IJOBIY beradi (ekspert 18-savolda shuni topdi).
    """
    t = (t or "").replace("{,}", ",").translate(SUPER)
    return set(re.findall(r"\d+(?:[.,]\d+)?", t))


nomos = []
# O topshiriqlari (36-45)
for n in range(36, 46):
    row = q(O[n])
    _, _, _, ka, kb = split_open(row, n)
    sol = sol_of(row, n)
    ssol = sonlar(sol)
    for band, kal in (("a", ka), ("b", kb)):
        skal = sonlar(kal)
        # javobda son bo'lsa, u yechimda ham uchrashi kerak
        if skal and not (skal & ssol):
            nomos.append((n, band, kal, sorted(skal)[:3]))
# Y-1 (1-32) — ekspert ko'rsatdi: darvoza faqat O ni qamragani uchun
# 3-savolning yechimi rad/s ga o'tkazilmagani e'tibordan chetda qolgan edi.
for n in range(1, 33):
    row = q(Y1[n])
    kal = str(opts_perm(row, n)[kalit_of(row, n)])
    skal = sonlar(kal)
    if not skal:
        continue                       # javob matnli (masalan «tekis») — o'tkazamiz
    if not (skal & sonlar(sol_of(row, n))):
        nomos.append((n, "", kal, sorted(skal)[:3]))

tot = sum(1.3 if m[3] == "1,3" else 2.2 if m[3] == "2,2" else 3.2 for m in META)
n13 = sum(1 for m in META if m[3] == "1,3")
n22 = sum(1 for m in META if m[3] == "2,2" and m[2] == "Y-1")
dupq = len(used_ids) - len(set(used_ids))
subs = [s for s in used_sub if s]
dups = len(subs) - len(set(subs))
V.append(f"\n**Nazorat:** jami ball **{tot:.1f}** · 1,3-ballik **{n13}** · "
         f"Y-1 2,2-ballik **{n22}** · takroriy savol **{dupq}** · "
         f"takroriy subtopik **{dups}**\n")

io.open(os.path.join(OUTDIR, f"{SLUG}-variant.md"), "w",
        encoding="utf-8").write("\n".join(V))
io.open(os.path.join(OUTDIR, f"{SLUG}-yechim.md"), "w",
        encoding="utf-8").write("\n".join(S))

print("=" * 60)
print("STRUKTURA DARVOZASI (fizika)")
print(f"  topshiriqlar  : {len(META)}   (kerak 45)")
print(f"  jami ball     : {tot:.1f}   (kerak 100.0)")
print(f"  1,3 ball      : {n13}   (kerak 10)")
print(f"  Y-1 2,2 ball  : {n22}   (kerak 22)")
print(f"  Y-1/Y-2/O     : {sum(1 for m in META if m[2]=='Y-1')}/"
      f"{sum(1 for m in META if m[2]=='Y-2')}/"
      f"{sum(1 for m in META if m[2]=='O')}  (kerak 32/3/10)")
print(f"  takroriy savol: {dupq}   (kerak 0)")
print(f"  takroriy subtopik: {dups}   (kerak 0)")
print(f"  javob<->yechim mos emas: {len(nomos)}   (kerak 0)")
for n, band, kal, s in nomos:
    print(f"     {n}{band}) javob {kal!r} yechimda topilmadi (sonlar {s})")
print("=" * 60)
print("fayllar:", OUTDIR)
