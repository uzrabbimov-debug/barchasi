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
from bot.services.oquv.subject import joriy_fan
from bot.services.oquv.test_engine import (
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
        from bot.handlers.umumiy.common import sertifikat_purchase_message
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

    await state.update_data(session_correct=0, session_total=0, session_combo=0, topic_id=0,
                            session_mavzular={}, session_xp=0, session_xato=0)
    await _send_question(message, state, session, user, topic_id=0)


@router.callback_query(F.data.startswith("topic:"))
async def select_topic(callback: CallbackQuery, state: FSMContext, session, user: User):
    topic_id = int(callback.data.split(":")[1])
    from bot.services.oquv import ms_qulf as _msq
    if await _msq.tekshir(callback, session, user, topic_id):
        return
    await state.update_data(session_correct=0, session_total=0, session_combo=0, topic_id=topic_id,
                            session_mavzular={}, session_xp=0, session_xato=0)

    if not await check_daily_limit(session, user):
        await callback.answer("Bugungi limit tugadi", show_alert=True)
        from bot.services.sotuv import kurs_guruh as _KG
        await _KG.limit_taklifi(callback.message, callback.from_user.id)
        return

    await callback.message.delete()
    await _send_question(callback.message, state, session, user, topic_id=topic_id)
    await callback.answer()


async def _send_question(message: Message, state: FSMContext, session, user: User, topic_id: int = 0):
    # Savollar FAQAT bazadan. Ilgari baza bo'sh bo'lsa model yangi test
    # yozib berardi — u tekshirilmagan bo'lardi va o'quvchi uni haqiqiy
    # savol deb ishlardi. Endi bunday savol umuman yaratilmaydi.
    test = await pick_test(session, user, topic_id=topic_id if topic_id else None)
    # Rasm talab qiladigan, lekin tasdiqlangan rasmi yo'q savol o'quvchiga chiqmaydi.
    from bot.services.kontent import savol_illyustratsiya
    for _ in range(5):
        if not test or not await savol_illyustratsiya.korinmaydi(session, test):
            break
        test = await pick_test(session, user, topic_id=topic_id if topic_id else None)
    else:
        test = None
    if not test:
        await message.answer(
            "😔 Bu mavzu bo'yicha savollar hali qo'shilmagan.\n"
            "Boshqa mavzuni tanlang — yoki bir ozdan keyin qayting.",
            reply_markup=main_menu(is_premium(user), tg_user_id=user.tg_user_id)
        )
        return

    data = await state.get_data()
    q_num = data.get("session_total", 0) + 1
    q_togri = data.get("session_correct", 0)

    topic_q = await session.execute(select(Topic).where(Topic.id == test.topic_id))
    topic = topic_q.scalar_one_or_none()
    topic_icon = topic.icon if topic else "📚"
    topic_name = topic.name_uz_lat if topic else "Test"

    # Savol holati ko'rinib tursin: nechanchi savol va nechtasi to'g'ri.
    holat = f"📍 {q_num}-savol" + (f" · ✅ {q_togri} ta to‘g‘ri" if q_num > 1 else "")
    caption = (f"{_h(topic_icon)} <b>{_h(topic_name)}</b>\n{holat}\n\n"
               f"Javobni tanlang 👇")

    # Illyustratsiya (xarita, foto) — savol kartasidan OLDIN, alohida xabar.
    # `image_path` (tayyor karta) bo'lsa yuborilmaydi: `savol_illyustratsiya`.
    await _illyustratsiyani_ochir(message, state)
    ill_id = await savol_illyustratsiya.yubor(message.bot, message.chat.id, session, test)

    # Savol + variantlarни TOZA rasm qilib yuboramiz (formula/matn buzilmaydi)
    png = await latex_render.render_test_card_png_async(
        test.question_text, test.options, rasm=getattr(test, "image_path", None))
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
        prefix = f"{_h(topic_icon)} <b>{_h(topic_name)}</b>\n{holat}\n\n❓ "
        suffix = "\n\n" + "\n".join(opt_lines) + "\n\nJavobni tanlang 👇"
        await latex_render.send_rich_text(
            message, test.question_text, prefix=prefix, suffix=suffix,
            reply_markup=answer_letters_kb(test.id, test.options), auto_png=False,
        )
    await state.update_data(
        current_test_id=test.id,
        question_sent_at=datetime.utcnow().isoformat(),
        illyustratsiya_msg_id=ill_id,
    )
    await state.set_state(TestFlow.awaiting_answer)


async def _illyustratsiyani_ochir(message: Message, state: FSMContext) -> None:
    """Oldingi savol illyustratsiyasi chatda qolib ketmasin."""
    ill_id = (await state.get_data()).get("illyustratsiya_msg_id")
    if not ill_id:
        return
    try:
        await message.bot.delete_message(message.chat.id, ill_id)
    except Exception:
        pass
    await state.update_data(illyustratsiya_msg_id=None)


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
        header = f"✅ <b>{o.maqta()}</b>  +{xp_gain} Zehan Coin" + ui.combo_line(combo)
    else:
        selected_text = latex_render.to_unicode_inline(
            next((v["text"] for v in test.options if v["id"] == selected), "?"))
        header = (
            f"❌ <b>{o.dalda_ber()}</b>  (+{xp_gain} Zehan Coin)\n"
            f"Sizning javob: <i>{_h(selected)}) {_h(selected_text)}</i>\n"
            f"To'g'ri javob: <b>{_h(test.correct_option_id)}) {_h(correct_text)}</b>"
        )

    session_total = data.get("session_total", 0) + 1
    session_correct = data.get("session_correct", 0) + (1 if is_correct else 0)
    # Natija ekrani uchun: mavzular kesimi, yig'ilgan Zehan Coin va
    # xatolar soni. Hammasi FSM xotirasida — bazaga hech narsa qo'shilmaydi.
    mavzular = dict(data.get("session_mavzular") or {})
    kalit = str(test.topic_id or 0)
    jt = list(mavzular.get(kalit) or [0, 0])
    jt[0] += 1
    jt[1] += 1 if is_correct else 0
    mavzular[kalit] = jt
    await state.update_data(
        session_total=session_total,
        session_correct=session_correct,
        session_combo=combo,
        session_mavzular=mavzular,
        session_xp=data.get("session_xp", 0) + (xp_gain or 0),
        session_xato=data.get("session_xato", 0) + (0 if is_correct else 1),
    )

    # Savol rasm bo'lgani uchun tahrirlab bo'lmaydi — o'chirib, tushuntirishни yangi xabar qilamiz
    try:
        await callback.message.delete()
    except Exception:
        pass
    await _illyustratsiyani_ochir(callback.message, state)

    suffix = (f"\n\n📍 {session_total}-savol · ✅ {session_correct} ta to‘g‘ri"
              f" · ⏱ {time_sec} soniya")
    if (test.explanation or "").strip():
        prefix = f"{header}\n\n💡 <b>Tushuntirish:</b>\n"
        await latex_render.send_rich_text(
            callback.message,
            test.explanation,
            prefix=prefix,
            suffix=suffix,
            reply_markup=after_answer_kb(in_session=True),
            auto_png=False,
        )
    else:
        # `send_rich_text` bo'sh matnda HECH NARSA yubormaydi — savol esa
        # o'chirilgan. Tarix savollarining ~95% ida tushuntirish yo'q
        # (14.09.2026): o'quvchi «Keyingi savol» tugmasisiz qolardi.
        await callback.message.answer(
            header + suffix, reply_markup=after_answer_kb(in_session=True))
    popup = (f"🔥 Combo x{combo}!" if (is_correct and combo >= 3) else "✅ To'g'ri!") if is_correct else "❌ Noto'g'ri"
    await callback.answer(popup, show_alert=False)


@router.callback_query(F.data == "test:next")
async def next_question(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await check_daily_limit(session, user):
        await callback.answer("Kunlik limit tugadi", show_alert=True)
        await _finish_session(callback.message, state, session, user)
        from bot.services.sotuv import kurs_guruh as _KG
        await _KG.limit_taklifi(callback.message, callback.from_user.id)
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
    await state.update_data(session_correct=0, session_total=0, session_combo=0,
                            session_mavzular={}, session_xp=0, session_xato=0)
    topic_id = (await state.get_data()).get("topic_id", 0)
    await callback.message.delete()
    await _send_question(callback.message, state, session, user, topic_id=topic_id)
    await callback.answer()


async def _finish_session(message: Message, state: FSMContext, session, user: User):
    """Sessiya yakuni: natija, Zehan Coin, qiyin mavzular va takrorlash yo'li.

    Tugmalar faqat MAVJUD callbacklarga ulanadi: `topic:<id>` (shu
    mavzuda yangi to'plam), `mist:open` (Xato daftari), `test:new`,
    `menu:home`. Yangi qoida yo'q — bu faqat ko'rinish.
    """
    from aiogram.exceptions import TelegramBadRequest
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    data = await state.get_data()
    total = data.get("session_total", 0)
    correct = data.get("session_correct", 0)
    accuracy = int(correct * 100 / total) if total else 0
    xp_sessiya = data.get("session_xp", 0)
    xatolar = data.get("session_xato", 0)

    from bot.services import ui
    feedback = "🎉 Ajoyib natija — shu ruhda davom eting!" if accuracy >= 80 else (
        "💪 Yaxshi ketyapsiz — ozgina mashq bilan yanada yaxshi bo‘ladi." if accuracy >= 60 else
        "📚 Bu mavzuni yana bir bor ko‘rib chiqamiz — xatolar o‘rganishning bir qismi."
    )

    # Qiyin kelgan mavzular: shu sessiyada kamida 2 marta uchragan va
    # 60% dan past ishlangani. Raqamlar FSM dagi sanoqdan — taxmin yo'q.
    zaif = []
    for kalit, (jami_m, togri_m) in (data.get("session_mavzular") or {}).items():
        if jami_m >= 2 and togri_m * 100 < 60 * jami_m and kalit != "0":
            zaif.append((togri_m / jami_m, int(kalit), togri_m, jami_m))
    zaif.sort()
    zaif = zaif[:3]
    nomlar = {}
    if zaif:
        qator = (await session.execute(
            select(Topic.id, Topic.name_uz_lat).where(
                Topic.id.in_([z[1] for z in zaif])))).all()
        nomlar = {i: n for i, n in qator}

    satrlar = [
        "🏁 <b>Sessiya yakunlandi</b>",
        "",
        f"📊 Natija: <b>{correct}/{total}</b> · <b>{accuracy}%</b>",
        f"{ui.percent_bar(accuracy)}",
    ]
    if xp_sessiya:
        satrlar.append(f"💎 Shu sessiyada: <b>+{xp_sessiya} Zehan Coin</b>")
    satrlar += [
        f"🔥 Ketma-ket: {ui.streak_flames(user.streak_days)}",
        "",
        ui.level_block(user.xp),
        "",
        feedback,
    ]
    if zaif:
        satrlar += ["", "📌 <b>Qiyin kelgan mavzular:</b>"]
        for _ulush, tid, t_m, j_m in zaif:
            satrlar.append(f"   • {_h(nomlar.get(tid, 'Mavzu'))} — {t_m}/{j_m}")

    if not is_premium(user):
        remaining = max(0, DAILY_FREE_LIMIT - user.daily_test_count)
        satrlar += ["", f"🎁 Bugun yana <b>{remaining} ta</b> bepul savol ishlay olasiz"]
    text = "\n".join(satrlar)

    qatorlar = []
    for _ulush, tid, _t, _j in zaif:
        qatorlar.append([InlineKeyboardButton(
            text=f"🔁 Takrorlash: {(nomlar.get(tid) or 'Mavzu')[:30]}",
            callback_data=f"topic:{tid}")])
    if xatolar:
        qatorlar.append([InlineKeyboardButton(
            text="📕 Xatolarni takrorlash (Xato daftari)", callback_data="mist:open")])
    qatorlar.append([InlineKeyboardButton(text="🔁 Yana test", callback_data="test:new")])
    qatorlar.append([InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")])
    kb = InlineKeyboardMarkup(inline_keyboard=qatorlar)

    await state.clear()
    # Natija tushuntirish xabari O'RNIGA yoziladi. U rasm (formula
    # kartasi) bo'lsa `edit_text` «there is no text in the message to
    # edit» bilan yiqilardi (jurnal: 5 marta) va o'quvchi natijani
    # ko'rmasdi. Endi tahrirlab bo'lmasa — yangi xabar yuboriladi.
    try:
        await message.edit_text(text, reply_markup=kb)
    except TelegramBadRequest:
        await message.answer(text, reply_markup=kb)
