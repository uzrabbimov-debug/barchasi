# -*- coding: utf-8 -*-
"""Rasch modeli — baholash to'g'ri ishlashini kafolatlaydi.

Eng muhim sinov: `test_qiyinlarni_yechgan_yuqori_baholanadi`. Xom ball
ikkala holatda bir xil chiqadi, Rasch esa farqlashi shart — model shu
uchun qo'shilgan.
"""
from __future__ import annotations

import pytest

from bot.services import rasch


def savollar(ballar: list[float], topic_id: int | None = None) -> list[rasch.Savol]:
    return [rasch.Savol(id=i, ball=b, b=rasch.qiyinlik_ballan(b), topic_id=topic_id)
            for i, b in enumerate(ballar, 1)]


# ─────────────────── ball normallash ───────────────────

@pytest.mark.parametrize("xom, kutilgan", [
    ("2,2 ball", 2.2),
    ("2.2", 2.2),
    (1.3, 1.3),
    ("1,7", 1.7),
    (None, None),
    ("", None),
    ("juda qiyin", None),
    (0, None),          # 0 ball bo'lmaydi
    (99, None),         # aql bovar qilmas
])
def test_ball_normallash(xom, kutilgan):
    assert rasch.ball_normallash(xom) == kutilgan


def test_ogirligi_yoq_savol_darajadan_olinadi():
    s = rasch.savol_yasa({"id": 1, "difficulty_ball": None,
                          "difficulty_level": "qiyin", "topic_id": 5})
    assert s.ball == 2.2
    assert s.taxminiy_ball is True

    s2 = rasch.savol_yasa({"id": 2, "difficulty_ball": "1,3 ball",
                           "difficulty_level": "oson", "topic_id": 5})
    assert s2.ball == 1.3
    assert s2.taxminiy_ball is False


def test_yozuv_belgisi_farqi_hisobga_olinadi():
    """Bazada 'o‘rta' (U+2018) varianti ham bor — u ham tanilishi kerak."""
    s = rasch.savol_yasa({"id": 1, "difficulty_ball": None,
                          "difficulty_level": "o‘rta", "topic_id": None})
    assert s.ball == 1.7


# ─────────────────── qobiliyat bahosi ───────────────────

def test_hammasi_togri_yuqori_chegara():
    s = savollar([1.3, 1.7, 2.2, 2.2])
    theta, xato = rasch.qobiliyat(s, [True] * 4)
    assert theta == rasch.THETA_MAX
    assert xato >= 1.0                      # ishonch past — chegaraviy holat


def test_hammasi_xato_quyi_chegara():
    s = savollar([1.3, 1.7, 2.2, 2.2])
    theta, _ = rasch.qobiliyat(s, [False] * 4)
    assert theta == rasch.THETA_MIN


def test_bir_variant_ichida_naqsh_theta_ni_ozgartirmaydi():
    """Rasch modelining asosiy xossasi: yig'indi ball — yetarli statistika.

    BITTA variant ichida qaysi savol to'g'ri yechilgani θ ni o'zgartirmaydi.
    Bu modelning matematik xossasi, kamchiligi emas: javob naqshini
    farqlash kerak bo'lsa 2PL/3PL model kerak.

    Xom ball esa farq qiladi — og'irliklar har xil.
    """
    s = savollar([1.3, 1.3, 2.2, 2.2])

    osonlarni_yechgan = rasch.baho(s, [True, True, False, False])
    qiyinlarni_yechgan = rasch.baho(s, [False, False, True, True])

    assert osonlarni_yechgan.theta == qiyinlarni_yechgan.theta
    assert qiyinlarni_yechgan.xom_ball > osonlarni_yechgan.xom_ball


