# -*- coding: utf-8 -*-
"""Fan kesimidagi akademik analytics — yagona markaziy xizmat.

Har usul `subject_id` ni MAJBURIY oladi: `None` → `FanKontekstiYoq`,
«hammasini chiqar» yo'q. Filtr SQL darajasida — «hammasini olib
Pythonda suzish» yo'q.

HAQIQAT MANBALARI (takror yo'q):
    javob       test_attempts: urinish mavzusi (`test_attempts.topic_id`)
                HAM savol mavzusi (`tests.topic_id`) shu fanda bo'lsagina.
                Farq qilsa — SUBJECT_INTEGRITY_ERROR: hisobga kirmaydi,
                `integrity_audit` da sanaladi, qator o'chirilmaydi.
    mock        mock_attempts → mock_tests.subject_id
    progress    user_topic_progress → topics.subject_id
    navigatsiya user_events.subject_id (SYNTHETIC manba chiqariladi)

Mavzu NOMI bo'yicha JOIN yo'q — faqat topic_id. «Q1» — ko'rsatish
raqami; identifikator — test_id / attempt_id.

«Barcha fanlar» — faqat fanlar RO'YXATI (`get_global_summary`):
bitta aralash foiz hisoblaydigan usul yo'q.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import case, distinct, func, select, text
from sqlalchemy.orm import aliased

from bot.database import MethodType, Subject, Subtopic, Test, TestAttempt, Topic, User, UserTopicProgress
from bot.mock_models import MockAnswer, MockAttempt, MockTest
from bot.models_analitika import UserEvent, UserSession
from bot.services.analitika import jurnal as J
from bot.services.analitika import sorov as S
from bot.services.analitika.fan_doirasi import (KESH, FanKontekstiYoq, fan_id, kesh_kaliti,
                                                validate_subject_consistency)

TA = aliased(Topic, name="ta")   # urinish yozilgan mavzu
TQ = aliased(Topic, name="tq")   # savolning hozirgi mavzusi
VAQT_CHEGARA = 600               # bitta javobga hisoblanadigan eng ko'p soniya
DARAJALAR = ((1, "Juda oson"), (2, "Oson"), (3, "O'rta"), (4, "Qiyin"), (5, "Juda qiyin"))
QADAMLAR = ((J.SUBJECT_OPEN, "Fan tanlandi"), (J.TOPIC_OPEN, "Mavzu ochildi"),
            (J.TEST_START, "Test boshlandi"), ("JAVOB", "Savolga javob berdi"),
            (J.TEST_FINISH, "Test tugatildi"), (J.ERROR_ANALYSIS_OPEN, "Xatolar tahlili"))


def _togri():
    return func.coalesce(func.sum(case((TestAttempt.is_correct.is_(True), 1), else_=0)), 0)


def javoblar(*ustunlar, sid: int):
    """Faqat urinish mavzusi HAM savol mavzusi shu fanda bo'lgan javoblar."""
    return (select(*ustunlar).select_from(TestAttempt)
            .join(Test, Test.id == TestAttempt.test_id)
            .join(TA, TA.id == TestAttempt.topic_id)
            .join(TQ, TQ.id == Test.topic_id)
            .where(TA.subject_id == sid, TQ.subject_id == sid))


def daraja_ifodasi():
    """`tests.difficulty` → 1 (juda oson) … 5 (juda qiyin). Chegaralar: -1 · -0.25 · 0.25 · 1."""
    d = func.coalesce(Test.difficulty, 0.0)
    return case((d <= -1.0, 1), (d < -0.25, 2), (d <= 0.25, 3), (d < 1.0, 4), else_=5)


def _vaqtdan(ustun, bosh: Optional[datetime]) -> list:
    return [ustun >= bosh] if bosh else []


def ulush(togri: int, jami: int) -> Optional[float]:
    return round(100 * togri / jami, 1) if jami else None


# ── natija turlari ────────────────────────────────────────────────

@dataclass(frozen=True)
class Fan:
    id: int
    nom: str
    belgi: str

    @property
    def sarlavha(self) -> str:
        return f"{self.belgi} {self.nom.upper()}"


@dataclass
class Dashboard:
    fan: Fan
    davr: str
    faol_oquvchi: int
    test_boshlangan: int
    test_tugagan: int
    savollar: int
    togri: int
    mock: int
    online: int
    kuzatuv_boshi: Optional[datetime]

    @property
    def xato(self) -> int:
        return self.savollar - self.togri

    @property
    def accuracy(self) -> Optional[float]:
        return ulush(self.togri, self.savollar)


@dataclass
class MavzuStat:
    topic_id: int
    nom: str
    oquvchi: int
    javob: int
    togri: int

    @property
    def xato(self) -> int:
        return self.javob - self.togri

    @property
    def foiz(self) -> Optional[float]:
        return ulush(self.togri, self.javob)


