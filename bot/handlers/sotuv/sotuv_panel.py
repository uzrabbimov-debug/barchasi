# -*- coding: utf-8 -*-
"""💰 Sotuv admini paneli — faqat TUGMALAR bilan.

NEGA YANGI FAYL. Yonidagi `sotuv.py` — eski sotuv daftari: bir
qatorlik `/sotuv Ali +998... 200000` va oddiy ro'yxat. U o'chirilmadi
va ishlashda davom etadi. Bu yerda esa buyurtmadagi to'liq oqim:
ism → familiya → telefon → fan → tarif → REAL summa → to'lov usuli
→ izoh → TASDIQLASH, va tasdiqdan keyin bir tranzaksiyada mijoz,
sotuv va fan obunasi yoziladi.

SLASH YO'Q. Sotuv admini telefonda ishlaydi va buyruq yodlashi
shart emas: panelga rejim tanlash ekranidan yoki `👑 Admin`
tugmasidan kiriladi, keyin hamma narsa inline tugmalarda.

FAN CHEGARASI QAT'IY. Har ekranda ko'rsatiladigan ro'yxat
`huquq.fanlari("can_manage_sales", rol="sales_admin")` bilan
suziladi. Matematika sotuvchisi fizika sotuvini ko'rmaydi va
fizika obunasini bera olmaydi — tugma ham chiqmaydi, callback
ham qabul qilinmaydi (tugmani yashirish yetarli emas: eski
xabardagi tugma keyin ham bosiladi).
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from html import escape as _h
from typing import Optional

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import func, select

from bot.database import Subject, User
from bot.models_sotuv import (SALES_ADMIN, TOLOV_NOMLARI, TOLOV_USULLARI,
                              Customer, Sale)
from bot.services.sotuv import huquq as H
from bot.services.sotuv import obuna as O
from bot.states import MijozQidiruv, ObunaBerish, YangiSotuv

log = logging.getLogger(__name__)
router = Router()

ORQAGA = InlineKeyboardButton(text="◀️ Orqaga", callback_data="sa:bosh")
BOSH = InlineKeyboardButton(text="🏠 Admin bosh sahifa", callback_data="sa:bosh")

# Ro'yxatlarda bir ekranda shuncha yozuv.
ROYXAT = 10


# ─────────────────────────── yordamchi ───────────────────────────

async def _sotuv_fanlari(session, user: User) -> Optional[set[int]]:
    """Shu odam sotuv qila oladigan fanlar. `None` — chegara yo'q."""
    h = await H.yukla(session, user)
    return h.fanlari("can_manage_sales", rol=SALES_ADMIN) if not h.bosh_admin else None


async def _huquqmi(session, user: User, subject_id: Optional[int] = None) -> bool:
    h = await H.yukla(session, user)
    return h.qila_oladimi("can_manage_sales", subject_id)


async def _fan_nomi(session, fan_id: Optional[int]) -> str:
    if not fan_id:
        return "fan tanlanmagan"
    s = (await session.execute(
        select(Subject).where(Subject.id == int(fan_id)))).scalar_one_or_none()
    return f"{s.icon} {s.name_uz_lat}" if s else f"fan #{fan_id}"


async def _joriy_fan(session, user: User, state: FSMContext) -> Optional[int]:
    """Panel qaysi fan bo'yicha ishlayapti.

    Tartib: oqimda tanlangani → biriktirilgan yagona fan → odamning
    joriy fani (agar u ruxsat etilganlar ichida bo'lsa).
    """
    data = await state.get_data()
    tanlangan = data.get("sa_fan")
    ruxsat = await _sotuv_fanlari(session, user)

    if tanlangan and (ruxsat is None or int(tanlangan) in ruxsat):
        return int(tanlangan)
    if ruxsat is not None and len(ruxsat) == 1:
        return next(iter(ruxsat))
    joriy = getattr(user, "current_subject_id", None)
    if joriy and (ruxsat is None or int(joriy) in ruxsat):
        return int(joriy)
    if ruxsat:
        return sorted(ruxsat)[0]
    return None


def _kb(*qatorlar) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[list(q) for q in qatorlar if q])


# ─────────────────────────── bosh ekran ───────────────────────────

async def sotuv_paneli(nishon, session, user: User, state: FSMContext,
                       tahrir: bool = False) -> None:
    """💰 Sotuv paneli. `nishon` — Message yoki CallbackQuery.message."""
    fan_id = await _joriy_fan(session, user, state)
    ruxsat = await _sotuv_fanlari(session, user)
    kop_fan = ruxsat is None or len(ruxsat) > 1

    matn = (
        "💰 <b>UZZEHN · SOTUV</b>\n\n"
        f"Fan: <b>{_h(await _fan_nomi(session, fan_id))}</b>"
        + (" ▼" if kop_fan else "")
    )

    qatorlar = [
        [InlineKeyboardButton(text="⚡ Tez sotuv — chekni forward qiling",
                              callback_data="tz:boshla")],
        [InlineKeyboardButton(text="➕ Yangi sotuv", callback_data="sa:yangi"),
         InlineKeyboardButton(text="👥 Mijozlar", callback_data="sa:mijozlar")],
        [InlineKeyboardButton(text="💎 Obuna berish", callback_data="sa:obuna"),
         InlineKeyboardButton(text="📊 Sotuvlarim", callback_data="sa:hisobot")],
        [InlineKeyboardButton(text="🔎 Mijoz qidirish", callback_data="sa:qidir"),
         InlineKeyboardButton(text="👤 O'quvchi rejimi", callback_data="rejim:oquvchi")],
    ]
    if kop_fan:
        qatorlar.append([InlineKeyboardButton(text="🔄 Fanni almashtirish",
                                              callback_data="sa:fan")])
    qatorlar.append([InlineKeyboardButton(text="🔄 Rejimni almashtirish",
                                          callback_data="rejim:tanla")])

    kb = InlineKeyboardMarkup(inline_keyboard=qatorlar)
    if tahrir:
        try:
            await nishon.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await nishon.answer(matn, reply_markup=kb)


