"""Adaptiv o'quv sikli (journey).

Oqim (qo'lyozma dizayn asosida):
  Mavzular → mavzu → mutaxassis VIDEOSI → TEST → tushunmasa "Tushunmadim" → kichik video
  → yakun: ≥80% → keyingi mavzu ochiladi · <80% → qayta ishlash (+ N marta yiqilsa mentorga xabar)
"""
from datetime import datetime
from html import escape as _h

from aiogram import Router, F
from aiogram.types import (BufferedInputFile, CallbackQuery,
                           InlineKeyboardButton, InlineKeyboardMarkup,
                           Message)
from aiogram.fsm.context import FSMContext
# `SkipHandler` fayl ichida ishlatilardi, lekin IMPORT QILINMAGAN edi —
# ya'ni «sessiya yo'qolgan» himoyasi ishga tushsa `NameError` berardi.
from aiogram.dispatcher.event.bases import SkipHandler
from sqlalchemy import select, func

from bot.config import settings
from bot import matnlar
from bot.services.oquv.subject import joriy_fan
from bot.database import (User, Test, Topic, Subject, Lesson, Subtopic,
                          UserTopicProgress, MentorAlert,
                          OCHIQ_TOGRI, OCHIQ_XATO)
from bot.states import JourneyFlow, SavolFikri
from bot.keyboards import (
    journey_topics_keyboard, journey_video_kb, journey_answer_kb,
    journey_after_answer_kb, journey_birga_kb, journey_qism_result_kb,
    journey_result_kb,
)
from bot.services import bildirgi
from bot.services import latex_render
from bot.services.oquv.test_engine import record_attempt, is_premium
# O'zlashtirish chegarasi — YAGONA MANBA (`sozlama.Sozlama`). Bu yerda
# nusxa yozilmaydi: darvoza ham, mentor eskalatsiyasi ham bir xil
# raqamdan ishlasin (11- va 13-bandlar).
from bot.services.oquv.adaptiv import OZLASHTIRISH as OZLASHTIRISH_CHEGARASI
from bot.services.oquv import xabar_navbati
from bot.models_oquv import FIKR_XABARI, XATO_XABARI

router = Router()

# Bepul sessiya hajmi va kunlik chegara — `bot/services/sotuv/tarif.py` da
# (yagona manba: bot ham, mini ilova ham o'shani chaqiradi).


# ==================== YORDAMCHI FUNKSIYALAR ====================

def _grade(pct: int) -> str:
    if pct >= 90:
        return "🌟 Zo'r"
    if pct >= 80:
        return "👍 Yaxshi"
    if pct >= 60:
        return "📊 O'rta"
    return "📚 Past"


async def _get_progress(session, user_id: int, topic_id: int) -> UserTopicProgress | None:
    return (await session.execute(
        select(UserTopicProgress).where(
            UserTopicProgress.user_id == user_id,
            UserTopicProgress.topic_id == topic_id,
        )
    )).scalar_one_or_none()


def _test_qatori(topic_id: int, savol_bor: bool) -> list:
    """«Testni boshlash» qatori — savol bo'lsagina.

    Bo'sh ro'yxat qaytadi, ya'ni chaqiruvchi `qatorlar += ...` bilan
    ishlatadi va shart har joyda takrorlanmaydi.
    """
    if not savol_bor:
        return []
    return [[InlineKeyboardButton(
        text="✅ Testni boshlash", callback_data=f"jrn:start:{topic_id}")]]


async def _savol_bormi(session, topic_id: int) -> bool:
    """Mavzuda nashrdagi savol bormi.

    NEGA HAR JOYDA. «✅ Testni boshlash» sakkiz joyda quriladi:
    mavzu ekrani, nazariya ro'yxati, qo'llanma betlari, qism
    nazariyasi, matnli dars… Ularning faqat bittasi savolni
    tekshirardi. Natijada o'quvchi ekranda «Savollar tayyorlanmoqda»
    deb o'qib, pastda o'sha tugmani ko'rardi va bosganda «bu
    mavzuda hali savol yo'q» degan oyna chiqardi (foydalanuvchi
    ekrani, 06.09.2026).
    """
    return bool((await session.execute(
        select(Test.id).where(Test.topic_id == topic_id,
                              Test.is_published.is_(True)).limit(1)
    )).scalar_one_or_none())


async def _npdf_bormi(session, topic_id: int) -> bool:
    """Mavzuda tayyor nazariya qo'llanmasi bormi.

    `_mavzu_darsini_yubor` videosi yo'q mavzuda aynan shuni yuboradi,
    ya'ni material ekranda ochiladimi degan savolga javob beradi.
    """
    from bot.services import nazariya_pdf as npdf

    return bool(await npdf.mavzu_qismlari(session, topic_id))


async def _nazariyani_belgila(session, user_id: int, topic_id: int) -> None:
    """«Nazariya ochildi» belgisi — test tugmasi shunga qarab ochiladi.

    Talab (06.09.2026): o'quvchi avval mavzu bilan tanishsin (matn,
    qo'llanma, video), KEYIN testga kirsin. Tayyorgarliksiz test
    mavzuni «bilinmadi» qilib qo'yardi va o'quvchi sababini bilmasdi.

    Belgi qaytarilmaydi: bir marta ochilgan nazariya ochilgan bo'lib
    qoladi, aks holda mavzuga har qaytishda yana majburlanardi.
    """
    prog = await _get_or_create_progress(session, user_id, topic_id)
    if not prog.nazariya_korildi:
        prog.nazariya_korildi = True
        await session.commit()


async def _get_or_create_progress(session, user_id: int, topic_id: int) -> UserTopicProgress:
    prog = await _get_progress(session, user_id, topic_id)
    if prog is None:
        prog = UserTopicProgress(user_id=user_id, topic_id=topic_id)
        session.add(prog)
        await session.commit()
        await session.refresh(prog)
    return prog


async def _qism_darsi(session, subtopic_id: int) -> Lesson | None:
    """Qism mavzuning videosi — yangi bog'lanish, so'ng eskisi.

    1) `subtopic_id` bo'yicha (mutaxassis qismga yuklagani),
    2) topilmasa — shu qismning usul turlariga yuklangan eski videolar.

    Ikkinchi yo'l tashlab ketilmadi: serverdagi mavjud videolar aynan
    usul turiga bog'langan va ular yo'qolmasligi kerak.
    """
    from bot.database import MethodType

    dars = (await session.execute(
        select(Lesson).where(Lesson.subtopic_id == subtopic_id,
                             Lesson.is_published.is_(True))
        .order_by(Lesson.order, Lesson.id.desc()))).scalars().first()
    if dars is not None:
        return dars
    return (await session.execute(
        select(Lesson).where(
            Lesson.is_published.is_(True),
            Lesson.method_type_id.in_(
                select(MethodType.id).where(
                    MethodType.subtopic_id == subtopic_id)),
        ).order_by(Lesson.order, Lesson.id))).scalars().first()


async def _get_main_lesson(session, topic_id: int) -> Lesson | None:
    """Mavzu ochilganda ko'rsatiladigan video.

    Mavzu darajasida alohida «katta video» endi yo'q — video faqat qism
    mavzuga yuklanadi. Shuning uchun mavzu ochilganda o'sha mavzudagi
    BIRINCHI qismning videosi ko'rsatiladi.

    Tartib:
      1) tartibi bo'yicha birinchi qismning videosi,
      2) eski `kind="main"` yozuvlari (arxivlanmagani qolgan bo'lsa),
      3) mavzuga biriktirilgan istalgan videoli dars.

    Nomi ataylab saqlangan: yetti joydan chaqiriladi va
    `tests/test_olik_tugmalar.py` manba matnida aynan shu nomni qidiradi.
    """
    dars = (await session.execute(
        select(Lesson)
        .join(Subtopic, Subtopic.id == Lesson.subtopic_id)
        .where(Subtopic.topic_id == topic_id,
               Lesson.is_published.is_(True))
        .order_by(Subtopic.order, Subtopic.id, Lesson.order, Lesson.id)
    )).scalars().first()
    if dars is not None:
        return dars

    dars = (await session.execute(
        select(Lesson).where(
            Lesson.topic_id == topic_id, Lesson.kind == "main",
            Lesson.is_published.is_(True)
        ).order_by(Lesson.order)
    )).scalars().first()
    if dars is not None:
        return dars

    # Videolar ko'pincha usul turiga yuklangan — mavzuda video bor bo'lsa
    # o'quvchi uni ko'rishi kerak, qaysi darajaga bog'langanidan qat'i nazar.
    return (await session.execute(
        select(Lesson).where(
            Lesson.topic_id == topic_id,
            Lesson.is_published.is_(True),
            Lesson.tg_file_id.isnot(None),
        ).order_by(Lesson.order, Lesson.id))).scalars().first()


async def _get_micro_lesson(session, test: Test) -> Lesson | None:
    """Savolga mos videoni topish — aniqdan umumiyga qarab:

    1) aynan shu savolga biriktirilgan video,
    2) savolning usul turiga (method_type) biriktirilgan video,
    3) savol usuli tegishli QISM mavzuning videosi,
    4) mavzu darajasidagi umumiy video (na savolga, na usulga bog'langan).

    Boshqa usulga biriktirilgan video QAYTARILMAYDI — mavzu bir xil bo'lsa ham
    u boshqa misolni tushuntiradi. Mos video bo'lmasa None → matnli tushuntirish.

    3-bosqich alohida so'rov bilan ketadi, chunki qism videosi `kind="micro"`
    emas — quyidagi filtrga tushmaydi.
    """
    from bot.database import MethodType

    lessons = (await session.execute(
        select(Lesson).where(
            Lesson.topic_id == test.topic_id, Lesson.kind == "micro", Lesson.is_published == True
        ).order_by(Lesson.order)
    )).scalars().all()

    for l in lessons:
        if l.test_id == test.id:
            return l

    if test.method_type_id:
        for l in lessons:
            if l.method_type_id == test.method_type_id:
                return l

        qism_id = (await session.execute(
            select(MethodType.subtopic_id)
            .where(MethodType.id == test.method_type_id))).scalar()
        if qism_id:
            dars = await _qism_darsi(session, qism_id)
            if dars is not None:
                return dars

    for l in lessons:
        if l.method_type_id is None and l.test_id is None:
            return l
    return None


async def _send_lesson_video(bot, chat_id: int, lesson: Lesson,
                             caption: str = "", state=None) -> bool:
    """Videoni yuborish: file_id → kanaldan copy → video_url (link).

    `state` berilsa, yuborilgan xabar id si sessiyaga yoziladi va keyingi
    savolga o'tishda chatdan o'chiriladi — ko'rilgan video suhbatda
    to'planib qolmaydi.
    """
    yuborilgan = []

    # Har usul alohida sinaladi: file_id boshqa bot ostida yuklangan bo'lsa
    # Telegram uni tanimaydi ("wrong file identifier"). Ilgari shu yerda
    # oqim to'xtardi va o'quvchi videosiz qolardi — endi kanaldagi nusxa
    # va havola ham sinab ko'riladi.
    try:
        if lesson.tg_file_id:
            # supports_streaming SHART: usiz Telegram videoni oddiy fayl deb
            # hisoblaydi va o'quvchi ko'rishdan oldin BUTUN faylni yuklab
            # olishga majbur bo'ladi. U bilan esa ijro darrov boshlanadi va
            # faqat ko'rilgan qismi yuklanadi.
            xabar = await bot.send_video(
                chat_id, lesson.tg_file_id,
                caption=caption or None,
                supports_streaming=True,
            )
            yuborilgan.append(xabar.message_id)
    except Exception:
        import logging
        logging.warning("Video file_id ishlamadi (dars %s), zaxira usul",
                        lesson.id)

    try:
        if yuborilgan:
            pass
        elif lesson.tg_channel_id and lesson.tg_message_id:
            xabar = await bot.copy_message(
                chat_id, from_chat_id=lesson.tg_channel_id,
                message_id=lesson.tg_message_id)
            yuborilgan.append(getattr(xabar, "message_id", None))
            if caption:
                izoh = await bot.send_message(chat_id, caption)
                yuborilgan.append(izoh.message_id)
        elif lesson.video_url:
            xabar = await bot.send_message(
                chat_id, f"{caption}\n🎬 {lesson.video_url}".strip())
            yuborilgan.append(xabar.message_id)
        else:
            return False
    except Exception:
        import logging
        logging.exception("Journey video yuborishda xato")
        return False

    if not yuborilgan:
        return False

    if state is not None:
        for xabar_id in yuborilgan:
            if xabar_id:
                await _video_eslab_qol(state, xabar_id)
    return True


# ---------------------------------------------------------------------------
# Sessiya kartasi — chatda bitta xabar
# ---------------------------------------------------------------------------
# Savol, javob izohi va keyingi savol bitta xabarning o'rniga yoziladi.
# Telegram rasm va matnni bitta xabarda almashtira olmaydi, shuning uchun
# tur o'zgarganda eski xabar o'chirilib, yangisi yuboriladi — ekranda
# baribir bitta karta qoladi.

async def _karta(bot, chat_id: int, state: FSMContext, *, matn: str = "",
                 png: bytes | None = None, kb=None,
                 eskisini_saqla: bool = False) -> None:
    """Sessiya kartasi — bitta xabar o'rnida yangilanadi.

    `eskisini_saqla` — oldingi xabarni O'CHIRMAY, yangisini yuboradi.
    Javob ekrani shu bilan chiqadi: ilgari javob savolning ustiga
    yozilardi va savol chatdan yo'qolardi. O'quvchi «nimaga xato
    qildim» deb qaraydigan narsa — aynan savol matni; u yo'qolsa
    yechim ham yarim tushuniladi (talab, 04.09.2026).

    SAQLANGAN KARTA KEYINGI SAVOLDA O'CHIRILADI. `eskisini_saqla`
    kartaning id sini `jrn_msg_id` dan chiqarib yuborardi va savol
    chatda ABADIY qolib ketardi: har javobdan keyin bittadan
    yig'ilib, o'quvchi bir xil ko'rinishdagi o'nlab kartani ko'rardi
    va eskilarining A/B/C/D tugmalarini ham bosa olardi
    (05.09.2026 da skrinshot bilan tasdiqlandi). Endi id
    `jrn_eski_kartalar` ga yoziladi va keyingi karta yuborilishidan
    oldin o'chiriladi — javob ekrani ko'rinib turgan paytda savol
    baribir joyida qoladi.
    """
    data = await state.get_data()
    xabar_id = data.get("jrn_msg_id")
    turi = data.get("jrn_msg_turi")
    yangi_turi = "photo" if png else "text"

    # Videolar ko'rilgan bo'lsa — keyingi qadamda tozalanadi
    await _videolarni_tozala(bot, chat_id, state)

    if eskisini_saqla:
        if xabar_id:
            eskilar = list(data.get("jrn_eski_kartalar", []))
            eskilar.append(xabar_id)
            await state.update_data(jrn_eski_kartalar=eskilar)
        xabar_id = None          # tahrir ham, o'chirish ham qilinmaydi
    else:
        await _eski_kartalarni_tozala(bot, chat_id, state)

    if xabar_id and turi == yangi_turi:
        try:
            if png:
                from aiogram.types import BufferedInputFile, InputMediaPhoto
                await bot.edit_message_media(
                    chat_id=chat_id, message_id=xabar_id,
                    media=InputMediaPhoto(
                        media=BufferedInputFile(png, filename="savol.png"),
                        caption=matn[:1024], parse_mode="HTML"),
                    reply_markup=kb)
            else:
                await bot.edit_message_text(
                    matn, chat_id=chat_id, message_id=xabar_id,
                    reply_markup=kb, disable_web_page_preview=True)
            return
        except Exception:
            pass                      # tahrir bo'lmadi — yangisini yuboramiz

    if xabar_id:
        try:
            await bot.delete_message(chat_id, xabar_id)
        except Exception:
            pass

    if png:
        from aiogram.types import BufferedInputFile
        xabar = await bot.send_photo(
            chat_id, BufferedInputFile(png, filename="savol.png"),
            caption=matn[:1024], reply_markup=kb)
    else:
        xabar = await bot.send_message(chat_id, matn, reply_markup=kb,
                                       disable_web_page_preview=True)

    await state.update_data(jrn_msg_id=xabar.message_id,
                            jrn_msg_turi=yangi_turi)


async def _eski_kartalarni_tozala(bot, chat_id: int,
                                  state: FSMContext) -> None:
    """Javob ekrani uchun saqlab qo'yilgan savol kartalarini o'chiradi.

    Xato yutiladi: Telegram 48 soatdan eski xabarni o'chirtirmaydi va
    o'quvchi kartani o'zi ham o'chirgan bo'lishi mumkin. Ikkalasi ham
    sessiyani to'xtatadigan sabab emas.
    """
    data = await state.get_data()
    eskilar = data.get("jrn_eski_kartalar") or []
    if not eskilar:
        return
    for xabar_id in eskilar:
        try:
            await bot.delete_message(chat_id, xabar_id)
        except Exception:
            pass
    await state.update_data(jrn_eski_kartalar=[])


async def _video_eslab_qol(state: FSMContext, xabar_id: int) -> None:
    """Sessiya davomida yuborilgan video xabarini ro'yxatga qo'shadi."""
    data = await state.get_data()
    royxat = list(data.get("jrn_video_ids", []))
    royxat.append(xabar_id)
    await state.update_data(jrn_video_ids=royxat)


async def _videolarni_tozala(bot, chat_id: int, state: FSMContext) -> None:
    """Ko'rilgan videolarni chatdan olib tashlaydi."""
    data = await state.get_data()
    royxat = data.get("jrn_video_ids") or []
    if not royxat:
        return
    for xabar_id in royxat:
        try:
            await bot.delete_message(chat_id, xabar_id)
        except Exception:
            pass
    await state.update_data(jrn_video_ids=[])


