import re
from html import escape as _h

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, CommandStart, CommandObject
from aiogram.fsm.context import FSMContext

from bot import matnlar
from bot.services.subject import joriy_fan
from bot.database import User
from bot.keyboards import (
    main_menu, more_menu, language_keyboard, goal_keyboard, age_keyboard,
    start_placement_kb, open_webapp_button, premium_packages_kb,
    topics_keyboard, ai_menu_kb
)
from bot.states import Onboarding
from bot.services.test_engine import is_premium, get_user_stats
from bot.config import settings
from sqlalchemy import select, func
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from bot.database import Topic, Test, Subject


async def _menu_for(session, user: User):
    """User uchun bosh menyu — joriy fan nomi bilan."""
    sid = getattr(user, "current_subject_id", 1) or 1
    s = (await session.execute(select(Subject).where(Subject.id == sid))).scalar_one_or_none()
    name = s.name_uz_lat if s else "Matematika"
    menyu = main_menu(is_premium(user), subject_name=name,
                      tg_user_id=user.tg_user_id)

    # Xodimlarga qo'shimcha tugma: admin bo'limlari buyruq yozmasdan
    # ochilsin. Oddiy o'quvchida bu tugma umuman ko'rinmaydi.
    from bot.services import rollar as _r

    if (_r.mutaxassis_mi(user) or _r.admin_mi(user)
            or _r.video_yuklay_oladi(user)):
        from aiogram.types import KeyboardButton

        menyu.keyboard.insert(0, [KeyboardButton(text="👑 Admin")])
    return menyu

router = Router()

# Ikki xizmat tanlovi — asosiy ekranda ham, «orqaga» da ham aynan shu
# matn turadi. Ilgari ikki joyda ikki xil yozilgan edi.
XIZMATLAR_MATNI = (
    "🛍 <b>Ikki yo'l bor</b>\n\n"
    "💎 <b>Premium</b> — bot ichida cheksiz mashq, tutor va to'liq yechimlar.\n"
    "🎓 <b>Milliy Sertifikat kursi</b> — yopiq guruh, video darslar va mutaxassis nazorati.\n\n"
    "Qaysi biri haqida gaplashamiz?"
)



WELCOME_TEXT = (
    "🧠 <b>UZZEHN</b> — o'rganishning xotirjam yo'li\n"
    "<i>uzzehn.uz · @uzzehn_bot</i>\n\n"
    "Milliy Sertifikat va DTM'ga aniq yo'l: sinov testi → video dars → "
    "mashq → natija.\n\n"
    "Tilni tanlang 👇"
)

# Reklama havolasi (Manager: src_ig_<fan>_<id>, src_tga_<fan>_<id>) — yangi o'quvchiga shu fan taklif qilinadi.
REKLAMA_FANLAR = {"tarix": "🏛 Tarix", "fizika": "⚡ Fizika", "matematika": "📐 Matematika",
                  "geografiya": "🌍 Geografiya", "biologiya": "🧬 Biologiya"}


def _reklama_fan(arg: str):
    m = re.fullmatch(r"src_(?:ig|tga)_([a-z]+)_\d+", arg or "")
    return m.group(1) if m and m.group(1) in REKLAMA_FANLAR else None


