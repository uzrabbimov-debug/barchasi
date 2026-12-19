"""Avtomatik xabarlar: kunlik eslatma + haftalik hisobot.

Fon vazifa sifatida ishlaydi (main.py da ishga tushadi).
  • Kunlik eslatma  — 18:00 (Toshkent) faol bo'lmaganlarga, streak yo'qolmasin
  • Haftalik hisobot — yakshanba 19:00, o'tgan hafta natijasi + qiymat isboti
  • Oqsayotganlar   — har kuni 08:00, har fan admini o'z fani bo'yicha
Bloklagan foydalanuvchilar jimgina o'tkazib yuboriladi.
"""
import asyncio
import logging
from datetime import datetime, timedelta

from sqlalchemy import select, func
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from bot.database import SessionLocal, User, TestAttempt, UserTopicProgress

log = logging.getLogger(__name__)

TZ_OFFSET = 5           # Toshkent = UTC+5
DAILY_HOUR = 20         # mahalliy vaqt (12.12.2026: 18 → 20, botning eng faol soati)
WEEKLY_HOUR = 19        # yakshanba

# Mutaxassis hisoboti: har uch kunda, ertalab. Kunlik yuborilsa
# e'tibordan qoladi, haftalik esa kech — uch kun ish rejasini
# tuzishga yetadigan oraliq.
DIGEST_KUN = 3
DIGEST_SOAT = 9
DIGEST_KALIT = "digest_oxirgi"      # app_settings: oxirgi yuborilgan sana

# Oqsayotganlar ro'yxati: HAR KUNI ertalab, FAN kesimida. Uch kunlik
# digestdan bir soat oldin — ikkalasi bir vaqtda tushib, bir-birini
# bosib ketmasin.
OQSAY_SOAT = 8
OQSAY_KUN = 30                      # necha kunlik natija hisobga olinadi
SEND_DELAY = 0.05       # Telegram limitiga urilmaslik uchun


def _local_now() -> datetime:
    return datetime.utcnow() + timedelta(hours=TZ_OFFSET)


def _kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _safe_send(bot, tg_id: int, text: str, kb=None) -> bool:
    try:
        await bot.send_message(tg_id, text, reply_markup=kb)
        return True
    except Exception:
        return False   # bloklagan / chat yopiq — jim o'tkazamiz


# ─────────────────────────── FAN NOMI ───────────────────────────
#
# 29.09.2026: eslatma matnida «matematikaga» qotib turardi — tarix yoki
# fizika o'quvchisi ham «matematikaga 5 daqiqa» degan xabar olardi.
# `matnlar` da fan nomining jo'nalish shakli yo'q, shuning uchun oddiy
# xarita: noma'lum fan uchun neytral «darsga».
FAN_GA = {
    "math": "matematikaga",
    "math_sert": "matematikaga",
    "physics": "fizikaga",
    "history": "tarixga",
}


def fan_ga(fan) -> str:
    """Fan (Subject / kod / None) → jo'nalish kelishigidagi nom."""
    kod = fan if isinstance(fan, str) else getattr(fan, "code", "") or ""
    return FAN_GA.get(kod, "darsga")


async def _fanlar(session) -> dict:
    from bot.database import Subject

    return {int(f.id): f for f in (await session.execute(
        select(Subject))).scalars().all()}


def _joriy_fan_id(u: User) -> int:
    return getattr(u, "current_subject_id", None) or 1


def kunlik_eslatma_matni(u: User, fan=None) -> str:
    """Kunlik eslatma matni — o'quvchining joriy fani bilan (29.09.2026)."""
    if u.streak_days and u.streak_days > 0:
        return (
            f"🔥 <b>{u.streak_days} kunlik seriyangiz</b> bugun uzilishi mumkin!\n\n"
            "Atigi bitta test — seriya saqlanadi. 💪"
        )
    return (
        f"👋 Bugun {fan_ga(fan)} <b>5 daqiqa</b> ajratamizmi?\n\n"
        "Kichik qadam — katta natija. Bitta testdan boshlaymiz."
    )