async def _topic_by_id(session, topic_id: int) -> Topic | None:
    return (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()


BOSHQA_FAN_OGOHI = "Bu mavzu boshqa fandan — fan almashtirilgan"


async def mavzu_boshqa_fandanmi(session, user: User, topic_id: int) -> bool:
    """Mavzu joriy fanga tegishli EMASmi (29.09.2026).

    Fan almashtirilgach eski xabardagi tugmalar (`jrn:topic:`,
    `jrn:start:`, `jrn:takror:`) boshqa fan mavzusini ochib yuborardi.
    Mavzu topilmasa — False (u holatni handlerning o'zi hal qiladi).
    """
    fan_id = getattr(user, "current_subject_id", 1) or 1
    mavzu_fani = (await session.execute(
        select(Topic.subject_id).where(Topic.id == topic_id)
    )).scalar_one_or_none()
    return mavzu_fani is not None and mavzu_fani != fan_id


async def _boshqa_fan_tugmasi(callback: CallbackQuery, session, user: User,
                              topic_id: int) -> bool:
    """Eski tugma boshqa fan mavzusiga olib borsa — ogohlantirib, joriy
    fan mavzulariga qaytaradi. True — handler shu yerda to'xtasin."""
    if not await mavzu_boshqa_fandanmi(session, user, topic_id):
        return False
    await callback.answer(BOSHQA_FAN_OGOHI, show_alert=False)
    await render_topics(callback.message, session, user)
    return True


# ==================== MAVZULAR RO'YXATI ====================

async def render_topics(target: Message, session, user: User, edit: bool = False):
    current_subject_id = getattr(user, "current_subject_id", 1) or 1
    subject = (await session.execute(
        select(Subject).where(Subject.id == current_subject_id)
    )).scalar_one_or_none()

    if subject and subject.code == "math_sert":
        from bot.handlers.umumiy.common import sertifikat_purchase_message
        await sertifikat_purchase_message(target, user)
        return

    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == current_subject_id, Topic.section_no > 0).order_by(Topic.order)
    )).scalars().all()

    if not topics:
        await target.answer("📚 Bu fanda hali mavzular yo'q. 🔄 Fan tugmasidan boshqa fan tanlang.")
        return

    # Qaysi mavzular o'zlashtirilgan (✅)
    progress_rows = (await session.execute(
        select(UserTopicProgress).where(UserTopicProgress.user_id == user.id)
    )).scalars().all()
    progress_map = {p.topic_id: p.mastered for p in progress_rows}

    # ── DARSLIK RO'YXATI — KIRISH EKRANI ──
    #
    # Talab (06.09.2026): «botga kirdi -> oynada 6-sinf Tarix, 9-sinf
    # O'zbekiston tarixi ... qaysi darslikni o'qimoqchisiz. Ustiga
    # bosganda birdan o'sha darslik ichiga kirsin -> mavzular
    # ro'yxati».
    #
    # NEGA DARAJA TESTIDAN OLDIN. Sinov testi taklifi `return` bilan
    # tugaydi, ya'ni u yo'lni to'sardi: darslik ro'yxatiga faqat
    # «Baribir barcha mavzular» orqali, ikki ekran narida yetib
    # borilardi. Endi taklif SHU ekrandagi tugma bo'lib qoladi —
    # yo'qolmaydi, lekin kitobni tanlashga xalaqit ham bermaydi.
    from bot.services import adaptiv

    darsliklar = {t.section_no for t in topics}
    # FIZIKA VA MATEMATIKA — RO'YXATSIZ (29.09.2026): o'quvchiga bloklar
    # ro'yxati ko'rsatilmaydi, bot sinov testida aniqlangan BILMAGAN
    # mavzuni o'zi ochadi (pastdagi «Mavzuni BOT tanlaydi» yo'li). Tarix
    # va boshqa fanlar hozirgidek — darslik/blok ro'yxati.
    #
    # 11.10.2026 — MAJBURIY EMAS: fizika va matematikada ham o'quvchi
    # bo'lim/mavzuni O'ZI tanlaydi. Botning tavsiyasi (zaif mavzu) yo'qolmaydi
    # — ro'yxat tepasida «🎯 Tavsiya» tugmasi bo'lib turadi.
    zaifdan = bool(subject and subject.code in adaptiv.ZAIFDAN_BOSHLANADIGAN_FANLAR)
    royxatsiz = False
    if len(darsliklar) > 1 and not royxatsiz:
        kb = _blocks_keyboard(topics, progress_map)
        keyingi = await adaptiv.keyingi_mavzu(session, user)
        if keyingi is not None:
            # Bir bosishda to'xtagan joyidan davom etadi — avtomatik
            # tanlov yo'qolmasin.
            kb.inline_keyboard.insert(0, [InlineKeyboardButton(
                text=(f"🎯 Tavsiya: {keyingi.name_uz_lat[:30]}" if zaifdan
                      else f"▶️ Davom etish: {_qisqa(keyingi.name_uz_lat, 32)}"),
                callback_data=f"jrn:topic:{keyingi.id}")])
        if is_premium(user) and not user.last_placement_at:
            kb.inline_keyboard.append([InlineKeyboardButton(
                text="🎯 Avval darajani aniqlash",
                callback_data="plc:intro")])
        nomi = f"{subject.icon} {subject.name_uz_lat}" if subject else "Mavzular"
        matn = ((f"📚 <b>{_h(nomi)}</b>{chr(10)}{chr(10)}"
                 f"Istalgan bo'limni tanlang — ichida mavzular, nazariya va "
                 f"testlar bor 👇{chr(10)}"
                 f"<i>🎯 Tavsiya — bot siz uchun tanlagan mavzu (majburiy "
                 f"emas).</i>") if zaifdan else
                (f"<b>{_h(nomi)} — bo‘limlar</b>{chr(10)}{chr(10)}"
                 f"Qaysi bo‘limni ochamiz? 👇{chr(10)}"
                 f"<i>▫️ boshlanmagan · 🟢 jarayonda · ✅ tugagan</i>"))
        if edit:
            try:
                await target.edit_text(matn, reply_markup=kb)
                return
            except Exception:
                pass
        await target.answer(matn, reply_markup=kb)
        return

    # ── KURS A'ZOSI, lekin hali daraja aniqlamagan → avval sinov testi ──
    if is_premium(user) and not user.last_placement_at:
        text = (
            "🎓 <b>Kursga xush kelibsiz!</b>\n\n"
            "Vaqtingizni tejash uchun avval qisqa <b>sinov testi</b> beraman — "
            "qaysi mavzularni bilishingizni aniqlab, <b>bilmaganidan boshlaymiz</b>.\n\n"
            "Bu — sertifikatga eng qisqa yo'l. 🎯"
        )
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎯 Darajani aniqlash", callback_data="plc:intro")],
            [InlineKeyboardButton(text="📚 Baribir barcha mavzular", callback_data="jrn:blocks")],
        ])
        if edit:
            try:
                await target.edit_text(text, reply_markup=kb); return
            except Exception:
                pass
        await target.answer(text, reply_markup=kb)
        return

    # ── DARSLIK FANI: avval KITOB tanlanadi ──
    #
    # Tarix darslik bo'yicha o'qiladi (11 kitob: «6-sinf. Qadimgi dunyo
    # tarixi», «7-sinf. O'zbekiston tarixi» …). Talab 06.09.2026:
    # «botga kirdi — oynada 6-sinf Tarix, 9-sinf O'zb tarixi; qaysi
    # darslikni o'qimoqchisiz deb so'ralsin».
    #
    # Bu yerda adaptiv tanlov TO'G'RI KELMAYDI: u testi bor mavzuni
    # qidiradi va o'quvchini kitobning o'rtasidan boshlatardi
    # (6-sinfning 49 darsidan 16 tasida test bor).
    darslik = any((t.code or "").startswith("trd_") for t in topics)
    if darslik:
        sarlavha = ((subject.icon + " " + subject.name_uz_lat)
                    if subject else "Darsliklar")
        matn = (f"📚 <b>{_h(sarlavha)}</b>\n\n"
                "Qaysi darslikni o'qiymiz?")
        kb = _blocks_keyboard(topics, progress_map)
        if edit:
            try:
                await target.edit_text(matn, reply_markup=kb)
                return
            except Exception:
                pass
        await target.answer(matn, reply_markup=kb)
        return

    # ── Mavzuni BOT tanlaydi ──
    #
    # Talab: uzun ro'yxat ko'rsatilmasin. O'quvchi 108 ta mavzudan
    # qaysi birini tanlashni bilmaydi — u shu yerda adashadi va ketadi.
    # Shuning uchun bot bilmagan birinchi mavzuni o'zi ochadi; ro'yxat
    # esa faqat ataylab so'ralganda («Boshqa mavzu») chiqadi.
    from bot.services import adaptiv

    # TAKROR BIRINCHI NAVBATDA.
    #
    # O'zlashtirilgan mavzu 7 / 30 / 90 kundan keyin qisqa tekshiruvga
    # qaytadi. Nega yangi mavzudan OLDIN: unutilgan asos ustiga yangi
    # mavzu qo'yish behuda — imtihonda ikkalasi ham yiqiladi.
    muddati_kelgan = await adaptiv.takror_kerak(session, user)
    if muddati_kelgan:
        holat = muddati_kelgan[0]
        mavzu = await _topic_by_id(session, holat.topic_id)
        if mavzu is not None:
            kun = adaptiv.TAKROR_ORALIQLARI[
                min(holat.takror_bosqichi or 1, len(adaptiv.TAKROR_ORALIQLARI)) - 1]
            matn = (
                f"🔁 <b>Takror vaqti</b>\n\n"
                f"<b>{_h(mavzu.name_uz_lat)}</b> mavzusini {kun} kun oldin "
                f"o'zlashtirgansiz. Esda qolganini tekshiramiz — "
                f"<b>{adaptiv.TAKROR_SAVOLLARI} ta savol</b>, ko'p vaqt "
                f"olmaydi.\n\n"
                f"<i>Unutilgan mavzu imtihonda bilinadi — shuning uchun "
                f"vaqti-vaqti bilan qaytamiz.</i>")
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🔁 Takrorni boshlash",
                                      callback_data=f"jrn:takror:{mavzu.id}")],
                [InlineKeyboardButton(text="⏭ Keyinroq",
                                      callback_data="jrn:takror_keyin")],
            ])
            if edit:
                try:
                    await target.edit_text(matn, reply_markup=kb)
                    return
                except Exception:
                    pass
            await target.answer(matn, reply_markup=kb)
            return

    keyingi = await adaptiv.keyingi_mavzu(session, user)

    if keyingi is not None:
        await _mavzu_ekrani(target, session, user, keyingi.id, edit=edit)
        return

    subject_name = (subject.icon + " " + subject.name_uz_lat) if subject else "Mavzular"
    text = (f"🏆 <b>{_h(subject_name)}</b>\n\n"
            "Bu fandagi barcha mavzular o'zlashtirilgan!\n"
            "Mock test bilan o'zingizni sinab ko'ring yoki mavzularni "
            "takrorlang.")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎓 Mock test", callback_data="mk:list")],
        [InlineKeyboardButton(text="📚 Mavzular ro'yxati",
                              callback_data="jrn:blocks")],
    ])
    if edit:
        try:
            await target.edit_text(text, reply_markup=kb); return
        except Exception:
            pass
    await target.answer(text, reply_markup=kb)


def _qisqa(matn: str, n: int) -> str:
    """Tugma matnini so'z o'rtasida emas, «…» bilan qisqartiradi (19.12.2026)."""
    matn = (matn or "").strip()
    return matn if len(matn) <= n else matn[:n - 1].rstrip(" ,.:;—-") + "…"