@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, state: FSMContext, session, user: User):
    await state.clear()

    # ── MUTAXASSIS paneli (faqat video joylash) ──
    from bot.services import rollar as _rollar

    if _rollar.rol(user) == _rollar.VIDEO:
        from bot.handlers.expert_panel import expert_menu, _blocks_view
        await message.answer(
            f"🎬 <b>Mutaxassis paneli</b>\n\n"
            f"Assalomu alaykum, {_h(user.first_name or 'ustoz')}!\n\n"
            "Sizning vazifangiz — mavzularga <b>video dars</b> joylash:\n"
            "• <b>Katta video</b> — mavzu boshidagi asosiy dars\n"
            "• <b>Qisqa video</b> — «Tushunmadim» bosilganda chiqadi\n\n"
            "Quyidan boshlang 👇",
            reply_markup=expert_menu(),
        )
        # Faqat o'z fani: video admin boshqa fan mavzularini ko'rmasin.
        from bot.services import rollar as _rl

        text, kb = await _blocks_view(session, _rl.faol_fan(user))
        await message.answer(text, reply_markup=kb)
        return

    # ── MUTAXASSIS paneli (faqat tahlil) ──
    #
    # Ilgari mutaxassis /start bosganda oddiy o'quvchi menyusini ko'rardi
    # va tahlilga faqat `/matritsa` buyrug'ini YODDAN bilsa kirardi.
    # Endi kirishi bilan o'z fanidagi holatni ko'radi.
    if _rollar.rol(user) == _rollar.MUTAXASSIS:
        from bot.handlers.matritsa_admin import _fan, _tugmalar

        _, fan_nomi = await _fan(session, user)
        await message.answer(
            f"🔬 <b>Mutaxassis paneli</b> · {_h(fan_nomi)}\n\n"
            f"Assalomu alaykum, {_h(user.first_name or 'ustoz')}!\n\n"
            "Sizning vazifangiz — o'quvchilar qayerda qoqilayotganini "
            "topish va ustoz bilan bo'lishish:\n"
            "• <b>Kim oqsayapti</b> — o'quvchi va uning zaif mavzusi\n"
            "• <b>Zaif savollar</b> — ko'pchilik yiqilayotgan savollar\n"
            "• <b>Usul kesimi</b> — qaysi yechish usuli qiynayapti\n\n"
            "Quyidan boshlang 👇",
            reply_markup=_tugmalar(),
        )
        return

    if not user.onboarded:
        _rk = _reklama_fan((command.args or "").strip())
        _salom = (f"📣 Reklamadagi bepul testlar shu yerda: bir necha savoldan so'ng "
                  f"<b>{REKLAMA_FANLAR[_rk]}</b> bo'yicha 10 savollik daraja testiga o'tasiz.\n\n") if _rk else ""
        await message.answer(_salom + WELCOME_TEXT, reply_markup=language_keyboard())
        await state.set_state(Onboarding.lang)
        if _rk:
            await state.update_data(reklama_fan=_rk)
        return

    arg = (command.args or "").strip()

    # Mini App'dan "Premium olish" tugmasi: t.me/<bot>?start=premium
    if arg == "premium":
        await message.answer(
            "💎 <b>Premium tariflar</b>\n\n"
            "Quyidagi paketlardan birini tanlang — to'lovdan so'ng cheksiz testlar, "
            "AI Tutor, Mock Test va boshqa imkoniyatlar ochiladi 👇",
            reply_markup=premium_packages_kb(),
        )
        return

    # Fan hali tanlanmagan bo'lsa — menyu emas, so'rov. Middleware
    # `/start` ni ataylab o'tkazadi (u yerda odam qulfda qolmasin),
    # shuning uchun so'rovni shu yerda o'zimiz ko'rsatamiz.
    if not getattr(user, "fan_tanlandi", False):
        await message.answer(
            "👋 <b>Qaysi fan bo'yicha tayyorlanasiz?</b>\n\n"
            "Bir marta tanlaysiz — mavzular, testlar va mock test "
            "shu fandan bo'ladi.\n"
            "<i>Keyin «🔄 Fan» tugmasi bilan o'zgartirasiz.</i>",
            reply_markup=await fan_tugmalari(session, user))
        return

    text = await salomlashuv(session, user)
    await message.answer(text, reply_markup=await _menu_for(session, user))


async def salomlashuv(session, user: User) -> str:
    """/start salomi — sodda va odamning o'z holatiga qarab.

    Ilgari bu yerda har doim uchta ko'rsatkich chiqardi: streak, aniqlik
    foizi va "69 ZehnCoin · keyingi darajagacha 431 ZehnCoin". Yangi kelgan odam uchun
    bularning hammasi ma'nosiz edi — hali hech narsa qilmagan, lekin
    allaqachon "57% aniqlik" va tushunarsiz ZehnCoin ko'rardi.

    Endi: yangi odamga faqat iliq salom va nima qilishi aytiladi; raqamlar
    esa **ular haqiqatan biror narsani anglatgandagina** ko'rsatiladi.
    """
    ism = user.first_name or "do'st"
    jami = user.total_tests or 0

    # Hali boshlamagan — raqam ko'rsatishning ma'nosi yo'q
    if jami == 0:
        return (
            f"Salom, <b>{ism}</b>! 👋\n\n"
            f"Men bilan mavzularni bosqichma-bosqich o'rganasiz: "
            f"avval tushuntirish, keyin mashq.\n\n"
            f"Boshlaymizmi?"
        )

    satrlar = [f"Salom, <b>{ism}</b>! 👋", ""]

    # Ketma-ket kunlar — faqat zanjir bo'lsa
    if user.streak_days and user.streak_days > 1:
        satrlar.append(f"🔥 <b>{user.streak_days} kun</b> ketma-ket shug'ullanyapsiz")

    # Aniqlik — kamida 10 ta savoldan keyin, aks holda tasodifiy raqam
    if jami >= 10:
        foiz = round(user.correct_tests * 100 / jami)
        if foiz >= 80:
            izoh = "juda yaxshi"
        elif foiz >= 60:
            izoh = "yaxshi ketyapti"
        else:
            izoh = "hali mashq kerak"
        satrlar.append(f"✅ {jami} ta savoldan <b>{foiz}%</b> to'g'ri — {izoh}")
    else:
        qoldi = 10 - jami
        satrlar.append(
            f"📝 {jami} ta savol ishladingiz. Yana <b>{qoldi} ta</b> ishlasangiz, "
            f"qaysi mavzu qiyin kelayotganini aytaman."
        )

    satrlar.append("")
    satrlar.append("Nima qilamiz?")
    return "\n".join(satrlar)


