# -*- coding: utf-8 -*-
"""O'quv faolligi — «bugun o'qidimi», odatiy o'qish vaqti, sessiya, javob vaqti.

IKKI XIL VAQT (`users` jadvalida):

    last_active_at    botga har qanday murojaat (menyu, sozlama, /start).
    last_learning_at  faqat O'QUV harakati: mavzu, nazariya, video, test,
                      javob, takror, xatolar ustida mashq, Mini App'dagi
                      shu harakatlar.

Bot o'zi yuborgan eslatma hech biriga tegmaydi: chiquvchi xabar
middleware'dan o'tmaydi. `/start` yoki sozlama ochish «o'qidi» emas.

MANBALAR BIRLASHADI. «Bugun o'qidimi» faqat hodisalar jurnaliga
(`USER_EVENTS_ENABLED`) tayanmaydi — bayroq o'chiq bo'lsa ham
`test_attempts` va `users.last_learning_at` ishlaydi:

    users.last_learning_at  ∪  test_attempts.attempted_at  ∪  user_events (o'quv turlari)

Fan bo'yicha so'ralsa `last_learning_at` ishlatilmaydi (unda fan yo'q).

ODATIY VAQT — ochiq qoida, ML emas. Oxirgi 14 kunda o'qish
sessiyalari (30 daqiqa tanaffus bilan ajratilgan) qaysi kun
bo'lagida boshlangani sanaladi. Kamida 4 xil kunda kuzatilgan va shu
kunlarning kamida yarmida takrorlangan bo'lak — odatiy. Aks holda
`None`: 1–2 kunlik ma'lumotdan «odatiy vaqt 20:17» yasalmaydi.
"""
from __future__ import annotations

import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Iterable, Optional

from sqlalchemy import func, select, text, update

TZ = timedelta(hours=5)                 # Toshkent — loyihadagi boshqa jadvallar bilan bir xil
SESSIYA_TANAFFUS = timedelta(minutes=30)
BELGI_ORALIQ = 60.0                     # bitta foydalanuvchi uchun UPDATE soniyada bir martadan ko'p emas

# Kun bo'laklari (mahalliy soat, [bosh, oxir)). «night» eslatma uchun hech qachon tanlanmaydi.
BOLAKLAR = (("night", 0, 6), ("morning", 6, 12), ("afternoon", 12, 17),
            ("evening", 17, 21), ("late_evening", 21, 24))
ESLATMA_BOLAKLARI = ("morning", "afternoon", "evening", "late_evening")

ODATIY_MIN_KUN = 4
ODATIY_ULUSH = 0.5
ODATIY_KUZATUV_KUN = 14

_belgilangan: dict[tuple[int, bool], float] = {}


# ── Sana yordamchilari ────────────────────────────────────────────

def mahalliy(vaqt_utc: datetime) -> datetime:
    return vaqt_utc + TZ


def kun_boshi_utc(hozir_utc: datetime) -> datetime:
    """Shu mahalliy kunning boshi, UTC da."""
    m = mahalliy(hozir_utc)
    return m.replace(hour=0, minute=0, second=0, microsecond=0) - TZ


def kun_bolagi(vaqt_utc: datetime) -> str:
    soat = mahalliy(vaqt_utc).hour
    for nom, bosh, oxir in BOLAKLAR:
        if bosh <= soat < oxir:
            return nom
    return "night"


# ── Belgilash (yozuv) ─────────────────────────────────────────────

async def belgila(session, user_id: int, *, oquv: bool, hozir: Optional[datetime] = None,
                  commit: bool = True) -> bool:
    """`last_active_at` (va o'quv bo'lsa `last_learning_at`) ni yangilaydi.

    Xotirada soniyalik cheklov bor: har callback uchun UPDATE qilinmaydi.
    Qaytaradi: bazaga yozildimi.
    """
    if not user_id:
        return False
    kalit = (int(user_id), bool(oquv))
    hozir_m = time.monotonic()
    if hozir_m - _belgilangan.get(kalit, -1e9) < BELGI_ORALIQ:
        return False
    from bot.database import User

    vaqt = hozir or datetime.utcnow()
    qiymat = {"last_active_at": vaqt}
    if oquv:
        qiymat["last_learning_at"] = vaqt
    await session.execute(update(User).where(User.id == int(user_id)).values(**qiymat)
                          .execution_options(synchronize_session=False))
    if commit:
        await session.commit()
    if len(_belgilangan) > 50000:
        _belgilangan.clear()
    _belgilangan[kalit] = hozir_m
    return True


