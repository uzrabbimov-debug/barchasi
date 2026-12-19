"""User uchun: promokod kiritish + kanal a'zoligi tekshiruvi + 20 test + 80% lock."""
import re
import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

# Modul darajasida: ilgari u funksiya ICHIDA, birinchi
# ishlatilishidan KEYIN import qilinardi — Python esa bunday nomni
# butun funksiya bo'yicha mahalliy deb hisoblaydi va yuqoridagi
# qator `UnboundLocalError` beradi.
from bot.services import latex_render, ui
from sqlalchemy import select, func

from bot import matnlar
from bot.database import (
    User, Promocode, PromocodeTest, PromocodeAttempt, PromocodeAnswer,
    UserUnlockedStage, CertificateGrant,
)
from bot.services.sotuv.channel_check import is_user_in_channel

log = logging.getLogger(__name__)
router = Router()

PROMOCODE_RE = re.compile(r"^[A-Z][A-Z0-9_]{2,31}$")


class PromocodeFlow(StatesGroup):
    entering_code = State()
    in_test = State()


# ==================== Kirish nuqtasi ====================

@router.message(Command("code"))
async def cmd_code(message: Message, state: FSMContext, session, user: User):
    args = message.text.split(maxsplit=1)
    if len(args) > 1:
        code = args[1].strip().upper()
        await _handle_promocode(message, state, session, user, code)
    else:
        await state.set_state(PromocodeFlow.entering_code)
        await message.answer(
            "🎟 <b>Promokod kiritish</b>\n\n"
            "Maxfiy kanalda olgan promokodingizni yozing:"
        )


@router.message(F.text.regexp(PROMOCODE_RE), F.chat.type == "private")
async def maybe_promocode(message: Message, state: FSMContext, session, user: User):
    """Foydalanuvchi UPPERCASE matn yuborsa — promokod sifatida tekshiramiz.
    Faqat private chatda — kanal post'lariga javob bermaymiz."""
    cur_state = await state.get_state()
    if cur_state and cur_state != PromocodeFlow.entering_code.state:
        return

    code = message.text.strip().upper()
    await _handle_promocode(message, state, session, user, code)


@router.message(PromocodeFlow.entering_code, F.text)
async def receive_code(message: Message, state: FSMContext, session, user: User):
    code = message.text.strip().upper()
    if not PROMOCODE_RE.match(code):
        await message.answer("❌ Promokod faqat lotin harflari va raqamlardan iborat bo'lishi kerak.")
        return
    await state.clear()
    await _handle_promocode(message, state, session, user, code)


