"""Premium (VIP) obuna: pulli kinolar + majburiy obunasiz. Karta + chek → admin tasdiqlaydi.

Karta va narxlar DB (settings) dan o'qiladi — bosh admin botdan tahrirlay oladi.
Sozlanmagan bo'lsa quyidagi standart qiymatlar ishlatiladi.
"""

from database.db import db

PREMIUM_CARD = "5614 6847 0670 3079"
PREMIUM_CARD_NAME = "Sohibjon Rabbimov"

# VIP tariflar (muddatli). kalit -> (nom, standart narx, kun soni)
PREMIUM_TIERS = {
    "week": {"label": "Premium 7 kun", "price": "19 999 so‘m", "days": 7},
    "month": {"label": "Premium 1 oy", "price": "29 999 so‘m", "days": 31},
    "3month": {"label": "Premium 3 oy", "price": "59 999 so‘m", "days": 90},
    "full": {"label": "Premium 1 yil", "price": "99 999 so‘m", "days": 360},
}

SINGLE_PRICE = "7 000 so‘m"


async def get_card() -> tuple[str, str]:
    card = await db.get_setting("premium_card", PREMIUM_CARD)
    name = await db.get_setting("premium_card_name", PREMIUM_CARD_NAME)
    return card, name


async def get_tier_price(tier_key: str) -> str:
    return await db.get_setting(f"premium_price_{tier_key}", PREMIUM_TIERS[tier_key]["price"])


async def get_single_price() -> str:
    return await db.get_setting("premium_price_single", SINGLE_PRICE)


TIER_SHORT = {"week": "7 kun", "month": "1 oy", "3month": "3 oy", "full": "1 yil"}


async def premium_offer_text() -> str:
    lines = [
        "💎 <b>Premium — kinolar cheklovsiz</b>",
        "",
        "✅ Barcha pulli kinolar va seriallar",
        "✅ Kanalga obuna bo‘lmasdan kirish",
        "",
    ]
    for key in PREMIUM_TIERS:
        lines.append(f"🗓 {TIER_SHORT[key]} — <b>{await get_tier_price(key)}</b>")
    lines.append(f"🎬 Faqat bitta kino — <b>{await get_single_price()}</b>")
    lines.append("\n👇 Tarifni tanlang")
    return "\n".join(lines)


async def premium_pay_text(tier_key: str) -> str:
    tier = PREMIUM_TIERS[tier_key]
    price = await get_tier_price(tier_key)
    card, name = await get_card()
    return (
        f"💎 <b>{tier['label']}</b>\n"
        f"📅 Muddati: {tier['days']} kun\n"
        f"💵 Narxi: <b>{price}</b>\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        f"💳 Karta: <code>{card}</code>\n"
        f"👤 Egasi: <b>{name}</b>\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "To‘laganingizdan so‘ng <b>chek (skrinshot)</b> ni shu yerga yuboring.\n"
        "Admin tasdiqlagach Premium darhol yoqiladi 🚀"
    )


async def single_pay_text(code: str) -> str:
    price = await get_single_price()
    card, name = await get_card()
    return (
        "🎬 <b>Bitta kino — bir martalik</b>\n"
        f"🔑 Kod: <code>{code}</code>\n"
        f"💵 Narxi: <b>{price}</b>\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        f"💳 Karta: <code>{card}</code>\n"
        f"👤 Egasi: <b>{name}</b>\n"
        "➖➖➖➖➖➖➖➖➖➖\n"
        "To‘laganingizdan so‘ng <b>chek (skrinshot)</b> ni shu yerga yuboring.\n"
        "Admin tasdiqlagach shu kino ochiladi 🚀"
    )
