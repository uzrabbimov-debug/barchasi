# -*- coding: utf-8 -*-
"""🏆 UZZEHN KONKURSI — shaxsiy referal havola + majburiy kanallar (14.10.2026).

Oqim:
  1) Ishtirokchi: /konkurs yoki t.me/<bot>?start=konkurs → fan tanlaydi
     (tarix / fizika / geografiya) → 4 kanalga a'zo bo'ladi → shaxsiy havola oladi.
  2) Do'st havolani bosadi (start=k<tg_id>) → bu YANGI foydalanuvchi bo'lsa,
     «kutilmoqda» deb yoziladi.
  3) Do'st 4 kanalning hammasiga a'zo bo'lgandan keyingina havola egasiga
     +1 ball yoziladi va unga xabar boradi.
Ball = tasdiqlangan do'stlar soni. Sovrin — ishtirokchi tanlagan fan bo'yicha.

Havolani yozib qo'yish uchun `KonkursRefMiddleware` majburiy obuna
middleware'idan OLDIN ulanadi: aks holda obuna ekrani deep-link'ni yutib
yuboradi va referal yo'qoladi.
"""
from __future__ import annotations

import logging
import re
import time
from datetime import datetime, timedelta
from html import escape as _h
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware, Bot, F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message, TelegramObject)
from sqlalchemy import text

from bot.database import User
from bot.services.sotuv.channel_check import is_user_in_channel

log = logging.getLogger(__name__)
router = Router()

KANALLAR = [
    {"id": "@uzzehnmilliysertifikat", "nom": "UZZEHN | Milliy sertifikat", "link": "https://t.me/uzzehnmilliysertifikat"},
    {"id": "@karimovtarixchi", "nom": "🏛 Tarix — Rufat Karimov", "link": "https://t.me/karimovtarixchi"},
    {"id": "@ruziyevakramfizika1", "nom": "⚡ Fizika — Akram Ruziyev", "link": "https://t.me/ruziyevakramfizika1"},
    {"id": "@geograffurqat", "nom": "🌍 Geografiya — Furqat Yovqochev", "link": "https://t.me/geograffurqat"},
]
FANLAR = {"tarix": "🏛 Tarix", "fizika": "⚡ Fizika", "geografiya": "🌍 Geografiya"}
TUGASH = datetime(2026, 11, 6, 15, 0)           # UTC = 6-noyabr 20:00 Toshkent (uzaytirildi; avval 31-okt edi)
YANGI_DAQIQA = 30                                # havola bosilganda akkaunt shuncha daqiqadan yosh bo'lsin
TEKSHIRUV_ORALIQ = 90                            # kutilayotgan do'stni qayta tekshirish (soniya)
MIN_TEST = 0                                     # >0: do'st kelgandan keyin shuncha test ishlasa ball (0 — o'chiq)
_oxirgi: dict[int, float] = {}

SOVRIN = ("🥇 <b>1-o‘rin</b> — tanlagan fanidan <b>1 oylik kurs</b> + Premium qo‘llanmalar to‘plami — BEPUL\n"
          "🥈 <b>2-o‘rin</b> — tanlagan fanidan Premium qo‘llanmalar to‘plami — BEPUL\n"
          "🥉 <b>3-o‘rin</b> — tanlagan fanidan Premium qo‘llanmalar to‘plami — <b>50% chegirma</b>")


_JADVAL_TAYYOR = False


async def jadval(session) -> None:
    global _JADVAL_TAYYOR
    if _JADVAL_TAYYOR:
        return
    _JADVAL_TAYYOR = True
    await session.execute(text(
        "CREATE TABLE IF NOT EXISTS konkurs_ishtirokchilar (tg_id INTEGER PRIMARY KEY, user_id INTEGER, "
        "ism TEXT, fan TEXT, created_at TEXT)"))
    await session.execute(text(
        "CREATE TABLE IF NOT EXISTS konkurs_referallar (id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "referrer_tg INTEGER NOT NULL, referred_tg INTEGER NOT NULL UNIQUE, holat TEXT DEFAULT 'kutilmoqda', "
        "created_at TEXT, confirmed_at TEXT)"))
    await session.commit()


