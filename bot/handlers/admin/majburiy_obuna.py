# -*- coding: utf-8 -*-
"""📣 Majburiy obuna — bosh admin kanal qo'shadi/o'chiradi.

Ro'yxat `app_settings.majburiy_kanallar` da JSON bo'lib turadi:
`[{"id": "-100…", "nom": "…", "link": "https://t.me/…"}]`. Bo'sh
bo'lsa middleware hech narsa qilmaydi.

Middleware faqat shaxsiy suhbatda, xodim va premium bo'lmagan odamni
tekshiradi — obunasi amaldagi o'quvchiga kanal talab qilinmaydi.
Tekshiruv xatosi (bot kanalda admin emas, kanal o'chgan) odamni
TO'SMAYDI — admin xatosi uchun o'quvchi qulfda qolmasin.
Obuna tasdiqlangan odam `KESH_SONIYA` davomida qayta tekshirilmaydi:
har yangilanishda `get_chat_member` chaqirish Telegram limitiga uriladi.
"""
from __future__ import annotations

import json
import logging
import time
from datetime import datetime
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware, Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message, TelegramObject)

from bot.database import User, get_setting, set_setting
from bot.services import rollar
from bot.services.sotuv.channel_check import is_user_in_channel

log = logging.getLogger(__name__)
router = Router()

KALIT = "majburiy_kanallar"
T_OBUNA = "📣 Majburiy obuna"
CB_TEKSHIR = "mob:tek"
KESH_SONIYA = 600

# tg_id → obuna tasdiqlangan payt (monotonic). Ro'yxat o'zgarsa tozalanadi.
_kesh: dict[int, float] = {}

# 01.12.2026 (egasi qarori): majburiy obuna — hamma kanal emas, o'quvchi TANLAGAN
# fanning kanali. Ro'yxatda yo'q fan uchun eski umumiy ro'yxat ishlaydi.
FAN_KANAL = {
    1: {"id": "@nurullayevms", "nom": "Matematika | Akram Nurullayev", "link": "https://t.me/nurullayevms"},
    3: {"id": "@nurullayevms", "nom": "Matematika | Akram Nurullayev", "link": "https://t.me/nurullayevms"},
    4: {"id": "@ruziyevakramfizika1", "nom": "Fizika | Akram Ruziyev", "link": "https://t.me/ruziyevakramfizika1"},
    5: {"id": "@karimovtarixchi", "nom": "Tarix | Rufat Karimov", "link": "https://t.me/karimovtarixchi"},
    7: {"id": "@biologiyauzzehn", "nom": "Biologiya | UZZEHN", "link": "https://t.me/biologiyauzzehn"},
    9: {"id": "@geograffurqat", "nom": "Geografiya | Furqat Yovqochev", "link": "https://t.me/geograffurqat"},
}


async def talab_kanallari(session, user) -> list[dict]:
    k = FAN_KANAL.get(int(getattr(user, "current_subject_id", 0) or 0))
    return [k] if k else await kanallar(session)


OBUNA_SAVOLDAN_KEYIN = 0   # 14.12.2026 egasi: majburiy obuna fan tanlangan zahoti (oldin 3-javobdan keyin edi)
_ESKI_OBUNA_SAVOLDAN_KEYIN = 3   # telefon 1-javobdan keyin, kanal 3-javobdan keyin — ikki so'rov ketma-ket tushmasin


async def _test_bor(session, user) -> bool:
    from sqlalchemy import func, select
    from bot.database import TestAttempt
    n = (await session.execute(select(func.count(TestAttempt.id)).where(
        TestAttempt.user_id == user.id))).scalar() or 0
    return n >= OBUNA_SAVOLDAN_KEYIN


class ObunaQoshish(StatesGroup):
    kanal_kutilmoqda = State()


# ── saqlash ───────────────────────────────────────────────────────

async def kanallar(session) -> list[dict]:
    xom = await get_setting(session, KALIT, "[]")
    try:
        royxat = json.loads(xom or "[]")
        return royxat if isinstance(royxat, list) else []
    except (ValueError, TypeError):
        log.warning("majburiy_kanallar buzilgan: %r", xom)
        return []


async def _saqla(session, royxat: list[dict]) -> None:
    await set_setting(session, KALIT, json.dumps(royxat, ensure_ascii=False))
    _kesh.clear()


# ── middleware ────────────────────────────────────────────────────