def _blocks_keyboard(topics: list, progress_map: dict) -> InlineKeyboardMarkup:
    """14 blok — har birida o'zlashtirilgan mavzular soni ko'rinadi."""
    blocks = {}
    for t in topics:
        b = blocks.setdefault(t.section_no, {"name": t.section or "Bo'lim", "total": 0, "done": 0})
        b["total"] += 1
        if progress_map.get(t.id):
            b["done"] += 1
    rows = []
    for no in sorted(blocks):
        b = blocks[no]
        mark = "✅" if b["done"] == b["total"] else ("🟢" if b["done"] else "▫️")
        rows.append([InlineKeyboardButton(
            text=f"{mark} {_qisqa(b['name'], 34)} · {b['done']}/{b['total']}",
            callback_data=f"jrn:blk:{no}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "jrn:blocks")
async def cb_blocks(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Diagnostikani o'tkazib, to'g'ridan bloklarni ko'rsatish."""
    await state.clear()
    sid = getattr(user, "current_subject_id", 1) or 1
    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == sid, Topic.section_no > 0).order_by(Topic.order)
    )).scalars().all()
    prog = {p.topic_id: p.mastered for p in (await session.execute(
        select(UserTopicProgress).where(UserTopicProgress.user_id == user.id))).scalars().all()}
    kb = _blocks_keyboard(topics, prog)
    try:
        await callback.message.edit_text("📚 <b>Bo‘limlar</b>\n\nBo‘limni tanlang 👇", reply_markup=kb)
    except Exception:
        await callback.message.answer("📚 <b>Bo‘limlar</b>\n\nBo‘limni tanlang 👇", reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("jrn:blk:"))
async def cb_block_topics(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Blok ichidagi mavzular."""
    await state.clear()
    no = int(callback.data.split(":")[2])
    # Blok raqami fanlar bo'ylab takrorlanadi (matematikada ham, fizikada ham
    # 1-blok bor), shuning uchun fan filtri shart — aks holda blok ichida
    # boshqa fanning mavzulari chiqib ketadi.
    sid = getattr(user, "current_subject_id", 1) or 1
    topics = (await session.execute(
        select(Topic)
        .where(Topic.section_no == no, Topic.subject_id == sid)
        .order_by(Topic.order)
    )).scalars().all()
    if not topics:
        await callback.answer("Mavzu yo'q", show_alert=True); return
    prog = {p.topic_id: p.mastered for p in (await session.execute(
        select(UserTopicProgress).where(UserTopicProgress.user_id == user.id))).scalars().all()}
    sec = topics[0].section or f"{no}-blok"
    done = sum(1 for t in topics if prog.get(t.id))
    savolsiz = {t.id for t in topics} - set((await session.execute(
        select(Test.topic_id).where(
            Test.topic_id.in_([t.id for t in topics]),
            Test.is_published.is_(True)))).scalars().all())
    kb = journey_topics_keyboard(topics, prog, savolsiz=savolsiz)
    from bot.services.oquv import oraliq_mock as _om  # 23.11.2026: mavzular orasidagi mock testlar
    await _om.qoshish(session, kb, topics)
    await _om.bob_tugma(session, kb, topics, no)
    from bot.services.oquv import ms_qulf as _msq
    _yopiq = await _msq.yopiqlar(session, user, [t.id for t in topics])
    if _yopiq:
        for _q in kb.inline_keyboard:
            for _b in _q:
                if (_b.callback_data or '').startswith('jrn:topic:') and \
                        int(_b.callback_data.split(':')[2]) in _yopiq:
                    _b.text = '🔒 ' + _b.text
    kb.inline_keyboard.append([InlineKeyboardButton(text="⬅️ Bo‘limlar", callback_data="jrn:blocks")])
    text = f"📦 <b>{_h(sec)}</b>\n🎯 O‘zlashtirilgan: <b>{done}/{len(topics)}</b>\n\nMavzuni tanlang 👇"
    if _yopiq:
        text += "\n\n🔒 — darslikdagi tegishli mavzularning har biri 80% bilan tugatilgach ochiladi."
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("jrn:bob:"))
async def cb_bob_testlar(callback: CallbackQuery, state: FSMContext, session, user: User):
    """BOBLASHGAN TESTLAR — blok oxiridagi alohida bo'lim (16.12.2026)."""
    await state.clear()
    no = int(callback.data.split(":")[2])
    sid = getattr(user, "current_subject_id", 1) or 1
    topics = (await session.execute(
        select(Topic).where(Topic.section_no == no, Topic.subject_id == sid)
        .order_by(Topic.order))).scalars().all()
    from bot.services.oquv import oraliq_mock as _om
    mocklar = await _om.bob_mocklar(session, topics)
    if not mocklar:
        await callback.answer("Bu blokda boblashgan test hali yo'q", show_alert=True); return
    sec = topics[0].section or f"{no}-blok"
    qatorlar = [[InlineKeyboardButton(
        text=f"📝 {_om.bob_qisqa(m, sec)} · {m.question_count or 45} topshiriq",
        callback_data=f"mk:open:{m.id}")] for m in mocklar]
    qatorlar.append([InlineKeyboardButton(text="⬅️ Mavzular", callback_data=f"jrn:blk:{no}")])
    text = (f"📚 <b>BOBLASHGAN TESTLAR</b>\n{_h(sec)}\n\n"
            "Har bir bob bo'yicha Milliy sertifikat formatidagi test. "
            "Bobning mavzularini o'qib bo'lgach ishlang 👇")
    kb = InlineKeyboardMarkup(inline_keyboard=qatorlar)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "jrn:topics")
async def cb_topics(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    # Fizika/matematikada `render_topics` ro'yxat emas, bot tanlagan
    # mavzu kartasini ochadi — «⬅️ Mavzular» o'sha kartaga qaytib,
    # o'quvchi aylanib qolardi (10.10.2026). Bu fanlarda tugma
    # bloklar ro'yxatini ochadi.
    from bot.services import adaptiv
    sid = getattr(user, "current_subject_id", 1) or 1
    fan = (await session.execute(select(Subject).where(Subject.id == sid))).scalar_one_or_none()
    # 11.10.2026: endi bu fanlarda ham `render_topics` ro'yxat ochadi —
    # aylanish yo'q, maxsus yo'l kerak emas.
    if False and (fan is not None and fan.code in adaptiv.ZAIFDAN_BOSHLANADIGAN_FANLAR
            and fan.code != "math_sert"):
        await cb_blocks(callback, state, session, user)
        return
    await render_topics(callback.message, session, user, edit=True)
    await callback.answer()


# ==================== MAVZU EKRANI (video + testni boshlash) ====================

async def _keyingi_darslik_mavzusi(session, topic) -> "Topic | None":
    """Darslikdagi KEYINGI dars — tartib bo'yicha, testi bor-yo'qligidan qat'i nazar.

    NEGA ALOHIDA. `adaptiv.keyingi_mavzu` o'quv yo'lini BILIM bo'yicha
    tanlaydi: testi bor mavzularni saralaydi va o'zlashtirilmagan eski
    mavzuni oldinga qo'yadi. Milliy sertifikatga tayyorgarlik uchun
    to'g'ri, DARSLIK uchun noto'g'ri: darslik ketma-ket o'qiladi.

    Ikki oqibati bor edi (foydalanuvchi xabari 06.09.2026 — «tarix dars
    o'tilishi umuman tartibli ishlamayapti, 2 ta test to'g'ri ishlasa
    ham keyin mavzuga o'tmayapti»):

      * 6-sinfning 49 darsidan 16 tasida test bor. Qolgan 33 dars
        «keyingi mavzu» tanlovida umuman qatnashmasdi — o'quvchi
        3-darsdan 7-darsga sakrardi.
      * Testi yo'q darsning ekranida oldinga tugma UMUMAN yo'q edi:
        o'quvchi nazariyani o'qib bo'lib, o'sha yerda qamalib qolardi.

    Shuning uchun darslik daraxtida (`topics.code` = `trd_*`) keyingi
    dars TARTIB bo'yicha olinadi va u kitob ichida qoladi.
    """
    if not (topic.code or "").startswith("trd_"):
        return None
    return (await session.execute(
        select(Topic).where(
            Topic.subject_id == topic.subject_id,
            Topic.section_no == topic.section_no,
            Topic.order > topic.order,
        ).order_by(Topic.order).limit(1))).scalar_one_or_none()


async def _keyingi_dars(session, user: User, topic_id: int) -> "Topic | None":
    """Test tugagach taklif qilinadigan keyingi mavzu.

    Talab (06.09.2026): «testni ishlab bo'lgach keyingi mavzu tugmasi
    bo'lsin». Ilgari o'quvchi natija kartasida to'xtab qolardi va
    oldinga yo'l faqat ro'yxat orqali edi.

    Darslik tartibi (`_keyingi_darslik_mavzusi`) BIRINCHI: kitob
    ketma-ket o'qiladi. `adaptiv.keyingi_mavzu` esa o'zlashtirilmagan
    ESKI mavzuni oldinga qo'yadi — darslikda bu o'quvchini orqaga
    tashlardi. Darslik daraxtida bo'lmagan fanlarda esa aynan u
    kerak.

    Topilmasa `None` — chaqiruvchi tugmani qo'ymaydi, ekranga
    «keyingisi yo'q» degan qo'shimcha xabar chiqmaydi.
    """
    from bot.services import adaptiv

    topic = await _topic_by_id(session, topic_id)
    keyingi = (await _keyingi_darslik_mavzusi(session, topic)
               if topic is not None else None)
    if keyingi is None:
        keyingi = await adaptiv.keyingi_mavzu(session, user, chetla=topic_id)
    if keyingi is None or keyingi.id == topic_id:
        return None
    return keyingi


async def _mavzu_ekrani(target, session, user: User, topic_id: int,
                        edit: bool = False) -> None:
    """Mavzu ekrani. `cb_topic_screen` ham, bot o'zi tanlagan mavzu ham
    shu yerdan chiqadi — ikki nusxa kod bo'lmasin."""
    topic = await _topic_by_id(session, topic_id)
    if not topic:
        await target.answer(matnlar.topilmadi("Mavzu"))
        return

    from bot.services.oquv import ms_qulf as _msq
    if await _msq.ms_blokmi(session, topic_id) and \
            await _msq.ekran(target, session, user, topic_id, edit=edit):
        return

    prog = await _get_progress(session, user.id, topic_id)
    main_lesson = await _get_main_lesson(session, topic_id)
    has_video = main_lesson is not None

    premium = is_premium(user)
    status = "✅ O'zlashtirilgan" if (prog and prog.mastered) else "🔄 Davom etmoqda"
    acc = f" · Aniqlik: {prog.accuracy_percent}%" if prog and prog.total_attempts else ""

    if has_video:
        video_line = ("🎬 Mutaxassis videosi mavjud — avval ko'ring."
                      if premium else
                      "🔒 Mutaxassis videosi — <b>kurs a'zolariga</b>. Testni bepul ishlashingiz mumkin.")
    elif premium and await _npdf_bormi(session, topic_id):
        # Video yo'q — o'quvchini quruq qoldirmaymiz: nazariya
        # qo'llanmasi (yoki matnli dars) uning o'rnini bosadi.
        video_line = ("🎬 Video dars tez orada qo‘shiladi. Hozircha yuqoridagi "
                      "<b>nazariya</b>ni o‘qing, keyin testga o‘ting.")
    else:
        # Nazariya ham yo'q. Ilgari bu yerda ham «yuqorida nazariya
        # to'liq berilgan» deyilardi — ekranda esa hech narsa yo'q edi.
        # Bot bermagan narsasini va'da qilmasin.
        video_line = ("📖 Bu mavzu materiali tayyorlanmoqda."
                      if premium else
                      "ℹ️ Bu mavzuga video hali biriktirilmagan.")

    # Matn qisqa: o'quvchi mavzu nomini va holatini ko'rsa yetadi.
    # Qism-mavzular ro'yxati bu yerda ortiqcha edi — o'quvchi uni
    # o'qimaydi, ekran esa to'ladi.
    text = (
        f"{_h(topic.icon)} <b>{_h(topic.name_uz_lat)}</b>\n"
        f"{video_line}\n"
        f"Holat: {status}{acc}"
    )
    # Savoli bor-yo'qligini SO'RAYMIZ. Tarixda mavzularning ko'pi
    # hozircha faqat nazariya (06.09.2026: 339 dan 221 tasi). Ularda
    # «Testni boshlash» tugmasi bosilganda «savol yo'q» degan javob
    # chiqardi — bot bajara olmaydigan narsani va'da qilardi.
    savol_bor = bool((await session.execute(
        select(Test.id).where(Test.topic_id == topic_id,
                              Test.is_published.is_(True)).limit(1)
    )).scalar_one_or_none())
    if not savol_bor:
        text += "\n<i>Savollar tayyorlanmoqda — hozircha nazariya bor.</i>"

    # AVVAL TANISHISH, KEYIN TEST.
    #
    # Talab (06.09.2026): «o'quvchi mavzu bilan tanishib chiqdi,
    # videoni ko'rdi, qo'llanmani ham o'qib chiqdi. KEYIN o'sha
    # mavzuning testi chiqsin». Tayyorgarliksiz ishlangan test
    # mavzuni «bilinmadi» qilib qo'yardi va o'quvchi sababini
    # bilmasdi — u shunchaki hali o'qimagan edi.
    #
    # Faqat MAVJUD material talab qilinadi: videosi yo'q darsda video
    # kutilmaydi, aks holda tugma hech qachon ochilmasdi.
    # Material EKRANDA ochiladi: `_mavzu_darsini_yubor` mavzu
    # ochilishi bilan videoni (yoki nazariyaning birinchi betini)
    # yuboradi va tugmalar uning ostida turadi. Ya'ni kurs a'zosi
    # uchun tartib talab qilinganidek: material yuqorida, test
    # ostida.
    #
    # Gate faqat material YUBORILMAGAN holatda ushlab turadi —
    # o'shanda o'quvchi uni tugma bilan ochishi kerak. Aks holda
    # tugma umuman ochilmaydigan tuzoq bo'lardi: avtomatik
    # yuborilgan video «ko'rildi» deb yozilmaydi.
    npdf_bor = await _npdf_bormi(session, topic_id)
    korsatiladi = premium and (has_video or npdf_bor)
    material_bor = has_video or npdf_bor
    # DARVOZA FAQAT OCHILADIGAN MATERIAL BO'LSA USHLAB TURADI.
    #
    # Aks holda u darvoza emas, DEVOR bo'lib qolardi: ekranda «avval
    # nazariyani oching» yozuvi turadi, lekin nazariyani ochadigan
    # tugma ham, «Testni boshlash» tugmasi ham yo'q. Mavzu ochiladi-yu,
    # ichkariga yo'l yo'q.
    #
    # Fizikada aynan shunday bo'ldi (foydalanuvchi xabari 16.09.2026:
    # «o'rganish keyin ixtiyoriy mavzuni bossam kirmayapti»). Sabab
    # ikki holatning ustma-ust tushishi: fizika mavzularining ko'pida
    # video ham, nazariya qo'llanmasi ham yo'q, savollar esa 14.09 da
    # yuklandi — ya'ni `savol_bor` rost bo'ldi va darvoza yopildi.
    #
    # Ikki holat darvozadan ozod:
    #   * material umuman yo'q — o'quvchi «tanishib» chiqadigan narsa yo'q;
    #   * o'quvchi kurs a'zosi emas — material unga qulf, uni ochishni
    #     talab qilish mumkin emas (matn esa «testni bepul ishlashingiz
    #     mumkin» deb va'da beradi).
    tanishdi = (korsatiladi
                or not material_bor
                or not premium
                or bool(prog and (prog.nazariya_korildi
                                  or prog.main_video_watched)))
    if savol_bor and not tanishdi:
        text += ("\n<i>Avval nazariyani oching — keyin test "
                 "ochiladi.</i>")
    kb = journey_video_kb(topic_id, has_video, is_premium=premium,
                          savol_bor=savol_bor and tanishdi)
    # OLDINGA YO'L DARSLIKDA HAR DOIM OCHIQ. Testi yo'q darsda bu
    # yagona chiqish: usiz o'quvchi nazariyani o'qib bo'lgach, faqat
    # «Mavzular» ro'yxatiga qayta olardi va tartib yo'qolardi.
    keyingi_dars = await _keyingi_darslik_mavzusi(session, topic)
    if keyingi_dars is not None:
        kb.inline_keyboard.insert(
            len(kb.inline_keyboard) - 1,
            [InlineKeyboardButton(
                text=f"➡️ Keyingi dars: {keyingi_dars.name_uz_lat[:26]}",
                callback_data=f"jrn:topic:{keyingi_dars.id}")])
    # Mavzu videosi yo'q — bo'shliqni nazariya bilan yopamiz. Tushuntirish
    # rasm bo'lib chiqadi: formulalar, kasr va darajalar oddiy matnda
    # buziladi, rasmda esa kitobdagidek ko'rinadi.
    if not has_video and premium:
        from bot.services import ai as _ai
        from bot.services import nazariya_pdf as _npdf

        # Tayyor PDF qo'llanma bo'lsa, AI umuman kerak emas
        pdf_bor = bool(await _npdf.mavzu_qismlari(session, topic_id))
        # PDF BO'LSA TUGMA QO'YILMAYDI (06.09.2026 talabi). Nazariya
        # yuqorida rasm bo'lib to'liq chiqib bo'ladi — ostiga «Nazariya
        # — qismlar bo'yicha» tugmasini qo'yish endigina ko'rilgan
        # narsani qayta taklif qilgandek tuyulardi va ekranni
        # uzaytirardi. Tugma faqat nazariya matn ko'rinishida, AI
        # orqali chiqadigan holatda kerak.
        if _ai.is_available() and not pdf_bor:
            kb.inline_keyboard.insert(0, [InlineKeyboardButton(
                text="📖 Nazariya — qismlar bo'yicha",
                callback_data=f"jrn:nazariya:{topic_id}")])
    # Ustoz suhbati (04.09.2026). O'quvchi mavzuni tushunmasa ilgari
    # ikki yo'l bor edi: testni davom ettirish yoki chiqib ketish.
    # Endi u shu yerda, mavzudan chiqmasdan savol bera oladi.
    if premium:
        from bot.handlers import mavzu_ustozi as _ustoz
        from bot.services import ai as _ai_s

        if _ai_s.is_available():
            kb.inline_keyboard.append([_ustoz.tugma(topic_id)])

    # Xodimlarga mavzuni tahrirlash imkoni (6-band): mavzu va qism-mavzu
    # nomlari Excel'dan import qilingan, orasida xatosi bor.
    from bot.services import rollar as _rollar

    # FAQAT ADMIN (06.09.2026 talabi). Ilgari mutaxassis ham ko'rardi;
    # mavzu va qism nomlarini o'zgartirish butun fanning tuzilishiga
    # tegadi va uni bitta qo'lda ushlab turish kerak.
    if _rollar.admin_mi(user):
        from bot.handlers.oquv.mavzu_tahrir import tahrir_tugmasi

        kb.inline_keyboard.append([tahrir_tugmasi(topic_id)])

    # MATN EMAS — mavzu ochilganda darrov video yoki nazariya rasmi
    # chiqadi (talab, 02.09.2026). O'quvchi o'qishni emas, o'rganishni
    # boshlaydi.
    if premium:
        yuborildi = await _mavzu_darsini_yubor(
            target, session, topic, main_lesson, text, kb)
        if yuborildi:
            return

    if edit:
        try:
            await target.edit_text(text, reply_markup=kb)
            return
        except Exception:
            pass
    await target.answer(text, reply_markup=kb)


async def _nazariyaga_almashtir(session, topic_id: int, kb) -> None:
    """Video yuborilgach «videoni ko'rish» o'rniga nazariya tugmasi.

    Muammo. Mavzu ochilganda video EKRANGA CHIQIB BO'LADI, ostidagi
    kartada esa hamon «🎬 Mavzu videosini ko'rish» turadi — o'quvchi
    endigina ko'rgan narsasini qayta ochishga chaqiriladi. Ekranda
    to'rt tugma bor, keyingi qadamni ko'rsatadigani esa yo'q.

    Shu sabab tugma nazariyaga almashadi (talab, 04.09.2026): video
    ko'rildi, endi o'sha mavzuni rasmda o'qish taklif qilinadi.
    Nazariya yo'q bo'lsa tugma o'z holida qoladi — bo'sh joy qolmasin.

    SHARTNI TANLASH (05.09.2026). Ilgari bu yerda faqat tayyor PDF
    qo'llanma tekshirilardi. Amalda PDF hammasi bo'lib 109 ta va
    barchasi Matematikaniki: fizika o'quvchisi video ko'rgach tugmani
    umuman ko'rmasdi. Holbuki `cb_nazariya` uchta yo'ldan xizmat
    qiladi — PDF, qism-mavzular va butun mavzu — ya'ni tugma bekorga
    yashirilardi.

    Endi shart mavzu ekranidagi bilan bir xil: PDF bor yoki model
    ulangan. Ikkalasi ham yo'q bo'lsagina tugma qo'yilmaydi — chunki
    o'shanda handler ham hech narsa ko'rsata olmaydi.
    """
    from bot.services import ai as _ai
    from bot.services import nazariya_pdf as npdf

    if not await npdf.mavzu_qismlari(session, topic_id):
        if not _ai.is_available():
            return

    qatorlar = [q for q in kb.inline_keyboard
                if not any(b.callback_data == f"jrn:video:{topic_id}"
                           for b in q)]
    qatorlar.insert(0, [InlineKeyboardButton(
        text="📖 Nazariyani rasmda ko'rish",
        callback_data=f"jrn:nazariya:{topic_id}")])
    kb.inline_keyboard[:] = qatorlar


async def _mavzu_darsini_yubor(target, session, topic, main_lesson,
                               izoh: str, kb) -> bool:
    """Mavzu videosi (birinchi qismniki) yoki nazariya rasmining birinchi beti.

    Qaytaradi: yuborildimi. `False` bo'lsa chaqiruvchi oddiy matnga
    qaytadi — o'quvchi hech bo'lmasa tugmalarni ko'radi.
    """
    from bot.services import nazariya_pdf as npdf

    # Zaxira yo'llari `_get_main_lesson` ichida — bu yerda takrorlansa
    # ikki xil tartib paydo bo'lardi (dars tartibi va qism tartibi).
    if main_lesson is None:
        main_lesson = await _get_main_lesson(session, topic.id)

    if main_lesson is not None:
        yuborildi = await _send_lesson_video(
            target.bot, target.chat.id, main_lesson,
            caption=f"🎬 {_h(topic.name_uz_lat)}")
        if yuborildi:
            await _nazariyaga_almashtir(session, topic.id, kb)
            await target.answer(izoh, reply_markup=kb)
            return True

    # Video yo'q — nazariya qo'llanmasining birinchi beti
    qismlar = await npdf.mavzu_qismlari(session, topic.id)
    if not qismlar:
        return False

    qism, _fayl = qismlar[0]
    betlar = await npdf.qism_rasmlari(qism.id)
    if not betlar:
        return False

    # Nazariya BUTUNLIGICHA chiqadi. Ilgari faqat birinchi bet kelardi va
    # ostidagi xabar «pastdagi tugmadan oching» derdi — o'quvchi endigina
    # ko'rgan narsasini yana ochishga chaqirilardi.
    await _betlarni_yubor(target, (topic.name_uz_lat if (qism.name or "").strip() == (topic.name_uz_lat or "").strip() else f"{topic.name_uz_lat} · {qism.name}"),
                          qism.id, betlar, topic.id)
    await target.answer(izoh, reply_markup=kb)
    return True


@router.callback_query(F.data.startswith("jrn:topic:"))
async def cb_topic_screen(callback: CallbackQuery, state: FSMContext,
                          session, user: User):
    topic_id = int(callback.data.split(":")[2])
    if await _boshqa_fan_tugmasi(callback, session, user, topic_id):
        return
    await bildirgi.bildir(callback)
    await _mavzu_ekrani(callback.message, session, user, topic_id, edit=True)


COURSE_TEXT = (
    "🎓 <b>Milliy Sertifikat kursi</b>\n\n"
    "Kurs a'zolari uchun:\n"
    "🎬 Har mavzuga mutaxassis <b>video darslari</b>\n"
    "💡 «Tushunmadim» — shablon bo'yicha <b>qisqa video</b> tushuntirish\n"
    "🎯 To'liq <b>adaptiv dastur</b>: video → test → 80% → keyingi mavzu\n"
    "🆘 Qiynalsangiz — <b>ustoz</b> bog'lanadi\n"
    "📊 Shaxsiy tahlil: qaysi mavzuda zaifsiz\n\n"
    "🧪 Testlar hamma uchun <b>bepul</b>.\n\n"
    "📞 Yozilish va batafsil ma'lumot uchun bog'laning 👇"
)


def _course_kb():
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Adminga yozish", url=settings.admin_url)],
    ])


@router.message(F.text == "🎓 Milliy Sertifikat kursi")
async def course_info_msg(message: Message, session, user: User):
    await message.answer(COURSE_TEXT, reply_markup=_course_kb())


@router.callback_query(F.data == "course:info")
async def course_info_cb(callback: CallbackQuery, session, user: User):
    await callback.message.answer(COURSE_TEXT, reply_markup=_course_kb())
    await callback.answer()


async def _premium_lock(callback: CallbackQuery,
                        nima: str = "Video darslar",
                        session=None, user=None) -> None:
    """Qulflangan bo'lim — iliq taklif va adminning manzili.

    Sessiya berilsa taklif o'quvchi ishlayotgan fanning tilida yoziladi.
    """
    from bot.services import ui

    fan = None
    ogoh = ""
    if session is not None and user is not None:
        fan = await joriy_fan(session, user)
        # Obunasi bor, lekin boshqa fanga — sabab ko'rinib tursin.
        ogoh = await ui.boshqa_fan_ogohi(session, user)
    await callback.message.answer(ui.premium_taklifi(nima, fan) + ogoh,
                                  reply_markup=ui.premium_tugmalari())
    await callback.answer()


@router.callback_query(F.data.startswith("jrn:nazariya:"))
async def cb_nazariya(callback: CallbackQuery, session, user: User):
    """Mavzu nazariyasi — rasm ko'rinishida.

    Mavzuda katta video bo'lmaganda ishlatiladi: tushuntirish API orqali
    bir marta tayyorlanadi, bazaga saqlanadi va keyingi o'quvchilarga
    tayyor holda chiqadi.
    """
    from aiogram.types import BufferedInputFile

    from bot.services import nazariya as nz

    topic_id = int(callback.data.split(":")[2])
    if not is_premium(user):
        await _premium_lock(callback, "Nazariya darslari", session, user)
        return

    topic = await _topic_by_id(session, topic_id)
    if not topic:
        await callback.answer(matnlar.topilmadi("Mavzu"), show_alert=True)
        return

    # AVVAL tayyor PDF qo'llanma. U qo'l bilan tekshirilgan: formulalar
    # kitobdagidek, misollar shu qismning o'z savollaridan. Model
    # tushuntirishi faqat qo'llanma yo'q bo'lganda ishlatiladi.
    from bot.services import nazariya_pdf as npdf

    savol_bor = await _savol_bormi(session, topic_id)

    qismlar = await npdf.mavzu_qismlari(session, topic_id)
    if qismlar:
        # BITTA FAYL BO'LSA — RO'YXAT KERAK EMAS (06.09.2026 talabi).
        #
        # Tarixda nazariya DARS bo'yicha terilgan: bitta varaqa butun
        # darsni qamraydi va o'sha darsning hamma qismi shu faylga
        # ko'rsatiladi (`tarix_varaqni_nazariyaga_qoy`). Ya'ni ro'yxatdagi
        # 4 tugma ham AYNAN bir xil betlarni ochardi — o'quvchi
        # tanlaganday bo'lib, aslida tanlamasdi.
        #
        # Matematikada esa har qismning o'z qo'llanmasi bor (o'lchandi:
        # mavzu 62 da 4 qism — 4 xil fayl), u yerda ro'yxat kerak.
        fayllar = {str(y) for _, y in qismlar}
        if len(fayllar) == 1:
            await bildirgi.bildir(callback)
            qism, _fayl = qismlar[0]
            betlar = await npdf.qism_rasmlari(qism.id)
            if betlar:
                await _nazariyani_belgila(session, user.id, topic_id)
                await _betlarni_yubor(callback.message, topic.name_uz_lat,
                                      qism.id, betlar, topic_id,
                                      savol_bor=savol_bor)
                return
            # Betlar chizilmasa ro'yxatga tushib ketamiz — o'quvchi
            # hech bo'lmasa boshqa yo'ldan urinib ko'rsin.
        else:
            await bildirgi.bildir(callback)
        await callback.message.answer(
            f"📖 <b>{_h(topic.name_uz_lat)}</b>\n"
            f"<i>{len(qismlar)} qism-mavzu bo'yicha nazariya tayyor. "
            f"Qaysi birini ochamiz?</i>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(
                    text=f"📖 {q.name[:45]}",
                    callback_data=f"jrn:npdf:{q.id}")]
                for q, _ in qismlar[:20]
            ] + _test_qatori(topic_id, savol_bor)))
        return

    # PDF yo'q — nazariyani QISM-MAVZULAR bo'yicha beramiz. Mavzuda
    # 10-12 qism bo'ladi (nisbiy harakat, o'rtacha tezlik, grafiklar...);
    # ularni bitta qisqa matnga sig'dirsak, o'quvchi «uchta formula»
    # ko'radi va mavzuni bilmay qoladi.
    # MATNI BOR qismlargina. Ilgari bu yerda HAMMA qism sanalardi,
    # holbuki `jrn:nqism:` matnni BAZADAN o'qiydi. Tarixda AI yozgan
    # matnlar tozalangach ro'yxat bor, ichi bo'sh bo'lib qoldi:
    # o'quvchi qismni bosardi va «bu qism bo'yicha nazariya hozir
    # tayyorlanmadi» degan javob olardi (ekran, 06.09.2026).
    qismlar = [q for q in (await session.execute(
        select(Subtopic).where(Subtopic.topic_id == topic_id)
        .order_by(Subtopic.order, Subtopic.id))).scalars().all()
        if len((q.description or "").strip()) >= nz.MIN_UZUNLIK]
    if qismlar:
        await bildirgi.bildir(callback)
        await callback.message.answer(
            f"📖 <b>{_h(topic.name_uz_lat)}</b>\n"
            f"<i>{len(qismlar)} qism-mavzu. Qaysi biridan boshlaymiz?</i>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(
                    text=f"📖 {q.name[:45]}",
                    callback_data=f"jrn:nqism:{q.id}")]
                for q in qismlar[:20]
            ] + _test_qatori(topic_id, savol_bor)))
        return

    await bildirgi.bildir(callback, "📖 Nazariya tayyorlanmoqda…")
    await _nazariyani_belgila(session, user.id, topic_id)
    betlar, matn = await nz.nazariya_rasmi(session, topic)

    if not betlar and not matn:
        await callback.message.answer(
            "Hozir nazariya tayyorlanmadi. Testni boshlashingiz mumkin 👇"
            if savol_bor else
            "Bu mavzu bo'yicha nazariya ham, savol ham hali tayyorlanmagan.",
            reply_markup=journey_video_kb(topic_id, has_video=False,
                                          savol_bor=savol_bor))
        return

    if betlar:
        for i, png in enumerate(betlar):
            izoh = (f"📖 <b>{_h(topic.name_uz_lat)}</b>"
                    if i == 0 else None)
            await callback.message.answer_photo(
                BufferedInputFile(png, filename=f"nazariya_{i + 1}.png"),
                caption=izoh)
    else:
        # Rasm chizilmadi — matn baribir beriladi
        await latex_render.send_rich_text(
            callback.message, matn,
            prefix=f"📖 <b>{_h(topic.name_uz_lat)}</b>\n\n", auto_png=False)

    if savol_bor:
        await callback.message.answer(
            "Nazariyani o'qib bo'lgach — testni boshlang 👇",
            reply_markup=journey_video_kb(topic_id, has_video=False))


@router.callback_query(F.data.startswith("jrn:npdf:"))
async def cb_nazariya_pdf(callback: CallbackQuery, session, user: User):
    """Qism-mavzu nazariyasi — tayyor PDF qo'llanma betlari rasm bo'lib."""
    from aiogram.types import BufferedInputFile

    from bot.database import Subtopic
    from bot.services import nazariya_pdf as npdf

    qism_id = int(callback.data.split(":")[2])
    if not is_premium(user):
        await _premium_lock(callback, "Nazariya darslari", session, user)
        return

    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    if qism is None:
        await callback.answer(matnlar.eskirdi(), show_alert=True)
        return
    await _nazariyani_belgila(session, user.id, qism.topic_id)

    await bildirgi.bildir(callback, "📖 Ochilmoqda…")
    betlar = await npdf.qism_rasmlari(qism_id)
    if not betlar:
        # Betlar chizilmadi (masalan serverda PyMuPDF yo'q) — lekin
        # qo'llanmaning O'ZI bor. Uni fayl bo'lib yuboramiz: o'quvchi
        # quruq qolgandan ko'ra telefonda ochib o'qigani yaxshi.
        fayl = npdf.qism_fayli(qism_id)
        if fayl is not None:
            from aiogram.types import FSInputFile

            await callback.message.answer_document(
                FSInputFile(str(fayl), filename=f"{qism.name[:40]}.pdf"),
                caption=f"📖 <b>{_h(qism.name)}</b>")
            return
        await callback.message.answer(
            "Bu qism bo'yicha nazariya hali tayyorlanmagan.")
        return

    await _betlarni_yubor(callback.message, qism.name, qism_id,
                          betlar, qism.topic_id,
                          savol_bor=await _savol_bormi(session, qism.topic_id))


# Telegram albomga 2-10 ta rasm oladi. Nazariya qo'llanmalari
# odatda 2-3 betdan iborat, ya'ni deyarli hammasi bitta albomga sig'adi.
ALBOM_CHEGARA = 10


async def _betlarni_yubor(xabar, qism_nomi: str, qism_id: int,
                          betlar: list[bytes], topic_id: int,
                          savol_bor: bool = True) -> None:
    """Nazariya betlarini yuboradi — imkon bo'lsa BIRDAN, hammasini.

    Ilgari doim birinchi bet chiqib, qolganini «⬅️ ➡️» bilan varaqlash
    kerak edi. Ikki betlik qo'llanmada bu ortiqcha ish: o'quvchi
    nazariyani o'qish o'rniga tugma qidiradi. Endi 10 tagacha bet bitta
    albom bo'lib keladi; undan ko'pi (kelajakdagi uzun qo'llanmalar)
    eskicha varaqlanadi, aks holda chat to'lib ketardi.
    """
    from aiogram.types import BufferedInputFile, InputMediaPhoto

    izoh = _bet_izohi(qism_nomi, 1, 1)

    if len(betlar) == 1:
        await xabar.answer_photo(
            BufferedInputFile(betlar[0], filename=f"nazariya_{qism_id}_1.png"),
            caption=izoh)
        return

    if len(betlar) <= ALBOM_CHEGARA:
        albom = [
            InputMediaPhoto(
                media=BufferedInputFile(
                    bet, filename=f"nazariya_{qism_id}_{i + 1}.png"),
                caption=izoh if i == 0 else None,
                parse_mode="HTML" if i == 0 else None)
            for i, bet in enumerate(betlar)
        ]
        await xabar.answer_media_group(albom)
        return

    await xabar.answer_photo(
        BufferedInputFile(betlar[0], filename=f"nazariya_{qism_id}_1.png"),
        caption=_bet_izohi(qism_nomi, 1, len(betlar)),
        reply_markup=_bet_tugmalari(qism_id, 0, len(betlar), topic_id,
                                    savol_bor=savol_bor))


