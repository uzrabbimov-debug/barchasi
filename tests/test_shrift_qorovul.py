# -*- coding: utf-8 -*-
"""Shrift bo'lmasa savol rasmi umuman chizilmasin.

Serverda TTF shrift o'rnatilmagan edi: Pillow bitmap zaxira shriftga
tushib, 1080 pikselli kartaga ~10 pikselli matn chizardi. O'quvchi
ekranda BO'SH kulrang rasm ko'rar — savol ham, variantlar ham yo'q.

Bo'sh rasmdan ko'ra matn yaxshi: shrift topilmasa `None` qaytadi va
chaqiruvchi matnli ko'rinishga o'tadi.
"""
from bot.services import latex_render


def test_shrift_bor_deb_topiladi():
    # Ishlab chiqish mashinasida shrift bor — bo'lmasa test muhiti buzuq
    assert latex_render.shrift_bormi() is True


def test_shrift_yoq_bolsa_rasm_chizilmaydi(monkeypatch):
    monkeypatch.setattr(latex_render, "shrift_bormi", lambda: False)
    natija = latex_render.render_test_card_png("Savol matni", None)
    assert natija is None


def test_shrift_bor_bolsa_rasm_chiziladi():
    png = latex_render.render_test_card_png(
        "Tenglamani yeching: x² - 5x + 6 = 0",
        [{"id": "A", "text": "2 va 3"}, {"id": "B", "text": "1 va 6"}])
    assert png and png[:4] == b"\x89PNG"
    assert len(png) > 5000        # bo'sh rasm emas


def test_yangilash_skripti_shriftni_tekshiradi():
    matn = open("full_update.sh", encoding="utf-8").read()
    assert "shrift_bormi" in matn
    assert "fonts-dejavu-core" in matn