async def _handle_promocode(message: Message, state: FSMContext, session, user: User, code: str):
    """Promokodni tekshirish va test boshlash."""

    promo = (await session.execute(
        select(Promocode).where(Promocode.code == code, Promocode.is_active == True)
    )).scalar_one_or_none()

    if not promo:
        await message.answer(
            f"❌ <code>{code}</code> — bunday promokod topilmadi yoki aktiv emas.\n\n"
            "Promokod katta harflar bilan kiritilganini tekshiring."
        )
        return

    # 1-bosqich: Admin tomonidan ruxsat berilganmi tekshiramiz (Milliy Sertifikat to'g'ri to'lov)
    grant_q = select(CertificateGrant).where(
        CertificateGrant.user_id == user.id,
        CertificateGrant.is_revoked == False,
        (CertificateGrant.promocode_id == promo.id) | (CertificateGrant.all_promocodes == True),
    )
    grant = (await session.execute(grant_q)).scalar_one_or_none()

    has_admin_grant = grant is not None
    if has_admin_grant and grant.expires_at and grant.expires_at < datetime.utcnow():
        has_admin_grant = False

    # 2-bosqich: Agar admin grant yo'q va kanal talab qilinsa — kanal a'zoligini tekshiramiz
    if not has_admin_grant and promo.required_channel:
        is_member, err = await is_user_in_channel(message.bot, promo.required_channel, user.tg_user_id)

        if err == "channel_not_found":
            await message.answer("⚠️ Bu promokod uchun kanal sozlanishi noto'g'ri. Admin'ga ayting: @uzzehnadmin1")
            return
        if err == "bot_not_admin":
            await message.answer("⚠️ Bot kanalga ulanmagan. Admin'ga ayting: @uzzehnadmin1")
            return

        if not is_member:
            ch = promo.required_channel
            link = f"https://t.me/{ch.lstrip('@')}" if ch.startswith("@") else ""
            kb_rows = []
            if link:
                kb_rows.append([InlineKeyboardButton(text="📡 Kanalga obuna bo'lish", url=link)])
                kb_rows.append([InlineKeyboardButton(text="🔄 Tekshirish", callback_data=f"promo_recheck:{code}")])
            kb_rows.append([InlineKeyboardButton(text="💰 Admin bilan bog'lanish (sotib olish)", url="https://t.me/uzzehnadmin1")])
            kb = InlineKeyboardMarkup(inline_keyboard=kb_rows)
            await message.answer(
                f"🔒 <b>Bu testga 2 yo'l bilan kirish mumkin:</b>\n\n"
                f"<b>1) Maxfiy kanal a'zosi bo'lish</b> (bepul yo'l)\n"
                f"📡 Kanal: <b>{ch}</b>\n\n"
                f"<b>2) Adminga to'lov</b> (Milliy Sertifikat xizmati)\n"
                f"👨‍💼 UZZEHN admin (@uzzehnadmin1)\n"
                f"🆔 Sizning ID: <code>{user.tg_user_id}</code> (admin'ga ayting)\n",
                reply_markup=kb,
            )
            return

    # Avvalgi urinish bormi
    last_attempt = (await session.execute(
        select(PromocodeAttempt)
        .where(
            PromocodeAttempt.user_id == user.id,
            PromocodeAttempt.promocode_id == promo.id,
        )
        .order_by(PromocodeAttempt.started_at.desc())
        .limit(1)
    )).scalar_one_or_none()

    if last_attempt and not last_attempt.is_finished:
        # Tugatilmagan sessiya — davom etamiz
        await message.answer(f"🔄 <b>Davom ettiramiz!</b> Siz {last_attempt.current_index} ta savol ishladingiz.")
        await _send_next_question(message, state, session, last_attempt)
        return

    # Eslatma: o'tgan user ham qayta ishlay oladi (har safar yangi testlar bilan).
    # Keyingi bosqich ruxsati (UserUnlockedStage) baribir saqlangan.
    if last_attempt and last_attempt.passed:
        await message.answer(
            f"✅ Siz bu bosqichni allaqachon o'tgansiz ({last_attempt.score_percent}%). "
            f"Mashq uchun yangi savollar bilan qayta ishlashingiz mumkin 👇"
        )

    # Test manbasi + HAR URINISHDA tasodifiy subset (har safar har xil test bo'lishi uchun)
    import json as _json
    from sqlalchemy import func as _func
    session_size = promo.linked_test_count or 20
    selected_ids_json = None

    if promo.linked_topic_id or promo.linked_subject_id:
        # LINKED REJIM: asosiy test bazasidan tasodifiy N ta
        from bot.database import Test, Topic
        # Promo to'plami variantli savoldan yig'iladi.
        tq = select(Test.id).where(Test.is_published == True,
                                   Test.answer_kind == "mcq")
        if promo.linked_topic_id:
            tq = tq.where(Test.topic_id == promo.linked_topic_id)
        elif promo.linked_subject_id:
            subj_topic_ids = (await session.execute(
                select(Topic.id).where(Topic.subject_id == promo.linked_subject_id)
            )).scalars().all()
            if subj_topic_ids:
                tq = tq.where(Test.topic_id.in_(subj_topic_ids))
        ids = list((await session.execute(
            tq.order_by(_func.random()).limit(session_size)
        )).scalars().all())
        selected_ids_json = _json.dumps({"mode": "M", "ids": ids})
    else:
        # SHABLON REJIM: admin tasdiqlagan pool'dan har safar tasodifiy N ta
        ids = list((await session.execute(
            select(PromocodeTest.id)
            .where(PromocodeTest.promocode_id == promo.id, PromocodeTest.is_approved == True)
            .order_by(_func.random()).limit(session_size)
        )).scalars().all())
        selected_ids_json = _json.dumps({"mode": "P", "ids": ids})

    tests_count = len(ids)
    if tests_count == 0:
        await message.answer("⚠️ Bu promokod uchun hali test qo'shilmagan. Admin'ga ayting.")
        return

    attempt = PromocodeAttempt(
        user_id=user.id,
        promocode_id=promo.id,
        total_questions=tests_count,
        current_index=0,
        correct_count=0,
        selected_test_ids=selected_ids_json,
    )
    session.add(attempt)

    # Stats
    promo.total_attempts += 1
    await session.commit()
    await session.refresh(attempt)

    await message.answer(
        f"🎉 <b>Promokod faollashtirildi!</b>\n\n"
        f"📝 <b>{promo.title}</b>\n"
        f"🎟 Kod: <code>{promo.code}</code>\n"
        f"📚 Savollar: <b>{tests_count} ta</b>\n"
        f"🎯 O'tkazish: <b>{promo.pass_threshold_percent}%</b>\n\n"
        f"⚠️ Diqqat: 80%+ ololmasangiz, keyingi bosqichga o'tolmaysiz!\n\n"
        f"Boshlaymizmi?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🚀 Boshlash", callback_data=f"promo_start:{attempt.id}")],
            [InlineKeyboardButton(text="⏰ Keyinroq", callback_data="menu:home")],
        ])
    )