def birinchi_test_matni(u: User, fan=None) -> str:
    """Hali bitta ham test ishlamagan odamga (11.10.2026)."""
    from html import escape
    ism = escape(u.first_name or "do'stim")
    return (
        f"👋 {ism}, birinchi testingiz hali ishlanmagan.\n\n"
        + (f"<b>{escape(fan.name_uz_lat)}</b> bo'yicha <b>bitta savol</b>"
           if getattr(fan, "name_uz_lat", None) else "<b>Bitta savol</b>")
        + " — 1 daqiqa ham ketmaydi. "
        "Javob darhol tekshiriladi va izoh beriladi. Boshlaymizmi? 👇"
    )


# ───────────────────── BIRINCHI TEST TURTKISI ─────────────────────
#
# Ro'yxatdan o'tgan, lekin 2 soat ichida birinchi testni ishlamagan
# yangi odamga BIR MARTA eslatma. Faqat oxirgi 3 kun ichida kelganlar:
# eski «jim» foydalanuvchilarga ommaviy xabar ketmasin. Kim yuborilgani
# `first_test_nudges` jadvalida — qayta ishga tushganda takrorlanmaydi.

TURTKI_KECH = timedelta(hours=2)
TURTKI_OYNA = timedelta(days=3)


async def send_first_test_nudges(bot) -> int:
    from sqlalchemy import text as _sql

    now = _local_now()
    if not (9 <= now.hour < 21):
        return 0
    sent = 0
    async with SessionLocal() as session:
        await session.execute(_sql(
            "CREATE TABLE IF NOT EXISTS first_test_nudges ("
            "user_id INTEGER PRIMARY KEY, sent_at TEXT)"))
        await session.commit()
        yuborilgan = set((await session.execute(_sql(
            "SELECT user_id FROM first_test_nudges"))).scalars().all())
        ishlaganlar = set((await session.execute(
            select(TestAttempt.user_id).distinct())).scalars().all())
        hozir = datetime.utcnow()
        yangilar = (await session.execute(select(User).where(
            User.onboarded == True,                       # noqa: E712
            User.created_at >= hozir - TURTKI_OYNA,
            User.created_at <= hozir - TURTKI_KECH,
        ))).scalars().all()
        fanlar = await _fanlar(session)
        for u in yangilar[:200]:
            if (u.id in yuborilgan or u.id in ishlaganlar
                    or u.role in ("admin", "video", "mutaxassis")
                    or getattr(u, "reminder_opt_out", False)):
                continue
            ok = await _safe_send(bot, u.tg_user_id,
                                  birinchi_test_matni(u, fanlar.get(_joriy_fan_id(u))),
                                  _kb([[InlineKeyboardButton(text="⚡ Birinchi testni boshlash",
                                                             callback_data="menu:test")]]))
            await session.execute(_sql(
                "INSERT OR IGNORE INTO first_test_nudges(user_id, sent_at) VALUES (:u, :t)"),
                {"u": u.id, "t": hozir.isoformat()})
            await session.commit()
            sent += 1 if ok else 0
            await asyncio.sleep(SEND_DELAY)
    if sent:
        log.info("Birinchi test turtkisi yuborildi: %s", sent)
    return sent


# ─────────────────────────── KUNLIK ESLATMA ───────────────────────────

