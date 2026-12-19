import logging

from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, ChatJoinRequest, Message

from config import BOT_NAME
from database.db import db
from keyboards.admin_kb import admin_basic_kb, admin_main_kb
from keyboards.user_kb import UserCB, gender_kb, join_channel_kb, user_main_kb
from services import referral
from utils.misc import is_valid_code, normalize_code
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
        f"🍿 <b>{BOT_NAME}</b> — o‘zbek tilidagi kino va seriallar shu yerda.\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "🔑 <b>Kino olish</b> — kanaldagi kodni yuboring\n"
        "🔎 <b>Qidirish</b> — nomini yozing, xato bo‘lsa ham topamiz\n"
        "🆕 <b>Yangi</b> · 🔥 <b>Top</b> · 📂 <b>Kategoriyalar</b>\n"
        "📺 Seriallarda qaysi qismda qolganingizni eslab qolamiz\n"
        "💎 <b>Premium</b> — obunasiz kirish va pulli kinolar\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "🎓 Milliy Sertifikat yoki DTM'ga tayyorlanyapsizmi? "
        "<a href=\"https://t.me/uzzehn_bot?start=kino\">Bepul daraja testi — @uzzehn_bot</a>\n\n"
        "📥 Kino kodini yoki nomini yozing 👇"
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
async def start_handler(message: Message, bot: Bot, state: FSMContext, command: CommandObject | None = None) -> None:
    user = message.from_user
    is_new = not await db.get_user_by_telegram_id(user.id)
    await db.add_user(user.id, user.username, user.full_name)
    referrer = referral.parse(command.args if command else None)
    if referrer and is_new:
        await referral.register(user.id, referrer)

    # Kanal postidagi havola: t.me/<bot>?start=K1234 — kino to'g'ridan-to'g'ri ochiladi.
    payload = normalize_code(command.args) if command and command.args else ""
    # Faqat kodga o'xshash (raqamli) havola kino ochadi; "menu" kabilar oddiy /start bo'ladi.
    if payload and not (is_valid_code(payload) and any(ch.isdigit() for ch in payload)):
        payload = ""
    if payload:
        await state.update_data(pending_code=payload)

    if not await db.is_premium(user.id) and not await check_user_subscribed(bot, user.id):
        channels = await get_missing_channels_for_kb(bot, user.id)
        text = subscribe_text()
        if payload:
            text += "\n\n🎬 Obunadan so‘ng so‘ragan kinongiz avtomatik yuboriladi."
        await message.answer(text, reply_markup=join_channel_kb(channels))
        return

    await referral.confirm(bot, user.id)
    if payload:
        await state.update_data(pending_code=None)
        await message.answer("🎬 Kinongiz yuborilmoqda…", reply_markup=user_main_kb())
        from handlers.user import deliver_movie
        await deliver_movie(message, user.id, bot, state, payload)
        logger.info("Started with code %s: %s", payload, user.id)
        return

    await show_menu_for(message, user)
    logger.info("Started: %s", user.id)


@router.callback_query(lambda c: c.data == UserCB.CHECK_SUB)
async def check_subscription(callback: CallbackQuery, bot: Bot, state: FSMContext) -> None:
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
    await referral.confirm(bot, user.id)
    pending = (await state.get_data()).get("pending_code")
    if pending:
        await state.update_data(pending_code=None)
        await callback.message.answer("✅ Rahmat! Kinongiz yuborilmoqda…", reply_markup=user_main_kb())
        from handlers.user import deliver_movie
        await deliver_movie(callback.message, user.id, bot, state, pending)
        return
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


# Buyruqlar menyusi (19.12.2026): /top /yangi /qidirish /premium /yordam
@router.message(Command("top"))
async def cmd_top(message: Message, state: FSMContext) -> None:
    from handlers.user import top_movies
    await top_movies(message, state)


@router.message(Command("yangi"))
async def cmd_new(message: Message, state: FSMContext) -> None:
    from handlers.user import show_new_movies
    await show_new_movies(message, state)


@router.message(Command("qidirish"))
async def cmd_search(message: Message, state: FSMContext) -> None:
    from handlers.user import ask_search
    await ask_search(message, state)


@router.message(Command("premium"))
async def cmd_premium(message: Message, state: FSMContext) -> None:
    from handlers.user import show_premium
    await show_premium(message, state)


@router.message(Command("yordam", "help"))
async def cmd_help(message: Message, state: FSMContext) -> None:
    from handlers.user import help_message
    await help_message(message, state)


# Referal: «👥 Do'st taklif qilish» (19.12.2026)
async def _invite_screen(target: Message, user_id: int, bot: Bot) -> None:
    from urllib.parse import quote
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
    username = (await bot.get_me()).username
    link = referral.ref_link(username, user_id)
    total = await referral.count(user_id)
    left = referral.PER_REWARD - total % referral.PER_REWARD
    share = "https://t.me/share/url?url=" + quote(link) + "&text=" + quote("🍿 O‘zbek tilidagi kino va seriallar — shu botda. Qo‘shiling!")
    await target.answer(
        "👥 <b>Do‘stlaringizni taklif qiling — Premium oling</b>\n\n"
        f"🎁 Har <b>{referral.PER_REWARD}</b> ta yangi do‘st = <b>{referral.REWARD_DAYS} kunlik Premium</b>\n"
        "Do‘st botga shu havola orqali birinchi marta kirib, kanalga obuna bo‘lsa hisoblanadi.\n\n"
        f"📊 Taklif qilganlaringiz: <b>{total}</b> · keyingi sovg‘agacha: <b>{left}</b>\n\n"
        f"🔗 Sizning havolangiz:\n<code>{link}</code>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="📤 Do‘stlarga yuborish", url=share)]]),
        disable_web_page_preview=True,
    )


@router.message(F.text == "👥 Do‘st taklif qilish")
@router.message(Command("taklif"))
async def invite_message(message: Message, bot: Bot, state: FSMContext) -> None:
    await state.clear()
    await _invite_screen(message, message.from_user.id, bot)


@router.callback_query(F.data == UserCB.INVITE)
async def invite_callback(callback: CallbackQuery, bot: Bot) -> None:
    await callback.answer()
    await _invite_screen(callback.message, callback.from_user.id, bot)
