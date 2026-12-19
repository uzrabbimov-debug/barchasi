"""
Ota-ona paneli — to'liq, sodda, kuchli.
Raqobatchilarda yo'q darajada: real-time statistika, haftalik hisobot, ko'p bola,
bildirishnoma boshqaruvi, maxfiylik nazorati.
"""
import random
import logging
from datetime import datetime, timedelta, date
from aiogram import Router, F
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove, Contact,
)
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func, and_

from bot.database import (
    User, ParentLink, ParentLinkCode, TestAttempt, UserTopicProgress, Topic,
    Payment, CertificateGrant, PromocodeAttempt, Promocode,
)
from bot.services.oquv.test_engine import is_premium

log = logging.getLogger(__name__)
router = Router()


class ParentOnboard(StatesGroup):
    awaiting_phone = State()
    awaiting_relation = State()


# ==================== TALABA: ulanish kodi yaratish ====================

@router.message(Command("parent_link"))
@router.message(F.text == "👨‍👩‍👧 Ota-onamni ulash")
async def cmd_parent_link(message: Message, session, user: User):
    """Talaba ota-onasi uchun bog'lanish kodi oladi."""
    # Eski kodlar tozalansin
    code_str = f"{random.randint(100000, 999999)}"
    while (await session.execute(select(ParentLinkCode).where(ParentLinkCode.code == code_str))).scalar_one_or_none():
        code_str = f"{random.randint(100000, 999999)}"

    link_code = ParentLinkCode(
        code=code_str,
        child_user_id=user.id,
        expires_at=datetime.utcnow() + timedelta(minutes=15),
    )
    session.add(link_code)
    await session.commit()

    bot_username = (await message.bot.get_me()).username
    deep_link = f"https://t.me/{bot_username}?start=parent_{code_str}"

    text = (
        "👨‍👩‍👧 <b>OTA-ONA PANELINI ULASH</b>\n\n"
        f"🔢 Sizning kod: <code>{code_str}</code>\n"
        f"⏰ Amal qiladi: <b>15 daqiqa</b>\n\n"
        "<b>Ota-onangiz uchun yo'l:</b>\n"
        f"1️⃣ Quyidagi linkni unga yuboring:\n"
        f"<code>{deep_link}</code>\n\n"
        "yoki\n\n"
        f"2️⃣ U bot'ga kirib quyidagini yozsin:\n"
        f"<code>/start parent_{code_str}</code>\n\n"
        "🔒 <b>Maxfiylik:</b> ota-ona faqat sizning natijalaringizni ko'radi, yozishmalarni emas."
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 Otam/onamga yuborish", switch_inline_query=
            f"Ota-onam, bot panelini ulash uchun: {deep_link}")],
        [InlineKeyboardButton(text="🔄 Yangi kod", callback_data="parent:regen_code")],
        [InlineKeyboardButton(text="\U0001F3E0 Bosh menyu", callback_data="menu:home")],
    ])
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "parent:invite")
async def parent_invite(callback: CallbackQuery, session, user: User):
    """Test natijasidan: «Natijani ota-onamga ko'rsatish» (23.11.2026)."""
    await cmd_parent_link(callback.message, session, user)
    await callback.answer()


@router.callback_query(F.data == "parent:regen_code")
async def regen_code(callback: CallbackQuery, session, user: User):
    await cmd_parent_link(callback.message.reply_to_message or callback.message, session, user)
    await callback.answer("Yangi kod yaratildi")


# ==================== OTA-ONA: deep-link bilan kirish ====================

