# -*- coding: utf-8 -*-
"""E'tibor dvigateli va mutaxassisning 3 kunlik hisoboti — FAN KESIMIDA.

YAGONA JOY: «bu o'quvchiga mutaxassis e'tibori kerakmi?» shu yerda hal
qilinadi. Hech narsa hodisalardan to'qilmaydi — kanonik jadvallar o'qiladi:

    🆘 HELP_REQUEST          `mentor_alerts` status=open (o'quvchi mavzuda qiynalib chaqiruv ketgan)
    📉 REPEATED_LOW_MASTERY  math/physics: mavzu o'zlashtirilmagan, `consecutive_fails` >= 3
                             (har yakunlangan test <80% bo'lsa bittaga oshadi, o'zlashtirilsa 0)
    ⏳ INACTIVE              shu fanda premium: 3 ta eslatmadan keyin ham qaytmagan YOKI
                             shu fanda >= 3 kun o'quv harakati yo'q
    📚 HISTORY_DAILY_TARGET  tarix premiumi: davrdagi to'liq kunlardan birida < 100 javob
    🔁 REVIEW_WEAK           davrda yakunlangan takror < 80%
    🔁 REVIEW_BACKLOG        >= 3 ta muddati kelgan takror

DUBLIKAT YO'Q. Bitta o'quvchi — bitta holat, sabablar ro'yxati bilan. Ochiq
yordam so'rovi bor mavzuda past natija alohida holat bo'lib chiqmaydi.

USTUVORLIK — deterministik qoida (reyting emas):
    og'irlik = eng og'ir sabab + 5 × (qo'shimcha sabablar soni); teng bo'lsa user_id.

FAN IZOLYATSIYASI. Har hisobot bitta `subject_id` bilan quriladi; barcha so'rov
`topics.subject_id` / `learning_reviews.subject_id` / obuna fani bilan cheklangan.
Qabul qiluvchi — shu fanda akademik huquqi bor xodim (`kirish.doira`), yuborishdan
oldin har safar qayta o'qiladi.
"""
from __future__ import annotations

import uuid
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from html import escape as h
from typing import Optional

from sqlalchemy import func, select

from bot.services.oquv import faollik as F

YORDAM = "HELP_REQUEST"
PAST_OZLASHTIRISH = "REPEATED_LOW_MASTERY"
FAOLSIZ = "INACTIVE"
TARIX_NORMA = "HISTORY_DAILY_TARGET"
TAKROR_PAST = "REVIEW_WEAK"
TAKROR_QARZI = "REVIEW_BACKLOG"

OGIRLIK = {YORDAM: 100, PAST_OZLASHTIRISH: 80, FAOLSIZ: 60, TARIX_NORMA: 40,
           TAKROR_PAST: 30, TAKROR_QARZI: 20}
BELGI = {YORDAM: "🆘 Yordam so'rovi", PAST_OZLASHTIRISH: "📉 3 marta <80%", FAOLSIZ: "⏳ Faollik yo'q",
         TARIX_NORMA: "📚 Kunlik 100 savol bajarilmagan", TAKROR_PAST: "🔁 Takrorda past natija",
         TAKROR_QARZI: "🔁 Takrorlashlar yig'ilgan"}

PAST_URINISH = 3
FAOLSIZ_KUN = 3
QARZ_MIN = 3
DAVR_KUN = 3
KETMA_KET_FANLAR = ("math", "physics")
TARIX = "history"
COMPLETE, INCOMPLETE = "COMPLETE", "INCOMPLETE"
DAVR_BOSHI = date(2026, 1, 1)
HISOBOT_TURI = "attention3d"


def kunlik_norma_holati(javoblar: int) -> str:
    """Tarix premiumi: 100 va undan ko'p — COMPLETE; 99 — INCOMPLETE."""
    from bot.services.oquv.kunlik_norma import KUNLIK_NORMA

    return COMPLETE if int(javoblar or 0) >= KUNLIK_NORMA else INCOMPLETE


@dataclass
class Sabab:
    kod: str
    topic_id: Optional[int] = None
    qiymat: Optional[int] = None


