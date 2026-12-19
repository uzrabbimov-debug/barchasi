# -*- coding: utf-8 -*-
"""«Shu yerda to'xtagandingiz» — davom etish konteksti (UI keyingi sprintda).

Oxirgi bosilgan MENYU emas, oxirgi mazmunli O'QUV holati. Ustuvorlik:

    1. TUGALLANMAGAN   ochiq o'qish sessiyasi (`study_sessions`) yoki boshlangan,
                       lekin yakunlanmagan test (hodisalar jurnali) — 24 soat ichida;
    2. OZLASHTIRILMAGAN yaqinda (7 kun) ishlangan, lekin o'zlashtirilmagan mavzu;
    3. TAKROR          muddati kelgan mavzu takrori yoki katta takror;
    4. OXIRGI_MAVZU    oxirgi ochilgan/ishlangan mavzu (14 kun);
    5. KEYINGI_MAVZU   `adaptiv.keyingi_mavzu` (faqat joriy fan uchun).

ESKI KONTEKST TAKLIF QILINMAYDI: chegaradan eski holat o'tkazib yuboriladi,
sana matni esa haqiqiy farqdan yasaladi («bugun», «kecha», «5 kun oldin») —
bir necha oy oldingi mavzu «kecha» deb ko'rsatilmaydi.

YAROQSIZ MAVZU (o'chirilgan, boshqa fanga ko'chgan, ro'yxatdan yashirilgan)
— o'tkazib yuboriladi, keyingi manbaga tushiladi.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select

TUGALLANMAGAN = "UNFINISHED"
OZLASHTIRILMAGAN = "NOT_MASTERED"
TAKROR = "REVIEW_DUE"
OXIRGI_MAVZU = "RECENT_TOPIC"
KEYINGI_MAVZU = "NEXT_TOPIC"

TUGALLANMAGAN_OYNA = timedelta(hours=24)
OZLASHTIRILMAGAN_OYNA = timedelta(days=7)
OXIRGI_OYNA = timedelta(days=14)


@dataclass
class DavomKonteksti:
    turi: str
    subject_id: int
    topic_id: Optional[int] = None
    topic_nomi: Optional[str] = None
    review_id: Optional[int] = None
    faoliyat: Optional[str] = None
    oxirgi_ball: Optional[int] = None
    vaqt: Optional[datetime] = None
    sana_matni: Optional[str] = None


def sana_matni(vaqt: Optional[datetime], hozir: datetime) -> Optional[str]:
    if vaqt is None:
        return None
    from bot.services.oquv.faollik import mahalliy

    farq = (mahalliy(hozir).date() - mahalliy(vaqt).date()).days
    if farq <= 0:
        return "bugun"
    if farq == 1:
        return "kecha"
    return f"{farq} kun oldin"


async def _yaroqli_mavzu(session, topic_id: Optional[int], subject_id: int):
    from bot.database import Topic

    if not topic_id:
        return None
    t = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if t is None or t.subject_id != subject_id or (t.section_no or 0) <= 0:
        return None
    return t


async def oxirgi_fan(session, user) -> Optional[int]:
    """Premium fanni har safar so'ramaslik uchun: joriy fan, bo'lmasa oxirgi o'qilgan fan."""
    from bot.database import TestAttempt, Topic

    if getattr(user, "fan_tanlandi", False) and getattr(user, "current_subject_id", None):
        return int(user.current_subject_id)
    return (await session.execute(
        select(Topic.subject_id).join(TestAttempt, TestAttempt.topic_id == Topic.id)
        .where(TestAttempt.user_id == user.id)
        .order_by(TestAttempt.attempted_at.desc()).limit(1))).scalar()


async def _tugallanmagan(session, user_id: int, subject_id: int, hozir: datetime):
    from bot.models_analitika import UserEvent
    from bot.models_oquv import StudySession
    from bot.services.analitika import jurnal as J

    chegara = hozir - TUGALLANMAGAN_OYNA

    # Yarim qolgan O'LCHOV URINISHI — eng ishonchli signal: u botda
    # ham, Mini App'da ham bir xil yoziladi (`topic_attempts`).
    from bot.models_oquv import URINISH_OCHIQ, TopicAttempt

    urinish = (await session.execute(select(TopicAttempt).where(
        TopicAttempt.user_id == user_id,
        TopicAttempt.subject_id == subject_id,
        TopicAttempt.holat == URINISH_OCHIQ,
        TopicAttempt.kind.in_(("mavzu", "qism")),
        TopicAttempt.started_at >= chegara)
        .order_by(TopicAttempt.started_at.desc()).limit(1))).scalar_one_or_none()
    if urinish is not None:
        t = await _yaroqli_mavzu(session, urinish.topic_id, subject_id)
        return DavomKonteksti(TUGALLANMAGAN, subject_id,
                              t.id if t is not None else None,
                              t.name_uz_lat if t is not None else None,
                              faoliyat="topic_attempt",
                              vaqt=urinish.started_at)

    ochiq = (await session.execute(select(StudySession).where(
        StudySession.user_id == user_id, StudySession.subject_id == subject_id,
        StudySession.holat == "ochiq", StudySession.started_at >= chegara)
        .order_by(StudySession.id.desc()).limit(1))).scalar_one_or_none()
    if ochiq is not None:
        return DavomKonteksti(TUGALLANMAGAN, subject_id, faoliyat="study_session",
                              vaqt=ochiq.started_at)
    oxirgi = (await session.execute(select(UserEvent).where(
        UserEvent.user_id == user_id, UserEvent.subject_id == subject_id,
        UserEvent.event_type.in_((J.TEST_START, J.TEST_FINISH, J.TOPIC_MASTERED, J.TOPIC_FAILED)),
        UserEvent.event_time >= chegara)
        .order_by(UserEvent.event_time.desc(), UserEvent.id.desc()).limit(1))).scalar_one_or_none()
    if oxirgi is not None and oxirgi.event_type == J.TEST_START and oxirgi.topic_id:
        t = await _yaroqli_mavzu(session, oxirgi.topic_id, subject_id)
        if t is not None:
            return DavomKonteksti(TUGALLANMAGAN, subject_id, t.id, t.name_uz_lat,
                                  faoliyat="test", vaqt=oxirgi.event_time)
    return None