@router.callback_query(F.data == "sa:bosh")
async def cb_bosh(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.clear()
    await callback.answer()
    await sotuv_paneli(callback.message, session, user, state, tahrir=True)


# ─────────────────────────── fan almashtirish ───────────────────────────

@router.callback_query(F.data == "sa:fan")
async def cb_fan_royxat(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    ruxsat = await _sotuv_fanlari(session, user)
    fanlar = await H.fan_nomlari(session, ruxsat)
    qatorlar = [[InlineKeyboardButton(text=nom, callback_data=f"sa:fanset:{sid}")]
                for sid, nom in fanlar]
    qatorlar.append([ORQAGA])
    await callback.answer()
    await callback.message.edit_text(
        "📚 <b>Qaysi fan bo'yicha ishlaysiz?</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(F.data.startswith("sa:fanset:"))
async def cb_fan_tanla(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = int(callback.data.split(":")[2])
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return
    await state.update_data(sa_fan=fan_id)
    await callback.answer()
    await sotuv_paneli(callback.message, session, user, state, tahrir=True)


# ═══════════════════════ YANGI SOTUV OQIMI ═══════════════════════

def _bekor_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")]])


@router.callback_query(F.data == "sa:yangi")
async def cb_yangi(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    data = await state.get_data()
    fan = await _joriy_fan(session, user, state)
    await state.set_state(YangiSotuv.tur)
    await state.update_data(sa_fan=data.get("sa_fan") or fan)
    await callback.answer()
    await callback.message.answer(
        "🧾 <b>Yangi sotuv</b>\n\nNima sotildi?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎓 Kurs (Premium obuna)", callback_data="sa:tur:kurs")],
            [InlineKeyboardButton(text="📚 Kitob / qo'llanma", callback_data="sa:tur:kitob")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")]]))


@router.callback_query(YangiSotuv.tur, F.data.startswith("sa:tur:"))
async def q_tur(callback: CallbackQuery, state: FSMContext):
    tur = callback.data.split(":")[2]
    await state.update_data(tur="kitob" if tur == "kitob" else "kurs",
                            chek_id=None, chek_tur=None, kitob_nomi=None)
    await state.set_state(YangiSotuv.ism)
    await callback.answer()
    await callback.message.answer(
        "🧾 <b>Yangi sotuv</b>  ·  1/9\n\n"
        "👤 O'quvchining <b>ISMI</b>?",
        reply_markup=_bekor_kb())


@router.message(YangiSotuv.ism, F.text)
async def q_ism(message: Message, state: FSMContext):
    ism = " ".join((message.text or "").split())[:128]
    if len(ism) < 2:
        await message.answer("Ism juda qisqa — qaytadan yozing.")
        return
    await state.update_data(ism=ism)
    await state.set_state(YangiSotuv.familiya)
    await message.answer("🧾 <b>Yangi sotuv</b>  ·  2/9\n\n"
                         "👤 <b>FAMILIYASI</b>?", reply_markup=_bekor_kb())


@router.message(YangiSotuv.familiya, F.text)
async def q_familiya(message: Message, state: FSMContext):
    fam = " ".join((message.text or "").split())[:128]
    await state.update_data(familiya=fam)
    await state.set_state(YangiSotuv.telefon)
    await message.answer(
        "🧾 <b>Yangi sotuv</b>  ·  3/9\n\n"
        "📱 <b>TELEFON RAQAMI</b>?\n"
        "<i>Masalan: +998901234567 yoki 901234567</i>",
        reply_markup=_bekor_kb())


@router.message(YangiSotuv.telefon, F.text)
async def q_telefon(message: Message, state: FSMContext, session, user: User):
    tel = O.telefon_normal(message.text or "")
    if not tel:
        await message.answer(
            "❌ Raqam noto'g'ri. O'zbek raqamini kiriting:\n"
            "<code>+998901234567</code> yoki <code>901234567</code>")
        return
    await state.update_data(telefon=tel)

    # Fan: bitta bo'lsa so'ralmaydi.
    ruxsat = await _sotuv_fanlari(session, user)
    if ruxsat is not None and len(ruxsat) == 1:
        await state.update_data(sa_fan=next(iter(ruxsat)))
        await _tarif_sora(message, state, session, user)
        return

    fanlar = await H.fan_nomlari(session, ruxsat)
    qatorlar = [[InlineKeyboardButton(text=nom, callback_data=f"sa:sfan:{sid}")]
                for sid, nom in fanlar]
    qatorlar.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")])
    await state.set_state(YangiSotuv.fan)
    await message.answer("🧾 <b>Yangi sotuv</b>  ·  4/9\n\n📚 <b>FAN</b>?",
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(YangiSotuv.fan, F.data.startswith("sa:sfan:"))
async def q_fan(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = int(callback.data.split(":")[2])
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return
    await state.update_data(sa_fan=fan_id)
    await callback.answer()
    await _tarif_sora(callback.message, state, session, user)


async def _tarif_sora(nishon, state: FSMContext, session, user: User):
    data = await state.get_data()
    fan_id = data.get("sa_fan")
    if data.get("tur") == "kitob":
        await _kitob_sora(nishon, state, session)
        return
    tariflar = await O.tariflar(session, fan_id, admin_uchun=True)
    if not tariflar:
        await nishon.answer("❌ Tarif topilmadi. Bosh adminga ayting.",
                            reply_markup=_bekor_kb())
        return
    qatorlar = [[InlineKeyboardButton(
        text=f"{t.name} — {O.pul(t.price)}" if t.price else f"{t.name}",
        callback_data=f"sa:tarif:{t.id}")] for t in tariflar]
    qatorlar.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")])
    await state.set_state(YangiSotuv.tarif)
    await nishon.answer(
        f"🧾 <b>Yangi sotuv</b>  ·  5/9\n\n"
        f"📚 Fan: <b>{_h(await _fan_nomi(session, fan_id))}</b>\n\n"
        f"💎 <b>TARIF</b>?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(YangiSotuv.tarif, F.data.startswith("sa:tarif:"))
async def q_tarif(callback: CallbackQuery, state: FSMContext, session, user: User):
    t = await O.tarif_top(session, int(callback.data.split(":")[2]))
    if t is None:
        await callback.answer("Tarif topilmadi", show_alert=True)
        return
    await state.update_data(tarif_id=t.id, kunlar=t.days)
    await callback.answer()
    await _muddat_sora(callback.message, state, t)


def _bugun():
    """Toshkent vaqti bo'yicha bugungi sana (server CEST'da)."""
    return (datetime.utcnow() + timedelta(hours=5)).date()


async def _muddat_sora(nishon, state: FSMContext, t):
    """Muddat tarifdagidan farq qilishi mumkin (aksiya, intensiv kurs)."""
    await state.set_state(YangiSotuv.muddat)
    qatorlar = [
        [InlineKeyboardButton(text=f"📦 Tarif bo'yicha — {t.days} kun",
                              callback_data=f"sa:mud:{t.days}")],
        [InlineKeyboardButton(text="1 oy", callback_data="sa:mud:30"),
         InlineKeyboardButton(text="2 oy", callback_data="sa:mud:60"),
         InlineKeyboardButton(text="3 oy", callback_data="sa:mud:90")],
        [InlineKeyboardButton(text="6 oy", callback_data="sa:mud:180"),
         InlineKeyboardButton(text="12 oy", callback_data="sa:mud:365")],
        [InlineKeyboardButton(text="📅 Tugash sanasini yozish", callback_data="sa:mudsana")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")],
    ]
    await nishon.answer(
        f"🧾 <b>Yangi sotuv</b>  ·  6/9\n\n"
        f"💎 Tarif: <b>{_h(t.name)}</b>\n\n"
        f"📅 <b>MUDDAT</b>?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(YangiSotuv.muddat, F.data.startswith("sa:mud:"))
async def q_muddat(callback: CallbackQuery, state: FSMContext, session):
    try:
        kun = int(callback.data.split(":")[2])
    except (IndexError, ValueError):
        await callback.answer("Muddat noto'g'ri", show_alert=True)
        return
    await state.update_data(kunlar=kun)
    await callback.answer()
    await _summa_sora(callback.message, state, session)


@router.callback_query(YangiSotuv.muddat, F.data == "sa:mudsana")
async def q_muddat_sana_sora(callback: CallbackQuery, state: FSMContext):
    await state.set_state(YangiSotuv.muddat_sana)
    await callback.answer()
    await callback.message.answer(
        "📅 Obuna <b>qaysi sanagacha</b>?\n<i>Masalan: <code>23.10.2026</code></i>",
        reply_markup=_bekor_kb())


@router.message(YangiSotuv.muddat_sana, F.text)
async def q_muddat_sana(message: Message, state: FSMContext, session):
    matn = (message.text or "").strip().replace("/", ".").replace("-", ".")
    try:
        sana = datetime.strptime(matn, "%d.%m.%Y").date()
    except ValueError:
        await message.answer("❌ Sanani shunday yozing: <code>23.10.2026</code>")
        return
    kun = (sana - _bugun()).days
    if not 1 <= kun <= 730:
        await message.answer("❌ Sana bugundan keyin va 2 yil ichida bo'lishi kerak.")
        return
    await state.update_data(kunlar=kun)
    await _summa_sora(message, state, session)


async def _summa_sora(nishon, state: FSMContext, session):
    d = await state.get_data()
    t = await O.tarif_top(session, d.get("tarif_id"))
    narx = (t.price if t else 0) or 199000
    tez = sorted({int(narx), 299000, 399000})
    qatorlar = [[InlineKeyboardButton(text=O.pul(s), callback_data=f"sa:sum:{s}")
                 for s in tez[i:i + 2]] for i in range(0, len(tez), 2)]
    qatorlar.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")])
    await state.set_state(YangiSotuv.summa)
    await nishon.answer(
        f"🧾 <b>Yangi sotuv</b>  ·  7/9\n\n"
        + (f"📚 Kitob: <b>{_h(d.get('kitob_nomi') or '')}</b>\n\n" if d.get("tur") == "kitob"
           else f"📅 Muddat: <b>{d.get('kunlar')} kun</b>\n\n")
        + f"💰 <b>NARX — REAL TO'LANGAN SUMMA</b>?\n"
        f"<i>Tugmani bosing yoki summani yozing. Chegirma bo'lsa, "
        f"haqiqatan olingan pulni yozing.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.message(YangiSotuv.summa, F.text)
async def q_summa(message: Message, state: FSMContext):
    import re
    raqam = re.sub(r"\D", "", message.text or "")
    if not raqam:
        await message.answer("❌ Summani raqam bilan yozing: <code>199000</code>")
        return
    summa = int(raqam)
    # «199» → 199 000. Hech kim kursga 199 so'm to'lamaydi, lekin
    # «199 ming» deb yozish odatiy (eski daftarda ham shunday edi).
    if 0 < summa < 1000:
        summa *= 1000
    await _tolov_sora(message, state, summa)


@router.callback_query(YangiSotuv.summa, F.data.startswith("sa:sum:"))
async def q_summa_tugma(callback: CallbackQuery, state: FSMContext):
    try:
        summa = int(callback.data.split(":")[2])
    except (IndexError, ValueError):
        await callback.answer("Summa noto'g'ri", show_alert=True)
        return
    await callback.answer()
    await _tolov_sora(callback.message, state, summa)


async def _tolov_sora(message, state: FSMContext, summa: int):
    await state.update_data(summa=summa)

    qatorlar = [[InlineKeyboardButton(text=nom, callback_data=f"sa:tolov:{kod}")]
                for kod, nom in TOLOV_USULLARI]
    qatorlar.append([InlineKeyboardButton(text="⏭ O'tkazib yuborish",
                                          callback_data="sa:tolov:")])
    await state.set_state(YangiSotuv.tolov)
    await message.answer(
        f"🧾 <b>Yangi sotuv</b>  ·  8/9\n\n"
        f"💰 To'langan: <b>{O.pul(summa)}</b>\n\n"
        f"💳 <b>TO'LOV USULI</b>?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(YangiSotuv.tolov, F.data.startswith("sa:tolov:"))
async def q_tolov(callback: CallbackQuery, state: FSMContext, session, user: User):
    kod = callback.data.split(":", 2)[2] or None
    await state.update_data(tolov=kod)
    await state.set_state(YangiSotuv.chek)
    await callback.answer()
    await callback.message.answer(
        "🧾 <b>Yangi sotuv</b>  ·  9/9\n\n"
        "🧾 To'lov <b>CHEKINI</b> yuboring — rasm (skrinshot) yoki fayl (PDF).",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⏭ Cheksiz (naqd to'lov)", callback_data="sa:cheksiz")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")]]))


@router.message(YangiSotuv.chek, F.photo | F.document)
async def q_chek(message: Message, state: FSMContext):
    if message.photo:
        await state.update_data(chek_id=message.photo[-1].file_id, chek_tur="photo")
    else:
        await state.update_data(chek_id=message.document.file_id, chek_tur="document")
    await _izoh_sora(message, state)


@router.message(YangiSotuv.chek)
async def q_chek_notogri(message: Message):
    await message.answer("🧾 Chekni <b>rasm</b> yoki <b>fayl</b> qilib yuboring "
                         "yoki «⏭ Cheksiz» tugmasini bosing.")


@router.callback_query(YangiSotuv.chek, F.data == "sa:cheksiz")
async def q_cheksiz(callback: CallbackQuery, state: FSMContext):
    await state.update_data(chek_id=None, chek_tur=None)
    await callback.answer()
    await _izoh_sora(callback.message, state)


async def _izoh_sora(message, state: FSMContext):
    await state.set_state(YangiSotuv.izoh)
    await message.answer(
        "📝 <b>Izoh</b> (ixtiyoriy) — yozing yoki o'tkazib yuboring.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⏭ O'tkazib yuborish", callback_data="sa:izohsiz")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")]]))


@router.message(YangiSotuv.izoh, F.text)
async def q_izoh(message: Message, state: FSMContext, session, user: User):
    await state.update_data(izoh=(message.text or "").strip()[:500])
    await _tasdiq_ekrani(message, state, session, user)


@router.callback_query(F.data == "sa:izohsiz")
async def q_izohsiz(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.update_data(izoh=None)
    await callback.answer()
    await _tasdiq_ekrani(callback.message, state, session, user)


async def _tasdiq_ekrani(nishon, state: FSMContext, session, user: User):
    """Yozishdan OLDIN ko'rsatiladi. Bazaga hali hech narsa yozilmagan."""
    d = await state.get_data()
    if d.get("tur") == "kitob":
        await _kitob_tasdiq(nishon, state, session, user)
        return
    t = await O.tarif_top(session, d.get("tarif_id"))
    if t is None:
        await nishon.answer("❌ Tarif yo'qolib qoldi. Qaytadan boshlang.",
                            reply_markup=_bekor_kb())
        return

    tolov = TOLOV_NOMLARI.get(d.get("tolov") or "", "—")
    izoh = d.get("izoh")
    kun = int(d.get("kunlar") or t.days)
    tugash = (_bugun() + timedelta(days=kun)).strftime("%d.%m.%Y")
    if d.get("chek_id"):
        try:
            if d.get("chek_tur") == "photo":
                await nishon.answer_photo(d["chek_id"], caption="🧾 Biriktirilgan chek")
            else:
                await nishon.answer_document(d["chek_id"], caption="🧾 Biriktirilgan chek")
        except Exception:
            log.warning("Chekni ko'rsatib bo'lmadi")
    await state.set_state(YangiSotuv.tasdiq)
    await nishon.answer(
        "🧾 <b>YANGI SOTUV</b>\n\n"
        f"👤 Ism: <b>{_h(d.get('ism', ''))}</b>\n"
        f"👤 Familiya: <b>{_h(d.get('familiya') or '—')}</b>\n"
        f"📱 Telefon: <code>{_h(d.get('telefon', ''))}</code>\n\n"
        f"📚 Fan: <b>{_h(await _fan_nomi(session, d.get('sa_fan')))}</b>\n"
        f"💎 Tarif: <b>{_h(t.name)}</b>\n"
        f"📅 Muddat: <b>{kun} kun</b> (≈ {tugash} gacha)\n"
        f"🧾 Chek: {'✅ biriktirilgan' if d.get('chek_id') else '❌ yoʻq'}\n\n"
        f"💰 To'langan: <b>{O.pul(d.get('summa', 0))}</b>\n"
        f"💳 To'lov: {tolov}\n"
        + (f"📝 Izoh: {_h(izoh)}\n" if izoh else "")
        + f"\nSotuv admini: <b>{_h(user.first_name or str(user.tg_user_id))}</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ TASDIQLASH", callback_data="sa:saqla")],
            [InlineKeyboardButton(text="✏️ TAHRIRLASH", callback_data="sa:yangi")],
            [InlineKeyboardButton(text="❌ BEKOR QILISH", callback_data="sa:bosh")]]))


@router.callback_query(YangiSotuv.tasdiq, F.data == "sa:saqla")
async def q_saqla(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await state.get_data()
    if d.get("tur") == "kitob":
        await _kitob_saqla(callback, state, session, user)
        return
    fan_id = d.get("sa_fan")
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return

    t = await O.tarif_top(session, d.get("tarif_id"))
    if t is None:
        await callback.answer("Tarif topilmadi", show_alert=True)
        return

    await callback.answer("Saqlanmoqda…")
    try:
        natija = await O.sotuv_yoz(
            session,
            first_name=d.get("ism", ""), last_name=d.get("familiya", ""),
            phone=d.get("telefon", ""), subject_id=int(fan_id), tariff=t,
            amount_paid=int(d.get("summa", 0)),
            payment_method=d.get("tolov"), note=d.get("izoh"),
            sales_admin_id=user.id,
            kunlar=int(d.get("kunlar") or t.days),
            receipt_file_id=d.get("chek_id"), receipt_kind=d.get("chek_tur"))
        await session.commit()
    except Exception:
        # Yarim yozilgan sotuv qolmasin: mijoz bor, obuna yo'q holati
        # keyin hisobotni buzardi va uni topish qiyin bo'lardi.
        await session.rollback()
        log.exception("Sotuv saqlanmadi")
        await callback.message.answer(
            "❌ Saqlashda xato. Hech narsa yozilmadi — qaytadan urinib ko'ring.",
            reply_markup=_bekor_kb())
        return

    # Meta'ga «xarid» signali: faqat reklama orqali kelgan xaridorga, fonda.
    # Kutmaydi va xato chiqarmaydi — sotuv oqimi o‘zgarmaydi.
    try:
        from bot.services.sotuv import reklama_bosish as _rb
        _rb.xarid_fonda(natija.sale)
    except Exception:  # noqa: BLE001
        pass
    await state.clear()
    ob = natija.obuna
    try:
        await _xabar_ber(callback.bot, session, user, d, natija, t, fan_id)
    except Exception:
        log.exception("Sotuv xabarini yuborib bo'lmadi")
    from bot.services.sotuv import kurs_guruh as KG
    kg_holat = await KG.kurs_berildi(
        callback.bot, session, user_id=natija.mijoz.user_id, subject_id=int(fan_id),
        tugaydi=ob.tugaydi, tarif_nomi=t.name)
    bogliq = ("🔗 Telegram hisobi topildi — obuna darrov ochildi."
              if natija.mijoz.user_id
              else "ℹ️ Telegram hisobi topilmadi. Mijoz botga kirib, "
                   "telefonini yuborgach obuna avtomatik bog'lanadi.")
    await callback.message.answer(
        "✅ <b>Sotuv saqlandi.</b>\n\n"
        f"👤 {_h(natija.mijoz.toliq_ism)}\n"
        f"{_h(await _fan_nomi(session, fan_id))}\n"
        f"💎 {_h(t.name)}\n"
        f"📅 {O.sana(ob.boshlandi)} → {O.sana(ob.tugaydi)}"
        + (" <i>(uzaytirildi)</i>" if ob.uzaytirildi else "") + "\n"
        f"💰 {O.pul(d.get('summa', 0))}\n\n"
        f"{bogliq}" + (f"\n{kg_holat}" if kg_holat else ""),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Yana sotuv", callback_data="sa:yangi")],
            [BOSH]]))


# ═══════════════════════ 📚 KITOB SOTUVI ═══════════════════════
#
# Kitob (premium qo'llanma, PDF/bosma) — obuna emas: o'quvchiga botda
# hech narsa ochilmaydi, faqat sotuv yoziladi (hisobot va Excel uchun).

async def _kitob_sora(nishon, state: FSMContext, session):
    await state.set_state(YangiSotuv.kitob)
    d = await state.get_data()
    await nishon.answer(
        "🧾 <b>Yangi sotuv</b>  ·  5/9\n\n"
        f"📚 Fan: <b>{_h(await _fan_nomi(session, d.get('sa_fan')))}</b>\n\n"
        "📚 <b>QAYSI KITOB?</b>\nTugmani bosing yoki nomini yozing "
        "(masalan: <i>6-sinf Qadimgi dunyo</i>, <i>9 va 11-sinf, 4 ta</i>).",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📚 To'liq to'plam", callback_data="sa:kit:toplam")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")]]))


@router.callback_query(YangiSotuv.kitob, F.data == "sa:kit:toplam")
async def q_kitob_toplam(callback: CallbackQuery, state: FSMContext, session):
    await state.update_data(kitob_nomi="To'liq to'plam")
    await callback.answer()
    await _summa_sora(callback.message, state, session)


@router.message(YangiSotuv.kitob, F.text)
async def q_kitob_nomi(message: Message, state: FSMContext, session):
    nom = " ".join((message.text or "").split())[:200]
    if len(nom) < 2:
        await message.answer("Kitob nomini yozing.")
        return
    await state.update_data(kitob_nomi=nom)
    await _summa_sora(message, state, session)


async def _kitob_tasdiq(nishon, state: FSMContext, session, user: User):
    d = await state.get_data()
    if d.get("chek_id"):
        try:
            if d.get("chek_tur") == "photo":
                await nishon.answer_photo(d["chek_id"], caption="🧾 Biriktirilgan chek")
            else:
                await nishon.answer_document(d["chek_id"], caption="🧾 Biriktirilgan chek")
        except Exception:
            log.warning("Chekni ko'rsatib bo'lmadi")
    await state.set_state(YangiSotuv.tasdiq)
    izoh = d.get("izoh")
    await nishon.answer(
        "🧾 <b>YANGI SOTUV — 📚 KITOB</b>\n\n"
        f"👤 Ism: <b>{_h(d.get('ism', ''))}</b>\n"
        f"👤 Familiya: <b>{_h(d.get('familiya') or '—')}</b>\n"
        f"📱 Telefon: <code>{_h(d.get('telefon', ''))}</code>\n\n"
        f"📚 Fan: <b>{_h(await _fan_nomi(session, d.get('sa_fan')))}</b>\n"
        f"📖 Kitob: <b>{_h(d.get('kitob_nomi') or '—')}</b>\n\n"
        f"💰 To'langan: <b>{O.pul(d.get('summa', 0))}</b>\n"
        f"💳 To'lov: {TOLOV_NOMLARI.get(d.get('tolov') or '', '—')}\n"
        f"🧾 Chek: {'✅ biriktirilgan' if d.get('chek_id') else '❌ yoʻq'}\n"
        + (f"📝 Izoh: {_h(izoh)}\n" if izoh else "")
        + "\n<i>Kitob sotuvida botda obuna ochilmaydi — faqat sotuv yoziladi.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ TASDIQLASH", callback_data="sa:saqla")],
            [InlineKeyboardButton(text="✏️ TAHRIRLASH", callback_data="sa:yangi")],
            [InlineKeyboardButton(text="❌ BEKOR QILISH", callback_data="sa:bosh")]]))


async def _kitob_saqla(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await state.get_data()
    fan_id = d.get("sa_fan")
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return
    await callback.answer("Saqlanmoqda…")
    try:
        sale, mijoz = await O.sotuv_qayd(
            session, first_name=d.get("ism", ""), last_name=d.get("familiya", ""),
            phone=d.get("telefon", ""), subject_id=int(fan_id), product="kitob",
            product_name=d.get("kitob_nomi"), amount_paid=int(d.get("summa", 0)),
            payment_method=d.get("tolov"), note=d.get("izoh"),
            sales_admin_id=user.id, receipt_file_id=d.get("chek_id"),
            receipt_kind=d.get("chek_tur"))
        await session.commit()
    except Exception:
        await session.rollback()
        log.exception("Kitob sotuvi saqlanmadi")
        await callback.message.answer(
            "❌ Saqlashda xato. Hech narsa yozilmadi — qaytadan urinib ko'ring.",
            reply_markup=_bekor_kb())
        return
    # Meta'ga «xarid» signali: faqat reklama orqali kelgan xaridorga, fonda.
    # Kutmaydi va xato chiqarmaydi — sotuv oqimi o‘zgarmaydi.
    try:
        from bot.services.sotuv import reklama_bosish as _rb
        _rb.xarid_fonda(sale)
    except Exception:  # noqa: BLE001
        pass
    await state.clear()
    matn = ("💰 <b>YANGI SOTUV — 📚 KITOB</b>\n\n"
            f"👤 {_h(mijoz.toliq_ism)} · <code>{_h(d.get('telefon', ''))}</code>\n"
            f"📚 {_h(await _fan_nomi(session, fan_id))} · 📖 {_h(d.get('kitob_nomi') or '')}\n"
            f"💰 <b>{O.pul(d.get('summa', 0))}</b> · "
            f"{TOLOV_NOMLARI.get(d.get('tolov') or '', '—')}\n"
            f"🧑‍💼 Kiritdi: {_h(user.first_name or str(user.tg_user_id))}"
            + ("" if d.get("chek_id") else "\n⚠️ Chek biriktirilmagan"))
    try:
        await _xabar_yubor(callback.bot, session, user, d, matn)
    except Exception:
        log.exception("Kitob sotuvi xabari yuborilmadi")
    await callback.message.answer(
        "✅ <b>Kitob sotuvi saqlandi.</b>\n\n"
        f"👤 {_h(mijoz.toliq_ism)}\n📖 {_h(d.get('kitob_nomi') or '')}\n"
        f"💰 {O.pul(d.get('summa', 0))}",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Yana sotuv", callback_data="sa:yangi")],
            [BOSH]]))


async def _xabar_yubor(bot, session, user: User, d: dict, matn: str) -> None:
    from bot.config import settings
    from bot.database import get_setting
    qabul = set(settings.admin_ids_list)
    try:
        guruh = await get_setting(session, "sotuv_xabar_chat")
        if guruh:
            qabul.add(int(guruh))
    except Exception:
        pass
    qabul.discard(int(user.tg_user_id or 0))
    for chat in qabul:
        try:
            if d.get("chek_tur") == "photo":
                await bot.send_photo(chat, d["chek_id"], caption=matn)
            elif d.get("chek_tur") == "document":
                await bot.send_document(chat, d["chek_id"], caption=matn)
            else:
                await bot.send_message(chat, matn)
        except Exception:
            log.warning("Sotuv xabari %s ga yetmadi", chat)


async def _xabar_ber(bot, session, user: User, d: dict, natija, t, fan_id) -> None:
    """Yangi sotuv — bosh adminlarga (va `sotuv_xabar_chat` sozlamasidagi
    guruhga) chek bilan birga yuboriladi."""
    from bot.config import settings
    from bot.database import get_setting
    matn = (
        "💰 <b>YANGI SOTUV</b>\n\n"
        f"👤 {_h(natija.mijoz.toliq_ism)} · <code>{_h(d.get('telefon', ''))}</code>\n"
        f"📚 {_h(await _fan_nomi(session, fan_id))}\n"
        f"💎 {_h(t.name)}\n"
        f"📅 {O.sana(natija.obuna.boshlandi)} → {O.sana(natija.obuna.tugaydi)}\n"
        f"💰 <b>{O.pul(d.get('summa', 0))}</b> · "
        f"{TOLOV_NOMLARI.get(d.get('tolov') or '', '—')}\n"
        f"🧑‍💼 Kiritdi: {_h(user.first_name or str(user.tg_user_id))}"
        + (f"\n📝 {_h(d.get('izoh'))}" if d.get("izoh") else "")
        + ("" if d.get("chek_id") else "\n⚠️ Chek biriktirilmagan"))
    qabul = set(settings.admin_ids_list)
    try:
        guruh = await get_setting(session, "sotuv_xabar_chat")
        if guruh:
            qabul.add(int(guruh))
    except Exception:
        pass
    qabul.discard(int(user.tg_user_id or 0))
    for chat in qabul:
        try:
            if d.get("chek_tur") == "photo":
                await bot.send_photo(chat, d["chek_id"], caption=matn)
            elif d.get("chek_tur") == "document":
                await bot.send_document(chat, d["chek_id"], caption=matn)
            else:
                await bot.send_message(chat, matn)
        except Exception:
            log.warning("Sotuv xabari %s ga yetmadi", chat)


# ═══════════════════════ SOTUVLARIM ═══════════════════════

DAVRLAR = (("bugun", "Bugun", 1), ("7", "7 kun", 7),
           ("30", "30 kun", 30), ("hammasi", "Barchasi", None))


@router.callback_query(F.data == "sa:hisobot")
async def cb_hisobot(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await callback.answer()
    await callback.message.edit_text(
        "📊 <b>Sotuvlarim</b>\n\nQaysi davr?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=nom, callback_data=f"sa:dav:{kod}")]
            for kod, nom, _ in DAVRLAR] + [[ORQAGA]]))


