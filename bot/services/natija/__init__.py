# -*- coding: utf-8 -*-
"""Natija xizmati — bot va Mini App uchun YAGONA hisoblovchi."""
from bot.services.natija.turlar import (AttemptResult, FULL_MOCK, Kesim,
                                        MINI_MOCK, TEST, VaqtKesimi,
                                        XatoKlasteri, XatoSavol)
from bot.services.natija.xizmat import build_attempt_result

__all__ = [
    "AttemptResult", "Kesim", "VaqtKesimi", "XatoKlasteri", "XatoSavol",
    "TEST", "FULL_MOCK", "MINI_MOCK", "build_attempt_result",
]
