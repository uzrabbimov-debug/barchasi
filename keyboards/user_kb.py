from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from config import CHANNEL_LINKS, CHANNELS
from utils.categories import category_label
from utils.titles import display_title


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
BTN_INVITE = "👥 Do‘st taklif qilish"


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
    PARTS_LIST = "u:pl"
    CATS = "u:cats"
    INVITE = "u:ref"


def user_main_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_GET_MOVIE), KeyboardButton(text=BTN_SEARCH)],
            [KeyboardButton(text=BTN_NEW), KeyboardButton(text=BTN_TOP)],
            [KeyboardButton(text=BTN_CATEGORIES), KeyboardButton(text=BTN_PREMIUM)],
            [KeyboardButton(text=BTN_HELP), KeyboardButton(text=BTN_FEEDBACK)],
            [KeyboardButton(text=BTN_INVITE)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Kino kodi yoki nomini yozing...",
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
        title = (channel.get("title") or "").strip()
        if len(title) > 36:
            title = title[:35] + "…"
        rows.append([InlineKeyboardButton(text=f"📢 {title}" if title else f"📢 Kanal {index}", url=url)])

    if not rows:
        rows.append([InlineKeyboardButton(text="📢 Kanal", url="https://t.me/")])

    rows.append([InlineKeyboardButton(text="✅ Tekshirish", callback_data=UserCB.CHECK_SUB)])
    rows.append([InlineKeyboardButton(text="💎 Obunasiz kirish (Premium)", callback_data=UserCB.PREMIUM_OPEN)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _movie_labels(movies: list[dict]) -> list[str]:
    """Toza nomlar; ro'yxatda bir xil nom takrorlansa, farqlash uchun kod qo'shiladi."""
    base = [display_title(m, 34) for m in movies]
    counts: dict[str, int] = {}
    for label in base:
        counts[label] = counts.get(label, 0) + 1
    out = []
    for movie, label in zip(movies, base):
        if counts[label] > 1 and movie["code"] not in label:
            label = f"{label} · {movie['code']}"
        if movie.get("paid"):
            label = "💎 " + label
        out.append(label)
    return out


def movies_buttons_kb(movies: list[dict]) -> InlineKeyboardMarkup:
    """Kino ro'yxati uchun bosiladigan tugmalar (bosilganda kino yuboriladi)."""
    rows = []
    for movie, label in zip(movies, _movie_labels(movies)):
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
    chunk = movies[page * per_page:(page + 1) * per_page]
    rows = []
    for movie, label in zip(chunk, _movie_labels(chunk)):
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
        [InlineKeyboardButton(text="💎 7 kun", callback_data=f"{UserCB.BUY_PREFIX}:week"),
         InlineKeyboardButton(text="💎 1 oy", callback_data=f"{UserCB.BUY_PREFIX}:month")],
        [InlineKeyboardButton(text="💎 3 oy", callback_data=f"{UserCB.BUY_PREFIX}:3month"),
         InlineKeyboardButton(text="💎 1 yil", callback_data=f"{UserCB.BUY_PREFIX}:full")],
        [InlineKeyboardButton(text="🎁 Bepul: 10 do‘st = 1 kun Premium", callback_data=UserCB.INVITE)],
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def promo_kb(button_text: str, url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text=button_text, url=url)]]
    )


def part_kb(code: str, next_index: int | None = None, promo: tuple | None = None,
            prev_index: int | None = None, total: int = 1,
            share_url: str | None = None) -> InlineKeyboardMarkup | None:
    """Kino qismi tagidagi tugmalar: konkurs, oldingi/keyingi qism, qismlar ro'yxati."""
    rows = []
    if promo:
        rows.append([InlineKeyboardButton(text=promo[0], url=promo[1])])
    nav = []
    if prev_index:
        nav.append(InlineKeyboardButton(text="⏮ Oldingi", callback_data=f"{UserCB.PART_PREFIX}:{code}:{prev_index}"))
    if next_index:
        nav.append(InlineKeyboardButton(
            text=f"▶️ Keyingi ({next_index}-qism)",
            callback_data=f"{UserCB.PART_PREFIX}:{code}:{next_index}",
        ))
    if nav:
        rows.append(nav)
    if total > 2:
        rows.append([InlineKeyboardButton(text=f"📑 Barcha qismlar ({total})", callback_data=f"{UserCB.PARTS_LIST}:{code}:0")])
    if share_url:
        rows.append([InlineKeyboardButton(text="📤 Do‘stga ulashish", url=share_url)])
    return InlineKeyboardMarkup(inline_keyboard=rows) if rows else None


def rating_with_recs_kb(movie_code: str, recs: list[dict]) -> InlineKeyboardMarkup:
    """Baho qatori + tavsiya etilgan kinolar — bitta xabarda (chat to'lib ketmasin)."""
    rows = rating_kb(movie_code).inline_keyboard
    if recs:
        rows = rows + movies_buttons_kb(recs).inline_keyboard
    return InlineKeyboardMarkup(inline_keyboard=rows)


def parts_grid_kb(code: str, total: int, page: int = 0, current: int | None = None,
                  broken: set | None = None, per_page: int = 25) -> InlineKeyboardMarkup:
    """Serial qismlari jadvali (5 ustun). 📍 — oxirgi ko'rilgan, ⚠️ — vaqtincha yo'q."""
    broken = broken or set()
    pages = max((total + per_page - 1) // per_page, 1)
    page = max(0, min(page, pages - 1))
    start = page * per_page + 1
    end = min(total, start + per_page - 1)
    rows, row = [], []
    for n in range(start, end + 1):
        mark = "📍" if n == current else ("⚠️" if n in broken else "")
        row.append(InlineKeyboardButton(text=f"{mark}{n}", callback_data=f"{UserCB.PART_PREFIX}:{code}:{n}"))
        if len(row) == 5:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    if pages > 1:
        nav = []
        if page > 0:
            nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"{UserCB.PARTS_LIST}:{code}:{page - 1}:e"))
        nav.append(InlineKeyboardButton(text=f"{start}–{end} / {total}", callback_data=UserCB.NOOP))
        if page < pages - 1:
            nav.append(InlineKeyboardButton(text="➡️", callback_data=f"{UserCB.PARTS_LIST}:{code}:{page + 1}:e"))
        rows.append(nav)
    return InlineKeyboardMarkup(inline_keyboard=rows)


def continue_kb(code: str, last: int, total: int) -> InlineKeyboardMarkup:
    rows = []
    if last < total:
        rows.append([InlineKeyboardButton(text=f"▶️ {last + 1}-qismdan davom etish",
                                          callback_data=f"{UserCB.PART_PREFIX}:{code}:{last + 1}")])
    rows.append([InlineKeyboardButton(text=f"🔁 {last}-qismni qayta ko‘rish",
                                      callback_data=f"{UserCB.PART_PREFIX}:{code}:{last}")])
    rows.append([
        InlineKeyboardButton(text="⏪ 1-qismdan", callback_data=f"{UserCB.PART_PREFIX}:{code}:1"),
        InlineKeyboardButton(text="📑 Qismlar", callback_data=f"{UserCB.PARTS_LIST}:{code}:{(last - 1) // 25}"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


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
