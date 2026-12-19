"""Admin: kurs sotib olganlarga ID orqali ruxsat berish.

  /kurs <tg_id> [oy]   — kurs ruxsati (default 12 oy) → videolar ochiladi
  /kurs_off <tg_id>    — ruxsatni bekor qilish
  /kurs_kim            — kurs a'zolari ro'yxati

Ruxsat berilgach, o'quvchiga xabar boradi va u darhol
"Darajamni aniqlash" (diagnostika) testiga taklif qilinadi.
"""
from datetime import datetime, timedelta
from html import escape as _h

from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from sqlalchemy import select

from bot.database import User

router = Router()

DEFAULT_MONTHS = 12


def _admin(user: User) -> bool:
    return user.role == "admin"


@router.message(Command("kurs"))
async def cmd_kurs(message: Message, session, user: User):
    if not _admin(user):
        return

    args = message.text.split()
    if len(args) < 2:
        await message.answer(
            "🎓 <b>Kurs ruxsatini berish</b>\n\n"
            "<code>/kurs USER_ID</code> — 12 oy, fan tugmadan tanlanadi\n"
            "<code>/kurs USER_ID 6</code> — 6 oyga\n"
            "<code>/kurs USER_ID 6 fizika</code> — fan bilan, darrov\n\n"
            "Misol: <code>/kurs 8309493312 12 fizika</code>\n\n"
            "ℹ️ Foydalanuvchi avval botga /start yuborgan bo'lishi kerak.\n"
            "Boshqa: /kurs_off · /kurs_kim"
        )
        return

    try:
        tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ User ID raqam bo'lishi kerak.")
        return

    months = DEFAULT_MONTHS
    if len(args) > 2:
        try:
            months = max(1, int(args[2]))
        except ValueError:
            await message.answer("❌ Oy soni raqam bo'lishi kerak.")
            return

    target = (await session.execute(
        select(User).where(User.tg_user_id == tg_id)
    )).scalar_one_or_none()
    if not target:
        await message.answer(
            f"❌ ID <code>{tg_id}</code> topilmadi.\n"
            "Foydalanuvchi avval botga <b>/start</b> yuborishi kerak."
        )
        return

    # Fan buyruqda ko'rsatilmagan bo'lsa — SO'RALADI. Ilgari bu yerda
    # admin turgan fan jimgina olinardi: kun bo'yi bir fanda ishlagan
    # admin boshqa fan o'quvchisiga premium berganda obuna noto'g'ri
    # fanga yozilardi va o'quvchi test ishlaganda «bepul rejim»
    # xabarini ko'rardi (05.09.2026 shikoyati).
    from bot.handlers.admin_grant import fan_idsi, fan_tugmalari

    if len(args) > 3:
        fan_id = await fan_idsi(session, args[3])
        if fan_id is None:
            await message.answer(
                f"❌ Fan topilmadi: <code>{_h(args[3])}</code>\n"
                "Masalan: <code>fizika</code>, <code>tarix</code>.")
            return
    else:
        await message.answer(
            f"👤 {_h(target.first_name or '—')} (<code>{tg_id}</code>)\n"
            f"🎓 Muddat: <b>{months} oy</b>\n\n"
            f"📚 <b>Qaysi fanga ochilsin?</b>",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=await fan_tugmalari(
                    session, f"kurs:{tg_id}:{months}")))
        return

    await _kurs_ochish(message, session, target, months, fan_id)


@router.callback_query(F.data.startswith("kurs:"))
async def cb_kurs_fan(callback, session, user: User):
    """Fan tugmasi bosildi — `kurs:<tg_id>:<oy>:<fan_id>`."""
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    qismlar = callback.data.split(":")
    if len(qismlar) != 4:
        await callback.answer("Noto'g'ri buyruq", show_alert=True)
        return

    tg_id, months, fan_id = int(qismlar[1]), int(qismlar[2]), int(qismlar[3])
    target = (await session.execute(
        select(User).where(User.tg_user_id == tg_id))).scalar_one_or_none()
    if not target:
        await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
        return

    await _kurs_ochish(callback.message, session, target, months,
                       fan_id or None)
    await callback.answer("✅ Berildi")


