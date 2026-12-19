"""📕 Xato daftari — noto'g'ri javob berilgan savollarni qayta ishlash.

Alohida jadval kerak emas: TestAttempt'dan foydalanamiz.
Savol "tuzatilgan" hisoblanadi, agar oxirgi urinish TO'G'RI bo'lsa.
"""
from html import escape as _h

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from sqlalchemy import select, func, desc

from bot.database import User, Test, Topic, TestAttempt
from bot.services import latex_render, ui
from bot.services.oquv.test_engine import record_attempt

router = Router()


async def _wrong_test_ids(session, user: User, limit: int = 30) -> list[int]:
    """Oxirgi urinishi NOTO'G'RI bo'lgan savollar (ya'ni hali tuzatilmagan).

    Faqat joriy fan bo'yicha: ilgari fizika tanlangan bo'lsa ham xato
    daftarida matematika savollari chiqib ketardi.
    """
    from bot.services.oquv.subject import fan_mavzu_idlari

    mavzular = await fan_mavzu_idlari(session, user)
    if not mavzular:
        return []

    rows = (await session.execute(
        select(TestAttempt.test_id, TestAttempt.is_correct, TestAttempt.attempted_at)
        .join(Test, Test.id == TestAttempt.test_id)
        # Xato daftari savolni A/B/C/D tugmalari bilan qayta beradi —
        # ochiq savol u yerda javobsiz qolardi.
        .where(TestAttempt.user_id == user.id,
               Test.answer_kind == "mcq",
               Test.topic_id.in_(mavzular))
        .order_by(desc(TestAttempt.attempted_at))
    )).all()
    last = {}
    for test_id, ok, _ in rows:
        if test_id not in last:
            last[test_id] = ok
    return [tid for tid, ok in last.items() if not ok][:limit]


def _kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "mist:open")
async def cb_mistakes(callback: CallbackQuery, session, user: User):
    """Test natijasidan: «Xatolarni takrorlash» (23.11.2026)."""
    await cmd_mistakes(callback.message, session, user)
    await callback.answer()


@router.message(Command("xatolar"))
@router.message(F.text == "📕 Xato daftari")
async def cmd_mistakes(message: Message, session, user: User):
    ids = await _wrong_test_ids(session, user)
    if not ids:
        await message.answer(
            "📕 <b>Xato daftari</b>\n\n"
            "🎉 Ajoyib — tuzatilmagan xato yo'q!\n\n"
            "Test ishlaganingizda xato qilsangiz, savol shu yerga tushadi va "
            "keyinroq qayta so'rayman — shunda mavzu mustahkam yodda qoladi.",
            reply_markup=_kb([[InlineKeyboardButton(text="🚀 O'rganish", callback_data="jrn:topics")]]),
        )
        return

    # Mavzular bo'yicha guruhlash
    tests = (await session.execute(select(Test).where(Test.id.in_(ids)))).scalars().all()
    by_topic = {}
    for t in tests:
        by_topic.setdefault(t.topic_id, 0)
        by_topic[t.topic_id] += 1
    topics = (await session.execute(
        select(Topic).where(Topic.id.in_(list(by_topic.keys())))
    )).scalars().all()
    tmap = {t.id: t for t in topics}

    lines = [f"📕 <b>Xato daftari</b>\n",
             f"Tuzatilmagan savol: <b>{len(ids)}</b> ta\n"]
    for tid, cnt in sorted(by_topic.items(), key=lambda x: -x[1])[:8]:
        tp = tmap.get(tid)
        if tp:
            lines.append(f"   • {_h(tp.name_uz_lat)} — <b>{cnt}</b> ta")
    lines.append("\nQayta ishlang — to'g'ri javob bersangiz, daftardan chiqadi 👇")

    await message.answer("\n".join(lines), reply_markup=_kb([
        [InlineKeyboardButton(text=f"🔁 Xatolarni ishlash ({min(len(ids), 10)} ta)",
                              callback_data="mist:start")],
    ]))


@router.callback_query(F.data == "mist:open")
async def cb_open(callback: CallbackQuery, session, user: User):
    await cmd_mistakes(callback.message, session, user)
    await callback.answer()


@router.callback_query(F.data == "mist:start")
async def cb_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    ids = await _wrong_test_ids(session, user, limit=10)
    if not ids:
        await callback.answer("Xato yo'q 🎉", show_alert=True)
        return
    await state.update_data(mist_queue=ids, mist_idx=0, mist_fixed=0)
    await _send_q(callback.message, state, session)
    await callback.answer()