def _bet_izohi(nom: str, bet: int, jami: int) -> str:
    qism = f" · {bet}/{jami}-bet" if jami > 1 else ""
    return f"📖 <b>{_h(nom)}</b>{qism}"


async def _qism_betlari(session, qism, avval: str = "pdf") -> list[bytes]:
    """Qism nazariyasining betlari — IKKALA tizimdan.

    Nazariya ikki manbadan chiqadi: darslik varaqasi (PDF) va bazadagi
    matn. Xabar YASALGAN paytda qaysi biri ishlagani tugmaga yoziladi
    (`jrn:nbet:` yoki `jrn:nqbet:`) va o'sha tugma xabarda abadiy
    qoladi.

    Manba keyin yo'qolishi mumkin: tarix matnlari tozalangan,
    PDF qayta yig'ilgan yoki dars boshqa faylga ko'chgan. O'shanda
    eski tugma bo'sh yo'lga qolardi va o'quvchi «🔎 Bet topilmadi»
    degan oyna olardi — holbuki nazariya ikkinchi manbada joyida edi
    (ekran, 06.09.2026).

    Shuning uchun har ikkala handler ikkala manbani ham sinaydi.
    `avval` — o'z manbasi; u bo'sh bo'lsa ikkinchisiga o'tiladi.
    """
    from bot.services import nazariya as nz
    from bot.services import nazariya_pdf as npdf

    if avval == "pdf":
        betlar = await npdf.qism_rasmlari(qism.id)
        return betlar or await nz.qism_rasmi(session, qism)

    betlar = await nz.qism_rasmi(session, qism)
    return betlar or await npdf.qism_rasmlari(qism.id)


def _bet_tugmalari(qism_id: int, indeks: int, jami: int,
                   topic_id: int,
                   savol_bor: bool = True) -> InlineKeyboardMarkup:
    qatorlar = []
    if jami > 1:
        yon = []
        if indeks > 0:
            yon.append(InlineKeyboardButton(
                text="⬅️ Oldingi",
                callback_data=f"jrn:nbet:{qism_id}:{indeks - 1}"))
        if indeks < jami - 1:
            yon.append(InlineKeyboardButton(
                text="Keyingi ➡️",
                callback_data=f"jrn:nbet:{qism_id}:{indeks + 1}"))
        qatorlar.append(yon)
    qatorlar += _test_qatori(topic_id, savol_bor)
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


@router.callback_query(F.data.startswith("jrn:nbet:"))
async def cb_nazariya_bet(callback: CallbackQuery, session, user: User):
    """Nazariya betini almashtirish — o'sha rasmning o'rniga yoziladi."""
    from aiogram.types import BufferedInputFile, InputMediaPhoto

    from bot.database import Subtopic
    from bot.services import nazariya_pdf as npdf

    _, _, qism_id, indeks = callback.data.split(":")
    qism_id, indeks = int(qism_id), int(indeks)

    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    if qism is None:
        await callback.answer(matnlar.eskirdi(), show_alert=True)
        return

    betlar = await _qism_betlari(session, qism, avval="pdf")
    if not betlar:
        await callback.answer(matnlar.topilmadi("Bet"), show_alert=True)
        return
    # Betlar soni kamaygan bo'lsa oxirgisini ko'rsatamiz: eski tugmadagi
    # raqam endi mavjud emas, lekin nazariya bor — «topilmadi» deb
    # qaytarish o'quvchini bekorga to'xtatardi.
    indeks = min(indeks, len(betlar) - 1)

    savol_bor = await _savol_bormi(session, qism.topic_id)
    await bildirgi.bildir(callback)
    try:
        await callback.message.edit_media(
            InputMediaPhoto(
                media=BufferedInputFile(
                    betlar[indeks],
                    filename=f"nazariya_{qism_id}_{indeks + 1}.png"),
                caption=_bet_izohi(qism.name, indeks + 1, len(betlar)),
                parse_mode="HTML"),
            reply_markup=_bet_tugmalari(qism_id, indeks, len(betlar),
                                        qism.topic_id,
                                        savol_bor=savol_bor))
    except Exception:
        # Rasm o'zgarmagan yoki xabar juda eski — yangisini yuboramiz
        await callback.message.answer_photo(
            BufferedInputFile(betlar[indeks],
                              filename=f"nazariya_{qism_id}_{indeks + 1}.png"),
            caption=_bet_izohi(qism.name, indeks + 1, len(betlar)),
            reply_markup=_bet_tugmalari(qism_id, indeks, len(betlar),
                                        qism.topic_id,
                                        savol_bor=savol_bor))


@router.callback_query(F.data.startswith("jrn:nqism:"))
async def cb_nazariya_qism(callback: CallbackQuery, session, user: User):
    """Qism-mavzu nazariyasi — bir marta yoziladi, keyin bazadan.

    PDF qo'llanma faqat matematikada bor. Qolgan fanlarda bo'shliqni shu
    yopadi: har qism uchun ta'rif + formulalar + ikkita ishlangan misol
    tayyorlanadi va `subtopics.description` ga saqlanadi — ikkinchi
    o'quvchiga model qayta chaqirilmaydi.
    """
    from bot.services import nazariya as nz

    qism_id = int(callback.data.split(":")[2])
    if not is_premium(user):
        await _premium_lock(callback, "Nazariya darslari", session, user)
        return

    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    if qism is None:
        await callback.answer(matnlar.eskirdi(), show_alert=True)
        return
    await _nazariyani_belgila(session, user.id, qism.topic_id)

    await bildirgi.bildir(callback, "📖 Tayyorlanmoqda…")
    topic = await _topic_by_id(session, qism.topic_id)
    betlar = await nz.qism_rasmi(session, qism,
                                 topic.name_uz_lat if topic else "")
    savol_bor = await _savol_bormi(session, qism.topic_id)
    if not betlar:
        # ZAXIRA: tayyor PDF qo'llanma. Ikki nazariya tizimi bor —
        # bazadagi matn va darslik varaqasi — va tugma qaysi biriga
        # tegishli ekani xabar YASALGAN paytda hal bo'ladi. Tarixda
        # matnlar tozalangach eski tugmalar bo'sh yo'lga qoldi va
        # o'quvchi «tayyorlanmadi» degan javob olardi, holbuki
        # qo'llanma joyida edi (ekran, 06.09.2026).
        from bot.services import nazariya_pdf as _npdf

        pdf_betlar = await _npdf.qism_rasmlari(qism.id)
        if pdf_betlar:
            await _betlarni_yubor(callback.message, qism.name, qism.id,
                                  pdf_betlar, qism.topic_id,
                                  savol_bor=savol_bor)
            return
        await callback.message.answer(
            "Bu qism bo'yicha nazariya hozir tayyorlanmadi. "
            "Testni boshlashingiz mumkin 👇"
            if savol_bor else
            "Bu qism bo'yicha nazariya hali tayyorlanmagan.",
            reply_markup=journey_video_kb(qism.topic_id, has_video=False,
                                          savol_bor=savol_bor))
        return

    await _qism_betini_yubor(callback.message, qism, betlar, 0,
                             savol_bor=savol_bor)


async def _qism_betini_yubor(xabar, qism, betlar, indeks: int,
                             tahrir: bool = False,
                             savol_bor: bool = True) -> None:
    """Qism nazariyasining bitta beti — varaqlash tugmalari bilan."""
    from aiogram.types import BufferedInputFile, InputMediaPhoto

    fayl = BufferedInputFile(betlar[indeks],
                             filename=f"qism_{qism.id}_{indeks + 1}.png")
    izoh = _bet_izohi(qism.name, indeks + 1, len(betlar))
    kb = _bet_tugmalari_qism(qism.id, indeks, len(betlar), qism.topic_id,
                             savol_bor=savol_bor)

    if tahrir:
        try:
            await xabar.edit_media(
                InputMediaPhoto(media=fayl, caption=izoh, parse_mode="HTML"),
                reply_markup=kb)
            return
        except Exception:
            pass
    await xabar.answer_photo(fayl, caption=izoh, reply_markup=kb)


def _bet_tugmalari_qism(qism_id: int, indeks: int, jami: int,
                        topic_id: int,
                        savol_bor: bool = True) -> InlineKeyboardMarkup:
    qatorlar = []
    if jami > 1:
        yon = []
        if indeks > 0:
            yon.append(InlineKeyboardButton(
                text="⬅️ Oldingi",
                callback_data=f"jrn:nqbet:{qism_id}:{indeks - 1}"))
        if indeks < jami - 1:
            yon.append(InlineKeyboardButton(
                text="Keyingi ➡️",
                callback_data=f"jrn:nqbet:{qism_id}:{indeks + 1}"))
        qatorlar.append(yon)
    qatorlar += _test_qatori(topic_id, savol_bor)
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


@router.callback_query(F.data.startswith("jrn:nqbet:"))
async def cb_nazariya_qism_bet(callback: CallbackQuery, session, user: User):
    """Qism nazariyasining betlarini varaqlash — o'sha rasm o'rniga."""
    _, _, qism_id, indeks = callback.data.split(":")
    qism_id, indeks = int(qism_id), int(indeks)

    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    if qism is None:
        await callback.answer(matnlar.eskirdi(), show_alert=True)
        return

    betlar = await _qism_betlari(session, qism, avval="matn")
    if not betlar:
        await callback.answer(matnlar.topilmadi("Bet"), show_alert=True)
        return
    indeks = min(indeks, len(betlar) - 1)

    await bildirgi.bildir(callback)
    savol_bor = await _savol_bormi(session, qism.topic_id)
    await _qism_betini_yubor(callback.message, qism, betlar, indeks,
                             tahrir=True, savol_bor=savol_bor)


@router.callback_query(F.data.startswith("jrn:lesson:"))
async def cb_text_lesson(callback: CallbackQuery, state: FSMContext,
                         session, user: User):
    """AI matnli dars — video tayyor bo'lmaguncha bo'shliqni yopadi (kurs a'zolariga)."""
    topic_id = int(callback.data.split(":")[2])
    if not is_premium(user):
        await _premium_lock(callback, session=session, user=user)
        return
    topic = await _topic_by_id(session, topic_id)
    if not topic:
        await callback.answer(matnlar.topilmadi("Mavzu"), show_alert=True)
        return

    await _nazariyani_belgila(session, user.id, topic_id)

    # Avval saqlangan matn bormi (bir marta yaratamiz, keyin tekin)
    saved = (await session.execute(
        select(Lesson).where(Lesson.topic_id == topic_id, Lesson.kind == "text").limit(1)
    )).scalar_one_or_none()

    if saved and saved.description:
        body = saved.description
    else:
        await bildirgi.bildir(callback, "📖 Dars tayyorlanmoqda…")
        from bot.services import ai as _ai
        body = await _ai.explain_topic(topic.name_uz_lat)
        if not body:
            await callback.message.answer(
                "⚠️ Hozir dars tayyorlab bo'lmadi. Biroz keyin urinib ko'ring "
                "yoki to'g'ridan testni boshlang."
            )
            return
        session.add(Lesson(topic_id=topic_id, title=f"Matnli dars: {topic.name_uz_lat}",
                           description=body, kind="text"))
        try:
            await session.commit()
        except Exception:
            await session.rollback()

    # Dars betlarga bo'linadi: birinchi bet telefon ekraniga sig'sin.
    # Ilgari butun matn bitta xabarda kelardi va o'quvchi uni oxirigacha
    # aylantirib chiqolmasdi.
    from bot.services.kontent.nazariya import _betlarga_bol

    betlar = _betlarga_bol(body)
    await state.update_data(
        jrn_dars_betlar=betlar, jrn_dars_bet=0,
        jrn_dars_mavzu=topic.name_uz_lat,
        # Test tugmasi shu bayroqqa qarab qo'yiladi: bet varaqlanganda
        # sessiya yo'q, `session` esa handlerda bor — shuning uchun
        # javob bir marta shu yerda olinadi.
        jrn_dars_savol=await _savol_bormi(session, topic_id))
    await _dars_betini_yubor(callback.message, state, topic_id)
    return


async def _dars_betini_yubor(xabar, state: FSMContext, topic_id: int) -> None:
    """Matnli darsning bitta beti + navigatsiya."""
    data = await state.get_data()
    betlar = data.get("jrn_dars_betlar", [])
    bet = data.get("jrn_dars_bet", 0)
    nom = data.get("jrn_dars_mavzu", "")
    if not betlar:
        return

    bet = max(0, min(bet, len(betlar) - 1))
    sarlavha = (f"📖 <b>{_h(nom)}</b>\n"
                f"<i>Matnli dars · {bet + 1}/{len(betlar)}-bet</i>\n\n")

    qatorlar = []
    nav = []
    if bet > 0:
        nav.append(InlineKeyboardButton(text="⬅️",
                                        callback_data="jrn:dars:oldingi"))
    if bet < len(betlar) - 1:
        nav.append(InlineKeyboardButton(text="Keyingi bet ➡️",
                                        callback_data="jrn:dars:keyingi"))
    if nav:
        qatorlar.append(nav)
    qatorlar += _test_qatori(topic_id, data.get("jrn_dars_savol", True))

    await latex_render.send_rich_text(
        xabar, betlar[bet], prefix=sarlavha, auto_png=False,
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(F.data.startswith("jrn:dars:"))
async def cb_dars_bet(callback: CallbackQuery, state: FSMContext):
    """Matnli darsning betlarini varaqlash."""
    yonalish = callback.data.split(":")[2]
    data = await state.get_data()
    bet = data.get("jrn_dars_bet", 0) + (1 if yonalish == "keyingi" else -1)
    await state.update_data(jrn_dars_bet=max(0, bet))
    await bildirgi.bildir(callback)

    topic_id = data.get("jrn_topic_id", 0)
    await _dars_betini_yubor(callback.message, state, topic_id)


async def _eski_dars_matni(topic, body: str) -> str:
    """(eski ko'rinish — endi ishlatilmaydi, tarix uchun qoldirildi)"""
    return (
        f"📖 <b>{_h(topic.name_uz_lat)}</b>\n"
        f"<i>Matnli dars</i>\n\n{body}"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Testni boshlash", callback_data=f"jrn:start:{topic_id}")],
        [InlineKeyboardButton(text="⬅️ Mavzuga qaytish", callback_data=f"jrn:topic:{topic_id}")],
    ])
    # Uzun matn — bo'lib yuboramiz
    if len(text) > 4000:
        await callback.message.answer(text[:4000])
        await callback.message.answer(text[4000:8000], reply_markup=kb)
    else:
        await callback.message.answer(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("jrn:video:"))
async def cb_watch_video(callback: CallbackQuery, state: FSMContext, session, user: User):
    topic_id = int(callback.data.split(":")[2])
    if not is_premium(user):
        await _premium_lock(callback, session=session, user=user)
        return
    topic = await _topic_by_id(session, topic_id)
    main_lesson = await _get_main_lesson(session, topic_id)
    if not main_lesson:
        await callback.answer("Bu mavzuda video yo'q", show_alert=True)
        return

    caption = f"🎬 <b>{_h(topic.name_uz_lat)}</b>\n{_h(main_lesson.title or '')}".strip()
    # `state` beriladi: mavzu videosi ham sessiya xabari sifatida
    # ro'yxatga tushadi va test boshlangach chatdan olib tashlanadi.
    # Mavzu videosi CHATDA QOLADI: o'quvchi test ishlayotib unga qaytib
    # qarashi kerak. (Faqat «Tushunmadim» qisqa videolari tozalanadi.)
    ok = await _send_lesson_video(callback.bot, callback.message.chat.id,
                                  main_lesson, caption)
    if ok:
        prog = await _get_or_create_progress(session, user.id, topic_id)
        prog.main_video_watched = True
        await session.commit()
        await callback.message.answer(
            "Videoni ko'rib bo'lgach — testni boshlang 👇",
            reply_markup=journey_video_kb(topic_id, has_video=True),
        )
    else:
        # Ko'p uchraydigan sabab: video BOSHQA bot orqali yuklangan —
        # Telegramda `file_id` har botga alohida bo'ladi.
        await callback.message.answer(
            "🎬 Video hozir ochilmadi.\n\n"
            "Mutaxassis uni qayta yuklashi kerak. Shu vaqtda testni "
            "boshlashingiz mumkin 👇",
            reply_markup=journey_video_kb(topic_id, has_video=False))
        await callback.answer()
        return
    await callback.answer()


# ==================== TEST SESSIYASI ====================

async def _pick_session_tests(session, user: User, topic_id: int, n: int):
    """Mavzu bo'yicha to'plam — adaptiv dvigateldan.

    Dvigatel savollarni qism-mavzular bo'ylab taqsimlaydi, o'zlashtirilgan
    qismni tashlab ketadi va yaqinda to'g'ri ishlangan savolni qaytarmaydi.
    Ilgari bu yer oddiy `ORDER BY random()` edi: o'quvchi bilgan savolini
    qayta-qayta olib, bilmagan qismiga umuman yetib bormasligi mumkin edi.
    """
    from bot.services import adaptiv

    toplam = await adaptiv.mavzu_toplami(session, user, topic_id, soni=n)
    return await _kamida(session, user, topic_id, toplam, n)


# Sessiya shundan kam savol bilan boshlanmaydi.
#
# Nega kafolat kerak. Savol tanlashda bir necha suzgich bor:
# o'zlashtirilgan qismlar tushadi, yaqinda to'g'ri ishlangan savol
# chetlashtiriladi, qismga kvota bo'linadi. Ularning birortasi
# kutilmagan holatda deyarli hammasini kesib tashlasa, o'quvchi
# BITTA savolli «sessiya» oladi va u darrov «Natijani ko'rish» bilan
# tugaydi — bot buzuq ko'rinadi (foydalanuvchi xabari 03.09.2026).
#
# Shuning uchun tanlash natijasi qanday bo'lishidan qat'i nazar,
# mavzuda savol yetarli bo'lsa, to'plam shu songacha to'ldiriladi.
SESSIYA_ENG_KAM = 5


async def _kamida(session, user: User, topic_id: int,
                  toplam: list, n: int) -> list:
    """To'plamni eng kam chegaragacha to'ldiradi (mavzuda savol bo'lsa)."""
    kerak = min(n, SESSIYA_ENG_KAM)
    if len(toplam) >= kerak:
        return toplam

    bor = {t.id for t in toplam}
    q = select(Test).where(Test.is_published.is_(True),
                           Test.topic_id == topic_id)
    if not is_premium(user):
        q = q.where(Test.is_premium_only.is_(False))
    if bor:
        q = q.where(Test.id.notin_(bor))
    qoshimcha = list((await session.execute(
        q.order_by(func.random()).limit(kerak - len(toplam)))).scalars().all())
    if qoshimcha:
        import logging

        logging.getLogger(__name__).info(
            "Sessiya to'ldirildi: mavzu %s — %s ta o'rniga %s ta",
            topic_id, len(toplam), len(toplam) + len(qoshimcha))
    return toplam + qoshimcha


@router.callback_query(F.data.startswith("jrn:start:"))
async def cb_start_test(callback: CallbackQuery, state: FSMContext, session, user: User):
    topic_id = int(callback.data.split(":")[2])
    if await _boshqa_fan_tugmasi(callback, session, user, topic_id):
        return
    from bot.services.oquv import ms_qulf as _msq
    if await _msq.tekshir(callback, session, user, topic_id):
        return
    premium = is_premium(user)

    # BEPUL: kunlik limit (3/kun) — tugasa sotuv taklifi
    # To'plam hajmi mavzuning qism-mavzular soniga moslashadi
    # (`adaptiv.toplam_hajmi`): 3 qismli mavzuga 30 savol ortiqcha,
    # 12 qismliga kam. Bepul o'quvchida bu hajm keyin `tarif` bilan
    # yana qisqaradi.
    from bot.services import adaptiv as _adaptiv

    n_questions = await _adaptiv.toplam_hajmi(
        session, topic_id, settings.JOURNEY_QUESTIONS)
    if not premium:
        from bot.services.oquv.test_engine import check_daily_limit, DAILY_FREE_LIMIT
        if not await check_daily_limit(session, user):
            from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
            await callback.message.answer(
                matnlar.limit_tugadi(
                    await joriy_fan(session, user),
                    f"Bugun {DAILY_FREE_LIMIT} ta testni yakunladingiz — "
                    "ertaga yana ochiladi."),
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="💎 Bot Premium — birinchi oy " + __import__("bot.services.narxlar", fromlist=["som"]).som("bot_premium_birinchi_oy"), callback_data="bp:start")],
                    [InlineKeyboardButton(text="🎓 Kurs haqida", callback_data="course:info")],
                ]),
            )
            await callback.answer("Bugungi limit tugadi", show_alert=False)
            return
        # Bepul sessiya hajmi — qoida `bot/services/sotuv/tarif.py` da.
        # Mini ilova ham AYNAN shu funksiyani chaqiradi: ilgari u
        # bepul o'quvchiga 30 ta savol berardi va botdagi chegara
        # mini ilova orqali chetlab o'tilardi.
        from bot.services import tarif

        n_questions = tarif.sessiya_hajmi(user, n_questions)
        await callback.message.answer(tarif.bepul_xabari(user, n_questions))

    tests = await _pick_session_tests(session, user, topic_id, n_questions)

    if not tests:
        # Savol FAQAT bazadan olinadi. AI o'sha zahoti savol to'qib
        # berishi mumkin edi, lekin u tekshirilmagan bo'ladi: xato savol
        # o'quvchini adashtiradi va mavzu «bilinmadi» bo'lib qoladi.
        _fan = (await session.execute(select(Topic.subject_id).where(Topic.id == topic_id))).scalar()
        await callback.answer(
            ("Ushbu bo‘lim yangi darslik asosida yangilanmoqda. Yangi testlar tez orada joylashtiriladi."
             if _fan == 5 else "Bu mavzuda hali savol yo'q — boshqa mavzuni tanlang"),
            show_alert=True)
        return

    await state.set_state(JourneyFlow.in_test)
    await state.update_data(
        jrn_topic_id=topic_id,
        # Asosiy to'plam — MAVZU bo'yicha. Qism-mavzu belgisi bo'sh:
        # «Bilmadim» tugmasi shu belgiga qarab chiqadi.
        jrn_qism_id=None,
        jrn_test_ids=[t.id for t in tests],
        jrn_index=0,
        jrn_tushuntirilgan=[],
        jrn_correct=0,
        jrn_hisobda=0,
        jrn_yechim_korilgan=[],
        jrn_javob_berilgan=[],
    )
    try:
        await callback.message.delete()
    except Exception:
        pass
    await _send_question(callback.message, state, session, user)
    await callback.answer()