async def _kurs_ochish(message: Message, session, target: User,
                       months: int, fan_id):
    tg_id = target.tg_user_id

    # Mavjud muddat tugamagan bo'lsa — ustiga qo'shamiz
    now = datetime.utcnow()
    base = target.premium_until if (target.premium_until and target.premium_until > now) else now
    target.premium_until = base + timedelta(days=30 * months)
    # Fan ANIQ uzatiladi (tugma yoki buyruq argumenti). Uzaytirishda
    # fan o'zgarmaydi: o'quvchi to'lagan fani qo'ldan ketmasin.
    uzaytirish = base > now
    if not uzaytirish:
        target.premium_subject_id = fan_id
    if target.role == "free":
        target.role = "premium"
    await session.commit()

    until = target.premium_until.strftime("%d.%m.%Y")
    from bot.handlers.admin_grant import _fan_nomi

    fan_nomi = await _fan_nomi(session, target.premium_subject_id)
    await message.answer(
        f"✅ <b>Kurs ruxsati berildi</b>\n\n"
        f"👤 {_h(target.first_name or '—')} (<code>{tg_id}</code>)\n"
        f"🎓 Muddat: <b>{months} oy</b> → <b>{until}</b> gacha\n"
        f"📚 Fan: <b>{fan_nomi}</b>\n\n"
        f"Foydalanuvchiga xabar yuborildi."
    )

    # O'quvchiga xabar + darhol daraja aniqlashga taklif
    try:
        await message.bot.send_message(
            tg_id,
            "🎉 <b>Tabriklaymiz! Kursga qabul qilindingiz</b>\n\n"
            f"📚 Fan: <b>{_h(fan_nomi)}</b>\n"
            f"🎓 Amal qiladi: <b>{until}</b> gacha\n\n"
            "Endi siz uchun ochiq:\n"
            "🎬 Mutaxassis video darslari\n"
            "💡 «Tushunmadim» — qisqa video tushuntirish\n"
            "🎯 Adaptiv dastur: video → test → 80% → keyingi mavzu\n"
            "🆘 Qiynalsangiz — ustoz bog'lanadi\n\n"
            "<b>Birinchi qadam:</b> darajangizni aniqlaymiz — qaysi mavzudan "
            "boshlashingizni aniq aytaman 👇",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🎯 Darajamni aniqlash", callback_data="plc:intro")],
            ]),
        )
    except Exception:
        await message.answer("⚠️ Foydalanuvchiga xabar yuborilmadi (botni bloklagan bo'lishi mumkin).")


@router.message(Command("kurs_off"))
async def cmd_kurs_off(message: Message, session, user: User):
    if not _admin(user):
        return
    args = message.text.split()
    if len(args) < 2:
        await message.answer("Foydalanish: <code>/kurs_off USER_ID</code>")
        return
    try:
        tg_id = int(args[1])
    except ValueError:
        await message.answer("❌ ID raqam bo'lishi kerak.")
        return

    target = (await session.execute(
        select(User).where(User.tg_user_id == tg_id)
    )).scalar_one_or_none()
    if not target:
        await message.answer(f"❌ ID <code>{tg_id}</code> topilmadi.")
        return

    target.premium_until = None
    if target.role == "premium":
        target.role = "free"
    await session.commit()
    await message.answer(f"🚫 Kurs ruxsati bekor qilindi: <code>{tg_id}</code>")


@router.message(Command("kurs_kim"))
async def cmd_kurs_kim(message: Message, session, user: User):
    if not _admin(user):
        return
    now = datetime.utcnow()
    rows = (await session.execute(
        select(User).where(User.premium_until > now).order_by(User.premium_until)
    )).scalars().all()
    if not rows:
        await message.answer("📋 Hozircha kurs a'zolari yo'q.")
        return
    lines = [f"🎓 <b>Kurs a'zolari — {len(rows)} ta</b>\n"]
    for u in rows[:40]:
        uname = f"@{u.tg_username}" if u.tg_username else "—"
        lines.append(
            f"• {_h(u.first_name or '—')} {_h(uname)} · <code>{u.tg_user_id}</code> → "
            f"{u.premium_until.strftime('%d.%m.%Y')}"
        )
    if len(rows) > 40:
        lines.append(f"\n… va yana {len(rows)-40} ta")
    await message.answer("\n".join(lines))
