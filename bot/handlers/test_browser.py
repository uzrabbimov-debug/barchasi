"""Admin: bazadagi testlarni ko'rish, qidirish, o'chirish."""
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func, or_

from bot.database import User, Subject, Topic, Test, TestAttempt
from bot.handlers.admin import admin_only

log = logging.getLogger(__name__)
router = Router()

PAGE_SIZE = 5  # har sahifada nechta test


class TestSearch(StatesGroup):
    awaiting_keyword = State()


# ==================== ENTRY ====================

@router.message(Command("tests"))
@router.callback_query(F.data == "tb:start")
async def browse_start(event, session, user: User):
    if not admin_only(user):
        if isinstance(event, CallbackQuery):
            await event.answer("Faqat admin", show_alert=True)
        return

    msg = event.message if isinstance(event, CallbackQuery) else event

    subjects = (await session.execute(
        select(Subject).where(Subject.is_active == True).order_by(Subject.order)
    )).scalars().all()

    rows = []
    for s in subjects:
        cnt = (await session.execute(
            select(func.count()).select_from(Test).join(Topic, Topic.id == Test.topic_id).where(
                Topic.subject_id == s.id, Test.is_published == True,
            )
        )).scalar() or 0
        rows.append([InlineKeyboardButton(
            text=f"{s.icon} {s.name_uz_lat} ({cnt})",
            callback_data=f"tb:subj:{s.id}",
        )])
    rows.append([InlineKeyboardButton(text="➕ Yangi test (qo'lda kiritish)", callback_data="tb:add_manual")])
    rows.append([InlineKeyboardButton(text="🔍 Qidirish (so'z bilan)", callback_data="tb:search")])
    rows.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="adv:menu")])

    text = (
        "📚 <b>BAZADAGI TESTLARNI KO'RISH</b>\n\n"
        "Fan tanlang yoki so'z bilan qidiring."
    )

    if isinstance(event, CallbackQuery):
        try:
            await msg.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        except Exception:
            await msg.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        await event.answer()
    else:
        await msg.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


# ==================== FAN ICHIDAGI MAVZULAR ====================

