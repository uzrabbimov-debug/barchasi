"""Test engine: savol tanlash, javob qabul qilish, progress yangilash."""
from datetime import datetime, date, timedelta
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import (
    User, Test, TestAttempt, Topic, UserTopicProgress, AiChat, Subject
)
from bot.services import ai as ai_service


# Bepul foydalanuvchining kunlik test chegarasi.
#
# Qiymat `bot/services/tarif.py` da — YAGONA MANBA. Bu yerda faqat
# eski nom saqlanadi: `DAILY_FREE_LIMIT` o'nlab joyda import qilingan
# va hammasini bir yo'la almashtirish keraksiz xavf tug'diradi.
# Yangi kod to'g'ridan-to'g'ri `tarif` modulini chaqirsin.
from bot.services.tarif import KUNLIK_BEPUL as DAILY_FREE_LIMIT  # noqa: E402


async def check_daily_limit(session: AsyncSession, user: User) -> bool:
    """Return True if user can do another test today."""
    if is_premium(user):
        return True

    today = datetime.utcnow().date()
    if user.daily_test_reset_at is None or user.daily_test_reset_at.date() < today:
        user.daily_test_count = 0
        user.daily_test_reset_at = datetime.utcnow()
        await session.commit()

    return user.daily_test_count < DAILY_FREE_LIMIT


def is_premium(user: User, subject_id: Optional[int] = None) -> bool:
    """Kurs mazmuni shu FANDA ochiqmi (video, nazariya, ustoz, tahlil).

    JAMOA HAR DOIM OCHIQ (05.09.2026). Ilgari shart
    `user.role == "admin"` edi — ya'ni video admin ham, mutaxassis
    ham o'zi tayyorlagan darsni o'quvchi ko'radigan holda ko'ra
    olmasdi. Bosh admin `.env` orqali belgilangan bo'lsa (bazada roli
    `free`) u ham tashqarida qolardi. Xodimga fan cheklovi
    qo'llanmaydi: u kim nimani TAHRIRLASHI haqida
    (`rollar.video_yuklay_oladi`), kim nimani KO'RISHI haqida emas.

    OBUNA FANGA BOG'LANGAN (05.09.2026 talabi). Ilgari bitta
    `premium_until` sanasi hamma fanni ochardi: tarixga yozilgan
    o'quvchi matematika va fizikaning butun video arxiviga ham kirardi.
    Endi obuna berilgan fan `premium_subject_id` da saqlanadi.

    `subject_id` berilmasa o'quvchining JORIY fani olinadi — chaqiruv
    joylarining deyarli hammasi o'sha fan doirasida ishlaydi (mavzu,
    test, nazariya). Mock kabi o'z fani bor joylarda uni aniq
    uzatish kerak, aks holda o'quvchi fanni almashtirib yopiq mockni
    ocha olardi.

    `premium_subject_id` bo'sh bo'lsa — obuna HAMMA fanga tegishli.
    Eski obunalar va to'liq tarif shunday saqlanadi.
    """
    from bot.services import rollar

    if rollar.jamoa_mi(user):
        return True
    if not (user.premium_until and user.premium_until > datetime.utcnow()):
        return False

    ochiq = getattr(user, "premium_subject_id", None)
    if not ochiq:
        return True

    qaysi = subject_id if subject_id is not None else getattr(
        user, "current_subject_id", None)
    if not qaysi:
        return True
    return int(ochiq) == int(qaysi)


async def _tasodifiy_bitta(session: AsyncSession, sorov):
    """Shartga mos tasodifiy bitta savol — jadvalni skanerlamasdan.

    `ORDER BY random()` SQLite'da butun natijani saralaydi: 18 773 ta
    nashr qilingan savolda bu **129 ms** (o'lchangan) va u to'g'ridan-
    to'g'ri event loop'ni bloklaydi. O'rniga avval nechta mos savol
    borligi sanaladi (indeks bo'yicha tez), so'ng tasodifiy `OFFSET`
    bilan bittasi olinadi.
    """
    import random

    soni = (await session.execute(
        select(func.count()).select_from(sorov.subquery()))).scalar() or 0
    if soni == 0:
        return None
    return (await session.execute(
        sorov.offset(random.randrange(soni)).limit(1))).scalar_one_or_none()