@router.message(CommandStart(deep_link=True, magic=F.args.startswith("parent_")))
async def parent_deep_link(message: Message, command: CommandObject, state: FSMContext, session, user: User):
    """Ota-ona deep-link bilan kirdi (faqat parent_ prefiksi)."""
    arg = command.args or ""
    if not arg.startswith("parent_"):
        return  # let common.py /start handler take it
    code_str = arg.split("_", 1)[1]

    link_code = (await session.execute(
        select(ParentLinkCode).where(ParentLinkCode.code == code_str)
    )).scalar_one_or_none()

    if not link_code:
        await message.answer("❌ Bunday kod topilmadi. Bolangizdan yangi kod so'rang.")
        return

    if link_code.used_at:
        await message.answer("⚠️ Bu kod allaqachon ishlatilgan. Bolangizdan yangi kod so'rang.")
        return

    if link_code.expires_at < datetime.utcnow():
        await message.answer("⏰ Kod muddati tugagan. Bolangizdan yangi kod so'rang.")
        return

    if link_code.child_user_id == user.id:
        await message.answer("❌ O'zingizning kodingizdan foydalanib bo'lmaydi.")
        return

    # Allaqachon ulangan bo'lsa
    existing = (await session.execute(
        select(ParentLink).where(
            ParentLink.parent_user_id == user.id,
            ParentLink.child_user_id == link_code.child_user_id,
            ParentLink.is_active == True,
        )
    )).scalar_one_or_none()

    if existing:
        await message.answer("ℹ️ Siz bu bola bilan allaqachon bog'langansiz.")
        await show_parent_menu(message, session, user)
        return

    child = (await session.execute(
        select(User).where(User.id == link_code.child_user_id)
    )).scalar_one_or_none()

    if not child:
        await message.answer("❌ Bola topilmadi.")
        return

    await state.update_data(
        link_code_id=link_code.id,
        child_user_id=link_code.child_user_id,
        child_name=child.first_name,
    )

    # Telefon raqamini so'rash
    kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📱 Telefon raqamim", request_contact=True)],
            [KeyboardButton(text="❌ Bekor qilish")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )

    await message.answer(
        f"👋 Salom! <b>{child.first_name}</b>ning ota-onasi bo'lganingizni tasdiqlash uchun "
        f"telefon raqamingizni yuboring.\n\n"
        f"🔒 Telefon raqami faqat tasdiqlash uchun, hech kim bilan baham ko'rilmaydi.",
        reply_markup=kb,
    )
    await state.set_state(ParentOnboard.awaiting_phone)


