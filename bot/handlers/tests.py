from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from bot import matnlar
from bot.database import User, Test
from sqlalchemy import select
from bot.keyboards import (
    test_options_kb, answer_letters_kb, after_answer_kb, topics_keyboard, main_menu, open_webapp_button
)
from bot.states import TestFlow
from bot.services.test_engine import (
    check_daily_limit, pick_test, record_attempt, is_premium, DAILY_FREE_LIMIT
)
from bot.services import latex_render
from bot.database import Topic

from html import escape as _h

router = Router()


@router.message(Command("test"))
@router.message(F.text == "🧪 Test ishlash")
async def cmd_test(message: Message, state: FSMContext, session, user: User):
    # Math Sertifikat fan'i — sotuv xabari (faqat promokod orqali ishlatish mumkin)
    from bot.database import Subject
    current_subject_id = getattr(user, "current_subject_id", 1) or 1
    subject = (await session.execute(
        select(Subject).where(Subject.id == current_subject_id)
    )).scalar_one_or_none()
    if subject and subject.code == "math_sert":
        from bot.handlers.common import sertifikat_purchase_message
        await sertifikat_purchase_message(message, user)
        return

    if not await check_daily_limit(session, user):
        await message.answer(
            matnlar.limit_tugadi(
                await joriy_fan(session, user),
                f"Bugun {DAILY_FREE_LIMIT} ta testni yakunladingiz — barakalla! 👏 "
                "Ertaga yangilari ochiladi."),
            reply_markup=main_menu(False)
        )
        return

    await state.update_data(session_correct=0, session_total=0, session_combo=0, topic_id=0)
    await _send_question(message, state, session, user, topic_id=0)


@router.callback_query(F.data.startswith("topic:"))
async def select_topic(callback: CallbackQuery, state: FSMContext, session, user: User):
    topic_id = int(callback.data.split(":")[1])
    await state.update_data(session_correct=0, session_total=0, session_combo=0, topic_id=topic_id)

    if not await check_daily_limit(session, user):
        await callback.answer("Bugungi limit tugadi", show_alert=True)
        return

    await callback.message.delete()
    await _send_question(callback.message, state, session, user, topic_id=topic_id)
    await callback.answer()


async def _send_question(message: Message, state: FSMContext, session, user: User, topic_id: int = 0):
    # Savollar FAQAT bazadan. Ilgari baza bo'sh bo'lsa model yangi test
    # yozib berardi — u tekshirilmagan bo'lardi va o'quvchi uni haqiqiy
    # savol deb ishlardi. Endi bunday savol umuman yaratilmaydi.
    test = await pick_test(session, user, topic_id=topic_id if topic_id else None)
    if not test:
        await message.answer(
            "😔 Bu mavzu bo'yicha savollar hali qo'shilmagan.\n"
            "Boshqa mavzuni tanlang — yoki bir ozdan keyin qayting.",
            reply_markup=main_menu(is_premium(user), tg_user_id=user.tg_user_id)
        )
        return

    data = await state.get_data()
    q_num = data.get("session_total", 0) + 1

    topic_q = await session.execute(select(Topic).where(Topic.id == test.topic_id))
    topic = topic_q.scalar_one_or_none()
    topic_icon = topic.icon if topic else "📚"
    topic_name = topic.name_uz_lat if topic else "Test"

    caption = f"{_h(topic_icon)} <b>{_h(topic_name)}</b> — savol {q_num}\n\n⏱ Javobni tanlang 👇"

    # Savol + variantlarни TOZA rasm qilib yuboramiz (formula/matn buzilmaydi)
    png = await latex_render.render_test_card_png_async(test.question_text, test.options)
    if png:
        from aiogram.types import BufferedInputFile
        file = BufferedInputFile(png, filename="savol.png")
        await message.answer_photo(
            photo=file,
            caption=caption,
            reply_markup=answer_letters_kb(test.id, test.options),
        )
    else:
        # Zaxira: matnли ko'rinish (rasm chiqmasa)
        opt_lines = [f"<b>{_h(o['id'])})</b> {_h(latex_render.to_unicode_inline(o['text']))}" for o in test.options]
        prefix = f"{_h(topic_icon)} <b>{_h(topic_name)}</b> — savol {q_num}\n\n❓ "
        suffix = "\n\n" + "\n".join(opt_lines) + "\n\n⏱ Javobni tanlang 👇"
        await latex_render.send_rich_text(
            message, test.question_text, prefix=prefix, suffix=suffix,
            reply_markup=answer_letters_kb(test.id, test.options), auto_png=False,
        )
    await state.update_data(
        current_test_id=test.id,
        question_sent_at=datetime.utcnow().isoformat(),
    )
    await state.set_state(TestFlow.awaiting_answer)


