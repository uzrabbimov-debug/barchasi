"""🩺 Kino nazorati va kino kartasi (19.12.2026).

Admin bitta joydan: buzilgan va nomsiz kinolarni ko'radi, nomini tuzatadi,
pulli/tekinni almashtiradi, faylni kodni saqlagan holda yangilaydi va
kanal posti uchun tayyor havola oladi.
"""
import json
import logging
from datetime import datetime, timedelta
from html import escape

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from database.db import db
from keyboards.admin_kb import BTN_HEALTH, BTN_USER_VIEW, admin_basic_kb, admin_main_kb
from services import health
from utils.categories import category_label, detect_category
from utils.misc import clean_caption, extract_file, is_valid_code, normalize_code
from utils.roles import is_admin, is_super_admin
from utils.titles import display_title

logger = logging.getLogger(__name__)
router = Router()

_bot_username: dict[str, str] = {}


class MovieEditState(StatesGroup):
    title = State()
    part = State()
    file = State()
    poster = State()


def _kb_for(user_id: int):
    return admin_main_kb() if is_super_admin(user_id) else admin_basic_kb()


async def _username(bot: Bot) -> str:
    if "u" not in _bot_username:
        _bot_username["u"] = (await bot.get_me()).username or ""
    return _bot_username["u"]


def movie_card_kb(movie: dict) -> InlineKeyboardMarkup:
    code = movie["code"]
    paid = bool(movie.get("paid"))
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Nomini o‘zgartirish", callback_data=f"x:t:{code}"),
         InlineKeyboardButton(text="🆓 Tekin qilish" if paid else "💎 Pulli qilish", callback_data=f"x:p:{code}")],
        [InlineKeyboardButton(text="♻️ Faylni almashtirish", callback_data=f"x:f:{code}")],
        [InlineKeyboardButton(text="📣 Kanal posti", callback_data=f"x:post:{code}"),
         InlineKeyboardButton(text="🔗 Havola", callback_data=f"x:l:{code}")],
        [InlineKeyboardButton(text="🗑 O‘chirish", callback_data=f"a:d:{code}")],
    ])


async def movie_card_text(movie: dict) -> str:
    code = movie["code"]
    parts = await db.get_movie_parts_full(code)
    broken_parts = [p["part_number"] for p in parts if p.get("broken")]
    rating = (await db.get_rating_stats()).get(code)
    status = "⚠️ <b>Fayl buzilgan</b> — foydalanuvchilarga ko‘rinmaydi" if movie.get("broken") else "✅ Ishlayapti"
    lines = [
        f"🎬 <b>{escape(display_title(movie))}</b>",
        f"🔑 Kod: <code>{code}</code>",
        f"📂 {category_label(movie.get('category') or 'other')} · {'💎 Pulli' if movie.get('paid') else '🆓 Tekin'}",
        f"👁 Ko‘rishlar: <b>{movie.get('views', 0)}</b>"
        + (f" · ⭐ {rating[0]:.1f} ({rating[1]} baho)" if rating else ""),
        f"📺 Qismlar: <b>{len(parts) or 1}</b>"
        + (f" · ⚠️ buzilgan: {', '.join(map(str, broken_parts[:15]))}{'…' if len(broken_parts) > 15 else ''}" if broken_parts else ""),
        f"🩺 {status}",
        f"🕒 Qo‘shilgan: {movie.get('created_at') or '—'}",
    ]
    if not (movie.get("title") or "").strip():
        lines.append("📝 <i>Nomi yo‘q — qidiruvda topilmaydi. Nom bering.</i>")
    return "\n".join(lines)


async def _show_card(target: Message, code: str, edit: bool = False) -> None:
    movie = await db.get_movie_by_code(code)
    if not movie:
        await target.answer(f"❌ <code>{escape(code)}</code> topilmadi.")
        return
    text = await movie_card_text(movie)
    if edit:
        try:
            await target.edit_text(text, reply_markup=movie_card_kb(movie))
            return
        except Exception:
            pass
    await target.answer(text, reply_markup=movie_card_kb(movie))


