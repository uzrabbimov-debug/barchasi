"""Daraja aniqlash (diagnostika) testi — BEPUL (haftada 1 marta).

Har mavzudan 1 ta savol → ball → daraja → qaysi mavzudan boshlash tavsiya qilinadi.
Bazada test bo'lmasa — savolni AI tuzadi (va keyingi safar uchun bazaga saqlaydi).
Natijadan so'ng bepul foydalanuvchiga kurs taklifi ko'rsatiladi.
"""
import asyncio
import logging
from datetime import datetime, timedelta
from html import escape as _h

from aiogram import Router, F
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy import select, func

from bot.config import settings
from bot import matnlar
from bot.database import User, Test, Topic, UserTopicProgress
from bot.states import PlacementFlow
from bot.services import bildirgi
from bot.services import latex_render
from bot.services.oquv.test_engine import record_attempt, is_premium
from bot.handlers.oquv.journey import _get_or_create_progress, _topic_by_id

router = Router()
log = logging.getLogger(__name__)

# Oqimning YAGONA nomi. Ilgari bir ekranda «Sinov testi», ikkinchisida
# «Daraja aniqlash» derdi — hatto BITTA funksiya ichida: rasm chiqsa
# «Sinov testi», rasm chiqmasa «Daraja aniqlash». Buyruq (`/daraja`),
# tugma («🎯 Darajamni aniqlash») va BotFather ro'yxati ham «daraja»
# oilasidan, ya'ni begonasi «Sinov testi» edi.
NOM = "Daraja aniqlash"

PLACEMENT_QUESTIONS = 10        # nechta mavzudan savol olinadi
PLACEMENT_COOLDOWN_DAYS = 7     # bepul foydalanuvchi: haftada 1 marta


def _level(pct: int) -> tuple[str, str]:
    """(daraja nomi, izoh)"""
    if pct >= 80:
        return "🏆 Yuqori", "Asoslarni yaxshi bilasiz — murakkab mavzularga o'tsangiz bo'ladi."
    if pct >= 60:
        return "📈 O'rta", "Asos bor, lekin ayrim mavzularda bo'shliq bor."
    if pct >= 40:
        return "📚 Boshlang'ich+", "Ba'zi mavzularni bilasiz — tizimli takrorlash kerak."
    return "🌱 Boshlang'ich", "Noldan, bosqichma-bosqich boshlaymiz — bu normal!"


async def _pick_placement_tests(session, user: User, n: int = PLACEMENT_QUESTIONS):
    """Har mavzudan 1 tadan savol — fan bo'ylab tarqatib (Topic.order bo'yicha)."""
    sid = getattr(user, "current_subject_id", 1) or 1
    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == sid, Topic.section_no > 0).order_by(Topic.order)
    )).scalars().all()
    if not topics:
        return []

    # Mavzularni teng oraliqда tanlaymiz (boshidan oxirigacha yoyilsin)
    if len(topics) > n:
        step = len(topics) / n
        topics = [topics[int(i * step)] for i in range(n)]

    # Savollar FAQAT bazadan olinadi.
    #
    # Ilgari mavzuda savol bo'lmasa AI o'sha zahoti savol «to'qib»
    # berardi. Sinov testining butun ma'nosi — o'quvchi qaysi mavzuni
    # bilmasligini ANIQ topish; tekshirilmagan, o'sha payt yaratilgan
    # savol esa noto'g'ri xulosaga olib keladi (savol xato bo'lsa,
    # o'quvchi bilgan mavzusi «bilmaydi» bo'lib qoladi).
    picked = []
    bosh_mavzular = []
    for t in topics:
        test = (await session.execute(
            # Ochiq savol joylashtirish testida yaroqsiz: u yerda
            # faqat variant tugmalari bor.
            select(Test).where(Test.is_published == True,
                               Test.answer_kind == "mcq",
                               Test.topic_id == t.id)
            .order_by(func.random()).limit(1)
        )).scalar_one_or_none()
        if test:
            picked.append(test)
        else:
            bosh_mavzular.append(t.name_uz_lat)

    if bosh_mavzular:
        log.info("Sinov testi: %s ta mavzuda savol yo'q — o'tkazib yuborildi: %s",
                 len(bosh_mavzular), ", ".join(bosh_mavzular[:5]))

    return picked


# AI bilan savol to'qish olib tashlandi: sinov testi faqat tekshirilgan
# baza savollaridan tuziladi (yuqoridagi izohga qarang).


# ==================== BOSHLASH ====================

@router.message(Command("daraja"))
@router.message(F.text == "🎯 Darajamni aniqlash")
async def cmd_placement(message: Message, state: FSMContext, session, user: User):
    await _intro(message, state, session, user)