def keshni_tozala() -> None:
    _belgilangan.clear()


# ── O'qish vaqtlari (o'qish) ──────────────────────────────────────

def _oquv_turlari() -> tuple:
    from bot.services.analitika import jurnal as J

    return tuple(sorted(J.OQUV_FAOLLIK))


async def hodisalar_bormi(session) -> bool:
    """`user_events` bu bazada bormi? Analitika jadvallari ko'chirma bilan
    keladi — eski nusxada (va ba'zi test bazalarida) ular yo'q. Yo'q jadvalga
    so'rov yuborilsa tranzaksiya buziladi, shuning uchun oldin tekshiramiz."""
    nom = (await session.execute(text(
        "select name from sqlite_master where type='table' and name='user_events'"))).first()
    return nom is not None


async def oxirgi_oqish(session, user_id: int, subject_id: Optional[int] = None
                       ) -> Optional[datetime]:
    """Oxirgi o'quv harakati (UTC). Fan berilsa — faqat shu fanda."""
    from bot.database import TestAttempt, Topic, User
    from bot.models_analitika import UserEvent

    nomzodlar: list[datetime] = []
    urinish = select(func.max(TestAttempt.attempted_at)).where(TestAttempt.user_id == user_id)
    hodisa = select(func.max(UserEvent.event_time)).where(
        UserEvent.user_id == user_id, UserEvent.event_type.in_(_oquv_turlari()))
    if subject_id is not None:
        urinish = urinish.join(Topic, Topic.id == TestAttempt.topic_id).where(
            Topic.subject_id == subject_id)
        hodisa = hodisa.where(UserEvent.subject_id == subject_id)
    else:
        u = (await session.execute(select(User.last_learning_at).where(User.id == user_id))).scalar()
        nomzodlar.append(u)
    nomzodlar.append((await session.execute(urinish)).scalar())
    if await hodisalar_bormi(session):
        nomzodlar.append((await session.execute(hodisa)).scalar())
    nomzodlar = [x for x in nomzodlar if x is not None]
    return max(nomzodlar) if nomzodlar else None


async def bugun_oqidimi(session, user_id: int, hozir: Optional[datetime] = None,
                        subject_id: Optional[int] = None) -> bool:
    hozir = hozir or datetime.utcnow()
    oxirgi = await oxirgi_oqish(session, user_id, subject_id)
    return oxirgi is not None and oxirgi >= kun_boshi_utc(hozir)


async def bugun_oqiganlar(session, user_idlar: Iterable[int], hozir: Optional[datetime] = None
                          ) -> set[int]:
    """Ko'p foydalanuvchi uchun bitta partiya so'rov (eslatma tsikli)."""
    from bot.database import TestAttempt, User
    from bot.models_analitika import UserEvent

    idlar = sorted({int(x) for x in user_idlar})
    if not idlar:
        return set()
    bosh = kun_boshi_utc(hozir or datetime.utcnow())
    hodisa_bor = await hodisalar_bormi(session)
    natija: set[int] = set()
    for i in range(0, len(idlar), 500):
        qism = idlar[i:i + 500]
        natija |= set((await session.execute(select(User.id).where(
            User.id.in_(qism), User.last_learning_at >= bosh))).scalars())
        natija |= set((await session.execute(select(TestAttempt.user_id).where(
            TestAttempt.user_id.in_(qism), TestAttempt.attempted_at >= bosh).distinct())).scalars())
        if hodisa_bor:
            natija |= set((await session.execute(select(UserEvent.user_id).where(
                UserEvent.user_id.in_(qism), UserEvent.event_time >= bosh,
                UserEvent.event_type.in_(_oquv_turlari())).distinct())).scalars())
    return natija


