# -*- coding: utf-8 -*-
"""Mock test dvigateli — rasmiy ball, javob solishtirish va natija tahlili.

Nega alohida servis. Raqobatchi botlar "13 ta to'g'ri, 42 ta noto'g'ri"
deydi va shu bilan tugaydi. O'quvchi esa uchta boshqa savolga javob
qidiradi: **necha ball oldim**, **sertifikat darajasiga yetdimmi**,
**endi nimani o'qiyman**. Uchalasi ham xom "to'g'ri soni" dan chiqmaydi —
pozitsiya og'irligi, bo'lim kesimi va vaqt kerak. Shu hisob-kitob mana
shu faylda, handler'da emas: u yerda test yozib bo'lmaydi.

Uchta qat'iy qoida:

1. **Javobsiz ≠ noto'g'ri.** Uch holat saqlanadi: to'g'ri / noto'g'ri /
   javobsiz. Bo'sh qoldirilgan pozitsiyani "xato" deb sanash o'quvchiga
   o'zi haqida yolg'on rasm beradi.
2. **Ball pozitsiyadan olinadi**, foizdan emas. 1,3 ballik savolni
   yechish 2,2 ballik savolni yechish bilan teng emas.
3. **Xato sababi taxmin qilinadi, hukm qilinmaydi.** Tasnif vaqt va
   naqshga asoslanadi; ishonch past bo'lsa "aniqlanmadi" deyiladi.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

# ---------------------------------------------------------------------------
# Rasmiy baholash shkalasi:  θ  →  T-ball  →  daraja  →  OTM balli
# ---------------------------------------------------------------------------
# Milliy Sertifikatda xom ball to'g'ridan-to'g'ri darajaga aylanmaydi.
# Yo'l uch qadamli:
#
#   1. Rasch (1PL) modeli javoblardan qobiliyat θ ni chiqaradi. Savolning
#      qiyinligi oldindan emas, o'sha savolni ishlagan barcha talabgorlar
#      statistikasidan aniqlanadi (`rasch.py`).
#   2. θ guruh ichida standartlashtiriladi:
#          Z = (θ − μ) / σ          T = 50 + 10·Z
#      Ya'ni o'rtacha natija ≈ 50 T-ball, bir standart og'ish yuqorisi ≈ 60.
#   3. Daraja va OTM balli T-balldan olinadi.
#
# Shuning uchun savolga OLDINDAN qat'iy ball yozib qo'yib bo'lmaydi:
# 1,3 / 2,2 / 3,2 — bu MS strukturasining og'irligi, talabgorning balli
# emas.

# T-ball chegaralari (rasmiy jadval)
DARAJALAR: list[tuple[float, str]] = [
    (70.0, "A+"),
    (65.0, "A"),
    (60.0, "B+"),
    (55.0, "B"),
    (50.0, "C+"),
    (46.0, "C"),
]
DARAJA_YOQ = "—"

# A va A+ uchun fan bo'yicha eng yuqori ball beriladi; qolganlari
# proporsional: T × maks / 65.
OTM_ETALON = 65.0

# Fan bo'yicha OTM maksimal balli (blok bo'yicha)
OTM_MAKS = {"1-fan": 93.0, "2-fan": 63.0}

# T-ball guruh statistikasidan chiqadi. Guruh kichik bo'lsa μ va σ
# ishonchsiz — natija «taxminiy» deb belgilanadi va shu taxmin uchun
# quyidagi taqsimot qabul qilinadi (foizda o'rtacha 50, og'ish 15).
GURUH_MIN = 15
TAXMIN_ORTACHA_FOIZ = 50.0
TAXMIN_OGISH_FOIZ = 15.0


def t_ball(theta: float, mu: float, sigma: float) -> float:
    """Qobiliyatni (θ) T-ballga o'tkazadi: T = 50 + 10·(θ−μ)/σ."""
    if not sigma:
        return 50.0
    return round(50.0 + 10.0 * (theta - mu) / sigma, 1)


def t_ball_taxminiy(percent: float) -> float:
    """Guruh yig'ilmaguncha foizdan taxminiy T-ball.

    Bu RASMIY ball emas: guruh o'rtachasi 50%, og'ishi 15% deb qabul
    qilinadi. Natijada ko'rsatilganda «taxminiy» deb belgilanishi shart —
    o'quvchi buni sertifikat balli deb o'ylab qolmasin.
    """
    return round(50.0 + 10.0 * (percent - TAXMIN_ORTACHA_FOIZ)
                 / TAXMIN_OGISH_FOIZ, 1)


def daraja(t: float) -> str:
    """T-balldan sertifikat darajasi. 46 dan past — sertifikat berilmaydi."""
    for chegara, nom in DARAJALAR:
        if t >= chegara:
            return nom
    return DARAJA_YOQ


def keyingi_daraja(t: float) -> Optional[tuple[str, float]]:
    """Keyingi darajaga necha T-ball yetishmayotgani (A+ bo'lsa None)."""
    for chegara, nom in reversed(DARAJALAR):
        if t < chegara:
            return nom, round(chegara - t, 1)
    return None


def otm_ball(t: float, maks: float) -> float:
    """Sertifikat T-ballidan OTM kirish balli.

    A+ va A (T ≥ 65) — fan bo'yicha maksimal ball. Quyi darajalar
    proporsional: T × maks / 65, lekin maksimaldan oshmaydi. Sertifikat
    bo'lmasa (T < 46) — 0.
    """
    if daraja(t) == DARAJA_YOQ:
        return 0.0
    return round(min(maks, t * maks / OTM_ETALON), 2)


