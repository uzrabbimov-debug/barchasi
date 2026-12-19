import asyncio
import logging
from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import ADMINS, BOT_NAME, BOT_USERNAME
from database.db import db
from keyboards.admin_kb import premium_approve_kb, premium_single_approve_kb
from keyboards.user_kb import (
    BTN_CATEGORIES,
    BTN_FEEDBACK,
    BTN_GET_MOVIE,
    BTN_HELP,
    BTN_HOME,
    BTN_NEW,
    BTN_PREMIUM,
    BTN_PROMO,
    BTN_SEARCH,
    BTN_TOP,
    BTN_WINNERS,
    UserCB,
    age_confirm_kb,
    categories_kb,
    join_channel_kb,
    movies_buttons_kb,
    paginated_movies_kb,
    part_kb,
    premium_tiers_kb,
    promo_kb,
    rating_kb,
    user_main_kb,
)
from utils.categories import category_label
from utils.misc import MOVIE_FOOTER, format_contest, is_valid_code, normalize_code
from utils.premium import (
    PREMIUM_TIERS,
    get_single_price,
    get_tier_price,
    premium_offer_text,
    premium_pay_text,
    single_pay_text,
)
from utils.promo import get_promo
from utils.subscription import check_user_subscribed, get_channels_for_kb, get_missing_channels_for_kb

logger = logging.getLogger(__name__)
router = Router()


class UserMovieState(StatesGroup):
    waiting_for_code = State()


class FeedbackState(StatesGroup):
    waiting_for_movie_feedback = State()
    waiting_for_general_feedback = State()


class SearchState(StatesGroup):
    waiting_for_query = State()


class PremiumState(StatesGroup):
    waiting_for_receipt = State()


def bot_info_text() -> str:
    username = BOT_USERNAME.strip().lstrip("@")
    lines = [f"<b>Bot:</b> {escape(BOT_NAME)}"]
    if username:
        url = f"https://t.me/{username}"
        lines.append(f"<b>Link:</b> <a href=\"{url}\">{url}</a>")
    return "\n".join(lines)


async def _send_movie_file(message: Message, file_id: str, file_type: str, caption: str,
                           reply_markup=None):
    """Bitta kino faylini yuboradi (video bo'lmasa document'ga qaytadi),
    forward/saqlashni cheklaydi. Yuborilgan Message ni (yoki None) qaytaradi."""
    try:
        if file_type == "document":
            return await message.answer_document(file_id, caption=caption, protect_content=True, reply_markup=reply_markup)
        return await message.answer_video(file_id, caption=caption, protect_content=True, reply_markup=reply_markup)
    except Exception:
        logger.exception("Failed to send movie file as %s", file_type)
        try:
            return await message.answer_document(file_id, caption=caption, protect_content=True, reply_markup=reply_markup)
        except Exception:
            logger.exception("Failed to send movie file as fallback document")
            return None


async def _delete_later(bot: Bot, chat_id: int, message_ids: list, minutes: int) -> None:
    await asyncio.sleep(minutes * 60)
    for mid in message_ids:
        try:
            await bot.delete_message(chat_id, mid)
        except Exception:
            pass


async def show_user_menu(message: Message) -> None:
    await message.answer(
        "🏠 <b>Bosh menyu</b>\n\nNima qilamiz? Quyidan tanlang 👇",
        reply_markup=user_main_kb(),
    )


# Menyu tugmalari — feedback holatida ham bularni saqlab qolmasdan yo'naltirish kerak.
NAV_BUTTONS = {BTN_HOME, BTN_GET_MOVIE, BTN_FEEDBACK, BTN_HELP, BTN_TOP, BTN_CATEGORIES, BTN_WINNERS, BTN_PROMO, BTN_SEARCH, BTN_NEW, BTN_PREMIUM}


