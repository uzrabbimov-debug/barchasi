# -*- coding: utf-8 -*-
"""Mini ilova uchun O'RGANISH oqimi — botdagi dvigatelning o'zi.

Talab (02.09.2026): mini ilovada ham botdagi oqim aynan takrorlansin,
model (API) ishlatilmasin — hamma narsa bazadan va tayyor
qo'llanmalardan.

Shuning uchun bu modul yangi mantiq yozmaydi: u `bot/services/oquv/adaptiv`,
`namuna`, `nazariya_pdf`, `misol_kesish` xizmatlarini chaqiradi. Botda
qoida o'zgarsa, mini ilovada ham o'sha zahoti o'zgaradi — ikki nusxa
mantiq bo'lmaydi.

Oqim:
    GET  /api/j/holat                 — bot tanlagan mavzu va holati
    POST /api/j/olchov                — 30 talik o'lchov to'plami
    POST /api/j/qism                  — qism sessiyasi: namunalar + test
    POST /api/j/video-sora            — videoni bot chatiga yuborish
    POST /api/j/javob                 — javobni yozish
    POST /api/j/bilmadim              — «bilmadim» ni yozish
    GET  /api/j/nazariya/{qism_id}    — nazariya betlari (nechta)
    GET  /api/j/rasm/nazariya/{qism_id}/{bet}
    GET  /api/j/rasm/namuna/{usul_id}/{bet}
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select

from bot.config import settings
from bot.database import Lesson, MethodType, SessionLocal, Subtopic, Test, Topic
from bot.services import adaptiv, misol_kesish, namuna, nazariya_pdf
from bot.services.oquv.test_engine import (
    check_daily_limit, is_premium, record_attempt,
)
from webapp.deps import AuthUser, get_current_user, get_db_user

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/j", tags=["journey"])


async def rasm_kirishi(t: str = "") -> AuthUser:
    """Rasm yo'llari uchun kirish — belgi MANZILDA keladi.

    Nega alohida. Rasm `<img src="...">` orqali yuklanadi, brauzer esa
    unga o'z sarlavhalarimizni (`X-Telegram-Init-Data`) qo'sha olmaydi.
    Shuning uchun rasm so'rovida belgi manzilning `?t=` qismida
    yuboriladi — u ham HMAC bilan imzolangan.
    """
    from webapp.belgi import tekshir as belgini_tekshir

    tg_id, sabab = belgini_tekshir(t)
    if tg_id:
        return AuthUser(tg_id=tg_id)
    raise HTTPException(401, f"Rasm uchun kirish yo'q ({sabab})")


@router.get("/belgi")
async def rasm_belgisi(auth: AuthUser = Depends(get_current_user)):
    """Rasm yo'llari uchun yangi belgi.

    Nega kerak. Nazariya beti `<img src="...">` bilan yuklanadi, brauzer
    esa unga `X-Telegram-Init-Data` sarlavhasini qo'sha olmaydi —
    shuning uchun rasm so'rovi FAQAT manzildagi `?t=` belgisini qabul
    qiladi (`rasm_kirishi`).

    Belgi esa mini ilova havolasidan kelardi va ikki holatda yo'q
    edi: ilova BotFather menyu tugmasidan ochilganda (havolada `?t=`
    yo'q) va belgi muddati (2 soat) o'tganda. O'shanda bet SONI
    ko'rinardi (u `initData` bilan ishlaydi), rasmning o'zi esa 401
    olib «singan rasm» bo'lib qolardi — o'quvchi «1/2-bet» yozuvini
    ko'rib, ostida bo'sh kvadrat ko'rardi.

    Endi mijoz shu yerdan yangi belgi so'raydi: `initData` bilan
    tasdiqlanadi, belgi esa faqat rasm manzillariga qo'yiladi.
    """
    from webapp.belgi import yasa

    return {"belgi": yasa(auth.tg_id)}


async def _premium_shart(session, auth: AuthUser):
    """Nazariya, yechim va tahlil — kurs a'zolariga.

    Bepul o'quvchi testlarni ishlaydi (kunlik chegara bilan), lekin
    tushuntirish va nazariya kursning o'zagi — ular uchun yoziladi.
    """
    user = await get_db_user(auth, session)
    if not is_premium(user):
        raise HTTPException(403, "premium_kerak")
    return user


def _savol(test: Test, illyustratsiyalar: dict | None = None) -> dict:
    return {
        "id": test.id,
        "matn": test.question_text,
        "variantlar": test.options,
        # Tayyor savol rasmi (chizma, formula) — bo'lsa matn o'rniga shu
        "rasm": f"/api/savol-rasm/{test.id}" if getattr(test, "image_path", None) else None,
        # Illyustratsiya (xarita, foto) — matn va variantlar BILAN birga,
        # ularning ustida. `rasm` bo'lsa doim None (`savol_illyustratsiya`).
        "illyustratsiya": (illyustratsiyalar or {}).get(test.id),
    }


async def _korinadigan(session, toplam) -> list:
    """Rasm talab qiladigan, lekin tasdiqlangan rasmi yo'q savollarni chiqarib tashlaydi."""
    from bot.services.kontent import savol_illyustratsiya

    return [t for t in toplam if not await savol_illyustratsiya.korinmaydi(session, t)]


async def _illyustratsiyalar(session, toplam) -> dict:
    from bot.services.kontent import savol_illyustratsiya

    natija = {}
    for t in toplam:
        url = await savol_illyustratsiya.illyustratsiya_url(session, t)
        if url:
            natija[t.id] = url
    return natija


def _variantli(toplam: list) -> list:
    """Ochiq (yozma javobli) savolni to'plamdan chiqaradi.

    Mini app javobni FAQAT variant tugmasi bilan oladi — ochiq savol
    u yerda variantsiz, ya'ni javob berib bo'lmaydigan kartaga
    aylanardi. Ular hozircha faqat botda beriladi (05.09.2026);
    mini appga yozma javob maydoni qo'shilganda bu filtr olib
    tashlanadi.
    """
    return [t for t in toplam if (t.answer_kind or "mcq") == "mcq"]


@router.get("/holat")
async def holat(auth: AuthUser = Depends(get_current_user)):
    """Bot tanlagan mavzu: nomi, holati, video/nazariya bor-yo'qligi."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)

        mavzu = await adaptiv.keyingi_mavzu(session, user)
        if mavzu is None:
            return {"tugadi": True}

        qismlar = (await session.execute(
            select(Subtopic).where(Subtopic.topic_id == mavzu.id)
            .order_by(Subtopic.order, Subtopic.id))).scalars().all()

        # Video endi qism mavzuga bog'lanadi. Botdagi `_get_main_lesson`
        # bilan bir xil ma'no: mavzu ochilganda birinchi qism videosi
        # ko'rsatiladi. Eski videolar usul turiga bog'langan — ular ham
        # o'sha qismning videosi hisoblanadi, aks holda mini appda
        # «video yo'q» ko'rinib, botda chiqib turardi.
        qism_idlar = [q.id for q in qismlar]
        videoli: set[int] = set()
        if qism_idlar:
            videoli = {r[0] for r in (await session.execute(
                select(Lesson.subtopic_id).where(
                    Lesson.subtopic_id.in_(qism_idlar),
                    Lesson.is_published.is_(True)))).all() if r[0]}
            videoli |= {r[0] for r in (await session.execute(
                select(MethodType.subtopic_id)
                .join(Lesson, Lesson.method_type_id == MethodType.id)
                .where(MethodType.subtopic_id.in_(qism_idlar),
                       Lesson.is_published.is_(True)))).all() if r[0]}

        tahlil = await adaptiv.mavzu_tahlili(session, user.id, mavzu.id)
        ozlashtirilgan = {q.subtopic_id for q in tahlil.qismlar
                          if q.ozlashtirilganmi}

        return {
            "tugadi": False,
            "mavzu": {"id": mavzu.id, "nom": mavzu.name_uz_lat,
                      "belgi": mavzu.icon},
            "video_bor": bool(qism_idlar and qism_idlar[0] in videoli),
            "chegara": settings.TOPIC_PASS_THRESHOLD,
            "premium": is_premium(user),
            "qismlar": [
                {"id": q.id, "nom": q.name,
                 "ozlashtirilgan": q.id in ozlashtirilgan,
                 "video_bor": q.id in videoli,
                 "nazariya_bor": nazariya_pdf.qism_fayli(q.id) is not None}
                for q in qismlar
            ],
        }


class MavzuSorovi(BaseModel):
    topic_id: int


@router.post("/olchov")
async def olchov(req: MavzuSorovi, auth: AuthUser = Depends(get_current_user)):
    """30 talik o'lchov to'plami — botdagi bilan bir xil dvigateldan."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)

        if not is_premium(user) and not await check_daily_limit(session, user):
            raise HTTPException(403, "Bugungi bepul limit tugadi")

        # Sessiya hajmi BOT bilan bir xil qoidadan olinadi.
        #
        # Ilgari bu yerda `settings.JOURNEY_QUESTIONS` (30) turardi:
        # botda 5 ta savol bilan chegaralangan bepul o'quvchi mini
        # ilovaga o'tib 30 tasini olardi — tarif shu teshikdan oqib
        # ketardi. Ekranga qarab bilinmasdi, chunki ikkala oqim ham
        # «ishlayotgan» ko'rinardi.
        from bot.services import tarif

        toliq = await adaptiv.toplam_hajmi(session, req.topic_id,
                                           settings.JOURNEY_QUESTIONS)
        soni = tarif.sessiya_hajmi(user, toliq)
        toplam = await adaptiv.mavzu_toplami(session, user, req.topic_id,
                                             soni=soni)
        toplam = await _korinadigan(session, toplam)
        if not toplam:
            _fan = (await session.execute(select(Topic.subject_id).where(Topic.id == req.topic_id))).scalar()
            raise HTTPException(404, "Ushbu bo‘lim yangi darslik asosida yangilanmoqda. Yangi testlar tez orada joylashtiriladi."
                                if _fan == 5 else "Bu mavzuda savol yo'q")

        ill = await _illyustratsiyalar(session, toplam)
        return {
            "turi": "olchov",
            "bilmadim_bor": False,  # 03.09.2026: tugma olib tashlandi
            "yechim_bor": False,
            "savollar": [_savol(t, ill) for t in _variantli(toplam)],
            # Ekranda ko'rsatish uchun: bepulga qolgan savol soni
            # (premiumda -1 = cheksiz).
            "qolgan_bepul": tarif.qolgan_savol(user),
        }


class VideoSorovi(BaseModel):
    topic_id: int
    qism_id: int | None = None


@router.post("/video-sora")
async def video_sora(req: VideoSorovi,
                     auth: AuthUser = Depends(get_current_user)):
    """Videoni BOT chatiga yuboradi, mini app esa yopiladi.

    Nega shunday. Mini appda videoni to'g'ridan-to'g'ri o'ynatib
    bo'lmaydi: u Telegram serverida `file_id` bilan yotadi va ochiq
    havolasi yo'q. Botga yuborish esa tayyor yo'l — `_send_lesson_video`
    da uch bosqichli zaxira bor (`file_id` -> kanal nusxasi -> havola).

    Tartib muhim: mini app AVVAL shu so'rovni yuboradi, javob kelgach
    o'zini yopadi. Teskarisi ishlamaydi — yopilgan sahifadan so'rov
    chiqmaydi.
    """
    async with SessionLocal() as session:
        user = await _premium_shart(session, auth)

        # Mantiq botdan olinadi — ikki nusxa bo'lmasin.
        from bot.handlers.oquv.journey import _get_main_lesson, _qism_darsi

        dars = None
        if req.qism_id:
            dars = await _qism_darsi(session, req.qism_id)
        if dars is None:
            dars = await _get_main_lesson(session, req.topic_id)
        if dars is None:
            raise HTTPException(404, "Bu qismda video yo'q")

        from aiogram import Bot

        from bot.handlers.oquv.journey import _send_lesson_video

        bot = Bot(token=settings.BOT_TOKEN)
        try:
            yuborildi = await _send_lesson_video(
                bot, user.tg_user_id, dars,
                caption=f"🎬 {dars.title or 'Video dars'}")
            if yuborildi:
                await bot.send_message(
                    user.tg_user_id,
                    "Videoni ko'rib bo'lgach mini ilovaga qayting 👆")
        finally:
            await bot.session.close()

    if not yuborildi:
        raise HTTPException(502, "Video yuborilmadi")
    return {"yuborildi": True}


class QismSorovi(BaseModel):
    topic_id: int
    qism_id: int


@router.post("/qism")
async def qism(req: QismSorovi, auth: AuthUser = Depends(get_current_user)):
    """Qism sessiyasi: har misol turi uchun namuna, so'ng testlar."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)

        # Bu yo'lda kunlik chegara UMUMAN tekshirilmasdi: bepul
        # o'quvchi `/olchov` da to'siqqa urilib, shu yerdan cheksiz
        # savol olishi mumkin edi. Savol beradigan HAR yo'l chegarani
        # tekshirishi shart — aks holda chegara yo'q bilan barobar.
        if not is_premium(user) and not await check_daily_limit(session, user):
            raise HTTPException(403, "Bugungi bepul limit tugadi")

        mavzu = (await session.execute(
            select(Topic).where(Topic.id == req.topic_id))).scalar_one_or_none()
        if mavzu is None:
            raise HTTPException(404, "Mavzu topilmadi")

        reja = await adaptiv.qism_rejasi(session, user, req.topic_id,
                                         req.qism_id)
        if not reja:
            toplam = await adaptiv.qism_toplami(session, user, req.topic_id,
                                                req.qism_id)
            # Qismda savol qolmagan bo'lsa ham o'quvchi boshi berk
            # ko'chada qolmasin: MAVZUNING o'zidan qisqa to'plam
            # beriladi. Ilgari bu yerda 404 qaytardi va ekranda
            # «Bu qismda savol qolmadi» + «Orqaga» dan boshqa hech
            # narsa bo'lmasdi (foydalanuvchi skrinshoti, 03.09.2026).
            if not toplam:
                toplam = await adaptiv.mavzu_toplami(
                    session, user, req.topic_id, soni=adaptiv.QISM_MIN)
            toplam = await _korinadigan(session, toplam)
            if not toplam:
                raise HTTPException(404, "Bu mavzuda savol yo'q")
            ill = await _illyustratsiyalar(session, toplam)
            return {"turi": "qism", "bilmadim_bor": False, "yechim_bor": True,
                    "namunalar": [],
                    "savollar": [_savol(t, ill)
                                 for t in _variantli(toplam)]}

        # Namuna bosqichi fanga bog'liq: tarixda «misol turi» yo'q va
        # `sample_solved` da tasnif ta'rifi turadi (izoh:
        # `namuna.NAMUNASIZ_FANLAR`). Mini app botdan farq qilmasin.
        namunalar = []
        if namuna.namuna_bosqichi_bormi(mavzu):
            for usul, _savollar in reja:
                rasmlar = await namuna.usul_namunasi(session, mavzu, usul)
                if rasmlar:
                    namunalar.append({"usul_id": usul.id, "nom": usul.name,
                                      "betlar": len(rasmlar)})

        # Uch bosqich botdagi bilan bir xil: ko'r -> birga qil ->
        # o'zing qil. Ajratishni ham BOT qiladi (`_birga_ajrat`) —
        # ikki nusxa mantiq bo'lmasin, aks holda mini app boshqa
        # savollarni «birga» deb ko'rsatib qo'yadi.
        from bot.handlers.oquv.journey import _birga_ajrat

        toplam = [t for _, savollar in reja for t in savollar]
        birga_idlar, qolgan = _birga_ajrat(reja, toplam)
        korinadi = {t.id for t in await _korinadigan(session, toplam)}
        qolgan = [t for t in qolgan if t.id in korinadi]
        birgalar = _variantli([t for t in toplam if t.id in set(birga_idlar) and t.id in korinadi])

        ill = await _illyustratsiyalar(session, toplam)
        return {
            "turi": "qism",
            "bilmadim_bor": False,
            "yechim_bor": True,
            "namunalar": namunalar,
            # Yechimi OLDIN ko'rsatiladigan mashq savollari — ballga
            # qo'shilmaydi (`/javob` ga `birga: true` bilan ketadi)
            "birga": [dict(_savol(t, ill), yechim=(t.explanation or "").strip())
                      for t in birgalar],
            "savollar": [_savol(t, ill) for t in _variantli(qolgan)],
        }


class JavobSorovi(BaseModel):
    test_id: int
    tanlov: str
    soniya: int = 0
    # «Birga ishlaymiz» bosqichi: yechim oldindan ko'rsatilgan, ya'ni
    # ZehnCoin berilmaydi va tahlil buni «o'zlashtirdi» deb sanamaydi.
    # Kunlik seriya esa oshadi — o'quvchi bugun o'qidi.
    birga: bool = False


@router.post("/javob")
async def javob(req: JavobSorovi, auth: AuthUser = Depends(get_current_user)):
    """Javobni yozadi va to'g'ri variantni qaytaradi."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        test = (await session.execute(
            select(Test).where(Test.id == req.test_id))).scalar_one_or_none()
        if test is None:
            raise HTTPException(404, "Savol topilmadi")

        togri, zehncoin = await record_attempt(
            session, user, test, req.tanlov, req.soniya,
            solution_used=req.birga)

        # Darhol nishon: shu javobdan keyin yangi nishon ochilgan bo'lsa qaytaramiz.
        yangi_nishonlar = []
        try:
            from datetime import datetime as _dt
            from zoneinfo import ZoneInfo as _Z
            from bot.services.umumiy import nishonlar as _nishon
            _soat = _dt.now(_Z("Asia/Tashkent")).hour
            _b = await _nishon.tekshir(session, user, soat=_soat)
            yangi_nishonlar = [{"icon": x.icon, "nom": x.name, "xp": x.xp_reward} for x in _b]
        except Exception:
            yangi_nishonlar = []

        return {
            "togri": togri,
            "togri_id": test.correct_option_id,
            "zehncoin": zehncoin,
            "yangi_nishonlar": yangi_nishonlar,
            # Xato javobda yechim darrov ko'rsatiladi — botdagi qoidaning
            # o'zi (journey.py, 04.09.2026). To'g'ri javobda yuborilmaydi.
            "izoh": (None if togri
                     else ((test.explanation or "").strip()[:1200] or None)),
        }


