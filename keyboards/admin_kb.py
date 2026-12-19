from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


BTN_ADD_MOVIE = "➕ Kino qo‘shish"
BTN_ADD_SERIES = "🎞 Qismli kino"
BTN_LIST_MOVIES = "📋 Kinolar ro‘yxati"
BTN_DELETE_MOVIE = "🗑 Kino o‘chirish"
BTN_SEARCH_MOVIE = "🔎 Kod bo‘yicha qidirish"
BTN_STATS = "📊 Statistika"
BTN_EXPORT_DB = "📤 DB eksport"
BTN_BROADCAST = "📣 Reklama yuborish"
BTN_SEND_USER = "✉️ Userga xabar"
BTN_MANAGE_ADMINS = "👮 Adminlar"
BTN_MANAGE_CHANNELS = "📢 Kanallar"
BTN_CONTEST = "🏆 Konkurs"
BTN_PROMO_ADMIN = "🎁 Aksiya"
BTN_BANNER = "🖼 Banner"
BTN_TARIFF = "💳 Tariflar"
BTN_USERS = "👤 Foydalanuvchi"
BTN_HOME = "🏠 Bosh menu"
BTN_HEALTH = "🩺 Kino nazorati"
BTN_USER_VIEW = "👤 Foydalanuvchi ko‘rinishi"


class AdminCB:
    PAGE = "a:p"
    DELETE = "a:d"
    CONFIRM_DELETE = "a:dc"
    CANCEL_DELETE = "a:dx"
    NOOP = "a:n"
    SERIES_DONE = "a:sd"
    SERIES_CANCEL = "a:sx"
    BROADCAST_TARGET = "a:bt"
    ADMIN_ADD = "a:aadd"
    ADMIN_DEL = "a:adel"
    CH_ADD = "a:chadd"
    CH_DEL = "a:chdel"
    CONTEST_ADD = "a:cadd"
    CONTEST_DEL = "a:cdel"
    SKIP_CAPTION = "a:skipcap"
    PROMO_EDIT = "a:pre"
    PROMO_TOGGLE = "a:ptg"
    PROMO_SEND = "a:psnd"
    BANNER_SET = "a:bset"
    BANNER_DEL = "a:bdel"
    PREMIUM_OK = "a:premok"
    PREMIUM_OK1 = "a:premok1"
    PREMIUM_NO = "a:premno"
    TARIFF_CARD = "a:tcard"
    TARIFF_PRICE = "a:tprice"
    USER_BLOCK = "a:ublk"
    USER_UNBLOCK = "a:uunblk"
    USER_PREMIUM = "a:uprem"
    USER_PREM_SET = "a:upset"
    BCAST_DEL = "a:bcdel"
    MOVIE_FREE = "a:mfree"
    MOVIE_PAID = "a:mpaid"
    DUR_30 = "a:dur30"
    DUR_FULL = "a:durfull"
    AGE_0 = "a:age0"
    AGE_16 = "a:age16"
    AGE_18 = "a:age18"


def cb(action: str, value: str = "") -> str:
    return f"{action}:{value}" if value else action


