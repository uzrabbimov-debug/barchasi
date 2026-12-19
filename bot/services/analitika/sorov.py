# -*- coding: utf-8 -*-
"""Admin analytics so'rovlari (Checkpoint 1).

AKADEMIK HAQIQAT — mavjud jadvallar: `test_attempts`, `tests`, `topics`,
`mock_attempts`. «Test» alohida jadvalda saqlanmaydi: bu mavzu bo'yicha
ketma-ket javoblar guruhi — mavzu almashsa yoki 30 daqiqa tanaffus bo'lsa
yangi test boshlanadi (`runlarga_ajrat`). Tugatilgan/tashlab chiqilgan
holati faqat jurnal boshlangandan keyingi testlar uchun aniq
(`TEST_FINISH` hodisasi); undan oldingisi «—».

`akademik` parametri: `None` — barcha fanlar, to'plam — faqat shu fanlar.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import String, cast, distinct, func, or_, select, union

from bot.database import MethodType, Subject, Subtopic, Test, TestAttempt, Topic, User
from bot.models_analitika import UserEvent, UserSession
from bot.services.analitika import jurnal as J

ONLINE = timedelta(minutes=5)
YAQIN = timedelta(hours=1)
RUN_TANAFFUS = timedelta(minutes=30)
# Toshkent siljishi — KANONIK moduldan (22.09.2026, 24-/29-bandlar).
# Ilgari bu qiymat beshta faylda alohida yozilgan edi va ularning
# biri o'zgarsa qolganlari jim qolardi: «bugun» so'zi admin
# ekranida bir, kvota hisobida boshqa ma'noni berardi.
from bot.services.umumiy.vaqt import SILJISH as TZ
from bot.services.umumiy import vaqt as _vaqt


def mahalliy(dt: Optional[datetime]) -> Optional[datetime]:
    return dt + TZ if dt else None


def holat(oxirgi: Optional[datetime], hozir: Optional[datetime] = None) -> tuple[str, str]:
    hozir = hozir or datetime.utcnow()
    if oxirgi and hozir - oxirgi <= ONLINE:
        return "🟢", "Online"
    if oxirgi and hozir - oxirgi <= YAQIN:
        return "🟡", "So'nggi 1 soat"
    return "⚪", "Offline"


async def boshlanish(s) -> Optional[datetime]:
    return (await s.execute(select(func.min(UserEvent.event_time))
                            .where(UserEvent.source != J.SYNTHETIC))).scalar()


def _fan_shart(ustun, akademik: Optional[set], null_ham: bool = False):
    if akademik is None:
        return None
    if null_ham:
        return or_(ustun.in_(akademik), ustun.is_(None))
    return ustun.in_(akademik)


# ── Online ────────────────────────────────────────────────────────

@dataclass
class OnlineQator:
    user_id: int
    ism: str
    username: Optional[str]
    fan: Optional[str]
    mavzu: Optional[str]
    ekran: Optional[str]
    tugma: Optional[str]
    vaqt: datetime


async def online(s, akademik: Optional[set], offset: int = 0,
                 limit: int = 8, joriy: bool = False) -> tuple[list[OnlineQator], int]:
    """`joriy=True` (fan kesimidagi analytics): fan filtri OXIRGI hodisaga
    qo'yiladi — tarixdan fizikaga o'tgan o'quvchi tarix ro'yxatida qolmaydi,
    neytral ekrandagisi esa hech bir fan ro'yxatiga tushmaydi. Sintetik
    hodisa chiqariladi."""
    chegara = datetime.utcnow() - ONLINE
    sub = select(UserEvent.user_id, func.max(UserEvent.id).label("eid")).where(
        UserEvent.event_time >= chegara)
    shart = _fan_shart(UserEvent.subject_id, akademik)
    tashqi = []
    if joriy:
        sub = sub.where(UserEvent.source != J.SYNTHETIC)
        if shart is not None:
            tashqi.append(shart)
    elif shart is not None:
        sub = sub.where(shart)
    sub = sub.group_by(UserEvent.user_id).subquery()
    jami = (await s.execute(select(func.count(UserEvent.id)).select_from(UserEvent)
                            .join(sub, UserEvent.id == sub.c.eid).where(*tashqi))).scalar() or 0
    qatorlar = (await s.execute(
        select(UserEvent, User.first_name, User.tg_username, Subject.name_uz_lat, Topic.name_uz_lat)
        .join(sub, UserEvent.id == sub.c.eid)
        .join(User, User.id == UserEvent.user_id)
        .outerjoin(Subject, Subject.id == UserEvent.subject_id)
        .outerjoin(Topic, Topic.id == UserEvent.topic_id)
        .where(*tashqi)
        .order_by(UserEvent.event_time.desc()).offset(offset).limit(limit))).all()
    return [OnlineQator(e.user_id, ism or "—", un, fan, mavzu, e.screen,
                        oxirgi_harakat(e), e.event_time)
            for e, ism, un, fan, mavzu in qatorlar], jami


def oxirgi_harakat(e: UserEvent) -> Optional[str]:
    """Admin ko'radigan yozuv: javob natijasi — variant va belgi, qolgani — tugma."""
    if e.event_type in J.NATIJA_TURLARI:
        variant = (e.metadata_json or {}).get("variant") or "?"
        return f"javob {variant} {'✅' if e.event_type == J.ANSWER_CORRECT else '❌'}"
    return J.tugma_nomi(e)