@router.message(ParentOnboard.awaiting_phone, F.text == "❌ Bekor qilish")
async def cancel_onboard(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Bekor qilindi.", reply_markup=ReplyKeyboardRemove())


@router.message(ParentOnboard.awaiting_phone, F.contact)
async def got_phone(message: Message, state: FSMContext, session, user: User):
    contact: Contact = message.contact
    # contact.user_id (Telegram ID) — user.tg_user_id bilan solishtiriladi
    # Agar user_id None bo'lsa (boshqa contact) ham qabul qilamiz —
    # asosiysi raqam mavjud bo'lsa
    if contact.user_id and contact.user_id != user.tg_user_id:
        await message.answer(
            "⚠️ Bu boshqa odamning kontakti. <b>O'zingizning</b> telefon "
            "raqamingizni yuboring.\n\n"
            "📱 Pastdagi <b>'Telefon raqamim'</b> tugmasini bosing\n"
            "yoki raqamni qo'lda yozing (masalan: <code>+998901234567</code>)."
        )
        return

    phone = contact.phone_number
    await _save_phone_and_continue(message, state, session, user, phone)


@router.message(ParentOnboard.awaiting_phone, F.text)
async def got_phone_text(message: Message, state: FSMContext, session, user: User):
    """Foydalanuvchi telefon raqamini qo'lda yozsa ham qabul qilamiz."""
    import re
    text = message.text.strip()

    # Bekor qilish allaqachon yuqorida handle qilingan
    if text == "❌ Bekor qilish":
        return

    # Telefon raqamini ajratish
    digits = re.sub(r"\D", "", text)
    if len(digits) < 9 or len(digits) > 15:
        await message.answer(
            "⚠️ Telefon raqami noto'g'ri.\n\n"
            "📱 Pastdagi <b>'Telefon raqamim'</b> tugmasini bosing,\n"
            "yoki to'g'ri formatda yozing: <code>+998901234567</code>"
        )
        return

    # Normalize: +998... format
    if not digits.startswith("998") and len(digits) == 9:
        digits = "998" + digits
    phone = "+" + digits

    await _save_phone_and_continue(message, state, session, user, phone)


async def _save_phone_and_continue(message: Message, state: FSMContext, session, user: User, phone: str):
    """Telefon saqlash va munosabat so'rash."""
    await state.update_data(phone=phone)
    user.phone = phone
    await session.commit()

    # Munosabat
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🤱 Ona", callback_data="parent:rel:mother"),
            InlineKeyboardButton(text="👨 Ota", callback_data="parent:rel:father"),
        ],
        [InlineKeyboardButton(text="👨‍👩‍👧 Boshqa qarindosh", callback_data="parent:rel:other")],
    ])

    await message.answer(
        "✅ Telefon qabul qilindi.\n\n"
        "Bolaga kim bo'lasiz?",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("👇", reply_markup=kb)
    await state.set_state(ParentOnboard.awaiting_relation)


@router.callback_query(F.data.startswith("parent:rel:"), ParentOnboard.awaiting_relation)
async def got_relation(callback: CallbackQuery, state: FSMContext, session, user: User):
    rel = callback.data.split(":")[2]
    rel_uz = {"mother": "Ona", "father": "Ota", "other": "Qarindosh"}[rel]

    data = await state.get_data()

    # Link yaratish
    link = ParentLink(
        parent_user_id=user.id,
        child_user_id=data["child_user_id"],
        relationship=rel,
        parent_phone=data.get("phone"),
    )
    session.add(link)

    # Kodni "used" qilish
    link_code = (await session.execute(
        select(ParentLinkCode).where(ParentLinkCode.id == data["link_code_id"])
    )).scalar_one_or_none()
    if link_code:
        link_code.used_at = datetime.utcnow()
        link_code.used_by_parent_id = user.id

    await session.commit()
    await state.clear()

    await callback.message.edit_text(
        f"🎉 <b>Tabriklaymiz! Ulanish muvaffaqiyatli!</b>\n\n"
        f"👤 Sizning roli: <b>{rel_uz}</b>\n"
        f"👶 Bola: <b>{data['child_name']}</b>\n\n"
        f"Endi siz bola progressini kuzatib borishingiz mumkin.\n"
        f"Pastdagi menyu orqali boshlang 👇"
    )

    await show_parent_menu(callback.message, session, user)
    await callback.answer("✅ Bog'langan", show_alert=False)

    # Bolaga bildirishnoma
    try:
        child = (await session.execute(
            select(User).where(User.id == data["child_user_id"])
        )).scalar_one_or_none()
        if child:
            await callback.bot.send_message(
                child.tg_user_id,
                f"👨‍👩‍👧 <b>Ota-onangiz panelni ulashdi!</b>\n\n"
                f"Endi {rel_uz} sizning natijalaringizni kuzatib boradi.\n"
                f"💡 Yozishmalar va shaxsiy ma'lumotlar maxfiy qoladi."
            )
    except Exception:
        pass


# ==================== OTA-ONA MENYUSI ====================

def parent_menu_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Bolam haqida"), KeyboardButton(text="📅 Haftalik hisobot")],
            [KeyboardButton(text="🎯 Mavzular bo'yicha"), KeyboardButton(text="🔔 Bildirishnomalar")],
            [KeyboardButton(text="💎 To'lovlar"), KeyboardButton(text="👥 Bolalarim")],
            [KeyboardButton(text="⚙️ Sozlamalar"), KeyboardButton(text="❌ Panelni o'chirish")],
        ],
        resize_keyboard=True,
    )


async def show_parent_menu(message: Message, session, user: User):
    links = await get_active_parent_links(session, user.id)
    if not links:
        return

    child_link = links[0]
    child = (await session.execute(select(User).where(User.id == child_link.child_user_id))).scalar_one()

    await message.answer(
        f"👨‍👩‍👧 <b>OTA-ONA PANELI</b>\n\n"
        f"👤 Joriy bola: <b>{child.first_name}</b>\n"
        f"🆔 ID: {child.tg_user_id}\n\n"
        "Kerakli bo'limni tanlang 👇",
        reply_markup=parent_menu_kb(),
    )


