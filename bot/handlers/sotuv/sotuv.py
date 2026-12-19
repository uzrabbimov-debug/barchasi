# -*- coding: utf-8 -*-
"""Sotuv daftari — fanni sotib olganlar ro'yxati.

Har fanning o'z sotuv admini bor. U ism, telefon va summani yuboradi,
bot ro'yxatga yozib boradi. Obuna bu yerda OCHILMAYDI (05.09.2026
qarori): ism va telefondan Telegram hisobini ishonchli topib
bo'lmaydi, obuna esa `tg_id` ga bog'lanadi. Ro'yxat yig'iladi,
obunani admin `/ber` bilan ochadi.

IKKI XIL KIRITISH. Admin telefonda ishlaydi, shuning uchun ikkalasi
ham qabul qilinadi:

    /sotuv Ali Valiyev +998901234567 200000     — bir qatorda
    /sotuv                                       — bot ketma-ket so'raydi

Bir qatorlik matnni `bot/services/sotuv/sotuv.py` ajratadi.

RO'YXAT CHEGARASI. Sotuv admini FAQAT o'z fanini ko'radi — bir-birining
mijozi va daromadi ko'rinmasin. Bosh admin hammasini va umumiy
summani ko'radi.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from html import escape as _h

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import func, select

from bot.database import Sotuv, Subject, User
from bot.services import rollar
from bot.services import sotuv as sotuv_xizmati
from bot.states import SotuvYozish

log = logging.getLogger(__name__)
router = Router()

# Ro'yxatda bir ekranda shuncha yozuv ko'rsatiladi.
ROYXAT_SONI = 15


def _huquq(user: User) -> bool:
    """Sotuv yozish huquqi — adminlarda."""
    return rollar.admin_mi(user)


async def _fan_nomi(session, fan_id) -> str:
    if not fan_id:
        return "fan tanlanmagan"
    nom = (await session.execute(
        select(Subject.name_uz_lat).where(Subject.id == int(fan_id)))).scalar()
    return nom or f"fan #{fan_id}"


def _yozish_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Sotuv qo'shish",
                              callback_data="sot:yangi")],
        [InlineKeyboardButton(text="📋 Ro'yxat", callback_data="sot:royxat")],
    ])


# ─────────────────────────── yozish ───────────────────────────

@router.message(Command("sotuv"))
async def cmd_sotuv(message: Message, command: CommandObject,
                    state: FSMContext, session, user: User):
    if not _huquq(user):
        return

    fan_id = rollar.sotuv_fani(user)
    if not fan_id:
        await message.answer(
            "Avval «🔄 Fan» dan qaysi fanni sotayotganingizni tanlang.")
        return

    xom = (command.args or "").strip()
    if not xom:
        nom = await _fan_nomi(session, fan_id)
        await message.answer(
            f"🧾 <b>Sotuv daftari</b> · {_h(nom)}\n\n"
            f"Bir qatorda yuboring:\n"
            f"<code>Ali Valiyev +998901234567 200000</code>\n\n"
            f"yoki tugmani bosing — ketma-ket so'rayman.",
            reply_markup=_yozish_kb())
        return

    natija = sotuv_xizmati.ajrat(xom)
    if natija.xato:
        await message.answer(
            f"❌ {natija.xato}.\n\n"
            f"Namuna: <code>Ali Valiyev +998901234567 200000</code>")
        return

    await _saqla(message, session, user, fan_id, natija.ism,
                 natija.telefon, natija.summa)


@router.callback_query(F.data == "sot:yangi")
async def cb_yangi(callback: CallbackQuery, state: FSMContext, user: User):
    if not _huquq(user):
        await callback.answer()
        return
    await state.set_state(SotuvYozish.ism)
    await callback.answer()
    await callback.message.answer(
        "👤 Sotib olgan odamning <b>ism-familiyasi</b>?\n"
        "<i>Bekor qilish uchun /bekor</i>")


@router.message(SotuvYozish.ism, F.text)
async def qadam_ism(message: Message, state: FSMContext):
    ism = " ".join((message.text or "").split())[:128]
    if len(ism) < 2:
        await message.answer("Ism juda qisqa — qaytadan yozing.")
        return
    await state.update_data(sot_ism=ism)
    await state.set_state(SotuvYozish.telefon)
    await message.answer("📞 <b>Telefon raqami</b>?\n"
                         "<i>Masalan: +998901234567</i>")


@router.message(SotuvYozish.telefon, F.text)
async def qadam_telefon(message: Message, state: FSMContext):
    telefon = sotuv_xizmati.telefonni_tozala(message.text or "")
    if len(telefon) != 13:
        await message.answer("Raqam to'liq emas. Namuna: "
                             "<code>+998901234567</code>")
        return
    await state.update_data(sot_telefon=telefon)
    await state.set_state(SotuvYozish.summa)
    await message.answer("💰 <b>Qancha to'ladi?</b>\n"
                         "<i>Masalan: 200000 yoki 200</i>")


@router.message(SotuvYozish.summa, F.text)
async def qadam_summa(message: Message, state: FSMContext, session,
                      user: User):
    natija = sotuv_xizmati.ajrat(
        f"x {(await state.get_data()).get('sot_telefon', '')} "
        f"{message.text or ''}")
    if natija.xato or not natija.summa:
        await message.answer("Summani tushunmadim. Masalan: "
                             "<code>200000</code>")
        return

    malumot = await state.get_data()
    await state.clear()
    await _saqla(message, session, user, rollar.sotuv_fani(user),
                 malumot.get("sot_ism", ""), malumot.get("sot_telefon", ""),
                 natija.summa)


async def _saqla(target, session, user: User, fan_id: int, ism: str,
                 telefon: str, summa: int) -> None:
    """Yozuvni bazaga qo'yadi va tasdiqni ko'rsatadi.

    Takror yozuv TO'XTATILMAYDI, faqat ogohlantiriladi: bir odam
    ikkinchi fanni ham sotib olishi yoki obunasini uzaytirishi
    mumkin — buni bot hal qila olmaydi, admin ko'rsin.
    """
    oldingi = (await session.execute(
        select(func.count()).select_from(Sotuv)
        .where(Sotuv.telefon == telefon,
               Sotuv.subject_id == fan_id))).scalar() or 0

    session.add(Sotuv(subject_id=fan_id, ism=ism, telefon=telefon,
                      summa=summa, yozgan_id=user.id))
    await session.commit()

    nom = await _fan_nomi(session, fan_id)
    satrlar = [
        "✅ <b>Yozildi</b>",
        "",
        f"👤 {_h(ism)}",
        f"📞 <code>{_h(telefon)}</code>",
        f"💰 {sotuv_xizmati.pul(summa)}",
        f"📚 {_h(nom)}",
    ]
    if oldingi:
        satrlar += ["", f"⚠️ Bu raqam shu fanda avval ham yozilgan "
                        f"({oldingi} marta)."]
    satrlar += ["", "<i>Obuna avtomatik ochilmaydi — "
                    "<code>/ber</code> bilan oching.</i>"]

    await target.answer("\n".join(satrlar), reply_markup=_yozish_kb())


# ─────────────────────────── ro'yxat ───────────────────────────

@router.message(Command("sotuvlar"))
async def cmd_royxat(message: Message, session, user: User):
    if not _huquq(user):
        return
    await _royxatni_korsat(message, session, user)


@router.callback_query(F.data == "sot:royxat")
async def cb_royxat(callback: CallbackQuery, session, user: User):
    if not _huquq(user):
        await callback.answer()
        return
    await callback.answer()
    await _royxatni_korsat(callback.message, session, user)


async def _royxatni_korsat(target, session, user: User) -> None:
    """Sotuv ro'yxati. Bosh admin hammasini, qolgani o'z fanini ko'radi."""
    hammasi = rollar.bosh_admin_mi(user)
    fan_id = rollar.sotuv_fani(user)

    sorov = select(Sotuv).order_by(Sotuv.created_at.desc())
    if not hammasi:
        if not fan_id:
            await target.answer("Avval «🔄 Fan» dan fanni tanlang.")
            return
        sorov = sorov.where(Sotuv.subject_id == fan_id)

    qatorlar = (await session.execute(sorov.limit(ROYXAT_SONI))).scalars().all()

    sarlavha = ("🧾 <b>Sotuv daftari</b> · barcha fanlar" if hammasi
                else f"🧾 <b>Sotuv daftari</b> · "
                     f"{_h(await _fan_nomi(session, fan_id))}")

    if not qatorlar:
        await target.answer(f"{sarlavha}\n\nHozircha yozuv yo'q.",
                            reply_markup=_yozish_kb())
        return

    fanlar = {f.id: f.name_uz_lat for f in
              (await session.execute(select(Subject))).scalars()}

    satrlar = [sarlavha, ""]
    for s in qatorlar:
        sana = s.created_at.strftime("%d.%m") if s.created_at else "—"
        qosimcha = f" · {_h(fanlar.get(s.subject_id, '—'))}" if hammasi else ""
        satrlar.append(
            f"{sana} · {_h(s.ism)} · <code>{_h(s.telefon)}</code> · "
            f"{sotuv_xizmati.pul(s.summa)}{qosimcha}")

    satrlar.append("")
    satrlar.append(await _jami_matni(session, user, hammasi, fan_id, fanlar))
    await target.answer("\n".join(satrlar), reply_markup=_yozish_kb())