async def send_daily_reminders(bot) -> int:
    """Bugun test ishlamaganlarga eslatma. Streak bo'lsa — yo'qolish ogohlantirishi."""
    sent = 0
    async with SessionLocal() as session:
        day_start = datetime.utcnow() - timedelta(hours=TZ_OFFSET)
        day_start = day_start.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(hours=TZ_OFFSET)

        active_ids = set((await session.execute(
            select(TestAttempt.user_id).where(TestAttempt.attempted_at >= day_start).distinct()
        )).scalars().all())

        # Oxirgi 14 kunda faol bo'lgan, lekin bugun ishlamaganlar
        recent = (await session.execute(
            select(User).where(User.onboarded == True,
                               User.last_active_at >= datetime.utcnow() - timedelta(days=14))
        )).scalars().all()

        # Premium eslatma zanjiridagilar bugun 3 ta xabar olgan — to'rtinchisi ortiqcha.
        from bot.services.umumiy.premium_eslatma import bugun_zanjirdagilar
        zanjirda = await bugun_zanjirdagilar(session)
        fanlar = await _fanlar(session)

        # 11.10.2026: hech qachon test ishlamaganlarga boshqa matn —
        # «seriya» yoki «5 daqiqa» emas, aniq birinchi qadam.
        ishlaganlar = set((await session.execute(
            select(TestAttempt.user_id).distinct())).scalars().all())

        for u in recent:
            if u.id in active_ids or u.id in zanjirda or u.role in ("admin", "video", "mutaxassis"):
                continue
            if u.id not in ishlaganlar:
                text = birinchi_test_matni(u, fanlar.get(_joriy_fan_id(u)))
                kb = _kb([[InlineKeyboardButton(text="⚡ Birinchi testni boshlash",
                                                callback_data="menu:test")]])
            else:
                text = kunlik_eslatma_matni(u, fanlar.get(_joriy_fan_id(u)))
                # Tugma to'g'ridan-to'g'ri savolga olib boradi: ilgari
                # «Boshlash» mavzular ro'yxatini ochardi va o'quvchi yana
                # tanlash oldida qolardi.
                kb = _kb([
                    [InlineKeyboardButton(text="⚡ Tezkor test — 1 daqiqa", callback_data="menu:test")],
                    [InlineKeyboardButton(text="📚 Mavzular", callback_data="jrn:topics")],
                ])
            ok = await _safe_send(bot, u.tg_user_id, text, kb)
            sent += 1 if ok else 0
            await asyncio.sleep(SEND_DELAY)
    log.info("Kunlik eslatma yuborildi: %s", sent)
    return sent


# ─────────────────────────── HAFTALIK HISOBOT ───────────────────────────

async def haftalik_fan_statistikasi(session, since) -> dict:
    """{(user_id, subject_id): (testlar, to'g'ri)} — fan kesimida (29.09.2026).

    Ilgari barcha fanlar bitta songa qo'shilardi.
    """
    from sqlalchemy import Integer

    from bot.database import Topic

    rows = (await session.execute(
        select(TestAttempt.user_id, Topic.subject_id,
               func.count(TestAttempt.id),
               func.sum(func.cast(TestAttempt.is_correct, Integer)))
        .join(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.attempted_at >= since)
        .group_by(TestAttempt.user_id, Topic.subject_id)
    )).all()
    return {(uid, sid): (int(n or 0), int(ok or 0)) for uid, sid, n, ok in rows}


async def haftalik_hisobot_matni(session, u: User, stats: dict,
                                 fanlar: dict) -> "str | None":
    """Bitta o'quvchi uchun haftalik hisobot — FAQAT joriy fanidan.

    Joriy fanda bu hafta test bo'lmasa — None (xabar yuborilmaydi).
    """
    from bot.database import Topic

    fan_id = _joriy_fan_id(u)
    n, ok = stats.get((u.id, fan_id), (0, 0))
    if not n:
        return None
    acc = int(ok * 100 / n) if n else 0
    mastered = (await session.execute(
        select(func.count()).select_from(UserTopicProgress)
        .where(UserTopicProgress.user_id == u.id,
               UserTopicProgress.mastered == True,  # noqa: E712
               UserTopicProgress.topic_id.in_(
                   select(Topic.id).where(Topic.subject_id == fan_id)))
    )).scalar() or 0

    if acc >= 80:
        note = "Zo'r natija! Shu sur'atda davom eting. 🏆"
    elif acc >= 60:
        note = "Yaxshi ketyapsiz. Zaif mavzularni yopsangiz — sakrash bo'ladi. 💪"
    else:
        note = "Qiynalgan mavzular bor. Xato daftarini ishlang — tez tuzaladi. 📕"

    fan = fanlar.get(fan_id)
    fan_qatori = (f"📚 Fan: <b>{fan.name_uz_lat}</b>\n" if fan is not None else "")
    return (
        "📊 <b>Haftalik hisobot</b>\n"
        "━━━━━━━━━━━━━━\n"
        f"{fan_qatori}"
        f"🧪 Ishlangan test: <b>{n}</b> ta\n"
        f"🎯 Aniqlik: <b>{acc}%</b>\n"
        f"✅ O'zlashtirilgan mavzu: <b>{mastered}</b>\n"
        f"🔥 Streak: <b>{u.streak_days or 0}</b> kun\n\n"
        f"{note}"
    )


