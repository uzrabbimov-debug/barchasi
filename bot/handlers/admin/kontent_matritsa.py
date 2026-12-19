# -*- coding: utf-8 -*-
"""📋 Kontent to'liqligi — admin ekrani (17- va 42-bandlar).

Buyruq:

    /kontent            o'z fani (yoki hamma fan) bo'yicha yig'indi
    /kontent 4          aynan shu fan (faqat ruxsat bo'lsa)

NEGA. Admin bugungacha «qaysi mavzuda nima yo'q» degan savolga javob
ola olmasdi: kontent bo'shliqlari faqat O'QUVCHI devorga urilganda
ma'lum bo'lardi — foydalanuvchi xabari orqali, ya'ni eng qimmat yo'l
bilan.

FAN CHEKLOVI (36-band). Mutaxassis va video admin faqat o'ziga
biriktirilgan fanni ko'radi (`rollar.fan_cheklovi`). Callbackdagi
fan raqami — faqat SO'ROV: har bosishda rol qaytadan tekshiriladi.

HISOB BU YERDA EMAS. Sanoq `services/kontent/toliqlik.py` da; bu
modul faqat ekran. Shu sabab matritsani test qilish uchun aiogram
kerak emas.
"""
from __future__ import annotations

import logging
from html import escape as h

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)

from bot.database import User
from bot.services import rollar
from bot.services.kontent import toliqlik as T

log = logging.getLogger(__name__)
router = Router()

# Bitta ekranda shuncha mavzu. Tarixda 390 mavzu bor — hammasi bitta
# xabarga sig'maydi (Telegram chegarasi 4096 belgi).
SAHIFA = 12


def _koradimi(user: User) -> bool:
    """Kontent holatini ko'rish huquqi: mutaxassis, admin, bosh admin."""
    return rollar.mutaxassis_mi(user)


async def _ruxsatli_fanlar(session, user: User) -> list[tuple[int, str]]:
    """Shu xodim ko'ra oladigan fanlar.

    `fan_cheklovi` qaytarsa — FAQAT o'sha fan. Admin uchun cheklov
    yo'q va hamma aktiv fan ko'rinadi.
    """
    hammasi = await T.faol_fanlar(session)
    cheklov = rollar.fan_cheklovi(user)
    if cheklov:
        return [(sid, nom) for sid, nom in hammasi if sid == cheklov]
    return hammasi


def _fanlar_kb(fanlar: list[tuple[int, str]]) -> InlineKeyboardMarkup:
    qatorlar = [[InlineKeyboardButton(text=f"📋 {nom}",
                                     callback_data=f"kt:fan:{sid}:0")]
                for sid, nom in fanlar]
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


def _yigindi_matni(f: T.FanToliqligi) -> str:
    """42-band: dashboard raqamlari."""
    return "\n".join([
        f"📋 <b>{h(f.fan)} — KONTENT HOLATI</b>",
        "",
        f"Mavzular          : <b>{f.jami}</b>",
        # Yetib bo'lmaydigan mavzu qamrovga kirmaydi, lekin
        # yashirilmaydi ham: bu tozalanishi kerak bo'lgan qoldiq
        # (matematikada 116, `math_sert` da 48 ta shunday qator bor).
        *([f"⚪️ Yetib bo'lmaydi : <b>{f.korinmas}</b> "
           f"<i>(section_no=0 — ro'yxatda chiqmaydi)</i>"]
          if f.korinmas else []),
        f"🟢 To'liq          : <b>{f.toliq}</b>",
        f"🟡 Video yo'q      : <b>{f.video_yoq}</b>",
        f"🟡 Nazariya yo'q   : <b>{f.nazariya_yoq}</b>",
        f"🔴 Test yo'q       : <b>{f.test_yoq}</b>",
        f"🟠 Test kam (&lt;{T.TEST_YETARLI}) : <b>{f.test_kam}</b>",
        f"❓ Q&amp;A konteksti yo'q : <b>{f.qna_yoq}</b>",
        f"🔍 Tekshirilmagan  : <b>{f.tekshirilmagan}</b>",
        "",
        f"Jami nashrdagi savol: <b>{f.savollar}</b>",
        "",
        "<i>Kontent yetishmasligi — dastur nuqsoni EMAS. "
        "Bu ro'yxat nimani tayyorlash kerakligini ko'rsatadi.</i>",
    ])