async def pick_test(
    session: AsyncSession, user: User, topic_id: Optional[int] = None
) -> Optional[Test]:
    """Foydalanuvchi uchun test tanlash. FAQAT joriy tanlangan fan'dan."""
    # Foydalanuvchi oldin ko'rgan testlarni 7 kun davomida takrorlamaymiz
    recent_ids_q = select(TestAttempt.test_id).where(
        TestAttempt.user_id == user.id,
        TestAttempt.attempted_at > datetime.utcnow() - timedelta(days=7),
    )
    recent = (await session.execute(recent_ids_q)).scalars().all()

    current_subject = getattr(user, "current_subject_id", 1) or 1

    # Joriy fan'dagi topiclarni topish
    subject_topic_ids_q = select(Topic.id).where(Topic.subject_id == current_subject)
    subject_topic_ids = list((await session.execute(subject_topic_ids_q)).scalars().all())

    # Ochiq (yozma javobli) savol `/test` oqimida A/B/C/D tugmalari
    # bilan chiqardi va javob berib bo'lmasdi — faqat mavzu oqimi
    # uni qo'llaydi (05.09.2026).
    q = select(Test).where(Test.is_published == True,
                           Test.answer_kind == "mcq")
    if recent:
        q = q.where(~Test.id.in_(recent))
    if topic_id and topic_id > 0:
        q = q.where(Test.topic_id == topic_id)
    elif subject_topic_ids:
        # Topic tanlanmagan — joriy fan ichidan
        q = q.where(Test.topic_id.in_(subject_topic_ids))
    if not is_premium(user):
        q = q.where(Test.is_premium_only == False)

    test = await _tasodifiy_bitta(session, q)

    if not test:
        # Fallback: takrorlash filter olib tashlash
        q2 = select(Test).where(Test.is_published == True,
                                Test.answer_kind == "mcq")
        if topic_id and topic_id > 0:
            q2 = q2.where(Test.topic_id == topic_id)
        elif subject_topic_ids:
            q2 = q2.where(Test.topic_id.in_(subject_topic_ids))
        if not is_premium(user):
            q2 = q2.where(Test.is_premium_only == False)
        test = await _tasodifiy_bitta(session, q2)

    return test


async def record_attempt(
    session: AsyncSession,
    user: User,
    test: Test,
    selected_option_id: str,
    time_seconds: int,
    award_xp: bool = True,
    solution_used: bool = False,
) -> tuple[bool, int]:
    """Test javobini yozish va ZehnCoin ni qaytarish. Returns (is_correct, xp_gained).

    award_xp=False — Mock test/simulyatsiya uchun: TestAttempt va mavzu progressi
    yoziladi (tahlil uchun), lekin ZehnCoin/streak/total_tests/daily HISOBLANMAYDI
    (leaderboard va kunlik limit shishmasligi uchun).

    solution_used=True — o'quvchi javobdan OLDIN yechimni ko'rgan. Bunday
    javob yoziladi (tahlil uchun kerak), lekin ZehnCoin bermaydi va adaptiv
    dvigatel uni «o'zlashtirdi» deb hisoblamaydi: yechimni o'qib javob
    belgilash bilishni ko'rsatmaydi.

    STREAK esa `solution_used` ga bog'liq emas — u «bugun o'qidingmi»
    degan savolga javob beradi, «yordamsiz ishladingmi» degan savolga
    emas (03.09.2026).
    """
    is_correct = (selected_option_id == test.correct_option_id)

    attempt = TestAttempt(
        user_id=user.id,
        test_id=test.id,
        topic_id=test.topic_id,
        selected_option_id=selected_option_id,
        is_correct=is_correct,
        time_seconds=time_seconds,
        solution_used=solution_used,
    )
    session.add(attempt)

    # Test statistikasi (har doim)
    test.total_attempts += 1
    if is_correct:
        test.correct_attempts += 1

    user.last_active_at = datetime.utcnow()
    xp_gain = 0

    if award_xp and not solution_used:
        # ZehnCoin va reyting — faqat YECHIMSIZ ishlangan javobga.
        user.total_tests += 1
        if is_correct:
            user.correct_tests += 1

        xp_gain = 15 if is_correct else 3
        user.xp += xp_gain

    if award_xp:
        # Kunlik kvota yechim ko'rilgan savolni ham sanaydi: u ham
        # berilgan savol. Aks holda bepul o'quvchi «birga ishlaymiz»
        # bosqichi orqali kvotani chetlab o'tardi.
        user.daily_test_count += 1

        # STREAK — kunlik ODAT o'lchovi, ball emas. Shuning uchun u
        # `solution_used` ga bog'liq EMAS.
        #
        # Ilgari streak ham ZehnCoin bilan bitta shart ostida edi va
        # yechim ko'rib ishlangan sessiya kunlik seriyani umuman
        # surmasdi. «Ko'r → birga qil → o'zing qil» oqimida «birga»
        # bosqichi yechimni ATAYLAB ko'rsatadi — darsni to'liq bajargan
        # o'quvchi seriyasini yo'qotib turardi (03.09.2026 qarori).
        today = datetime.utcnow().date()
        ortdi = False
        if user.last_streak_date is None:
            user.streak_days = 1
            user.last_streak_date = datetime.utcnow()
        else:
            last_day = user.last_streak_date.date()
            if last_day == today:
                pass  # bugun allaqachon streak hisoblangan
            elif last_day == today - timedelta(days=1):
                user.streak_days += 1
                user.last_streak_date = datetime.utcnow()
                ortdi = True
            else:
                user.streak_days = 1
                user.last_streak_date = datetime.utcnow()

        # Haftalik bonus — ZehnCoin, ya'ni u yechim shartida qoladi.
        # Aks holda yechimni o'qib bitta javob belgilash 50 ZehnCoin
        # berardi.
        if ortdi and not solution_used and user.streak_days % 7 == 0:
            xp_gain += 50
            user.xp += 50

    # Topic progress
    progress_q = select(UserTopicProgress).where(
        UserTopicProgress.user_id == user.id,
        UserTopicProgress.topic_id == test.topic_id,
    )
    progress = (await session.execute(progress_q)).scalar_one_or_none()

    if progress is None:
        progress = UserTopicProgress(
            user_id=user.id,
            topic_id=test.topic_id,
            total_attempts=1,
            correct_attempts=1 if is_correct else 0,
            accuracy_percent=100 if is_correct else 0,
            last_attempt_at=datetime.utcnow(),
        )
        session.add(progress)
    else:
        progress.total_attempts += 1
        if is_correct:
            progress.correct_attempts += 1
        progress.accuracy_percent = int(progress.correct_attempts * 100 / progress.total_attempts)
        progress.last_attempt_at = datetime.utcnow()

    await session.commit()
    return is_correct, xp_gain


