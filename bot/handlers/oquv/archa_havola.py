"""🎄 Yangi yil archasi: t.me/uzzehn_bot?start=archa_<KOD>

Kanal postidagi tugma botga olib keladi (Start). Archa qaysi fandan bo'lsa,
avval o'sha fan kanaliga obuna tekshiriladi, keyin «🎄 Archani bezash»
tugmasi archani Telegram mini ilova sifatida ochadi.
Archa xizmati alohida serverda (server 2), bot bazasiga hech narsa yozmaydi.
07.12.2026
"""
import re
import aiohttp
from aiogram import Router, F
from aiogram.filters import CommandStart, CommandObject
from aiogram.types import (Message, CallbackQuery, InlineKeyboardMarkup,
                           InlineKeyboardButton, WebAppInfo)

router = Router(name="archa_havola")
ARCHA = "https://archa.5-189-186-153.sslip.io"
_RE = re.compile(r"^archa_([A-Za-z0-9]{6})$")
KANAL = {"history": "@karimovtarixchi", "physics": "@ruziyevakramfizika1",
         "geography": "@geograffurqat", "math": "@nurullayevms", "biology": "@biologiyauzzehn"}
FAN_NOM = {"history": "Tarix", "physics": "Fizika", "geography": "Geografiya",
           "math": "Matematika", "biology": "Biologiya"}


async def _archa(kod: str) -> dict:
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=3)) as s:
            async with s.get(f"{ARCHA}/api/archa/{kod}") as r:
                if r.status == 200:
                    return await r.json()
    except Exception:
        pass
    return {}


async def _obunami(bot, kanal: str, user_id: int) -> bool:
    """Bot kanalda admin bo'lmasa tekshirib bo'lmaydi — o'yinchini to'xtatmaymiz."""
    try:
        m = await bot.get_chat_member(kanal, user_id)
        return m.status not in ("left", "kicked")
    except Exception:
        return True


def _bezash_kb(kod: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎄 Archani bezash", web_app=WebAppInfo(url=f"{ARCHA}/a/{kod}"))],
        [InlineKeyboardButton(text="✨ O‘z archamni yarataman", web_app=WebAppInfo(url=f"{ARCHA}/"))],
    ])


async def _yubor(msg: Message, kod: str, user, edit: bool = False):
    a = await _archa(kod)
    nom = a.get("title") or "Yangi yil archasi"
    fan = a.get("fan") or ""
    kanal = KANAL.get(fan)
    if kanal and not await _obunami(msg.bot, kanal, user.id):
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"📢 {FAN_NOM.get(fan, '')} kanaliga obuna bo‘lish",
                                  url=f"https://t.me/{kanal.lstrip('@')}")],
            [InlineKeyboardButton(text="✅ Obuna bo‘ldim", callback_data=f"archa_tek:{kod}")],
        ])
        matn = (f"🎄 <b>{nom}</b>\n\n"
                f"Archani bezashdan oldin {FAN_NOM.get(fan, '')} kanaliga obuna bo‘ling — "
                "savollarning tahlili va yangi bellashuvlar o‘sha yerda chiqadi.\n\n"
                "Obuna bo‘lgach, «✅ Obuna bo‘ldim» tugmasini bosing.")
    else:
        kb = _bezash_kb(kod)
        ism = (user.first_name or "").strip()
        matn = (f"🎄 <b>{nom}</b>\n\n"
                f"{('Salom, ' + ism + '! ') if ism else ''}10 ta Milliy sertifikat savoli — oson, o‘rta va qiyin aralash. "
                "To‘g‘ri javob bergan sari archaga o‘yinchoq osiladi, eng ko‘p topganlar archa tepasiga chiqadi.\n\n"
                "👇 Boshlash uchun «Archani bezash» tugmasini bosing.")
    if edit:
        try:
            await msg.edit_text(matn, reply_markup=kb, parse_mode="HTML")
            return
        except Exception:
            pass
    await msg.answer(matn, reply_markup=kb, parse_mode="HTML")


@router.message(CommandStart(deep_link=True, magic=F.args.regexp(_RE.pattern)))
async def archa_havola(message: Message, command: CommandObject):
    await _yubor(message, _RE.match(command.args).group(1).upper(), message.from_user)


@router.callback_query(F.data.regexp(r"^archa_tek:[A-Za-z0-9]{6}$"))
async def archa_tekshir(cb: CallbackQuery):
    kod = cb.data.split(":", 1)[1].upper()
    a = await _archa(kod)
    kanal = KANAL.get(a.get("fan") or "")
    if kanal and not await _obunami(cb.bot, kanal, cb.from_user.id):
        await cb.answer("Hali obuna bo‘lmadingiz. Avval kanalga obuna bo‘ling 🙂", show_alert=True)
        return
    await cb.answer("Rahmat! Archa ochildi 🎄")
    await _yubor(cb.message, kod, cb.from_user, edit=True)
