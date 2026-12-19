# -*- coding: utf-8 -*-
"""🎓 Milliy Sertifikat mock testi — rasmiy format, to'liq tahlil bilan.

Bu oqim raqobatchi botlardan uch narsa bilan farq qiladi:

1. **Hech qanday javob oldindan tanlanmagan.** Javobsiz pozitsiya
   natijada ⬜ bo'lib qoladi va "noto'g'ri" deb sanalmaydi.
2. **Ball rasmiy og'irlikdan** hisoblanadi (1,3 / 2,2 / 1,5+1,7 = 100,0),
   shundan sertifikat darajasi (A+/A/B/C) chiqadi.
3. **Yakunlashdan oldin ko'rib chiqish** — nechta savol bo'sh qolgani
   ko'rsatiladi, keyin tasdiq so'raladi.

Sozlamalarni admin belgilaydi (`/mockadmin`): taymerli yoki taymersiz,
bepul yoki premium, savollarni botda ko'rsatish yoki faqat javob varaqasi.
"""
from __future__ import annotations

import logging
from datetime import datetime
from html import escape as _h
from pathlib import Path
from typing import Optional

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup, Message,
    InputMediaPhoto, KeyboardButton, ReplyKeyboardMarkup,
    ReplyKeyboardRemove, WebAppInfo,
)

from bot.config import settings
from bot import matnlar
from bot.services.subject import joriy_fan
from bot.database import User
from bot.services import ai as ai_service
from bot.services import latex_render, mock_engine as me, mock_store as store
from bot.services import mock_rasm
from bot.services import mock_variant
from bot.services.test_engine import is_premium

log = logging.getLogger(__name__)
router = Router()

# Ochiq savol javobi uzunligi — formulaga yetadi, spam'ga yetmaydi
MAX_JAVOB = 200

# Reytingdagi foiz shundan kam qatnashchida ko'rsatilmaydi:
# «2 kishidan 50% dan yuqorisiz» — to'g'ri hisob, ma'nosiz xulosa.
FOIZ_MIN_QATNASHCHI = 10


class MockFlow(StatesGroup):
    ishlamoqda = State()
    ochiq_javob = State()
    ism_kutilmoqda = State()
    telefon_kutilmoqda = State()
    kod_kutilmoqda = State()


def _kb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


# Quyidagi ikki yordamchi ataylab shu modulda — `keyboards.py` va
# `common.py` ga tegmaslik uchun. Serverda ishlab turgan kod bu yerdagidan
# eskiroq bo'lishi mumkin; umumiy fayllarni almashtirish botni sindiradi.

def _telefon_klaviatura() -> ReplyKeyboardMarkup:
    """`request_contact` — raqamni Telegram'ning o'zidan oladi."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Raqamimni yuborish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


# Raqam normallashtirish `mock_engine` da — Mini App ham o'shani chaqiradi.
_raqam_normallash = me.telefon_normallash


def _vaqt(sekund: int) -> str:
    return f"{sekund // 60}:{sekund % 60:02d}"


# ===========================================================================
# 1. Mock ro'yxati
# ===========================================================================

@router.message(Command("mock"))
@router.message(F.text == "🎓 Mock test")
async def cmd_mock(message: Message, session, user: User):
    await _royxat(message, session, user)


@router.callback_query(F.data == "mk:list")
async def cb_list(callback: CallbackQuery, session, user: User):
    await _royxat(callback.message, session, user, edit=True)
    await callback.answer()


async def _royxat(message: Message, session, user: User, edit: bool = False):
    subject_id = getattr(user, "current_subject_id", 1) or 1
    mocklar = await store.ochiq_mocklar(session, subject_id)

    if not mocklar:
        matn = (
            "🎓 <b>Mock test</b>\n\n"
            "Bu fan uchun hozircha e'lon qilingan mock yo'q.\n"
            "Yangi variant chiqishi bilan xabar beramiz."
        )
        kb = _kb([
            [InlineKeyboardButton(text="🔑 Kod bilan kirish", callback_data="mk:kod")],
            [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
        ])
    else:
        matn = (
            "🎓 <b>MILLIY SERTIFIKAT — MOCK TEST</b>\n\n"
            "Rasmiy format: <b>45 topshiriq</b>, jami <b>100 ball</b>.\n"
            "Natijada ball, sertifikat darajasi va bo'lim kesimi ko'rsatiladi.\n\n"
            "Variantni tanlang:"
        )
        qatorlar = []
        for m in mocklar:
            urinish = await store.urinishlar_soni(session, user, m.id)
            belgi = ("🔒" if (m.access_level == "premium"
                 and not is_premium(user, m.subject_id)) else "📄")
            oxiri = f" · {urinish} urinish" if urinish else ""
            qatorlar.append([InlineKeyboardButton(
                text=f"{belgi} {m.name} ({m.difficulty}){oxiri}",
                callback_data=f"mk:open:{m.id}",
            )])
        qatorlar.append([InlineKeyboardButton(text="🔑 Kod bilan kirish",
                                             callback_data="mk:kod")])
        qatorlar.append([InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")])
        kb = _kb(qatorlar)

    if edit:
        try:
            await message.edit_text(matn, reply_markup=kb)
            return
        except Exception:
            pass
    await message.answer(matn, reply_markup=kb)


# ===========================================================================
# 1b. Kod bilan kirish
# ===========================================================================
# Kod kanaldagi PDF posti bilan tarqatiladi. Kod bilan ochilgan mock
# umumiy ro'yxatda ko'rinmasligi ham mumkin — vebinar yoki yopiq guruh
# uchun. Ro'yxat esa doimiy, ochiq mocklar uchun qoladi.

@router.callback_query(F.data == "mk:kod")
async def cb_kod_sora(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.set_state(MockFlow.kod_kutilmoqda)
    await callback.message.answer(
        "🔑 <b>Test kodini yozing</b>\n\n"
        "Kod test e'lon qilingan postda bo'ladi (masalan <code>275</code>).")
    await callback.answer()


@router.message(MockFlow.kod_kutilmoqda, F.text)
async def msg_kod(message: Message, state: FSMContext, session, user: User):
    kod = message.text.strip().upper()
    mock = await store.kod_bilan_top(session, kod)
    if not mock:
        await message.answer(
            f"❌ <code>{_h(kod)}</code> — bunday test topilmadi.\n\n"
            "Kodni tekshirib qayta yozing yoki /mock bilan ro'yxatdan tanlang.")
        return

    if mock.code_active_until and mock.code_active_until < datetime.utcnow():
        await state.clear()
        await message.answer(
            f"⏰ <b>{_h(mock.name)}</b> — bu testning muddati tugagan.\n"
            "Natijalar joyida, lekin yangi urinish qabul qilinmaydi.")
        return

    await state.clear()
    await _kartochka_korsat(message, session, user, mock)


@router.message(CommandStart(deep_link=True))
async def deep_link(message: Message, command: CommandObject, state: FSMContext,
                    session, user: User):
    """Kanaldagi havola: `t.me/<bot>?start=mock275`.

    Kodni qo'lda yozish shart emas — bosildi va varaqa kartochkasi ochildi.

    Bu handler `common.py` dagi `/start` dan **oldin** turishi kerak,
    shuning uchun mock router'i main.py da oldinroq ulanadi. Mock'ga
    tegishli bo'lmagan `/start` esa `SkipHandler` bilan o'z egasiga
    uzatiladi — oddiy salomlashuv buzilmaydi.
    """
    arg = (command.args or "").strip()
    if not arg.lower().startswith("mock") or len(arg) <= 4:
        raise SkipHandler

    mock = await store.kod_bilan_top(session, arg[4:].strip().upper())
    if not mock:
        await message.answer(
            "❌ Bu havoladagi test topilmadi — kod o'zgargan yoki test olib tashlangan.")
        return

    await state.clear()
    await _kartochka_korsat(message, session, user, mock)


@router.message(F.text.regexp(r"^\d{3,6}$"), F.chat.type == "private")
async def maybe_kod(message: Message, state: FSMContext, session, user: User):
    """Bo'sh holatda yozilgan raqam — test kodi deb tekshiriladi.

    Uchta cheklov ataylab qo'yilgan:

    1. **Faqat raqam.** Harfli kod bu yerda ushlanmaydi — «salom» yoki
       «yordam» kabi so'z tasodifan kod bo'lib qolmasin. Harfli kodlar
       tugma orqali va havola orqali baribir ishlaydi.
    2. **Faqat holat bo'sh bo'lganda.** Mock ichida turganda raqam —
       ochiq savolning javobi, kod emas.
    3. **Mos kelmasa — `SkipHandler`.** Handler'dan oddiy `return`
       yangilanishni «ishlangan» deb yopib qo'yadi va keyingi router'lar
       (AI tutor, testlar) xabarni umuman ko'rmaydi. Shuning uchun kod
       topilmasa, xabar ataylab keyingisiga uzatiladi.
    """
    if await state.get_state() is not None:
        raise SkipHandler
    mock = await store.kod_bilan_top(session, message.text.strip())
    if not mock:
        raise SkipHandler
    await _kartochka_korsat(message, session, user, mock)


# ===========================================================================
# 2. Mock kartochkasi
# ===========================================================================

@router.callback_query(F.data.startswith("mk:open:"))
async def cb_open(callback: CallbackQuery, session, user: User):
    mock_id = int(callback.data.split(":")[2])
    mock = await store.mock_ol(session, mock_id)
    if not mock or not mock.is_published:
        await callback.answer(matnlar.topilmadi("Variant"), show_alert=True)
        return
    await callback.answer()
    await _kartochka_korsat(callback.message, session, user, mock)


async def _kartochka_korsat(message: Message, session, user: User, mock):
    """Mock kartochkasi — ro'yxatdan ham, kod bilan ham shu ekran ochiladi."""
    if mock.access_level == "premium" and not is_premium(user, mock.subject_id):
        o = matnlar.ohang(await joriy_fan(session, user))
        await message.answer(
            f"\U0001f512 <b>{_h(mock.name)}</b>\n\n"
            f"{o.emoji} Bu variant kurs a'zolari uchun ochiq.\n\n"
            "Ichida: to'liq imtihon formati, bo'lim kesimi, vaqt tahlili va "
            "keyingi hafta uchun shaxsiy tayyorgarlik rejasi.",
            reply_markup=_kb([
                [InlineKeyboardButton(text="\U0001f48e Premium olish",
                                      callback_data="premium:plans")],
                [InlineKeyboardButton(text="\u2b05\ufe0f Orqaga", callback_data="mk:list")],
            ]),
        )
        return

    urinish = await store.urinishlar_soni(session, user, mock.id)
    if mock.max_attempts and urinish >= mock.max_attempts:
        await _tugagan_kartochka(message, session, user, mock)
        return

    taymer = (f"\u23f1 Vaqt: <b>{mock.time_limit_min} daqiqa</b>"
              if mock.timer_mode == "timed"
              else "\u23f1 Vaqt: <b>cheklanmagan</b> (mashq rejimi)")
    tuzilma = ("(1\u201332 Y-1, 33\u201335 Y-2, 36\u201345 ochiq)"
               if mock.question_count == 45 and not mock.is_manual else "")

    matn = (
        f"\U0001f4c4 <b>{_h(mock.name)}</b>\n\n"
        f"\U0001f4ca Topshiriqlar: <b>{mock.question_count} ta</b> {tuzilma}\n"
        f"\U0001f4af Jami ball: <b>{mock.total_ball:g}</b>\n"
        f"\U0001f39a Qiyinlik: <b>{_h(mock.difficulty)}</b>\n"
        f"{taymer}\n"
    )
    if mock.code:
        matn += f"\U0001f511 Kod: <code>{_h(mock.code)}</code>\n"
    if urinish:
        matn += f"\U0001f501 Sizning urinishlaringiz: <b>{urinish}</b>\n"
    matn += "\n<b>Qanday ishlaysiz?</b>"

    qatorlar = []
    variant = mock_variant.yukla(mock.variant_path, mock.slug)
    # Botda ishlash uchun savol kontenti kerak: yo kesilgan rasmlar,
    # yo variant matni. Ilgari faqat matn tekshirilardi va PDF'dan
    # kesilgan mocklarda bu tugma umuman chiqmasdi.
    botda_mumkin = (
        store.rasmlar_bormi(mock)
        or (variant is not None and len(variant.slotlar) >= mock.question_count)
    )

    # Javob FAQAT mini-appda kiritiladi. 55 pozitsiya bitta ekranda,
    # sakrab yurish erkin, ochiq savolga matematik klaviatura — bot ichida
    # birma-bir yurish bunga yaqin ham kelmaydi. Ikki yo'l ochiq turganda
    # o'quvchi noqulayrog'ini tanlab, keyin uni tashlab ketardi.
    tugma = _miniapp_tugma(mock)
    if tugma is not None:
        qatorlar.append([tugma])
    else:
        # Zaxira. WEBAPP_URL sozlanmagan bo'lsa mini-app tugmasi umuman
        # chiqmaydi — bot ichidagi oqimni ham olib tashlasak, o'quvchi
        # testni ISHLAY OLMAY qoladi. Shuning uchun u faqat shu holatda,
        # boshqa yo'l qolmaganda ko'rinadi.
        if mock.entry_mode in ("solve", "both") and botda_mumkin:
            qatorlar.append([InlineKeyboardButton(
                text="\U0001f4dd Botda ishlash (savol-javob)",
                callback_data=f"mk:start:{mock.id}:solve")])
        qatorlar.append([InlineKeyboardButton(
            text="\U0001f4cb Javob varaqasi",
            callback_data=f"mk:start:{mock.id}:submit")])

    pdf = _pdf_yoli(mock)
    if pdf:
        qatorlar.append([InlineKeyboardButton(
            text="\U0001f4e5 Variant PDF", callback_data=f"mk:pdf:{mock.id}")])
    qatorlar.append([InlineKeyboardButton(text="\u2b05\ufe0f Orqaga",
                                          callback_data="mk:list")])

    await message.answer(matn, reply_markup=_kb(qatorlar))