def _davr_boshi(kunlar: Optional[int]) -> Optional[datetime]:
    if kunlar is None:
        return None
    hozir = datetime.utcnow()
    if kunlar == 1:
        return hozir.replace(hour=0, minute=0, second=0, microsecond=0)
    return hozir - timedelta(days=kunlar)


@router.callback_query(F.data.startswith("sa:dav:"))
async def cb_davr(callback: CallbackQuery, state: FSMContext, session, user: User):
    kod = callback.data.split(":")[2]
    nom, kunlar = next(((n, k) for c, n, k in DAVRLAR if c == kod), ("Barchasi", None))

    h = await H.yukla(session, user)
    ruxsat = await _sotuv_fanlari(session, user)

    shartlar = []
    if not h.bosh_admin:
        # Sotuv admini FAQAT o'z sotuvlarini ko'radi. Fan chegarasi
        # ham qo'yiladi: bir fanda ikki sotuvchi bo'lsa, biri
        # ikkinchisining mijozini ko'rmasin.
        shartlar.append(Sale.sales_admin_id == user.id)
    if ruxsat is not None:
        shartlar.append(Sale.subject_id.in_(list(ruxsat) or [-1]))
    boshi = _davr_boshi(kunlar)
    if boshi is not None:
        shartlar.append(Sale.created_at >= boshi)

    jami = (await session.execute(
        select(func.count(Sale.id), func.coalesce(func.sum(Sale.amount_paid), 0))
        .where(*shartlar))).one()

    oxirgilar = (await session.execute(
        select(Sale, Customer)
        .join(Customer, Customer.id == Sale.customer_id)
        .where(*shartlar)
        .order_by(Sale.created_at.desc()).limit(ROYXAT))).all()

    satrlar = [f"📊 <b>Sotuvlarim</b> · {nom}\n",
               f"🧾 <b>{jami[0]} ta</b> sotuv",
               f"💰 <b>{O.pul(jami[1])}</b>"]
    if jami[0]:
        satrlar.append(f"📈 O'rtacha chek: {O.pul(int(jami[1] / jami[0]))}")
        satrlar.append("\n<b>Oxirgi sotuvlar:</b>")
        for s, m in oxirgilar:
            satrlar.append(
                f"• {_h(m.toliq_ism or m.phone or '—')} — {O.pul(s.amount_paid)}"
                f"  <i>{O.sana(s.created_at)}</i>")
    else:
        satrlar.append("\n<i>Bu davrda sotuv yo'q.</i>")

    await callback.answer()
    await callback.message.edit_text(
        "\n".join(satrlar),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="◀️ Davrlar", callback_data="sa:hisobot")],
            [BOSH]]))


