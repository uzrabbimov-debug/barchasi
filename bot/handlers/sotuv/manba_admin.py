"""/manbalar va /havola — reklama manbalari hisoboti (faqat adminlar)."""
from __future__ import annotations

import asyncio
import html

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import BufferedInputFile, CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.config import settings
from bot.services.sotuv import manba

router = Router(name="manba_admin")


async def _grafik(message: Message, kun: int):
    try:
        from bot.services.sotuv import manba_moliya
        png = await asyncio.to_thread(manba_moliya.grafik, kun)
        await message.answer_photo(BufferedInputFile(png, "manbalar.png"))
    except Exception:
        import logging
        logging.getLogger(__name__).exception("manba grafik")


def _admin(tg_id: int) -> bool:
    return tg_id in settings.admin_ids_list


def _kb(kun: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=("• " if k == kun else "") + f"{k} kun", callback_data=f"manba:{k}")
        for k in (1, 7, 30)]])


@router.message(Command("manbalar"))
async def cmd_manbalar(message: Message, command: CommandObject):
    if not message.from_user or not _admin(message.from_user.id):
        return
    arg = (command.args or "").strip()
    kun = int(arg) if arg.isdigit() else 7
    await _grafik(message, kun)
    matn = await asyncio.to_thread(manba.hisobot, kun)
    await message.answer(matn, reply_markup=_kb(kun))


@router.callback_query(F.data.startswith("manba:"))
async def cb_manbalar(cb: CallbackQuery):
    if not _admin(cb.from_user.id):
        await cb.answer()
        return
    kun = int(cb.data.split(":")[1])
    matn = await asyncio.to_thread(manba.hisobot, kun)
    await cb.answer()
    try:
        await cb.message.delete()
    except Exception:
        pass
    await _grafik(cb.message, kun)
    await cb.message.answer(matn, reply_markup=_kb(kun))


YORDAM = (
    "🔗 <b>Belgili havola yaratish</b>\n\n"
    "<code>/havola belgi</code> — bosh sahifaga\n"
    "<code>/havola joy belgi</code> — kerakli oynaga\n\n"
    "<b>Joylar:</b>\n"
    "• <code>premium</code> — kurs va intensiv paketlari\n"
    "• <code>bp</code> — Bot Premium\n"
    "• <code>qollanma_tarix</code>, <code>qollanma_geografiya</code>, <code>qollanma_fizika</code> — qo‘llanma\n"
    "• <code>m</code> — bosh sahifa\n\n"
    "<b>Belgi:</b> kichik lotin harf, raqam va «_», 40 belgigacha. Masalan: "
    "<code>ig_tarix_int</code>, <code>kanal_fizika_1912</code>.\n\n"
    "Natija: <code>/manbalar</code>"
)


@router.message(Command("havola"))
async def cmd_havola(message: Message, command: CommandObject):
    if not message.from_user or not _admin(message.from_user.id):
        return
    qism = (command.args or "").split()
    if len(qism) == 1:
        joy, belgi = "m", qism[0]
    elif len(qism) == 2:
        joy, belgi = qism
    else:
        await message.answer(YORDAM)
        return
    h = manba.havola(joy, belgi)
    if not h:
        await message.answer("❌ Belgi yoki joy noto‘g‘ri.\n\n" + YORDAM)
        return
    await message.answer(f"✅ Tayyor havola:\n<code>{html.escape(h)}</code>\n\n"
                         f"Belgi: <b>{html.escape(belgi.lower())}</b> · natija: /manbalar",
                         disable_web_page_preview=True)