async def route_nav_button(message: Message, state: FSMContext) -> bool:
    """Foydalanuvchi feedback holatida menyu tugmasini bossa, uni fikr deb
    saqlamasdan tegishli bo'limga yo'naltiradi. Tugma bosilgan bo'lsa True."""
    text = message.text
    if text not in NAV_BUTTONS:
        return False

    await state.clear()
    if text == BTN_GET_MOVIE:
        await ask_movie_code(message, state)
    elif text == BTN_FEEDBACK:
        await ask_general_feedback(message, state)
    elif text == BTN_HELP:
        await help_message(message, state)
    elif text == BTN_TOP:
        await top_movies(message, state)
    elif text == BTN_CATEGORIES:
        await categories(message, state)
    elif text == BTN_WINNERS:
        await show_winners(message, state)
    elif text == BTN_PROMO:
        await show_promo(message, state)
    elif text == BTN_SEARCH:
        await ask_search(message, state)
    elif text == BTN_NEW:
        await show_new_movies(message, state)
    elif text == BTN_PREMIUM:
        await show_premium(message, state)
    else:  # BTN_HOME
        await show_user_menu(message)
    return True


@router.message(F.text == BTN_HOME)
async def user_home(message: Message, state: FSMContext) -> None:
    await state.clear()
    await show_user_menu(message)


@router.message(F.text == BTN_GET_MOVIE)
async def ask_movie_code(message: Message, state: FSMContext) -> None:
    await state.set_state(UserMovieState.waiting_for_code)
    await message.answer(
        "🔑 <b>Kino kodini yuboring</b>\n\n"
        "Kodni kanaldan olgansiz — shu yerga yuboring, kino darhol keladi 🎬\n\n"
        "Masalan: <code>K1234</code>\n\n"
        "🔎 Kod yo‘qmi? <b>Qidirish</b> orqali nom bilan toping."
    )


