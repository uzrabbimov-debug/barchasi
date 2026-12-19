# -*- coding: utf-8 -*-
"""Video navbati — Telegram'dan YouTube'ga, kuniga chegara bilan.

NEGA NAVBAT. YouTube Data API kvotasi kunlik 10 000 birlik, bitta
yuklash esa 1600 birlik oladi — ya'ni kuniga ~6 ta video. Mutaxassis
bir kunda 20 ta dars yuklashi mumkin; navbatsiz ularning 14 tasi
xato bilan yo'qolardi va buni hech kim sezmasdi.

Navbat oddiy: `lessons.youtube_holat = "navbatda"` bo'lgan qatorlar.
Alohida jadval qilinmadi — video bilan navbat ikki joyda tursa,
video o'chirilganda navbatda yetim qator qolardi.

TELEGRAM CHEGARASI. Bot API `getFile` 20 MB gacha beradi. Undan
kattasini bot UMUMAN yuklab ololmaydi (bu bizning tanlovimiz emas).
Bunday video `holat = "katta"` bo'lib belgilanadi va Telegram'da
qolaveradi — o'quvchi uchun hech narsa o'zgarmaydi, admin esa
ro'yxatda sababini ko'radi.

ZAXIRA SAQLANADI. `tg_file_id` hech qachon o'chirilmaydi: YouTube
tushsa yoki kanal bloklansa bot Telegram nusxasini beradi.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import func, select

from bot.config import settings
from bot.database import Lesson, SessionLocal, Subject, Topic
from bot.services import youtube

log = logging.getLogger(__name__)

# Necha marta urinib ko'rilsin. Tarmoq uzilishi o'tkinchi, lekin
# «video o'chirilgan» kabi xato hech qachon tuzalmaydi — cheksiz
# urinish kvotani bekorga yeb qo'yardi.
MAKS_URINISH = 3

NAVBATDA = "navbatda"
YUKLANDI = "yuklandi"
KATTA = "katta"
XATO = "xato"


async def navbatga(session, dars: Lesson) -> None:
    """Yangi videoni navbatga qo'yadi (YouTube sozlangan bo'lsa)."""
    if not youtube.sozlangan():
        return
    if dars.youtube_id or dars.youtube_holat:
        return
    dars.youtube_holat = NAVBATDA
    await session.commit()


async def _bugun_yuklangan(session) -> int:
    """Bugun YouTube'ga ketgan videolar soni — kvota hisobi."""
    kecha = datetime.utcnow() - timedelta(hours=24)
    return int((await session.execute(
        select(func.count(Lesson.id)).where(
            Lesson.youtube_sana.isnot(None),
            Lesson.youtube_sana >= kecha))).scalar() or 0)


async def _sarlavha(session, dars: Lesson) -> str:
    """«Fizika · 7-sinf · Nil vodiysi» — kanalda topib bo'ladigan nom."""
    mavzu = (await session.execute(
        select(Topic).where(Topic.id == dars.topic_id))).scalar_one_or_none()
    if mavzu is None:
        return dars.title or "Dars"
    fan = (await session.execute(
        select(Subject).where(
            Subject.id == mavzu.subject_id))).scalar_one_or_none()
    qismlar = [fan.name_uz_lat if fan else None,
               mavzu.section or None,
               mavzu.name_uz_lat]
    return " · ".join(q for q in qismlar if q)[:100]