@dataclass
class FanXatolar:
    fan: Fan
    davr: str
    oquvchilar: int
    jami: int
    xato: int
    mavzular: list          # [MavzuStat] — xato soni bo'yicha
    oquvchilar_top: list    # [(user_id, ism, xato, jami)]

    @property
    def accuracy(self) -> Optional[float]:
        return ulush(self.jami - self.xato, self.jami)


@dataclass
class XatoQator:
    attempt_id: int
    test_id: int
    topic_id: int
    mavzu: str
    vaqt: datetime
    tanlangan: Optional[str]
    kalit: Optional[str]


@dataclass
class UserXatolar:
    fan: Fan
    user_id: int
    davr: str
    jami: int
    xato: int
    mavzular: list          # [(topic_id, nom, xato)]
    oxirgi: list            # [XatoQator]


@dataclass
class MavzuHolat:
    topic_id: int
    nom: str
    jami: int
    togri: int
    foiz: int
    mastered: bool
    oxirgi: Optional[datetime]


@dataclass
class MockNatija:
    attempt_id: int
    mock_id: int
    nom: str
    ball: float
    max_ball: float
    foiz: float
    togri: int
    xato: int
    bosh: int
    tugagan: bool
    daraja: Optional[str]
    vaqt: Optional[datetime]


@dataclass
class MockTafsilot:
    natija: MockNatija
    fan: Fan
    qismlar: list           # [(qism, togri, xato, bo'sh)]


@dataclass
class FanKarta:
    fan: Fan
    user: User
    testlar: int
    savollar: int
    togri: int
    mock: int
    zaif: list              # [MavzuHolat]
    ozlashtirilgan: int
    mavzular: int
    sarflangan_soniya: int
    oxirgi_javob: Optional[datetime]

    @property
    def xato(self) -> int:
        return self.savollar - self.togri

    @property
    def accuracy(self) -> Optional[float]:
        return ulush(self.togri, self.savollar)


@dataclass
class SavolStat:
    test_id: int
    mavzu: str
    korish: int
    javob: int
    togri: int
    ortacha_vaqt: Optional[float]

    @property
    def foiz(self) -> Optional[float]:
        return ulush(self.togri, self.javob)


@dataclass
class JavobTafsilot:
    fan: Fan
    attempt: TestAttempt
    test: Test
    mavzu: Optional[str]
    qism: Optional[str]


@dataclass
class FanQisqa:
    fan: Fan
    oquvchi: int
    javob: int
    togri: int
    mock: int

    @property
    def xato(self) -> int:
        return self.javob - self.togri

    @property
    def accuracy(self) -> Optional[float]:
        return ulush(self.togri, self.javob)


# ── xizmat ────────────────────────────────────────────────────────

