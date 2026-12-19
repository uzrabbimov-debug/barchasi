"""UZZEHN premium emoji (t.me/addemoji/uzzehn_emoji_by_uzzehn_bot) — bot xabarlari uchun.

Telegram botga custom emojini SHAXSIY chatlarda ishlatishga ruxsat beradi; kanalda u oddiy
emojiga aylanadi (xato bermaydi). Shuning uchun `uz()` faqat matnni boyitadi: ID topilmasa
yoki Telegram rad etsa ham asl emoji ko'rinaveradi.
"""
from __future__ import annotations

IDS = {
    "logo": ("🎓", "5413823808664545834"),
    "logo_navy": ("💙", "5415872258956632417"),
    "aplus": ("🏆", "5413352693701846234"),
    "yuz": ("💯", "5415714964369353629"),
    "check": ("✅", "5416093806254664898"),
    "osish": ("📈", "5413851227735761567"),
    "test": ("📝", "5416013189718518751"),
    "tarix": ("📜", "5413420940732178046"),
    "fizika": ("⚛️", "5416036674599693261"),
    "geografiya": ("🌍", "5415884894750419587"),
    "biologiya": ("🧬", "5415588915669151272"),
    "matematika": ("➗", "5415719645883706058"),
    "sertifikat": ("🏅", "5413623800627505251"),
    "kurs": ("🎓", "5413714286998497109"),
    "bot": ("🤖", "5415843843453002508"),
    "qongiroq": ("🔔", "5415794515753608999"),
    "live": ("🔴", "5415792514298849377"),
    "chegirma": ("🏷", "5413344851091564299"),
    "kitob": ("📚", "5413396167360819219"),
    "seriya": ("🔥", "5415860872998331212"),
    "yulduz": ("⭐", "5413747001764390142"),
    "raketa": ("🚀", "5416100231525740538"),
    "ustoz_fizika": ("👨‍🏫", "5415640455276699760"),
    "ustoz_tarix": ("📖", "5415776897797761119"),
    "ustoz_geografiya": ("🗺", "5413379459938037334"),
    "ustoz_biologiya": ("🔬", "5415839093219174896"),
    "ustoz_matematika": ("📐", "5415715677333923190"),
}

# oddiy emoji -> UZZEHN emoji nomi
ALMASH = {
    "🎓": "kurs", "⭐": "yulduz", "🚀": "raketa", "✅": "check", "📚": "kitob", "📝": "test",
    "📈": "osish", "🔥": "seriya", "🏆": "aplus", "💯": "yuz", "🔔": "qongiroq", "🔴": "live",
    "🏅": "sertifikat", "🤖": "bot", "🎉": "logo_navy", "⏳": "tarix", "🏷": "chegirma",
}


def e(nom: str) -> str:
    fb, i = IDS[nom]
    return f'<tg-emoji emoji-id="{i}">{fb}</tg-emoji>'


def uz(matn: str) -> str:
    """HTML matndagi oddiy emojilarni UZZEHN emojisiga almashtiradi (parse_mode=HTML)."""
    if not matn or "<tg-emoji" in matn:
        return matn
    for oddiy, nom in ALMASH.items():
        if oddiy in matn and nom in IDS:
            fb, i = IDS[nom]
            matn = matn.replace(oddiy + "\ufe0f", oddiy).replace(oddiy, f'<tg-emoji emoji-id="{i}">{fb}</tg-emoji>')
    return matn


# ───────── inline tugmalar: oddiy emoji o'rniga UZZEHN belgisi (Bot API 9.4 icon_custom_emoji_id) ─────────
TUGMA = {**ALMASH, "✍️": "test", "✍": "test", "▶️": "raketa", "📖": "kitob", "💳": "chegirma", "🧪": "test"}


def _tugma(b):
    """'🚀 Darsni boshlash' -> belgi=raketa, matn='Darsni boshlash'. Mos kelmasa — o'zgarishsiz."""
    t = getattr(b, "text", "") or ""
    if getattr(b, "icon_custom_emoji_id", None):
        return b
    for oddiy in sorted(TUGMA, key=len, reverse=True):
        if t.startswith(oddiy) and TUGMA[oddiy] in IDS:
            qolgan = t[len(oddiy):].lstrip("️").strip()
            if not qolgan:
                return b
            return b.model_copy(update={"text": qolgan, "icon_custom_emoji_id": IDS[TUGMA[oddiy]][1]})
    return b


try:
    from aiogram.client.session.middlewares.base import BaseRequestMiddleware
    from aiogram.types import InlineKeyboardMarkup

    class TugmaEmoji(BaseRequestMiddleware):
        """Faqat SHAXSIY chatlarga (chat_id > 0) ketadigan inline tugmalarga belgi qo'shadi.
        Reply-klaviatura tegilmaydi: u yerda handlerlar tugma matniga bog'langan."""

        async def __call__(self, make_request, bot, method):
            try:
                cid = getattr(method, "chat_id", None)
                rm = getattr(method, "reply_markup", None)
                if isinstance(cid, int) and cid > 0 and isinstance(rm, InlineKeyboardMarkup):
                    yangi = InlineKeyboardMarkup(inline_keyboard=[[_tugma(b) for b in row] for row in rm.inline_keyboard])
                    method.reply_markup = yangi
            except Exception:  # noqa: BLE001 — bezak hech qachon xabarni to'xtatmasin
                pass
            return await make_request(bot, method)
except Exception:  # pragma: no cover
    TugmaEmoji = None
