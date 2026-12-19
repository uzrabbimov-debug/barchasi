"""Mutaxassis paneli — /start bosganda ochiladi.

Mutaxassis ko'radi:
  • 14 ta blok (bo'lim) — har birida nechta mavzuga video yuklangani
  • Blok ichida — barcha kichik mavzular + video holati (✅ bor / ⚪️ yo'q)
  • Mavzuni bosib — darrov video yuklaydi (admin_video oqimiga o'tadi)
"""
from html import escape as _h

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton,
)
from sqlalchemy import select, func

from bot.database import User, Topic, Lesson, MethodType
from bot.services import rollar

router = Router()


def is_expert(user: User) -> bool:
    """Video paneli: `video` roli (eski nomi `expert`)."""
    from bot.services import rollar

    return rollar.rol(user) == rollar.VIDEO


def expert_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Video grafigi")],
            [KeyboardButton(text="📋 Mavzular holati"), KeyboardButton(text="🎬 Video joylash")],
        ],
        resize_keyboard=True,
    )


async def _video_stats(session):
    """topic_id -> (yopilgan usul turi, jami usul turi).

    Yangi tuzilma: video usul turiga (MethodType) yuklanadi. Har mavzu bo'yicha
    nechta usul turida video borligini hisoblaymiz.
    """
    totals = dict((tid, cnt) for tid, cnt in (await session.execute(
        select(MethodType.topic_id, func.count()).group_by(MethodType.topic_id)
    )).all())
    covered_rows = (await session.execute(
        select(MethodType.topic_id, func.count(func.distinct(MethodType.id)))
        .join(Lesson, Lesson.method_type_id == MethodType.id)
        .group_by(MethodType.topic_id)
    )).all()
    covered = dict((tid, cnt) for tid, cnt in covered_rows)
    return {tid: (covered.get(tid, 0), tot) for tid, tot in totals.items()}


# ─────────────────────────── BLOKLAR RO'YXATI ───────────────────────────

async def _blocks_view(session, fan: int | None = None) -> tuple[str, InlineKeyboardMarkup]:
    # Bo'lim raqami (section_no) fanlar bo'ylab takrorlanadi: fizikaning
    # 1-bo'limi ham, matematikaniki ham 1. Fanni suzmasak, ular bitta
    # ro'yxatga qo'shilib ketadi.
    sorov = select(Topic).where(Topic.section_no > 0).order_by(Topic.order)
    if fan:
        sorov = sorov.where(Topic.subject_id == fan)
    topics = (await session.execute(sorov)).scalars().all()
    stats = await _video_stats(session)

    blocks = {}
    for t in topics:
        b = blocks.setdefault(t.section_no, {"name": t.section or "—", "total": 0, "done": 0})
        cov, tot = stats.get(t.id, (0, 0))
        b["total"] += 1
        if tot and cov >= tot:          # mavzu to'liq yopilgan (barcha usul turlariga video bor)
            b["done"] += 1

    total_all = sum(b["total"] for b in blocks.values())
    done_all = sum(b["done"] for b in blocks.values())

    rows = []
    for no in sorted(blocks):
        b = blocks[no]
        mark = "✅" if b["done"] == b["total"] else ("🟡" if b["done"] else "⚪️")
        rows.append([InlineKeyboardButton(
            text=f"{mark} {no}. {b['name'][:26]} — {b['done']}/{b['total']}",
            callback_data=f"ef:blk:{no}")])

    pct = int(done_all * 100 / total_all) if total_all else 0
    fill = int(pct / 10)
    bar = "▰" * fill + "▱" * (10 - fill)
    text = (
        "📋 <b>Mavzular holati</b>\n\n"
        f"🎬 To'liq yopilgan: <b>{done_all}/{total_all}</b> mavzu\n"
        f"{bar} {pct}%\n\n"
        "Blokni tanlang — ichidagi mavzular va usul turlari ko'rinadi 👇"
    )
    return text, InlineKeyboardMarkup(inline_keyboard=rows)


# ─────────────────────── VIDEO MATRITSASI (grafik) ───────────────────────