class BilmadimSorovi(BaseModel):
    test_id: int


@router.post("/bilmadim")
async def bilmadim(req: BilmadimSorovi,
                   auth: AuthUser = Depends(get_current_user)):
    """«Bilmadim» — xato javob bo'lib yoziladi (botdagi qoida)."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        test = (await session.execute(
            select(Test).where(Test.id == req.test_id))).scalar_one_or_none()
        if test is None:
            raise HTTPException(404, "Savol topilmadi")

        await record_attempt(session, user, test, "—", 0)
        return {"yozildi": True, "chegara": 5}


@router.get("/yechim/{test_id}")
async def yechim(test_id: int, auth: AuthUser = Depends(get_current_user)):
    """Savol yechimi — BAZADAN (model chaqirilmaydi). Premium."""
    async with SessionLocal() as session:
        await _premium_shart(session, auth)
        test = (await session.execute(
            select(Test).where(Test.id == test_id))).scalar_one_or_none()
        if test is None:
            raise HTTPException(404, "Savol topilmadi")

        matn = (test.explanation or "").strip()
        if len(matn) < 40:
            raise HTTPException(404, "Yechim yozilmagan")
        return {"matn": matn}


@router.get("/nazariya/{qism_id}")
async def nazariya(qism_id: int, auth: AuthUser = Depends(get_current_user)):
    """Qism nazariyasi nechta betdan iborat. Premium."""
    async with SessionLocal() as session:
        await _premium_shart(session, auth)

    betlar = await nazariya_pdf.qism_rasmlari(qism_id)
    return {"betlar": len(betlar)}


@router.get("/rasm/nazariya/{qism_id}/{bet}")
async def rasm_nazariya(qism_id: int, bet: int,
                        auth: AuthUser = Depends(rasm_kirishi)):
    async with SessionLocal() as session:
        await _premium_shart(session, auth)

    betlar = await nazariya_pdf.qism_rasmlari(qism_id)
    if not betlar or bet < 1 or bet > len(betlar):
        raise HTTPException(404, "Bet topilmadi")
    return Response(content=betlar[bet - 1], media_type="image/png")


@router.get("/rasm/namuna/{usul_id}/{bet}")
async def rasm_namuna(usul_id: int, bet: int,
                      auth: AuthUser = Depends(rasm_kirishi)):
    """Misol turi namunasi — kitob qo'llanmasidan yoki bazadan."""
    async with SessionLocal() as session:
        await _premium_shart(session, auth)
        usul = (await session.execute(
            select(MethodType).where(
                MethodType.id == usul_id))).scalar_one_or_none()
        if usul is None:
            raise HTTPException(404, "Misol turi topilmadi")
        mavzu = (await session.execute(
            select(Topic).where(
                Topic.id == usul.topic_id))).scalar_one_or_none()
        if mavzu is None:
            raise HTTPException(404, "Mavzu topilmadi")

        rasmlar = await namuna.usul_namunasi(session, mavzu, usul)

    if not rasmlar or bet < 1 or bet > len(rasmlar):
        raise HTTPException(404, "Namuna topilmadi")
    return Response(content=rasmlar[bet - 1], media_type="image/png")
