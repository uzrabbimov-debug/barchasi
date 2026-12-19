from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from config import CHANNEL_LINKS, CHANNELS
from utils.categories import category_label


BTN_GET_MOVIE = "🎬 Kino olish"
BTN_SEARCH = "🔎 Qidirish"
BTN_NEW = "🆕 Yangi kinolar"
BTN_HELP = "ℹ️ Yordam"
BTN_TOP = "🔥 Top kinolar"
BTN_CATEGORIES = "📂 Kategoriyalar"
BTN_WINNERS = "🏆 G‘oliblar"
BTN_PROMO = "🎁 Konkurs"
BTN_PREMIUM = "💎 Premium"
BTN_FEEDBACK = "💬 Fikr bildirish"
BTN_HOME = "🏠 Bosh menu"


class UserCB:
    CHECK_SUB = "u:sub"
    PREMIUM_OPEN = "u:premopen"
    RATE_PREFIX = "u:r"
    GENDER_PREFIX = "u:g"
    CATEGORY_PREFIX = "u:cat"
    GET_PREFIX = "u:get"
    NEW_PREFIX = "u:new"
    NOOP = "u:noop"
    BUY_PREFIX = "u:buy"
    BUY_SINGLE = "u:buy1"
    AGE_OK = "u:age"
    AGE_NO = "u:ageno"
    PART_PREFIX = "u:part"


def user_main_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_GET_MOVIE)],
            [KeyboardButton(text=BTN_PREMIUM)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Kino kodini kiriting...",
    )


def _channel_url(username: str, link: str = "") -> str:
    """Har doim to'g'ri https havola qaytaradi (noto'g'ri qiymat bo'lsa ham bot yiqilmaydi)."""
    link = (link or "").strip()
    if link.startswith("http://") or link.startswith("https://"):
        return link
    if link.startswith("t.me/"):
        return f"https://{link}"

    username = (username or "").strip()
    if username.startswith("@"):
        return f"https://t.me/{username.lstrip('@')}"
    if username.startswith("+") or username.startswith("joinchat/"):
        return f"https://t.me/{username}"
    return "https://t.me/"


