# -*- coding: utf-8 -*-
"""Bepul va premium chegaralari.

Talab: bepul foydalanuvchi kuniga 10 ta test ishlaydi; yechim, to'liq
tahlil va video darslar esa kurs a'zolariga ochiq. Qulf ko'rsatilganda
o'quvchi nima olayotganini va kim bilan gaplashishini bilishi kerak —
shuning uchun taklif matnida admin manzili bo'lishi shart.
"""
from datetime import datetime, timedelta

from bot.database import User
from bot.services import ui
from bot.services.test_engine import DAILY_FREE_LIMIT, is_premium


def _u(premium: bool = False) -> User:
    return User(id=1, tg_user_id=1, first_name="Ali", role="free",
                premium_until=(datetime.utcnow() + timedelta(days=30))
                if premium else None)


def test_bepul_chegara_tarif_bilan_mos():
    """Bepul kunlik chegara — `tarif.KUNLIK_BEPUL` (02.09.2026: 10 ta).

    Raqamning o'zi bu yerda qulflanmaydi (u qaror bilan o'zgaradi),
    lekin sessiya hajmi undan KICHIK bo'lishi shart: aks holda
    birinchi sessiya kunlik zaxirani yeb qo'yadi va o'quvchi bitta
    testdan keyin devorga uriladi.
    """
    from bot.services.tarif import BEPUL_SESSIYA, KUNLIK_BEPUL

    assert DAILY_FREE_LIMIT == KUNLIK_BEPUL
    assert BEPUL_SESSIYA < KUNLIK_BEPUL


def test_premium_aniqlanadi():
    assert is_premium(_u(premium=True))
    assert not is_premium(_u())


def test_taklifda_admin_manzili_bor():
    """Odam kim bilan gaplashishini o'ylab topmasin."""
    from bot.config import settings

    matn = ui.premium_taklifi("To'liq yechimlar")
    assert f"@{settings.ADMIN_USERNAME}" in matn
    assert "To'liq yechimlar" in matn
    assert "10 ta test" in matn          # bepul rejim ham aytiladi


def test_taklif_tugmasi_adminga_olib_boradi():
    from bot.config import settings

    kb = ui.premium_tugmalari()
    havolalar = [b.url for qator in kb.inline_keyboard for b in qator if b.url]
    assert any(settings.ADMIN_USERNAME in (u or "") for u in havolalar)


def test_taklif_qisqa():
    """Uzun devor matn o'qilmaydi — taklif 400 belgidan oshmasin."""
    assert len(ui.premium_taklifi()) < 400
