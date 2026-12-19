from typing import Any, Dict, Optional

from database.db import db

# Referal konkurs reklamasi (kino bot orqali @hamroh_aibot ga yo'naltirish).
PROMO_DEFAULT_URL = "https://t.me/hamroh_aibot"
PROMO_DEFAULT_BTN = "🎁 Konkursda qatnashish"
PROMO_DEFAULT_TEXT = (
    "🚀 <b>REFERAL KONKURS BOSHLANDI!</b>\n\n"
    "💰 5 000 000+ so'm yutuqlar, Premium sovg'alar va YouTube LIVE!\n\n"
    "🏆 G'olib do'st taklif soni bo'yicha aniqlanadi.\n"
    "👇 Qatnashish uchun pastdagi tugmani bosing."
)


async def get_promo() -> Dict[str, Any]:
    enabled = (await db.get_setting("promo_enabled", "0")) == "1"
    text = await db.get_setting("promo_text", PROMO_DEFAULT_TEXT)
    btn = await db.get_setting("promo_btn", PROMO_DEFAULT_BTN)
    url = await db.get_setting("promo_url", PROMO_DEFAULT_URL)
    return {"enabled": enabled, "text": text, "btn": btn, "url": url}


async def set_promo(
    enabled: Optional[bool] = None,
    text: Optional[str] = None,
    btn: Optional[str] = None,
    url: Optional[str] = None,
) -> None:
    if enabled is not None:
        await db.set_setting("promo_enabled", "1" if enabled else "0")
    if text is not None:
        await db.set_setting("promo_text", text)
    if btn is not None:
        await db.set_setting("promo_btn", btn)
    if url is not None:
        await db.set_setting("promo_url", url)
