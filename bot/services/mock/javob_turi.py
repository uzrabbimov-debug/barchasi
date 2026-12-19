# -*- coding: utf-8 -*-
"""Javob turi va unga mos klaviatura — yagona haqiqat manbai.

NEGA ALOHIDA MODUL. Klaviaturani uch joy so'raydi: Mini App (imtihon
ekrani), mutaxassis muharriri (savol yaratayotganda «qanday klaviatura
chiqadi?») va baholash (javobni normallashtirish). Ular uch xil qoidaga
amal qilsa, o'quvchi yozgan javob bilan kalitni solishtirish buziladi:
mutaxassis `2/3` ni kutadi, o'quvchi klaviaturada `0,67` yozadi.

KLAVIATURA FANDAN EMAS, SAVOLDAN KELIB CHIQADI (spetsifikatsiya 12-band).
«Fizika» degani formula klaviaturasi degani emas: fizikaning yopiq
savolida klaviatura umuman kerak emas, «necha yilda?» degan tarix
savolida esa harf emas, raqam kerak. Shuning uchun qaror

    fan + javob_turi

juftligidan chiqadi va `klaviatura()` ning yagona vazifasi shu.

ESKI MOCKLAR. `mock_test_items.answer_type` ustuni yangi va eski
qatorlarda bo'sh. Bo'sh bo'lsa tur `test_kind` dan chiqariladi
(`taxmin()`): Y-1/Y-2 — variantli, O — fanning odatiy ochiq turi.
Shu sababli ustun to'ldirilmagan mock ham yangi ekranda ishlaydi.
"""
from __future__ import annotations

import re
import unicodedata
from typing import Iterable, Optional

# ─────────────────────────── javob turlari ───────────────────────────
#
# Spetsifikatsiya 13-bandidagi ro'yxat. Satr sifatida saqlanadi
# (`VARCHAR`), chunki bazadagi enum keyin yangi tur qo'shishni
# migratsiyaga bog'lab qo'yadi.

SINGLE_CHOICE = "single_choice"
MULTIPLE_CHOICE = "multiple_choice"
INTEGER = "integer"
DECIMAL = "decimal"
FRACTION = "fraction"
NUMERIC_WITH_UNIT = "numeric_with_unit"
MATH_EXPRESSION = "math_expression"
SHORT_TEXT = "short_text"
LONG_TEXT = "long_text"
YEAR = "year"
GENOTYPE = "genotype"
SEQUENCE = "sequence"
MATCHING = "matching"

TURLAR = (
    SINGLE_CHOICE, MULTIPLE_CHOICE, INTEGER, DECIMAL, FRACTION,
    NUMERIC_WITH_UNIT, MATH_EXPRESSION, SHORT_TEXT, LONG_TEXT, YEAR,
    GENOTYPE, SEQUENCE, MATCHING,
)

# Mutaxassis muharririda ko'rinadigan nomlar.
TUR_NOMLARI = {
    SINGLE_CHOICE: "Bitta variant",
    MULTIPLE_CHOICE: "Bir nechta variant",
    INTEGER: "Butun son",
    DECIMAL: "O'nlik son",
    FRACTION: "Oddiy kasr",
    NUMERIC_WITH_UNIT: "Son + birlik",
    MATH_EXPRESSION: "Matematik ifoda",
    SHORT_TEXT: "Qisqa matn",
    LONG_TEXT: "Uzun matn",
    YEAR: "Yil",
    GENOTYPE: "Genotip",
    SEQUENCE: "Ketma-ketlik",
    MATCHING: "Moslashtirish",
}

# Variant tanlanadigan turlar — bularda klaviatura CHIQMAYDI.
TANLOVLI = (SINGLE_CHOICE, MULTIPLE_CHOICE)

# ─────────────────────────── klaviaturalar ───────────────────────────

YOQ = "none"                 # variantli savol — klaviatura kerak emas
RAQAM = "numeric"            # 0-9 va vergul
MATEMATIKA = "math"
FIZIKA = "physics"           # matematika + birliklar
GENETIKA = "genetics"
TARIX = "history"            # raqam + rim raqamlari
MATN = "text"                # oddiy tizim klaviaturasi
ONA_TILI = "uzbek"           # o'zbek harflari + tinish belgilari

