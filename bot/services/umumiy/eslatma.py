# -*- coding: utf-8 -*-
"""Aqlli eslatma — YAGONA qaror nuqtasi («bu o'quvchiga hozir eslatma kerakmi?»).

Handler yoki fon vazifa o'zicha qaror qilmaydi: `tekshir()` ni chaqiradi.
`SMART_REMINDERS_ENABLED=true` bo'lsa eski ikki zanjir (`premium_eslatma`
13–15 soat, `notifier` 18:00) ISHLAMAYDI — bitta o'quvchiga ikki tizim
ustma-ust yozmasin.

QAROR TARTIBI (birinchi rad etgan sabab qaytadi):

    1. JAMOA / KONTEKST_YOQ  xodim emas; faol premium YOKI oxirgi 14 kunda o'qigan
    2. BUGUN_OQIGAN          bugun o'quv harakati bor → HECH QANDAY eslatma yo'q
    3. OPT_OUT               o'quvchi eslatmani o'chirgan
    4. JIM_SOAT              22:00–08:00 (mahalliy)
    5. MAX_YETDI             shu faolsizlik davrida 3 ta eslatma allaqachon ketgan
       KUNLIK_CHEGARA        bugun allaqachon eslatma ketgan
       COOLDOWN              oxirgisidan beri `oraliq` o'tmagan
    6. OYNA_EMAS             o'quvchining odatiy kun bo'lagi emas (tarix yo'q — sukut oyna)
    7. RUXSAT                kontekst: takror / yarim qolgan mavzu / umumiy matn

FAOLSIZLIK DAVRI (`episode_key`) — oxirgi o'qilgan mahalliy sana. O'quvchi
o'qishi bilan davr almashadi: sanoq noldan boshlanadi, oldingi davrning
qolgan eslatmalari hech qachon ketmaydi.

3 TA ESLATMADAN KEYIN: yangi eslatma yo'q; `diqqat_kerakmi()` True —
mutaxassis hisobotiga «⏳ Faollik yo'q» bo'lib tushadi.

YUBORISH ORQALI EMAS, TRANSPORT ORQALI. Sinovlar `SinovTransport` bilan
ishlaydi — haqiqiy Telegram'ga hech narsa ketmaydi.
"""
from __future__ import annotations

import asyncio
import logging
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from html import escape as h
from typing import Optional, Protocol

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import select

from bot.services.oquv import faollik as F

log = logging.getLogger(__name__)

INACTIVITY = "INACTIVITY"
SENT, FAILED = "SENT", "FAILED"

JAMOA = "STAFF"
KONTEKST_YOQ = "NO_CONTEXT"
BUGUN_OQIGAN = "STUDIED_TODAY"
OPT_OUT = "OPT_OUT"
JIM_SOAT = "QUIET_HOURS"
MAX_YETDI = "MAX_REACHED"
KUNLIK_CHEGARA = "DAILY_LIMIT"
COOLDOWN = "COOLDOWN"
OYNA_EMAS = "OUTSIDE_WINDOW"
RUXSAT = "ALLOW"

# Kun bo'lagi → eslatma oynasi (mahalliy soat, [bosh, oxir)).
OYNALAR = {"morning": (8, 12), "afternoon": (12, 17), "evening": (17, 21), "late_evening": (21, 22)}


@dataclass
class Siyosat:
    eng_kop: int = 3
    kunlik: int = 1
    oraliq: timedelta = timedelta(hours=20)
    jim_bosh: int = 22
    jim_oxir: int = 8
    sukut_bolak: str = "evening"
    kontekst_kun: int = 14

    @classmethod
    def sozlamadan(cls) -> "Siyosat":
        from bot.config import settings

        return cls(eng_kop=settings.REMINDER_MAX_PER_EPISODE,
                   kunlik=settings.REMINDER_MAX_PER_DAY,
                   oraliq=timedelta(minutes=settings.REMINDER_COOLDOWN_MINUTES),
                   sukut_bolak=settings.REMINDER_DEFAULT_DAYPART)