async def _panel_text() -> str:
    total = await db.count_movies()
    broken = await db.get_broken_movies()
    parts = await db.get_broken_parts_summary()
    untitled = await db.get_untitled_movies()
    now = datetime.now()
    act = [await db.count_active_since((now - timedelta(days=d)).strftime("%Y-%m-%d %H:%M:%S")) for d in (1, 7, 30)]
    last = await db.get_setting("health_last")
    try:
        last = json.loads(last) if last else None
    except Exception:
        last = None
    lines = [
        "🩺 <b>Kino nazorati</b>",
        "",
        f"🎬 Kinolar: <b>{total}</b> · ✅ ishlaydi: <b>{total - len(broken)}</b> · ⚠️ buzilgan: <b>{len(broken)}</b>",
    ]
    if parts:
        lines.append(f"📺 Buzilgan qismlar: <b>{sum(len(v) for v in parts.values())}</b> ({len(parts)} ta serialda)")
    lines.append(f"📝 Nomsiz kinolar: <b>{len(untitled)}</b>")
    lines.append(f"👥 Faol foydalanuvchilar: 24 soat — <b>{act[0]}</b> · 7 kun — <b>{act[1]}</b> · 30 kun — <b>{act[2]}</b>")
    from services import referral
    ref_total, ref_days = await referral.totals()
    lines.append(f"🎁 Referal: <b>{ref_total}</b> ta do‘st qo‘shildi · <b>{ref_days}</b> kun Premium berildi")
    if last:
        lines.append(f"🕒 Oxirgi tekshiruv: {last.get('at')} (har kuni avtomatik)")
    lines.append("\nKinoni bosing — karta ochiladi 👇")
    return "\n".join(lines)