KLAVIATURALAR = (YOQ, RAQAM, MATEMATIKA, FIZIKA, GENETIKA, TARIX, MATN,
                 ONA_TILI)

KLAVIATURA_NOMLARI = {
    YOQ: "Klaviatura yo'q",
    RAQAM: "Raqam paneli",
    MATEMATIKA: "Matematika",
    FIZIKA: "Fizika + birliklar",
    GENETIKA: "Genetika",
    TARIX: "Yil / asr",
    MATN: "Oddiy matn",
    ONA_TILI: "O'zbek matni",
}

# Fan kodlari — `subjects.code`.
MATEMATIKA_FAN = "math"
FIZIKA_FAN = "physics"
BIOLOGIYA_FAN = "biology"
TARIX_FAN = "history"
ONA_TILI_FAN = "ona_tili"

# Fanning ochiq savoli uchun odatiy tur (`answer_type` bo'sh bo'lganda).
FAN_ODATIY_TURI = {
    MATEMATIKA_FAN: MATH_EXPRESSION,
    FIZIKA_FAN: NUMERIC_WITH_UNIT,
    BIOLOGIYA_FAN: SHORT_TEXT,
    TARIX_FAN: SHORT_TEXT,
    ONA_TILI_FAN: SHORT_TEXT,
}

# (fan, tur) → klaviatura. Fan aytilmagan holat `None` kalitida.
#
# Jadval ataylab TO'LIQ yozilgan: shart-shartlar ketma-ketligida
# «fizika + integer» kabi juftlik jimgina matematika klaviaturasiga
# tushib ketardi va o'quvchi birlik yozolmasdi.
_JADVAL = {
    MATEMATIKA_FAN: {
        INTEGER: RAQAM,
        DECIMAL: RAQAM,
        YEAR: RAQAM,
        FRACTION: MATEMATIKA,
        MATH_EXPRESSION: MATEMATIKA,
        NUMERIC_WITH_UNIT: MATEMATIKA,
        SEQUENCE: MATEMATIKA,
        MATCHING: MATN,
    },
    FIZIKA_FAN: {
        INTEGER: RAQAM,
        DECIMAL: RAQAM,
        YEAR: RAQAM,
        FRACTION: FIZIKA,
        MATH_EXPRESSION: FIZIKA,
        NUMERIC_WITH_UNIT: FIZIKA,
        SEQUENCE: FIZIKA,
        MATCHING: MATN,
    },
    BIOLOGIYA_FAN: {
        INTEGER: RAQAM,
        DECIMAL: RAQAM,
        FRACTION: RAQAM,
        NUMERIC_WITH_UNIT: RAQAM,
        GENOTYPE: GENETIKA,
        SEQUENCE: GENETIKA,
        MATH_EXPRESSION: MATEMATIKA,
    },
    TARIX_FAN: {
        YEAR: TARIX,
        INTEGER: TARIX,
        DECIMAL: RAQAM,
        SEQUENCE: TARIX,
    },
    ONA_TILI_FAN: {
        SHORT_TEXT: ONA_TILI,
        LONG_TEXT: ONA_TILI,
        SEQUENCE: ONA_TILI,
        MATCHING: ONA_TILI,
    },
}

# Fanga bog'liq bo'lmagan turlar.
_UMUMIY = {
    INTEGER: RAQAM,
    DECIMAL: RAQAM,
    YEAR: RAQAM,
    FRACTION: MATEMATIKA,
    NUMERIC_WITH_UNIT: MATEMATIKA,
    MATH_EXPRESSION: MATEMATIKA,
    GENOTYPE: GENETIKA,
    SHORT_TEXT: MATN,
    LONG_TEXT: MATN,
    SEQUENCE: MATN,
    MATCHING: MATN,
}