@router.callback_query(F.data.startswith("ans:"))
async def handle_answer(callback: CallbackQuery, state: FSMContext, session, user: User):
    parts = callback.data.split(":")
    test_id = int(parts[1])
    selected = parts[2]

    test_q = await session.execute(select(Test).where(Test.id == test_id))
    test = test_q.scalar_one_or_none()
    if not test:
        await callback.answer(matnlar.topilmadi("Test"), show_alert=True)
        return

    data = await state.get_data()
    sent_at_str = data.get("question_sent_at")
    time_sec = 0
    if sent_at_str:
        time_sec = int((datetime.utcnow() - datetime.fromisoformat(sent_at_str)).total_seconds())

    is_correct, xp_gain = await record_attempt(session, user, test, selected, time_sec)

    correct_text = latex_render.to_unicode_inline(
        next((o["text"] for o in test.options
              if o["id"] == test.correct_option_id), "?"))

    # Combo — ketma-ket to'g'ri javoblar (jonli his uchun)
    from bot.services import ui
    combo = data.get("session_combo", 0)
    combo = combo + 1 if is_correct else 0

    o = matnlar.ohang(await joriy_fan(session, user))
    if is_correct:
        header = f"✅ <b>{o.maqta()}</b>  +{xp_gain} ZehnCoin" + ui.combo_line(combo)
    else:
        selected_text = latex_render.to_unicode_inline(
            next((v["text"] for v in test.options if v["id"] == selected), "?"))
        header = (
            f"❌ <b>{o.dalda_ber()}</b>  (+{xp_gain} ZehnCoin)\n"
            f"Sizning javob: <i>{_h(selected)}) {_h(selected_text)}</i>\n"
            f"To'g'ri javob: <b>{_h(test.correct_option_id)}) {_h(correct_text)}</b>"
        )

    session_total = data.get("session_total", 0) + 1
    session_correct = data.get("session_correct", 0) + (1 if is_correct else 0)
    await state.update_data(
        session_total=session_total,
        session_correct=session_correct,
        session_combo=combo,
    )

    # Savol rasm bo'lgani uchun tahrirlab bo'lmaydi — o'chirib, tushuntirishни yangi xabar qilamiz
    try:
        await callback.message.delete()
    except Exception:
        pass

    prefix = f"{header}\n\n💡 <b>Tushuntirish:</b>\n"
    suffix = f"\n\n⏱ Sizning vaqt: {time_sec} sek"
    await latex_render.send_rich_text(
        callback.message,
        test.explanation or "",
        prefix=prefix,
        suffix=suffix,
        reply_markup=after_answer_kb(in_session=True),
        auto_png=False,
    )
    popup = (f"🔥 Combo x{combo}!" if (is_correct and combo >= 3) else "✅ To'g'ri!") if is_correct else "❌ Noto'g'ri"
    await callback.answer(popup, show_alert=False)


@router.callback_query(F.data == "test:next")
async def next_question(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await check_daily_limit(session, user):
        await callback.answer("Kunlik limit tugadi", show_alert=True)
        await _finish_session(callback.message, state, session, user)
        return

    data = await state.get_data()
    topic_id = data.get("topic_id", 0)
    await callback.message.delete()
    await _send_question(callback.message, state, session, user, topic_id=topic_id)
    await callback.answer()


@router.callback_query(F.data == "test:finish")
async def finish_session(callback: CallbackQuery, state: FSMContext, session, user: User):
    await _finish_session(callback.message, state, session, user)
    await callback.answer()


@router.callback_query(F.data == "test:new")
async def new_session(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.update_data(session_correct=0, session_total=0, session_combo=0)
    topic_id = (await state.get_data()).get("topic_id", 0)
    await callback.message.delete()
    await _send_question(callback.message, state, session, user, topic_id=topic_id)
    await callback.answer()


async def _finish_session(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    total = data.get("session_total", 0)
    correct = data.get("session_correct", 0)
    accuracy = int(correct * 100 / total) if total else 0

    from bot.services import ui
    feedback = "🎉 Ajoyib natija!" if accuracy >= 80 else (
        "💪 Yaxshi, lekin yaxshilash mumkin." if accuracy >= 60 else
        "📚 Bu mavzuni biroz takrorlash kerak."
    )

    text = (
        f"🏁 <b>Sessiya tugadi</b>\n\n"
        f"📊 Natija: <b>{correct}/{total}</b>\n"
        f"{ui.percent_bar(accuracy)}  {accuracy}%\n\n"
        f"🔥 Streak: {ui.streak_flames(user.streak_days)}\n"
        f"{ui.level_block(user.xp)}\n\n"
        f"{feedback}"
    )

    if not is_premium(user):
        remaining = max(0, DAILY_FREE_LIMIT - user.daily_test_count)
        text += f"\n\n🎁 Bugun qolgan: {remaining} ta bepul test"

    await state.clear()
    await message.edit_text(text, reply_markup=after_answer_kb(in_session=False))