async def send_weekly_reports(bot) -> int:
    """O'tgan hafta natijasi — qiymatni ko'rsatadi, ushlab turadi."""
    from bot.config import settings

    if not settings.LEGACY_MIXED_ANALYTICS_ENABLED:
        # Barcha fanlar bitta aniqlikka qo'shilardi — fan kesimiga o'tguncha yuborilmaydi.
        log.info("Haftalik hisobot o'chiq: fanlar kesimida yangilanmoqda")
        return 0
    sent = 0
    since = datetime.utcnow() - timedelta(days=7)
    async with SessionLocal() as session:
        stats = await haftalik_fan_statistikasi(session, since)
        if not stats:
            return 0

        fanlar = await _fanlar(session)
        uids = list({uid for uid, _ in stats.keys()})
        users = (await session.execute(select(User).where(User.id.in_(uids)))).scalars().all()

        for u in users:
            if u.role in ("admin", "video", "mutaxassis"):
                continue
            text = await haftalik_hisobot_matni(session, u, stats, fanlar)
            if text is None:
                # Bu hafta joriy fanda ishlamagan — boshqa fan raqamlari
                # yuborilmaydi (29.09.2026).
                continue
            ok_sent = await _safe_send(bot, u.tg_user_id, text, _kb([
                [InlineKeyboardButton(text="📕 Xato daftari", callback_data="mist:open")],
                [InlineKeyboardButton(text="🚀 Davom etish", callback_data="jrn:topics")],
            ]))
            sent += 1 if ok_sent else 0
            await asyncio.sleep(SEND_DELAY)
    log.info("Haftalik hisobot yuborildi: %s", sent)
    return sent


# ─────────────────────────── FON VAZIFA ───────────────────────────

async def send_expert_digest(bot) -> int:
    """Admin va mutaxassislarga o'quvchilar natijasi kesimini yuboradi.

    Kimga: bazadagi `admin` va `expert` rollari + `.env` dagi ADMIN_IDS.
    Nima: shu davrda ishlagan premium o'quvchilar aniqligi bo'yicha
    (eng past yuqorida) va ko'pchilikni qiynayotgan usullar.
    """
    from bot.config import settings
    from bot.services import matritsa as mx

    async with SessionLocal() as session:
        matn = await mx.digest(session, kunlar=DIGEST_KUN)

        qabul = {int(t) for t in settings.admin_ids_list}
        rollar = (await session.execute(
            select(User.tg_user_id).where(
                User.role.in_(("admin", "video", "mutaxassis")))
        )).scalars().all()
        qabul |= {int(t) for t in rollar if t}

    yuborildi = 0
    for tg_id in qabul:
        if await _safe_send(bot, tg_id, matn):
            yuborildi += 1
        await asyncio.sleep(SEND_DELAY)

    log.info("Mutaxassis hisoboti yuborildi: %s ta", yuborildi)
    return yuborildi