@router.message(F.text.in_({"⚙️ Menyu", "⚙️ Ko'proq"}))
async def show_more_menu(message: Message, session, user: User):
    """Qo'shimcha bo'limlar menyusi."""
    sid = getattr(user, "current_subject_id", 1) or 1
    s = (await session.execute(select(Subject).where(Subject.id == sid))).scalar_one_or_none()
    name = s.name_uz_lat if s else "Matematika"
    await message.answer(
        "Qo'shimcha bo'limlar 👇\n\nKerakligini tanlang, bosh menyuga qaytish uchun 🏠",
        reply_markup=more_menu(is_premium(user), subject_name=name,
                               tg_user_id=user.tg_user_id),
    )


@router.message(F.text == "🏠 Bosh menyu")
async def show_home_menu(message: Message, session, user: User):
    """Bosh menyuga qaytish."""
    await message.answer("Bosh menyu 👇", reply_markup=await _menu_for(session, user))


@router.callback_query(F.data.startswith("lang:"))
async def set_language(callback: CallbackQuery, state: FSMContext, session, user: User):
    lang = callback.data.split(":")[1]
    user.locale = lang
    await session.commit()

    await callback.message.edit_text(
        "Yoshingiz nechi? Bu sizga eng mos mavzularni topishimga yordam beradi 👇",
        reply_markup=age_keyboard()
    )
    await state.set_state(Onboarding.age)
    await callback.answer()


@router.callback_query(F.data.startswith("age:"))
async def set_age(callback: CallbackQuery, state: FSMContext, session, user: User):
    age = int(callback.data.split(":")[1])
    user.age = age
    await session.commit()

    await callback.message.edit_text(
        "🎯 <b>Maqsadingiz nima?</b>\n\nSiz uchun moslashtirilgan rejani tuzaman:",
        reply_markup=goal_keyboard()
    )
    await state.set_state(Onboarding.goal)
    await callback.answer()


@router.callback_query(F.data.startswith("goal:"))
async def set_goal(callback: CallbackQuery, state: FSMContext, session, user: User):
    goal = callback.data.split(":")[1]
    user.goal = goal
    user.onboarded = True
    await session.commit()

    goal_text = {
        "sertifikat": "🎓 Milliy Sertifikat",
        "dtm": "📚 DTM",
        "both": "🚀 Ikkalasi",
    }[goal]

    # Fan daraja testidan OLDIN. Test joriy fandan tuziladi, ya'ni
    # fan so'ralmasa tarixga kelgan odam matematika savollariga
    # javob berardi va birinchi tajribasi shu bo'lardi.
    _rk = (await state.get_data()).get("reklama_fan")
    _ishora = (f"👉 Reklamadagi fan — <b>{REKLAMA_FANLAR[_rk]}</b>. Pastdan shuni tanlang.\n\n"
               if _rk in REKLAMA_FANLAR else "")
    await callback.message.edit_text(
        f"Tanlovingiz: <b>{goal_text}</b> ✅\n\n"
        + _ishora +
        "👋 <b>Qaysi fan bo'yicha tayyorlanasiz?</b>\n\n"
        "Mavzular, testlar va mock test shu fandan bo'ladi. "
        "<i>Keyin «🔄 Fan» bilan o'zgartirasiz.</i>",
        reply_markup=await fan_tugmalari(session))
    await state.set_state(Onboarding.fan)
    await callback.answer()