def faolmi() -> bool:
    return datetime.utcnow() < TUGASH


async def yoq_kanallar(bot: Bot, tg_id: int) -> list[dict]:
    yoq = []
    for k in KANALLAR:
        azo, xato = await is_user_in_channel(bot, k["id"], tg_id)
        if xato:
            log.warning("Konkurs kanal tekshirilmadi %s: %s", k["id"], xato)
            continue
        if not azo:
            yoq.append(k)
    return yoq


def obuna_kb(yoq: list[dict], cb: str) -> InlineKeyboardMarkup:
    q = [[InlineKeyboardButton(text=f"➕ {k['nom']}", url=k["link"])] for k in yoq]
    q.append([InlineKeyboardButton(text="✅ Tekshirish", callback_data=cb)])
    return InlineKeyboardMarkup(inline_keyboard=q)


async def ball(session, tg_id: int) -> int:
    return (await session.execute(text(
        "SELECT count(*) FROM konkurs_referallar WHERE referrer_tg=:t AND holat='tasdiqlandi'"),
        {"t": tg_id})).scalar() or 0


async def _testlar(session, tg_id: int, dan: str | None) -> int:
    """Do'st havola orqali kelgandan beri ishlagan testlari soni (MIN_TEST uchun)."""
    return (await session.execute(text(
        "SELECT count(*) FROM test_attempts a JOIN users u ON u.id = a.user_id "
        "WHERE u.tg_user_id = :t AND a.attempted_at >= :d"),
        {"t": tg_id, "d": dan or "1970-01-01"})).scalar() or 0


async def tasdiqla(bot: Bot, session, referred_tg: int) -> bool:
    """Do'st hamma kanalga a'zo bo'lsa — havola egasiga ball. True: tasdiqlandi."""
    r = (await session.execute(text(
        "SELECT id, referrer_tg, created_at FROM konkurs_referallar WHERE referred_tg=:t AND holat='kutilmoqda'"),
        {"t": referred_tg})).first()
    if not r:
        return False
    if await yoq_kanallar(bot, referred_tg):
        return False
    if MIN_TEST > 0 and await _testlar(session, referred_tg, r[2]) < MIN_TEST:
        return False
    await session.execute(text(
        "UPDATE konkurs_referallar SET holat='tasdiqlandi', confirmed_at=:v WHERE id=:i"),
        {"v": datetime.utcnow().isoformat(sep=" ", timespec="seconds"), "i": r[0]})
    await session.commit()
    b = await ball(session, r[1])
    try:
        await bot.send_message(r[1], f"🎉 <b>Yangi ishtirokchi!</b>\n\nSizning havolangiz orqali kelgan do‘stingiz "
                                     f"barcha kanallarga a’zo bo‘ldi — sizga <b>+1 ball</b>.\n"
                                     f"🏆 Hozirgi balingiz: <b>{b}</b>\n\nReyting: /konkurs")
    except Exception as e:
        log.info("Konkurs xabari ketmadi %s: %s", r[1], e)
    log.info("Konkurs: %s → %s tasdiqlandi (ball=%s)", referred_tg, r[1], b)
    return True