async def _oqsay_qabul(session) -> tuple[dict[int, list[int]], list[int]]:
    """Kim qaysi fan bo'yicha ro'yxat oladi.

    Qaytaradi: {fan_id: [tg_id, …]} va fanga bog'lanmagan adminlar.

    Fanga biriktirilgan xodim (video admin, mutaxassis) FAQAT o'z fanini
    oladi: fizika mutaxassisiga tarix o'quvchilari kerak emas, ular
    ro'yxatni to'ldirib o'z fanidagi oqsayotgan o'quvchini yashiradi.
    Admin va bosh admin cheklovsiz — ular har fan uchun alohida xabar
    oladi, chunki bitta xabarda yetti fan aralashib ketadi.
    """
    from bot.config import settings
    from bot.services import rollar

    xodimlar = (await session.execute(
        select(User).where(User.role.in_(
            ("admin", "bosh_admin", "video", "expert", "mutaxassis"))))
    ).scalars().all()

    env_id = {int(t) for t in settings.admin_ids_list}
    fanli: dict[int, list[int]] = {}
    fansiz: list[int] = []
    korilgan: set[int] = set()

    for u in xodimlar:
        if not u.tg_user_id or int(u.tg_user_id) in korilgan:
            continue
        korilgan.add(int(u.tg_user_id))
        fan = rollar.fan_cheklovi(u)          # admin uchun None
        if fan:
            fanli.setdefault(int(fan), []).append(int(u.tg_user_id))
        else:
            fansiz.append(int(u.tg_user_id))

    # `.env` dagi bosh adminlar bazada rolsiz turishi mumkin.
    fansiz.extend(t for t in env_id if t not in korilgan)
    return fanli, fansiz


async def send_oqsayotganlar(bot) -> int:
    """Har fan admini uchun «kim oqsayapti» ro'yxati (kuniga bir marta).

    Fanga biriktirilgan xodim o'z fanini oladi; admin har fan bo'yicha
    alohida xabar oladi. Oqsayotgan topilmasa ham xabar ketadi —
    «hammasi joyida» degan tasdiq quvur ishlayotganini ko'rsatadi.
    Adminga esa yetti fanning ettitasi ham bo'sh bo'lsa, YETTI emas,
    bitta umumiy xabar boradi.
    """
    from bot.database import Subject
    from bot.services import matritsa as mx

    yuborildi = 0
    async with SessionLocal() as session:
        fanlar = {int(f.id): f.name_uz_lat for f in (await session.execute(
            select(Subject).order_by(Subject.id))).scalars().all()}
        fanli, fansiz = await _oqsay_qabul(session)

        # Ro'yxat fan bo'yicha BIR MARTA hisoblanadi: bitta fanni bir
        # necha xodim kuzatishi mumkin, so'rovni takrorlash ortiqcha.
        matnlar: dict[int, tuple[str, bool]] = {}
        for fan_id, nom in fanlar.items():
            qatorlar = await mx.oqsayotganlar(
                session, subject_id=fan_id, kunlar=OQSAY_KUN)
            sarlavha = "Kim oqsayapti · %s · %d kun" % (nom, OQSAY_KUN)
            matnlar[fan_id] = (mx.oqsayotganlar_matni(qatorlar, sarlavha),
                               bool(qatorlar))

    for fan_id, tg_lar in fanli.items():
        matn, _ = matnlar.get(fan_id, (None, False))
        if matn is None:
            continue                     # xodim o'chirilgan fanga biriktirilgan
        for tg_id in tg_lar:
            if await _safe_send(bot, tg_id, matn):
                yuborildi += 1
            await asyncio.sleep(SEND_DELAY)

    bor = [f for f, (_, toldi) in matnlar.items() if toldi]
    for tg_id in fansiz:
        if bor:
            for fan_id in bor:
                if await _safe_send(bot, tg_id, matnlar[fan_id][0]):
                    yuborildi += 1
                await asyncio.sleep(SEND_DELAY)
        else:
            if await _safe_send(bot, tg_id,
                                "📉 <b>Kim oqsayapti · hamma fan · %d kun</b>\n\n"
                                "Chegaradan past natija yo'q." % OQSAY_KUN):
                yuborildi += 1
            await asyncio.sleep(SEND_DELAY)

    log.info("Oqsayotganlar ro'yxati yuborildi: %s ta xabar", yuborildi)
    return yuborildi