@router.callback_query(F.data.startswith("tb:subj:"))
async def browse_subject(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    subj_id = int(callback.data.split(":")[2])
    subj = (await session.execute(select(Subject).where(Subject.id == subj_id))).scalar_one_or_none()
    if not subj:
        await callback.answer("Topilmadi", show_alert=True)
        return

    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == subj_id).order_by(Topic.order)
    )).scalars().all()

    rows = []
    for t in topics:
        cnt = (await session.execute(
            select(func.count()).select_from(Test).where(
                Test.topic_id == t.id, Test.is_published == True,
            )
        )).scalar() or 0
        if cnt > 0:
            rows.append([InlineKeyboardButton(
                text=f"{t.icon} {t.name_uz_lat} ({cnt})",
                callback_data=f"tb:topic:{t.id}:0",  # 0 = sahifa
            )])

    if not rows:
        await callback.message.edit_text(
            f"📭 <b>{subj.icon} {subj.name_uz_lat}</b> bo'sh.\n\n"
            "Hech qanday test yo'q. PDF/CSV yoki AI orqali qo'shing.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="tb:start")]
            ]),
        )
        await callback.answer()
        return

    rows.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="tb:start")])

    await callback.message.edit_text(
        f"📚 <b>{subj.icon} {subj.name_uz_lat}</b>\n\nMavzu tanlang:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await callback.answer()


# ==================== MAVZUDAGI TESTLAR (PAGINATSIYA) ====================

@router.callback_query(F.data.startswith("tb:topic:"))
async def browse_topic(callback: CallbackQuery, session, user: User,
                       topic_id: int = None, page: int = None):
    """Mavzu savollari ro'yxati.

    `topic_id`/`page` berilsa `callback.data` o'qilmaydi.

    NEGA. O'chirish va yashirish handlerlari ro'yxatga qaytish uchun
    ilgari `callback.data` ni QAYTA YOZARDI. `CallbackQuery` esa
    pydantic'ning muzlatilgan modeli — yozib bo'lmaydi. Admin «Ha,
    o'chirilsin» bosganda test o'chardi, keyin handler
    `frozen_instance` bilan yiqilardi: ekranda na ro'yxat, na xato
    ko'rinardi (04.09.2026).
    """
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    if topic_id is None:
        parts = callback.data.split(":")
        topic_id = int(parts[2])
        page = int(parts[3]) if len(parts) > 3 else 0
    page = page or 0

    topic = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        await callback.answer("Mavzu topilmadi", show_alert=True)
        return

    total = (await session.execute(
        select(func.count()).select_from(Test).where(
            Test.topic_id == topic_id, Test.is_published == True,
        )
    )).scalar() or 0

    if total == 0:
        await callback.message.edit_text(
            f"📭 Bu mavzuda test yo'q.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"tb:subj:{topic.subject_id}")]
            ]),
        )
        await callback.answer()
        return

    pages = (total + PAGE_SIZE - 1) // PAGE_SIZE
    if page < 0:
        page = 0
    if page >= pages:
        page = pages - 1

    tests = list((await session.execute(
        select(Test).where(
            Test.topic_id == topic_id, Test.is_published == True
        ).order_by(Test.id.desc()).offset(page * PAGE_SIZE).limit(PAGE_SIZE)
    )).scalars().all())

    rows = []
    for t in tests:
        # Short preview
        q_preview = (t.question_text or "")[:60].replace("\n", " ")
        rows.append([InlineKeyboardButton(
            text=f"#{t.id}  {q_preview}",
            callback_data=f"tb:view:{t.id}:{topic_id}:{page}",
        )])

    # Paginatsiya
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"tb:topic:{topic_id}:{page-1}"))
    nav.append(InlineKeyboardButton(text=f"{page+1}/{pages}", callback_data="tb:noop"))
    if page < pages - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"tb:topic:{topic_id}:{page+1}"))
    rows.append(nav)
    rows.append([InlineKeyboardButton(text="⬅️ Mavzular", callback_data=f"tb:subj:{topic.subject_id}")])

    await callback.message.edit_text(
        f"📚 <b>{topic.icon} {topic.name_uz_lat}</b>\n"
        f"Jami: <b>{total}</b> ta test • Sahifa {page+1}/{pages}\n\n"
        "Test'ni ko'rish uchun bossing 👇",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )
    await callback.answer()


@router.callback_query(F.data == "tb:noop")
async def noop(callback: CallbackQuery):
    await callback.answer()


# ==================== BATAFSIL TEST KO'RINISHI ====================

