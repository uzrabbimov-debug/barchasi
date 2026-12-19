"""Fan modeli — TEST-040. Faza 2.

Fanga oid bilim bitta joyda turishi kerak. Bu testlar shu shartnomani
qo'riqlaydi, ayniqsa «matematika o'zgarmaydi» qismini.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ / "tools" / "qbank"))

import subject as S  # noqa: E402


def test_papka_xaritasi():
    """TEST-040: `subject_id` -> papka. Matematikaning ikkala id si bir papkaga.

    Tarix (5) 2026-08-22 da qo'shildi — o'z papkasi bilan. Matematika va
    fizika xaritasi O'ZGARMAYDI: shu sababli ular alohida tekshiriladi.
    """
    assert S.papka(1) == "matematika"
    assert S.papka(3) == "matematika"
    assert S.papka(4) == "fizika"
    assert S.papka(5) == "tarix"
    assert S.papkalar() == {"matematika", "fizika", "tarix"}
    assert S.id_papka_boyicha("matematika") == [1, 3]
    assert S.id_papka_boyicha("fizika") == [4]
    assert S.id_papka_boyicha("tarix") == [5]


def test_tarix_latexsiz():
    """Tarixda TikZ kutubxonasi ham, qo'shimcha paket ham yo'q.

    Render yo'li matematikanikidan farq qilmaydi (foydalanuvchi talabi
    2026-08-22), lekin fanga xos LaTeX qo'shimchasi kerak emas: tarix
    savolida formula ham, chizma kutubxonasi ham bo'lmaydi.
    """
    assert S.tikz_fayli(5) is None
    assert S.paketlar(5) == ()


def test_image_dir_fan_papkasida():
    """TEST-040: rasm yo'li fan papkasi ostida."""
    assert S.image_dir(1).name == "matematika"
    assert S.image_dir(4).name == "fizika"
    assert S.image_dir(4).parent.name == "qbank_v2_images"


def test_nomalum_fan_aniq_xato_beradi():
    """TEST-040: jimgina standart qiymatga tushmaydi.

    Aks holda noma'lum fanning rasmi `matematika/` ga tushib ketardi va
    buni keyin topib bo'lmasdi.
    """
    for yomon in (None, 0, 2, 99, -1):
        with pytest.raises(S.NomalumFan):
            S.papka(yomon)


def test_matematikada_fizika_narsalari_yoq():
    """Ustuvor cheklov: matematika preambulasiga hech narsa qo'shilmaydi."""
    for sid in (1, 3):
        assert S.tikz_fayli(sid) is None, "matematikaga TikZ kutubxonasi biriktirilgan"
        assert S.paketlar(sid) == (), "matematikaga qo'shimcha LaTeX paketi biriktirilgan"


def test_fizikaning_tikz_va_paketi():
    """Fizika o'z kutubxonasi va `circuitikz` bilan keladi."""
    tikz = S.tikz_fayli(4)
    assert tikz is not None and tikz.name == "fizika.tex"
    assert tikz.exists(), f"fizika TikZ kutubxonasi yo'q: {tikz}"
    assert "circuitikz" in S.paketlar(4)


def test_docx_manbasi_mavjud():
    """Fizika DOCX manbasi haqiqatan turgan joyni ko'rsatadi."""
    manbalar = S.docx_manbalari(4)
    assert manbalar, "fizika uchun DOCX manbasi ta'riflanmagan"
    for m in manbalar:
        assert m.exists(), f"manba papkasi yo'q: {m}"
        # `rglob`: «Mavzular bo'yicha testlar» fayllarni to'g'ridan-to'g'ri
        # emas, mavzu kichik papkalarida saqlaydi (Mexanika / Molekulyar /
        # Elektr / Aralash). `glob` bilan bu manba bo'sh ko'rinardi.
        assert list(m.rglob("[0-9]*.docx")), f"papkada DOCX yo'q: {m}"


def test_matematikada_docx_manbasi_yoq():
    """Matematika DOCX dan emas, PDF dan keladi — chalkashmasin."""
    assert S.docx_manbalari(1) == []
    assert S.docx_manbalari(3) == []