@dataclass
class Qaror:
    ruxsat: bool
    sabab: str
    davr: Optional[str] = None
    tartib: Optional[int] = None
    bolak: Optional[str] = None
    bolak_aniqlangan: bool = False
    fan_idlari: set = field(default_factory=set)


class Transport(Protocol):
    async def yubor(self, tg_id: int, matn: str, kb=None) -> bool: ...


class BotTransport:
    def __init__(self, bot):
        self.bot = bot

    async def yubor(self, tg_id: int, matn: str, kb=None) -> bool:
        try:
            await self.bot.send_message(tg_id, matn, reply_markup=kb)
            return True
        except Exception:
            return False


class SinovTransport:
    """Hech narsa yubormaydi — faqat yozib oladi (local test)."""

    def __init__(self, natija: bool = True):
        self.natija = natija
        self.yuborilgan: list[tuple[int, str, object]] = []

    async def yubor(self, tg_id: int, matn: str, kb=None) -> bool:
        self.yuborilgan.append((tg_id, matn, kb))
        return self.natija


# ── Yordamchilar ──────────────────────────────────────────────────

def davr_kaliti(oxirgi_oqish: Optional[datetime]) -> str:
    return F.mahalliy(oxirgi_oqish).strftime("%Y%m%d") if oxirgi_oqish else "never"


def jim_soatmi(hozir: datetime, s: Siyosat) -> bool:
    soat = F.mahalliy(hozir).hour
    return soat >= s.jim_bosh or soat < s.jim_oxir


def oynadami(hozir: datetime, bolak: str, s: Siyosat) -> bool:
    bosh, oxir = OYNALAR.get(bolak, OYNALAR[s.sukut_bolak])
    return bosh <= F.mahalliy(hozir).hour < min(oxir, s.jim_bosh)


async def fan_premiumlari(session, hozir: datetime) -> dict[int, dict]:
    """{user_id: {"user": User, "fanlar": {fan_id: tugash}}} — jamoasiz (mavjud yagona manba)."""
    from bot.services.umumiy.premium_eslatma import premium_oquvchilar

    return await premium_oquvchilar(session, hozir)


async def _jamoami(session, user) -> bool:
    from bot.models_sotuv import StaffRole
    from bot.services import rollar

    if rollar.jamoa_mi(user):
        return True
    return bool(user.tg_user_id and (await session.execute(select(StaffRole.id).where(
        StaffRole.tg_user_id == int(user.tg_user_id), StaffRole.is_active.is_(True)).limit(1))).first())


async def davr_eslatmalari(session, user_id: int, davr: str) -> list:
    from bot.models_analitika import LearningReminder

    return list((await session.execute(select(LearningReminder).where(
        LearningReminder.user_id == user_id, LearningReminder.kind == INACTIVITY,
        LearningReminder.episode_key == davr).order_by(LearningReminder.sequence_number))).scalars())


# ── QAROR ─────────────────────────────────────────────────────────