@router.callback_query(F.data == "plc:intro")
async def cb_placement_intro(callback: CallbackQuery, state: FSMContext, session, user: User):
    await _intro(callback.message, state, session, user)
    await callback.answer()


async def _intro(message: Message, state: FSMContext, session, user: User):
    await state.clear()

    # Daraja aniqlash BEPUL — lekin bepul foydalanuvchiga haftada 1 marta
    if not is_premium(user) and user.last_placement_at:
        passed = datetime.utcnow() - user.last_placement_at
        if passed < timedelta(days=PLACEMENT_COOLDOWN_DAYS):
            left = timedelta(days=PLACEMENT_COOLDOWN_DAYS) - passed
            days = left.days
            hours = left.seconds // 3600
            when = f"{days} kun {hours} soat" if days else f"{hours} soat"
            # 29.09.2026: kamchiliklar — faqat joriy fan mavzulari.
            # Boshqa fan diagnostikasi bo'lsa daraja ham ko'rsatilmaydi.
            from bot.services.hisobot.oquvchi_tahlili import (
                diagnostika_boshqa_fandan, diagnostika_zaiflari_hammasi,
            )

            weak_list = await diagnostika_zaiflari_hammasi(session, user)
            boshqa_fan = await diagnostika_boshqa_fandan(session, user)
            pct_prev = user.placement_percent or 0

            lines = ["⏳ <b>Daraja aniqlash — haftada 1 marta</b>\n"]
            if user.placement_level and not boshqa_fan:
                lines.append(
                    f"📊 Oxirgi natijangiz: <b>{user.placement_level}</b> · <b>{pct_prev}%</b>\n"
                )

            if weak_list:
                shown = weak_list[:6]
                lines.append("📌 <b>Aniqlangan kamchiliklaringiz:</b>")
                for w in shown:
                    lines.append(f"   • {_h(w)}")
                if len(weak_list) > len(shown):
                    lines.append(f"   <i>…va yana {len(weak_list) - len(shown)} ta mavzu</i>")
                lines.append("")
                lines.append(
                    f"Jami <b>{len(weak_list)} ta mavzu</b> — ro'yxat aniq, "
                    "demak yo'l ham aniq. Bittalab yopib boramiz."
                )
            elif boshqa_fan:
                lines.append(
                    "Oxirgi diagnostika boshqa fandan edi — bu fan bo'yicha "
                    "natija hali yo'q."
                )
            else:
                lines.append(
                    "Darajangiz aniqlangan. Endi kerak bo'lgani — <b>ketma-ket, tizimli</b> o'rganish."
                )

            lines.append(
                f"\n⏳ Bepul diagnostika yana <b>{when}</b> dan keyin ochiladi. "
                "Shu vaqtgacha kunlik bepul testlar ishlaydi.\n\n"
                "🎓 Yolg'iz qiynalmoqchi bo'lmasangiz, kursda har mavzuga "
                "video dars va ustoz yordami bor — tafsilotini quyidan ko'rasiz."
            )

            await message.answer(
                "\n".join(lines),
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🎓 Kurs haqida", callback_data="course:info")],
                    [InlineKeyboardButton(text="🧪 Bepul test ishlash", callback_data="jrn:topics")],
                ]),
            )
            return

    limit_note = "" if is_premium(user) else "\n🆓 Bepul — <b>haftada 1 marta</b>\n"
    text = (
        "🎯 <b>Darajangizni aniqlaymiz</b>\n"
        f"{limit_note}\n"
        f"Sizga moslab <b>{PLACEMENT_QUESTIONS} ta savol</b> tayyorlanadi.\n"
        # Ilgari bu yerda «taxmin qiling» derdi, savol ekranida esa
        # «tavakkal qilmang, «Bilmadim» bosing» — ikki zid ko'rsatma.
        # O'lchov uchun to'g'risi ikkinchisi: tasodifan topilgan javob
        # mavzuni «bilaman» qilib ko'rsatadi va o'quvchi o'rganishi
        # kerak bo'lgan joy yashirinib qoladi.
        "Bu <b>baho emas</b> — bilmagan savolingizga "
        "«🤷 Bilmadim» bosing, tavakkal qilmang.\n\n"
        "Natijada:\n"
        "• Darajangiz aniqlanadi\n"
        "• Qaysi mavzularni bilishingiz belgilanadi\n"
        "• <b>Qaysi mavzudan boshlash</b> kerakligini aytaman\n\n"
        "Tayyor bo'lsangiz 👇"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Boshlash", callback_data="plc:start")],
        [InlineKeyboardButton(text="⏰ Keyinroq", callback_data="plc:skip")],
    ])
    await message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "plc:skip")