async def _send_question(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    test_ids = data.get("jrn_test_ids", [])
    idx = data.get("jrn_index", 0)
    if idx >= len(test_ids):
        await _finish(message, state, session, user)
        return

    test = (await session.execute(select(Test).where(Test.id == test_ids[idx]))).scalar_one_or_none()
    from bot.services.kontent import savol_illyustratsiya
    # Rasm talab qiladigan, lekin tasdiqlangan rasmi yo'q savol — o'tkazib yuboriladi.
    if not test or await savol_illyustratsiya.korinmaydi(session, test):
        await state.update_data(jrn_index=idx + 1)
        await _send_question(message, state, session, user)
        return

    topic = await _topic_by_id(session, test.topic_id)
    topic_icon = topic.icon if topic else "📚"
    topic_name = topic.name_uz_lat if topic else "Test"
    # «Javobni tanlang» qatori olib tashlandi: tugmalar allaqachon ko'rinib
    # turibdi, har savolda takrorlangan ko'rsatma esa shovqin.
    # SAVOL RAQAMI KO'RSATILADI (kanonik talab, 22.09.2026, 9-band):
    # «Savol 3 / 10».
    #
    # 02.09.2026 da u atayin olib tashlangan edi — «o'quvchini
    # sanashga majbur qiladi va oldindan charchatadi» degan qarash
    # bilan. Amalda teskarisi chiqdi: oxiri KO'RINMAGAN to'plam
    # cheksiz tuyuladi va o'quvchi qachon tugashini bilmaganidan
    # o'rtasida tashlab ketadi. Raqam esa oxirini ko'rsatadi —
    # «yana yetti savol» tugatishga undaydi.
    #
    # Son TO'PLAMNING O'ZIDAN olinadi (`jrn_test_ids`), alohida
    # hisoblagichdan emas: shunda ekrandagi son bilan haqiqiy savol
    # soni hech qachon ajralib ketmaydi (35-band).
    sarlavha = (f"{_h(topic_icon)} <b>{_h(topic_name)}</b>\n"
                f"<i>Savol {idx + 1} / {len(test_ids)}</i>")

    # O'LCHOV bosqichi (mavzu to'plami): faqat A/B/C/D — yechim
    # ko'rsatilsa o'lchov buziladi (02.09.2026).
    # O'RGANISH bosqichi (qism-mavzu to'plami): «💡 Yechim» ham bor.
    #
    # «🤷 Bilmadim» 03.09.2026 da olib tashlandi: o'lchov ekranida
    # ortiqcha tugma chalg'itardi. O'quvchi bilmagan joyini endi
    # xatolarining o'zi ko'rsatadi — `cb_answer` dagi xato hisobi.
    olchov = not data.get("jrn_qism_id")

    # OCHIQ (yozma javobli) savol: variant ham, harf tugmasi ham yo'q —
    # o'quvchi javobni chatga yozadi (`msg_ochiq_javob`). Ilgari bunday
    # savollar botga umuman ko'chirilmasdi va bankdagi mingdan ortiq
    # savol o'quvchiga yetib bormasdi (05.09.2026).
    ochiq = (test.answer_kind or "mcq") == "ochiq"
    variantlar_royxati = [] if ochiq else (test.options or [])
    kb = journey_answer_kb(test.id, variantlar_royxati,
                           yechim_bor=not olchov)
    if ochiq:
        sarlavha += "\n✍️ <i>Javobni shu yerga yozib yuboring</i>"
        if not kb.inline_keyboard:
            kb = None       # o'lchovda ochiq savolda tugma qolmaydi

    # Illyustratsiya (tarix xaritasi, foto) — kartadan OLDIN, alohida xabar.
    # Karta joyida tahrirlansa rasm undan PASTDA qolib ketardi, shuning uchun
    # rasm bo'lsa joriy karta o'chiriladi va yangisi rasmdan keyin yuboriladi.
    # Rasm id si `jrn_eski_kartalar` ga kartadan KEYIN yoziladi — keyingi
    # savolda karta bilan birga o'chadi, javob ekranida esa joyida turadi.
    ill_id = None
    if await savol_illyustratsiya.illyustratsiya(session, test):
        joriy = data.get("jrn_msg_id")
        if joriy:
            try:
                await message.bot.delete_message(message.chat.id, joriy)
            except Exception:
                pass
            await state.update_data(jrn_msg_id=None, jrn_msg_turi=None)
        await _eski_kartalarni_tozala(message.bot, message.chat.id, state)
        ill_id = await savol_illyustratsiya.yubor(
            message.bot, message.chat.id, session, test)

    png = await latex_render.render_test_card_png_async(
        test.question_text, variantlar_royxati,
        rasm=getattr(test, "image_path", None))
    if png:
        await _karta(message.bot, message.chat.id, state,
                     matn=sarlavha, png=png, kb=kb)
    else:
        variantlar = "\n".join(
            f"<b>{_h(o['id'])})</b> {_h(latex_render.to_unicode_inline(o['text']))}"
            for o in variantlar_royxati)
        matn = (f"{sarlavha}\n\n❓ "
                f"{_h(latex_render.to_unicode_inline(test.question_text))}"
                f"\n\n{variantlar}".rstrip())
        await _karta(message.bot, message.chat.id, state, matn=matn, kb=kb)

    if ill_id:
        eskilar = list((await state.get_data()).get("jrn_eski_kartalar") or [])
        await state.update_data(jrn_eski_kartalar=eskilar + [ill_id])

    await state.update_data(jrn_current_test_id=test.id,
                            question_sent_at=datetime.utcnow().isoformat())


@router.callback_query(JourneyFlow.in_test, F.data.startswith("jans:"))
async def cb_answer(callback: CallbackQuery, state: FSMContext, session, user: User):
    parts = callback.data.split(":")
    test_id = int(parts[1])
    selected = parts[2]

    test = (await session.execute(select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer(matnlar.topilmadi("Test"), show_alert=True)
        return
    await _javobni_qayta_ishla(callback, state, session, user, test, selected)


# Pastdagi doimiy tugmalar yorliqlari. Ochiq savolga javob
# kutayotganda bular JAVOB EMAS — o'z handleriga o'tkaziladi.
# Ro'yxat `bot/handlers/*.py` dagi matn filtrlaridan
# yig'ilgan; `tests/test_ochiq_savol.py` uni yangiligicha ushlab
# turadi (yangi tugma qo'shilsa test yiqiladi).
MENYU_TUGMALARI = frozenset((
    "ℹ️ Yordam",
    "⚙️ Ko'proq",
    "⚙️ Menyu",
    "⚙️ Sozlamalar",
    "❌ Bekor qilish",
    "❌ Panelni o'chirish",
    "🎁 Do'st chaqirish",
    "🎓 Milliy Sertifikat kursi",
    "🎓 Mock test",
    "🎟 Promokod",
    "🎬 Video joylash",
    "🎯 Darajamni aniqlash",
    "🎯 Mavzular bo'yicha",
    "🎯 Maxsus testlar",
    "🏆 Reyting",
    "🏠 Bosh menyu",
    "👑 Admin",
    "👥 Bolalarim",
    "👨‍👩‍👧 Ota-onamni ulash",
    "💎 Premium",
    "💎 To'lovlar",
    "📅 Haftalik hisobot",
    "📈 Rivojim",
    "📉 Kim oqsayapti",
    "📊 Bolam haqida",
    "📊 Men",
    "📊 Profilim",
    "📊 Tahlil",
    "📊 Video grafigi",
    "📋 Mavzular holati",
    "📕 Xato daftari",
    "📚 Mavzular",
    "🔔 Bildirishnomalar",
    "🚀 O'rganish",
    "🧪 Test ishlash",
    "🧪 Zaif savollar",
))


class _MatnManbasi:
    """Yozma javobni `cb_answer` oqimiga ulaydigan ko'prik.

    Javob oqimi `CallbackQuery` dan faqat `.bot`, `.message` va
    `.answer()` ni oladi — shuning uchun matnli javob uchun shu
    uchtasini beruvchi soxta obyekt yetarli. Oqimning o'zi ikki
    marta yozilmaydi: ochiq savol ham xuddi variantli savol kabi
    ball, xato hisobi va chegaralardan o'tadi.
    """

    def __init__(self, message: Message):
        self.message = message
        self.bot = message.bot

    async def answer(self, *_args, **_kwargs):
        # `CallbackQuery.answer` tugmadagi aylanmani to'xtatadi.
        # Matnli javobda aylanma yo'q — qiladigan ish ham yo'q.
        return None


@router.message(JourneyFlow.in_test, F.text, ~F.text.startswith("/"))
async def msg_ochiq_javob(message: Message, state: FSMContext, session,
                          user: User):
    """Ochiq (yozma javobli) savolga kelgan matn.

    Joriy savol ochiq bo'lmasa — `SkipHandler`: test paytida yozilgan
    boshqa matn o'z handleriga (masalan ustoz suhbatiga) borishi kerak.
    """
    # Pastdagi doimiy tugmalar ham oddiy MATN bo'lib keladi. Ular
    # javob deb qabul qilinsa, o'quvchi «🏠 Bosh menyu» ni bosib
    # xato javob olgan bo'lardi.
    if (message.text or "").strip() in MENYU_TUGMALARI:
        raise SkipHandler

    data = await state.get_data()
    test_id = data.get("jrn_current_test_id")
    if not test_id:
        raise SkipHandler

    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test or (test.answer_kind or "mcq") != "ochiq":
        raise SkipHandler

    yozilgan = (message.text or "").strip()
    if not yozilgan:
        raise SkipHandler

    # Javobni mock tizimining solishtiruvi baholaydi — mavzu oqimi
    # uchun yumshatilgan variantida: o'quvchi kalitdagi kattalik
    # nomini («AC=») va o'lchov birligini yozmasligi mumkin, sonni
    # esa vergul bilan ham, nuqta bilan ham yozadi.
    from bot.services.mock.mock_engine import ochiq_javob_togrimi

    togri = ochiq_javob_togrimi(yozilgan, test.open_answer or "")
    await _javobni_qayta_ishla(
        _MatnManbasi(message), state, session, user, test,
        OCHIQ_TOGRI if togri else OCHIQ_XATO, yozilgan=yozilgan)


async def _javobni_qayta_ishla(manba, state: FSMContext, session, user: User,
                               test: Test, selected: str,
                               yozilgan: str | None = None) -> None:
    """Javobni yozadi, natijani ko'rsatadi, chegaralarni tekshiradi.

    `manba` — `CallbackQuery` yoki `_MatnManbasi`.
    `yozilgan` — ochiq savolga o'quvchi yozgan matn (variantli savolda
    `None`).
    """
    test_id = test.id
    data = await state.get_data()
    sent_at = data.get("question_sent_at")
    time_sec = 0
    if sent_at:
        time_sec = int((datetime.utcnow() - datetime.fromisoformat(sent_at)).total_seconds())

    # Ikki marta bosishdan himoya. Telegram bitta tugmaning ikki bosishini
    # ikki alohida yangilanish qilib yuboradi va ular parallel bajariladi:
    # ilgari bu ikki `record_attempt` (ikki barobar Zehan Coin, ikkita yozuv) va
    # buzilgan sessiya hisobini berardi.
    javob_berilgan = set(data.get("jrn_javob_berilgan", []))
    if test_id in javob_berilgan:
        await bildirgi.bildir(manba, "Bu savolga javob berilgan")
        return
    javob_berilgan.add(test_id)
    # «Bilmadim» hisobi TO'PLAM BO'YICHA yig'iladi va nolga
    # qaytarilmaydi: talab — «ketma-ket yoki oralab bo'lsa ham 5 marta»
    # (02.09.2026). Ilgari har to'g'ri javob zanjirni uzardi va qoida
    # amalda ishlamasdi.
    await state.update_data(jrn_javob_berilgan=list(javob_berilgan))

    yechim_korilgan = test_id in set(data.get("jrn_yechim_korilgan", []))
    is_correct, xp_gain = await record_attempt(
        session, user, test, selected, time_sec,
        solution_used=yechim_korilgan)

    idx = data.get("jrn_index", 0)
    test_ids = data.get("jrn_test_ids", [])
    # Yechim ko'rilgan savol sessiya foiziga ham kirmaydi
    correct = data.get("jrn_correct", 0) + (
        1 if is_correct and not yechim_korilgan else 0)
    hisobda = data.get("jrn_hisobda", 0) + (0 if yechim_korilgan else 1)
    # Sessiyada yig'ilgan Zehan Coin — qism yakunida ko'rsatiladi.
    # `user.xp` umumiy yig'indi, u «bu sessiyada nima topdim» degan
    # savolga javob bermaydi.
    yigilgan_xp = data.get("jrn_xp", 0) + (xp_gain or 0)
    await state.update_data(jrn_correct=correct, jrn_hisobda=hisobda,
                            jrn_xp=yigilgan_xp)
    is_last = idx >= len(test_ids) - 1

    # Variant matnida LaTeX bo'lishi mumkin («$163$ taga ortadi»).
    # Tozalanmasa o'quvchi dollar belgilarini ko'radi.
    ochiq = (test.answer_kind or "mcq") == "ochiq"
    correct_text = latex_render.to_unicode_inline(
        (test.open_answer or "?") if ochiq else
        next((o["text"] for o in test.options
              if o["id"] == test.correct_option_id), "?"))
    # Maqtov va dalda fanning o'z tilida: matematikada «yo'lni tanladingiz»,
    # fizikada «formulani qo'lladingiz», tarixda «sanani esladingiz».
    o = matnlar.ohang(await joriy_fan(session, user))

    if is_correct and yechim_korilgan:
        header = ("✅ <b>To'g'ri</b>\n"
                  "<i>Yechim ko'rilgani uchun ball berilmadi — "
                  "keyingisini o'zingiz uddalaysiz</i>")
    elif is_correct:
        header = f"✅ <b>{o.maqta()}</b>  +{xp_gain} Zehan Coin"
    elif ochiq:
        header = (
            f"❌ <b>{o.dalda_ber()}</b>\n"
            f"Sizning javobingiz: <i>{_h(yozilgan or '')}</i>\n"
            f"To‘g‘ri javob: <b>{_h(correct_text)}</b>"
        )
    else:
        sel_text = latex_render.to_unicode_inline(
            next((o_["text"] for o_ in test.options
                  if o_["id"] == selected), "?"))
        header = (
            f"❌ <b>{o.dalda_ber()}</b>\n"
            f"Sizning javobingiz: <i>{_h(selected)}) {_h(sel_text)}</i>\n"
            f"To'g'ri javob: <b>{_h(test.correct_option_id)}) "
            f"{_h(correct_text)}</b>"
        )
    # XATO QILGANDA YECHIM DARROV KO'RSATILADI (talab, 04.09.2026).
    #
    # 02.09.2026 da javob ekrani qisqartirilgan va izoh olib tashlangan
    # edi. Amalda esa o'quvchi xato qilib, NEGA xato qilganini bilmay
    # keyingi savolga o'tardi — o'sha xatoni yana takrorlash uchun.
    # Yechim bazada bor va u Xato daftarida ham, `/test` da ham
    # ko'rsatiladi; faqat asosiy o'quv oqimida yashiringan edi.
    #
    # To'g'ri javobda izoh qo'shilmaydi: o'quvchi bilgan narsasini
    # qayta o'qimaydi, ekran esa uzayib ketadi.
    matn = header
    if not is_correct:
        izoh = latex_render.to_unicode_inline(
            (test.explanation or "").strip())
        if izoh:
            matn += f"\n\n💡 <b>Yechim</b>\n{_h(izoh[:1200])}"

    javob_kb = journey_after_answer_kb(test.id, is_last)
    # Xato javob — ustoz taklifi uchun eng to'g'ri lahza: o'quvchi
    # aynan shu daqiqada nimani bilmasligini biladi. Ekranda yechim
    # ham turadi, ya'ni savoli ham aniqroq bo'ladi.
    if not is_correct and is_premium(user):
        from bot.handlers import mavzu_ustozi as _ustoz
        from bot.services import ai as _ai_s

        if _ai_s.is_available() and test.topic_id:
            javob_kb.inline_keyboard.append(
                [_ustoz.tugma(test.topic_id, "💬 Tushuntirib bering")])

    # Savol chatda QOLADI — javob uning ustiga yozilmaydi.
    await _karta(manba.bot, manba.message.chat.id, state, matn=matn,
                 kb=javob_kb, eskisini_saqla=True)
    await bildirgi.bildir(manba, "✅ To'g'ri!" if is_correct else "❌ Noto'g'ri")

    # Xatolarni ikki xil sanaymiz, chunki ular ikki xil narsani
    # bildiradi:
    #
    #   `jrn_ketma_ket_xato` — to'g'ri javobda NOLGA qaytadi. Ketma-ket
    #      5 ta xato = o'quvchi shu yerda qoqildi → darsni qayta
    #      ko'rsatamiz, sessiya davom etadi (yumshoq).
    #   `jrn_xato_jami`      — hech qachon nolga qaytmaydi. Sessiyada
    #      jami 5 ta xato = mavzu umuman bilinmayapti → sessiya
    #      to'xtaydi va mavzu qismlarga bo'lib o'rgatiladi (qattiq).
    #
    # Qattiq chegara ilgari «🤷 Bilmadim» tugmasidan ishga tushardi.
    # Tugma 03.09.2026 da olib tashlangach, u signalsiz qolgan edi —
    # ya'ni mavzuni qismlarga bo'lish mexanizmi o'lik bo'lardi.
    xato_jami = data.get("jrn_xato_jami", 0) + (0 if is_correct else 1)
    ketma_ket_xato = 0 if is_correct else data.get("jrn_ketma_ket_xato", 0) + 1
    await state.update_data(jrn_xato_jami=xato_jami,
                            jrn_ketma_ket_xato=ketma_ket_xato)

    # Qattiq chegara FAQAT o'lchov to'plamida. Qism ichida ishlayotgan
    # o'quvchi allaqachon «qismlarga bo'lib o'rganish» ichida — uni
    # yana o'sha yerga yuborish halqa bo'lardi.
    if not data.get("jrn_qism_id"):
        # To'plam qisqa bo'lsa (bepul o'quvchida 3 savol) chegara ham
        # qisqaradi, aks holda qoida hech qachon ishlamaydi.
        qattiq = min(BILINMADI_CHEGARA,
                     max(2, len(data.get("jrn_test_ids", []))))
        if xato_jami >= qattiq:
            await _bilmadim_chegarasi(manba, state, session, user)
            return

    if ketma_ket_xato >= XATO_CHEGARA:
        await state.update_data(jrn_ketma_ket_xato=0)
        await _darsga_qaytar(manba, session, data.get("jrn_topic_id", 0),
                             data.get("jrn_qism_id"))


# Bitta to'plamda shuncha xato bo'lsa, test to'xtatiladi: o'quvchi
# mavzuni bilmaydi, savol berishda davom etish uni charchatadi.
# Shundan keyin mavzu QISM-MAVZULARGA bo'lib o'rgatiladi.
BILINMADI_CHEGARA = 5

# Eski nom — 03.09.2026 gacha «Bilmadim» tugmasi bosilishini sanardi.
# Tugma olib tashlandi, chegara esa xato soniga o'tdi. Nom jim
# o'chirilmadi: tashqi kod va testlar unga murojaat qilishi mumkin.
BILMADIM_CHEGARA = BILINMADI_CHEGARA


# `callback` bu yerda `CallbackQuery` YOKI `_MatnManbasi` bo'lishi
# mumkin: butun zanjirdan faqat `.message` va `.bot` ishlatiladi.
async def _bilmadim_chegarasi(callback, state: FSMContext,
                              session, user: User) -> None:
    """5 marta «Bilmadim» bosilgach nima bo'ladi.

    Qism-mavzu to'plamida: to'plam to'xtaydi va SHU qismning nazariyasi
    ochiladi — o'quvchi savolni emas, mavzuni bilmayapti.
    Asosiy to'plamda (bunday holat endi bo'lmasligi kerak): mavzu
    qismlarga bo'lib o'rgatiladi.
    """
    data = await state.get_data()
    qism_id = data.get("jrn_qism_id")
    if not qism_id:
        await _mavzuni_organishga_yubor(callback, state, session, user)
        return

    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    await state.clear()

    nom = _h(qism.name) if qism else "Bu qism"
    await callback.message.answer(
        f"📌 <b>{nom}</b> — {BILINMADI_CHEGARA} ta savolda xato "
        f"bosildi.\n\nSavol berishda davom etish foyda bermaydi: "
        f"avval nazariyani ko'ramiz.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📖 Nazariyani ochish",
                                  callback_data=f"jrn:nqism:{qism_id}")],
            [InlineKeyboardButton(
                text="🔁 Qismni qayta ishlash",
                callback_data=f"jrn:qism:{qism.topic_id if qism else 0}:{qism_id}")],
        ]))