async def online_soni(s, akademik: Optional[set]) -> int:
    return (await online(s, akademik, 0, 1))[1]


# ── Qidiruv ───────────────────────────────────────────────────────

async def _fan_foydalanuvchilari(akademik: set):
    """Shu fanlarda akademik izi bor foydalanuvchilar (subquery)."""
    return union(
        select(TestAttempt.user_id).join(Topic, Topic.id == TestAttempt.topic_id)
        .where(Topic.subject_id.in_(akademik)),
        select(UserEvent.user_id).where(UserEvent.subject_id.in_(akademik)),
        select(User.id).where(User.current_subject_id.in_(akademik), User.fan_tanlandi.is_(True)))


async def qidir(s, soz: str, cheklov: Optional[set], limit: int = 20) -> list[User]:
    from bot.models_sotuv import Customer

    soz = (soz or "").strip()
    if len(soz) < 2:
        return []
    toza = soz.lstrip("@")
    naqsh = f"%{toza}%"
    shartlar = [User.tg_username.ilike(naqsh), User.first_name.ilike(naqsh),
                User.phone.like(naqsh)]
    if toza.isdigit():
        shartlar.append(cast(User.tg_user_id, String).like(naqsh))
    mijoz = select(Customer.user_id).where(
        Customer.user_id.is_not(None),
        or_(Customer.first_name.ilike(naqsh), Customer.last_name.ilike(naqsh),
            Customer.phone.like(naqsh),
            (Customer.first_name + " " + Customer.last_name).ilike(naqsh)))
    shartlar.append(User.id.in_(mijoz))
    so = select(User).where(or_(*shartlar))
    if cheklov is not None:
        so = so.where(User.id.in_(await _fan_foydalanuvchilari(cheklov)))
    return list((await s.execute(so.order_by(User.last_active_at.desc()).limit(limit))).scalars())


# ── Karta ─────────────────────────────────────────────────────────

async def user_fanlari(s, uid: int) -> set[int]:
    from bot.models_sotuv import UserSubjectSubscription

    fanlar: set[int] = set()
    for so in (
        select(distinct(Topic.subject_id)).join(TestAttempt, TestAttempt.topic_id == Topic.id)
        .where(TestAttempt.user_id == uid),
        select(distinct(UserEvent.subject_id)).where(UserEvent.user_id == uid,
                                                      UserEvent.subject_id.is_not(None)),
        select(distinct(UserSubjectSubscription.subject_id)).where(
            UserSubjectSubscription.user_id == uid),
        select(User.current_subject_id).where(User.id == uid, User.fan_tanlandi.is_(True)),
    ):
        fanlar |= {x for x in (await s.execute(so)).scalars() if x is not None}
    return fanlar


@dataclass
class Karta:
    user: User
    familiya: Optional[str]
    telefon: Optional[str]
    oxirgi: Optional[datetime]
    obunalar: list = field(default_factory=list)
    fanlar: list = field(default_factory=list)
    fan_idlar: set = field(default_factory=set)
    jami_javob: int = 0
    togri: int = 0