@router.callback_query(F.data.startswith("promo_recheck:"))
async def promo_recheck(callback: CallbackQuery, state: FSMContext, session, user: User):
    code = callback.data.split(":")[1]
    await callback.answer("Tekshirilmoqda...")
    await _handle_promocode(callback.message, state, session, user, code)


@router.callback_query(F.data.startswith("promo_start:"))
async def promo_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    attempt_id = int(callback.data.split(":")[1])
    attempt = (await session.execute(
        select(PromocodeAttempt).where(PromocodeAttempt.id == attempt_id)
    )).scalar_one_or_none()

    if not attempt or attempt.user_id != user.id:
        await callback.answer(matnlar.topilmadi("Sessiya"), show_alert=True)
        return

    await state.set_state(PromocodeFlow.in_test)
    await state.update_data(attempt_id=attempt.id)
    await callback.message.delete()
    await _send_next_question(callback.message, state, session, attempt)
    await callback.answer()


# ==================== Test sessiyasi ====================

async def _send_next_question(message: Message, state: FSMContext, session, attempt: PromocodeAttempt):
    promo = (await session.execute(
        select(Promocode).where(Promocode.id == attempt.promocode_id)
    )).scalar_one()

    import json as _json
    from bot.database import Test as MainTest

    raw = attempt.selected_test_ids
    parsed = _json.loads(raw) if raw else None
    # Yangi format: {"mode":"M"/"P","ids":[...]}. Eski format: oddiy list (=linked/MainTest).
    if isinstance(parsed, dict):
        mode, test_ids = parsed.get("mode", "M"), parsed.get("ids", [])
    elif isinstance(parsed, list):
        mode, test_ids = "M", parsed
    else:
        mode, test_ids = None, []

    if mode in ("M", "P"):
        total = len(test_ids)
        idx = attempt.current_index
        if idx >= total:
            await _finish_attempt(message, state, session, attempt)
            return
        if mode == "M":
            test = (await session.execute(
                select(MainTest).where(MainTest.id == test_ids[idx])
            )).scalar_one_or_none()
        else:
            test = (await session.execute(
                select(PromocodeTest).where(PromocodeTest.id == test_ids[idx])
            )).scalar_one_or_none()
        if not test:
            # Test o'chirib tashlangan — keyingiga o'tamiz
            attempt.current_index += 1
            await session.commit()
            await _send_next_question(message, state, session, attempt)
            return
        cb_prefix = f"promo_ans:{attempt.id}:{mode}:{test.id}"
    else:
        # ESKI attempt (selected_test_ids yo'q) — shablon qat'iy tartibda (orqaga moslik)
        tests = (await session.execute(
            select(PromocodeTest)
            .where(PromocodeTest.promocode_id == promo.id, PromocodeTest.is_approved == True)
            .order_by(PromocodeTest.order, PromocodeTest.id)
        )).scalars().all()
        total = len(tests)
        idx = attempt.current_index
        if idx >= total:
            await _finish_attempt(message, state, session, attempt)
            return
        test = tests[idx]
        cb_prefix = f"promo_ans:{attempt.id}:P:{test.id}"

    progress_dots = "🟢" * idx + "⚪️" * (total - idx)

    prefix = (
        f"🎟 <b>{promo.title}</b>\n"
        f"{progress_dots}\n"
        f"📍 Savol <b>{idx + 1}/{total}</b>\n\n❓ "
    )

    kb_rows = []
    for opt in test.options:
        kb_rows.append([InlineKeyboardButton(
            # LaTeX tozalanmasa tugmada «A) $16$» ko'rinadi.
            text=f"{opt['id']}) "
                 f"{ui.qisqart(latex_render.to_unicode_inline(opt['text']), 58)}",
            callback_data=f"{cb_prefix}:{opt['id']}",
        )])

    await latex_render.send_rich_text(
        message,
        test.question_text,
        prefix=prefix,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=kb_rows),
        auto_png=False,
    )
    await state.set_state(PromocodeFlow.in_test)