class KonkursRefMiddleware(BaseMiddleware):
    """1) `/start k<id>` ni majburiy obuna ekranidan oldin yozib qo'yadi.
    2) Kutilayotgan do'st har murojaatida (oraliq bilan) qayta tekshiriladi."""

    async def __call__(self, handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
                       event: TelegramObject, data: Dict[str, Any]) -> Any:
        try:
            if await self._ishla(event, data) == "TOXTA":
                return None          # konkurs ekranini o'zimiz ko'rsatdik
        except Exception:
            log.exception("KonkursRefMiddleware")
        return await handler(event, data)

    async def _ishla(self, event, data) -> None:
        user, session, bot = data.get("user"), data.get("session"), data.get("bot")
        xabar = getattr(event, "message", None)
        tugma = getattr(event, "callback_query", None)
        if user is None or session is None or (xabar is None and tugma is None):
            return
        kim = (xabar or tugma).from_user
        chat = xabar.chat if xabar else (tugma.message.chat if tugma.message else None)
        if chat is None or chat.type != "private" or not faolmi():
            return
        await jadval(session)
        if tugma is not None and tugma.data == "knk:tek":
            # majburiy obuna middleware'i bu tugmani to'smasin — shu yerda hal qilamiz
            yoq = await yoq_kanallar(bot, kim.id)
            if yoq:
                await tugma.answer("❌ Hali hamma kanalga a’zo bo‘lmadingiz.", show_alert=True)
                return "TOXTA"
            await tugma.answer("✅ Rahmat!")
            await tasdiqla(bot, session, kim.id)
            try:
                await tugma.message.delete()
            except Exception:
                pass
            await bot.send_message(kim.id, "✅ Obuna tasdiqlandi! Botni boshlash uchun /start ni bosing.\n\n"
                                            "🏆 O‘zingiz ham konkursda qatnashing: /konkurs")
            return "TOXTA"
        if xabar is not None and xabar.text:
            m = re.fullmatch(r"/start k(\d{5,15})", xabar.text.strip())
            if m:
                ref = int(m.group(1))
                yangi = user.created_at and user.created_at > datetime.utcnow() - timedelta(minutes=YANGI_DAQIQA)
                bor = (await session.execute(text("SELECT 1 FROM konkurs_referallar WHERE referred_tg=:t"),
                                             {"t": kim.id})).first()
                egasi = (await session.execute(text("SELECT 1 FROM konkurs_ishtirokchilar WHERE tg_id=:t"),
                                               {"t": ref})).first()
                if ref != kim.id and yangi and not bor and egasi and not (user.total_tests or 0):
                    await session.execute(text(
                        "INSERT INTO konkurs_referallar (referrer_tg, referred_tg, created_at) VALUES (:r,:t,:v)"),
                        {"r": ref, "t": kim.id, "v": datetime.utcnow().isoformat(sep=" ", timespec="seconds")})
                    await session.commit()
                    log.info("Konkurs: %s → %s kutilmoqda", kim.id, ref)
                kut = (await session.execute(text(
                    "SELECT 1 FROM konkurs_referallar WHERE referred_tg=:t AND holat='kutilmoqda'"),
                    {"t": kim.id})).first()
                if kut:
                    yoq = await yoq_kanallar(bot, kim.id)
                    if yoq:
                        await xabar.answer(
                            "👋 <b>Xush kelibsiz!</b> Sizni do‘stingiz UZZEHN konkursiga taklif qildi.\n\n"
                            "Botdan foydalanish uchun quyidagi kanallarga a’zo bo‘ling va «✅ Tekshirish» ni bosing 👇",
                            reply_markup=obuna_kb(yoq, "knk:tek"))
                        return "TOXTA"
                    await tasdiqla(bot, session, kim.id)
                return
        # kutilayotgan do'st — vaqti-vaqti bilan qayta tekshiruv
        t = _oxirgi.get(kim.id, 0)
        if time.monotonic() - t < TEKSHIRUV_ORALIQ:
            return
        _oxirgi[kim.id] = time.monotonic()
        kut = (await session.execute(text(
            "SELECT 1 FROM konkurs_referallar WHERE referred_tg=:t AND holat='kutilmoqda'"), {"t": kim.id})).first()
        if kut:
            await tasdiqla(bot, session, kim.id)


# ─────────────────────────── ekranlar ───────────────────────────

def _bosh_matn() -> str:
    return ("🏆 <b>UZZEHN KONKURSI</b>\n\n"
            "Do‘stlaringizni taklif qiling — eng ko‘p do‘st olib kelganlar sovrin oladi!\n\n"
            f"{SOVRIN}\n\n"
            "📌 <b>Shartlar:</b>\n"
            "1. Fanni tanlang (sovrin shu fandan beriladi)\n"
            "2. 4 ta kanalga a’zo bo‘ling\n"
            "3. Shaxsiy havolangizni do‘stlarga ulashing\n"
            "4. Do‘stingiz havola orqali botga kirib, 4 kanalga a’zo bo‘lsa"
            + (f" va kamida {MIN_TEST} ta test ishlasa" if MIN_TEST > 0 else "")
            + " — sizga <b>+1 ball</b>\n"
            "5. Yakuniy ball — 6-noyabr, 20:00 da hali to‘rtala kanalda qolgan do‘stlar soni: "
            "chiqib ketganlar hisobga olinmaydi\n\n"
            "⏳ Konkurs <b>6-noyabr, 20:00</b> da yakunlanadi — g‘oliblar o‘sha kuni tarix vebinarida e’lon qilinadi.\n\n"
            "👇 Qaysi fan bo‘yicha qatnashasiz?")