async def cb_skip(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    await callback.message.answer(
        "Mayli 👌 Xohlagan payt <b>/daraja</b> orqali darajangizni aniqlashingiz mumkin.\n"
        "Hozircha 📚 Mavzular yoki 🧪 Test ishlash bilan boshlang."
    )
    await callback.answer()


@router.callback_query(F.data == "plc:start")
async def cb_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    tests = await _pick_placement_tests(session, user)
    if not tests:
        await callback.answer("Bu fanda hali test yo'q", show_alert=True)
        return

    await state.set_state(PlacementFlow.in_test)
    await state.update_data(
        plc_test_ids=[t.id for t in tests],
        plc_index=0,
        plc_correct=0,
        plc_results=[],          # [(topic_id, is_correct), ...]
    )
    try:
        await callback.message.delete()
    except Exception:
        pass
    await _send_q(callback.message, state, session, user)
    await callback.answer()


async def _send_q(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    ids = data.get("plc_test_ids", [])
    idx = data.get("plc_index", 0)
    if idx >= len(ids):
        await _finish(message, state, session, user)
        return

    test = (await session.execute(select(Test).where(Test.id == ids[idx]))).scalar_one_or_none()
    if not test:
        await state.update_data(plc_index=idx + 1)
        await _send_q(message, state, session, user)
        return

    # Tavakkal belgilash sinovning ma'nosini buzadi: tasodifan to'g'ri
    # tushgan javob mavzuni «bilaman» qilib ko'rsatadi va o'quvchi
    # o'rganishi kerak bo'lgan joy yashirinib qoladi.
    caption = (f"🎯 <b>{NOM}</b> — savol {idx + 1}/{len(ids)}\n"
               f"<i>Bilmagan savolingizga «Bilmadim» ni bosing. Bu muhim: "
               f"shunga qarab yo'naltiramiz.</i>")
    # Variant tugmalari 3 tadan qatorga. Ilgari `options[:2]` va
    # `options[2:4]` edi — 5 variantli savolda E tugmasi YO'Q edi va
    # to'g'ri javobi E bo'lgan o'quvchi uni tanlay olmasdi (Fizika
    # INOVA bazasida savollarning 98% i 5 variantli).
    variant_tugmalari = [
        InlineKeyboardButton(text=o["id"], callback_data=f"plans:{test.id}:{o['id']}")
        for o in test.options
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=[
        variant_tugmalari[i:i + 3] for i in range(0, len(variant_tugmalari), 3)
    ] + [[
        InlineKeyboardButton(text="🤷 Bilmadim", callback_data=f"plans:{test.id}:_skip")
    ]])

    png = await latex_render.render_test_card_png_async(
        test.question_text, test.options, rasm=getattr(test, "image_path", None))
    if png:
        from aiogram.types import BufferedInputFile
        await message.answer_photo(BufferedInputFile(png, filename="savol.png"),
                                   caption=caption, reply_markup=kb)
    else:
        opts = "\n".join(f"<b>{_h(o['id'])})</b> {_h(latex_render.to_unicode_inline(o['text']))}"
                         for o in test.options)
        await latex_render.send_rich_text(
            message, test.question_text,
            prefix=f"🎯 <b>{NOM}</b> — savol {idx+1}/{len(ids)}\n\n❓ ",
            suffix=f"\n\n{opts}\n\n"
                   f"<i>Bilmasangiz «Bilmadim» bosing — tavakkal qilmang.</i>",
            reply_markup=kb, auto_png=False,
        )
    await state.update_data(plc_current=test.id, plc_sent=datetime.utcnow().isoformat())


@router.callback_query(F.data.startswith("plans:"))
async def cb_answer_sessiyasiz(callback: CallbackQuery, state: FSMContext,
                               session, user: User):
    """Sessiya yo'qolganda tugma JIM qolmasin.

    Muammo. Javob handleri `PlacementFlow.in_test` holatiga bog'langan.
    Holat esa `MemoryStorage` da — bot qayta ishga tushsa (deploy, xato,
    server restarti) u butunlay yo'qoladi. Shunda tugma bosilganda
    callback hech qaysi handlerga tushmaydi: na javob, na alert bo'ladi,
    Telegram esa tugma ustida aylanma ko'rsatib turadi. Foydalanuvchi
    «bot qotib qoldi» deb o'ylaydi va ketadi.

    Bu handler holat filtrisiz — ya'ni **oxirgi chora** sifatida ishlaydi
    va nima bo'lganini tushuntirib, qaytadan boshlash tugmasini beradi.
    Holat joyida bo'lsa, undan yuqorida turgan asosiy handler ishlaydi.
    """
    if await state.get_state() == PlacementFlow.in_test.state:
        raise SkipHandler          # sessiya joyida — asosiy handler ishlasin

    await bildirgi.bildir(callback, "Sessiya tugagan")
    await callback.message.answer(
        "⏳ <b>Test sessiyasi tugagan.</b>\n\n"
        "Bot yangilangan yoki uzoq vaqt o'tgan bo'lishi mumkin — "
        "javoblaringiz saqlanmadi.\n\nQaytadan boshlaymizmi?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Qaytadan boshlash",
                                  callback_data="plc:intro")],
            [InlineKeyboardButton(text="🏠 Bosh menyu", callback_data="menu:home")],
        ]))


