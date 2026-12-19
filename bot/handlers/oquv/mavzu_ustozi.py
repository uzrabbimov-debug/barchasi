# -*- coding: utf-8 -*-
"""Mavzu ustozi — o'quvchi bilan MAVZU ichida qoladigan suhbat.

MUAMMO. Botda ikkita AI bor edi va ikkalasi ham o'quv oqimidan
uzilgan:

    `ustoz.py`      — erkin savolga bir martalik javob. Suhbat yo'q:
                      «tushunmadim» desa, nimani tushunmaganini
                      so'raydi va oldingi gapni eslamaydi.
    `ai_handlers`   — tarixni eslaydigan suhbat, lekin mavzuga
                      bog'lanmagan. O'quvchi natural sonlar ustida
                      ishlab turib trigonometriyaga o'tib ketardi.

Bu modul uchinchisi: o'quvchi AYNAN ishlayotgan mavzu bo'yicha,
kursning o'z qo'llanmasiga tayanib, pedagog kabi suhbatlashadi.

QARORLAR (04.09.2026 so'rovnomasi):
  • kirish — mavzu ekranidagi tugma va xato javobdan keyingi taklif;
  • uslub — avval tushuntiradi, keyin bitta tekshiruv savoli beradi;
  • mavzudan chiqsa — yumshoq qaytaradi, boshqa mavzuni ochmaydi;
  • kirish huquqi — kurs a'zolari, bitta suhbatda 20 xabar;
  • xotira — faqat suhbat davomida; tugagach unutiladi;
  • kimligi — so'ralsa sun'iy intellekt ekanini yashirmaydi.

Suhbatdan chiqish uch yo'l bilan: tugma, 20-xabar chegarasi va
`/bekor` (uni `QutqaruvMiddleware` barcha oqimda ta'minlaydi).
"""
from __future__ import annotations

import logging
from html import escape as _h

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from bot.database import User
from bot.services import ai as ai_service
from bot.services import latex_render, ui, ustoz_konteksti
from bot.services.oquv.test_engine import is_premium
from bot.states import MavzuUstozi

log = logging.getLogger(__name__)
router = Router()

# Bitta suhbatda o'quvchi shuncha xabar yozadi. Chegara narx uchun
# emas, PEDAGOGIKA uchun ham: yigirma xabardan keyin o'quvchi
# o'qishni emas, suhbatni davom ettirayotgan bo'ladi — uni testga
# qaytarish foydaliroq.
XABAR_CHEGARA = 20

# Chegaraga shuncha qolganda ogohlantiriladi.
OGOH_QOLDI = 3

# Modelga yuboriladigan tarix uzunligi (savol+javob juftlari).
TARIX_CHEGARA = 20


def tugma(topic_id: int, matn: str = "💬 Ustoz bilan suhbat"
          ) -> InlineKeyboardButton:
    """Suhbatni ochadigan tugma — chaqiruvchi ekranga qo'yiladi."""
    return InlineKeyboardButton(text=matn,
                                callback_data=f"ust:boshla:{topic_id}")


def _suhbat_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Testga qaytish",
                              callback_data="ust:yakun:test")],
    ])


def _yakun_kb(topic_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Testni boshlash",
                              callback_data=f"jrn:start:{topic_id}")],
        [InlineKeyboardButton(text="📚 Mavzuga qaytish",
                              callback_data=f"jrn:topic:{topic_id}")],
    ])


async def _tahrir(joy, zaxira, matn: str, kb=None) -> None:
    """«O'ylayapman…» xabarini javob bilan almashtiradi.

    Tahrir ishlamasa (xabar o'chirilgan, juda eski) yangisini
    yuboradi — o'quvchi javobsiz qolmasin.
    """
    try:
        await joy.edit_text(matn, reply_markup=kb)
    except Exception:
        await zaxira.answer(matn, reply_markup=kb)


# ─────────────────────────── boshlash ───────────────────────────

@router.callback_query(F.data.startswith("ust:boshla:"))
async def suhbatni_boshla(callback: CallbackQuery, state: FSMContext,
                          session, user: User):
    topic_id = int(callback.data.split(":")[2])

    if not is_premium(user):
        await callback.answer()
        await callback.message.answer(
            ui.premium_taklifi("Ustoz bilan suhbat")
            + await ui.boshqa_fan_ogohi(session, user),
            reply_markup=ui.premium_tugmalari())
        return

    if not ai_service.is_available():
        await callback.answer("Ustoz hozir band — birozdan keyin urining",
                              show_alert=True)
        return

    await callback.answer()
    kutish = await callback.message.answer(
        "📖 <i>Mavzuni ko'zdan kechiryapman…</i>")

    kontekst = await ustoz_konteksti.kontekst_yig(session, user, topic_id)
    if not kontekst.mavzu:
        await _tahrir(kutish, callback.message, "Mavzu topilmadi.")
        return

    await state.set_state(MavzuUstozi.suhbat)
    await state.update_data(ust_topic=topic_id,
                            ust_kontekst=kontekst.matn(),
                            ust_fan=kontekst.fan or "",
                            ust_tarix=[],
                            ust_soni=0)

    nom = _h(latex_render.to_unicode_inline(kontekst.mavzu))
    satrlar = [f"👨‍🏫 <b>{nom}</b> bo'yicha suhbatlashamiz.", ""]
    if kontekst.xatolar:
        # Suhbat bo'shliqdan boshlansin: o'quvchi «nimadan
        # boshlashni» o'ylab o'tirmasin.
        satrlar += ["Shu mavzuda bir nechta savolda qiynalgansiz — "
                    "xohlasangiz o'shandan boshlaymiz.", ""]
    satrlar += ["Nimani tushunmadingiz? Bemalol yozing 👇", "",
                f"<i>Suhbat: {XABAR_CHEGARA} ta savol. "
                f"Chiqish uchun /bekor</i>"]

    await _tahrir(kutish, callback.message, chr(10).join(satrlar),
                  _suhbat_kb())


