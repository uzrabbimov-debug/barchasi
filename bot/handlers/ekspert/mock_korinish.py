# -*- coding: utf-8 -*-
"""🎬 Mock ko'rinishi — mutaxassis uchun (spetsifikatsiya 28, 29-band).

NEGA KERAK. Mutaxassis savolga «javob turi» belgilaydi, lekin bu
o'quvchi ekranida nima ko'rinish berishini bilmaydi: «son + birlik»
deb qo'yilgan savolda telefonda formula klaviaturasi chiqadimi yoki
oddiy harflarmi? Bilmagani uchun format noto'g'ri qo'yiladi va xato
faqat imtihon kuni ma'lum bo'ladi.

Bu yerda ikki ish bor:

  · javob turini tanlab, QANDAY klaviatura chiqishini ko'rish;
  · mockni o'quvchi ko'zi bilan ochish — SINOV rejimida, ya'ni
    natija reytingga, T-ballga va urinish chegarasiga tushmaydi
    (`bot/services/mock/mock_store.py::SANALADI`).

Alohida modul: mutaxassis paneli allaqachon katta va test nazorati
bilan band. Bu yerdagi `mp:` prefiksi o'sha paneldagi bilan bir xil —
tugmalar bitta ekranga tushadi.
"""
from __future__ import annotations

from html import escape as _h

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, WebAppInfo)
from sqlalchemy import select

from bot.database import Subject, User
from bot.handlers.ekspert.mutaxassis_panel import (_fan_nomi, _huquqmi,
                                                   _joriy_fan)
from bot.services.mock import javob_turi as jt

router = Router()

ORQAGA = InlineKeyboardButton(text="◀️ Orqaga", callback_data="mp:mock")

# Namunalar `webapp/static/js/exam/klaviatura.js` dagi panellar bilan
# bir xil bo'lishi shart — `tests/mock/test_mutaxassis_preview.py`
# ikkalasini solishtiradi. Aks holda mutaxassis bir narsani ko'rib,
# o'quvchi boshqasini olardi.
NAMUNALAR = {
    jt.YOQ: "A  B  C  D",
    jt.RAQAM: "7 8 9\n4 5 6\n1 2 3\n0 , −",
    jt.MATEMATIKA: (
        "0-9   + − × ÷ =   ( ) [ ]\n"
        "x y a b π √ ² ³ ^ / %\n"
        "sin cos tg ctg log ln |x|\n"
        "a/b   x²   √( )"),
    jt.FIZIKA: (
        "0-9   + − × ÷ =   ( ) ^ / √\n"
        "v v₀ a t s x m F g ρ p E P I U R q λ ν f\n"
        "m km s min h m/s m/s² kg g N J W Pa Hz C V A Ω"),
    jt.GENETIKA: (
        "A a B b X Y\n"
        "AA Aa aa   XᴬXᵃ XᴬY XᵃY\n"
        "P G F₁ F₂\n"
        "× : % /   0-9"),
    jt.TARIX: "7 8 9\n4 5 6\n1 2 3\n0 , −\nI V X L C   yil   asr",
    jt.ONA_TILI: "o‘ g‘ sh ch ʼ   O‘ G‘ Sh Ch\n, . : ; ? ! — “ ” ‘ ’ -",
    jt.MATN: "Telefonning oddiy klaviaturasi",
}


async def mock_ekrani(nishon, session, user: User, state: FSMContext,
                      tahrir: bool = False) -> None:
    fan_id = await _joriy_fan(session, user, state)
    fan = (await session.execute(
        select(Subject).where(Subject.id == fan_id))).scalar_one_or_none()
    kod = fan.code if fan else None

    # Shu fanda haqiqatan uchraydigan turlar. Butun ro'yxat emas:
    # tarix mutaxassisiga genotip klaviaturasi keraksiz va ekranni
    # to'ldirib turadi.
    turlar = [t for t in jt.TURLAR if t not in jt.TANLOVLI
              and jt.klaviatura(kod, t) != jt.MATN] or [jt.SHORT_TEXT]

    matn = (
        "🎬 <b>Mock ko'rinishi</b>\n\n"
        f"Fan: <b>{_h(await _fan_nomi(session, fan_id))}</b>\n\n"
        "Javob turini tanlang — o'quvchi ekranida qaysi klaviatura "
        "ochilishini ko'rasiz."
    )
    qatorlar = [[InlineKeyboardButton(text=jt.TUR_NOMLARI.get(t, t),
                                      callback_data=f"mp:klav:{t}")]
                for t in turlar]
    qatorlar.append([InlineKeyboardButton(text="🔘 Variantli savol",
                                          callback_data=f"mp:klav:{jt.SINGLE_CHOICE}")])
    qatorlar.append([InlineKeyboardButton(
        text="👤 O'quvchi kabi MOCKni ko'rish", callback_data="mp:mockkor")])
    qatorlar.append([InlineKeyboardButton(text="◀️ Panelga",
                                          callback_data="mp:bosh")])

    kb = InlineKeyboardMarkup(inline_keyboard=qatorlar)
    if tahrir:
        try:
            await nishon.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await nishon.answer(matn, reply_markup=kb)