async def _panel_kb() -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="🔄 Hozir tekshirish", callback_data="x:run")]]
    seen = set()
    for m in (await db.get_broken_movies())[:20]:
        seen.add(m["code"])
        rows.append([InlineKeyboardButton(text=f"⚠️ {m['code']} · {display_title(m, 30)}", callback_data=f"x:c:{m['code']}")])
    for code, nums in list((await db.get_broken_parts_summary()).items())[:10]:
        if code not in seen:
            seen.add(code)
            rows.append([InlineKeyboardButton(text=f"📺 {code} · {len(nums)} qism buzilgan", callback_data=f"x:c:{code}")])
    for m in (await db.get_untitled_movies())[:20]:
        if m["code"] not in seen:
            rows.append([InlineKeyboardButton(text=f"📝 {m['code']} · nom berish", callback_data=f"x:c:{m['code']}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.message(F.text == BTN_HEALTH)
async def health_panel(message: Message, state: FSMContext) -> None:
    if not await is_admin(message.from_user.id):
        return
    await state.clear()
    await message.answer(await _panel_text(), reply_markup=await _panel_kb())


@router.callback_query(F.data == "x:run")
async def health_run(callback: CallbackQuery, bot: Bot) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    if health.is_running():
        await callback.answer("⏳ Tekshiruv allaqachon ketyapti", show_alert=True)
        return
    await callback.answer("Tekshiruv boshlandi")
    wait = await callback.message.answer("⏳ Barcha fayllar tekshirilmoqda… (2–4 daqiqa)")
    rep = await health.run_check(bot)
    try:
        await wait.delete()
    except Exception:
        pass
    await callback.message.answer(health.format_report(rep), reply_markup=await _panel_kb())


@router.callback_query(F.data.startswith("x:c:"))
async def card_open(callback: CallbackQuery) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await callback.answer()
    await _show_card(callback.message, callback.data.split(":", 2)[2])


@router.callback_query(F.data.startswith("x:p:"))
async def card_toggle_paid(callback: CallbackQuery) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    code = callback.data.split(":", 2)[2]
    movie = await db.get_movie_by_code(code)
    if not movie:
        await callback.answer("Topilmadi", show_alert=True)
        return
    await db.set_movie_paid(code, not movie.get("paid"))
    await callback.answer("💎 Pulli qilindi" if not movie.get("paid") else "🆓 Tekin qilindi")
    await _show_card(callback.message, code, edit=True)


@router.callback_query(F.data.startswith("x:t:"))
async def card_title_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    code = callback.data.split(":", 2)[2]
    await state.set_state(MovieEditState.title)
    await state.update_data(edit_code=code)
    await callback.answer()
    await callback.message.answer(
        f"✏️ <code>{code}</code> uchun yangi nomni yuboring.\n\n"
        "Masalan: <code>Vikinglar 1-qism</code> yoki kanal postidagi to‘liq izoh.\n"
        "Bekor qilish: /cancel"
    )


@router.message(MovieEditState.title, F.text)
async def card_title_save(message: Message, state: FSMContext) -> None:
    if not await is_admin(message.from_user.id):
        return
    data = await state.get_data()
    code = data.get("edit_code")
    if message.text.startswith("/") or message.text.startswith("🏠"):
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=_kb_for(message.from_user.id))
        return
    title = clean_caption(message.text)
    if not title:
        await message.answer("❗ Nom bo‘sh bo‘lib qoldi. Qaytadan yozing yoki /cancel.")
        return
    category = detect_category(message.text)
    await db.update_movie_title(code, title, None if category == "other" else category)
    await state.clear()
    await message.answer("✅ Nom saqlandi — endi qidiruvda ham topiladi.", reply_markup=_kb_for(message.from_user.id))
    await _show_card(message, code)


@router.callback_query(F.data.startswith("x:f:"))
async def card_file_prompt(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    code = callback.data.split(":", 2)[2]
    parts = await db.get_movie_parts_full(code)
    await state.update_data(edit_code=code, edit_part=None)
    await callback.answer()
    if len(parts) > 1:
        broken = [p["part_number"] for p in parts if p.get("broken")]
        hint = f"\n⚠️ Buzilgan qismlar: {', '.join(map(str, broken[:30]))}" if broken else ""
        await state.set_state(MovieEditState.part)
        await callback.message.answer(
            f"📺 <code>{code}</code> — {len(parts)} qismli. Qaysi qism faylini almashtiramiz?\n"
            f"Raqamini yuboring (1–{len(parts)}).{hint}\nBekor qilish: /cancel"
        )
        return
    await state.set_state(MovieEditState.file)
    await callback.message.answer(
        f"♻️ <code>{code}</code> uchun yangi <b>video yoki document</b> yuboring.\n"
        "Kod, nom, ko‘rishlar va baholar saqlanadi. Bekor qilish: /cancel"
    )


@router.message(MovieEditState.part, F.text)
async def card_file_part(message: Message, state: FSMContext) -> None:
    if not await is_admin(message.from_user.id):
        return
    if message.text.startswith("/") or message.text.startswith("🏠"):
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=_kb_for(message.from_user.id))
        return
    data = await state.get_data()
    parts = await db.get_movie_parts_full(data.get("edit_code"))
    try:
        num = int(message.text.strip())
    except ValueError:
        num = 0
    if not 1 <= num <= len(parts):
        await message.answer(f"❗ 1 dan {len(parts)} gacha raqam yuboring.")
        return
    await state.update_data(edit_part=num)
    await state.set_state(MovieEditState.file)
    await message.answer(f"♻️ Endi <b>{num}-qism</b> uchun yangi video yoki document yuboring.")


@router.message(MovieEditState.file, F.video | F.document)
async def card_file_save(message: Message, state: FSMContext) -> None:
    if not await is_admin(message.from_user.id):
        return
    file_id, file_type = extract_file(message)
    data = await state.get_data()
    code, part = data.get("edit_code"), data.get("edit_part")
    await state.clear()
    if not file_id or not code:
        await message.answer("❌ Sessiya yo‘qoldi. Qaytadan urinib ko‘ring.", reply_markup=_kb_for(message.from_user.id))
        return
    if part:
        await db.replace_part_file(code, part, file_id, file_type)
        done = f"✅ <code>{code}</code> — {part}-qism fayli yangilandi."
    else:
        await db.replace_movie_file(code, file_id, file_type)
        done = f"✅ <code>{code}</code> fayli yangilandi. Kino yana foydalanuvchilarga ko‘rinadi."
    logger.info("Movie file replaced: %s part=%s by %s", code, part, message.from_user.id)
    await message.answer(done, reply_markup=_kb_for(message.from_user.id))
    await _show_card(message, code)


@router.message(MovieEditState.file)
async def card_file_invalid(message: Message, state: FSMContext) -> None:
    if message.text and (message.text.startswith("/") or message.text.startswith("🏠")):
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=_kb_for(message.from_user.id))
        return
    await message.answer("❗ Video yoki document fayl yuboring (yoki /cancel).")


@router.callback_query(F.data.startswith("x:l:"))
async def card_link(callback: CallbackQuery, bot: Bot) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    code = callback.data.split(":", 2)[2]
    movie = await db.get_movie_by_code(code)
    if not movie:
        await callback.answer("Topilmadi", show_alert=True)
        return
    await callback.answer()
    link = f"https://t.me/{await _username(bot)}?start={code}"
    title = escape(display_title(movie))
    await callback.message.answer(
        "🔗 <b>Havola</b> — bosgan odamga kino darhol ochiladi:\n"
        f"<code>{link}</code>\n\n"
        "📋 <b>Kanal uchun tayyor post</b> (nusxa oling):\n\n"
        f"<code>🎬 {title}\n🇺🇿 O‘zbek tilida\n\n▶️ Ko‘rish: {link}\n🔑 Kod: {code}</code>",
        disable_web_page_preview=True,
    )


@router.message(F.text.regexp(r"^/k(ino)?\s+\S+"))
async def card_by_command(message: Message) -> None:
    """Admin tezkor: /k K1234 — kino kartasini ochadi."""
    if not await is_admin(message.from_user.id):
        return
    code = normalize_code(message.text.split(maxsplit=1)[1])
    if not is_valid_code(code):
        await message.answer("❗ Kod noto‘g‘ri. Masalan: /k K1234")
        return
    await _show_card(message, code)


@router.message(F.text.regexp(r"^/hafta$"))
async def weekly_now(message: Message) -> None:
    """Haftalik hisobotni hozir ko'rish (snapshot o'zgarmaydi)."""
    if not await is_admin(message.from_user.id):
        return
    from services.weekly import build_report
    await message.answer(await build_report())


@router.message(F.text == BTN_USER_VIEW)
async def user_view(message: Message, state: FSMContext) -> None:
    """Admin botni oddiy foydalanuvchi ko'zi bilan ko'radi. Qaytish: /admin."""
    if not await is_admin(message.from_user.id):
        return
    await state.clear()
    from handlers.start import main_menu_text
    from keyboards.user_kb import user_main_kb
    await message.answer(
        main_menu_text(message.from_user.full_name) + "\n\n🛠 <i>Admin panelga qaytish: /admin</i>",
        reply_markup=user_main_kb(),
    )


async def _post_parts(bot: Bot, code: str) -> tuple[str, InlineKeyboardMarkup] | None:
    """Kanal uchun tayyor post: matn + «Kinoni ko'rish» tugmasi (deep link)."""
    movie = await db.get_movie_by_code(code)
    if not movie:
        return None
    parts = await db.get_movie_parts_full(code)
    rating = (await db.get_rating_stats()).get(code)
    lines = [f"🎬 <b>{escape(display_title(movie))}</b>", ""]
    lines.append("🇺🇿 O‘zbek tilida" + (f" · {len(parts)} qism" if len(parts) > 1 else ""))
    lines.append(f"📂 {category_label(movie.get('category') or 'other')}")
    if rating and rating[1] >= 3:
        lines.append(f"⭐ {rating[0]:.1f} ({rating[1]} baho)")
    if movie.get("paid"):
        lines.append("💎 Premium")
    lines += ["", "▶️ Ko‘rish uchun pastdagi tugmani bosing", f"🔑 Kod: <code>{code}</code>"]
    link = f"https://t.me/{await _username(bot)}?start={code}"
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="▶️ Kinoni ko‘rish", url=link)]])
    return "\n".join(lines), kb