@router.callback_query(F.data.startswith("tb:view:"))
async def view_test(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    parts = callback.data.split(":")
    test_id = int(parts[2])
    topic_id = int(parts[3]) if len(parts) > 3 else 0
    page = int(parts[4]) if len(parts) > 4 else 0

    test = (await session.execute(select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer("Test topilmadi", show_alert=True)
        return

    topic = (await session.execute(select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()
    topic_name = topic.name_uz_lat if topic else "?"
    topic_icon = topic.icon if topic else "📚"

    # Statistika
    attempts = (await session.execute(
        select(func.count()).select_from(TestAttempt).where(TestAttempt.test_id == test_id)
    )).scalar() or 0
    correct = (await session.execute(
        select(func.count()).select_from(TestAttempt).where(
            TestAttempt.test_id == test_id, TestAttempt.is_correct == True,
        )
    )).scalar() or 0
    accuracy = int(correct * 100 / attempts) if attempts else 0

    from html import escape as _h
    from bot.services.latex_render import has_complex_math, to_unicode_inline

    def clean(s):
        # $...$ va bare LaTeX → toza Unicode (admin ko'rinishi uchun)
        return to_unicode_inline(s or "")

    # Variantlar
    opts_text = ""
    for o in test.options:
        marker = "✅" if o["id"] == test.correct_option_id else "  "
        opt_clean = clean(o["text"])
        opts_text += f"{marker} <b>{o['id']})</b> {_h(opt_clean)}\n"

    q_clean = clean(test.question_text)
    e_clean = clean(test.explanation or "—")
    has_complex = has_complex_math(test.question_text or "")

    text = (
        f"🆔 <b>Test #{test.id}</b>\n"
        f"📚 {topic_icon} {_h(topic_name)}\n"
        f"📊 Qiyinlik: <b>{test.difficulty:+.1f}</b>\n"
        f"🔧 Manba: <code>{_h(test.source or '?')}</code>\n"
        f"📈 Statistika: {attempts} ta urinish, {accuracy}% aniqlik\n\n"
        f"<b>❓ SAVOL:</b>\n{_h(q_clean)}\n\n"
        f"<b>📋 VARIANTLAR:</b>\n{opts_text}\n"
        f"<b>💡 TUSHUNTIRISH:</b>\n{_h(e_clean)}"
    )

    # Murakkab math bo'lsa, "📷 Formula rasmi" tugmasini qo'shamiz
    rows = [
        [
            InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"tb:del_ask:{test.id}:{topic_id}:{page}"),
            InlineKeyboardButton(text="🚫 Yashirish", callback_data=f"tb:hide:{test.id}:{topic_id}:{page}"),
        ],
    ]
    if has_complex:
        rows.append([InlineKeyboardButton(text="📷 Formulani rasm sifatida", callback_data=f"tb:png:{test.id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Test ro'yxatiga", callback_data=f"tb:topic:{topic_id}:{page}")])

    # Telegram message limit (4096), so truncate if too long
    if len(text) > 4000:
        text = text[:3950] + "\n\n... (qisqartirilgan)"

    try:
        await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    except Exception:
        try:
            await callback.message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        except Exception as e:
            log.warning(f"view_test display error: {e}")
    await callback.answer()


@router.callback_query(F.data.startswith("tb:png:"))
async def render_test_png(callback: CallbackQuery, session, user: User):
    """Test'ni LaTeX → PNG sifatida ko'rsatish."""
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    test_id = int(callback.data.split(":")[2])
    test = (await session.execute(select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer("Test topilmadi", show_alert=True)
        return

    from bot.services.latex_render import text_to_latex, render_codecogs
    from aiogram.types import BufferedInputFile

    await callback.answer("⏳ Rasm tayyorlanmoqda...")

    # Savol + variantlar + tushuntirishni LaTeX'ga aylantirish
    parts = [text_to_latex(test.question_text or "")]
    for o in test.options:
        prefix = r"\;\checkmark\;" if o["id"] == test.correct_option_id else r"\;\;\;"
        parts.append(rf"\\ {prefix} \mathbf{{{o['id']}}})\; {text_to_latex(o.get('text', ''))}")

    latex_full = " ".join(parts)

    try:
        png = await render_codecogs(latex_full)
        if png:
            file = BufferedInputFile(png, filename=f"test_{test.id}.png")
            await callback.message.answer_photo(
                photo=file,
                caption=f"📷 <b>Test #{test.id}</b> — formula ko'rinishi",
            )
        else:
            await callback.message.answer(
                "❌ Rasm tayyorlanmadi. Formula juda murakkab yoki server javob bermayapti."
            )
    except Exception as e:
        log.warning(f"PNG render error: {e}")
        await callback.message.answer(f"❌ Xato: {e}")


# ==================== O'CHIRISH ====================

@router.callback_query(F.data.startswith("tb:del_ask:"))
async def delete_ask(callback: CallbackQuery, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    parts = callback.data.split(":")
    test_id = int(parts[2])
    topic_id = int(parts[3]) if len(parts) > 3 else 0
    page = int(parts[4]) if len(parts) > 4 else 0

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Ha, o'chirilsin", callback_data=f"tb:del_yes:{test_id}:{topic_id}:{page}"),
            InlineKeyboardButton(text="❌ Bekor", callback_data=f"tb:view:{test_id}:{topic_id}:{page}"),
        ]
    ])
    await callback.message.edit_text(
        f"⚠️ <b>Test #{test_id} o'chiriladimi?</b>\n\n"
        f"Bu amal qaytarib bo'lmaydi. Test bilan bog'liq urinishlar saqlanadi.",
        reply_markup=kb,
    )
    await callback.answer()


@router.callback_query(F.data.startswith("tb:del_yes:"))
async def delete_yes(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    parts = callback.data.split(":")
    test_id = int(parts[2])
    topic_id = int(parts[3]) if len(parts) > 3 else 0
    page = int(parts[4]) if len(parts) > 4 else 0

    test = (await session.execute(select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer("Topilmadi", show_alert=True)
        return

    # Soft delete — is_published=False (urinishlar qoladi)
    test.is_published = False
    await session.commit()

    await callback.answer(f"✅ Test #{test_id} o'chirildi", show_alert=True)

    # Test ro'yxatiga qaytamiz — `callback.data` ga tegilmaydi
    # (muzlatilgan model, yozib bo'lmaydi).
    await browse_topic(callback, session, user, topic_id, page)


@router.callback_query(F.data.startswith("tb:hide:"))
async def hide_test(callback: CallbackQuery, session, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    parts = callback.data.split(":")
    test_id = int(parts[2])
    topic_id = int(parts[3]) if len(parts) > 3 else 0
    page = int(parts[4]) if len(parts) > 4 else 0

    test = (await session.execute(select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer("Topilmadi", show_alert=True)
        return

    test.is_published = False
    await session.commit()
    await callback.answer("🚫 Yashirildi (qayta yoqish uchun DB)", show_alert=False)

    await browse_topic(callback, session, user, topic_id, page)


# ==================== QIDIRISH ====================

@router.callback_query(F.data == "tb:search")
async def search_start(callback: CallbackQuery, state: FSMContext, user: User):
    if not admin_only(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await state.set_state(TestSearch.awaiting_keyword)
    await callback.message.answer(
        "🔍 <b>TEST QIDIRISH</b>\n\n"
        "Savol matni yoki ID bo'yicha qidiring.\n\n"
        "Misol: <code>kvadrat</code>, <code>integral</code>, yoki <code>#42</code>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(Command("find_test"))
async def cmd_find(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        return
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await state.set_state(TestSearch.awaiting_keyword)
        await message.answer(
            "🔍 Qidirish so'zini yozing.\nMasalan: <code>algebra</code>\n\nBekor: /cancel"
        )
        return
    await _search_and_show(message, session, args[1])


@router.message(TestSearch.awaiting_keyword, F.text)
async def search_input(message: Message, state: FSMContext, session, user: User):
    if not admin_only(user):
        return
    keyword = message.text.strip()
    if keyword == "/cancel":
        await state.clear()
        await message.answer("Bekor qilindi.")
        return
    await state.clear()
    await _search_and_show(message, session, keyword)


async def _search_and_show(message: Message, session, keyword: str):
    keyword = keyword.strip()
    if not keyword:
        await message.answer("⚠️ So'z bo'sh.")
        return

    # ID bilan qidirish
    if keyword.startswith("#"):
        try:
            tid = int(keyword[1:])
            test = (await session.execute(select(Test).where(Test.id == tid))).scalar_one_or_none()
            if not test:
                await message.answer(f"❌ Test #{tid} topilmadi.")
                return
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📖 Ko'rish", callback_data=f"tb:view:{test.id}:{test.topic_id}:0")]
            ])
            await message.answer(f"✅ Topildi: Test #{test.id}", reply_markup=kb)
            return
        except ValueError:
            pass

    # Matn bo'yicha
    rows = list((await session.execute(
        select(Test).where(
            or_(
                Test.question_text.ilike(f"%{keyword}%"),
                Test.explanation.ilike(f"%{keyword}%"),
            ),
            Test.is_published == True,
        ).limit(20)
    )).scalars().all())

    if not rows:
        await message.answer(f"❌ '<code>{keyword}</code>' uchun hech narsa topilmadi.")
        return

    text = f"🔍 <b>Topildi: {len(rows)} ta</b> ('{keyword}')\n\n"
    kb_rows = []
    for t in rows[:15]:
        preview = (t.question_text or "")[:70].replace("\n", " ")
        text += f"• <code>#{t.id}</code> {preview}\n"
        kb_rows.append([InlineKeyboardButton(
            text=f"#{t.id} ko'rish",
            callback_data=f"tb:view:{t.id}:{t.topic_id}:0",
        )])
    if len(rows) > 15:
        text += f"\n<i>...va yana {len(rows)-15} ta. Ko'proq aniq so'z yozing.</i>"

    await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=kb_rows))