async def oqish_vaqtlari(session, user_id: int, hozir: Optional[datetime] = None,
                         kunlar: int = ODATIY_KUZATUV_KUN, chegara: int = 5000) -> list[datetime]:
    """Oxirgi `kunlar` dagi o'quv harakatlari vaqtlari (UTC, o'sish tartibida)."""
    from bot.database import TestAttempt
    from bot.models_analitika import UserEvent

    hozir = hozir or datetime.utcnow()
    bosh = hozir - timedelta(days=kunlar)
    vaqtlar = list((await session.execute(
        select(TestAttempt.attempted_at).where(TestAttempt.user_id == user_id,
                                               TestAttempt.attempted_at >= bosh)
        .order_by(TestAttempt.attempted_at.desc()).limit(chegara))).scalars())
    if await hodisalar_bormi(session):
        vaqtlar += list((await session.execute(
            select(UserEvent.event_time).where(UserEvent.user_id == user_id,
                                               UserEvent.event_time >= bosh,
                                               UserEvent.event_type.in_(_oquv_turlari()))
            .order_by(UserEvent.event_time.desc()).limit(chegara))).scalars())
    return sorted(v for v in vaqtlar if v is not None)


# ── Sessiya va odatiy vaqt (sof funksiyalar) ──────────────────────

def sessiyalarga_ajrat(vaqtlar: Iterable[datetime], tanaffus: timedelta = SESSIYA_TANAFFUS
                       ) -> list[tuple[datetime, datetime, int]]:
    """Vaqtlar → [(boshlanish, oxirgi harakat, harakat soni)]. Davomiylik cheksiz bo'lmaydi:
    sessiya oxiri — oxirgi HAQIQIY harakat, «bot o'chdi» yoki «tashlab ketdi» emas."""
    natija: list[list] = []
    for v in sorted(vaqtlar):
        if natija and v - natija[-1][1] <= tanaffus:
            natija[-1][1] = v
            natija[-1][2] += 1
        else:
            natija.append([v, v, 1])
    return [tuple(x) for x in natija]


def odatiy_bolak(sessiya_boshlari: Iterable[datetime], min_kun: int = ODATIY_MIN_KUN,
                 ulush: float = ODATIY_ULUSH) -> Optional[str]:
    """Odatiy kun bo'lagi yoki `None` (ma'lumot yetarli emas / aniq naqsh yo'q)."""
    kunlar: dict = defaultdict(set)
    for b in sessiya_boshlari:
        kunlar[mahalliy(b).date()].add(kun_bolagi(b))
    if len(kunlar) < min_kun:
        return None
    sanoq = Counter(bolak for bolaklar in kunlar.values() for bolak in bolaklar)
    tartib = {nom: i for i, (nom, _, _) in enumerate(BOLAKLAR)}
    eng, soni = max(sanoq.items(), key=lambda x: (x[1], -tartib[x[0]]))
    if eng not in ESLATMA_BOLAKLARI or soni / len(kunlar) < ulush:
        return None
    return eng


async def odatiy_vaqt(session, user_id: int, hozir: Optional[datetime] = None) -> Optional[str]:
    vaqtlar = await oqish_vaqtlari(session, user_id, hozir)
    return odatiy_bolak(b for b, _, _ in sessiyalarga_ajrat(vaqtlar))


# ── Sessiyalar jadvali (user_sessions) ────────────────────────────

@dataclass
class SessiyaXulosa:
    session_id: int
    subject_id: Optional[int]
    started_at: datetime
    oxirgi: datetime
    davomiylik_s: int
    javoblar: int
    yopiq: bool