def taxmin(test_kind: str, subject_code: Optional[str] = None) -> str:
    """`answer_type` bo'sh bo'lganda turni eski maydonlardan chiqaradi.

    Eski mocklarning barcha qatorida `answer_type` bo'sh: ular
    `test_kind` bilan yashagan. Shu funksiya bo'lmasa eski variant
    yangi ekranda umuman ochilmasdi.
    """
    kind = (test_kind or "").strip().upper()
    if kind.startswith("Y"):
        return SINGLE_CHOICE
    return FAN_ODATIY_TURI.get((subject_code or "").lower(), SHORT_TEXT)


def tur(answer_type: Optional[str], test_kind: str = "",
        subject_code: Optional[str] = None) -> str:
    """Yakuniy javob turi: yozilgani, bo'lmasa taxmin qilingani."""
    nom = (answer_type or "").strip().lower()
    if nom in TURLAR:
        return nom
    return taxmin(test_kind, subject_code)


def klaviatura(subject_code: Optional[str], answer_type: str) -> str:
    """Qaysi klaviatura ochilsin.

    Variantli savolda `none` qaytadi — o'quvchi kartani bosadi,
    hech qanday yozuv maydoni ochilmaydi (22-band).
    """
    if answer_type in TANLOVLI:
        return YOQ
    fan = (subject_code or "").lower()
    jadval = _JADVAL.get(fan) or {}
    return jadval.get(answer_type) or _UMUMIY.get(answer_type, MATN)


def variantlar_soni(test_kind: str) -> int:
    """Yopiq savoldagi variantlar soni (Y-2 da olti)."""
    return 6 if (test_kind or "").strip().upper() == "Y-2" else 4


def variant_harflari(test_kind: str) -> list[str]:
    return list("ABCDEF"[:variantlar_soni(test_kind)])


# ─────────────────────── javobni normallashtirish ───────────────────────
#
# Baholash `mock_engine` da, lekin XOM javobni bir ko'rinishga keltirish
# shu yerda: Mini App ham, bot ham, mutaxassis muharriri ham bitta
# qoidaga amal qilishi kerak.

# Klaviaturadagi «chiroyli» belgilar → kalitdagi oddiy belgilar.
_ALMASHUV = {
    "−": "-", "–": "-", "—": "-",
    "×": "*", "·": "*", "∙": "*",
    "÷": ":", "∶": ":",
    "≤": "<=", "≥": ">=",
    "’": "'", "‘": "'", "ʻ": "'", "ʼ": "'", "`": "'",
    "“": '"', "”": '"',
    ",": ".",
}

# Yuqori indekslar — NFKC dan OLDIN almashtiriladi.
#
# NEGA TARTIB MUHIM. `unicodedata.normalize("NFKC", "m/s²")` «²» ni
# oddiy «2» ga aylantiradi va natija «m/s2» bo'ladi; kalitda esa
# «m/s^2» turadi va javob xato sanalardi. Shuning uchun daraja belgisi
# avval `^2` ga o'giriladi, keyin NFKC qolgan hamma narsani tekislaydi.
_DARAJA = {
    "⁰": "^0", "¹": "^1", "²": "^2", "³": "^3", "⁴": "^4",
    "⁵": "^5", "⁶": "^6", "⁷": "^7", "⁸": "^8", "⁹": "^9",
    "⁻": "^-",
}

# Pastki indekslar (v₀, F₁) — oddiy raqamga. Kalit ham shunday yoziladi.
_INDEKS = {
    "₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4",
    "₅": "5", "₆": "6", "₇": "7", "₈": "8", "₉": "9",
}