async def _kerakmi(nom: str, sana) -> bool:
    """Shu tur xabar bugun yuborilganmi (bazadagi belgi bo'yicha)."""
    from bot.database import get_setting

    async with SessionLocal() as session:
        oxirgi = await get_setting(session, f"xabar_{nom}")
    return oxirgi != sana.isoformat()


async def _belgila_kalit(kalit: str, sana) -> None:
    from bot.database import set_setting

    async with SessionLocal() as session:
        await set_setting(session, kalit, sana.isoformat())
        await session.commit()


async def _belgila(nom: str, sana) -> None:
    from bot.database import set_setting

    async with SessionLocal() as session:
        await set_setting(session, f"xabar_{nom}", sana.isoformat())
        await session.commit()


async def _digest_kerakmi(bot, now) -> None:
    """Oxirgi mutaxassis hisobotidan `DIGEST_KUN` o'tgan bo'lsa — yuboradi.

    Bu funksiya avvalgi tahrirda tasodifan yo'qolib qolgan edi va
    `scheduler_loop` uni har soat 9:00 da chaqirib NameError bilan
    yiqilardi — ya'ni hisobot umuman ketmasdi.
    """
    from bot.database import get_setting

    async with SessionLocal() as session:
        oxirgi = await get_setting(session, DIGEST_KALIT)
    if oxirgi:
        try:
            # Kunlik emas, HAR UCH KUNDA: shuning uchun sana solishtiriladi
            if (now.date() - datetime.fromisoformat(oxirgi).date()).days < DIGEST_KUN:
                return
        except ValueError:
            pass                      # buzuq qiymat — yangidan yuboramiz

    await send_expert_digest(bot)
    await _belgila_kalit(DIGEST_KALIT, now.date())


async def scheduler_loop(bot):
    """Har 10 daqiqada tekshiradi; kerakli soatda bir marta yuboradi."""
    last_daily = None
    last_weekly = None
    log.info("Notifier ishga tushdi (kunlik %s:00, haftalik yakshanba %s:00, "
             "oqsayotganlar %s:00, mutaxassis hisoboti har %s kunda %s:00)",
             DAILY_HOUR, WEEKLY_HOUR, OQSAY_SOAT, DIGEST_KUN, DIGEST_SOAT)
    while True:
        try:
            now = _local_now()
            today = now.date()
            # Belgilar BAZAGA yoziladi. Ilgari ular faqat xotirada edi:
            # bot 18:10 da qayta ishga tushsa, kunlik eslatma butun
            # bazaga IKKINCHI marta ketardi.
            if now.hour == DAILY_HOUR and await _kerakmi("kunlik", today):
                last_daily = today
                await send_daily_reminders(bot)
                await _belgila("kunlik", today)
            if (now.weekday() == 6 and now.hour == WEEKLY_HOUR
                    and await _kerakmi("haftalik", today)):
                last_weekly = today
                await send_weekly_reports(bot)
                await _belgila("haftalik", today)

            # Oqsayotganlar — har kuni ertalab, fan kesimida.
            if now.hour == OQSAY_SOAT and await _kerakmi("oqsayotganlar", today):
                await send_oqsayotganlar(bot)
                await _belgila("oqsayotganlar", today)

            # Premium o'quvchi bugun ishlamasa — 13:00 dan har soatda eslatma.
            # Alohida try: uning xatosi qolgan xabarlarni to'xtatmasin.
            try:
                from bot.services.umumiy import premium_eslatma
                await premium_eslatma.tekshir(bot)
            except Exception:
                log.exception("Premium eslatma xatosi")

            # Yangi kelgan, lekin birinchi testni ishlamaganlar (11.10.2026).
            try:
                await send_first_test_nudges(bot)
            except Exception:
                log.exception("Birinchi test turtkisi xatosi")

            # Uch kunlik hisobot. Oxirgi yuborilgan sana BAZAGA yoziladi:
            # bot qayta ishga tushsa ham kuniga qayta yuborilmaydi.
            if now.hour == DIGEST_SOAT:
                await _digest_kerakmi(bot, now)
        except Exception as e:
            log.exception("Notifier xatosi: %s", e)
        await asyncio.sleep(600)


