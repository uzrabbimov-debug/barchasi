import asyncio
import logging
from html import escape

from aiogram import Bot, F, Router
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from urllib.parse import quote

from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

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
    continue_kb,
    join_channel_kb,
    movies_buttons_kb,
    paginated_movies_kb,
    part_kb,
    parts_grid_kb,
    premium_tiers_kb,
    promo_kb,
    rating_kb,
    rating_with_recs_kb,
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
from utils.titles import display_title, search_movies
from services import health
from utils.roles import is_admin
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
    """Bitta kino faylini yuboradi (avval o'z turida, bo'lmasa ikkinchi turda),
    forward/saqlashni cheklaydi. (Message yoki None, xato matni) qaytaradi."""
    first = "document" if file_type == "document" else "video"
    order = [first, "video" if first == "document" else "document"]
    last_error = ""
    for kind in order:
        try:
            if kind == "document":
                sent = await message.answer_document(file_id, caption=caption, protect_content=True, reply_markup=reply_markup)
            else:
                sent = await message.answer_video(file_id, caption=caption, protect_content=True, reply_markup=reply_markup)
            return sent, ""
        except Exception as exc:
            last_error = str(exc)
            logger.warning("Send as %s failed: %s", kind, exc)
    return None, last_error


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
NAV_BUTTONS = {"👥 Do‘st taklif qilish", BTN_HOME, BTN_GET_MOVIE, BTN_FEEDBACK, BTN_HELP, BTN_TOP, BTN_CATEGORIES, BTN_WINNERS, BTN_PROMO, BTN_SEARCH, BTN_NEW, BTN_PREMIUM}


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
    stats = await db.get_rating_stats()
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    lines = ["🔥 <b>TOP-10</b> — eng ko‘p ko‘rilganlar\n➖➖➖➖➖➖➖➖➖➖"]
    for index, movie in enumerate(movies, start=1):
        title = escape(display_title(movie, 40))
        rating = stats.get(movie["code"])
        star = f" · ⭐ {rating[0]:.1f}" if rating and rating[1] >= 3 else ""
        lines.append(f"{medals.get(index, f'{index}.')} {title}{star} · 👁 {movie.get('views', 0)}")
    lines.append("\nKo‘rish uchun bosing 👇")
    await message.answer("\n".join(lines), reply_markup=movies_buttons_kb(movies))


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
    markup.inline_keyboard.append([InlineKeyboardButton(text="⬅️ Kategoriyalar", callback_data=UserCB.CATS)])
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        await callback.message.answer(text, reply_markup=markup)
    await callback.answer()