async def _mavzuni_organishga_yubor(callback: CallbackQuery, state: FSMContext,
                                    session, user: User) -> None:
    """To'plamni to'xtatib, mavzuni o'rganishga qaytaradi."""
    data = await state.get_data()
    topic_id = data.get("jrn_topic_id", 0)
    topic = await _topic_by_id(session, topic_id)

    prog = await _get_or_create_progress(session, user.id, topic_id)
    prog.mastered = False
    prog.consecutive_fails = (prog.consecutive_fails or 0) + 1
    prog.last_attempt_at = datetime.utcnow()
    await session.commit()

    await state.clear()
    await callback.message.answer(
        f"\U0001f4cc <b>{_h(topic.name_uz_lat) if topic else 'Bu mavzu'}</b> — "
        f"mavzu bilinmadi.\n\n"
        "To'plamni to'xtatdim. Endi mavzuni <b>qismlarga bo'lib</b>, "
        "<b>bir boshidan</b> o'rganamiz — birinchi qismdan boshlaymiz.")

    # Ro'yxat ko'rsatib qo'ymaymiz: o'quvchi qaysi qismdan boshlashni
    # bilmaydi. Bot birinchi qismni o'zi ochadi.
    if not await _qismdan_boshla(callback, state, session, user, topic_id):
        await _qismlar_royxati(callback.message, session, user, topic_id)


async def _qismdan_boshla(callback: CallbackQuery, state: FSMContext,
                          session, user: User, topic_id: int) -> bool:
    """Birinchi o'zlashtirilmagan qism-mavzuni DARROV ochadi.

    Tugma so'ralmaydi: o'quvchi «boshlash» ni bosib o'tirmasin.
    Ketma-ketlik — video dars, video bo'lmasa nazariya rasmi, so'ng
    shu qism bo'yicha test. Qism topilmasa `False` qaytadi.
    """
    from bot.services import adaptiv

    qismlar = await adaptiv.qismlar_royxati(session, topic_id)
    if not qismlar:
        return False

    tahlil = await adaptiv.mavzu_tahlili(session, user.id, topic_id)
    ozlashtirilgan = {q.subtopic_id for q in tahlil.qismlar
                      if q.ozlashtirilganmi}
    navbat = next((q for q in qismlar if q.id not in ozlashtirilgan), None)
    if navbat is None:
        return False

    tartib = [q.id for q in qismlar].index(navbat.id) + 1
    await callback.message.answer(
        f"\U0001f4d8 <b>{tartib}-qism: {_h(navbat.name)}</b>\n"
        f"<i>Jami {len(qismlar)} ta qism. Birma-bir yuramiz.</i>")

    # Darsni yuborib, testni darrov boshlaymiz
    await _qism_testini_boshla(callback, state, session, user,
                               topic_id, navbat.id)
    return True


async def _qism_testini_boshla(callback: CallbackQuery, state: FSMContext,
                               session, user: User, topic_id: int,
                               qism_id: int) -> bool:
    """Qism-mavzu sessiyasi: dars → ishlangan namunalar → test.

    Tartib (talab, 02.09.2026): o'quvchi avval KO'RADI, keyin
    ishlaydi. Bilmagan narsani ishlash mumkin emas.
    """
    from bot.services import adaptiv, namuna as namuna_xizmati

    await _qism_darsini_yubor(callback, state, session, topic_id, qism_id)

    reja = await adaptiv.qism_rejasi(session, user, topic_id, qism_id)
    toplam = [t for _, savollar in reja for t in savollar]
    if not toplam:
        # Eski yo'l: misol turlari biriktirilmagan qism
        toplam = await adaptiv.qism_toplami(session, user, topic_id, qism_id)
    # «Birga ishlaymiz» savollari to'plamdan AJRATIB olinadi — ular
    # mashq, ballga qo'shilmaydi. Ajratish `_kamida` dan OLDIN
    # bo'lishi shart: aks holda eng kam chegara ajratilgan savollarni
    # ham sanaydi va baholanadigan to'plam chegaradan pastga tushadi.
    birga_ids, toplam = _birga_ajrat(reja, toplam)

    # Reja bo'sh bo'lmasa ham u juda kichik chiqishi mumkin (misol
    # turlarining ko'pida savol qolmagan bo'lsa). Eng kam chegara
    # shu yerda ham qo'llanadi — aks holda o'quvchi bitta savolli
    # «sessiya» oladi.
    toplam = await _kamida(session, user, topic_id, toplam,
                           adaptiv.QISM_MIN)
    if not toplam:
        await callback.message.answer("Bu qismda savol qolmadi.")
        return False

    await state.set_state(JourneyFlow.in_test)
    await state.update_data(
        jrn_topic_id=topic_id,
        jrn_qism_id=qism_id,
        jrn_test_ids=[t.id for t in toplam],
        jrn_index=0,
        jrn_tushuntirilgan=[],
        jrn_correct=0,
        jrn_hisobda=0,
        jrn_yechim_korilgan=[],
        jrn_javob_berilgan=[],
        jrn_ketma_ket_yechim=0,
        jrn_ketma_ket_xato=0,
        jrn_xato_jami=0,
        jrn_xp=0,
        jrn_bosqich="kor",
        jrn_birga_ids=birga_ids,
        jrn_birga_index=0,
    )

    await _bosqich_kor(callback, state, session, user, topic_id, qism_id, reja)
    return True


def _birga_ajrat(reja, toplam):
    """To'plamdan «birga ishlaymiz» savollarini ajratib oladi.

    Har misol turining BIRINCHI savoli olinadi — reja ularni qiyinlik
    bo'yicha beradi, ya'ni o'quvchi usulni eng sodda misolda ko'radi.

    Ajratilganlar to'plamdan CHIQARILADI: aks holda o'quvchi bitta
    savolni ikki marta ko'rardi — bir marta yechimi bilan, keyin
    «mustaqil» deb yana bir marta.

    To'plam ajratishdan keyin juda kichrayib qolsa, ajratilmaydi:
    baholanadigan savol qolmasa qism yakuni ma'nosiz bo'ladi.
    """
    from bot.services import adaptiv

    birga = []
    for _usul, savollar in reja:
        if len(birga) >= adaptiv.BIRGA_SONI:
            break
        if savollar:
            birga.append(savollar[0])

    birga_idlar = {t.id for t in birga}
    qolgan = [t for t in toplam if t.id not in birga_idlar]
    if len(qolgan) < adaptiv.QISM_MIN - 1:
        return [], toplam
    return [t.id for t in birga], qolgan


async def _bosqich_kor(callback, state: FSMContext, session, user: User,
                       topic_id: int, qism_id: int, reja) -> None:
    """1-qadam: KO'RAMIZ — har misol turi uchun ishlangan namuna.

    Namuna manbalari `bot/services/oquv/namuna.py` da sifat bo'yicha
    tartiblangan: kitob qo'llanmasi -> dastur Exceli -> mutaxassis
    yozgan misol -> bazadagi eng oson savol.

    Fanda «misol turi» tushunchasi bo'lmasa (tarix) bosqich butunlay
    o'tkazib yuboriladi — sababi `namuna.NAMUNASIZ_FANLAR` izohida.
    """
    from bot.services import namuna as namuna_xizmati

    topic = await _topic_by_id(session, topic_id)

    usullar = []
    if namuna_xizmati.namuna_bosqichi_bormi(topic):
        usullar = [usul for usul, _ in reja]
        if not usullar:
            # Qismda misol turlari rejaga tushmagan bo'lishi mumkin —
            # o'quvchi baribir avval KO'RISHI kerak. `qism_namunalari`
            # shu holat uchun yozilgan edi, lekin hech qayerdan
            # chaqirilmasdi (03.09.2026 da ulandi).
            usullar = [u for u, _rasm
                       in await namuna_xizmati.qism_namunalari(
                           session, topic, qism_id)]

    # SARLAVHA RASMLARDAN KEYIN QAROR QILINADI. Ilgari u `usullar`
    # bo'sh emasligiga qarab yuborilardi va «N ta misol turi. Har
    # biriga tayyor yechim» deb va'da berardi — namuna chiqmasa ham.
    # Fizikada 3130 usul turidan 1438 tasida `sample_solved` yo'q,
    # ya'ni bu va'da tez-tez quruq qolardi (05.09.2026).
    tayyor = []
    for usul in usullar:
        rasmlar = await namuna_xizmati.usul_namunasi(session, topic, usul)
        if rasmlar:
            tayyor.append((usul, rasmlar))

    if tayyor:
        await callback.message.answer(
            f"👀 <b>1-qadam: KO'RAMIZ</b>\n"
            f"<i>{len(tayyor)} ta misol turi. Har biriga tayyor yechim — "
            f"diqqat bilan qarang.</i>")
        for tartib, (usul, rasmlar) in enumerate(tayyor, 1):
            for i, png in enumerate(rasmlar):
                xabar = await callback.message.answer_photo(
                    BufferedInputFile(
                        png, filename="namuna_" + str(usul.id) + ".png"),
                    caption=("📐 <b>" + str(tartib) + ". "
                             + _h(usul.name) + "</b>") if i == 0 else None)
                await _video_eslab_qol(state, xabar.message_id)
    elif namuna_xizmati.namuna_bosqichi_bormi(topic):
        # Namuna topilmadi, lekin bosqich BO'LIB O'TADI: o'quvchi
        # yuqorida nazariyani ko'radi. Ilgari bu holatda hech qanday
        # sarlavha chiqmasdi va o'quvchi nazariya betlaridan
        # to'g'ridan-to'g'ri baholanadigan testga tushib ketardi —
        # qaysi bosqichda ekanini bilmay.
        #
        # Sarlavha MISOL VA'DA QILMAYDI (05.09.2026 qarori): quruq
        # va'da bermaslik uchun matn faqat nazariyaga ishora qiladi.
        # Fanda misol turi tushunchasi bo'lmasa (tarix) bu yerga
        # umuman kirilmaydi — bosqich o'tkazib yuboriladi.
        await callback.message.answer(
            "👀 <b>1-qadam: KO'RAMIZ</b>\n"
            "<i>Yuqoridagi nazariyani diqqat bilan o'qing.</i>")

    data = await state.get_data()
    if data.get("jrn_birga_ids"):
        xabar = await callback.message.answer(
            "Tayyormisiz? Endi bir nechta misolni <b>birga</b> ishlaymiz.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="🤝 Birga ishlaymiz",
                                     callback_data="jrn:birga")]]))
        await _video_eslab_qol(state, xabar.message_id)
        return

    # Birga bosqichi tushmadi (savol yetmadi) - to'g'ridan mustaqil ishga
    await state.update_data(jrn_bosqich="ozing")
    await _send_question(callback.message, state, session, user)


async def _keyingi_qism(session, user: User, topic_id: int, joriy_id: int):
    """Joriydan keyingi, hali o'zlashtirilmagan qism-mavzu."""
    from bot.services import adaptiv

    qismlar = await adaptiv.qismlar_royxati(session, topic_id)
    if not qismlar:
        return None

    tahlil = await adaptiv.mavzu_tahlili(session, user.id, topic_id)
    ozlashtirilgan = {q.subtopic_id for q in tahlil.qismlar
                      if q.ozlashtirilganmi}
    ozlashtirilgan.add(joriy_id)

    idlar = [q.id for q in qismlar]
    boshi = idlar.index(joriy_id) + 1 if joriy_id in idlar else 0
    for qism in qismlar[boshi:] + qismlar[:boshi]:
        if qism.id not in ozlashtirilgan:
            return qism
    return None


async def _qismlar_royxati(xabar, session, user: User, topic_id: int) -> None:
    """Mavzu ichidagi qism-mavzular ro'yxati — qaysi biri o'zlashtirilgani bilan."""
    from bot.services import adaptiv

    qismlar = await adaptiv.qismlar_royxati(session, topic_id)
    if not qismlar:
        # Qism-mavzular ajratilmagan mavzu — eski yo'l bilan davom etamiz
        bor = await _get_main_lesson(session, topic_id) is not None
        await xabar.answer("Bu mavzu qismlarga bo'linmagan.",
                           reply_markup=journey_video_kb(topic_id, has_video=bor))
        return

    tahlil = await adaptiv.mavzu_tahlili(session, user.id, topic_id)
    holat = {q.subtopic_id: q for q in tahlil.qismlar}

    qatorlar = []
    for qism in qismlar:
        h = holat.get(qism.id)
        belgi = "✅" if (h and h.ozlashtirilganmi) else "▫️"
        qatorlar.append([InlineKeyboardButton(
            text=f"{belgi} {qism.name[:40]}",
            callback_data=f"jrn:qism:{topic_id}:{qism.id}")])

    bor = await _get_main_lesson(session, topic_id) is not None
    if bor:
        qatorlar.insert(0, [InlineKeyboardButton(
            text="🎬 Avval mavzu videosini ko'rish",
            callback_data=f"jrn:video:{topic_id}")])
    qatorlar.append([InlineKeyboardButton(text="⬅️ Mavzular",
                                          callback_data="jrn:topics")])

    await xabar.answer(
        "📚 <b>Qism-mavzular</b>\n"
        "<i>Birma-bir ishlaymiz. ✅ — o'zlashtirilgan.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(F.data.startswith("jrn:qismlar:"))
async def cb_qismlar(callback: CallbackQuery, session, user: User):
    topic_id = int(callback.data.split(":")[2])
    from bot.services.oquv import ms_qulf as _msq
    if await _msq.tekshir(callback, session, user, topic_id):
        return
    await bildirgi.bildir(callback)
    await _qismlar_royxati(callback.message, session, user, topic_id)


async def _qism_darsini_yubor(callback: CallbackQuery, state: FSMContext,
                              session, topic_id: int, qism_id: int) -> None:
    """Qism-mavzu darsi: video bo'lsa video, bo'lmasa nazariya rasmi.

    Test shundan keyin boshlanadi — o'quvchi avval tushuntirishni
    ko'radi. Ikkalasi ham topilmasa jimgina o'tiladi: testning o'zi
    baribir foydali.
    """
    from bot.services import nazariya_pdf as npdf

    # 1) Shu qismning videosi (avval qismga yuklangani, so'ng usul turlari)
    dars = await _qism_darsi(session, qism_id)

    # 2) Bo'lmasa — mavzuning darsi. U o'zi birinchi qism videosini,
    # topolmasa mavzudagi istalgan videoni qaytaradi.
    if dars is None:
        dars = await _get_main_lesson(session, topic_id)

    if dars is not None:
        yuborildi = await _send_lesson_video(
            callback.bot, callback.message.chat.id, dars,
            caption=f"🎬 {_h(dars.title or 'Video dars')}", state=state)
        if yuborildi:
            # Video ko'rgan o'quvchi nazariyani ham ochishi mumkin —
            # lekin majburiy emas, shuning uchun tugma sifatida.
            if npdf.qism_fayli(qism_id) is not None:
                xabar = await callback.message.answer(
                    "<i>Nazariya ham tayyor — kerak bo'lsa oching.</i>",
                    reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                        InlineKeyboardButton(
                            text="📖 Nazariya",
                            callback_data=f"jrn:nqism:{qism_id}")]]))
                await _video_eslab_qol(state, xabar.message_id)
            return

    # 3) Video yo'q — LaTeX qo'llanmadan nazariya betlari.
    # O'quvchi video kutayotganini bilsin: «yo'q» emas, «tayyorlanmoqda».
    await callback.message.answer(
        "🎬 <i>Video dars tayyorlanmoqda — hozircha nazariya bilan "
        "o'rganamiz.</i>")

    betlar = await npdf.qism_rasmlari(qism_id)
    if not betlar:
        return

    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    if qism is None:
        return
    await _qism_betini_yubor(callback.message, qism, betlar, 0)


@router.callback_query(F.data.startswith("jrn:qvideo:"))
async def cb_qism_videosi(callback: CallbackQuery, state: FSMContext,
                          session, user: User):
    """«Qism videosini qayta ko'rish» — tugma bor edi, ushlovchi yo'q edi.

    `journey_qism_result_kb` uni qism testidan o'tolmagan o'quvchiga
    ko'rsatadi. Handler bo'lmagani uchun bosgan odam «tugma eskirgan»
    alertini olardi — aynan qayta ko'rish kerak bo'lgan paytda.
    """
    qism_id = int(callback.data.split(":")[2])

    qism = (await session.execute(
        select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
    if qism is None:
        await callback.answer(matnlar.topilmadi("Qism"), show_alert=True)
        return

    dars = await _qism_darsi(session, qism_id)
    if dars is None:
        await callback.answer("🎬 Video tayyorlanmoqda", show_alert=True)
        return

    await bildirgi.bildir(callback, "🎬 Yuborilmoqda…")
    await _send_lesson_video(
        callback.bot, callback.message.chat.id, dars,
        caption=f"🎬 {_h(dars.title or qism.name)}", state=state)


@router.callback_query(F.data.startswith("jrn:qism:"))
async def cb_qism_boshla(callback: CallbackQuery, state: FSMContext,
                         session, user: User):
    """Qism-mavzu: video dars (yoki nazariya), so'ng shu qism testi."""
    _, _, topic_id_s, qism_id_s = callback.data.split(":")
    topic_id, qism_id = int(topic_id_s), int(qism_id_s)
    from bot.services.oquv import ms_qulf as _msq
    if await _msq.tekshir(callback, session, user, topic_id):
        return

    await bildirgi.bildir(callback)
    await _qism_testini_boshla(callback, state, session, user,
                               topic_id, qism_id)


@router.callback_query(F.data.startswith("jrn:xato:"))
async def cb_testda_xato(callback: CallbackQuery, session, user: User):
    """O'quvchi savoldagi xatoni bildiradi.

    Xato savol jimgina qolsa, u yuzlab odamni adashtiraveradi. Shuning
    uchun xabar darhol adminlarga boradi: savol matni, uning id si va
    kim aytgani. Admin bir bosishda savolni ro'yxatdan olib qo'yadi.
    """
    test_id = int(callback.data.split(":")[2])
    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer(matnlar.topilmadi("Savol"), show_alert=True)
        return

    # NAVBATGA YOZAMIZ, keyin xabar qilamiz (10-band). Telegram
    # xabari o'qilmasa ko'milib qoladi; jadvaldagi qator esa
    # mutaxassis ro'yxatida turadi va yopilgani ko'rinadi.
    xabar_id = await xabar_navbati.qoshish(
        session, user, test_id=test.id, kind=XATO_XABARI)

    await bildirgi.bildir(callback, "Rahmat! Xabar yuborildi ✅", ogoh=True)

    savol = latex_render.to_unicode_inline(test.question_text or "")[:400]
    matn = (f"⚠️ <b>Testda xato</b> — savol <code>{test.id}</code>\n\n"
            f"{_h(savol)}\n\n"
            f"To'g'ri javob: <b>{_h(test.correct_option_id or '—')}</b>\n"
            f"Aytgan: {_h(user.first_name or '—')} "
            f"<code>{user.tg_user_id}</code>\n"
            f"Navbat: <code>#{xabar_id}</code>")
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🚫 Savolni yopish",
                             callback_data=f"jrn:xatoyop:{test.id}")]])

    for admin_id in settings.admin_ids_list:
        try:
            await callback.bot.send_message(admin_id, matn, reply_markup=kb)
        except Exception:
            pass


@router.callback_query(F.data.startswith("jrn:xatoyop:"))
async def cb_xato_yop(callback: CallbackQuery, session, user: User):
    """Admin xato savolni ro'yxatdan oladi (o'chirmaydi — tiklash mumkin)."""
    from bot.services import rollar

    if not rollar.admin_mi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return

    test_id = int(callback.data.split(":")[2])
    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer(matnlar.topilmadi("Savol"), show_alert=True)
        return

    test.is_published = False
    await session.commit()
    # Shu savol haqidagi BARCHA ochiq xabarlar ham yopiladi: aks holda
    # mutaxassis allaqachon hal qilingan savol haqidagi o'n xabarni
    # qo'lda bittalab yopishi kerak bo'lardi.
    await xabar_navbati.savol_xabarlarini_yop(session, test.id, user)
    await bildirgi.bildir(callback, "Savol yopildi", ogoh=True)
    try:
        await callback.message.edit_text(
            callback.message.html_text + "\n\n🚫 <b>Yopildi</b>")
    except Exception:
        pass


# ───────────────────── 💬 Fikr bildirish (10-band) ─────────────────────
#
# Xato xabaridan FARQI: «savolda xato» bir bosishda ketadi (o'quvchi
# nuqsonni ko'rgan, izohlashga vaqti yo'q), fikr esa MATN talab
# qiladi. Shu sabab alohida holat: test oqimida yozilgan matn
# `msg_ochiq_javob` tomonidan JAVOB deb qabul qilinardi va fikr
# yo'qolib, o'quvchiga «noto'g'ri» deb javob berilardi.


