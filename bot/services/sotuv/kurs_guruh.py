# -*- coding: utf-8 -*-
"""Kurs berilgach: yopiq guruhga ulash, kurs haqida ma'lumot, muddat nazorati.

QANDAY ISHLAYDI
  1. Admin botni fan guruhiga admin qiladi («Foydalanuvchi qo'shish» va
     «Bloklash» huquqlari) va guruh ichida `/kursguruh tarix` yozadi.
     Guruh id si `app_settings` ga `kurs_guruh:<subject_id>` bo'lib yoziladi.
  2. Kurs uch yo'ldan beriladi: sotuv paneli (`sotuv_yoz`), qo'lda obuna
     (`obuna_ber`) va eski `/ber` (`_premium_ochish`). Uchalasi ham
     `kurs_berildi()` ni chaqiradi.
  3. `kurs_berildi()` o'quvchiga BIR MARTALIK (member_limit=1, 72 soat)
     guruh havolasi va kurs/qo'llanma/video darslar haqida xabar yuboradi.
  4. `kurs_loop()` har 30 daqiqada: havola yetmay qolganlarga yuboradi,
     muddati 3 kun qolganlarga eslatadi, muddati tugaganlarni guruhdan
     chiqaradi (ban+unban — qayta to'lasa yana kira oladi).

Holat bitta JSON sozlamada (`kurs_holat`): kalit "<subject_id>:<users.id>".
Faqat SHU modul havola bergan o'quvchilar guruhdan chiqariladi — ustozlar,
adminlar va qo'lda qo'shilganlarga tegilmaydi.
"""
from __future__ import annotations

import asyncio
from aiogram.exceptions import TelegramRetryAfter
import json
import logging
from datetime import datetime, timedelta
from html import escape as _h

from bot.services.uzz_emoji import uz as _uz
from typing import Optional

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import select, text

from bot.config import settings
from bot.database import SessionLocal, User, get_setting, set_setting

log = logging.getLogger(__name__)
router = Router(name="kurs_guruh")

HOLAT_KALIT = "kurs_holat"
HAVOLA_SOAT = 72
OGOH_KUN = 3

# Admin guruhda yozadigan nom -> subjects.code
FAN_KODLARI = {"tarix": "history", "fizika": "physics", "geografiya": "geography",
               "matematika": "math", "biologiya": "biology", "ona_tili": "ona_tili"}

ADMIN_CHAT = "@uzzehnadmin1"

# Har fan uchun kurs ma'lumoti. Qo'llanmalar: tarix va geografiya botdagi
# «Kitoblar» bo'limida; fizika qo'llanmalari PDF — admin yuboradi.
MALUMOT = {
    "history": (
        "🎥 <b>Darslar:</b> dushanba–juma soat 20:00 da jonli dars. Yozuvlari yopiq "
        "guruhda va @uzzehn_bot da mavzular bo'yicha turadi.\n"
        "📚 <b>Qo'llanmalar:</b> 11 ta premium qo'llanma (6–11-sinf, 335 mavzu) — "
        "botdagi Mini App → «Kitoblar» bo'limida, siz uchun bepul.\n"
        "📝 <b>Testlar:</b> barcha mavzular, cheksiz test, MS formatidagi mocklar va "
        "xato daftari — @uzzehn_bot da."),
    "physics": (
        "🎥 <b>Darslar:</b> dushanba–juma soat 20:30 da jonli dars: du, ch, ju — "
        "Milliy sertifikat savollari tahlili; se, pa — mavzu va testlar. Yozuvlari "
        "yopiq guruhda va @uzzehn_bot da.\n"
        "📚 <b>Qo'llanmalar:</b> darslik-qo'llanma va mock testlar kitobi — PDF "
        f"holida {ADMIN_CHAT} yuboradi.\n"
        "📝 <b>Testlar:</b> barcha mavzular, cheksiz test, MS mocklar, T-ball va xato "
        "daftari — @uzzehn_bot da."),
    "geography": (
        "🎥 <b>Darslar:</b> jonli darslar kanal videochatida, yozuvlari yopiq guruhda "
        "va @uzzehn_bot da.\n"
        "📚 <b>Qo'llanmalar:</b> 9 ta premium qo'llanma (434 mavzu) — botdagi "
        "Mini App → «Kitoblar» bo'limida.\n"
        "📝 <b>Testlar:</b> barcha mavzular, cheksiz test va mocklar — @uzzehn_bot da."),
}
UMUMIY = ("🎥 <b>Darslar:</b> yozuvlar yopiq guruhda va @uzzehn_bot da.\n"
          "📝 <b>Testlar:</b> barcha mavzular, cheksiz test va mocklar — @uzzehn_bot da.")