def yozma_75(ball24: float) -> float:
    """Yozma ishning 24 ballik bahosini 75 ballik shkalaga o'tkazadi.

    Jadval qoidasi: 24 → 75 va har 0,5 ball kamayganda 75-ballik 1 ga
    kamayadi (23,5 → 74 … 0,5 → 28). Nol — nol.
    """
    if ball24 <= 0:
        return 0.0
    return round(27.0 + 2.0 * ball24, 2)


def til_yakuniy(test_t: float, ball24: float) -> float:
    """Til va adabiyot fanlari: (test balli + yozma ish balli) / 2."""
    return round((test_t + yozma_75(ball24)) / 2, 2)


# ---------------------------------------------------------------------------
# Ball va kalit tahlili
# ---------------------------------------------------------------------------

def ball_qismlari(ball_str: str) -> list[tuple[str, float]]:
    """Pozitsiya ballini qismlarga ajratadi.

    "1,3"      -> [("", 1.3)]                  yopiq savol
    "2,2"      -> [("", 2.2)]
    "1,5+1,7"  -> [("a", 1.5), ("b", 1.7)]     ochiq savol, ikki bo'lak
    """
    if not ball_str:
        return [("", 0.0)]
    bolaklar = [b.strip().replace(",", ".") for b in str(ball_str).split("+")]
    qiymatlar = []
    for b in bolaklar:
        try:
            qiymatlar.append(float(b))
        except ValueError:
            qiymatlar.append(0.0)
    if len(qiymatlar) == 1:
        return [("", qiymatlar[0])]
    nomlar = ["a", "b", "c", "d"]
    return [(nomlar[i], q) for i, q in enumerate(qiymatlar)]


BOLAK_NOMLARI = ["a", "b", "c", "d"]


def qismlar(test_kind: str, answer_key: str = "", ball_str: str = "",
            band_count: int = 0) -> list[str]:
    """Topshiriqning baholanadigan bo'laklari: [""] yoki ["a", "b"].

    Ustuvorlik ATAYLAB kalitdan boshlanadi. Baholashda `kalit.get(part)`
    ishlaydi — ya'ni kalit qanday bo'lingan bo'lsa, pozitsiya ham xuddi
    shunday bo'linishi SHART. Ilgari bo'laklar `ball` satridan olinardi
    ("1,5+1,7" -> a, b) va bu ikki manba edi: ball bo'sh bo'lsa pozitsiya
    `part=""` bo'lib qolar, kalitda esa faqat `a`/`b` bo'lar — natijada
    `kalit.get("")` hech nima topmay, BUTUN ochiq bo'lim jimgina nolga
    aylanardi (javobsiz emas, «xato» deb). Shu xato uchun manba bitta
    qoldirildi.

    Zanjir:
      1) kalit          — `kalit_qismlari` nomlangan bo'lak bersa;
      2) band_count     — kalit hali kiritilmagan oraliq uchun kesh;
      3) ball satri     — eski qatorlar ("1,5+1,7");
      4) zaxira         — yopiqda [""], ochiqda ["a"].

    Ochiq savol hech qachon [""] qaytarmaydi: bo'sh bo'lak nomi kalitga
    hech qachon tushmaydi.
    """
    yopiq = test_kind in ("Y-1", "Y-2")
    if yopiq:
        return [""]

    # 1) kalit — FAQAT haqiqiy `a)`/`b)` belgilari topilganda.
    # `kalit_qismlari` belgisiz kalitni butunlay `a` ga beradi; o'sha
    # zaxirani bu yerda ishlatib bo'lmaydi, aks holda kalit hali
    # kiritilmagan (bo'sh) savol ham «bitta bandli» ko'rinib qolardi va
    # band_count ham, eski ball ham e'tibordan chetda qolardi.
    nomlangan = sorted({m.group(1) for m in _QISM_RE.finditer(answer_key or "")})
    if nomlangan:
        return nomlangan

    # 2) band_count
    if band_count and band_count > 1:
        return BOLAK_NOMLARI[:min(band_count, len(BOLAK_NOMLARI))]

    # 3) eski ball satri
    bolaklar = [p for p, _b in ball_qismlari(ball_str) if p]
    if bolaklar:
        return bolaklar

    # 4) zaxira — ochiq savolda bitta nomlangan bo'lak
    return ["a"]


def pozitsiya_ogirligi(ball_str: str, part: str) -> float:
    """Pozitsiyaning og'irligi. Ball yozilmagan bo'lsa 1,0.

    NEGA teng. Rasmiy imtihonda savolga oldindan ball yozilmaydi — baho
    Rasch shkalasida (T-ball) beriladi. Bizda ham og'irlik endi faqat
    «nechta pozitsiya to'g'ri» hisobining birligi. Eski mocklarda yozilgan
    ball saqlanadi, aks holda o'sha urinishlarning tarixiy natijasi
    o'zgarib ketardi.
    """
    if not ball_str:
        return 1.0
    xarita = dict(ball_qismlari(ball_str))
    qiymat = xarita.get(part)
    if qiymat is None:
        # Bo'lak ballda yo'q (kalit ballga qaraganda ko'proq bo'lak bergan).
        return 1.0
    return qiymat if qiymat > 0 else 1.0