@router.message(Command("parent"))
async def cmd_parent(message: Message, session, user: User):
    links = await get_active_parent_links(session, user.id)
    if not links:
        await message.answer(
            "ℹ️ Siz hali hech qanday bola bilan bog'lanmagansiz.\n\n"
            "Bolangizdan <b>👨‍👩‍👧 Ota-onamni ulash</b> tugmasini bosib, kod olishini so'rang.\n"
            "Yoki bola sizga deep-link yuborsin."
        )
        return
    await show_parent_menu(message, session, user)


async def get_active_parent_links(session, parent_user_id: int) -> list[ParentLink]:
    return list((await session.execute(
        select(ParentLink).where(
            ParentLink.parent_user_id == parent_user_id,
            ParentLink.is_active == True,
        )
    )).scalars().all())


async def get_focus_child(session, parent_user: User) -> User | None:
    """Joriy fokus qilingan bolani qaytaradi (faqat 1 bo'lsa o'sha)."""
    links = await get_active_parent_links(session, parent_user.id)
    if not links:
        return None
    # Hozirgi MVP: birinchi aktiv bola
    child = (await session.execute(select(User).where(User.id == links[0].child_user_id))).scalar_one_or_none()
    return child


async def _bola_fani(session, child: User) -> tuple[int, str]:
    """Bolaning joriy fani: (id, nomi) — 29.09.2026.

    Ota-ona ekranlari ilgari barcha fanlarni bitta raqamga qo'shardi.
    Endi hammasi bolaning JORIY fani bo'yicha va fan nomi matnda turadi.
    """
    from bot.database import Subject

    fan_id = getattr(child, "current_subject_id", None) or 1
    nom = (await session.execute(
        select(Subject.name_uz_lat).where(Subject.id == fan_id)
    )).scalar() or ""
    return fan_id, nom


def _fan_bilan(q, fan_id: int):
    """TestAttempt so'rovini fan bilan cheklaydi (Topic orqali)."""
    return (q.join(Topic, Topic.id == TestAttempt.topic_id)
             .where(Topic.subject_id == fan_id))


# ==================== 📊 BOLAM HAQIDA ====================