@router.callback_query(F.data.startswith("promo_ans:"))
async def promo_answer(callback: CallbackQuery, state: FSMContext, session, user: User):
    parts = callback.data.split(":")
    # Eski format: promo_ans:attempt_id:test_id:option
    # Yangi format: promo_ans:attempt_id:M/P:test_id:option
    attempt_id = int(parts[1])
    if len(parts) == 5:
        source = parts[2]  # "M" main or "P" promocode_tests
        test_id = int(parts[3])
        selected = parts[4]
    else:
        # Eski format
        source = "P"
        test_id = int(parts[2])
        selected = parts[3]

    attempt = (await session.execute(
        select(PromocodeAttempt).where(PromocodeAttempt.id == attempt_id)
    )).scalar_one_or_none()

    if not attempt or attempt.user_id != user.id or attempt.is_finished:
        await callback.answer("Sessiya yopilgan", show_alert=True)
        return

    if source == "M":
        from bot.database import Test as MainTest
        test = (await session.execute(
            select(MainTest).where(MainTest.id == test_id)
        )).scalar_one_or_none()
    else:
        test = (await session.execute(
            select(PromocodeTest).where(PromocodeTest.id == test_id)
        )).scalar_one_or_none()

    if not test:
        await callback.answer(matnlar.topilmadi("Test"), show_alert=True)
        return

    is_correct = (selected == test.correct_option_id)

    # Attempt yangilash
    attempt.current_index += 1
    if is_correct:
        attempt.correct_count += 1
    await session.commit()

    correct_letter = test.correct_option_id
    correct_text = latex_render.to_unicode_inline(
        next((o["text"] for o in test.options if o["id"] == correct_letter), "?"))
    if is_correct:
        prefix = "✅ <b>To'g'ri!</b>\n\n💡 "
    else:
        prefix = (
            f"❌ <b>Noto'g'ri.</b>\n"
            f"To'g'ri javob: <b>{correct_letter}) {correct_text}</b>\n\n💡 "
        )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➡️ Keyingi savol", callback_data=f"promo_next:{attempt.id}")]
    ])

    if (test.explanation or "").strip():
        await latex_render.send_rich_text(
            callback.message,
            test.explanation,
            prefix=prefix,
            reply_markup=kb,
            edit_placeholder=callback.message,
            auto_png=False,
        )
    else:
        # Tushuntirish yo'q: `send_rich_text` bo'sh matnda hech narsa yubormaydi —
        # «Keyingi savol» tugmasi yo'qolardi. Natija va tugma baribir chiqsin.
        # (14.09.2026 production hotfixi bilan bir xil.)
        matn = prefix.removesuffix("\n\n💡 ")
        try:
            await callback.message.edit_text(matn, reply_markup=kb)
        except Exception:
            await callback.message.answer(matn, reply_markup=kb)
    await callback.answer("✓" if is_correct else "✗")