async def karta(s, uid: int, akademik: Optional[set]) -> Optional[Karta]:
    from bot.models_sotuv import Customer, UserSubjectSubscription

    user = await s.get(User, uid)
    if user is None:
        return None
    mijoz = (await s.execute(select(Customer).where(Customer.user_id == uid)
                             .order_by(Customer.id.desc()).limit(1))).scalar_one_or_none()
    oxirgi_hodisa = (await s.execute(select(func.max(UserEvent.event_time))
                                     .where(UserEvent.user_id == uid))).scalar()
    oxirgi = max([x for x in (user.last_active_at, oxirgi_hodisa) if x], default=None)
    hozir = datetime.utcnow()
    obunalar = (await s.execute(
        select(Subject.name_uz_lat, UserSubjectSubscription.ends_at)
        .join(Subject, Subject.id == UserSubjectSubscription.subject_id)
        .where(UserSubjectSubscription.user_id == uid, UserSubjectSubscription.status == "active",
               UserSubjectSubscription.ends_at > hozir))).all()
    fan_idlar = await user_fanlari(s, uid)
    fan_nomlari = list((await s.execute(select(Subject.name_uz_lat).where(
        Subject.id.in_(fan_idlar or {-1})).order_by(Subject.order))).scalars())
    shart = _fan_shart(Topic.subject_id, akademik)
    jami, togri = (await s.execute(
        select(func.count(TestAttempt.id),
               func.coalesce(func.sum(func.iif(TestAttempt.is_correct, 1, 0)), 0))
        .join(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.user_id == uid, *( [shart] if shart is not None else [])))).one()
    return Karta(user=user, familiya=(mijoz.last_name or None) if mijoz else None,
                 telefon=(mijoz.phone if mijoz and mijoz.phone else user.phone),
                 oxirgi=oxirgi, obunalar=list(obunalar), fanlar=fan_nomlari,
                 fan_idlar=fan_idlar, jami_javob=int(jami or 0), togri=int(togri or 0))


# ── Umumiy ────────────────────────────────────────────────────────

@dataclass
class Umumiy:
    sessiya: int
    faol_soniya: int
    test: int
    javob: int
    togri: int
    mock: Optional[int]
    kunlar: list  # [(sana, javoblar, hodisalar)]


async def umumiy(s, uid: int, akademik: Optional[set]) -> Umumiy:
    from bot.mock_models import MockAttempt

    sessiyalar = (await s.execute(select(UserSession.started_at, UserSession.last_activity_at)
                                  .where(UserSession.user_id == uid))).all()
    faol = int(sum((b - a).total_seconds() for a, b in sessiyalar if a and b))
    runlar = await runlar_ol(s, uid, akademik)
    mock = None
    if akademik is None:
        mock = (await s.execute(select(func.count(MockAttempt.id)).where(
            MockAttempt.user_id == uid, MockAttempt.is_finished.is_(True)))).scalar() or 0
    bugun = (datetime.utcnow() + TZ).date()
    kunlar = []
    for i in range(6, -1, -1):
        kun = bugun - timedelta(days=i)
        bosh = datetime.combine(kun, datetime.min.time()) - TZ
        oxir = bosh + timedelta(days=1)
        javob = sum(1 for r in runlar for t in r.vaqtlar if bosh <= t < oxir)
        so = select(func.count(UserEvent.id)).where(
            UserEvent.user_id == uid, UserEvent.event_time >= bosh, UserEvent.event_time < oxir)
        shart = _fan_shart(UserEvent.subject_id, akademik, null_ham=True)
        if shart is not None:
            so = so.where(shart)
        kunlar.append((kun, javob, (await s.execute(so)).scalar() or 0))
    return Umumiy(sessiya=len(sessiyalar), faol_soniya=faol, test=len(runlar),
                  javob=sum(r.n for r in runlar), togri=sum(r.togri for r in runlar),
                  mock=mock, kunlar=kunlar)


# ── Faoliyat va yo'l ──────────────────────────────────────────────

DAVRLAR = {"b": "Bugun", "7": "7 kun", "30": "30 kun", "a": "Hammasi"}


def davr_boshi(davr: str) -> Optional[datetime]:
    """Davr boshi (UTC).

    «Bugun» — Toshkent yarim kechasidan hozirgacha (24-band).
    «7»/«30» — aylanuvchi oraliq. Ikkisi ATAYLAB aralashtirilmaydi
    (29-band): biri kalendar kuni, ikkinchisi oxirgi N soat.
    """
    if davr == "b":
        return _vaqt.kun_boshi_utc()
    if davr in ("7", "30"):
        return datetime.utcnow() - timedelta(days=int(davr))
    return None