async def _jami_matni(session, user: User, hammasi: bool, fan_id,
                      fanlar: dict) -> str:
    """Umumiy hisob: soni, summasi va oxirgi 30 kun.

    Oxirgi 30 kun alohida, chunki umumiy summa vaqt o'tgani sari
    faqat o'sadi va «bu oy qanday ketyapti» degan savolga javob
    bermaydi.
    """
    shart = [] if hammasi else [Sotuv.subject_id == fan_id]

    soni, summa = (await session.execute(
        select(func.count(), func.coalesce(func.sum(Sotuv.summa), 0))
        .select_from(Sotuv).where(*shart))).one()

    oy = datetime.utcnow() - timedelta(days=30)
    oy_soni, oy_summa = (await session.execute(
        select(func.count(), func.coalesce(func.sum(Sotuv.summa), 0))
        .select_from(Sotuv).where(*shart, Sotuv.created_at >= oy))).one()

    satrlar = [f"📊 Jami: <b>{soni}</b> ta · "
               f"<b>{sotuv_xizmati.pul(int(summa))}</b>",
               f"📅 Oxirgi 30 kun: {oy_soni} ta · "
               f"{sotuv_xizmati.pul(int(oy_summa))}"]

    if hammasi:
        # Bosh admin uchun fan kesimi — qaysi fan sotilyapti.
        kesim = (await session.execute(
            select(Sotuv.subject_id, func.count(), func.sum(Sotuv.summa))
            .group_by(Sotuv.subject_id))).all()
        if len(kesim) > 1:
            satrlar.append("")
            for sid, n, s in sorted(kesim, key=lambda r: -(r[2] or 0)):
                satrlar.append(f"   • {_h(fanlar.get(sid, '—'))}: {n} ta · "
                               f"{sotuv_xizmati.pul(int(s or 0))}")

    return "\n".join(satrlar)