@router.callback_query(F.data == "placement:skip")
async def skip_placement(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    text = (
        f"Mayli, {user.first_name}! 🎓\n\n"
        "Bosh menyu tayyor. <b>Test ishlash</b> tugmasini bossangiz, boshlanadi.\n\n"
        "🆓 Bepul tarifda kuniga 3 ta test\n"
        "💎 Premium'da cheksiz\n\n"
        "Mini App'da yanada qulay interfeys bor 👇"
    )
    await callback.message.answer(text, reply_markup=main_menu(is_premium(user), tg_user_id=user.tg_user_id))
    await callback.message.delete()
    await callback.answer()


@router.callback_query(F.data == "placement:start")
async def start_placement(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Onboarding'dagi 'Darajani aniqlash' → haqiqiy diagnostika testi."""
    from bot.handlers.placement import _intro
    try:
        await callback.message.delete()
    except Exception:
        pass
    await _intro(callback.message, state, session, user)
    await callback.answer()


# ===== Reply keyboard buttonlari =====

@router.message(F.text.in_({"📈 Rivojim", "📊 Men", "📊 Profilim"}))
async def show_profile(message: Message, session, user: User):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    stats = await get_user_stats(session, user)
    premium_line = "🎓 <b>Kurs a'zosi</b>" if stats["is_premium"] else "🆓 Bepul tarif"

    text = (
        f"👤 <b>{user.first_name or 'Foydalanuvchi'}</b>\n"
        f"{premium_line}\n"
    )
    if user.placement_level:
        text += f"🎯 Daraja: <b>{user.placement_level}</b> · {user.placement_percent}%\n"
    text += (
        f"\n🔥 Streak: <b>{stats['streak']} kun</b>\n"
        f"💎 ZehnCoin: <b>{stats['xp']}</b>\n"
        f"🧪 Jami testlar: <b>{stats['total_tests']}</b>\n"
        f"📊 Aniqlik: <b>{stats['accuracy']}%</b>\n"
        f"📅 Bu hafta: <b>{stats['week_tests']} ta test</b>\n"
    )
    if stats["daily_limit_remaining"] is not None:
        text += f"\n🎁 Bugun qolgan: <b>{stats['daily_limit_remaining']} ta bepul test</b>"

    # Zaif mavzular (diagnostikadan)
    if user.placement_weak:
        top = user.placement_weak[:3]
        text += "\n\n📌 <b>Ishlash kerak:</b>\n" + "\n".join(f"   • {_h(w)}" for w in top)

    rows = [
        [InlineKeyboardButton(text="🎯 Darajani aniqlash", callback_data="plc:intro")],
        [InlineKeyboardButton(text="📕 Xato daftari", callback_data="mist:open")],
        [InlineKeyboardButton(text="🏆 Reyting", callback_data="lb:open")],
    ]
    if settings.WEBAPP_URL.startswith(("https://", "http://localhost")):
        from aiogram.types import WebAppInfo
        rows.append([InlineKeyboardButton(text="📱 Batafsil (Mini App)",
                                          web_app=WebAppInfo(url=settings.WEBAPP_URL))])
    await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data == "lb:open")
async def cb_leaderboard(callback: CallbackQuery, session, user: User):
    await show_leaderboard(callback.message, session, user)
    await callback.answer()


@router.message(F.text == "🏆 Reyting")
async def show_leaderboard(message: Message, session, user: User):
    from bot.services.test_engine import get_leaderboard
    lb = await get_leaderboard(session, limit=15)
    text = "🏆 <b>TOP 15 — eng aktiv talabalar</b>\n\n"

    medals = ["🥇", "🥈", "🥉"]
    for entry in lb:
        medal = medals[entry["rank"] - 1] if entry["rank"] <= 3 else f"{entry['rank']}."
        premium_mark = "💎" if entry["is_premium"] else ""
        name = entry["first_name"][:20]
        text += f"{medal} <b>{name}</b> {premium_mark} — {entry['xp']} ZehnCoin 🔥{entry['streak']}\n"

    text += f"\n💡 O'z o'rningiz uchun /profile"
    kb = open_webapp_button("📊 To'liq reyting (Mini App)")
    await message.answer(text, reply_markup=kb)


async def sertifikat_purchase_message(message: Message, user: User):
    """Math Sertifikat fan'i — sotuv xabari (test bazasi bloklangan)."""
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📞 Adminga yozish — UZZEHN admin", url="https://t.me/uzzehnadmin1")],
        [InlineKeyboardButton(text="🎟 Promokod kiritish", callback_data="enter_promocode")],
        [InlineKeyboardButton(text="🔄 Boshqa fan tanlash", callback_data="open_subject_menu")],
    ])
    await message.answer(
        f"🔒 <b>MATEMATIKA — MILLIY SERTIFIKAT</b>\n\n"
        f"Bu xizmatdagi test bazasi <b>maxsus darslik</b> bilan birga keladi.\n"
        f"Faqat darslik sotib olganlar uchun ochiq.\n\n"
        f"<b>Avval UZZEHN admin bilan bog'lanib, Milliy Sertifikat darsligini sotib oling. "
        f"Keyin to'liq ishlaydi.</b>\n\n"
        f"📞 Admin: @uzzehnadmin1\n"
        f"📱 +998 50 807 92 77\n"
        f"🆔 Sizning ID: <code>{user.tg_user_id}</code>\n\n"
        f"💡 Promokod olganingizdan keyin pastdagi tugma orqali kiriting.",
        reply_markup=kb,
    )


