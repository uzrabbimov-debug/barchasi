"""Karaoke speaking handler — bot matn yuboradi, user ovozli javob beradi."""
import logging
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func

from bot import matnlar
from bot.database import User, SpeakingPhrase, SpeakingAttempt
from bot.services import speaking
from bot.services.oquv.test_engine import is_premium

log = logging.getLogger(__name__)
router = Router()


class KaraokeFlow(StatesGroup):
    waiting_voice = State()


@router.callback_query(F.data == "karaoke:start")
@router.message(Command("speaking"))
async def karaoke_start(event, state: FSMContext, session, user: User):
    msg = event.message if isinstance(event, CallbackQuery) else event

    if not is_premium(user):
        text = (
            "🎤 <b>SPEAKING MASHQ</b>\n\n"
            "🔒 Bu funksiya Premium foydalanuvchilar uchun.\n\n"
            "Premium olish: /premium"
        )
        await msg.answer(text)
        if isinstance(event, CallbackQuery):
            await event.answer()
        return

    if not speaking.is_available():
        await msg.answer("⚠️ Hozir bu funksiya mavjud emas. Adminga murojaat qiling.")
        if isinstance(event, CallbackQuery):
            await event.answer()
        return

    # Random English phrase
    phrase = (await session.execute(
        select(SpeakingPhrase).where(
            SpeakingPhrase.is_active == True,
            SpeakingPhrase.language == "en",
        ).order_by(func.random()).limit(1)
    )).scalar_one_or_none()

    if not phrase:
        await msg.answer("📭 Hozircha mashq matnlari yo'q. Admin keyinroq qo'shadi.")
        if isinstance(event, CallbackQuery):
            await event.answer()
        return

    await state.set_state(KaraokeFlow.waiting_voice)
    await state.update_data(phrase_id=phrase.id, expected=phrase.text, language="en")

    text = (
        f"🎤 <b>KARAOKE SPEAKING — {phrase.level}</b>\n\n"
        f"📝 <b>Quyidagi matnni o'qib, ovozli xabar yuboring:</b>\n\n"
        f"<code>{phrase.text}</code>\n\n"
        f"🎙 Mikrofonni bosib, aniq va sekin ayting.\n"
        f"⏹ Bekor qilish: /stop"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Boshqa matn", callback_data="karaoke:start")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ])

    await msg.answer(text, reply_markup=kb)
    if isinstance(event, CallbackQuery):
        await event.answer()


@router.message(KaraokeFlow.waiting_voice, F.text == "/stop")
async def karaoke_stop(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🛑 Speaking mashqi to'xtatildi.")


@router.message(KaraokeFlow.waiting_voice, F.voice | F.audio | F.video_note)
async def karaoke_receive_voice(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    expected = data.get("expected", "")
    phrase_id = data.get("phrase_id")
    language = data.get("language", "en")

    if not expected:
        await state.clear()
        await message.answer("❌ Sessiya tugagan. /speaking orqali qaytadan boshlang.")
        return

    placeholder = await message.answer("⏳ <i>Ovozingiz tinglanyapti...</i>")

    # Ovozli xabarni yuklash
    voice = message.voice or message.audio or message.video_note
    file_info = await message.bot.get_file(voice.file_id)
    file_bytes_io = await message.bot.download_file(file_info.file_path)
    audio_bytes = file_bytes_io.read()

    # Transcribe (tanlangan tilda)
    result = await speaking.transcribe_audio(
        audio_bytes,
        filename=f"voice_{voice.file_id[:10]}.ogg",
        language=language,
    )

    if not result:
        await placeholder.edit_text(
            "❌ Ovozni tanib bo'lmadi.\n\n"
            "Iltimos, qaytadan urinib ko'ring (mikrofon yaqinroq, atrof tinch).\n\n"
            "/speaking orqali boshlash"
        )
        await state.clear()
        return

    transcribed = result["text"]
    cost = result["cost_usd"]
    duration = result["duration_seconds"]

    # Baholash
    eval_data = speaking.evaluate(expected, transcribed)

    # Saqlash
    attempt = SpeakingAttempt(
        user_id=user.id,
        phrase_id=phrase_id,
        transcribed_text=transcribed,
        score_percent=eval_data["score"],
        duration_seconds=duration,
        cost_usd=cost,
    )
    session.add(attempt)

    # Zehan Coin berish
    xp_gain = 0
    if eval_data["score"] >= 80:
        xp_gain = 25
    elif eval_data["score"] >= 60:
        xp_gain = 15
    elif eval_data["score"] >= 40:
        xp_gain = 8
    else:
        xp_gain = 3

    user.xp += xp_gain
    await session.commit()

    # Natija matni
    feedback_text = (
        f"{eval_data['grade']}\n\n"
        f"📊 <b>Ball:</b> <code>{eval_data['score']}/100</code>\n"
        f"📝 So'zlar: <b>{eval_data['matched_words']}/{eval_data['total_words']}</b>\n"
        f"💎 +{xp_gain} Zehan Coin\n\n"
        f"<b>📋 Kutilgan:</b>\n<code>{expected}</code>\n\n"
        f"<b>🎤 Sizning ovozingiz:</b>\n<i>{transcribed}</i>\n\n"
        f"💡 {eval_data['feedback']}"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔁 Qayta urinish", callback_data=f"karaoke:retry:{phrase_id}")],
        [InlineKeyboardButton(text="➡️ Keyingi matn", callback_data="karaoke:start")],
        [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
    ])

    await placeholder.edit_text(feedback_text, reply_markup=kb)
    await state.clear()


@router.callback_query(F.data.startswith("karaoke:retry:"))
async def karaoke_retry(callback: CallbackQuery, state: FSMContext, session, user: User):
    phrase_id = int(callback.data.split(":")[2])
    phrase = (await session.execute(
        select(SpeakingPhrase).where(SpeakingPhrase.id == phrase_id)
    )).scalar_one_or_none()

    if not phrase:
        await callback.answer(matnlar.eskirdi(), show_alert=True)
        return

    await state.set_state(KaraokeFlow.waiting_voice)
    await state.update_data(phrase_id=phrase.id, expected=phrase.text, language="en")

    text = (
        f"🎤 <b>QAYTA URINISH</b>\n\n"
        f"📝 <code>{phrase.text}</code>\n\n"
        f"🎙 Ovozli xabar yuboring."
    )
    await callback.message.answer(text)
    await callback.answer("Mikrofonni bosing")


@router.message(KaraokeFlow.waiting_voice, F.text)
async def karaoke_not_voice(message: Message):
    await message.answer(
        "⚠️ Ovozli xabar kerak (mikrofon tugmasini bosing).\n\n"
        "Bekor qilish: /stop"
    )