def qism_nomuvofiqligi(test_kind: str, answer_key: str = "", ball_str: str = "",
                       band_count: int = 0) -> Optional[str]:
    """Kalit va ball bo'laklari mos kelmasa — admin uchun ogohlantirish.

    Baholashga TA'SIR QILMAYDI: `qismlar()` doim kalitni tanlaydi. Bu
    faqat ziddiyat jimgina yutilmasligi uchun.
    """
    if test_kind in ("Y-1", "Y-2"):
        return None
    kalitdan = [p for p in kalit_qismlari(answer_key, test_kind) if p]
    balldan = [p for p, _b in ball_qismlari(ball_str) if p]
    if not kalitdan or not balldan:
        return None
    if sorted(kalitdan) != sorted(balldan):
        return (f"kalitda {len(kalitdan)} ta bo'lak ({', '.join(sorted(kalitdan))}), "
                f"ballda {len(balldan)} ta ({', '.join(sorted(balldan))}) — "
                f"kalit bo'yicha baholanadi")
    return None


_QISM_RE = re.compile(r"([abcd])\)\s*(.*?)(?=;\s*[abcd]\)|$)", re.S)


def kalit_qismlari(answer_key: str, test_kind: str) -> dict[str, str]:
    """Kalitni qismlarga ajratadi.

    Yopiq savol:  "A"                              -> {"": "A"}
    Ochiq savol:  "a) $3$; b) $x=\\pi n$"          -> {"a": "$3$", "b": "$x=\\pi n$"}

    Ochiq savolda `a)`/`b)` belgisi topilmasa, butun kalit `a` ga
    beriladi — noto'g'ri bo'lingan kalitdan ko'ra to'liq kalit yaxshi.
    """
    kalit = (answer_key or "").strip()
    if test_kind in ("Y-1", "Y-2"):
        return {"": kalit.upper()[:1]}

    topilgan = {m.group(1): m.group(2).strip().rstrip(";").strip()
                for m in _QISM_RE.finditer(kalit)}
    if topilgan:
        return topilgan
    return {"a": kalit}


# ---------------------------------------------------------------------------
# Kalitni ommaviy kiritish (admin)
# ---------------------------------------------------------------------------
# Admin 45 ta javobni bittalab kiritsa, bu 45 ta xabar va 45 ta xato
# imkoniyati. Shuning uchun kalit BITTA xabarda qabul qilinadi va yozuv
# shakli erkin — quyidagilarning hammasi ishlaydi:
#
#     1A 2B 3C 4D                     (raqam + harf)
#     1-A, 2-B; 3) C                  (ajratgichlar aralash)
#     ABCDABCD…                       (faqat harflar — pozitsiya bo'yicha)
#     36a) 3; 36b) 4/pi               (ochiq savol bo'laklari)
#     36a 3                           (qavssiz)
#
# Natija tekshirilmasdan saqlanmaydi: chaqiruvchi avval jadvalni
# ko'rsatadi, admin tasdiqlaydi.

# Ochiq savol yozuvi: slot + bo'lak harfi SHART (`36a) 3`).
# Bo'lak harfisiz `36 12` yozuvi ikki xil o'qiladi — 36-savolning javobi 12
# mi yoki 12-savolning javobi mi — shuning uchun qabul qilinmaydi.
# Ochiq savol BELGISI (`36a)`, `36a`, `36a.`). Javobning o'zi belgidan
# keyingi matn: u keyingi belgigacha davom etadi. Javob `;` bilan
# tugatilishi mumkin, lekin `;` javob ICHIDA ham uchraydi — oraliqda
# (`[-3;-2]`). Shuning uchun `;` faqat javob oxiridan kesiladi, o'rtasidan
# emas: aks holda `[-3;-2] va [2;3]` javobi `[-3` bo'lib qolardi.
_OCHIQ_BELGI_RE = re.compile(
    r"(?<![a-zA-Z\d])(\d{1,3})\s*([a-d])\s*[\).:\-–—]?\s*")

# Yopiq savol yozuvi: slot + bitta harf (A–F)
_YOPIQ_RE = re.compile(r"(?<![a-zA-Z\d])(\d{1,3})\s*[\).:\-–—]?\s*([A-Fa-f])(?![a-zA-Z])")


def kalitlarni_ajrat(matn: str, jami: int = 0) -> dict[tuple[int, str], str]:
    """Erkin yozilgan kalit matnidan {(slot, part): javob} yasaydi.

    `jami` — kutilayotgan yopiq savollar soni; faqat «harflar ketma-ketligi»
    shaklini aniqlashda ishlatiladi.
    """
    xom = (matn or "").strip()
    if not xom:
        return {}

    # 1-shakl: faqat harflar ketma-ketligi (raqamsiz) — pozitsiya bo'yicha
    faqat_harf = re.sub(r"[\s,;.]", "", xom)
    if faqat_harf and not any(ch.isdigit() for ch in faqat_harf) \
            and all(ch.upper() in "ABCDEF" for ch in faqat_harf):
        return {(i + 1, ""): ch.upper() for i, ch in enumerate(faqat_harf)}

    natija: dict[tuple[int, str], str] = {}

    # 2-shakl: butun matn «raqam + harf» juftliklaridan iborat bo'lsa —
    # bu faqat yopiq savollar. Bu tekshiruv birinchi bo'lishi shart:
    # `1a 2b` da `a` javob harfi, ochiq savol bo'lagi emas.
    yopiq = list(_YOPIQ_RE.finditer(xom))
    qoplangan = sum(m.end() - m.start() for m in yopiq)
    ajratgichsiz = len(re.sub(r"[\s,;.\)\(\-–—:]", "", xom))
    if yopiq and qoplangan >= ajratgichsiz:
        return {(int(m.group(1)), ""): m.group(2).upper() for m in yopiq}

    # 3-shakl: ochiq savol bo'laklari. Avval shular olinadi va matndan
    # kesiladi — aks holda javobdagi son ("36a) 12") keyingi savol raqami
    # bo'lib o'qilib ketadi.
    belgilar = list(_OCHIQ_BELGI_RE.finditer(xom))
    qoldiq = []
    oxirgi = 0
    for i, m in enumerate(belgilar):
        chegara = belgilar[i + 1].start() if i + 1 < len(belgilar) else len(xom)
        qiymat = xom[m.end():chegara].strip().rstrip(";,").strip()
        if qiymat:
            natija[(int(m.group(1)), m.group(2).lower())] = qiymat
            qoldiq.append(xom[oxirgi:m.start()])
            oxirgi = chegara
    qoldiq.append(xom[oxirgi:])

    # 4-shakl: qolgan matndan yopiq savollar
    for m in _YOPIQ_RE.finditer(" ".join(qoldiq)):
        natija[(int(m.group(1)), "")] = m.group(2).upper()

    return natija