def obuna_ekrani(royxat: list[dict]) -> tuple[str, InlineKeyboardMarkup]:
    nom = royxat[0].get("nom") if len(royxat) == 1 else None
    sarlavha = (f"📣 <b>{nom} kanaliga obuna bo'ling</b>" if nom
                else "📣 <b>Davom etish uchun fan kanalimizga obuna bo'ling</b>")
    matn = (sarlavha + "\n\n"
            "Kanalda har kuni bepul darslar, kun savoli va testlar tahlili chiqadi — "
            "tayyorgarlikni ustoz bilan birga olib borasiz.\n\n"
            "Obuna bo'lgach «✅ Obuna bo'ldim» tugmasini bosing — birinchi savolingiz shu zahoti keladi.")
    qatorlar = [[InlineKeyboardButton(text=f"➕ {k.get('nom') or k['id']}",
                                      url=k["link"])]
                for k in royxat if k.get("link")]
    qatorlar.append([InlineKeyboardButton(text="✅ Obuna bo'ldim",
                                          callback_data=CB_TEKSHIR)])
    return matn, InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def obuna_bolmaganlar(bot: Bot, royxat: list[dict], tg_id: int) -> list[dict]:
    """Odam a'zo bo'lmagan kanallar. Tekshirib bo'lmagani — o'tkaziladi."""
    yoq = []
    for k in royxat:
        azo, xato = await is_user_in_channel(bot, str(k["id"]), tg_id)
        if xato:
            log.warning("Majburiy obuna tekshirilmadi %s: %s", k["id"], xato)
            continue
        if not azo:
            yoq.append(k)
    return yoq


def premium_mi(user) -> bool:
    """Pul to'lagan odamga majburiy obuna KO'RSATILMAYDI.

    FAN TEKSHIRILMAYDI. `test_engine.is_premium` obunani joriy fanga
    bog'laydi — mazmun uchun to'g'ri, lekin bu yerda emas: tarixga
    obuna bo'lgan odam fanni matematikaga almashtirgani uchun
    kanalga majburlanmasin. Shart bitta — amaldagi obuna bormi.
    """
    tugash = getattr(user, "premium_until", None)
    return bool(tugash and tugash > datetime.utcnow())


class MajburiyObunaMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        user = data.get("user")
        session = data.get("session")
        xabar = getattr(event, "message", None)
        tugma = getattr(event, "callback_query", None)
        if user is None or session is None or (xabar is None and tugma is None):
            return await handler(event, data)

        chat = xabar.chat if xabar else (tugma.message.chat if tugma.message else None)
        if chat is None or chat.type != "private":
            return await handler(event, data)
        # Qo'llanma do'koni: reklamadan faqat kitob uchun kelganlar to'xtatilmaydi — 11.11.2026
        from bot.handlers.sotuv.qollanma import qollanma_hodisasimi
        if qollanma_hodisasimi(event, data):
            return await handler(event, data)
        if tugma is not None and (tugma.data or "") == CB_TEKSHIR:
            return await handler(event, data)
        if rollar.jamoa_mi(user):
            log.info("Majburiy obuna: %s xodim, tekshirilmadi",
                     getattr(user, "tg_user_id", None))
            return await handler(event, data)
        if premium_mi(user):
            log.info("Majburiy obuna: %s premium, tekshirilmadi",
                     getattr(user, "tg_user_id", None))
            return await handler(event, data)

        tg_id = (xabar or tugma).from_user.id
        vaqt = _kesh.get(tg_id)
        if vaqt and time.monotonic() - vaqt < KESH_SONIYA:
            return await handler(event, data)

        # 01.12.2026: avval qiymat — fan tanlanib, 3 ta savol yechilmaguncha
        # obuna so'ralmaydi (yangi odamlar obuna ekranida to'xtab qolardi).
        if not getattr(user, "fan_tanlandi", False) or not await _test_bor(session, user):
            return await handler(event, data)
        try:
            royxat = await talab_kanallari(session, user)
            if not royxat:
                return await handler(event, data)
            yoq = await obuna_bolmaganlar(data["bot"], royxat, tg_id)
        except Exception:
            log.exception("Majburiy obuna tekshiruvi yiqildi")
            return await handler(event, data)

        if not yoq:
            _kesh[tg_id] = time.monotonic()
            log.info("Majburiy obuna: %s a'zo, o'tkazildi", tg_id)
            return await handler(event, data)
        log.info("Majburiy obuna: %s to'sildi, yo'q=%s", tg_id,
                 [k["id"] for k in yoq])

        matn, kb = obuna_ekrani(yoq)
        try:
            if tugma is not None:
                await tugma.answer()
                if tugma.message:
                    await tugma.message.answer(matn, reply_markup=kb)
            else:
                await xabar.answer(matn, reply_markup=kb)
        except Exception:
            log.exception("Obuna ekrani yuborilmadi")
            return await handler(event, data)
        return None


@router.callback_query(F.data == CB_TEKSHIR)
async def cb_tekshir(callback: CallbackQuery, state: FSMContext, session, bot: Bot, user: User):
    royxat = await talab_kanallari(session, user) if user else await kanallar(session)
    yoq = await obuna_bolmaganlar(bot, royxat, callback.from_user.id)
    if yoq:
        await callback.answer("❌ Hali hamma kanalga obuna bo'lmadingiz.",
                              show_alert=True)
        return
    _kesh[callback.from_user.id] = time.monotonic()
    await callback.answer("✅ Rahmat!")
    try:
        await callback.message.delete()
    except Exception:
        pass
    # 01.12.2026: /start so'ralmaydi — savol shu zahoti davom etadi
    try:
        from bot.handlers.oquv.tests import cmd_test
        await callback.message.answer("✅ Obuna tasdiqlandi. Davom etamiz 👇")
        await cmd_test(callback.message, state, session, user)
    except Exception:
        log.exception("Obunadan keyin test ochilmadi")
        await callback.message.answer("✅ Obuna tasdiqlandi. Davom etish uchun /start ni bosing.")


