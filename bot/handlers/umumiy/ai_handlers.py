from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy import select

from bot import matnlar
from bot.database import User, Topic, AiChat
from bot.states import AiTutor
from bot.services import ai as ai_service
from bot.services import latex_render
from bot.services.oquv.test_engine import is_premium
from bot.keyboards import main_menu

router = Router()


async def _qulf(callback: CallbackQuery, nima: str, session, user) -> None:
    """AI bo'limlari qulfi — bir xil quruq alert o'rniga fanga mos taklif.

    Ilgari besh joyda «🔒 Premium kerak» alerti chiqardi: nima
    berilishi ham, keyin nima qilish ham yozilmasdi.
    """
    from bot.services import ui
    from bot.services.oquv.subject import joriy_fan

    await callback.answer()
    await callback.message.answer(
        ui.premium_taklifi(nima, await joriy_fan(session, user)),
        reply_markup=ui.premium_tugmalari())



@router.callback_query(F.data == "ai:test")
async def ai_test_generate(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not is_premium(user):
        await _qulf(callback, "AI test generatori", session, user)
        return

    fan = getattr(user, "current_subject_id", None)
    sorov = select(Topic).order_by(Topic.order)
    if fan:
        sorov = sorov.where(Topic.subject_id == fan)
    topics = (await session.execute(sorov)).scalars().all()
    if not topics:
        await callback.answer(matnlar.topilmadi("Mavzular"), show_alert=True)
        return

    rows = []
    for t in topics[:10]:
        rows.append([InlineKeyboardButton(
            text=f"{t.icon} {t.name_uz_lat}",
            callback_data=f"ai_gen:{t.id}"
        )])

    await callback.message.edit_text(
        "🎯 <b>Eng tushadigan testlar</b>\n\nQaysi mavzudan savol olamiz?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("ai_gen:"))
async def ai_test_for_topic(callback: CallbackQuery, session, user: User):
    """Mavzu bo'yicha savol — BAZADAN.

    Ilgari bu tugma modeldan yangi savol so'rardi (ekranda esa «Bazadan
    eng mos test tanlanmoqda» deb turardi). Model yozgan savol hech kim
    tekshirmagan bo'lardi: shartida xato, javobi noto'g'ri bo'lishi
    mumkin — o'quvchi esa uni haqiqiy imtihon savoli deb ishlardi.

    Endi savol bazadan olinadi; bazada bo'lmasa — rostini aytamiz.
    """
    from bot.services.oquv.test_engine import pick_test
    from bot.keyboards import answer_letters_kb

    if not is_premium(user):
        await _qulf(callback, "Eng ko'p tushadigan testlar", session, user)
        return

    topic_id = int(callback.data.split(":")[1])
    topic = (await session.execute(
        select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        await callback.answer(matnlar.topilmadi("Mavzu"), show_alert=True)
        return

    await callback.answer()
    test = await pick_test(session, user, topic_id=topic_id)
    if not test:
        await callback.message.answer(
            f"😔 <b>{topic.name_uz_lat}</b> bo'yicha savollar hali "
            f"qo'shilmagan. Boshqa mavzuni tanlang.")
        return

    from html import escape as _h

    sarlavha = f"📚 <b>{_h(topic.name_uz_lat)}</b>\n\n❓ "
    png = await latex_render.render_test_card_png_async(test.question_text,
                                                        test.options)
    if png:
        from aiogram.types import BufferedInputFile

        await callback.message.answer_photo(
            BufferedInputFile(png, filename="savol.png"),
            caption=f"📚 <b>{_h(topic.name_uz_lat)}</b>",
            reply_markup=answer_letters_kb(test.id, test.options))
        return

    variantlar = "\n".join(
        f"<b>{_h(o['id'])})</b> "
        f"{_h(latex_render.to_unicode_inline(o['text']))}"
        for o in test.options)
    await latex_render.send_rich_text(
        callback.message, test.question_text, prefix=sarlavha,
        suffix="\n\n" + variantlar,
        reply_markup=answer_letters_kb(test.id, test.options),
        auto_png=False)


@router.callback_query(F.data.startswith("ai_ans:"))
async def ai_answer(callback: CallbackQuery, session, user: User):
    parts = callback.data.split(":")
    selected = parts[1]
    correct = parts[2]
    is_correct = (selected == correct)

    if is_correct:
        text = "✅ <b>To'g'ri javob!</b> 🧠"
    else:
        text = f"❌ <b>Noto'g'ri.</b> To'g'ri javob: <b>{correct}</b>"

    text += "\n\n💬 Bu mavzuni mutaxassis bilan muhokama qilmoqchimisiz? → 👨‍🏫 Tutor"

    await callback.message.edit_text(text)
    await callback.answer()


@router.callback_query(F.data == "ai:tutor")
async def start_tutor(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not is_premium(user):
        await _qulf(callback, "AI ustoz suhbati", session, user)
        return

    if not ai_service.is_available():
        await callback.answer("⚠️ Tutor hozir band", show_alert=True)
        return

    await state.set_state(AiTutor.chatting)
    await state.update_data(history=[])

    await callback.message.answer(
        "👨‍🏫 <b>Shaxsiy tutor faollashtirildi!</b>\n\n"
        "Endi siz matematika bo'yicha istalgan savol berishingiz mumkin.\n\n"
        "<b>Misol:</b>\n"
        "• Trigonometrik tenglamalarni qanday yechish?\n"
        "• Limit nima va qanday hisoblanadi?\n"
        "• Stereometriyada hajm formulalarini ayting\n\n"
        "Suhbatdan chiqish: /stop yoki /menu"
    )
    await callback.answer()


@router.message(AiTutor.chatting, F.text)
async def tutor_chat(message: Message, state: FSMContext, session, user: User):
    if message.text in ("/stop", "/menu"):
        await state.clear()
        await message.answer(
            "👨‍🏫 Suhbat tugadi. Yana suhbat boshlash uchun → 🎯 Maxsus testlar",
            reply_markup=main_menu(is_premium(user), tg_user_id=user.tg_user_id)
        )
        return

    if not is_premium(user):
        await state.clear()
        from bot.services import ui
        from bot.services.oquv.subject import joriy_fan
        await message.answer(
            ui.premium_taklifi("AI ustoz suhbati", await joriy_fan(session, user)),
            reply_markup=ui.premium_tugmalari())
        return

    data = await state.get_data()
    history = data.get("history", [])

    user_chat = AiChat(user_id=user.id, role="user", content=message.text)
    session.add(user_chat)

    placeholder = await message.answer("👨‍🏫 <i>O'ylayapman...</i>")

    result = await ai_service.chat_tutor(message.text, history=history)
    if not result:
        await placeholder.edit_text("❌ Javob olib bo'lmadi. Qaytadan urinib ko'ring.")
        return

    history.append({"role": "user", "content": message.text})
    history.append({"role": "assistant", "content": result["text"]})
    await state.update_data(history=history[-12:])

    cost = ai_service.estimate_cost_usd(result["tokens_in"], result["tokens_out"])
    ai_chat = AiChat(
        user_id=user.id,
        role="assistant",
        content=result["text"],
        tokens_in=result["tokens_in"],
        tokens_out=result["tokens_out"],
        cost_usd=cost,
    )
    session.add(ai_chat)
    await session.commit()

    await latex_render.send_ai_text(
        message,
        result["text"],
        prefix="👨‍🏫 ",
        suffix="\n\n<i>Savol bo'lsa, davom eting yoki /stop</i>",
        edit_placeholder=placeholder,
    )


@router.callback_query(F.data == "ai:explain")
async def ai_explain_menu(callback: CallbackQuery, session, user: User):
    if not is_premium(user):
        await _qulf(callback, "Mavzu tushuntirish", session, user)
        return

    fan = getattr(user, "current_subject_id", None)
    sorov = select(Topic).order_by(Topic.order)
    if fan:
        sorov = sorov.where(Topic.subject_id == fan)
    topics = (await session.execute(sorov)).scalars().all()

    rows = []
    for t in topics[:10]:
        rows.append([InlineKeyboardButton(
            text=f"{t.icon} {t.name_uz_lat}",
            callback_data=f"ai_explain:{t.id}"
        )])

    await callback.message.edit_text(
        "📝 <b>Mavzu tushuntirishi</b>\n\nQaysi mavzuni tushuntirib beray?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )
    await callback.answer()


@router.callback_query(F.data.startswith("ai_explain:"))
async def ai_explain_topic(callback: CallbackQuery, session, user: User):
    if not is_premium(user):
        await _qulf(callback, "Mavzu tushuntirish", session, user)
        return

    topic_id = int(callback.data.split(":")[1])
    topic_q = await session.execute(select(Topic).where(Topic.id == topic_id))
    topic = topic_q.scalar_one_or_none()
    if not topic:
        await callback.answer(matnlar.topilmadi("Mavzu"), show_alert=True)
        return

    await callback.answer("⏳")
    msg = await callback.message.edit_text(f"📝 <i>{topic.name_uz_lat} mavzusi tayyorlanmoqda...</i>")

    explanation = await ai_service.explain_topic(topic.name_uz_lat)
    if not explanation:
        await msg.edit_text("❌ Tushuntirish olib bo'lmadi. Qaytadan urinib ko'ring.")
        return

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🧪 Bu mavzu bo'yicha test", callback_data=f"topic:{topic.id}")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ])
    from html import escape as _h
    header = f"📝 <b>{_h(topic.icon)} {_h(topic.name_uz_lat)}</b>\n\n"
    await latex_render.send_ai_question(
        msg,
        explanation,
        prefix=header,
        reply_markup=kb,
    )
