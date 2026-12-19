"""🎯 «30 kunlik challenge — A+ sari» botda (12.12.2026).

Qo'shilish: t.me/uzzehn_bot?start=a30, /challenge yoki «ch30:join» tugmasi.
Kunlik vazifani server skripti `tools/challenge30_kunlik.py` har kuni
08:00 da yuboradi (tizim taymeri). Bu modul faqat qo'shish/to'xtatish.
"""
from datetime import datetime, timedelta

from aiogram import Router, F
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton as IKB,
                           InlineKeyboardMarkup as IKM, Message)
from sqlalchemy import text as _sql

router = Router(name="challenge30")

JADVAL = ("CREATE TABLE IF NOT EXISTS challenge30 (tg_user_id INTEGER PRIMARY KEY, "
          "user_id INTEGER, started_at TEXT, last_day INTEGER DEFAULT 1, stopped INTEGER DEFAULT 0)")

KUN1 = ("🎯 <b>30 kunlik challenge — A+ sari · 01/30</b>\n\n"
        "<b>Bugungi vazifa — «Halol raqam»:</b> o‘z faningizdan diagnostik testni yordamsiz, "
        "shoshilmasdan ishlang. Natija foizini daftarga bugungi sana bilan yozib qo‘ying.\n\n"
        "Har kuni ertalab shu yerga bitta kichik vazifa keladi. 7, 14, 21 va 30-kunlari "
        "diagnostikani qayta ishlab, raqamni solishtiramiz.\n\n"
        "<i>Natija har kuni qilingan ishga bog‘liq — biz yo‘lni ko‘rsatamiz, yurish sizdan.</i>")


def _kb1() -> IKM:
    return IKM(inline_keyboard=[
        [IKB(text="🎯 Diagnostik test (10 savol)", callback_data="placement:start")],
        [IKB(text="⏹ Challenge’ni to‘xtatish", callback_data="ch30:stop")],
    ])


def _mahalliy_sana(dt_utc: datetime):
    return (dt_utc + timedelta(hours=5)).date()


async def _qosh(session, user) -> int:
    """Qo'shadi. Qaytaradi: nechanchi kun (yangi bo'lsa 1)."""
    await session.execute(_sql(JADVAL))
    r = (await session.execute(_sql("SELECT started_at, stopped FROM challenge30 WHERE tg_user_id=:t"),
                               {"t": user.tg_user_id})).first()
    hozir = datetime.utcnow()
    if r is None:
        await session.execute(_sql(
            "INSERT INTO challenge30(tg_user_id, user_id, started_at, last_day, stopped) "
            "VALUES (:t, :u, :s, 1, 0)"), {"t": user.tg_user_id, "u": user.id, "s": hozir.isoformat()})
        await session.commit()
        return 1
    if r[1]:
        await session.execute(_sql("UPDATE challenge30 SET stopped=0 WHERE tg_user_id=:t"),
                              {"t": user.tg_user_id})
    await session.commit()
    try:
        bosh = _mahalliy_sana(datetime.fromisoformat(r[0]))
    except Exception:
        return 1
    return (_mahalliy_sana(hozir) - bosh).days + 1


async def _kirish(message: Message, state: FSMContext, session, user) -> None:
    if not user.onboarded:
        if not user.locale:
            user.locale = "uz_lat"
        user.onboarded = True
        await session.commit()
    kun = await _qosh(session, user)
    if kun <= 1:
        await message.answer(KUN1, reply_markup=_kb1())
    elif kun <= 30:
        await message.answer(
            f"🎯 Siz challenge’dasiz — bugun <b>{kun:02d}/30</b>-kun.\n\n"
            "Kunlik vazifa har kuni ertalab shu yerga keladi. Hozir esa bir nechta savol bilan "
            "zanjirni davom ettiring 👇",
            reply_markup=IKM(inline_keyboard=[[IKB(text="⚡ Bugungi mashq", callback_data="menu:test")]]))
    else:
        await message.answer("🏁 30 kunlik challenge’ingiz yakunlangan. Natijangizni 1-kundagi raqam "
                             "bilan solishtirdingizmi? Mashqni davom ettiramiz 👇",
                             reply_markup=IKM(inline_keyboard=[[IKB(text="⚡ Test ishlash", callback_data="menu:test")]]))
    if not getattr(user, "fan_tanlandi", False):
        from bot.handlers.umumiy.common import fan_tugmalari
        from bot.states import Onboarding
        await state.set_state(Onboarding.fan)
        await message.answer("👇 Avval fanni tanlang — diagnostika va kunlik vazifalar shu fandan bo‘ladi.",
                             reply_markup=await fan_tugmalari(session))


@router.message(CommandStart(deep_link=True, magic=F.args == "a30"))
async def ch30_havola(message: Message, state: FSMContext, session, user) -> None:
    await state.clear()
    await _kirish(message, state, session, user)


@router.message(Command("challenge"))
async def ch30_buyruq(message: Message, state: FSMContext, session, user) -> None:
    await state.clear()
    await _kirish(message, state, session, user)


@router.callback_query(F.data == "ch30:join")
async def ch30_tugma(callback: CallbackQuery, state: FSMContext, session, user) -> None:
    await callback.answer()
    await _kirish(callback.message, state, session, user)


@router.callback_query(F.data == "ch30:stop")
async def ch30_stop(callback: CallbackQuery, session, user) -> None:
    await session.execute(_sql(JADVAL))
    await session.execute(_sql("UPDATE challenge30 SET stopped=1 WHERE tg_user_id=:t"),
                          {"t": user.tg_user_id})
    await session.commit()
    await callback.answer("To‘xtatildi")
    await callback.message.answer("⏹ Challenge to‘xtatildi — kunlik vazifalar endi kelmaydi.\n"
                                  "Qaytmoqchi bo‘lsangiz: /challenge")