@router.message(F.text == "📊 Bolam haqida")
async def about_child(message: Message, session, user: User):
    child = await get_focus_child(session, user)
    if not child:
        await message.answer("❌ Bola topilmadi. /parent_link orqali ulang.")
        return

    # 29.09.2026: barcha raqamlar bolaning JORIY fani bo'yicha
    fan_id, fan_nomi = await _bola_fani(session, child)
    from bot.services.hisobot.oquvchi_tahlili import statistika

    fan_stat = await statistika(session, child, subject_id=fan_id)
    jami_testlar = fan_stat["jami"]
    togri_javoblar = fan_stat["togri"]
    accuracy = int(togri_javoblar * 100 / jami_testlar) if jami_testlar else 0

    # Bugungi va haftalik
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time())
    week_start = today_start - timedelta(days=7)

    today_count = (await session.execute(_fan_bilan(
        select(func.count()).select_from(TestAttempt).where(
            TestAttempt.user_id == child.id,
            TestAttempt.attempted_at >= today_start,
        ), fan_id)
    )).scalar() or 0

    week_count = (await session.execute(_fan_bilan(
        select(func.count()).select_from(TestAttempt).where(
            TestAttempt.user_id == child.id,
            TestAttempt.attempted_at >= week_start,
        ), fan_id)
    )).scalar() or 0

    week_correct = (await session.execute(_fan_bilan(
        select(func.count()).select_from(TestAttempt).where(
            TestAttempt.user_id == child.id,
            TestAttempt.attempted_at >= week_start,
            TestAttempt.is_correct == True,
        ), fan_id)
    )).scalar() or 0
    week_accuracy = int(week_correct * 100 / week_count) if week_count else 0

    # Oxirgi aktivlik
    last_active = child.last_active_at.strftime('%d.%m.%Y %H:%M') if child.last_active_at else "Hech qachon"
    days_ago = (datetime.utcnow() - child.last_active_at).days if child.last_active_at else 999

    activity_status = "🟢 Aktiv" if days_ago == 0 else ("🟡 Yaqinda" if days_ago < 3 else "🔴 Yo'q")

    is_prem = child.premium_until and child.premium_until > datetime.utcnow()
    prem_text = f"💎 Premium ({child.premium_until.strftime('%d.%m.%Y')} gacha)" if is_prem else "🆓 Bepul"

    text = (
        f"👤 <b>{child.first_name}</b>\n"
        f"🎭 Status: {prem_text}\n"
        f"📡 {activity_status} (oxirgi: {last_active})\n"
        f"📚 Fan: <b>{fan_nomi or '—'}</b>\n\n"
        f"🔥 <b>STREAK:</b> {child.streak_days} kun\n"
        f"💎 <b>Zehan Coin:</b> {child.xp}\n\n"
        f"📊 <b>BUGUN:</b>\n"
        f"  • Testlar: {today_count}\n\n"
        f"📅 <b>OXIRGI 7 KUN:</b>\n"
        f"  • Testlar: {week_count}\n"
        f"  • Aniqlik: {week_accuracy}%\n\n"
        f"📈 <b>FAN BO'YICHA JAMI:</b>\n"
        f"  • Jami testlar: {jami_testlar}\n"
        f"  • To'g'ri javoblar: {togri_javoblar}\n"
        f"  • Aniqlik: <b>{accuracy}%</b>\n"
    )

    if days_ago >= 3 and is_prem:
        text += f"\n⚠️ <b>Diqqat:</b> bola {days_ago} kun aktiv emas. Eslatib qo'ying!"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📅 Haftalik hisobot", callback_data="parent:report:weekly")],
        [InlineKeyboardButton(text="🎯 Mavzular bo'yicha", callback_data="parent:topics")],
    ])
    await message.answer(text, reply_markup=kb)


# ==================== 📅 HAFTALIK HISOBOT ====================

