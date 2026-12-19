# -*- coding: utf-8 -*-
"""O'quvchi shunchaki savol yozsa — unga javob beriladi.

Muammo (01.09.2026 sinovi). Test ishlayotgan o'quvchi klaviaturaga
«Tezlik bilan tezlanish farqini tushunmadim, tushuntirib bering» deb
yozdi. Bot javobi: «Buni tushunmadim 🤔, pastdagi tugmalardan
foydalaning». Ya'ni o'quvchi aynan o'rganishga tayyor bo'lgan daqiqada
quruq qaytdi — bu bot uchun eng qimmat yo'qotish.

Endi shunday xabar AI ustozga boradi. Test to'xtamaydi: javob alohida
xabar bo'lib keladi, o'quvchi savolga qaytadi.

Bu router `oxirgi_chora` dan OLDIN, boshqa hammasidan KEYIN turadi:
ya'ni faqat hech kim javob bermagan matn shu yerga tushadi. Holatda
turgan suhbatlar (admin video kutmoqda, promokod kiritish…) o'z
handlerlarida ushlanadi va bu yergacha yetib kelmaydi.
"""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.types import Message

from bot.database import User
from bot.services import ai as ai_service
from bot.services import ui
from bot.services.oquv.test_engine import is_premium

log = logging.getLogger(__name__)
router = Router()

# Shundan qisqa matn savol emas: «ha», «ok», «👍» — ular oxirgi choraga
# o'tsin, AI ga bekorga pul ketmasin.
MIN_UZUNLIK = 12

# Savolga o'xshatuvchi belgilar — biri bo'lsa yetarli
SAVOL_BELGILARI = (
    "?", "nima", "nega", "qanday", "qanaqa", "qachon", "qaysi", "farq",
    "tushunmadim", "tushuntir", "yordam", "bilmayman", "isbot", "formula",
    "misol", "yech",
)


def _savolmi(matn: str) -> bool:
    past = (matn or "").strip().lower()
    if len(past) < MIN_UZUNLIK:
        return False
    return any(b in past for b in SAVOL_BELGILARI)


@router.message(F.chat.type == "private", F.text, ~F.text.startswith("/"))
async def erkin_savol(message: Message, session, user: User, state=None):
    """Tugmaga tushmagan matn — savol bo'lsa, AI ustoz javob beradi."""
    matn = (message.text or "").strip()
    if not _savolmi(matn):
        raise SkipHandler          # oxirgi chora javob bersin

    if not is_premium(user):
        await message.answer(ui.premium_taklifi("AI ustoz javoblari"),
                             reply_markup=ui.premium_tugmalari())
        return

    if not ai_service.is_available():
        raise SkipHandler

    kutish = await message.answer("🤔 <i>O'ylayapman…</i>")

    fan = ""
    try:
        from sqlalchemy import select

        from bot.database import Subject

        if getattr(user, "current_subject_id", None):
            fan = (await session.execute(
                select(Subject.name_uz_lat).where(
                    Subject.id == user.current_subject_id))).scalar() or ""
    except Exception:
        pass

    sorov = (
        f"O'quvchi savoli: {matn}\n\n"
        f"{'Fan: ' + fan if fan else ''}\n"
        "Talablar:\n"
        "1. O'zbek tilida, sodda va aniq.\n"
        "2. 120 so'zdan oshmasin.\n"
        "3. Kerak bo'lsa formulani yoz va bitta qisqa misol ko'rsat.\n"
        "4. Savolni takrorlama — darrov tushuntir."
    )

    javob = ""
    try:
        natija = await ai_service.chat_tutor(sorov)
        if natija:
            javob = (natija.get("text") if isinstance(natija, dict)
                     else str(natija)).strip()
    except Exception as e:
        log.warning("Erkin savolga javob olinmadi: %s", e)

    try:
        await kutish.delete()
    except Exception:
        pass

    if not javob:
        await message.answer(
            "Hozir javob bera olmadim 🤕 Biroz keyin urinib ko'ring "
            "yoki savolingizni mavzu darsida bering.")
        return

    from bot.services import latex_render

    await latex_render.send_explanation(
        message, javob, prefix="👨‍🏫 <b>Ustoz javobi</b>")
