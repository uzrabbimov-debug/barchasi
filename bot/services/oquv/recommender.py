"""Keyingi qadam tavsiyachisi — bot doim "endi nima qilay?" ga aniq javob beradi.

Ustuvorlik (mantiqiy ketma-ketlik):
  1. QAYTA    — boshlangan, lekin 80% ga yetmagan mavzu (boshlaganni tugat)
  2. DAVOM    — ketma-ketlikdagi keyingi yangi mavzu (dastur bo'yicha)
  3. TAKRORLA — ancha oldin o'zlashtirilgan mavzu (unutilmasin)
  4. TUGADI   — hamma mavzu o'zlashtirilgan

Tavsiya HAR DOIM dastur tartibini (Topic.order) hurmat qiladi —
o'quvchi asosni tashlab, murakkabga sakrab ketmaydi.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import User, Topic, UserTopicProgress

REVIEW_AFTER_DAYS = 21   # o'zlashtirilgan mavzu shundan keyin takrorlashga chiqadi


@dataclass
class Step:
    kind: str                  # repeat | continue | review | done
    topic: Optional[Topic]
    title: str                 # "🔁 Qayta ishlang"
    reason: str                # nega aynan shu
    # umumiy progress
    mastered: int = 0
    total: int = 0
    percent: int = 0
    section: str = ""
    section_no: int = 0
    section_total: int = 0
    section_mastered: int = 0


async def next_step(session: AsyncSession, user: User) -> Step:
    sid = getattr(user, "current_subject_id", 1) or 1

    topics = (await session.execute(
        select(Topic).where(Topic.subject_id == sid, Topic.section_no > 0).order_by(Topic.order)
    )).scalars().all()
    if not topics:
        return Step("done", None, "📭 Mavzu yo'q", "Bu fanda hali mavzular qo'shilmagan.")

    progs = (await session.execute(
        select(UserTopicProgress).where(UserTopicProgress.user_id == user.id)
    )).scalars().all()
    pmap = {p.topic_id: p for p in progs}

    total = len(topics)
    mastered = sum(1 for t in topics if pmap.get(t.id) and pmap[t.id].mastered)
    percent = int(mastered * 100 / total) if total else 0

    def _fill(step: Step) -> Step:
        step.mastered, step.total, step.percent = mastered, total, percent
        if step.topic:
            step.section = step.topic.section or ""
            step.section_no = step.topic.section_no or 0
            sec = [t for t in topics if t.section_no == step.topic.section_no]
            step.section_total = len(sec)
            step.section_mastered = sum(1 for t in sec if pmap.get(t.id) and pmap[t.id].mastered)
        return step

    # 1) QAYTA — boshlangan, o'zlashtirilmagan (eng oldingisi — dastur tartibida)
    for t in topics:
        p = pmap.get(t.id)
        if p and p.total_attempts > 0 and not p.mastered:
            fails = p.consecutive_fails or 0
            reason = (f"Bu mavzuni boshlagansiz, lekin 80% ga yetmadingiz"
                      + (f" ({fails} marta urinib ko'rdingiz)." if fails else ".")
                      + " Avval shuni yakunlaymiz — asos mustahkam bo'lsin.")
            return _fill(Step("repeat", t, "🔁 Qayta ishlang", reason))

    # 2) DAVOM — keyingi yangi mavzu (tartib bo'yicha)
    for t in topics:
        if t.id not in pmap or pmap[t.id].total_attempts == 0:
            reason = (f"Dastur bo'yicha navbatdagi mavzu "
                      f"({t.section or 'Blok'} · {t.order}/{total}).")
            return _fill(Step("continue", t, "▶️ Keyingi mavzu", reason))

    # 3) TAKRORLA — ancha oldin o'zlashtirilgan
    cutoff = datetime.utcnow() - timedelta(days=REVIEW_AFTER_DAYS)
    stale = [t for t in topics
             if (p := pmap.get(t.id)) and p.mastered
             and p.last_attempt_at and p.last_attempt_at < cutoff]
    if stale:
        t = stale[0]
        p = pmap[t.id]
        days = (datetime.utcnow() - p.last_attempt_at).days
        return _fill(Step("review", t, "🔄 Takrorlang",
                          f"Bu mavzuni {days} kun oldin o'zlashtirgansiz — esdan chiqmasin."))

    # 4) TUGADI
    return _fill(Step("done", None, "🏆 Dastur tugadi!",
                      "Barcha mavzular o'zlashtirilgan. Mock test bilan sinab ko'ring!"))


def render(step: Step) -> str:
    """Tavsiyani matn qilib chiqarish."""
    bar_len = 10
    filled = int(step.percent / 100 * bar_len)
    bar = "▰" * filled + "▱" * (bar_len - filled)

    lines = [f"🎯 <b>Keyingi qadam</b>\n"]
    if step.topic:
        lines.append(f"{step.title}: <b>{step.topic.icon} {step.topic.name_uz_lat}</b>")
        lines.append(f"<i>{step.reason}</i>\n")
        if step.section:
            lines.append(f"📦 Blok {step.section_no}: {step.section} "
                         f"({step.section_mastered}/{step.section_total})")
    else:
        lines.append(f"{step.title}")
        lines.append(f"<i>{step.reason}</i>\n")

    lines.append(f"📊 Umumiy: {bar} <b>{step.percent}%</b> ({step.mastered}/{step.total} mavzu)")
    return "\n".join(lines)
