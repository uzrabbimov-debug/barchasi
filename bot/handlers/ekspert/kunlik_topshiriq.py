# -*- coding: utf-8 -*-
"""📌 Kunlik topshiriq — mutaxassis paneli qismi (10.10.2026).

Oqim:
  🔬 Mutaxassis → 📌 Kunlik topshiriq → ➕ Yangi
     1) umumiy topshiriq matni (havolalar bilan)
     2) kunlik test maqsadi (50/100/200/300 yoki belgilanmaydi)
     3) ko'rib chiqish → «✅ Fokus guruhga yuborish»
  Bot har premium o'quvchiga ALOHIDA xabar chiqaradi (zaif mavzusi bilan).
  O'quvchi guruhda «✅ Bajardim» ni bosadi.
  📊 Natijalar: holat + bugun ishlagan testlari + aniqlik.

Fokus guruh: `app_settings` dagi `fokus_chat_<fan_id>` kaliti.
Bot shu guruhda a'zo (yaxshisi admin) bo'lishi kerak.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta
from html import escape as _h
from typing import Optional

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import and_, func, or_, select

from bot.database import Subject, User, get_setting
from bot.models_topshiriq import KunlikTopshiriq, TopshiriqIjro
from bot.services.sotuv import huquq as H

log = logging.getLogger(__name__)
router = Router()

GURUH_PAUZA = 3.2        # guruhga daqiqasiga ~20 xabar chegarasi


class KT(StatesGroup):
    matn = State()
    maqsad = State()
    tasdiq = State()


def _bugun() -> datetime:
    return datetime.utcnow() + timedelta(hours=5)


def _kun_boshi_utc(kun: datetime) -> datetime:
    """Toshkent kunining boshi — UTC da."""
    return datetime(kun.year, kun.month, kun.day) - timedelta(hours=5)


def _kb(*q) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(x) for x in q if x])


def _b(t, d) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=t, callback_data=d)


async def _fan(session, user: User, state: FSMContext) -> Optional[int]:
    """Mutaxassis panelidagi joriy fan (o'sha mantiq)."""
    from bot.handlers.ekspert.mutaxassis_panel import _joriy_fan
    return await _joriy_fan(session, user, state)


async def _huquqmi(session, user: User, fan_id: Optional[int] = None) -> bool:
    h = await H.yukla(session, user)
    return h.bosh_admin or h.qila_oladimi("can_view_students", fan_id)


async def _fan_nomi(session, fan_id) -> str:
    s = (await session.execute(select(Subject).where(Subject.id == int(fan_id)))).scalar_one_or_none()
    return f"{s.icon} {s.name_uz_lat}" if s else f"fan #{fan_id}"


async def premium_oquvchilar(session, fan_id: int) -> list[User]:
    """Shu fanda premiumi ochiq o'quvchilar (xodimlarsiz)."""
    from bot.models_sotuv import StaffRole, UserSubjectSubscription
    hozir = datetime.utcnow()
    obuna_ids = select(UserSubjectSubscription.user_id).where(
        UserSubjectSubscription.subject_id == fan_id,
        UserSubjectSubscription.status == "active",
        UserSubjectSubscription.ends_at > hozir,
        UserSubjectSubscription.user_id.isnot(None))
    xodim = select(StaffRole.tg_user_id).where(StaffRole.is_active == True)  # noqa: E712
    so = select(User).where(
        or_(User.id.in_(obuna_ids),
            and_(User.premium_until.isnot(None), User.premium_until > hozir,
                 or_(User.premium_subject_id == fan_id,
                     and_(User.premium_subject_id.is_(None),
                          User.current_subject_id == fan_id)))),
        User.tg_user_id.notin_(xodim),
        or_(User.role.is_(None), User.role.notin_(("admin", "mutaxassis", "video"))),
    ).order_by(User.first_name)
    return list((await session.execute(so)).scalars().all())


async def zaif_mavzu(session, u: User, fan_id: int) -> Optional[str]:
    """O'quvchining eng zaif mavzusi: so'nggi 21 kundagi eng past aniqlik
    (kamida 3 urinish), bo'lmasa sinov testidagi birinchi zaif mavzu."""
    from bot.database import TestAttempt, Topic
    boshi = datetime.utcnow() - timedelta(days=21)
    q = (select(Topic.name_uz_lat,
                func.count(TestAttempt.id),
                func.sum(func.cast(TestAttempt.is_correct, Integer_)))
         .join(Topic, Topic.id == TestAttempt.topic_id)
         .where(TestAttempt.user_id == u.id, Topic.subject_id == fan_id,
                TestAttempt.attempted_at >= boshi)
         .group_by(Topic.id).having(func.count(TestAttempt.id) >= 3))
    qator = (await session.execute(q)).all()
    if qator:
        nom, jami, togri = min(qator, key=lambda r: (r[2] or 0) / r[1])
        return f"{nom} — {round(100 * (togri or 0) / jami)}%"
    # Sinov testidagi zaif mavzular — faqat SHU FANNIKI (sinov boshqa
    # fandan topshirilgan bo'lishi mumkin: tarix topshirig'iga matematika
    # mavzusi tushib qolmasin).
    zaif = [z for z in (getattr(u, "placement_weak", None) or []) if z]
    if zaif:
        bor = set((await session.execute(select(Topic.name_uz_lat).where(
            Topic.subject_id == fan_id, Topic.name_uz_lat.in_(zaif)))).scalars().all())
        for z in zaif:
            if z in bor:
                return z
    return None


from sqlalchemy import Integer as Integer_  # noqa: E402


async def bugungi_ish(session, u: User, fan_id: int, kun: datetime) -> tuple[int, int]:
    from bot.database import TestAttempt, Topic
    boshi = _kun_boshi_utc(kun)
    jami, togri = (await session.execute(
        select(func.count(TestAttempt.id),
               func.coalesce(func.sum(func.cast(TestAttempt.is_correct, Integer_)), 0))
        .join(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.user_id == u.id, Topic.subject_id == fan_id,
               TestAttempt.attempted_at >= boshi,
               TestAttempt.attempted_at < boshi + timedelta(days=1)))).one()
    return int(jami or 0), int(togri or 0)


def _ism(u: User) -> str:
    return _h(u.first_name or (u.tg_username and "@" + u.tg_username) or str(u.tg_user_id))


def _mention(u: User) -> str:
    return f'<a href="tg://user?id={u.tg_user_id}">{_ism(u)}</a>'


# ─────────────────────────── kirish ───────────────────────────

@router.message(Command("mutaxassis"))
async def cmd_mutaxassis(message: Message, state: FSMContext, session, user: User):
    if message.chat.type != "private":
        return
    if not await _huquqmi(session, user):
        return
    from bot.handlers.ekspert.mutaxassis_panel import mutaxassis_paneli
    await mutaxassis_paneli(message, session, user, state)


@router.message(Command("topshiriq"))
async def cmd_topshiriq(message: Message, state: FSMContext, session, user: User):
    if message.chat.type != "private" or not await _huquqmi(session, user):
        return
    await _bosh(message, state, session, user, tahrir=False)


@router.callback_query(F.data == "kt:bosh")
async def cb_bosh(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await callback.answer()
    await state.set_state(None)
    await _bosh(callback.message, state, session, user, tahrir=True)


async def _bosh(nishon, state, session, user, tahrir: bool):
    fan_id = await _fan(session, user, state)
    if not fan_id:
        await nishon.answer("Fan biriktirilmagan. Bosh adminga ayting.")
        return
    kun = _bugun().strftime("%Y-%m-%d")
    soni = (await session.execute(select(func.count(KunlikTopshiriq.id)).where(
        KunlikTopshiriq.subject_id == fan_id, KunlikTopshiriq.sana == kun))).scalar() or 0
    oquvchi = len(await premium_oquvchilar(session, fan_id))
    chat = await get_setting(session, f"fokus_chat_{fan_id}")
    matn = ("📌 <b>KUNLIK TOPSHIRIQ</b>\n\n"
            f"Fan: <b>{_h(await _fan_nomi(session, fan_id))}</b>\n"
            f"Premium o'quvchilar: <b>{oquvchi}</b>\n"
            f"Bugun berilgan topshiriq: <b>{soni}</b>\n"
            + ("" if chat else "\n⚠️ Fokus guruh ulanmagan — bosh adminga ayting."))
    kb = _kb([_b("➕ Yangi topshiriq", "kt:yangi")],
             [_b("📊 Bugungi natijalar", "kt:nat:0"), _b("📅 Kecha", "kt:nat:1")],
             [_b("◀️ Mutaxassis paneli", "mp:bosh")])
    if tahrir:
        try:
            await nishon.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await nishon.answer(matn, reply_markup=kb)


# ─────────────────────────── yangi topshiriq ───────────────────────────

@router.callback_query(F.data == "kt:yangi")
async def cb_yangi(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = await _fan(session, user, state)
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.update_data(kt_fan=fan_id)
    await state.set_state(KT.matn)
    await callback.answer()
    await callback.message.answer(
        "📌 <b>Yangi topshiriq</b> · 1/3\n\n"
        "Bugungi <b>umumiy topshiriqni</b> yozing. Havola qo'yish mumkin.\n\n"
        "<i>Masalan: «Mexanika: 1–5-mavzu nazariyasini o'qing, botda shu "
        "mavzulardan test ishlang. Video: https://…»</i>\n\n"
        "Bot har bir o'quvchiga uning <b>zaif mavzusini</b> o'zi qo'shib beradi.",
        reply_markup=_kb([_b("❌ Bekor qilish", "kt:bosh")]))


@router.message(KT.matn, F.text)
async def q_matn(message: Message, state: FSMContext):
    matn = (message.html_text or message.text or "").strip()
    if len(matn) < 5:
        await message.answer("Topshiriq juda qisqa — batafsilroq yozing.")
        return
    await state.update_data(kt_matn=matn[:3000])
    await state.set_state(KT.maqsad)
    await message.answer(
        "📌 <b>Yangi topshiriq</b> · 2/3\n\n🎯 Bugun har bir o'quvchi <b>nechta test</b> ishlasin?",
        reply_markup=_kb([_b("50", "kt:m:50"), _b("100", "kt:m:100"),
                          _b("200", "kt:m:200"), _b("300", "kt:m:300")],
                         [_b("Belgilamaslik", "kt:m:0")],
                         [_b("❌ Bekor qilish", "kt:bosh")]))


@router.callback_query(KT.maqsad, F.data.startswith("kt:m:"))
async def q_maqsad(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.update_data(kt_maqsad=int(callback.data.split(":")[2]))
    await callback.answer()
    d = await state.get_data()
    fan_id = d["kt_fan"]
    oquvchilar = await premium_oquvchilar(session, fan_id)
    chat = await get_setting(session, f"fokus_chat_{fan_id}")
    namuna = ""
    if oquvchilar:
        u = oquvchilar[0]
        namuna = _xabar_matni(u, d["kt_matn"], await zaif_mavzu(session, u, fan_id),
                              d["kt_maqsad"], _bugun())
    await state.set_state(KT.tasdiq)
    await callback.message.answer(
        "📌 <b>Yangi topshiriq</b> · 3/3 — ko'rib chiqing\n\n"
        f"👥 Qabul qiluvchilar: <b>{len(oquvchilar)}</b> ta premium o'quvchi\n"
        f"💬 Guruh: {'ulangan ✅' if chat else '❌ ulanmagan'}\n\n"
        "<b>Bitta o'quvchiga boradigan xabar namunasi:</b>\n"
        "━━━━━━━━━━━━\n" + (namuna or "<i>premium o'quvchi topilmadi</i>"),
        reply_markup=_kb(
            [_b("✅ Fokus guruhga yuborish", "kt:yubor")] if (oquvchilar and chat) else None,
            [_b("✏️ Qayta yozish", "kt:yangi"), _b("❌ Bekor", "kt:bosh")]))


def _xabar_matni(u: User, umumiy: str, zaif: Optional[str], maqsad: int, kun: datetime) -> str:
    qator = [f"📌 <b>Kunlik topshiriq · {kun.strftime('%d.%m')}</b>",
             f"👤 {_mention(u)}", "", umumiy]
    if zaif:
        qator += ["", f"🎯 <b>Sizga alohida:</b> {_h(zaif)} — shu mavzuni qayta o'qib, "
                      "botda 20 ta test ishlang."]
    if maqsad:
        qator += [f"🧮 Bugungi maqsad: <b>{maqsad} ta test</b>"]
    qator += ["", "Bajarganingizdan keyin «✅ Bajardim» tugmasini bosing."]
    return "\n".join(qator)


@router.callback_query(KT.tasdiq, F.data == "kt:yubor")
async def q_yubor(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await state.get_data()
    fan_id = d.get("kt_fan")
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    chat = await get_setting(session, f"fokus_chat_{fan_id}")
    oquvchilar = await premium_oquvchilar(session, fan_id)
    if not chat or not oquvchilar:
        await callback.answer("Guruh yoki o'quvchi yo'q", show_alert=True)
        return
    kun = _bugun()
    t = KunlikTopshiriq(subject_id=fan_id, author_tg_id=user.tg_user_id,
                        matn=d["kt_matn"], sana=kun.strftime("%Y-%m-%d"),
                        maqsad_test=d.get("kt_maqsad") or 0)
    session.add(t)
    await session.flush()
    ijrolar = []
    for u in oquvchilar:
        zaif = await zaif_mavzu(session, u, fan_id)
        i = TopshiriqIjro(topshiriq_id=t.id, user_id=u.id, tg_user_id=u.tg_user_id,
                          shaxsiy=zaif, chat_id=int(chat))
        session.add(i)
        ijrolar.append((i, u, zaif))
    await session.commit()
    await state.clear()
    await callback.answer("Yuborilmoqda…")
    taxmin = int(len(ijrolar) * GURUH_PAUZA / 60) + 1
    await callback.message.answer(
        f"✅ Topshiriq saqlandi. Guruhga <b>{len(ijrolar)}</b> ta xabar yuborilmoqda "
        f"(~{taxmin} daqiqa — Telegram guruhga tez yozishni cheklaydi).",
        reply_markup=_kb([_b("📊 Natijalar", "kt:nat:0")], [_b("◀️ Orqaga", "kt:bosh")]))
    asyncio.create_task(_guruhga_tarqat(callback.bot, int(chat), t.id,
                                        [(i.id, u, z) for i, u, z in ijrolar],
                                        d["kt_matn"], t.maqsad_test, kun,
                                        callback.from_user.id))


async def _guruhga_tarqat(bot, chat: int, t_id: int, ijrolar, umumiy: str, maqsad: int,
                          kun: datetime, xabar_beruvchi: int) -> None:
    from bot.database import SessionLocal
    ok = xato = 0
    for ijro_id, u, zaif in ijrolar:
        try:
            m = await bot.send_message(
                chat, _xabar_matni(u, umumiy, zaif, maqsad, kun),
                reply_markup=_kb([_b("✅ Bajardim", f"kt:ok:{ijro_id}")]),
                disable_web_page_preview=True)
            async with SessionLocal() as s:
                i = await s.get(TopshiriqIjro, ijro_id)
                if i:
                    i.msg_id = m.message_id
                    await s.commit()
            ok += 1
        except Exception as e:
            xato += 1
            log.warning("Topshiriq xabari ketmadi (%s): %s", u.tg_user_id, e)
            # Flood bo'lsa kutib, davom etamiz
            sekund = getattr(e, "retry_after", None)
            if sekund:
                await asyncio.sleep(int(sekund) + 1)
        await asyncio.sleep(GURUH_PAUZA)
    try:
        await bot.send_message(xabar_beruvchi,
                               f"📌 Topshiriq guruhga chiqdi: {ok} ta"
                               + (f", {xato} tasida xato" if xato else "") + ".")
    except Exception:
        pass


# ─────────────────────────── guruhda «Bajardim» ───────────────────────────

@router.callback_query(F.data.startswith("kt:ok:"))
async def cb_bajardim(callback: CallbackQuery, session, user: User):
    try:
        ijro_id = int(callback.data.split(":")[2])
    except (IndexError, ValueError):
        await callback.answer()
        return
    i = await session.get(TopshiriqIjro, ijro_id)
    if i is None:
        await callback.answer("Topshiriq topilmadi", show_alert=True)
        return
    if int(i.tg_user_id) != int(callback.from_user.id):
        await callback.answer("Bu topshiriq sizga emas 🙂 O'zingiznikini toping.", show_alert=True)
        return
    t = await session.get(KunlikTopshiriq, i.topshiriq_id)
    u = await session.get(User, i.user_id)
    jami, togri = await bugungi_ish(session, u, t.subject_id, _bugun())
    if i.holat != "bajarildi":
        i.holat = "bajarildi"
        i.bajarildi_at = datetime.utcnow()
        await session.commit()
    foiz = f", {round(100 * togri / jami)}% to'g'ri" if jami else ""
    await callback.answer("Barakalla! Belgilandi ✅")
    try:
        await callback.message.edit_text(
            callback.message.html_text
            + f"\n\n✅ <b>Bajarildi</b> {_bugun().strftime('%H:%M')} · bugun {jami} ta test{foiz}",
            reply_markup=None, disable_web_page_preview=True)
    except Exception:
        pass


# ─────────────────────────── natijalar ───────────────────────────

@router.callback_query(F.data.startswith("kt:nat:"))
async def cb_natija(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = await _fan(session, user, state)
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    oldin = int(callback.data.split(":")[2])
    kun = _bugun() - timedelta(days=oldin)
    sana = kun.strftime("%Y-%m-%d")
    t = (await session.execute(select(KunlikTopshiriq).where(
        KunlikTopshiriq.subject_id == fan_id, KunlikTopshiriq.sana == sana)
        .order_by(KunlikTopshiriq.id.desc()))).scalars().first()
    await callback.answer()
    if t is None:
        await callback.message.answer(f"📊 {kun.strftime('%d.%m')} kuni topshiriq berilmagan.",
                                      reply_markup=_kb([_b("◀️ Orqaga", "kt:bosh")]))
        return
    ijrolar = (await session.execute(select(TopshiriqIjro).where(
        TopshiriqIjro.topshiriq_id == t.id))).scalars().all()
    qatorlar = []
    bajardi = maqsadga = 0
    for i in ijrolar:
        u = await session.get(User, i.user_id)
        if u is None:
            continue
        jami, togri = await bugungi_ish(session, u, fan_id, kun)
        if i.holat == "bajarildi":
            bajardi += 1
        if t.maqsad_test and jami >= t.maqsad_test:
            maqsadga += 1
        belgi = "✅" if i.holat == "bajarildi" else ("🟡" if jami else "⬜")
        foiz = f" · {round(100 * togri / jami)}%" if jami else ""
        qatorlar.append((jami, f"{belgi} {_ism(u)} — {jami} ta{foiz}"))
    qatorlar.sort(key=lambda x: -x[0])
    matn = (f"📊 <b>Natijalar · {kun.strftime('%d.%m')}</b> — {_h(await _fan_nomi(session, fan_id))}\n\n"
            f"✅ Bajardim bosgan: <b>{bajardi}/{len(ijrolar)}</b>"
            + (f"\n🎯 {t.maqsad_test} ta testga yetgan: <b>{maqsadga}</b>" if t.maqsad_test else "")
            + "\n\n" + "\n".join(q for _, q in qatorlar[:60])
            + "\n\n<i>✅ bajardi · 🟡 test ishlagan, belgilamagan · ⬜ hali boshlamagan</i>")
    await callback.message.answer(matn[:4000], reply_markup=_kb(
        [_b("📤 Umumiy natijani guruhga", f"kt:gn:{t.id}")],
        [_b("◀️ Orqaga", "kt:bosh")]))


@router.callback_query(F.data.startswith("kt:gn:"))
async def cb_guruhga_natija(callback: CallbackQuery, session, user: User):
    t = await session.get(KunlikTopshiriq, int(callback.data.split(":")[2]))
    if t is None or not await _huquqmi(session, user, t.subject_id):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    chat = await get_setting(session, f"fokus_chat_{t.subject_id}")
    ijrolar = (await session.execute(select(TopshiriqIjro).where(
        TopshiriqIjro.topshiriq_id == t.id))).scalars().all()
    kun = datetime.strptime(t.sana, "%Y-%m-%d")
    yaxshi, qatnashmadi = [], []
    for i in ijrolar:
        u = await session.get(User, i.user_id)
        jami, _ = await bugungi_ish(session, u, t.subject_id, kun)
        (yaxshi if (i.holat == "bajarildi" or jami) else qatnashmadi).append((jami, u))
    yaxshi.sort(key=lambda x: -x[0])
    matn = (f"📊 <b>{kun.strftime('%d.%m')} — kunlik topshiriq yakuni</b>\n\n"
            f"✅ Ishlaganlar: <b>{len(yaxshi)}</b> · ⬜ Hali boshlamaganlar: <b>{len(qatnashmadi)}</b>\n\n"
            + "\n".join(f"{n}. {_ism(u)} — {j} ta test" for n, (j, u) in enumerate(yaxshi[:10], 1))
            + ("\n\n" + ", ".join(_mention(u) for _, u in qatnashmadi[:30])
               + " — sizni kutyapmiz, bugun ham kech emas! 💪" if qatnashmadi else ""))
    await callback.answer()
    try:
        await callback.bot.send_message(int(chat), matn[:4000], disable_web_page_preview=True)
        await callback.message.answer("📤 Guruhga yuborildi.")
    except Exception as e:
        await callback.message.answer(f"❌ Guruhga yuborib bo'lmadi: {e}")
