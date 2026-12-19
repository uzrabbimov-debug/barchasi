"""Admin uchun: promokod yaratish + misol berish + AI 20 ta test + tasdiqlash."""
import json
import re
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func

from bot.database import User, Promocode, PromocodeTest
from bot.services import ai as ai_service
from bot.services.sotuv.channel_check import normalize_channel
from bot.handlers.admin.admin import admin_only

log = logging.getLogger(__name__)
router = Router()


class PromocodeCreate(StatesGroup):
    code = State()
    title = State()
    channel = State()
    example = State()
    reviewing = State()
    # Linked-base mode
    linked_subject = State()
    linked_topic = State()
    linked_count = State()


# ==================== Boshlash ====================

@router.callback_query(F.data == "admin:create_promocode")
@router.message(Command("create_promocode"))
async def start_create(event, state: FSMContext, session, user: User):
    if not admin_only(user):
        if isinstance(event, CallbackQuery):
            await event.answer("Faqat admin", show_alert=True)
        return

    text = (
        "🎟 <b>YANGI PROMOKOD YARATISH</b>\n\n"
        "Bosqichlar:\n"
        "1️⃣ Promokod (kod) — masalan <code>ALG_03_QUAD</code>\n"
        "2️⃣ Sarlavha — masalan <i>Algebra 3-dars: Kvadrat tenglamalar</i>\n"
        "3️⃣ Maxfiy kanal — masalan <code>@aibotuchun</code>\n"
        "4️⃣ Misol test — siz yuborgan ko'rinishda sistema 20 ta o'xshash savol tayyorlaydi\n"
        "5️⃣ Tasdiqlash — har savolni ko'rib, saqlash yoki tashlash\n\n"
        "Bekor qilish: /cancel\n\n"
        "<b>1-qadam:</b> Promokod yozing (A-Z, 0-9, _):"
    )

    msg = event.message if isinstance(event, CallbackQuery) else event
    await msg.answer(text)
    await state.set_state(PromocodeCreate.code)
    if isinstance(event, CallbackQuery):
        await event.answer()


@router.message(Command("cancel"))
async def cancel_flow(message: Message, state: FSMContext, user: User):
    if await state.get_state():
        await state.clear()
        await message.answer("❌ Bekor qilindi.")


@router.message(PromocodeCreate.code, F.text)
async def get_code(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        await state.clear()
        return

    code = message.text.strip().upper()
    if not re.match(r"^[A-Z0-9_]{3,32}$", code):
        await message.answer(
            "❌ Noto'g'ri format.\n"
            "Faqat lotin harflari (A-Z), raqamlar (0-9) va pastki chiziq (_).\n"
            "3-32 belgi orasida.\n\n"
            "Masalan: <code>ALG_03_QUAD</code>"
        )
        return

    existing = (await session.execute(select(Promocode).where(Promocode.code == code))).scalar_one_or_none()
    if existing:
        await message.answer(f"⚠️ <code>{code}</code> allaqachon mavjud. Boshqa kod tanlang.")
        return

    await state.update_data(code=code)
    await message.answer(
        f"✅ Kod: <code>{code}</code>\n\n"
        "<b>2-qadam:</b> Sarlavhani yozing (masalan: <i>Algebra 3-dars: Kvadrat tenglamalar</i>)"
    )
    await state.set_state(PromocodeCreate.title)


@router.message(PromocodeCreate.title, F.text)
async def get_title(message: Message, state: FSMContext, user: User):
    if not admin_only(user):
        return
    title = message.text.strip()
    if len(title) < 3 or len(title) > 200:
        await message.answer("Sarlavha 3-200 belgi orasida bo'lsin.")
        return

    await state.update_data(title=title)
    await message.answer(
        f"✅ Sarlavha: <b>{title}</b>\n\n"
        "<b>3-qadam:</b> Maxfiy kanal username yoki ID ni yozing.\n"
        "Masalan: <code>@aibotuchun</code> yoki <code>-1001234567890</code>\n\n"
        "💡 Bot kanalda <b>administrator</b> bo'lishi shart!\n"
        "Agar kanal kerak bo'lmasa: <code>skip</code> deb yozing"
    )
    await state.set_state(PromocodeCreate.channel)


@router.message(PromocodeCreate.channel, F.text)
async def get_channel(message: Message, state: FSMContext, user: User):
    if not admin_only(user):
        return

    raw = message.text.strip()
    if raw.lower() == "skip":
        channel = None
    else:
        channel = normalize_channel(raw)

        # Tekshirish: bot kanalda admin mi
        try:
            chat_id = int(channel) if channel.startswith("-100") else channel
            chat = await message.bot.get_chat(chat_id)
            me = await message.bot.get_me()
            member = await message.bot.get_chat_member(chat_id, me.id)
            status = member.status
            if hasattr(status, 'value'):
                status = status.value
            if str(status).lower() not in ("administrator", "creator"):
                await message.answer(
                    f"⚠️ Bot <b>{chat.title}</b> kanalida administrator emas.\n\n"
                    "Botni admin qilib qayta urinib ko'ring yoki <code>skip</code> yozing."
                )
                return
            await message.answer(f"✅ Kanal: <b>{chat.title}</b> — bot admin ✓")
        except Exception as e:
            log.warning(f"Channel verify failed: {e}")
            await message.answer(
                "⚠️ Kanal topilmadi yoki bot kanalga qo'shilmagan.\n"
                "Botni kanalga qo'shib admin qiling, keyin qaytadan urinib ko'ring.\n\n"
                "Yoki <code>skip</code> deb yozing (kanal majburiy emas)."
            )
            return

    await state.update_data(channel=channel)

    # MODE PICKER — 2 ta yo'l
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Mavjud bazadan tortish (tez)", callback_data="pcm:linked")],
        [InlineKeyboardButton(text="🤖 AI yaratish (misol asosida)", callback_data="pcm:ai")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="pcm:cancel")],
    ])
    await message.answer(
        "<b>4-qadam:</b> Test'larni qaerdan olamiz?\n\n"
        "<b>📚 Mavjud bazadan tortish</b>\n"
        "Asosiy bazadagi (PDF/Excel/AI yuklangan) testlardan mavzu tanlab tortib olamiz. Tezroq.\n\n"
        "<b>🤖 AI yaratish</b>\n"
        "Sizning misolingiz asosida AI 20 ta yangi savol tuzadi. Sekinroq lekin maxsus.",
        reply_markup=kb,
    )