@router.message(F.text == "📅 Haftalik hisobot")
@router.callback_query(F.data == "parent:report:weekly")
async def weekly_report(event, session, user: User):
    msg = event.message if isinstance(event, CallbackQuery) else event
    from bot.config import settings

    if not settings.LEGACY_MIXED_ANALYTICS_ENABLED:
        # Fanlar aralash hisoblanardi — fan kesimiga o'tguncha ko'rsatilmaydi.
        await msg.answer("🔜 Fanlar kesimida yangilanmoqda")
        if isinstance(event, CallbackQuery):
            await event.answer()
        return
    child = await get_focus_child(session, user)
    if not child:
        await msg.answer("❌ Bola topilmadi.")
        if isinstance(event, CallbackQuery):
            await event.answer()
        return

    week_start = datetime.utcnow() - timedelta(days=7)
    # 29.09.2026: faqat bolaning joriy fani
    fan_id, fan_nomi = await _bola_fani(session, child)

    # Kunlik testlar
    daily_data = []
    for i in range(7):
        day = (datetime.utcnow() - timedelta(days=6 - i)).date()
        day_start = datetime.combine(day, datetime.min.time())
        day_end = day_start + timedelta(days=1)

        count = (await session.execute(_fan_bilan(
            select(func.count()).select_from(TestAttempt).where(
                TestAttempt.user_id == child.id,
                TestAttempt.attempted_at >= day_start,
                TestAttempt.attempted_at < day_end,
            ), fan_id)
        )).scalar() or 0
        daily_data.append((day, count))

    week_count = sum(c for _, c in daily_data)

    week_correct = (await session.execute(_fan_bilan(
        select(func.count()).select_from(TestAttempt).where(
            TestAttempt.user_id == child.id,
            TestAttempt.attempted_at >= week_start,
            TestAttempt.is_correct == True,
        ), fan_id)
    )).scalar() or 0

    accuracy = int(week_correct * 100 / week_count) if week_count else 0

    # Bar chart (matn)
    max_count = max((c for _, c in daily_data), default=1) or 1
    chart = ""
    days_uz = ["Du", "Se", "Ch", "Pa", "Ju", "Sh", "Ya"]
    for i, (day, count) in enumerate(daily_data):
        bar_len = int(count / max_count * 10) if max_count > 0 else 0
        bar = "▓" * bar_len + "░" * (10 - bar_len)
        day_name = days_uz[day.weekday()]
        chart += f"<code>{day_name} {day.strftime('%d.%m')} {bar} {count:3d}</code>\n"

    # Mavzular bo'yicha eng zaif
    weak_q = (
        select(UserTopicProgress, Topic)
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .where(
            UserTopicProgress.user_id == child.id,
            UserTopicProgress.total_attempts >= 3,
            Topic.subject_id == fan_id,
        )
        .order_by(UserTopicProgress.accuracy_percent.asc())
        .limit(3)
    )
    weak_topics = list((await session.execute(weak_q)).all())

    weak_text = ""
    if weak_topics:
        weak_text = "\n<b>⚠️ Zaif mavzular:</b>\n"
        for prog, topic in weak_topics:
            weak_text += f"  • {topic.icon} {topic.name_uz_lat}: <b>{prog.accuracy_percent}%</b>\n"

    # Baho
    if accuracy >= 80:
        grade = "🏆 A'lo natija"
    elif accuracy >= 60:
        grade = "💪 Yaxshi"
    elif accuracy >= 40:
        grade = "📚 O'rtacha"
    else:
        grade = "⚠️ E'tibor kerak"

    text = (
        f"📅 <b>HAFTALIK HISOBOT</b>\n"
        f"👤 {child.first_name}\n"
        f"📚 Fan: <b>{fan_nomi or '—'}</b>\n"
        f"📆 {(week_start.date()).strftime('%d.%m')} — {datetime.utcnow().date().strftime('%d.%m.%Y')}\n\n"
        f"📊 <b>JAMI:</b>\n"
        f"  • Testlar: <b>{week_count}</b>\n"
        f"  • Aniqlik: <b>{accuracy}%</b>\n"
        f"  • Baho: {grade}\n\n"
        f"📈 <b>Kunlik aktivlik:</b>\n{chart}"
        f"{weak_text}"
    )
    await msg.answer(text)
    if isinstance(event, CallbackQuery):
        await event.answer()


# ==================== 🎯 MAVZULAR BO'YICHA ====================

@router.message(F.text == "🎯 Mavzular bo'yicha")
@router.callback_query(F.data == "parent:topics")
async def topics_progress(event, session, user: User):
    msg = event.message if isinstance(event, CallbackQuery) else event
    child = await get_focus_child(session, user)
    if not child:
        await msg.answer("❌ Bola topilmadi.")
        if isinstance(event, CallbackQuery):
            await event.answer()
        return

    # 29.09.2026: faqat bolaning joriy fani mavzulari
    fan_id, fan_nomi = await _bola_fani(session, child)
    q = (
        select(UserTopicProgress, Topic)
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .where(UserTopicProgress.user_id == child.id,
               Topic.subject_id == fan_id)
        .order_by(UserTopicProgress.accuracy_percent.desc())
    )
    rows = list((await session.execute(q)).all())

    if not rows:
        await msg.answer(
            f"📝 Bola hali {fan_nomi or 'bu fan'} bo'yicha test ishlamagan.")
        if isinstance(event, CallbackQuery):
            await event.answer()
        return

    text = (f"🎯 <b>MAVZULAR BO'YICHA</b>\n👤 {child.first_name}\n"
            f"📚 Fan: <b>{fan_nomi or '—'}</b>\n\n")

    for prog, topic in rows:
        if prog.accuracy_percent >= 80:
            badge = "🟢"
        elif prog.accuracy_percent >= 60:
            badge = "🟡"
        elif prog.accuracy_percent >= 40:
            badge = "🟠"
        else:
            badge = "🔴"

        bar_len = int(prog.accuracy_percent / 10)
        bar = "▓" * bar_len + "░" * (10 - bar_len)

        text += (
            f"{badge} <b>{topic.icon} {topic.name_uz_lat}</b>\n"
            f"<code>{bar} {prog.accuracy_percent:3d}%</code> ({prog.correct_attempts}/{prog.total_attempts})\n\n"
        )

    text += (
        "<b>Belgilar:</b>\n"
        "🟢 80%+ a'lo • 🟡 60-79% yaxshi • 🟠 40-59% o'rtacha • 🔴 40%- ish kerak"
    )

    await msg.answer(text)
    if isinstance(event, CallbackQuery):
        await event.answer()