@dataclass
class Hodisa:
    e: UserEvent
    fan: Optional[str]
    mavzu: Optional[str]


async def faoliyat(s, uid: int, akademik: Optional[set], davr: str,
                   offset: int, limit: int) -> tuple[list[Hodisa], int]:
    shartlar = [UserEvent.user_id == uid]
    bosh = davr_boshi(davr)
    if bosh:
        shartlar.append(UserEvent.event_time >= bosh)
    shart = _fan_shart(UserEvent.subject_id, akademik, null_ham=True)
    if shart is not None:
        shartlar.append(shart)
    jami = (await s.execute(select(func.count(UserEvent.id)).where(*shartlar))).scalar() or 0
    qatorlar = (await s.execute(
        select(UserEvent, Subject.name_uz_lat, Topic.name_uz_lat)
        .outerjoin(Subject, Subject.id == UserEvent.subject_id)
        .outerjoin(Topic, Topic.id == UserEvent.topic_id)
        .where(*shartlar).order_by(UserEvent.event_time.desc(), UserEvent.id.desc())
        .offset(offset).limit(limit))).all()
    return [Hodisa(e, f, m) for e, f, m in qatorlar], jami


async def yol(s, uid: int, akademik: Optional[set], sahifa: int,
              chegara: int = 60) -> tuple[Optional[UserSession], list[Hodisa], int, int]:
    jami = (await s.execute(select(func.count(UserSession.session_id))
                            .where(UserSession.user_id == uid))).scalar() or 0
    sessiya = (await s.execute(select(UserSession).where(UserSession.user_id == uid)
                               .order_by(UserSession.started_at.desc())
                               .offset(sahifa).limit(1))).scalar_one_or_none()
    if sessiya is None:
        return None, [], jami, 0
    shartlar = [UserEvent.session_id == sessiya.session_id]
    shart = _fan_shart(UserEvent.subject_id, akademik, null_ham=True)
    if shart is not None:
        shartlar.append(shart)
    soni = (await s.execute(select(func.count(UserEvent.id)).where(*shartlar))).scalar() or 0
    qatorlar = (await s.execute(
        select(UserEvent, Subject.name_uz_lat, Topic.name_uz_lat)
        .outerjoin(Subject, Subject.id == UserEvent.subject_id)
        .outerjoin(Topic, Topic.id == UserEvent.topic_id)
        .where(*shartlar).order_by(UserEvent.event_time, UserEvent.id).limit(chegara))).all()
    return sessiya, [Hodisa(e, f, m) for e, f, m in qatorlar], jami, soni


async def savol_tartiblari(s, uid: int, hodisalar: list[Hodisa]) -> dict[int, int]:
    """Javob hodisasining test ichidagi tartib raqami — BUTUN sessiya bo'yicha.

    Sahifa ichida sanalsa (10 ta hodisa) 20-savol «Savol 3» bo'lib chiqardi.
    """
    sessiyalar = {h.e.session_id for h in hodisalar if h.e.event_type in J.NATIJA_TURLARI}
    if not sessiyalar:
        return {}
    qatorlar = (await s.execute(
        select(UserEvent.id, UserEvent.session_id, UserEvent.event_type).where(
            UserEvent.user_id == uid, UserEvent.session_id.in_(sessiyalar),
            UserEvent.event_type.in_((J.TEST_START, J.TOPIC_OPEN, *J.NATIJA_TURLARI)))
        .order_by(UserEvent.id))).all()
    tartib: dict[int, int] = {}
    sanoq: dict[int, int] = {}
    for eid, sid, tur in qatorlar:
        if tur in (J.TEST_START, J.TOPIC_OPEN):
            sanoq[sid] = 0
        else:
            sanoq[sid] = sanoq.get(sid, 0) + 1
            tartib[eid] = sanoq[sid]
    return tartib


# ── Testlar ───────────────────────────────────────────────────────

