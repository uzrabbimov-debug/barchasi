# -*- coding: utf-8 -*-
"""Modullar mavzu papkalarida; eski nomlar shu yerdan ko'rinadi.

`from bot.handlers import admin` yozuvi repo bo'ylab yuzlab joyda
uchraydi, shuning uchun eski nom saqlanib qoldi. Import DANGASA:
ochko'z qilinsa, `bot.handlers` hali yarim yuklangan paytda ichki
modul yana `from bot.handlers import ...` deb aylanma import ochadi.
"""
import importlib

_GURUH = {
    "admin": "admin",
    "admin_advanced": "admin",
    "admin_grant": "admin",
    "admin_menyu": "admin",
    "admin_panel": "admin",
    "admin_video": "admin",
    "ai_handlers": "umumiy",
    "bulk_import": "admin",
    "certificate_admin": "admin",
    "common": "umumiy",
    "course_admin": "admin",
    "expert_admin": "ekspert",
    "expert_flow": "ekspert",
    "expert_panel": "ekspert",
    "fan_tanlash": "oquv",
    "journey": "oquv",
    "karaoke": "oquv",
    "manual_test": "oquv",
    "matritsa_admin": "admin",
    "mavzu_tahrir": "oquv",
    "mavzu_ustozi": "oquv",
    "mistakes": "oquv",
    "mock_admin": "mock",
    "mock_premium": "mock",
    "mock_test": "mock",
    "oxirgi_chora": "umumiy",
    "parent": "sotuv",
    "placement": "oquv",
    "premium": "sotuv",
    "promocode_admin": "sotuv",
    "promocode_user": "sotuv",
    "qutqaruv": "umumiy",
    "referral": "sotuv",
    "rol_panel": "admin",
    "sotuv": "sotuv",
    "tahlil": "oquv",
    "test_browser": "umumiy",
    "test_tekshir": "umumiy",
    "tests": "oquv",
    "ustoz": "ekspert",
}

__all__ = sorted(_GURUH)


def __getattr__(nom):
    """Modul birinchi so'ralganda o'z papkasidan yuklanadi."""
    guruh = _GURUH.get(nom)
    if guruh is None:
        raise AttributeError("bot.handlers ichida '%s' yo'q" % nom)
    modul = importlib.import_module("bot.handlers.%s.%s" % (guruh, nom))
    globals()[nom] = modul
    return modul


def __dir__():
    return __all__
