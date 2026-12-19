# -*- coding: utf-8 -*-
"""Admin kalitni bitta xabarda kiritishi — yozuv shakli erkin bo'lishi kerak.

Nega bu muhim. 45 ta javobni bittalab kiritish 45 ta xato imkoniyati
degani. Shuning uchun parser admin qanday yozsa ham tushunishi, tushunmagan
joyini esa **jim qoldirmasdan** ko'rsatishi kerak.
"""
from bot.services import mock_engine as me


# ---------- Yopiq savollar ----------

def test_raqam_va_harf():
    k = me.kalitlarni_ajrat("1A 2B 3C 4D")
    assert k == {(1, ""): "A", (2, ""): "B", (3, ""): "C", (4, ""): "D"}


def test_ajratgichlar_aralash():
    k = me.kalitlarni_ajrat("1-A, 2) B; 3. C\n4 D")
    assert k == {(1, ""): "A", (2, ""): "B", (3, ""): "C", (4, ""): "D"}


def test_faqat_harflar_pozitsiya_boyicha():
    k = me.kalitlarni_ajrat("ABCD BADC")
    assert k[(1, "")] == "A" and k[(8, "")] == "C"
    assert len(k) == 8


def test_kichik_harf_katta_harfga_keltiriladi():
    assert me.kalitlarni_ajrat("1a 2b")[(1, "")] == "A"


def test_y2_savolida_e_va_f_qabul_qilinadi():
    k = me.kalitlarni_ajrat("33E 34F 35A")
    assert k[(33, "")] == "E" and k[(34, "")] == "F"


def test_bosh_matn_bosh_natija():
    assert me.kalitlarni_ajrat("") == {}
    assert me.kalitlarni_ajrat("   ") == {}


# ---------- Ochiq savollar ----------

def test_ochiq_savol_bolaklari():
    k = me.kalitlarni_ajrat("36a) 3; 36b) 4/pi")
    assert k[(36, "a")] == "3"
    assert k[(36, "b")] == "4/pi"


def test_ochiq_savol_qavssiz():
    k = me.kalitlarni_ajrat("36a 3  36b 4/pi")
    assert k[(36, "a")] == "3" and k[(36, "b")] == "4/pi"


def test_ochiq_javob_boshjoyli_bolishi_mumkin():
    k = me.kalitlarni_ajrat(r"40a) x = \pi n; 40b) 2")
    assert k[(40, "a")] == r"x = \pi n"
    assert k[(40, "b")] == "2"


def test_oraliq_ichidagi_nuqtali_vergul_javobni_kesmaydi():
    """`[-3;-2]` bitta oraliq — undagi `;` javob tugagani emas."""
    k = me.kalitlarni_ajrat("39a) 2; 39b) [-3;-2] va [2;3]")
    assert k[(39, "a")] == "2"
    assert k[(39, "b")] == "[-3;-2] va [2;3]"


def test_kop_qatorli_kalit():
    k = me.kalitlarni_ajrat("36a) 3; 36b) x=pi n\n37a) 6; 37b) 72")
    assert k[(36, "b")] == "x=pi n"
    assert k[(37, "a")] == "6" and k[(37, "b")] == "72"


def test_yopiq_va_ochiq_aralash():
    k = me.kalitlarni_ajrat("1A 2B 36a) 3; 36b) 6")
    assert k[(2, "")] == "B" and k[(36, "b")] == "6"


# ---------- Slot kalitini yig'ish ----------

def test_yopiq_slot_kaliti():
    k = me.kalitlarni_ajrat("7C")
    assert me.kalitni_yig(k, 7, "Y-1") == "C"


def test_ochiq_slot_kaliti_dvigatel_tushunadigan_shaklda():
    k = me.kalitlarni_ajrat("36a) 3; 36b) 4/pi")
    kalit = me.kalitni_yig(k, 36, "O")
    assert kalit == "a) 3; b) 4/pi"
    # aylanma tekshiruv: dvigatel shu satrni qayta ajrata olishi shart
    assert me.kalit_qismlari(kalit, "O") == {"a": "3", "b": "4/pi"}


def test_yetishmagan_slot_none_qaytaradi():
    k = me.kalitlarni_ajrat("1A")
    assert me.kalitni_yig(k, 9, "Y-1") is None
    assert me.kalitni_yig(k, 40, "O") is None


def test_ochiq_savolda_bolak_harfi_shart():
    """`36 12` ikki xil o'qiladi (36-savol javobi 12 mi, 12-savol javobi mi?)
    — shuning uchun qabul qilinmaydi va admin buni jadvalda ko'radi."""
    assert me.kalitni_yig(me.kalitlarni_ajrat("36 12"), 36, "O") is None
    assert me.kalitni_yig(me.kalitlarni_ajrat("36a) 12"), 36, "O") == "a) 12"


# ---------- Yig'ilgan kalit haqiqiy javob bilan solishtiriladi ----------

def test_kiritilgan_kalit_ozbekcha_yozuvni_qabul_qiladi():
    k = me.kalitlarni_ajrat("36a) 4/pi")
    kalit = me.kalit_qismlari(me.kalitni_yig(k, 36, "O"), "O")["a"]
    assert me.javob_togrimi("4/π", kalit)
    assert me.javob_togrimi(r"\dfrac{4}{\pi}", kalit)
    assert not me.javob_togrimi("4", kalit)