@dataclass
class Holat:
    user_id: int
    subject_id: int
    sabablar: list[Sabab] = field(default_factory=list)

    @property
    def kodlar(self) -> set[str]:
        return {s.kod for s in self.sabablar}

    @property
    def ogirlik(self) -> int:
        kodlar = self.kodlar
        return max(OGIRLIK[k] for k in kodlar) + 5 * (len(kodlar) - 1) if kodlar else 0


def davr(hozir: Optional[datetime] = None, kun: int = DAVR_KUN) -> tuple[datetime, datetime]:
    """Oxirgi TO'LIQ 3 kunlik oyna (UTC): [bosh, oxir). Har 3 kunda bir xil chegaralar."""
    hozir = hozir or datetime.utcnow()
    bugun = F.mahalliy(hozir).date()
    idx = (bugun - DAVR_BOSHI).days // kun
    oxir_kun = DAVR_BOSHI + timedelta(days=idx * kun)
    oxir = datetime.combine(oxir_kun, datetime.min.time()) - F.TZ
    return oxir - timedelta(days=kun), oxir


async def fan_kodi(s, subject_id: int) -> Optional[str]:
    from bot.database import Subject

    return (await s.execute(select(Subject.code).where(Subject.id == subject_id))).scalar()


async def fan_premium_oquvchilari(s, subject_id: int, hozir: datetime) -> dict[int, datetime]:
    """{user_id: premium boshlangan (UTC)} — SHU fanda faol premiumi bor o'quvchilar, jamoasiz."""
    from bot.models_sotuv import UserSubjectSubscription
    from bot.services.umumiy.premium_eslatma import premium_oquvchilar

    premium = await premium_oquvchilar(s, hozir)
    idlar = [uid for uid, p in premium.items() if subject_id in p["fanlar"]]
    if not idlar:
        return {}
    boshlar = dict((await s.execute(
        select(UserSubjectSubscription.user_id, func.min(UserSubjectSubscription.starts_at))
        .where(UserSubjectSubscription.user_id.in_(idlar),
               UserSubjectSubscription.subject_id == subject_id,
               UserSubjectSubscription.status == "active")
        .group_by(UserSubjectSubscription.user_id))).all())
    return {uid: boshlar.get(uid) or premium[uid]["user"].created_at or hozir for uid in idlar}


async def fanda_oxirgi_oqish(s, subject_id: int, user_idlar: list[int]) -> dict[int, datetime]:
    from bot.database import TestAttempt, Topic
    from bot.models_analitika import UserEvent
    from bot.services.analitika import jurnal as J

    if not user_idlar:
        return {}
    natija: dict[int, datetime] = dict((await s.execute(
        select(TestAttempt.user_id, func.max(TestAttempt.attempted_at))
        .join(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.user_id.in_(user_idlar), Topic.subject_id == subject_id)
        .group_by(TestAttempt.user_id))).all())
    for uid, vaqt in (await s.execute(
            select(UserEvent.user_id, func.max(UserEvent.event_time))
            .where(UserEvent.user_id.in_(user_idlar), UserEvent.subject_id == subject_id,
                   UserEvent.event_type.in_(tuple(J.OQUV_FAOLLIK)))
            .group_by(UserEvent.user_id))).all():
        if vaqt and (natija.get(uid) is None or vaqt > natija[uid]):
            natija[uid] = vaqt
    return natija


async def kunlik_javoblar(s, subject_id: int, user_idlar: list[int], bosh: datetime, oxir: datetime
                          ) -> dict[int, Counter]:
    """{user_id: Counter(mahalliy sana → javoblar soni)} — shu fanda."""
    from bot.database import TestAttempt, Topic

    natija: dict[int, Counter] = defaultdict(Counter)
    if not user_idlar:
        return natija
    for uid, vaqt in (await s.execute(
            select(TestAttempt.user_id, TestAttempt.attempted_at)
            .join(Topic, Topic.id == TestAttempt.topic_id)
            .where(TestAttempt.user_id.in_(user_idlar), Topic.subject_id == subject_id,
                   TestAttempt.attempted_at >= bosh, TestAttempt.attempted_at < oxir))).all():
        natija[uid][F.mahalliy(vaqt).date()] += 1
    return natija


