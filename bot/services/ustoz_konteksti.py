# -*- coding: utf-8 -*-
"""Mavzu ustoziga beriladigan kontekst — u nimani bilib turadi.

NEGA ALOHIDA MODUL. Suhbat sifati kontekstga bog'liq. Ustozga faqat
mavzu NOMI berilsa, u umumiy bilimdan gapiradi: javob to'g'ri
chiqishi mumkin, lekin atamalar va usul kursnikidan farq qiladi va
o'quvchi ikki xil tushuntirish orasida qoladi.

Shuning uchun ustozga uchta narsa beriladi (04.09.2026 qarori):

    1. mavzu va qism-mavzular nomlari  — chegara shu yerdan boshlanadi
    2. nazariya qo'llanmasining MATNI  — kursning o'z ta'riflari
    3. o'quvchining shu mavzudagi XATO savollari — suhbat aynan
       bo'shliqdan boshlansin

Uchinchisi eng qimmatlisi: ustoz «nimadan boshlaymiz» deb so'ramaydi,
o'zi ko'radi.

HAJM CHEGARASI. Kontekst har xabarda modelga qayta yuboriladi, ya'ni
uzunligi to'g'ridan-to'g'ri pulga aylanadi. Bitta qismning nazariyasi
~3800 belgi, mavzuda esa 4 tagacha qism bo'ladi. Shuning uchun matn
`NAZARIYA_CHEGARA` gacha qirqiladi — qism boshidagi ta'riflar eng
foydali qismi, ular birinchi keladi.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field

from sqlalchemy import desc, select

from bot.database import Test, TestAttempt, Topic, User

log = logging.getLogger(__name__)

# Nazariya matni shuncha belgidan oshmasin (taxminan 500 so'z).
NAZARIYA_CHEGARA = 3000
# Bitta qismdan olinadigan ulush — bir qism qolganini yutib
# yubormasin.
QISM_CHEGARA = 1200
# Suhbat boshida ko'rsatiladigan xato savollar soni.
XATO_SONI = 3


@dataclass
class MavzuKonteksti:
    """Ustoz suhbat davomida bilib turadigan hamma narsa."""

    topic_id: int
    mavzu: str
    fan: str = ""
    qismlar: list = field(default_factory=list)
    nazariya: str = ""
    xatolar: list = field(default_factory=list)

    def matn(self) -> str:
        """Modelga beriladigan ko'rinish."""
        boblar = [f"FAN: {self.fan}" if self.fan else "",
                  f"MAVZU: {self.mavzu}"]
        if self.qismlar:
            boblar.append("QISM-MAVZULAR:\n"
                          + "\n".join(f"  {i}. {q}"
                                      for i, q in enumerate(self.qismlar, 1)))
        if self.nazariya:
            boblar.append("KURS QO'LLANMASIDAN (faqat shundan gapir):\n"
                          + self.nazariya)
        if self.xatolar:
            boblar.append(
                "O'QUVCHI SHU MAVZUDA XATO QILGAN SAVOLLAR:\n"
                + "\n".join(f"  • {x}" for x in self.xatolar))
        return "\n\n".join(b for b in boblar if b)


async def _nazariya_matni(session, topic_id: int) -> str:
    """Qism-mavzu qo'llanmalaridan matn (PDF dan o'qiladi).

    PyMuPDF bo'lmasa yoki fayl ochilmasa — bo'sh qaytadi. Bu halokat
    emas: ustoz nomlar va xatolar bilan ham ishlaydi, faqat
    tushuntirishi kursnikidan biroz uzoqroq bo'ladi.
    """
    from bot.services import nazariya_pdf as npdf

    try:
        qismlar = await npdf.mavzu_qismlari(session, topic_id)
    except Exception:
        log.exception("Nazariya qismlari olinmadi: topic=%s", topic_id)
        return ""
    if not qismlar:
        return ""

    try:
        import fitz  # PyMuPDF
    except ImportError:
        log.warning("PyMuPDF yo'q — ustozga nazariya matni berilmadi")
        return ""

    boblaklar = []
    yigilgan = 0
    for qism, fayl in qismlar:
        if yigilgan >= NAZARIYA_CHEGARA:
            break
        try:
            with fitz.open(str(fayl)) as hujjat:
                xom = "\n".join(bet.get_text() for bet in hujjat)
        except Exception:
            log.exception("Nazariya o'qilmadi: %s", fayl)
            continue
        tozalangan = " ".join(xom.split())
        if not tozalangan:
            continue
        ulush = min(QISM_CHEGARA, NAZARIYA_CHEGARA - yigilgan)
        boblaklar.append(f"[{qism.name}]\n{tozalangan[:ulush]}")
        yigilgan += min(len(tozalangan), ulush)

    return "\n\n".join(boblaklar)


async def _xato_savollar(session, user: User, topic_id: int) -> list:
    """O'quvchi shu mavzuda oxirgi urinishda XATO qilgan savollar.

    «Oxirgi urinish» muhim: keyin tuzatgan savol bo'shliq emas.
    """
    qatorlar = (await session.execute(
        select(TestAttempt.test_id, TestAttempt.is_correct,
               TestAttempt.selected_option_id)
        .where(TestAttempt.user_id == user.id,
               TestAttempt.topic_id == topic_id)
        .order_by(desc(TestAttempt.attempted_at))
        .limit(60))).all()

    oxirgi = {}
    for test_id, ok, tanlangan in qatorlar:
        if test_id not in oxirgi:
            oxirgi[test_id] = (ok, tanlangan)

    xato_idlar = [t for t, (ok, _) in oxirgi.items() if not ok][:XATO_SONI]
    if not xato_idlar:
        return []

    from bot.services import latex_render

    testlar = (await session.execute(
        select(Test).where(Test.id.in_(xato_idlar)))).scalars().all()

    chiqdi = []
    for test in testlar:
        savol = latex_render.to_unicode_inline(test.question_text or "")
        savol = " ".join(savol.split())[:200]
        _ok, tanlangan = oxirgi[test.id]
        chiqdi.append(
            f"{savol} — o'quvchi «{tanlangan}» dedi, "
            f"to'g'risi «{test.correct_option_id}»")
    return chiqdi


async def kontekst_yig(session, user: User, topic_id: int) -> MavzuKonteksti:
    """Ustoz uchun to'liq kontekst."""
    from bot.database import Subject, Subtopic

    topic = (await session.execute(
        select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if topic is None:
        return MavzuKonteksti(topic_id=topic_id, mavzu="")

    fan = (await session.execute(
        select(Subject.name_uz_lat)
        .where(Subject.id == topic.subject_id))).scalar() or ""

    qismlar = (await session.execute(
        select(Subtopic.name).where(Subtopic.topic_id == topic_id)
        .order_by(Subtopic.order, Subtopic.id))).scalars().all()

    return MavzuKonteksti(
        topic_id=topic_id,
        mavzu=topic.name_uz_lat or "",
        fan=fan,
        qismlar=[q for q in qismlar if q][:12],
        nazariya=await _nazariya_matni(session, topic_id),
        xatolar=await _xato_savollar(session, user, topic_id),
    )
