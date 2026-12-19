# -*- coding: utf-8 -*-
"""Rasch modeli (1PL IRT) — mock test natijasini baholash.

Nega kerak. Har mock variantining qiyinligi har xil: 5-mockda 30 ball
olish 12-mockdagi 30 balldan ancha qiyin bo'lishi mumkin. Xom ball bu
farqni ko'rsatmaydi — o'quvchi "o'sdimmi yoki mock osonroq edimi?" degan
savolga javob ololmaydi.

Rasch qobiliyatni (θ) savol qiyinligi bilan **bitta shkalada** o'lchaydi,
shuning uchun turli variantlardagi natijalar solishtiriladigan bo'ladi.
Qo'shimcha: har bahoning standart xatosi va istalgan savollar to'plamida
kutilayotgan ball hisoblanadi.

⚠️ Rasch nima QILMAYDI. Modelda θ faqat to'g'ri javoblar *soniga* bog'liq —
qaysi savol to'g'ri yechilgani θ ni o'zgartirmaydi (yig'indi ball —
yetarli statistika). "Qiyinini yechgan yuqoriroq baholanadi" degan xulosa
Rasch uchun noto'g'ri; u 2PL/3PL modellariga tegishli. Bir variant ichida
javob naqshini farqlash kerak bo'lsa, model almashtirilishi kerak.

Model. Qobiliyati θ bo'lgan odam qiyinligi b bo'lgan savolni to'g'ri
yechish ehtimoli:

    P(to'g'ri) = 1 / (1 + e^(b − θ))

θ javoblardan maksimal ishonchlilik usuli (MLE) bilan topiladi. Yig'indi
funksiyasining hosilasi:

    L'(θ) = Σ (x_i − P_i)          x_i = 1 to'g'ri, 0 xato
    L''(θ) = − Σ P_i(1 − P_i)

Newton-Raphson bilan yechiladi.

⚠️ Kalibratsiya haqida. Savol qiyinligi `b` odatda minglab javoblardan
statistik yo'l bilan topiladi. Bizda hozir 29 ta javob urinishi bor —
bu yetarli emas. Shuning uchun `b` boshlang'ich qiymati ekspert qo'ygan
Milliy Sertifikat ball og'irligidan olinadi (`qiyinlik_ballan`). Javoblar
to'plangach `tools/rasch_calibrate.py` bilan qayta hisoblanadi.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

# θ ning amaliy chegaralari. Hammasini to'g'ri yoki hammasini xato
# yechganda MLE cheksizlikka ketadi — shuning uchun chegaralaymiz.
THETA_MIN = -4.0
THETA_MAX = 4.0

# Newton-Raphson sozlamalari
MAX_ITER = 40
ANIQLIK = 1e-6

# MS ball og'irligi -> logit qiyinlik.
# Og'irlik savolning "narxi": qimmatroq savol qiyinroq deb qabul qilinadi.
# Chiziqli moslash: 1,3 ball -> -1,0 logit;  3,2 ball -> +1,9 logit.
BALL_MARKAZ = 1.9        # o'rtacha og'irlik ~ o'rtacha qiyinlik (0 logit)
BALL_KOEFF = 1.55        # 1 ball farq ~ 1,55 logit farq

# Og'irligi yozilmagan savol uchun darajadan taxmin
DARAJA_BALL = {"oson": 1.3, "o'rta": 1.7, "qiyin": 2.2}
STANDART_BALL = 1.7


@dataclass
class Savol:
    """Baholash uchun kerak bo'lgan minimal ma'lumot."""
    id: int
    ball: float                  # MS og'irligi
    b: float                     # logit qiyinlik
    taxminiy_ball: bool = False  # og'irlik bazada yo'q edimi
    topic_id: int | None = None


@dataclass
class Natija:
    theta: float                 # qobiliyat bahosi (logit)
    xato: float                  # standart xato
    xom_ball: float              # to'g'ri javoblar og'irliklari yig'indisi
    maks_ball: float             # barcha savollar og'irliklari yig'indisi
    togri: int
    jami: int
    taxminiy_ogirlik: int        # og'irligi taxmin qilingan savollar soni

    @property
    def foiz(self) -> float:
        return 100.0 * self.xom_ball / self.maks_ball if self.maks_ball else 0.0


# ─────────────────────── qiyinlik ───────────────────────

def ball_normallash(xom) -> float | None:
    """'2,2 ball' / '2.2' / 2.2 -> 2.2. Tushunarsiz bo'lsa None."""
    if xom is None:
        return None
    s = str(xom).replace(",", ".").replace("ball", "").strip()
    try:
        q = float(s)
    except ValueError:
        return None
    return q if 0 < q <= 10 else None