# ─────────────────────────── holat ───────────────────────────

async def _holat(session) -> dict:
    xom = await get_setting(session, HOLAT_KALIT, "{}")
    try:
        return json.loads(xom or "{}")
    except Exception:
        return {}


async def _holat_yoz(session, holat: dict) -> None:
    await set_setting(session, HOLAT_KALIT, json.dumps(holat, ensure_ascii=False))


def _k(subject_id: int, user_id: int) -> str:
    return f"{int(subject_id)}:{int(user_id)}"


async def guruh_id(session, subject_id: int) -> Optional[int]:
    v = await get_setting(session, f"kurs_guruh:{int(subject_id)}")
    try:
        return int(v) if v else None
    except ValueError:
        return None


async def _fan(session, subject_id: int) -> tuple[str, str]:
    r = (await session.execute(text(
        "select code, name_uz_lat from subjects where id=:i"), {"i": int(subject_id)})).first()
    return (r[0], r[1]) if r else ("", "fan")


def _sana(dt: Optional[datetime]) -> str:
    return (dt + timedelta(hours=5)).strftime("%d.%m.%Y") if dt else "—"


async def _adminlarga(bot: Bot, matn: str) -> None:
    for a in settings.admin_ids_list:
        try:
            await bot.send_message(a, matn)
        except Exception:
            pass


# ─────────────────────────── asosiy ───────────────────────────

async def faol_obunalar(session) -> dict:
    """{(subject_id, users.id): tugash} — yangi jadval + eski premium maydonlari."""
    hozir = datetime.utcnow()
    natija: dict = {}
    for sid, uid, tug in (await session.execute(text(
            "select subject_id, user_id, ends_at from user_subject_subscriptions "
            "where status='active' and user_id is not null"))).all():
        tug = _dt(tug)
        if tug and tug > hozir:
            k = (int(sid), int(uid))
            natija[k] = max(natija.get(k, tug), tug)
    for uid, sid, tug in (await session.execute(text(
            "select id, premium_subject_id, premium_until from users "
            "where premium_until is not null and premium_subject_id is not null"))).all():
        tug = _dt(tug)
        if tug and tug > hozir:
            k = (int(sid), int(uid))
            natija[k] = max(natija.get(k, tug), tug)
    return natija


def _dt(v) -> Optional[datetime]:
    if v is None or isinstance(v, datetime):
        return v
    try:
        return datetime.fromisoformat(str(v).replace("Z", ""))
    except ValueError:
        return None