# ==================== 💎 TO'LOVLAR ====================

@router.message(F.text == "💎 To'lovlar")
async def payments(message: Message, session, user: User):
    child = await get_focus_child(session, user)
    if not child:
        await message.answer("❌ Bola topilmadi.")
        return

    pays = list((await session.execute(
        select(Payment).where(Payment.user_id == child.id).order_by(Payment.created_at.desc()).limit(10)
    )).scalars().all())

    grants = list((await session.execute(
        select(CertificateGrant, Promocode)
        .outerjoin(Promocode, Promocode.id == CertificateGrant.promocode_id)
        .where(CertificateGrant.user_id == child.id, CertificateGrant.is_revoked == False)
        .order_by(CertificateGrant.granted_at.desc())
    )).all())

    is_prem = child.premium_until and child.premium_until > datetime.utcnow()

    text = f"💎 <b>TO'LOVLAR — {child.first_name}</b>\n\n"

    if is_prem:
        text += (
            f"✅ <b>Premium aktiv</b>\n"
            f"📅 Tugaydi: <b>{child.premium_until.strftime('%d.%m.%Y')}</b>\n"
            f"⏳ Qolgan: {(child.premium_until - datetime.utcnow()).days} kun\n\n"
        )
    else:
        text += "🆓 Hozir Premium yo'q\n\n"

    if pays:
        text += "<b>📋 To'lovlar tarixi:</b>\n"
        for p in pays[:5]:
            status_emoji = {"verified": "✅", "pending_review": "⏳", "rejected": "❌"}.get(p.status, "❔")
            text += f"{status_emoji} #{p.id} • {p.amount_uzs:,} so'm • {p.package_code} • {p.created_at.strftime('%d.%m.%Y')}\n"
        text += "\n"

    if grants:
        text += "<b>🎓 Sertifikat ruxsatlari:</b>\n"
        for g, p in grants[:5]:
            promo_name = p.code if p else "BARCHASIGA"
            amount = f"{g.amount_paid_uzs:,} so'm" if g.amount_paid_uzs else "bepul"
            text += f"• {promo_name} • {amount} • {g.granted_at.strftime('%d.%m.%Y')}\n"

    if not pays and not grants:
        text += "Hali to'lov yo'q."

    await message.answer(text)


# ==================== 🔔 BILDIRISHNOMALAR ====================

@router.message(F.text == "🔔 Bildirishnomalar")
async def notifications_settings(message: Message, session, user: User):
    links = await get_active_parent_links(session, user.id)
    if not links:
        return
    link = links[0]

    weekly_status = "✅ Yoqilgan" if link.weekly_report_enabled else "❌ O'chiq"
    daily_status = "✅ Yoqilgan" if link.daily_summary_enabled else "❌ O'chiq"
    kb_rows = [
        [InlineKeyboardButton(
            text=f"📅 Haftalik hisobot: {weekly_status}",
            callback_data="parent:toggle:weekly"
        )],
        [InlineKeyboardButton(
            text=f"🌙 Kunlik xulosa: {daily_status}",
            callback_data="parent:toggle:daily"
        )],
    ]

    text = (
        "🔔 <b>BILDIRISHNOMALAR</b>\n\n"
        "Quyidagi bildirishnomalarni yoqing/o'chiring:\n\n"
        "📅 <b>Haftalik hisobot</b> — har yakshanba 19:00\n"
        "🌙 <b>Kunlik xulosa</b> — har kuni 21:00 (faqat bola test ishlagan kunlar)\n\n"
        "💡 Avtomatik bildirishnomalar:\n"
        "  • Bola 3+ kun yo'q bo'lsa\n"
        "  • Premium tugashiga 7 kun qolganda\n"
        "  • Daraja ko'tarilganda"
    )
    await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb_rows))


