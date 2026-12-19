"""Sodda referal — kam sovg'a, asosan Zehan Coin."""
import logging
from datetime import datetime, timedelta
from aiogram import Router, F
from aiogram.types import (
    Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton,
)
from aiogram.filters import Command, CommandStart, CommandObject
from sqlalchemy import select, func, case

from bot.database import User, Referral

log = logging.getLogger(__name__)
router = Router()


# Sovg'alar (kam, lekin kifoya)
REWARDS = {
    "signup": 50,        # Yangi user ro'yxatdan o'tdi → +50 Zehan Coin
    "active": 200,       # Yangi user 10 ta test ishladi → +200 Zehan Coin
    "paid_bonus_days": 3,  # Yangi user premium oldi → 3 kun premium (bir martalik!)
}

MAX_REWARDED_REFERRALS_PER_MONTH = 5  # Max 5 ta paid referral oyiga (spam'ni oldini olish)


async def get_bot_username(bot) -> str:
    me = await bot.get_me()
    return me.username


@router.message(Command("ref"))
@router.message(Command("referral"))
async def cmd_ref(message: Message, session, user: User):
    bot_username = await get_bot_username(message.bot)
    ref_link = f"https://t.me/{bot_username}?start=ref_{user.tg_user_id}"

    # Statistika
    total_referred = (await session.execute(
        select(func.count()).select_from(Referral).where(Referral.referrer_id == user.id)
    )).scalar() or 0

    paid_referred = (await session.execute(
        select(func.count()).select_from(Referral).where(
            Referral.referrer_id == user.id,
            Referral.referred_paid == True,
        )
    )).scalar() or 0

    total_xp_earned = (await session.execute(
        select(func.coalesce(func.sum(Referral.referrer_xp_given), 0)).where(
            Referral.referrer_id == user.id
        )
    )).scalar() or 0

    total_days = (await session.execute(
        select(func.coalesce(func.sum(Referral.bonus_days_given), 0)).where(
            Referral.referrer_id == user.id
        )
    )).scalar() or 0

    text = (
        f"🎁 <b>DO'STLARNI CHAQIRING</b>\n\n"
        f"🔗 <b>Sizning linkingiz:</b>\n<code>{ref_link}</code>\n\n"
        f"💰 <b>Mukofotlar:</b>\n"
        f"  • Do'st ro'yxatdan o'tsa: +{REWARDS['signup']} Zehan Coin\n"
        f"  • Do'st 10 test ishlasa: +{REWARDS['active']} Zehan Coin\n"
        f"  • Do'st Premium olsa: +{REWARDS['paid_bonus_days']} kun bepul Premium\n\n"
        f"📊 <b>Sizning statistika:</b>\n"
        f"  • Chaqirilgan: <b>{total_referred}</b>\n"
        f"  • Premium olganlar: <b>{paid_referred}</b>\n"
        f"  • Olingan Zehan Coin: <b>{total_xp_earned}</b>\n"
        f"  • Bonus kunlar: <b>{total_days}</b>\n"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="📤 Linkni ulashish",
            switch_inline_query=f"Salom! Men Uzzehn'da o'qiyman — AI adaptiv o'quv platformasi. Sen ham qo'shilasanmi? {ref_link}"
        )],
        [InlineKeyboardButton(text="🏆 Top chaqiruvchilar", callback_data="ref:leaderboard")],
        [InlineKeyboardButton(text="\U0001F3E0 Bosh menyu", callback_data="menu:home")],
    ])
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "ref:leaderboard")
async def ref_leaderboard(callback: CallbackQuery, session, user: User):
    # Top 10 chaqiruvchilar
    rows = (await session.execute(
        select(
            Referral.referrer_id,
            func.count().label("total"),
            func.sum(case((Referral.referred_paid == True, 1), else_=0)).label("paid"),
        )
        .group_by(Referral.referrer_id)
        .order_by(func.count().desc())
        .limit(10)
    )).all()

    text = "🏆 <b>TOP CHAQIRUVCHILAR</b>\n\n"

    if not rows:
        text += "Hozircha hech kim do'st chaqirmagan.\nSiz birinchi bo'lishingiz mumkin! /ref"
    else:
        medals = ["🥇", "🥈", "🥉"]
        for i, (uid, total, paid) in enumerate(rows):
            u = (await session.execute(select(User).where(User.id == uid))).scalar_one_or_none()
            if not u:
                continue
            medal = medals[i] if i < 3 else f"{i+1}."
            paid_count = int(paid) if paid else 0
            text += f"{medal} <b>{u.first_name}</b> — {total} chaqirgan ({paid_count} premium)\n"

    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="ref:back")],
    ]))
    await callback.answer()


@router.callback_query(F.data == "ref:back")
async def ref_back(callback: CallbackQuery, session, user: User):
    await callback.message.delete()
    await cmd_ref(callback.message, session, user)
    await callback.answer()


# ==================== Deep-link bilan kirish ====================

