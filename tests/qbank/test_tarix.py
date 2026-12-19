"""Tarix quvuri — LaTeX quruvchi, tekshiruv va usul biriktirish.

Uch narsa qo'riqlanadi:

  1. **Buzuq manba belgisi jimgina o'tmasin.** Tarix PDF larida `‗`
     (U+2017) 12 534 marta uchraydi. Latin Modern da bu glif yo'q va
     xelatex uni XATOSIZ tashlab ketadi — rasmda `o‗z` o'rniga `oz`
     chiqadi. `tekshir()` shuni ushlashi shart.

  2. **Yolg'on signal bo'lmasin.** Jadval ajratuvchisi `&`, qator oxiri
     `\\\\[1.6ex]` va ustun tavsifi `p{0.45\\linewidth}` — qonuniy LaTeX.
     Ular nuqson deb belgilansa darvozaga ishonch yo'qoladi.

  3. **Savol turi matndan to'g'ri aniqlansin.** Tarixda 4938 usul bor,
     lekin ular 20 ta nomdan iborat; turni matn shakli beradi.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "qbank"))

import tarix_latex as TL  # noqa: E402
import tarix_usul as TU  # noqa: E402

QISQA = {"A": "1918-yil", "B": "1924-yil", "C": "1929-yil", "D": "1936-yil"}
UZUN = {
    "A": "Mahalliy zodagonlarning qo'llab-quvvatlashi natijasida",
    "B": "Qipchoqlarning qaqshatqich zarbasidan so'ng",
    "C": "Sirdaryo bo'ylariga muqim o'rnashib olganliklaridan so'ng",
    "D": "Saljuqiylar yordam so'raganliklari uchun",
}


# ── normallashtirish ─────────────────────────────────────────────

@pytest.mark.parametrize("xom, kutilgan", [
    ("o‗z", "o'z"),          # ‗ harf ichida -> apostrof
    ("g‗oyat", "g'oyat"),
    ("ta‘sir", "ta'sir"),    # ‘ harf ichida -> apostrof
    ("ma’lumot", "ma'lumot"),
])
def test_harf_ichidagi_apostrof_normallashadi(xom, kutilgan):
    assert TL.matn(xom) == kutilgan


def test_qoshtirnoq_apostrofga_aylanmaydi():
    """`‘Avesto’` — qo'shtirnoq, apostrof emas. Ikki yonida harf yo'q."""
    natija = TL.matn("‘Avesto’ kitobi")
    assert "<<Avesto>>" in natija


def test_yillar_oraligi_en_dash():
    assert "1917--1921" in TL.matn("1917-1921 yillar")


def test_qisqa_oraliq_tegilmaydi():
    """`10-15 ta` — yil emas, tegilmasin."""
    assert "10-15" in TL.matn("10-15 ta shahar")


def test_maxsus_belgi_qochiriladi():
    assert TL.matn("aholining 40% i") == r"aholining 40\% i"


# ── jadval shakli ────────────────────────────────────────────────

def test_qisqa_variantlar_ikki_ustun():
    body = TL.savol_latex("Savol?", QISQA)
    assert r"p{0.45\linewidth}p{0.45\linewidth}" in body
    assert "A) 1918-yil & B) 1924-yil" in body


def test_uzun_variantlar_bir_ustun():
    """Uzun variant ikki ustunga sig'maydi — 90 mm qog'ozdan chiqib ketadi."""
    body = TL.savol_latex("Savol?", UZUN)
    assert r"p{0.96\linewidth}" in body
    assert "&" not in body.split("tabular")[1]


def test_variantsiz_savol_jadvalsiz():
    assert "tabular" not in TL.savol_latex("Savol?", {})


# ── tekshiruv: yolg'on signal bo'lmasin ──────────────────────────

@pytest.mark.parametrize("variantlar", [QISQA, UZUN])
def test_toza_savol_ogohlantirmaydi(variantlar):
    assert TL.tekshir(TL.savol_latex("Turkiston ASSR qachon tuzilgan?",
                                     variantlar)) == []


# ── tekshiruv: haqiqiy nuqson ushlansin ──────────────────────────

def test_xom_apostrof_savolda_ushlanadi():
    buzuq = TL.savol_latex("O'zbekiston", QISQA).replace("O'", "O‗")
    assert "xom_apostrof" in [k for k, _ in TL.tekshir(buzuq)]


def test_xom_apostrof_VARIANTDA_ushlanadi():
    """Nuqson jadval ichida bo'lsa ham ko'rinishi shart."""
    buzuq = TL.savol_latex("Savol?", UZUN).replace("qo'llab", "qo‗llab")
    assert "xom_apostrof" in [k for k, _ in TL.tekshir(buzuq)]


def test_kirill_ushlanadi():
    buzuq = TL.savol_latex("Savol?", QISQA).replace("1924-yil", "Тарих")
    assert "kirill" in [k for k, _ in TL.tekshir(buzuq)]


def test_reklama_ushlanadi():
    body = TL.savol_latex("Savol matni @tarixtestmaster", QISQA)
    assert "reklama" in [k for k, _ in TL.tekshir(body)]


# ── OCR buzuqligi ────────────────────────────────────────────────

def test_toza_matn_buzuq_deb_belgilanmaydi():
    toza = ("O'zbekiston tarixi bo'yicha savol matni. Bu yerda qo'shimcha "
            "so'zlar bor va ular to'g'ri yozilgan. " * 3)
    assert TL.apostrof_buzuqligi(toza) == 0.0


def test_ocr_buzuqligi_olchanadi():
    """`qo' shimcha` — apostrofdan keyin bo'shliq, OCR imzosi."""
    buzuq = ("qo' shimcha ro' yxat bo' yicha " * 12) + ("so'z " * 10)
    assert TL.apostrof_buzuqligi(buzuq) > TL.MANBA_CHEGARA


