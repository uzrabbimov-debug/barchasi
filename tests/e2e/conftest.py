# -*- coding: utf-8 -*-
"""E2E sinovlar uchun muhit: alohida baza va soxta tarmoq.

JONLI BAZAGA TEGILMAYDI. Bu shart qat'iy tekshiriladi — birinchi
urinishda sinov haqiqiy `data/ai_ustoz.db` ga yozmoqchi bo'ldi va uni
faqat tasodif (`UNIQUE constraint`) to'xtatdi.

Sabab: `bot.database` import paytida `engine` ni yaratadi va u
`settings.DATABASE_URL` dan o'qiydi. Ya'ni manzil `bot.*` dan
BIRORTASI import qilinishidan OLDIN qo'yilishi shart — shuning uchun
u shu faylning eng boshida, modul darajasida o'rnatiladi.
"""
from __future__ import annotations

import os
import tempfile
from pathlib import Path

# ── ENG BIRINCHI: baza manzili ──────────────────────────────────
# Bu satrlar `import`lardan ham oldin turishi kerak.
_VAQTINCHALIK = Path(tempfile.mkdtemp(prefix="uzzehn_e2e_")) / "e2e.db"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_VAQTINCHALIK.as_posix()}"
os.environ.setdefault("BOT_TOKEN", "1:sinov")
os.environ["DEV_AUTH_BYPASS"] = "false"

import asyncio  # noqa: E402

import pytest  # noqa: E402


def _bazani_tekshir() -> None:
    """Engine HAQIQATAN vaqtinchalik faylga qaragan bo'lsin.

    Agar `bot.database` allaqachon boshqa manzil bilan yuklangan
    bo'lsa (masalan butun to'plam bir jarayonda ishlayotgan bo'lsa),
    sinov JONLI bazaga yozib yuborishi mumkin. Bunday holatda
    davom etmaymiz.
    """
    from bot.database import engine

    manzil = str(engine.url)
    if _VAQTINCHALIK.name not in manzil:
        pytest.exit(
            "E2E sinovlari jonli bazaga qaratilgan — to'xtatildi.\n"
            f"  kutilgan : {_VAQTINCHALIK}\n"
            f"  amaldagi : {manzil}\n"
            "Alohida ishga tushiring:  pytest tests/e2e",
            returncode=1)


@pytest.fixture(scope="session")
def muhit():
    """Dispatcher, bot va o'quv ma'lumoti — bir marta quriladi."""
    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode

    from tests.e2e.harness import UshlovchiSession

    _bazani_tekshir()

    session = UshlovchiSession()
    bot = Bot(token="1:sinov", session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    from bot.main import qur_dispatcher

    dp = qur_dispatcher()
    asyncio.run(_bazani_tayyorla())
    return dp, bot, session


async def _bazani_tayyorla():
    """Bo'sh bazada sxema + minimal o'quv ma'lumoti.

    Ataylab KICHIK: bitta fan, ikkita mavzu, to'rtta qism-mavzu va
    har usulga 12 tadan savol. Maqsad — o'quvchi yo'lini bosib
    o'tish, kontent hajmini sinash emas.
    """
    from bot.database import (Base, MethodType, SessionLocal, Subject,
                              Subtopic, Test, Topic, engine)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with SessionLocal() as s:
        s.add(Subject(id=1, code="math", name_uz_lat="Matematika",
                      name_uz_cyr="Математика", icon="🧮", order=1,
                      is_active=True))
        for tid, nom in ((1, "Natural sonlar"), (2, "Kasrlar")):
            s.add(Topic(id=tid, code=f"t{tid}", name_uz_lat=nom,
                        name_uz_cyr=nom, icon="📘", order=tid,
                        target_goal="both", subject_id=1,
                        section_no=1, section="Sonlar"))
        await s.commit()

        for tid in (1, 2):
            for qi in (1, 2):
                qid = tid * 10 + qi
                s.add(Subtopic(id=qid, topic_id=tid, name=f"Qism {qid}",
                               order=qi, source_id=qid))
                s.add(MethodType(id=qid, subtopic_id=qid, topic_id=tid,
                                 section_no=1, name=f"Usul {qid}", order=qi,
                                 source_id=qid))
        await s.commit()

        n = 0
        for tid in (1, 2):
            for qi in (1, 2):
                qid = tid * 10 + qi
                for k in range(12):
                    n += 1
                    s.add(Test(
                        id=n, topic_id=tid, method_type_id=qid,
                        question_text=f"{qid}-usul, {k + 1}-savol: 2+2=?",
                        options=[{"id": "A", "text": "4"},
                                 {"id": "B", "text": "5"},
                                 {"id": "C", "text": "6"},
                                 {"id": "D", "text": "7"}],
                        correct_option_id="A",
                        explanation="Ikki qo'shuv ikki — to'rt.",
                        difficulty=1, source="sinov",
                        is_premium_only=False, is_published=True))
        await s.commit()


_raqam = [0]


@pytest.fixture()
def oquvchi(muhit):
    """Har sinovga YANGI o'quvchi — biri ikkinchisiga ta'sir qilmasin."""
    from tests.e2e.harness import Oquvchi

    dp, bot, session = muhit
    _raqam[0] += 1
    return Oquvchi(dp, bot, session, tg_id=600000 + _raqam[0],
                   ism=f"Sinovchi{_raqam[0]}")