def _fan_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=n, callback_data=f"knk:fan:{k}")] for k, n in FANLAR.items()] + [
        [InlineKeyboardButton(text="🏆 Reyting", callback_data="knk:top")]])


async def _kabinet(target, bot: Bot, session, tg_id: int) -> None:
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start=k{tg_id}"
    r = (await session.execute(text("SELECT fan FROM konkurs_ishtirokchilar WHERE tg_id=:t"), {"t": tg_id})).first()
    b = await ball(session, tg_id)
    kut = (await session.execute(text(
        "SELECT count(*) FROM konkurs_referallar WHERE referrer_tg=:t AND holat='kutilmoqda'"), {"t": tg_id})).scalar() or 0
    matn = (f"🏆 <b>Siz konkursdasiz!</b> Fan: {FANLAR.get(r[0], r[0]) if r else '—'}\n\n"
            f"🔗 <b>Shaxsiy havolangiz:</b>\n<code>{link}</code>\n\n"
            f"⭐ Balingiz: <b>{b}</b>" + (f"  ·  ⏳ kanalga a’zo bo‘lishi kutilmoqda: {kut}" if kut else "") + "\n\n"
            "Havolani do‘stlaringizga, guruh va sinfdoshlaringizga yuboring. Do‘stingiz botga kirib, "
            "4 kanalga a’zo bo‘lgach, ball avtomatik qo‘shiladi.\n\n"
            "⏳ Yakun: 6-noyabr, 20:00")
    from urllib.parse import quote
    ulash = ("🏆 UZZEHN konkursi! Milliy sertifikatga tayyorlanish uchun bepul bot — testlar, mock imtihonlar, "
             "savol-javob. Havola orqali qo‘shil 👇")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Do‘stlarga ulashish", url=f"https://t.me/share/url?url={quote(link, safe='')}&text={quote(ulash, safe='')}")],
        [InlineKeyboardButton(text="🏆 Reyting", callback_data="knk:top"),
         InlineKeyboardButton(text="🔄 Yangilash", callback_data="knk:me")]])
    await target.answer(matn, reply_markup=kb, disable_web_page_preview=True)


async def konkurs_ekrani(message: Message, session, bot: Bot) -> None:
    await jadval(session)
    if not faolmi():
        await message.answer("🏁 Konkurs yakunlangan. G‘oliblar kanalda e’lon qilinadi.")
        return
    bor = (await session.execute(text("SELECT 1 FROM konkurs_ishtirokchilar WHERE tg_id=:t"),
                                 {"t": message.chat.id})).first()
    if bor:
        await _kabinet(message, bot, session, message.chat.id)
    else:
        await message.answer(_bosh_matn(), reply_markup=_fan_kb())


@router.message(Command("konkurs"))
async def cmd_konkurs(message: Message, session, bot: Bot):
    await konkurs_ekrani(message, session, bot)


@router.message(CommandStart(deep_link=True, magic=F.args.regexp(r"^(konkurs|k\d{5,15})$")))
async def deep_konkurs(message: Message, command: CommandObject, session, user: User, bot: Bot):
    await jadval(session)
    arg = command.args or ""
    if arg.startswith("k") and arg != "konkurs":
        kut = (await session.execute(text(
            "SELECT holat FROM konkurs_referallar WHERE referred_tg=:t"), {"t": message.from_user.id})).first()
        if kut and kut[0] == "kutilmoqda":
            yoq = await yoq_kanallar(bot, message.from_user.id)
            if yoq:
                await message.answer(
                    "👋 <b>Xush kelibsiz!</b> Sizni do‘stingiz UZZEHN konkursiga taklif qildi.\n\n"
                    "Botdan to‘liq foydalanish uchun quyidagi kanallarga a’zo bo‘ling va «✅ Tekshirish» ni bosing 👇",
                    reply_markup=obuna_kb(yoq, "knk:tek"))
                return
            await tasdiqla(bot, session, message.from_user.id)
        await message.answer("✅ Xush kelibsiz! Botni boshlash uchun /start ni bosing.\n\n"
                             "🏆 O‘zingiz ham konkursda qatnashib sovrin yutishingiz mumkin: /konkurs")
        return
    await konkurs_ekrani(message, session, bot)