def _mavzular_matni(f: T.FanToliqligi, sahifa: int) -> str:
    """Mavzular ro'yxati — eng og'ir nuqsonlilari birinchi.

    Tartib ATAYLAB holat bo'yicha: to'liq mavzular ro'yxat oxirida
    qoladi, chunki ular ustida ishlash kerak emas.
    """
    tartib = {T.BOSH: 0, T.TEST_YOQ: 1, T.TEST_KAM: 2,
              T.NAZARIYA_YOQ: 3, T.VIDEO_YOQ: 4, T.TOLIQ: 5}
    # `korinadiganlar`, `mavzular` EMAS: sarlavhadagi maxraj
    # (`f.jami`) ham shu ro'yxat bo'yicha. Ikkisi har xil bo'lsa,
    # varaqlash «85–96 / 97» dan oshib ketadi va oxirgi sahifalar
    # o'quvchi hech qachon ko'rmaydigan mavzular bilan to'ladi.
    mavzular = sorted(f.korinadiganlar,
                      key=lambda m: (tartib.get(m.holat, 9), m.topic_id))
    boshi = sahifa * SAHIFA
    bolak = mavzular[boshi:boshi + SAHIFA]
    if not bolak:
        return f"📋 <b>{h(f.fan)}</b>\n\nBu sahifada mavzu yo'q."

    satrlar = [f"📋 <b>{h(f.fan)} — MAVZULAR</b>",
               f"<i>{boshi + 1}–{boshi + len(bolak)} / {f.jami}</i>", ""]
    for m in bolak:
        satrlar.append(f"{m.holat} <b>{h(m.nom[:44])}</b>")
        satrlar.append(
            f"   nazariya {'✅' if m.nazariya else '❌'} · "
            f"video {'✅' if m.video else '❌'} · "
            f"test {m.testlar} · "
            f"Q&amp;A {'✅' if m.qna else '❌'} · "
            f"tekshirilgan {m.tekshirilgan}")
    return "\n".join(satrlar)


def _mavzular_kb(f: T.FanToliqligi, sahifa: int) -> InlineKeyboardMarkup:
    oxirgi = max(0, (f.jami - 1) // SAHIFA)
    navigatsiya = []
    if sahifa > 0:
        navigatsiya.append(InlineKeyboardButton(
            text="⬅️", callback_data=f"kt:mavzu:{f.subject_id}:{sahifa - 1}"))
    if sahifa < oxirgi:
        navigatsiya.append(InlineKeyboardButton(
            text="➡️", callback_data=f"kt:mavzu:{f.subject_id}:{sahifa + 1}"))
    qatorlar = []
    if navigatsiya:
        qatorlar.append(navigatsiya)
    qatorlar.append([InlineKeyboardButton(
        text="📊 Yig'indi", callback_data=f"kt:fan:{f.subject_id}:0")])
    qatorlar.append([InlineKeyboardButton(text="📚 Fanlar",
                                          callback_data="kt:fanlar")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


def _yigindi_kb(subject_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Mavzular ro'yxati",
                              callback_data=f"kt:mavzu:{subject_id}:0")],
        [InlineKeyboardButton(text="📚 Fanlar", callback_data="kt:fanlar")],
    ])


async def _fanni_tekshir(session, user: User, subject_id: int) -> bool:
    """Callbackdagi fan raqami — faqat so'rov, har bosishda tekshiriladi."""
    ruxsatli = {sid for sid, _ in await _ruxsatli_fanlar(session, user)}
    return subject_id in ruxsatli


# ─────────────────────────── buyruq ───────────────────────────

@router.message(Command("kontent"))
async def cmd_kontent(message: Message, command: CommandObject,
                      session, user: User):
    if not _koradimi(user):
        return

    fanlar = await _ruxsatli_fanlar(session, user)
    if not fanlar:
        await message.answer("Sizga biriktirilgan aktiv fan yo'q.")
        return

    arg = (command.args or "").strip()
    if arg.isdigit():
        sid = int(arg)
        if not await _fanni_tekshir(session, user, sid):
            await message.answer("Bu fan sizga biriktirilmagan.")
            return
        f = await T.fan_matritsasi(session, sid)
        await message.answer(_yigindi_matni(f), reply_markup=_yigindi_kb(sid))
        return

    if len(fanlar) == 1:
        sid = fanlar[0][0]
        f = await T.fan_matritsasi(session, sid)
        await message.answer(_yigindi_matni(f), reply_markup=_yigindi_kb(sid))
        return

    await message.answer("📋 <b>KONTENT HOLATI</b>\n\nQaysi fan?",
                         reply_markup=_fanlar_kb(fanlar))


# ─────────────────────────── ekranlar ───────────────────────────

@router.callback_query(F.data == "kt:fanlar")
async def cb_fanlar(callback: CallbackQuery, session, user: User):
    if not _koradimi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    fanlar = await _ruxsatli_fanlar(session, user)
    await callback.answer()
    await callback.message.answer("📋 <b>KONTENT HOLATI</b>\n\nQaysi fan?",
                                  reply_markup=_fanlar_kb(fanlar))


@router.callback_query(F.data.startswith("kt:fan:"))
async def cb_fan(callback: CallbackQuery, session, user: User):
    if not _koradimi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    sid = int(callback.data.split(":")[2])
    if not await _fanni_tekshir(session, user, sid):
        await callback.answer("Bu fan sizga biriktirilmagan", show_alert=True)
        return
    f = await T.fan_matritsasi(session, sid)
    await callback.answer()
    await callback.message.answer(_yigindi_matni(f),
                                  reply_markup=_yigindi_kb(sid))


@router.callback_query(F.data.startswith("kt:mavzu:"))
async def cb_mavzular(callback: CallbackQuery, session, user: User):
    if not _koradimi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    _, _, xom_sid, xom_sahifa = callback.data.split(":")
    sid = int(xom_sid)
    if not await _fanni_tekshir(session, user, sid):
        await callback.answer("Bu fan sizga biriktirilmagan", show_alert=True)
        return
    sahifa = max(0, int(xom_sahifa))
    f = await T.fan_matritsasi(session, sid)
    await callback.answer()
    await callback.message.answer(_mavzular_matni(f, sahifa),
                                  reply_markup=_mavzular_kb(f, sahifa))
