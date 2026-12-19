import logging
import math
import os
import asyncio
import random
from datetime import datetime
from html import escape
from pathlib import Path

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, FSInputFile, Message

from config import ADMINS, BOT_USERNAME, normalize_channel
from database.db import db
from keyboards.admin_kb import (
    AdminCB,
    BTN_ADD_MOVIE,
    BTN_ADD_SERIES,
    BTN_BANNER,
    BTN_BROADCAST,
    BTN_CONTEST,
    BTN_DELETE_MOVIE,
    BTN_EXPORT_DB,
    BTN_HOME,
    BTN_LIST_MOVIES,
    BTN_MANAGE_ADMINS,
    BTN_MANAGE_CHANNELS,
    BTN_PROMO_ADMIN,
    BTN_SEARCH_MOVIE,
    BTN_SEND_USER,
    BTN_STATS,
    BTN_TARIFF,
    BTN_USERS,
    admin_basic_kb,
    admin_main_kb,
    admins_manage_kb,
    banner_manage_kb,
    broadcast_delete_kb,
    broadcast_target_kb,
    channels_manage_kb,
    confirm_delete_kb,
    contest_manage_kb,
    movie_age_kb,
    movie_duration_kb,
    movie_paid_free_kb,
    movies_pagination_kb,
    premium_approve_kb,
    promo_admin_kb,
    series_collect_kb,
    skip_caption_kb,
    tariff_manage_kb,
    user_manage_kb,
    user_premium_grant_kb,
)
from keyboards.user_kb import promo_kb, user_main_kb
from utils.excel_export import create_xlsx
from utils.categories import category_label, detect_category
from utils.misc import (
    MOVIE_FOOTER,
    clean_caption,
    extract_file,
    format_bytes,
    format_contest,
    is_valid_code,
    normalize_code,
)
from utils.broadcast import run_broadcast
from utils.premium import PREMIUM_TIERS, get_card, get_single_price, get_tier_price
from utils.promo import get_promo, set_promo
from utils import blocklist
from utils.roles import is_admin, is_super_admin
from utils.subscription import clear_subscription_cache

logger = logging.getLogger(__name__)
router = Router()

MOVIES_PER_PAGE = 5

GENDER_EXPORT_LABELS = {"male": "Erkak", "female": "Ayol"}


class AddMovieState(StatesGroup):
    waiting_for_file = State()
    waiting_for_caption = State()


class AddSeriesState(StatesGroup):
    collecting = State()


class DeleteMovieState(StatesGroup):
    waiting_for_code = State()


class SearchMovieState(StatesGroup):
    waiting_for_code = State()


class BroadcastState(StatesGroup):
    waiting_for_message = State()