def normal(xom: Optional[str], answer_type: str = SHORT_TEXT) -> str:
    """Javobni solishtirish uchun bir ko'rinishga keltiradi.

    Matnli javobda katta-kichik harf va `o'`/`oʻ` farqi yo'qoladi;
    sonli javobda vergul nuqtaga aylanadi. XOM javob O'ZGARMAYDI —
    u `mock_answers.answer_raw` da qanday yozilgan bo'lsa shundoq
    qoladi (15-band: «user yozgan qiymatni o'zgartirma»).
    """
    matn = (xom or "").strip()
    if not matn:
        return ""
    for eski, yangi in _DARAJA.items():
        matn = matn.replace(eski, yangi)
    for eski, yangi in _INDEKS.items():
        matn = matn.replace(eski, yangi)
    matn = unicodedata.normalize("NFKC", matn)

    if answer_type in TANLOVLI:
        # Variantlar: «a, c» → «AC» (tartib muhim emas).
        harflar = sorted({h for h in matn.upper() if h.isalpha()})
        return "".join(harflar)

    for eski, yangi in _ALMASHUV.items():
        matn = matn.replace(eski, yangi)

    if answer_type in (INTEGER, DECIMAL, YEAR, FRACTION, NUMERIC_WITH_UNIT,
                       MATH_EXPRESSION, SEQUENCE):
        matn = re.sub(r"\s+", "", matn)
    else:
        matn = re.sub(r"\s+", " ", matn)

    return matn.lower()


def son_ajrat(xom: str) -> tuple[Optional[float], str]:
    """«9,8 m/s²» → (9.8, "m/s^2"). Son topilmasa (None, xom).

    Birlik ALOHIDA qaytariladi: savolda birlik talab qilinmasa
    (`unit_required=False`) u tashlab yuboriladi va o'quvchi birlik
    yozgani uchun ball yo'qotmaydi (8-band).
    """
    matn = normal(xom, NUMERIC_WITH_UNIT)
    mos = re.match(r"^([+-]?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?)(.*)$", matn)
    if not mos:
        return None, matn
    son_matni, birlik = mos.group(1), mos.group(2).strip()
    try:
        if "/" in son_matni:
            surat, maxraj = son_matni.split("/", 1)
            qiymat = float(surat) / float(maxraj) if float(maxraj) else None
        else:
            qiymat = float(son_matni)
    except (ValueError, ZeroDivisionError):
        return None, matn
    return qiymat, birlik


def birliklar(xom: Optional[str]) -> list[str]:
    """`allowed_units` ustuni: «m/s, km/h» → ['m/s', 'km/h']."""
    return [b.strip() for b in (xom or "").split(",") if b.strip()]


def javoblar_royxati(xom: Optional[str]) -> list[str]:
    """`accepted_answers`: qatorlar yoki `|` bilan ajratilgan variantlar.

    Bir savolning bir necha to'g'ri yozilishi bo'ladi: «Amir Temur»,
    «Amir Temur (Tamerlan)», «Temur». Ekspert ularni shu ustunga
    yozadi va hech biri xato sanalmaydi.
    """
    matn = (xom or "").replace("|", "\n")
    return [q.strip() for q in matn.splitlines() if q.strip()]


def mos_keladimi(javob: Optional[str], kalit: Optional[str], *,
                 answer_type: str = SHORT_TEXT,
                 qoshimcha: Optional[Iterable[str]] = None,
                 unit_required: bool = False,
                 tolerance: Optional[float] = None) -> bool:
    """Javob kalitga mos keldimi.

    `tolerance` — sonli javobda ruxsat etilgan chetlanish (masalan
    0.01). Fizikada bu shart: `g=9.8` va `g=9,80` bir xil javob.
    """
    if not (javob or "").strip():
        return False

    variantlar = [kalit] + list(qoshimcha or [])
    kutilganlar = [normal(k, answer_type) for k in variantlar if (k or "").strip()]
    if not kutilganlar:
        return False

    berilgan = normal(javob, answer_type)
    if berilgan in kutilganlar:
        return True

    if answer_type in (INTEGER, DECIMAL, FRACTION, NUMERIC_WITH_UNIT, YEAR):
        son, birlik = son_ajrat(javob)
        if son is None:
            return False
        for k in variantlar:
            kalit_soni, kalit_birligi = son_ajrat(k or "")
            if kalit_soni is None:
                continue
            if unit_required and kalit_birligi and birlik != kalit_birligi:
                continue
            chek = tolerance if tolerance is not None else 0.0
            if abs(son - kalit_soni) <= chek:
                return True
    return False
