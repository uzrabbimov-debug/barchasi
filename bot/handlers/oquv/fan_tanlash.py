# -*- coding: utf-8 -*-
"""Fan bir marta so'raladi — hammadan.

MUAMMO. `current_subject_id` sukut bo'yicha 1 (matematika) edi.
Ya'ni tarixga yozilgan o'quvchi ham botni ochib matematika
mavzularini ko'rardi va «fan» degan tushuncha borligini bilmasdi.
Fan almashtirish tugmasi bor edi, lekin uni izlab topish kerak edi.

Obuna 05.09.2026 dan FANGA bog'langach bu jiddiy bo'ldi: noto'g'ri
fanda turgan o'quvchi hamma joyda qulf ko'radi.

NEGA MIDDLEWARE. So'rovni `/start` ga qo'yish yetmaydi — mavjud
o'quvchilar `/start` yozmaydi, ular tugmalar bilan ishlaydi. Menyu
handlerlariga tarqatib qo'yish esa bir nechta nusxa kod va bittasi
baribir unutiladi. Middleware — yagona nuqta: fan tanlanmagan
bo'lsa, birinchi harakatning O'ZI so'rovga aylanadi.

NIMA O'TKAZILADI:
  · fan tanlash tugmalari (`setsubj:`, `subjsoon:`, menyu) — aks
    holda so'rovga javob berib ham bo'lmasdi;
  · `/start` — u o'zi salomlashadi va fanni o'zi so'raydi;
  · `/bekor` va boshqa qutqaruv — odam qulfda qolmasin;
  · XODIMLAR — ular fanni ish uchun almashtiradi, so'rov ularga
    xalaqit berardi.
"""
from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

log = logging.getLogger(__name__)

# Shu boshlanishdagi callback'lar so'rovdan o'tkaziladi.
OTKAZILADIGAN_CB = ("setsubj:", "subjsoon:", "open_subject_menu",
                    "course:info", "enter_promocode", "kt:ok:",
                    "ql:", "qla:",   # qo'llanma do'koni
                    "tz3:", "ch30:")   # 12.12.2026: tezkor 3 savol, challenge

# Shu buyruqlar so'rovdan o'tkaziladi.
OTKAZILADIGAN_BUYRUQ = ("/start", "/bekor", "/cancel", "/subject", "/help", "/challenge")


def _qismlar(event: TelegramObject):
    """`Update` dan xabar va tugma bosilishini ajratadi.

    `dp.update.outer_middleware` ga `Update` keladi, `Message` emas —
    `isinstance` bilan tekshirish jimgina hech narsa topmasdi va
    middleware har doim yo'lni ochib yuborardi.
    """
    return (getattr(event, "message", None),
            getattr(event, "callback_query", None))


def _otkazilsinmi(event: TelegramObject) -> bool:
    xabar, tugma = _qismlar(event)

    if tugma is not None:
        data = getattr(tugma, "data", None) or ""
        return any(data.startswith(b) for b in OTKAZILADIGAN_CB)

    if xabar is None:
        # Tahrirlangan xabar, so'rov natijasi va h.k. — to'smaymiz.
        return True

    matn = (getattr(xabar, "text", None) or "").strip().lower()
    if not matn:
        # Rasm, hujjat, ovoz — so'rov ekranida ular baribir
        # ishlamaydi, lekin ularni to'sib turishning ma'nosi yo'q.
        return True
    if matn.startswith("/"):
        buyruq = matn.split()[0].split("@")[0]
        return buyruq in OTKAZILADIGAN_BUYRUQ
    # Fan tanlash menyusining o'z tugmasi
    return matn.startswith("🔄 fan")


class FanTanlashMiddleware(BaseMiddleware):
    """Fan tanlanmagan bo'lsa — birinchi harakatda so'raydi."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("user")
        session = data.get("session")

        if user is None or session is None:
            return await handler(event, data)
        if getattr(user, "fan_tanlandi", False):
            return await handler(event, data)

        from bot.services import rollar

        if rollar.jamoa_mi(user):
            # Xodim fanni ish uchun almashtiradi — so'rov xalaqit
            # berardi. Belgini qo'yib qo'yamiz, qayta so'ralmasin.
            user.fan_tanlandi = True
            await session.commit()
            return await handler(event, data)

        # Yangi odam hali ro'yxatdan o'tmagan bo'lsa, avval odatdagi
        # tanishuv tugasin — fan so'rovi uni bo'lib yubormasin.
        if not getattr(user, "onboarded", False):
            return await handler(event, data)

        if _otkazilsinmi(event):
            return await handler(event, data)

        # So'rov yuborilmasa (baza tushdi, chat yopiq) odamni TO'SMAYMIZ.
        # Aks holda u ekranda hech narsa ko'rmay, hech qayerga ham
        # o'ta olmay qolardi — bu nosozlikning eng yomon ko'rinishi.
        if not await self._sora(event, session):
            return await handler(event, data)
        return None

    @staticmethod
    async def _sora(event: TelegramObject, session) -> bool:
        """So'rovni ko'rsatadi. Qaytaradi: ko'rsatildimi."""
        from bot.handlers.umumiy.common import fan_tugmalari

        xabar, tugma = _qismlar(event)
        if tugma is not None:
            # Tugma «aylanib» qolmasin.
            try:
                await tugma.answer()
            except Exception:
                pass
            nishon = getattr(tugma, "message", None)
        else:
            nishon = xabar
        if nishon is None:
            return False
        try:
            await nishon.answer(
                "👋 <b>Qaysi fan bo'yicha tayyorlanasiz?</b>\n\n"
                "Bir marta tanlaysiz — mavzular, testlar va mock test "
                "shu fandan bo'ladi.\n"
                "<i>Keyin «🔄 Fan» tugmasi bilan istagan payt "
                "o'zgartirasiz.</i>",
                reply_markup=await fan_tugmalari(session))
            return True
        except Exception:
            log.exception("Fan so'rovi yuborilmadi")
            return False
