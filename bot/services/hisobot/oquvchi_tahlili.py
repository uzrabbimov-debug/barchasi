# -*- coding: utf-8 -*-
"""O'quvchi statistikasi — YAGONA manba (BUG-004, 17, 18-band).

MUAMMO (real audit, 09.09.2026):

    Jami testlar: 147
    Bu hafta:     150      ← jamidan KO'P

    /start   streak = 6
    /profile streak = 1

Sabab: raqamlar ikki xil joydan olinardi. «Jami» — `users.total_tests`
sanagichi, «bu hafta» esa `test_attempts` jadvalidagi qatorlar soni.
Sanagich ba'zi urinishlarda oshmaydi (mock, sinov rejimi, yechim
ko'rilgan javob), jadval esa hammasini yozadi — shu sababli hafta
jamidan oshib ketgan.

QOIDA. Bu moduldan keyin ikkala raqam ham BITTA manbadan —
`test_attempts` jadvalidan — hisoblanadi. `users.total_tests`
o'chirilmadi (unga bog'liq eski kod bor), lekin ekranda
ko'rsatiladigan raqam shu yerdan keladi.

FAN KESIMI. Uch fanli mahsulotda «umumiy 36%» hech narsa
anglatmaydi: o'quvchi matematikada kuchli, tarixda zaif bo'lishi
mumkin. Shuning uchun statistika har doim FANGA bog'langan
(`subject_id`) va profilda fanlar alohida ko'rsatiladi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import Integer, func, select

from bot.database import Subject, Test, TestAttempt, Topic, User, UserTopicProgress


@dataclass
class FanHolati:
    """Bitta fandagi holat."""

    subject_id: int
    kod: str
    nom: str
    belgi: str
    jami: int = 0
    togri: int = 0
    hafta: int = 0
    oxirgi: Optional[datetime] = None
    zaif: list[dict] = field(default_factory=list)

    @property
    def aniqlik(self) -> int:
        return round(self.togri * 100 / self.jami) if self.jami else 0


def _hafta_boshi() -> datetime:
    return datetime.utcnow() - timedelta(days=7)


async def statistika(session, user: User,
                     subject_id: Optional[int] = None) -> dict:
    """Bitta fandagi (yoki umumiy) raqamlar — bitta manbadan.

    `subject_id=None` — barcha fanlar bo'yicha yig'indi.
    Kafolat: `hafta <= jami` (ikkalasi ham `test_attempts` dan).
    """
    so = (select(func.count(TestAttempt.id),
                 func.sum(func.cast(TestAttempt.is_correct, Integer)))
          .where(TestAttempt.user_id == user.id))
    if subject_id:
        so = (so.join(Topic, Topic.id == TestAttempt.topic_id)
                .where(Topic.subject_id == subject_id))
    jami, togri = (await session.execute(so)).one()
    jami = int(jami or 0)
    togri = int(togri or 0)

    hafta_so = (select(func.count(TestAttempt.id))
                .where(TestAttempt.user_id == user.id,
                       TestAttempt.attempted_at > _hafta_boshi()))
    if subject_id:
        hafta_so = (hafta_so.join(Topic, Topic.id == TestAttempt.topic_id)
                            .where(Topic.subject_id == subject_id))
    hafta = int((await session.execute(hafta_so)).scalar() or 0)

    return {
        "subject_id": subject_id,
        "jami": jami,
        "togri": togri,
        "xato": max(0, jami - togri),
        "aniqlik": round(togri * 100 / jami) if jami else 0,
        "hafta": min(hafta, jami),      # hafta jamidan oshmasin
        # Streak — YAGONA manba: `users.streak_days`. `/start` va
        # `/profile` shu maydondan o'qiydi.
        "streak": int(user.streak_days or 0),
        "xp": int(user.xp or 0),
    }


async def fan_kesimi(session, user: User) -> list[FanHolati]:
    """Har fan bo'yicha alohida holat (18-band).

    Faqat o'quvchi HARAKAT QILGAN fanlar qaytadi: hech ishlanmagan
    fanni «0%» deb ko'rsatish odamni chalg'itadi.
    """
    so = (select(Topic.subject_id,
                 func.count(TestAttempt.id),
                 func.sum(func.cast(TestAttempt.is_correct, Integer)),
                 func.max(TestAttempt.attempted_at))
          .join(Topic, Topic.id == TestAttempt.topic_id)
          .where(TestAttempt.user_id == user.id)
          .group_by(Topic.subject_id))

    qatorlar = (await session.execute(so)).all()
    if not qatorlar:
        return []

    fanlar = {f.id: f for f in (await session.execute(
        select(Subject).where(Subject.id.in_([q[0] for q in qatorlar]))
    )).scalars().all()}

    hafta_so = (select(Topic.subject_id, func.count(TestAttempt.id))
                .join(Topic, Topic.id == TestAttempt.topic_id)
                .where(TestAttempt.user_id == user.id,
                       TestAttempt.attempted_at > _hafta_boshi())
                .group_by(Topic.subject_id))
    haftalik = dict((await session.execute(hafta_so)).all())

    natija = []
    for fan_id, jami, togri, oxirgi in qatorlar:
        fan = fanlar.get(fan_id)
        natija.append(FanHolati(
            subject_id=fan_id,
            kod=fan.code if fan else str(fan_id),
            nom=fan.name_uz_lat if fan else f"Fan #{fan_id}",
            belgi=fan.icon if fan else "📘",
            jami=int(jami or 0),
            togri=int(togri or 0),
            hafta=int(haftalik.get(fan_id, 0)),
            oxirgi=oxirgi,
        ))
    natija.sort(key=lambda f: f.jami, reverse=True)
    return natija


async def zaif_mavzular(session, user: User, subject_id: Optional[int] = None,
                        limit: int = 3, eng_kam: int = 5) -> list[dict]:
    """Zaif mavzular — FAQAT berilgan fandan (BUG-004).

    `subject_id` berilmasa o'quvchining JORIY fani olinadi. Hech
    qachon «sukut bo'yicha matematika» bo'lmaydi: audit paytida
    tarixni tanlagan o'quvchi matematika tavsiyalarini ko'rgan edi.
    """
    fan_id = subject_id or getattr(user, "current_subject_id", None)
    so = (select(UserTopicProgress, Topic)
          .join(Topic, Topic.id == UserTopicProgress.topic_id)
          .where(UserTopicProgress.user_id == user.id,
                 UserTopicProgress.total_attempts >= eng_kam)
          .order_by(UserTopicProgress.accuracy_percent.asc())
          .limit(limit))
    if fan_id:
        so = so.where(Topic.subject_id == fan_id)

    return [{"topic_id": t.id, "nom": t.name_uz_lat, "belgi": t.icon,
             "aniqlik": p.accuracy_percent, "urinish": p.total_attempts,
             "subject_id": t.subject_id}
            for p, t in (await session.execute(so)).all()]


async def diagnostika_zaiflari(session, user: User) -> list[str]:
    """Diagnostikadagi zaif mavzular — joriy fanga tegishlisi.

    `users.placement_weak` — oddiy nomlar ro'yxati va unda FAN yo'q.
    Odam tarixga o'tib ketgan bo'lsa, u yerda matematikaning eski
    diagnostikasi turgan bo'lishi mumkin. Shuning uchun nomlar
    joriy fanning mavzulari bilan solishtiriladi va mos kelmagani
    ko'rsatilmaydi.
    """
    return (await diagnostika_zaiflari_hammasi(session, user))[:3]


async def diagnostika_zaiflari_hammasi(session, user: User) -> list[str]:
    """`diagnostika_zaiflari` ning cheklovsiz shakli (29.09.2026).

    Daraja kutish ekrani 6 tagacha nom va jami sonini ko'rsatadi.
    """
    nomlar = list(getattr(user, "placement_weak", None) or [])
    if not nomlar:
        return []
    fan_id = getattr(user, "current_subject_id", None)
    if not fan_id:
        return nomlar

    fanniki = set((await session.execute(
        select(Topic.name_uz_lat).where(Topic.subject_id == fan_id)
    )).scalars().all())
    return [n for n in nomlar if n in fanniki]


async def diagnostika_boshqa_fandan(session, user: User) -> bool:
    """Oxirgi diagnostika boshqa fandan bo'lganmi (29.09.2026).

    `placement_level`/`placement_weak` da fan yo'q. Zaif ro'yxat bo'sh
    emas-u, bittasi ham joriy fan mavzusiga mos kelmasa — natija
    boshqa fanniki deb hisoblaymiz. (To'liq yechim — sxemada fan
    ustuni, keyingi bosqich.)
    """
    if not (getattr(user, "placement_weak", None) or []):
        return False
    return not await diagnostika_zaiflari_hammasi(session, user)


# ─────────────────────── test sessiyasining yakuni ───────────────────────

async def sessiya_natijasi(session, user: User, *, jami: int, togri: int,
                           javobsiz: int = 0,
                           subject_id: Optional[int] = None) -> dict:
    """Test to'plami yakuni — BITTA hisoblovchi (11, 12-band).

    Bot ham, Mini App ham shu yerdan o'qishi kerak: aks holda bir
    xil urinish uchun ikki xil natija chiqib qolardi.

    `keyingi_qadam` — bitta ANIQ tavsiya. «Yaxshi ketyapsiz» degan
    umumiy gap o'quvchiga nima qilishni aytmaydi; audit aynan shuni
    ko'rsatdi.
    """
    xato = max(0, jami - togri - javobsiz)
    aniqlik = round(togri * 100 / jami) if jami else 0
    zaif = await zaif_mavzular(session, user, subject_id=subject_id, limit=1)
    eng_zaif = zaif[0] if zaif else None

    if jami and togri == jami:
        qadam = "Keyingi mavzuga o'tishingiz mumkin."
    elif eng_zaif and eng_zaif["aniqlik"] < 60:
        qadam = (f"«{eng_zaif['nom']}» mavzusini takrorlang — "
                 f"u yerda {eng_zaif['aniqlik']}% to'g'ri.")
    elif xato:
        qadam = "Xatolaringizni ko'rib chiqing — sabablari takrorlanadi."
    else:
        qadam = "Yangi to'plam bilan davom eting."

    return {
        "jami": jami,
        "togri": togri,
        "xato": xato,
        "javobsiz": javobsiz,
        "aniqlik": aniqlik,
        "eng_zaif": eng_zaif,
        "keyingi_qadam": qadam,
    }
