"""Kontent himoyasi — botdan chiqadigan har bir xabar uzatish/saqlashдан himoyalanadi.

Telegram `protect_content=True`:
  ✅ Forward (boshqaga uzatish) — bloklanadi
  ✅ Saqlash / yuklab olish (video, rasm) — bloklanadi
  ✅ Android rasmiy ilovada — skrinshot ham bloklanadi
  ❌ iOS'da skrinshotni Telegram bot bloklay olmaydi (bunday API yo'q)
  ❌ Boshqa telefon bilan ekranni suratga olishni hech narsa to'xtata olmaydi

Himoya QO'LLANMAYDIGAN joylar:

  · JAMOA a'zosining shaxsiy chati — admin, video admin va mutaxassis.
    Ilgari faqat `.env` dagi bosh adminlar ozod edi, ya'ni bazadan rol
    olgan admin ham, video admin ham botdagi videoni boshqaga uzata
    olmasdi va Android'da misol rasmini skrinshotga ololmasdi
    (himoya skrinshotni ham bloklaydi). Jamoa esa aynan shu ikki ishni
    qiladi (05.09.2026 talabi);
  · ZAXIRA KANALI (`app_settings.example_channel_id`) — u yopiq xizmat
    kanali, mazmuni aynan qayta ishlatish uchun saqlanadi. Himoya
    qo'yilganda mutaxassis o'zi yuklagan videoni kanaldan qayta yuklab
    ololmasdi va uni boshqa botga/mavzuga uzata olmasdi (03.09.2026).

Kanal ro'yxatga bot ishga tushganda va `/kanal` bilan almashtirilganda
qo'shiladi — `kanalni_ozod_qil` orqali.
"""
import logging
from typing import Any, Callable

from aiogram import Bot
from aiogram.methods import TelegramMethod

from bot.config import settings

# protect_content maydoni bor va himoyalanishi kerak bo'lgan metodlar
_PROTECTED_METHODS = {
    "SendMessage", "SendPhoto", "SendVideo", "SendAnimation", "SendAudio",
    "SendDocument", "SendVoice", "SendVideoNote", "SendMediaGroup",
    "SendSticker", "SendPoll", "SendDice", "SendLocation", "SendVenue",
    "SendContact", "CopyMessage", "ForwardMessage",
}


# Himoyadan ozod qilingan chatlar (zaxira kanali). Bazadan har xabarda
# o'qish qimmat — id bot ishga tushganda bir marta yuklanadi.
_OZOD_CHATLAR: set[int] = set()

# Jamoa a'zolarining Telegram id lari. Xuddi shu sabab bazadan emas,
# xotiradan o'qiladi: himoya HAR BIR chiquvchi xabarda tekshiriladi,
# u yerda so'rov yuborib bo'lmaydi. Ro'yxat bot ishga tushganda
# yuklanadi va rol berilganda yangilanadi — qayta ishga tushirish
# kutilmasin.
_JAMOA_CHATLAR: set[int] = set()


def kanalni_ozod_qil(chat_id: Any) -> None:
    """Zaxira kanalini himoyadan ozod qiladi (idempotent)."""
    try:
        _OZOD_CHATLAR.add(int(chat_id))
    except (TypeError, ValueError):
        pass


def ozod_chatlar() -> set[int]:
    """Tekshiruv va diagnostika uchun — nusxa qaytaradi."""
    return set(_OZOD_CHATLAR)


def jamoani_belgila(tg_idlar) -> None:
    """Jamoa ro'yxatini butunlay almashtiradi (bot ishga tushganda)."""
    _JAMOA_CHATLAR.clear()
    for xom in tg_idlar or ():
        jamoaga_qosh(xom)


def jamoaga_qosh(tg_id) -> None:
    try:
        _JAMOA_CHATLAR.add(int(tg_id))
    except (TypeError, ValueError):
        pass


def jamoadan_ol(tg_id) -> None:
    """Rol olib qo'yilganda — himoya darhol qaytadi."""
    try:
        _JAMOA_CHATLAR.discard(int(tg_id))
    except (TypeError, ValueError):
        pass


def jamoa_chatlar() -> set[int]:
    return set(_JAMOA_CHATLAR)


def _himoyasiz_chat(chat_id: Any) -> bool:
    try:
        raqam = int(chat_id)
    except (TypeError, ValueError):
        return False
    return (raqam in set(settings.admin_ids_list)
            or raqam in _OZOD_CHATLAR
            or raqam in _JAMOA_CHATLAR)


async def protect_content_middleware(
    handler: Callable, bot: Bot, method: TelegramMethod, *args, **kwargs
):
    """Bot session middleware — chiqayotgan har bir send* metodiga protect_content qo'yadi."""
    name = type(method).__name__
    if name in _PROTECTED_METHODS:
        chat_id = getattr(method, "chat_id", None)
        # Admin chati yoki zaxira kanali — himoyasiz (ular ishlashi kerak)
        if not _himoyasiz_chat(chat_id):
            try:
                object.__setattr__(method, "protect_content", True)
            except Exception:
                logging.debug(f"protect_content qo'yilmadi: {name}")
    return await handler(bot, method, *args, **kwargs)


def setup_protection(bot: Bot) -> None:
    """Botga kontent himoyasini ulash."""
    bot.session.middleware(protect_content_middleware)
    logging.info("Kontent himoyasi yoqildi (protect_content — admindan tashqari)")
