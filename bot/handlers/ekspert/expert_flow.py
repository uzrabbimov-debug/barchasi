"""Mutaxassis: Bo'lim → Mavzu → Qism mavzu → Usul turi bo'yicha video yuklash.

Excel tuzilmasi aynan takrorlanadi:
    Bo'lim (section) → Mavzu (Topic) → Qism mavzu (Subtopic) → Usul turi (MethodType)

Video AYNAN usul turiga (misol turi) yuklanadi. Mutaxassis usul turini tanlab
"🎲 Misol ber" tugmasini bosganda kanonik shablon asosida AI yangi misol
generatsiya qiladi va rasm qilib yuboradi (tagida qiyinlik). Mutaxassis shu misolni
ishlab, videoni yuklaydi — bot undan qiyinlik darajasini so'raydi va saqlaydi.
"""
from html import escape as _h

import logging

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, BufferedInputFile,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy import select, func, delete

from bot.config import settings
from bot.database import (
    User, Topic, Subtopic, MethodType, Lesson, QuestionBank, get_setting, set_setting,
)
from bot.states import ExpertUploadFlow
from bot.services import rollar

router = Router()
log = logging.getLogger(__name__)

DIFF_LABELS = {1: "Juda oson", 2: "Oson", 3: "O'rta", 4: "Qiyin", 5: "Juda qiyin"}
EXAMPLE_CHANNEL_KEY = "example_channel_id"


def _kanalni_ozod(chat_id) -> None:
    """Yangi zaxira kanalini kontent himoyasidan chiqaradi.

    Bot ishga tushganda kanal bir marta ro'yxatga olinadi. Kanal
    ishlayotgan botda almashtirilsa, qayta ishga tushirishni kutmasdan
    darrov qo'shiladi — aks holda mutaxassis yangi kanaldan videoni
    yuklab ololmaydi.
    """
    try:
        from bot.protect import kanalni_ozod_qil

        kanalni_ozod_qil(chat_id)
    except Exception:
        log.exception("Kanalni himoyadan ozod qilib bo'lmadi: %s", chat_id)


def _can(user: User) -> bool:
    from bot.services import rollar

    return rollar.video_yuklay_oladi(user)


def _is_admin(user: User) -> bool:
    # `tg_id` degan maydon yo'q — modelda `tg_user_id`. Ilgari admin
    # bo'lmagan har bir odam `/kanal` yozganda AttributeError olardi.
    from bot.services import rollar

    return rollar.admin_mi(user)


# ─────────────────── KOMPOZIT MISOL ID (1-2-1-3-4) ───────────────────

async def _example_code(session, mt: MethodType, misol_no: int) -> str:
    """Bo'lim-Mavzu-Qism-Usul-misol → "1-2-1-3-4".

    B = bo'lim raqami (section_no)
    M = mavzuning bo'lim ichidagi tartibi
    Q = qism mavzuning mavzu ichidagi tartibi
    U = usul turining qism ichidagi tartibi (MethodType.order)
    misol = shu usul turi uchun nechanchi misol (1-dan)
    """
    B = mt.section_no or 0
    # M — mavzu bo'lim ichida nechanchi.
    #
    # FAN BO'YICHA SUZISH SHART. `section_no` fanlar bo'ylab
    # TAKRORLANADI: 26 ta bo'lim raqamidan 12 tasi matematikada ham,
    # fizikada ham ishlatiladi. Fanni suzmasdan olinganda bo'lim
    # ro'yxati ikki fanning mavzularidan `order` bo'yicha aralashib
    # tuziladi —
    #     sec=1 -> [62 (mat), 679 (fiz), 63 (mat), 680 (fiz), ...]
    # va `M` fan ichidagi haqiqiy tartibni ko'rsatmaydi: fizikaning
    # 1-mavzusi `M=2` bo'ladi.
    #
    # ASOSIY ZARAR — BEQARORLIK. Kod dars sarlavhasiga yoziladi
    # (`title = f"{code} — {mt.name}"`). Suzgichsiz ro'yxatda
    # FIZIKAGA yangi mavzu qo'shilsa, MATEMATIKA misollarining
    # keyingi kodlari siljiydi va allaqachon saqlangan sarlavhalar
    # yangi yasalganlariga mos kelmay qoladi.
    #
    # Suzgichdan keyin ikki fanning mavzusi bir xil kod olishi
    # mumkin (formatda fan komponenti yo'q). Bu KO'RINISHGA oid va
    # zararsiz: kod kalit emas (darsning shaxsiyligi `topic_id` va
    # `method_type_id` da), va o'quvchi bir vaqtda bitta fanni
    # ko'radi. Beqarorlik esa zararsiz emas — shuning uchun tanlov
    # barqarorlik foydasiga.
    #
    # `expert_panel._blocks_view` shu to'qnashuvni bilib fanni
    # suzadi; bu yer suzmay qolgan edi.
    fan = (await session.execute(
        select(Topic.subject_id).where(Topic.id == mt.topic_id)
    )).scalar_one_or_none()
    sorov = select(Topic).where(Topic.section_no == B)
    if fan is not None:
        sorov = sorov.where(Topic.subject_id == fan)
    sec_topics = [t.id for t in (await session.execute(
        sorov.order_by(Topic.order))).scalars().all()]
    M = (sec_topics.index(mt.topic_id) + 1) if mt.topic_id in sec_topics else 0
    # Q — qism mavzu mavzu ichida nechanchi
    topic_subs = [s.id for s in (await session.execute(
        select(Subtopic).where(Subtopic.topic_id == mt.topic_id).order_by(Subtopic.order))).scalars().all()]
    Q = (topic_subs.index(mt.subtopic_id) + 1) if mt.subtopic_id in topic_subs else 0
    U = mt.order or 0
    return f"{B}-{M}-{Q}-{U}-{misol_no}"


async def _next_misol_no(session, mt_id: int) -> int:
    n = (await session.execute(
        select(func.count()).select_from(Lesson).where(Lesson.method_type_id == mt_id)
    )).scalar() or 0
    return n + 1


# ─────────────────────────── COVERAGE (video holati) ───────────────────────────

async def _covered_ids(session) -> set:
    """Video biriktirilgan method_type_id'lar to'plami.

    `is_published` sharti majburiy: video ro'yxatdan olinganda yoki
    arxivlanganda qator bazada qoladi. Shartsiz sanaganda mutaxassis
    ekranida 🟩 belgisi turaverardi, o'quvchida esa video yo'q edi.
    """
    rows = (await session.execute(
        select(Lesson.method_type_id).where(
            Lesson.method_type_id.isnot(None),
            Lesson.is_published.is_(True))
    )).all()
    return {r[0] for r in rows}


def _bar(done: int, total: int) -> str:
    pct = int(done * 100 / total) if total else 0
    fill = int(pct / 10)
    return f"{'▰'*fill}{'▱'*(10-fill)} {pct}%"