@router.callback_query(F.data.startswith("promo_next:"))
async def promo_next(callback: CallbackQuery, state: FSMContext, session, user: User):
    attempt_id = int(callback.data.split(":")[1])
    attempt = (await session.execute(
        select(PromocodeAttempt).where(PromocodeAttempt.id == attempt_id)
    )).scalar_one_or_none()

    if not attempt or attempt.user_id != user.id:
        await callback.answer(matnlar.eskirdi(), show_alert=True)
        return

    await callback.message.delete()
    await _send_next_question(callback.message, state, session, attempt)
    await callback.answer()


async def _finish_attempt(message: Message, state: FSMContext, session, attempt: PromocodeAttempt):
    promo = (await session.execute(
        select(Promocode).where(Promocode.id == attempt.promocode_id)
    )).scalar_one()

    total = attempt.total_questions or 1
    score = int(attempt.correct_count * 100 / total)
    passed = score >= promo.pass_threshold_percent

    attempt.score_percent = score
    attempt.passed = passed
    attempt.is_finished = True
    attempt.finished_at = datetime.utcnow()

    if passed:
        # Unlock keyingi bosqich (va total_passed faqat BIRINCHI o'tishda sanaladi —
        # qayta mashq qilgan user statistikani shishirmasin)
        existing = (await session.execute(
            select(UserUnlockedStage).where(
                UserUnlockedStage.user_id == attempt.user_id,
                UserUnlockedStage.promocode_id == promo.id,
            )
        )).scalar_one_or_none()
        if not existing:
            promo.total_passed += 1
            session.add(UserUnlockedStage(user_id=attempt.user_id, promocode_id=promo.id))

    await session.commit()
    await state.clear()

    if passed:
        text = (
            f"🎉🎉🎉 <b>MUVAFFAQIYAT!</b>\n\n"
            f"📊 Natija: <b>{attempt.correct_count}/{total}</b> ({score}%)\n"
            f"🎯 Talab: {promo.pass_threshold_percent}%\n"
            f"✅ Status: <b>O'TGAN</b>\n\n"
            f"🔓 <b>Keyingi bosqichga ruxsat berildi!</b>\n\n"
            f"Adminga xabar qiling: @uzzehnadmin1\n"
            f"📞 +998 50 807 92 77"
        )
    else:
        need = promo.pass_threshold_percent
        text = (
            f"📚 <b>Natija</b>\n\n"
            f"📊 Sizning natija: <b>{attempt.correct_count}/{total}</b> ({score}%)\n"
            f"🎯 Kerakli minimum: <b>{need}%</b>\n"
            f"❌ Status: <b>O'TMAGAN</b>\n\n"
            f"⚠️ <b>Keyingi bosqichga o'tish uchun {need}%+ olishingiz kerak!</b>\n\n"
            f"💪 Mavzuni takrorlang va qaytadan urinib ko'ring.\n\n"
            f"🔁 Qayta urinish uchun: <code>{promo.code}</code>"
        )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Qayta urinish", callback_data=f"promo_retry:{promo.code}")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ])
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("promo_retry:"))
async def promo_retry(callback: CallbackQuery, state: FSMContext, session, user: User):
    code = callback.data.split(":")[1]
    await callback.answer()
    await callback.message.delete()
    await _handle_promocode(callback.message, state, session, user, code)