class AnalyticsService:
    def __init__(self, session, kesh=KESH):
        self.s = session
        self.kesh = kesh

    async def _bir(self, so):
        return (await self.s.execute(so)).one()

    async def _son(self, so) -> int:
        return int((await self.s.execute(so)).scalar() or 0)

    # ── fanlar ──

    async def subjects(self, ruxsatli: Optional[set]) -> list[Fan]:
        """Faol fanlar; `ruxsatli=None` — hammasi, to'plam — shu fanlar."""
        so = select(Subject).where(Subject.is_active.is_(True)).order_by(Subject.order, Subject.id)
        if ruxsatli is not None:
            so = so.where(Subject.id.in_(sorted(ruxsatli) or [-1]))
        return [Fan(x.id, x.name_uz_lat, x.icon or "📚") for x in (await self.s.execute(so)).scalars()]

    async def subject(self, subject_id) -> Fan:
        sid = fan_id(subject_id)
        x = await self.s.get(Subject, sid)
        if x is None:
            raise FanKontekstiYoq("subjects jadvalida yo'q")
        return Fan(x.id, x.name_uz_lat, x.icon or "📚")

    async def tracking_start(self, subject_id) -> Optional[datetime]:
        sid = fan_id(subject_id)
        return (await self.s.execute(select(func.min(UserEvent.event_time)).where(
            UserEvent.subject_id == sid, UserEvent.source != J.SYNTHETIC))).scalar()

    async def get_user_subjects(self, user_id: int, ruxsatli: Optional[set] = None) -> list[Fan]:
        """O'quvchi akademik izi bor fanlar (javob, mock, progress, fan hodisasi)."""
        idlar: set[int] = set()
        for so in (
            select(distinct(TA.subject_id)).select_from(TestAttempt)
            .join(TA, TA.id == TestAttempt.topic_id).where(TestAttempt.user_id == user_id),
            select(distinct(MockTest.subject_id)).select_from(MockAttempt)
            .join(MockTest, MockTest.id == MockAttempt.mock_id).where(MockAttempt.user_id == user_id),
            select(distinct(Topic.subject_id)).select_from(UserTopicProgress)
            .join(Topic, Topic.id == UserTopicProgress.topic_id).where(UserTopicProgress.user_id == user_id),
            select(distinct(UserEvent.subject_id)).where(
                UserEvent.user_id == user_id, UserEvent.subject_id.is_not(None),
                UserEvent.source != J.SYNTHETIC),
        ):
            idlar |= {x for x in (await self.s.execute(so)).scalars() if x is not None}
        if ruxsatli is not None:
            idlar &= set(ruxsatli)
        so = select(Subject).where(Subject.id.in_(sorted(idlar) or [-1])).order_by(Subject.order, Subject.id)
        return [Fan(x.id, x.name_uz_lat, x.icon or "📚") for x in (await self.s.execute(so)).scalars()]

    # ── testlar ──

    async def _runlar(self, sid: int, uid: Optional[int] = None,
                      bosh: Optional[datetime] = None) -> dict[int, list[list]]:
        so = javoblar(TestAttempt.id, TestAttempt.user_id, TestAttempt.topic_id, TestAttempt.attempted_at,
                      TestAttempt.is_correct, TestAttempt.time_seconds, TA.name_uz_lat.label("mavzu"), sid=sid)
        if uid is not None:
            so = so.where(TestAttempt.user_id == uid)
        so = so.where(*_vaqtdan(TestAttempt.attempted_at, bosh)).order_by(
            TestAttempt.user_id, TestAttempt.attempted_at, TestAttempt.id)
        guruh: dict[int, list] = defaultdict(list)
        for q in (await self.s.execute(so)).all():
            guruh[q.user_id].append(q)
        return {u: S.runlarga_ajrat(qs) for u, qs in guruh.items()}

    async def get_user_tests(self, user_id: int, subject_id) -> list[S.Run]:
        fan = await self.subject(subject_id)
        guruhlar = (await self._runlar(fan.id, uid=user_id)).get(user_id, [])
        tugashlar = list((await self.s.execute(select(UserEvent.event_time).where(
            UserEvent.user_id == user_id, UserEvent.event_type == J.TEST_FINISH,
            UserEvent.subject_id == fan.id))).scalars())
        boshi = await self.tracking_start(fan.id)
        runlar = []
        for g in guruhlar:
            bosh, oxir = g[0].attempted_at, g[-1].attempted_at
            if any(bosh <= t <= oxir + S.RUN_TANAFFUS for t in tugashlar):
                holat = "✅ tugatilgan"
            elif boshi and bosh >= boshi:
                holat = "🚪 tashlab chiqilgan"
            else:
                holat = "— jurnaldan oldin"
            vaqtlar = [q.time_seconds for q in g if q.time_seconds is not None]
            runlar.append(S.Run(
                kalit=g[0].id, topic_id=g[0].topic_id, mavzu=g[0].mavzu, fan=fan.nom, fan_id=fan.id,
                boshlanish=bosh, tugash=oxir, n=len(g), togri=sum(1 for q in g if q.is_correct),
                vaqt_ortacha=(sum(vaqtlar) / len(vaqtlar)) if vaqtlar else None, holat=holat,
                attempt_idlar=[q.id for q in g], vaqtlar=[q.attempted_at for q in g]))
        runlar.reverse()
        return runlar

    async def get_user_test(self, user_id: int, subject_id, kalit: int) -> Optional[S.Run]:
        return next((r for r in await self.get_user_tests(user_id, subject_id) if r.kalit == kalit), None)

    async def get_test_questions(self, user_id: int, subject_id, run: S.Run) -> list[S.Savol]:
        sid = fan_id(subject_id)
        so = (javoblar(TestAttempt, Test, TA.name_uz_lat, Subtopic.name, sid=sid)
              .outerjoin(MethodType, MethodType.id == Test.method_type_id)
              .outerjoin(Subtopic, Subtopic.id == MethodType.subtopic_id)
              .where(TestAttempt.id.in_(run.attempt_idlar), TestAttempt.user_id == user_id)
              .order_by(TestAttempt.attempted_at, TestAttempt.id))
        return [S.Savol(i, a, t, m, q) for i, (a, t, m, q) in enumerate((await self.s.execute(so)).all(), 1)]

    async def get_attempt_detail(self, user_id: int, subject_id, attempt_id: int,
                                 admin_id: Optional[int] = None) -> Optional[JavobTafsilot]:
        """Savol tafsiloti. Fan mos kelmasa — `FanNomuvofiq` (ekran chizilmaydi)."""
        sid = fan_id(subject_id)
        q = (await self.s.execute(
            select(TestAttempt, Test, TA.subject_id, TQ.subject_id, TA.name_uz_lat, Subtopic.name)
            .select_from(TestAttempt)
            .outerjoin(Test, Test.id == TestAttempt.test_id)
            .outerjoin(TA, TA.id == TestAttempt.topic_id)
            .outerjoin(TQ, TQ.id == Test.topic_id)
            .outerjoin(MethodType, MethodType.id == Test.method_type_id)
            .outerjoin(Subtopic, Subtopic.id == MethodType.subtopic_id)
            .where(TestAttempt.id == attempt_id, TestAttempt.user_id == user_id))).first()
        if q is None:
            return None
        a, t, urinish_fani, savol_fani, mavzu, qism = q
        validate_subject_consistency(sid, urinish_fani, object_type="attempt", object_id=attempt_id,
                                     admin_id=admin_id, user_id=user_id)
        validate_subject_consistency(sid, savol_fani, object_type="question",
                                     object_id=getattr(t, "id", None), admin_id=admin_id, user_id=user_id)
        return JavobTafsilot(await self.subject(sid), a, t, mavzu, qism)

    # ── xatolar ──

    async def get_user_mistakes(self, user_id: int, subject_id, davr: str = "a",
                                limit: int = 10) -> UserXatolar:
        sid = fan_id(subject_id)
        kalit = kesh_kaliti("mistakes", sid, user_id=user_id, davr=davr, limit=limit)
        if (bor := self.kesh.ol(kalit)) is not None:
            return bor
        fan = await self.subject(sid)
        shart = [TestAttempt.user_id == user_id, *_vaqtdan(TestAttempt.attempted_at, S.davr_boshi(davr))]
        xato = TestAttempt.is_correct.is_not(True)
        jami, togri = await self._bir(javoblar(func.count(TestAttempt.id), _togri(), sid=sid).where(*shart))
        soni = func.count(TestAttempt.id)
        mavzular = [(tid, nom, int(n)) for tid, nom, n in (await self.s.execute(
            javoblar(TA.id, TA.name_uz_lat, soni, sid=sid).where(*shart, xato)
            .group_by(TA.id, TA.name_uz_lat).order_by(soni.desc(), TA.id).limit(limit))).all()]
        oxirgi = [XatoQator(*q) for q in (await self.s.execute(
            javoblar(TestAttempt.id, Test.id, TA.id, TA.name_uz_lat, TestAttempt.attempted_at,
                     TestAttempt.selected_option_id, Test.correct_option_id, sid=sid)
            .where(*shart, xato).order_by(TestAttempt.attempted_at.desc(), TestAttempt.id.desc())
            .limit(limit))).all()]
        natija = UserXatolar(fan, user_id, davr, int(jami), int(jami) - int(togri), mavzular, oxirgi)
        self.kesh.qoy(kalit, natija)
        return natija

    async def get_subject_mistakes(self, subject_id, davr: str = "7", limit: int = 10) -> FanXatolar:
        fan = await self.subject(subject_id)
        shart = _vaqtdan(TestAttempt.attempted_at, S.davr_boshi(davr))
        jami, togri, oquvchi = await self._bir(javoblar(
            func.count(TestAttempt.id), _togri(), func.count(distinct(TestAttempt.user_id)), sid=fan.id)
            .where(*shart))
        mavzular = sorted((m for m in await self.get_topic_stats(fan.id, davr) if m.xato),
                          key=lambda m: (-m.xato, m.topic_id))[:limit]
        xato_soni = func.count(TestAttempt.id) - _togri()
        top = [(uid, ism or "—", int(x), int(n)) for uid, ism, x, n in (await self.s.execute(
            javoblar(TestAttempt.user_id, User.first_name, xato_soni, func.count(TestAttempt.id), sid=fan.id)
            .join(User, User.id == TestAttempt.user_id).where(*shart)
            .group_by(TestAttempt.user_id, User.first_name)
            .order_by(xato_soni.desc(), TestAttempt.user_id).limit(limit))).all() if x]
        return FanXatolar(fan, davr, int(oquvchi), int(jami), int(jami) - int(togri), mavzular, top)

    # ── mavzular, savollar, qiyinlik ──

    async def get_topic_stats(self, subject_id, davr: str = "7") -> list[MavzuStat]:
        sid = fan_id(subject_id)
        soni = func.count(TestAttempt.id)
        return [MavzuStat(tid, nom, int(o), int(n), int(t)) for tid, nom, o, n, t in (await self.s.execute(
            javoblar(TA.id, TA.name_uz_lat, func.count(distinct(TestAttempt.user_id)), soni, _togri(), sid=sid)
            .where(*_vaqtdan(TestAttempt.attempted_at, S.davr_boshi(davr)))
            .group_by(TA.id, TA.name_uz_lat).order_by(soni.desc(), TA.id))).all()]

    async def get_weak_topics(self, subject_id, davr: str = "30", min_javob: int = 10,
                              limit: int = 10) -> list[MavzuStat]:
        stat = [m for m in await self.get_topic_stats(subject_id, davr) if m.javob >= min_javob]
        return sorted(stat, key=lambda m: (m.foiz, -m.javob, m.topic_id))[:limit]

    async def get_question_stats(self, subject_id, davr: str = "7", limit: int = 10) -> list[SavolStat]:
        sid = fan_id(subject_id)
        bosh = S.davr_boshi(davr)
        soni = func.count(TestAttempt.id)
        qatorlar = (await self.s.execute(
            javoblar(Test.id, TQ.name_uz_lat, soni, _togri(), func.avg(TestAttempt.time_seconds), sid=sid)
            .where(*_vaqtdan(TestAttempt.attempted_at, bosh))
            .group_by(Test.id, TQ.name_uz_lat)
            .order_by(((soni - _togri()) * 1.0 / soni).desc(), soni.desc(), Test.id).limit(limit))).all()
        idlar = [q[0] for q in qatorlar]
        korish = dict((await self.s.execute(
            select(UserEvent.question_id, func.count(UserEvent.id)).where(
                UserEvent.subject_id == sid, UserEvent.event_type == J.QUESTION_VIEW,
                UserEvent.question_id.in_(idlar or [-1]), UserEvent.source != J.SYNTHETIC,
                *_vaqtdan(UserEvent.event_time, bosh))
            .group_by(UserEvent.question_id))).all())
        return [SavolStat(tid, nom, int(korish.get(tid, 0)), int(n), int(t), float(v) if v is not None else None)
                for tid, nom, n, t, v in qatorlar]

    async def get_difficulty(self, subject_id, davr: str = "30") -> list[tuple[str, int, int]]:
        sid = fan_id(subject_id)
        daraja = daraja_ifodasi()
        bor = {int(k): (int(n), int(t)) for k, n, t in (await self.s.execute(
            javoblar(daraja, func.count(TestAttempt.id), _togri(), sid=sid)
            .where(*_vaqtdan(TestAttempt.attempted_at, S.davr_boshi(davr))).group_by(daraja))).all()}
        return [(nom, *bor.get(k, (0, 0))) for k, nom in DARAJALAR]

    # ── dashboard, funnel, tugmalar, online ──

    async def get_subject_dashboard(self, subject_id, davr: str = "b") -> Dashboard:
        sid = fan_id(subject_id)
        kalit = kesh_kaliti("dashboard", sid, davr=davr)
        if (bor := self.kesh.ol(kalit)) is not None:
            return bor
        fan = await self.subject(sid)
        bosh = S.davr_boshi(davr)
        jami, togri, oquvchi = await self._bir(javoblar(
            func.count(TestAttempt.id), _togri(), func.count(distinct(TestAttempt.user_id)), sid=sid)
            .where(*_vaqtdan(TestAttempt.attempted_at, bosh)))
        runlar = await self._runlar(sid, bosh=bosh)
        tugagan = await self._son(select(func.count(UserEvent.id)).where(
            UserEvent.subject_id == sid, UserEvent.event_type == J.TEST_FINISH,
            UserEvent.source != J.SYNTHETIC, *_vaqtdan(UserEvent.event_time, bosh)))
        mock = await self._son(select(func.count(MockAttempt.id)).join(MockTest, MockTest.id == MockAttempt.mock_id)
                               .where(MockTest.subject_id == sid, MockAttempt.is_finished.is_(True),
                                      *_vaqtdan(MockAttempt.started_at, bosh)))
        natija = Dashboard(fan, davr, int(oquvchi), sum(len(r) for r in runlar.values()), tugagan,
                           int(jami), int(togri), mock, len(await self.get_online(sid)),
                           await self.tracking_start(sid))
        self.kesh.qoy(kalit, natija)
        return natija

    async def get_funnel(self, subject_id, davr: str = "7") -> list[tuple[str, int]]:
        sid = fan_id(subject_id)
        bosh = S.davr_boshi(davr)
        natija = []
        for tur, nom in QADAMLAR:
            if tur == "JAVOB":
                n = await self._son(javoblar(func.count(distinct(TestAttempt.user_id)), sid=sid)
                                    .where(*_vaqtdan(TestAttempt.attempted_at, bosh)))
            else:
                n = await self._son(select(func.count(distinct(UserEvent.user_id))).where(
                    UserEvent.subject_id == sid, UserEvent.event_type == tur,
                    UserEvent.source != J.SYNTHETIC, *_vaqtdan(UserEvent.event_time, bosh)))
            natija.append((nom, n))
        return natija

    async def get_button_matrix(self, subject_id, davr: str = "7", limit: int = 15) -> list[tuple[str, int, int]]:
        sid = fan_id(subject_id)
        soni = func.count(UserEvent.id)
        return [(t, int(n), int(u)) for t, n, u in (await self.s.execute(
            select(UserEvent.button_text, soni, func.count(distinct(UserEvent.user_id))).where(
                UserEvent.subject_id == sid, UserEvent.button_text.is_not(None),
                UserEvent.source != J.SYNTHETIC, *_vaqtdan(UserEvent.event_time, S.davr_boshi(davr)))
            .group_by(UserEvent.button_text).order_by(soni.desc(), UserEvent.button_text).limit(limit))).all()]

    async def get_online(self, subject_id, offset: int = 0, limit: Optional[int] = None) -> list[S.OnlineQator]:
        """Joriy fani shu bo'lgan online o'quvchilar.

        Joriy fan = OXIRGI hodisaning fani. Oxirgi hodisa neytral bo'lsa
        (Fanlar menyusi, Start) — fan yo'q: o'quvchi hech bir fan ro'yxatida emas.
        """
        sid = fan_id(subject_id)
        oxirgi = (select(UserEvent.user_id, func.max(UserEvent.id).label("eid"))
                  .where(UserEvent.event_time >= datetime.utcnow() - S.ONLINE,
                         UserEvent.source != J.SYNTHETIC)
                  .group_by(UserEvent.user_id).subquery())
        so = (select(UserEvent, User.first_name, User.tg_username, Topic.name_uz_lat)
              .join(oxirgi, UserEvent.id == oxirgi.c.eid)
              .join(User, User.id == UserEvent.user_id)
              .outerjoin(Topic, Topic.id == UserEvent.topic_id)
              .where(UserEvent.subject_id == sid)
              .order_by(UserEvent.event_time.desc(), UserEvent.id.desc()).offset(offset))
        if limit is not None:
            so = so.limit(limit)
        fan = await self.subject(sid)
        return [S.OnlineQator(e.user_id, ism or "—", un, fan.nom, mavzu, e.screen, S.oxirgi_harakat(e), e.event_time)
                for e, ism, un, mavzu in (await self.s.execute(so)).all()]

    async def get_current_subject(self, user_id: int) -> Optional[int]:
        return (await self.s.execute(select(UserEvent.subject_id).where(
            UserEvent.user_id == user_id, UserEvent.source != J.SYNTHETIC)
            .order_by(UserEvent.event_time.desc(), UserEvent.id.desc()).limit(1))).scalar()

    # ── o'quvchilar ──

    async def get_subject_users(self, subject_id, offset: int = 0, limit: int = 8) -> tuple[list, int]:
        sid = fan_id(subject_id)
        # `Row.t` / `Row.n` — SQLAlchemy'ning o'z xossalari: yorliq ular bilan to'qnashmasin.
        sub = javoblar(TestAttempt.user_id.label("uid"), func.count(TestAttempt.id).label("javob_soni"),
                       _togri().label("togri_soni"), func.max(TestAttempt.attempted_at).label("oxirgi"), sid=sid) \
            .group_by(TestAttempt.user_id).subquery()
        jami = await self._son(select(func.count()).select_from(sub))
        qatorlar = (await self.s.execute(
            select(sub.c.uid, User.first_name, User.tg_username, sub.c.javob_soni, sub.c.togri_soni, sub.c.oxirgi)
            .join(User, User.id == sub.c.uid).order_by(sub.c.oxirgi.desc(), sub.c.uid)
            .offset(offset).limit(limit))).all()
        return list(qatorlar), jami

    async def get_user_card(self, user_id: int, subject_id) -> Optional[FanKarta]:
        fan = await self.subject(subject_id)
        user = await self.s.get(User, user_id)
        if user is None:
            return None
        vaqt = func.coalesce(func.sum(case((TestAttempt.time_seconds > VAQT_CHEGARA, VAQT_CHEGARA),
                                           else_=func.coalesce(TestAttempt.time_seconds, 0))), 0)
        jami, togri, soniya, oxirgi = await self._bir(javoblar(
            func.count(TestAttempt.id), _togri(), vaqt, func.max(TestAttempt.attempted_at), sid=fan.id)
            .where(TestAttempt.user_id == user_id))
        runlar = (await self._runlar(fan.id, uid=user_id)).get(user_id, [])
        mock = await self._son(select(func.count(MockAttempt.id)).join(MockTest, MockTest.id == MockAttempt.mock_id)
                               .where(MockAttempt.user_id == user_id, MockTest.subject_id == fan.id,
                                      MockAttempt.is_finished.is_(True)))
        progress = await self.get_user_progress(user_id, fan.id)
        return FanKarta(fan, user, len(runlar), int(jami), int(togri), mock,
                        await self.get_user_weak_topics(user_id, fan.id),
                        sum(1 for p in progress if p.mastered), len(progress), int(soniya), oxirgi)

    async def get_user_topics(self, user_id: int, subject_id) -> list[MavzuStat]:
        sid = fan_id(subject_id)
        soni = func.count(TestAttempt.id)
        return [MavzuStat(tid, nom, 1, int(n), int(t)) for tid, nom, n, t in (await self.s.execute(
            javoblar(TA.id, TA.name_uz_lat, soni, _togri(), sid=sid).where(TestAttempt.user_id == user_id)
            .group_by(TA.id, TA.name_uz_lat).order_by(soni.desc(), TA.id))).all()]

    async def get_user_progress(self, user_id: int, subject_id) -> list[MavzuHolat]:
        sid = fan_id(subject_id)
        return [MavzuHolat(p.topic_id, nom, p.total_attempts or 0, p.correct_attempts or 0,
                           p.accuracy_percent or 0, bool(p.mastered), p.last_attempt_at)
                for p, nom in (await self.s.execute(
                    select(UserTopicProgress, Topic.name_uz_lat)
                    .join(Topic, Topic.id == UserTopicProgress.topic_id)
                    .where(UserTopicProgress.user_id == user_id, Topic.subject_id == sid)
                    .order_by(Topic.order, Topic.id))).all()]

    async def get_user_weak_topics(self, user_id: int, subject_id, min_urinish: int = 5,
                                   limit: int = 5) -> list[MavzuHolat]:
        stat = [p for p in await self.get_user_progress(user_id, subject_id)
                if not p.mastered and p.jami >= min_urinish]
        return sorted(stat, key=lambda p: (p.foiz, -p.jami, p.topic_id))[:limit]

    async def get_user_study_time(self, user_id: int, subject_id) -> int:
        karta = await self.get_user_card(user_id, subject_id)
        return karta.sarflangan_soniya if karta else 0

    async def get_subject_journey(self, user_id: int, subject_id, sahifa: int = 0,
                                  chegara: int = 60) -> tuple[Optional[UserSession], list, int]:
        """Faqat shu fan hodisalari (neytral va boshqa fan hodisalari ko'rinmaydi)."""
        fan = await self.subject(subject_id)
        sessiyalar = select(distinct(UserEvent.session_id)).where(
            UserEvent.user_id == user_id, UserEvent.subject_id == fan.id, UserEvent.session_id.is_not(None))
        jami = await self._son(select(func.count()).select_from(sessiyalar.subquery()))
        sessiya = (await self.s.execute(select(UserSession).where(UserSession.session_id.in_(sessiyalar))
                                        .order_by(UserSession.started_at.desc()).offset(sahifa).limit(1))
                   ).scalar_one_or_none()
        if sessiya is None:
            return None, [], jami
        qatorlar = (await self.s.execute(
            select(UserEvent, Topic.name_uz_lat).outerjoin(Topic, Topic.id == UserEvent.topic_id)
            .where(UserEvent.session_id == sessiya.session_id, UserEvent.subject_id == fan.id)
            .order_by(UserEvent.event_time, UserEvent.id).limit(chegara))).all()
        return sessiya, [S.Hodisa(e, fan.nom, m) for e, m in qatorlar], jami

    # ── mock va progress ──

    @staticmethod
    def _mock_natija(a: MockAttempt, nom: str) -> MockNatija:
        return MockNatija(a.id, a.mock_id, nom, a.ball or 0.0, a.max_ball or 0.0, a.percent or 0.0,
                          a.correct_count or 0, a.wrong_count or 0, a.blank_count or 0, bool(a.is_finished),
                          a.level, a.started_at)

    async def get_user_mock_results(self, user_id: int, subject_id) -> list[MockNatija]:
        sid = fan_id(subject_id)
        return [self._mock_natija(a, nom) for a, nom in (await self.s.execute(
            select(MockAttempt, MockTest.name).join(MockTest, MockTest.id == MockAttempt.mock_id)
            .where(MockAttempt.user_id == user_id, MockTest.subject_id == sid)
            .order_by(MockAttempt.started_at.desc(), MockAttempt.id.desc()))).all()]

    async def get_mock_detail(self, user_id: int, subject_id, attempt_id: int,
                              admin_id: Optional[int] = None) -> Optional[MockTafsilot]:
        sid = fan_id(subject_id)
        q = (await self.s.execute(select(MockAttempt, MockTest).outerjoin(MockTest, MockTest.id == MockAttempt.mock_id)
                                  .where(MockAttempt.id == attempt_id, MockAttempt.user_id == user_id))).first()
        if q is None:
            return None
        a, mock = q
        validate_subject_consistency(sid, getattr(mock, "subject_id", None), object_type="mock_attempt",
                                     object_id=attempt_id, admin_id=admin_id, user_id=user_id)
        bosh = case((func.trim(func.coalesce(MockAnswer.answer_raw, "")) == "", 1), else_=0)
        togri = case((MockAnswer.is_correct.is_(True), 1), else_=0)
        qismlar = [(qism or "—", int(t), int(n) - int(t) - int(b), int(b)) for qism, t, n, b in (await self.s.execute(
            select(MockAnswer.part, func.sum(togri), func.count(MockAnswer.id), func.sum(bosh))
            .where(MockAnswer.attempt_id == a.id).group_by(MockAnswer.part).order_by(MockAnswer.part))).all()]
        return MockTafsilot(self._mock_natija(a, mock.name), await self.subject(sid), qismlar)

    async def get_mock_results(self, subject_id, davr: str = "30") -> list[tuple]:
        """[(mock_id, nom, yakunlangan, o'quvchi, o'rtacha %)] — faqat shu fan mocklari."""
        sid = fan_id(subject_id)
        return [(mid, nom, int(n), int(u), round(float(p or 0), 1)) for mid, nom, n, u, p in (await self.s.execute(
            select(MockTest.id, MockTest.name, func.count(MockAttempt.id), func.count(distinct(MockAttempt.user_id)),
                   func.avg(MockAttempt.percent))
            .join(MockAttempt, MockAttempt.mock_id == MockTest.id)
            .where(MockTest.subject_id == sid, MockAttempt.is_finished.is_(True),
                   *_vaqtdan(MockAttempt.started_at, S.davr_boshi(davr)))
            .group_by(MockTest.id, MockTest.name).order_by(func.count(MockAttempt.id).desc()))).all()]

    async def get_progress(self, subject_id) -> dict:
        sid = fan_id(subject_id)
        oquvchi, mavzu, ozl, jami, togri = await self._bir(
            select(func.count(distinct(UserTopicProgress.user_id)), func.count(),
                   func.coalesce(func.sum(case((UserTopicProgress.mastered.is_(True), 1), else_=0)), 0),
                   func.coalesce(func.sum(UserTopicProgress.total_attempts), 0),
                   func.coalesce(func.sum(UserTopicProgress.correct_attempts), 0))
            .select_from(UserTopicProgress).join(Topic, Topic.id == UserTopicProgress.topic_id)
            .where(Topic.subject_id == sid))
        return {"oquvchi": int(oquvchi), "mavzu_holat": int(mavzu), "ozlashtirilgan": int(ozl),
                "accuracy": ulush(int(togri), int(jami))}

    # ── barcha fanlar: faqat kesimda ──

    async def get_global_summary(self, ruxsatli: Optional[set], davr: str = "7") -> list[FanQisqa]:
        bosh = S.davr_boshi(davr)
        natija = []
        for fan in await self.subjects(ruxsatli):
            jami, togri, oquvchi = await self._bir(javoblar(
                func.count(TestAttempt.id), _togri(), func.count(distinct(TestAttempt.user_id)), sid=fan.id)
                .where(*_vaqtdan(TestAttempt.attempted_at, bosh)))
            mock = await self._son(select(func.count(MockAttempt.id)).join(MockTest, MockTest.id == MockAttempt.mock_id)
                                   .where(MockTest.subject_id == fan.id, MockAttempt.is_finished.is_(True),
                                          *_vaqtdan(MockAttempt.started_at, bosh)))
            natija.append(FanQisqa(fan, int(oquvchi), int(jami), int(togri), mock))
        return natija