async def sessiyalar(session, user_id: int, bosh: datetime, oxir: datetime,
                     hozir: Optional[datetime] = None) -> list[SessiyaXulosa]:
    """`user_sessions` dan sessiyalar. Davomiylik = oxirgi harakat − boshlanish:
    yopilmagan (bot qayta ishga tushgan) sessiya cheksiz cho'zilmaydi."""
    from bot.models_analitika import UserEvent, UserSession
    from bot.services.analitika import jurnal as J

    hozir = hozir or datetime.utcnow()
    qatorlar = (await session.execute(
        select(UserSession).where(UserSession.user_id == user_id,
                                  UserSession.started_at >= bosh, UserSession.started_at < oxir)
        .order_by(UserSession.started_at))).scalars().all()
    if not qatorlar:
        return []
    javob = dict((await session.execute(
        select(UserEvent.session_id, func.count()).where(
            UserEvent.session_id.in_([q.session_id for q in qatorlar]),
            UserEvent.event_type.in_(J.NATIJA_TURLARI))
        .group_by(UserEvent.session_id))).all())
    natija = []
    for q in qatorlar:
        oxirgi = q.ended_at or q.last_activity_at
        yopiq = q.ended_at is not None or hozir - q.last_activity_at > SESSIYA_TANAFFUS
        natija.append(SessiyaXulosa(q.session_id, q.subject_id, q.started_at, oxirgi,
                                    max(0, int((oxirgi - q.started_at).total_seconds())),
                                    int(javob.get(q.session_id, 0)), yopiq))
    return natija


async def eski_sessiyalarni_yop(session, hozir: Optional[datetime] = None) -> int:
    """Tanaffusdan oshgan ochiq sessiyalar: `ended_at = last_activity_at` (deterministik)."""
    from bot.models_analitika import UserSession

    hozir = hozir or datetime.utcnow()
    natija = await session.execute(
        update(UserSession).where(UserSession.ended_at.is_(None),
                                  UserSession.last_activity_at < hozir - SESSIYA_TANAFFUS)
        .values(ended_at=UserSession.last_activity_at)
        .execution_options(synchronize_session=False))
    await session.commit()
    return natija.rowcount or 0


# ── Javob vaqti — faqat tahlil signali ───────────────────────────

TEZ_TOGRI, SEKIN_TOGRI, TEZ_XATO, SEKIN_XATO = "fast_correct", "slow_correct", "fast_wrong", "slow_wrong"
VAQT_MIN_NAMUNA = 10


def vaqt_kvadrantlari(javoblar: Iterable[tuple[Optional[int], bool]],
                      min_namuna: int = VAQT_MIN_NAMUNA) -> Optional[dict]:
    """[(soniya, to'g'rimi)] → {kvadrant: soni, "median_s": ...}.

    Chegara — o'quvchining O'Z medianasi (boshqalar bilan solishtirilmaydi).
    Vaqti yo'q yoki 0 bo'lgan javob (vaqt o'lchanmagan oqim) hisobga kirmaydi.
    Namuna kam bo'lsa `None`. BU BALL EMAS: o'zlashtirish foiziga ta'sir qilmaydi.
    """
    toza = [(int(s), bool(t)) for s, t in javoblar if s is not None and int(s) > 0]
    if len(toza) < min_namuna:
        return None
    ssorted = sorted(s for s, _ in toza)
    n = len(ssorted)
    median = ssorted[n // 2] if n % 2 else (ssorted[n // 2 - 1] + ssorted[n // 2]) / 2
    natija = {TEZ_TOGRI: 0, SEKIN_TOGRI: 0, TEZ_XATO: 0, SEKIN_XATO: 0, "median_s": median, "jami": n}
    for s, togri in toza:
        tez = s <= median
        natija[(TEZ_TOGRI if tez else SEKIN_TOGRI) if togri else (TEZ_XATO if tez else SEKIN_XATO)] += 1
    return natija


async def javob_vaqti_tahlili(session, user_id: int, subject_id: int, bosh: datetime,
                              oxir: datetime) -> Optional[dict]:
    from bot.database import TestAttempt, Topic

    qatorlar = (await session.execute(
        select(TestAttempt.time_seconds, TestAttempt.is_correct)
        .join(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.user_id == user_id, Topic.subject_id == subject_id,
               TestAttempt.solution_used.is_not(True),
               TestAttempt.attempted_at >= bosh, TestAttempt.attempted_at < oxir))).all()
    return vaqt_kvadrantlari(qatorlar)