# ─────────────────────────── suhbat ───────────────────────────

@router.message(MavzuUstozi.suhbat, F.text)
async def suhbat(message: Message, state: FSMContext, session, user: User):
    savol = (message.text or "").strip()
    if not savol:
        return

    malumot = await state.get_data()
    topic_id = malumot.get("ust_topic", 0)
    soni = malumot.get("ust_soni", 0) + 1

    if soni > XABAR_CHEGARA:
        await _yakunla(message, state, topic_id, chegara=True)
        return

    kutish = await message.answer("👨‍🏫 <i>O'ylayapman…</i>")

    # Fan va mavzu JURNAL uchun uzatiladi (8-band): nosozlik qaysi
    # fanda va qaysi mavzuda sodir bo'lganini bilmasak, uni
    # takrorlab ko'rish ham mumkin emas.
    natija = await ai_service.mavzu_ustozi(
        malumot.get("ust_kontekst", ""),
        malumot.get("ust_tarix", []),
        savol,
        fan=malumot.get("ust_fan", ""),
        mavzu=topic_id)

    if not natija or not (natija.get("text") or "").strip():
        # Modelga ulanmadik. Suhbatni yopmaymiz va hisobni
        # oshirmaymiz — o'quvchi bizning nosozligimiz uchun
        # chegarasidan yo'qotmasin.
        await _tahrir(kutish, message,
                      "Hozir javob bera olmadim 🤕 Savolni boshqacha yozib "
                      "ko'ring yoki birozdan keyin urinib ko'ring.",
                      _suhbat_kb())
        return

    javob = natija["text"].strip()
    tarix = list(malumot.get("ust_tarix", []))
    tarix.append({"role": "user", "content": savol})
    tarix.append({"role": "assistant", "content": javob})
    await state.update_data(ust_tarix=tarix[-TARIX_CHEGARA:], ust_soni=soni)

    qoldi = XABAR_CHEGARA - soni
    izoh = ""
    if 0 < qoldi <= OGOH_QOLDI:
        # Chegara kutilmaganda urmasin — oldindan aytamiz.
        izoh = (chr(10) * 2
                + f"<i>Suhbatda yana {qoldi} ta savol qoldi.</i>")

    await _javobni_yubor(message, kutish, javob, izoh,
                         None if qoldi <= 0 else _suhbat_kb())

    if qoldi <= 0:
        await _yakunla(message, state, topic_id, chegara=True)


async def _javobni_yubor(message, kutish, javob: str, izoh: str, kb) -> None:
    """Ustoz javobi — formulasi bo'lsa RASM, bo'lmasa matn.

    NEGA RASM (05.09.2026 talabi). Telegram matnida $x^2$ ham,
    kasr ham, ildiz ham buziladi: o'quvchi yechim qadamini emas,
    belgilar aralashmasini ko'radi. Shu sabab formulali javob
    `render_test_card_png` bilan chiziladi — offline (Pillow),
    tashqi xizmatga bog'liq emas va matn kitobdagidek ko'rinadi.

    Faqat SHU suhbatda. Boshqa ekranlarda javob matn bo'lib qoladi:
    u yerda formula kam va rasm ortiqcha kechikish bo'lardi.

    Rasm chizilmasa matnga qaytamiz — o'quvchi javobsiz qolmasin.
    """
    sarlavha = "👨‍🏫 <b>Ustoz</b>"

    if latex_render.has_complex_math(javob):
        png = await latex_render.render_test_card_png_async(javob)
        if png:
            from aiogram.types import BufferedInputFile

            try:
                await kutish.delete()
            except Exception:
                pass
            await message.answer_photo(
                BufferedInputFile(png, filename="ustoz.png"),
                caption=sarlavha + izoh,
                reply_markup=kb)
            return

    await latex_render.send_ai_text(
        message, javob, prefix=sarlavha + chr(10) * 2, suffix=izoh,
        reply_markup=kb, edit_placeholder=kutish)


# ─────────────────────────── yakunlash ───────────────────────────

async def _yakunla(target, state: FSMContext, topic_id: int,
                   chegara: bool = False) -> None:
    """Suhbatni yopadi va o'quvchini o'quv oqimiga qaytaradi."""
    await state.clear()
    matn = ("👨‍🏫 Bugun yaxshi ishladik. Endi bilganingizni testda "
            "sinab ko'ramizmi?"
            if chegara else
            "👨‍🏫 Suhbat yakunlandi. Omad!")
    await target.answer(matn, reply_markup=_yakun_kb(topic_id))


@router.callback_query(F.data.startswith("ust:yakun:"))
async def yakunla_tugma(callback: CallbackQuery, state: FSMContext):
    malumot = await state.get_data()
    topic_id = malumot.get("ust_topic", 0)

    await state.clear()
    await callback.answer()
    await _yakunla(callback.message, state, topic_id, chegara=True)