# ── audit (faqat o'qiydi) ─────────────────────────────────────────

_AKADEMIK_ROYXAT = ", ".join(f"'{t}'" for t in sorted(J.AKADEMIK))

AUDIT_SQL = {
    "questions_mismatched":
        "select count(*) from tests t join method_types m on m.id = t.method_type_id "
        "join topics a on a.id = t.topic_id join topics b on b.id = m.topic_id where a.subject_id != b.subject_id",
    "questions_subject_unknown":
        "select count(*) from tests t left join topics tp on tp.id = t.topic_id "
        "left join subjects s on s.id = tp.subject_id where s.id is null",
    "attempts_mismatched":
        "select count(*) from test_attempts x join tests t on t.id = x.test_id "
        "join topics a on a.id = x.topic_id join topics q on q.id = t.topic_id where a.subject_id != q.subject_id",
    "attempts_topic_drift_same_subject":
        "select count(*) from test_attempts x join tests t on t.id = x.test_id "
        "join topics a on a.id = x.topic_id join topics q on q.id = t.topic_id "
        "where x.topic_id != t.topic_id and a.subject_id = q.subject_id",
    "attempts_subject_unknown":
        "select count(*) from test_attempts x left join tests t on t.id = x.test_id "
        "left join topics a on a.id = x.topic_id left join subjects s on s.id = a.subject_id "
        "where t.id is null or s.id is null",
    "answers_mismatched":
        "select count(*) from attempt_errors e join test_attempts x on x.id = e.attempt_id "
        "join topics a on a.id = x.topic_id where e.subject_id != a.subject_id",
    "progress_subject_unknown":
        "select count(*) from user_topic_progress p left join topics tp on tp.id = p.topic_id "
        "left join subjects s on s.id = tp.subject_id where s.id is null",
    "mock_mismatched":
        "select count(*) from mock_attempts a left join mock_tests m on m.id = a.mock_id "
        "left join subjects s on s.id = m.subject_id where s.id is null",
    "events_missing_subject":
        f"select count(*) from user_events where subject_id is null and event_type in ({_AKADEMIK_ROYXAT})",
    "events_subject_mismatch":
        "select count(*) from user_events e join topics tp on tp.id = e.topic_id "
        "where e.subject_id is not null and e.subject_id != tp.subject_id",
}


async def integrity_audit(session) -> dict[str, Optional[int]]:
    """Har tekshiruv soni; jadval yo'q bo'lsa `None`. Hech narsa tuzatilmaydi."""
    natija: dict[str, Optional[int]] = {}
    for nom, sql in AUDIT_SQL.items():
        try:
            natija[nom] = int((await session.execute(text(sql))).scalar() or 0)
        except Exception:
            await session.rollback()
            natija[nom] = None
    return natija


LEGACY_KALITLAR = ("questions_subject_unknown", "attempts_subject_unknown", "progress_subject_unknown",
                   "mock_mismatched", "events_missing_subject")