async def _matrix_view(session, fan: int | None = None) -> tuple[str, InlineKeyboardMarkup]:
    """Bir qarashda: qaysi mavzuda video bor/yo'q. Har katak — bitta mavzu."""
    # Bo'lim raqami (section_no) fanlar bo'ylab takrorlanadi: fizikaning
    # 1-bo'limi ham, matematikaniki ham 1. Fanni suzmasak, ular bitta
    # ro'yxatga qo'shilib ketadi.
    sorov = select(Topic).where(Topic.section_no > 0).order_by(Topic.order)
    if fan:
        sorov = sorov.where(Topic.subject_id == fan)
    topics = (await session.execute(sorov)).scalars().all()
    stats = await _video_stats(session)

    blocks = {}
    for t in topics:
        blocks.setdefault(t.section_no, {"name": t.section or "—", "items": []})
        cov, tot = stats.get(t.id, (0, 0))
        mark = "🟩" if (tot and cov >= tot) else ("🟨" if cov else "⬜")
        blocks[t.section_no]["items"].append(mark)

    total = len(topics)
    done = sum(1 for t in topics if stats.get(t.id, (0, 0))[1] and stats.get(t.id, (0, 0))[0] >= stats.get(t.id, (0, 0))[1])
    partial = sum(1 for t in topics
                  if 0 < stats.get(t.id, (0, 0))[0] < stats.get(t.id, (0, 0))[1])

    lines = ["🎬 <b>VIDEO GRAFIGI</b>", "━━━━━━━━━━━━━━━━━━"]
    for no in sorted(blocks):
        b = blocks[no]
        cells = "".join(b["items"])
        d = sum(1 for x in b["items"] if x == "🟩")
        lines.append(f"<b>{no:>2}.</b> {_h(b['name'][:22])}")
        lines.append(f"    {cells}  <b>{d}/{len(b['items'])}</b>")

    pct = int(done * 100 / total) if total else 0
    fill = int(pct / 10)
    lines += [
        "━━━━━━━━━━━━━━━━━━",
        f"{'▰'*fill}{'▱'*(10-fill)}  <b>{pct}%</b>",
        f"🟩 to'liq: <b>{done}</b>   🟨 qisman: <b>{partial}</b>   ⬜ yo'q: <b>{total-done-partial}</b>",
        f"\n<i>Har katak — bitta mavzu. Blokni ochish uchun pastdan tanlang.</i>",
    ]

    rows = []
    for no in sorted(blocks):
        b = blocks[no]
        d = sum(1 for x in b["items"] if x == "🟩")
        if d < len(b["items"]):      # to'la bo'lmagan bloklar — birinchi
            rows.append([InlineKeyboardButton(
                text=f"{no}. {b['name'][:20]} — {d}/{len(b['items'])}",
                callback_data=f"ef:blk:{no}")])
    rows.append([InlineKeyboardButton(text="📊 Jadval ko'rinishi", callback_data="exp:table")])
    rows.append([InlineKeyboardButton(text="📥 Excel yuklab olish", callback_data="exp:xlsx")])
    rows.append([InlineKeyboardButton(text="🎬 Video joylash", callback_data="ef:blocks")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "exp:table")
async def cb_table(callback: CallbackQuery, session, user: User):
    """Chatda Excel uslubidagi tekislangan jadval."""
    if not (is_expert(user) or user.role == "admin"):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    from bot.services.reports import table_text
    text = await table_text(session)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📥 Excel yuklab olish", callback_data="exp:xlsx")],
        [InlineKeyboardButton(text="⬅️ Grafik", callback_data="exp:matrix")],
    ])
    # Uzun bo'lsa bo'lib yuboramiz
    if len(text) > 3900:
        head, body = text.split("<pre>", 1)
        body = body.replace("</pre>", "")
        chunk, cur = [], ""
        for line in body.split("\n"):
            if len(cur) + len(line) > 3400:
                chunk.append(cur); cur = ""
            cur += line + "\n"
        chunk.append(cur)
        await callback.message.answer(head + f"<pre>{chunk[0]}</pre>")
        for part in chunk[1:-1]:
            await callback.message.answer(f"<pre>{part}</pre>")
        await callback.message.answer(f"<pre>{chunk[-1]}</pre>", reply_markup=kb)
    else:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "exp:xlsx")
async def cb_xlsx(callback: CallbackQuery, session, user: User):
    """Haqiqiy Excel fayl (.xlsx) — rangli holat, filtr, xulosa varag'i."""
    if not (is_expert(user) or user.role == "admin"):
        await callback.answer("Ruxsat yo'q", show_alert=True); return
    from aiogram.types import BufferedInputFile
    from bot.services.reports import excel_file
    await callback.answer("📥 Excel tayyorlanmoqda…")
    try:
        data, name = await excel_file(session)
    except Exception as e:
        await callback.message.answer(f"⚠️ Excel yaratib bo'lmadi: {type(e).__name__}")
        return
    await callback.message.answer_document(
        BufferedInputFile(data, filename=name),
        caption=("📊 <b>Mavzular jadvali</b>\n\n"
                 "• <b>Mavzular</b> — 97 mavzu, rangli holat, filtr bilan\n"
                 "• <b>Xulosa</b> — umumiy ko'rsatkichlar\n\n"
                 "Excel yoki Google Sheets'da oching."),
    )


@router.message(Command("grafik"))
@router.message(F.text == "📊 Video grafigi")
async def show_matrix(message: Message, session, user: User):
    if not (is_expert(user) or user.role == "admin"):
        return
    text, kb = await _matrix_view(session, rollar.faol_fan(user))
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "exp:matrix")
async def cb_matrix(callback: CallbackQuery, session, user: User):
    if not (is_expert(user) or user.role == "admin"):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    text, kb = await _matrix_view(session, rollar.faol_fan(user))
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.message(Command("mavzular_holati"))
@router.message(F.text == "📋 Mavzular holati")
async def show_blocks(message: Message, session, user: User):
    if not (is_expert(user) or user.role == "admin"):
        return
    text, kb = await _blocks_view(session, rollar.faol_fan(user))
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "exp:blocks")
async def cb_blocks(callback: CallbackQuery, session, user: User):
    if not (is_expert(user) or user.role == "admin"):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    text, kb = await _blocks_view(session, rollar.faol_fan(user))
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


# ─────────────────────── ESKI DRILLDOWN → YANGI OQIMGA ───────────────────────
# Eski chatdagi eski "exp:blk:" tugmalari bosilsa ham yangi (usul turi) oqimga o'tadi.

@router.callback_query(F.data.startswith("exp:blk:"))
async def cb_block_topics_redirect(callback: CallbackQuery, session, user: User):
    if not (is_expert(user) or user.role == "admin"):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    from bot.handlers.expert_flow import cb_block  # yangi: Bo'lim → Mavzular
    await cb_block(callback, session, user)