@router.callback_query(F.data == "pcm:cancel")
async def pcm_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Bekor qilindi.")
    await callback.answer()


@router.callback_query(F.data == "pcm:ai")
async def pcm_ai_mode(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await callback.message.edit_text(
        "🤖 <b>AI yaratish rejimi</b>\n\n"
        "Misol test ni quyidagi formatda yuboring:\n\n"
        "<code>Savol: x² - 5x + 6 = 0 tenglamani yeching\n"
        "A) x=1, 2\n"
        "B) x=2, 3\n"
        "C) x=3, 4\n"
        "D) x=-2, -3\n"
        "To'g'ri: B\n"
        "Tushuntirish: Vyetta teoremasi orqali...</code>\n\n"
        "Sistema shu misolga o'xshash <b>20 ta</b> yangi test tayyorlaydi."
    )
    await state.set_state(PromocodeCreate.example)
    await callback.answer()


@router.callback_query(F.data == "pcm:linked")
async def pcm_linked_mode(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    from bot.database import Subject, Test, Topic
    subjects = (await session.execute(
        select(Subject).where(Subject.is_active == True).order_by(Subject.order)
    )).scalars().all()

    rows = []
    for s in subjects:
        test_count = (await session.execute(
            select(func.count()).select_from(Test).join(Topic, Topic.id == Test.topic_id).where(
                Topic.subject_id == s.id, Test.is_published == True,
            )
        )).scalar() or 0
        rows.append([InlineKeyboardButton(
            text=f"{s.icon} {s.name_uz_lat} ({test_count} test)",
            callback_data=f"pcm_subj:{s.id}",
        )])
    rows.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="pcm:cancel")])

    await callback.message.edit_text(
        "📚 <b>Bazadan tortish rejimi</b>\n\n"
        "Qaysi fan'dan testlarni olamiz?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await state.set_state(PromocodeCreate.linked_subject)
    await callback.answer()


@router.callback_query(F.data.startswith("pcm_subj:"), PromocodeCreate.linked_subject)
async def pcm_pick_subject(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    from bot.database import Subject, Test, Topic
    subj_id = int(callback.data.split(":")[1])
    subj = (await session.execute(select(Subject).where(Subject.id == subj_id))).scalar_one_or_none()
    if not subj:
        await callback.answer("Fan topilmadi", show_alert=True)
        return

    await state.update_data(linked_subject_id=subj_id, linked_subject_name=subj.name_uz_lat)

    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == subj_id).order_by(Topic.order)
    )).scalars().all()

    rows = [[InlineKeyboardButton(text="🎲 Barcha mavzular (aralash)", callback_data="pcm_topic:0")]]
    for t in topics:
        test_count = (await session.execute(
            select(func.count()).select_from(Test).where(
                Test.topic_id == t.id, Test.is_published == True,
            )
        )).scalar() or 0
        if test_count > 0:
            rows.append([InlineKeyboardButton(
                text=f"{t.icon} {t.name_uz_lat} ({test_count})",
                callback_data=f"pcm_topic:{t.id}",
            )])

    if len(rows) == 1:
        await callback.message.edit_text(
            f"⚠️ {subj.icon} <b>{subj.name_uz_lat}</b> bazasida hali test yo'q.\n\n"
            f"Avval: /admin_pro → 📥 Bulk yuklash orqali testlar qo'shing."
        )
        await state.clear()
        await callback.answer()
        return

    rows.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="pcm:cancel")])

    await callback.message.edit_text(
        f"📚 <b>{subj.icon} {subj.name_uz_lat}</b>\n\n"
        f"Qaysi mavzudan testlarni olamiz?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await state.set_state(PromocodeCreate.linked_topic)
    await callback.answer()


@router.callback_query(F.data.startswith("pcm_topic:"), PromocodeCreate.linked_topic)
async def pcm_pick_topic(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    topic_id = int(callback.data.split(":")[1])
    data = await state.get_data()

    if topic_id == 0:
        topic_name = "Barcha mavzular (aralash)"
    else:
        from bot.database import Topic
        topic = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
        if not topic:
            await callback.answer("Topilmadi", show_alert=True)
            return
        topic_name = topic.name_uz_lat

    await state.update_data(linked_topic_id=topic_id or None, linked_topic_name=topic_name)

    rows = []
    for cnt in [10, 15, 20, 25, 30, 50]:
        rows.append([InlineKeyboardButton(
            text=f"{cnt} ta test",
            callback_data=f"pcm_count:{cnt}",
        )])
    rows.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="pcm:cancel")])

    await callback.message.edit_text(
        f"📚 <b>Tanlovingiz:</b>\n"
        f"  Fan: {data.get('linked_subject_name')}\n"
        f"  Mavzu: {topic_name}\n\n"
        f"<b>Har sessiyada nechta test ko'rsatamiz?</b>\n\n"
        f"💡 User promokod kiritsa, har gal shu son'da test tasodifiy tortiladi.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await state.set_state(PromocodeCreate.linked_count)
    await callback.answer()


@router.callback_query(F.data.startswith("pcm_count:"), PromocodeCreate.linked_count)
async def pcm_pick_count(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    cnt = int(callback.data.split(":")[1])
    data = await state.get_data()

    promo = Promocode(
        code=data["code"],
        title=data["title"],
        required_channel=data.get("channel"),
        linked_subject_id=data["linked_subject_id"],
        linked_topic_id=data.get("linked_topic_id"),
        linked_test_count=cnt,
        created_by_id=user.id,
        is_active=True,
        pass_threshold_percent=80,
    )
    session.add(promo)
    await session.commit()
    await session.refresh(promo)

    await callback.message.edit_text(
        f"🎉 <b>PROMOKOD YARATILDI!</b>\n\n"
        f"🎟 Kod: <code>{promo.code}</code>\n"
        f"📝 Sarlavha: {promo.title}\n"
        f"📚 Manba: {data['linked_subject_name']} → {data['linked_topic_name']}\n"
        f"🧪 Har sessiya: <b>{cnt} ta test</b>\n"
        f"🎯 O'tkazish: <b>80%</b>\n"
        f"📡 Kanal: {promo.required_channel or 'kerak emas'}\n\n"
        f"✅ User'lar <code>{promo.code}</code> deb yozsa, mavjud bazadan random {cnt} ta test ko'rsatiladi."
    )
    await state.clear()
    await callback.answer("✅ Yaratildi")


def _parse_example(text: str) -> dict | None:
    """Admin yuborgan matnni structured test'ga aylantirish."""
    lines = [l.rstrip() for l in text.split("\n") if l.strip()]
    question = None
    options = []
    correct = None
    explanation_parts = []
    parsing_explanation = False

    for line in lines:
        low = line.lower().strip()
        if low.startswith(("savol:", "savol :")) or low.startswith(("вопрос:", "question:")):
            question = line.split(":", 1)[1].strip()
        elif re.match(r"^[abcd][\)\.]\s", line, re.IGNORECASE):
            opt_id = line[0].upper()
            opt_text = line[2:].strip()
            options.append({"id": opt_id, "text": opt_text})
        elif low.startswith(("to'g'ri:", "togri:", "to'g'ri javob:", "correct:")):
            val = line.split(":", 1)[1].strip().upper()
            if val and val[0] in "ABCD":
                correct = val[0]
        elif low.startswith(("tushuntirish:", "explanation:", "izoh:")):
            parsing_explanation = True
            explanation_parts.append(line.split(":", 1)[1].strip())
        elif parsing_explanation:
            explanation_parts.append(line)
        elif question is None:
            question = line  # birinchi qatorni savol deb qabul qilish

    if not question or len(options) != 4 or not correct:
        return None

    return {
        "question": question,
        "options": options,
        "correct": correct,
        "explanation": " ".join(explanation_parts) if explanation_parts else "Tushuntirish avtomatik qo'shiladi.",
    }


@router.message(PromocodeCreate.example, F.text)
async def get_example_and_generate(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        return

    if not ai_service.is_available():
        await message.answer("⚠️ Generator servisi sozlanmagan. Konfiguratsiyani tekshiring.")
        await state.clear()
        return

    example = _parse_example(message.text)
    if not example:
        await message.answer(
            "❌ Format noto'g'ri. Iltimos quyidagi shaklda yuboring:\n\n"
            "<code>Savol: ...\n"
            "A) ...\n"
            "B) ...\n"
            "C) ...\n"
            "D) ...\n"
            "To'g'ri: A\n"
            "Tushuntirish: ...</code>"
        )
        return

    await state.update_data(example=example)
    data = await state.get_data()

    progress_msg = await message.answer(
        "⚙️ <b>Sistema 20 ta test tayyorlamoqda...</b>\n\n"
        "Bu 30-60 sekund vaqt olishi mumkin. 4 marta 5 ta savol generatsiya qilinadi.\n\n"
        "⏳ 1/4 batch..."
    )

    all_tests = []
    total_tokens_in = 0
    total_tokens_out = 0

    for batch_num in range(1, 5):
        try:
            await progress_msg.edit_text(
                f"⚙️ <b>Sistema 20 ta test tayyorlamoqda...</b>\n\n"
                f"⏳ {batch_num}/4 batch ({len(all_tests)} ta tayyor)"
            )
        except Exception:
            pass

        result = await ai_service.generate_similar_tests(example, count=5)
        if not result:
            continue

        all_tests.extend(result["tests"])
        total_tokens_in += result["tokens_in"]
        total_tokens_out += result["tokens_out"]

        if len(all_tests) >= 20:
            break

    if len(all_tests) < 5:
        await progress_msg.edit_text(
            f"❌ Yetarlicha test tayyorlanmadi (faqat {len(all_tests)} ta).\n"
            "Qaytadan urinib ko'ring yoki misolni o'zgartiring."
        )
        await state.clear()
        return

    all_tests = all_tests[:20]

    cost = ai_service.estimate_cost_usd(total_tokens_in, total_tokens_out)

    await progress_msg.edit_text(
        f"✅ <b>{len(all_tests)} ta test tayyor!</b>\n\n"
        f"💰 Generatsiya xarajati: ${cost:.4f}\n"
        f"🔍 Endi har savolni ko'rib, <b>tasdiqlang</b> yoki <b>tashlab yuboring</b>.\n\n"
        "Birinchi savolni ko'ramiz 👇"
    )

    # Promokodni DRAFT sifatida saqlaymiz
    promo = Promocode(
        code=data["code"],
        title=data["title"],
        required_channel=data.get("channel"),
        example_test_json=json.dumps(example, ensure_ascii=False),
        created_by_id=user.id,
        is_active=False,  # admin tasdiqlamaguncha
        pass_threshold_percent=80,
    )
    session.add(promo)
    await session.commit()
    await session.refresh(promo)

    await state.update_data(
        promocode_id=promo.id,
        ai_tests=all_tests,
        review_index=0,
        approved_count=0,
    )
    await state.set_state(PromocodeCreate.reviewing)
    await _show_review(message, state, session)


# ==================== Review FSM ====================

def _review_kb(idx: int, total: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Saqla", callback_data=f"rev:approve"),
            InlineKeyboardButton(text="❌ Tashla", callback_data=f"rev:skip"),
        ],
        [InlineKeyboardButton(text="🏁 Tugatish", callback_data=f"rev:finish")],
    ])


async def _show_review(message_or_callback, state: FSMContext, session):
    data = await state.get_data()
    tests = data["ai_tests"]
    idx = data["review_index"]
    total = len(tests)
    approved = data["approved_count"]

    if idx >= total:
        await _finalize_promocode(message_or_callback, state, session)
        return

    t = tests[idx]
    opts_text = "\n".join(f"{o['id']}) {o['text']}" for o in t["options"])
    correct_letter = t["correct"]

    text = (
        f"🔍 <b>Test {idx + 1}/{total}</b> (saqlangan: {approved})\n\n"
        f"<b>{t['question']}</b>\n\n"
        f"{opts_text}\n\n"
        f"✅ <b>To'g'ri: {correct_letter}</b>\n\n"
        f"💡 <i>Tushuntirish:</i>\n{t['explanation']}"
    )

    if isinstance(message_or_callback, CallbackQuery):
        target = message_or_callback.message
    else:
        target = message_or_callback

    try:
        await target.edit_text(text, reply_markup=_review_kb(idx, total))
    except Exception:
        await target.answer(text, reply_markup=_review_kb(idx, total))


@router.callback_query(F.data.startswith("rev:"), PromocodeCreate.reviewing)
async def review_action(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    action = callback.data.split(":")[1]
    data = await state.get_data()

    if action == "finish":
        await _finalize_promocode(callback, state, session)
        await callback.answer()
        return

    if action == "approve":
        idx = data["review_index"]
        tests = data["ai_tests"]
        t = tests[idx]

        promo_test = PromocodeTest(
            promocode_id=data["promocode_id"],
            question_text=t["question"],
            options=t["options"],
            correct_option_id=t["correct"],
            explanation=t["explanation"],
            difficulty=0.0,
            order=data["approved_count"],
            is_ai_generated=True,
            is_approved=True,
        )
        session.add(promo_test)
        await session.commit()

        await state.update_data(approved_count=data["approved_count"] + 1)
        await callback.answer("✅ Saqlandi")

    elif action == "skip":
        await callback.answer("❌ Tashlandi")

    data = await state.get_data()
    await state.update_data(review_index=data["review_index"] + 1)
    await _show_review(callback, state, session)


async def _finalize_promocode(message_or_callback, state: FSMContext, session):
    data = await state.get_data()
    promo_id = data["promocode_id"]
    approved = data["approved_count"]

    promo = (await session.execute(select(Promocode).where(Promocode.id == promo_id))).scalar_one()

    if approved < 5:
        # Yetarli emas — promocode'ni o'chiramiz
        await session.delete(promo)
        await session.commit()
        text = (
            f"⚠️ Faqat {approved} ta test tasdiqlandi (kamida 5 ta kerak).\n"
            f"Promokod <code>{promo.code}</code> bekor qilindi."
        )
    else:
        promo.is_active = True
        await session.commit()
        text = (
            f"🎉 <b>PROMOKOD YARATILDI!</b>\n\n"
            f"🎟 Kod: <code>{promo.code}</code>\n"
            f"📝 Sarlavha: {promo.title}\n"
            f"📚 Test soni: <b>{approved}</b>\n"
            f"🎯 O'tkazish chegarasi: <b>{promo.pass_threshold_percent}%</b>\n"
            f"📡 Kanal: {promo.required_channel or 'kerak emas'}\n\n"
            f"User'lar endi <code>{promo.code}</code> deb yozsa, testni boshlay oladi."
        )

    await state.clear()
    target = message_or_callback.message if isinstance(message_or_callback, CallbackQuery) else message_or_callback
    try:
        await target.edit_text(text)
    except Exception:
        await target.answer(text)


# ==================== Ro'yxat ====================

@router.callback_query(F.data == "admin:list_promocodes")
async def list_promocodes(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    promos = (await session.execute(
        select(Promocode).order_by(Promocode.created_at.desc()).limit(20)
    )).scalars().all()

    if not promos:
        text = "📋 Promokodlar ro'yxati bo'sh."
    else:
        text = "🎟 <b>Promokodlar:</b>\n\n"
        for p in promos:
            test_count = (await session.execute(
                select(func.count()).select_from(PromocodeTest).where(PromocodeTest.promocode_id == p.id)
            )).scalar() or 0
            status = "✅" if p.is_active else "⏸"
            text += (
                f"{status} <code>{p.code}</code> — {p.title[:40]}\n"
                f"   📚 {test_count} test • 👥 {p.total_attempts} urinish • ✅ {p.total_passed} o'tgan\n\n"
            )

    from bot.keyboards import admin_main_kb
    await callback.message.edit_text(text, reply_markup=admin_main_kb())
    await callback.answer()