async def _tugagan_kartochka(message: Message, session, user: User, mock) -> None:
    """Urinish chegarasiga yetgan o'quvchiga ko'rsatiladigan kartochka.

    Ilgari bu yerda bitta quruq qator bo'lardi — «urinishlar tugadi» —
    va o'quvchi o'z natijasiga qaytadigan tugmasiz qolardi. Mock bir
    marta ishlanadigan bo'lgach, bu ekranni AYNAN shu o'quvchi eng
    ko'p ko'radi, shuning uchun u natijaga olib boradi.
    """
    oxirgi = await store.oxirgi_yakunlangan_urinish(session, user, mock.id)

    matn = (f"📄 <b>{_h(mock.name)}</b>\n\n"
            "✅ Siz bu testni allaqachon ishlagansiz.\n"
            "Mock bir marta ishlanadi — natijalar bitta guruh bo'yicha "
            "hisoblanadi.\n")
    if oxirgi is not None and oxirgi.ball is not None:
        matn += (f"\n💯 Ballingiz: <b>{oxirgi.ball:g}</b> / "
                 f"{oxirgi.max_ball:g}\n")
    matn += "\n📢 Umumiy natijalar kanalda e'lon qilinadi."

    qatorlar = []
    if oxirgi is not None:
        qatorlar.append([InlineKeyboardButton(
            text="🗺 Javoblar xaritasi",
            callback_data=f"mk:r:{oxirgi.id}:xarita")])
        # Kalit test YOPILGANDAN keyin ochiladi — tugma esa doim turadi,
        # aks holda o'quvchi qachon ochilishini bilmaydi.
        qatorlar.append([InlineKeyboardButton(
            text="📕 Xatolarim va to'g'ri javoblar",
            callback_data=f"mk:r:{oxirgi.id}:xatolar")])
    qatorlar.append([InlineKeyboardButton(text="🎓 Boshqa mock",
                                          callback_data="mk:list")])
    await message.answer(matn, reply_markup=_kb(qatorlar))


def _miniapp_tugma(mock) -> InlineKeyboardButton | None:
    """Mini-app tugmasi, yoki `None` — WEBAPP_URL sozlanmagan bo'lsa.

    Javob kiritishning yagona yo'li shu. Bot ichidagi oqim faqat bu
    `None` qaytarganda ochiladi — ya'ni boshqa iloj qolmaganda.
    """
    if not settings.WEBAPP_URL.startswith(("https://", "http://localhost")):
        return None
    return InlineKeyboardButton(
        text=("🚀 Testni boshlash — savollar mini-appda"
              if store.rasmlar_bormi(mock)
              else "📋 Javob varaqasi (bitta ekranda)"),
        web_app=WebAppInfo(
            url=f"{settings.WEBAPP_URL.rstrip('/')}/mock"
                f"{('?code=' + mock.code) if mock.code else ''}"),
    )


def _pdf_yoli(mock) -> Path | None:
    if not mock.variant_path:
        return None
    yol = Path(mock.variant_path).with_suffix(".pdf")
    if not yol.is_absolute():
        yol = Path.cwd() / yol
    return yol if yol.exists() else None


@router.callback_query(F.data.startswith("mk:pdf:"))
async def cb_pdf(callback: CallbackQuery, session, user: User):
    mock = await store.mock_ol(session, int(callback.data.split(":")[2]))
    pdf = _pdf_yoli(mock) if mock else None
    if not pdf:
        await callback.answer(matnlar.topilmadi("PDF"), show_alert=True)
        return
    await callback.message.answer_document(
        FSInputFile(str(pdf), filename=f"{mock.slug}.pdf"),
        caption=f"📄 <b>{_h(mock.name)}</b>\n\nYeching, keyin javoblarni botga kiriting.",
    )
    await callback.answer()


# ===========================================================================
# 3. Boshlash
# ===========================================================================

# --- Ism va telefon darvozasi -------------------------------------------
# Mock reytingi ochiq jadval: unda «Foydalanuvchi 481» emas, odamning ismi
# turishi kerak. Telefon esa sertifikat va to'lov masalasida yagona
# ishonchli aloqa kanali — Telegram username o'zgaradi yoki bo'lmaydi.
# Yangi kelganlardan bu ro'yxatdan o'tishda so'raladi; bu darvoza esa
# **eski** foydalanuvchilar uchun: mock birinchi marta ishlanayotganda.

def _malumot_yetishmaydi(user: User) -> str | None:
    if not (user.first_name or "").strip():
        return "ism"
    if not (user.phone or "").strip():
        return "telefon"
    return None


async def _ism_sora(message: Message, state: FSMContext):
    await state.set_state(MockFlow.ism_kutilmoqda)
    await message.answer(
        "✍️ <b>Mock testdan oldin bir narsa.</b>\n\n"
        "Ism va familiyangizni yozing — natijalar reytingi ochiq jadval, "
        "unda o'z ismingiz turgani yaxshi.")


async def _telefon_sora(message: Message, state: FSMContext):
    await state.set_state(MockFlow.telefon_kutilmoqda)
    await message.answer(
        "📱 <b>Telefon raqamingiz.</b>\n\n"
        "Sertifikat va natija masalasida siz bilan bog'lana olishimiz uchun. "
        "Tugmani bosing yoki qo'lda yozing (<code>+998901234567</code>).",
        reply_markup=_telefon_klaviatura())


@router.message(MockFlow.ism_kutilmoqda, F.text)
async def msg_ism(message: Message, state: FSMContext, session, user: User):
    ism = " ".join(message.text.strip().split())[:64]
    if len(ism) < 2 or ism.startswith("/"):
        await message.answer("Ismni to'liqroq yozing (kamida 2 ta harf).")
        return
    user.first_name = ism
    await session.commit()
    await message.answer(f"✅ {_h(ism)}")
    await _davom_yoki_sora(message, state, session, user)


@router.message(MockFlow.telefon_kutilmoqda, F.contact)
async def msg_telefon_contact(message: Message, state: FSMContext, session, user: User):
    if message.contact.user_id and message.contact.user_id != message.from_user.id:
        await message.answer("Iltimos, o'zingizning raqamingizni yuboring.")
        return
    raqam = _raqam_normallash(message.contact.phone_number) or message.contact.phone_number
    user.phone = raqam
    await session.commit()
    await message.answer(f"✅ Raqam saqlandi: <code>{_h(raqam)}</code>",
                         reply_markup=ReplyKeyboardRemove())
    await _davom_yoki_sora(message, state, session, user)


@router.message(MockFlow.telefon_kutilmoqda, F.text)
async def msg_telefon_matn(message: Message, state: FSMContext, session, user: User):
    raqam = _raqam_normallash(message.text)
    if not raqam:
        await message.answer("Raqam tushunarsiz. Masalan: <code>+998901234567</code>")
        return
    user.phone = raqam
    await session.commit()
    await message.answer(f"✅ Raqam saqlandi: <code>{_h(raqam)}</code>",
                         reply_markup=ReplyKeyboardRemove())
    await _davom_yoki_sora(message, state, session, user)


async def _davom_yoki_sora(message: Message, state: FSMContext, session, user: User):
    """Yetishmagan ma'lumot qolgan bo'lsa so'raydi, bo'lmasa mockni boshlaydi."""
    yetishmaydi = _malumot_yetishmaydi(user)
    if yetishmaydi == "ism":
        await _ism_sora(message, state)
        return
    if yetishmaydi == "telefon":
        await _telefon_sora(message, state)
        return

    data = await state.get_data()
    mock_id, rejim = data.get("kutayotgan_mock"), data.get("kutayotgan_rejim", "submit")
    await state.clear()
    if not mock_id:
        await _royxat(message, session, user)
        return
    mock = await store.mock_ol(session, mock_id)
    if mock:
        await _urinishni_boshla(message, state, session, user, mock, rejim)


@router.callback_query(F.data.startswith("mk:start:"))
async def cb_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, mock_id_s, rejim = callback.data.split(":")
    mock = await store.mock_ol(session, int(mock_id_s))
    if not mock:
        await callback.answer(matnlar.topilmadi("Variant"), show_alert=True)
        return
    if mock.access_level == "premium" and not is_premium(user, mock.subject_id):
        await callback.answer("🔒 Premium kerak", show_alert=True)
        return

    # Eski xabardagi tugma. Kartochkada bu tugmalar endi chiqmaydi, lekin
    # suhbat tarixidagi eskisi bosilaveradi — o'shanda ham javob mini-appda
    # kiritilsin, bot ichidagi oqim ochilib ketmasin.
    tugma = _miniapp_tugma(mock)
    if tugma is not None:
        await callback.answer()
        await callback.message.answer(
            "📱 Javoblar <b>mini-app</b>da kiritiladi — 55 pozitsiya bitta "
            "ekranda, sakrab yurish erkin.\n\nQuyidagi tugmani bosing:",
            reply_markup=_kb([[tugma]]))
        return

    yetishmaydi = _malumot_yetishmaydi(user)
    if yetishmaydi:
        await state.update_data(kutayotgan_mock=mock.id, kutayotgan_rejim=rejim)
        await callback.answer()
        if yetishmaydi == "ism":
            await _ism_sora(callback.message, state)
        else:
            await _telefon_sora(callback.message, state)
        return

    await callback.answer()
    await _urinishni_boshla(callback.message, state, session, user, mock, rejim)


async def _urinishni_boshla(message: Message, state: FSMContext, session,
                            user: User, mock, rejim: str):
    eski = await store.faol_urinish(session, user, mock.id)
    if eski:
        urinish = eski
        await message.answer("🔄 Tugatilmagan urinish davom ettirilmoqda.")
    else:
        # Boshqa mockda tugatilmagan urinish bo'lsa — yangisiga ruxsat yo'q.
        # Ikki mock bir vaqtda ochiq bo'lsa taymer ikkalasida yuraveradi va
        # biri albatta «vaqt tugadi» bilan yakunlanadi.
        boshqa = await store.boshqa_faol_urinish(session, user, mock.id)
        if boshqa is not None:
            oldingi = await store.mock_ol(session, boshqa.mock_id)
            await message.answer(
                "⚠️ <b>Sizda tugatilmagan test bor:</b> "
                f"{_h(oldingi.name if oldingi else '—')}\n\n"
                "Bir vaqtda faqat bitta test ishlanadi. Avval o'shani "
                "yakunlang, keyin bunisini boshlaysiz.",
                reply_markup=_kb([[InlineKeyboardButton(
                    text="↩️ O'sha testga qaytish",
                    callback_data=f"mk:go:{boshqa.id}:{boshqa.current_slot or 1}")]]))
            return

        urinish = await store.urinish_boshla(session, user, mock, rejim)

    await state.set_state(MockFlow.ishlamoqda)
    await state.set_data({
        "attempt_id": urinish.id,
        "mock_id": mock.id,
        "rejim": urinish.entry_mode,
        "slot": urinish.current_slot or 1,
        "oxirgi_korsatish": datetime.utcnow().isoformat(),
    })

    if urinish.entry_mode == "submit" and not eski:
        pdf = _pdf_yoli(mock)
        if pdf:
            await message.answer_document(
                FSInputFile(str(pdf), filename=f"{mock.slug}.pdf"),
                caption="📄 Variant. Yechib bo'lgach, javoblarni quyida belgilang.",
            )

    await _savol_korsat(message, state, session, user)