def join_channel_kb(channels=None) -> InlineKeyboardMarkup:
    """channels: [{'username': ..., 'link': ...}, ...]. None bo'lsa .env dan oladi."""
    if channels is None:
        channels = [
            {"username": channel, "link": (CHANNEL_LINKS[index] if index < len(CHANNEL_LINKS) else "")}
            for index, channel in enumerate(CHANNELS)
        ]

    rows = []
    for index, channel in enumerate(channels, start=1):
        url = _channel_url(channel.get("username", ""), channel.get("link") or "")
        rows.append([InlineKeyboardButton(text=f"📢 Kanal {index}", url=url)])

    if not rows:
        rows.append([InlineKeyboardButton(text="📢 Kanal", url="https://t.me/")])

    rows.append([InlineKeyboardButton(text="✅ Tekshirish", callback_data=UserCB.CHECK_SUB)])
    rows.append([InlineKeyboardButton(text="💎 Obunasiz kirish (Premium)", callback_data=UserCB.PREMIUM_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def movies_buttons_kb(movies: list[dict]) -> InlineKeyboardMarkup:
    """Kino ro'yxati uchun bosiladigan tugmalar (bosilganda kino yuboriladi)."""
    rows = []
    for movie in movies:
        title = movie.get("title")
        label = title if title else movie["code"]
        if len(label) > 40:
            label = label[:37] + "…"
        rows.append([InlineKeyboardButton(
            text=f"🎬 {label}",
            callback_data=f"{UserCB.GET_PREFIX}:{movie['code']}",
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def paginated_movies_kb(movies: list[dict], page: int, nav_prefix: str, per_page: int = 8) -> InlineKeyboardMarkup:
    """Sahifalangan kino tugmalari + ⬅️/➡️ navigatsiya. nav_prefix:{page} chaqiriladi."""
    total = len(movies)
    pages = max((total + per_page - 1) // per_page, 1)
    page = max(0, min(page, pages - 1))
    rows = []
    for movie in movies[page * per_page:(page + 1) * per_page]:
        title = movie.get("title")
        label = title if title else movie["code"]
        if len(label) > 40:
            label = label[:37] + "…"
        rows.append([InlineKeyboardButton(
            text=f"🎬 {label}",
            callback_data=f"{UserCB.GET_PREFIX}:{movie['code']}",
        )])
    if pages > 1:
        nav = []
        if page > 0:
            nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"{nav_prefix}:{page - 1}"))
        nav.append(InlineKeyboardButton(text=f"{page + 1}/{pages}", callback_data=UserCB.NOOP))
        if page < pages - 1:
            nav.append(InlineKeyboardButton(text="➡️", callback_data=f"{nav_prefix}:{page + 1}"))
        rows.append(nav)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def get_movie_button_kb(code: str, label: str = "🎬 Kinoni olish") -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=label, callback_data=f"{UserCB.GET_PREFIX}:{code}")]]
    )


def categories_kb(cats: list[dict]) -> InlineKeyboardMarkup:
    rows = []
    for item in cats:
        key = item["category"]
        count = item["count"]
        rows.append([InlineKeyboardButton(
            text=f"{category_label(key)} ({count})",
            callback_data=f"{UserCB.CATEGORY_PREFIX}:{key}",
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def age_confirm_kb(code: str, age: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text=f"✅ Ha, {age}+ man", callback_data=f"{UserCB.AGE_OK}:{code}"),
            InlineKeyboardButton(text="❌ Yo‘q", callback_data=UserCB.AGE_NO),
        ]]
    )


def premium_tiers_kb(code: str | None = None) -> InlineKeyboardMarkup:
    rows = []
    if code:
        rows.append([InlineKeyboardButton(
            text="🎬 Faqat shu kino",
            callback_data=f"{UserCB.BUY_SINGLE}:{code}",
        )])
    rows.extend([
        [InlineKeyboardButton(text="👑 VIP 7 KUN", callback_data=f"{UserCB.BUY_PREFIX}:week")],
        [InlineKeyboardButton(text="👑 VIP 1 OY", callback_data=f"{UserCB.BUY_PREFIX}:month")],
        [InlineKeyboardButton(text="👑 VIP 3 OY", callback_data=f"{UserCB.BUY_PREFIX}:3month")],
        [InlineKeyboardButton(text="👑 VIP FULL", callback_data=f"{UserCB.BUY_PREFIX}:full")],
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def promo_kb(button_text: str, url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=button_text, url=url)]]
    )


def part_kb(code: str, next_index: int | None = None, promo: tuple | None = None) -> InlineKeyboardMarkup | None:
    """Kino qismi tagidagi tugmalar: konkurs (ixtiyoriy) + keyingi qism."""
    rows = []
    if promo:
        rows.append([InlineKeyboardButton(text=promo[0], url=promo[1])])
    if next_index:
        rows.append([InlineKeyboardButton(
            text=f"▶️ Keyingi qism ({next_index}-qism)",
            callback_data=f"{UserCB.PART_PREFIX}:{code}:{next_index}",
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


def gender_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="👨 Erkak", callback_data=f"{UserCB.GENDER_PREFIX}:male"),
                InlineKeyboardButton(text="👩 Ayol", callback_data=f"{UserCB.GENDER_PREFIX}:female"),
            ],
            [InlineKeyboardButton(text="⏭ O‘tkazib yuborish", callback_data=f"{UserCB.GENDER_PREFIX}:skip")],
        ]
    )


def rating_kb(movie_code: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text=f"{rating}⭐",
                    callback_data=f"{UserCB.RATE_PREFIX}:{movie_code}:{rating}",
                )
                for rating in range(1, 6)
            ]
        ]
    )