@router.callback_query(F.data == UserCB.CATS)
async def categories_back(callback: CallbackQuery) -> None:
    cats = await db.get_categories()
    await callback.answer()
    try:
        await callback.message.edit_text("📂 <b>Kategoriyalar</b>\n\nQaysi turdagi kino qiziq? 👇", reply_markup=categories_kb(cats))
    except Exception:
        await callback.message.answer("📂 <b>Kategoriyalar</b>\n\nQaysi turdagi kino qiziq? 👇", reply_markup=categories_kb(cats))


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
    movies = search_movies(await db.get_searchable_movies(), query, 20)
    if not movies:
        await message.answer(
            "😕 <b>Hech narsa topilmadi.</b>\n\n"
            "Nomni boshqacharoq yozib ko‘ring (kirill yoki lotin — farqi yo‘q) "
            "yoki 🆕 <b>Yangi kinolar</b> va 🔥 <b>Top</b> dan tanlang."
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
                        code: str, skip_age: bool = False, start_part: int | None = None) -> None:
    """Kodi bo'yicha kinoni yetkazadi (kod yozish ham, tugma bosish ham shu yerga keladi)."""
    # Adminlar pulli kinolarni ham tekshira oladi (o'zlari qo'shadi).
    premium = await db.is_premium(user_id) or await is_admin(user_id)

    if not premium and not await check_user_subscribed(bot, user_id):
        channels = await get_missing_channels_for_kb(bot, user_id)
        # Obunadan keyin "Tekshirish" bosilganda shu kino avtomatik yuboriladi.
        await state.update_data(pending_code=normalize_code(code))
        await target.answer(
            "📢 <b>Majburiy obuna</b>\n\n"
            "Kino olish uchun avval kanal(lar)ga obuna bo‘ling.\n"
            "✅ Obunadan so‘ng <b>“Tekshirish”</b>ni bosing — kino o‘zi keladi.",
            reply_markup=join_channel_kb(channels),
        )
        return

    movie = await db.get_movie_by_code(code)
    if not movie and code.isdigit():
        alt = await db.get_movie_by_code(f"K{code}")
        if alt:
            movie = alt
    if not movie:
        await target.answer(
            "❌ <b>Bunday kodli kino topilmadi.</b>\n\n"
            "🔁 Kodni qayta tekshiring yoki 🔎 <b>Qidirish</b> orqali nomi bilan toping.",
            reply_markup=user_main_kb(),
        )
        await state.clear()
        return

    code = movie["code"]
    if movie.get("broken"):
        await state.clear()
        recs = await _recommendations(movie, code)
        await target.answer(
            "😔 <b>Bu kino vaqtincha mavjud emas.</b>\n\n"
            "Fayli yangilanmoqda — admin xabardor qilindi.\n"
            + ("Hozircha shularni ko‘ring 👇" if recs else "Birozdan so‘ng qayta urinib ko‘ring."),
            reply_markup=movies_buttons_kb(recs) if recs else user_main_kb(),
        )
        await health.alert_broken(bot, code, display_title(movie), "Foydalanuvchi so‘radi, fayl buzilgan")
        return

    if movie.get("paid") and not premium and not await db.has_purchased(user_id, code):
        await state.clear()
        await show_premium_offer(target, paid_movie=True, code=code)
        return

    age = int(movie.get("age_limit") or 0)
    if age and not skip_age:
        await state.clear()
        await target.answer(
            f"🔞 <b>Bu kino {age}+ yoshdagilar uchun.</b>\n\nSiz {age} yoshdan kattamisiz?",
            reply_markup=age_confirm_kb(code, age),
        )
        return

    await state.clear()
    parts = await db.get_movie_parts(code)
    if start_part is None and len(parts) > 1:
        last = await db.get_progress(user_id, code)
        if last and 1 <= last <= len(parts):
            await target.answer(
                f"📺 <b>{escape(display_title(movie))}</b>\n\n"
                f"Oxirgi marta <b>{last}-qism</b>ni ko‘rgansiz. Qayerdan davom etamiz?",
                reply_markup=continue_kb(code, last, len(parts)),
            )
            return

    ok = await _deliver_part(target, bot, movie, code, start_part or 1, user_id=user_id, parts=parts)
    if ok:
        await db.increment_views(code)
        logger.info("Movie sent: %s -> %s", code, user_id)
    else:
        logger.warning("Movie NOT sent: %s -> %s", code, user_id)


async def _deliver_part(target: Message, bot: Bot, movie: dict, code: str, index: int,
                        user_id: int | None = None, parts: list | None = None) -> bool:
    """Bitta qismni yuboradi. Yetib borsa True. Qism ko'p bo'lsa tagida navigatsiya bo'ladi."""
    if parts is None:
        parts = await db.get_movie_parts(code)
    if not parts:
        parts = [{"part_number": 1, "file_id": movie["file_id"], "file_type": movie.get("file_type")}]
    total = len(parts)
    if index < 1 or index > total:
        return False
    part = parts[index - 1]

    title = display_title(movie)
    caption = f"🎬 <b>{escape(title)}</b>\n"
    if total > 1:
        caption += f"📺 <b>{index}-qism</b> / {total}\n"
    promo_tuple = None
    if index == 1:
        rating = (await db.get_rating_stats()).get(code)
        if rating and rating[1] >= 3:
            caption += f"⭐ {rating[0]:.1f} ({rating[1]} baho)\n"
        promo = await get_promo()
        promo_tuple = (promo["btn"], promo["url"]) if promo["enabled"] else None
    caption += f"🔑 Kod: <code>{code}</code>"
    auto_min = int(movie.get("auto_delete_min") or 0)
    if auto_min:
        caption += f"\n⏳ {auto_min} daqiqadan so‘ng o‘chiriladi"

    next_index = index + 1 if index < total else None
    prev_index = index - 1 if index > 1 else None
    share_url = None
    if index == 1 and BOT_USERNAME:
        link = f"https://t.me/{BOT_USERNAME.strip().lstrip('@')}?start={code}"
        share_url = f"https://t.me/share/url?url={quote(link)}&text={quote('🎬 ' + title + ' — o‘zbek tilida, shu botda ko‘ring 🍿')}"
    markup = part_kb(code, next_index, promo_tuple, prev_index, total, share_url)

    try:
        await bot.send_chat_action(target.chat.id, "upload_video")
    except Exception:
        pass

    sent, error = await _send_movie_file(target, part["file_id"], part.get("file_type"), caption, markup)
    if not sent:
        if health.is_bad_file_error(error):
            if total > 1:
                await db.set_part_broken(code, part.get("part_number", index), True)
            if total == 1 or index == 1:
                await db.set_movie_broken(code, True)
            reason = f"{index}-qism fayli buzilgan" if total > 1 else "Fayl buzilgan"
            await health.alert_broken(bot, code, title, reason)
            skip_kb = part_kb(code, next_index, None, prev_index, total) if total > 1 else None
            await target.answer(
                "😔 <b>Bu " + ("qism" if total > 1 else "kino") + " vaqtincha mavjud emas.</b>\n\n"
                "Fayli yangilanmoqda — admin xabardor qilindi.",
                reply_markup=skip_kb or user_main_kb(),
            )
        else:
            await target.answer("❌ Kino yuborishda xatolik yuz berdi. Bir ozdan so‘ng qayta urinib ko‘ring.")
        return False

    if user_id and total > 1:
        await db.save_progress(user_id, code, index)
    if auto_min:
        asyncio.create_task(_delete_later(bot, target.chat.id, [sent.message_id], auto_min))

    if index == total:
        recs = await _recommendations(movie, code)
        await target.answer(
            "⭐ <b>Kino qanday ekan?</b> Baholang 👇"
            + ("\n\n🍿 Pastda — sizga yoqishi mumkin bo‘lgan kinolar" if recs else ""),
            reply_markup=rating_with_recs_kb(movie["code"], recs),
        )
    return True