# ═══════════════════════ MIJOZLAR ═══════════════════════

@router.callback_query(F.data == "sa:mijozlar")
async def cb_mijozlar(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    h = await H.yukla(session, user)
    ruxsat = await _sotuv_fanlari(session, user)

    shartlar = []
    if not h.bosh_admin:
        shartlar.append(Sale.sales_admin_id == user.id)
    if ruxsat is not None:
        shartlar.append(Sale.subject_id.in_(list(ruxsat) or [-1]))

    qatorlar = (await session.execute(
        select(Customer, func.count(Sale.id), func.coalesce(func.sum(Sale.amount_paid), 0))
        .join(Sale, Sale.customer_id == Customer.id)
        .where(*shartlar)
        .group_by(Customer.id)
        .order_by(func.max(Sale.created_at).desc()).limit(ROYXAT))).all()

    if not qatorlar:
        matn = "👥 <b>Mijozlar</b>\n\n<i>Hali mijoz yo'q. «➕ Yangi sotuv» dan boshlang.</i>"
    else:
        satrlar = ["👥 <b>Mijozlar</b>\n"]
        for m, soni, summa in qatorlar:
            belgi = "🔗" if m.user_id else "📱"
            satrlar.append(
                f"{belgi} <b>{_h(m.toliq_ism or '—')}</b>\n"
                f"    <code>{_h(m.phone or '—')}</code> · {soni} ta · {O.pul(summa)}")
        satrlar.append("\n<i>🔗 — Telegram hisobi bog'langan</i>")
        matn = "\n".join(satrlar)

    await callback.answer()
    await callback.message.edit_text(matn, reply_markup=_kb([ORQAGA]))


# ═══════════════════════ MIJOZ QIDIRISH ═══════════════════════

@router.callback_query(F.data == "sa:qidir")
async def cb_qidir(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.set_state(MijozQidiruv.sorov)
    await callback.answer()
    await callback.message.answer(
        "🔎 <b>Mijoz qidirish</b>\n\n"
        "Yozing: telefon, Telegram ID, @username yoki ism.",
        reply_markup=_bekor_kb())


@router.message(MijozQidiruv.sorov, F.text)
async def q_qidiruv(message: Message, state: FSMContext, session, user: User):
    sorov = (message.text or "").strip()
    topilgan = await _qidir(session, sorov)
    if not topilgan:
        await message.answer(
            f"🔍 <b>{_h(sorov)}</b> bo'yicha hech narsa topilmadi.\n"
            "Boshqacha yozib ko'ring.", reply_markup=_bekor_kb())
        return

    satrlar = [f"🔎 <b>Natija:</b> {len(topilgan)} ta\n"]
    tugmalar = []
    for m, u in topilgan[:ROYXAT]:
        ism = m.toliq_ism if m else ((u.first_name or "—") if u else "—")
        tel = (m.phone if m else None) or (u.phone if u else None) or "—"
        tg = f" · <code>{u.tg_user_id}</code>" if u else ""
        satrlar.append(f"• <b>{_h(ism)}</b> — <code>{_h(tel)}</code>{tg}")
        if u is not None:
            tugmalar.append([InlineKeyboardButton(
                text=f"💎 Obuna: {ism[:20]}", callback_data=f"sa:ob:{u.id}")])
    tugmalar.append([ORQAGA])
    await state.clear()
    await message.answer("\n".join(satrlar),
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))


async def _qidir(session, sorov: str) -> list[tuple[Optional[Customer], Optional[User]]]:
    """Telefon / tg id / username / ism bo'yicha izlaydi.

    Mijoz ham, Telegram foydalanuvchisi ham qidiriladi: sotuv botdan
    tashqarida kiritilgan bo'lishi mumkin va aksincha — botdagi
    o'quvchi hali hech narsa sotib olmagan bo'lishi mumkin.
    """
    sorov = sorov.strip()
    natija: list[tuple[Optional[Customer], Optional[User]]] = []
    korilgan_user: set[int] = set()

    tel = O.telefon_normal(sorov)
    mijozlar = []
    if tel:
        mijozlar = list((await session.execute(
            select(Customer).where(Customer.phone == tel).limit(ROYXAT))).scalars().all())
    if not mijozlar and len(sorov) >= 2:
        naqsh = f"%{sorov}%"
        mijozlar = list((await session.execute(
            select(Customer).where(
                (Customer.first_name.ilike(naqsh)) | (Customer.last_name.ilike(naqsh))
            ).limit(ROYXAT))).scalars().all())

    for m in mijozlar:
        u = None
        if m.user_id:
            u = (await session.execute(
                select(User).where(User.id == m.user_id))).scalar_one_or_none()
            if u:
                korilgan_user.add(u.id)
        natija.append((m, u))

    # Telegram tomonidan qidirish
    so = None
    if sorov.isdigit():
        so = select(User).where(User.tg_user_id == int(sorov))
    elif sorov.startswith("@"):
        so = select(User).where(User.tg_username.ilike(sorov[1:]))
    elif tel:
        so = select(User).where(User.phone == tel)
    elif len(sorov) >= 2:
        so = select(User).where(User.first_name.ilike(f"%{sorov}%"))

    if so is not None:
        for u in (await session.execute(so.limit(ROYXAT))).scalars().all():
            if u.id in korilgan_user:
                continue
            m = (await session.execute(
                select(Customer).where(Customer.user_id == u.id))).scalars().first()
            natija.append((m, u))
    return natija


# ═══════════════════════ OBUNA BERISH (sotuvsiz) ═══════════════════════

@router.callback_query(F.data == "sa:obuna")
async def cb_obuna(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.set_state(ObunaBerish.qidiruv)
    await callback.answer()
    await callback.message.answer(
        "💎 <b>Obuna berish</b>\n\n"
        "Mijozni toping: telefon, Telegram ID, @username yoki ism.\n"
        "<i>Bu — sotuvsiz, qo'lda berilgan obuna. Auditda "
        "<code>manual_admin</code> deb yoziladi.</i>",
        reply_markup=_bekor_kb())


@router.message(ObunaBerish.qidiruv, F.text)
async def ob_qidiruv(message: Message, state: FSMContext, session, user: User):
    topilgan = await _qidir(session, message.text or "")
    tugmalar = []
    for m, u in topilgan[:ROYXAT]:
        if u is None:
            continue
        ism = (m.toliq_ism if m else None) or u.first_name or str(u.tg_user_id)
        tugmalar.append([InlineKeyboardButton(
            text=f"👤 {ism[:28]}", callback_data=f"sa:ob:{u.id}")])
    if not tugmalar:
        await message.answer(
            "🔍 Telegram hisobi bor mijoz topilmadi.\n"
            "<i>Obuna Telegram hisobiga bog'lanadi — odam avval botga "
            "<code>/start</code> yozgan bo'lishi kerak.</i>",
            reply_markup=_bekor_kb())
        return
    tugmalar.append([ORQAGA])
    await message.answer("Kimga obuna beramiz?",
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))


@router.callback_query(F.data.startswith("sa:ob:"))
async def ob_tanlandi(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    uid = int(callback.data.split(":")[2])
    await state.update_data(ob_user=uid)

    ruxsat = await _sotuv_fanlari(session, user)
    if ruxsat is not None and len(ruxsat) == 1:
        await state.update_data(ob_fan=next(iter(ruxsat)))
        await callback.answer()
        await _ob_tarif(callback.message, state, session, user)
        return

    fanlar = await H.fan_nomlari(session, ruxsat)
    await state.set_state(ObunaBerish.fan)
    await callback.answer()
    await callback.message.edit_text(
        "📚 Qaysi fanga obuna?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=nom, callback_data=f"sa:obfan:{sid}")]
            for sid, nom in fanlar] + [[ORQAGA]]))


