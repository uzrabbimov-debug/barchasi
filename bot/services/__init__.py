# -*- coding: utf-8 -*-
"""Modullar mavzu papkalarida; eski nomlar shu yerdan ko'rinadi.

`from bot.services import adaptiv` yozuvi repo bo'ylab yuzlab joyda
uchraydi, shuning uchun eski nom saqlanib qoldi. Import DANGASA:
ochko'z qilinsa, `bot.services` hali yarim yuklangan paytda ichki
modul yana `from bot.services import ...` deb aylanma import ochadi.
"""
import importlib

_GURUH = {
    "adaptiv": "oquv",
    "ai": "ai",
    "bildirgi": "umumiy",
    "channel_check": "sotuv",
    "document_extractor": "kontent",
    "formula": "kontent",
    "latex_render": "kontent",
    "matritsa": "oquv",
    "misol_kesish": "oquv",
    "mock_engine": "mock",
    "mock_excel": "mock",
    "mock_matritsa": "mock",
    "mock_rasm": "mock",
    "mock_soat": "mock",
    "mock_store": "mock",
    "mock_variant": "mock",
    "namuna": "oquv",
    "nazariya": "kontent",
    "nazariya_pdf": "kontent",
    "notifier": "umumiy",
    "rasch": "oquv",
    "recommender": "oquv",
    "reports": "hisobot",
    "rollar": "sotuv",
    "sotuv": "sotuv",
    "speaking": "ai",
    "subject": "oquv",
    "tahlil": "hisobot",
    "tarif": "sotuv",
    "test_engine": "oquv",
    "ui": "umumiy",
    "ustoz_konteksti": "ai",
    "video_navbat": "kontent",
    "yechim": "ai",
    "youtube": "kontent",
}

__all__ = sorted(_GURUH)


def __getattr__(nom):
    """Modul birinchi so'ralganda o'z papkasidan yuklanadi."""
    guruh = _GURUH.get(nom)
    if guruh is None:
        raise AttributeError("bot.services ichida '%s' yo'q" % nom)
    modul = importlib.import_module("bot.services.%s.%s" % (guruh, nom))
    globals()[nom] = modul
    return modul


def __dir__():
    return __all__
