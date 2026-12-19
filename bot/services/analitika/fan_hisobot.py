# -*- coding: utf-8 -*-
"""Fan hisobotlari — akademik qism: kun hisoboti, qahramon, o'sish, usta, reyting, xavf, alert.

KALIT: admin + rol + fan + davr. Har funksiya BITTA fan oladi va faqat
`fan_xizmati.javoblar()` orqali o'qiydi — urinish mavzusi ham, savol
mavzusi ham shu fanda bo'lgan javoblar. Ikki fan bitta natijaga
qo'shilmaydi: Matematika bali Tarix reytingiga kirmaydi, bir o'quvchi
bir kunda bir nechta fanda qahramon bo'lishi mumkin.

BALL: har TO'G'RI javob uchun savol darajasi (1 juda oson … 5 juda qiyin).
STREAK: shu fanda javob berilgan ketma-ket kunlar (Toshkent sanasi) —
global `users.streak` emas, u barcha fanlarni qo'shadi.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, time as dtime, timedelta
from typing import Optional

from sqlalchemy import case, func, select

from bot.config import settings
from bot.database import Test, TestAttempt, User
from bot.mock_models import MockAttempt, MockTest
from bot.services.analitika import sorov as S
from bot.services.analitika.fan_doirasi import fan_id
from bot.services.analitika.fan_xizmati import TA, AnalyticsService, Fan, daraja_ifodasi, javoblar, ulush

DAVR_KODI = {"daily": "b", "weekly": "7", "monthly": "30", "all": "a"}
DAVR_NOMI = {"daily": "BUGUN", "weekly": "7 KUN", "monthly": "30 KUN", "all": "BARCHA VAQT"}
MIN_JAVOB = {"daily": 10, "weekly": 20, "monthly": 30, "all": 30}
QIYIN = 4
JUDA_QIYIN = 5
ALERT_SAVOL_MIN, ALERT_SAVOL_XATO = 10, 80.0
ALERT_MAVZU_MIN, ALERT_MAVZU_FOIZ = 20, 30.0


@dataclass(frozen=True)
class Davr:
    tur: str
    bosh: Optional[datetime]
    oxir: datetime

    @property
    def kod(self) -> str:
        return DAVR_KODI[self.tur]

    def oldingi(self) -> Optional["Davr"]:
        if self.bosh is None:
            return None
        return Davr(self.tur, self.bosh - (self.oxir - self.bosh), self.bosh)


def davr_ol(tur: str, hozir: Optional[datetime] = None) -> Davr:
    if tur not in DAVR_KODI:
        raise ValueError(tur)
    hozir = hozir or datetime.utcnow()
    bugun0 = datetime.combine((hozir + S.TZ).date(), dtime.min) - S.TZ
    bosh = {"daily": bugun0, "weekly": bugun0 - timedelta(days=6),
            "monthly": bugun0 - timedelta(days=29), "all": None}[tur]
    return Davr(tur, bosh, hozir)


def _oraliq(ustun, bosh: Optional[datetime], oxir: datetime) -> list:
    return ([ustun >= bosh] if bosh else []) + [ustun < oxir]


@dataclass
class OquvchiStat:
    user_id: int
    ism: str
    javob: int
    togri: int
    qiyin_urinish: int
    qiyin_togri: int
    juda_qiyin_urinish: int
    juda_qiyin_togri: int
    ball: int
    osish_pp: Optional[float] = None
    streak: int = 0
    tugatgan_test: int = 0

    @property
    def accuracy(self) -> Optional[float]:
        return ulush(self.togri, self.javob)


async def oquvchi_statlari(s, subject_id, bosh: Optional[datetime], oxir: datetime) -> dict[int, OquvchiStat]:
    sid = fan_id(subject_id)
    d = daraja_ifodasi()
    ok = TestAttempt.is_correct.is_(True)
    yig = lambda shart: func.coalesce(func.sum(case((shart, 1), else_=0)), 0)  # noqa: E731
    so = (javoblar(TestAttempt.user_id, User.first_name, func.count(TestAttempt.id), yig(ok),
                   yig(d == QIYIN), yig(ok & (d == QIYIN)), yig(d == JUDA_QIYIN), yig(ok & (d == JUDA_QIYIN)),
                   # ball: bayroq o'chiq — to'g'ri javoblar soni; yoqilgan — daraja (1–5) yig'indisi
                   func.coalesce(func.sum(case((ok, d), else_=0)), 0) if settings.DIFFICULTY_SCORING_ENABLED
                   else yig(ok), sid=sid)
          .join(User, User.id == TestAttempt.user_id)
          .where(*_oraliq(TestAttempt.attempted_at, bosh, oxir))
          .group_by(TestAttempt.user_id, User.first_name))
    return {q[0]: OquvchiStat(q[0], q[1] or "—", *(int(x) for x in q[2:]))
            for q in (await s.execute(so)).all()}


async def fan_streak(s, subject_id, user_idlar: list[int], oxir: datetime) -> dict[int, int]:
    """Shu fanda ketma-ket faol kunlar (oxirgi faol kun bugun yoki kecha bo'lsa)."""
    sid = fan_id(subject_id)
    if not user_idlar:
        return {}
    qatorlar = (await s.execute(
        javoblar(TestAttempt.user_id, TestAttempt.attempted_at, sid=sid)
        .where(TestAttempt.user_id.in_(user_idlar), TestAttempt.attempted_at < oxir,
               TestAttempt.attempted_at >= oxir - timedelta(days=120)))).all()
    kunlar: dict[int, set[date]] = defaultdict(set)
    for uid, vaqt in qatorlar:
        kunlar[uid].add((vaqt + S.TZ).date())
    bugun = (oxir + S.TZ).date()
    natija = {}
    for uid in user_idlar:
        k = kunlar.get(uid, set())
        joriy = bugun if bugun in k else bugun - timedelta(days=1)
        n = 0
        while joriy in k:
            n += 1
            joriy -= timedelta(days=1)
        natija[uid] = n
    return natija


@dataclass
class Qahramon:
    stat: OquvchiStat
    sabablar: list


@dataclass
class AkademikHisobot:
    fan: Fan
    davr: Davr
    faol: int
    test_boshlangan: int
    test_tugagan: int
    javob: int
    togri: int
    qiyin_ishlangan: int
    qiyin_togri: int
    qiyin_mavzular: list = field(default_factory=list)     # [MavzuStat]
    eng_xato_savol: Optional[object] = None                 # SavolStat
    qahramon: Optional[Qahramon] = None
    osish: Optional[OquvchiStat] = None
    usta: Optional[OquvchiStat] = None
    top: list = field(default_factory=list)                 # [OquvchiStat]

    @property
    def accuracy(self) -> Optional[float]:
        return ulush(self.togri, self.javob)

    @property
    def bosh(self) -> bool:
        return self.javob == 0


def reyting_tartibi(x: OquvchiStat):
    return (-x.ball, -(x.accuracy or 0), -x.javob, x.user_id)


async def reyting(s, subject_id, davr: Davr, limit: int = 10) -> list[OquvchiStat]:
    stat = await oquvchi_statlari(s, subject_id, davr.bosh, davr.oxir)
    return sorted(stat.values(), key=reyting_tartibi)[:limit]


async def akademik_hisobot(s, subject_id, davr: Davr) -> AkademikHisobot:
    svc = AnalyticsService(s)
    fan = await svc.subject(subject_id)
    dash = await svc.get_subject_dashboard(fan.id, davr.kod)
    stat = await oquvchi_statlari(s, fan.id, davr.bosh, davr.oxir)
    hisobot = AkademikHisobot(
        fan=fan, davr=davr, faol=dash.faol_oquvchi, test_boshlangan=dash.test_boshlangan,
        test_tugagan=dash.test_tugagan, javob=dash.savollar, togri=dash.togri,
        qiyin_ishlangan=sum(x.qiyin_urinish + x.juda_qiyin_urinish for x in stat.values()),
        qiyin_togri=sum(x.qiyin_togri + x.juda_qiyin_togri for x in stat.values()))
    if hisobot.bosh:
        return hisobot
    hisobot.qiyin_mavzular = await svc.get_weak_topics(fan.id, davr.kod, min_javob=5, limit=3)
    savollar = [q for q in await svc.get_question_stats(fan.id, davr.kod, limit=5) if q.javob >= 3]
    hisobot.eng_xato_savol = savollar[0] if savollar else None

    oldingi = davr.oldingi()
    if oldingi:
        eski = await oquvchi_statlari(s, fan.id, oldingi.bosh, oldingi.oxir)
        chegara = MIN_JAVOB[davr.tur]
        for uid, x in stat.items():
            e = eski.get(uid)
            if e and x.javob >= chegara and e.javob >= chegara:
                x.osish_pp = round((x.accuracy or 0) - (e.accuracy or 0), 1)
    streak = await fan_streak(s, fan.id, list(stat), davr.oxir)
    tugatgan = await _tugatgan_testlar(s, fan.id, davr)
    for uid, x in stat.items():
        x.streak = streak.get(uid, 0)
        x.tugatgan_test = tugatgan.get(uid, 0)

    nomzod = [x for x in stat.values() if x.javob >= MIN_JAVOB[davr.tur]]
    if nomzod:
        eng = min(nomzod, key=reyting_tartibi)
        hisobot.qahramon = Qahramon(eng, qahramon_sabablari(eng))
    osganlar = [x for x in stat.values() if (x.osish_pp or 0) > 0]
    hisobot.osish = max(osganlar, key=lambda x: (x.osish_pp, x.javob, -x.user_id)) if osganlar else None
    ustalar = [x for x in stat.values() if x.qiyin_togri + x.juda_qiyin_togri >= 3] \
        if settings.DIFFICULTY_SCORING_ENABLED else []
    hisobot.usta = max(ustalar, key=lambda x: (x.qiyin_togri + x.juda_qiyin_togri,
                                               ulush(x.qiyin_togri + x.juda_qiyin_togri,
                                                    x.qiyin_urinish + x.juda_qiyin_urinish) or 0,
                                               -x.user_id)) if ustalar else None
    hisobot.top = sorted(stat.values(), key=reyting_tartibi)[:10]
    return hisobot


def qahramon_sabablari(x: OquvchiStat) -> list[str]:
    sabab = [f"{x.accuracy:.0f}% accuracy ({x.togri}/{x.javob})", f"{x.ball} ball"]
    if settings.DIFFICULTY_SCORING_ENABLED and x.qiyin_togri:
        sabab.append(f"{x.qiyin_togri} Qiyin correct")
    if settings.DIFFICULTY_SCORING_ENABLED and x.juda_qiyin_togri:
        sabab.append(f"{x.juda_qiyin_togri} Juda qiyin correct")
    if x.osish_pp is not None:
        sabab.append(f"{x.osish_pp:+.0f} pp improvement")
    if x.streak:
        sabab.append(f"{x.streak} day streak")
    if x.tugatgan_test:
        sabab.append(f"{x.tugatgan_test} ta test tugatgan")
    return sabab


async def _tugatgan_testlar(s, sid: int, davr: Davr) -> dict[int, int]:
    from bot.models_analitika import UserEvent
    from bot.services.analitika import jurnal as J

    return dict((await s.execute(
        select(UserEvent.user_id, func.count(UserEvent.id)).where(
            UserEvent.subject_id == sid, UserEvent.event_type == J.TEST_FINISH, UserEvent.source != J.SYNTHETIC,
            *_oraliq(UserEvent.event_time, davr.bosh, davr.oxir))
        .group_by(UserEvent.user_id))).all())


# ── xavf va alertlar ──────────────────────────────────────────────

@dataclass
class Xavf:
    user_id: int
    ism: str
    sabablar: list


async def xavfli_oquvchilar(s, subject_id, hozir: Optional[datetime] = None, limit: int = 10) -> list[Xavf]:
    """Faqat shu fan: 7 kun faol emas · 3 past natija · aniqlik pasaymoqda · mock pasaymoqda."""
    sid = fan_id(subject_id)
    hozir = hozir or datetime.utcnow()
    svc = AnalyticsService(s)
    sabab: dict[int, list] = defaultdict(list)
    ism: dict[int, str] = {}
    for uid, nom, oxirgi in (await s.execute(
            javoblar(TestAttempt.user_id, User.first_name, func.max(TestAttempt.attempted_at), sid=sid)
            .join(User, User.id == TestAttempt.user_id)
            .where(TestAttempt.attempted_at >= hozir - timedelta(days=30))
            .group_by(TestAttempt.user_id, User.first_name))).all():
        ism[uid] = nom or "—"
        if oxirgi < hozir - timedelta(days=7):
            sabab[uid].append(f"{(hozir - oxirgi).days} kun faol emas")
    for uid, guruhlar in (await svc._runlar(sid, bosh=hozir - timedelta(days=30))).items():
        oxirgi3 = guruhlar[-3:]
        if len(oxirgi3) == 3 and all(sum(1 for q in g if q.is_correct) * 2 < len(g) for g in oxirgi3):
            sabab[uid].append("ketma-ket 3 past natija (<50%)")
    hozirgi = await oquvchi_statlari(s, sid, hozir - timedelta(days=7), hozir)
    oldin = await oquvchi_statlari(s, sid, hozir - timedelta(days=14), hozir - timedelta(days=7))
    for uid, x in hozirgi.items():
        e = oldin.get(uid)
        if e and x.javob >= 10 and e.javob >= 10 and (e.accuracy or 0) - (x.accuracy or 0) >= 15:
            sabab[uid].append(f"aniqlik pasaymoqda {x.accuracy - e.accuracy:+.0f} pp")
    mocklar: dict[int, list] = defaultdict(list)
    for uid, foiz_, _ in (await s.execute(
            select(MockAttempt.user_id, MockAttempt.percent, MockAttempt.started_at)
            .join(MockTest, MockTest.id == MockAttempt.mock_id)
            .where(MockTest.subject_id == sid, MockAttempt.is_finished.is_(True))
            .order_by(MockAttempt.user_id, MockAttempt.started_at))).all():
        mocklar[uid].append(foiz_ or 0)
    for uid, qator in mocklar.items():
        if len(qator) >= 2 and qator[-2] - qator[-1] >= 10:
            sabab[uid].append(f"mock pasaymoqda {qator[-1] - qator[-2]:+.0f} pp")
    if not sabab:
        return []
    for uid, nom in (await s.execute(select(User.id, User.first_name).where(
            User.id.in_([u for u in sabab if u not in ism])))).all():
        ism[uid] = nom or "—"
    return sorted((Xavf(uid, ism.get(uid, "—"), q) for uid, q in sabab.items()),
                  key=lambda x: (-len(x.sabablar), x.user_id))[:limit]


async def ogohlantirishlar(s, subject_id, davr: Davr) -> list[str]:
    """«savol #123 — 82% xato», «mavzu X — accuracy 29%». Faqat shu fan."""
    sid = fan_id(subject_id)
    soni = func.count(TestAttempt.id)
    togri = func.coalesce(func.sum(case((TestAttempt.is_correct.is_(True), 1), else_=0)), 0)
    natija = []
    for tid, n, t in (await s.execute(
            javoblar(Test.id, soni, togri, sid=sid).where(*_oraliq(TestAttempt.attempted_at, davr.bosh, davr.oxir))
            .group_by(Test.id).having(soni >= ALERT_SAVOL_MIN).order_by(Test.id))).all():
        xato = 100 * (n - t) / n
        if xato >= ALERT_SAVOL_XATO:
            natija.append(f"savol #{tid} — {xato:.0f}% xato ({n - t}/{n})")
    for m in await AnalyticsService(s).get_topic_stats(sid, davr.kod):
        if m.javob >= ALERT_MAVZU_MIN and (m.foiz or 0) < ALERT_MAVZU_FOIZ:
            natija.append(f"mavzu «{m.nom}» #{m.topic_id} — accuracy {m.foiz:.0f}%")
    return natija