class DirectMessageState(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_message = State()


class AddAdminState(StatesGroup):
    waiting_for_id = State()


class AddChannelState(StatesGroup):
    waiting_for_channel = State()


class AddContestState(StatesGroup):
    waiting_for_title = State()
    waiting_for_winners = State()


class PromoState(StatesGroup):
    waiting_text = State()
    waiting_btn = State()
    waiting_url = State()


class BannerState(StatesGroup):
    waiting_for_photo = State()


class TariffState(StatesGroup):
    waiting_value = State()


class ManageUserState(StatesGroup):
    waiting_query = State()


async def deny_non_admin(message: Message) -> bool:
    if await is_admin(message.from_user.id):
        return False
    await message.answer("⛔ Bu bo‘lim faqat adminlar uchun.")
    return True


async def deny_non_super(message: Message) -> bool:
    if is_super_admin(message.from_user.id):
        return False
    await message.answer("⛔ Bu bo‘lim faqat bosh admin uchun.")
    return True


def admin_kb_for(user_id: int):
    """Foydalanuvchi roliga mos admin klaviaturasi."""
    return admin_main_kb() if is_super_admin(user_id) else admin_basic_kb()


def admin_panel_text() -> str:
    return "👑 <b>Admin panel</b>\n\nKerakli amalni tanlang."


def validate_code_or_message(code: str) -> tuple[bool, str]:
    code = normalize_code(code)
    if not is_valid_code(code):
        return False, (
            "❌ <b>Kod formati noto‘g‘ri.</b>\n\n"
            "Kod 3-20 ta lotin harfi yoki raqamdan iborat bo‘lsin.\n"
            "Masalan: <code>A123</code>, <code>K999</code>, <code>MOVIE01</code>"
        )
    return True, code


def bot_link() -> str:
    username = BOT_USERNAME.strip()
    if not username:
        return ""
    username = username.replace("https://t.me/", "").replace("http://t.me/", "").replace("@", "")
    return f"https://t.me/{username}"


async def generate_movie_code() -> str:
    for _ in range(100):
        code = f"K{random.randint(1000, 9999)}"
        if not await db.movie_exists(code):
            return code
    raise RuntimeError("Unique movie code generation failed")


async def render_movies_page(target: Message | CallbackQuery, page: int = 1) -> None:
    total = await db.count_movies()
    if total == 0:
        text = "📭 <b>Kinolar ro‘yxati bo‘sh.</b>"
        if isinstance(target, CallbackQuery):
            await target.message.edit_text(text)
        else:
            await target.answer(text)
        return

    total_pages = max(math.ceil(total / MOVIES_PER_PAGE), 1)
    page = min(max(page, 1), total_pages)
    movies = await db.get_movies_paginated(page, MOVIES_PER_PAGE)

    lines = [f"📋 <b>Kinolar ro‘yxati</b>\n\nSahifa: <b>{page}/{total_pages}</b>\n"]
    for index, movie in enumerate(movies, start=(page - 1) * MOVIES_PER_PAGE + 1):
        title = movie.get("title")
        title_line = f"\n   📝 {escape(title)}" if title else ""
        lines.append(
            f"{index}. 🎬 <code>{movie['code']}</code>{title_line}\n"
            f"   🕒 {movie.get('created_at') or '-'}"
        )
    lines.append("\n🗑 O‘chirish uchun pastdagi kod tugmasini bosing.")
    text = "\n".join(lines)
    markup = movies_pagination_kb(page, total_pages, movies)

    if isinstance(target, CallbackQuery):
        await target.message.edit_text(text, reply_markup=markup)
    else:
        await target.answer(text, reply_markup=markup)


async def copy_admin_message_to_user(message: Message, user_id: int) -> bool:
    try:
        await message.bot.copy_message(
            chat_id=user_id,
            from_chat_id=message.chat.id,
            message_id=message.message_id,
        )
        return True
    except Exception as exc:
        logger.warning("Message send failed. user_id=%s error=%s", user_id, exc)
        return False


@router.message(Command("admin"))
async def admin_command(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    await state.clear()
    await message.answer(admin_panel_text(), reply_markup=admin_kb_for(message.from_user.id))


@router.message(Command("cancel"))
async def cancel_command(message: Message, state: FSMContext) -> None:
    await state.clear()
    if await is_admin(message.from_user.id):
        await message.answer("❌ Amal bekor qilindi.", reply_markup=admin_kb_for(message.from_user.id))
    else:
        await message.answer("❌ Amal bekor qilindi.", reply_markup=user_main_kb())


@router.message(F.text == BTN_HOME)
async def admin_home(message: Message, state: FSMContext) -> None:
    await state.clear()
    if await is_admin(message.from_user.id):
        await message.answer(admin_panel_text(), reply_markup=admin_kb_for(message.from_user.id))
    else:
        await message.answer("🏠 <b>Bosh menu</b>", reply_markup=user_main_kb())


@router.message(F.text == BTN_ADD_MOVIE)
async def add_movie_start(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    await state.clear()
    await state.set_state(AddMovieState.waiting_for_file)
    await message.answer(
        "⚡ <b>Tez upload</b>\n\n"
        "Video yoki document fayl yuboring.\n"
        "Bot kodni avtomatik yaratadi: <code>K1234</code>\n\n"
        "Bekor qilish uchun <b>🏠 Bosh menu</b> tugmasini bosing."
    )


def _movie_meta_caption(paid: bool, auto_delete_min: int, age_limit: int) -> str:
    t = "💎 Pulli" if paid else "🆓 Tekin"
    d = f"🕐 {auto_delete_min} daq" if auto_delete_min else "♾ Doimiy"
    a = f"🔞 {age_limit}+" if age_limit else "✅ Cheklovsiz"
    return f"{t} · {d} · {a}"


async def finalize_movie(message: Message, state: FSMContext, user_id: int,
                         file_id: str, file_type: str, title: str | None,
                         category: str | None = None, paid: bool = False,
                         auto_delete_min: int = 0, age_limit: int = 0) -> None:
    """Bitta kinoni saqlaydi va admin uchun (izoh/nom bilan) ko'rinishni yuboradi."""
    try:
        code = await generate_movie_code()
        saved = await db.add_movie(code, file_id, file_type, title, category, paid, auto_delete_min, age_limit)
    except Exception:
        logger.exception("Auto movie code generation/save failed")
        await state.clear()
        await message.answer("❌ Kino saqlashda xatolik yuz berdi.", reply_markup=admin_kb_for(user_id))
        return

    if not saved:
        await state.clear()
        await message.answer("❌ Unikal kod yaratishda xatolik. Qayta urinib ko‘ring.", reply_markup=admin_kb_for(user_id))
        return

    await state.clear()
    link = bot_link()
    caption = f"🎬 <b>{escape(title)}</b>\n" if title else ""
    caption += f"🔑 Kod: <code>{code}</code>"

    kb = admin_kb_for(user_id)
    try:
        if file_type == "document":
            await message.answer_document(file_id, caption=caption, reply_markup=kb)
        else:
            await message.answer_video(file_id, caption=caption, reply_markup=kb)
    except Exception:
        logger.exception("Failed to send uploaded movie preview: %s", code)
        await message.answer(caption, reply_markup=kb)


async def _ask_duration(target: Message) -> None:
    await target.answer(
        "🕐 <b>Kino qancha turadi?</b>\n\n"
        "🕐 <b>30 daqiqa</b> — ko‘rilgach avto-o‘chadi\n"
        "♾ <b>Doimiy</b> — o‘chmaydi",
        reply_markup=movie_duration_kb(),
    )


async def _ask_age(target: Message) -> None:
    await target.answer(
        "🔞 <b>Yosh chegarasi?</b>\n\n"
        "✅ Cheklovsiz · 🔸 16+ · 🔞 18+",
        reply_markup=movie_age_kb(),
    )


async def _save_pending(target: Message, state: FSMContext, user_id: int, paid: bool) -> None:
    data = await state.get_data()
    kind = data.get("pending")
    if kind == "single":
        await finalize_movie(
            target, state, user_id, data.get("p_file_id"), data.get("p_file_type"),
            data.get("p_title"), data.get("p_category"), paid, 0, 0,
        )
    elif kind == "series":
        await finalize_series(
            target, state, user_id, data.get("p_parts") or [],
            data.get("p_title"), data.get("p_category"), paid, 0, 0,
        )
    else:
        await state.clear()
        await target.answer("❌ Sessiya yo‘qoldi. Qaytadan urinib ko‘ring.", reply_markup=admin_kb_for(user_id))


async def start_movie_options(target: Message, state: FSMContext, user_id: int,
                              kind: str, base: dict) -> None:
    """Nom → (bosh admin: pulli/tekin) → saqlash. Muddat/yosh cheklovi yo'q."""
    await state.set_state(None)
    data = {"pending": kind}
    data.update(base)
    await state.update_data(**data)
    if await is_admin(user_id):  # 16.12.2026: oddiy admin ham pulli kino qo'sha oladi
        await target.answer(
            "💰 <b>Bu kino qanday?</b>\n\n"
            "🆓 <b>Tekin</b> — hamma oladi\n"
            "💎 <b>Pulli</b> — faqat premium foydalanuvchilar",
            reply_markup=movie_paid_free_kb(),
        )
    else:
        await _save_pending(target, state, user_id, False)


async def ask_paid_free_single(target: Message, state: FSMContext, user_id: int, file_id: str,
                               file_type: str, title: str | None, category: str | None) -> None:
    await start_movie_options(target, state, user_id, "single", {
        "p_file_id": file_id, "p_file_type": file_type,
        "p_title": title, "p_category": category, "p_parts": None,
    })


@router.message(AddMovieState.waiting_for_file, F.video | F.document)
async def add_movie_file(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    file_id, file_type = extract_file(message)
    if not file_id or not file_type:
        await message.answer("❌ Iltimos, video yoki document yuboring.")
        return

    # Video o'z izohini olmaymiz — admindan toza nom so'raymiz.
    await state.update_data(file_id=file_id, file_type=file_type)
    await state.set_state(AddMovieState.waiting_for_caption)
    await message.answer(
        "🎬 <b>Kino nomini yuboring</b>\n\n"
        "Masalan: <code>Avatar 2</code>\n"
        "Nomsiz saqlash uchun <b>⏭ O‘tkazib yuborish</b> tugmasini bosing.",
        reply_markup=skip_caption_kb(),
    )


@router.message(AddMovieState.waiting_for_caption, F.text)
async def add_movie_caption(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    title = clean_caption(message.text)
    category = detect_category(message.text)
    data = await state.get_data()
    file_id = data.get("file_id")
    file_type = data.get("file_type")
    if not file_id:
        await state.clear()
        await message.answer("❌ Sessiya yo‘qoldi. Qaytadan urinib ko‘ring.", reply_markup=admin_kb_for(message.from_user.id))
        return
    await ask_paid_free_single(message, state, message.from_user.id, file_id, file_type, title or None, category)


@router.callback_query(F.data == AdminCB.SKIP_CAPTION)
async def add_movie_skip_caption(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    data = await state.get_data()
    file_id = data.get("file_id")
    file_type = data.get("file_type")
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    if not file_id:
        await state.clear()
        await callback.message.answer("❌ Sessiya yo‘qoldi. Qaytadan urinib ko‘ring.", reply_markup=admin_kb_for(callback.from_user.id))
        await callback.answer()
        return
    await ask_paid_free_single(callback.message, state, callback.from_user.id, file_id, file_type, None, None)
    await callback.answer()


@router.callback_query(F.data == AdminCB.MOVIE_FREE)
async def movie_set_free(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _save_pending(callback.message, state, callback.from_user.id, False)
    await callback.answer()


@router.callback_query(F.data == AdminCB.MOVIE_PAID)
async def movie_set_paid(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _save_pending(callback.message, state, callback.from_user.id, True)
    await callback.answer()


@router.message(AddMovieState.waiting_for_file)
async def add_movie_invalid_file(message: Message) -> None:
    if await deny_non_admin(message):
        return
    await message.answer("❗ Iltimos, aynan video yoki document fayl yuboring.")


@router.message(F.text == BTN_ADD_SERIES)
async def add_series_start(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    await state.clear()
    await state.set_state(AddSeriesState.collecting)
    await state.update_data(parts=[])
    await message.answer(
        "🎞 <b>Qismli kino qo‘shish</b>\n\n"
        "Kino qismlarini <b>tartib bilan</b> birma-bir yuboring (video yoki document).\n"
        "Har bir qism qabul qilinadi. Tugatgach <b>✅ Tugatish</b> tugmasini bosing.\n\n"
        "Bekor qilish: /cancel yoki 🏠 Bosh menu"
    )


@router.message(AddSeriesState.collecting, F.video | F.document)
async def add_series_file(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    file_id, file_type = extract_file(message)
    if not file_id or not file_type:
        await message.answer("❌ Iltimos, video yoki document yuboring.")
        return

    data = await state.get_data()
    parts = data.get("parts", [])
    parts.append({"file_id": file_id, "file_type": file_type})
    update = {"parts": parts}
    caption = clean_caption(message.caption or "")
    if caption and not data.get("title"):
        update["title"] = caption
    await state.update_data(**update)
    await message.answer(
        f"✅ <b>{len(parts)}-qism qabul qilindi.</b>\n\n"
        "Yana qism yuboring yoki tugating.",
        reply_markup=series_collect_kb(len(parts)),
    )


@router.message(AddSeriesState.collecting)
async def add_series_invalid(message: Message) -> None:
    if await deny_non_admin(message):
        return
    await message.answer(
        "❗ Iltimos, video yoki document yuboring yoki <b>✅ Tugatish</b> tugmasini bosing."
    )


@router.callback_query(F.data == AdminCB.SERIES_DONE)
async def add_series_done(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return

    data = await state.get_data()
    parts = data.get("parts", [])
    title = data.get("title")
    if not parts:
        await callback.answer("❗ Hech qanday qism yuborilmadi", show_alert=True)
        return

    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass

    await start_movie_options(callback.message, state, callback.from_user.id, "series", {
        "p_parts": parts, "p_title": title, "p_category": detect_category(title or ""),
        "p_file_id": None, "p_file_type": None,
    })
    await callback.answer()


async def finalize_series(target: Message, state: FSMContext, user_id: int,
                          parts: list, title: str | None, category: str | None, paid: bool,
                          auto_delete_min: int = 0, age_limit: int = 0) -> None:
    if not parts:
        await state.clear()
        await target.answer("❌ Qismlar topilmadi.", reply_markup=admin_kb_for(user_id))
        return
    try:
        code = await generate_movie_code()
        saved = await db.add_movie_with_parts(code, parts, title, category, paid, auto_delete_min, age_limit)
    except Exception:
        logger.exception("Series save failed")
        await state.clear()
        await target.answer("❌ Kino saqlashda xatolik yuz berdi.", reply_markup=admin_kb_for(user_id))
        return

    await state.clear()
    if not saved:
        await target.answer("❌ Unikal kod yaratishda xatolik. Qayta urinib ko‘ring.", reply_markup=admin_kb_for(user_id))
        return

    link = bot_link()
    caption = f"🎬 <b>{escape(title)}</b>\n" if title else ""
    caption += f"🔑 Kod: <code>{code}</code>"
    await target.answer(caption, reply_markup=admin_kb_for(user_id))


@router.callback_query(F.data == AdminCB.SERIES_CANCEL)
async def add_series_cancel(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.clear()
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await callback.message.answer("❌ Qismli kino bekor qilindi.", reply_markup=admin_kb_for(callback.from_user.id))
    await callback.answer()


@router.message(F.text == BTN_LIST_MOVIES)
async def list_movies(message: Message) -> None:
    if await deny_non_admin(message):
        return
    await render_movies_page(message, 1)


@router.callback_query(F.data.startswith(f"{AdminCB.PAGE}:"))
async def list_movies_page(callback: CallbackQuery) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    page = int(callback.data.rsplit(":", 1)[1])
    await render_movies_page(callback, page)
    await callback.answer()


@router.callback_query(F.data == AdminCB.NOOP)
async def noop(callback: CallbackQuery) -> None:
    await callback.answer()


@router.message(F.text == BTN_DELETE_MOVIE)
async def delete_movie_prompt(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    await state.clear()
    await state.set_state(DeleteMovieState.waiting_for_code)
    await message.answer("🗑 O‘chirish uchun kino kodini yuboring.")


@router.message(DeleteMovieState.waiting_for_code, F.text)
async def delete_movie_code(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    valid, result = validate_code_or_message(message.text)
    if not valid:
        await message.answer(result)
        return

    code = result
    if not await db.movie_exists(code):
        await message.answer(f"❌ <code>{code}</code> kodi topilmadi.")
        return

    await state.clear()
    await message.answer(
        f"⚠️ <b>Rostdan ham o‘chirasizmi?</b>\n\n🔑 Kod: <code>{code}</code>",
        reply_markup=confirm_delete_kb(code),
    )


@router.callback_query(F.data.startswith(f"{AdminCB.DELETE}:"))
async def delete_from_list(callback: CallbackQuery) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    code = callback.data.rsplit(":", 1)[1]
    await callback.message.answer(
        f"⚠️ <b>Rostdan ham o‘chirasizmi?</b>\n\n🔑 Kod: <code>{code}</code>",
        reply_markup=confirm_delete_kb(code),
    )
    await callback.answer()


@router.callback_query(F.data.startswith(f"{AdminCB.CONFIRM_DELETE}:"))
async def confirm_delete(callback: CallbackQuery) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    code = callback.data.rsplit(":", 1)[1]
    deleted = await db.delete_movie_by_code(code)
    if deleted:
        await callback.message.edit_text(f"✅ <code>{code}</code> o‘chirildi.")
    else:
        await callback.message.edit_text(f"❌ <code>{code}</code> kodi topilmadi.")
    await callback.answer()


@router.callback_query(F.data.startswith(f"{AdminCB.CANCEL_DELETE}:"))
async def cancel_delete(callback: CallbackQuery) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await callback.message.edit_text("❌ O‘chirish bekor qilindi.")
    await callback.answer()


@router.message(F.text == BTN_SEARCH_MOVIE)
async def search_movie_prompt(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    await state.clear()
    await state.set_state(SearchMovieState.waiting_for_code)
    await message.answer("🔎 Qidirish uchun kino kodini yuboring.")


@router.message(SearchMovieState.waiting_for_code, F.text)
async def search_movie_code(message: Message, state: FSMContext) -> None:
    if await deny_non_admin(message):
        return
    valid, result = validate_code_or_message(message.text)
    if not valid:
        await message.answer(result)
        return

    movie = await db.get_movie_by_code(result)
    await state.clear()
    if not movie:
        await message.answer(f"❌ <code>{result}</code> kodi bazada yo‘q.")
        return

    await message.answer(
        "✅ <b>Kino topildi</b>\n\n"
        f"🔑 Kod: <code>{movie['code']}</code>\n"
        f"📝 Nomi: <b>{escape(movie.get('title')) if movie.get('title') else '-'}</b>\n"
        f"📁 Fayl turi: <b>{movie.get('file_type') or '-'}</b>\n"
        f"🆔 File ID: <code>{movie['file_id']}</code>\n"
        f"🕒 Qo‘shilgan vaqt: <b>{movie.get('created_at') or '-'}</b>"
    )

    caption = f"🎬 <b>Kino fayli</b>\n🔑 Kod: <code>{movie['code']}</code>"
    try:
        if movie.get("file_type") == "document":
            await message.answer_document(movie["file_id"], caption=caption)
        else:
            await message.answer_video(movie["file_id"], caption=caption)
    except Exception:
        logger.exception("Failed to send searched movie %s", movie["code"])
        await message.answer(
            "❌ Kino ma’lumoti topildi, lekin faylni yuborib bo‘lmadi.\n"
            "File ID eskirgan yoki Telegram faylga ruxsat bermayapti."
        )


BROADCAST_TARGET_LABELS = {
    "all": "👥 Hammaga",
    "male": "👨 Erkaklar",
    "female": "👩 Ayollar",
}


@router.message(F.text == BTN_BROADCAST)
async def broadcast_prompt(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    await message.answer(
        "📣 <b>Reklama yuborish</b>\n\n"
        "Kimlarga yuboramiz? Quyidan tanlang.",
        reply_markup=broadcast_target_kb(),
    )


@router.callback_query(F.data.startswith(f"{AdminCB.BROADCAST_TARGET}:"))
async def broadcast_set_target(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    target = callback.data.rsplit(":", 1)[1]
    if target not in BROADCAST_TARGET_LABELS:
        target = "all"

    await state.set_state(BroadcastState.waiting_for_message)
    await state.update_data(target=target)
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await callback.message.answer(
        f"🎯 Qabul qiluvchilar: <b>{BROADCAST_TARGET_LABELS[target]}</b>\n\n"
        "Endi yuboriladigan xabarni yuboring.\n"
        "Matn, rasm, video yoki document yuborishingiz mumkin.\n\n"
        "Bekor qilish: /cancel yoki 🏠 Bosh menu"
    )
    await callback.answer()


@router.message(BroadcastState.waiting_for_message)
async def broadcast_send(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return

    data = await state.get_data()
    target = data.get("target", "all")
    gender = target if target in ("male", "female") else None

    user_ids = await db.get_all_user_ids(gender)
    await state.clear()
    if not user_ids:
        await message.answer(
            f"📭 <b>{BROADCAST_TARGET_LABELS.get(target, '👥 Hammaga')}</b> bo‘yicha foydalanuvchi yo‘q.",
            reply_markup=admin_main_kb(),
        )
        return

    status_message = await message.answer(
        f"📣 Reklama yuborish boshlandi...\n"
        f"🎯 {BROADCAST_TARGET_LABELS.get(target, '👥 Hammaga')}\n"
        f"👥 Jami: <b>{len(user_ids)}</b>"
    )

    bot = message.bot
    from_chat = message.chat.id
    msg_id = message.message_id
    recorded: list = []

    async def send_one(uid: int) -> None:
        sent = await bot.copy_message(chat_id=uid, from_chat_id=from_chat, message_id=msg_id)
        recorded.append((uid, sent.message_id))

    async def job() -> None:
        sent, failed = await run_broadcast(user_ids, send_one, status_message)
        await db.save_broadcast_messages(recorded)
        try:
            await status_message.edit_text(
                "✅ <b>Reklama yuborish yakunlandi</b>\n\n"
                f"📨 Yuborildi: <b>{sent}</b>\n"
                f"⚠️ Yetib bormadi: <b>{failed}</b>\n\n"
                "Xato bo‘lsa — quyidagi tugma bilan o‘chiring (48 soat ichida):",
                reply_markup=broadcast_delete_kb(),
            )
        except Exception:
            pass

    asyncio.create_task(job())
    await message.answer(
        "✅ Reklama fonda yuborilmoqda — holatini yuqoridagi xabarda ko‘rasiz.",
        reply_markup=admin_main_kb(),
    )


@router.callback_query(F.data == AdminCB.BCAST_DEL)
async def broadcast_delete(callback: CallbackQuery, bot: Bot) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    messages = await db.get_broadcast_messages()
    await callback.answer("O‘chirilmoqda...")
    if not messages:
        await callback.message.answer("❌ O‘chiriladigan reklama topilmadi (yoki allaqachon o‘chirilgan).")
        return

    status = await callback.message.answer(f"🗑 Reklama o‘chirilmoqda... ({len(messages)})")

    async def job() -> None:
        deleted = 0
        failed = 0
        for row in messages:
            try:
                await bot.delete_message(row["user_id"], row["message_id"])
                deleted += 1
            except Exception:
                failed += 1
            await asyncio.sleep(0.03)
        await db.clear_broadcast_messages()
        try:
            await status.edit_text(
                "✅ <b>Reklama o‘chirildi</b>\n\n"
                f"🗑 O‘chirildi: <b>{deleted}</b>\n"
                f"⚠️ O‘chmadi (48 soat o‘tgan/bloklagan): <b>{failed}</b>"
            )
        except Exception:
            pass

    asyncio.create_task(job())


@router.message(F.text == BTN_SEND_USER)
async def direct_message_prompt(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    await state.set_state(DirectMessageState.waiting_for_user_id)
    await message.answer(
        "✉️ <b>Bitta foydalanuvchiga xabar</b>\n\n"
        "Foydalanuvchining Telegram ID raqamini yuboring.\n"
        "ID ni Excel eksportdagi <b>Telegram ID</b> ustunidan olasiz."
    )


@router.message(DirectMessageState.waiting_for_user_id, F.text)
async def direct_message_user_id(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return

    try:
        user_id = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Telegram ID faqat raqamlardan iborat bo‘lishi kerak.")
        return

    user = await db.get_user_by_telegram_id(user_id)
    if not user:
        await message.answer(
            "❌ Bu ID bazada topilmadi.\n\n"
            "Foydalanuvchi avval botga /start bosgan bo‘lishi kerak."
        )
        return

    await state.update_data(target_user_id=user_id)
    await state.set_state(DirectMessageState.waiting_for_message)
    username = f"@{user['username']}" if user.get("username") else "-"
    await message.answer(
        "✅ <b>Foydalanuvchi topildi</b>\n\n"
        f"👤 Ism: <b>{user.get('full_name') or '-'}</b>\n"
        f"🔗 Username: <b>{username}</b>\n"
        f"🆔 ID: <code>{user_id}</code>\n\n"
        "Endi yuboriladigan xabarni yuboring."
    )


@router.message(DirectMessageState.waiting_for_message)
async def direct_message_send(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return

    data = await state.get_data()
    user_id = data.get("target_user_id")
    if not user_id:
        await state.clear()
        await message.answer("❌ Sessiya yo‘qoldi. Qaytadan urinib ko‘ring.", reply_markup=admin_main_kb())
        return

    sent = await copy_admin_message_to_user(message, int(user_id))
    await state.clear()
    if sent:
        await message.answer(f"✅ Xabar yuborildi: <code>{user_id}</code>", reply_markup=admin_main_kb())
    else:
        await message.answer(
            "❌ Xabar yuborilmadi. Foydalanuvchi botni bloklagan bo‘lishi mumkin.",
            reply_markup=admin_main_kb(),
        )


@router.message(F.text == BTN_STATS)
async def stats(message: Message) -> None:
    if await deny_non_super(message):
        return
    users_count = await db.count_users()
    movies_count = await db.count_movies()
    feedback_count = await db.count_feedback()
    latest_movies = await db.get_latest_movies(5)
    gender_counts = await db.get_gender_counts()
    premium_count = await db.count_premium()
    db_size = format_bytes(db.get_db_size())

    latest = "\n".join(f"• <code>{movie['code']}</code> - {movie.get('created_at') or '-'}" for movie in latest_movies)
    if not latest:
        latest = "Hali kino qo‘shilmagan."

    await message.answer(
        "📊 <b>Statistika</b>\n\n"
        f"👥 Foydalanuvchilar: <b>{users_count}</b>\n"
        f"   ├ 👨 Erkak: <b>{gender_counts['male']}</b>\n"
        f"   ├ 👩 Ayol: <b>{gender_counts['female']}</b>\n"
        f"   └ ❔ Noma’lum: <b>{gender_counts['unknown']}</b>\n"
        f"💎 Premium: <b>{premium_count}</b>\n"
        f"🎬 Kinolar: <b>{movies_count}</b>\n"
        f"⭐ Feedbacklar: <b>{feedback_count}</b>\n"
        f"💾 DB hajmi: <b>{db_size}</b>\n\n"
        f"🆕 <b>Oxirgi kinolar:</b>\n{latest}"
    )


@router.message(F.text == BTN_EXPORT_DB)
async def export_db(message: Message) -> None:
    if await deny_non_super(message):
        return

    await db.checkpoint()
    users_count = await db.count_users()
    movies_count = await db.count_movies()
    feedback_count = await db.count_feedback()
    users = await db.get_all_users()
    movies = await db.get_all_movies(100000)
    feedback_rows = await db.get_all_feedback()
    exported_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    export_path = Path("data") / f"bot_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    create_xlsx(
        export_path,
        {
            "Statistika": [
                ["Ko'rsatkich", "Qiymat"],
                ["Foydalanuvchilar soni", users_count],
                ["Kinolar soni", movies_count],
                ["Feedbacklar soni", feedback_count],
                ["DB hajmi", format_bytes(db.get_db_size())],
                ["Eksport vaqti", exported_at],
            ],
            "Foydalanuvchilar": [
                ["ID", "Telegram ID", "Username", "Ism", "Jins", "Qo'shilgan vaqt"],
                *[
                    [
                        user.get("id"),
                        user.get("telegram_id"),
                        user.get("username") or "",
                        user.get("full_name") or "",
                        GENDER_EXPORT_LABELS.get(user.get("gender"), ""),
                        user.get("created_at") or "",
                    ]
                    for user in users
                ],
            ],
            "Kinolar": [
                ["ID", "Kod", "Nomi", "File ID", "Fayl turi", "Qo'shilgan vaqt"],
                *[
                    [
                        movie.get("id"),
                        movie.get("code"),
                        movie.get("title") or "",
                        movie.get("file_id"),
                        movie.get("file_type") or "",
                        movie.get("created_at") or "",
                    ]
                    for movie in movies
                ],
            ],
            "Feedback": [
                [
                    "ID",
                    "Telegram ID",
                    "Username",
                    "Ism",
                    "Kino kodi",
                    "Baho",
                    "Fikr / taklif",
                    "Turi",
                    "Vaqt",
                ],
                *[
                    [
                        row.get("id"),
                        row.get("telegram_id"),
                        row.get("username") or "",
                        row.get("full_name") or "",
                        row.get("movie_code") or "",
                        row.get("rating") or "",
                        row.get("message") or "",
                        row.get("feedback_type") or "",
                        row.get("created_at") or "",
                    ]
                    for row in feedback_rows
                ],
            ],
        },
    )

    await message.answer_document(
        FSInputFile(export_path, filename=export_path.name),
        caption=(
            "📤 <b>Excel eksport tayyor</b>\n\n"
            f"👥 Foydalanuvchilar: <b>{users_count}</b>\n"
            f"🎬 Kinolar: <b>{movies_count}</b>\n"
            f"⭐ Feedbacklar: <b>{feedback_count}</b>"
        ),
    )


# =========================
# ADMINLAR BOSHQARUVI (faqat bosh admin)
# =========================
def admins_text(admins: list[dict]) -> str:
    lines = ["👮 <b>Adminlar boshqaruvi</b>\n"]
    if admins:
        lines.append("Oddiy adminlar (faqat kino qo‘shish/o‘chirish):")
        for index, admin in enumerate(admins, start=1):
            name = admin.get("full_name") or "—"
            lines.append(f"{index}. <b>{name}</b> — <code>{admin['telegram_id']}</code>")
    else:
        lines.append("Hozircha qo‘shilgan oddiy admin yo‘q.")
    lines.append("\nℹ️ Bosh adminlar <code>.env</code> orqali belgilanadi.")
    return "\n".join(lines)


@router.message(F.text == BTN_MANAGE_ADMINS)
async def manage_admins(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    admins = await db.get_admins()
    await message.answer(admins_text(admins), reply_markup=admins_manage_kb(admins))


@router.callback_query(F.data == AdminCB.ADMIN_ADD)
async def admin_add_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.set_state(AddAdminState.waiting_for_id)
    await callback.message.answer(
        "➕ <b>Yangi admin</b>\n\n"
        "Admin qilmoqchi bo‘lgan foydalanuvchining <b>Telegram ID</b> raqamini yuboring.\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AddAdminState.waiting_for_id, F.text)
async def admin_add_save(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    try:
        new_id = int(message.text.strip())
    except ValueError:
        await message.answer("❌ Telegram ID faqat raqamlardan iborat bo‘lishi kerak.")
        return

    if is_super_admin(new_id):
        await state.clear()
        await message.answer("ℹ️ Bu foydalanuvchi allaqachon bosh admin.", reply_markup=admin_main_kb())
        return

    user = await db.get_user_by_telegram_id(new_id)
    full_name = user.get("full_name") if user else None
    await db.add_admin(new_id, full_name, message.from_user.id)
    await state.clear()

    admins = await db.get_admins()
    await message.answer(f"✅ Admin qo‘shildi: <code>{new_id}</code>", reply_markup=admin_main_kb())
    await message.answer(admins_text(admins), reply_markup=admins_manage_kb(admins))


@router.callback_query(F.data.startswith(f"{AdminCB.ADMIN_DEL}:"))
async def admin_remove(callback: CallbackQuery) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    try:
        target = int(callback.data.rsplit(":", 1)[1])
    except ValueError:
        await callback.answer("❌ Xatolik", show_alert=True)
        return

    removed = await db.remove_admin(target)
    admins = await db.get_admins()
    try:
        await callback.message.edit_text(admins_text(admins), reply_markup=admins_manage_kb(admins))
    except Exception:
        pass
    await callback.answer("✅ O‘chirildi" if removed else "Topilmadi")


# =========================
# KANALLAR BOSHQARUVI (faqat bosh admin)
# =========================
def channels_text(channels: list[dict]) -> str:
    lines = ["📢 <b>Majburiy obuna kanallari</b>\n"]
    if channels:
        for index, channel in enumerate(channels, start=1):
            link = channel.get("link") or ""
            extra = f" — {link}" if link else ""
            lines.append(f"{index}. <code>{channel['username']}</code>{extra}")
    else:
        lines.append("Hozircha kanal yo‘q. Obuna talab qilinmaydi.")
    lines.append(
        "\n⚠️ Tekshiruv ishlashi uchun bot kanalga <b>admin</b> qilingan bo‘lsin.\n"
        "Yopiq kanal uchun: <code>@kanal | https://t.me/+havola</code>"
    )
    return "\n".join(lines)


@router.message(F.text == BTN_MANAGE_CHANNELS)
async def manage_channels(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    channels = await db.get_channels()
    await message.answer(channels_text(channels), reply_markup=channels_manage_kb(channels))


@router.callback_query(F.data == AdminCB.CH_ADD)
async def channel_add_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.set_state(AddChannelState.waiting_for_channel)
    await callback.message.answer(
        "➕ <b>Yangi kanal</b>\n\n"
        "Kanal <b>@username</b> yoki <b>-100...</b> ID sini yuboring.\n"
        "Yopiq kanal uchun havola bilan: <code>@kanal | https://t.me/+havola</code>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AddChannelState.waiting_for_channel, F.text)
async def channel_add_save(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    parts = [part.strip() for part in message.text.strip().split("|", 1)]
    username = normalize_channel(parts[0])
    link = (parts[1] if len(parts) > 1 else "").strip()
    if not username:
        await message.answer("❌ Kanal noto‘g‘ri. Masalan: <code>@kanal</code> yoki <code>-100...</code>")
        return

    if link.startswith("t.me/"):
        link = f"https://{link}"
    if link and not (link.startswith("http://") or link.startswith("https://")):
        await message.answer(
            "❌ <b>Havola noto‘g‘ri.</b>\n\n"
            "Havola <code>https://t.me/...</code> ko‘rinishida bo‘lishi kerak (ID emas!).\n"
            "Masalan: <code>-1003350098274 | https://t.me/+AbCdEf123</code>"
        )
        return

    if username.startswith("-100") and not link:
        await message.answer(
            "⚠️ <b>Yopiq kanal uchun havola shart.</b>\n\n"
            "Format: <code>-100... | https://t.me/+havola</code>\n"
            "Aks holda foydalanuvchi kanalga o‘ta olmaydi."
        )
        return

    await db.add_channel(username, link)
    clear_subscription_cache()
    await state.clear()

    channels = await db.get_channels()
    await message.answer(f"✅ Kanal qo‘shildi: <code>{username}</code>", reply_markup=admin_main_kb())
    await message.answer(channels_text(channels), reply_markup=channels_manage_kb(channels))


@router.callback_query(F.data.startswith(f"{AdminCB.CH_DEL}:"))
async def channel_remove(callback: CallbackQuery) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    username = callback.data.split(":", 2)[-1]
    removed = await db.remove_channel(username)
    clear_subscription_cache()
    channels = await db.get_channels()
    try:
        await callback.message.edit_text(channels_text(channels), reply_markup=channels_manage_kb(channels))
    except Exception:
        pass
    await callback.answer("✅ O‘chirildi" if removed else "Topilmadi")


# =========================
# KONKURS BOSHQARUVI (faqat bosh admin)
# =========================
@router.message(F.text == BTN_CONTEST)
async def manage_contest(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    contest = await db.get_latest_contest()
    text = (
        "🏆 <b>Konkurs boshqaruvi</b>\n\n"
        "Joriy natija (foydalanuvchilar shuni ko‘radi):\n\n"
        f"{format_contest(contest)}"
    )
    await message.answer(text, reply_markup=contest_manage_kb(contest))


@router.callback_query(F.data == AdminCB.CONTEST_ADD)
async def contest_add_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.set_state(AddContestState.waiting_for_title)
    await callback.message.answer(
        "🏆 <b>Yangi konkurs natijasi</b>\n\n"
        "1-qadam: konkurs <b>nomini</b> yuboring.\n"
        "Masalan: <code>Iyun oyi konkursi</code>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(AddContestState.waiting_for_title, F.text)
async def contest_add_title(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    title = message.text.strip()
    if len(title) < 2:
        await message.answer("❗ Konkurs nomi juda qisqa. Qaytadan yuboring.")
        return
    await state.update_data(title=title)
    await state.set_state(AddContestState.waiting_for_winners)
    await message.answer(
        "2-qadam: <b>g‘oliblarni</b> yuboring.\n"
        "Har bir g‘olibni alohida qatorda yozing (ism, @username yoki sovg‘a bilan).\n\n"
        "Masalan:\n"
        "<code>1. @ali — 100 ming so‘m\n2. @vali — AirPods\n3. @soli — kitob</code>"
    )


@router.message(AddContestState.waiting_for_winners, F.text)
async def contest_add_winners(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    winners = message.text.strip()
    if len(winners) < 2:
        await message.answer("❗ G‘oliblar ro‘yxati bo‘sh. Qaytadan yuboring.")
        return

    data = await state.get_data()
    title = data.get("title", "Konkurs")
    await db.add_contest(title, winners)
    await state.clear()

    contest = await db.get_latest_contest()
    await message.answer(
        "✅ <b>Konkurs natijasi saqlandi.</b>\n"
        "Foydalanuvchilar buni <b>🏆 G‘oliblar</b> tugmasidan ko‘radi.",
        reply_markup=admin_main_kb(),
    )
    await message.answer(format_contest(contest), reply_markup=contest_manage_kb(contest))


@router.callback_query(F.data.startswith(f"{AdminCB.CONTEST_DEL}:"))
async def contest_remove(callback: CallbackQuery) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    try:
        contest_id = int(callback.data.rsplit(":", 1)[1])
    except ValueError:
        await callback.answer("❌ Xatolik", show_alert=True)
        return

    removed = await db.delete_contest(contest_id)
    contest = await db.get_latest_contest()
    text = (
        "🏆 <b>Konkurs boshqaruvi</b>\n\n"
        "Joriy natija (foydalanuvchilar shuni ko‘radi):\n\n"
        f"{format_contest(contest)}"
    )
    try:
        await callback.message.edit_text(text, reply_markup=contest_manage_kb(contest))
    except Exception:
        pass
    await callback.answer("✅ O‘chirildi" if removed else "Topilmadi")


# =========================
# AKSIYA / REFERAL KONKURS REKLAMASI (faqat bosh admin)
# =========================
def _normalize_promo_url(value: str) -> str | None:
    value = value.strip()
    if value.startswith("@"):
        return f"https://t.me/{value[1:]}"
    if value.startswith("t.me/"):
        return f"https://{value}"
    if value.startswith("http://") or value.startswith("https://"):
        return value
    return None


def promo_panel_text(promo: dict) -> str:
    holat = "✅ Yoqilgan" if promo["enabled"] else "❌ O‘chiq"
    return (
        "🎁 <b>Aksiya / Konkurs reklamasi</b>\n\n"
        f"Holat: <b>{holat}</b>\n"
        f"🔗 Havola: {escape(promo['url'])}\n"
        f"🔘 Tugma: {escape(promo['btn'])}\n\n"
        "<b>Foydalanuvchi ko‘radigan matn:</b>\n"
        f"{promo['text']}"
    )


@router.message(F.text == BTN_PROMO_ADMIN)
async def manage_promo(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    promo = await get_promo()
    await message.answer(promo_panel_text(promo), reply_markup=promo_admin_kb(promo["enabled"]))


@router.callback_query(F.data == AdminCB.PROMO_EDIT)
async def promo_edit_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.set_state(PromoState.waiting_text)
    await callback.message.answer(
        "✏️ <b>1/3 — E'lon matni</b>\n\n"
        "Foydalanuvchilarga ko‘rinadigan matnni yuboring (HTML mumkin: &lt;b&gt;...&lt;/b&gt;).\n"
        "O‘zgartirmaslik uchun <code>-</code> yuboring."
    )
    await callback.answer()


@router.message(PromoState.waiting_text, F.text)
async def promo_set_text(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    val = message.text.strip()
    await state.update_data(text=(None if val == "-" else val))
    await state.set_state(PromoState.waiting_btn)
    await message.answer(
        "✏️ <b>2/3 — Tugma matni</b>\n\n"
        "Masalan: <code>🎁 Konkursda qatnashish</code>\n"
        "O‘zgartirmaslik uchun <code>-</code> yuboring."
    )


@router.message(PromoState.waiting_btn, F.text)
async def promo_set_btn(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    val = message.text.strip()
    await state.update_data(btn=(None if val == "-" else val))
    await state.set_state(PromoState.waiting_url)
    await message.answer(
        "✏️ <b>3/3 — Havola</b>\n\n"
        "Masalan: <code>@hamroh_aibot</code> yoki <code>https://t.me/hamroh_aibot</code>\n"
        "O‘zgartirmaslik uchun <code>-</code> yuboring."
    )


@router.message(PromoState.waiting_url, F.text)
async def promo_set_url(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    val = message.text.strip()
    url = None
    if val != "-":
        url = _normalize_promo_url(val)
        if not url:
            await message.answer("❌ Havola noto‘g‘ri. Masalan: <code>@hamroh_aibot</code> yoki <code>https://t.me/...</code>")
            return

    data = await state.get_data()
    await set_promo(enabled=True, text=data.get("text"), btn=data.get("btn"), url=url)
    await state.clear()

    promo = await get_promo()
    await message.answer("✅ <b>Saqlandi va yoqildi.</b>", reply_markup=admin_main_kb())
    await message.answer(promo_panel_text(promo), reply_markup=promo_admin_kb(promo["enabled"]))


@router.callback_query(F.data == AdminCB.PROMO_TOGGLE)
async def promo_toggle(callback: CallbackQuery) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    promo = await get_promo()
    await set_promo(enabled=not promo["enabled"])
    promo = await get_promo()
    try:
        await callback.message.edit_text(promo_panel_text(promo), reply_markup=promo_admin_kb(promo["enabled"]))
    except Exception:
        pass
    await callback.answer("✅ Yoqildi" if promo["enabled"] else "❌ O‘chirildi")


@router.callback_query(F.data == AdminCB.PROMO_SEND)
async def promo_send(callback: CallbackQuery, bot: Bot) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    promo = await get_promo()
    if not promo["enabled"]:
        await callback.answer("Avval konkursni yoqing", show_alert=True)
        return

    user_ids = await db.get_all_user_ids()
    await callback.answer("Yuborish boshlandi")
    if not user_ids:
        await callback.message.answer("📭 Bazada foydalanuvchilar yo‘q.")
        return

    status = await callback.message.answer(
        f"📣 Konkurs reklamasi yuborilmoqda...\n👥 Jami: <b>{len(user_ids)}</b>"
    )
    markup = promo_kb(promo["btn"], promo["url"])
    text = promo["text"]
    recorded: list = []

    async def send_one(uid: int) -> None:
        sent = await bot.send_message(uid, text, reply_markup=markup)
        recorded.append((uid, sent.message_id))

    async def job() -> None:
        sent, failed = await run_broadcast(user_ids, send_one, status)
        await db.save_broadcast_messages(recorded)
        try:
            await status.edit_text(
                "✅ <b>Konkurs reklamasi yuborildi</b>\n\n"
                f"📨 Yuborildi: <b>{sent}</b>\n"
                f"⚠️ Yetib bormadi: <b>{failed}</b>\n\n"
                "Xato bo‘lsa — quyidagi tugma bilan o‘chiring (48 soat ichida):",
                reply_markup=broadcast_delete_kb(),
            )
        except Exception:
            pass

    asyncio.create_task(job())


# =========================
# START BANNER (faqat bosh admin)
# =========================
@router.message(F.text == BTN_BANNER)
async def manage_banner(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    banner = await db.get_setting("start_banner")
    if banner:
        try:
            await message.answer_photo(
                banner,
                caption="🖼 <b>Joriy start banner</b>\n\nFoydalanuvchilar /start bosganda shu rasm ko‘rinadi.",
                reply_markup=banner_manage_kb(True),
            )
            return
        except Exception:
            pass
    await message.answer(
        "🖼 <b>Start banner</b>\n\n"
        "Hozircha banner yo‘q — /start da oddiy matn ko‘rsatiladi.\n"
        "Chiroyli rasm o‘rnatish uchun pastdagi tugmani bosing.",
        reply_markup=banner_manage_kb(False),
    )


@router.callback_query(F.data == AdminCB.BANNER_SET)
async def banner_set_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.set_state(BannerState.waiting_for_photo)
    await callback.message.answer(
        "🖼 Banner uchun <b>rasm</b> yuboring.\nBekor qilish: /cancel"
    )
    await callback.answer()


@router.message(BannerState.waiting_for_photo, F.photo)
async def banner_save(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    file_id = message.photo[-1].file_id
    await db.set_setting("start_banner", file_id)
    await state.clear()
    await message.answer("✅ Banner o‘rnatildi! Endi /start da ko‘rinadi.", reply_markup=admin_main_kb())


@router.message(BannerState.waiting_for_photo)
async def banner_invalid(message: Message) -> None:
    if await deny_non_super(message):
        return
    await message.answer("❗ Iltimos, <b>rasm</b> yuboring (yoki /cancel).")


@router.callback_query(F.data == AdminCB.BANNER_DEL)
async def banner_remove(callback: CallbackQuery) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await db.set_setting("start_banner", "")
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await callback.message.answer("🗑 Banner o‘chirildi.", reply_markup=admin_main_kb())
    await callback.answer("O‘chirildi")


# =========================
# PREMIUM TASDIQLASH (faqat bosh admin)
# =========================
@router.callback_query(F.data.startswith(f"{AdminCB.PREMIUM_OK}:"))
async def premium_approve(callback: CallbackQuery, bot: Bot) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    parts = callback.data.split(":")  # a:premok:<uid>:<tier>
    try:
        uid = int(parts[2])
        tier = parts[3]
    except (IndexError, ValueError):
        await callback.answer("❌ Xatolik", show_alert=True)
        return

    days = PREMIUM_TIERS.get(tier, {}).get("days", 30)
    until = await db.extend_premium(uid, days)
    try:
        await bot.send_message(
            uid,
            "🎉 <b>Premium yoqildi!</b>\n\n"
            f"⏳ Amal qiladi: <b>{until}</b> gacha\n"
            "✅ Endi pulli kinolar va majburiy obunasiz kirish ochiq. Rohatlaning! 🍿",
        )
    except Exception:
        logger.exception("Failed to notify user %s about premium", uid)
    try:
        await callback.message.edit_text(callback.message.html_text + "\n\n✅ <b>Tasdiqlandi</b>")
    except Exception:
        pass
    await callback.answer("✅ Tasdiqlandi")


@router.callback_query(F.data.startswith(f"{AdminCB.PREMIUM_OK1}:"))
async def premium_approve_single(callback: CallbackQuery, bot: Bot) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    parts = callback.data.split(":")  # a:premok1:<uid>:<code>
    try:
        uid = int(parts[2])
        code = parts[3]
    except (IndexError, ValueError):
        await callback.answer("❌ Xatolik", show_alert=True)
        return

    await db.add_purchase(uid, code)
    try:
        await bot.send_message(
            uid,
            "🎬 <b>Kino ochildi!</b>\n\n"
            f"🔑 Kod: <code>{code}</code>\n"
            "Kodni botga yuboring va kinoni oling 🍿",
        )
    except Exception:
        logger.exception("Failed to notify user %s about single purchase", uid)
    try:
        await callback.message.edit_text(callback.message.html_text + "\n\n✅ <b>Tasdiqlandi (1 kino)</b>")
    except Exception:
        pass
    await callback.answer("✅ Tasdiqlandi")


@router.callback_query(F.data.startswith(f"{AdminCB.PREMIUM_NO}:"))
async def premium_reject(callback: CallbackQuery, bot: Bot) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    try:
        uid = int(callback.data.split(":")[2])
    except (IndexError, ValueError):
        await callback.answer("❌ Xatolik", show_alert=True)
        return
    try:
        await bot.send_message(
            uid,
            "❌ <b>To‘lov tasdiqlanmadi.</b>\n\n"
            "Chek noto‘g‘ri yoki to‘lov topilmadi. Qayta urinib ko‘ring.",
        )
    except Exception:
        pass
    try:
        await callback.message.edit_text(callback.message.html_text + "\n\n❌ <b>Rad etildi</b>")
    except Exception:
        pass
    await callback.answer("Rad etildi")


# =========================
# PREMIUM TARIFLAR SOZLAMASI (faqat bosh admin)
# =========================
async def tariff_panel_text() -> str:
    card, name = await get_card()
    lines = [
        "💳 <b>Premium sozlamalari</b>\n",
        f"💳 Karta: <code>{escape(card)}</code>",
        f"👤 Egasi: <b>{escape(name)}</b>\n",
        "<b>Narxlar:</b>",
    ]
    for key, tier in PREMIUM_TIERS.items():
        lines.append(f"• {tier['label']} ({tier['days']} kun): <b>{await get_tier_price(key)}</b>")
    lines.append(f"• 🎬 1 kino: <b>{await get_single_price()}</b>")
    return "\n".join(lines)


@router.message(F.text == BTN_TARIFF)
async def manage_tariff(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.clear()
    await message.answer(await tariff_panel_text(), reply_markup=tariff_manage_kb())


@router.callback_query(F.data == AdminCB.TARIFF_CARD)
async def tariff_card_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.set_state(TariffState.waiting_value)
    await state.update_data(tariff_field="card")
    await callback.message.answer(
        "💳 <b>Karta va egasini yuboring</b>\n\n"
        "Format: <code>karta | Egasi ismi</code>\n"
        "Masalan: <code>5614 6847 0670 3079 | Sohibjon Rabbimov</code>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.callback_query(F.data.startswith(f"{AdminCB.TARIFF_PRICE}:"))
async def tariff_price_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    field = callback.data.split(":", 2)[-1]  # week/month/3month/full/single
    await state.set_state(TariffState.waiting_value)
    await state.update_data(tariff_field=f"price:{field}")
    await callback.message.answer(
        "✏️ <b>Yangi narxni yuboring</b>\n\n"
        "Masalan: <code>25 000 so‘m</code>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(TariffState.waiting_value, F.text)
async def tariff_value_received(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    data = await state.get_data()
    field = data.get("tariff_field", "")
    value = message.text.strip()
    await state.clear()

    if field == "card":
        parts = [p.strip() for p in value.split("|", 1)]
        card = parts[0]
        name = parts[1] if len(parts) > 1 else ""
        await db.set_setting("premium_card", card)
        if name:
            await db.set_setting("premium_card_name", name)
        await message.answer("✅ Karta yangilandi.", reply_markup=admin_main_kb())
    elif field.startswith("price:"):
        key = field.split(":", 1)[1]
        setting_key = "premium_price_single" if key == "single" else f"premium_price_{key}"
        await db.set_setting(setting_key, value)
        await message.answer("✅ Narx yangilandi.", reply_markup=admin_main_kb())
    else:
        await message.answer("❌ Sessiya yo‘qoldi.", reply_markup=admin_main_kb())
        return

    await message.answer(await tariff_panel_text(), reply_markup=tariff_manage_kb())


# =========================
# FOYDALANUVCHI BOSHQARUVI (faqat bosh admin)
# =========================
async def user_card_text(user: dict) -> str:
    uid = user["telegram_id"]
    name = escape(user.get("full_name") or "-")
    uname = f"@{user['username']}" if user.get("username") else "—"
    prem = await db.is_premium(uid)
    prem_txt = f"✅ {user.get('premium_until')} gacha" if prem else "❌ yo‘q"
    blocked = "🚫 Bloklangan" if user.get("blocked") else "✅ Faol"
    return (
        "👤 <b>Foydalanuvchi</b>\n\n"
        f"Ism: <b>{name}</b>\n"
        f"Username: {uname}\n"
        f"🆔 ID: <code>{uid}</code>\n"
        f"💎 Premium: {prem_txt}\n"
        f"Holat: {blocked}"
    )


@router.message(F.text == BTN_USERS)
async def manage_users(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    await state.set_state(ManageUserState.waiting_query)
    await message.answer(
        "👤 <b>Foydalanuvchi boshqaruvi</b>\n\n"
        "Foydalanuvchining <b>@username</b> yoki <b>Telegram ID</b> sini yuboring.\n"
        "Bekor qilish: /cancel"
    )


@router.message(ManageUserState.waiting_query, F.text)
async def manage_users_find(message: Message, state: FSMContext) -> None:
    if await deny_non_super(message):
        return
    query = message.text.strip()
    await state.clear()

    user = None
    if query.lstrip("@").isdigit() and not query.startswith("@"):
        user = await db.get_user_by_telegram_id(int(query))
    else:
        user = await db.get_user_by_username(query)
        if not user and query.isdigit():
            user = await db.get_user_by_telegram_id(int(query))

    if not user:
        await message.answer(
            "❌ Topilmadi. Foydalanuvchi avval botga /start bosgan bo‘lishi kerak.",
            reply_markup=admin_main_kb(),
        )
        return

    await message.answer(
        await user_card_text(user),
        reply_markup=user_manage_kb(user["telegram_id"], bool(user.get("blocked"))),
    )


async def _refresh_user_card(callback: CallbackQuery, uid: int) -> None:
    user = await db.get_user_by_telegram_id(uid)
    if not user:
        return
    try:
        await callback.message.edit_text(
            await user_card_text(user),
            reply_markup=user_manage_kb(uid, bool(user.get("blocked"))),
        )
    except Exception:
        pass


@router.callback_query(F.data.startswith(f"{AdminCB.USER_BLOCK}:"))
async def user_block(callback: CallbackQuery, bot: Bot) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    uid = int(callback.data.split(":")[-1])
    if uid in ADMINS:
        await callback.answer("Adminni bloklab bo‘lmaydi", show_alert=True)
        return
    await db.set_blocked(uid, True)
    blocklist.block(uid)
    try:
        await bot.send_message(
            uid,
            "🚫 <b>Siz bloklandingiz.</b>\n\nBotdan foydalanish to‘xtatildi.",
        )
    except Exception:
        pass
    await _refresh_user_card(callback, uid)
    await callback.answer("🚫 Bloklandi")


@router.callback_query(F.data.startswith(f"{AdminCB.USER_UNBLOCK}:"))
async def user_unblock(callback: CallbackQuery) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    uid = int(callback.data.split(":")[-1])
    await db.set_blocked(uid, False)
    blocklist.unblock(uid)
    await _refresh_user_card(callback, uid)
    await callback.answer("✅ Blokdan chiqarildi")


@router.callback_query(F.data.startswith(f"{AdminCB.USER_PREMIUM}:"))
async def user_premium_menu(callback: CallbackQuery) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    uid = int(callback.data.split(":")[-1])
    await callback.message.answer(
        f"💎 <code>{uid}</code> ga qancha muddatga premium beriladi?",
        reply_markup=user_premium_grant_kb(uid),
    )
    await callback.answer()


@router.callback_query(F.data.startswith(f"{AdminCB.USER_PREM_SET}:"))
async def user_premium_set(callback: CallbackQuery, bot: Bot) -> None:
    if not is_super_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    parts = callback.data.split(":")  # a:upset:<uid>:<days>
    try:
        uid = int(parts[2])
        days = int(parts[3])
    except (IndexError, ValueError):
        await callback.answer("❌ Xatolik", show_alert=True)
        return
    until = await db.extend_premium(uid, days)
    try:
        await bot.send_message(
            uid,
            "🎉 <b>Sizga Premium berildi!</b>\n\n"
            f"⏳ Amal qiladi: <b>{until}</b> gacha\n"
            "✅ Pulli kinolar va obunasiz kirish ochiq. Rohatlaning! 🍿",
        )
    except Exception:
        pass
    try:
        await callback.message.edit_text(f"✅ <code>{uid}</code> ga {days} kun premium berildi.\n⏳ {until} gacha.")
    except Exception:
        pass
    await callback.answer("✅ Berildi")