# ===========================================================================
# 4. Savol ko'rsatish
# ===========================================================================

async def _holat(state: FSMContext, session, user: User):
    """Sessiya holati. Holat tozalangan bo'lsa — (data, None, None).

    Test yakunlangach `state.clear()` bo'ladi, lekin eski savol kartasi
    chatda qolaveradi. O'quvchi yuqoriga chiqib o'sha kartaning tugmasini
    bossa, ilgari `data["attempt_id"]` KeyError berardi va tugma abadiy
    aylanardi. Endi chaqiruvchi `urinish is None` ni ko'rib, tushunarli
    xabar beradi.
    """
    data = await state.get_data()
    if "attempt_id" not in data:
        return data, None, None
    urinish = await store.urinish_ol(session, data["attempt_id"])
    mock = await store.mock_ol(session, data.get("mock_id"))
    return data, urinish, mock


async def _qolgan_sekund(urinish, mock) -> int | None:
    """Taymersiz rejimda None."""
    if (urinish.timer_mode or mock.timer_mode) != "timed":
        return None
    ketgan = (datetime.utcnow() - urinish.started_at).total_seconds()
    return max(0, int(mock.time_limit_min * 60 - ketgan))


# ---------------------------------------------------------------------------
# Hisoblagichlar — HAMMA joyda TOPSHIRIQ birligida
# ---------------------------------------------------------------------------
# Ilgari sarlavhada «1/45» (topshiriq), pastida «Javob berilgan: 0/55»
# (pozitsiya) turardi va yakunlash oynasida «Bo'sh: 24» yozilib, ro'yxatda
# 14 ta raqam chiqardi. Uch xil birlik — foydalanuvchi o'z holatini
# tushunolmaydi. Endi ko'rinadigan hamma raqam **topshiriq** bo'yicha;
# a/b qismli topshiriq esa `36 (a✓ b—)` ko'rinishida ochib beriladi.

def _qism_holati(item, berilgan: dict) -> tuple[bool, bool, str]:
    """(hammasi to'ldirilganmi, qisman to'ldirilganmi, ko'rsatish belgisi)."""
    qismlar = me.ball_qismlari(item.ball)
    bayroqlar, belgilar = [], []
    for part, _b in qismlar:
        j = berilgan.get((item.slot_no, part))
        bor = bool(j and (j.answer_raw or "").strip())
        bayroqlar.append(bor)
        if part:
            belgilar.append(f"{part}{'✓' if bor else '—'}")
    belgi = (f"{item.slot_no} ({' '.join(belgilar)})" if belgilar
             else str(item.slot_no))
    return all(bayroqlar), any(bayroqlar), belgi


def _sanoq(items, berilgan: dict) -> tuple[int, int]:
    """(to'liq javob berilgan topshiriq, jami topshiriq)."""
    toliq = sum(1 for it in items if _qism_holati(it, berilgan)[0])
    return toliq, len(items)


def _bosh_slotlar(items, berilgan: dict) -> list[int]:
    """To'liq javob berilmagan topshiriqlar raqami."""
    return [it.slot_no for it in items if not _qism_holati(it, berilgan)[0]]


def _belgilangan(item, berilgan: dict) -> bool:
    return any((berilgan.get((item.slot_no, p)) or None)
               and berilgan[(item.slot_no, p)].flagged
               for p, _ in me.ball_qismlari(item.ball))


# ---------------------------------------------------------------------------
# Takroriy bosishdan himoya
# ---------------------------------------------------------------------------

DEBOUNCE_SEK = 2.5


async def _takror_bosish(state: FSMContext, data_kaliti: str) -> bool:
    """Bir xil tugma 2,5 soniya ichida qayta bosilgan bo'lsa True.

    Telegram sekin javob berganda odam tugmani ikki marta bosadi va
    natijada ikkita bir xil xabar keladi. Bu tekshiruv ikkinchisini
    e'tiborsiz qoldiradi.
    """
    d = await state.get_data()
    oxirgi, vaqti = d.get("oxirgi_tugma"), d.get("oxirgi_tugma_vaqti")
    hozir = datetime.utcnow()
    if oxirgi == data_kaliti and vaqti:
        if (hozir - datetime.fromisoformat(vaqti)).total_seconds() < DEBOUNCE_SEK:
            return True
    await state.update_data(oxirgi_tugma=data_kaliti,
                            oxirgi_tugma_vaqti=hozir.isoformat())
    return False


async def _urinish_tekshir(callback: CallbackQuery, state: FSMContext,
                           session, user: User):
    """Callback shu foydalanuvchining FAOL urinishiga tegishlimi.

    Eski kartadagi tugma bosilsa yoki urinish yakunlangan bo'lsa, javob
    jimgina o'zgarib qolmasligi kerak — foydalanuvchi ogohlantiriladi.
    """
    data, urinish, mock = await _holat(state, session, user)
    if urinish is None or urinish.is_finished:
        await callback.answer(
            "Bu urinish yakunlangan — javob o'zgartirilmaydi.", show_alert=True)
        return None, None, None
    return data, urinish, mock


# ---------------------------------------------------------------------------
# Savol kartasi — BITTA xabar, o'rnida yangilanadi
# ---------------------------------------------------------------------------
# Ilgari har javobdan keyin yangi xabar yuborilardi: 45 savollik mockda
# chatga 90 dan ortiq xabar tushardi va eski kartalardagi tugmalar tirik
# qolardi. Endi bitta karta tahrirlanadi — chat toza, eski tugma yo'q,
# taymer ham har harakatda yangilanadi.

async def _savol_korsat(message: Message, state: FSMContext, session, user: User):
    data, urinish, mock = await _holat(state, session, user)
    if urinish is None or urinish.is_finished:
        await state.clear()
        return

    qolgan = await _qolgan_sekund(urinish, mock)
    if qolgan is not None and qolgan <= 0:
        await _yakunla(message, state, session, user, vaqt_tugadi=True)
        return

    slot_no = data["slot"]
    items = await store.slotlar(session, mock.id)
    item = next((i for i in items if i.slot_no == slot_no), None)
    if item is None:
        await _korib_chiqish(message, state, session, user)
        return

    urinish.current_slot = slot_no
    await session.commit()

    berilgan = await store.javoblar(session, urinish)
    _toliq, _qisman, belgi = _qism_holati(item, berilgan)
    javobli, jami = _sanoq(items, berilgan)

    javob_matni = []
    for part, _b in me.ball_qismlari(item.ball):
        j = berilgan.get((slot_no, part))
        bor = bool(j and (j.answer_raw or "").strip())
        nom = f"{part}) " if part else ""
        javob_matni.append(f"{nom}{_h(j.answer_raw) if bor else '—'}")

    sarlavha = (
        f"🎓 <b>{_h(mock.name)}</b>\n"
        # Ball ko'rsatilmaydi: Rash modelida savolning og'irligi
        # javoblardan keyin baholanadi, oldindan aytilgan «1,3 ball»
        # esa o'quvchini chalg'itadi.
        f"📍 Test: <b>{slot_no}</b>/{jami}\n"
        f"✍️ Javob berilgan: <b>{javobli}</b>/{jami}\n"
    )
    if qolgan is not None:
        sarlavha += f"⏱ Qolgan vaqt: <b>{_vaqt(qolgan)}</b>\n"
    if item.section:
        sarlavha += f"📚 {_h(item.section)}\n"
    sarlavha += f"📝 Javobingiz: {' · '.join(javob_matni)}\n"
    if _belgilangan(item, berilgan):
        sarlavha += "🚩 Belgilangan — keyin qaytiladi\n"

    # Savol kontenti: avval kesilgan rasm (PDF'dan), bo'lmasa variant
    # matni. Rasm afzal — formulalar hech qanday o'girishsiz, aynan
    # asl ko'rinishida chiqadi.
    # Savol rasmi BOR bo'lsa — rejimdan qat'i nazar ko'rsatiladi.
    #
    # Ilgari rasm faqat «botda ishlash» rejimida chiqardi, o'sha rejim esa
    # variant `.md` fayli bo'lganda ochilardi. PDF'dan kesilgan mocklarda
    # `.md` yo'q — natijada o'quvchi doim javob varaqasiga tushib, savolni
    # umuman ko'rmasdi: kartada faqat «Topshiriq 1/45» turardi.
    rasm = store.rasm_yoli(mock, slot_no)
    if rasm is not None:
        # A4 kartani telefon o'lchamiga yig'amiz: matn bo'lagi kartaning
        # butun enini egallaydi va shrift ikki barobar kattaroq ko'rinadi.
        try:
            rasm = mock_rasm.telefon_kartasi(rasm)
        except Exception:
            pass                       # yig'ilmasa — asl karta yuboriladi

    matn = None
    if rasm is None and data.get("rejim") == "solve":
        variant = mock_variant.yukla(mock.variant_path, mock.slug)
        if variant:
            muqaddima = (variant.muqaddima_matni(slot_no)
                         if item.test_kind == "Y-2" else None)
            matn = variant.matn(slot_no)
            if muqaddima:
                matn = f"{muqaddima}\n\n{matn or ''}"

    toliq_matn = sarlavha
    if matn:
        toliq_matn += "\n" + latex_render.to_unicode_inline(matn)[:2500]

    kb = _javob_klaviatura(item, berilgan, items, urinish.id)
    await _kartani_chiz(message, state, toliq_matn, kb, rasm=rasm)


async def _kartani_chiz(message: Message, state: FSMContext, matn: str, kb,
                        rasm: "Path | None" = None):
    """Kartani o'rnida yangilaydi — matnli ham, rasmli ham.

    Rasmli kartada `editMessageMedia` ishlatiladi: xabar o'chirilib qayta
    yuborilmaydi, ya'ni chat toza qoladi va o'quvchi ekrani sakramaydi.
    Karta turi almashganda (matn ↔ rasm) tahrirlab bo'lmaydi — Telegram
    ruxsat bermaydi — shunda eski karta o'chiriladi va yangisi yuboriladi.
    """
    data = await state.get_data()
    karta_id = data.get("karta_id")
    eski_turi = data.get("karta_turi")          # "matn" | "rasm"
    yangi_turi = "rasm" if rasm else "matn"

    # Rasm sarlavhasi 1024 belgidan oshmasin
    sarlavha = matn if len(matn) <= 1000 else matn[:997] + "…"

    if karta_id and eski_turi == yangi_turi:
        try:
            if rasm:
                await message.bot.edit_message_media(
                    chat_id=message.chat.id, message_id=karta_id,
                    media=InputMediaPhoto(
                        media=FSInputFile(str(rasm)), caption=sarlavha),
                    reply_markup=kb)
            else:
                await message.bot.edit_message_text(
                    chat_id=message.chat.id, message_id=karta_id,
                    text=matn, reply_markup=kb)
            await state.update_data(oxirgi_korsatish=datetime.utcnow().isoformat())
            return
        except Exception as e:
            if "not modified" in str(e).lower():
                return
            log.debug("Kartani tahrirlab bo'lmadi: %s", e)

    # Tur o'zgargan yoki tahrirlash imkoni bo'lmadi — eskisini olib tashlaymiz
    if karta_id:
        try:
            await message.bot.delete_message(message.chat.id, karta_id)
        except Exception:
            pass

    if rasm:
        yangi = await message.answer_photo(FSInputFile(str(rasm)),
                                           caption=sarlavha, reply_markup=kb)
    else:
        yangi = await message.answer(matn, reply_markup=kb)

    await state.update_data(karta_id=yangi.message_id, karta_turi=yangi_turi,
                            oxirgi_korsatish=datetime.utcnow().isoformat())