def admin_main_kb() -> ReplyKeyboardMarkup:
    """Bosh admin menyusi — barcha funksiyalar."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_ADD_MOVIE), KeyboardButton(text=BTN_ADD_SERIES)],
            [KeyboardButton(text=BTN_LIST_MOVIES), KeyboardButton(text=BTN_DELETE_MOVIE)],
            [KeyboardButton(text=BTN_SEARCH_MOVIE), KeyboardButton(text=BTN_STATS)],
            [KeyboardButton(text=BTN_HEALTH), KeyboardButton(text=BTN_USER_VIEW)],
            [KeyboardButton(text=BTN_EXPORT_DB), KeyboardButton(text=BTN_BROADCAST)],
            [KeyboardButton(text=BTN_SEND_USER), KeyboardButton(text=BTN_CONTEST)],
            [KeyboardButton(text=BTN_PROMO_ADMIN), KeyboardButton(text=BTN_MANAGE_ADMINS)],
            [KeyboardButton(text=BTN_MANAGE_CHANNELS), KeyboardButton(text=BTN_BANNER)],
            [KeyboardButton(text=BTN_TARIFF), KeyboardButton(text=BTN_USERS)],
            [KeyboardButton(text=BTN_HOME)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Bosh admin menyu",
    )


def admin_basic_kb() -> ReplyKeyboardMarkup:
    """Oddiy admin menyusi — faqat kino qo'shish va o'chirish."""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_ADD_MOVIE), KeyboardButton(text=BTN_ADD_SERIES)],
            [KeyboardButton(text=BTN_LIST_MOVIES), KeyboardButton(text=BTN_DELETE_MOVIE)],
            [KeyboardButton(text=BTN_SEARCH_MOVIE), KeyboardButton(text=BTN_HEALTH)],
            [KeyboardButton(text=BTN_USER_VIEW)],
            [KeyboardButton(text=BTN_HOME)],
        ],
        resize_keyboard=True,
        input_field_placeholder="Admin menyu",
    )


def admins_manage_kb(admins: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for admin in admins:
        name = admin.get("full_name") or "Admin"
        rows.append([
            InlineKeyboardButton(
                text=f"🗑 {name} ({admin['telegram_id']})",
                callback_data=cb(AdminCB.ADMIN_DEL, str(admin["telegram_id"])),
            )
        ])
    rows.append([InlineKeyboardButton(text="➕ Admin qo‘shish", callback_data=AdminCB.ADMIN_ADD)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def premium_approve_kb(user_id: int, tier: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"{AdminCB.PREMIUM_OK}:{user_id}:{tier}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"{AdminCB.PREMIUM_NO}:{user_id}"),
        ]]
    )


def premium_single_approve_kb(user_id: int, code: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"{AdminCB.PREMIUM_OK1}:{user_id}:{code}"),
            InlineKeyboardButton(text="❌ Rad etish", callback_data=f"{AdminCB.PREMIUM_NO}:{user_id}"),
        ]]
    )


def movie_paid_free_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="🆓 Tekin", callback_data=AdminCB.MOVIE_FREE),
            InlineKeyboardButton(text="💎 Pulli", callback_data=AdminCB.MOVIE_PAID),
        ]]
    )


def movie_duration_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="🕐 30 daqiqa", callback_data=AdminCB.DUR_30),
            InlineKeyboardButton(text="♾ Doimiy", callback_data=AdminCB.DUR_FULL),
        ]]
    )


def movie_age_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="✅ Cheklovsiz", callback_data=AdminCB.AGE_0),
            InlineKeyboardButton(text="🔸 16+", callback_data=AdminCB.AGE_16),
            InlineKeyboardButton(text="🔞 18+", callback_data=AdminCB.AGE_18),
        ]]
    )


def user_manage_kb(user_id: int, blocked: bool) -> InlineKeyboardMarkup:
    rows = []
    if blocked:
        rows.append([InlineKeyboardButton(text="✅ Blokdan chiqarish", callback_data=f"{AdminCB.USER_UNBLOCK}:{user_id}")])
    else:
        rows.append([InlineKeyboardButton(text="🚫 Bloklash", callback_data=f"{AdminCB.USER_BLOCK}:{user_id}")])
    rows.append([InlineKeyboardButton(text="💎 Premium berish", callback_data=f"{AdminCB.USER_PREMIUM}:{user_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def user_premium_grant_kb(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="7 kun", callback_data=f"{AdminCB.USER_PREM_SET}:{user_id}:7")],
            [InlineKeyboardButton(text="1 oy", callback_data=f"{AdminCB.USER_PREM_SET}:{user_id}:31")],
            [InlineKeyboardButton(text="3 oy", callback_data=f"{AdminCB.USER_PREM_SET}:{user_id}:90")],
            [InlineKeyboardButton(text="1 yil", callback_data=f"{AdminCB.USER_PREM_SET}:{user_id}:360")],
        ]
    )


def tariff_manage_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 Karta / egasi", callback_data=AdminCB.TARIFF_CARD)],
            [InlineKeyboardButton(text="✏️ VIP 7 KUN narxi", callback_data=f"{AdminCB.TARIFF_PRICE}:week")],
            [InlineKeyboardButton(text="✏️ VIP 1 OY narxi", callback_data=f"{AdminCB.TARIFF_PRICE}:month")],
            [InlineKeyboardButton(text="✏️ VIP 3 OY narxi", callback_data=f"{AdminCB.TARIFF_PRICE}:3month")],
            [InlineKeyboardButton(text="✏️ VIP FULL narxi", callback_data=f"{AdminCB.TARIFF_PRICE}:full")],
            [InlineKeyboardButton(text="✏️ 1 kino narxi", callback_data=f"{AdminCB.TARIFF_PRICE}:single")],
        ]
    )


def banner_manage_kb(has_banner: bool) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="✏️ Rasm o‘rnatish", callback_data=AdminCB.BANNER_SET)]]
    if has_banner:
        rows.append([InlineKeyboardButton(text="🗑 O‘chirish", callback_data=AdminCB.BANNER_DEL)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def promo_admin_kb(enabled: bool) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=AdminCB.PROMO_EDIT)],
            [InlineKeyboardButton(
                text=("❌ O‘chirish" if enabled else "✅ Yoqish"),
                callback_data=AdminCB.PROMO_TOGGLE,
            )],
            [InlineKeyboardButton(text="📣 Hammaga yuborish", callback_data=AdminCB.PROMO_SEND)],
        ]
    )


def skip_caption_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⏭ O‘tkazib yuborish", callback_data=AdminCB.SKIP_CAPTION)]
        ]
    )


def contest_manage_kb(contest: dict | None) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="➕ Yangi natija", callback_data=AdminCB.CONTEST_ADD)]]
    if contest:
        rows.append([
            InlineKeyboardButton(
                text="🗑 Joriy natijani o‘chirish",
                callback_data=cb(AdminCB.CONTEST_DEL, str(contest["id"])),
            )
        ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def channels_manage_kb(channels: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for channel in channels:
        rows.append([
            InlineKeyboardButton(
                text=f"🗑 {channel['username']}",
                callback_data=cb(AdminCB.CH_DEL, channel["username"]),
            )
        ])
    rows.append([InlineKeyboardButton(text="➕ Kanal qo‘shish", callback_data=AdminCB.CH_ADD)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def series_collect_kb(count: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"✅ Tugatish ({count} qism)", callback_data=AdminCB.SERIES_DONE)],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data=AdminCB.SERIES_CANCEL)],
        ]
    )


def broadcast_delete_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="🗑 Bu reklamani hammadan o‘chirish", callback_data=AdminCB.BCAST_DEL),
        ]]
    )


def broadcast_target_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👥 Hammaga", callback_data=f"{AdminCB.BROADCAST_TARGET}:all")],
            [
                InlineKeyboardButton(text="👨 Erkaklar", callback_data=f"{AdminCB.BROADCAST_TARGET}:male"),
                InlineKeyboardButton(text="👩 Ayollar", callback_data=f"{AdminCB.BROADCAST_TARGET}:female"),
            ],
        ]
    )


def movies_pagination_kb(page: int, total_pages: int, movies: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []

    for movie in movies:
        code = movie["code"]
        rows.append([
            InlineKeyboardButton(
                text=f"🗑 {code}",
                callback_data=cb(AdminCB.DELETE, code),
            )
        ])

    nav_row: list[InlineKeyboardButton] = []
    if page > 1:
        nav_row.append(InlineKeyboardButton(text="⬅️", callback_data=cb(AdminCB.PAGE, str(page - 1))))
    nav_row.append(InlineKeyboardButton(text=f"{page}/{total_pages}", callback_data=AdminCB.NOOP))
    if page < total_pages:
        nav_row.append(InlineKeyboardButton(text="➡️", callback_data=cb(AdminCB.PAGE, str(page + 1))))
    rows.append(nav_row)

    return InlineKeyboardMarkup(inline_keyboard=rows)


def confirm_delete_kb(code: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="✅ Ha, o‘chirish",
                    callback_data=cb(AdminCB.CONFIRM_DELETE, code),
                ),
                InlineKeyboardButton(
                    text="❌ Bekor qilish",
                    callback_data=cb(AdminCB.CANCEL_DELETE, code),
                ),
            ]
        ]
    )