# ─────────────── 01.12.2026: ESLATMA MATNLARI ALMASHIB TURADI ───────────────
#
# Ilgari test yechmagan odam har kuni aynan bir xil «birinchi testingiz hali
# ishlanmagan» xabarini olardi — bir xil matn ko'zga tashlanmay qoladi va
# bloklash ko'payadi. Endi har kuni boshqa matn: (sana + odam id) bo'yicha,
# shuning uchun bir kunda ham hamma bir xil xabar olmaydi. Yuqoridagi asl
# funksiyalar shu yerda qayta aniqlanadi (chaqiruvchilar o'zgarmaydi).

def _navbat(u: User, n: int) -> int:
    return (datetime.utcnow().date().toordinal() + int(getattr(u, "id", 0) or 0)) % n


def birinchi_test_matni(u: User, fan=None) -> str:   # noqa: F811
    from html import escape
    ism = escape(u.first_name or "do'stim")
    nom = escape(getattr(fan, "name_uz_lat", "") or "").split(" (")[0]
    fan_b = f"<b>{nom}</b> bo'yicha " if nom else ""
    fan_dan = f"<b>{nom}</b>dan " if nom else ""
    variantlar = [
        f"👋 {ism}, birinchi testingiz hali ishlanmagan.\n\n"
        f"{fan_b}bitta savol — bir daqiqa ham ketmaydi. "
        "Javob darhol tekshiriladi va izoh beriladi. Boshlaymizmi? 👇",
        f"🎯 {ism}, darajangizni bilasizmi?\n\n"
        f"{fan_b}bitta savoldan boshlang — qaysi mavzudan tayyorlanish kerakligini bot o'zi ko'rsatadi.",
        "📘 Imtihonda yuqori ball olganlar ham bir paytlar birinchi savoldan boshlagan.\n\n"
        f"{ism}, bugun {fan_dan}bittasini yechib ko'ring 👇",
        f"⏱ Bir daqiqangiz bormi, {ism}?\n\n"
        "Shu vaqt ichida bitta savol yechib, javob izohini o'qib chiqasiz. "
        "Kichik boshlanish — katta natija.",
        f"🤝 {ism}, xato qilishdan qo'rqmang: har bir javobdan keyin izoh chiqadi.\n\n"
        "Birinchi savol sizni kutyapti 👇",
    ]
    return variantlar[_navbat(u, len(variantlar))]


def kunlik_eslatma_matni(u: User, fan=None) -> str:   # noqa: F811
    if u.streak_days and u.streak_days > 0:
        return (
            f"🔥 <b>{u.streak_days} kunlik seriyangiz</b> bugun uzilishi mumkin!\n\n"
            "Atigi bitta test — seriya saqlanadi. 💪"
        )
    variantlar = [
        f"👋 Bugun {fan_ga(fan)} <b>5 daqiqa</b> ajratamizmi?\n\n"
        "Kichik qadam — katta natija. Bitta testdan boshlaymiz.",
        "📈 Har kuni ozgina mashq imtihonda katta farq qiladi.\n\n"
        "Bugungi testingiz tayyor, bir daqiqa 👇",
        "🧠 Kecha o'rganganingizni bugun bitta savol bilan mustahkamlab qo'ying.",
        "🔁 Xato qilgan mavzularingizga qaytish vaqti keldi.\n\n"
        "Bitta test — va zaif joyingiz bittaga kamayadi.",
        "☕ Choy damlanguncha bitta savol yechib olsa bo'ladi 🙂",
    ]
    return variantlar[_navbat(u, len(variantlar))]