def runlarga_ajrat(qatorlar: list, tanaffus: timedelta = RUN_TANAFFUS) -> list[list]:
    """Vaqt bo'yicha tartiblangan javoblar → testlar.

    Har qatorda `topic_id` va `attempted_at` bo'lishi kerak. Mavzu
    almashsa yoki `tanaffus` dan uzoq to'xtalish bo'lsa yangi test.
    """
    guruhlar: list[list] = []
    for q in qatorlar:
        if (not guruhlar or guruhlar[-1][-1].topic_id != q.topic_id
                or q.attempted_at - guruhlar[-1][-1].attempted_at > tanaffus):
            guruhlar.append([q])
        else:
            guruhlar[-1].append(q)
    return guruhlar


@dataclass
class Run:
    kalit: int
    topic_id: int
    mavzu: str
    fan: Optional[str]
    fan_id: Optional[int]
    boshlanish: datetime
    tugash: datetime
    n: int
    togri: int
    vaqt_ortacha: Optional[float]
    holat: str
    attempt_idlar: list
    vaqtlar: list

    @property
    def xato(self) -> int:
        return self.n - self.togri

    @property
    def foiz(self) -> int:
        return round(100 * self.togri / self.n) if self.n else 0


async def runlar_ol(s, uid: int, akademik: Optional[set]) -> list[Run]:
    so = (select(TestAttempt.id, TestAttempt.topic_id, TestAttempt.attempted_at,
                 TestAttempt.is_correct, TestAttempt.time_seconds,
                 Topic.name_uz_lat.label("mavzu"), Topic.subject_id,
                 Subject.name_uz_lat.label("fan"))
          .join(Topic, Topic.id == TestAttempt.topic_id)
          .outerjoin(Subject, Subject.id == Topic.subject_id)
          .where(TestAttempt.user_id == uid)
          .order_by(TestAttempt.attempted_at, TestAttempt.id))
    shart = _fan_shart(Topic.subject_id, akademik)
    if shart is not None:
        so = so.where(shart)
    qatorlar = (await s.execute(so)).all()
    tugashlar = list((await s.execute(select(UserEvent.event_time).where(
        UserEvent.user_id == uid, UserEvent.event_type == J.TEST_FINISH))).scalars())
    jurnal_boshi = await boshlanish(s)
    runlar = []
    for g in runlarga_ajrat(qatorlar):
        bosh, oxir = g[0].attempted_at, g[-1].attempted_at
        if any(bosh <= t <= oxir + RUN_TANAFFUS for t in tugashlar):
            h = "✅ tugatilgan"
        elif jurnal_boshi and bosh >= jurnal_boshi:
            h = "🚪 tashlab chiqilgan"
        else:
            h = "— jurnaldan oldin"
        vaqtlar_s = [q.time_seconds for q in g if q.time_seconds is not None]
        runlar.append(Run(
            kalit=g[0].id, topic_id=g[0].topic_id, mavzu=g[0].mavzu, fan=g[0].fan,
            fan_id=g[0].subject_id, boshlanish=bosh, tugash=oxir, n=len(g),
            togri=sum(1 for q in g if q.is_correct),
            vaqt_ortacha=(sum(vaqtlar_s) / len(vaqtlar_s)) if vaqtlar_s else None,
            holat=h, attempt_idlar=[q.id for q in g], vaqtlar=[q.attempted_at for q in g]))
    runlar.reverse()
    return runlar


async def run_top(s, uid: int, kalit: int, akademik: Optional[set]) -> Optional[Run]:
    return next((r for r in await runlar_ol(s, uid, akademik) if r.kalit == kalit), None)


@dataclass
class Savol:
    tartib: int
    attempt: TestAttempt
    test: Test
    mavzu: Optional[str]
    qism: Optional[str]


async def run_savollari(s, run: Run) -> list[Savol]:
    qatorlar = (await s.execute(
        select(TestAttempt, Test, Topic.name_uz_lat, Subtopic.name)
        .join(Test, Test.id == TestAttempt.test_id)
        .outerjoin(Topic, Topic.id == TestAttempt.topic_id)
        .outerjoin(MethodType, MethodType.id == Test.method_type_id)
        .outerjoin(Subtopic, Subtopic.id == MethodType.subtopic_id)
        .where(TestAttempt.id.in_(run.attempt_idlar))
        .order_by(TestAttempt.attempted_at, TestAttempt.id))).all()
    return [Savol(i, a, t, m, q) for i, (a, t, m, q) in enumerate(qatorlar, 1)]
