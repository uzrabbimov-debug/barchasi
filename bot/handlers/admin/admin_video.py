"""Admin: mutaxassis videolarini mavzularga biriktirish.

  /videos → mavzu tanlash → "katta video" yoki "kichik (shablon) video" → videoni yuborish
Video to'g'ridan-to'g'ri botga yuboriladi (file_id saqlanadi) — kanal shart emas.
"""
from html import escape as _h

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy import select, func

from bot.database import User, Topic, Subject, Lesson
from bot.states import AdminVideoFlow

router = Router()


def _admin(user: User) -> bool:
    """Video joylash huquqi — `rollar` moduli hal qiladi.

    Video admin faqat o'ziga biriktirilgan fan bo'yicha ishlaydi; admin
    va bosh adminda cheklov yo'q.
    """
    from bot.services import rollar

    return rollar.video_yuklay_oladi(user)


async def _topics_kb(session, subject_id: int) -> InlineKeyboardMarkup:
    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == subject_id).order_by(Topic.order)
    )).scalars().all()
    rows = []
    for t in topics:
        # har mavzudagi biriktirilgan videolar soni
        cnt = (await session.execute(
            select(func.count()).select_from(Lesson).where(Lesson.topic_id == t.id)
        )).scalar() or 0
        badge = f" ({cnt}🎬)" if cnt else ""
        rows.append([InlineKeyboardButton(text=f"{t.icon} {t.name_uz_lat}{badge}",
                                          callback_data=f"avid:topic:{t.id}")])
    if not rows:
        rows.append([InlineKeyboardButton(text="Mavzu yo'q", callback_data="avid:noop")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "avid:start")
async def cb_videos_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Eski tugma — yangi oqimga (Bo'lim→Mavzu→Qism→Usul turi) yo'naltiramiz."""
    if not _admin(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    from bot.handlers.ekspert.expert_flow import _blocks_view
    text, kb = await _blocks_view(session)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.message(Command("videos"))
async def cmd_videos(message: Message, state: FSMContext, session, user: User):
    """Eski /videos — endi yangi usul-turi oqimini ochadi."""
    if not _admin(user):
        await message.answer("🔒 Faqat admin uchun.")
        return
    await state.clear()
    from bot.handlers.ekspert.expert_flow import _blocks_view
    text, kb = await _blocks_view(session)
    await message.answer(text, reply_markup=kb)


@router.message(Command("youtube"))
async def cmd_youtube(message: Message, user: User):
    """YouTube navbati holati — nima ketdi, nima kutyapti, nega.

    Navbat JIM ishlaydi (fon vazifa), ya'ni sozlanmagani yoki
    to'xtaganini hech kim sezmasligi mumkin edi. Shu buyruq uni
    ko'rinadigan qiladi.
    """
    if not _admin(user):
        await message.answer("🔒 Faqat admin uchun.")
        return

    from bot.services import video_navbat as navbat

    h = await navbat.holat()
    if not h["sozlangan"]:
        await message.answer(
            "🎬 <b>YouTube navbati</b>\n\n"
            "⚙️ Hali sozlanmagan — videolar faqat Telegram'da.\n"
            "<i>Kerak: YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, "
            "YOUTUBE_REFRESH_TOKEN.</i>")
        return

    satrlar = [
        "🎬 <b>YouTube navbati</b>", "",
        f"⏳ Navbatda: <b>{h['navbatda']}</b>",
        f"✅ Yuklangan: <b>{h['yuklandi']}</b>",
        f"📅 Bugun: <b>{h['bugun']}/{h['kunlik']}</b>",
    ]
    if h["katta"]:
        satrlar.append(
            f"📦 Katta (20 MB dan oshgan): <b>{h['katta']}</b>\n"
            "   <i>Telegram bunday faylni botga bermaydi — ular "
            "Telegram'da qoladi.</i>")
    if h["xato"]:
        satrlar.append(f"⚠️ Xato: <b>{h['xato']}</b>")
    if h["navbatda"] and h["bugun"] >= h["kunlik"]:
        satrlar.append("\n<i>Kunlik chegara tugadi — ertaga davom etadi.</i>")
    await message.answer("\n".join(satrlar))


# ─── ESKI "avid:" tugmalari (eski chatda qolgan) → YANGI usul-turi oqimiga ───

@router.callback_query(F.data.startswith("avid:topic:"))
async def cb_pick_topic_redirect(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Eski Katta/Kichik ekrani o'rniga — yangi qism-mavzular ko'rinishi."""
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    await state.clear()
    from bot.handlers.ekspert.expert_flow import cb_topic   # avid:topic:<id> → ef:mv:<id> bilan bir xil tuzilma
    await cb_topic(callback, session, user)


@router.callback_query(F.data.in_({"avid:back"}) | F.data.startswith("avid:main:") | F.data.startswith("avid:micro:"))
async def cb_old_upload_redirect(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Eski Katta/Kichik yuklash tugmalari → yangi Bo'limlar ro'yxati."""
    if not _admin(user):
        return
    await state.clear()
    from bot.handlers.ekspert.expert_flow import _blocks_view
    text, kb = await _blocks_view(session)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer("Yangilangan oqim 👇")


@router.callback_query(F.data.startswith("avid:clear:"))
async def cb_clear(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _admin(user):
        return
    topic_id = int(callback.data.split(":")[2])
    from sqlalchemy import delete
    await session.execute(delete(Lesson).where(Lesson.topic_id == topic_id))
    await session.commit()
    await callback.answer("🗑 Videolar o'chirildi", show_alert=True)
    # Video admin o'z fanidan boshqasini umuman ko'rmasin: ro'yxatda
    # bo'lmagan mavzuga video qo'yish imkoni ham bo'lmaydi.
    from bot.services import rollar

    subject_id = (rollar.fan_cheklovi(user)
                  or getattr(user, "current_subject_id", 1) or 1)
    await callback.message.edit_text(
        "🎬 Mavzuni tanlang:",
        reply_markup=await _topics_kb(session, subject_id))


async def _save_video(message: Message, state: FSMContext, session, kind: str):
    data = await state.get_data()
    topic_id = data.get("avid_topic_id")
    if not topic_id:
        await message.answer("Mavzu tanlanmagan. /videos dan qayta boshlang.")
        await state.clear()
        return

    video = message.video
    if not video:
        await message.answer("❌ Bu video emas. Iltimos, video xabar yuboring (yoki /cancel).")
        return

    topic = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    lesson = Lesson(
        topic_id=topic_id,
        title=(message.caption or (topic.name_uz_lat if topic else "Video")),
        kind=kind,
        tg_file_id=video.file_id,
        duration_seconds=video.duration,
        required_role="free",
        is_published=True,
    )
    session.add(lesson)
    await session.commit()

    label = "Katta mavzu" if kind == "main" else "Kichik (shablon)"
    await state.clear()
    await message.answer(
        f"✅ {label} video saqlandi!\n"
        f"Mavzu: <b>{_h(topic.name_uz_lat) if topic else topic_id}</b>\n\n"
        f"Yana video qo'shish: /videos"
    )


@router.message(AdminVideoFlow.awaiting_main_video, F.video)
async def recv_main_video(message: Message, state: FSMContext, session, user: User):
    await _save_video(message, state, session, "main")


@router.message(AdminVideoFlow.awaiting_micro_video, F.video)
async def recv_micro_video(message: Message, state: FSMContext, session, user: User):
    await _save_video(message, state, session, "micro")


@router.message(AdminVideoFlow.awaiting_main_video)
@router.message(AdminVideoFlow.awaiting_micro_video)
async def recv_not_video(message: Message, state: FSMContext, session, user: User):
    if message.text and message.text.startswith("/cancel"):
        await state.clear()
        await message.answer("❌ Bekor qilindi.")
        return
    await message.answer("❌ Iltimos, <b>video</b> yuboring (yoki /cancel).")
