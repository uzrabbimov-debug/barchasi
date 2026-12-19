"""Admin uchun qo'lda test qo'shish — bosqichma-bosqich form."""
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select

from bot.database import User, Subject, Topic, Test
from bot.handlers.admin.admin import admin_only
from bot.services.kontent.latex_render import clean_math_text

log = logging.getLogger(__name__)
router = Router()


class AddTest(StatesGroup):
    subject = State()
    topic = State()
    question = State()
    options = State()
    correct = State()
    explanation = State()
    difficulty = State()
    confirm = State()


# ==================== ENTRY ====================

@router.message(Command("add_test"))
@router.callback_query(F.data == "tb:add_manual")
async def add_test_start(event, state: FSMContext, session, user: User):
    if not admin_only(user):
        if isinstance(event, CallbackQuery):
            await event.answer("Faqat admin", show_alert=True)
        return

    msg = event.message if isinstance(event, CallbackQuery) else event
    subjects = (await session.execute(
        select(Subject).where(Subject.is_active == True).order_by(Subject.order)
    )).scalars().all()
    rows = [[InlineKeyboardButton(text=f"{s.icon} {s.name_uz_lat}", callback_data=f"at_subj:{s.id}")]
            for s in subjects]
    rows.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="at_cancel")])

    await msg.answer(
        "➕ <b>YANGI TEST QO'SHISH</b>\n\n"
        "<b>1/7 qadam:</b> Qaysi fan?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await state.set_state(AddTest.subject)
    if isinstance(event, CallbackQuery):
        await event.answer()


@router.callback_query(F.data == "at_cancel")
async def add_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Bekor qilindi.")
    await callback.answer()


@router.message(Command("cancel"))
async def cancel_cmd(message: Message, state: FSMContext):
    cur = await state.get_state()
    if cur and cur.startswith("AddTest:"):
        await state.clear()
        await message.answer("❌ Test qo'shish bekor qilindi.")


# ==================== SUBJECT → TOPIC ====================

@router.callback_query(F.data.startswith("at_subj:"), AddTest.subject)
async def at_pick_subject(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        return
    subj_id = int(callback.data.split(":")[1])
    subj = (await session.execute(select(Subject).where(Subject.id == subj_id))).scalar_one_or_none()
    if not subj:
        await callback.answer("⏳ Bu test yangilangan yoki olib tashlangan. Ro'yxatni qaytadan oching.", show_alert=True)
        return

    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == subj_id).order_by(Topic.order)
    )).scalars().all()
    if not topics:
        await callback.message.edit_text("⚠️ Bu fanda mavzular yo'q.")
        await state.clear()
        return

    await state.update_data(subject_id=subj_id, subject_name=subj.name_uz_lat)
    rows = [[InlineKeyboardButton(text=f"{t.icon} {t.name_uz_lat}", callback_data=f"at_topic:{t.id}")]
            for t in topics]
    rows.append([InlineKeyboardButton(text="❌ Bekor", callback_data="at_cancel")])

    await callback.message.edit_text(
        f"📚 Fan: <b>{subj.icon} {subj.name_uz_lat}</b>\n\n"
        f"<b>2/7 qadam:</b> Qaysi mavzu?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await state.set_state(AddTest.topic)
    await callback.answer()


@router.callback_query(F.data.startswith("at_topic:"), AddTest.topic)
async def at_pick_topic(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        return
    topic_id = int(callback.data.split(":")[1])
    topic = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        await callback.answer("⏳ Bu test yangilangan yoki olib tashlangan. Ro'yxatni qaytadan oching.", show_alert=True)
        return

    await state.update_data(topic_id=topic_id, topic_name=topic.name_uz_lat, topic_icon=topic.icon)
    await callback.message.edit_text(
        f"📚 Mavzu: <b>{topic.icon} {topic.name_uz_lat}</b>\n\n"
        f"<b>3/7 qadam:</b> Savol matnini yozing.\n\n"
        f"💡 <i>Formula yozish:</i>\n"
        f"  • Daraja: <code>x^2</code> yoki <code>$x^2$</code>\n"
        f"  • Indeks: <code>a_1</code> yoki <code>$a_1$</code>\n"
        f"  • Kasr: <code>$\\frac{{a}}{{b}}$</code>\n"
        f"  • Ildiz: <code>$\\sqrt{{x}}$</code>\n"
        f"  • Pi: <code>$\\pi$</code> yoki <code>π</code>\n\n"
        f"Bekor qilish: /cancel"
    )
    await state.set_state(AddTest.question)
    await callback.answer()


# ==================== QUESTION → OPTIONS ====================

@router.message(AddTest.question, F.text)
async def at_question(message: Message, state: FSMContext, user: User):
    if not admin_only(user):
        return
    if message.text.startswith("/"):
        return  # /cancel handled separately

    question = clean_math_text(message.text)
    if len(question) < 5:
        await message.answer("⚠️ Savol juda qisqa. Qaytadan yozing.")
        return
    if len(question) > 1000:
        await message.answer("⚠️ Savol juda uzun (1000+). Qisqartiring.")
        return

    await state.update_data(question=question)
    await message.answer(
        f"✅ Savol qabul qilindi.\n\n"
        f"<b>4/7 qadam:</b> 4 ta variantni quyidagi formatda yuboring:\n\n"
        f"<code>A) variant matni\n"
        f"B) variant matni\n"
        f"C) variant matni\n"
        f"D) variant matni</code>\n\n"
        f"Bekor qilish: /cancel"
    )
    await state.set_state(AddTest.options)


@router.message(AddTest.options, F.text)
async def at_options(message: Message, state: FSMContext, user: User):
    if not admin_only(user):
        return
    if message.text.startswith("/"):
        return

    import re
    options = {}
    for line in message.text.strip().split("\n"):
        m = re.match(r"^\s*([ABCD])[\)\.\:\-]\s*(.+)$", line, re.IGNORECASE)
        if m:
            letter = m.group(1).upper()
            options[letter] = clean_math_text(m.group(2))

    if set(options.keys()) != {"A", "B", "C", "D"}:
        await message.answer(
            "⚠️ To'rttala variantni yuboring (A, B, C, D).\n\n"
            "Misol:\n"
            "<code>A) x = 1\nB) x = 2\nC) x = 3\nD) x = 4</code>"
        )
        return

    options_list = [{"id": "A", "text": options["A"]},
                    {"id": "B", "text": options["B"]},
                    {"id": "C", "text": options["C"]},
                    {"id": "D", "text": options["D"]}]
    await state.update_data(options=options_list)

    rows = [[InlineKeyboardButton(text=f"✅ {opt['id']}) {opt['text'][:40]}",
                                  callback_data=f"at_corr:{opt['id']}")]
            for opt in options_list]
    rows.append([InlineKeyboardButton(text="❌ Bekor", callback_data="at_cancel")])

    await message.answer(
        "✅ Variantlar qabul qilindi.\n\n"
        "<b>5/7 qadam:</b> Qaysi variant TO'G'RI?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await state.set_state(AddTest.correct)


@router.callback_query(F.data.startswith("at_corr:"), AddTest.correct)
async def at_correct(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        return
    letter = callback.data.split(":")[1]
    await state.update_data(correct=letter)
    await callback.message.edit_text(
        f"✅ To'g'ri javob: <b>{letter}</b>\n\n"
        f"<b>6/7 qadam:</b> Tushuntirish yozing (yoki <code>skip</code>):"
    )
    await state.set_state(AddTest.explanation)
    await callback.answer()


@router.message(AddTest.explanation, F.text)
async def at_explanation(message: Message, state: FSMContext, user: User):
    if not admin_only(user):
        return
    if message.text.startswith("/"):
        return

    txt = message.text.strip()
    explanation = "" if txt.lower() == "skip" else clean_math_text(txt)
    await state.update_data(explanation=explanation)

    rows = [
        [InlineKeyboardButton(text="🟢 Oson (-1)", callback_data="at_diff:-1.0"),
         InlineKeyboardButton(text="⚪️ O'rta (0)", callback_data="at_diff:0.0")],
        [InlineKeyboardButton(text="🟡 Qiyin (+1)", callback_data="at_diff:1.0"),
         InlineKeyboardButton(text="🔴 Juda qiyin (+2)", callback_data="at_diff:2.0")],
    ]
    await message.answer(
        "<b>7/7 qadam:</b> Test qiyinligi qancha?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await state.set_state(AddTest.difficulty)


# ==================== DIFFICULTY → CONFIRM ====================

@router.callback_query(F.data.startswith("at_diff:"), AddTest.difficulty)
async def at_difficulty(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        return
    try:
        diff = float(callback.data.split(":")[1])
    except ValueError:
        diff = 0.0
    await state.update_data(difficulty=diff)

    data = await state.get_data()

    opts_preview = "\n".join(
        f"{'✅' if o['id'] == data['correct'] else '  '} <b>{o['id']})</b> {o['text']}"
        for o in data["options"]
    )

    text = (
        f"🔍 <b>OXIRGI TASDIQLASH</b>\n\n"
        f"📚 Fan: {data['subject_name']}\n"
        f"📂 Mavzu: {data.get('topic_icon', '📚')} {data['topic_name']}\n"
        f"📊 Qiyinlik: {diff:+.1f}\n\n"
        f"<b>❓ SAVOL:</b>\n{data['question']}\n\n"
        f"<b>📋 VARIANTLAR:</b>\n{opts_preview}\n\n"
        f"<b>💡 TUSHUNTIRISH:</b>\n{data['explanation'] or '—'}"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Saqlash", callback_data="at_save")],
        [InlineKeyboardButton(text="❌ Bekor", callback_data="at_cancel")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await state.set_state(AddTest.confirm)
    await callback.answer()


@router.callback_query(F.data == "at_save", AddTest.confirm)
async def at_save(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not admin_only(user):
        return
    data = await state.get_data()

    test = Test(
        topic_id=data["topic_id"],
        question_text=data["question"],
        options=data["options"],
        correct_option_id=data["correct"],
        explanation=data["explanation"] or "Tushuntirish keyinroq qo'shiladi.",
        difficulty=data["difficulty"],
        source="manual",
        is_published=True,
    )
    session.add(test)
    await session.commit()
    await session.refresh(test)

    await callback.message.edit_text(
        f"🎉 <b>TEST QO'SHILDI!</b>\n\n"
        f"🆔 ID: <code>#{test.id}</code>\n"
        f"📚 {data['topic_icon']} {data['topic_name']}\n"
        f"🎯 Endi user'lar bu testni ko'radi.\n\n"
        f"Yana qo'shish: /add_test\n"
        f"Ko'rish: /tests"
    )
    await state.clear()
    await callback.answer("✅ Saqlandi")