@router.callback_query(F.data == "mp:mock")
async def cb_mock(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await callback.answer()
    await mock_ekrani(callback.message, session, user, state, tahrir=True)


@router.callback_query(F.data.startswith("mp:klav:"))
async def cb_klaviatura(callback: CallbackQuery, state: FSMContext,
                        session, user: User):
    """Tanlangan javob turi uchun klaviatura namunasi."""
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    turi = callback.data.split(":", 2)[2]
    fan_id = await _joriy_fan(session, user, state)
    fan = (await session.execute(
        select(Subject).where(Subject.id == fan_id))).scalar_one_or_none()
    klav = jt.klaviatura(fan.code if fan else None, turi)

    izoh = ("<i>Bu turda o'quvchi variant kartasini bosadi — yozuv "
            "maydoni ochilmaydi.</i>" if klav == jt.YOQ else
            "<i>Telefonda shu tugmalar javob maydoni ostida chiqadi.</i>")

    await callback.answer()
    await callback.message.answer(
        f"⌨️ <b>{_h(jt.TUR_NOMLARI.get(turi, turi))}</b>\n"
        f"Klaviatura: <b>{_h(jt.KLAVIATURA_NOMLARI.get(klav, klav))}</b>\n\n"
        f"<code>{_h(NAMUNALAR.get(klav, '—'))}</code>\n\n{izoh}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))


@router.callback_query(F.data == "mp:mockkor")
async def cb_mock_oquvchi_kabi(callback: CallbackQuery, state: FSMContext,
                               session, user: User):
    """Mockni o'quvchi ko'zi bilan ochadi — sinov rejimida."""
    from bot.config import settings
    from bot.keyboards import miniapp_havolasi
    from bot.services import mock_store as store
    from bot.services.umumiy import preview as pv

    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    fan_id = await _joriy_fan(session, user, state)
    mocklar = await store.ochiq_mocklar(session, fan_id) if fan_id else []

    # Sinov rejimi SHU YERDA yoqiladi: Mini App ochilganda server
    # urinishni `is_preview=1` deb yozadi.
    await pv.yoq(session, user)
    await session.commit()
    await callback.answer()

    if not mocklar:
        await callback.message.answer(
            "🎬 Bu fanda e'lon qilingan mock yo'q.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[ORQAGA]]))
        return

    havola = miniapp_havolasi(user.tg_user_id)
    ochiladimi = (settings.WEBAPP_URL or "").startswith(
        ("https://", "http://localhost"))

    qatorlar = []
    for m in mocklar[:8]:
        if ochiladimi and m.code:
            ajratgich = "&" if "?" in havola else "?"
            qatorlar.append([InlineKeyboardButton(
                text=f"🎓 {m.name}",
                web_app=WebAppInfo(url=f"{havola}{ajratgich}code={m.code}"))])
        else:
            # Kodsiz mockni Mini App ochib bera olmaydi (u kod bilan
            # ochiladi) — sababini aytamiz, jim qolmaymiz.
            qatorlar.append([InlineKeyboardButton(
                text=f"🎓 {m.name} — kirish kodi yo'q",
                callback_data="mp:mock")])
    qatorlar.append([ORQAGA])

    await callback.message.answer(
        "👤 <b>O'quvchi rejimi yoqildi.</b>\n\n"
        "Mockni tanlang — u o'quvchi ko'radigan ko'rinishda ochiladi: "
        "taymer, navigator, klaviatura va rasm ham o'sha.\n\n"
        "<i>Natijangiz reytingga, T-ballga va urinish chegarasiga "
        "KIRMAYDI.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))
