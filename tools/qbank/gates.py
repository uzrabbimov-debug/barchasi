"""Savol bankasi v2 invariant darvozalari.

Har partiyadan keyin ishga tushadi. Biror darvoza buzilsa `exit 1` — partiya
qabul qilinmaydi va buzilgan qator keyingi partiyalarga tarqalmaydi.

  python tools/qbank/gates.py            # partiya darvozalari
  python tools/qbank/gates.py --final    # + tugallanmagan bet qolmaganligi

Darvozalar savolning MAZMUNIY to'g'riligini tekshirmaydi (javob haqiqatan
to'g'rimi, usul mos kelganmi) — u Claude ning har savoldagi ishi. Bu yerda
faqat o'sha ish qayd etilgani va yozuvlar butunligi tekshiriladi.
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "data" / "ai_ustoz.db"

FORBIDDEN_IMPORTS = ("openai", "requests", "httpx", "urllib.request", "anthropic")
# Butun `migrations/` skanlanadi: ilgari faqat `qbank_v2_schema.py` qaralardi
# va yangi migratsiya fayllari «tashqi API yo'q» darvozasidan tashqarida qolardi.
SCAN_DIRS = (ROOT / "tools" / "qbank", ROOT / "migrations")

# `method_type_id` ATAYLAB yo'q: usul karantini savolni usulsiz saqlashga
# ruxsat beradi (`classify_level='subtopic'`, `needs_human_reason='usul_yoq'`).
# Uni majburiy qilish karantin g'oyasi bilan ziddiyatga kirardi.
# Taksonomiya butunligini `_gate_taxonomy_present` tekshiradi.
REQUIRED_COLUMNS = ("latex_body", "image_path", "answer_key", "classify_reason")

# Fizika: element belgisidan oldin yalang'och uzun raqam ketma-ketligi.
# `m:sPre` (izotop) ishlanmagan bo'lsa ²²⁵₈₈Ra -> «88225Ra» bo'lib qoladi.
# DIQQAT — ro'yxatdan ATAYLAB chiqarilganlar: `Pa` (protaktiniy, lekin ayni
# paytda PASKAL — «101330 Pa» darvozani yolg'ondan buzardi), `Cd` (kadmiy /
# kandela), `At` (astatin — maktab fizikasida deyarli uchramaydi), `Sr`, `Ba`.
# Ular kamdan-kam izotop sifatida keladi, o'lchov birligi sifatida esa tez-tez.
# Darvoza yolg'on pozitiv bersa agentlar unga ishonishni to'xtatadi — bu
# yo'qotilgan izotopdan ko'ra qimmatroq.
IZOTOP_BUZUQ = re.compile(
    r"\d{4,}\s*(Ra|Rn|Th|Pu|Po|Pb|Bi|Am|Np|Cm|He|Li|Be|Na|Mg|Al|Si|Ar|Ca|"
    r"Fe|Co|Ni|Cu|Zn|Ag|Cs|Au|Hg|Tl|Fr|Ac|Es|Fm|U)\b")
# Qator ICHIDAGI yalang'och `%` — LaTeX da izoh boshi, qator qolganini
# yutadi va variant jimgina yo'qoladi («A) 60 % & B) 30 %» -> «A) 60»).
# Qator OXIRIDAGI `%` esa nuqson EMAS: bu LaTeX ning standart idiomi
# (`\resizebox{\linewidth}{!}{%`) — u faqat yangi qatorni bostiradi va
# matematika korpusining TikZ chizmalarida qonuniy ravishda ishlatiladi.
# TikZ / circuitikz bloki. Ichidagi `%` LaTeX IZOHI bo'lib, zararsiz —
# `_gate_foiz_qochirilgan` uni tekshiruvdan chiqarib tashlaydi.
CHIZMA_BLOK = re.compile(
    r"\\begin\{(?:tikzpicture|circuitikz)\}"
    r".*?\\end\{(?:tikzpicture|circuitikz)\}", re.DOTALL)

YALANGOCH_FOIZ = re.compile(r"(?<!\\)%(?=.*\S)")

# Savol matniga yopishib qolgan, imtihon VARAQASIGA tegishli bo'laklar.
# Ular renderni buzmaydi — savol toza ko'rinadi, lekin o'quvchiga
# ma'nosiz matn ko'rsatiladi.
# Bet kolontituli savol matnini KESIB qo'ygan izlar (`_gate_matn_kesilmagan`).
# Defis bilan bo'lingan so'z + bet raqami: «qay- 6».
MATN_DEFIS = re.compile(r"[^\W\d_]{2,}-\s+\d{1,3}\s*$")
# Tugallanmagan jumla + bet raqami: «...ulangan yassi 44». Sondan
# oldin kichik harfli so'z turishi shart — aks holda jadval sonlari
# («23 20,6 24 21,8») yolg'on ijobiy berardi.
MATN_UZILGAN = re.compile(r"[^\W\d_A-ZА-Я]{3,}\s+\d{1,3}\s*$")

# Jumla O'RTASIDA qolgan qator ko'chirish defisi: «ishqalanish ku-
# chini», «A nuqtadagi mag- nit maydon». `MATN_DEFIS` matn OXIRIDAGI
# uzilishni qidiradi va buni ko'rmaydi (238 savol shu sababli o'tib
# ketgan edi, 2026-08-19).
#
# Defisdan oldin KAMIDA IKKI HARF talab qilinadi. Bitta harf bo'lsa —
# bu qonuniy izoh (`c- yorug'lik tezligi`, `l- masofa`) yoki LaTeX
# MINUS belgisi (`x- \dfrac{4}{25}`). Bir harfli variantda matematika
# korpusida o'nlab yolg'on ijobiy chiqadi, ikki harflida BITTA ham yo'q.
_DEFIS_HARF = "a-zA-Zа-яёА-ЯЁʻʼ’'"
MATN_DEFIS_ORTA = re.compile(
    r"[%s]{2}- +[a-zа-яёʻʼ’']" % _DEFIS_HARF)

# TASHLAB KETILGAN DEFIS — o'zbek tilida qonuniy:
#     «nechta alfa- va nechta beta-yemirilish»
#     «issiq- yoki sovuqlik»
# Defisdan keyin bog'lovchi kelsa, bu uzilish emas.
DEFIS_TASHLANGAN = re.compile(
    r"[%s]{2}- +(?:va|yoki|hamda|hamda\s+ham)\b" % _DEFIS_HARF)


# Variant KALITI bor, lekin QIYMATI bo'sh yoki operandsiz ildiz.
# `A) √2` PDF matn qatlamida `A) √` bo'lib qoladi — ildiz ostidagi
# son Word formulasi sifatida VEKTOR CHIZMAGA aylantirilgan va matn
# qatlamida umuman yo'q (`tg-36` topdi, 80-bet tekshirildi).
# `_gate_options_present` kalit BORLIGINI tekshiradi, qiymatini emas,
# shuning uchun bunday savol variantli deb hisoblanib o'tib ketardi.
# Ildiz belgisi bor, lekin undan KEYIN operand YO'Q: `32√`, `5π/√`,
# `v √`. PDF matn qatlamida ildiz OSTIDAGI son alohida (ko'pincha
# vektor chizma) bo'lgani uchun yo'qoladi va variant yechib
# bo'lmaydigan bo'lib qoladi (`tg-65` topdi). `VARIANT_BOSH` buni
# ushlamaydi — u variant BUTUNLAY bo'sh bo'lishini talab qiladi.
VARIANT_OSILGAN = re.compile(
    r"(?:√|\\sqrt|\\surd)\s*(?:\{\s*\})?\s*$")

VARIANT_BOSH = re.compile(r"^[\s${}\\]*(?:√|\\sqrt|\\surd)?[\s${}\\]*$")

# Variant keyingi savolni yoki bo'lim sarlavhasini YUTGAN:
#     D) 400 24. Intensivliklari 3I va 4I ...
#     D) 10 10-test 31. Rasmda ...
# Bosh harf SHART — «1,5 m» yoki «2. 5» kabi qonuniy qiymatlar
# yolg'on ijobiy bermasin (`tg-30`, `tg-39` topdi).
# `\d+\.\d+\.` — IKKI QISMLI bo'lim raqami: «1,2 2.7. Termodinamikaning
# I qonuni...». Bir qismli shakl («24. Intensivliklari») nuqtadan keyin
# BOSH HARF talab qiladi, bu yerda esa raqam keladi — shuning uchun
# alohida muqobil kerak (`tg-92` topdi).
VARIANT_YUTGAN = re.compile(
    r"\d{1,2}\s*-\s*test"
    r"|\s\d{1,2}\s*\.\s+[A-ZА-ЯO'‘][a-zа-я]"
    r"|\s\d{1,2}\.\d{1,2}\.\s+[A-ZА-ЯO'‘][a-zа-я]")

# `latex_body` uchun TOR reklama naqshi. `MATN_AXLATI` dagi keng
# «o'quv markazi» bu yerda ISHLAMAYDI: savolning o'z mazmuni bo'lishi
# mumkin (`[7410]`, `[32366]` — o'quv markazi haqidagi masalalar).
# Shuning uchun faqat reklama IMZOSI qidiriladi (2026-08-19).
REKLAMA_IMZOSI = re.compile(
    r"O[’'`]?qituvchi\s*:|Fan\s*:\s*Fizika|Tel\s*:\s*[\d+]"
    r"|telegram\s+kanali|\+?998\d{7,9}|ONLINE\s+DARSLAR"
    r"|Imperator\s+o[’'`]?quv\s+markaz", re.IGNORECASE)

MATN_AXLATI = (
    ("varaqa ko'rsatmasi",
     re.compile(r"Diqqat\s*!?\s*Javob(?:laringizni|ingizni)", re.IGNORECASE)),
    ("javoblar varaqasi", re.compile(r"javoblar\s+var[aq]", re.IGNORECASE)),
    ("muallif/kanal imzosi",
     re.compile(r"Tuzuvchi\s*:|@[A-Za-z_]\w{3,}", re.IGNORECASE)),
    ("keyingi bo'lim sarlavhasi", re.compile(r"Topshiriqlar\s*\(")),
    # O'quv markazi reklamasi savol MATNIGA yopishib qoladi:
    # «faqat kritik temperaturada "Unco" o'quv markazi O'qituvchi: ...
    #  Fan: Fizika Tel: 93-775-91-13» (`tg-113` topdi). Variant bo'sh
    # emasligi uchun `variant_bosh` ushlamaydi.
    ("o'quv markazi reklamasi",
     re.compile(r"o[’'`]?quv\s+markazi|O[’'`]?qituvchi\s*:|Fan\s*:\s*Fizika",
                re.IGNORECASE)),
    ("ball belgisi", re.compile(r"\[\s*\d+(?:[.,]\d+)?\s*ball\s*\]",
                                re.IGNORECASE)),
)

# Savol chizmaga TAYANADI. Ikki aniq shakl:
#   1) CHIQISH kelishigi — «grafikdan foydalanib», «rasmdan aniqlang»:
#      chizma bo'lmasa savolni yechib bo'lmaydi.
#   2) O'RIN kelishigi + ko'rsatuvchi fe'l — «rasmda berilgan»,
#      «sxemada ko'rsatilgan», «grafikda tasvirlangan».
# Yolg'iz `-da` shakli ATAYIN olinmaydi: «1:5 masshtabli chizmada 20 cm
# jism necha cm joy oladi?» — bu yerda «chizmada» umumiy ibora, hech qanday
# rasm talab qilinmaydi. Xuddi shunday «tasvirlangan»/«ko'rsatilgan» ham
# yolg'iz holda hisobga olinmaydi («berilganlardan qaysi biri to'g'ri
# ko'rsatilgan»).
CHIZMAGA_MUROJAAT = re.compile(
    # O'zak + IXTIYORIY qo'shimcha: `rasmdagidek`, `berilganlarga`,
    # `Rasimda` (imlo xatosi). Ilgari `\b` qat'iy edi va shu savollar
    # chizmasiz `qc_passed` bo'lib bankka kirardi.
    r"(?:\b(?:ras[iı]?m|grafik|chizma|sxema|diagramma|jadval)\w*"
    # `(?:[\w()\[\],.;:'’‘`-]+\s+){0,8}?` — o'zak va fe'l ORASIGA so'z tushishi mumkin:
    # «Rasmda aylanma harakat qilayotgan jismning tezlik va tezlanish
    # vektorlari TASVIRLANGAN». Ilgari yonma-yon turishi talab qilinardi
    # va bunday savollar chizmasiz `qc_passed` bo'lib o'tardi (`tg-40`
    # topdi; korpusda 8 ta shunday qator bor edi, hammasi haqiqiy).
    r"(?:dan|dagi|da\s+(?:[\w()\[\],.;:'’‘`-]+\s+){0,8}?\w*berilgan"
    r"|da\s+(?:[\w()\[\],.;:'’‘`-]+\s+){0,8}?ko[’'`]?rsatilgan"
    r"|da\s+(?:[\w()\[\],.;:'’‘`-]+\s+){0,8}?tasvirlangan"
    r"|da\s+(?:[\w()\[\],.;:'’‘`-]+\s+){0,8}?keltirilgan"
    # «Rasmda 1-holatdagi kondensator…», «grafikda x nechaga teng?» —
    # o'rin kelishigi + son yoki o'zgaruvchi. Ko'rsatuvchi fe'lsiz ham
    # savol chizmaga tayanadi (`tg-13` topdi).
    # `da\s+\d+-` — TARTIB son («Rasmda 1-holatdagi»). Yalang'och son
    # ATAYLAB olinmaydi: «masshtabli chizmada 20 cm jism» — u yerda
    # chizma talab qilinmaydi, «20 cm» shunchaki kattalik.
    r"|da\s+\d+-|da\s+[a-zA-Z]\s)"
    # «…parchalanish grafigi berilgan», «sxemasi keltirilgan».
    r"|\b(?:grafi[gk]|chizma|sxema|rasm|diagramma)\w*\s+"
    r"(?:berilgan|keltirilgan|tasvirlangan)"
    # «grafigi YORDAMIDA aniqlang», «sxema ASOSIDA» — o'zakdan keyin
    # kelishik qo'shimchasi yo'q, shuning uchun yuqoridagi shakllarga
    # tushmaydi (`tg-59` topdi).
    r"|\b(?:grafi[gk]|chizma|sxema|rasm|diagramma)\w*\s+"
    r"(?:yordamida|asosida)"
    # «(rasmga qarang)», «chizmaga ko'ra», «rasmga e'tibor bering» —
    # YO'NALISH kelishigi. Yuqoridagi shakllarning hammasi o'rin
    # kelishigiga (`-da`) yoki chiqish kelishigiga (`-dan`) qurilgan va
    # bularni ko'rmasdi. 2026-08-22: botga ko'chirilgan 11 942 fizika
    # savolidan 99 tasi chizmaga murojaat qilardi va darvoza ularning
    # BIRORTASINI ham ushlamagan edi — foydalanuvchi uchun yechib
    # bo'lmaydigan savol.
    r"|\b(?:ras[iı]?m|grafi[gk]|chizma|sxema|diagramma)\w*ga\s+"
    r"(?:qarang|ko[’'`]?ra|e[’'`]tibor|murojaat|asosan)"
    # «Rasmda O markazidan o'tuvchi o'q…» — o'rin kelishigi + BOSH
    # HARFLI belgi yoki nuqta. Ko'rsatuvchi fe'l umuman bo'lmasligi
    # mumkin, savol esa baribir chizmasiz yechilmaydi.
    r"|\b(?:ras[iı]?m|grafi[gk]|chizma|sxema)\w*da\s+[A-ZА-Я]\b)",
    re.IGNORECASE)
# U+FFFD (almashtirish belgisi) va Word xususiy sohasi (U+F000-U+F0FF).
# Ular matnda qolsa savol o'qilmaydi.
BUZUQ_BELGI = re.compile("[�-]")
# Tarix darsliklaridan kelgan imlo nuqsonlari (2026-08-26 o'lchandi).
# `yangikitob/` papkasidagi 11 darslikda: U+02BB 3668 ta, U+02BC 526 ta,
# yumshoq defis 8959 ta. Uchalasi ham Latin Modern shriftida YO'Q va
# xelatex ularni JIMGINA tashlab ketadi — rasmda `ozbek`, `mano`,
# `mustahkam-lash` bo'lib chiqadi, render esa xatosiz tugaydi.
IMLO_NUQSONI = (
    ("normallashtirilmagan apostrof", re.compile("[\u2017\u2018\u2019\u02bb\u02bc]")),
    ("yumshoq defis", re.compile("\u00ad")),
    ("kirill harfi", re.compile("[\u0400-\u04FF]")),
)

# Darslikdagi IJODIY topshiriq — MCQ ga aylantirib bo'lmaydi.
# «Qadimgi rimlik nomidan hikoya tuzing», «infografikada aks ettiring»,
# «Siz Boburning o'rnida nima qilgan bo'lardingiz?» — bularning yagona
# to'g'ri javobi YO'Q. Majburan to'rt variant yasalsa, javob manbadan
# emas, modelning o'zidan chiqadi va buni HECH BIR render xatosi
# ko'rsatmaydi. Shuning uchun ular bankka `needs_human` bo'lib kiradi.
IJODIY_TOPSHIRIQ = re.compile(
    r"hikoya\s+(tuz|qil)|insho\s|esse\s|referat"
    r"|tasavvur\s+qil|sayohat\s+qil|sahnalashtir"
    r"|infografika|rasm\s+chizing|xarita\s+chizing|jadval\s+tuzing"
    r"|o[\u2019'`\u2018]rnida\s+(bo[\u2019'`\u2018]lganingizda|nima\s+qilgan)"
    r"|siz\s+qanday\s+yo[\u2019'`\u2018]l\s+tut"
    r"|fikringizni\s+(bildir|asosla)|munosabat\s+bildir"
    r"|o[\u2019'`\u2018]z\s+so[\u2019'`\u2018]zlaringiz\s+bilan"
    r"|loyiha\s+tayyorlang|taqdimot\s+tayyorlang",
    re.IGNORECASE)

CHIZMA_BOR = re.compile(
    r"\\begin\{tikzpicture\}|\\shakl|\\includegraphics")
EXPECTED_WIDTH = 1080
WIDTH_TOLERANCE = 2


@dataclass
class GateResult:
    name: str
    description: str
    violations: list[str] = field(default_factory=list)


def _gate_rows_complete(conn: sqlite3.Connection) -> GateResult:
    """qc_passed qatorlarda majburiy maydonlar bo'sh bo'lmasligi."""
    result = GateResult("rows_complete", "qc_passed qatorlarda majburiy maydonlar to'la")
    missing = " OR ".join(f"{c} IS NULL OR {c} = ''" for c in REQUIRED_COLUMNS)
    for row in conn.execute(
        f"SELECT id, source_pdf, source_page, source_number FROM question_bank_v2 "
        f"WHERE status = 'qc_passed' AND ({missing}) LIMIT 20"
    ):
        result.violations.append(
            f"id={row['id']} {row['source_pdf']} b{row['source_page']} "
            f"#{row['source_number']} — majburiy maydon bo'sh"
        )
    return result


def _gate_taxonomy_present(conn: sqlite3.Connection) -> GateResult:
    """Har savolda (needs_human da ham) kamida bo'lim va mavzu bo'lishi shart.

    Usul topilmasa savol tashlanmaydi — qism-mavzu yoki mavzu darajasida
    saqlanadi va ekspert ko'rigi uchun `needs_human` bo'lib turadi.
    """
    result = GateResult("taxonomy_present", "har savolda bo'lim va mavzu bor")
    for row in conn.execute(
        "SELECT id, source_page, source_number, section_no, topic_id, subtopic_id, "
        "method_type_id, classify_level FROM question_bank_v2"
    ):
        where = f"id={row['id']} b{row['source_page']} #{row['source_number']}"
        if not row["section_no"] or not row["topic_id"]:
            result.violations.append(f"{where} — bo'lim yoki mavzu yo'q")
            continue
        expected = ("method" if row["method_type_id"]
                    else "subtopic" if row["subtopic_id"] else "topic")
        if row["classify_level"] != expected:
            result.violations.append(
                f"{where} — classify_level '{row['classify_level']}', "
                f"kutilgani '{expected}'")
    return result


def _gate_options_present(conn: sqlite3.Connection) -> GateResult:
    """Har savolda variantlar bo'lishi va to'g'ri javob shu variantlardan biri bo'lishi.

    Ochiq javobli savol (fizika mock 36-45) istisno: unda variant yo'q,
    lekin `answer_key` bo'sh bo'lmasligi shart.
    """
    result = GateResult("options_present", "har savolda variantlar va to'g'ri javob bor")
    ochiq_bor = "answer_kind" in {r[1] for r in
                                  conn.execute("PRAGMA table_info(question_bank_v2)")}
    sorov = ("SELECT id, source_pdf, source_page, source_number, options_json, "
             "answer_key" + (", answer_kind" if ochiq_bor else "") +
             " FROM question_bank_v2 WHERE status = 'qc_passed'")
    for row in conn.execute(sorov):
        where = f"id={row['id']} b{row['source_page']} #{row['source_number']}"
        if ochiq_bor and row["answer_kind"] == "ochiq":
            if not (row["answer_key"] or "").strip():
                result.violations.append(f"{where} — ochiq savolda javob yo'q")
            continue
        if not row["options_json"]:
            result.violations.append(f"{where} — variantlar yo'q")
            continue
        try:
            options = json.loads(row["options_json"])
        except (TypeError, ValueError):
            result.violations.append(f"{where} — variantlar buzuq JSON")
            continue
        if len(options) < 2:
            result.violations.append(f"{where} — {len(options)} ta variant (kamida 2 kerak)")
        if row["answer_key"] not in options:
            result.violations.append(
                f"{where} — javob '{row['answer_key']}' variantlar orasida yo'q")
    return result


def _gate_images_exist(conn: sqlite3.Connection, image_root: Path) -> GateResult:
    """Har bir rasm diskda mavjud va eni 1080 px."""
    result = GateResult("images_exist", "rasmlar diskda mavjud va eni 1080 px")
    for row in conn.execute(
        "SELECT id, image_path, image_width FROM question_bank_v2 "
        "WHERE image_path IS NOT NULL AND status = 'qc_passed'"
    ):
        path = Path(row["image_path"])
        if not path.is_absolute():
            path = image_root / path
        if not path.exists():
            result.violations.append(f"id={row['id']} — rasm yo'q: {row['image_path']}")
            continue
        width = row["image_width"] or 0
        if abs(width - EXPECTED_WIDTH) > WIDTH_TOLERANCE:
            result.violations.append(
                f"id={row['id']} — eni {width} px (kutilgan {EXPECTED_WIDTH})")
    return result


NAZORAT_BELGI = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def _gate_nazorat_belgisi(conn: sqlite3.Connection) -> GateResult:
    """Matnda ko'rinmas BOSHQARUV belgisi bo'lmasin.

    Kelib chiqishi: savol yozgan skript Python satrida LaTeX buyrug'ini
    xom satrsiz yozadi —

        "\\begin{tabular}"  ->  \\x08 + "egin{tabular}"   (\\b = backspace)
        "\\approx"          ->  \\x07 + "pprox"           (\\a = qo'ng'iroq)

    Python ularni boshqaruv belgisiga aylantiradi, LaTeX buyrug'i esa
    yo'qoladi. Oqibati: render yiqiladi yoki — bundan yomoni — jadval
    tuzilmasi buzilib variantlar YO'QOLADI, savol esa bazada
    «tekshirilgan» bo'lib qolaveradi.

    2026-08-22 da uch qator topilgan (30472, 32233, 40512), ikkitasi
    `qc_passed` edi. Belgi ko'rinmas bo'lgani uchun uni na hisobotda,
    na ekranda payqash mumkin — faqat shu darvoza ushlaydi.
    """
    result = GateResult("nazorat_belgisi", "matnda boshqaruv belgisi yo'q")
    for row in conn.execute(
        "SELECT id, source_pdf, source_page, latex_body, stem_text "
        "FROM question_bank_v2"
    ):
        for maydon in ("latex_body", "stem_text"):
            matn = row[maydon]
            if matn and NAZORAT_BELGI.search(matn):
                belgi = NAZORAT_BELGI.search(matn).group()
                result.violations.append(
                    f"id={row['id']} {maydon} — boshqaruv belgisi "
                    f"{hex(ord(belgi))} ({row['source_pdf']})")
                break
    return result


def _gate_rasm_yagona(conn: sqlite3.Connection) -> GateResult:
    """Bir rasmni ikki savol bo'lishmasligi shart.

    Nega bu alohida darvoza. `images_exist` faylning BORLIGINI tekshiradi,
    va aynan shu sababli bu nuqsonni ko'rmaydi: fayl bor, eni ham to'g'ri —
    lekin u BOSHQA savolning rasmi.

    Kelib chiqishi: rasm nomi `<pdf-nomi>_p<bet>_<raqam>` dan yasaladi.
    Ikki manba faylining nomi bir xil bo'lsa (turli papkadagi bir nomli
    DOCX/PDF) yoki bet/raqam yo'q bo'lsa (muallif savollari: bet=0,
    raqam=NULL), ikki savol bitta nom oladi va ikkinchisi birinchisining
    rasmini USTIGA yozadi.

    Oqibati — nuqsonlarning eng yomon turi: `qc_visual='pass'` belgisi
    boshqa savolning rasmiga tayanadi. Savol matni to'g'ri, javob to'g'ri,
    fayl joyida — lekin tekshiruvning o'zi yolg'on. 2026-08-22 da fizikada
    192 ta shunday qator topilgan (96 rasm), shundan 37 tasi haqiqiy
    dublikat, qolgani esa BOSHQA-BOSHQA savollar.
    """
    result = GateResult("rasm_yagona", "bir rasm - bir savol")
    for row in conn.execute(
        """SELECT image_path, COUNT(*) AS n,
                  GROUP_CONCAT(id) AS idlar
             FROM question_bank_v2
            WHERE image_path IS NOT NULL AND image_path <> ''
            GROUP BY image_path HAVING n > 1
            ORDER BY n DESC LIMIT 20"""
    ):
        result.violations.append(
            f"{row['image_path']} — {row['n']} ta savol: {row['idlar'][:60]}")
    return result


def _gate_qc_consistent(conn: sqlite3.Connection) -> GateResult:
    """qc_passed bo'lishi uchun uchala QC ham 'pass' bo'lishi shart."""
    result = GateResult("qc_consistent", "qc_passed => uchala QC ham pass")
    for row in conn.execute(
        "SELECT id, qc_visual, qc_answer, qc_classify FROM question_bank_v2 "
        "WHERE status = 'qc_passed' AND NOT "
        "(qc_visual = 'pass' AND qc_answer = 'pass' AND qc_classify = 'pass') LIMIT 20"
    ):
        failed = [k for k in ("qc_visual", "qc_answer", "qc_classify") if row[k] != "pass"]
        result.violations.append(f"id={row['id']} — qc_passed, lekin {', '.join(failed)} o'tmagan")
    return result


def _bor_ustun(conn: sqlite3.Connection, nom: str) -> bool:
    return nom in {r[1] for r in conn.execute("PRAGMA table_info(question_bank_v2)")}


def _gate_subject_consistent(conn: sqlite3.Connection) -> GateResult:
    """`subject_id` denormalizatsiya — `topics` bilan mos kelishi shart.

    NULL ham nuqson. Ilgari `IS NOT NULL` sharti bilan chetlab o'tilardi va
    30 ta fizika savoli (`source_kind='muallif'`, id 40350-40379) `subject_id`
    siz qolgani sezilmadi. Oqibati jimgina: `subject.fan(None)` xato beradi,
    fan bo'yicha har qanday so'rov (render papkasi, hisobot, botga eksport)
    bu savollarni ko'rmaydi — savol bankda bor, lekin hech qayerda yo'q.
    """
    result = GateResult("subject_consistent", "subject_id topics bilan mos")
    if not _bor_ustun(conn, "subject_id"):
        return result
    for row in conn.execute(
        """SELECT q.id, q.subject_id, t.subject_id AS mavzu_fani
             FROM question_bank_v2 q JOIN topics t ON t.id = q.topic_id
            WHERE q.subject_id IS NULL OR q.subject_id <> t.subject_id
            LIMIT 20"""
    ):
        holat = "NULL" if row["subject_id"] is None else str(row["subject_id"])
        result.violations.append(
            f"id={row['id']} — subject_id {holat}, "
            f"mavzuniki {row['mavzu_fani']}")
    return result


def _gate_rasm_fan_papkasi(conn: sqlite3.Connection) -> GateResult:
    """Rasm o'z fanining papkasida turishi shart.

    Aks holda uchinchi fan qo'shilganda nomlar chalkashadi va rasm
    boshqa fanning savolida ko'rinib ketishi mumkin.
    """
    result = GateResult("rasm_fan_papkasi", "rasm o'z fan papkasida")
    if not _bor_ustun(conn, "subject_id"):
        return result
    import subject as S

    for row in conn.execute(
        """SELECT id, subject_id, image_path FROM question_bank_v2
            WHERE image_path IS NOT NULL AND image_path <> ''
              AND subject_id IS NOT NULL"""
    ):
        try:
            kutilgan = S.papka(row["subject_id"])
        except S.NomalumFan:
            result.violations.append(
                f"id={row['id']} — noma'lum subject_id {row['subject_id']}")
            continue
        yol = str(row["image_path"]).replace("\\", "/")
        if f"/{kutilgan}/" not in yol:
            result.violations.append(
                f"id={row['id']} — rasm '{kutilgan}' papkasida emas: {yol}")
            if len(result.violations) >= 20:
                break
    return result


def _kutubxona_makroslari() -> set[str]:
    """TikZ kutubxonalarida ta'riflangan makros nomlari.

    Savol chizmani ikki xil yozishi mumkin: to'g'ridan-to'g'ri
    `\\begin{tikzpicture}` yoki kutubxona makrosi orqali
    (`\\shakl{\\grafikXT{...}}`). Ikkinchisida `latex_body` da «tikzpicture»
    so'zi YO'Q — u kompilyatsiya paytida paydo bo'ladi.
    """
    nomlar: set[str] = set()
    naqsh = re.compile(r"newcommand\{\\([a-zA-Z]+)\}")
    for nom in ("umumiy.tex", "asosiy.tex", "fizika.tex"):
        yol = ROOT / "materials" / "tikz" / nom
        if yol.exists():
            nomlar |= set(naqsh.findall(yol.read_text(encoding="utf-8")))
    return nomlar


def _gate_tikz_bor(conn: sqlite3.Connection) -> GateResult:
    """`figure_kind='tikz'` bo'lsa savolda chindan chizma bo'lishi."""
    result = GateResult("tikz_bor", "figure_kind='tikz' => savolda chizma bor")
    makroslar = _kutubxona_makroslari()
    for row in conn.execute(
        """SELECT id, latex_body FROM question_bank_v2
            WHERE figure_kind = 'tikz' AND status = 'qc_passed'
              AND latex_body NOT LIKE '%tikzpicture%'"""
    ):
        body = row["latex_body"] or ""
        ishlatilgan = {m for m in re.findall(r"\\([a-zA-Z]+)", body)} & makroslar
        if not ishlatilgan:
            result.violations.append(
                f"id={row['id']} — tikz deb belgilangan, na tikzpicture, "
                f"na kutubxona makrosi bor")
            if len(result.violations) >= 20:
                break
    return result


def _gate_izotop_shakli(conn: sqlite3.Connection) -> GateResult:
    """Fizika: izotop yozuvi yassilanib qolmaganini tekshiradi.

    Bu STRUKTURAVIY buzilish detektori, mazmun tekshiruvi emas: element
    belgisidan oldin 4+ raqamli yalang'och ketma-ketlik faqat `m:sPre`
    ajratilmaganda paydo bo'ladi (²²⁵₈₈Ra -> «88225Ra»).
    """
    result = GateResult("izotop_shakli", "izotop yozuvi yassilanmagan")
    if not _bor_ustun(conn, "subject_id"):
        return result
    for row in conn.execute(
        """SELECT id, stem_text, options_json FROM question_bank_v2
            WHERE subject_id = 4 AND status = 'qc_passed'"""
    ):
        matn = f"{row['stem_text'] or ''} {row['options_json'] or ''}"
        m = IZOTOP_BUZUQ.search(matn)
        if m:
            result.violations.append(f"id={row['id']} — yalang'och izotop: {m.group(0)!r}")
            if len(result.violations) >= 20:
                break
    return result


def _gate_foiz_qochirilgan(conn: sqlite3.Connection) -> GateResult:
    """`latex_body` da yalang'och `%` yo'qligini tekshiradi.

    LaTeX da `%` — IZOH belgisi: undan keyingi hamma narsa qator oxirigacha
    yutiladi. Variantlar jadvali ikki ustunli bo'lgani uchun bitta yalang'och
    `%` butun bir variantni yo'q qiladi va savol shunday bo'lib bosiladi:
    «A) 60C) 25» — B va D umuman ko'rinmaydi.

    Bu render XATOSI EMAS (xelatex muvaffaqiyatli tugaydi), shuning uchun
    savol `qc_passed` bo'lib toza ko'rinadi va faqat bosilgan rasmga qarab
    sezish mumkin. `grafikli-masala` agenti topgan.
    """
    result = GateResult("foiz_qochirilgan", "latex_body da yalang'och % yo'q")
    for row in conn.execute(
        "SELECT id, latex_body FROM question_bank_v2"
        " WHERE latex_body LIKE '%\\%%' ESCAPE '\\'"
    ):
        # CHIZMA bloki ichidagi `%` — oddiy LaTeX izohi va zararsiz.
        # TikZ/circuitikz kodida izoh yozish normal amaliyot; darvoza
        # ularni nuqson deb ushlab, chizma qo'shayotgan agentlarni
        # to'xtatardi (`chizma-2`, 2026-08-16). O'lchandi: chizma
        # bloklari chiqarib tashlanganda 6 ta «buzilish» ning HAMMASI
        # yo'qoladi, ya'ni ularning bittasi ham haqiqiy emas edi.
        # Savol MATNIDAGI `%` esa nuqsonligicha qoladi — u qator
        # qolganini yutadi va variant jimgina yo'qoladi.
        matn = CHIZMA_BLOK.sub(" ", row["latex_body"] or "")
        if any(YALANGOCH_FOIZ.search(q) for q in matn.splitlines()):
            result.violations.append(f"id={row['id']} — qochirilmagan %")
            if len(result.violations) >= 20:
                break
    return result


def _gate_matn_toza(conn: sqlite3.Connection) -> GateResult:
    """Savol matnida imtihon varaqasining axlati yo'qligini tekshiradi.

    Foydalanuvchi 2026-08-14 da uch buzuq savol ko'rsatdi va ular butun
    sinfni ochdi: PDF korpusida savol matniga qog'oz varaqasiga tegishli
    bo'laklar yopishib qolgan edi — varaqa ko'rsatmasi, muallif/kanal
    imzosi, keyingi bo'limning sarlavhasi, bo'sh javob o'rni.

    Bular render XATOSI BERMAYDI, shuning uchun savol `qc_passed` bo'lib
    toza ko'rinardi — nuqson faqat savolni O'QIGANDA sezilardi. Darvoza
    shu bo'shliqni yopadi.
    """
    result = GateResult("matn_toza", "savol matnida varaqa axlati yo'q")
    for row in conn.execute(
        "SELECT id, stem_text, options_json, latex_body FROM question_bank_v2"
        " WHERE status = 'qc_passed'"
    ):
        matn = f"{row['stem_text'] or ''} {row['options_json'] or ''}"
        # `latex_body` savol RASMIGA render bo'ladi — reklama u yerda
        # qolsa o'quvchi uni rasmda ko'radi. Bu ustun uchun TOR naqsh.
        if REKLAMA_IMZOSI.search(row["latex_body"] or ""):
            result.violations.append(
                f"id={row['id']} — latex_body da reklama imzosi")
            if len(result.violations) >= 20:
                break
            continue
        for nom, naqsh in MATN_AXLATI:
            if naqsh.search(matn):
                result.violations.append(f"id={row['id']} — {nom}")
                break
        if len(result.violations) >= 20:
            break
    return result


def _gate_variant_yutgan(conn: sqlite3.Connection) -> GateResult:
    """Variant keyingi savolni yutmaganligini tekshiradi.

    PDF da oxirgi variant ko'pincha keyingi savolning yoki bo'lim
    sarlavhasining matnini o'ziga tortadi. Variant qiymati «400» o'rniga
    «400 24. Intensivliklari ...» bo'lib qoladi — render xatosi yo'q,
    savol `qc_passed` bo'ladi, lekin variant o'qib bo'lmaydi.
    """
    result = GateResult("variant_yutgan", "variant keyingi savolni yutmagan")
    for row in conn.execute(
        "SELECT id, options_json FROM question_bank_v2"
        " WHERE status = 'qc_passed' AND subject_id = 4"
        " AND options_json IS NOT NULL AND options_json <> ''"
    ):
        try:
            opts = json.loads(row["options_json"])
        except (ValueError, TypeError):
            continue
        if not isinstance(opts, dict):
            continue
        bad = [k for k, v in opts.items()
               if VARIANT_YUTGAN.search(str(v or ""))]
        if bad:
            result.violations.append(
                f"id={row['id']} — variant keyingi savolni yutgan: "
                f"{', '.join(sorted(bad))}")
        if len(result.violations) >= 20:
            break
    return result


def _gate_variant_bosh(conn: sqlite3.Connection) -> GateResult:
    """Variantning QIYMATI bo'sh emasligini tekshiradi.

    `_gate_options_present` variant kaliti borligini tekshiradi; qiymati
    bo'sh bo'lsa ham savol variantli hisoblanardi. PDF da `A) √2` matn
    qatlamida `A) √` bo'lib qoladi (ildiz ostidagi son vektor chizma),
    natijada javob varianti KO'RINMAYDI, lekin savol `qc_passed` bo'ladi.
    """
    result = GateResult("variant_bosh", "variant qiymati bo'sh emas")
    for row in conn.execute(
        "SELECT id, options_json FROM question_bank_v2"
        " WHERE status = 'qc_passed' AND options_json IS NOT NULL"
        " AND options_json <> ''"
    ):
        try:
            opts = json.loads(row["options_json"])
        except (ValueError, TypeError):
            continue
        if not isinstance(opts, dict):
            continue
        bosh = [k for k, v in opts.items()
                if VARIANT_BOSH.match(str(v or ""))
                or VARIANT_OSILGAN.search(str(v or ""))]
        if bosh:
            result.violations.append(
                f"id={row['id']} — variant qiymati bo'sh: {', '.join(sorted(bosh))}")
        if len(result.violations) >= 20:
            break
    return result


def _gate_matn_kesilmagan(conn: sqlite3.Connection) -> GateResult:
    """Savol matni bet kolontituli tufayli KESILMAGANLIGINI tekshiradi.

    PDF da bet raqami savolning o'rtasiga tushganda ajratuvchi savolni shu
    joyda uzib qo'yardi (`tg-34` topdi, `tg-30` tasdiqladi):

        «O'zgarmas tok manbayiga ulangan yassi 44»
        «...suvni 14 min ichida qay- 6»

    Matnning qolgani yo'qoladi, savol yechib bo'lmaydi — lekin render
    xatosi bo'lmagani uchun `qc_passed` bo'lib toza ko'rinardi.

    Yalang'och son bilan tugagan HAR QANDAY matn olinmaydi: fizikada bu
    qonuniy (jadval — «t,°C ρ_{0} 23 20,6 24 21,8»). Sondan oldin defis
    bilan bo'lingan yoki tugallanmagan so'z turishi shart.

    FAQAT fizika (`subject_id = 4`) tekshiriladi. Matematika korpusida bu
    shakl QONUNIY va darvoza 20 ta yolg'on ijobiy bergan edi: «Hisoblang:
    ildiz 3», «...balandligi 9» — matn son bilan tugashi tabiiy, chunki
    u kattalikning o'zi. Nuqson esa PDF bet raqamidan kelib chiqadi va
    matematika DOCX manbalarida umuman uchramaydi.
    """
    result = GateResult("matn_kesilmagan", "savol matni kesilmagan")
    for row in conn.execute(
        "SELECT id, stem_text FROM question_bank_v2"
        " WHERE status = 'qc_passed' AND subject_id = 4"
    ):
        s = (row["stem_text"] or "").strip()
        if not s:
            continue
        if MATN_DEFIS.search(s):
            result.violations.append(f"id={row['id']} — defis bilan uzilgan")
        elif MATN_UZILGAN.search(s):
            result.violations.append(f"id={row['id']} — jumla o'rtasida kesilgan")
        if len(result.violations) >= 20:
            break
    return result


def _gate_defis_birlashgan(conn: sqlite3.Connection) -> GateResult:
    """Jumla o'rtasidagi qator ko'chirish defisi birlashtirilganmi.

    PDF dan matn ajratishda so'z qator oxirida defis bilan bo'linadi.
    Birlashtirilmasa savol matnida `ku- chini` bo'lib qoladi: render
    xatosi yo'q, savol chiroyli bosiladi, lekin so'z buzuq.

    `matn_kesilmagan` bundan farq qiladi — u matn OXIRIDA bet raqami
    tufayli UZILGANINI qidiradi.

    Tuzatishda ikki holat aralashmasin:
      ko'chirish defisi : `ku- chini`   -> `kuchini`   (defis ham ketadi)
      qo'shma so'z      : `ketma- ket`  -> `ketma-ket` (defis qoladi)
    Qaysi biri ekanini manba korpusidagi CHASTOTA hal qiladi — faqat
    «defis + qator uzilishi» ga qarash yetarli emas, chunki qonuniy
    qo'shma so'zlar ham manbada o'z defisida qatordan qatorga ko'chadi
    (`defis-1` topdi, 2026-08-19).
    """
    result = GateResult("defis_birlashgan", "qator ko'chirish defisi birlashgan")
    for row in conn.execute(
        "SELECT id, stem_text, latex_body FROM question_bank_v2"
        " WHERE status = 'qc_passed' AND subject_id = 4"
    ):
        for ustun in ("stem_text", "latex_body"):
            s = (row[ustun] or "")
            m = MATN_DEFIS_ORTA.search(s)
            if not m:
                continue
            if DEFIS_TASHLANGAN.match(s, m.start()):
                continue          # «alfa- va beta-» — qonuniy
            result.violations.append(
                f"id={row['id']} — {ustun} da uzilgan so'z: "
                f"{s[max(0, m.start() - 20):m.end() + 20]!r}")
            break
        if len(result.violations) >= 20:
            break
    return result


def _gate_variant_teng_emas(conn: sqlite3.Connection) -> GateResult:
    """Javob kalitining O'ZI takrorlangan variant bo'lmasin.

    Ikkita varianti matematik jihatdan teng bo'lsa va ULARDAN BIRI
    javob kaliti bo'lsa, savolning ikkita to'g'ri javobi bor — u
    yaroqsiz. Misol: «2,0496 ni mingdan bir xonagacha yaxlitlang»,
    javob A=2,050, lekin C=2,05 ayni son.

    Takrorlangan ikkala variant ham NOTO'G'RI bo'lsa (kosmetik holat)
    savol yechiladi — darvoza uni bloklamaydi, chunki bu savolni
    bankdan chiqarish uchun asos emas. Butun ro'yxat uchun:
        python tools/qbank/variant_teng.py --fan 4

    Nuqson na render xatosi beradi, na boshqa darvozalarga tushadi —
    variantlar bo'sh emas, matn toza, kalit bor. Uni FAQAT qiymatni
    hisoblab solishtirish ushlaydi.
    """
    result = GateResult("variant_teng_emas", "javob kaliti takrorlanmagan")
    try:
        import variant_teng as VT
    except ImportError:
        return result                 # vosita yo'q — darvoza jim o'tadi
    for row in conn.execute(
        "SELECT id, answer_key, options_json FROM question_bank_v2"
        " WHERE status = 'qc_passed' AND subject_id = 4"
        " AND options_json IS NOT NULL AND options_json <> ''"
    ):
        try:
            o = json.loads(row["options_json"])
        except (ValueError, TypeError):
            continue
        if not isinstance(o, dict) or len(o) < 2:
            continue
        juft = VT.teng_juftlar(o)
        if juft and VT.ogirlik(juft, row["answer_key"]) == "halokatli":
            pora = ", ".join("%s=%s" % (a, b) for a, b, _ in juft)
            result.violations.append(
                f"id={row['id']} — javob {row['answer_key']!r} takrorlangan: {pora}")
        if len(result.violations) >= 20:
            break
    return result


def _gate_belgilar_toza(conn: sqlite3.Connection) -> GateResult:
    """Savol matnida o'qib bo'lmaydigan belgi yo'qligini tekshiradi.

    Ba'zi PDF larda shrift xaritasi buzuq va PyMuPDF `�` (almashtirish
    belgisi) yoki xususiy soha glifini qaytaradi. `normalize()` ma'lum
    xaritalarni tuzatadi, lekin hammasini emas. Natijada savol bankka
    shu ko'rinishda kirardi va u YECHIB BO'LMAYDI:
        `v1 = 10 m/s va v2 = 20 km/min` -> `?1 = 10 ?/????2 = 20 ??/ ???`
    Render xatosi bo'lmagani uchun savol `qc_passed` bo'lib toza ko'rinardi
    (`tg-12` topdi).
    """
    result = GateResult("belgilar_toza", "matnda o'qilmaydigan belgi yo'q")
    for row in conn.execute(
        "SELECT id, stem_text, options_json FROM question_bank_v2"
        " WHERE status = 'qc_passed'"
    ):
        matn = f"{row['stem_text'] or ''} {row['options_json'] or ''}"
        if BUZUQ_BELGI.search(matn):
            result.violations.append(f"id={row['id']} — o'qilmaydigan belgi")
            if len(result.violations) >= 20:
                break
    return result


def _gate_chizmaga_murojaat(conn: sqlite3.Connection) -> GateResult:
    """«Rasmda …» deydigan savolda chizma bor-yo'qligini tekshiradi.

    PDF korpusida rasm SAHIFA darajasida turadi, shuning uchun ajratuvchi
    `rasm_bor` ni har doim `False` qiladi va `chizma_kutilmoqda` belgisi
    ishga tushmaydi. Natijada «Rasmda atom energetik sathlari berilgan…»
    kabi savol chizmasiz `qc_passed` bo'lib bankka kirardi — o'quvchi uchun
    yechib bo'lmaydigan savol. Foydalanuvchi shundaylardan uchtasini
    ko'rsatdi (2026-08-14).
    """
    result = GateResult("chizmaga_murojaat", "chizmaga tayangan savolda chizma bor")
    # FAQAT fizika. Matematika korpusida `«grafigi bo'yicha»` qonuniy
    # ibora va o'sha savollarning rasmi `image_path` da saqlanadi,
    # `latex_body` dagi TikZ da emas — `CHIZMA_BOR` uni ko'rmaydi va
    # darvoza 12 ta sog' matematika qatorini yolg'ondan ushlardi.
    # Matematika korpusi muzlatilgan; fizika esa hozir import qilinyapti.
    for row in conn.execute(
        "SELECT id, stem_text, latex_body FROM question_bank_v2"
        " WHERE status = 'qc_passed' AND subject_id = 4"
    ):
        if not CHIZMAGA_MUROJAAT.search(row["stem_text"] or ""):
            continue
        if CHIZMA_BOR.search(row["latex_body"] or ""):
            continue
        result.violations.append(f"id={row['id']} — chizmaga tayanadi, chizma yo'q")
        if len(result.violations) >= 20:
            break
    return result


def _gate_usul_soni(conn: sqlite3.Connection) -> GateResult:
    """Fizika usullari soni xlsx dagi qatorlar sonidan kam bo'lmasligi.

    Nega kerak: `seed_physics_method_types.py` xlsx'ni yagona haqiqat deb
    biladi va xlsx'da yo'q usulni bazadan O'CHIRADI. O'chirishni to'sadigan
    yagona narsa — `lessons.method_type_id` (bazada bunday qator bittagina).
    `name_locked` bu himoyani BERMAYDI: u faqat nom yangilanishini to'sadi.
    """
    result = GateResult("usul_soni", "fizika usullari xlsx bilan mos")
    try:
        import openpyxl
        from migrations.seed_physics_full import XLSX
    except Exception:                                  # noqa: BLE001
        return result
    if not Path(XLSX).exists():
        return result

    # Fizika taksonomiyasi umuman yuklanmagan bazada (masalan test fiksturasi)
    # taqqoslashning ma'nosi yo'q — darvoza jim turadi.
    fizika_mavzulari = conn.execute(
        "SELECT count(*) FROM topics WHERE subject_id = 4").fetchone()[0]
    if not fizika_mavzulari:
        return result

    bazada = conn.execute(
        """SELECT count(*) FROM method_types m JOIN topics t ON t.id = m.topic_id
            WHERE t.subject_id = 4""").fetchone()[0]
    wb = openpyxl.load_workbook(XLSX, read_only=True)
    try:
        xlsx_da = sum(1 for r in list(wb["Misol turlari"].iter_rows(values_only=True))[1:]
                      if r[0] is not None and r[5])
    finally:
        wb.close()

    if bazada < xlsx_da:
        result.violations.append(
            f"bazada {bazada} fizika usuli, xlsx da {xlsx_da} — "
            f"{xlsx_da - bazada} tasi yo'qolgan")
    return result


def _gate_imlo(conn: sqlite3.Connection) -> GateResult:
    """Tarix savollarida normallashtirilmagan belgi yo'qligini tekshiradi.

    FAQAT `subject_id = 5`. Matematika korpusi muzlatilgan va uning
    27 000 qatoriga tegilmaydi (`qoidalar-uch-qatlam` qoidasi); fizika
    esa boshqa manbadan keladi va o'z darvozalariga ega.

    Nuqson sinfi: xelatex bu belgilarni tashlab ketadi, XATO BERMAYDI,
    savol `qc_passed` bo'lib qoladi — nuqson faqat rasmni KO'RGANDA
    seziladi. `latex_body` alohida tekshiriladi, chunki aynan u rasmga
    aylanadi.
    """
    result = GateResult("imlo", "tarix matnida xom apostrof/defis yo'q")
    for row in conn.execute(
        "SELECT id, stem_text, options_json, latex_body FROM question_bank_v2"
        " WHERE subject_id = 5 AND status = 'qc_passed'"
    ):
        for ustun in ("latex_body", "stem_text", "options_json"):
            qiymat = row[ustun] or ""
            for nom, naqsh in IMLO_NUQSONI:
                if naqsh.search(qiymat):
                    result.violations.append(
                        f"id={row['id']} — {ustun} da {nom}")
                    break
            else:
                continue
            break
        if len(result.violations) >= 20:
            break
    return result


def _gate_ijodiy(conn: sqlite3.Connection) -> GateResult:
    """Ijodiy topshiriq MCQ bo'lib bankka kirmaganini tekshiradi.

    Darslik savollarining ~14 foizi ijodiy topshiriq ("hikoya tuzing",
    "Siz uning o'rnida nima qilardingiz?"). Ularning yagona to'g'ri
    javobi yo'q. To'rt variant yasalsa javob MANBADAN emas, modeldan
    chiqadi — bu esa render xatosi bermaydigan, o'qimaguncha
    sezilmaydigan nuqson.

    Ular bankda `status='needs_human'` bo'lib turishi mumkin; darvoza
    faqat `qc_passed` bo'lganini man qiladi.
    """
    result = GateResult("ijodiy", "ijodiy topshiriq MCQ bo'lib o'tmagan")
    for row in conn.execute(
        "SELECT id, stem_text FROM question_bank_v2"
        " WHERE subject_id = 5 AND status = 'qc_passed'"
        " AND COALESCE(answer_kind, 'mcq') = 'mcq'"
    ):
        if IJODIY_TOPSHIRIQ.search(row["stem_text"] or ""):
            result.violations.append(
                f"id={row['id']} — ijodiy topshiriq MCQ qilingan")
        if len(result.violations) >= 20:
            break
    return result


def _gate_pages_finished(conn: sqlite3.Connection, final: bool) -> GateResult:
    """Yakuniy: tugallanmagan bet qolmasligi va har 'skipped' da sabab bo'lishi."""
    result = GateResult("pages_finished", "tugallanmagan bet yo'q, har skipped da sabab bor")
    if not final:
        return result

    row = conn.execute(
        "SELECT count(*) c FROM qbank_pages WHERE status IN ('pending', 'in_progress')"
    ).fetchone()
    if row["c"]:
        result.violations.append(f"{row['c']} bet hali tugallanmagan (pending/in_progress)")

    for row in conn.execute(
        "SELECT source_pdf, page_no FROM qbank_pages "
        "WHERE status = 'skipped' AND (notes IS NULL OR notes = '') LIMIT 20"
    ):
        result.violations.append(
            f"{row['source_pdf']} b{row['page_no']} — sababsiz 'skipped'")
    return result


