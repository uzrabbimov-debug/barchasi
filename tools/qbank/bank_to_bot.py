# -*- coding: utf-8 -*-
"""Savol bankasini botga ko'chiradi — takroriy ishlatish uchun.

Nega kerak. Pipeline `question_bank_v2` ga 20 815 ta tekshirilgan savol
yig'di, lekin bot `tests` jadvalidan savol beradi va u yerda atigi 620 ta
savol bor. Ikki tizim bir-birini bilmaydi: oylab yig'ilgan bank
foydalanuvchiga yetib bormayapti.

Bu skript ko'prik quradi. **Bir martalik import emas** — admin bankka
yangi savol qo'shgan sari qayta ishga tushiriladi va faqat yangilarini
qo'shadi (`tests.source = "bank:<id>"` kaliti bo'yicha).

Nima ko'chiriladi:
  - `status='qc_passed'` va uchala QC belgisi 'pass'
  - rasm/chizma talab qilmaydigan savollar (`figure_kind='none'`)
  - variantlari va javob kaliti to'liq bo'lganlari

Eng muhim yutuq: `method_type_id` ham ko'chadi. Bot jadvalida u hozir
620 savolning **hech birida** yo'q — shu sababli "o'xshash misol" va
"ishora" funksiyalari qurilmayotgan edi.

Ishlatish:
    python tools/qbank/bank_to_bot.py              # ko'rsatadi, yozmaydi
    python tools/qbank/bank_to_bot.py --yoz        # ko'chiradi
    python tools/qbank/bank_to_bot.py --yoz --fan 4    # faqat bitta fan
    python tools/qbank/bank_to_bot.py --yoz --cheklov 500
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[1]
BAZA = ILDIZ / "data" / "ai_ustoz.db"

# Bank darajasi -> tests.difficulty (float, manfiy = oson)
DARAJA = {"oson": -0.5, "o'rta": 0.0, "qiyin": 0.5}

# Ochiq savolning `tests.correct_option_id` dagi sentineli.
# `bot/database.py:OCHIQ_TOGRI` bilan AYNI bo'lishi shart; bu yerda
# takrorlangan, chunki skript sof sqlite bilan ishlaydi va `bot`
# paketini import qilmaydi. `tests/test_ochiq_savol.py` tekshiradi.
OCHIQ_TOGRI = "="

# Variantlar latex_body ichida ham `tabular` bo'lib yotadi. Ular alohida
# `options_json` da bor, shuning uchun savol matnidan kesib tashlanadi —
# aks holda variantlar rasmda ikki marta chiqadi.
TABULAR = re.compile(r"\\begin\{tabular\}.*?\\end\{tabular\}", re.S)

# Jadval olib tashlangach ORQADA qoladigan sahifa-tartibi buyruqlari.
#
# Ilgari bu yerda faqat `(\\medskip\s*)+$` turardi va matematika
# korpusida bu yetarli edi: u yerda variantlar jadvali oldidan faqat
# `\medskip` keladi. Fizika korpusida esa uch buyruq ketma-ket turadi —
#
#     ... savol matni
#     \par\medskip
#     \noindent\begin{tabular}{...}
#
# `TABULAR` `\begin{tabular}` dan BOSHLANADI, ya'ni `\par\medskip` va
# `\noindent` kesilmay qoladi. Natijada botga ko'chirilgan fizika
# savollarining HAMMASI (11 942 ta) matn oxirida `\par\medskip
# \noindent` bilan chiqdi — foydalanuvchi xom LaTeX buyrug'ini ko'radi.
#
# `\[ ... \]` (ko'rsatma rejimidagi formula) ATAYLAB tegilmaydi: u
# matematikada savolning mazmuniy qismi.
BOSH_MEDSKIP = re.compile(
    r"(?:\\(?:par|medskip|smallskip|bigskip|noindent)\b\s*)+$")


# Bot CHIZMA KO'RSATA OLMAYDI: `tests` jadvalida rasm maydoni yo'q va
# savol matn sifatida yuboriladi. Shuning uchun matnida chizmaga
# murojaat bo'lgan savol botga CHIQMAYDI.
#
# Qoida ATAYLAB keng. `gates.CHIZMAGA_MUROJAAT` aniq bo'lishi kerak —
# u savolni BANKKA kiritmasligi mumkin va yolg'on ushlash import ishini
# to'xtatadi. Bu yerda esa xato narxi teskari:
#
#   ortiqcha ushlansa  -> yaxshi savol bankda qoladi (yo'qolmaydi)
#   o'tkazib yuborilsa -> o'quvchi YECHIB BO'LMAYDIGAN savol oladi
#
# 2026-08-22: `figure_kind='none'` filtriga tayanib 11 942 fizika savoli
# ko'chirilgan edi; ulardan 99 tasi matnida rasmga murojaat qilardi.
# Ya'ni `figure_kind` ishonchsiz — savolning O'Z matni ishonchliroq.
#
# `jadval` ATAYLAB yo'q: jadval matn ko'rinishida savol ichida bo'lishi
# mumkin va chizma talab qilmaydi.
CHIZMAGA_TAYANADI = re.compile(
    r"\b(?:ras[iı]?m|grafi[gk]|chizma|sxema|diagramma|surat)\w*"
    r"(?:da|dan|dagi|ga|ni|i|si|lar\w*)?\b",
    re.IGNORECASE)


def daraja_normal(x: str | None) -> str:
    return (x or "").replace("\u2018", "'").replace("\u2019", "'").strip()


# Matn ICHIDAGI LaTeX belgilari. Bot savolni Pillow bilan MATN qilib
# chizadi (`latex_render.render_test_card_png`), ya'ni LaTeX buyruqlari
# ekranda AYNAN o'zi bo'lib ko'rinadi.
#
# Matematika korpusida bu kam uchraydi: u yerda savol bir jumla va
# `\par\medskip` faqat variantlar jadvalidan OLDIN keladi (uni
# `BOSH_MEDSKIP` kesadi). Tarixda esa savol ichida ro'yxatlar bor
# (`1) ... \\ 2) ...`), qo'shtirnoqlar `<<...>>` shaklida va tire `---`
# bilan yoziladi — hammasi matn ichida qoladi va o'quvchiga
# «<<Malik al-Mashriq>>» bo'lib ko'rinadi.
MATN_ALMASHTIRISH = [
    (re.compile(r"\\par\b\s*"), "\n"),
    (re.compile(r"\\(?:small|med|big)skip\b\s*"), "\n"),
    (re.compile(r"\\noindent\b\s*"), ""),
    # `\\` — jadval/qator uzilishi. HARF kelsa TEGILMAYDI: bazada
    # ikki marta qochirilgan buyruqlar bor (`\\in`, `\\cdot`, `\\mathbb`)
    # va ularni qator uzilishi deb olish formulani BUZADI:
    #     `$a, b \\in \\mathbb{N}$`  ->  `$a, b <qator>in <qator>mathbb{N}$`
    # Matematika korpusining 1 444 qatorida aynan shunday yozuv bor.
    (re.compile(r"[ \t]*\\\\(?![A-Za-z])[ \t]*(?:\[[^\]]*\])?\s*"), "\n"),
    (re.compile(r"\\quad\b\s*"), "   "),
    (re.compile(r"\\qquad\b\s*"), "      "),
    (re.compile(r"\\textbf\{([^{}]*)\}"), r"\1"),
    (re.compile(r"\\emph\{([^{}]*)\}"), r"\1"),
    (re.compile(r"\\dots\b"), "..."),
    (re.compile(r"<<"), "\u00ab"),
    (re.compile(r">>"), "\u00bb"),
    (re.compile(r"(?<!-)---(?!-)"), "\u2014"),
    (re.compile(r"(?<!-)--(?!-)"), "\u2013"),
    # Qochirilgan belgilar: `\%` -> `%`
    (re.compile(r"\\([%&#_])"), r"\1"),
    # Uch va undan ortiq bo'sh qator -> ikkita
    (re.compile(r"\n{3,}"), "\n\n"),
]


def matn_tozala(matn: str) -> str:
    """LaTeX matn belgilarini o'quvchi ko'radigan shaklga keltiradi.

    `$...$` matematik bloklarga TEGILMAYDI — ularni bot tomonida
    `latex_render.simple_to_unicode()` Unicode ga aylantiradi.
    """
    for naqsh, almashtiruv in MATN_ALMASHTIRISH:
        matn = naqsh.sub(almashtiruv, matn)
    return matn.strip()


def savol_matni(latex_body: str) -> str:
    """latex_body dan variantlar jadvalini olib tashlaydi va matnni tozalaydi."""
    matn = TABULAR.sub("", latex_body or "")
    matn = BOSH_MEDSKIP.sub("", matn.strip())
    return matn_tozala(matn)


KATAK = re.compile(r"^\s*([A-F])\)\s*(.+?)\s*$", re.S)


def tabular_ichi(blok: str) -> str | None:
    """`\\begin{tabular}{...}` ustun tavsifini olib tashlab, ichini qaytaradi.

    Oddiy `\\{[^}]*\\}` ifodasi ishlamaydi: ustun tavsifida ichma-ich
    qavslar bor — `{@{}p{0.45\\linewidth}p{0.45\\linewidth}@{}}`. U birinchi
    `}` da to'xtab qolib, qolgan qismi birinchi katakka yopishardi va
    **A varianti tanilmay yo'qolardi**. Shuning uchun qavslar sanaladi.
    """
    boshi = blok.find("\\begin{tabular}")
    if boshi < 0:
        return None
    i = blok.find("{", boshi + len("\\begin{tabular}"))
    if i < 0:
        return None

    chuqurlik = 0
    for j in range(i, len(blok)):
        if blok[j] == "{":
            chuqurlik += 1
        elif blok[j] == "}":
            chuqurlik -= 1
            if chuqurlik == 0:
                return blok[j + 1:].replace("\\end{tabular}", "")
    return None


def variantlar_jadvaldan(latex_body: str | None) -> list[dict] | None:
    """Variantlarni latex_body ichidagi `tabular` dan oladi.

    Nega aynan shu yerdan: `options_json` da variantlar soddalashtirilgan
    matn bo'lib yotadi (`a^-4 + b^-6`), jadvalda esa to'g'ri LaTeX
    (`$a^{-4} + b^{-6}$`). Savol kartasi rasmga aylantirilgani uchun
    LaTeX varianti ancha chiroyli chiqadi.
    """
    if not latex_body:
        return None
    m = TABULAR.search(latex_body)
    if not m:
        return None

    ich = tabular_ichi(m.group(0))
    if ich is None:
        return None

    natija = []
    for qator in re.split(r"\\\\(?:\[[^\]]*\])?", ich):
        for katak in qator.split("&"):
            k = KATAK.match(katak)
            if k:
                matn = k.group(2).strip()
                if matn:
                    natija.append({"id": k.group(1), "text": matn})

    return natija if len(natija) >= 2 else None


def variantlar_jsondan(options_json: str | None) -> list[dict] | None:
    """Zaxira: {"A": "..."} -> [{"id": "A", "text": "..."}]"""
    if not options_json:
        return None
    try:
        xom = json.loads(options_json)
    except (ValueError, TypeError):
        return None
    if not isinstance(xom, dict) or not xom:
        return None

    natija = [{"id": str(k).strip(), "text": str(v).strip()}
              for k, v in xom.items() if str(v).strip()]
    return natija if len(natija) >= 2 else None


def variantlar(latex_body: str | None, options_json: str | None) -> list[dict] | None:
    """Avval jadvaldan (LaTeX), bo'lmasa JSON dan (sodda matn).

    Ikkalasi ham bo'lsa, **harflar to'plami solishtiriladi**. Mos kelmasa
    jadval noto'g'ri o'qilgan degani (masalan bitta variant tushib qolgan) —
    bunday holda ishonchli JSON olinadi. Jimgina 3 ta variant bilan
    ko'chirib yuborishdan ko'ra sodda matn yaxshi.

    Bot `tests.options` ni shu ko'rinishda kutadi (`journey.py` da
    `o["id"]` va `o["text"]` o'qiladi).
    """
    jadval = variantlar_jadvaldan(latex_body)
    js = variantlar_jsondan(options_json)

    if jadval and js:
        if {o["id"] for o in jadval} == {o["id"] for o in js}:
            return jadval          # LaTeX ko'rinishi chiroyliroq
        return js                  # nomuvofiqlik — ishonchlisini olamiz
    return jadval or js


def nomzodlar(db: sqlite3.Connection, fan: int | None, cheklov: int | None):
    shart = """
        FROM question_bank_v2 q
        JOIN topics t ON t.id = q.topic_id
        WHERE q.status = 'qc_passed'
          AND q.qc_visual = 'pass' AND q.qc_answer = 'pass'
          -- Tasniflash tekshiruvi ham o'tgan bo'lishi shart. `status` yolg'iz
          -- yetarli emas: 18 ta savolda status='qc_passed' bo'la turib
          -- qc_classify='fail' edi (taksonomiyada mos usul yo'qligi sababli).
          AND q.qc_classify = 'pass'
          -- Savol mavzusi usul turining mavzusiga mos kelishi shart.
          -- Mos kelmasa tasniflash ichdan ziddiyatli degani.
          AND (q.method_type_id IS NULL OR EXISTS (
                SELECT 1 FROM method_types mt
                WHERE mt.id = q.method_type_id AND mt.topic_id = q.topic_id))
          -- TARIXDA USUL TURI MAJBURIY. Bot testni qism mavzuga
          -- `tests.method_type_id -> method_types.subtopic_id` zanjiri
          -- orqali bog'laydi; `method_type_id` bo'sh test hech qaysi qism
          -- mavzu filtriga TUSHMAYDI va o'quvchiga qism orqali yetib
          -- bormaydi (2026-09-05 da bazada shunday 2 ta test bor edi).
          -- Matematika va fizikada holat o'zgarmaydi: ularda savollarning
          -- katta qismi mavzu darajasida ishlatiladi.
          AND (t.subject_id <> 5 OR q.method_type_id IS NOT NULL)
          AND (q.figure_kind IS NULL OR q.figure_kind IN ('', 'none'))
          -- Ochiq javobli savol (fizika mock 36-45, matematikada 1622 ta)
          -- ham ko'chiriladi: mavzu oqimi 05.09.2026 dan javobni matn
          -- bilan qabul qiladi (`tests.answer_kind='ochiq'`). Undan
          -- variantlar TALAB QILINMAYDI — javob `open_answer` da.
          -- Ustun yo'q bo'lsa (eski baza) 'mcq' deb qaraladi.
          AND COALESCE(q.answer_kind, 'mcq') IN ('mcq', 'ochiq')
          AND (COALESCE(q.answer_kind, 'mcq') = 'ochiq'
               OR (q.options_json IS NOT NULL
                   AND q.options_json NOT IN ('', '{}')))
          AND q.answer_key IS NOT NULL AND q.answer_key <> ''
          AND q.topic_id IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM tests x WHERE x.source = 'bank:' || q.id)
    """
    parametrlar: list = []
    if fan:
        shart += " AND t.subject_id = ?"
        parametrlar.append(fan)

    sorov = ("SELECT q.id, q.latex_body, q.options_json, q.answer_key,"
             " q.answer_explanation, q.difficulty_level, q.topic_id,"
             " q.method_type_id, t.subject_id,"
             " COALESCE(q.answer_kind, 'mcq') " + shart + ' ORDER BY q.id')
    if cheklov:
        sorov += f" LIMIT {int(cheklov)}"
    return db.execute(sorov, parametrlar).fetchall()


def holat(db: sqlite3.Connection) -> None:
    print(f"{'FAN':<26}{'BOTDA':>8}{'BANKDAN':>9}{'BANKDA':>9}")
    print("─" * 54)
    for r in db.execute("""
        SELECT s.name_uz_lat,
          (SELECT COUNT(*) FROM tests x JOIN topics t ON t.id = x.topic_id
           WHERE t.subject_id = s.id) botda,
          (SELECT COUNT(*) FROM tests x JOIN topics t ON t.id = x.topic_id
           WHERE t.subject_id = s.id AND x.source LIKE 'bank:%') bankdan,
          (SELECT COUNT(*) FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id
           WHERE t.subject_id = s.id) bankda
        FROM subjects s WHERE s.is_active = 1 ORDER BY s."order" """):
        print(f"{r[0][:25]:<26}{r[1]:>8}{r[2]:>9}{r[3]:>9}")


def kochir(db: sqlite3.Connection, qatorlar, yoz: bool) -> dict:
    mavjud_matn = {
        (r[0], r[1]) for r in db.execute(
            "SELECT topic_id, question_text FROM tests")}
    hisob = {"qoshildi": 0, "ochiq": 0, "matn_yoq": 0, "variant_yoq": 0,
             "matn_takror": 0,
             "kalit_mos_emas": 0, "chizmaga_tayanadi": 0}

    for q in qatorlar:
        (qid, latex_body, options_json, answer_key, izoh,
         daraja, topic_id, method_type_id, _subject_id, tur) = q

        matn = savol_matni(latex_body)
        # BIR XIL SAVOL IKKI MARTA CHIQMASIN.
        #
        # `tests.source = 'bank:<id>'` faqat BANK yozuvining takrorini
        # to'sadi. Tarixda esa bitta savol bir necha PDF da uchraydi
        # (`TMS.MART-3` va `MAXSUS MART-28` deyarli bir xil to'plam) va
        # har biri alohida bank yozuvi bo'ladi. O'lchandi 05.09.2026:
        # 700 ta tarix testining 184 tasi matni bo'yicha takror edi,
        # ba'zilari 6 martagacha — o'quvchi bitta savolni sessiya
        # davomida qayta-qayta ko'rardi. Solishtirish `question_text`
        # bo'yicha: u `latex_body` dan hosil qilinadi, ya'ni bazadagi
        # qiymat bilan bir xil shaklda bo'ladi.
        if matn and (topic_id, matn) in mavjud_matn:
            hisob["matn_takror"] = hisob.get("matn_takror", 0) + 1
            continue
        if not matn:
            hisob["matn_yoq"] += 1
            continue

        # Chizmaga murojaat savol matnida ham, variantlarda ham bo'lishi
        # mumkin («A) rasmdagi kabi») — ikkalasi ham tekshiriladi.
        #
        # MATEMATIKA (1, 3) chetlab o'tiladi. Foydalanuvchi qarori
        # (2026-08-22): matematika korpusi muzlatilgan va undagi chizmali
        # savollar botda QOLADI. Filtr matematikaga ham qo'llansa,
        # keyingi eksportlarda 301 ta matematika savoli jimgina tushib
        # qolardi — `test_bank_to_bot` aynan shu invariantni qo'riqlaydi.
        if _subject_id not in (1, 3) and (
                CHIZMAGA_TAYANADI.search(matn)
                or CHIZMAGA_TAYANADI.search(options_json or "")):
            hisob["chizmaga_tayanadi"] += 1
            continue

        ochiq = (tur == "ochiq")
        if ochiq:
            # Variant yo'q; javob matni `open_answer` ga tushadi va
            # `mock_engine.javob_togrimi` bilan taqqoslanadi.
            opts, kalit, javob_matni = [], OCHIQ_TOGRI, str(answer_key).strip()
        else:
            javob_matni = None
            opts = variantlar(latex_body, options_json)
            if not opts:
                hisob["variant_yoq"] += 1
                continue

            kalit = str(answer_key).strip()
            if kalit not in {o["id"] for o in opts}:
                # Javob kaliti variantlar orasida yo'q — bunday savolni
                # ko'chirsak, o'quvchi hech qachon to'g'ri javob bera olmaydi.
                hisob["kalit_mos_emas"] += 1
                continue

        if yoz:
            db.execute(
                "INSERT INTO tests (topic_id, method_type_id, question_text,"
                " options, correct_option_id, explanation, difficulty, source,"
                " answer_kind, open_answer,"
                " is_premium_only, is_published, is_ai_generated,"
                " total_attempts, correct_attempts, created_at)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,0,1,0,0,0,datetime('now'))",
                (topic_id, method_type_id, matn,
                 json.dumps(opts, ensure_ascii=False), kalit,
                 (izoh or "").strip(),
                 DARAJA.get(daraja_normal(daraja), 0.0),
                 f"bank:{qid}",
                 "ochiq" if ochiq else "mcq", javob_matni),
            )
        mavjud_matn.add((topic_id, matn))
        hisob["qoshildi"] += 1
        if ochiq:
            hisob["ochiq"] += 1

    return hisob


def main() -> int:
    p = argparse.ArgumentParser(description="Savol bankasini botga ko'chiradi")
    p.add_argument("--yoz", action="store_true", help="o'zgarishlarni saqlaydi")
    p.add_argument("--fan", type=int, help="faqat shu subject_id")
    p.add_argument("--cheklov", type=int, help="ko'pi bilan shuncha savol")
    a = p.parse_args()

    if not BAZA.exists():
        sys.exit(f"baza topilmadi: {BAZA}")

    db = sqlite3.connect(BAZA)
    print("── HOZIRGI HOLAT ──")
    holat(db)

    qatorlar = nomzodlar(db, a.fan, a.cheklov)
    print(f"\nko'chirishga tayyor: {len(qatorlar)} ta yangi savol")
    if not qatorlar:
        print("(hammasi allaqachon ko'chirilgan)")
        return 0

    hisob = kochir(db, qatorlar, a.yoz)

    print(f"\n  qo'shildi:        {hisob['qoshildi']}"
          f"  (shundan ochiq javobli: {hisob['ochiq']})")
    # `chizmaga_tayanadi` ATAYLAB ro'yxatda: u sanalardi, lekin hech
    # qachon chop etilmasdi. Natijada «tayyor: 236, qo'shildi: 79»
    # ko'rinardi va qolgan 157 tasi qayerga ketgani aytilmasdi —
    # hisobotni o'qigan odam ko'chirish buzuq deb o'ylardi (2026-08-26).
    for kalit, izoh in [("matn_yoq", "savol matni bo'sh"),
                        ("variant_yoq", "variantlar yaroqsiz"),
                        ("kalit_mos_emas", "javob kaliti variantlar orasida yo'q"),
                        ("chizmaga_tayanadi",
                         "chizmaga tayanadi — botda rasm ko'rsatilmaydi")]:
        if hisob[kalit]:
            print(f"  o'tkazib yuborildi: {hisob[kalit]:<6} — {izoh}")

    if not a.yoz:
        print("\n(sinov rejimi — hech narsa yozilmadi; saqlash uchun --yoz)")
        return 0

    db.commit()
    print("\n── YANGI HOLAT ──")
    holat(db)
    return 0


if __name__ == "__main__":
    sys.exit(main())