@router.message(F.text.in_({"🚀 O'rganish", "📚 Mavzular", "🧪 Test ishlash"}))
async def show_topics(message: Message, session, user: User):
    from bot.database import Subject
    current_subject_id = getattr(user, "current_subject_id", 1) or 1
    subject = (await session.execute(
        select(Subject).where(Subject.id == current_subject_id)
    )).scalar_one_or_none()

    # Milliy Sertifikat fan'i bo'lsa, sotuv xabari
    if subject and subject.code == "math_sert":
        await sertifikat_purchase_message(message, user)
        return

    # Fanda mavzu ham, savol ham bo'lishi kerak: fizikada 22 mavzu bor, lekin
    # birorta savol yo'q — mavzuni ochgan odam bo'sh ro'yxatga urilardi.
    from bot.services.subject import tayyormi
    ok, matn, kb = await tayyormi(session, user)
    if not ok:
        await message.answer(matn, reply_markup=kb)
        return

    # Adaptiv sikl (journey): mavzu → video → test → 80% gate
    from bot.handlers.journey import render_topics
    await render_topics(message, session, user)


# ==================== FAN TANLASH ====================

async def fan_tugmalari(session, user=None) -> InlineKeyboardMarkup:
    """Fan tanlash tugmalari.

    Ikki joydan chaqiriladi: «🔄 Fan» menyusi va birinchi kirishdagi
    so'rov (`fan_tanlash` middleware). Ikki nusxa klaviatura bo'lsa
    biri yangilanib, ikkinchisi eskirib qolardi.

    `user` berilmasa hech biri «✅» bilan belgilanmaydi — birinchi
    so'rovda tanlangan fan hali yo'q.
    """
    from bot.services.subject import faol_fanlar, kutilayotgan_fanlar

    joriy = getattr(user, "current_subject_id", None) if user else None
    rows = []
    for s in await faol_fanlar(session):
        belgi = "✅ " if joriy and s.id == joriy else "    "
        rows.append([InlineKeyboardButton(
            text=f"{belgi}{s.icon} {s.name_uz_lat}",
            callback_data=f"setsubj:{s.id}")])

    # Yo'lda turgan fanlar ham ko'rinsin: o'quvchi «bu yerda yo'q ekan»
    # deb ketmasin, kutish arziydimi — o'zi hal qilsin.
    for s in await kutilayotgan_fanlar(session):
        rows.append([InlineKeyboardButton(
            text=f"    {s.icon} {s.name_uz_lat} · 🔜 tez orada",
            callback_data=f"subjsoon:{s.id}")])

    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.message(F.text.startswith("🔄 Fan"))
@router.message(Command("subject"))
async def choose_subject(message: Message, session, user: User):
    from bot.services.subject import faol_fanlar, kutilayotgan_fanlar

    subjects = await faol_fanlar(session)
    if not subjects:
        await message.answer(
            "📚 Fanlar hozircha yuklanmadi.\n"
            "Bir daqiqadan keyin /subject bosing — tuzatib qo'yamiz."
        )
        return

    rows = (await fan_tugmalari(session, user)).inline_keyboard

    text = (
        "🔄 <b>Qaysi fandan davom etamiz?</b>\n\n"
        "Tanlovingiz test, mavzu va mock testda saqlanadi — "
        "istagan payt qaytib o'zgartirasiz."
    )
    await message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data.startswith("setsubj:"))