@router.callback_query(F.data.startswith("x:post:"))
async def post_start(callback: CallbackQuery, state: FSMContext) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    code = callback.data.split(":", 2)[2]
    await state.set_state(MovieEditState.poster)
    await state.update_data(edit_code=code)
    await callback.answer()
    await callback.message.answer(
        f"📣 <code>{code}</code> uchun kanal posti.\n\n"
        "🖼 Kino posterini (rasm) yuboring — post rasmli chiqadi.\n"
        "Rasm bo‘lmasa, pastdagi tugmani bosing.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="⏭ Rasmsiz post", callback_data=f"x:postnp:{code}")
        ]]),
    )


async def _send_post_preview(target: Message, bot: Bot, code: str, photo_id: str | None) -> None:
    built = await _post_parts(bot, code)
    if not built:
        await target.answer("❌ Kino topilmadi.")
        return
    text, kb = built
    if photo_id:
        await target.answer_photo(photo_id, caption=text, reply_markup=kb)
    else:
        await target.answer(text, reply_markup=kb, disable_web_page_preview=True)
    await target.answer(
        "👆 Post tayyor. Uni kanalga <b>forward</b> qiling — «Kinoni ko‘rish» tugmasi saqlanadi.\n"
        "Bosgan odamga kino botda darhol ochiladi."
    )


@router.message(MovieEditState.poster, F.photo)
async def post_photo(message: Message, state: FSMContext, bot: Bot) -> None:
    if not await is_admin(message.from_user.id):
        return
    code = (await state.get_data()).get("edit_code")
    await state.clear()
    await _send_post_preview(message, bot, code, message.photo[-1].file_id)


@router.callback_query(F.data.startswith("x:postnp:"))
async def post_no_photo(callback: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if not await is_admin(callback.from_user.id):
        await callback.answer("⛔ Ruxsat yo‘q", show_alert=True)
        return
    await state.clear()
    await callback.answer()
    await _send_post_preview(callback.message, bot, callback.data.split(":", 2)[2], None)


@router.message(MovieEditState.poster)
async def post_photo_invalid(message: Message, state: FSMContext) -> None:
    if message.text and (message.text.startswith("/") or message.text.startswith("🏠")):
        await state.clear()
        await message.answer("Bekor qilindi.", reply_markup=_kb_for(message.from_user.id))
        return
    await message.answer("🖼 Rasm yuboring yoki «⏭ Rasmsiz post» tugmasini bosing.")