# ── admin ─────────────────────────────────────────────────────────

async def _admin_ekrani(session) -> tuple[str, InlineKeyboardMarkup]:
    royxat = await kanallar(session)
    if royxat:
        qatorlar_matn = "\n".join(
            f"{i}. {k.get('nom') or ''} <code>{k['id']}</code>\n   {k.get('link') or '—'}"
            for i, k in enumerate(royxat, 1))
    else:
        qatorlar_matn = "<i>Hozir majburiy obuna yo'q.</i>"
    matn = f"📣 <b>Majburiy obuna</b>\n\n{qatorlar_matn}"
    qatorlar = [[InlineKeyboardButton(text=f"🗑 {k.get('nom') or k['id']}",
                                      callback_data=f"mob:del:{k['id']}")]
                for k in royxat]
    qatorlar.append([InlineKeyboardButton(text="➕ Kanal qo'shish",
                                          callback_data="mob:add")])
    return matn, InlineKeyboardMarkup(inline_keyboard=qatorlar)


@router.message(Command("obuna"))
@router.message(F.text == T_OBUNA)
async def cmd_obuna(message: Message, session, user: User):
    if not rollar.bosh_admin_mi(user):
        return
    matn, kb = await _admin_ekrani(session)
    await message.answer(matn, reply_markup=kb)


@router.callback_query(F.data == "mob:add")
async def cb_add(callback: CallbackQuery, state: FSMContext, user: User):
    if not rollar.bosh_admin_mi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.set_state(ObunaQoshish.kanal_kutilmoqda)
    await callback.answer()
    await callback.message.answer(
        "Kanalni yuboring:\n"
        "• <code>@kanal_username</code>\n"
        "• yoki <code>-100…</code> ID\n"
        "• yoki kanaldan istalgan postni forward qiling\n\n"
        "⚠️ Bot kanalda <b>admin</b> bo'lishi shart.\n/bekor — bekor qilish")


@router.message(ObunaQoshish.kanal_kutilmoqda)
async def msg_kanal(message: Message, state: FSMContext, session, user: User, bot: Bot):
    if not rollar.bosh_admin_mi(user):
        await state.clear()
        return
    origin = getattr(message, "forward_origin", None)
    if origin is not None and getattr(origin, "chat", None) is not None:
        chat_id: Any = origin.chat.id
    elif message.text:
        s = message.text.strip()
        if s.startswith("https://t.me/") and "/+" not in s:
            s = "@" + s.rsplit("/", 1)[-1]
        try:
            chat_id = int(s)
        except ValueError:
            chat_id = s if s.startswith("@") else "@" + s
    else:
        await message.answer("@username, -100… ID yoki forward yuboring.")
        return

    try:
        chat = await bot.get_chat(chat_id)
        men = await bot.get_chat_member(chat.id, bot.id)
    except Exception as e:
        await message.answer(f"❌ Kanal topilmadi yoki bot unda yo'q: <code>{e}</code>")
        return
    holat = getattr(men.status, "value", men.status)
    if str(holat) not in ("administrator", "creator"):
        await message.answer("❌ Bot bu kanalda admin emas. Avval botni admin qiling.")
        return

    if chat.username:
        link = f"https://t.me/{chat.username}"
    else:
        link = chat.invite_link
        if not link:
            try:
                link = await bot.export_chat_invite_link(chat.id)
            except Exception as e:
                await message.answer(f"❌ Taklif havolasini olib bo'lmadi: <code>{e}</code>")
                return

    royxat = await kanallar(session)
    royxat = [k for k in royxat if str(k["id"]) != str(chat.id)]
    royxat.append({"id": str(chat.id), "nom": chat.title or "", "link": link})
    await _saqla(session, royxat)
    await state.clear()
    log.info("Majburiy obuna qo'shildi: %s (%s) admin=%s", chat.id, chat.title,
             message.from_user.id)
    await message.answer(f"✅ Qo'shildi: <b>{chat.title}</b>")
    matn, kb = await _admin_ekrani(session)
    await message.answer(matn, reply_markup=kb)


@router.callback_query(F.data.startswith("mob:del:"))
async def cb_del(callback: CallbackQuery, session, user: User):
    if not rollar.bosh_admin_mi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    kid = callback.data.split(":", 2)[2]
    royxat = await kanallar(session)
    yangi = [k for k in royxat if str(k["id"]) != kid]
    await _saqla(session, yangi)
    log.info("Majburiy obuna o'chirildi: %s admin=%s", kid, callback.from_user.id)
    await callback.answer("🗑 O'chirildi")
    matn, kb = await _admin_ekrani(session)
    try:
        await callback.message.edit_text(matn, reply_markup=kb)
    except Exception:
        await callback.message.answer(matn, reply_markup=kb)