def test_qiyinroq_variantda_ayni_natija_yuqori_baholanadi():
    """Rasch NIMA UCHUN qo'shilgani — turli variantlarni solishtirish.

    Ikki o'quvchi ham 4 tadan 2 tasini yechdi, lekin biri qiyin variantda.
    Xom foiz ikkalasida 50% — farq ko'rinmaydi. θ esa farqlaydi, chunki
    qobiliyat va qiyinlik bitta shkalada o'lchanadi.

    Amalda: 5-mockda 30 ball olgan o'quvchi 12-mockda 30 ball olgandan
    kuchliroq bo'lishi mumkin.
    """
    oson_variant = savollar([1.3, 1.3, 1.3, 1.3])
    qiyin_variant = savollar([2.2, 2.2, 2.2, 2.2])

    a = rasch.baho(oson_variant, [True, True, False, False])
    b = rasch.baho(qiyin_variant, [True, True, False, False])

    assert a.foiz == b.foiz == 50.0, "xom foiz farqni ko'rsatmaydi"
    assert b.theta > a.theta, "qiyinroq variantda ayni natija yuqori baholanishi kerak"


def test_xom_ball_ogirlikni_hisoblaydi():
    s = savollar([1.3, 1.3, 2.2, 2.2])
    n = rasch.baho(s, [True, False, True, False])
    assert n.xom_ball == pytest.approx(3.5)      # 1.3 + 2.2
    assert n.maks_ball == pytest.approx(7.0)
    assert n.foiz == pytest.approx(50.0)


def test_yarim_togri_ortacha_qobiliyat():
    s = savollar([1.7] * 10)
    theta, _ = rasch.qobiliyat(s, [True] * 5 + [False] * 5)
    # Barcha savol bir xil qiyinlikda (1,7 -> ~ -0.31 logit), yarmi to'g'ri
    # -> θ shu qiyinlik atrofida bo'lishi kerak
    assert -1.0 < theta < 0.5


def test_savol_va_javob_soni_mos_kelmasa_xato():
    with pytest.raises(ValueError):
        rasch.qobiliyat(savollar([1.3, 1.7]), [True])


# ─────────────────── to'liq mock ───────────────────

def test_toliq_mock_ms_shkalasida_qoladi():
    """45 savolli mock: ball hech qachon maksimaldan oshmaydi."""
    ballar = [1.3] * 15 + [1.7] * 10 + [2.2] * 20
    s = savollar(ballar)
    maks = sum(ballar)

    for togri_soni in (0, 1, 23, 44, 45):
        javoblar = [True] * togri_soni + [False] * (45 - togri_soni)
        n = rasch.baho(s, javoblar)
        assert 0 <= n.xom_ball <= maks
        assert 0 <= n.foiz <= 100
        assert rasch.THETA_MIN <= n.theta <= rasch.THETA_MAX


def test_kutilgan_ball_xom_balldan_tekisroq():
    """Omadi kelib bitta qiyin savolni topgan odamning bahosi shishmaydi."""
    s = savollar([1.3] * 10 + [2.2] * 10)
    javoblar = [False] * 10 + [True] + [False] * 9      # faqat bitta qiyin to'g'ri

    n = rasch.baho(s, javoblar)
    kutilgan = rasch.kutilgan_ball(n.theta, s)

    assert n.xom_ball == pytest.approx(2.2)
    assert kutilgan < 8.0, "kutilgan ball haddan tashqari yuqori chiqmasligi kerak"


def test_taxminiy_ogirlik_sanaladi():
    s = [rasch.savol_yasa({"id": 1, "difficulty_ball": "2,2", "difficulty_level": None,
                           "topic_id": 1}),
         rasch.savol_yasa({"id": 2, "difficulty_ball": None, "difficulty_level": "oson",
                           "topic_id": 1})]
    n = rasch.baho(s, [True, False])
    assert n.taxminiy_ogirlik == 1


# ─────────────────── zaif mavzular ───────────────────

def test_zaif_mavzu_topiladi():
    s = (savollar([1.7, 1.7, 1.7], topic_id=10)
         + savollar([1.7, 1.7, 1.7], topic_id=20))
    # 10-mavzu to'liq xato, 20-mavzu to'liq to'g'ri
    javoblar = [False, False, False, True, True, True]
    theta, _ = rasch.qobiliyat(s, javoblar)

    zaif = rasch.zaif_mavzular(s, javoblar, theta)
    assert 10 in zaif
    assert 20 not in zaif