@router.callback_query(F.data.startswith("sa:obfan:"))
async def ob_fan(callback: CallbackQuery, state: FSMContext, session, user: User):
    fan_id = int(callback.data.split(":")[2])
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return
    await state.update_data(ob_fan=fan_id)
    await callback.answer()
    await _ob_tarif(callback.message, state, session, user)


async def _ob_tarif(nishon, state: FSMContext, session, user: User):
    d = await state.get_data()
    tariflar = await O.tariflar(session, d.get("ob_fan"), admin_uchun=True)
    await state.set_state(ObunaBerish.tarif)
    await nishon.answer(
        f"💎 Fan: <b>{_h(await _fan_nomi(session, d.get('ob_fan')))}</b>\n\n"
        f"Qaysi tarif?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"{t.name} · {t.days} kun",
                                  callback_data=f"sa:obtarif:{t.id}")]
            for t in tariflar] + [[ORQAGA]]))


@router.callback_query(F.data.startswith("sa:obtarif:"))
async def ob_tarif(callback: CallbackQuery, state: FSMContext, session, user: User):
    t = await O.tarif_top(session, int(callback.data.split(":")[2]))
    d = await state.get_data()
    fan_id = d.get("ob_fan")
    uid = d.get("ob_user")
    if t is None or not fan_id or not uid:
        await callback.answer("Ma'lumot yo'qoldi — qaytadan boshlang", show_alert=True)
        return
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return

    hozir = datetime.utcnow()
    nishon_user = (await session.execute(
        select(User).where(User.id == uid))).scalar_one_or_none()
    await state.update_data(ob_tarif=t.id)
    await state.set_state(ObunaBerish.tasdiq)
    await callback.answer()
    await callback.message.edit_text(
        "💎 <b>OBUNA BERISH</b>\n\n"
        f"👤 {_h((nishon_user.first_name if nishon_user else None) or str(uid))}\n"
        f"📚 {_h(await _fan_nomi(session, fan_id))}\n"
        f"💎 {_h(t.name)} · {t.days} kun\n"
        f"📅 {O.sana(hozir)} → {O.sana(hozir + timedelta(days=t.days))}\n\n"
        f"<i>Manba: qo'lda berilgan (manual_admin)</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Obuna berish", callback_data="sa:obsaqla")],
            [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="sa:bosh")]]))