def _javob_qisqa(matn: str, uzunlik: int = 12) -> str:
    """Kiritilgan javobni tugmada ko'rsatish uchun qisqartiradi."""
    matn = " ".join((matn or "").split())
    return matn if len(matn) <= uzunlik else matn[:uzunlik] + "…"


def _javob_klaviatura(item, berilgan: dict, items, urinish_id: int) -> InlineKeyboardMarkup:
    """Savol ostidagi tugmalar — IMKON QADAR KAM QATOR.

    Ilgari bu yerda oltita qatorgacha tugma bo'lardi: variantlar,
    tozalash, belgilash, uchta navigatsiya, «keyingi belgilanmagan» va
    yakunlash. Telefonda savolning o'zi yuqoriga siqilib, chizmali
    topshiriqda umuman ko'rinmay qolardi (talab, 02.09.2026).

    Endi to'rt qator:
        1) javob (variantlar yoki bo'lak tugmalari)
        2) 🧽 tozalash · 🚩 belgilash
        3) ⬅️ · 🗂 xarita (holat bilan) · ⏭ · ➡️
        4) 🏁 yakunlash

    Javob berilgani ham aniqroq ko'rinadi: variantli savolda tanlangan
    harf ✅ bilan, ochiq savolda esa tugmada KIRITILGAN QIYMAT turadi —
    «javob bordir» deb taxmin qilish shart emas.
    """
    slot_no = item.slot_no
    qatorlar = []
    tozalash = None

    if item.test_kind in ("Y-1", "Y-2"):
        j = berilgan.get((slot_no, ""))
        tanlangan = (j.answer_raw or "").strip().upper() if j else ""
        qator = []
        for v in store.variantlar(item.test_kind):
            qator.append(InlineKeyboardButton(
                text=f"✅ {v}" if v == tanlangan else v,
                callback_data=f"mk:a:{urinish_id}:{slot_no}::{v}"))
            if len(qator) == 4:
                qatorlar.append(qator)
                qator = []
        if qator:
            qatorlar.append(qator)
        if tanlangan:
            tozalash = InlineKeyboardButton(
                text="🧽 Tozalash",
                callback_data=f"mk:clr:{urinish_id}:{slot_no}:")
    else:
        # Ochiq savol: har bo'lak alohida kiritiladi va ALOHIDA tozalanadi.
        # Ilgari bitta tugma a) va b) ni birdan o'chirardi — b) ni tuzatmoqchi
        # bo'lgan odam a) javobini ham yo'qotardi.
        for part, ball in me.ball_qismlari(item.ball):
            j = berilgan.get((slot_no, part))
            qiymat = (j.answer_raw or "").strip() if j else ""
            if qiymat:
                # Kiritilgan javob tugmaning O'ZIDA ko'rinadi: o'quvchi
                # nimani yozganini tekshirish uchun ochib ko'rishi
                # shart emas.
                matn = f"✏️ {part}) {_javob_qisqa(qiymat)}"
            else:
                matn = f"⌨️ {part}) javob ({ball:g} ball)"
            qatorlar.append([InlineKeyboardButton(
                text=matn,
                callback_data=f"mk:in:{urinish_id}:{slot_no}:{part}")])
        # Tozalash — bitta tugma, bo'lakni tanlash oynasi orqali emas:
        # ko'p bo'lakli topshiriqda har biriga alohida 🧽 qo'yilsa
        # ekran yana to'lib ketadi.
        bor_boliklar = [p for p, _ in me.ball_qismlari(item.ball)
                        if (berilgan.get((slot_no, p)) or None)
                        and (berilgan[(slot_no, p)].answer_raw or "").strip()]
        if len(bor_boliklar) == 1:
            tozalash = InlineKeyboardButton(
                text=f"🧽 {bor_boliklar[0]}) tozalash",
                callback_data=f"mk:clr:{urinish_id}:{slot_no}:{bor_boliklar[0]}")
        elif bor_boliklar:
            tozalash = InlineKeyboardButton(
                text="🧽 Tozalash",
                callback_data=f"mk:clrmenu:{urinish_id}:{slot_no}")

    # 2-qator: tozalash (agar javob bo'lsa) va belgilash yonma-yon
    ikkinchi = []
    if tozalash is not None:
        ikkinchi.append(tozalash)
    ikkinchi.append(InlineKeyboardButton(
        text="🚩 Belgini olish" if _belgilangan(item, berilgan) else "🚩 Belgilash",
        callback_data=f"mk:flag:{urinish_id}:{slot_no}"))
    qatorlar.append(ikkinchi)

    # 3-qator: navigatsiya. Xarita tugmasida UMUMIY HOLAT ko'rinadi —
    # «nechtasiga javob berdim» degan savol uchun alohida ekran ochish
    # shart emas.
    bosh = [n for n in _bosh_slotlar(items, berilgan) if n != slot_no]
    javobli = len(items) - len(_bosh_slotlar(items, berilgan))
    nav = []
    if slot_no > 1:
        nav.append(InlineKeyboardButton(
            text="⬅️", callback_data=f"mk:go:{urinish_id}:{slot_no - 1}"))
    nav.append(InlineKeyboardButton(
        text=f"🗂 {javobli}/{len(items)}",
        callback_data=f"mk:map:{urinish_id}"))
    keyingi_bosh = next((n for n in bosh if n > slot_no), bosh[0] if bosh else None)
    if keyingi_bosh:
        nav.append(InlineKeyboardButton(
            text=f"⏭ {keyingi_bosh}",
            callback_data=f"mk:go:{urinish_id}:{keyingi_bosh}"))
    if slot_no < len(items):
        nav.append(InlineKeyboardButton(
            text="➡️", callback_data=f"mk:go:{urinish_id}:{slot_no + 1}"))
    qatorlar.append(nav)

    qatorlar.append([InlineKeyboardButton(
        text="🏁 Yakunlash", callback_data=f"mk:review:{urinish_id}")])
    return _kb(qatorlar)


# ===========================================================================
# 5. Javob qabul qilish
# ===========================================================================

@router.callback_query(F.data.startswith("mk:a:"))
async def cb_javob(callback: CallbackQuery, state: FSMContext, session, user: User):
    if await _takror_bosish(state, callback.data):
        await callback.answer()
        return

    _, _, urinish_s, slot_s, part, qiymat = callback.data.split(":")
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None or urinish.id != int(urinish_s):
        if urinish is not None:
            await callback.answer("Bu eski karta — joriy savolga qayting.",
                                  show_alert=True)
        return

    slot_no = int(slot_s)
    berilgan = await store.javoblar(session, urinish)
    eski = berilgan.get((slot_no, part))
    # Tanlangan variantni qayta bosish — javobni o'chiradi
    yangi = None if (eski and (eski.answer_raw or "").strip() == qiymat) else qiymat

    # Telegramga javob YOZUVDAN OLDIN.
    #
    # Nega. Telegram callback javobini ~15 soniyada kutadi, SQLite ning
    # `busy_timeout` i esa aynan 15 000 ms (`bot/database.py`). Mock
    # testda bir necha o'quvchi bir vaqtda javob yozsa, yozuv shu
    # chegaragacha kutishi mumkin va javob muddatdan keyin ketadi:
    # «query is too old» (02.09.2026 da 24 marta). O'quvchi tomonda bu
    # «tugmani bosdim, hech narsa bo'lmadi» bo'lib ko'rinadi.
    #
    # Bu yerga qo'yilgani muhim: yuqoridagi amallar — O'QISH, ular WAL
    # rejimida yozuvchini kutmaydi. Yagona sekin amal quyidagi yozuv.
    # Shu tartibda «eski karta» ogohlantirishi ham, javob matni ham
    # saqlanadi (ikkalasi ham ack'dan oldin hisoblanadi).
    await callback.answer(f"✓ {qiymat}" if yangi else "Javob o'chirildi")

    await store.javob_yoz(session, urinish, slot_no, part, yangi,
                          seconds=_sarflangan(data))

    items = await store.slotlar(session, mock.id)
    keyingi = min(slot_no + 1, len(items)) if yangi else slot_no
    await state.update_data(slot=keyingi)
    await _savol_korsat(callback.message, state, session, user)


def _sarflangan(data: dict) -> int:
    """Oxirgi ko'rsatishdan beri o'tgan vaqt — savolga sarflangan vaqt.

    Cheklov: bir savolda 30 daqiqadan ko'p "turish" chatni tashlab
    ketilgani deb qaraladi va hisobga olinmaydi.
    """
    belgi = data.get("oxirgi_korsatish")
    if not belgi:
        return 0
    ketgan = int((datetime.utcnow() - datetime.fromisoformat(belgi)).total_seconds())
    return ketgan if 0 < ketgan < 1800 else 0


