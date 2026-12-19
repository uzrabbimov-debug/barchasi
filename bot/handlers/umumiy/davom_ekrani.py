# -*- coding: utf-8 -*-
"""«▶️ Davom etish» — botga qaytgan o'quvchi uchun bitta karta (PROMPT 6).

Qaysi qadam taklif qilinishi `bot/services/umumiy/davom.py` da hal
qilinadi (Mini App bosh sahifasi ham o'sha funksiyani chaqiradi). Bu
modul faqat KO'RINISH: qisqa sarlavha, 1–3 gap va tugmalar.

Tugallanmagan test sessiyasi `/start` da o'chib ketmasin. `/start`
qutqaruv vazifasini bajaradi va holatni tozalaydi — shu sabab u
tozalashdan OLDIN sessiya nusxasini `dvm_sessiya` kalitiga qo'yadi,
«▶️ Davom ettirish» esa uni qayta tiklaydi.
"""
from __future__ import annotations

from html import escape as _h
from typing import Optional

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from bot.database import User
from bot.services.umumiy import davom as davom_srv

router = Router()

# FSM nusxasi kaliti — `/start` qo'yadi, `dvm:sessiya` o'qiydi.
NUSXA_KALITI = "dvm_sessiya"


def sessiya_nusxasi(holat: Optional[str], data: Optional[dict]) -> Optional[dict]:
    """Tugallanmagan test bo'lsa — tiklash uchun kerakli `jrn_*` maydonlar."""
    topic_id, qoldi = davom_srv._sessiya_qoldigi(holat, data)
    if not topic_id or not qoldi:
        return None
    nusxa = {k: v for k, v in (data or {}).items() if k.startswith("jrn_")}
    # Eski karta xabarlari chatda o'chirilgan/uzoqda bo'lishi mumkin —
    # tiklanganda yangi karta yuboriladi.
    nusxa.update(jrn_msg_id=None, jrn_msg_turi=None, jrn_eski_kartalar=[])
    for kalit in ("question_sent_at",):
        if kalit in (data or {}):
            nusxa[kalit] = data[kalit]
    return nusxa


def karta(d: davom_srv.Davom, *, premium: bool = False, nazariya_bor: bool = False,
          bugun: Optional[int] = None, norma: Optional[int] = None,
          chegara: int = 80) -> tuple[str, InlineKeyboardMarkup]:
    """Davom kartasi matni va tugmalari — sof funksiya (testlanadi)."""
    mavzu = _h(d.mavzu or "")
    kunlik = d.fan_turi == "daily"
    satrlar: list[str] = []
    tugmalar: list[list[InlineKeyboardButton]] = []

    if d.turi == "sessiya":
        satrlar = ["▶️ <b>Testni davom ettiramiz</b>", "",
                   f"«{mavzu}»",
                   f"Yana {d.savol_qoldi} ta savol qoldi."]
        tugmalar.append([InlineKeyboardButton(
            text="▶️ Davom ettirish", callback_data="dvm:sessiya")])
    elif d.turi == "qayta":
        vaqt = d.json().get("vaqt") or "yaqinda"
        satrlar = ["▶️ <b>Davom etamiz</b>", "",
                   f"{vaqt.capitalize()} «{mavzu}» mavzusida to'xtagan edingiz."]
        if kunlik:
            if bugun is not None and norma:
                satrlar.append(f"Bugun: {bugun} / {norma} savol.")
        elif d.foiz is not None:
            satrlar.append(f"Natija: {d.foiz}%. Mavzuni yopish uchun {chegara}% kerak.")
        tugmalar.append([InlineKeyboardButton(
            text="▶️ Davom ettirish", callback_data=f"jrn:topic:{d.topic_id}")])
    elif d.turi == "takror":
        satrlar = ["🔁 <b>Takrorlash vaqti</b>", "",
                   f"«{mavzu}» — bir necha qisqa savol bilan mustahkamlab olamiz."]
        if d.takror_soni > 1:
            satrlar.append(f"Bugun jami {d.takror_soni} ta takrorlash bor.")
        tugmalar.append([InlineKeyboardButton(
            text="▶️ Takrorlashni boshlash", callback_data=f"jrn:takror:{d.topic_id}")])
    elif d.turi == "keyingi":
        satrlar = ["📚 <b>Keyingi mavzu</b>", "", f"«{mavzu}»"]
        if kunlik and bugun is not None and norma:
            satrlar.append(f"Bugun: {bugun} / {norma} savol.")
        tugmalar.append([InlineKeyboardButton(
            text="▶️ Boshlash", callback_data=f"jrn:topic:{d.topic_id}")])
    else:
        satrlar = ["📚 <b>Bugun nimadan boshlaymiz?</b>", "",
                   "Mavzular ro'yxatidan tanlang."]
        tugmalar.append([InlineKeyboardButton(
            text="📚 Mavzular", callback_data="jrn:topics")])

    # Nazariya — faqat haqiqatan bor bo'lsa va ochiq bo'lsa. Qulflangan
    # tugma bu yerda ko'rsatilmaydi: davom kartasi sotuv joyi emas.
    if d.topic_id and nazariya_bor and premium and d.turi != "sessiya":
        tugmalar.append([InlineKeyboardButton(
            text="📖 Nazariya", callback_data=f"jrn:nazariya:{d.topic_id}")])
    if d.turi != "bosh":
        tugmalar.append([InlineKeyboardButton(
            text="📚 Mavzular", callback_data="jrn:topics")])
    return "\n".join(satrlar), InlineKeyboardMarkup(inline_keyboard=tugmalar)