async def kurs_berildi(bot: Bot, session, *, user_id: Optional[int], subject_id: Optional[int],
                       tugaydi: Optional[datetime] = None, tarif_nomi: str = "") -> str:
    """Kurs berilgandan keyin chaqiriladi. Hech qachon xato ko'tarmaydi.
    Qaytaradi: adminga ko'rsatiladigan qisqa holat satri."""
    try:
        if not user_id or not subject_id:
            return ""
        u = (await session.execute(select(User).where(User.id == int(user_id)))).scalar_one_or_none()
        if u is None or not u.tg_user_id:
            return "ℹ️ Guruh havolasi o'quvchi botga kirgach yuboriladi."
        kod, nom = await _fan(session, subject_id)
        gid = await guruh_id(session, subject_id)
        havola = None
        if gid:
            try:
                await bot.unban_chat_member(gid, u.tg_user_id, only_if_banned=True)
            except Exception:
                pass
            try:
                inv = await bot.create_chat_invite_link(
                    gid, name=f"kurs {u.tg_user_id}"[:32],
                    expire_date=datetime.utcnow() + timedelta(hours=HAVOLA_SOAT),
                    member_limit=1)
                havola = inv.invite_link
            except Exception as e:
                log.warning("Havola yaratilmadi (%s): %s", gid, e)

        matn = (f"🎉 <b>{_h(nom)} kursiga xush kelibsiz!</b>\n\n"
                + (f"💎 {_h(tarif_nomi)}\n" if tarif_nomi else "")
                + (f"📅 Kurs <b>{_sana(tugaydi)}</b> gacha ochiq\n\n" if tugaydi else "\n")
                + MALUMOT.get(kod, UMUMIY) + "\n\n"
                + ("👥 <b>Yopiq guruh:</b> pastdagi tugma orqali kiring. Havola faqat siz "
                   f"uchun — bir marta ishlaydi va {HAVOLA_SOAT} soat amal qiladi.\n\n"
                   if havola else
                   "👥 <b>Yopiq guruh:</b> havolani admin tez orada yuboradi.\n\n")
                + f"❓ Savollar: {ADMIN_CHAT}")
        tugmalar = []
        if havola:
            tugmalar.append([InlineKeyboardButton(text="👥 Yopiq guruhga kirish", url=havola)])
        tugmalar.append([InlineKeyboardButton(text="🚀 Darsni boshlash", callback_data="jrn:topics")])
        try:
            await bot.send_message(u.tg_user_id, _uz(matn),
                                   reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))
        except Exception as e:
            log.info("Kurs xabari yetmadi %s: %s", u.tg_user_id, e)
            return "⚠️ O'quvchi botni bloklagan — kurs xabari yetmadi."

        holat = await _holat(session)
        yozuv = holat.get(_k(subject_id, user_id), {})
        yozuv.update({"tg": u.tg_user_id, "yuborildi": datetime.utcnow().isoformat(timespec="seconds"),
                      "havola": bool(havola)})
        yozuv.pop("chiqarildi", None)
        yozuv.pop("ogoh", None)
        yozuv.pop("eski", None)
        holat[_k(subject_id, user_id)] = yozuv
        await _holat_yoz(session, holat)

        if not gid:
            await _adminlarga(bot, f"⚠️ <b>{_h(nom)}</b> uchun yopiq guruh ulanmagan. "
                                   f"Botni guruhga admin qilib, guruhda <code>/kursguruh</code> yozing.")
            return "⚠️ Kurs xabari yuborildi, lekin bu fan guruhi hali ulanmagan."
        return ("👥 Yopiq guruh havolasi va kurs ma'lumoti yuborildi."
                if havola else "⚠️ Kurs xabari yuborildi, guruh havolasi yaratilmadi (bot huquqini tekshiring).")
    except Exception:
        log.exception("kurs_berildi xatosi")
        return ""


# ─────────────────────────── fon nazorat ───────────────────────────

async def tekshiruv(bot: Bot) -> dict:
    hisob = {"yuborildi": 0, "ogoh": 0, "chiqarildi": 0}
    async with SessionLocal() as session:
        faol = await faol_obunalar(session)
        holat = await _holat(session)
        hozir = datetime.utcnow()
        # 1) havola olmaganlar (yangi obunalar)
        for (sid, uid), tug in faol.items():
            y = holat.get(_k(sid, uid))
            if y is None or y.get("chiqarildi"):
                await kurs_berildi(bot, session, user_id=uid, subject_id=sid, tugaydi=tug)
                hisob["yuborildi"] += 1
                holat = await _holat(session)
        # 2) muddat yaqin
        for (sid, uid), tug in faol.items():
            y = holat.get(_k(sid, uid))
            if not y or y.get("ogoh"):
                continue
            if tug - hozir <= timedelta(days=OGOH_KUN):
                if not y.get("tg"):
                    y["tg"] = (await session.execute(text(
                        "select tg_user_id from users where id=:i"), {"i": uid})).scalar()
                if not y.get("tg"):
                    continue
                _, nom = await _fan(session, sid)
                try:
                    await bot.send_message(y["tg"], _uz(
                        f"⏳ <b>{_h(nom)}</b> kursingiz <b>{_sana(tug)}</b> da tugaydi.\n\n"
                        f"Uzaytirish uchun to'lov chekini {ADMIN_CHAT} ga yuboring — "
                        "yopiq guruh va botdagi imkoniyatlar to'xtamaydi."))
                except Exception:
                    pass
                y["ogoh"] = hozir.isoformat(timespec="seconds")
                hisob["ogoh"] += 1
        # 3) muddati tugaganlar — faqat shu modul havola berganlar
        for k, y in list(holat.items()):
            sid, uid = (int(x) for x in k.split(":"))
            if (sid, uid) in faol or y.get("chiqarildi") or y.get("eski") or not y.get("havola"):
                continue
            gid = await guruh_id(session, sid)
            if gid and y.get("tg"):
                try:
                    await bot.ban_chat_member(gid, y["tg"])
                    await bot.unban_chat_member(gid, y["tg"], only_if_banned=True)
                except Exception as e:
                    log.warning("Guruhdan chiqarilmadi %s: %s", y.get("tg"), e)
                _, nom = await _fan(session, sid)
                try:
                    await bot.send_message(y["tg"], (
                        f"📌 <b>{_h(nom)}</b> kursingiz muddati tugadi, yopiq guruhdan "
                        f"chiqarildingiz. Davom ettirish uchun: {ADMIN_CHAT}"))
                except Exception:
                    pass
            y["chiqarildi"] = hozir.isoformat(timespec="seconds")
            hisob["chiqarildi"] += 1
        await _holat_yoz(session, holat)
    return hisob