async def set_subject(callback: CallbackQuery, state: FSMContext,
                      session, user: User):
    from bot.database import Subject
    subj_id = int(callback.data.split(":")[1])
    subj = (await session.execute(
        select(Subject).where(Subject.id == subj_id)
    )).scalar_one_or_none()
    if not subj:
        await callback.answer(matnlar.topilmadi("Fan"), show_alert=True)
        return

    user.current_subject_id = subj_id
    # Endi so'ralmaydi: fanni o'zi tanladi.
    user.fan_tanlandi = True
    await session.commit()
    await callback.answer(f"✅ {subj.name_uz_lat}", show_alert=False)

    # Tanishuv oqimida fan daraja testidan oldin so'ralgan edi —
    # tanlangach o'sha yerdan davom etamiz.
    if await state.get_state() == Onboarding.fan.state:
        await state.set_state(Onboarding.placement)
        await callback.message.edit_text(
            f"Fan: <b>{_h(subj.name_uz_lat)}</b> ✅\n\n"
            "Endi darajangizni aniqlaymiz — <b>10 ta savol</b>, "
            "~4 daqiqa. Sizga <b>bepul</b> (haftada 1 marta).\n\n"
            "Natijada: darajangiz, qaysi mavzuni bilishingiz va "
            "<b>qaysi mavzudan boshlash</b> kerakligi aniq bo'ladi.\n\n"
            "💡 Tashvishlanmang — bu <b>baho emas</b>, "
            "tarixingizga ta'sir qilmaydi.",
            reply_markup=start_placement_kb())
        return

    # Milliy Sertifikat fani — sotuv xabari
    if subj.code == "math_sert":
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📞 Adminga yozish — UZZEHN admin", url="https://t.me/uzzehnadmin1")],
            [InlineKeyboardButton(text="🎟 Promokod bor — kiritaman", callback_data="enter_promocode")],
            [InlineKeyboardButton(text="⬅️ Boshqa fan tanlash", callback_data="open_subject_menu")],
        ])
        await callback.message.edit_text(
            f"📐 <b>MATEMATIKA — MILLIY SERTIFIKAT</b>\n\n"
            f"Bu xizmat — alohida <b>video darslik</b> va <b>maxsus test bazasi</b>ga asoslangan.\n\n"
            f"📚 <b>Tarkibi:</b>\n"
            f"  • Mutaxassis tomonidan video darslar\n"
            f"  • Har bosqichda 80% chegarasi\n"
            f"  • Sertifikat kafolati\n"
            f"  • Mentor yordami\n\n"
            f"💰 <b>Sotib olish:</b>\n"
            f"Iltimos <b>UZZEHN admin</b> bilan bog'lanib, darslikni sotib oling. "
            f"Keyin sizning Telegram ID orqali ruxsat beriladi va to'liq baza ochiladi.\n\n"
            f"📞 @uzzehnadmin1\n"
            f"📱 +998 50 807 92 77\n\n"
            f"🆔 Sizning Telegram ID: <code>{user.tg_user_id}</code>\n\n"
            f"<i>Agar sizda allaqachon promokod bo'lsa, pastdagi tugmadan kiriting.</i>",
            reply_markup=kb,
        )
        return

    # Boshqa fanlar uchun oddiy javob
    test_count = (await session.execute(
        select(func.count()).select_from(Test).join(Topic, Topic.id == Test.topic_id).where(
            Topic.subject_id == subj_id,
            Test.is_published == True,
        )
    )).scalar() or 0

    # Savol bo'lmasa "test bazasi 0 ta" deb qo'yib, keyin "endi testlar shu
    # fandan keladi" deyish odamni aldaydi — holatga qarab yozamiz.
    if test_count:
        izoh = (f"📚 Sizni <b>{test_count} ta</b> savol kutyapti.\n"
                f"<b>🚀 O'rganish</b> bo'limi endi shu fandan boshlanadi.")
    else:
        izoh = ("⏳ Savollar hali tayyorlanmoqda — sifatiga e'tibor beryapmiz.\n"
                "Tayyor bo'lishi bilan birinchi bo'lib sizga xabar beramiz.")

    o = matnlar.ohang(subj)
    await callback.message.edit_text(
        f"{o.emoji} <b>{subj.name_uz_lat}</b> — tanlandi ✅\n\n"
        f"{izoh}\n\n"
        f"<i>{o.qaytish}</i>"
    )
    await callback.message.answer(
        "🏠 Bosh menyu yangilandi",
        reply_markup=main_menu(is_premium(user), subject_name=subj.name_uz_lat,
                                tg_user_id=user.tg_user_id),
    )