async def bir_marta(bot) -> dict:
    """Navbatdan kvota yetguncha oladi. Qaytaradi: qisqa hisobot."""
    hisobot = {"yuklandi": 0, "katta": 0, "xato": 0, "qoldi": 0}
    if not youtube.sozlangan():
        return hisobot

    async with SessionLocal() as session:
        qolgan = settings.YOUTUBE_KUNLIK - await _bugun_yuklangan(session)
        if qolgan <= 0:
            hisobot["qoldi"] = int((await session.execute(
                select(func.count(Lesson.id)).where(
                    Lesson.youtube_holat == NAVBATDA))).scalar() or 0)
            return hisobot

        darslar = (await session.execute(
            select(Lesson).where(
                Lesson.youtube_holat == NAVBATDA,
                Lesson.tg_file_id.isnot(None),
                Lesson.youtube_urinish < MAKS_URINISH,
            ).order_by(Lesson.created_at).limit(qolgan))).scalars().all()

        for dars in darslar:
            dars.youtube_urinish = (dars.youtube_urinish or 0) + 1
            try:
                fayl = await bot.get_file(dars.tg_file_id)
            except Exception as e:
                # Telegram katta faylni bermaydi va buni xato bilan
                # aytadi — matnidan ajratib bo'lmaydi, shuning uchun
                # hajm bo'yicha qaraymiz (pastda).
                dars.youtube_holat = XATO
                dars.youtube_xato = "get_file: %s" % str(e)[:200]
                await session.commit()
                hisobot["xato"] += 1
                continue

            if (fayl.file_size or 0) > youtube.TG_FAYL_CHEGARA:
                dars.youtube_holat = KATTA
                dars.youtube_xato = ("Telegram 20 MB dan kattasini "
                                     "bermaydi (%.1f MB)"
                                     % ((fayl.file_size or 0) / 1048576))
                await session.commit()
                hisobot["katta"] += 1
                continue

            try:
                buf = await bot.download_file(fayl.file_path)
                baytlar = buf.read()
            except Exception as e:
                dars.youtube_xato = "yuklab olinmadi: %s" % str(e)[:200]
                await session.commit()
                hisobot["xato"] += 1
                continue

            sarlavha = await _sarlavha(session, dars)
            video_id, xato = await youtube.yukla(
                baytlar, sarlavha, dars.description or "")
            if video_id:
                dars.youtube_id = video_id
                dars.youtube_holat = YUKLANDI
                dars.youtube_sana = datetime.utcnow()
                dars.youtube_xato = None
                # `video_url` — mini ilova va bot shu maydonga qaraydi.
                dars.video_url = youtube.havola(video_id)
                hisobot["yuklandi"] += 1
                log.info("YouTube: dars %s -> %s", dars.id, video_id)
            else:
                dars.youtube_xato = xato[:400]
                if dars.youtube_urinish >= MAKS_URINISH:
                    dars.youtube_holat = XATO
                hisobot["xato"] += 1
                log.warning("YouTube yuklanmadi (dars %s): %s", dars.id, xato)
            await session.commit()

        hisobot["qoldi"] = int((await session.execute(
            select(func.count(Lesson.id)).where(
                Lesson.youtube_holat == NAVBATDA))).scalar() or 0)
    return hisobot


async def holat() -> dict:
    """Navbat holati — admin ko'rishi uchun."""
    async with SessionLocal() as session:
        natija = {}
        for h in (NAVBATDA, YUKLANDI, KATTA, XATO):
            natija[h] = int((await session.execute(
                select(func.count(Lesson.id)).where(
                    Lesson.youtube_holat == h))).scalar() or 0)
        natija["bugun"] = await _bugun_yuklangan(session)
        natija["kunlik"] = settings.YOUTUBE_KUNLIK
        natija["sozlangan"] = youtube.sozlangan()
        return natija


# Navbat qanchalik tez-tez tekshirilsin. Kvota kunlik, ya'ni tez
# tekshirishning foydasi yo'q; lekin mutaxassis video tashlagach
# soatlab kutib turmasin.
ORALIQ_SONIYA = 15 * 60


async def navbat_loop(bot) -> None:
    """Fon vazifa: navbatni muntazam yuritadi.

    YouTube sozlanmagan bo'lsa umuman aylanmaydi — bo'sh sikl
    loglarni to'ldirardi va sozlanmaganini yashirardi.
    """
    import asyncio

    if not youtube.sozlangan():
        log.info("YouTube sozlanmagan — video navbati o'chiq")
        return

    log.info("Video navbati ishga tushdi (kuniga %s ta)",
             settings.YOUTUBE_KUNLIK)
    while True:
        try:
            h = await bir_marta(bot)
            if h["yuklandi"] or h["xato"] or h["katta"]:
                log.info("Video navbati: %s", h)
        except Exception:
            # Fon vazifa YIQILMASIN: bir marta xato bo'lgani uchun
            # navbat butunlay to'xtasa, buni hech kim sezmasdi.
            log.exception("Video navbatida kutilmagan xato")
        await asyncio.sleep(ORALIQ_SONIYA)