async def _send_q(message: Message, state: FSMContext, session):
    data = await state.get_data()
    q, i = data.get("mist_queue", []), data.get("mist_idx", 0)
    if i >= len(q):
        fixed = data.get("mist_fixed", 0)
        await state.update_data(mist_queue=[], mist_idx=0)
        await message.answer(
            f"🏁 <b>Xato daftari tugadi</b>\n\n"
            f"✅ Tuzatildi: <b>{fixed}</b>/{len(q)}\n\n"
            + ("Zo'r! Xatolaringiz kamaydi. 🎯" if fixed else
               "Qiynaldingizmi? Mavzuni qayta ko'rib chiqing."),
            reply_markup=_kb([
                [InlineKeyboardButton(text="📕 Daftarni ko'rish", callback_data="mist:open")],
                [InlineKeyboardButton(text="🚀 O'rganish", callback_data="jrn:topics")],
            ]),
        )
        return

    test = (await session.execute(select(Test).where(Test.id == q[i]))).scalar_one_or_none()
    if not test:
        await state.update_data(mist_idx=i + 1)
        await _send_q(message, state, session)
        return

    topic = (await session.execute(select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()
    # Variant matni LaTeX bo'lishi mumkin («$16$»). Tozalanmasa
    # o'quvchi tugmada «A) $16$» degan dollar belgilarini ko'radi —
    # savol matni tozalangan, variantlar esa unutilgan edi.
    rows = [[InlineKeyboardButton(
        text=f"{o['id']}) "
             f"{ui.qisqart(latex_render.to_unicode_inline(o['text']), 58)}",
        callback_data=f"mans:{o['id']}")] for o in test.options]
    head = f"📕 <b>Xato daftari</b> · {i+1}/{len(q)}\n"
    if topic:
        head += f"{_h(topic.icon)} {_h(topic.name_uz_lat)}\n"
    # Tayyor savol rasmi bo'lsa — rasm (chizma va formulalar faqat
    # unda to'g'ri ko'rinadi). Javob ekrani `edit_text` ga urinadi va
    # rasmli xabarda yiqilib, yangi xabar yuboradi — bu kutilgan yo'l.
    rasm = latex_render.savol_rasmi(getattr(test, "image_path", None))
    if rasm:
        from aiogram.types import BufferedInputFile
        await message.answer_photo(BufferedInputFile(rasm, filename="savol.jpg"),
                                   caption=head, reply_markup=_kb(rows))
        return
    text = head + "\n" + _h(latex_render.to_unicode_inline(test.question_text))
    await message.answer(text, reply_markup=_kb(rows))


@router.callback_query(F.data.startswith("mans:"))
async def cb_answer(callback: CallbackQuery, state: FSMContext, session, user: User):
    data = await state.get_data()
    q, i = data.get("mist_queue", []), data.get("mist_idx", 0)
    if not q or i >= len(q):
        await callback.answer()
        return

    choice = callback.data.split(":")[1]
    test = (await session.execute(select(Test).where(Test.id == q[i]))).scalar_one_or_none()
    if not test:
        await callback.answer(); return

    ok, _xp = await record_attempt(session, user, test, choice, 0)
    if ok:
        await state.update_data(mist_fixed=data.get("mist_fixed", 0) + 1)

    mark = "✅ To'g'ri — daftardan chiqdi!" if ok else f"❌ Noto'g'ri. To'g'ri javob: <b>{test.correct_option_id}</b>"
    expl = _h(latex_render.to_unicode_inline(test.explanation or ""))
    body = f"{mark}\n\n{expl}" if expl else mark

    try:
        await callback.message.edit_text(body[:4000], reply_markup=_kb([
            [InlineKeyboardButton(text="➡️ Keyingisi", callback_data="mist:next")],
        ]))
    except Exception:
        await callback.message.answer(body[:4000], reply_markup=_kb([
            [InlineKeyboardButton(text="➡️ Keyingisi", callback_data="mist:next")],
        ]))
    await callback.answer()


@router.callback_query(F.data == "mist:next")
async def cb_next(callback: CallbackQuery, state: FSMContext, session, user: User):
    data = await state.get_data()
    await state.update_data(mist_idx=data.get("mist_idx", 0) + 1)
    await _send_q(callback.message, state, session)
    await callback.answer()