@router.message(F.text == BTN_FEEDBACK)
async def ask_general_feedback(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(FeedbackState.waiting_for_general_feedback)
    await message.answer(
        "💬 <b>Fikr yoki taklifingizni yozing</b>\n\n"
        "Bot, kinolar yoki xizmat bo‘yicha taklifingizni bitta xabar qilib yuboring."
    )


@router.message(FeedbackState.waiting_for_general_feedback, F.text)
async def save_general_feedback(message: Message, state: FSMContext, bot: Bot) -> None:
    if await route_nav_button(message, state):
        return

    if is_valid_code(normalize_code(message.text)):
        await state.clear()
        await send_movie_by_code(message, bot, state)
        return

    text = message.text.strip()
    if len(text) < 3:
        await message.answer("❗ Iltimos, fikringizni biroz batafsilroq yozing.")
        return

    await db.add_feedback(
        telegram_id=message.from_user.id,
        message=text,
        feedback_type="suggestion",
    )
    await state.clear()
    await message.answer(
        "✅ <b>Rahmat!</b>\n\nFikringiz adminga yetib boradi.",
        reply_markup=user_main_kb(),
    )


@router.message(F.text == BTN_HELP)
async def help_message(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "ℹ️ <b>Qanday ishlaydi?</b>\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "1️⃣ Kanaldan kino <b>kodini</b> oling\n"
        "2️⃣ Kodni shu botga yuboring\n"
        "3️⃣ Kino darhol keladi 🎬\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "🔎 Kod yo‘qmi? <b>Qidirish</b> — nom bilan toping\n"
        "🆕 <b>Yangi kinolar</b> va 🔥 <b>Top</b> ni ham ko‘ring"
    )


@router.message(F.text == BTN_TOP)
async def top_movies(message: Message, state: FSMContext) -> None:
    await state.clear()
    movies = await db.get_top_movies(10)
    if not movies:
        await message.answer("🔥 <b>Top kinolar</b>\n\nHozircha kinolar mavjud emas.")
        return

    lines = ["🔥 <b>TOP kinolar</b> — eng ko‘p ko‘rilganlar\n➖➖➖➖➖➖➖➖➖➖"]
    for index, movie in enumerate(movies, start=1):
        title = movie.get("title")
        label = f"{escape(title)} — " if title else ""
        views = movie.get("views", 0)
        lines.append(f"{index}. 🎬 {label}<code>{movie['code']}</code>  📥 {views}")
    await message.answer("\n".join(lines))


@router.message(F.text == BTN_CATEGORIES)
async def categories(message: Message, state: FSMContext) -> None:
    await state.clear()
    cats = await db.get_categories()
    if not cats:
        await message.answer("📂 <b>Kategoriyalar</b>\n\nHozircha kino mavjud emas.")
        return
    await message.answer(
        "📂 <b>Kategoriyalar</b>\n\nQaysi turdagi kino qiziq? 👇",
        reply_markup=categories_kb(cats),
    )


@router.callback_query(F.data == UserCB.NOOP)
async def noop_callback(callback: CallbackQuery) -> None:
    await callback.answer()


@router.callback_query(F.data.startswith(f"{UserCB.CATEGORY_PREFIX}:"))
async def show_category(callback: CallbackQuery) -> None:
    parts = callback.data.split(":")  # u:cat:<key>[:<page>]
    key = parts[2]
    page = int(parts[3]) if len(parts) > 3 else 0
    movies = await db.get_movies_by_category(key, 200)
    if not movies:
        await callback.answer("Bu kategoriyada kino yo‘q", show_alert=True)
        return

    text = f"{category_label(key)} — {len(movies)} ta\n\nTanlang 👇"
    markup = paginated_movies_kb(movies, page, f"{UserCB.CATEGORY_PREFIX}:{key}")
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        await callback.message.answer(text, reply_markup=markup)
    await callback.answer()


@router.callback_query(F.data.startswith(f"{UserCB.NEW_PREFIX}:"))
async def new_movies_page(callback: CallbackQuery) -> None:
    page = int(callback.data.split(":")[-1])
    movies = await db.get_latest_movies(50)
    if not movies:
        await callback.answer("Kino yo‘q", show_alert=True)
        return
    markup = paginated_movies_kb(movies, page, UserCB.NEW_PREFIX)
    try:
        await callback.message.edit_reply_markup(reply_markup=markup)
    except Exception:
        pass
    await callback.answer()


@router.message(F.text == BTN_WINNERS)
async def show_winners(message: Message, state: FSMContext) -> None:
    await state.clear()
    contest = await db.get_latest_contest()
    await message.answer(format_contest(contest))


@router.message(F.text == BTN_PROMO)
async def show_promo(message: Message, state: FSMContext) -> None:
    await state.clear()
    promo = await get_promo()
    if not promo["enabled"]:
        await message.answer("🎁 <b>Konkurs</b>\n\nHozircha faol konkurs yo‘q. Tez orada!")
        return
    await message.answer(promo["text"], reply_markup=promo_kb(promo["btn"], promo["url"]))


@router.message(F.text == BTN_PREMIUM)
async def show_premium(message: Message, state: FSMContext) -> None:
    await state.clear()
    if await db.is_premium(message.from_user.id):
        until = await db.get_premium_until(message.from_user.id)
        await message.answer(
            "💎 <b>Siz allaqachon Premium foydalanuvchisiz!</b>\n\n"
            f"⏳ Amal qiladi: <b>{until}</b> gacha\n"
            "✅ Pulli kinolar va obunasiz kirish ochiq."
        )
        return
    await show_premium_offer(message)


@router.callback_query(F.data == UserCB.PREMIUM_OPEN)
async def premium_open(callback: CallbackQuery) -> None:
    await callback.answer()
    await show_premium_offer(callback.message)


@router.callback_query(F.data.startswith(f"{UserCB.BUY_PREFIX}:"))
async def premium_buy(callback: CallbackQuery, state: FSMContext) -> None:
    tier = callback.data.split(":", 2)[-1]
    if tier not in PREMIUM_TIERS:
        await callback.answer("❌ Xatolik", show_alert=True)
        return
    await state.set_state(PremiumState.waiting_for_receipt)
    await state.update_data(premium_kind="tier", premium_tier=tier)
    await callback.message.answer(await premium_pay_text(tier))
    await callback.answer()


@router.callback_query(F.data.startswith(f"{UserCB.BUY_SINGLE}:"))
async def premium_buy_single(callback: CallbackQuery, state: FSMContext) -> None:
    code = callback.data.split(":", 2)[-1]
    await state.set_state(PremiumState.waiting_for_receipt)
    await state.update_data(premium_kind="single", premium_code=code)
    await callback.message.answer(await single_pay_text(code))
    await callback.answer()


@router.message(PremiumState.waiting_for_receipt, F.photo | F.document)
async def premium_receipt(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    kind = data.get("premium_kind", "tier")
    await state.clear()

    user = message.from_user
    username = f"@{user.username}" if user.username else "—"
    head = (
        "💎 <b>Yangi premium so‘rovi</b>\n\n"
        f"👤 {escape(user.full_name or '-')}\n"
        f"🔗 {username}\n"
        f"🆔 <code>{user.id}</code>\n"
    )
    if kind == "single":
        code = data.get("premium_code", "")
        info = head + f"🎬 Bitta kino: <code>{code}</code> — <b>{await get_single_price()}</b>"
        approve_kb = premium_single_approve_kb(user.id, code)
    else:
        tier = data.get("premium_tier", "month")
        info = head + f"🏷 Tarif: <b>{PREMIUM_TIERS[tier]['label']} — {await get_tier_price(tier)}</b>"
        approve_kb = premium_approve_kb(user.id, tier)

    sent_to_admin = False
    for admin_id in ADMINS:
        try:
            await message.copy_to(chat_id=admin_id)
            await message.bot.send_message(admin_id, info, reply_markup=approve_kb)
            sent_to_admin = True
        except Exception:
            logger.exception("Failed to send premium request to admin %s", admin_id)

    if sent_to_admin:
        await message.answer(
            "✅ <b>Chek qabul qilindi!</b>\n\n"
            "Admin tekshirib, tez orada premiumni yoqadi. Rahmat! 🙌",
            reply_markup=user_main_kb(),
        )
    else:
        await message.answer("❌ Hozircha yuborib bo‘lmadi. Keyinroq urinib ko‘ring.", reply_markup=user_main_kb())


@router.message(PremiumState.waiting_for_receipt, F.text)
async def premium_receipt_invalid(message: Message, state: FSMContext) -> None:
    if await route_nav_button(message, state):
        return
    await message.answer("❗ Iltimos, to‘lov <b>chekini (skrinshot/rasm)</b> yuboring yoki 🏠 Bosh menu.")


@router.message(F.text == BTN_SEARCH)
async def ask_search(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(SearchState.waiting_for_query)
    await message.answer(
        "🔎 <b>Qidirish</b>\n\n"
        "Kino nomini yozing — bazadan qidirib topamiz.\n"
        "Masalan: <code>Avatar</code> yoki <code>komediya</code>"
    )


@router.message(SearchState.waiting_for_query, F.text)
async def do_search(message: Message, state: FSMContext) -> None:
    if await route_nav_button(message, state):
        return
    query = message.text.strip()
    if len(query) < 2:
        await message.answer("❗ Kamida 2 ta harf yozing.")
        return
    movies = await db.search_movies_by_title(query, 20)
    if not movies:
        await message.answer(
            "❌ <b>Hech narsa topilmadi.</b>\n\n"
            "Boshqa nom bilan urinib ko‘ring yoki kodni kiriting."
        )
        return
    await state.clear()
    await message.answer(
        f"🔎 <b>Natijalar:</b> {len(movies)} ta topildi\n\nTanlang 👇",
        reply_markup=movies_buttons_kb(movies),
    )


@router.message(F.text == BTN_NEW)
async def show_new_movies(message: Message, state: FSMContext) -> None:
    await state.clear()
    movies = await db.get_latest_movies(50)
    if not movies:
        await message.answer("🆕 <b>Yangi kinolar</b>\n\nHozircha kino qo‘shilmagan.")
        return
    await message.answer(
        "🆕 <b>Eng yangi kinolar</b>\n\nTanlang 👇",
        reply_markup=paginated_movies_kb(movies, 0, UserCB.NEW_PREFIX),
    )


async def _recommendations(movie: dict, code: str, limit: int = 5) -> list:
    """Shu kinoga o'xshash (bir xil kategoriya), yetmasa eng ko'p ko'rilganlar."""
    recs = []
    seen = {code}
    category = movie.get("category")
    if category:
        for m in await db.get_movies_by_category(category, limit + 1):
            if m["code"] not in seen:
                recs.append(m)
                seen.add(m["code"])
    if len(recs) < limit:
        for m in await db.get_top_movies(limit * 2):
            if m["code"] not in seen:
                recs.append(m)
                seen.add(m["code"])
            if len(recs) >= limit:
                break
    return recs[:limit]


async def show_premium_offer(target: Message, paid_movie: bool = False, code: str | None = None) -> None:
    intro = "🔒 <b>Bu kino faqat premium uchun.</b>\n\n" if paid_movie else ""
    await target.answer(intro + await premium_offer_text(), reply_markup=premium_tiers_kb(code))


async def deliver_movie(target: Message, user_id: int, bot: Bot, state: FSMContext,
                        code: str, skip_age: bool = False) -> None:
    """Kodi bo'yicha kinoni yetkazadi (kod yozish ham, tugma bosish ham shu yerga keladi)."""
    premium = await db.is_premium(user_id)

    if not premium and not await check_user_subscribed(bot, user_id):
        channels = await get_missing_channels_for_kb(bot, user_id)
        await target.answer(
            "📢 <b>Majburiy obuna</b>\n\n"
            "Kino olish uchun avval kanal(lar)ga obuna bo‘ling.",
            reply_markup=join_channel_kb(channels),
        )
        return

    movie = await db.get_movie_by_code(code)
    if not movie and code.isdigit():
        alt = await db.get_movie_by_code(f"K{code}")
        if alt:
            movie = alt
            code = movie["code"]
    if not movie:
        await target.answer(
            "❌ <b>Bunday kodli kino topilmadi.</b>\n\n"
            "🔁 Iltimos, kodni qayta tekshiring yoki boshqa kino tanlang.",
            reply_markup=user_main_kb(),
        )
        await state.clear()
        return

    code = movie["code"]
    if movie.get("paid") and not premium and not await db.has_purchased(user_id, code):
        await state.clear()
        await show_premium_offer(target, paid_movie=True, code=code)
        return

    await db.increment_views(code)
    await state.clear()
    await _deliver_part(target, bot, movie, code, 1)
    logger.info("Movie sent: %s -> %s", code, user_id)


async def _deliver_part(target: Message, bot: Bot, movie: dict, code: str, index: int) -> None:
    """Bitta qismni yuboradi. Qism ko'p bo'lsa tagida 'Keyingi qism' tugmasi bo'ladi."""
    parts = await db.get_movie_parts(code)
    if not parts:
        parts = [{"file_id": movie["file_id"], "file_type": movie.get("file_type")}]
    total = len(parts)
    if index < 1 or index > total:
        return
    part = parts[index - 1]

    if index == 1:
        title = movie.get("title")
        caption = f"🎬 <b>{escape(title)}</b>\n" if title else ""
        caption += f"🔑 Kod: <code>{code}</code>"
        promo = await get_promo()
        promo_tuple = (promo["btn"], promo["url"]) if promo["enabled"] else None
    else:
        caption = f"🎬 <b>{index}-qism / {total}</b>"
        promo_tuple = None

    next_index = index + 1 if index < total else None
    markup = part_kb(code, next_index, promo_tuple)

    try:
        await bot.send_chat_action(target.chat.id, "upload_video")
    except Exception:
        pass

    sent = await _send_movie_file(target, part["file_id"], part.get("file_type"), caption, markup)
    if not sent:
        await target.answer("❌ Kino yuborishda xatolik yuz berdi. Keyinroq urinib ko‘ring.")
        return

    if index == total:
        await target.answer(
            "⭐ <b>Kino qanday ekan?</b>\n\nBaholang — bu bizga yaxshilashga yordam beradi 👇",
            reply_markup=rating_kb(movie["code"]),
        )
        recs = await _recommendations(movie, code)
        if recs:
            await target.answer("🍿 <b>Sizga yoqishi mumkin</b> 👇", reply_markup=movies_buttons_kb(recs))


@router.callback_query(F.data.startswith(f"{UserCB.PART_PREFIX}:"))
async def next_part(callback: CallbackQuery, bot: Bot) -> None:
    data_parts = callback.data.split(":")  # u:part:CODE:IDX
    if len(data_parts) != 4:
        await callback.answer()
        return
    code = data_parts[2]
    try:
        index = int(data_parts[3])
    except ValueError:
        await callback.answer()
        return

    movie = await db.get_movie_by_code(code)
    if not movie:
        await callback.answer("Topilmadi", show_alert=True)
        return

    user_id = callback.from_user.id
    if movie.get("paid") and not await db.is_premium(user_id) and not await db.has_purchased(user_id, code):
        await show_premium_offer(callback.message, paid_movie=True, code=code)
        await callback.answer()
        return

    await callback.answer()
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await _deliver_part(callback.message, bot, movie, code, index)


@router.message(UserMovieState.waiting_for_code, F.text)
@router.message(StateFilter(None), F.text)
async def send_movie_by_code(message: Message, bot: Bot, state: FSMContext) -> None:
    if message.text in NAV_BUTTONS:
        return

    code = normalize_code(message.text)
    if not is_valid_code(code):
        if await state.get_state() == UserMovieState.waiting_for_code:
            await message.answer(
                "❌ <b>Kod formati noto‘g‘ri.</b>\n\n"
                "Kod faqat lotin harflari va raqamlardan iborat bo‘lsin.\n"
                "Masalan: <code>A123</code> yoki <code>MOVIE01</code>"
            )
        return

    await deliver_movie(message, message.from_user.id, bot, state, code)


@router.callback_query(F.data.startswith(f"{UserCB.GET_PREFIX}:"))
async def get_movie_callback(callback: CallbackQuery, bot: Bot, state: FSMContext) -> None:
    code = callback.data.split(":", 2)[-1]
    await callback.answer()
    await deliver_movie(callback.message, callback.from_user.id, bot, state, code)


@router.callback_query(F.data.startswith(f"{UserCB.AGE_OK}:"))
async def age_confirm(callback: CallbackQuery, bot: Bot, state: FSMContext) -> None:
    code = callback.data.split(":", 2)[-1]
    await callback.answer()
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    await deliver_movie(callback.message, callback.from_user.id, bot, state, code, skip_age=True)


@router.callback_query(F.data == UserCB.AGE_NO)
async def age_decline(callback: CallbackQuery) -> None:
    await callback.answer()
    try:
        await callback.message.edit_text("🔞 Kechirasiz, bu kino yosh chegarasi sababli yuborilmadi.")
    except Exception:
        await callback.message.answer("🔞 Kechirasiz, bu kino yosh chegarasi sababli yuborilmadi.")


@router.callback_query(F.data.startswith(f"{UserCB.RATE_PREFIX}:"))
async def rate_movie(callback: CallbackQuery, state: FSMContext) -> None:
    parts = callback.data.split(":")
    if len(parts) != 4:
        await callback.answer("❌ Xatolik", show_alert=True)
        return

    movie_code = normalize_code(parts[2])
    try:
        rating = int(parts[3])
    except ValueError:
        await callback.answer("❌ Xatolik", show_alert=True)
        return

    if rating < 1 or rating > 5:
        await callback.answer("❌ Baho noto‘g‘ri", show_alert=True)
        return

    await db.add_feedback(
        telegram_id=callback.from_user.id,
        movie_code=movie_code,
        rating=rating,
        feedback_type="rating",
    )
    await state.set_state(FeedbackState.waiting_for_movie_feedback)
    await state.update_data(movie_code=movie_code, rating=rating)

    await callback.message.edit_text(
        f"✅ Baho qabul qilindi: <b>{rating}⭐</b>\n\n"
        "💬 Endi shu kino haqida fikringizni yozishingiz mumkin.\n"
        "O‘tkazib yuborish uchun <b>🏠 Bosh menu</b> tugmasini bosing."
    )
    await callback.answer("Rahmat!")


@router.message(FeedbackState.waiting_for_movie_feedback, F.text)
async def save_movie_feedback(message: Message, state: FSMContext, bot: Bot) -> None:
    if await route_nav_button(message, state):
        return

    # Foydalanuvchi fikr o'rniga keyingi kino kodini yozsa, uni fikr deb
    # saqlamasdan o'sha kinoni yuboramiz.
    if is_valid_code(normalize_code(message.text)):
        await state.clear()
        await send_movie_by_code(message, bot, state)
        return

    text = message.text.strip()
    if len(text) < 3:
        await message.answer("❗ Iltimos, fikringizni biroz batafsilroq yozing.")
        return

    data = await state.get_data()
    await db.add_feedback(
        telegram_id=message.from_user.id,
        movie_code=data.get("movie_code"),
        rating=data.get("rating"),
        message=text,
        feedback_type="movie_feedback",
    )
    await state.clear()
    await message.answer(
        "✅ <b>Fikringiz saqlandi.</b>\n\nRahmat, bu biz uchun juda foydali!",
        reply_markup=user_main_kb(),
    )