async def diqqat_holatlari(s, subject_id: int, hozir: Optional[datetime] = None,
                           siyosat=None) -> list[Holat]:
    """Shu fan bo'yicha e'tibor kerak bo'lgan o'quvchilar (og'irlik bo'yicha)."""
    from bot.database import MentorAlert, Topic, UserTopicProgress
    from bot.services.oquv import takrorlash as T
    from bot.services.umumiy import eslatma as E

    hozir = hozir or datetime.utcnow()
    bosh, oxir = davr(hozir)
    kod = await fan_kodi(s, subject_id)
    holatlar: dict[int, Holat] = {}

    def qosh(uid: int, sabab: Sabab) -> None:
        holat = holatlar.setdefault(uid, Holat(uid, subject_id))
        if all((x.kod, x.topic_id) != (sabab.kod, sabab.topic_id) for x in holat.sabablar):
            holat.sabablar.append(sabab)

    yordam_mavzulari: set[tuple[int, int]] = set()
    for uid, mid in (await s.execute(
            select(MentorAlert.user_id, MentorAlert.topic_id)
            .join(Topic, Topic.id == MentorAlert.topic_id)
            .where(MentorAlert.status == "open", Topic.subject_id == subject_id)
            .order_by(MentorAlert.id))).all():
        yordam_mavzulari.add((uid, mid))
        qosh(uid, Sabab(YORDAM, mid))

    if kod in KETMA_KET_FANLAR:
        for uid, mid, n in (await s.execute(
                select(UserTopicProgress.user_id, UserTopicProgress.topic_id,
                       UserTopicProgress.consecutive_fails)
                .join(Topic, Topic.id == UserTopicProgress.topic_id)
                .where(Topic.subject_id == subject_id, UserTopicProgress.mastered.is_not(True),
                       UserTopicProgress.consecutive_fails >= PAST_URINISH))).all():
            qosh(uid, Sabab(PAST_OZLASHTIRISH, mid, int(n)))

    premium = await fan_premium_oquvchilari(s, subject_id, hozir)
    if premium:
        oxirgi = await fanda_oxirgi_oqish(s, subject_id, list(premium))
        eslatmadan = await E.diqqat_kerak_royxati(s, list(premium), hozir, siyosat)
        for uid, boshlangan in premium.items():
            tayanch = oxirgi.get(uid) or boshlangan
            kun = (hozir - tayanch).days if tayanch else FAOLSIZ_KUN
            if uid in eslatmadan or kun >= FAOLSIZ_KUN:
                qosh(uid, Sabab(FAOLSIZ, qiymat=int(kun)))

        if kod == TARIX:
            javoblar = await kunlik_javoblar(s, subject_id, list(premium), bosh, oxir)
            for uid, boshlangan in premium.items():
                kunlar = [F.mahalliy(bosh).date() + timedelta(days=i) for i in range(DAVR_KUN)]
                kunlar = [k for k in kunlar if boshlangan is None or k >= F.mahalliy(boshlangan).date()]
                bajarilmagan = [k for k in kunlar
                                if kunlik_norma_holati(javoblar[uid][k]) == INCOMPLETE]
                if bajarilmagan:
                    qosh(uid, Sabab(TARIX_NORMA, qiymat=len(bajarilmagan)))

    for r in await T.past_takrorlar(s, subject_id, bosh, hozir):
        qosh(r.user_id, Sabab(TAKROR_PAST, r.topic_id, r.score_percent))
    for uid, n in (await T.takror_qarzi(s, subject_id, hozir)).items():
        if n >= QARZ_MIN:
            qosh(uid, Sabab(TAKROR_QARZI, qiymat=int(n)))

    if holatlar:
        jamoa = await _jamoa_idlari(s, list(holatlar))
        for uid in jamoa:
            holatlar.pop(uid, None)
    return sorted(holatlar.values(), key=lambda x: (-x.ogirlik, x.user_id))


async def _jamoa_idlari(s, user_idlar: list[int]) -> set[int]:
    from bot.database import User
    from bot.models_sotuv import StaffRole
    from bot.services import rollar

    jamoa_tg = set((await s.execute(select(StaffRole.tg_user_id).where(
        StaffRole.is_active.is_(True)))).scalars())
    return {u.id for u in (await s.execute(select(User).where(User.id.in_(user_idlar)))).scalars()
            if rollar.jamoa_mi(u) or (u.tg_user_id and int(u.tg_user_id) in jamoa_tg)}


# ── 3 kunlik hisobot ──────────────────────────────────────────────

