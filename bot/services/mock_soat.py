# -*- coding: utf-8 -*-
"""Mock testning vaqt qorovuli — ogohlantirish va avtomatik yakunlash.

Nega fon vazifasi kerak. Taymer ilgari faqat foydalanuvchi biror tugmani
bosganda tekshirilardi. Ya'ni odam varaqani ochib qo'yib ketsa, vaqt
tugagach ham urinish «davom etmoqda» holatida qolar, natija esa u qaytib
kelib biror tugma bosgandagina hisoblanardi. Reytingda bunday urinish
umuman ko'rinmasdi.

Endi bot har yarim daqiqada faol urinishlarni ko'rib chiqadi:
  • 30, 10 va 5 daqiqa qolganda bir martadan ogohlantiradi;
  • vaqt tugaganda urinishni yakunlab, natijani darhol yuboradi.

Ogohlantirish yuborilgani BAZAGA yoziladi (`warned` ustuni) — bot qayta
ishga tushsa ham takrorlanmaydi.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime

from sqlalchemy import select

from bot.database import SessionLocal, User
from bot.mock_models import MockAttempt, MockTest
from bot.services import mock_store as store

log = logging.getLogger(__name__)

# Necha daqiqa qolganda ogohlantiriladi (kamayish tartibida)
OGOHLANTIRISHLAR = (30, 10, 5)

# Qorovul qadami. 30 soniya yetarli: eng qisqa ogohlantirish oynasi
# 5 daqiqa, ya'ni kechikish sezilmaydi, yuk esa deyarli nol.
QADAM_SEKUND = 30


def _qolgan_daqiqa(urinish: MockAttempt, mock: MockTest) -> float | None:
    """Taymersiz rejimda None."""
    if (urinish.timer_mode or mock.timer_mode) != "timed":
        return None
    ketgan = (datetime.utcnow() - urinish.started_at).total_seconds()
    return (mock.time_limit_min * 60 - ketgan) / 60


def _yuborilgan(urinish: MockAttempt) -> set[int]:
    xom = (urinish.warned or "").strip()
    return {int(x) for x in xom.split(",") if x.strip().isdigit()}


async def _bir_aylanish(bot) -> None:
    async with SessionLocal() as session:
        urinishlar = (await session.execute(
            select(MockAttempt).where(MockAttempt.is_finished == False)
        )).scalars().all()

        for urinish in urinishlar:
            mock = await store.mock_ol(session, urinish.mock_id)
            if mock is None:
                continue

            qolgan = _qolgan_daqiqa(urinish, mock)
            if qolgan is None:
                continue

            tg_id = (await session.execute(
                select(User.tg_user_id).where(User.id == urinish.user_id)
            )).scalar_one_or_none()
            if not tg_id:
                continue

            # ── Vaqt tugadi: yakunlaymiz va natijani yuboramiz ──────────
            if qolgan <= 0:
                try:
                    n = await store.natija(session, urinish, saqla=True,
                                           vaqt_tugadi=True)
                except Exception as e:
                    log.error("Urinish %s yakunlanmadi: %s", urinish.id, e)
                    continue

                # Ball ishonchli bo'lmaguncha (guruh to'lmagan yoki
                # natija rejimi yopiq) faqat javoblar ko'rsatiladi —
                # botdagi yakunlash ekrani bilan bir xil qoida.
                matn = (
                    f"⏰ <b>Vaqt tugadi</b> — {mock.name}\n\n"
                    f"Test avtomatik yakunlandi.\n"
                    f"✅ {n.togri} · ❌ {n.xato} · ⬜ {n.bosh}\n"
                )
                if store.ball_ochiqmi(mock, n):
                    matn += (f"📐 <b>{n.t_ball:g} T-ball</b> · "
                             f"🏅 <b>{n.daraja}</b>\n\n"
                             "To'liq tahlil uchun /mock → natijalar.")
                else:
                    matn += ("\n📢 <b>Ballar tez orada guruhda e'lon "
                             "qilinadi.</b>")
                try:
                    await bot.send_message(tg_id, matn)
                except Exception:
                    pass          # bloklagan yoki chatni o'chirgan foydalanuvchi
                continue

            # ── Ogohlantirishlar ───────────────────────────────────────
            yuborilgan = _yuborilgan(urinish)
            for chegara in OGOHLANTIRISHLAR:
                if chegara in yuborilgan:
                    continue
                # Chegaradan endigina o'tgan bo'lsa (qadamdan kichik oyna)
                if qolgan <= chegara:
                    try:
                        await bot.send_message(
                            tg_id,
                            f"⏳ <b>{chegara} daqiqa qoldi</b> — {mock.name}\n\n"
                            "Javob berilmagan topshiriqlarni tekshiring: "
                            "bo'sh qolgani 0 ball beradi.")
                    except Exception:
                        pass
                    yuborilgan.add(chegara)

            yangi = ",".join(str(x) for x in sorted(yuborilgan))
            if yangi != (urinish.warned or ""):
                urinish.warned = yangi
                await session.commit()


async def mock_soat_loop(bot) -> None:
    """Cheksiz aylanma — `main.py` da fon vazifasi sifatida ishga tushadi."""
    log.info("Mock vaqt qorovuli ishga tushdi (%s soniyada bir)", QADAM_SEKUND)
    while True:
        try:
            await _bir_aylanish(bot)
        except Exception as e:
            log.error("Mock qorovulida xato: %s", e, exc_info=True)
        await asyncio.sleep(QADAM_SEKUND)
