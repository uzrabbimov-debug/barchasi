import logging

from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, ChatJoinRequest, Message

from config import BOT_NAME
from database.db import db
from keyboards.admin_kb import admin_basic_kb, admin_main_kb
from keyboards.user_kb import UserCB, gender_kb, join_channel_kb, user_main_kb
from utils.roles import is_admin, is_super_admin
from utils.subscription import check_user_subscribed, get_channels_for_kb, get_missing_channels_for_kb

logger = logging.getLogger(__name__)
router = Router()

GENDER_LABELS = {"male": "👨 Erkak", "female": "👩 Ayol"}


def gender_prompt_text() -> str:
    return (
        "👤 <b>Bir oz tanishaylik</b>\n\n"
        "Sizga mosroq tavsiya va xabarlar uchun jinsingizni tanlang.\n"
        "<i>Ixtiyoriy — xohlasangiz o‘tkazib yuboring.</i>"
    )


async def show_menu_for(message: Message, user) -> None:
    """Obuna va jins bosqichlaridan keyin foydalanuvchiga mos menyuni ko'rsatadi.
    Admin bo'lsa admin panel, oddiy foydalanuvchi jinsi yo'q bo'lsa jinsni so'raydi."""
    if await is_admin(user.id):
        kb = admin_main_kb() if is_super_admin(user.id) else admin_basic_kb()
        role = "Bosh admin" if is_super_admin(user.id) else "Admin"
        await message.answer(
            f"👑 <b>{user.full_name}</b>\n{role} paneli tayyor 🛠",
            reply_markup=kb,
        )
        return

    db_user = await db.get_user_by_telegram_id(user.id)
    if not db_user or not db_user.get("gender"):
        await message.answer(gender_prompt_text(), reply_markup=gender_kb())
        return

    caption = main_menu_text(user.full_name)
    banner = await db.get_setting("start_banner")
    if banner:
        try:
            await message.answer_photo(banner, caption=caption, reply_markup=user_main_kb())
            return
        except Exception:
            pass
    await message.answer(caption, reply_markup=user_main_kb())


def main_menu_text(full_name: str) -> str:
    name = escape((full_name or "").strip()) or "do‘stim"
    return (
        f"👋 Salom, <b>{name}</b>!\n"
        f"✨ <b>{BOT_NAME}</b> — kino olamiga xush kelibsiz!\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "🎬 Minglab kino — bir necha tugma narida.\n\n"
        "🔎 <b>Qidirish</b> — nomi bo‘yicha toping\n"
        "🆕 <b>Yangi kinolar</b> — so‘nggi qo‘shilganlar\n"
        "🔥 <b>Top</b> — eng ko‘p ko‘rilganlar\n"
        "🎁 <b>Konkurs</b> — sovrin va aksiyalar\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "🎓 Milliy Sertifikat yoki DTM'ga tayyorlanyapsizmi? "
        "<a href=\"https://t.me/uzzehn_bot?start=kino\">Bepul daraja testi — @uzzehn_bot</a>\n\n"
        "📥 Kino <b>kodini</b> yuboring yoki menyudan tanlang 👇"
    )


def subscribe_text() -> str:
    return (
        "🔒 <b>Bir qadam qoldi!</b>\n\n"
        "Botdan to‘liq foydalanish uchun quyidagi kanal(lar)ga a‘zo bo‘ling — bu bir lahza ⏱\n\n"
        "✅ A‘zo bo‘lgach <b>“Tekshirish”</b> tugmasini bosing."
    )


@router.chat_join_request()
async def on_chat_join_request(request: ChatJoinRequest) -> None:
    """Kanalga 'qo'shilish so'rovi' yuborilganda yozib qo'yamiz (majburiy obuna uchun)."""
    try:
        await db.add_join_request(request.from_user.id, request.chat.id)
        logger.info("Join request: user=%s chat=%s", request.from_user.id, request.chat.id)
    except Exception:
        logger.exception("Failed to record join request")


@router.message(CommandStart())
async def start_handler(message: Message, bot: Bot) -> None:
    user = message.from_user
    await db.add_user(user.id, user.username, user.full_name)

    if not await db.is_premium(user.id) and not await check_user_subscribed(bot, user.id):
        channels = await get_missing_channels_for_kb(bot, user.id)
        await message.answer(subscribe_text(), reply_markup=join_channel_kb(channels))
        return

    await show_menu_for(message, user)
    logger.info("Started: %s", user.id)


@router.callback_query(lambda c: c.data == UserCB.CHECK_SUB)
async def check_subscription(callback: CallbackQuery, bot: Bot) -> None:
    user = callback.from_user

    if not await db.is_premium(user.id) and not await check_user_subscribed(bot, user.id):
        await callback.answer("❌ Obuna hali tasdiqlanmadi.", show_alert=True)
        channels = await get_missing_channels_for_kb(bot, user.id)
        try:
            await callback.message.edit_reply_markup(reply_markup=join_channel_kb(channels))
        except Exception:
            await callback.message.answer(subscribe_text(), reply_markup=join_channel_kb(channels))
        return

    await db.add_user(user.id, user.username, user.full_name)
    await callback.answer("✅ Obuna tasdiqlandi")
    await show_menu_for(callback.message, user)


@router.callback_query(F.data.startswith(f"{UserCB.GENDER_PREFIX}:"))
async def set_gender(callback: CallbackQuery) -> None:
    user = callback.from_user
    choice = callback.data.split(":", 2)[-1]

    if choice in ("male", "female"):
        await db.set_user_gender(user.id, choice)
        await callback.answer(f"✅ {GENDER_LABELS[choice]}")
    else:
        await callback.answer("O‘tkazib yuborildi")

    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    await callback.message.answer(main_menu_text(user.full_name), reply_markup=user_main_kb())