@router.callback_query(F.data == "knk:tek")
async def cb_tek(callback: CallbackQuery, session, bot: Bot):
    yoq = await yoq_kanallar(bot, callback.from_user.id)
    if yoq:
        await callback.answer("❌ Hali hamma kanalga a’zo bo‘lmadingiz.", show_alert=True)
        return
    await callback.answer("✅ Rahmat!")
    await tasdiqla(bot, session, callback.from_user.id)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("✅ Obuna tasdiqlandi! Botni boshlash uchun /start ni bosing.\n\n"
                                  "🏆 O‘zingiz ham konkursda qatnashing: /konkurs")


@router.callback_query(F.data.startswith("knk:fan:"))
async def cb_fan(callback: CallbackQuery, session, user: User, bot: Bot):
    await jadval(session)
    if not faolmi():
        await callback.answer("Konkurs yakunlangan", show_alert=True)
        return
    fan = callback.data.split(":")[2]
    if fan not in FANLAR:
        await callback.answer()
        return
    yoq = await yoq_kanallar(bot, callback.from_user.id)
    if yoq:
        await callback.answer()
        await callback.message.answer(
            f"Fan: {FANLAR[fan]} ✅\n\nKonkursda qatnashish uchun quyidagi kanallarga a’zo bo‘ling va "
            "«✅ Tekshirish» ni bosing 👇", reply_markup=obuna_kb(yoq, f"knk:fan:{fan}"))
        return
    await session.execute(text(
        "INSERT INTO konkurs_ishtirokchilar (tg_id, user_id, ism, fan, created_at) VALUES (:t,:u,:i,:f,:v) "
        "ON CONFLICT(tg_id) DO UPDATE SET fan=excluded.fan"),
        {"t": callback.from_user.id, "u": user.id, "i": user.first_name or callback.from_user.first_name or "",
         "f": fan, "v": datetime.utcnow().isoformat(sep=" ", timespec="seconds")})
    await session.commit()
    await callback.answer("Ro‘yxatdan o‘tdingiz! 🎉")
    await _kabinet(callback.message, bot, session, callback.from_user.id)


@router.callback_query(F.data == "knk:me")
async def cb_me(callback: CallbackQuery, session, bot: Bot):
    await callback.answer()
    await _kabinet(callback.message, bot, session, callback.from_user.id)


@router.callback_query(F.data == "knk:top")
async def cb_top(callback: CallbackQuery, session):
    await jadval(session)
    rows = (await session.execute(text(
        "SELECT i.ism, i.fan, count(r.id) b FROM konkurs_ishtirokchilar i "
        "JOIN konkurs_referallar r ON r.referrer_tg=i.tg_id AND r.holat='tasdiqlandi' "
        "GROUP BY i.tg_id ORDER BY b DESC, min(r.confirmed_at) LIMIT 10"))).all()
    med = ["🥇", "🥈", "🥉"]
    if rows:
        q = "\n".join(f"{med[i] if i < 3 else str(i + 1) + '.'} {_h(r[0] or 'Ishtirokchi')} "
                      f"({FANLAR.get(r[1], '')}) — <b>{r[2]}</b> ball" for i, r in enumerate(rows))
    else:
        q = "Hozircha ball yo‘q — birinchi bo‘ling! 🚀"
    await callback.answer()
    await callback.message.answer(f"🏆 <b>KONKURS REYTINGI</b>\n\n{q}\n\n⏳ Yakun: 6-noyabr, 20:00")