@router.callback_query(PlacementFlow.in_test, F.data.startswith("plans:"))
async def cb_answer(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, tid, sel = callback.data.split(":")
    test = (await session.execute(select(Test).where(Test.id == int(tid)))).scalar_one_or_none()
    if not test:
        await callback.answer(matnlar.eskirdi(), show_alert=True)
        return

    data = await state.get_data()
    # Eski yoki ikkinchi marta bosilgan savol tugmasi: joriy savol
    # boshqa — javob qayta yozilmaydi (aks holda natija «8/11» bo'lardi).
    joriy = data.get("plc_current")
    if joriy is not None and int(joriy) != int(tid):
        await callback.answer()
        return
    await state.update_data(plc_current=None)
    sent = data.get("plc_sent")
    secs = int((datetime.utcnow() - datetime.fromisoformat(sent)).total_seconds()) if sent else 0

    if sel == "_skip":
        # «Bilmadim» — bu xato javob emas, ochiq tan olish. Urinish
        # yozilmaydi (statistikani buzmasin), lekin mavzu «bilmaydi»
        # ro'yxatiga tushadi va o'qish shundan boshlanadi.
        is_correct = False
        bilmadim = data.get("plc_bilmadim", 0) + 1
        await state.update_data(plc_bilmadim=bilmadim)
    else:
        # ZehnCoin bermaymiz — bu diagnostika, reyting shishmasin
        is_correct, _ = await record_attempt(session, user, test, sel, secs, award_xp=False)

    results = data.get("plc_results", [])
    results.append([test.topic_id, bool(is_correct)])
    await state.update_data(
        plc_correct=data.get("plc_correct", 0) + (1 if is_correct else 0),
        plc_results=results,
        plc_index=data.get("plc_index", 0) + 1,
    )
    try:
        await callback.message.delete()
    except Exception:
        pass
    await bildirgi.bildir(callback, "✅" if is_correct else "➡️")
    await _send_q(callback.message, state, session, user)


async def _finish(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    results = data.get("plc_results", [])
    total = len(results)
    correct = sum(1 for _, ok in results if ok)
    pct = int(correct * 100 / total) if total else 0
    level, hint = _level(pct)

    # Mavzu bo'yicha nechta savol bo'lgani va nechtasi to'g'ri.
    #
    # NEGA KERAK. Ilgari bitta to'g'ri javob mavzuni «✅ Bilasiz»
    # ro'yxatiga qo'yardi. O'lchovda esa mavzuga ko'pincha BITTA savol
    # tushadi — ya'ni tasodifan topilgan javob ham «bilasiz» degan
    # xulosa berardi. Bunday xulosa o'quvchini adashtiradi: u
    # o'rganishi kerak bo'lgan mavzuni o'tkazib yuboradi.
    hisob: dict[int, list[int]] = {}
    for topic_id, ok in results:
        juft = hisob.setdefault(topic_id, [0, 0])
        juft[0] += 1 if ok else 0
        juft[1] += 1

    # Natijani mavzu progressiga yozamiz + birinchi zaif mavzuni topamiz
    start_topic = None
    known, ishonchsiz, weak = [], [], []
    for topic_id, ok in results:
        prog = await _get_or_create_progress(session, user.id, topic_id)
        topic = await _topic_by_id(session, topic_id)
        if not topic:
            continue
        if ok:
            togri, jami = hisob.get(topic_id, (0, 0))
            # «Bilasiz» deyish uchun kamida IKKI savol kerak va
            # ikkalasi ham to'g'ri bo'lsin. Bitta savol — dalil emas.
            royxat = known if (jami >= 2 and togri == jami) else ishonchsiz
            if topic.name_uz_lat not in royxat:
                royxat.append(topic.name_uz_lat)
        else:
            if topic.name_uz_lat not in weak:
                weak.append(topic.name_uz_lat)
            if start_topic is None:
                start_topic = topic

    # Diagnostika tarixi (bepulga haftalik cheklov shu asosda ishlaydi)
    user.last_placement_at = datetime.utcnow()
    user.placement_level = level
    user.placement_percent = pct
    user.placement_weak = weak[:12]     # cooldown xabarida ko'rsatiladi
    await session.commit()

    # Meta'ga «test tugadi» signali: faqat reklama orqali kelganlarga,
    # bir bosish uchun bir marta. Sozlanmagan bo‘lsa hech narsa qilmaydi.
    from bot.services.sotuv import reklama_bosish as _rb
    await _rb.test_tugadi_xavfsiz(session, user, foiz=pct)

    lines = [
        f"🎯 <b>Daraja aniqlandi!</b>\n",
        f"Natija: <b>{correct}/{total}</b> · <b>{pct}%</b>",
        f"Darajangiz: <b>{level}</b>",
        f"<i>{hint}</i>\n",
    ]
    if known:
        lines.append(f"✅ <b>Bilasiz:</b> {_h(', '.join(known[:5]))}"
                     + (" …" if len(known) > 5 else ""))
    if ishonchsiz:
        # Ataylab yumshoqroq: bitta savol mavzuni bilishni isbotlamaydi.
        lines.append("🟢 <b>To'g'ri javob berdingiz:</b> "
                     + _h(', '.join(ishonchsiz[:5]))
                     + (" …" if len(ishonchsiz) > 5 else "")
                     + "\n<i>Bir savol — hali dalil emas; mavzuni "
                       "ochsangiz aniqroq ko'rinadi.</i>")
    if weak:
        lines.append(f"📌 <b>Ishlash kerak:</b> {_h(', '.join(weak[:5]))}" + (" …" if len(weak) > 5 else ""))

    kb_rows = []
    if start_topic:
        lines.append(f"\n🚀 <b>Shundan boshlang:</b> {_h(start_topic.icon)} {_h(start_topic.name_uz_lat)}")
        kb_rows.append([InlineKeyboardButton(
            text=f"▶️ Boshlash: {start_topic.name_uz_lat[:24]}",
            callback_data=f"jrn:topic:{start_topic.id}")])
    else:
        lines.append("\n🏆 Barcha savolga to'g'ri javob berdingiz — zo'r! Istalgan mavzudan davom eting.")
    kb_rows.append([InlineKeyboardButton(text="📚 Barcha mavzular", callback_data="jrn:topics")])

    await state.clear()
    await message.answer("\n".join(lines), reply_markup=InlineKeyboardMarkup(inline_keyboard=kb_rows))

    # ── Bepul foydalanuvchiga: natijaga bog'langan ILIQ taklif ──
    if not is_premium(user):
        await asyncio.sleep(1.2)
        n_weak = len(weak)
        first = _h(start_topic.name_uz_lat) if start_topic else None

        if pct >= 80:
            head = (f"🎉 <b>{pct}% — juda yaxshi natija!</b>\n\n"
                    "Poydevoringiz mustahkam. Endi kerak bo'lgani — "
                    "<b>qolgan bo'shliqlarni yopish</b> va sertifikat balini ko'tarish.")
        elif pct >= 50:
            head = (f"💪 <b>{pct}% — yaxshi boshlanish!</b>\n\n"
                    f"Asosini bilasiz, lekin <b>{n_weak} ta mavzuda</b> bo'shliq bor. "
                    "Aynan shularni yopsangiz — natija keskin ko'tariladi.")
        else:
            head = (f"📌 <b>{pct}% — hozircha shunday, lekin bu muammo emas.</b>\n\n"
                    f"Sizga aniq <b>{n_weak} ta mavzu</b> bo'yicha tushuntirish kerak. "
                    "To'g'ri ketma-ketlikda o'rgansangiz — bu tez to'g'rilanadi.")

        start_line = f"\n🚀 Boshlash nuqtangiz: <b>{first}</b>\n" if first else "\n"

        await message.answer(
            f"{head}\n"
            f"{start_line}\n"
            "🧪 Hoziroq bepul test bilan boshlashingiz mumkin.\n\n"
            "🎓 <b>Milliy Sertifikat kursi</b> shu yo'lni tayyor holda beradi: "
            "har mavzuga video dars, 80% chegarasi bilan adaptiv dastur va "
            "qiynalganda ustoz yordami.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🎓 Kurs haqida", callback_data="course:info")],
                [InlineKeyboardButton(text="🧪 Hozircha bepul test", callback_data="jrn:topics")],
            ]),
        )
