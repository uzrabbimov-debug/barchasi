# -*- coding: utf-8 -*-
"""FSM holatidan chiqish — buyruq va menyu tugmasi HAR DOIM ishlasin.

MUAMMO. Bot ko'p joyda javob kutadi: «yangi nomni yuboring»,
«promokodni yozing», «videoni yuboring». Bu FSM holati. Holat
o'rnatilgach, o'sha holatga bog'langan handler MATNNI o'ziga oladi —
hatto matn `/start` yoki «🚀 O'rganish» bo'lsa ham. Odam qamalib
qoladi: menyu tugmasini bosadi, bot esa uni «yangi nom» deb qabul
qilib, mavzu nomini «🚀 O'rganish» ga o'zgartirib yuboradi.

Chiqish yo'li ham yo'q edi: `/bekor` faqat ikki oqimda ishlardi
(`admin_menyu`, `expert_flow`), qolganlarida yo'q.

NEGA MIDDLEWARE, ROUTER EMAS. Birinchi urinishda bu oddiy router edi:
holatni tozalab, `SkipHandler` bilan xabarni pastga uzatardi. Ishlamadi
— aiogram holatni yangilanish boshida BIR MARTA o'qib, `raw_state` ga
saqlaydi va `StateFilter` o'shanga qaraydi. Handler ichida holatni
tozalash keyingi filtrga ta'sir qilmaydi: `recv_rename` baribir
ishga tushardi.

Middleware esa `raw_state` ni ham to'g'rilay oladi — shuning uchun
qutqaruv shu yerda turadi.
"""
from __future__ import annotations

import logging
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

log = logging.getLogger(__name__)

# Bekor qilish so'zlari — o'zbekcha ham, inglizcha ham.
BEKOR_SOZLARI = ("/bekor", "/cancel", "bekor", "❌ bekor", "bekor qilish")


def menyu_tugmalari() -> set:
    """Bosh menyu va «⚙️ Menyu» ichidagi tugma matnlari.

    Ro'yxat KODDAN olinadi, qo'lda yozilmaydi: tugma nomi o'zgarsa
    bu yerda ham o'z-o'zidan yangilanadi. Qo'lda yozilgan ro'yxat
    eskirganini hech kim sezmasdi — tugma yana «qamab» qo'yardi.
    """
    from bot import keyboards

    matnlar = set()
    for yasovchi in (keyboards.main_menu, keyboards.more_menu):
        for premium in (False, True):
            try:
                kb = yasovchi(is_premium=premium, tg_user_id=1)
            except Exception:      # pragma: no cover
                continue
            for qator in kb.keyboard:
                for tugma in qator:
                    matnlar.add(tugma.text)
    return matnlar


def bekormi(matn: str) -> bool:
    return (matn or "").strip().lower() in BEKOR_SOZLARI


def ozod_qiladimi(matn: str) -> bool:
    """Shu matn odamni holatdan chiqarishi kerakmi."""
    matn = (matn or "").strip()
    if not matn:
        return False
    # Fan tugmasi nomi o'zgaruvchan: «🔄 Fan: Fizika».
    return (matn.startswith("/") or matn.startswith("🔄 Fan:")
            or matn in menyu_tugmalari())


class QutqaruvMiddleware(BaseMiddleware):
    """Holatda qolgan odamni buyruq va menyu tugmasi ozod qilsin."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        xabar = getattr(event, "message", None)
        matn = (getattr(xabar, "text", None) or "") if xabar else ""
        holat = data.get("raw_state")
        fsm = data.get("state")

        if matn and bekormi(matn):
            if fsm is not None:
                await fsm.clear()
            from bot.keyboards import main_menu

            await xabar.answer(
                "↩️ Bekor qilindi." if holat
                else "Hozir bekor qiladigan ish yo'q.",
                reply_markup=main_menu())
            return None                     # handlerlarga bormaydi

        if matn and holat and ozod_qiladimi(matn):
            log.info("Holatdan chiqarildi: %r (holat=%s, user=%s)",
                     matn[:40], holat, getattr(xabar.from_user, "id", "?"))
            if fsm is not None:
                await fsm.clear()
            # Filtrlar shu qiymatga qaraydi — uni ham tozalamasak
            # holatga bog'langan handler baribir ishlab ketadi.
            data["raw_state"] = None

        return await handler(event, data)


__all__ = ["QutqaruvMiddleware", "bekormi", "ozod_qiladimi",
           "menyu_tugmalari", "BEKOR_SOZLARI"]
