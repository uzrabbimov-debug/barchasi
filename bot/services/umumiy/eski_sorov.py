# -*- coding: utf-8 -*-
"""«Query is too old» — kechikkan tugma javobi handlerni to'xtatmasin.

JURNAL (28.10–03.11.2026): 92 ta «query is too old and response timeout
expired» xatosi. Sabab: yangilanish 15 soniyadan kech ishlangan — bitta
foydalanuvchining tugmalari navbat bilan ishlanadi
(`TakroriyBosishMiddleware` 20 soniyagacha kutadi). Shunda
`callback.answer()` Telegram'dan xato oladi va handler YARMIDA
to'xtaydi: o'quvchi javob tugmasini bosgan, keyingi savol esa kelmaydi
(tests.handle_answer, journey.cb_next, bosh_menyu.cb_test va boshqalar).

Bu so'rov o'rtaqatlami faqat `answerCallbackQuery` ni kuzatadi va faqat
shu ikki xatoni yutadi: tugmadagi «soat» baribir o'chgan, handler esa
ishini oxirigacha qiladi. Qolgan HAMMA xato o'zgarishsiz ko'tariladi.
"""
from __future__ import annotations

import logging

from aiogram.exceptions import TelegramBadRequest
from aiogram.methods import AnswerCallbackQuery

log = logging.getLogger(__name__)

_BELGILAR = ("query is too old", "query id is invalid")

try:
    from aiogram.client.session.middlewares.base import BaseRequestMiddleware
except Exception:  # pragma: no cover
    BaseRequestMiddleware = object


class EskiSorovniYut(BaseRequestMiddleware):
    """Kechikkan `answerCallbackQuery` xatosini jimgina o'tkazib yuboradi."""

    async def __call__(self, make_request, bot, method):
        if not isinstance(method, AnswerCallbackQuery):
            return await make_request(bot, method)
        try:
            return await make_request(bot, method)
        except TelegramBadRequest as e:
            if any(b in str(e).lower() for b in _BELGILAR):
                log.info("Kechikkan tugma javobi o'tkazib yuborildi")
                return True
            raise