def kalitni_yig(ajratilgan: dict[tuple[int, str], str], slot_no: int,
                test_kind: str) -> Optional[str]:
    """Ajratilgan kalitlardan bitta slotning `answer_key` satrini yasaydi.

    Yopiq savol -> "A"; ochiq savol -> "a) 3; b) 4/pi" (dvigatel
    tushunadigan shakl).
    """
    if test_kind in ("Y-1", "Y-2"):
        qiymat = ajratilgan.get((slot_no, "")) or ajratilgan.get((slot_no, "a"))
        return qiymat.upper()[:1] if qiymat else None

    bolaklar = []
    for part in ("a", "b", "c", "d"):
        qiymat = ajratilgan.get((slot_no, part))
        if qiymat:
            bolaklar.append(f"{part}) {qiymat}")
    if not bolaklar:
        yolgiz = ajratilgan.get((slot_no, ""))
        return f"a) {yolgiz}" if yolgiz else None
    return "; ".join(bolaklar)


# ---------------------------------------------------------------------------
# Javob normallashtirish
# ---------------------------------------------------------------------------
# Ochiq savolda o'quvchi javobni har xil yozadi: 4/pi, 4/π, \dfrac{4}{\pi}.
# Uchalasi ham bir xil javob. Qat'iy matn solishtirish o'quvchini haqsiz
# jazolaydi — shuning uchun avval umumiy shaklga keltiriladi.