@dataclass
class UchKunlikHisobot:
    subject_id: int
    fan_nomi: str
    bosh: datetime
    oxir: datetime
    faol_oquvchilar: int
    holatlar: list[Holat]
    ochiq_yordam: int
    past_ozlashtirish: int
    faolsizlar: int
    takror_qarzi: int
    takror_qarzdorlar: int
    tarix_norma: Optional[int]
    tuzatish_kutayotgan: int
    ismlar: dict = field(default_factory=dict)
    mavzular: dict = field(default_factory=dict)


async def uch_kunlik_hisobot(s, subject_id: int, hozir: Optional[datetime] = None
                             ) -> UchKunlikHisobot:
    from bot.database import Subject, Test, TestAttempt, Topic, User
    from bot.models_analitika import UserEvent
    from bot.services.analitika import jurnal as J
    from bot.services.oquv import takrorlash as T

    hozir = hozir or datetime.utcnow()
    bosh, oxir = davr(hozir)
    fan = (await s.execute(select(Subject).where(Subject.id == subject_id))).scalar_one()
    faol = set((await s.execute(
        select(TestAttempt.user_id).join(Topic, Topic.id == TestAttempt.topic_id)
        .where(Topic.subject_id == subject_id, TestAttempt.attempted_at >= bosh,
               TestAttempt.attempted_at < oxir).distinct())).scalars())
    faol |= set((await s.execute(
        select(UserEvent.user_id).where(UserEvent.subject_id == subject_id,
                                        UserEvent.event_time >= bosh, UserEvent.event_time < oxir,
                                        UserEvent.event_type.in_(tuple(J.OQUV_FAOLLIK))).distinct())).scalars())
    faol -= await _jamoa_idlari(s, list(faol)) if faol else set()
    holatlar = await diqqat_holatlari(s, subject_id, hozir)
    sanoq = Counter(k for x in holatlar for k in x.kodlar)
    qarz = await T.takror_qarzi(s, subject_id, hozir)
    tuzatish = (await s.execute(
        select(func.count(Test.id)).join(Topic, Topic.id == Test.topic_id)
        .where(Topic.subject_id == subject_id, Test.is_published.is_(True),
               Test.review_status.in_(("tuzatish", "xato"))))).scalar() or 0
    idlar = [x.user_id for x in holatlar[:50]]
    ismlar = {u.id: (u.first_name, u.tg_username) for u in (await s.execute(
        select(User).where(User.id.in_(idlar or [-1])))).scalars()}
    mids = {sb.topic_id for x in holatlar[:50] for sb in x.sabablar if sb.topic_id}
    mavzular = dict((await s.execute(select(Topic.id, Topic.name_uz_lat).where(
        Topic.id.in_(mids or {-1})))).all())
    return UchKunlikHisobot(
        subject_id=subject_id, fan_nomi=fan.name_uz_lat, bosh=bosh, oxir=oxir,
        faol_oquvchilar=len(faol), holatlar=holatlar, ochiq_yordam=sanoq[YORDAM],
        past_ozlashtirish=sanoq[PAST_OZLASHTIRISH], faolsizlar=sanoq[FAOLSIZ],
        takror_qarzi=sum(qarz.values()), takror_qarzdorlar=len(qarz),
        tarix_norma=sanoq[TARIX_NORMA] if fan.code == TARIX else None,
        tuzatish_kutayotgan=int(tuzatish), ismlar=ismlar, mavzular=mavzular)


