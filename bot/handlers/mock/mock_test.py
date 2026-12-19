"""DTM Mock Test — 10 ta savoldan iborat to'liq simulyatsiya, vaqt cheklovi va natija."""
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func

from bot.database import User, Test, TestAttempt, Topic
from bot.services.oquv.test_engine import is_premium, record_attempt
from bot.services import latex_render, ui
from bot.services.oquv.subject import fan_mavzu_idlari, tayyormi

from html import escape as _h

router = Router()


async def _qulf(callback: CallbackQuery, session, user) -> None:
    """DTM mock qulfi — quruq alert o'rniga fanga mos taklif."""
    from bot.services import ui
    from bot.services.oquv.subject import joriy_fan

    await callback.answer()
    await callback.message.answer(
        ui.premium_taklifi("DTM mock simulyatsiyasi", await joriy_fan(session, user)),
        reply_markup=ui.premium_tugmalari())



class MockTestState(StatesGroup):
    in_progress = State()


MOCK_TEST_SIZE = 10
MOCK_TIME_MINUTES = 20


@router.callback_query(F.data == "ai:mock")
async def start_mock_test_intro(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not is_premium(user):
        await _qulf(callback, session, user)
        return

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Mock Test'ni boshlash", callback_data="mock:start")],
        [InlineKeyboardButton(text="⬅️ Bekor qilish", callback_data="menu:home")],
    ])

    text = (
        "🎯 <b>DTM MOCK TEST</b>\n\n"
        "Bu real DTM imtihoni simulyatsiyasi.\n\n"
        f"📊 <b>Savollar soni:</b> {MOCK_TEST_SIZE}\n"
        f"⏱ <b>Vaqt:</b> {MOCK_TIME_MINUTES} daqiqa\n"
        "📈 <b>Qiyinlik:</b> turli darajalar\n"
        "💯 <b>Mavzular:</b> barcha mavzulardan\n\n"
        "✅ <b>Qoidalar:</b>\n"
        "• Har savolga 1 marta javob beriladi\n"
        "• Orqaga qaytib bo'lmaydi\n"
        "• Vaqt tugasa, test avtomatik yakunlanadi\n"
        "• Natija oxirida ko'rsatiladi\n\n"
        "Tayyormisiz?"
    )
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "mock:start")
async def start_mock_test(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not is_premium(user):
        await _qulf(callback, session, user)
        return

    # Fan tayyorligini tekshirish — kontenti yo'q fanda "yetarlicha test
    # yo'q" degan quruq xabar o'rniga tushunarli holat ko'rsatiladi.
    ok, matn, tugmalar = await tayyormi(session, user)
    if not ok:
        await callback.message.edit_text(matn, reply_markup=tugmalar)
        await callback.answer()
        return

    # 10 ta test JORIY FAN ichidan tasodifiy tanlanadi.
    #
    # Ilgari fan filtri YO'Q edi: so'rov butun `tests` jadvalidan olardi va
    # tarix yoki fizika tanlagan foydalanuvchiga matematika savollari
    # tushardi (bazadagi savollarning 97% i matematika). Boshqa handlerlar
    # fan bo'yicha cheklangan, mock test esa e'tibordan chetda qolgan.
    mavzu_idlari = await fan_mavzu_idlari(session, user)
    if not mavzu_idlari:
        await callback.answer("Bu fanda mavzular hali yo'q", show_alert=True)
        return

    q = (
        select(Test)
        # Mock varaqasi variantli savolga qurilgan.
        .where(Test.is_published == True, Test.answer_kind == "mcq",
               Test.topic_id.in_(mavzu_idlari))
        .order_by(func.random())
        .limit(MOCK_TEST_SIZE)
    )
    tests = (await session.execute(q)).scalars().all()

    if len(tests) < MOCK_TEST_SIZE:
        await callback.answer(
            f"Bu fanda yetarlicha test yo'q ({len(tests)} ta)", show_alert=True)
        return

    test_ids = [t.id for t in tests]
    await state.set_state(MockTestState.in_progress)
    await state.update_data(
        test_ids=test_ids,
        current_index=0,
        answers=[],
        started_at=datetime.utcnow().isoformat(),
    )

    await _send_mock_question(callback.message, state, session, user, edit=True)
    await callback.answer()


async def _send_mock_question(message, state: FSMContext, session, user: User, edit: bool = False):
    data = await state.get_data()
    idx = data["current_index"]
    test_ids = data["test_ids"]

    if idx >= len(test_ids):
        await _finish_mock_test(message, state, session, user)
        return

    started = datetime.fromisoformat(data["started_at"])
    elapsed = (datetime.utcnow() - started).total_seconds()
    remaining_sec = max(0, MOCK_TIME_MINUTES * 60 - int(elapsed))

    if remaining_sec <= 0:
        await _finish_mock_test(message, state, session, user, time_out=True)
        return

    test_q = await session.execute(select(Test).where(Test.id == test_ids[idx]))
    test = test_q.scalar_one_or_none()
    if not test:
        # next
        await state.update_data(current_index=idx + 1)
        await _send_mock_question(message, state, session, user, edit=edit)
        return

    topic_q = await session.execute(select(Topic).where(Topic.id == test.topic_id))
    topic = topic_q.scalar_one_or_none()

    mins = remaining_sec // 60
    secs = remaining_sec % 60

    progress_bar = "▓" * (idx + 1) + "░" * (MOCK_TEST_SIZE - idx - 1)

    topic_icon = topic.icon if topic else "📚"
    topic_name = topic.name_uz_lat if topic else "Test"
    prefix = (
        f"🎯 <b>DTM MOCK TEST</b>\n"
        f"{progress_bar}  {idx + 1}/{MOCK_TEST_SIZE}\n"
        f"⏱ Qolgan vaqt: <b>{mins:02d}:{secs:02d}</b>\n"
        f"📚 Mavzu: {_h(topic_icon)} {_h(topic_name)}\n\n❓ "
    )

    kb_rows = []
    for opt in test.options:
        kb_rows.append([InlineKeyboardButton(
            # LaTeX tozalanmasa tugmada «A) $16$» ko'rinadi.
            text=f"{opt['id']}) "
                 f"{ui.qisqart(latex_render.to_unicode_inline(opt['text']), 48)}",
            callback_data=f"mock_ans:{test.id}:{opt['id']}",
        )])
    kb_rows.append([InlineKeyboardButton(text="🏁 Yakunlash", callback_data="mock:finish")])
    kb = InlineKeyboardMarkup(inline_keyboard=kb_rows)

    # Tayyor savol rasmi bo'lsa — rasm yuboriladi. Rasmli xabarni matnga
    # tahrirlab bo'lmaydi, shuning uchun eski xabar o'chirilib yangisi
    # yuboriladi.
    rasm = latex_render.savol_rasmi(getattr(test, "image_path", None))
    if rasm:
        from aiogram.types import BufferedInputFile
        if edit:
            try:
                await message.delete()
            except Exception:
                pass
        yangi = await message.answer_photo(
            BufferedInputFile(rasm, filename="savol.jpg"),
            caption=prefix.rstrip().removesuffix("❓").rstrip(),
            reply_markup=kb)
        await state.update_data(message_id=yangi.message_id)
        return

    if edit:
        try:
            await latex_render.send_rich_text(
                message,
                test.question_text,
                prefix=prefix,
                reply_markup=kb,
                edit_placeholder=message,
            )
            await state.update_data(message_id=message.message_id)
        except Exception:
            await latex_render.send_rich_text(
                message, test.question_text, prefix=prefix, reply_markup=kb,
            )
            await state.update_data(message_id=message.message_id)
    else:
        await latex_render.send_rich_text(
            message, test.question_text, prefix=prefix, reply_markup=kb, auto_png=False,
        )
        await state.update_data(message_id=message.message_id)


@router.callback_query(F.data.startswith("mock_ans:"), MockTestState.in_progress)
async def mock_answer(callback: CallbackQuery, state: FSMContext, session, user: User):
    parts = callback.data.split(":")
    test_id = int(parts[1])
    selected = parts[2]

    data = await state.get_data()
    answers = data["answers"]
    answers.append({"test_id": test_id, "selected": selected})

    await state.update_data(answers=answers, current_index=data["current_index"] + 1)
    await callback.answer("✓ Javob qabul qilindi")
    await _send_mock_question(callback.message, state, session, user, edit=True)


@router.callback_query(F.data == "mock:finish", MockTestState.in_progress)
async def mock_finish_early(callback: CallbackQuery, state: FSMContext, session, user: User):
    await _finish_mock_test(callback.message, state, session, user)
    await callback.answer()


async def _finish_mock_test(message, state: FSMContext, session, user: User, time_out: bool = False):
    data = await state.get_data()
    answers = data.get("answers", [])
    started = datetime.fromisoformat(data["started_at"])
    elapsed = (datetime.utcnow() - started).total_seconds()

    correct = 0
    total_attempted = len(answers)
    by_topic = {}

    for ans in answers:
        test = (await session.execute(select(Test).where(Test.id == ans["test_id"]))).scalar_one_or_none()
        if not test:
            continue
        is_correct = (ans["selected"] == test.correct_option_id)
        if is_correct:
            correct += 1

        topic = (await session.execute(select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()
        if topic:
            tname = topic.name_uz_lat
            by_topic.setdefault(tname, {"total": 0, "correct": 0, "icon": topic.icon})
            by_topic[tname]["total"] += 1
            if is_correct:
                by_topic[tname]["correct"] += 1

        # save attempt — ZehnCoin/streak/leaderboard'ni shishirmaslik uchun award_xp=False
        await record_attempt(session, user, test, ans["selected"], 0, award_xp=False)

    score_percent = int(correct * 100 / MOCK_TEST_SIZE) if MOCK_TEST_SIZE else 0
    dtm_ball = int(score_percent * 1.89)  # approx DTM scaling (189 max)

    # Grade
    if score_percent >= 90:
        grade, emoji = "A'lo", "🏆"
    elif score_percent >= 75:
        grade, emoji = "Yaxshi", "🥇"
    elif score_percent >= 60:
        grade, emoji = "Qoniqarli", "🥈"
    elif score_percent >= 40:
        grade, emoji = "Yetarli", "🥉"
    else:
        grade, emoji = "Mashq qilish kerak", "📚"

    text = (
        f"{emoji} <b>MOCK TEST YAKUNLANDI</b>\n"
        f"{'⏰ Vaqt tugadi!' if time_out else ''}\n\n"
        f"📊 <b>NATIJA: {correct}/{MOCK_TEST_SIZE}</b>\n"
        f"📈 Foiz: <b>{score_percent}%</b>\n"
        f"🎯 DTM ball (taxminiy): <b>{dtm_ball}/189</b>\n"
        f"🏅 Baho: <b>{grade}</b>\n"
        f"⏱ Sarflangan vaqt: {int(elapsed//60)}:{int(elapsed%60):02d}\n\n"
    )

    if by_topic:
        text += "<b>Mavzular bo'yicha:</b>\n"
        for tname, t in sorted(by_topic.items(), key=lambda x: -x[1]["correct"]):
            acc = int(t["correct"] * 100 / t["total"])
            text += f"{t['icon']} {tname}: {t['correct']}/{t['total']} ({acc}%)\n"
        text += "\n"

    # Tavsiyalar
    if score_percent < 60:
        text += "💡 <b>Tavsiya:</b> 👨‍🏫 Tutor bilan zaif mavzularingizni ko'rib chiqing.\n"
    elif score_percent < 80:
        text += "💡 <b>Tavsiya:</b> Mavzularni takrorlang va yana mock test ishlang.\n"
    else:
        text += "🎉 <b>Ajoyib natija!</b> Real DTM imtihoniga tayyor bo'lyapsiz.\n"

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Yangi Mock Test", callback_data="mock:start")],
        [InlineKeyboardButton(text="👨‍🏫 Tutor bilan tahlil", callback_data="ai:tutor")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ])

    await state.clear()
    try:
        await message.edit_text(text, reply_markup=kb)
    except Exception:
        await message.answer(text, reply_markup=kb)