@router.callback_query(F.data.startswith("subjsoon:"))
async def subject_soon(callback: CallbackQuery, session, user: User):
    """«Tez orada» fanga bosilganda — bo'sh javob emas, aniq gap."""
    from bot.database import Subject

    subj = (await session.execute(
        select(Subject).where(Subject.id == int(callback.data.split(":")[1]))
    )).scalar_one_or_none()
    if subj is None:
        await callback.answer(matnlar.topilmadi("Fan"), show_alert=True)
        return

    o = matnlar.ohang(subj)
    await callback.answer(
        f"{o.emoji} {subj.name_uz_lat} — tayyorlanmoqda.\n"
        "Ochilishi bilan xabar beramiz 🤝",
        show_alert=True,
    )


@router.callback_query(F.data == "open_subject_menu")
async def reopen_subject_menu(callback: CallbackQuery, session, user: User):
    await callback.message.delete()
    await choose_subject(callback.message, session, user)
    await callback.answer()


@router.message(F.text == "🎁 Do'st chaqirish")
async def go_referral(message: Message, session, user: User):
    from bot.handlers.referral import cmd_ref
    await cmd_ref(message, session, user)


@router.message(F.text == "🎟 Promokod")
async def cmd_promocode_button(message: Message, state: FSMContext, session, user: User):
    from bot.handlers.promocode_user import PromocodeFlow
    await state.set_state(PromocodeFlow.entering_code)
    await message.answer(
        "🎟 <b>Promokod kiritish</b>\n\n"
        "Maxfiy kanalda olgan promokodingizni yozing (masalan: <code>ALG_03_QUAD</code>):"
    )


@router.message(F.text == "💎 Premium")
async def show_services(message: Message, session, user: User):
    from bot.keyboards import services_menu_kb
    text = XIZMATLAR_MATNI
    await message.answer(text, reply_markup=services_menu_kb())


@router.callback_query(F.data == "service:premium")
async def show_premium_packages(callback: CallbackQuery, session, user: User):
    o = matnlar.ohang(await joriy_fan(session, user))
    text = (
        f"💎 <b>Premium — {o.nom} bo'yicha cheksiz mashq</b>\n\n"
        f"{o.emoji} Kunlik chegara olib tashlanadi.\n"
        "👨‍🏫 Shaxsiy tutor bilan istagancha suhbat.\n"
        "📝 Har savolga to'liq yechim va mavzu tushuntirishi.\n"
        "📱 Mini App to'liq ochiladi.\n\n"
        "Qaysi muddat qulay?"
    )
    await callback.message.edit_text(text, reply_markup=premium_packages_kb())
    await callback.answer()


@router.callback_query(F.data == "service:sertifikat")
async def show_sertifikat_info(callback: CallbackQuery, session, user: User):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    text = (
        "🎓 <b>Milliy Sertifikat kursi</b>\n\n"
        "Yopiq guruh, video darslar va bosqichma-bosqich testlar. "
        "Har bosqichda 80% to'plaganingizda keyingisi ochiladi — "
        "mutaxassis yoningizda bo'ladi.\n\n"
        "Narx va to'lov usulini admin bilan kelishasiz "
        "(Click, Humo yoki naqd).\n\n"
        f"Yozganda shu ID'ni yuboring: <code>{user.tg_user_id}</code>\n"
        "<i>Ruxsat aynan shu ID bo'yicha ochiladi.</i>"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📞 Adminga yozish: @uzzehnadmin1", url="https://t.me/uzzehnadmin1")],
        [InlineKeyboardButton(text="🎟 Promokod kiritish", callback_data="enter_promocode")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="service:back")],
    ])
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "service:back")
async def services_back(callback: CallbackQuery, session, user: User):
    from bot.keyboards import services_menu_kb
    text = XIZMATLAR_MATNI
    await callback.message.edit_text(text, reply_markup=services_menu_kb())
    await callback.answer()


@router.callback_query(F.data == "enter_promocode")
async def enter_promocode(callback: CallbackQuery, state: FSMContext, session, user: User):
    from bot.handlers.promocode_user import PromocodeFlow
    await state.set_state(PromocodeFlow.entering_code)
    await callback.message.answer(
        "🎟 <b>Promokod kiritish</b>\n\n"
        "Sizdagi promokodni yozing:"
    )
    await callback.answer()