def qiyinlik_ballan(ball: float) -> float:
    """MS ball og'irligini logit qiyinlikka aylantiradi."""
    return round((ball - BALL_MARKAZ) * BALL_KOEFF, 4)


def savol_yasa(qator) -> Savol:
    """question_bank_v2 qatoridan baholash uchun Savol yasaydi.

    `qator` — dict yoki sqlite3.Row: id, difficulty_ball, difficulty_level,
    topic_id maydonlari o'qiladi.
    """
    olish = qator.get if isinstance(qator, dict) else lambda k, d=None: qator[k]

    ball = ball_normallash(olish("difficulty_ball", None))
    taxminiy = ball is None
    if taxminiy:
        daraja = (olish("difficulty_level", None) or "").replace("‘", "'")
        ball = DARAJA_BALL.get(daraja.strip(), STANDART_BALL)

    return Savol(
        id=olish("id", 0),
        ball=ball,
        b=qiyinlik_ballan(ball),
        taxminiy_ball=taxminiy,
        topic_id=olish("topic_id", None),
    )


# ─────────────────────── model ───────────────────────

def ehtimol(theta: float, b: float) -> float:
    """P(to'g'ri javob) — Rasch."""
    return 1.0 / (1.0 + math.exp(b - theta))


def qobiliyat(savollar: list[Savol], javoblar: list[bool]) -> tuple[float, float]:
    """θ va uning standart xatosini qaytaradi.

    Hammasi to'g'ri yoki hammasi xato bo'lsa MLE cheksizlikka ketadi —
    bunday holda chegaraviy qiymat beriladi (θ ±4) va xato katta ko'rsatiladi.
    """
    if not savollar or len(savollar) != len(javoblar):
        raise ValueError("savollar va javoblar soni mos emas")

    togri = sum(1 for x in javoblar if x)
    if togri == 0:
        return THETA_MIN, 1.0
    if togri == len(savollar):
        return THETA_MAX, 1.0

    theta = 0.0
    for _ in range(MAX_ITER):
        birinchi = 0.0   # L'(θ)
        ikkinchi = 0.0   # -L''(θ)
        for s, x in zip(savollar, javoblar):
            p = ehtimol(theta, s.b)
            birinchi += (1.0 if x else 0.0) - p
            ikkinchi += p * (1.0 - p)

        if ikkinchi < 1e-9:
            break
        qadam = birinchi / ikkinchi
        theta += qadam
        theta = max(THETA_MIN, min(THETA_MAX, theta))
        if abs(qadam) < ANIQLIK:
            break

    # standart xato = 1 / sqrt(axborot miqdori)
    axborot = sum(ehtimol(theta, s.b) * (1 - ehtimol(theta, s.b)) for s in savollar)
    xato = 1.0 / math.sqrt(axborot) if axborot > 1e-9 else 1.0
    return round(theta, 4), round(xato, 4)


def baho(savollar: list[Savol], javoblar: list[bool]) -> Natija:
    """To'liq natija: θ, xom ball va sanoqlar."""
    theta, xato = qobiliyat(savollar, javoblar)
    return Natija(
        theta=theta,
        xato=xato,
        xom_ball=round(sum(s.ball for s, x in zip(savollar, javoblar) if x), 2),
        maks_ball=round(sum(s.ball for s in savollar), 2),
        togri=sum(1 for x in javoblar if x),
        jami=len(savollar),
        taxminiy_ogirlik=sum(1 for s in savollar if s.taxminiy_ball),
    )


def kutilgan_ball(theta: float, savollar: list[Savol]) -> float:
    """Shu qobiliyat bilan o'rtacha necha ball olinishi kutiladi.

    Xom balldan farqi: tasodifni tekislaydi — omadi kelib bitta qiyin
    savolni topib yechgan odamning bahosi shishib ketmaydi.
    """
    return round(sum(s.ball * ehtimol(theta, s.b) for s in savollar), 2)


def zaif_mavzular(savollar: list[Savol], javoblar: list[bool],
                  theta: float, chegara: float = -0.5) -> list[int]:
    """Kutilganidan yomon ishlangan mavzular.

    Har mavzu bo'yicha (haqiqiy − kutilgan) farq hisoblanadi; farq
    manfiy va chegaradan past bo'lsa, mavzu zaif deb belgilanadi.
    """
    yigindi: dict[int, list[float]] = {}
    for s, x in zip(savollar, javoblar):
        if s.topic_id is None:
            continue
        farq = (1.0 if x else 0.0) - ehtimol(theta, s.b)
        yigindi.setdefault(s.topic_id, []).append(farq)

    zaif = []
    for topic_id, farqlar in yigindi.items():
        if sum(farqlar) <= chegara:
            zaif.append((sum(farqlar), topic_id))
    zaif.sort()
    return [t for _, t in zaif]