async def tekshir(session, user, hozir: Optional[datetime] = None, siyosat: Optional[Siyosat] = None,
                  premium_fanlar: Optional[set] = None) -> Qaror:
    """Faolsizlik eslatmasi yuborish mumkinmi. Hech narsa yozmaydi."""
    hozir = hozir or datetime.utcnow()
    s = siyosat or Siyosat()
    if await _jamoami(session, user):
        return Qaror(False, JAMOA)
    if premium_fanlar is None:
        premium_fanlar = set((await fan_premiumlari(session, hozir)).get(user.id, {}).get("fanlar", {}))
    oxirgi = await F.oxirgi_oqish(session, user.id)
    yaqinda = oxirgi is not None and hozir - oxirgi <= timedelta(days=s.kontekst_kun)
    if not premium_fanlar and not yaqinda:
        return Qaror(False, KONTEKST_YOQ)
    if oxirgi is not None and oxirgi >= F.kun_boshi_utc(hozir):
        return Qaror(False, BUGUN_OQIGAN)
    if getattr(user, "reminder_opt_out", False):
        return Qaror(False, OPT_OUT)
    if jim_soatmi(hozir, s):
        return Qaror(False, JIM_SOAT)

    davr = davr_kaliti(oxirgi)
    oldingilar = await davr_eslatmalari(session, user.id, davr)
    if len(oldingilar) >= s.eng_kop:
        return Qaror(False, MAX_YETDI, davr=davr)
    bugun = [r for r in oldingilar if r.created_at and r.created_at >= F.kun_boshi_utc(hozir)]
    if len(bugun) >= s.kunlik:
        return Qaror(False, KUNLIK_CHEGARA, davr=davr)
    if oldingilar and oldingilar[-1].created_at and hozir - oldingilar[-1].created_at < s.oraliq:
        return Qaror(False, COOLDOWN, davr=davr)

    bolak = await F.odatiy_vaqt(session, user.id, hozir)
    aniq = bolak is not None
    bolak = bolak or s.sukut_bolak
    if not oynadami(hozir, bolak, s):
        return Qaror(False, OYNA_EMAS, davr=davr, bolak=bolak, bolak_aniqlangan=aniq)
    return Qaror(True, RUXSAT, davr=davr, tartib=len(oldingilar) + 1, bolak=bolak,
                 bolak_aniqlangan=aniq, fan_idlari=set(premium_fanlar))


async def diqqat_kerakmi(session, user_id: int, hozir: Optional[datetime] = None,
                         siyosat: Optional[Siyosat] = None) -> bool:
    """3 ta eslatma ketdi, oxirgisidan keyin `oraliq` o'tdi va o'quvchi hali qaytmadi."""
    hozir = hozir or datetime.utcnow()
    s = siyosat or Siyosat()
    oxirgi = await F.oxirgi_oqish(session, user_id)
    royxat = await davr_eslatmalari(session, user_id, davr_kaliti(oxirgi))
    if len(royxat) < s.eng_kop:
        return False
    return hozir - (royxat[-1].created_at or hozir) >= s.oraliq


# ── MATN VA KONTEKST ──────────────────────────────────────────────

def _kb(matn: str, data: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=matn, callback_data=data)]])


async def xabar(session, user, fan_idlari: set, hozir: datetime) -> tuple[str, InlineKeyboardMarkup, dict]:
    """Qisqa, ayblovsiz matn. Kontekst ishonchli bo'lmasa mavzu nomi to'qilmaydi."""
    from bot.services.oquv import davom as D

    fan = None
    joriy = getattr(user, "current_subject_id", None)
    if joriy and (not fan_idlari or joriy in fan_idlari):
        fan = joriy
    elif fan_idlari:
        fan = sorted(fan_idlari)[0]
    k = None
    try:
        k = await D.davom_konteksti(session, user, fan, hozir)
    except Exception:
        log.exception("eslatma: davom konteksti olinmadi")
    ism = h(user.first_name or "", quote=False)
    salom = f"👋 {ism}, " if ism else "👋 "
    kontekst = {"subject_id": fan}
    if k is not None and k.turi == D.TAKROR and k.topic_id and k.subject_id == joriy:
        kontekst.update(turi=k.turi, topic_id=k.topic_id)
        return (f"{salom}<b>{h(k.topic_nomi or '', quote=False)}</b> bo'yicha qisqa takror tayyor. "
                "Boshlaymizmi?", _kb("🔁 Takrorni boshlash", f"jrn:takror:{k.topic_id}"), kontekst)
    if k is not None and k.turi in (D.TUGALLANMAGAN, D.OZLASHTIRILMAGAN, D.OXIRGI_MAVZU) \
            and k.topic_id and k.subject_id == joriy:
        kontekst.update(turi=k.turi, topic_id=k.topic_id)
        return (f"{salom}<b>{h(k.topic_nomi or '', quote=False)}</b>da davom etish uchun qisqa "
                "mashq tayyor.", _kb("▶️ Davom etish", f"jrn:topic:{k.topic_id}"), kontekst)
    kontekst["turi"] = "GENERIC"
    return (f"{salom}bugungi mashqni davom ettiramizmi?", _kb("▶️ Boshlash", "jrn:topics"), kontekst)