@router.callback_query(F.data.startswith("mk:in:"))
async def cb_ochiq_soraydi(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, urinish_s, slot_s, part = callback.data.split(":")
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None or urinish.id != int(urinish_s):
        # Eski karta: tugma bosildi, lekin u boshqa urinishga tegishli.
        # Ilgari bu yerdan JIM chiqilardi va Telegram tugmani abadiy
        # «aylantirib» turardi — imtihon soati ketayotgan payt o'quvchi
        # bot qotib qolgan deb o'ylardi. `_urinish_tekshir` urinish
        # umuman topilmasa o'zi javob beradi; qolgan holatda shu yerda.
        if urinish is not None:
            await callback.answer("Bu eski karta — joriy savolga qayting.",
                                  show_alert=True)
        return

    await state.update_data(kutilayotgan=(int(slot_s), part))
    await state.set_state(MockFlow.ochiq_javob)
    await callback.message.answer(
        f"⌨️ <b>{slot_s}-topshiriq, {part}) javobi</b>\n\n"
        "Javobni yozib yuboring.\n\n"
        "<b>Namuna:</b> <code>12</code> · <code>0,5</code> · <code>4/pi</code> · "
        "<code>x=2</code> · <code>[-3;-2]</code>\n"
        "<i>Yozuv shakli erkin: 4/pi, 4/π va \\dfrac{4}{\\pi} bir xil qabul "
        "qilinadi; 0,5 = 0.5.</i>\n\n"
        "Bo'sh qoldirish uchun: /otkaz",
    )
    await callback.answer()


@router.message(Command("otkaz"), MockFlow.ochiq_javob)
async def cmd_otkaz(message: Message, state: FSMContext, session, user: User):
    await state.set_state(MockFlow.ishlamoqda)
    await message.answer("⬜ Bo'sh qoldirildi.")
    await _savol_korsat(message, state, session, user)


@router.message(MockFlow.ochiq_javob, F.text)
async def msg_ochiq_javob(message: Message, state: FSMContext, session, user: User):
    data, urinish, mock = await _holat(state, session, user)
    if urinish is None or urinish.is_finished:
        await state.clear()
        return

    slot_no, part = data.get("kutilayotgan", (None, None))
    if slot_no is None:
        await state.set_state(MockFlow.ishlamoqda)
        return

    javob = message.text.strip()[:MAX_JAVOB]
    await store.javob_yoz(session, urinish, slot_no, part, javob,
                          seconds=_sarflangan(data))

    items = await store.slotlar(session, mock.id)
    item = next((i for i in items if i.slot_no == slot_no), None)
    qismlar = [p for p, _ in me.ball_qismlari(item.ball)] if item else []

    keyingi_part = None
    if part in qismlar:
        idx = qismlar.index(part)
        if idx + 1 < len(qismlar):
            keyingi_part = qismlar[idx + 1]

    # Har bo'lakda bir xil tasdiq — ilgari b) da tasdiq chiqmasdi
    await message.answer(f"✓ {slot_no}{part}) qabul qilindi: <code>{_h(javob)}</code>")

    if keyingi_part:
        await state.update_data(kutilayotgan=(slot_no, keyingi_part))
        await message.answer(
            f"⌨️ Endi <b>{slot_no}{keyingi_part})</b> javobini yozing (yoki /otkaz):")
        return

    await state.set_state(MockFlow.ishlamoqda)
    await state.update_data(slot=min(slot_no + 1, len(items)))
    await _savol_korsat(message, state, session, user)


@router.message(MockFlow.ishlamoqda, F.text)
async def msg_test_paytida(message: Message, state: FSMContext, session, user: User):
    """Test paytida yozilgan matn javobsiz qolmasin.

    Ilgari foydalanuvchi «c» deb yozsa bot umuman javob bermasdi va odam
    javobim qabul qilindimi deb bilmasdi. Endi: harf variantga mos kelsa
    javob sifatida qabul qilinadi, aks holda qisqa ko'rsatma beriladi.
    """
    data, urinish, mock = await _holat(state, session, user)
    if urinish is None or urinish.is_finished:
        return

    matn = message.text.strip().upper()
    items = await store.slotlar(session, mock.id)
    item = next((i for i in items if i.slot_no == data.get("slot")), None)

    if item and item.test_kind in ("Y-1", "Y-2") and matn in store.variantlar(item.test_kind):
        await store.javob_yoz(session, urinish, item.slot_no, "", matn,
                              seconds=_sarflangan(data))
        await state.update_data(slot=min(item.slot_no + 1, len(items)))
        await message.answer(f"✓ {item.slot_no}-topshiriq: {matn}")
        await _savol_korsat(message, state, session, user)
        return

    await message.answer(
        "Javob uchun kartadagi tugmalardan foydalaning 👆\n"
        "<i>Yoki shu yerga faqat variant harfini yozing: A, B, C, D.</i>")


@router.callback_query(F.data.startswith("mk:clrmenu:"))
async def cb_tozalash_menyusi(callback: CallbackQuery, state: FSMContext,
                              session, user: User):
    """Qaysi bo'lakni tozalash — bir necha bo'lakda javob bo'lsa.

    Nega alohida oyna. Har bo'lakka alohida 🧽 tugmasi qo'yilsa,
    to'rt bo'lakli topshiriqda savol ostida sakkizta tugma paydo
    bo'ladi va savolning o'zi ekrandan chiqib ketadi. Bu oyna esa
    faqat kerak bo'lganda ochiladi.
    """
    _, _, urinish_s, slot_s = callback.data.split(":")
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None or urinish.id != int(urinish_s):
        if urinish is not None:
            await callback.answer("Bu eski karta — joriy savolga qayting.",
                                  show_alert=True)
        return

    slot_no = int(slot_s)
    items = await store.slotlar(session, mock.id)
    item = next((i for i in items if i.slot_no == slot_no), None)
    if item is None:
        await callback.answer(matnlar.topilmadi("Topshiriq"), show_alert=True)
        return

    berilgan = await store.javoblar(session, urinish)
    qatorlar = []
    for part, _ball in me.ball_qismlari(item.ball):
        j = berilgan.get((slot_no, part))
        qiymat = (j.answer_raw or "").strip() if j else ""
        if qiymat:
            qatorlar.append([InlineKeyboardButton(
                text=f"🧽 {part}) {_javob_qisqa(qiymat)}",
                callback_data=f"mk:clr:{urinish.id}:{slot_no}:{part}")])
    qatorlar.append([InlineKeyboardButton(
        text="⬅️ Bekor qilish",
        callback_data=f"mk:go:{urinish.id}:{slot_no}")])
    await callback.answer()
    await callback.message.answer(
        f"<b>{slot_no}-topshiriq</b> — qaysi javobni tozalaymiz?",
        reply_markup=_kb(qatorlar))



@router.callback_query(F.data.startswith("mk:clr:"))
async def cb_tozala(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, urinish_s, slot_s, part = callback.data.split(":")
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None or urinish.id != int(urinish_s):
        # Eski karta: tugma bosildi, lekin u boshqa urinishga tegishli.
        # Ilgari bu yerdan JIM chiqilardi va Telegram tugmani abadiy
        # «aylantirib» turardi — imtihon soati ketayotgan payt o'quvchi
        # bot qotib qolgan deb o'ylardi. `_urinish_tekshir` urinish
        # umuman topilmasa o'zi javob beradi; qolgan holatda shu yerda.
        if urinish is not None:
            await callback.answer("Bu eski karta — joriy savolga qayting.",
                                  show_alert=True)
        return

    slot_no = int(slot_s)
    items = await store.slotlar(session, mock.id)
    item = next((i for i in items if i.slot_no == slot_no), None)
    if item:
        # `part` bo'lsa — faqat o'sha bo'lak; bo'lmasa — butun topshiriq
        qismlar = ([part] if part
                   else [p for p, _b in me.ball_qismlari(item.ball)])
        for p in qismlar:
            await store.javob_yoz(session, urinish, slot_no, p, None)

    await callback.answer("🧽 Javob o'chirildi")
    await _savol_korsat(callback.message, state, session, user)


@router.callback_query(F.data.startswith("mk:flag:"))
async def cb_belgila(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, urinish_s, slot_s = callback.data.split(":")
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None or urinish.id != int(urinish_s):
        # Eski karta: tugma bosildi, lekin u boshqa urinishga tegishli.
        # Ilgari bu yerdan JIM chiqilardi va Telegram tugmani abadiy
        # «aylantirib» turardi — imtihon soati ketayotgan payt o'quvchi
        # bot qotib qolgan deb o'ylardi. `_urinish_tekshir` urinish
        # umuman topilmasa o'zi javob beradi; qolgan holatda shu yerda.
        if urinish is not None:
            await callback.answer("Bu eski karta — joriy savolga qayting.",
                                  show_alert=True)
        return

    slot_no = int(slot_s)
    berilgan = await store.javoblar(session, urinish)
    items = await store.slotlar(session, mock.id)
    item = next((i for i in items if i.slot_no == slot_no), None)
    if not item:
        await callback.answer()
        return

    hozir = _belgilangan(item, berilgan)
    for part, _b in me.ball_qismlari(item.ball):
        mavjud = berilgan.get((slot_no, part))
        await store.javob_yoz(session, urinish, slot_no, part,
                              mavjud.answer_raw if mavjud else None,
                              flagged=not hozir)
    await callback.answer("🚩 Belgilandi" if not hozir else "Belgi olindi")
    await _savol_korsat(callback.message, state, session, user)


@router.callback_query(F.data.startswith("mk:go:"))
async def cb_otish(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, urinish_s, slot_s = callback.data.split(":")
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None or urinish.id != int(urinish_s):
        # Eski karta: tugma bosildi, lekin u boshqa urinishga tegishli.
        # Ilgari bu yerdan JIM chiqilardi va Telegram tugmani abadiy
        # «aylantirib» turardi — imtihon soati ketayotgan payt o'quvchi
        # bot qotib qolgan deb o'ylardi. `_urinish_tekshir` urinish
        # umuman topilmasa o'zi javob beradi; qolgan holatda shu yerda.
        if urinish is not None:
            await callback.answer("Bu eski karta — joriy savolga qayting.",
                                  show_alert=True)
        return

    await state.update_data(slot=int(slot_s))
    await callback.answer()
    await _savol_korsat(callback.message, state, session, user)


@router.callback_query(F.data.startswith("mk:map:"))
async def cb_xarita(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Xarita — har raqam bosiladigan tugma (3.4)."""
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None:
        return

    items = await store.slotlar(session, mock.id)
    berilgan = await store.javoblar(session, urinish)
    javobli, jami = _sanoq(items, berilgan)

    qatorlar, qator = [], []
    for it in items:
        toliq, qisman, _belgi = _qism_holati(it, berilgan)
        if _belgilangan(it, berilgan):
            nishon = "🚩"
        elif toliq:
            nishon = "🟩"
        elif qisman:
            nishon = "🟨"
        else:
            nishon = "⬜"
        qator.append(InlineKeyboardButton(
            text=f"{nishon}{it.slot_no}",
            callback_data=f"mk:go:{urinish.id}:{it.slot_no}"))
        if len(qator) == 6:
            qatorlar.append(qator)
            qator = []
    if qator:
        qatorlar.append(qator)

    qatorlar.append([InlineKeyboardButton(
        text="↩️ Davom etish",
        callback_data=f"mk:go:{urinish.id}:{data.get('slot', 1)}")])

    await callback.message.answer(
        f"🗂 <b>Javoblar xaritasi</b>\n"
        f"✍️ To'ldirilgan: <b>{javobli}</b>/{jami} topshiriq\n\n"
        "🟩 to'liq · 🟨 yarim (a yoki b) · ⬜ bo'sh · 🚩 belgilangan\n"
        "<i>Raqamni bosing — o'sha topshiriqqa o'tasiz.</i>",
        reply_markup=_kb(qatorlar))
    await callback.answer()


# ===========================================================================
# 6. Ko'rib chiqish va yakunlash
# ===========================================================================

@router.callback_query(F.data.startswith("mk:review"))
async def cb_korib_chiqish(callback: CallbackQuery, state: FSMContext, session, user: User):
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None:
        return
    await callback.answer()
    await _korib_chiqish(callback.message, state, session, user)


async def _korib_chiqish(message: Message, state: FSMContext, session, user: User):
    """Yakunlash oynasi — sanoq ham, ro'yxat ham TOPSHIRIQ bo'yicha.

    Ilgari «Bo'sh: 24» yozilib, ro'yxatda 14 ta raqam chiqardi: son
    pozitsiyalardan (55 ta), ro'yxat esa topshiriqlardan (45 ta) olingandi.
    Endi ikkalasi bitta manbadan — son ro'yxatdagi raqamlar soniga teng.
    """
    data, urinish, mock = await _holat(state, session, user)
    if urinish is None or mock is None:
        # Sessiya tozalangan (test yakunlangan yoki bot qayta ishga
        # tushgan) — eski kartaning tugmasi bosilgan bo'lsa shu yerda
        # to'xtaymiz, aks holda `mock.id` da AttributeError chiqadi.
        await state.clear()
        return
    items = await store.slotlar(session, mock.id)
    berilgan = await store.javoblar(session, urinish)

    javobli, jami = _sanoq(items, berilgan)
    bosh_slotlar = _bosh_slotlar(items, berilgan)
    belgili = sorted({it.slot_no for it in items if _belgilangan(it, berilgan)})

    matn = (
        "❗️ <b>Testni yakunlashdan oldin tekshiring</b>\n\n"
        f"✍️ To'liq javob berilgan: <b>{javobli}</b>/{jami}\n"
        f"⬜️ Belgilanmagan: <b>{len(bosh_slotlar)}</b>/{jami}\n"
    )
    if bosh_slotlar:
        # Chala to'ldirilgan ochiq savol qaysi bo'lagi yetishmayotgani bilan
        belgilar = []
        for it in items:
            if it.slot_no in bosh_slotlar:
                belgilar.append(_qism_holati(it, berilgan)[2])
        matn += "   " + ", ".join(belgilar) + "\n"
    if belgili:
        matn += f"🚩 Belgilangan: {', '.join(map(str, belgili))}\n"
    matn += (
        "\n⚠️ Javobi belgilanmagan savolga <b>0 ball</b> beriladi, lekin "
        "natijada «javobsiz» deb ko'rsatiladi.\n\n"
        "Yakunlaymizmi?"
    )

    # Har bo'sh topshiriqqa bir bosishda o'tish (9.2)
    qatorlar, qator = [], []
    for n in bosh_slotlar[:24]:
        qator.append(InlineKeyboardButton(
            text=str(n), callback_data=f"mk:go:{urinish.id}:{n}"))
        if len(qator) == 6:
            qatorlar.append(qator)
            qator = []
    if qator:
        qatorlar.append(qator)

    qatorlar.append([InlineKeyboardButton(
        text="✅ Ha, yakunlansin", callback_data=f"mk:finish:{urinish.id}")])
    qatorlar.append([InlineKeyboardButton(
        text="↩️ Davom etaman",
        callback_data=f"mk:go:{urinish.id}:{data.get('slot', 1)}")])

    await message.answer(matn, reply_markup=_kb(qatorlar))


@router.callback_query(F.data.startswith("mk:finish"))
async def cb_yakunla(callback: CallbackQuery, state: FSMContext, session, user: User):
    if await _takror_bosish(state, callback.data):
        await callback.answer()
        return
    data, urinish, mock = await _urinish_tekshir(callback, state, session, user)
    if urinish is None:
        return
    await callback.answer()
    await _yakunla(callback.message, state, session, user)


async def _yakunla(message: Message, state: FSMContext, session, user: User,
                   vaqt_tugadi: bool = False):
    data, urinish, mock = await _holat(state, session, user)
    if urinish is None:
        await state.clear()
        return

    n = await store.natija(session, urinish, saqla=True, vaqt_tugadi=vaqt_tugadi)
    await state.clear()

    if vaqt_tugadi:
        await message.answer("⏰ <b>Vaqt tugadi</b> — test avtomatik yakunlandi.")
    await _natija_korsat(message, session, user, urinish, mock, n)


def natija_qisqa_matni(mock, n: me.Natija) -> str:
    """1-bosqich: nechta topdi va qaysilarida — ballsiz.

    Nega ball yo'q. T-ball guruh o'rtachasi va og'ishiga nisbatan
    o'lchanadi, ya'ni bitta odamdan chiqmaydi. Guruh to'lmaguncha
    ko'rsatiladigan har qanday raqam taxmin bo'lardi — ilgari aynan
    shunday qilinardi (`t_ball_taxminiy`) va o'sha to'qilgan raqamdan
    daraja ham, OTM balli ham chiqarilardi.

    Javoblar xaritasi darhol ko'rsatiladi: u faqat ✅/❌/⬜️ beradi,
    to'g'ri javobni oshkor qilmaydi.
    """
    jami = len(n.pozitsiyalar)
    return (
        f"🎓 <b>{_h(mock.name)}</b>\n\n"
        f"✅ Javoblaringiz qabul qilindi.\n\n"
        f"✅ To'g'ri: <b>{n.togri}</b> / {jami}\n"
        f"❌ Noto'g'ri: <b>{n.xato}</b>\n"
        f"⬜ Javobsiz: <b>{n.bosh}</b>\n"
        f"⏱ Sarflangan vaqt: {_vaqt(n.vaqt.jami_sekund)}\n\n"
        f"{me.javob_xaritasi(n.pozitsiyalar)}\n"
        "📢 <b>Ballar tez orada guruhda e'lon qilinadi.</b>\n"
        "<i>T-ball butun guruh natijasidan hisoblanadi — shuning uchun "
        "darhol chiqmaydi. Tayyor bo'lgach sizga xabar keladi.</i>"
    )


def xatolar_qatorlari(n: me.Natija) -> list[str]:
    """Xato va javobsiz topshiriqlar — o'quvchining javobi va to'g'ri javob.

    Faqat mock YOPILGANDAN keyin ko'rsatiladi (`store.kalit_ochiqmi`):
    kalit — hammaning narsasi, uni birinchi tugatgan odamga berib
    bo'lmaydi. Yopilgach esa yashirishning ma'nosi qolmaydi va aynan
    shu ro'yxat o'quvchiga eng kerakli narsa: qayerda va nimaga adashdi.

    To'g'ri ishlangan topshiriqlar ro'yxatga kirmaydi — 45 qatordan
    o'quvchi kerakli 8 tasini izlab o'tirmasin.
    """
    xato = [p for p in n.pozitsiyalar if not p.togri and not p.javobsiz]
    bosh = [p for p in n.pozitsiyalar if p.javobsiz]

    qatorlar: list[str] = []
    if xato:
        qatorlar.append(f"❌ <b>Noto'g'ri — {len(xato)} ta</b>")
        for p in xato:
            qatorlar.append(
                f"<b>{_h(p.belgi)}.</b>  siz: <code>{_h(str(p.javob))}</code>"
                f"  →  to'g'ri: <b>{_h(p.kalit)}</b>")
    if bosh:
        if qatorlar:
            qatorlar.append("")
        qatorlar.append(f"⬜ <b>Javobsiz — {len(bosh)} ta</b>")
        for p in bosh:
            qatorlar.append(f"<b>{_h(p.belgi)}.</b>  to'g'ri: <b>{_h(p.kalit)}</b>")

    if not qatorlar:
        qatorlar.append("🎉 <b>Xato yo'q — hamma topshiriq to'g'ri!</b>")
    return qatorlar


async def _xatolar_yubor(message: Message, mock, n: me.Natija) -> None:
    """Xatolar ro'yxatini yuboradi, kerak bo'lsa bir necha xabarga bo'lib.

    45 topshiriqning ochiq javoblari uzun bo'lishi mumkin — bitta
    xabarga sig'masa Telegram butun xabarni rad etadi, o'quvchi esa
    hech narsa ko'rmaydi.
    """
    bosh = (f"📕 <b>{_h(mock.name)} — xatolar va to'g'ri javoblar</b>\n"
            "<i>Test yopilgani uchun kalit ochildi.</i>\n\n")
    bolak, uzunlik = [bosh], len(bosh)
    for qator in xatolar_qatorlari(n):
        if uzunlik + len(qator) > 3500:
            await message.answer("\n".join(bolak))
            bolak, uzunlik = [], 0
        bolak.append(qator)
        uzunlik += len(qator) + 1
    if bolak:
        await message.answer("\n".join(bolak))


async def _natija_korsat(message: Message, session, user: User, urinish, mock, n: me.Natija):
    # 1-bosqich. Ball ishonchli bo'lmaguncha — natija rejimi yopiq YOKI
    # guruh statistikasi yetmaydi — faqat javoblar ko'rsatiladi.
    if not store.ball_ochiqmi(mock, n):
        qatorlar = []
        if store.kalit_ochiqmi(mock):
            qatorlar.append([InlineKeyboardButton(
                text="📕 Xatolar va to'g'ri javoblar",
                callback_data=f"mk:r:{urinish.id}:xatolar")])
        await message.answer(
            natija_qisqa_matni(mock, n),
            reply_markup=_kb(qatorlar + [
                [InlineKeyboardButton(text="🎓 Boshqa mock", callback_data="mk:list")],
                [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
            ]))
        return

    # 2-bosqich. Bu yerga faqat ball ishonchli bo'lganda kelinadi
    # (`store.ball_ochiqmi`), shuning uchun «(taxminiy)» shoxi ham,
    # guruh yetmagani haqidagi izoh ham kerak emas.
    #
    # «Xom ball» qatori olib tashlandi: ball og'irligi yozilmagan yangi
    # mocklarda u aynan «To'g'ri N» bilan bir xil raqam, eskilarida esa
    # sertifikatga aloqasi yo'q ichki hisob. Bosh raqam — T-ball.
    keyingi = n.keyingi
    matn = (
        f"🎓 <b>{_h(mock.name)} — NATIJA</b>\n\n"
        f"📐 <b>{n.t_ball:g} T-ball</b> · 🏅 <b>{n.daraja}</b>\n"
        f"🎯 OTM balli: <b>{n.otm('1-fan'):g}</b> (1-fan) · "
        f"<b>{n.otm('2-fan'):g}</b> (2-fan)\n"
    )
    if keyingi:
        nom, farq = keyingi
        matn += f"📈 <b>{nom}</b> darajasiga <b>{farq:g} T-ball</b> yetmadi\n"
    matn += (
        f"\n✅ To'g'ri: <b>{n.togri}</b> / {len(n.pozitsiyalar)}  ({n.percent:g}%)\n"
        f"❌ Noto'g'ri: <b>{n.xato}</b>\n"
        f"⬜ Javobsiz: <b>{n.bosh}</b>\n"
        f"⏱ Sarflangan vaqt: {_vaqt(n.vaqt.jami_sekund)}\n"
    )

    # Rasch — variantlararo solishtirish. Faqat oldingi urinish bo'lsa
    # ko'rsatiladi: bitta natija uchun θ o'quvchiga hech narsa aytmaydi.
    oldingi = await store.oldingi_urinish(session, user, urinish)
    if oldingi is not None and oldingi.rasch_theta is not None \
            and urinish.rasch_theta is not None:
        farq = urinish.rasch_theta - oldingi.rasch_theta
        # Ikki bahoning xatosi qo'shilib chegara beradi — shovqinni
        # "o'sish" deb ko'rsatmaslik uchun.
        chegara = ((urinish.rasch_xato or 0.3) ** 2 + (oldingi.rasch_xato or 0.3) ** 2) ** 0.5
        if farq > chegara:
            xulosa = "📈 <b>o'sish bor</b> — variant qiyinligini hisobga olganda ham"
        elif farq < -chegara:
            xulosa = "📉 <b>pasayish</b> — variant qiyinligini hisobga olganda ham"
        else:
            xulosa = "➖ <b>sezilarli o'zgarish yo'q</b> (farq o'lchov xatosi ichida)"
        matn += f"\n🔬 Oldingi mockka nisbatan: {xulosa}\n"

    orin = await store.reytingdagi_orin(session, mock.id, user.id)
    if orin:
        matn += (f"\n🏆 Reytingdagi o'rningiz: <b>{orin['orin']}</b>"
                 f"/{orin['jami']}\n")

    taqqos = await store.taqqoslash(session, mock.id, n.ball)
    if taqqos:
        matn += (
            f"\n👥 Bu variantni <b>{taqqos['qatnashchi']}</b> kishi ishlagan.\n"
            f"   O'rtacha ball: <b>{taqqos['ortacha']:g}</b> · "
            f"eng yuqori: <b>{taqqos['eng_yuqori']:g}</b>\n"
        )
        # Foiz faqat yetarli qatnashchi bo'lganda ma'noli. Ikki kishidan
        # birinchi bo'lgan odamga «50% qatnashchidan yuqoridasiz» deyish —
        # to'g'ri hisob, lekin kulgili xulosa.
        if taqqos["qatnashchi"] >= FOIZ_MIN_QATNASHCHI:
            matn += f"   Siz <b>{taqqos['foiz_orin']}%</b> qatnashchidan yuqoridasiz.\n"

    premium_kerak = (mock.analysis_level == "premium"
                     and not is_premium(user, mock.subject_id))
    qatorlar = [
        [InlineKeyboardButton(text="🏆 Reyting jadvali",
                              callback_data=f"mk:top:{mock.id}")],
        [InlineKeyboardButton(text="🗺 Javoblar xaritasi",
                              callback_data=f"mk:r:{urinish.id}:xarita")],
    ]
    # Kalit test yopilgandan keyin ochiladi — premiumga bog'liq emas.
    # Xatosini bilish tahlil emas, eng oddiy qaytarma aloqa.
    if store.kalit_ochiqmi(mock):
        qatorlar.insert(1, [InlineKeyboardButton(
            text="📕 Xatolar va to'g'ri javoblar",
            callback_data=f"mk:r:{urinish.id}:xatolar")])
    if premium_kerak:
        matn += (
            "\n🔒 <b>To'liq tahlil premium ichida:</b>\n"
            "• bo'lim kesimi — qaysi mavzuda necha ball yo'qotdingiz\n"
            "• vaqt tahlili — qayerda vaqt ketdi\n"
            "• xato sababi — bilmaslikmi, shoshilishmi, vaqtmi\n"
            "• shaxsiy tayyorgarlik rejasi va xatolar bo'yicha test\n"
        )
        qatorlar.append([InlineKeyboardButton(text="💎 Premium olish",
                                              callback_data="premium:plans")])
    else:
        qatorlar += [
            [InlineKeyboardButton(text="📊 Bo'lim kesimi",
                                  callback_data=f"mk:r:{urinish.id}:bolim")],
            [InlineKeyboardButton(text="⏱ Vaqt tahlili",
                                  callback_data=f"mk:r:{urinish.id}:vaqt")],
            [InlineKeyboardButton(text="🔍 Xato sababi",
                                  callback_data=f"mk:r:{urinish.id}:sabab")],
            [InlineKeyboardButton(text="🧠 Shaxsiy reja (AI)",
                                  callback_data=f"mk:r:{urinish.id}:reja")],
        ]
        # «Xatolarim bo'yicha test» faqat haqiqatan mashq savoli
        # topilganda ko'rsatiladi — bosilganda «savol yo'q» deyish
        # tugmani yolg'onga aylantiradi.
        if await store.retest_savollari(session, n, limit=1):
            qatorlar.insert(-1, [InlineKeyboardButton(
                text="🎯 Xatolarim bo'yicha test",
                callback_data=f"mk:r:{urinish.id}:retest")])
    qatorlar.append([InlineKeyboardButton(
        text="📐 Ball qanday hisoblanadi?", callback_data="mk:shkala")])
    qatorlar.append([InlineKeyboardButton(text="🎓 Boshqa mock", callback_data="mk:list")])
    qatorlar.append([InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")])

    await message.answer(matn, reply_markup=_kb(qatorlar))


# ===========================================================================
# 7. Reyting jadvali
# ===========================================================================

@router.callback_query(F.data.startswith("mk:top:"))
async def cb_reyting(callback: CallbackQuery, session, user: User):
    mock_id = int(callback.data.split(":")[2])
    mock = await store.mock_ol(session, mock_id)
    if not mock:
        await callback.answer(matnlar.topilmadi("Variant"), show_alert=True)
        return

    jadval = await store.reyting(session, mock_id, limit=10)
    if not jadval:
        await callback.answer("Bu variantni hali hech kim yakunlamagan", show_alert=True)
        return

    meniki = await store.reytingdagi_orin(session, mock_id, user.id)

    matn = (f"🏆 <b>{_h(mock.name)} — REYTING</b>\n"
            f"<i>Ball bo'yicha; teng bo'lsa tezroq tugatgan yuqorida.</i>\n\n"
            "<code>О'rin  Ball   Vaqt   Ism</code>\n")
    medal = {1: "🥇", 2: "🥈", 3: "🥉"}
    for q in jadval:
        belgi = medal.get(q["orin"], f"{q['orin']:>2}.")
        ozi = " ⬅️" if q["user_id"] == user.id else ""
        matn += (f"<code>{belgi:<5}{q['ball']:>5.1f}  {_vaqt(q['sekund']):>6}</code>  "
                 f"{_h(q['ism'][:20])}{ozi}\n")

    if meniki and meniki["orin"] > len(jadval):
        matn += (f"\n<code>…</code>\n"
                 f"<code>{meniki['orin']:>2}.  {meniki['ball']:>5.1f}  "
                 f"{_vaqt(meniki['sekund']):>6}</code>  {_h(meniki['ism'][:20])} ⬅️\n")
    if meniki:
        matn += f"\n👥 Jami qatnashchi: <b>{meniki['jami']}</b>"

    await callback.message.answer(matn, reply_markup=_kb([
        [InlineKeyboardButton(text="🎓 Mock ro'yxati", callback_data="mk:list")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ]))
    await callback.answer()


KURS_VIDEO_KALIT = "kurs_video"


@router.callback_query(F.data == "mk:reja_kurs")
async def cb_reja_kurs(callback: CallbackQuery, session, user: User):
    """To'liq reja — kurs taklifi (video bilan).

    O'quvchi shu yergacha kelgan bo'lsa, u o'z natijasini, zaif
    bo'limlarini va uch kunlik rejasini ko'rgan. Taklif shu kontekstda
    aniq bo'ladi: qolgan kunlar va materiallar kurs ichida. Video
    admin tomonidan `/kursvideo` bilan qo'yiladi; qo'yilmagan bo'lsa
    faqat matn yuboriladi — taklif baribir ishlaydi.
    """
    from bot.database import get_setting
    from bot.handlers.premium import PREMIUM_SAHIFA, admin_aloqa_kb

    await callback.answer()

    video = await get_setting(session, KURS_VIDEO_KALIT)
    if video:
        try:
            await callback.message.answer_video(
                video,
                caption=("🎬 <b>Kurs qanday ishlaydi</b>\n\n"
                         "Rejangizning qolgan kunlari, har mavzuga video "
                         "dars, mashqlar va xato daftari — hammasi shu "
                         "yerda. Videoni ko'ring, keyin admin bilan "
                         "bog'laning."))
        except Exception as e:
            log.warning("Kurs videosi yuborilmadi: %s", e)

    await callback.message.answer(PREMIUM_SAHIFA, reply_markup=admin_aloqa_kb())


@router.message(Command("kursvideo"))
async def cmd_kurs_video(message: Message, session, user: User):
    """Kurs videosini qo'yish: videoni shu buyruq bilan yuboring.

    Video `file_id` sifatida saqlanadi — fayl serverda yotmaydi va
    Telegram uni qayta yuklamaydi.
    """
    from bot.database import get_setting, set_setting

    # `settings.ADMIN_IDS` — vergul bilan yozilgan MATN; unda `in` ishlatish
    # har bir admin bo'lmagan odamda TypeError berardi.
    from bot.services import rollar

    if not rollar.admin_mi(user):
        return

    matn = (message.text or message.caption or "")
    if "ochir" in matn.lower():
        await set_setting(session, KURS_VIDEO_KALIT, "")
        await session.commit()
        await message.answer("🗑 Kurs videosi olib tashlandi.")
        return

    video = message.video or (message.reply_to_message.video
                              if message.reply_to_message else None)
    if not video:
        joriy = await get_setting(session, KURS_VIDEO_KALIT)
        await message.answer(
            "🎬 <b>Kurs videosi</b>\n\n"
            + ("Hozir video qo'yilgan ✅\n\n" if joriy else "Hozir video yo'q.\n\n")
            + "Yangisini qo'yish: videoni shu chatga yuboring va izohiga "
              "<code>/kursvideo</code> yozing (yoki videoga javob qilib "
              "shu buyruqni yuboring).\n"
              "O'chirish: <code>/kursvideo ochir</code>")
        return

    await set_setting(session, KURS_VIDEO_KALIT, video.file_id)
    await session.commit()
    await message.answer("✅ Kurs videosi saqlandi. Endi «🎯 To'liq rejani "
                         "ochish» tugmasida shu video chiqadi.")


# ===========================================================================
# 8. Natija bo'limlari
# ===========================================================================

@router.callback_query(F.data.startswith("mk:r:"))
async def cb_natija_bolim(callback: CallbackQuery, session, user: User):
    _, _, attempt_s, bolim = callback.data.split(":")
    urinish = await store.urinish_ol(session, int(attempt_s))
    if urinish is None or urinish.user_id != user.id:
        await callback.answer(matnlar.topilmadi("Natija"), show_alert=True)
        return
    mock = await store.mock_ol(session, urinish.mock_id)
    n = await store.natija(session, urinish, vaqt_tugadi=urinish.timed_out)

    # Xarita va xatolar ro'yxati premiumdan tashqarida: birinchisi faqat
    # ✅/❌ beradi, ikkinchisi test yopilgandan keyin ochiladigan kalit.
    # Premium — tahlil (bo'lim kesimi, vaqt, sabab, reja) uchun.
    yopiq_tahlil = (mock.analysis_level == "premium"
                    and not is_premium(user, mock.subject_id))
    if bolim not in ("xarita", "xatolar") and yopiq_tahlil:
        await callback.answer("🔒 To'liq tahlil premium ichida", show_alert=True)
        return

    qoshimcha: list = []
    if bolim == "xatolar":
        if not store.kalit_ochiqmi(mock):
            await callback.answer(
                "🔒 To'g'ri javoblar test yopilgandan keyin ochiladi",
                show_alert=True)
            return
        await callback.answer()
        await _xatolar_yubor(callback.message, mock, n)
        return
    if bolim == "xarita":
        matn = ("🗺 <b>Javoblar xaritasi</b>\n"
                "✅ to'g'ri     ❌ noto'g'ri     ⬜️ javob berilmagan\n\n"
                + me.javob_xaritasi(n.pozitsiyalar))
        if store.kalit_ochiqmi(mock):
            qoshimcha = [[InlineKeyboardButton(
                text="📕 Xatolar va to'g'ri javoblar",
                callback_data=f"mk:r:{urinish.id}:xatolar")]]
    elif bolim == "bolim":
        matn = _bolim_matni(n)
    elif bolim == "vaqt":
        matn = _vaqt_matni(n)
    elif bolim == "sabab":
        matn = await _sabab_matni(session, n)
    elif bolim == "retest":
        await _retest(callback, session, user, n)
        return
    elif bolim == "reja":
        await callback.answer("🧠 Reja tayyorlanmoqda…")
        matn = await _reja_matni(session, urinish, mock, n, user)
        if not is_premium(user, mock.subject_id):
            matn, yopiq = _reja_kesilgan(matn)
            if yopiq:
                matn += ("\n\n🔒 <b>Yopiq qism — " + str(len(yopiq))
                         + " kun:</b>\n"
                         + "\n".join(f"   • {_h(k)}" for k in yopiq)
                         + "\n\nBu kunlarning vazifalari, materiallari va "
                           "mashqlari kurs ichida. Reja siz uchun allaqachon "
                           "tuzilgan — ochish kifoya.")
                qoshimcha = [[InlineKeyboardButton(
                    text="🎯 To'liq rejani ochish",
                    callback_data="mk:reja_kurs")]]
    else:
        matn = "Noma'lum bo'lim"

    await callback.message.answer(matn, reply_markup=_kb(qoshimcha + [
        [InlineKeyboardButton(text="🎓 Mock ro'yxati", callback_data="mk:list")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ]))
    await callback.answer()


def _bolim_matni(n: me.Natija) -> str:
    matn = ("📊 <b>Bo'limlar bo'yicha</b>\n"
            "<i>Eng ko'p ball yo'qotilgan bo'lim yuqorida.</i>\n\n")
    for b in n.bolimlar:
        chiziq = "▓" * round(b.foiz / 10) + "░" * (10 - round(b.foiz / 10))
        matn += (f"<b>{_h(b.nom)}</b>\n"
                 f"{chiziq} {b.foiz}%  ({b.olingan:g}/{b.maksimal:g} ball)\n"
                 f"✅ {b.togri} · ❌ {b.xato} · ⬜ {b.bosh}"
                 f" · yo'qotilgan: <b>{b.yoqotilgan:g} ball</b>\n\n")
    eng = n.bolimlar[0] if n.bolimlar else None
    if eng and eng.yoqotilgan > 0:
        matn += (f"💡 Faqat <b>{_h(eng.nom)}</b> bo'limini tuzatsangiz, "
                 f"ballingiz <b>{eng.yoqotilgan:g} ball</b> ga oshadi.")
    return matn


def _vaqt_matni(n: me.Natija) -> str:
    v = n.vaqt
    if not v.olchandimi:
        return ("⏱ <b>Vaqt tahlili</b>\n\n"
                "Bu urinishda har topshiriqqa sarflangan vaqt o'lchanmagan "
                "(javob varaqasi rejimi). Botda savol-javob rejimida ishlasangiz, "
                "qaysi topshiriqda vaqt ketayotgani aniq ko'rinadi.")
    matn = (f"⏱️ <b>Vaqt tahlili</b>\n\n"
            f"Jami sarfladingiz: <b>{_vaqt(v.jami_sekund)}</b> daqiqa\n"
            f"Bir savolga o'rtacha: <b>{_vaqt(v.ortacha_sekund)}</b> daqiqa\n\n")
    if v.eng_uzun:
        matn += "<b>Eng ko'p vaqt ketgan:</b>\n"
        for belgi, sek in v.eng_uzun:
            matn += f"  {belgi}-savol — {_vaqt(sek)} daqiqa\n"
        matn += ("❗️ Shu tipdagi savollar bilan ko'proq mashq qiling va "
                 "ketadigan vaqtni qisqartiring.\n\n")
    if v.tez_xatolar:
        matn += (f"⚡️ <b>Shoshilib xato qilingan:</b> "
                 f"{', '.join(v.tez_xatolar)} — savollar\n"
                 "Shartni diqqat bilan o'qish odatini shakllantiring.\n\n")
    if v.vaqt_yetmadi:
        matn += (f"⏳ <b>Vaqt yetmagan:</b> {', '.join(v.vaqt_yetmadi)}\n"
                 "Bu topshiriqlarga umuman yetib borilmagan — tezlik ustida ishlash kerak.")
    return matn


async def _sabab_matni(session, n: me.Natija) -> str:
    matn = ("🔍 <b>Xato sababi</b>\n"
            "<i>Sabab vaqt va javob naqshidan taxmin qilinadi.</i>\n\n")
    for sabab, belgilar in sorted(n.sabablar.items(), key=lambda x: -len(x[1])):
        matn += (f"<b>{sabab}</b> — {len(belgilar)} ta\n"
                 f"  {', '.join(belgilar[:15])}{' …' if len(belgilar) > 15 else ''}\n"
                 f"  <i>{me.SABAB_IZOH.get(sabab, '')}</i>\n\n")

    if n.usul_bosliqlari:
        nomlar = await store.usul_nomlari(session, [mt for mt, _ in n.usul_bosliqlari[:5]])
        takror = [(mt, soni) for mt, soni in n.usul_bosliqlari if soni >= 2][:5]
        if takror:
            matn += "<b>Takrorlanuvchi bo'shliq (bitta usulda bir necha xato):</b>\n"
            for mt, soni in takror:
                matn += f"  • {_h(nomlar.get(mt, f'#{mt}'))} — {soni} ta xato\n"
    return matn


async def _retest(callback: CallbackQuery, session, user: User, n: me.Natija):
    savollar = await store.retest_savollari(session, n, limit=10)
    if not savollar:
        await callback.answer(
            "Bu xatolar bo'yicha bazada mashq savoli topilmadi", show_alert=True)
        return
    nomlar = await store.usul_nomlari(session, [mt for mt, _ in n.usul_bosliqlari[:5]])
    matn = (
        "🎯 <b>Xatolarim bo'yicha test</b>\n\n"
        f"Xato qilgan usullaringiz bo'yicha <b>{len(savollar)} ta</b> yangi savol "
        "tayyorlandi. Mock savollarining o'zi takrorlanmaydi — maqsad kalitni "
        "yodlash emas, usulni boshqa savolda qo'llash.\n\n"
    )
    if nomlar:
        matn += "<b>Qamrov:</b>\n" + "".join(
            f"  • {_h(nom)}\n" for nom in list(nomlar.values())[:5])
    await callback.message.answer(matn, reply_markup=_kb([
        [InlineKeyboardButton(text="🚀 Boshlash", callback_data="test:next")],
        [InlineKeyboardButton(text="📕 Xato daftari", callback_data="jrn:topics")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ]))
    await callback.answer()


# Bepul ko'rsatiladigan kunlar soni. Reja o'quvchi uchun eng qimmatli
# qism — uni butunlay yopib qo'yish ham, butunlay berib yuborish ham
# noto'g'ri: uch kun natija beradi va rejaning sifatini ko'rsatadi,
# qolgan to'rt kun kurs ichida davom etadi.
BEPUL_KUN = 3


def _reja_sarlavhasi(user: User, n: me.Natija) -> str:
    """Rejaning boshi: hozirgi holat va yetib boriladigan aniq maqsad.

    Raqamlar o'quvchining o'z javoblaridan olinadi — «yaxshi harakat
    qiling» degan umumiy gap emas, balki «A darajasiga 3,6 T-ball, ya'ni
    OTM da +5,2 ball qoldi» degan aniq masofa.
    """
    ism = _h((user.first_name or "").split()[0] if user.first_name else "")
    keyingi = n.keyingi

    matn = (f"🧠 <b>SHAXSIY REJA{' — ' + ism if ism else ''}</b>\n"
            f"<i>45 ta javobingiz tahlilidan tuzildi</i>\n\n"
            f"📐 Hozir: <b>{n.t_ball:g} T-ball · {n.daraja}</b> · "
            f"OTM {n.otm('1-fan'):g} ball (1-fan)\n")

    if keyingi:
        nom, farq = keyingi
        chegara = next(c for c, d in me.DARAJALAR if d == nom)
        osish = round(me.otm_ball(chegara, 93) - n.otm("1-fan"), 1)
        matn += (f"🎯 7 kunlik maqsad: <b>{nom}</b> "
                 f"(+{farq:g} T-ball → OTM da <b>+{osish:g} ball</b>)\n")
    else:
        matn += "🎯 7 kunlik maqsad: A+ darajasini mustahkamlash\n"

    eng = n.bolimlar[0] if n.bolimlar else None
    if eng and eng.yoqotilgan > 0:
        matn += (f"💰 Eng katta zaxira: <b>{_h(eng.nom)}</b> — "
                 f"shu bo'limda <b>{eng.yoqotilgan:g} ball</b> yotibdi\n")

    return matn + "\n"


async def _reja_matni(session, urinish, mock, n: me.Natija,
                      user: User = None) -> str:
    """To'liq 7 kunlik rejani yasaydi (va saqlaydi). Kesish chaqiruvchida."""
    if urinish.ai_feedback:
        return urinish.ai_feedback

    zaif = "; ".join(f"{b.nom}: {b.foiz}% o'zlashtirilgan, "
                     f"{b.yoqotilgan:g} ball yo'qotilgan"
                     for b in n.bolimlar[:3])
    sabab = ", ".join(f"{s} ({len(v)} ta)" for s, v in n.sabablar.items())
    keyingi = n.keyingi

    sorov = (
        f"O'quvchi Milliy Sertifikat mock testini ishladi.\n"
        f"Xom ball: {n.ball:g}/{n.maksimal_ball:g} ({n.percent:g}%).\n"
        f"T-ball {n.t_ball:g}, daraja {n.daraja}.\n"
        f"To'g'ri {n.togri}, noto'g'ri {n.xato}, javobsiz {n.bosh}.\n"
        f"Bo'limlar: {zaif}.\n"
        f"Xato sabablari: {sabab}.\n"
        + (f"Keyingi daraja {keyingi[0]} uchun {keyingi[1]:g} T-ball kerak.\n"
           if keyingi else "")
        + "\nShu ma'lumotdan 7 kunlik tayyorgarlik rejasi yoz.\n"
        "Qat'iy talablar:\n"
        "1. Har kun shu ko'rinishda boshlanadi: «<b>N-kun — MAVZU</b>».\n"
        "2. Sarlavhadan keyin 2 qator: birinchisi bugungi aniq vazifa "
        "(nechta masala, qaysi turdan, qancha vaqt), ikkinchisi «➕ shu kun "
        "qo'shadigan ball: X» ko'rinishida (yuqoridagi yo'qotilgan "
        "ballardan taqsimlab chiq).\n"
        "3. Birinchi uch kun eng ko'p ball yo'qotilgan bo'limlarga "
        "ajratilsin — o'quvchi natijani darhol ko'rsin.\n"
        "4. Maqtov, kirish so'zi va yakuniy tilak YO'Q. Faqat ish.\n"
        "5. O'zbek tilida, jami 200 so'zdan oshmasin."
    )

    matn = None
    if ai_service.is_available():
        try:
            javob = await ai_service.chat_tutor(sorov)
            if javob:
                matn = javob.get("text") if isinstance(javob, dict) else str(javob)
        except Exception as e:
            log.warning("Mock AI rejasi olinmadi: %s", e)

    if not matn:
        matn = _reja_zaxira(n)

    matn = (_reja_sarlavhasi(user, n) if user else "") + matn

    urinish.ai_feedback = matn
    await session.commit()
    return matn


def _reja_zaxira(n: me.Natija) -> str:
    """AI ishlamasa — natijadan to'g'ridan-to'g'ri tuzilgan reja.

    Bu «xatolik matni» emas: bo'limlar, xato sabablari va vaqt tahlili
    allaqachon hisoblangan, shuning uchun zaxira reja ham o'quvchining
    o'z javoblariga tayanadi.
    """
    kunlar = []
    for i, b in enumerate(n.bolimlar[:3], 1):
        kunlar.append(
            f"<b>{i}-kun — {_h(b.nom)}</b>\n"
            f"Nazariyani takrorlang va shu bo'limdan 20 ta masala yeching "
            f"(✅{b.togri} · ❌{b.xato} · ⬜️{b.bosh}).\n"
            f"➕ shu kun qo'shadigan ball: {b.yoqotilgan:g}")

    kun = len(kunlar) + 1
    if n.sabablar.get(me.SABAB_SHOSHILISH):
        belgilar = ", ".join(n.sabablar[me.SABAB_SHOSHILISH][:8])
        kunlar.append(
            f"<b>{kun}-kun — Shoshilishni to'xtatish</b>\n"
            f"Shoshilib xato qilingan savollar: {belgilar}. Har birini "
            f"shartni ikki marta o'qib qayta yeching.\n"
            "➕ shu kun qo'shadigan ball: yo'qotilganning taxminan yarmi")
        kun += 1

    kunlar.append(
        f"<b>{kun}-kun — Xato daftari</b>\n"
        "Bugungi barcha noto'g'ri javoblarni birma-bir qayta yeching.\n"
        "➕ shu kun qo'shadigan ball: takrorlanuvchi xatolar to'xtaydi")
    kunlar.append(
        f"<b>{kun + 1}-kun — Tezlik mashqi</b>\n"
        "45 ta savolni vaqt bilan ishlang, har savolga 3 daqiqadan oshmang.")
    kunlar.append(
        f"<b>{kun + 2}-kun — Qayta mock</b>\n"
        "Shu variantni qaytadan ishlab, T-ballni solishtiring.")

    return "\n\n".join(kunlar)


def _reja_kesilgan(matn: str) -> tuple[str, list[str]]:
    """Bepul qismni ajratadi: (ko'rsatiladigan matn, yopiq kunlar nomi).

    Kesish «N-kun» sarlavhalari bo'yicha: reja AI dan kelgani uchun
    uzunligi har safar boshqacha, lekin kunlar doim raqamlangan.
    Yopiq kunlarning NOMI ko'rsatiladi — o'quvchi nima qolganini biladi,
    lekin vazifani ko'rmaydi.
    """
    import re

    boshlar = [m for m in re.finditer(r"<b>\s*(\d+)-kun\s*[—-]?\s*([^<]*)</b>",
                                      matn)]
    if len(boshlar) <= BEPUL_KUN:
        return matn, []

    yopiq = [f"{m.group(1)}-kun — {m.group(2).strip()}" if m.group(2).strip()
             else f"{m.group(1)}-kun" for m in boshlar[BEPUL_KUN:]]
    return matn[:boshlar[BEPUL_KUN].start()].rstrip(), yopiq


SHKALA_IZOHI = (
    "📐 <b>Ball qanday hisoblanadi</b>\n\n"
    "<b>1. Rasch modeli.</b> Har savolga oldindan qat'iy ball yozilmaydi. "
    "Avval savolning qiyinligi aniqlanadi: savol ko'p talabgorga beriladi "
    "va necha foizi to'g'ri yechgani hisoblanadi. Shundan keyin har "
    "talabgorning qobiliyati (θ) topiladi.\n\n"
    "<b>2. T-ball.</b> Qobiliyat guruh ichida standartlashtiriladi:\n"
    "<code>Z = (θ − μ) / σ</code>\n"
    "<code>T = 50 + 10 × Z</code>\n"
    "O'rtacha natija ≈ <b>50</b>, o'rtachadan bir standart og'ish "
    "yuqorisi ≈ <b>60</b> T-ball.\n\n"
    "<b>3. Daraja.</b>\n"
    "<code>≥70 → A+   65–69,9 → A    60–64,9 → B+</code>\n"
    "<code>55–59,9 → B   50–54,9 → C+   46–49,9 → C</code>\n"
    "46 dan past — sertifikat berilmaydi.\n\n"
    "<b>4. OTM balli.</b> A+ va A — fan bo'yicha maksimal ball. Quyi "
    "darajalar proporsional:\n"
    "<code>OTM = T × maks / 65</code>\n"
    "1-fan uchun maks 93, 2-fan uchun 63.\n\n"
    "<i>Botdagi T-ball shu mockni ishlagan o'quvchilar guruhidan "
    "hisoblanadi — DTM ning umumiy statistikasi bilan aynan bir xil "
    "bo'lishi shart emas, lekin darajaning o'zi shu shkalada.</i>"
)


@router.callback_query(F.data == "mk:shkala")
async def cb_shkala(callback: CallbackQuery):
    """«Ball qanday hisoblanadi» — baholash mantig'i ochiq aytiladi.

    O'quvchi «nega 62 ta to'g'ri javobga B+ berildi» degan savolga javob
    topa olmasa, natijaga ishonchi qolmaydi.
    """
    await callback.answer()
    await callback.message.answer(SHKALA_IZOHI)
