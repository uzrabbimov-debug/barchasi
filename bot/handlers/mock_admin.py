# -*- coding: utf-8 -*-
"""👑 Mock testlarni boshqarish — hamma sozlama bot ichidan.

Nega bot ichidan. Har variant uchun qaror har xil: birinchi mockni
bepul va taymersiz qo'yish (o'quvchi qo'rqmasin), keyingisini premium va
150 daqiqalik qat'iy taymer bilan berish. Bu qaror sotuv va o'quv
qaroridir — uni kodga yozib qo'yish har safar deploy talab qiladi.
Shuning uchun `mock_tests` jadvalidagi to'rt sozlama shu paneldan
o'zgaradi va darhol kuchga kiradi.
"""
from __future__ import annotations

from html import escape as _h

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from sqlalchemy import func, select

from bot.database import Subject, User
from bot.mock_models import MockAttempt
from bot.services import mock_engine as me
from bot.services import mock_store as store

router = Router()


class KodTahrir(StatesGroup):
    kutilmoqda = State()


class GuruhTahrir(StatesGroup):
    kutilmoqda = State()


class KalitTahrir(StatesGroup):
    kutilmoqda = State()


class MockYarat(StatesGroup):
    fan = State()
    nom = State()
    struktura = State()
    kod = State()
    kalit = State()


def _admin(user: User) -> bool:
    return user.role == "admin"


def _kb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


# Sozlama nomlari — foydalanuvchi ko'radigan matn shu yerdan olinadi
REJIM_NOMI = {
    "timed": "⏱ Taymerli",
    "untimed": "🧘 Taymersiz",
    "solve": "📝 Faqat botda",
    "submit": "📋 Faqat javob varaqasi",
    "both": "🔀 Ikkalasi",
    "free": "🆓 Bepul",
    "premium": "💎 Premium",
    "instant": "⚡️ Darhol",
    "after_close": "🔒 Yopilgach",
}


@router.message(Command("mockadmin"))
async def cmd_mockadmin(message: Message, session, user: User):
    if not _admin(user):
        return
    await _royxat(message, session)