async def kurs_loop(bot: Bot) -> None:
    await asyncio.sleep(60)
    while True:
        try:
            h = await tekshiruv(bot)
            if any(h.values()):
                log.info("kurs nazorati: %s", h)
        except Exception:
            log.exception("kurs_loop")
        await asyncio.sleep(30 * 60)


async def eski_obunalarni_belgila(session) -> int:
    """Birinchi ishga tushishda: hozir faol bo'lganlarga avtomatik xabar
    yuborilmasin (ular allaqachon guruhda). Admin xohlasa /kurslar dan yuboradi."""
    holat = await _holat(session)
    n = 0
    for (sid, uid), _ in (await faol_obunalar(session)).items():
        if _k(sid, uid) not in holat:
            holat[_k(sid, uid)] = {"eski": True}
            n += 1
    await _holat_yoz(session, holat)
    return n


# ─────────────────────────── buyruqlar ───────────────────────────

def _adminmi(tg_id: int) -> bool:
    return int(tg_id) in settings.admin_ids_list


@router.message(Command("kursguruh"), F.chat.type.in_({"group", "supergroup"}))
async def cmd_kursguruh(message: Message, command: CommandObject, bot: Bot):
    if not message.from_user or not _adminmi(message.from_user.id):
        return
    arg = (command.args or "").strip().lower()
    kod = FAN_KODLARI.get(arg)
    if not kod:
        await message.reply("Fanni yozing: /kursguruh " + " | ".join(FAN_KODLARI))
        return
    men = await bot.get_chat_member(message.chat.id, bot.id)
    if not (getattr(men, "can_invite_users", False) and getattr(men, "can_restrict_members", False)):
        await message.reply("⚠️ Botga «Foydalanuvchi qo'shish» va «Bloklash» huquqlarini bering, "
                            "keyin qayta yozing.")
        return
    async with SessionLocal() as session:
        r = (await session.execute(text("select id, name_uz_lat from subjects where code=:c"),
                                   {"c": kod})).first()
        if not r:
            await message.reply("Bu fan bazada topilmadi.")
            return
        await set_setting(session, f"kurs_guruh:{r[0]}", str(message.chat.id))
    await message.reply(f"✅ Bu guruh <b>{_h(r[1])}</b> kursi uchun ulandi. Endi kurs berilganda "
                        "o'quvchiga shu guruhning bir martalik havolasi yuboriladi.")


@router.message(Command("kurslar"), F.chat.type == "private")
async def cmd_kurslar(message: Message, bot: Bot):
    if not _adminmi(message.from_user.id):
        return
    async with SessionLocal() as session:
        faol = await faol_obunalar(session)
        holat = await _holat(session)
        fanlar = (await session.execute(text(
            "select id, name_uz_lat from subjects where is_active=1 order by \"order\""))).all()
        satrlar = ["📋 <b>KURSLAR NAZORATI</b>\n"]
        tugmalar = []
        hozir = datetime.utcnow()
        for sid, nom in fanlar:
            fan_faol = {uid: t for (s, uid), t in faol.items() if s == sid}
            gid = await guruh_id(session, sid)
            if not fan_faol and not gid:
                continue
            yuborilgan = sum(1 for uid in fan_faol if holat.get(_k(sid, uid), {}).get("havola"))
            eski = sum(1 for uid in fan_faol if holat.get(_k(sid, uid), {}).get("eski"))
            yaqin = sum(1 for t in fan_faol.values() if t - hozir <= timedelta(days=OGOH_KUN))
            satrlar.append(
                f"<b>{_h(nom)}</b> — {'👥 guruh ulangan' if gid else '⚠️ guruh ulanmagan'}\n"
                f"   faol: {len(fan_faol)} · havola olgan: {yuborilgan} · eski: {eski} · "
                f"3 kunda tugaydi: {yaqin}")
            if eski and gid:
                tugmalar.append([InlineKeyboardButton(
                    text=f"📨 {nom}: eski a'zolarga havola ({eski})", callback_data=f"kg:eski:{sid}")])
    satrlar.append("\nGuruhni ulash: botni guruhga admin qiling va guruhda "
                   "<code>/kursguruh tarix</code> yozing.")
    await message.answer("\n".join(satrlar),
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar) if tugmalar else None)