async def davom_konteksti(session, user, subject_id: Optional[int] = None,
                          hozir: Optional[datetime] = None) -> Optional[DavomKonteksti]:
    from bot.database import TestAttempt, Topic, UserTopicProgress
    from bot.models_analitika import UserEvent
    from bot.services.analitika import jurnal as J
    from bot.services.oquv import takrorlash as T

    hozir = hozir or datetime.utcnow()
    fan = subject_id or await oxirgi_fan(session, user)
    if not fan:
        return None

    def _yakun(k: Optional[DavomKonteksti]) -> Optional[DavomKonteksti]:
        if k is not None:
            k.sana_matni = sana_matni(k.vaqt, hozir)
        return k

    k = await _tugallanmagan(session, user.id, fan, hozir)
    if k is not None:
        return _yakun(k)

    for p, t in (await session.execute(
            select(UserTopicProgress, Topic).join(Topic, Topic.id == UserTopicProgress.topic_id)
            .where(UserTopicProgress.user_id == user.id, Topic.subject_id == fan,
                   UserTopicProgress.mastered.is_not(True),
                   UserTopicProgress.last_attempt_at >= hozir - OZLASHTIRILMAGAN_OYNA)
            .order_by(UserTopicProgress.last_attempt_at.desc()).limit(5))).all():
        if await _yaroqli_mavzu(session, t.id, fan) is not None:
            return _yakun(DavomKonteksti(OZLASHTIRILMAGAN, fan, t.id, t.name_uz_lat, faoliyat="test",
                                         oxirgi_ball=p.accuracy_percent, vaqt=p.last_attempt_at))

    for p in await T.muddati_kelgan_mavzular(session, user.id, fan, hozir):
        t = await _yaroqli_mavzu(session, p.topic_id, fan)
        if t is not None:
            return _yakun(DavomKonteksti(TAKROR, fan, t.id, t.name_uz_lat, faoliyat="spaced_review",
                                         oxirgi_ball=p.accuracy_percent, vaqt=p.takror_sanasi))
    for r in await T.ochiq_katta_takrorlar(session, user.id, fan):
        return _yakun(DavomKonteksti(TAKROR, fan, review_id=r.id, faoliyat="cumulative_review",
                                     vaqt=r.created_at))

    nomzodlar: list[tuple[datetime, int, str]] = []
    for vaqt, mid, turi in (await session.execute(
            select(UserEvent.event_time, UserEvent.topic_id, UserEvent.event_type).where(
                UserEvent.user_id == user.id, UserEvent.subject_id == fan,
                UserEvent.topic_id.is_not(None),
                UserEvent.event_type.in_(tuple(J.OQUV_FAOLLIK)),
                UserEvent.event_time >= hozir - OXIRGI_OYNA)
            .order_by(UserEvent.event_time.desc()).limit(10))).all():
        nomzodlar.append((vaqt, mid, turi))
    for vaqt, mid in (await session.execute(
            select(TestAttempt.attempted_at, TestAttempt.topic_id)
            .join(Topic, Topic.id == TestAttempt.topic_id)
            .where(TestAttempt.user_id == user.id, Topic.subject_id == fan,
                   TestAttempt.attempted_at >= hozir - OXIRGI_OYNA)
            .order_by(TestAttempt.attempted_at.desc()).limit(1))).all():
        nomzodlar.append((vaqt, mid, "test"))
    for vaqt, mid, turi in sorted(nomzodlar, key=lambda x: x[0], reverse=True):
        t = await _yaroqli_mavzu(session, mid, fan)
        if t is not None:
            return _yakun(DavomKonteksti(OXIRGI_MAVZU, fan, t.id, t.name_uz_lat,
                                         faoliyat=str(turi).lower(), vaqt=vaqt))

    if int(getattr(user, "current_subject_id", 0) or 0) == int(fan):
        from bot.services.oquv import adaptiv

        try:
            keyingi = await adaptiv.keyingi_mavzu(session, user)
        except Exception:
            keyingi = None
        if keyingi is not None:
            return _yakun(DavomKonteksti(KEYINGI_MAVZU, fan, keyingi.id, keyingi.name_uz_lat,
                                         faoliyat="next"))
    return None