async def get_user_stats(session: AsyncSession, user: User) -> dict:
    """Foydalanuvchining batafsil statistikasi."""
    accuracy = 0
    if user.total_tests > 0:
        accuracy = int(user.correct_tests * 100 / user.total_tests)

    # 7-kunlik aktivlik
    week_ago = datetime.utcnow() - timedelta(days=7)
    week_q = select(func.count()).select_from(TestAttempt).where(
        TestAttempt.user_id == user.id,
        TestAttempt.attempted_at > week_ago,
    )
    week_tests = (await session.execute(week_q)).scalar() or 0

    # Topic progress
    # Mavzu ro'yxati ham joriy fandan: aks holda Mini App'da tarix
    # o'quvchisining «rivojim» ekranida matematika mavzulari turardi.
    fan_id = getattr(user, "current_subject_id", None)
    topics_q = (
        select(UserTopicProgress, Topic)
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .where(UserTopicProgress.user_id == user.id)
        .order_by(UserTopicProgress.accuracy_percent.desc())
    )
    if fan_id:
        topics_q = topics_q.where(Topic.subject_id == fan_id)
    topics_progress = []
    for prog, topic in (await session.execute(topics_q)).all():
        topics_progress.append({
            "topic_id": topic.id,
            "topic_name": topic.name_uz_lat,
            "icon": topic.icon,
            "accuracy": prog.accuracy_percent,
            "attempts": prog.total_attempts,
        })

    # Fan nomi Mini App sarlavhasida turadi: o'quvchi qaysi fanda
    # ekanini KO'RIB tursin. Bo'lmasa u begona mavzular ro'yxatini
    # ko'rib «bot buzilibdi» deb o'ylardi.
    fan_nomi = ""
    if fan_id:
        from bot.database import Subject

        fan_nomi = (await session.execute(
            select(Subject.name_uz_lat)
            .where(Subject.id == fan_id))).scalar() or ""

    return {
        "user_id": user.id,
        "tg_id": user.tg_user_id,
        "first_name": user.first_name,
        "subject_id": fan_id,
        "subject_name": fan_nomi,
        "role": user.role,
        "is_premium": is_premium(user),
        "premium_until": user.premium_until.isoformat() if user.premium_until else None,
        "xp": user.xp,
        "streak": user.streak_days,
        "total_tests": user.total_tests,
        "correct_tests": user.correct_tests,
        "accuracy": accuracy,
        "week_tests": week_tests,
        "daily_test_count": user.daily_test_count,
        "daily_limit_remaining": max(0, DAILY_FREE_LIMIT - user.daily_test_count) if not is_premium(user) else None,
        "topics_progress": topics_progress,
    }


async def get_leaderboard(session: AsyncSession, limit: int = 20) -> list[dict]:
    q = select(User).order_by(User.xp.desc()).limit(limit)
    users = (await session.execute(q)).scalars().all()
    return [
        {
            "rank": i + 1,
            "first_name": u.first_name or "Anonim",
            "tg_username": u.tg_username,
            "xp": u.xp,
            "streak": u.streak_days,
            "is_premium": is_premium(u),
        }
        for i, u in enumerate(users)
    ]


async def get_weak_topics(session: AsyncSession, user: User, limit: int = 3) -> list[dict]:
    """Zaif mavzular — FAQAT joriy fandan (kamida 5 ta urinish bilan).

    Fan filtri 05.09.2026 da qo'shildi. Ilgari yo'q edi va tarixni
    tanlagan o'quvchi Mini App tahlilida matematika mavzularini
    ko'rardi: `pick_test` fanni hisobga olardi, tahlil esa yo'q.
    """
    fan_id = getattr(user, "current_subject_id", None)
    q = (
        select(UserTopicProgress, Topic)
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .where(
            UserTopicProgress.user_id == user.id,
            UserTopicProgress.total_attempts >= 5,
        )
        .order_by(UserTopicProgress.accuracy_percent.asc())
        .limit(limit)
    )
    if fan_id:
        q = q.where(Topic.subject_id == fan_id)
    result = (await session.execute(q)).all()
    return [
        {
            "topic_id": topic.id,
            "name": topic.name_uz_lat,
            "icon": topic.icon,
            "accuracy": prog.accuracy_percent,
            "attempts": prog.total_attempts,
        }
        for prog, topic in result
    ]