@router.message(F.text == "🎯 Maxsus testlar")
async def show_ai_menu(message: Message, session, user: User):
    if not is_premium(user):
        await message.answer(
            "🔒 <b>Maxsus testlar</b> — premium funksiya.\n\n"
            "Premium olish uchun → 💎 Premium tugmasini bosing.",
            reply_markup=main_menu(False)
        )
        return

    text = (
        "🎯 <b>MAXSUS TESTLAR MENYUSI</b>\n\n"
        "Eng tushadigan savollar bazasidan kerakli vositani tanlang:"
    )
    await message.answer(text, reply_markup=ai_menu_kb())


@router.message(F.text == "ℹ️ Yordam")
async def show_help(message: Message):
    text = (
        "ℹ️ <b>YORDAM</b>\n\n"
        "<b>Asosiy komandalar:</b>\n"
        "/start — boshlanish\n"
        "/test — tasodifiy test\n"
        "/profile — profilingiz\n"
        "/topics — mavzular\n"
        "/premium — premium tarif\n"
        "/leaderboard — reyting\n\n"
        "<b>Aloqa:</b>\n"
        "👨‍💼 Admin: UZZEHN admin (@uzzehnadmin1)\n"
        "📞 Telefon: +998 50 807 92 77\n\n"
        "<b>Maxfiylik siyosati:</b>\n"
        "/privacy\n\n"
        "<b>Foydalanish shartlari:</b>\n"
        "/terms"
    )
    await message.answer(text)


@router.message(Command("privacy"))
async def cmd_privacy(message: Message):
    await message.answer(
        "📜 <b>Maxfiylik siyosati</b>\n\n"
        "Uzzehn platformasi sizning quyidagi ma'lumotlaringizni saqlaydi:\n"
        "• Telegram ID va ismingiz\n"
        "• Test natijalaringiz va progressingiz\n"
        "• To'lov ma'lumotlari (admin tekshiruvi uchun)\n\n"
        "Sizning ma'lumotlaringiz uchinchi shaxslarga sotilmaydi yoki uzatilmaydi.\n\n"
        "Ma'lumotlaringizni o'chirish uchun: /delete_account"
    )


@router.message(Command("terms"))
async def cmd_terms(message: Message):
    await message.answer(
        "📜 <b>Foydalanish shartlari</b>\n\n"
        "• Premium kontentni nusxa ko'chirish yoki tarqatish taqiqlanadi\n"
        "• Sertifikat kafolati: kurs 30% dan kam tugagan bo'lsa va 14 kun ichida — to'liq qaytarish\n"
        "• Texnik nosozliklar uchun darhol murojaat qiling\n"
        "• Akkaunt ulashish taqiqlanadi"
    )


@router.message(Command("profile"))
async def cmd_profile(message: Message, session, user: User):
    await show_profile(message, session, user)


@router.message(Command("leaderboard"))
async def cmd_leaderboard(message: Message, session, user: User):
    await show_leaderboard(message, session, user)


@router.message(Command("topics"))
async def cmd_topics(message: Message, session, user: User):
    await show_topics(message, session, user)


@router.message(Command("sertifikat"))
async def cmd_sertifikat(message: Message, session, user: User):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    text = (
        "🎓 <b>MILLIY SERTIFIKAT</b>\n\n"
        "Maxfiy guruh + promokod test xizmati.\n\n"
        f"🆔 Sizning Telegram ID: <code>{user.tg_user_id}</code>\n\n"
        "📞 Adminga yozing va to'lov haqida kelishing:\n"
        "👨‍💼 <b>UZZEHN admin (@uzzehnadmin1)</b>\n"
        "📱 +998 50 807 92 77\n\n"
        "To'lovdan keyin admin sizning ID orqali ruxsat beradi va promokodni yuboradi."
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📞 Adminga yozish: @uzzehnadmin1", url="https://t.me/uzzehnadmin1")],
        [InlineKeyboardButton(text="🎟 Promokod bor — kiritaman", callback_data="enter_promocode")],
    ])
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "menu:home")
async def back_to_home(callback: CallbackQuery, session, user: User):
    await callback.message.answer(
        "🏠 Bosh menyu",
        reply_markup=main_menu(is_premium(user), tg_user_id=user.tg_user_id)
    )
    await callback.answer()