@router.callback_query(F.data.startswith("jrn:fikr:"))
async def cb_fikr_sora(callback: CallbackQuery, state: FSMContext):
    """Fikr matnini so'raydi."""
    test_id = int(callback.data.split(":")[2])
    await bildirgi.bildir(callback)
    # Test holati SAQLANADI: fikr yozib bo'lgach o'quvchi o'sha
    # to'plamga qaytadi. Shuning uchun `state.clear()` emas — faqat
    # holat almashadi va kerakli kalitlar joyida qoladi.
    await state.update_data(fikr_test_id=test_id)
    await state.set_state(SavolFikri.matn)
    await callback.message.answer(
        "💬 <b>Fikringizni yozing</b>\n\n"
        "Savol, tushuntirish yoki bot haqida — bemalol yozing. "
        "Mutaxassis o'qib chiqadi.\n\n"
        "<i>Bekor qilish uchun /bekor</i>")


@router.message(SavolFikri.matn, F.text, ~F.text.startswith("/"))
async def msg_fikr(message: Message, state: FSMContext, session, user: User):
    """Fikrni navbatga yozadi va o'quvchini testga qaytaradi."""
    malumot = await state.get_data()
    test_id = malumot.get("fikr_test_id") or None

    await xabar_navbati.fikr(session, user, message.text or "",
                             test_id=test_id)

    # Test to'plami yarim qolgan bo'lsa — o'sha yerga qaytaramiz.
    # Aks holda o'quvchi fikr yozgani uchun sessiyasini yo'qotardi.
    if malumot.get("jrn_test_ids"):
        await state.set_state(JourneyFlow.in_test)
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="➡️ Davom etish",
                                 callback_data="jrn:next")]])
    else:
        await state.set_state(None)
        kb = None

    await message.answer("✅ Rahmat! Fikringiz mutaxassisga yetkazildi.",
                         reply_markup=kb)


@router.callback_query(F.data.startswith("jrn:yechim:"))
async def cb_yechim(callback: CallbackQuery, state: FSMContext, session, user: User):
    """Javobdan oldin yechimni ko'rsatadi.

    Ikki narsa muhim:
      • yechim bazadan olinadi, bo'lmasa AI yozadi va BAZAGA saqlanadi —
        keyingi safar model qayta chaqirilmaydi;
      • shu savol ballga kirmaydi: javob belgilansa ham Zehan Coin berilmaydi va
        adaptiv dvigatel uni «o'zlashtirdi» deb hisoblamaydi.
    """
    from bot.services import yechim as yechim_xizmati

    test_id = int(callback.data.split(":")[2])
    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if not test:
        await callback.answer(matnlar.topilmadi("Savol"), show_alert=True)
        return

    # To'liq yechim — kurs a'zolari uchun. Bepul odam savolning javobini
    # baribir ko'radi (xato bo'lsa), lekin qadam-baqadam yechim kursda.
    if not is_premium(user):
        await _premium_lock(callback, "To'liq yechimlar", session, user)
        return

    data = await state.get_data()
    if test_id in set(data.get("jrn_yechim_korilgan", [])):
        await callback.answer("Yechim yuqorida turibdi 👆")
        return

    await bildirgi.bildir(callback, "💡 Yechim tayyorlanmoqda…")

    natija = await yechim_xizmati.yechim_ol(session, test)
    if not natija.bormi:
        # Yozma yechim yo'q — avval MUTAXASSIS VIDEOSI. `_get_micro_lesson`
        # aniqdan umumiyga qarab tanlaydi: savolga → usul turiga → qism
        # mavzuga biriktirilgan video. Bu funksiya yozilgan, lekin hech
        # qayerdan chaqirilmasdi: yuklangan videolar «Yechim» bosilganda
        # umuman chiqmasdi (03.09.2026 da ulandi).
        dars = await _get_micro_lesson(session, test)
        if dars is not None and await _send_lesson_video(
                callback.bot, callback.message.chat.id, dars,
                caption="🎬 <b>Shu turdagi tushuntirish</b>", state=state):
            korilgan = set(data.get("jrn_yechim_korilgan", []))
            korilgan.add(test_id)
            await state.update_data(jrn_yechim_korilgan=list(korilgan))
            return

        # Video ham yo'q — kitob qo'llanmasidan shu usul turiga mos
        # ISHLANGAN MISOLNI kesib beramiz. O'quvchi hech bo'lmasa
        # namunani ko'radi.
        misollar = await _usul_misoli(session, test)
        if misollar:
            from aiogram.types import BufferedInputFile

            for i, png in enumerate(misollar):
                xabar = await callback.message.answer_photo(
                    BufferedInputFile(png,
                                      filename=f"misol_{test_id}_{i + 1}.png"),
                    caption=("📐 <b>Shu turdagi ishlangan misol</b>"
                             if i == 0 else None))
                await _video_eslab_qol(state, xabar.message_id)
            korilgan = set(data.get("jrn_yechim_korilgan", []))
            korilgan.add(test_id)
            await state.update_data(jrn_yechim_korilgan=list(korilgan))
            return

        await callback.message.answer(
            "Bu savolning yechimi hali yozilmagan. "
            "Javobni belgilang — keyin nazariyani birga ko'ramiz.")
        return

    # Shu savol ballsiz ishlanadi
    korilgan = set(data.get("jrn_yechim_korilgan", []))
    korilgan.add(test_id)
    ketma_ket = data.get("jrn_ketma_ket_yechim", 0) + 1
    await state.update_data(jrn_yechim_korilgan=list(korilgan),
                            jrn_ketma_ket_yechim=ketma_ket)

    matn = (natija.matn or "").strip()
    if len(matn) > 900:
        matn = matn[:900].rsplit(" ", 1)[0] + "…"

    # Formulasi bo'lsa rasm bo'lib chiqadi — kasr, ildiz va daraja
    # oddiy matnda buziladi.
    xabarlar = await latex_render.send_explanation(
        callback.message, matn, prefix="💡 <b>Yechim</b>")
    izoh = await callback.message.answer(
        "<i>Bu savol ballga qo'shilmaydi. Javobni belgilang — keyingi "
        "savolga o'tamiz.</i>")
    # Yechim ham sessiya xabari: keyingi savolda chatdan olib tashlanadi
    for xabar_id in (xabarlar or []) + [izoh.message_id]:
        await _video_eslab_qol(state, xabar_id)

    # Ketma-ket yechim ko'rish ham «bilmayapman» degani: chegaraga
    # yetganda mavzu qismlarga bo'lib o'rgatiladi — «Bilmadim» oqimidagi
    # bilan bir xil qoida.
    #
    # Ikki xato tuzatildi (03.09.2026). Bu chaqiruv noto'g'ri tabulyatsiya
    # bilan yuqoridagi xabar siklining ICHIDA qolgan va SHARTSIZ edi:
    # birinchi yechimdayoq, har yuborilgan xabar uchun bir martadan ishga
    # tushib, o'quvchini to'plamdan uzib nazariyaga yuborardi.
    chegara = min(BILMADIM_CHEGARA, max(2, len(data.get("jrn_test_ids", []))))
    if ketma_ket >= chegara:
        await _bilmadim_chegarasi(callback, state, session, user)


# ─────────────────── 2-QADAM: BIRGA ISHLAYMIZ ───────────────────
# Gradual release ning o'rta bosqichi: o'quvchi yakka qolmaydi.
# Yechim OLDIN ko'rsatiladi, javobni o'zi bosadi, lekin ball
# hisoblanmaydi. Maqsad — usulni qo'lda takrorlash, o'lchash emas.


async def _birga_savolini_yubor(target, state: FSMContext, session,
                                user: User) -> None:
    """Navbatdagi «birga» savolini yechimi bilan chiqaradi."""
    from bot.services import yechim as yechim_xizmati

    data = await state.get_data()
    idlar = data.get("jrn_birga_ids", [])
    i = data.get("jrn_birga_index", 0)

    if i >= len(idlar):
        await _bosqichni_ozingga_otkaz(target, state, session, user)
        return

    test = (await session.execute(
        select(Test).where(Test.id == idlar[i]))).scalar_one_or_none()
    if test is None:
        await state.update_data(jrn_birga_index=i + 1)
        await _birga_savolini_yubor(target, state, session, user)
        return

    sarlavha = await target.answer(
        f"🤝 <b>2-qadam: BIRGA ISHLAYMIZ</b>  ({i + 1}/{len(idlar)})\n"
        f"<i>Yechimni oldin ko'rsataman. Siz javobni belgilaysiz — "
        f"bu ball emas, mashq.</i>")
    await _video_eslab_qol(state, sarlavha.message_id)

    # Yechim: bazadagi tayyor matn, bo'lmasa savolning izohi
    natija = await yechim_xizmati.yechim_ol(session, test)
    matn = (natija.matn if natija.bormi else test.explanation) or ""
    if matn.strip():
        xabarlar = await latex_render.send_explanation(
            target, matn.strip()[:900], prefix="💡 <b>Yechimi</b>")
        for xid in (xabarlar or []):
            await _video_eslab_qol(state, xid)

    png = await latex_render.render_test_card_png_async(
        test.question_text, test.options,
        rasm=getattr(test, "image_path", None))
    kb = journey_birga_kb(test.id, test.options)
    if png:
        await _karta(target.bot, target.chat.id, state, png=png, kb=kb)
    else:
        variantlar = "\n".join(
            f"<b>{_h(o['id'])})</b> {_h(latex_render.to_unicode_inline(o['text']))}"
            for o in test.options)
        await _karta(target.bot, target.chat.id, state,
                     matn=f"{_h(test.question_text)}\n\n{variantlar}", kb=kb)


async def _bosqichni_ozingga_otkaz(target, state: FSMContext, session,
                                   user: User) -> None:
    """3-qadamga o'tish: endi ball hisoblanadi."""
    data = await state.get_data()
    await state.update_data(jrn_bosqich="ozing", jrn_index=0)
    xabar = await target.answer(
        f"💪 <b>3-qadam: O'ZINGIZ</b>\n"
        f"<i>{len(data.get('jrn_test_ids', []))} ta savol. "
        f"Endi ball hisoblanadi.</i>")
    await _video_eslab_qol(state, xabar.message_id)
    await _send_question(target, state, session, user)


@router.callback_query(F.data == "jrn:birga")
async def cb_birga_boshla(callback: CallbackQuery, state: FSMContext,
                          session, user: User):
    await bildirgi.bildir(callback)
    await _birga_savolini_yubor(callback.message, state, session, user)


@router.callback_query(F.data.startswith("jbirga:"))
async def cb_birga_javob(callback: CallbackQuery, state: FSMContext,
                         session, user: User):
    """«Birga» savoliga javob — ball hisoblanmaydi.

    `cb_answer` dan ATAYLAB alohida: u sessiya hisobini, xato
    chegaralarini va yakun oqimini boshqaradi. «Birga» savollari
    ularning hech biriga qo'shilmasligi kerak, aks holda mashq
    o'lchovga aralashib ketadi.

    `record_attempt` esa CHAQIRILADI: urinish bazaga tushmasa,
    adaptiv dvigatel o'quvchi bu qismda ishlaganini ko'rmaydi.
    `solution_used=True` — yechim ko'rsatilgan, ya'ni Zehan Coin
    berilmaydi va tahlil bu javobni «o'zlashtirdi» deb hisoblamaydi.
    Kunlik seriya esa oshadi: o'quvchi bugun o'qidi.
    """
    parts = callback.data.split(":")
    test_id, tanlangan = int(parts[1]), parts[2]

    data = await state.get_data()
    javob_berilgan = set(data.get("jrn_javob_berilgan", []))
    if test_id in javob_berilgan:
        await callback.answer("Bu savol allaqachon belgilangan")
        return

    test = (await session.execute(
        select(Test).where(Test.id == test_id))).scalar_one_or_none()
    if test is None:
        await callback.answer(matnlar.topilmadi("Savol"), show_alert=True)
        return

    togri = tanlangan == test.correct_option_id
    javob_berilgan.add(test_id)
    await state.update_data(jrn_javob_berilgan=list(javob_berilgan),
                            jrn_birga_index=data.get("jrn_birga_index", 0) + 1)

    await record_attempt(session, user, test, tanlangan, 0,
                         solution_used=True)
    await session.commit()

    await bildirgi.bildir(callback, "✅ Aynan shunday" if togri else "Zarari yo'q")
    xabar = await callback.message.answer(
        "✅ <b>Aynan shunday.</b> Endi o'zingiz sinab ko'rasiz."
        if togri else
        "<b>Zarari yo'q</b> — yechimga yana bir qarang. "
        f"To'g'ri javob: <b>{_h(test.correct_option_id)}</b>")
    await _video_eslab_qol(state, xabar.message_id)

    await _birga_savolini_yubor(callback.message, state, session, user)


async def _misol_bormi(session, test: Test) -> bool:
    """Shu savol usuli uchun kesib beriladigan misol bormi.

    Yengil tekshiruv: PDF ochilmaydi, faqat fayl bor-yo'qligi va
    savolga usul turi biriktirilgani qaraladi. Tugmani ko'rsatish
    uchun shu yetarli.
    """
    from bot.services import misol_kesish

    if not test.method_type_id:
        return False
    topic = await _topic_by_id(session, test.topic_id)
    if topic is None:
        return False
    return misol_kesish.yechim_fayli(topic.subject_id, topic.id) is not None


async def _usul_misoli(session, test: Test) -> list[bytes]:
    """Savol usuliga mos ishlangan misol — yechim qo'llanmasidan kesib.

    Savolga usul turi biriktirilmagan bo'lsa (`method_type_id` bo'sh)
    hech narsa qaytmaydi: tasodifiy misol ko'rsatish o'quvchini
    chalg'itadi.
    """
    from bot.database import MethodType
    from bot.services import misol_kesish

    if not test.method_type_id:
        return []

    usul = (await session.execute(
        select(MethodType).where(
            MethodType.id == test.method_type_id))).scalar_one_or_none()
    if usul is None:
        return []

    topic = await _topic_by_id(session, test.topic_id)
    if topic is None:
        return []

    return await misol_kesish.usul_misoli(
        topic.subject_id, topic.id, usul.name, usul.id)


@router.callback_query(F.data.startswith("jrn:micro:"))
async def cb_micro_video(callback: CallbackQuery, state: FSMContext,
                         session, user: User):
    """«🤷 Bilmadim» — tugma OLIB TASHLANDI, handler eski xabarlar uchun.

    Tugma 03.09.2026 da o'quvchi ekranidan chiqarildi (egasining
    qarori): o'lchov ekranida ortiqcha tanlov chalg'itardi. Uning
    vazifasini — «o'quvchi mavzuni bilmayapti» degan signalni — endi
    xatolarning o'zi bajaradi (`cb_answer` dagi `jrn_xato_jami`).

    Handler NEGA o'chirilmadi. Telegramda eski xabarlar tugmalari bilan
    turaveradi va bosilishi mumkin. Handler bo'lmasa tugma «aylanib»
    qoladi — bu ishlamaydigan tugmadan ham yomon.

    Tanasi ham bo'shatildi: u `jrn_ketma_ket_yechim` ni surar va
    `_bilmadim_chegarasi` ni chaqirardi. Endi o'sha chegara boshqa
    signaldan ishlaydi — ikki xil hisob bitta state kalitini buzardi.
    """
    await callback.answer(
        "Bu tugma olib tashlandi. Savolni ishlayvering — yordam kerak "
        "bo'lsa «💡 Yechim» tugmasi bor.", show_alert=True)


# Ketma-ket shuncha xatodan keyin o'quvchi darsga qaytariladi: bu
# yerda muammo savolda emas, mavzuni tushunmaganda.
XATO_CHEGARA = 5