def test_bitta_uchrash_savolni_buzuq_qilmaydi():
    """Bir marta uchrashi qator uzilishi bo'lishi mumkin — yolg'on signal
    bermaslik uchun ikkitadan boshlab belgilanadi."""
    body = TL.savol_latex("Bu yerda bo' shliq bor", QISQA)
    assert "ocr_buzuq" not in [k for k, _ in TL.tekshir(body)]


def test_ikki_uchrash_savolni_buzuq_qiladi():
    body = TL.savol_latex("Bu yerda qo' shimcha va ro' yxat bor", QISQA)
    assert "ocr_buzuq" in [k for k, _ in TL.tekshir(body)]


# ── usul turi ────────────────────────────────────────────────────

@pytest.mark.parametrize("savol, kalit", [
    ("Amir Temur qaysi yilda vafot etgan?", "Yil hisobi"),
    ("Inqilob natijasida qanday o'zgarish yuz berdi?", "sabab-natija"),
    ("Buyuk Moraviya knyazi nima maqsadda so'raydi?", "sabab-natija"),
    ("Voqealarni xronologik ketma-ketlikda joylashtiring.", "izchillik"),
    ("Davlatlar va poytaxtlarini moslashtiring.", "Y-2"),
    ("Kim Yangi Bobil podsholigiga asos solgan?", "shaxs"),
    ("Registon ansambli qaysi shaharda joylashgan?", "yodgorlik"),
    ("Xaritada ko'rsatilgan hudud qaysi davlatga tegishli?", "xaritali"),
    ("Ahamoniylar davlatining boshqaruv tuzumi qanday edi?", "Boshqaruv"),
])
def test_usul_turi_aniqlanadi(savol, kalit):
    tur, _ = TU.tur_aniqla(savol)
    assert kalit.lower() in tur.lower()


def test_notanish_savol_umumiy_turga_tushadi():
    """Hech qachon bo'sh qaytmasin — biriktirilmagan savol yo'qoladi."""
    tur, sabab = TU.tur_aniqla("Bu matnda hech qanday belgi yo'q")
    assert tur and sabab


def test_apostrof_shakli_turni_buzmaydi():
    """Naqshlar `o'`, `o‘`, `o‗` — uchala shaklga ham chidamli."""
    a, _ = TU.tur_aniqla("Voqealarni to'g'ri izchillikda joylashtiring")
    b, _ = TU.tur_aniqla("Voqealarni to‘g‘ri izchillikda joylashtiring")
    assert a == b


def test_telefon_raqami_ushlanadi():
    """Manba kolontitulidagi telefon raqami savolga tushmasin — bu ham
    sifat, ham maxfiylik masalasi (begona odamning raqami)."""
    body = TL.savol_latex("Savol matni +998997421608", QISQA)
    assert "telefon" in [k for k, _ in TL.tekshir(body)]


def test_yil_raqamlari_telefon_deb_belgilanmaydi():
    """Yolg'on signal tekshiruvi: sana va yil raqamlari ko'p uchraydi."""
    body = TL.savol_latex("1917-yil 25-oktabrda 1991 va 2016 yillar", QISQA)
    assert "telefon" not in [k for k, _ in TL.tekshir(body)]


@pytest.mark.parametrize("savol, kalit", [
    # Topshiriq SHAKLI tavsif ichidagi tasodifiy so'zdan kuchliroq belgi.
    ("Tarixiy shaxsni aniqlang. 1814-yilda Rossiyaning zodagon oilasida "
     "tug'ilgan, davlat tuzumini o'zgartirishni maqsad qilgan.", "shaxs"),
    ("Tarixiy davlatni aniqlang. Yangi davrda sezilarli muvaffaqiyatlarga "
     "erishgan.", "Davlatlar"),
])
def test_topshiriq_shakli_tavsifdan_kuchli(savol, kalit):
    tur, _ = TU.tur_aniqla(savol)
    assert kalit.lower() in tur.lower()


def test_usul_mavzu_darajasidan_topiladi():
    """Y-2, jadval, Eyler-Venn, xarita usullari har qism mavzuga emas,
    har MAVZUGA bittadan biriktirilgan (426 emas, 51 ta). Zaxira qidiruv
    bo'lmasa bunday savol usulsiz qolardi."""
    # 366 = «Qadimgi Misr» (1.1 Qadimgi Sharq mavzusi ichida).
    # Moslashtirish usuli o'sha mavzuning birinchi qism mavzusida turadi.
    mid = TU.usul_id(366, "Moslashtirish topshirig'i (Y-2)")
    assert mid is not None


def test_notogri_usul_nomi_none_qaytaradi():
    assert TU.usul_id(366, "Bunday usul yo'q") is None