def hisobot_matni(x: UchKunlikHisobot, eng_kop: int = 10) -> str:
    b, o = F.mahalliy(x.bosh), F.mahalliy(x.oxir) - timedelta(days=1)
    qatorlar = [f"🧭 <b>{h(x.fan_nomi, quote=False)} · 3 kunlik e'tibor hisoboti</b>",
                f"<i>{b:%d.%m} – {o:%d.%m}</i>", "",
                f"👥 Faol o'quvchilar: <b>{x.faol_oquvchilar}</b>",
                f"🆘 Ochiq yordam so'rovlari: <b>{x.ochiq_yordam}</b>",
                f"📉 3+ marta <80%: <b>{x.past_ozlashtirish}</b>",
                f"⏳ Faollik yo'q: <b>{x.faolsizlar}</b>",
                f"🔁 Takror qarzi: <b>{x.takror_qarzi}</b> ta ({x.takror_qarzdorlar} o'quvchi)"]
    if x.tarix_norma is not None:
        qatorlar.append(f"📚 Kunlik 100 savol bajarilmagan: <b>{x.tarix_norma}</b>")
    if x.tuzatish_kutayotgan:
        qatorlar.append(f"🛠 Tuzatish kutayotgan savollar: <b>{x.tuzatish_kutayotgan}</b>")
    qatorlar.append("")
    if not x.holatlar:
        qatorlar.append("✅ E'tibor talab qiladigan holat yo'q.")
        return "\n".join(qatorlar)
    qatorlar.append("<b>E'tibor kerak</b> (muhimi birinchi):")
    for i, holat in enumerate(x.holatlar[:eng_kop], 1):
        ism, username = x.ismlar.get(holat.user_id, (None, None))
        kim = h(ism or "Ismsiz", quote=False) + (f" (@{h(username, quote=False)})" if username else "")
        sabablar = []
        for sb in sorted(holat.sabablar, key=lambda z: -OGIRLIK[z.kod]):
            mavzu = x.mavzular.get(sb.topic_id)
            sabablar.append(BELGI[sb.kod] + (f" — {h(mavzu, quote=False)}" if mavzu else ""))
        qatorlar.append(f"{i}. {kim}: " + "; ".join(dict.fromkeys(sabablar)))
    if len(x.holatlar) > eng_kop:
        qatorlar.append(f"<i>… yana {len(x.holatlar) - eng_kop} ta</i>")
    return "\n".join(qatorlar)[:4000]


async def qabul_qiluvchilar(s) -> dict[int, tuple[int, str, set]]:
    """{tg: (user_id, rol, akademik fanlar)} — faqat faol fanlar, har safar bazadan."""
    from bot.database import Subject
    from bot.services.analitika import fan_doirasi as FD
    from bot.services.analitika import kirish as K
    from bot.services.analitika.hisobot_yetkazish import xodimlar

    faol_fanlar = set((await s.execute(select(Subject.id).where(Subject.is_active.is_(True)))).scalars())
    natija = {}
    for u in await xodimlar(s):
        d = await K.doira(s, u)
        fanlar = FD.ruxsatli_fanlar(d, FD.AKADEMIK)
        fanlar = faol_fanlar if fanlar is None else (set(fanlar) & faol_fanlar)
        if fanlar and u.tg_user_id:
            natija[int(u.tg_user_id)] = (u.id, ",".join(d.rollar)[:24] or "staff", fanlar)
    return natija


async def yetkaz(session_maker, transport, hozir: Optional[datetime] = None) -> Counter:
    """Har xodimga, har ruxsatli fan — alohida xabar; davr × xodim × fan bo'yicha bir marta."""
    from sqlalchemy.exc import IntegrityError

    from bot.models_analitika import AdminReportDelivery

    hozir = hozir or datetime.utcnow()
    bosh, oxir = davr(hozir)
    sanoq: Counter = Counter()
    async with session_maker() as s:
        kimga = await qabul_qiluvchilar(s)
        matnlar: dict[int, str] = {}
        for tg, (uid, rol, fanlar) in sorted(kimga.items()):
            for sid in sorted(fanlar):
                kalit = f"{tg}:{HISOBOT_TURI}:{sid}:{F.mahalliy(oxir):%Y%m%d}"
                yozuv = AdminReportDelivery(
                    report_id=uuid.uuid4().hex, admin_tg=tg, admin_user_id=uid, role=rol,
                    subject_id=sid, report_type=HISOBOT_TURI, period_type="3d", period_start=bosh,
                    period_end=oxir, status="PENDING", kanal="AUTO", delivery_key=kalit)
                s.add(yozuv)
                try:
                    await s.commit()
                except IntegrityError:
                    await s.rollback()
                    sanoq["DUPLICATE"] += 1
                    continue
                if sid not in matnlar:
                    matnlar[sid] = hisobot_matni(await uch_kunlik_hisobot(s, sid, hozir))
                ok = await transport.yubor(tg, matnlar[sid], None)
                yozuv.status = "SENT" if ok else "FAILED"
                yozuv.sent_at = datetime.utcnow() if ok else None
                if not ok:
                    yozuv.delivery_key = None
                await s.commit()
                sanoq[yozuv.status] += 1
    return sanoq