@router.callback_query(ObunaBerish.tasdiq, F.data == "sa:obsaqla")
async def ob_saqla(callback: CallbackQuery, state: FSMContext, session, user: User):
    d = await state.get_data()
    fan_id, uid, tid = d.get("ob_fan"), d.get("ob_user"), d.get("ob_tarif")
    if not await _huquqmi(session, user, fan_id):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return
    t = await O.tarif_top(session, tid)
    if t is None:
        await callback.answer("Tarif topilmadi", show_alert=True)
        return

    await callback.answer("Beriladi…")
    try:
        natija = await O.obuna_ber(
            session, subject_id=int(fan_id), kunlar=t.days, user_id=int(uid),
            tariff_id=t.id, source=O.MANBA_QOLDA, granted_by=user.id)
        await session.commit()
    except Exception:
        await session.rollback()
        log.exception("Obuna berilmadi")
        await callback.message.answer("❌ Xato — obuna berilmadi.",
                                      reply_markup=_bekor_kb())
        return

    await state.clear()
    from bot.services.sotuv import kurs_guruh as KG
    kg_holat = await KG.kurs_berildi(
        callback.bot, session, user_id=int(uid), subject_id=int(fan_id),
        tugaydi=natija.tugaydi, tarif_nomi=t.name)
    await callback.message.answer(
        "✅ <b>Obuna berildi.</b>\n\n"
        f"📚 {_h(await _fan_nomi(session, fan_id))}\n"
        f"💎 {_h(t.name)}\n"
        f"📅 {O.sana(natija.boshlandi)} → {O.sana(natija.tugaydi)}"
        + (" <i>(uzaytirildi)</i>" if natija.uzaytirildi else "")
        + (f"\n\n{kg_holat}" if kg_holat else ""),
        reply_markup=_kb([BOSH]))