@router.callback_query(F.data.startswith("kg:eski:"))
async def cb_eski(callback: CallbackQuery, bot: Bot):
    if not _adminmi(callback.from_user.id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    sid = int(callback.data.split(":")[2])
    await callback.answer("Yuborilmoqda…")
    n = 0
    async with SessionLocal() as session:
        faol = await faol_obunalar(session)
        holat = await _holat(session)
        for (s, uid), tug in faol.items():
            if s == sid and holat.get(_k(s, uid), {}).get("eski"):
                for _ in range(2):
                    try:
                        await kurs_berildi(bot, session, user_id=uid, subject_id=s, tugaydi=tug)
                        n += 1
                        break
                    except TelegramRetryAfter as r:  # flood: Telegram aytgan vaqtcha kutamiz
                        await asyncio.sleep(r.retry_after + 1)
                    except Exception:
                        break
                await asyncio.sleep(2)
    await callback.message.answer(f"✅ {n} ta o'quvchiga kurs xabari va guruh havolasi yuborildi.")


# ─────────────────────────── kursga undash ───────────────────────────

KURS_TAKLIF = (
    "🎓 <b>UZZEHN KURSLARI</b>\n"
    "<i>Milliy sertifikatga ustoz bilan, tizimli tayyorgarlik</i>\n\n"
    "👨‍🏫 Jonli darslar va ularning yozuvlari\n"
    "👥 Yopiq guruh, kunlik topshiriq va ustoz nazorati\n"
    "♾ Botda cheksiz test, MS formatidagi mocklar va xato tahlili\n"
    "📚 Premium qo'llanmalar\n\n"
    f"⭐ <b>Oylik kurs</b> — {__import__('bot.services.narxlar', fromlist=['som']).som('kurs_oy')} so'm / oy\n"
    f"📅 <b>2 oylik kurs</b> — {__import__('bot.services.narxlar', fromlist=['som']).som('kurs_2oy')} so'm\n"
    f"📚 Qo'llanmalar — {__import__('bot.services.narxlar', fromlist=['som']).som('kitob')} so'mdan\n\n"
    "<b>Qanday yozilaman?</b>\n"
    "1️⃣ Fanni tanlab, «… kursiga yozilish» tugmasini bosing\n"
    "2️⃣ To'lovdan so'ng chek, fan, ism va telefonni yuboring\n"
    "3️⃣ Kurs va yopiq guruh havolasi shu zahoti keladi ✅")


ADMIN_MATN = ("Fizika", "Tarix", "Geografiya")


def admin_havola(fan: str) -> str:
    """@uzzehnadmin1 ga fan nomi yozilgan tayyor xabar bilan havola."""
    from urllib.parse import quote
    return "https://t.me/uzzehnadmin1?text=" + quote(
        f"Assalomu alaykum! {fan} (Milliy sertifikat) kursi haqida ma’lumot olmoqchiman.")


def taklif_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        *[[InlineKeyboardButton(text=f"✍️ {nom} kursiga yozilish", url=admin_havola(nom))] for nom in ADMIN_MATN],
        [InlineKeyboardButton(text="💎 Tariflar", callback_data="premium:plans")],
    ])


@router.callback_query(F.data == "course:info")
async def cb_kurs_haqida(callback: CallbackQuery):
    try:
        await callback.message.answer(_uz(KURS_TAKLIF), reply_markup=taklif_kb())
    finally:
        await callback.answer()


_limit_korsatildi: dict = {}


async def limit_taklifi(message: Message, tg_id: int, bugun: int = 50) -> None:
    """Bepul kunlik limit tugaganda — kunda bir marta kurs taklifi."""
    kun = (datetime.utcnow() + timedelta(hours=5)).date().isoformat()
    if _limit_korsatildi.get(tg_id) == kun:
        return
    _limit_korsatildi[tg_id] = kun
    try:
        await message.answer(
            f"⏸ <b>Bugungi {bugun} ta bepul test tugadi.</b> Ertaga yana ochiladi.\n\n"
            "Kutib o'tirmasdan davom etmoqchimisiz? Kurs a'zolarida chegara yo'q.\n\n"
            + _uz(KURS_TAKLIF), reply_markup=taklif_kb())
    except Exception:
        pass