_MAKROS = [
    (r"\\d?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"(\1)/(\2)"),
    (r"\\d?frac\s*(\d)\s*(\d)", r"(\1)/(\2)"),
    (r"\\sqrt\s*\[\s*(\d+)\s*\]\s*\{([^{}]*)\}", r"root\1(\2)"),
    (r"\\sqrt\s*\{([^{}]*)\}", r"sqrt(\1)"),
    (r"\\sqrt\s*(\d+)", r"sqrt(\1)"),
    (r"\\(?:cdot|times)", "*"),
    (r"\\pi", "pi"),
    (r"\\infty", "inf"),
    (r"\\pm", "+-"),
    (r"\\mathbb\s*\{([^{}]*)\}", r"\1"),
    (r"\\text\s*\{([^{}]*)\}", r"\1"),
    (r"\\left|\\right", ""),
    (r"\\in\b", " in "),
    (r"\\ ", " "),
    (r"\\[,;:!]", ""),               # LaTeX yupqa bo'shliqlari: \, \; \: \!
    (r"\\q?quad", " "),
]

_UNICODE_ALMASHUV = {
    "π": "pi", "√": "sqrt", "∞": "inf", "±": "+-", "·": "*", "×": "*", "∙": "*",
    "−": "-", "–": "-", "—": "-", "≤": "<=", "≥": ">=", "∈": " in ",
    "’": "'", "‘": "'", "“": '"', "”": '"',
}


_USTKI = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")


def normallash(javob: str) -> str:
    """Javobni solishtirishga yaroqli umumiy shaklga keltiradi."""
    if javob is None:
        return ""
    s = str(javob).strip()

    # Ustki indeks darajasi: «10⁻¹⁹» -> «10^-19», «mc²» -> «mc^2».
    s = re.sub(r"[⁻⁺]?[⁰¹²³⁴⁵⁶⁷⁸⁹]+", lambda m: "^" + m.group().translate(_USTKI), s)

    for belgi, orin in _UNICODE_ALMASHUV.items():
        s = s.replace(belgi, orin)

    s = s.replace("$", " ")
    for naqsh, orin in _MAKROS:
        s = re.sub(naqsh, orin, s)

    # Qolgan LaTeX buyruqlari va qavslar
    s = re.sub(r"\\[a-zA-Z]+", " ", s)
    s = s.replace("{", "(").replace("}", ")")

    # "x = 5" -> "5": o'zgaruvchi nomi javobning bir qismi emas
    s = re.sub(r"^\s*[a-zA-Z]\s*=\s*", "", s)

    # O'nlik vergul -> nuqta (1,5 -> 1.5). Ro'yxatdagi vergulga tegilmaydi.
    s = re.sub(r"(?<=\d),(?=\d)", ".", s)

    # Ro'yxat ajratgichi "|" — oraliq ichidagi ";" bilan aralashmasin
    # ([-3;-2] bitta oraliq, ikkita javob emas).
    s = re.sub(r"\s+va\s+", "|", s)
    s = s.replace(",", ";")

    # Apostrof butunlay olib tashlanadi. O'zbek matnida u to'rt xil
    # yoziladi (' ʻ ʼ ‘) va klaviaturaga qarab o'zgaradi; ba'zi o'quvchi
    # umuman yozmaydi. «Qo'rg'oshin», «Qoʻrgʻoshin» va «Qorgoshin» —
    # bitta javob. Formulada apostrof ma'no tashimaydi, ya'ni bu
    # matematik javobga zarar qilmaydi.
    s = re.sub(r"['‘’ʻʼ`´]", "", s)
    s = re.sub(r"[\s]+", "", s).lower()
    s = s.rstrip(".;")
    return s


def _songa(s: str) -> Optional[float]:
    """Oddiy arifmetik ifodani songa aylantiradi (butun/kasr/ildiz/pi).

    `eval` ishlatilmaydi — faqat oq ro'yxatdagi belgilar qoldiriladi.
    """
    if not s:
        return None
    ifoda = s.replace("pi", "(3.141592653589793)")
    ifoda = re.sub(r"sqrt\(([^()]*)\)", r"((\1)**0.5)", ifoda)
    ifoda = re.sub(r"root(\d)\(([^()]*)\)", r"((\2)**(1.0/\1))", ifoda)
    # O'nlik daraja: «1.98*10^(-19)», «10^-19» -> e-yozuv. Faqat 10 asosi va
    # uch xonali ko'rsatkich — qolgan `^` son deb o'qilmaydi («9^9^9» kabi
    # ifoda hisoblashni osib qo'ymasin).
    ifoda = re.sub(r"(\d+(?:\.\d+)?)\*10\^\(?([+-]?\d{1,3})\)?", r"(\1e\2)", ifoda)
    ifoda = re.sub(r"(?<![\d.])10\^\(?([+-]?\d{1,3})\)?", r"(1e\1)", ifoda)
    faqat_belgi = re.sub(r"\d+(?:\.\d+)?e[+-]?\d{1,3}", "0", ifoda or "")
    if not re.fullmatch(r"[0-9+\-*/().% ]+", faqat_belgi):
        return None
    if "**" in s:
        return None
    try:
        # «500(300)» kabi ifoda kompilyatsiyada `SyntaxWarning` beradi
        # (chaqiruvga o'xshaydi). Natija baribir `TypeError` bo'lib
        # tutiladi, ogohlantirish esa logni ko'mib tashlaydi.
        import warnings

        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            qiymat = eval(ifoda, {"__builtins__": {}}, {})  # noqa: S307 — oq ro'yxat tekshirildi
        return float(qiymat)
    except Exception:
        return None


def _sonlar_teng(javob: float, kalit: float) -> bool:
    """Nisbiy xatolik bilan solishtirish.

    Absolyut `|a−b| < 1e-6` fizikada ishlamaydi: 10⁻¹⁹ J kalitga har qanday
    kichik son, hatto 0 ham «to'g'ri» o'tardi. Nisbiy chegara 2·10⁻⁶ olti
    xonali o'nlik yozuvni (0,333333 ≈ 1/3) qabul qiladi, yaxlitlanganini
    (1,89 ≈ 1,8856) esa yo'q.
    """
    if javob == kalit:
        return True
    if kalit == 0:
        return abs(javob) < 1e-9
    return abs(javob - kalit) <= 2e-6 * max(abs(javob), abs(kalit))


def javob_togrimi(foydalanuvchi: Optional[str], kalit: str) -> bool:
    """Javob kalitga mos keladimi.

    Uch bosqich: aynan moslik -> sonli tenglik -> ko'p qismli javobda
    tartibdan qat'i nazar moslik (masalan "[-3;-2] va [2;3]").
    """
    if foydalanuvchi is None or str(foydalanuvchi).strip() == "":
        return False

    a = normallash(foydalanuvchi)
    b = normallash(kalit)
    if not a or not b:
        return False
    if a == b:
        return True

    sa, sb = _songa(a), _songa(b)
    if sa is not None and sb is not None:
        return _sonlar_teng(sa, sb)

    qa, qb = _royxat(a), _royxat(b)
    if qa is not None and qb is not None and qa == qb:
        return True

    return False


def _royxat(s: str) -> Optional[set[str]]:
    """Ko'p javobli qatorni to'plamga ajratadi (tartib muhim emas).

    "|" — ro'yxat ajratgichi ("va"dan). Qavs yo'q bo'lsa ";" ham ajratadi;
    qavs bo'lsa ";" oraliq ichidagi ajratgich hisoblanadi va tegilmaydi.
    """
    if "|" in s:
        return {q for q in s.split("|") if q}
    if ";" in s and "[" not in s and "(" not in s:
        return {q for q in s.split(";") if q}
    return None


# ---------------------------------------------------------------------------
# Mavzu oqimidagi ochiq javob
# ---------------------------------------------------------------------------
# Mock varaqasida o'quvchi javobni KATAKCHAGA yozadi va ko'p qismli savol
# «a)» va «b)» pozitsiyalariga ajratilgan holda keladi. Mavzu oqimida esa
# bitta chat xabari bor, kalit bo'lsa kitobdan qanday ko'chirilgan bo'lsa
# shundayligicha turadi:
#
#     "$AC=900$ cm"            — kattalik nomi va o'lchov birligi bilan
#     "$AC=1000$ cm yoki ..."  — bir nechta to'g'ri javob
#     "a) 10 m/s; b) 120 m"    — ikki qismli javob
#
# O'quvchi bularning hech qaysisini aynan takrorlamaydi: u «900» deb
# yozadi. `javob_togrimi` bunday javobni XATO deb hisoblardi. Quyidagi
# solishtiruv shu farqni yopadi — mock baholashiga tegmasdan, chunki
# u yerda javob shakli qat'iy va yumshatish ball o'g'irlashi mumkin.

# Uzunligi bo'yicha kamayish tartibida: "m/s^2" "m" dan oldin
# tekshirilishi shart.
_BIRLIKLAR = tuple(sorted(
    ("m/s^2", "m/s2", "m/s", "km/soat", "km/h", "cm^2", "cm^3", "m^2", "m^3",
     "mm", "cm", "sm", "km", "m", "kg", "mg", "g", "s", "min", "soat", "kun",
     "n", "j", "kj", "w", "kw", "v", "mv", "kv", "a", "ma", "k", "hz", "pa",
     "ml", "l", "mol", "om", "ev", "gradus", "daraja", "ta", "dona", "marta",
     "ball", "foiz", "%"),
    key=len, reverse=True))


def _birliksiz(s: str) -> tuple[str, str]:
    """Normallashgan javobni (qiymat, o'lchov birligi) ga ajratadi."""
    for birlik in _BIRLIKLAR:
        if s.endswith(birlik) and len(s) > len(birlik):
            return s[:-len(birlik)].rstrip("*"), birlik
    return s, ""


def _nomsiz(s: str) -> str:
    """Boshidagi kattalik nomini oladi: "ac=900cm" -> "900cm"."""
    return re.sub(r"^[a-z][a-z0-9_]*=", "", s)


def _bir_javob(a: str, b: str) -> bool:
    """Bitta qiymatni nom va birlikka bag'rikenglik bilan solishtiradi."""
    a, b = _nomsiz(a), _nomsiz(b)
    if a and a == b:
        return True
    qa, ba = _birliksiz(a)
    qb, bb = _birliksiz(b)
    # Ikkalasida ham birlik bor, lekin ular boshqa — javob ham boshqa
    # («900 cm» va «900 m» bir xil emas). Faqat bir tomonda bo'lsa,
    # o'quvchi birlikni yozmagan deb qaraymiz.
    if ba and bb and ba != bb:
        return False
    sa, sb = _songa(qa), _songa(qb)
    if sa is not None and sb is not None:
        return _sonlar_teng(sa, sb)
    return bool(qa) and qa == qb


def _qismlar(s: str) -> Optional[list[str]]:
    """"a)10m/s;b)120m" -> ["10m/s", "120m"]. Oraliqqa tegilmaydi."""
    if "[" in s or "(" in s or ";" not in s:
        return None
    bolaklar = [re.sub(r"^[a-z]\)", "", q) for q in s.split(";") if q]
    return bolaklar if len(bolaklar) > 1 else None


def ochiq_javob_togrimi(foydalanuvchi: Optional[str], kalit: str) -> bool:
    """Mavzu oqimidagi yozma javob kalitga mos keladimi."""
    if javob_togrimi(foydalanuvchi, kalit):
        return True

    a, b = normallash(foydalanuvchi), normallash(kalit)
    if not a or not b:
        return False

    # Kalitda bir nechta to'g'ri javob: «... yoki ...»
    for bolak in b.split("yoki"):
        if bolak and _bir_javob(a, bolak):
            return True

    qa, qb = _qismlar(a), _qismlar(b)
    if qa and qb and len(qa) == len(qb):
        return all(_bir_javob(x, y) for x, y in zip(qa, qb))
    return False


# ---------------------------------------------------------------------------
# Natija
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Ochiq savolda ism-familiya
# ---------------------------------------------------------------------------
# Kalit «I.Karimov», o'quvchi «Islom Karimov» deb yozadi; kalit «Muzaffar»,
# o'quvchi «Amir Muzaffar». Ikkalasi ham to'g'ri javob, lekin qat'iy
# solishtiruv ularni xato deb hisoblardi. Yumshatish faqat shu ikki holat
# uchun: ismning bosh harfi <-> to'liq ism va oldidagi unvon. Boshqa
# ortiqcha so'z («Buxoro amirligi») qabul qilinmaydi.

_UNVONLAR = {"amir", "xon", "shoh", "sulton", "mirzo", "bek", "hazrat",
             "podsho", "xalifa", "qirol", "imperator", "prezident"}


def _ism_sozlari(s) -> Optional[list[str]]:
    s = str(s or "").lower()
    if re.search(r"\d", s):
        return None
    for belgi in "\u02bb\u02bc\u2018\u2019'`":
        s = s.replace(belgi, "")
    sozlar = [q for q in re.split(r"[^a-z\u0400-\u04ff]+", s) if q]
    return sozlar or None


def _ism_bir_tomon(javob: list[str], kalit: list[str]) -> bool:
    uzun = [q for q in kalit if len(q) > 1]
    bosh = [q for q in kalit if len(q) == 1]
    if not uzun or any(q not in javob for q in uzun):
        return False
    ortiqcha = [q for q in javob if q not in uzun]
    qolgan_bosh = list(bosh)
    for q in ortiqcha:
        if q[0] in qolgan_bosh:
            qolgan_bosh.remove(q[0])
            continue
        if q in _UNVONLAR:
            continue
        if bosh and q.endswith(("vich", "ovna", "evna", "qizi", "ogli")):
            continue
        return False
    return True


def ism_mos(javob, kalit) -> bool:
    """Ism-familiya javobi kalitga bosh harf/unvon farqi bilangina mosmi."""
    a, b = _ism_sozlari(javob), _ism_sozlari(kalit)
    if not a or not b:
        return False
    return _ism_bir_tomon(a, b) or _ism_bir_tomon(b, a)


@dataclass
class Pozitsiya:
    """Bitta baholanadigan pozitsiya (yopiq savol yoki ochiq savol bo'lagi)."""
    slot_no: int
    part: str                    # "" | "a" | "b"
    test_kind: str
    section: str
    ball: float
    kalit: str
    method_type_id: Optional[int] = None
    cognitive_level: Optional[str] = None
    difficulty_level: Optional[str] = None

    javob: Optional[str] = None
    seconds: int = 0

    @property
    def belgi(self) -> str:
        return f"{self.slot_no}{self.part}" if self.part else str(self.slot_no)

    @property
    def javobsiz(self) -> bool:
        return self.javob is None or str(self.javob).strip() == ""

    @property
    def togri(self) -> bool:
        if self.javobsiz:
            return False
        if javob_togrimi(self.javob, self.kalit):
            return True
        return self.test_kind == "O" and ism_mos(self.javob, self.kalit)

    @property
    def olingan_ball(self) -> float:
        return self.ball if self.togri else 0.0


@dataclass
class BolimNatija:
    nom: str
    olingan: float = 0.0
    maksimal: float = 0.0
    togri: int = 0
    xato: int = 0
    bosh: int = 0

    @property
    def foiz(self) -> int:
        return round(100 * self.olingan / self.maksimal) if self.maksimal else 0

    @property
    def yoqotilgan(self) -> float:
        return round(self.maksimal - self.olingan, 1)


@dataclass
class VaqtTahlil:
    jami_sekund: int = 0
    ortacha_sekund: int = 0
    eng_uzun: list[tuple[str, int]] = field(default_factory=list)
    tez_xatolar: list[str] = field(default_factory=list)   # shoshib xato qilingan
    vaqt_yetmadi: list[str] = field(default_factory=list)  # oxirida bo'sh qolgan
    olchandimi: bool = True


@dataclass
class Natija:
    ball: float
    maksimal_ball: float
    percent: float
    daraja: str
    togri: int
    xato: int
    bosh: int
    pozitsiyalar: list[Pozitsiya]
    bolimlar: list[BolimNatija]
    vaqt: VaqtTahlil
    sabablar: dict[str, list[str]]        # sabab -> pozitsiya belgilari
    usul_bosliqlari: list[tuple[int, int]]  # (method_type_id, xato soni)

    # T-ball rasmiy shkala bo'yicha (50 ± 10). Guruh yig'ilmagan bo'lsa
    # `t_taxminiy` True bo'ladi va natijada shu ochiq aytiladi.
    t_ball: float = 50.0
    t_taxminiy: bool = True
    guruh_soni: int = 0

    @property
    def keyingi(self) -> Optional[tuple[str, float]]:
        return keyingi_daraja(self.t_ball)

    def otm(self, blok: str = "1-fan") -> float:
        """Shu natija bilan OTM da beriladigan ball (taxminiy blok bo'yicha)."""
        return otm_ball(self.t_ball, OTM_MAKS.get(blok, OTM_MAKS["1-fan"]))


# Xato sabablari — nomi natijada shundayligicha ko'rsatiladi
SABAB_VAQT = "Vaqt yetmadi"
SABAB_USUL = "Usul notanish"
SABAB_SHOSHILISH = "Shoshildingiz"
SABAB_MAVZU = "Mavzu bo'shligi"
SABAB_OGIR = "Usul og'ir keldi"

SABAB_IZOH = {
    SABAB_VAQT: "oxirgi bloklarda vaqt tugagan — tezlik ustida ishlash kerak",
    SABAB_USUL: "vaqt bor edi, lekin boshlanmagan — usul umuman tanish emas",
    SABAB_SHOSHILISH: "o'rtachadan ancha tez javob berilgan va xato — e'tiborsizlik",
    SABAB_MAVZU: "yechishga urinilgan, lekin natija xato — mavzuni takrorlash kerak",
    SABAB_OGIR: "o'rtachadan ancha uzoq vaqt ketgan va xato — usul mustahkam emas",
}


def _vaqt_tahlili(pozitsiyalar: list[Pozitsiya], jami_sekund: int,
                  vaqt_tugadi: bool) -> VaqtTahlil:
    olchangan = [p for p in pozitsiyalar if p.seconds > 0]
    if not olchangan:
        # "Javob topshirish" rejimida har savol vaqti yo'q — yolg'on
        # xulosa chiqarmaslik uchun tahlil o'chiriladi.
        return VaqtTahlil(jami_sekund=jami_sekund, olchandimi=False)

    ortacha = int(sum(p.seconds for p in olchangan) / len(olchangan))
    eng_uzun = sorted(olchangan, key=lambda p: -p.seconds)[:3]

    tez_xatolar = [
        p.belgi for p in olchangan
        if not p.javobsiz and not p.togri and p.seconds < ortacha * 0.4
    ]

    vaqt_yetmadi = []
    if vaqt_tugadi:
        oxirgi_javob = max((p.slot_no for p in pozitsiyalar if not p.javobsiz), default=0)
        vaqt_yetmadi = [p.belgi for p in pozitsiyalar
                        if p.javobsiz and p.slot_no > oxirgi_javob]

    return VaqtTahlil(
        jami_sekund=jami_sekund,
        ortacha_sekund=ortacha,
        eng_uzun=[(p.belgi, p.seconds) for p in eng_uzun],
        tez_xatolar=tez_xatolar,
        vaqt_yetmadi=vaqt_yetmadi,
    )


def _sabab(p: Pozitsiya, vaqt: VaqtTahlil) -> Optional[str]:
    if p.togri:
        return None
    if p.javobsiz:
        return SABAB_VAQT if p.belgi in vaqt.vaqt_yetmadi else SABAB_USUL
    if not vaqt.olchandimi or not vaqt.ortacha_sekund:
        return SABAB_MAVZU
    if p.seconds and p.seconds < vaqt.ortacha_sekund * 0.4:
        return SABAB_SHOSHILISH
    if p.seconds and p.seconds > vaqt.ortacha_sekund * 2:
        return SABAB_OGIR
    return SABAB_MAVZU


def hisobla(pozitsiyalar: list[Pozitsiya], jami_sekund: int = 0,
            vaqt_tugadi: bool = False) -> Natija:
    """Pozitsiyalardan to'liq natijani yig'adi."""
    ball = round(sum(p.olingan_ball for p in pozitsiyalar), 1)
    maksimal = round(sum(p.ball for p in pozitsiyalar), 1)
    percent = round(100 * ball / maksimal, 1) if maksimal else 0.0

    togri = sum(1 for p in pozitsiyalar if p.togri)
    bosh = sum(1 for p in pozitsiyalar if p.javobsiz)
    xato = len(pozitsiyalar) - togri - bosh

    bolimlar: dict[str, BolimNatija] = {}
    for p in pozitsiyalar:
        nom = p.section or "Boshqa"
        b = bolimlar.setdefault(nom, BolimNatija(nom=nom))
        b.maksimal += p.ball
        b.olingan += p.olingan_ball
        if p.togri:
            b.togri += 1
        elif p.javobsiz:
            b.bosh += 1
        else:
            b.xato += 1
    for b in bolimlar.values():
        b.maksimal = round(b.maksimal, 1)
        b.olingan = round(b.olingan, 1)

    vaqt = _vaqt_tahlili(pozitsiyalar, jami_sekund, vaqt_tugadi)

    sabablar: dict[str, list[str]] = {}
    usul_xato: dict[int, int] = {}
    for p in pozitsiyalar:
        s = _sabab(p, vaqt)
        if s:
            sabablar.setdefault(s, []).append(p.belgi)
            if p.method_type_id:
                usul_xato[p.method_type_id] = usul_xato.get(p.method_type_id, 0) + 1

    # Guruh statistikasi bu yerda yo'q (dvigatel bazani ko'rmaydi), shuning
    # uchun avval taxminiy T-ball qo'yiladi. Guruh yetarli bo'lsa,
    # `mock_store.natija` uni haqiqiy μ va σ bilan qayta hisoblaydi.
    t = t_ball_taxminiy(percent)

    return Natija(
        ball=ball,
        maksimal_ball=maksimal,
        percent=percent,
        daraja=daraja(t),
        t_ball=t,
        t_taxminiy=True,
        togri=togri,
        xato=xato,
        bosh=bosh,
        pozitsiyalar=pozitsiyalar,
        bolimlar=sorted(bolimlar.values(), key=lambda b: b.yoqotilgan, reverse=True),
        vaqt=vaqt,
        sabablar=sabablar,
        usul_bosliqlari=sorted(usul_xato.items(), key=lambda x: -x[1]),
    )


def javob_xaritasi(pozitsiyalar: list[Pozitsiya], ustun: int = 5) -> str:
    """✅/❌/⬜️ xaritasi. Javobsiz alohida belgi bilan — bu asosiy farq.

    Raqamlar bir xil kenglikka to'ldiriladi va natija `<pre>` ichida
    beriladi: Telegram shriftida «1 ✅ 2 ❌» qatorlari aks holda bir-biriga
    nisbatan siljib ketadi va xarita o'qilmay qoladi.
    """
    kenglik = max((len(p.belgi) for p in pozitsiyalar), default=1)
    qatorlar, joriy = [], []
    for i, p in enumerate(pozitsiyalar, 1):
        belgi = "✅" if p.togri else ("⬜️" if p.javobsiz else "❌")
        joriy.append(f"{p.belgi:>{kenglik}} {belgi}")
        if i % ustun == 0:
            qatorlar.append("  ".join(joriy))
            joriy = []
    if joriy:
        qatorlar.append("  ".join(joriy))
    return "<pre>" + "\n".join(qatorlar) + "</pre>"


def telefon_normallash(xom: str) -> str | None:
    """'+998 90 123 45 67' / '901234567' -> '+998901234567'; xato bo'lsa None.

    Bot ham, Mini App ham shu funksiyani ishlatadi: raqam ikki joyda ikki
    xil saqlansa, bitta odam bazada ikki xil ko'rinadi.
    """
    raqamlar = "".join(ch for ch in (xom or "") if ch.isdigit())
    if len(raqamlar) == 9:                 # 901234567
        raqamlar = "998" + raqamlar
    if len(raqamlar) == 12 and raqamlar.startswith("998"):
        return "+" + raqamlar
    if 10 <= len(raqamlar) <= 15:          # boshqa davlat raqami
        return "+" + raqamlar
    return None