def scan_forbidden_imports(paths=None) -> list[str]:
    """Pipeline fayllarida tashqi servis importlarini qidiradi."""
    violations: list[str] = []
    pattern = re.compile(
        r"^\s*(?:import|from)\s+(" + "|".join(re.escape(m) for m in FORBIDDEN_IMPORTS) + r")\b",
        re.MULTILINE,
    )
    for target in (paths or SCAN_DIRS):
        target = Path(target)
        files = [target] if target.is_file() else sorted(target.rglob("*.py"))
        for file in files:
            for match in pattern.finditer(file.read_text(encoding="utf-8", errors="replace")):
                violations.append(f"{file}: taqiqlangan import '{match.group(1)}'")
    return violations


def run_all(conn: sqlite3.Connection, image_root: Path = ROOT,
            final: bool = False) -> list[GateResult]:
    conn.row_factory = sqlite3.Row
    results = [
        _gate_rows_complete(conn),
        _gate_taxonomy_present(conn),
        _gate_options_present(conn),
        _gate_images_exist(conn, image_root),
        _gate_rasm_yagona(conn),
        _gate_nazorat_belgisi(conn),
        _gate_qc_consistent(conn),
        # Ko'p fanlilik (fizika importi, 2026-08-13)
        _gate_subject_consistent(conn),
        _gate_rasm_fan_papkasi(conn),
        _gate_tikz_bor(conn),
        _gate_izotop_shakli(conn),
        _gate_foiz_qochirilgan(conn),
        _gate_matn_toza(conn),
        _gate_chizmaga_murojaat(conn),
        _gate_variant_bosh(conn),
        _gate_variant_yutgan(conn),
        _gate_matn_kesilmagan(conn),
        _gate_defis_birlashgan(conn),
        _gate_variant_teng_emas(conn),
        _gate_belgilar_toza(conn),
        # Tarix qatlami (2026-08-26, yangi darsliklar)
        _gate_imlo(conn),
        _gate_ijodiy(conn),
        _gate_usul_soni(conn),
        _gate_pages_finished(conn, final),
    ]
    api = GateResult("no_external_api", "tashqi API importi yo'q", scan_forbidden_imports())
    results.append(api)
    return results


def main(argv: list[str]) -> int:
    final = "--final" in argv
    conn = sqlite3.connect(DB_PATH)
    results = run_all(conn, image_root=ROOT, final=final)
    conn.close()

    failed = 0
    for result in results:
        if result.violations:
            failed += 1
            print(f"FAIL  {result.name}: {result.description}")
            for violation in result.violations[:10]:
                print(f"        {violation}")
            if len(result.violations) > 10:
                print(f"        ... yana {len(result.violations) - 10} ta")
        else:
            print(f"OK    {result.name}")

    if failed:
        print(f"\n{failed} darvoza buzildi — partiya qabul qilinmadi.")
        return 1
    print("\nBarcha darvozalar toza.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