@router.message(CommandStart(deep_link=True, magic=F.args.startswith("ref_")))
async def referral_deep_link(message: Message, command: CommandObject, session, user: User):
    """Yangi user ref_XXXXXX deep-link bilan kirsa (faqat ref_ prefiksi)."""
    arg = command.args or ""
    if not arg.startswith("ref_"):
        return  # not a ref link

    try:
        referrer_tg_id = int(arg.split("_", 1)[1])
    except ValueError:
        return

    if referrer_tg_id == user.tg_user_id:
        return  # o'z linkini bossa, hech narsa qilmaymiz

    referrer = (await session.execute(
        select(User).where(User.tg_user_id == referrer_tg_id)
    )).scalar_one_or_none()

    if not referrer:
        return

    # Allaqachon referallaganmi
    existing = (await session.execute(
        select(Referral).where(Referral.referred_id == user.id)
    )).scalar_one_or_none()

    if existing:
        return  # bu user allaqachon biror referrerga tegishli

    # Yangi referral yaratish
    ref = Referral(
        referrer_id=referrer.id,
        referred_id=user.id,
        referrer_xp_given=REWARDS["signup"],
    )
    session.add(ref)

    # Referrer'ga Zehan Coin
    referrer.xp += REWARDS["signup"]

    # User'da ham
    user.referrer_id = referrer.id

    await session.commit()

    # Referrer'ga xabar
    friend_name = user.first_name or "Do'st"
    try:
        await message.bot.send_message(
            referrer.tg_user_id,
            f"🎉 <b>Yangi do'st qo'shildi!</b>\n\n"
            f"👤 {friend_name} sizning linkingiz orqali keldi.\n"
            f"💎 Sizga <b>+{REWARDS['signup']} Zehan Coin</b> qo'shildi.\n\n"
            f"💡 U 10 ta test ishlasa — yana +{REWARDS['active']} Zehan Coin\n"
            f"💎 Premium olsa — sizga {REWARDS['paid_bonus_days']} kun bepul Premium"
        )
    except Exception as e:
        log.warning(f"Referral notify failed: {e}")


# ==================== Reward chaqirgan funksiyalar ====================

async def maybe_reward_active(session, user: User):
    """User 10+ test ishlaganda chaqirgan'ga Zehan Coin berish."""
    if user.total_tests < 10:
        return

    ref = (await session.execute(
        select(Referral).where(
            Referral.referred_id == user.id,
            Referral.referrer_xp_given < REWARDS["signup"] + REWARDS["active"],
        )
    )).scalar_one_or_none()

    if not ref:
        return

    referrer = (await session.execute(select(User).where(User.id == ref.referrer_id))).scalar_one_or_none()
    if not referrer:
        return

    referrer.xp += REWARDS["active"]
    ref.referrer_xp_given += REWARDS["active"]
    await session.commit()

    # ChAQIRGAN'ga xabar
    try:
        from aiogram import Bot
        # Bot accessdan beruvchini topish kerak — bu chaqirilgan joydan keladi
    except Exception:
        pass


async def maybe_reward_premium(bot, session, user: User):
    """User premium olganda chaqirgan'ga bonus."""
    ref = (await session.execute(
        select(Referral).where(
            Referral.referred_id == user.id,
            Referral.referred_paid == False,
        )
    )).scalar_one_or_none()

    if not ref:
        return

    # Oyiga 5 ta paid referral cheklov (spam'ni oldini olish)
    month_ago = datetime.utcnow() - timedelta(days=30)
    paid_this_month = (await session.execute(
        select(func.count()).select_from(Referral).where(
            Referral.referrer_id == ref.referrer_id,
            Referral.referred_paid == True,
            Referral.created_at >= month_ago,
        )
    )).scalar() or 0

    if paid_this_month >= 5:
        ref.referred_paid = True  # belgilab qo'yamiz, lekin bonus yo'q
        await session.commit()
        return

    referrer = (await session.execute(select(User).where(User.id == ref.referrer_id))).scalar_one_or_none()
    if not referrer:
        return

    # 3 kun premium bonus
    bonus_days = REWARDS["paid_bonus_days"]
    if referrer.premium_until and referrer.premium_until > datetime.utcnow():
        referrer.premium_until = referrer.premium_until + timedelta(days=bonus_days)
    else:
        referrer.premium_until = datetime.utcnow() + timedelta(days=bonus_days)
        if referrer.role == "free":
            referrer.role = "premium"

    ref.referred_paid = True
    ref.bonus_days_given = bonus_days
    await session.commit()

    try:
        await bot.send_message(
            referrer.tg_user_id,
            f"🎁 <b>Sizning do'stingiz Premium oldi!</b>\n\n"
            f"👤 {user.first_name}\n"
            f"💎 Sizga <b>{bonus_days} kun bepul Premium</b> qo'shildi.\n\n"
            f"Davom eting → /ref"
        )
    except Exception:
        pass