# ─────────────────────────── 1) BLOKLAR ───────────────────────────

async def _blocks_view(session):
    mts = (await session.execute(select(MethodType))).scalars().all()
    covered = await _covered_ids(session)
    blocks = {}
    names = {}
    # bo'lim nomlari topic'dan
    topics = {t.id: (t.section_no, t.section) for t in (await session.execute(select(Topic))).scalars().all()}
    for m in mts:
        no = m.section_no
        d = blocks.setdefault(no, [0, 0])
        d[1] += 1
        if m.id in covered:
            d[0] += 1
        if no not in names:
            names[no] = topics.get(m.topic_id, (no, "—"))[1] or "—"

    tot_done = sum(v[0] for v in blocks.values())
    tot_all = sum(v[1] for v in blocks.values())

    lines = [
        "🎬 <b>VIDEO YUKLASH — usul turlari</b>",
        "━━━━━━━━━━━━━━━━━━",
        f"Jami: <b>{tot_done}/{tot_all}</b> usul turida video bor",
        _bar(tot_done, tot_all),
        "\nBo'limni tanlang 👇",
    ]
    rows = []
    for no in sorted(blocks):
        d, t = blocks[no]
        mark = "✅" if d == t else ("🟡" if d else "⚪️")
        rows.append([InlineKeyboardButton(
            text=f"{mark} {no}. {names[no][:24]} — {d}/{t}",
            callback_data=f"ef:blk:{no}")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows)


@router.message(F.text == "🎬 Video joylash")
async def open_upload(message: Message, session, user: User):
    if not _can(user):
        return
    text, kb = await _blocks_view(session)
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "ef:blocks")
async def cb_blocks(callback: CallbackQuery, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    text, kb = await _blocks_view(session)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


# ─────────────────────────── 2) MAVZULAR ───────────────────────────

@router.callback_query(F.data.startswith("ef:blk:"))
async def cb_block(callback: CallbackQuery, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    no = int(callback.data.split(":")[2])
    # Bo'lim raqami fanlar bo'ylab takrorlanadi — fanni ham suzamiz.
    fan = rollar.faol_fan(user)
    sorov = select(Topic).where(Topic.section_no == no).order_by(Topic.order)
    if fan:
        sorov = sorov.where(Topic.subject_id == fan)
    topics = (await session.execute(sorov)).scalars().all()
    covered = await _covered_ids(session)

    # har mavzu bo'yicha usul turlari soni va yopilgani
    counts = {}
    for tid in [t.id for t in topics]:
        mts = (await session.execute(
            select(MethodType.id).where(MethodType.topic_id == tid)
        )).all()
        ids = [r[0] for r in mts]
        counts[tid] = (sum(1 for i in ids if i in covered), len(ids))

    sec = topics[0].section if topics else f"{no}-bo'lim"
    lines = [f"📦 <b>{no}. {_h(sec)}</b>", "Mavzuni tanlang 👇\n"]
    rows = []
    for t in topics:
        d, tot = counts[t.id]
        mark = "✅" if d == tot and tot else ("🟡" if d else "⚪️")
        lines.append(f"{mark} {_h(t.name_uz_lat)} — {d}/{tot}")
        rows.append([InlineKeyboardButton(
            text=f"{mark} {t.name_uz_lat[:30]} ({d}/{tot})",
            callback_data=f"ef:mv:{t.id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Bo'limlar", callback_data="ef:blocks")])
    text = "\n".join(lines)
    try:
        await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    except Exception:
        await callback.message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await callback.answer()


# ─────────────────────────── 3) QISM MAVZULAR ───────────────────────────

@router.callback_query(F.data.startswith("ef:mv:"))
async def cb_topic(callback: CallbackQuery, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    tid = int(callback.data.split(":")[2])
    topic = (await session.execute(select(Topic).where(Topic.id == tid))).scalar_one_or_none()
    if not topic:
        await callback.answer("Mavzu topilmadi", show_alert=True); return
    subs = (await session.execute(
        select(Subtopic).where(Subtopic.topic_id == tid).order_by(Subtopic.order)
    )).scalars().all()
    covered = await _covered_ids(session)

    counts = {}
    for sub in subs:
        ids = [r[0] for r in (await session.execute(
            select(MethodType.id).where(MethodType.subtopic_id == sub.id))).all()]
        counts[sub.id] = (sum(1 for i in ids if i in covered), len(ids))

    # Qaysi qismda video bor — mutaxassis ro'yxatdan darrov ko'rsin.
    # Video aynan shu darajaga yuklanadi, shuning uchun belgi ham shu yerda.
    videoli = await _videoli_qismlar(session, [s.id for s in subs])

    lines = [f"📘 <b>{_h(topic.name_uz_lat)}</b>",
             f"🎬 Videoli qism: <b>{len(videoli)}/{len(subs)}</b>",
             "Qism mavzuni tanlang 👇\n"]
    rows = []
    for sub in subs:
        d, tot = counts[sub.id]
        mark = "✅" if d == tot and tot else ("🟡" if d else "⚪️")
        kino = "🎬" if sub.id in videoli else "▫️"
        lines.append(f"{mark}{kino} {_h(sub.name[:60])} — {d}/{tot}")
        rows.append([InlineKeyboardButton(
            text=f"{mark}{kino} {sub.name[:32]} ({d}/{tot})",
            callback_data=f"ef:qism:{sub.id}")])
    rows.append([InlineKeyboardButton(text="✏️ Mavzu nomini tahrirlash", callback_data=f"ef:rn:top:{topic.id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Mavzular", callback_data=f"ef:blk:{topic.section_no}")])
    text = "\n".join(lines)
    try:
        await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    except Exception:
        await callback.message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await callback.answer()


# ───────────────────── QISM MAVZU VIDEOSI ─────────────────────
# Video shu darajaga yuklanadi. Ilgari mavzu darajasiga (`ef:katta:`)
# yuklanardi va mutaxassis uchun chalkash edi: u qism mavzuni ko'rar,
# lekin videoni mavzuga yoki ichkaridagi usul turiga yuklardi.
#
# Mavzu ochilganda o'quvchi baribir video ko'radi — mavzuning birinchi
# qismidagisi ko'rsatiladi (`journey._mavzu_darsini_yubor`). Ya'ni mavzu
# darajasi yo'qolgani bilan «Video tayyorlanmoqda» nuqsoni qaytmaydi.

class QismVideo(StatesGroup):
    kutilmoqda = State()


async def _videoli_qismlar(session, qism_idlari: list[int]) -> set[int]:
    """Qaysi qismlarda e'lon qilingan video bor."""
    if not qism_idlari:
        return set()
    return {r[0] for r in (await session.execute(
        select(Lesson.subtopic_id).where(
            Lesson.subtopic_id.in_(qism_idlari),
            Lesson.is_published.is_(True)))).all() if r[0]}


async def _qism_videosi(session, qism_id: int) -> Lesson | None:
    return (await session.execute(
        select(Lesson).where(Lesson.subtopic_id == qism_id,
                             Lesson.is_published.is_(True))
        .order_by(Lesson.order, Lesson.id))).scalars().first()


@router.callback_query(F.data.startswith("ef:qup:"))
async def cb_qism_video_sora(callback: CallbackQuery, state: FSMContext,
                             session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    sid = int(callback.data.split(":")[2])
    sub = (await session.execute(
        select(Subtopic).where(Subtopic.id == sid))).scalar_one_or_none()
    if not sub:
        await callback.answer("Qism topilmadi", show_alert=True)
        return

    await state.set_state(QismVideo.kutilmoqda)
    await state.update_data(qism_video_id=sid)
    await callback.answer()
    await callback.message.answer(
        f"🎬 <b>{_h(sub.name[:120])}</b> — qism mavzu videosi\n\n"
        "Videoni shu yerga yuboring. O'quvchi shu qismni ochganda "
        "birinchi bo'lib shu chiqadi.\n\n<i>Bekor qilish: /bekor</i>")


@router.message(QismVideo.kutilmoqda, F.video | F.document)
async def msg_qism_video(message: Message, state: FSMContext,
                         session, user: User):
    if not _can(user):
        return

    data = await state.get_data()
    sid = data.get("qism_video_id")
    sub = (await session.execute(
        select(Subtopic).where(Subtopic.id == sid))).scalar_one_or_none()
    if sub is None:
        await state.clear()
        await message.answer("Qism topilmadi.")
        return

    video = message.video or message.document
    file_id = video.file_id

    # Eskisi bo'lsa — o'rnini almashtiramiz (bir qismda ikkita video turmasin)
    eski = (await session.execute(
        select(Lesson).where(Lesson.subtopic_id == sid,
                             Lesson.is_published.is_(True)))).scalars().all()
    for l in eski:
        l.is_published = False

    dars = Lesson(
        topic_id=sub.topic_id,
        subtopic_id=sub.id,
        title=f"{sub.name[:180]} — qism videosi",
        kind="main",
        tg_file_id=file_id,
        duration_seconds=getattr(video, "duration", None),
        required_role="free",
        is_published=True,
    )
    session.add(dars)
    await session.flush()

    # YouTube navbati. Telegram nusxasi ZAXIRA bo'lib qoladi —
    # navbat faqat nusxa QO'SHADI, hech narsani almashtirmaydi.
    from bot.services import video_navbat as _navbat

    await _navbat.navbatga(session, dars)

    # Kanalga nusxa — `tg_file_id` bot tokeniga bog'langan va token
    # almashsa ishlamay qoladi. Kanaldagi nusxa shunda ham ochiladi.
    fan = await _fan_nomi_topic(session, sub.topic_id)
    ok, chat_id, msg_id = await _qism_videosini_kanalga(
        message.bot, session, sub, fan, file_id)
    if ok and msg_id:
        dars.tg_channel_id = chat_id
        dars.tg_message_id = msg_id

    await session.commit()
    await state.clear()
    log.info("Qism videosi yuklandi: qism %s (%s)", sid, user.tg_user_id)

    await message.answer(
        f"✅ <b>{_h(sub.name[:120])}</b> videosi saqlandi."
        + ("\n<i>Eskisi ro'yxatdan olindi.</i>" if eski else "")
        + ("" if ok else "\n⚠️ <i>Kanalga nusxalanmadi — video faqat "
                         "file_id da saqlandi.</i>"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Qismga qaytish",
                                  callback_data=f"ef:qism:{sid}")]]))


@router.message(QismVideo.kutilmoqda, F.text)
async def msg_qism_video_notogri(message: Message, state: FSMContext):
    if (message.text or "").strip().lower() in ("/bekor", "/cancel", "bekor"):
        await state.clear()
        await message.answer("Bekor qilindi.")
        return
    await message.answer("Video yuboring (fayl yoki video xabar). "
                         "Bekor qilish: /bekor")


@router.callback_query(F.data.startswith("ef:qdel:"))
async def cb_qism_video_ochir(callback: CallbackQuery, session, user: User):
    """Qism videosini ro'yxatdan olish — qator o'chirilmaydi.

    Yozuv qolgani uchun `tg_file_id` va kanaldagi nusxa saqlanadi:
    xato bosilsa video qaytariladi.
    """
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    sid = int(callback.data.split(":")[2])
    darslar = (await session.execute(
        select(Lesson).where(Lesson.subtopic_id == sid,
                             Lesson.is_published.is_(True)))).scalars().all()
    for l in darslar:
        l.is_published = False
    await session.commit()
    await callback.answer(f"{len(darslar)} ta video ro'yxatdan olindi")
    await cb_subtopic(callback, session, user)


# ─────────────────────────── 4) USUL TURLARI ───────────────────────────

@router.callback_query(F.data.startswith("ef:qism:"))
async def cb_subtopic(callback: CallbackQuery, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    sid = int(callback.data.split(":")[2])
    sub = (await session.execute(select(Subtopic).where(Subtopic.id == sid))).scalar_one_or_none()
    if not sub:
        await callback.answer("Qism topilmadi", show_alert=True); return
    mts = (await session.execute(
        select(MethodType).where(MethodType.subtopic_id == sid).order_by(MethodType.order)
    )).scalars().all()
    covered = await _covered_ids(session)

    done = sum(1 for m in mts if m.id in covered)
    qism_video = await _qism_videosi(session, sid)
    lines = [
        f"📋 <b>{_h(sub.name[:70])}</b>",
        f"🎬 Qism videosi: <b>{'✅ bor' if qism_video else '❌ yo`q'}</b>",
        f"⚙️ Usul turi videosi: <b>{done}/{len(mts)}</b> (ixtiyoriy)\n",
        "Qismga video yuklang yoki usul turini tanlang 👇",
    ]
    rows = [[InlineKeyboardButton(
        text=("🔁 Qism videosini almashtirish" if qism_video
              else "🎬 Qismga video yuklash"),
        callback_data=f"ef:qup:{sub.id}")]]
    if qism_video:
        rows.append([InlineKeyboardButton(
            text="🗑 Qism videosini o'chirish",
            callback_data=f"ef:qdel:{sub.id}")])
    for m in mts:
        mark = "🟩" if m.id in covered else "⬜"
        rows.append([InlineKeyboardButton(
            text=f"{mark} {m.name[:40]}",
            callback_data=f"ef:usul:{m.id}")])
    rows.append([InlineKeyboardButton(text="✏️ Qism nomini tahrirlash", callback_data=f"ef:rn:sub:{sub.id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Qism mavzular", callback_data=f"ef:mv:{sub.topic_id}")])
    text = "\n".join(lines)
    try:
        await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    except Exception:
        await callback.message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await callback.answer()


# ─────────────────────────── 5) USUL TURI KARTASI ───────────────────────────

async def _usul_card(session, mt: MethodType):
    covered = await _covered_ids(session)
    has_video = mt.id in covered
    lines = [
        f"🎯 <b>{_h(mt.name)}</b>",
        "━━━━━━━━━━━━━━━━━━",
    ]
    if mt.canonical_template:
        lines.append(f"📐 Shablon: <code>{_h(mt.canonical_template[:120])}</code>")
    if mt.difficulty:
        lines.append(f"⚙️ Qiyinlik (dastur): {_h(mt.difficulty)}")
    if mt.frequency:
        lines.append(f"📊 Chastota: {_h(mt.frequency)}")
    lines.append("")

    last = None
    if has_video:
        last = (await session.execute(
            select(Lesson).where(Lesson.method_type_id == mt.id).order_by(Lesson.id.desc())
        )).scalars().first()
        lines.append("🟩 <b>Video yuklangan</b>")
        if last and last.example_code:
            lines.append(f"🆔 Misol ID: <b>{last.example_code}</b>")
        if last and last.example_question:
            lines.append(f"❓ {_h(last.example_question[:160])}")
    else:
        lines.append("⬜ Video hali yo'q")
        lines.append("\n<b>🎲 Misol ber</b> — shablon asosida yangi misol tuzib, rasm qilib yuboraman. Uni ishlab, videoni yuboring.")

    rows = [
        [InlineKeyboardButton(text="🎲 Misol ber (rasm)", callback_data=f"ef:gen:{mt.id}")],
        [InlineKeyboardButton(text="🎬 To'g'ridan video yuklash", callback_data=f"ef:up:{mt.id}")],
    ]
    if has_video and last:
        rows.append([InlineKeyboardButton(text="✏️ Misolni tahrirlash", callback_data=f"ef:reedit:{last.id}")])
        rows.append([InlineKeyboardButton(text="🗑 Videoni o'chirish", callback_data=f"ef:del:{mt.id}")])
    rows.append([InlineKeyboardButton(text="✏️ Usul turi nomini tahrirlash", callback_data=f"ef:rn:mt:{mt.id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Usul turlari", callback_data=f"ef:qism:{mt.subtopic_id}")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data.startswith("ef:usul:"))
async def cb_usul(callback: CallbackQuery, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    mid = int(callback.data.split(":")[2])
    mt = (await session.execute(select(MethodType).where(MethodType.id == mid))).scalar_one_or_none()
    if not mt:
        await callback.answer("Topilmadi", show_alert=True); return
    text, kb = await _usul_card(session, mt)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


# ─────────────────────── NOM TAHRIRLASH (mavzu / qism / usul turi) ───────────────────────

_RN_LABEL = {"top": "Mavzu", "sub": "Qism mavzu", "mt": "Usul turi"}


async def _rn_current_name(session, kind, oid):
    if kind == "top":
        o = (await session.execute(select(Topic).where(Topic.id == oid))).scalar_one_or_none()
        return o.name_uz_lat if o else None
    if kind == "sub":
        o = (await session.execute(select(Subtopic).where(Subtopic.id == oid))).scalar_one_or_none()
        return o.name if o else None
    o = (await session.execute(select(MethodType).where(MethodType.id == oid))).scalar_one_or_none()
    return o.name if o else None


@router.callback_query(F.data.startswith("ef:rn:"))
async def cb_rename_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    _, _, kind, oid = callback.data.split(":")
    oid = int(oid)
    cur = await _rn_current_name(session, kind, oid)
    if cur is None:
        await callback.answer("Topilmadi", show_alert=True); return
    await state.set_state(ExpertUploadFlow.awaiting_rename)
    await state.update_data(rn_kind=kind, rn_id=oid)
    await callback.message.answer(
        f"✏️ <b>{_RN_LABEL[kind]} nomini tahrirlash</b>\n\n"
        f"Hozirgi nom:\n<b>{_h(cur)}</b>\n\n"
        f"Yangi nomni yuboring (yoki /cancel):"
    )
    await callback.answer()


@router.message(ExpertUploadFlow.awaiting_rename)
async def recv_rename(message: Message, state: FSMContext, session, user: User):
    if message.text and message.text.startswith("/cancel"):
        await state.clear(); await message.answer("↩️ Bekor qilindi."); return
    new = (message.text or "").strip()
    if len(new) < 3:
        await message.answer("Nom juda qisqa. Qaytadan yuboring (yoki /cancel)."); return

    data = await state.get_data()
    kind, oid = data.get("rn_kind"), data.get("rn_id")
    back_cb = "ef:blocks"
    if kind == "top":
        o = (await session.execute(select(Topic).where(Topic.id == oid))).scalar_one_or_none()
        if o:
            o.name_uz_lat = new[:128]; o.name_uz_cyr = new[:128]
            back_cb = f"ef:mv:{o.id}"
    elif kind == "sub":
        o = (await session.execute(select(Subtopic).where(Subtopic.id == oid))).scalar_one_or_none()
        if o:
            o.name = new[:256]; back_cb = f"ef:qism:{o.id}"
    else:
        o = (await session.execute(select(MethodType).where(MethodType.id == oid))).scalar_one_or_none()
        if o:
            o.name = new[:300]; o.name_locked = True   # seed qayta yozmasin
            back_cb = f"ef:usul:{o.id}"
    await session.commit()
    await state.clear()

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Qaytish", callback_data=back_cb)]])
    await message.answer(
        f"✅ Nom yangilandi:\n<b>{_h(new)}</b>", reply_markup=kb)


# ─────────────────────────── 6) MISOL GENERATSIYA (rasm) ───────────────────────────

async def _render_and_send(target, state, mt, ex, note="", mode="sample"):
    """Misolni rasm bilan yuboradi + tugmalar. ex = {question, solution, answer, image}.

    mode="sample" — dastur namunasi (shablonga aniq mos, standart)
    mode="bank"   — haqiqiy imtihon savoli (o'xshash)

    IDC kitobdan olingan bo'lsa — kitobning ORIGINAL kesimi yuboriladi (matematika buzilmaydi).
    Aks holda matn rasm qilib chiziladi.
    """
    from bot.services.kontent.latex_render import render_test_card_png
    diff = mt.difficulty or "o'rta"
    q = (ex.get("question") or "").strip()
    ans = (ex.get("answer") or "").strip()
    sol = (ex.get("solution") or "").strip()
    book_img = ex.get("image")          # data/idc_images ichidagi fayl yo'li (bo'lsa)

    png = None if book_img else render_test_card_png(f"Misol: {q}\n\nQiyinlik: {diff}")
    head = (f"{note}\n" if note else "")
    if book_img:
        # Kitob rasmi — savol matnini takrorlamaymiz (rasmda aniq ko'rinadi)
        caption = (
            f"{head}🎯 <b>{_h(mt.name[:80])}</b>\n"
            f"⚙️ Qiyinlik: {_h(diff)}\n"
            + (f"\n✅ <b>Javob:</b> {_h(ans[:200])}" if ans else
               "\n📖 Masala kitobdan — yechib, videoni yuboring")
        )
    else:
        caption = (
            f"{head}🎯 <b>{_h(mt.name[:80])}</b>\n"
            f"⚙️ Qiyinlik: {_h(diff)}\n\n"
            f"❓ <b>Savol:</b> {_h(q[:550])}\n\n"
            f"✅ <b>To'g'ri javob:</b> {_h(ans[:200])}"
        )
    rows = [[InlineKeyboardButton(text="🎬 Endi videoni yuklash", callback_data=f"ef:up:{mt.id}")]]
    if mode == "sample":
        # Standart: shablonga aniq mos dastur namunasi. Ixtiyoriy — o'xshash imtihon savoli.
        rows.append([InlineKeyboardButton(text="📚 O'xshash imtihon savoli", callback_data=f"ef:bank:{mt.id}")])
    else:
        # Haqiqiy savol ko'rsatildi — boshqasini yoki namunaga qaytish
        rows.append([InlineKeyboardButton(text="🔁 Boshqa imtihon savoli", callback_data=f"ef:bank:{mt.id}")])
        rows.append([InlineKeyboardButton(text="📘 Dastur namunasi (aniq mos)", callback_data=f"ef:gen:{mt.id}")])
    rows.append([InlineKeyboardButton(text="✏️ Tahrirlash", callback_data=f"ef:edit:{mt.id}")])
    rows.append([InlineKeyboardButton(text="⬅️ Usul turi", callback_data=f"ef:usul:{mt.id}")])
    kb = InlineKeyboardMarkup(inline_keyboard=rows)
    sent = False
    if book_img:
        # Kitobdan kesilgan ORIGINAL rasm
        import os as _os
        from aiogram.types import FSInputFile
        path = _os.path.join("data", "idc_images", book_img)
        if _os.path.exists(path):
            try:
                await target.answer_photo(FSInputFile(path), caption=caption, reply_markup=kb)
                sent = True
            except Exception:
                sent = False
    if not sent and png:
        await target.answer_photo(BufferedInputFile(png, filename="misol.png"),
                                  caption=caption, reply_markup=kb)
        sent = True
    if not sent:
        await target.answer(caption + (f"\n\n❓ {_h(q[:500])}" if book_img else ""),
                            reply_markup=kb)
    if sol:
        await target.answer(f"📝 <b>Yechim (mutaxassis uchun):</b>\n{_h(sol[:1500])}")

    # Misolni state'da saqlaymiz — video/tahrir/kanal uchun
    await state.set_state(ExpertUploadFlow.awaiting_video)
    await state.update_data(mt_id=mt.id, ex_q=q, ex_ans=ans, ex_sol=sol, ex_img=book_img or "")


async def _bank_example(session, mt):
    """Avval haqiqiy savol bankasidan (usul turiga mos, kam ishlatilgan) misol olamiz.

    Topilsa: real savolni AI yechib, javob+yechim qo'shadi.
    Qaytaradi: (ex_dict, source) yoki (None, None).
    """
    # Tartib: kam ishlatilgan → manba ustuvorligi (mock=1, IDC=2) → moslik darajasi
    # match_score = -1 (majburiy to'ldirish nusxalari) OLINMAYDI — ular shablonga mos emas.
    q = (await session.execute(
        select(QuestionBank)
        .where(QuestionBank.method_type_id == mt.id,
               QuestionBank.match_score > 0)
        .order_by(QuestionBank.used_count.asc(),
                  QuestionBank.priority.asc(),
                  QuestionBank.match_score.desc())
    )).scalars().first()
    if not q:
        return None, None
    q.used_count = (q.used_count or 0) + 1
    await session.commit()

    from bot.services import ai
    text = q.full_text or q.stem
    has_img = bool(q.image_path)
    # Javobni AI yechadi. Rasm bo'lsa OCR matni buzuq bo'lishi mumkin — AI'ga bermaymiz.
    solved = None
    if ai.is_available() and not has_img:
        solved = await ai.solve_question(text)
    ans = (solved or {}).get("answer", "") or (q.answer or "")
    src = "📚 Mock/original savol" if (q.priority or 1) == 1 else "📗 IDC kitobdan (original rasm)"
    note = f"{src} ({_h((q.source or '')[:26])})"
    if not ans and not has_img:
        note += "\n⚠️ Javob AI'dan olinmadi — o'zingiz yozing (✏️ Tahrirlash)"
    ex = {
        "question": text,
        "answer": ans,
        "solution": (solved or {}).get("solution", ""),
        "image": q.image_path,
    }
    return ex, note


async def _generate(session, mt):
    from bot.services import ai
    return await ai.generate_example_from_template(
        mt.name, mt.canonical_template or "", mt.sample_solved or "", mt.difficulty or "")


@router.callback_query(F.data.startswith("ef:gen:"))
async def cb_generate(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    mid = int(callback.data.split(":")[2])
    mt = (await session.execute(select(MethodType).where(MethodType.id == mid))).scalar_one_or_none()
    if not mt:
        await callback.answer("Topilmadi", show_alert=True); return

    await callback.answer()
    # STANDART: shu usul turining O'Z dastur namunasi — shablonga 100% mos (noto'g'ri biriktirish yo'q)
    if mt.sample_solved:
        ex = {"question": mt.sample_solved, "answer": "", "solution": "", "image": None}
        await _render_and_send(callback.message, state, mt, ex,
                               note="📘 Dastur namunasi (shablonga aniq mos)", mode="sample")
        return
    # namuna bo'lmasa (kamdan-kam) — bankdan yoki AI
    ex, note = await _bank_example(session, mt)
    if not ex:
        ex = await _generate(session, mt)
        note = "🤖 AI misol"
    if not ex:
        await callback.message.answer("⚠️ Misol topilmadi. O'zingiz tuzib, videoni yuboring.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="🎬 Videoni yuklash", callback_data=f"ef:up:{mt.id}")]]))
        await state.set_state(ExpertUploadFlow.awaiting_video)
        await state.update_data(mt_id=mt.id, ex_q="", ex_ans="", ex_sol="")
        return
    await _render_and_send(callback.message, state, mt, ex, note=note, mode="sample")


@router.callback_query(F.data.startswith("ef:bank:"))
async def cb_bank(callback: CallbackQuery, state: FSMContext, session, user: User):
    """O'xshash imtihon savoli (mock/IDC) — bankdan. 'Aniq mos' emas, 'o'xshash' deb belgilanadi."""
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    mid = int(callback.data.split(":")[2])
    mt = (await session.execute(select(MethodType).where(MethodType.id == mid))).scalar_one_or_none()
    if not mt:
        await callback.answer("Topilmadi", show_alert=True); return

    await callback.answer("🔎 Qidirilmoqda…")
    wait_msg = await callback.message.answer("⏳ Imtihon savoli qidirilmoqda…")
    ex, note = await _bank_example(session, mt)
    try:
        await wait_msg.delete()
    except Exception:
        pass
    if not ex:
        await callback.message.answer(
            "ℹ️ Bu usul turi uchun bankda o'xshash imtihon savoli topilmadi.\n"
            "📘 Dastur namunasidan foydalaning.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="📘 Dastur namunasi", callback_data=f"ef:gen:{mt.id}")]]))
        return
    # "o'xshash" deb belgilaymiz — aniq mos emasligini bildiramiz
    note = "📚 O'xshash imtihon savoli — " + note.split("(")[0].replace("📚", "").replace("📗", "").strip()
    await _render_and_send(callback.message, state, mt, ex, note=note, mode="bank")


# ─────────────────────────── 6b) MISOLNI TAHRIRLASH ───────────────────────────

@router.callback_query(F.data.startswith("ef:edit:"))
async def cb_edit_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    mid = int(callback.data.split(":")[2])
    data = await state.get_data()
    q = data.get("ex_q", "")
    ans = data.get("ex_ans", "")
    await state.update_data(mt_id=mid)
    await state.set_state(ExpertUploadFlow.awaiting_edit)
    await callback.message.answer(
        "✏️ <b>Misolni tahrirlash</b>\n\n"
        "Tuzatilgan matnni quyidagi ko'rinishda yuboring:\n\n"
        "<code>Savol matni\nJavob: to'g'ri javob</code>\n\n"
        "Hozirgi misol:\n"
        f"<i>{_h(q[:400])}</i>\n"
        f"Javob: <i>{_h(ans[:120])}</i>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.callback_query(F.data.startswith("ef:reedit:"))
async def cb_reedit(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Saqlangan video misolini tahrirlash (video yuklangandan keyin ham)."""
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    lid = int(callback.data.split(":")[2])
    lesson = (await session.execute(select(Lesson).where(Lesson.id == lid))).scalar_one_or_none()
    if not lesson:
        await callback.answer("Topilmadi", show_alert=True); return
    await state.set_state(ExpertUploadFlow.awaiting_edit)
    await state.update_data(mt_id=lesson.method_type_id, reedit_lesson_id=lid,
                            ex_q=lesson.example_question or "", ex_ans=lesson.example_answer or "")
    await callback.message.answer(
        "✏️ <b>Saqlangan misolni tahrirlash</b>\n\n"
        "Tuzatilgan matnni yuboring:\n"
        "<code>Savol matni\nJavob: to'g'ri javob</code>\n\n"
        "Hozirgi:\n"
        f"<i>{_h((lesson.example_question or '')[:400])}</i>\n"
        f"Javob: <i>{_h((lesson.example_answer or '')[:120])}</i>\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(ExpertUploadFlow.awaiting_edit)
async def recv_edit(message: Message, state: FSMContext, session, user: User):
    if message.text and message.text.startswith("/cancel"):
        await state.set_state(ExpertUploadFlow.awaiting_video)
        await message.answer("↩️ Tahrir bekor qilindi."); return
    txt = (message.text or "").strip()
    if not txt:
        await message.answer("Matn yuboring (yoki /cancel)."); return
    # "Javob:" bo'yicha ajratamiz
    q, ans = txt, ""
    low = txt.lower()
    for marker in ("javob:", "javob :", "answer:"):
        idx = low.find(marker)
        if idx != -1:
            q = txt[:idx].strip()
            ans = txt[idx + len(marker):].strip()
            break
    data = await state.get_data()
    mt = (await session.execute(select(MethodType).where(MethodType.id == data.get("mt_id")))).scalar_one_or_none()
    if not mt:
        await message.answer("Usul turi topilmadi."); await state.clear(); return

    reedit_id = data.get("reedit_lesson_id")
    if reedit_id:
        # Saqlangan misolni yangilaymiz
        lesson = (await session.execute(select(Lesson).where(Lesson.id == reedit_id))).scalar_one_or_none()
        if lesson:
            lesson.example_question = q
            lesson.example_answer = ans or data.get("ex_ans", "")
            await session.commit()
        await state.clear()
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Usul turi", callback_data=f"ef:usul:{mt.id}")]])
        await message.answer(
            f"✅ Misol yangilandi.\n🆔 {lesson.example_code if lesson else ''}\n\n"
            f"❓ {_h(q[:300])}\nJavob: {_h((ans or '')[:120])}",
            reply_markup=kb)
        return

    ex = {"question": q, "answer": ans or data.get("ex_ans", ""), "solution": data.get("ex_sol", "")}
    await _render_and_send(message, state, mt, ex, note="✏️ Tahrirlangan misol")


# ─────────────────────────── 7) VIDEO YUKLASH ───────────────────────────

@router.callback_query(F.data.startswith("ef:up:"))
async def cb_start_upload(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    mid = int(callback.data.split(":")[2])
    await state.set_state(ExpertUploadFlow.awaiting_video)
    await state.update_data(mt_id=mid)
    await callback.message.answer(
        "🎬 <b>Videoni yuboring</b> (video xabar sifatida).\n"
        "Bu video shu usul turi uchun saqlanadi.\n\n"
        "Bekor qilish: /cancel"
    )
    await callback.answer()


@router.message(ExpertUploadFlow.awaiting_video, F.video | F.document)
async def recv_video(message: Message, state: FSMContext, session, user: User):
    """Video qabul qilish.

    `F.document` ham qabul qilinadi: Telegram katta fayllarni (yoki
    «fayl sifatida yuborish» belgilanganini) hujjat qilib jo'natadi va
    ilgari bunday video «video emas» deb rad etilardi. `msg_qism_video`
    allaqachon shunday ishlaydi — ikki joyda ikki xil qoida bo'lmasin.
    """
    data = await state.get_data()
    mid = data.get("mt_id")
    mt = (await session.execute(select(MethodType).where(MethodType.id == mid))).scalar_one_or_none()
    if not mt:
        await message.answer("Usul turi topilmadi. Qaytadan boshlang."); await state.clear(); return

    fayl = message.video or message.document
    await state.update_data(file_id=fayl.file_id,
                            duration=getattr(fayl, "duration", None))
    await state.set_state(ExpertUploadFlow.awaiting_difficulty)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{n}️⃣ {DIFF_LABELS[n]}", callback_data=f"ef:diff:{mid}:{n}")]
        for n in (1, 2, 3, 4, 5)
    ])
    await message.answer(
        "✅ Video qabul qilindi!\n\n"
        "⚙️ <b>Bu misolning qiyinlik darajasini tanlang:</b>",
        reply_markup=kb,
    )


@router.message(ExpertUploadFlow.awaiting_video)
async def recv_not_video(message: Message, state: FSMContext):
    if message.text and message.text.startswith("/cancel"):
        await state.clear(); await message.answer("❌ Bekor qilindi."); return
    await message.answer("❌ Iltimos, <b>video</b> yuboring (yoki /cancel).")


async def _fan_nomi(session, mt) -> str:
    """Usul turi qaysi fanga tegishli."""
    from bot.database import Subject

    return (await session.execute(
        select(Subject.name_uz_lat)
        .join(Topic, Topic.subject_id == Subject.id)
        .where(Topic.id == mt.topic_id))).scalar() or "—"


async def _fan_nomi_topic(session, topic_id: int) -> str:
    """Mavzu qaysi fanga tegishli.

    `_fan_nomi` usul turi obyektini talab qiladi; qism videosida usul
    turi yo'q, shuning uchun mavzu id si bo'yicha alohida yo'l.
    """
    from bot.database import Subject

    return (await session.execute(
        select(Subject.name_uz_lat)
        .join(Topic, Topic.subject_id == Subject.id)
        .where(Topic.id == topic_id))).scalar() or "—"


def _teg(fan: str) -> str:
    """Fan nomidan Telegram teg yasaydi: «Fizika (MS)» -> #fizika."""
    asos = fan.split("(")[0].strip().lower()
    harflar = [c for c in asos if c.isalnum()]
    return "#" + ("".join(harflar) or "fan")


async def _qism_videosini_kanalga(bot, session, sub, fan: str, file_id: str):
    """Qism videosini zaxira kanaliga nusxalaydi.

    Qaytaradi: (muvaffaqiyat, chat_id, message_id).

    `_post_to_channel` dan alohida, chunki u misol oqimiga bog'langan:
    misol kodi, savol, javob va qiyinlik darajasini talab qiladi. Qism
    videosida bularning hech biri yo'q.

    Nusxa nima uchun kerak: `tg_file_id` bot tokeniga bog'langan. Token
    almashsa yoki baza boshqa botga ko'chirilsa, hamma video bir yo'la
    ochilmay qoladi. Kanaldagi nusxa shunda ham ishlaydi.
    """
    chan = await get_setting(session, EXAMPLE_CHANNEL_KEY)
    if not chan:
        return False, None, None
    try:
        chat_id = int(chan)
    except (TypeError, ValueError):
        chat_id = chan

    teg = _teg(fan)
    try:
        xabar = await bot.send_video(
            chat_id, file_id,
            caption=(f"{teg} · <b>{_h(fan)}</b>\n"
                     f"🎬 Qism mavzu: {_h(sub.name[:120])}"),
            supports_streaming=True)
        return True, chat_id, getattr(xabar, "message_id", None)
    except Exception as e:
        log.warning("Qism videosi kanalga nusxalanmadi: %s", e)
        return False, None, None


async def _post_to_channel(bot, session, mt, code, q, ans, lvl, file_id):
    """Yopiq kanalga: misol rasmi (savol+javob+ID) + video.

    Qaytaradi: (muvaffaqiyat, izoh, video_message_id).

    NEGA message_id QAYTARILADI. Ilgari bu funksiya faqat yuborardi
    va xabar raqamini HECH QAYERGA yozmasdi. Natijada kanalda nusxa
    yotardi, lekin bot uni topa olmasdi: `_send_lesson_video` zaxira
    yo'li `tg_channel_id` + `tg_message_id` ga tayanadi, ular esa
    bo'sh qolardi. Ya'ni «zaxira» aslida ishlamasdi — `file_id`
    ishlamay qolsa video baribir yo'qolardi.

    NEGA FAN NOMI. Hamma fanning videosi bitta kanalga tushadi va
    sarlavhada faqat misol ID si bilan usul nomi bo'lsa, matematika
    bilan fizikani ajratib bo'lmaydi. Fan nomi va teg qo'shiladi —
    kanal ichida `#fizika` bo'yicha qidirish mumkin bo'ladi.
    """
    chan = await get_setting(session, EXAMPLE_CHANNEL_KEY)
    if not chan:
        return False, "kanal sozlanmagan", None
    try:
        chat_id = int(chan)
    except (TypeError, ValueError):
        chat_id = chan

    from bot.services.kontent.latex_render import render_test_card_png

    fan = await _fan_nomi(session, mt)
    teg = _teg(fan)
    caption = (
        f"{teg} · <b>{_h(fan)}</b>\n"
        f"🆔 <b>{code}</b>\n"
        f"🎯 {_h(mt.name[:90])}\n"
        f"⚙️ Qiyinlik: {DIFF_LABELS.get(lvl, lvl)} ({lvl}/5)\n\n"
        f"❓ {_h(q[:600])}\n\n"
        f"✅ <b>Javob:</b> {_h(ans[:200])}"
    )
    try:
        png = render_test_card_png(f"[{code}]  Misol: {q}\n\nJavob: {ans}")
        if png:
            await bot.send_photo(
                chat_id, BufferedInputFile(png, filename=f"{code}.png"),
                caption=caption)
        else:
            await bot.send_message(chat_id, caption)
        # supports_streaming — o'quvchi butun faylni yuklamasdan ko'ra boshlaydi
        xabar = await bot.send_video(
            chat_id, file_id,
            caption=f"{teg} 🎬 <b>{code}</b> — {_h(mt.name[:80])}",
            supports_streaming=True)
        return True, "ok", getattr(xabar, "message_id", None)
    except Exception as e:
        return False, f"{type(e).__name__}: {e}", None


@router.callback_query(ExpertUploadFlow.awaiting_difficulty, F.data.startswith("ef:diff:"))
async def cb_difficulty(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, mid_s, lvl_s = callback.data.split(":")
    mid, lvl = int(mid_s), int(lvl_s)
    data = await state.get_data()
    file_id = data.get("file_id")
    mt = (await session.execute(select(MethodType).where(MethodType.id == mid))).scalar_one_or_none()
    if not mt or not file_id:
        await callback.answer("Xatolik, qaytadan.", show_alert=True); await state.clear(); return

    q = data.get("ex_q", "")
    ans = data.get("ex_ans", "")
    misol_no = await _next_misol_no(session, mt.id)
    code = await _example_code(session, mt, misol_no)

    lesson = Lesson(
        topic_id=mt.topic_id,
        title=f"{code} — {mt.name[:200]}",
        kind="micro",
        method_type_id=mt.id,
        tg_file_id=file_id,
        duration_seconds=data.get("duration"),
        difficulty_level=lvl,
        example_code=code,
        example_question=q or None,
        example_answer=ans or None,
        required_role="free",
        is_published=True,
    )
    session.add(lesson)
    await session.commit()

    from bot.services import video_navbat as _navbat

    await _navbat.navbatga(session, lesson)

    # Yopiq kanalga yuborish
    posted, msg, xabar_id = await _post_to_channel(
        callback.bot, session, mt, code, q, ans, lvl, file_id)

    # Kanaldagi nusxa manzili SAQLANADI — zaxira shu bilan ishlaydi.
    #
    # Ilgari nusxa yuborilardi-yu, uning raqami hech qayerga
    # yozilmasdi. `_send_lesson_video` esa zaxira yo'lini aynan
    # `tg_channel_id` + `tg_message_id` orqali topadi — ular bo'sh
    # bo'lgani uchun `file_id` ishlamay qolsa video baribir
    # yo'qolardi. Ya'ni kanal bor edi, zaxira esa yo'q.
    if posted and xabar_id:
        chan = await get_setting(session, EXAMPLE_CHANNEL_KEY)
        try:
            lesson.tg_channel_id = int(chan)
            lesson.tg_message_id = int(xabar_id)
            await session.commit()
        except (TypeError, ValueError):
            log.warning("Kanal id raqam emas: %r — zaxira yozilmadi", chan)

    await state.clear()

    chan_line = "📤 Yopiq kanalga yuborildi ✅" if posted else f"⚠️ Kanalga yuborilmadi ({msg})"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Misolni tahrirlash", callback_data=f"ef:usul:{mt.id}")],
        [InlineKeyboardButton(text="➡️ Shu qismdagi keyingisi", callback_data=f"ef:qism:{mt.subtopic_id}")],
        [InlineKeyboardButton(text="🏠 Bo'limlar", callback_data="ef:blocks")],
    ])
    await callback.message.edit_text(
        f"✅ <b>Video saqlandi!</b>\n\n"
        f"🆔 Misol ID: <b>{code}</b>\n"
        f"🎯 {_h(mt.name)}\n"
        f"⚙️ Qiyinlik: <b>{DIFF_LABELS[lvl]} ({lvl}/5)</b>\n"
        f"{chan_line}\n\n"
        f"Keyingi usul turiga o'tishingiz mumkin 👇",
        reply_markup=kb,
    )
    await callback.answer("Saqlandi ✅")


@router.callback_query(F.data.startswith("ef:del:"))
async def cb_delete(callback: CallbackQuery, session, user: User):
    if not _can(user):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    mid = int(callback.data.split(":")[2])

    # FAQAT oxirgi yuklangan video o'chiriladi. Ilgari bu yerda
    # `delete(Lesson).where(method_type_id == mid)` turardi — ya'ni bitta
    # tugma shu usul turidagi HAMMA videoni o'chirib yuborardi: besh misol
    # video yuklagan mutaxassis bittasini olib tashlamoqchi bo'lib
    # beshalasini yo'qotardi.
    oxirgi = (await session.execute(
        select(Lesson).where(Lesson.method_type_id == mid)
        .order_by(Lesson.id.desc()).limit(1))).scalar_one_or_none()
    if oxirgi is None:
        await callback.answer("O'chiriladigan video yo'q", show_alert=True)
        return
    await session.execute(delete(Lesson).where(Lesson.id == oxirgi.id))
    await session.commit()

    qolgan = (await session.execute(
        select(func.count()).select_from(Lesson)
        .where(Lesson.method_type_id == mid))).scalar() or 0
    mt = (await session.execute(select(MethodType).where(MethodType.id == mid))).scalar_one_or_none()
    await callback.answer(f"🗑 Video o'chirildi · qoldi: {qolgan}",
                          show_alert=True)
    if mt:
        text, kb = await _usul_card(session, mt)
        try:
            await callback.message.edit_text(text, reply_markup=kb)
        except Exception:
            await callback.message.answer(text, reply_markup=kb)


# ─────────────────────────── YOPIQ KANALNI SOZLASH (/kanal) ───────────────────────────

@router.message(Command("kanal"))
async def cmd_kanal(message: Message, state: FSMContext, session, user: User):
    if not _is_admin(user):
        await message.answer("🔒 Faqat admin uchun."); return

    # 1) Eng oson: /kanal aynan o'sha guruh/kanal ICHIDA yozilsa — chat_id o'zi olinadi
    ctype = message.chat.type
    if ctype in ("group", "supergroup", "channel"):
        cid = str(message.chat.id)
        await set_setting(session, EXAMPLE_CHANNEL_KEY, cid)
        _kanalni_ozod(cid)
        try:
            await message.bot.send_message(message.chat.id, "🔗 Bot ulandi ✅ Misollar shu yerga tushadi.")
        except Exception:
            pass
        await message.answer(
            f"✅ Shu {'guruh' if 'group' in ctype else 'kanal'} ulandi: <code>{cid}</code>\n"
            f"Endi video saqlanganda misol+javob+video shu yerga tushadi.")
        return

    cur = await get_setting(session, EXAMPLE_CHANNEL_KEY)
    parts = (message.text or "").split(maxsplit=1)
    # /kanal -100123456 — to'g'ridan-to'g'ri o'rnatish
    if len(parts) == 2 and parts[1].strip():
        val = parts[1].strip()
        await set_setting(session, EXAMPLE_CHANNEL_KEY, val)
        ok = "✅"
        try:
            await message.bot.send_message(int(val), "🔗 Bot ulandi ✅ Misollar shu yerga tushadi.")
        except Exception as e:
            ok = f"⚠️ (sinov yuborilmadi: {type(e).__name__} — bot guruhda admin/a'zomi?)"
        await message.answer(f"{ok} O'rnatildi: <code>{_h(val)}</code>")
        return
    await state.set_state(ExpertUploadFlow.awaiting_channel)
    await message.answer(
        "📡 <b>Yopiq guruh/kanalni ulash</b>\n\n"
        f"Hozirgi: <code>{_h(cur) if cur else '— sozlanmagan'}</code>\n\n"
        "<b>Eng oson yo'l:</b> botni o'sha yopiq guruhga admin qiling, "
        "so'ng <b>o'sha guruh ichida</b> <code>/kanal</code> deb yozing — men avtomatik ulanaman.\n\n"
        "Yoki bu yerga:\n"
        "• Guruhdan istalgan xabarni <b>forward</b> qiling, YOKI\n"
        "• Guruh ID sini yuboring (masalan <code>-1001234567890</code>)\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(ExpertUploadFlow.awaiting_channel)
async def recv_channel(message: Message, state: FSMContext, session, user: User):
    if message.text and message.text.startswith("/cancel"):
        await state.clear(); await message.answer("❌ Bekor qilindi."); return

    chat_id = None
    fchat = getattr(message, "forward_from_chat", None)
    if fchat is not None:
        chat_id = str(fchat.id)
    elif message.text and message.text.strip():
        chat_id = message.text.strip()

    if not chat_id:
        await message.answer("❌ Kanaldan xabar forward qiling yoki ID yuboring (yoki /cancel).")
        return

    await set_setting(session, EXAMPLE_CHANNEL_KEY, chat_id)
    _kanalni_ozod(chat_id)
    await state.clear()
    # Sinov: kanalga test xabar
    ok = "✅"
    try:
        await message.bot.send_message(int(chat_id), "🔗 Bot ulandi. Misollar shu yerga tushadi.")
    except Exception as e:
        ok = f"⚠️ (yuborib bo'lmadi: {type(e).__name__} — botni kanalga admin qildingizmi?)"
    await message.answer(f"{ok} Yopiq kanal o'rnatildi: <code>{_h(chat_id)}</code>")