# `callback` — `CallbackQuery` yoki `_MatnManbasi` (yuqoriga qarang).
async def _darsga_qaytar(callback, session, topic_id: int,
                         qism_id) -> None:
    """«Video darsni yoki nazariyani qayta ko'ring» — tugmalari bilan."""
    qatorlar = []
    if await _get_main_lesson(session, topic_id) is not None:
        qatorlar.append([InlineKeyboardButton(
            text="🎬 Video darsni qayta ko'rish",
            callback_data=f"jrn:video:{topic_id}")])
    if qism_id:
        qatorlar.append([InlineKeyboardButton(
            text="📖 Nazariyani qayta o'qish",
            callback_data=f"jrn:nqism:{qism_id}")])
    else:
        qatorlar.append([InlineKeyboardButton(
            text="📖 Nazariyani qayta o'qish",
            callback_data=f"jrn:nazariya:{topic_id}")])

    await callback.message.answer(
        f"📌 <b>Ketma-ket {XATO_CHEGARA} ta xato.</b>\n"
        "Savol berishda davom etish foyda bermaydi — video darsni yoki "
        "nazariyani qayta ko'ring, keyin davom etamiz.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


@router.callback_query(JourneyFlow.in_test, F.data == "jrn:next")
async def cb_next(callback: CallbackQuery, state: FSMContext, session, user: User):
    data = await state.get_data()
    await state.update_data(jrn_index=data.get("jrn_index", 0) + 1)
    # Karta o'z o'rnida yangilanadi — o'chirish shart emas
    await _send_question(callback.message, state, session, user)
    await callback.answer()


@router.callback_query(JourneyFlow.in_test, F.data == "jrn:finish")
async def cb_finish(callback: CallbackQuery, state: FSMContext, session, user: User):
    await _finish(callback.message, state, session, user)
    await callback.answer()


async def _finish_free(message: Message, state: FSMContext, session, user: User):
    """BEPUL yakun — 80% gate/o'zlashtirish YO'Q, faqat natija + kurs taklifi."""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    from bot.services.oquv.test_engine import DAILY_FREE_LIMIT

    data = await state.get_data()
    topic = await _topic_by_id(session, data.get("jrn_topic_id", 0))
    total = len(data.get("jrn_test_ids", []))
    correct = data.get("jrn_correct", 0)
    score = int(correct * 100 / total) if total else 0
    left = max(0, DAILY_FREE_LIMIT - (user.daily_test_count or 0))

    o = matnlar.ohang(await joriy_fan(session, user))
    mavzu_nomi = _h(topic.name_uz_lat) if topic else "Mavzu"

    # Natijaga qarab bitta jumla: maqtov yoki keyingi qadam. Ilgari bu
    # yerda foizdan qat'i nazar kurs reklamasi turardi — 100% olgan
    # o'quvchi ham «sizga video dars kerak» degan xabarni ko'rardi.
    if score >= 80:
        izoh = f"{o.emoji} Mustahkam natija. Keyingi mavzuga o'tsangiz bo'ladi."
    elif score >= 50:
        izoh = (f"{o.emoji} Yaxshi boshlandi. Xato ketgan joylarni bir "
                "ko'rib chiqsak, mahkam o'tirib qoladi.")
    else:
        izoh = (f"{o.emoji} Bu mavzu hali yangi — normal holat. "
                "Video dars bilan qaytsak, ancha oson ko'rinadi.")

    text = (
        f"🏁 <b>{mavzu_nomi}</b>\n\n"
        f"To'g'ri javoblar: <b>{correct}/{total}</b> · <b>{score}%</b>\n"
        f"🎁 Bugun qolgan bepul test: <b>{left}</b>\n\n"
        f"{izoh}"
    )
    qatorlar = []
    if total and correct < total:   # xato bor — takrorlashga yo'l (23.11.2026)
        qatorlar.append([InlineKeyboardButton(text="📕 Xatolarni takrorlash", callback_data="mist:open")])
    qatorlar.append([InlineKeyboardButton(text="👨‍👩‍👧 Natijani ota-onamga ko'rsatish", callback_data="parent:invite")])
    qatorlar += [
        [InlineKeyboardButton(text="🎓 Kurs haqida", callback_data="course:info")],
        [InlineKeyboardButton(text="⬅️ Mavzular", callback_data="jrn:topics")],
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=qatorlar)
    await state.clear()
    try:
        await message.edit_text(text, reply_markup=kb)
    except Exception:
        await message.answer(text, reply_markup=kb)


async def _finish(message: Message, state: FSMContext, session, user: User):
    """Mavzu to'plami tugadi: o'zlashtirish, zaif qismlar va keyingi qadam.

    Ikki farq bor eski mantiqdan:
      • foiz YECHIM KO'RILMAGAN savollardan hisoblanadi — yechimni o'qib
        belgilangan javob bilishni ko'rsatmaydi;
      • mavzu «tugallandi» bo'lishi uchun umumiy foiz yetishi kam:
        bironta zaif qism-mavzu qolmasligi ham kerak.
    """
    from bot.services import adaptiv

    # OXIRGI SAVOL KARTASI HAM CHATDAN KETADI. `_karta` saqlangan
    # kartalarni KEYINGI karta yuborilganda o'chiradi; sessiya
    # tugaganda esa keyingi karta yo'q va oxirgi savol chatda qolib
    # ketardi. Yakunda chatda faqat video/nazariya va yakun ekrani
    # qolishi kerak (talab, 05.09.2026).
    await _eski_kartalarni_tozala(message.bot, message.chat.id, state)

    data = await state.get_data()

    # Bepul foydalanuvchi — 80% gate ishlamaydi (u kurs a'zolari uchun).
    #
    # Lekin QISM yakuni bundan mustasno: `qism_id` tekshiruvi ilgari
    # shu shartdan KEYIN kelardi va bepul o'quvchi qismni tugatganda
    # mavzu darajasidagi ekranni olardi — qism haqida bir og'iz so'z
    # yo'q edi (03.09.2026).
    if not is_premium(user) and not data.get("jrn_qism_id"):
        await _finish_free(message, state, session, user)
        return
    topic_id = data.get("jrn_topic_id", 0)
    qism_id = data.get("jrn_qism_id")
    jami = len(data.get("jrn_test_ids", []))
    correct = data.get("jrn_correct", 0)
    hisobda = data.get("jrn_hisobda", jami)          # yechimsiz ishlanganlar
    yechimli = jami - hisobda
    score = int(correct * 100 / hisobda) if hisobda else 0

    topic = await _topic_by_id(session, topic_id)

    # TAKROR SESSIYASI — alohida yakunlanadi.
    #
    # Natija mavzu bahosiga yozilmaydi: takror mavzuni qaytadan
    # o'lchamaydi, faqat «esda qoldimi» degan savolga javob beradi.
    if data.get("jrn_takror"):
        await state.clear()
        mustahkam = await adaptiv.takrorni_yakunla(
            session, user, topic_id, foiz=float(score))
        nomi = _h(topic.name_uz_lat) if topic else "Mavzu"
        if mustahkam:
            matn = (f"✅ <b>{nomi}</b> — esda ekan!\n\n"
                    f"To'g'ri: <b>{correct}/{hisobda}</b> · {score}%\n"
                    f"<i>Keyingi tekshiruv keyinroq bo'ladi — har safar "
                    f"oraliq uzayadi.</i>")
        else:
            matn = (f"🔁 <b>{nomi}</b> — biroz unutilibdi.\n\n"
                    f"To'g'ri: <b>{correct}/{hisobda}</b> · {score}%\n"
                    f"Mavzu qaytadan ochildi: nazariyani ko'rib, mashq "
                    f"qilamiz. Bu normal — takrorning maqsadi aynan shu.")
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="📚 Davom etish" if mustahkam else "📖 Mavzuni ochish",
                callback_data=("jrn:topics" if mustahkam
                               else f"jrn:topic:{topic_id}"))],
        ])
        try:
            await message.edit_text(matn, reply_markup=kb)
        except Exception:
            await message.answer(matn, reply_markup=kb)
        return

    # Qism-mavzu rejimi: mavzu yakunlanmaydi, keyingi qismga o'tiladi
    if qism_id:
        from bot.services import ui

        score = int(correct * 100 / hisobda) if hisobda else 0
        yigilgan_xp = data.get("jrn_xp", 0)
        await state.clear()

        # 80% dan yuqori — qism o'zlashtirildi, KEYINGI qismga o'tamiz.
        # Pastroq bo'lsa shu qismning o'zi qayta beriladi: bilmagan
        # joyni tashlab ketish keyingi qismni ham buzadi.
        otdi = score >= settings.TOPIC_PASS_THRESHOLD
        qism = (await session.execute(
            select(Subtopic).where(Subtopic.id == qism_id))).scalar_one_or_none()
        nomi = _h(qism.name[:60]) if qism else "Qism"

        keyingi_qism = (await _keyingi_qism(session, user, topic_id, qism_id)
                        if otdi else None)
        video_bor = (not otdi
                     and await _qism_darsi(session, qism_id) is not None)

        # Mavzu bo'yicha necha qism o'zlashtirilgani — o'quvchi
        # qayerda turganini ko'rsin. Bitta qism yakuni yo'lning
        # qayeridaligini bildirmaydi.
        tahlil_q = await adaptiv.mavzu_tahlili(session, user.id, topic_id)
        jami_q = len(tahlil_q.qismlar) or 1
        ozlash_q = sum(1 for q in tahlil_q.qismlar if q.ozlashtirilganmi)

        qatorlar = [
            f"{'🎉' if otdi else '📌'} <b>Qism tugadi — {nomi}</b>",
            "",
            f"To'g'ri: <b>{correct}/{hisobda}</b> · <b>{score}%</b>"
            f" — {_grade(score)}",
        ]
        pastki = []
        if yigilgan_xp:
            pastki.append(f"💎 +{yigilgan_xp} Zehan Coin")
        if user.streak_days:
            pastki.append(ui.streak_flames(user.streak_days))
        if pastki:
            qatorlar.append(" · ".join(pastki))
        qatorlar.append(
            f"📚 Mavzu: {ui.progress_bar(ozlash_q, jami_q)}  "
            f"{ozlash_q}/{jami_q} qism")

        if otdi and keyingi_qism is not None:
            qatorlar += ["", f"➡️ Keyingi: <b>{_h(keyingi_qism.name[:40])}</b>"]
        elif not otdi:
            qatorlar += [
                "",
                f"Hali {settings.TOPIC_PASS_THRESHOLD}% ga yetmadi. "
                f"Bu normal — shu turdagi misollarni yana birga "
                f"ko'ramiz. 💪"]

        # QISMLAR TUGADI — MAVZU HOLATI SAQLANADI (06.09.2026 talabi:
        # «80 foizdan yuqori ishlasa bu mavzu o'zlashtirilgan deb
        # saqlansin, past bo'lsa o'zlashtirilmagan bo'lsin»).
        #
        # `mavzuni_yakunla` ilgari FAQAT mavzu darajasidagi to'plamdan
        # keyin chaqirilardi. Qism-qism ishlab chiqqan o'quvchining
        # mavzusi esa hech qachon «o'zlashtirilgan» bo'lmasdi: ekranda
        # 100% turardi, mavzular ro'yxatida esa belgi qo'yilmasdi.
        keyingi_mavzu = None
        if keyingi_qism is None:
            await adaptiv.mavzuni_yakunla(session, user, topic_id)
            if otdi:
                keyingi_mavzu = await _keyingi_dars(session, user, topic_id)

        await message.answer(
            "\n".join(qatorlar),
            reply_markup=journey_qism_result_kb(
                topic_id, qism_id, keyingi_qism, otdi, video_bor,
                keyingi_mavzu))
        return

    tahlil = await adaptiv.mavzuni_yakunla(session, user, topic_id)
    zaif = tahlil.zaif_qismlar
    passed = tahlil.ozlashtirilganmi and not zaif

    prog = await _get_or_create_progress(session, user.id, topic_id)
    # `_keyingi_dars` darslik tartibini birinchi qo'yadi. Ilgari bu
    # yerda to'g'ridan-to'g'ri `adaptiv.keyingi_mavzu` turardi va u
    # o'zlashtirilmagan ESKI mavzuni taklif qilib, darslikni o'qiyotgan
    # o'quvchini orqaga tashlardi.
    keyingi = await _keyingi_dars(session, user, topic_id) if passed else None
    next_topic_id = keyingi.id if keyingi else 0

    # Mentor eskalatsiyasi — KANONIK QOIDA (22.09.2026, 13-band):
    #
    #     bir mavzudan 3 ta HAQIQIY YAKUNLANGAN urinish va
    #     har biri <80% → mutaxassis chaqiriladi.
    #
    # Ilgari shart `score < 50` edi va bu eng katta guruhni —
    # 50-79% oralig'ida qotib qolgan o'quvchini — ko'rinmas qilardi.
    # U mavzuni o'zlashtira olmaydi (80% darvozasidan o'tmaydi),
    # lekin «yiqilgan» ham hisoblanmaydi: mutaxassis uning borligini
    # bilmaydi. Endi chegara o'zlashtirish chegarasining O'ZI —
    # darvoza qanday bo'lsa, eskalatsiya ham shunday.
    #
    # `hisobda >= 5` — URINISHNING HAQIQIYLIGI sharti: yarim tashlab
    # ketilgan yoki ikki savolli to'plam «yiqilish» sifatida
    # sanalmaydi (13-band: «duplicate/yarim testlar hisoblanmasin»).
    haqiqiy_yiqilish = score < OZLASHTIRISH_CHEGARASI and hisobda >= 5
    if (not passed and haqiqiy_yiqilish
            and (prog.consecutive_fails or 0) >= settings.MENTOR_FAIL_THRESHOLD):
        await _notify_mentors(message.bot, session, user, topic,
                              prog.consecutive_fails, score)

    satrlar = [
        f"🏁 <b>{_h(topic.name_uz_lat) if topic else 'Mavzu'}</b>",
        "",
        f"To'g'ri: <b>{correct}/{hisobda}</b> · <b>{score}%</b> — {_grade(score)}",
    ]
    if yechimli:
        satrlar.append(f"<i>{yechimli} ta savolda yechim ko'rildi — ular "
                       "hisobga kirmadi.</i>")

    if passed:
        satrlar += ["", "🎉 <b>Mavzuni o'zlashtirdingiz.</b>"]
        if keyingi:
            satrlar.append(f"➡️ Keyingi: <b>{_h(keyingi.name_uz_lat)}</b>")
        else:
            satrlar.append("🏆 Bu fandagi mavzular tugadi!")
    else:
        # Foiz — qism-mavzu bo'yicha BARCHA urinishlardagi aniqlik, shu
        # to'plamniki emas. Yonma-yon turgan «7/9 · 77%» bilan
        # adashtirilmasin deb sarlavhada aytiladi (10.10.2026).
        satrlar += ["", "📌 <b>Shu joylar qoldi</b> <i>(umumiy aniqlik):</i>"]
        for q in zaif[:5]:
            satrlar.append(f"   • {_h(q.nom)} — {q.foiz:g}%")
        if len(zaif) > 5:
            satrlar.append(f"   • <i>… yana {len(zaif) - 5} ta</i>")
        satrlar.append("")
        # Samimiy ohang: past natija — «yiqilding» emas, «shu joyni
        # birga ko'ramiz» degani.
        if score < 50:
            satrlar.append("Hechqisi yo'q — bu mavzu hammaga birdan "
                           "tushunarli bo'lmaydi. Qaytadan ko'ramiz: "
                           "avval nazariya, keyin mashq. 💪")
        else:
            satrlar.append("Yaxshi ketyapsiz — ozgina qoldi. Shu "
                           "joylarni mustahkamlaymiz. 💪")

    await state.clear()

    if passed:
        kb = journey_result_kb(topic_id, True, next_topic_id)
    else:
        # 80% ga yetmadi — asosiysi mavzuni QAYTA to'liq ishlash.
        # Qisqa mashq esa qo'shimcha yo'l bo'lib qoladi.
        qatorlar = [
            [InlineKeyboardButton(
                text="🔁 Mavzuni to'liq qayta ishlash",
                callback_data=f"jrn:start:{topic_id}")],
            [InlineKeyboardButton(
                text="🎯 Faqat zaif joylardan",
                callback_data=f"jrn:qoshimcha:{topic_id}")],
        ]
        # CHEGARAGA YETGANDA — bir qadam ORQAGA taklif qilamiz.
        #
        # Chegara `==` bilan tekshiriladi, `>=` bilan emas: taklif
        # aynan bir marta (chegaraga yetgan payt) chiqadi. Aks holda
        # har keyingi urinishda ham qaytarib turadi va o'quvchi
        # oldinga umuman siljimaydi.
        if (haqiqiy_yiqilish
                and (prog.consecutive_fails or 0) == settings.MENTOR_FAIL_THRESHOLD):
            asos = await adaptiv.asos_mavzu(session, user, topic_id)
            if asos is not None:
                satrlar += [
                    "",
                    f"💡 Bu mavzu bir necha marta qiynadi. Ko'pincha sabab "
                    f"oldingi mavzuda bo'ladi — avval "
                    f"<b>{_h(asos.name_uz_lat)}</b> ni mustahkamlasak, "
                    f"bu yeri osonlashadi.",
                ]
                qatorlar.insert(0, [InlineKeyboardButton(
                    text=f"⬅️ Avval: {asos.name_uz_lat[:28]}",
                    callback_data=f"jrn:topic:{asos.id}")])
        # Video tugmasi faqat video HAQIQATAN bo'lsa. Ilgari u doim
        # chiqardi va bosilganda «Bu mavzuda video yo'q» degan oyna
        # bilan tugardi — o'quvchi shu yerda to'xtardi.
        if await _get_main_lesson(session, topic_id) is not None:
            qatorlar.append([InlineKeyboardButton(
                text="🎬 Video darsni qayta ko'rish",
                callback_data=f"jrn:video:{topic_id}")])
        else:
            qatorlar.append([InlineKeyboardButton(
                text="📖 Nazariyani ochish",
                callback_data=f"jrn:nazariya:{topic_id}")])
        # OLDINGA YO'L HAR DOIM OCHIQ.
        #
        # Ilgari «keyingi mavzu» faqat mavzu o'zlashtirilganda
        # chiqardi. Savoli kam mavzuda esa 80% ga yetib bo'lmasligi
        # mumkin (bitta savolli qismda eski xato javoblar o'rtachani
        # abadiy pastda ushlab turadi) — o'quvchi natija ekranida
        # qamalib qolardi: hamma tugma uni O'SHA mavzuga qaytarardi
        # (foydalanuvchi xabari, 06.09.2026).
        #
        # Tugma «o'zlashtirdingiz» degani emas: mavzu ochiq qoladi va
        # takrorga qaytadi. U shunchaki oldinga chiqish yo'li.
        # DARSLIKDA TARTIB — BILIMDAN OLDIN. `keyingi_mavzu` o'zlashtirilmagan
        # ESKI mavzuni oldinga qo'yadi; darslikda esa o'quvchi keyingi
        # darsni kutadi, orqaga qaytarilishini emas.
        mavzu_obj = await _topic_by_id(session, topic_id)
        oldinga = None
        if mavzu_obj is not None:
            oldinga = await _keyingi_darslik_mavzusi(session, mavzu_obj)
        if oldinga is None:
            oldinga = await adaptiv.keyingi_mavzu(session, user, chetla=topic_id)
        if oldinga is not None and oldinga.id != topic_id:
            qatorlar.append([InlineKeyboardButton(
                text=f"➡️ Keyingi mavzu: {oldinga.name_uz_lat[:26]}",
                callback_data=f"jrn:topic:{oldinga.id}")])
        qatorlar.append([InlineKeyboardButton(
            text="⬅️ Mavzuga qaytish",
            callback_data=f"jrn:topic:{topic_id}")])
        kb = InlineKeyboardMarkup(inline_keyboard=qatorlar)

    matn = "\n".join(satrlar)
    try:
        await message.edit_text(matn, reply_markup=kb)
    except Exception:
        await message.answer(matn, reply_markup=kb)


@router.callback_query(F.data.startswith("jrn:qoshimcha:"))
async def cb_qoshimcha(callback: CallbackQuery, state: FSMContext,
                       session, user: User):
    """Faqat zaif qism-mavzulardan qisqa to'plam.

    Bilgan joyni qayta ishlash vaqtni yeydi va ruhni tushiradi — shuning
    uchun bu to'plamga o'zlashtirilgan qismlardan bitta ham savol
    tushmaydi.
    """
    from bot.services import adaptiv

    topic_id = int(callback.data.split(":")[2])
    toplam = await adaptiv.qoshimcha_toplam(session, user, topic_id)
    if not toplam:
        # Savol qolmadi — bu ham javob. Quruq oyna o'rniga nima
        # qilishni aytamiz.
        await bildirgi.bildir(callback)
        await callback.message.answer(
            "Bu mavzuda ishlanmagan savol qolmadi 👏\n"
            "Nazariyani takrorlang yoki keyingi mavzuga o'ting.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📖 Nazariya",
                                      callback_data=f"jrn:nazariya:{topic_id}")],
                [InlineKeyboardButton(text="⬅️ Mavzuga qaytish",
                                      callback_data=f"jrn:topic:{topic_id}")]]))
        return

    await state.set_state(JourneyFlow.in_test)
    await state.update_data(
        jrn_topic_id=topic_id,
        jrn_test_ids=[t.id for t in toplam],
        jrn_index=0,
        jrn_tushuntirilgan=[],
        jrn_correct=0,
        jrn_hisobda=0,
        jrn_yechim_korilgan=[],
        jrn_javob_berilgan=[],
    )
    try:
        await callback.message.delete()
    except Exception:
        pass
    await bildirgi.bildir(callback)
    await _send_question(callback.message, state, session, user)


@router.callback_query(F.data.startswith("jrn:takror:"))
async def cb_takror(callback: CallbackQuery, state: FSMContext,
                    session, user: User):
    """Takror sessiyasi: o'zlashtirilgan mavzudan qisqa tekshiruv."""
    from bot.services import adaptiv

    topic_id = int(callback.data.split(":")[2])
    if await _boshqa_fan_tugmasi(callback, session, user, topic_id):
        return
    toplam = await adaptiv.takror_toplami(session, user, topic_id)
    if not toplam:
        # Mavzuda savol qolmagan bo'lsa takrorni o'tkazib yuboramiz —
        # aks holda o'quvchi shu ekranda qamalib qoladi.
        await adaptiv.takrorni_yakunla(session, user, topic_id, foiz=100.0)
        await bildirgi.bildir(callback, "Bu mavzuda takror uchun savol yo'q",
                              ogoh=True)
        await render_topics(callback.message, session, user)
        return

    await state.set_state(JourneyFlow.in_test)
    await state.update_data(
        jrn_topic_id=topic_id,
        jrn_qism_id=None,
        jrn_test_ids=[t.id for t in toplam],
        jrn_index=0,
        jrn_tushuntirilgan=[],
        jrn_correct=0,
        jrn_hisobda=0,
        jrn_yechim_korilgan=[],
        jrn_javob_berilgan=[],
        # Bu belgi `_finish` ga takror sessiyasi ekanini aytadi:
        # natija mavzu bahosiga emas, takror bosqichiga yoziladi.
        jrn_takror=True,
    )
    try:
        await callback.message.delete()
    except Exception:
        pass
    await bildirgi.bildir(callback)
    await _send_question(callback.message, state, session, user)


async def takrorlarni_sur(session, user: User) -> None:
    """Muddati kelgan takrorlarni ertaga suradi — FAQAT joriy fan
    mavzularida (29.09.2026). Ilgari boshqa fanning takrorlari ham
    jimgina surilib ketardi."""
    from datetime import timedelta as _td

    from sqlalchemy import update as _update

    fan_id = getattr(user, "current_subject_id", 1) or 1
    await session.execute(
        _update(UserTopicProgress)
        .where(UserTopicProgress.user_id == user.id,
               UserTopicProgress.takror_sanasi.isnot(None),
               UserTopicProgress.takror_sanasi <= datetime.utcnow(),
               UserTopicProgress.topic_id.in_(
                   select(Topic.id).where(Topic.subject_id == fan_id)))
        .values(takror_sanasi=datetime.utcnow() + _td(days=1)))


@router.callback_query(F.data == "jrn:takror_keyin")
async def cb_takror_keyin(callback: CallbackQuery, state: FSMContext,
                          session, user: User):
    """«Keyinroq» — takror bugun so'ralmasin, ertaga yana chiqadi.

    Sana bir kunga suriladi. O'chirib yuborilmaydi: takrorning butun
    ma'nosi qaytib kelishida.
    """
    await takrorlarni_sur(session, user)
    await session.commit()
    await bildirgi.bildir(callback, "Yaxshi, ertaga eslataman")
    await render_topics(callback.message, session, user)


async def _notify_mentors(bot, session, user: User, topic, fails: int, score: int):
    alert = MentorAlert(
        user_id=user.id, topic_id=(topic.id if topic else 0),
        fails_count=fails, last_score_percent=score, status="open",
    )
    session.add(alert)
    await session.commit()

    uname = f"@{user.tg_username}" if user.tg_username else "(username yo'q)"
    topic_name = topic.name_uz_lat if topic else "?"
    text = (
        f"🆘 <b>MENTOR CHAQIRIG'I</b>\n\n"
        f"O'quvchi: <b>{_h(user.first_name or 'Foydalanuvchi')}</b> {_h(uname)}\n"
        f"ID: <code>{user.tg_user_id}</code>\n"
        f"Mavzu: <b>{_h(topic_name)}</b>\n"
        f"Ketma-ket yiqilish: <b>{fails}</b> marta (oxirgi ball: {score}%)\n\n"
        f"📞 O'quvchi bilan bog'laning — qo'shimcha yordam kerak."
    )
    for admin_id in settings.admin_ids_list:
        try:
            await bot.send_message(admin_id, text)
        except Exception:
            import logging
            logging.warning(f"Mentor alert admin {admin_id} ga yuborilmadi")


# ---------------------------------------------------------------------------
# Sessiya yo'qolganda
# ---------------------------------------------------------------------------
# Test handlerlari `JourneyFlow.in_test` holatiga bog'langan, holat esa
# `MemoryStorage` da — bot qayta ishga tushsa (yangilanish, xato, server
# restarti) u butunlay yo'qoladi. Shunda «Keyingi savol» tugmasi hech
# qaysi handlerga tushmaydi va Telegram tugma ustida aylanma ko'rsatib
# turaveradi. Foydalanuvchi «bot qotdi» deb ketadi.
#
# Bu handlerlar holat filtrisiz — oxirgi chora sifatida ishlaydi va
# sessiya joyida bo'lsa `SkipHandler` bilan asosiy handlerga yo'l beradi.

@router.callback_query(F.data.in_({"jrn:next", "jrn:finish"}))
async def cb_sessiyasiz_navigatsiya(callback: CallbackQuery, state: FSMContext):
    if await state.get_state() == JourneyFlow.in_test.state:
        raise SkipHandler

    await bildirgi.bildir(callback, "Sessiya tugagan")
    await callback.message.answer(
        "⏳ <b>Test sessiyasi tugagan.</b>\n\n"
        "Bot yangilangan bo'lishi mumkin — javoblaringiz saqlandi, "
        "lekin shu to'plam yopildi.\n\nDavom etamizmi?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="▶️ Davom etish",
                                  callback_data="jrn:topics")],
            [InlineKeyboardButton(text="🏠 Bosh menyu",
                                  callback_data="menu:home")],
        ]))


@router.callback_query(F.data.startswith("jans:"))
async def cb_sessiyasiz_javob(callback: CallbackQuery, state: FSMContext):
    if await state.get_state() == JourneyFlow.in_test.state:
        raise SkipHandler

    await bildirgi.bildir(
        callback, "Bu savol eski sessiyadan — javob saqlanmadi",
        ogoh=True)
    await callback.message.answer(
        "Yangi to'plamni boshlaymizmi?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="▶️ Davom etish",
                                  callback_data="jrn:topics")],
        ]))