# ── TSIKL ─────────────────────────────────────────────────────────

async def nomzodlar(session, hozir: datetime, siyosat: Siyosat) -> tuple[list, dict]:
    from bot.database import TestAttempt, User

    premium = await fan_premiumlari(session, hozir)
    chegara = hozir - timedelta(days=siyosat.kontekst_kun)
    idlar = set(premium)
    idlar |= set((await session.execute(select(User.id).where(
        User.last_learning_at >= chegara))).scalars())
    idlar |= set((await session.execute(select(TestAttempt.user_id).where(
        TestAttempt.attempted_at >= chegara).distinct())).scalars())
    if not idlar:
        return [], premium
    users = list((await session.execute(select(User).where(User.id.in_(sorted(idlar)))
                                        .order_by(User.id))).scalars())
    return users, premium


async def tick(session_maker, transport: Transport, hozir: Optional[datetime] = None,
               siyosat: Optional[Siyosat] = None, kechikish: float = 0.05) -> Counter:
    """Bir aylanish. Yozuv yuborishdan OLDIN (UNIQUE `dedup_key`) — qayta ishga tushgan bot ikkinchi marta yubormaydi."""
    from sqlalchemy.exc import IntegrityError

    from bot.models_analitika import LearningReminder

    hozir = hozir or datetime.utcnow()
    s = siyosat or Siyosat()
    sanoq: Counter = Counter()
    if jim_soatmi(hozir, s):
        sanoq[JIM_SOAT] += 1
        return sanoq
    async with session_maker() as session:
        users, premium = await nomzodlar(session, hozir, s)
        bugun = await F.bugun_oqiganlar(session, [u.id for u in users], hozir)
        for u in users:
            if u.id in bugun:
                sanoq[BUGUN_OQIGAN] += 1
                continue
            q = await tekshir(session, u, hozir, s, set(premium.get(u.id, {}).get("fanlar", {})))
            sanoq[q.sabab] += 1
            if not q.ruxsat or not u.tg_user_id:
                continue
            matn, kb, kontekst = await xabar(session, u, q.fan_idlari, hozir)
            yozuv = LearningReminder(
                user_id=u.id, subject_id=kontekst.get("subject_id"), kind=INACTIVITY,
                reason=kontekst.get("turi") or "GENERIC", episode_key=q.davr,
                sequence_number=q.tartib, scheduled_at=hozir, status="PENDING",
                context_json={**kontekst, "bolak": q.bolak, "bolak_aniqlangan": q.bolak_aniqlangan},
                dedup_key=f"{INACTIVITY}:{u.id}:{q.davr}:{q.tartib}", created_at=hozir)
            session.add(yozuv)
            try:
                await session.commit()
            except IntegrityError:
                # Boshqa jarayon shu eslatmani yozib bo'lgan. Rollback sessiyadagi
                # obyektlarni eskirtiradi — aylanish shu yerda to'xtaydi, qolgani keyingi tick'da.
                await session.rollback()
                sanoq["DUPLICATE"] += 1
                break
            ok = await transport.yubor(int(u.tg_user_id), matn, kb)
            yozuv.status = SENT if ok else FAILED
            yozuv.sent_at = datetime.utcnow() if ok else None
            await session.commit()
            sanoq[yozuv.status] += 1
            if kechikish:
                await asyncio.sleep(kechikish)
    return sanoq


async def diqqat_kerak_royxati(session, user_idlar, hozir: Optional[datetime] = None,
                               siyosat: Optional[Siyosat] = None) -> set[int]:
    hozir = hozir or datetime.utcnow()
    return {uid for uid in user_idlar if await diqqat_kerakmi(session, uid, hozir, siyosat)}