@router.callback_query(F.data == "mka:list")
async def cb_list(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await _royxat(callback.message, session, edit=True)
    await callback.answer()


async def _royxat(message: Message, session, edit: bool = False):
    mocklar = await store.hamma_mocklar(session)
    if not mocklar:
        await message.answer("Bazada mock variant yo'q. `tools/mocktest/build_mock.py` bilan yasang.")
        return

    fanlar = {s.id: s.name_uz_lat for s in
              (await session.execute(select(Subject))).scalars().all()}

    matn = "👑 <b>MOCK TESTLARNI BOSHQARISH</b>\n\n"
    qatorlar = []
    for m in mocklar:
        urinish = (await session.execute(
            select(func.count()).select_from(MockAttempt).where(
                MockAttempt.mock_id == m.id, MockAttempt.is_finished == True)
        )).scalar() or 0
        holat = "🟢" if m.is_published else "⚪️"
        matn += (
            f"{holat} <b>{_h(m.name)}</b> · {_h(fanlar.get(m.subject_id, '?'))}\n"
            f"   {REJIM_NOMI.get(m.timer_mode, m.timer_mode)} · "
            f"{REJIM_NOMI.get(m.access_level, m.access_level)} · "
            f"tahlil: {REJIM_NOMI.get(m.analysis_level, m.analysis_level)}\n"
            f"   Yakunlangan urinish: {urinish}\n\n"
        )
        qatorlar.append([InlineKeyboardButton(
            text=f"{holat} {m.name}", callback_data=f"mka:open:{m.id}")])

    matn += "🟢 e'lon qilingan · ⚪️ yopiq"
    qatorlar.append([InlineKeyboardButton(text="➕ Yangi mock (kalit bilan)",
                                          callback_data="mka:new")])
    if edit:
        try:
            await message.edit_text(matn, reply_markup=_kb(qatorlar))
            return
        except Exception:
            pass
    await message.answer(matn, reply_markup=_kb(qatorlar))


@router.callback_query(F.data.startswith("mka:open:"))
async def cb_open(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await _kartochka(callback, session, int(callback.data.split(":")[2]))


async def _kartochka(callback: CallbackQuery, session, mock_id: int):
    m = await store.mock_ol(session, mock_id)
    if not m:
        await callback.answer("Topilmadi", show_alert=True)
        return

    statistika = (await session.execute(
        select(func.count(), func.avg(MockAttempt.ball), func.max(MockAttempt.ball))
        .where(MockAttempt.mock_id == m.id, MockAttempt.is_finished == True)
    )).one()
    soni, ortacha, eng = statistika

    matn = (
        f"📄 <b>{_h(m.name)}</b>\n"
        f"<code>{_h(m.slug)}</code> · v{m.version} · {_h(m.difficulty)}\n\n"
        f"Topshiriq: {m.question_count} · jami ball: {m.total_ball:g}\n"
        f"Vaqt chegarasi: {m.time_limit_min} daqiqa\n\n"
        f"<b>Sozlamalar</b>\n"
        f"• Holat: {'🟢 e‘lon qilingan' if m.is_published else '⚪️ yopiq'}\n"
        f"• Vaqt: {REJIM_NOMI.get(m.timer_mode)}\n"
        f"• Ishlash usuli: {REJIM_NOMI.get(m.entry_mode)}\n"
        f"• Testga kirish: {REJIM_NOMI.get(m.access_level)}\n"
        f"• To'liq tahlil: {REJIM_NOMI.get(m.analysis_level)}\n"
        f"• Urinish chegarasi: {m.max_attempts or 'cheksiz'}\n"
        f"• Kirish kodi: {('<code>' + _h(m.code) + '</code>') if m.code else 'yo‘q'}\n"
        f"• Natija: {REJIM_NOMI.get(m.result_mode or 'instant')}"
        f"{' · yopilgan ' + m.closed_at.strftime('%d.%m %H:%M') if m.closed_at else ''}\n"
        f"• Natija guruhi: {('<code>' + _h(m.result_chat) + '</code>') if m.result_chat else 'belgilanmagan'}\n\n"
        f"<b>Natijalar</b>\n"
        f"• Yakunlangan urinish: {soni or 0}\n"
    )
    if soni:
        matn += f"• O'rtacha ball: {round(ortacha or 0, 1):g} · eng yuqori: {round(eng or 0, 1):g}\n"

    qatorlar = [
        [InlineKeyboardButton(
            text="⚪️ Yopish" if m.is_published else "🟢 E'lon qilish",
            callback_data=f"mka:set:{m.id}:is_published")],
        [InlineKeyboardButton(
            text=f"Vaqt: {REJIM_NOMI.get(m.timer_mode)} → almashtirish",
            callback_data=f"mka:set:{m.id}:timer_mode")],
        [InlineKeyboardButton(
            text=f"Usul: {REJIM_NOMI.get(m.entry_mode)} → almashtirish",
            callback_data=f"mka:set:{m.id}:entry_mode")],
        [InlineKeyboardButton(
            text=f"Kirish: {REJIM_NOMI.get(m.access_level)} → almashtirish",
            callback_data=f"mka:set:{m.id}:access_level")],
        [InlineKeyboardButton(
            text=f"Tahlil: {REJIM_NOMI.get(m.analysis_level)} → almashtirish",
            callback_data=f"mka:set:{m.id}:analysis_level")],
        [InlineKeyboardButton(
            text=f"Urinish chegarasi: {m.max_attempts or '∞'} → o'zgartirish",
            callback_data=f"mka:set:{m.id}:max_attempts")],
        [InlineKeyboardButton(
            text=f"🔑 Kod: {m.code or 'yo‘q'} → o'zgartirish",
            callback_data=f"mka:kodtahrir:{m.id}")],
        [InlineKeyboardButton(
            text=f"Natija: {REJIM_NOMI.get(m.result_mode or 'instant')} → almashtirish",
            callback_data=f"mka:set:{m.id}:result_mode")],
        [InlineKeyboardButton(
            text=f"📣 Natija guruhi: {m.result_chat or 'belgilanmagan'}",
            callback_data=f"mka:guruh:{m.id}")],
        [InlineKeyboardButton(
            text="🏁 Testni yopish va natijani e'lon qilish",
            callback_data=f"mka:yop:{m.id}")],
        [InlineKeyboardButton(
            text="🔑 Kalitni kiritish / almashtirish",
            callback_data=f"mka:kalit:{m.id}")],
        [InlineKeyboardButton(text="📊 Natijalar matritsasi",
                              callback_data=f"mka:matritsa:{m.id}")],
        [InlineKeyboardButton(text="📥 Excel: natijalar",
                              callback_data=f"mka:excel:{m.id}")],
        [InlineKeyboardButton(text="👥 Qatnashchilar",
                              callback_data=f"mka:users:{m.id}:0")],
        [InlineKeyboardButton(text="⬅️ Ro'yxat", callback_data="mka:list")],
    ]

    try:
        await callback.message.edit_text(matn, reply_markup=_kb(qatorlar))
    except Exception:
        await callback.message.answer(matn, reply_markup=_kb(qatorlar))
    await callback.answer()


# Har sozlama uchun qiymatlar aylanasi — tugma bosilganda keyingisiga o'tadi
AYLANA = {
    "timer_mode": ["timed", "untimed"],
    "entry_mode": ["both", "solve", "submit"],
    "access_level": ["free", "premium"],
    "analysis_level": ["premium", "free"],
    "result_mode": ["instant", "after_close"],
    "max_attempts": [0, 1, 2, 3, 5],
}


@router.callback_query(F.data.startswith("mka:set:"))
async def cb_set(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    _, _, mock_id_s, maydon = callback.data.split(":")
    m = await store.mock_ol(session, int(mock_id_s))
    if not m:
        await callback.answer("Topilmadi", show_alert=True)
        return

    if maydon == "is_published":
        m.is_published = not m.is_published
        xabar = "🟢 E'lon qilindi" if m.is_published else "⚪️ Yopildi"
    else:
        aylana = AYLANA[maydon]
        joriy = getattr(m, maydon)
        try:
            keyingi = aylana[(aylana.index(joriy) + 1) % len(aylana)]
        except ValueError:
            keyingi = aylana[0]
        setattr(m, maydon, keyingi)
        xabar = f"✓ {REJIM_NOMI.get(keyingi, keyingi)}"

    await session.commit()
    await callback.answer(xabar)
    await _kartochka(callback, session, m.id)


# ===========================================================================
# Qo'lda mock yaratish — fan tanlanadi, kalit bitta xabarda kiritiladi
# ===========================================================================
# Nega kerak. Mock qurish quvuri (`tools/mocktest/`) savol bankasidan
# variant yig'adi — bu kuchli, lekin sekin va faqat bankdagi fanlar uchun.
# Amalda esa tayyor test allaqachon bor: o'qituvchining o'z varianti,
# vebinar ishi, boshqa markaz testi. Unga kerak bo'lgani — javob kaliti.
# Shuning uchun bu yerda mock KALITDAN yaratiladi: savollar PDF da qoladi,
# bot javobni tekshiradi va tahlil beradi.


@router.callback_query(F.data == "mka:new")
async def cb_new(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    # HAMMA fan ko'rsatiladi, nofaollari ham. Mock kaliti fanning o'quv
    # kontentiga bog'liq emas — fizika yoki tarix mockini kontentdan
    # ancha oldin e'lon qilish mumkin. Nofaol fan ⚪️ bilan belgilanadi.
    fanlar = (await session.execute(
        select(Subject).order_by(Subject.order)
    )).scalars().all()
    if not fanlar:
        await callback.answer("Bazada fan yo'q", show_alert=True)
        return

    await state.set_state(MockYarat.fan)
    await callback.message.answer(
        "➕ <b>Yangi mock</b>\n\n"
        "Bu mock <b>kalit asosida</b> ishlaydi: savollar PDF da qoladi, "
        "bot javoblarni tekshiradi.\n\n"
        "1/5 — <b>Qaysi fan?</b>\n"
        "<i>Fan javob varaqasidagi klaviaturani belgilaydi: matematika va "
        "fizikada formulali, boshqalarida oddiy matn.</i>",
        reply_markup=_kb([
            [InlineKeyboardButton(
                text=f"{s.icon or '📘'} {s.name_uz_lat}"
                     f"{'' if s.is_active else ' ⚪️'}",
                callback_data=f"mka:nf:{s.id}")]
            for s in fanlar
        ] + [[InlineKeyboardButton(text="✖️ Bekor", callback_data="mka:list")]]),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("mka:nf:"), MockYarat.fan)
async def cb_new_fan(callback: CallbackQuery, state: FSMContext, session, user: User):
    subject_id = int(callback.data.split(":")[2])
    fan = (await session.execute(
        select(Subject).where(Subject.id == subject_id))).scalar_one_or_none()
    await state.update_data(subject_id=subject_id,
                            fan_nomi=fan.name_uz_lat if fan else "?")
    await state.set_state(MockYarat.nom)
    await callback.message.answer(
        f"✅ Fan: <b>{_h(fan.name_uz_lat if fan else '?')}</b>\n\n"
        "2/5 — <b>Mock nomini yozing.</b>\n"
        "<i>Masalan: «MS MOCK 3 — Sonlar va algebra»</i>")
    await callback.answer()


@router.message(MockYarat.nom, F.text)
async def msg_nom(message: Message, state: FSMContext, session, user: User):
    nom = message.text.strip()[:128]
    if len(nom) < 3:
        await message.answer("Nomni to'liqroq yozing.")
        return
    await state.update_data(nom=nom)
    await state.set_state(MockYarat.struktura)
    await message.answer(
        f"✅ Nom: <b>{_h(nom)}</b>\n\n"
        "3/5 — <b>Test tuzilmasi</b>",
        reply_markup=_kb([
            [InlineKeyboardButton(text="🎓 Rasmiy MS (45 topshiriq, 100 ball)",
                                  callback_data="mka:st:ms")],
            [InlineKeyboardButton(text="✍️ Erkin tuzilma",
                                  callback_data="mka:st:erkin")],
        ]))


@router.callback_query(F.data == "mka:st:ms", MockYarat.struktura)
async def cb_struktura_ms(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.update_data(struktura=store.MS_STRUKTURA, vaqt=150)
    await _kod_sora(callback.message, state)
    await callback.answer()


@router.callback_query(F.data == "mka:st:erkin", MockYarat.struktura)
async def cb_struktura_erkin(callback: CallbackQuery, state: FSMContext, session, user: User):
    await callback.message.answer(
        "Yopiq va ochiq savollar sonini yozing.\n\n"
        "Masalan: <code>30 5</code> — 30 ta yopiq (A–D) + 5 ta ochiq savol.\n"
        "Faqat yopiq bo'lsa: <code>45 0</code>\n\n"
        "<i>Ball teng taqsimlanadi; kerak bo'lsa keyin o'zgartiriladi.</i>")
    await callback.answer()


@router.message(MockYarat.struktura, F.text)
async def msg_struktura(message: Message, state: FSMContext, session, user: User):
    raqamlar = [int(x) for x in message.text.replace(",", " ").split() if x.isdigit()]
    if len(raqamlar) < 1:
        await message.answer("Ikki son yozing: yopiq va ochiq savollar soni.")
        return
    yopiq = raqamlar[0]
    ochiq = raqamlar[1] if len(raqamlar) > 1 else 0
    if not (1 <= yopiq + ochiq <= 200):
        await message.answer("Savollar soni 1 dan 200 gacha bo'lsin.")
        return

    struktura = store.struktura_yasa(yopiq, ochiq)
    await state.update_data(struktura=struktura, vaqt=max(30, (yopiq + ochiq) * 3))
    await _kod_sora(message, state)


async def _kod_sora(message: Message, state: FSMContext):
    data = await state.get_data()
    jami = len(data["struktura"])
    await state.set_state(MockYarat.kod)
    await message.answer(
        f"✅ Tuzilma: <b>{jami} topshiriq</b>\n\n"
        "4/5 — <b>Kirish kodi.</b>\n"
        "O'quvchi shu kodni yozib javob varaqasiga kiradi — kodni PDF bilan "
        "birga kanalga tashlaysiz.\n\n"
        "Kodni yozing (masalan <code>275</code>) yoki avtomatik tanlansin:",
        reply_markup=_kb([
            [InlineKeyboardButton(text="🎲 Avtomatik kod", callback_data="mka:kod:auto")],
        ]))


@router.callback_query(F.data == "mka:kod:auto", MockYarat.kod)
async def cb_kod_auto(callback: CallbackQuery, state: FSMContext, session, user: User):
    # Kod inson yodida qoladigan bo'lsin: uch xonali, bandlari o'tkaziladi
    kod = None
    for nomzod in range(100, 1000):
        if not await store.kod_band(session, str(nomzod)):
            kod = str(nomzod)
            break
    if kod is None:
        await callback.answer("Bo'sh kod topilmadi", show_alert=True)
        return
    await state.update_data(kod=kod)
    await _kalit_sora(callback.message, state)
    await callback.answer()


@router.message(MockYarat.kod, F.text)
async def msg_kod(message: Message, state: FSMContext, session, user: User):
    kod = message.text.strip().upper()[:16]
    if not kod.isalnum():
        await message.answer("Kod faqat harf va raqamdan iborat bo'lsin.")
        return
    if await store.kod_band(session, kod):
        await message.answer(f"<code>{_h(kod)}</code> band — boshqa kod yozing.")
        return
    await state.update_data(kod=kod)
    await _kalit_sora(message, state)


async def _kalit_sora(message: Message, state: FSMContext):
    """Kalit so'raladigan ekran — namuna bilan.

    Namuna ataylab to'liq: admin uni nusxa olib, ustiga o'z javoblarini
    yozishi mumkin. Qisqa ko'rsatma («1A 2B shaklida yozing») amalda
    yetmaydi — ochiq savol qanday yozilishi baribir savol bo'lib qoladi.
    """
    data = await state.get_data()
    struktura = data["struktura"]
    yopiq = [i + 1 for i, (k, _b) in enumerate(struktura) if k in ("Y-1", "Y-2")]
    ochiq = [i + 1 for i, (k, _b) in enumerate(struktura) if k == "O"]

    matn = (
        f"\u2705 Kod: <code>{data['kod']}</code>\n\n"
        "5/5 — <b>Javoblar kalitini bitta xabarda yuboring.</b>\n\n"
    )

    # Namunani aynan shu mockning tuzilmasi bo'yicha yasaymiz
    namuna = []
    if yopiq:
        harflar = "ABCD"
        qator = []
        for n in yopiq[:12]:
            qator.append(f"{n}{harflar[(n - 1) % 4]}")
        namuna.append(" ".join(qator) + (" …" if len(yopiq) > 12 else ""))
    if ochiq:
        for n in ochiq[:2]:
            namuna.append(f"{n}a) 3; {n}b) 4/pi")
        if len(ochiq) > 2:
            namuna.append("…")

    matn += "<b>Namuna:</b>\n<pre>" + _h("\n".join(namuna)) + "</pre>\n"

    matn += (
        f"\n<b>Yopiq savollar ({len(yopiq)} ta)</b>\n"
        "\u2022 <code>1A 2B 3C</code> — eng qisqa\n"
        "\u2022 <code>1-A, 2) B, 3. C</code> — ajratgichlar erkin\n"
        "\u2022 <code>ABCABC…</code> — faqat harflar, pozitsiya bo'yicha\n"
    )
    if any(k == "Y-2" for k, _b in struktura):
        matn += "\u2022 Moslashtirish savollarida <code>A</code>–<code>F</code> ham bo'ladi\n"

    if ochiq:
        matn += (
            f"\n<b>Ochiq savollar ({len(ochiq)} ta)</b>\n"
            f"\u2022 <code>{ochiq[0]}a) 3; {ochiq[0]}b) 4/pi</code>\n"
            "\u2022 Bo'lak harfi (a/b) <b>shart</b> — usiz qaysi savol ekani noaniq\n"
            "\u2022 Javob erkin yozuvda: <code>4/pi</code>, <code>4/\u03c0</code>, "
            "<code>sqrt(3)/2</code>, <code>[-3;-2] va [2;3]</code>\n"
        )

    matn += ("\nHammasini bitta xabarga yozing. Yuborganingizdan keyin "
             "jadval ko'rsataman — tekshirib tasdiqlaysiz.")

    await state.set_state(MockYarat.kalit)
    await message.answer(matn)


@router.message(MockYarat.kalit, F.text)
async def msg_kalit(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    struktura = data["struktura"]
    kalitlar = me.kalitlarni_ajrat(message.text)

    toliq, yetishmaydi = [], []
    for slot_no, (kind, _ball) in enumerate(struktura, 1):
        if me.kalitni_yig(kalitlar, slot_no, kind):
            toliq.append(slot_no)
        else:
            yetishmaydi.append(slot_no)
    ortiqcha = sorted({s for s, _p in kalitlar} - set(range(1, len(struktura) + 1)))

    if not toliq:
        await message.answer(
            "❌ Hech bir javob o'qilmadi.\n\n"
            "Yozuv shakli: <code>1A 2B 3C</code> yoki <code>ABCD…</code>\n"
            "Ochiq savol: <code>36a) 3; 36b) 4/pi</code>")
        return

    await state.update_data(kalit_matni=message.text)

    matn = (f"📋 <b>Kalit o'qildi</b>\n\n"
            f"✅ To'ldirilgan: <b>{len(toliq)}</b>/{len(struktura)}\n")
    if yetishmaydi:
        matn += (f"⬜ Yetishmaydi: <b>{len(yetishmaydi)}</b> — "
                 f"{', '.join(map(str, yetishmaydi[:25]))}"
                 f"{' …' if len(yetishmaydi) > 25 else ''}\n")
    if ortiqcha:
        matn += (f"⚠️ Tuzilmadan tashqari raqamlar: {', '.join(map(str, ortiqcha[:15]))}\n")

    matn += "\n<b>Birinchi 10 ta javob:</b>\n"
    for slot_no, (kind, _ball) in list(enumerate(struktura, 1))[:10]:
        qiymat = me.kalitni_yig(kalitlar, slot_no, kind) or "—"
        matn += f"  {slot_no}. {_h(qiymat)}\n"

    if yetishmaydi:
        matn += ("\n⚠️ Yetishmagan savollar <b>bo'sh kalit</b> bilan saqlanadi — "
                 "ular hech kimga ball bermaydi. Kalitni to'liq yuborib qayta "
                 "urinsangiz ham bo'ladi.")

    await message.answer(matn, reply_markup=_kb([
        [InlineKeyboardButton(text="✅ Saqlash", callback_data="mka:save")],
        [InlineKeyboardButton(text="🔁 Kalitni qayta yozish", callback_data="mka:retry")],
        [InlineKeyboardButton(text="✖️ Bekor", callback_data="mka:cancel")],
    ]))


@router.callback_query(F.data == "mka:retry", MockYarat.kalit)
async def cb_retry(callback: CallbackQuery, state: FSMContext, session, user: User):
    await callback.message.answer("Kalitni qaytadan yuboring:")
    await callback.answer()


@router.callback_query(F.data == "mka:cancel")
async def cb_cancel(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    await callback.message.answer("✖️ Bekor qilindi.")
    await callback.answer()


@router.callback_query(F.data == "mka:save", MockYarat.kalit)
async def cb_save(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    data = await state.get_data()
    mock = await store.mock_yarat(
        session,
        nom=data["nom"],
        subject_id=data["subject_id"],
        struktura=data["struktura"],
        kalitlar=me.kalitlarni_ajrat(data["kalit_matni"]),
        kod=data["kod"],
        vaqt_daqiqa=data.get("vaqt", 150),
        yaratuvchi=user.id,
    )
    await state.clear()

    await callback.message.answer(
        f"✅ <b>{_h(mock.name)}</b> yaratildi.\n"
        f"📊 {mock.question_count} topshiriq · {mock.total_ball:g} ball\n\n"
        + await _kod_elon_matni(callback.message, mock.code or "")
        + "\n\nHozir u <b>yopiq</b> — sozlamalarni ko'rib chiqib, o'zingiz e'lon qilasiz.")
    await _kartochka(callback, session, mock.id)


# ===========================================================================
# Qatnashchilar — to'liq ro'yxat
# ===========================================================================

SAHIFA = 15


@router.callback_query(F.data.startswith("mka:users:"))
async def cb_users(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    bolaklar = callback.data.split(":")
    mock_id = int(bolaklar[2])
    sahifa = int(bolaklar[3]) if len(bolaklar) > 3 else 0

    mock = await store.mock_ol(session, mock_id)
    royxat = await store.qatnashchilar(session, mock_id)
    if not royxat:
        await callback.answer("Hali hech kim yakunlamagan", show_alert=True)
        return

    boshi = sahifa * SAHIFA
    kesim = royxat[boshi:boshi + SAHIFA]

    ortacha = sum(q["ball"] for q in royxat) / len(royxat)
    matn = (
        f"👥 <b>{_h(mock.name)} — QATNASHCHILAR</b>\n"
        f"Jami: <b>{len(royxat)}</b> urinish · o'rtacha ball: <b>{ortacha:.1f}</b>\n\n"
    )
    for q in kesim:
        vaqt = q["yakunlagan"].strftime("%d.%m %H:%M") if q["yakunlagan"] else "—"
        matn += (
            f"<b>{q['orin']}. {_h(q['ism'][:22])}</b>"
            f"{' ⏰' if q['vaqt_tugadi'] else ''}\n"
            f"   💯 {q['ball']:g} ball ({q['percent']:g}%) · {q['daraja']}\n"
            f"   ✅ {q['togri']} · ❌ {q['xato']} · ⬜ {q['bosh']}\n"
            f"   ⏱ {q['sekund'] // 60}:{q['sekund'] % 60:02d} · 📅 {vaqt}\n"
            f"   📱 <code>{_h(q['telefon'])}</code> · "
            f"<a href=\"tg://user?id={q['tg_id']}\">yozish</a>\n"
        )

    nav = []
    if sahifa > 0:
        nav.append(InlineKeyboardButton(text="⬅️",
                                        callback_data=f"mka:users:{mock_id}:{sahifa - 1}"))
    if boshi + SAHIFA < len(royxat):
        nav.append(InlineKeyboardButton(text="➡️",
                                        callback_data=f"mka:users:{mock_id}:{sahifa + 1}"))
    qatorlar = [nav] if nav else []
    qatorlar.append([InlineKeyboardButton(
        text="📄 Javoblar (batafsil)", callback_data=f"mka:ans:{kesim[0]['urinish_id']}")])
    qatorlar.append([InlineKeyboardButton(text="⬅️ Mock kartochkasi",
                                          callback_data=f"mka:open:{mock_id}")])

    await callback.message.answer(matn, reply_markup=_kb(qatorlar),
                                  disable_web_page_preview=True)
    await callback.answer()


@router.callback_query(F.data.startswith("mka:ans:"))
async def cb_javoblar(callback: CallbackQuery, session, user: User):
    """Bitta qatnashchining har savol bo'yicha javobi — qachon, nima, to'g'rimi."""
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    attempt_id = int(callback.data.split(":")[2])
    urinish = await store.urinish_ol(session, attempt_id)
    if urinish is None:
        await callback.answer("Topilmadi", show_alert=True)
        return

    kimdir = (await session.execute(
        select(User).where(User.id == urinish.user_id))).scalar_one_or_none()
    javoblar = await store.qatnashchi_javoblari(session, attempt_id)

    belgi = {"togri": "✅", "xato": "❌", "bosh": "⬜"}
    matn = (f"📄 <b>{_h((kimdir.first_name if kimdir else '?') or '?')}</b> — "
            f"{urinish.ball:g} ball\n"
            "<code>№    javob      kalit      vaqt</code>\n")
    for j in javoblar:
        vaqt = j["vaqt"].strftime("%H:%M:%S") if j["vaqt"] else "—"
        matn += (f"{belgi[j['holat']]} <code>{j['belgi']:<4}"
                 f"{_h(str(j['javob'])[:10]):<11}"
                 f"{_h(str(j['kalit'])[:10]):<11}{vaqt}</code>\n")

    # Telegram xabari 4096 belgidan oshmasin
    for bolak in [matn[i:i + 3800] for i in range(0, len(matn), 3800)]:
        await callback.message.answer(bolak)
    await callback.answer()


# --- Mavjud mockning kirish kodi -----------------------------------------
# Quvur bilan qurilgan mocklarda kod yo'q — kanalga tashlashdan oldin
# admin shu yerdan beradi.

@router.callback_query(F.data.startswith("mka:kodtahrir:"))
async def cb_kod_tahrir(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    mock_id = int(callback.data.split(":")[2])
    await state.set_state(KodTahrir.kutilmoqda)
    await state.update_data(mock_id=mock_id)
    await callback.message.answer(
        "🔑 Yangi kodni yozing (masalan <code>275</code>).\n"
        "Kodni o'chirish uchun: <code>-</code>")
    await callback.answer()


@router.message(KodTahrir.kutilmoqda, F.text)
async def msg_kod_tahrir(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    m = await store.mock_ol(session, data["mock_id"])
    if not m:
        await state.clear()
        return

    xom = message.text.strip().upper()[:16]
    if xom == "-":
        m.code = None
        await session.commit()
        await state.clear()
        await message.answer("✅ Kod o'chirildi — mock faqat ro'yxatdan ochiladi.")
        return

    if not xom.isalnum():
        await message.answer("Kod faqat harf va raqamdan iborat bo'lsin.")
        return
    if await store.kod_band(session, xom, bundan_tashqari=m.id):
        await message.answer(f"<code>{_h(xom)}</code> band — boshqa kod yozing.")
        return

    m.code = xom
    await session.commit()
    await state.clear()
    await message.answer(await _kod_elon_matni(message, xom))


async def _kod_elon_matni(message: Message, kod: str) -> str:
    """Kanalga qo'yish uchun tayyor matn — havola va kod birga.

    Havola afzal: bosildi va test ochildi, kodni yozish shart emas.
    Kod esa havola ishlamagan holat uchun (post ko'chirilgan, havola
    kesilgan) zaxira yo'l bo'lib qoladi.
    """
    me_bot = await message.bot.get_me()
    havola = f"https://t.me/{me_bot.username}?start=mock{kod}"
    return (
        f"✅ Kod: <code>{_h(kod)}</code>\n\n"
        "<b>Kanalga qo'yish uchun:</b>\n"
        f"🔗 <code>{_h(havola)}</code>\n\n"
        "<i>«Javoblarni tekshirish uchun havolani bosing — yoki botga "
        f"<b>{_h(kod)}</b> deb yozing»</i>"
    )


# ===========================================================================
# Testni yopish va natijani e'lon qilish
# ===========================================================================
# Nega alohida qadam. `result_mode = 'after_close'` bo'lganda o'quvchi
# yakunlashi bilan faqat **ballini** ko'radi. Tahlil, xarita va reyting
# yopilgandan keyin ochiladi — hamma bir vaqtda ishlab, natija birdan
# e'lon qilinsin. Jonli mock kunining butun mazmuni shu.


@router.callback_query(F.data.startswith("mka:guruh:"))
async def cb_guruh(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.set_state(GuruhTahrir.kutilmoqda)
    await state.update_data(mock_id=int(callback.data.split(":")[2]))
    await callback.message.answer(
        "📣 <b>Natija qaysi guruhga yuborilsin?</b>\n\n"
        "Guruh yoki kanal manzilini yozing: <code>@kanal_nomi</code> "
        "yoki raqamli id (<code>-1001234567890</code>).\n\n"
        "Bot o'sha yerda <b>admin</b> bo'lishi kerak.\n"
        "O'chirish uchun: <code>-</code>")
    await callback.answer()


@router.message(GuruhTahrir.kutilmoqda, F.text)
async def msg_guruh(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    m = await store.mock_ol(session, data["mock_id"])
    if not m:
        await state.clear()
        return

    xom = message.text.strip()
    if xom == "-":
        m.result_chat = None
        await session.commit()
        await state.clear()
        await message.answer("✅ Guruh o'chirildi.")
        return

    # Darhol tekshiramiz: yozib bo'lmaydigan manzilni saqlash ma'nosiz —
    # xato test yopilgan paytda, eng noqulay daqiqada chiqardi.
    try:
        sinov = await message.bot.send_message(
            xom, "✅ Bu guruh mock natijalari uchun belgilandi.")
        await message.bot.delete_message(sinov.chat.id, sinov.message_id)
    except Exception as e:
        await message.answer(
            f"❌ Bu manzilga yozib bo'lmadi: <code>{_h(str(e)[:150])}</code>\n\n"
            "Bot guruhda admin ekanini tekshiring.")
        return

    m.result_chat = xom
    await session.commit()
    await state.clear()
    await message.answer(f"✅ Natija guruhi: <code>{_h(xom)}</code>")


@router.callback_query(F.data.startswith("mka:yop:"))
async def cb_yop(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    m = await store.mock_ol(session, int(callback.data.split(":")[2]))
    if not m:
        await callback.answer("Topilmadi", show_alert=True)
        return

    await callback.answer("Yakunlanmoqda…")
    yakunlandi = await store.testni_yop(session, m)

    jadval = await store.reyting(session, m.id, limit=0)
    matn = store.reyting_matni(m, jadval, len(jadval))

    # 1) Guruhga
    guruh_holati = "guruh belgilanmagan"
    if m.result_chat:
        try:
            await callback.bot.send_message(m.result_chat, matn)
            guruh_holati = f"{m.result_chat} ga yuborildi"
        except Exception as e:
            guruh_holati = f"yuborilmadi: {str(e)[:100]}"

    # 2) Qatnashchilarga — natija ochilgani haqida
    xabar_berildi = 0
    for q in jadval:
        tg_id = (await session.execute(
            select(User.tg_user_id).where(User.id == q["user_id"]))).scalar_one_or_none()
        if not tg_id:
            continue
        try:
            await callback.bot.send_message(
                tg_id,
                f"📢 <b>{_h(m.name)}</b> yakunlandi.\n\n"
                + (f"Sizning natijangiz: <b>{q['t_ball']:g} T-ball</b> · "
                   f"<b>{q['daraja']}</b> · "
                   if q.get("t_ball") is not None
                   else f"Sizning natijangiz: <b>{q.get('togri', 0)}</b> ta "
                        f"to'g'ri javob · ")
                + f"{q['orin']}-o'rin ({len(jadval)} qatnashchi ichida)\n\n"
                "To'liq tahlil endi ochiq 👇",
                reply_markup=_kb([
                    [InlineKeyboardButton(
                        text="📕 Xatolar va to'g'ri javoblar",
                        callback_data=f"mk:r:{q['urinish_id']}:xatolar")],
                    [InlineKeyboardButton(
                        text="📊 Natijamni ko'rish",
                        callback_data=f"mk:r:{q['urinish_id']}:xarita")],
                ]))
            xabar_berildi += 1
        except Exception:
            pass          # bloklagan yoki chatni o'chirgan foydalanuvchi

    await callback.message.answer(
        f"🏁 <b>{_h(m.name)}</b> yopildi.\n\n"
        f"• Majburiy yakunlangan urinish: {yakunlandi}\n"
        f"• Jadvalda: {len(jadval)} qatnashchi\n"
        f"• Guruh: {_h(guruh_holati)}\n"
        f"• Xabar berildi: {xabar_berildi} kishiga\n\n"
        "Natijalar hamma uchun ochildi.")

    # 3) Adminga matritsa. Yopish — hammasi hisoblanadigan yagona nuqta,
    # shuning uchun jadval qo'lda so'ralishini kutmasdan shu yerda
    # yuboriladi: «Umumiy» varag'i qatnashchilar bo'yicha, «Savol kesimi»
    # esa qatorlar qatnashchilar, ustunlar topshiriqlar — ya'ni kim
    # qayerda xato qilgani bir qarashda ko'rinadi.
    if jadval:
        await _matritsa_yubor(callback, session, m)

    await _kartochka(callback, session, m.id)


async def _matritsa_yubor(callback: CallbackQuery, session, m) -> None:
    """Natijalar matritsasi: avval rasm, keyin Excel.

    Rasm ko'rish uchun — suhbatning o'zida ochiladi, telefonda ham
    o'qiladi. Excel ishlash uchun — saralash, filtr, jurnalga ko'chirish.
    Rasm chizilmasa (serverda shrift yo'q, qatnashchi yo'q) Excel baribir
    yuboriladi: admin natijasiz qolmasin.
    """
    from aiogram.types import BufferedInputFile
    from bot.services import mock_excel, mock_matritsa

    try:
        rasm = await mock_matritsa.yasa(session, m)
        if rasm:
            await callback.message.answer_photo(
                BufferedInputFile(rasm, filename=mock_matritsa.fayl_nomi(m)),
                caption=("📊 <b>Natijalar matritsasi</b>\n"
                         "Qatorlar — qatnashchilar, ustunlar — topshiriqlar.\n"
                         "Pastki qator: har topshiriqni to'g'ri ishlaganlar "
                         "foizi (50 % dan pasti qizil)."))
    except Exception as e:
        await callback.message.answer(
            f"⚠️ Matritsa rasmi chizilmadi: {_h(str(e)[:150])}")

    try:
        baytlar = await mock_excel.yasa(session, m)
        await callback.message.answer_document(
            BufferedInputFile(baytlar, filename=mock_excel.fayl_nomi(m)),
            caption="📥 Excel — saralash va jurnalga ko'chirish uchun")
    except Exception as e:
        await callback.message.answer(
            f"⚠️ Excel yasalmadi: {_h(str(e)[:150])}")


@router.callback_query(F.data.startswith("mka:matritsa:"))
async def cb_matritsa(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    m = await store.mock_ol(session, int(callback.data.split(":")[2]))
    if not m:
        await callback.answer("Topilmadi", show_alert=True)
        return
    if not await store.qatnashchilar(session, m.id):
        await callback.answer("Hali hech kim yakunlamagan", show_alert=True)
        return

    await callback.answer("Chizilmoqda…")
    await _matritsa_yubor(callback, session, m)


# ===========================================================================
# Excel eksport
# ===========================================================================

@router.callback_query(F.data.startswith("mka:excel:"))
async def cb_excel(callback: CallbackQuery, session, user: User):
    """Natijalarni .xlsx qilib yuboradi.

    Botdagi ro'yxat ko'rish uchun, Excel esa ishlash uchun: saralash,
    filtr, jurnalga ko'chirish, ota-onaga yuborish.
    """
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    m = await store.mock_ol(session, int(callback.data.split(":")[2]))
    if not m:
        await callback.answer("Topilmadi", show_alert=True)
        return

    qatnashchilar = await store.qatnashchilar(session, m.id)
    if not qatnashchilar:
        await callback.answer("Hali hech kim yakunlamagan", show_alert=True)
        return

    await callback.answer("Tayyorlanmoqda…")
    from aiogram.types import BufferedInputFile
    from bot.services import mock_excel

    try:
        baytlar = await mock_excel.yasa(session, m)
    except Exception as e:
        await callback.message.answer(f"Excel yasalmadi: <code>{_h(str(e)[:200])}</code>")
        return

    await callback.message.answer_document(
        BufferedInputFile(baytlar, filename=mock_excel.fayl_nomi(m)),
        caption=(f"📥 <b>{_h(m.name)}</b> — natijalar\n"
                 f"Qatnashchilar: {len(qatnashchilar)} ta\n\n"
                 "1-varaq: umumiy jadval · 2-varaq: savol kesimi "
                 "(oxirgi qator — har savolni to'g'ri ishlaganlar foizi)"))


# ===========================================================================
# Mavjud mockning kalitini kiritish/almashtirish
# ===========================================================================
# Kalit sehrgarda faqat yaratish paytida so'ralardi. Amalda esa mock
# ko'pincha kalitsiz tayyorlanadi (savollar PDF'dan kesiladi, kalit esa
# keyinroq keladi) yoki kalitda xato topiladi.


@router.callback_query(F.data.startswith("mka:kalit:"))
async def cb_kalit_tahrir(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    mock_id = int(callback.data.split(":")[2])
    m = await store.mock_ol(session, mock_id)
    if not m:
        await callback.answer("Topilmadi", show_alert=True)
        return

    items = await store.slotlar(session, m.id)
    bosh = [it.slot_no for it in items if not (it.answer_key or "").strip()]
    ochiq = [it.slot_no for it in items if it.test_kind == "O"]

    await state.set_state(KalitTahrir.kutilmoqda)
    await state.update_data(mock_id=mock_id)

    matn = (
        f"\U0001f511 <b>{_h(m.name)}</b> — kalit\n\n"
        f"Topshiriqlar: {len(items)} ta · kalitsiz: <b>{len(bosh)}</b> ta\n\n"
        "<b>Yozuv shakli:</b>\n"
        "<code>1A 2B 3C 4D …</code>  yoki faqat harflar: <code>ABCD…</code>\n"
    )
    if ochiq:
        matn += (f"Ochiq savollar: <code>{ochiq[0]}a) 3; "
                 f"{ochiq[0]}b) 4/pi</code>\n")
    matn += ("\nHammasini bitta xabarda yuboring. "
             "Eski kalit to'liq almashtiriladi.")

    await callback.message.answer(matn)
    await callback.answer()


@router.message(KalitTahrir.kutilmoqda, F.text)
async def msg_kalit_tahrir(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    m = await store.mock_ol(session, data["mock_id"])
    if not m:
        await state.clear()
        return

    kalitlar = me.kalitlarni_ajrat(message.text)
    if not kalitlar:
        await message.answer(
            "\u274c Hech bir javob o'qilmadi.\n"
            "Namuna: <code>1A 2B 3C</code> yoki <code>ABCD…</code>")
        return

    toldirilgan = await store.kalitni_yangila(session, m, kalitlar)
    items = await store.slotlar(session, m.id)
    bosh = [it.slot_no for it in items if not (it.answer_key or "").strip()]

    await state.clear()
    matn = f"\u2705 Kalit yozildi: <b>{toldirilgan}</b>/{len(items)}\n"
    if bosh:
        matn += (f"\u2b1c Kalitsiz qolgan: {', '.join(map(str, bosh[:25]))}"
                 f"{' …' if len(bosh) > 25 else ''}\n\n"
                 "\u26a0\ufe0f Kalitsiz topshiriq hech kimga ball bermaydi.")
    else:
        matn += "\nHamma topshiriq kalitli — mockni e'lon qilsa bo'ladi."

    await message.answer(matn)
    await message.answer(
        f"\U0001f4c4 <b>{_h(m.name)}</b> — sozlamalarga qaytish:",
        reply_markup=_kb([[InlineKeyboardButton(
            text="\u2699\ufe0f Mock sozlamalari",
            callback_data=f"mka:open:{m.id}")]]))