@router.callback_query(F.data.startswith("parent:toggle:"))
async def toggle_notif(callback: CallbackQuery, session, user: User):
    kind = callback.data.split(":")[2]
    links = await get_active_parent_links(session, user.id)
    if not links:
        return
    link = links[0]

    if kind == "weekly":
        link.weekly_report_enabled = not link.weekly_report_enabled
    elif kind == "daily":
        link.daily_summary_enabled = not link.daily_summary_enabled

    await session.commit()
    await callback.answer("✓ Saqlandi")
    await notifications_settings(callback.message, session, user)


# ==================== 👥 BOLALARIM ====================

@router.message(F.text == "👥 Bolalarim")
async def my_children(message: Message, session, user: User):
    links = await get_active_parent_links(session, user.id)
    if not links:
        await message.answer("Hech qanday bola bilan bog'lanmagansiz.")
        return

    text = f"👥 <b>BOLALARIM ({len(links)})</b>\n\n"

    for link in links:
        child = (await session.execute(select(User).where(User.id == link.child_user_id))).scalar_one()
        is_prem = child.premium_until and child.premium_until > datetime.utcnow()
        prem = " 💎" if is_prem else ""
        text += (
            f"👤 <b>{child.first_name}</b>{prem}\n"
            f"   🆔 {child.tg_user_id}\n"
            f"   🔥 {child.streak_days} kun streak • 💎 {child.xp} Zehan Coin\n\n"
        )

    text += "💡 Yangi bolani ulash uchun u sizga deep-link yuborsin."

    await message.answer(text)


# ==================== ⚙️ SOZLAMALAR ====================

@router.message(F.text == "⚙️ Sozlamalar")
async def parent_settings(message: Message, session, user: User):
    text = (
        "⚙️ <b>SOZLAMALAR</b>\n\n"
        "📞 Aloqa:\n"
        f"  • Telefon: {user.phone or '—'}\n"
        f"  • Telegram: @{user.tg_username or 'no_username'}\n\n"
        "🔒 <b>Maxfiylik (har doim faol):</b>\n"
        "  ✅ Sizga ko'rinadi: progress, testlar natijasi\n"
        "  ❌ Sizga ko'rinmaydi: yozishmalar, shaxsiy ma'lumotlar\n\n"
        "💬 Adminga aloqa: @uzzehnadmin1"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Adminga yozish", url="https://t.me/uzzehnadmin1")],
    ])
    await message.answer(text, reply_markup=kb)


@router.message(F.text == "❌ Panelni o'chirish")
async def deactivate_panel(message: Message, session, user: User):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Ha, o'chirish", callback_data="parent:deactivate"),
            InlineKeyboardButton(text="❌ Bekor qilish", callback_data="parent:cancel_deactivate"),
        ]
    ])
    await message.answer(
        "⚠️ <b>Ota-ona panelini o'chirish</b>\n\n"
        "Siz o'chirsangiz, bola natijalarini ko'ra olmaysiz va bildirishnomalar to'xtaydi.\n\n"
        "Davom etamizmi?",
        reply_markup=kb,
    )


@router.callback_query(F.data == "parent:deactivate")
async def confirm_deactivate(callback: CallbackQuery, session, user: User):
    links = await get_active_parent_links(session, user.id)
    for link in links:
        link.is_active = False
    await session.commit()
    await callback.message.edit_text(
        "✅ Panel o'chirildi. Yana ulanish uchun bola sizga yangi kod yuborsin.",
        reply_markup=None,
    )
    await callback.answer()


@router.callback_query(F.data == "parent:cancel_deactivate")
async def cancel_deactivate(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer("Bekor qilindi")