@router.callback_query(F.data.startswith(f"{UserCB.PARTS_LIST}:"))
async def parts_list(callback: CallbackQuery) -> None:
    data = callback.data.split(":")  # u:pl:CODE:PAGE[:e]
    if len(data) < 4:
        await callback.answer()
        return
    code = data[2]
    try:
        page = int(data[3])
    except ValueError:
        page = 0
    movie = await db.get_movie_by_code(code)
    parts = await db.get_movie_parts_full(code) if movie else []
    if not movie or len(parts) < 2:
        await callback.answer("Qismlar topilmadi", show_alert=True)
        return
    current = await db.get_progress(callback.from_user.id, code)
    broken = {p["part_number"] for p in parts if p.get("broken")}
    markup = parts_grid_kb(code, len(parts), page, current, broken)
    await callback.answer()
    if len(data) > 4 and data[4] == "e":
        try:
            await callback.message.edit_reply_markup(reply_markup=markup)
            return
        except Exception:
            pass
    note = f"\n📍 — oxirgi ko‘rganingiz ({current}-qism)" if current else ""
    await callback.message.answer(
        f"📑 <b>{escape(display_title(movie))}</b> — {len(parts)} qism\n\nQaysi qismni ko‘ramiz? 👇{note}",
        reply_markup=markup,
    )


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
    if movie.get("paid") and not await db.is_premium(user_id) and not await is_admin(user_id) and not await db.has_purchased(user_id, code):
        await show_premium_offer(callback.message, paid_movie=True, code=code)
        await callback.answer()
        return

    await callback.answer()
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    if movie.get("broken") and index == 1 and len(await db.get_movie_parts(code)) <= 1:
        await callback.message.answer("😔 Bu kino vaqtincha mavjud emas. Admin xabardor qilindi.")
        return
    await _deliver_part(callback.message, bot, movie, code, index, user_id=user_id)


@router.message(UserMovieState.waiting_for_code, F.text)
@router.message(StateFilter(None), F.text)
async def send_movie_by_code(message: Message, bot: Bot, state: FSMContext) -> None:
    if message.text in NAV_BUTTONS:
        return
    text = message.text.strip()
    if text.startswith("/"):
        return

    code = normalize_code(text)
    looks_like_code = is_valid_code(code) and any(ch.isdigit() for ch in code)
    if looks_like_code:
        await deliver_movie(message, message.from_user.id, bot, state, code)
        return

    # Kod emas — kino nomi bo'lishi mumkin: qidiramiz (kirill/lotin, xatoli yozuv ham).
    if len(text) >= 2:
        movies = search_movies(await db.get_searchable_movies(), text, 10)
        if movies:
            await state.clear()
            await message.answer(
                f"🔎 «{escape(text[:40])}» bo‘yicha <b>{len(movies)}</b> ta topildi 👇",
                reply_markup=movies_buttons_kb(movies),
            )
            return

    await message.answer(
        "🤔 <b>Topilmadi.</b>\n\n"
        "Kino <b>kodini</b> (masalan <code>K1234</code>) yoki <b>nomini</b> yozing.\n"
        "Yoki menyudan 🆕 <b>Yangi</b> / 🔥 <b>Top</b> ni tanlang."
    )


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

    rest = (callback.message.reply_markup.inline_keyboard[1:]
            if callback.message.reply_markup else [])
    await callback.message.edit_text(
        f"✅ Rahmat! Bahoingiz: <b>{rating}⭐</b>\n\n"
        "💬 Xohlasangiz, kino haqida fikringizni yozing."
        + ("\n\n🍿 Yoki keyingi kinoni tanlang 👇" if rest else ""),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rest) if rest else None,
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