async def kartani_yubor(message: Message, state: FSMContext, session, user: User,
                        *, fsm_holat: Optional[str] = None,
                        fsm_data: Optional[dict] = None) -> davom_srv.Davom:
    """Karta yuboradi va tanlangan `Davom` ni qaytaradi."""
    from bot.config import settings
    from bot.services.oquv.test_engine import is_premium

    if fsm_holat is None and fsm_data is None:
        fsm_holat = await state.get_state()
        fsm_data = await state.get_data()
        # `/start` saqlagan nusxa — holat tozalangan bo'lsa ham sessiya bor.
        if fsm_holat != davom_srv.SESSIYA_HOLATI and (fsm_data or {}).get(NUSXA_KALITI):
            fsm_holat, fsm_data = davom_srv.SESSIYA_HOLATI, fsm_data[NUSXA_KALITI]

    d = await davom_srv.aniqla(session, user, fsm_holat=fsm_holat, fsm_data=fsm_data)
    premium = is_premium(user, d.fan_id)

    nazariya_bor = False
    if d.topic_id and premium:
        try:
            from bot.services.kontent import nazariya_pdf

            nazariya_bor = bool(await nazariya_pdf.mavzu_qismlari(session, d.topic_id))
        except Exception:
            nazariya_bor = False

    bugun = norma = None
    if d.fan_turi == "daily":
        from bot.services.oquv.kunlik_norma import KUNLIK_NORMA

        hisob = await davom_srv.bugungi_hisob(session, user, d.fan_id)
        bugun, norma = hisob["javob"], KUNLIK_NORMA

    matn, kb = karta(d, premium=premium, nazariya_bor=nazariya_bor, bugun=bugun,
                     norma=norma, chegara=settings.TOPIC_PASS_THRESHOLD)
    await message.answer(matn, reply_markup=kb)
    return d


@router.message(F.text == "▶️ Davom etish")
async def davom_tugmasi(message: Message, state: FSMContext, session, user: User):
    # Test ichida bosilsa — kartasiz, joriy savolni qayta yuboramiz.
    if await state.get_state() == davom_srv.SESSIYA_HOLATI:
        data = await state.get_data()
        if davom_srv._sessiya_qoldigi(davom_srv.SESSIYA_HOLATI, data)[0]:
            await _sessiyani_davom(message, state, session, user)
            return
    await kartani_yubor(message, state, session, user)


@router.callback_query(F.data == "dvm:karta")
async def cb_karta(callback: CallbackQuery, state: FSMContext, session, user: User):
    await callback.answer()
    await kartani_yubor(callback.message, state, session, user)


@router.callback_query(F.data == "dvm:sessiya")
async def cb_sessiya(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Saqlangan sessiyani tiklab, joriy savolni qayta yuboradi."""
    from bot.states import JourneyFlow

    holat = await state.get_state()
    data = await state.get_data()
    if holat != davom_srv.SESSIYA_HOLATI:
        nusxa = data.get(NUSXA_KALITI)
        if not nusxa or not davom_srv._sessiya_qoldigi(davom_srv.SESSIYA_HOLATI, nusxa)[0]:
            await callback.answer("Bu test yakunlangan — yangisini boshlaymiz", show_alert=True)
            await kartani_yubor(callback.message, state, session, user)
            return
        await state.set_state(JourneyFlow.in_test)
        await state.set_data(nusxa)
    await callback.answer()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await _sessiyani_davom(callback.message, state, session, user)


async def _sessiyani_davom(message: Message, state: FSMContext, session, user: User):
    """Joriy savol — javob berilgan bo'lsa keyingisi."""
    from bot.handlers.oquv import journey

    data = await state.get_data()
    idx = int(data.get("jrn_index") or 0)
    ids = data.get("jrn_test_ids") or []
    joriy = data.get("jrn_current_test_id")
    berilgan = set(data.get("jrn_javob_berilgan") or [])
    # Javob berilgan, lekin «Keyingi savol» bosilmagan — keyingisiga o'tamiz.
    if joriy and joriy in berilgan and idx < len(ids) and ids[idx] == joriy:
        await state.update_data(jrn_index=idx + 1)
    await journey._send_question(message, state, session, user)
