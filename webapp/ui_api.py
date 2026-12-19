# -*- coding: utf-8 -*-
"""Mini App 2.0 — o'quvchi ekranlari uchun API (PROMPT 6).

Bu modul YANGI O'QUV MANTIG'I YOZMAYDI. U mavjud xizmatlarni
(`adaptiv`, `nazariya_pdf`, `obuna`, `tarif`, `davom`) chaqiradi va
natijani bitta ekran uchun kerakli shaklga keltiradi: bosh sahifa bir
so'rov bilan chiziladi, ketma-ket o'nta so'rov kutilmaydi.

XAVFSIZLIK (PROMPT 2 qoidasi saqlanadi). Mijoz `user_id`, `subject_id`,
`premium`, `role` yoki ball YUBORMAYDI — hammasi `initData` dan
tasdiqlangan foydalanuvchi bo'yicha serverda aniqlanadi. Mavzu ID si
kelsa, u JORIY FANGA tegishli ekani tekshiriladi (fan izolyatsiyasi):
begona fan mavzusi 404 qaytaradi, mavjudligi ham oshkor qilinmaydi.

    GET  /api/ui/home               — bosh sahifa (fan turi bo'yicha)
    POST /api/ui/fan                — joriy fanni almashtirish
    GET  /api/ui/mavzular           — bo'limlar va mavzular holati
    GET  /api/ui/mavzu/{id}         — mavzu ekrani: video/nazariya/test
    GET  /api/ui/nazariya/{id}      — mavzuning barcha nazariya betlari
    GET  /api/ui/takrorlash         — takror: bugun / keyinroq / tugallangan
    GET  /api/ui/xatolar            — xato daftari: bugungi / oldingi
    POST /api/ui/xatolar/mashq      — xato savollarni qayta ishlash to'plami
    GET  /api/ui/natijalar?davr=    — bugun / 7 kun / umumiy
    GET  /api/ui/reyting            — top 10 + o'z o'rni
    GET  /api/ui/obuna              — obunalar va real premium imkoniyatlari
    POST /api/ui/hodisa             — UI hodisasi (faqat ro'yxatdagi nomlar)
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import case, func, select

from bot.config import settings
from bot.database import (Lesson, MethodType, SessionLocal, Subject, Subtopic,
                          Test, TestAttempt, Topic, User, UserTopicProgress)
from bot.services.oquv import kvota as kvota_srv
from bot.services.oquv.test_engine import is_premium
from bot.services.umumiy import davom as davom_srv
from bot.services.kontent import tex_korinish
from webapp.deps import AuthUser, get_current_user, get_db_user

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/ui", tags=["ui"])

# Xato daftari qancha oxirgi javobni ko'rib chiqadi. Chegara bo'lmasa
# faol o'quvchida (minglab javob) so'rov sekinlashadi.
XATO_OYNA = 600
XATO_KORSAT = 30

# `topics.section_no = 0` (ustun sukuti) — bo'lim raqami qo'yilmagan
# mavzular shu nom ostida OXIRGI bo'lim bo'lib ko'rinadi. Nom botda
# ham shu (`bot/handlers/oquv/journey.py`) — ikki ekran bir xil.
BOLIMSIZ_NOM = "Boshqa mavzular"

# To'g'ri javoblar yig'indisi uchun (SQLite'da BOOLEAN = 0/1, lekin aniq yozamiz)
_TOGRI = case((TestAttempt.is_correct.is_(True), 1), else_=0)


# ───────────────────────── yordamchilar ─────────────────────────


async def _kontekst(session, auth: AuthUser):
    """Foydalanuvchi va joriy fan — har endpointning boshi."""
    from bot.services.oquv.subject import joriy_fan

    user = await get_db_user(auth, session)
    fan = await joriy_fan(session, user)
    if fan is None:
        raise HTTPException(503, "Fan topilmadi")
    return user, fan


async def _fan_mavzusi(session, fan: Subject, topic_id: int) -> Topic:
    mavzu = (await session.execute(
        select(Topic).where(Topic.id == topic_id, Topic.subject_id == fan.id)
    )).scalar_one_or_none()
    if mavzu is None:
        raise HTTPException(404, "Mavzu topilmadi")
    return mavzu


def _savolli_mavzular(fan_id: int):
    return (select(Topic.id)
            .join(Test, Test.topic_id == Topic.id)
            # `section_no > 0` yo'q (20.09.2026): bo'lim raqami
            # qo'yilmagan mavzuning savollari ham sanalsin — aks holda
            # u ro'yxatda «savolsiz» bo'lib ko'rinardi.
            .where(Topic.subject_id == fan_id,
                   Test.is_published.is_(True))
            .distinct())


async def bugungi_hisob(session, user: User, fan_id: int,
                        hozir: Optional[datetime] = None) -> dict:
    """Bugungi hisob — bot bilan BITTA manbadan (`davom.bugungi_hisob`)."""
    return await davom_srv.bugungi_hisob(session, user, fan_id, hozir)


async def ozlashtirish(session, user: User, fan_id: int) -> dict:
    """80% modeli: nechta mavzu yopilgan (faqat savoli bor mavzular)."""
    jami = (await session.execute(
        select(func.count()).select_from(_savolli_mavzular(fan_id).subquery())
    )).scalar() or 0
    yopilgan = (await session.execute(
        select(func.count()).select_from(UserTopicProgress)
        .where(UserTopicProgress.user_id == user.id,
               UserTopicProgress.mastered.is_(True),
               UserTopicProgress.topic_id.in_(_savolli_mavzular(fan_id)))
    )).scalar() or 0
    return {"yopilgan": int(yopilgan), "jami": int(jami),
            "foiz": round(100 * yopilgan / jami) if jami else 0,
            "chegara": settings.TOPIC_PASS_THRESHOLD}


async def takror_holati(session, user: User, fan_id: int,
                        hozir: Optional[datetime] = None) -> dict:
    """Takror bo'limlari — `adaptiv` dagi 7/30/90 kunlik tizimdan."""
    from bot.services.oquv import adaptiv

    hozir = hozir or datetime.utcnow()
    qatorlar = (await session.execute(
        select(UserTopicProgress, Topic)
        .join(Topic, Topic.id == UserTopicProgress.topic_id)
        .where(UserTopicProgress.user_id == user.id,
               Topic.subject_id == fan_id,
               UserTopicProgress.mastered.is_(True))
        .order_by(UserTopicProgress.takror_sanasi, Topic.order, Topic.id)
    )).all()
    bugun, keyin, tugagan = [], [], []
    oxirgi_bosqich = len(adaptiv.TAKROR_ORALIQLARI)
    for p, t in qatorlar:
        yozuv = {"topic_id": t.id, "mavzu": t.name_uz_lat,
                 "bosqich": int(p.takror_bosqichi or 0),
                 "bosqichlar": oxirgi_bosqich,
                 "sana": p.takror_sanasi.isoformat() if p.takror_sanasi else None}
        if p.takror_sanasi is not None and p.takror_sanasi <= hozir:
            bugun.append(yozuv)
        elif p.takror_sanasi is not None:
            yozuv["qolgan_kun"] = max(1, (p.takror_sanasi - hozir).days + 1)
            keyin.append(yozuv)
        elif (p.takror_bosqichi or 0) >= oxirgi_bosqich:
            tugagan.append(yozuv)
    return {"bugun": bugun, "keyin": keyin, "tugagan": tugagan,
            "savol_soni": adaptiv.TAKROR_SAVOLLARI}


async def xato_savollar(session, user: User, fan_id: int,
                        hozir: Optional[datetime] = None) -> dict:
    """Oxirgi javobi XATO bo'lgan savollar — bugungi va oldingi.

    Keyin to'g'ri ishlangan savol ro'yxatdan chiqadi: daftar «hali
    qayta ishlash kerak» degan savolga javob beradi, tarixga emas.
    """
    bosh = davom_srv.kun_boshi_utc(hozir)
    javoblar = (await session.execute(
        select(TestAttempt.test_id, TestAttempt.is_correct,
               TestAttempt.attempted_at, TestAttempt.solution_used)
        .join(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.user_id == user.id, Topic.subject_id == fan_id)
        .order_by(TestAttempt.attempted_at.desc(), TestAttempt.id.desc())
        .limit(XATO_OYNA)
    )).all()
    korildi: set[int] = set()
    xatolar: list[tuple[int, datetime]] = []
    for test_id, togri, vaqt, yechimli in javoblar:
        if test_id in korildi:
            continue
        korildi.add(test_id)
        if not togri and not yechimli:
            xatolar.append((test_id, vaqt))

    savollar = {}
    if xatolar:
        idlar = [t for t, _ in xatolar]
        for test, mavzu in (await session.execute(
                select(Test, Topic).join(Topic, Topic.id == Test.topic_id)
                .where(Test.id.in_(idlar), Test.is_published.is_(True)))).all():
            savollar[test.id] = (test, mavzu)

    bugungi, oldingi = [], []
    for test_id, vaqt in xatolar:
        juft = savollar.get(test_id)
        if juft is None:
            continue
        test, mavzu = juft
        matn = " ".join(tex_korinish.tozala(test.question_text).split())
        yozuv = {"test_id": test.id, "topic_id": mavzu.id, "mavzu": mavzu.name_uz_lat,
                 "savol": matn[:140] + ("…" if len(matn) > 140 else ""),
                 "rasmli": bool(getattr(test, "image_path", None)),
                 "vaqt": davom_srv.vaqt_matni(vaqt, hozir)}
        (bugungi if vaqt >= bosh else oldingi).append(yozuv)
    return {"bugungi": bugungi[:XATO_KORSAT], "oldingi": oldingi[:XATO_KORSAT],
            "jami": len(bugungi) + len(oldingi)}


async def obuna_holati(session, user: User) -> list[dict]:
    """Faol obunalar — fan kesimida. Eski `premium_until` ham ko'rinadi."""
    from bot.services import rollar
    from bot.services.sotuv.obuna import faol_obunalar

    hozir = datetime.utcnow()
    nomlar = dict((await session.execute(
        select(Subject.id, Subject.name_uz_lat))).all())
    natija = []
    for ob in await faol_obunalar(session, user.id):
        natija.append({"fan": nomlar.get(ob.subject_id, "—"), "fan_id": ob.subject_id,
                       "holat": "faol", "tugash": ob.ends_at.date().isoformat()})
    korilgan = {o["fan_id"] for o in natija}
    if user.premium_until and user.premium_until > hozir:
        fid = getattr(user, "premium_subject_id", None)
        if fid not in korilgan:
            natija.append({"fan": nomlar.get(fid, "Barcha fanlar") if fid else "Barcha fanlar",
                           "fan_id": fid, "holat": "faol",
                           "tugash": user.premium_until.date().isoformat()})
    if not natija and rollar.jamoa_mi(user):
        natija.append({"fan": "Barcha fanlar", "fan_id": None,
                       "holat": "jamoa", "tugash": None})
    return natija


def premium_imkoniyatlari() -> list[dict]:
    """FAQAT kodda haqiqatan premiumga bog'langan narsalar.

    Har band qayerda tekshirilishini izohda ko'rsatamiz — ro'yxat va'da
    emas, mavjud qulflar ro'yxati.
    """
    from bot.services import ai as ai_service
    from bot.services import tarif

    royxat = [
        # kvota.band_qil → premium fanda chegara yo'q
        {"kod": "cheksiz", "nom": "Cheklanmagan mashq",
         "izoh": f"Bepul rejimda kuniga {tarif.KUNLIK_BEPUL} ta javob "
                 "(hamma fan bo'yicha jami)."},
        # journey_api.video_sora / server.api_topic_video
        {"kod": "video", "nom": "Video darslar", "izoh": "Mavzu va qism videolari."},
        # journey_api.nazariya, journey.cb_nazariya
        {"kod": "nazariya", "nom": "Nazariya qo'llanmalari", "izoh": "Har mavzu bo'yicha tayyor betlar."},
        # journey_api.yechim, journey.cb_yechim
        {"kod": "yechim", "nom": "To'liq yechimlar", "izoh": "O'rganish bosqichida har savol yechimi."},
        # adaptiv.mavzuni_yakunla — 80% va takror kurs a'zolari uchun
        {"kod": "mastery", "nom": "80% o'zlashtirish va takror", "izoh": "Mavzu yopiladi, 7/30/90 kunda takrorlanadi."},
        # server.api_weak_topics
        {"kod": "tahlil", "nom": "Shaxsiy tahlil", "izoh": "Zaif mavzular va progress."},
        # mock_premium
        {"kod": "mock", "nom": "Mock testlar", "izoh": "Imtihon formatidagi variantlar."},
    ]
    if ai_service.is_available():
        # mavzu_ustozi.suhbatni_boshla
        royxat.append({"kod": "ustoz", "nom": "Ustoz bilan suhbat",
                       "izoh": "Tushunmagan savol bo'yicha tushuntirish."})
    return royxat


# ───────────────────────── endpointlar ─────────────────────────


@router.get("/home")
async def home(auth: AuthUser = Depends(get_current_user)):
    from bot.services import tarif
    from bot.services.oquv import kunlik_norma
    from bot.services.oquv.subject import faol_fanlar

    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        premium = is_premium(user, fan.id)
        turi = davom_srv.fan_turi(fan)
        dvm = await davom_srv.aniqla(session, user)
        bugun = await bugungi_hisob(session, user, fan.id)

        # Kunlik zaxira — KANONIK xizmat (`oquv/kvota.py`). Ilgari bu
        # yerda `check_daily_limit` + `tarif.qolgan_savol` ishlatilardi:
        # ular `users.daily_test_count` ustuniga qarardi, bot esa
        # `daily_subject_usage` ga — ya'ni Mini App o'quvchiga boshqa
        # raqam ko'rsatardi. Chegara 20 ta QABUL QILINGAN javob,
        # hamma fan bo'yicha JAMI.
        kv = await kvota_srv.holat(session, user, fan.id)
        fanlar = [{"id": f.id, "nom": f.name_uz_lat, "kod": f.code,
                   "joriy": f.id == fan.id, "premium": is_premium(user, f.id)}
                  for f in await faol_fanlar(session)]

        javob = {
            "ism": user.first_name or "",
            "fan": {"id": fan.id, "nom": fan.name_uz_lat, "kod": fan.code, "turi": turi},
            "fanlar": fanlar,
            "premium": premium,
            "davom": dvm.json(),
            "bugun": {
                **bugun,
                "norma": kunlik_norma.KUNLIK_NORMA if turi == "daily" else None,
                "bepul_qolgan": None if premium else kv.qolgan,
                "bepul_limit": None if premium else kv.chegara,
            },
            "takror": {"bugun": dvm.takror_soni, "savol_soni": None},
            "xatolar": {"bugungi": 0},
        }
        if turi == "mastery":
            javob["progress"] = await ozlashtirish(session, user, fan.id)
        if dvm.takror_soni:
            from bot.services.oquv import adaptiv
            javob["takror"]["savol_soni"] = adaptiv.TAKROR_SAVOLLARI
        xt = await xato_savollar(session, user, fan.id)
        javob["xatolar"] = {"bugungi": len(xt["bugungi"]), "jami": xt["jami"]}
        return javob


class FanSorovi(BaseModel):
    subject_id: int


@router.post("/fan")
async def fan_almashtir(req: FanSorovi, auth: AuthUser = Depends(get_current_user)):
    """Botdagi `setsubj:` bilan bir xil: `current_subject_id` + `fan_tanlandi`.

    Faqat FAOL fan qabul qilinadi (botdagi tugmalar ham faqat faollarini
    ko'rsatadi) — qo'lda yasalgan so'rov yopiq fanni ocha olmaydi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        fan = (await session.execute(
            select(Subject).where(Subject.id == req.subject_id,
                                  Subject.is_active.is_(True)))).scalar_one_or_none()
        if fan is None or fan.code == "math_sert":
            raise HTTPException(404, "Fan topilmadi")
        user.current_subject_id = fan.id
        user.fan_tanlandi = True
        await session.commit()
        return {"id": fan.id, "nom": fan.name_uz_lat}


@router.get("/mavzular")
async def mavzular(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        turi = davom_srv.fan_turi(fan)
        # `section_no > 0` SHARTI OLIB TASHLANDI (20.09.2026).
        # `topics.section_no` ning sukut qiymati 0 — import bo'lim
        # raqamini qo'ymagan mavzular ro'yxatdan JIMGINA tushib
        # qolardi (botda ham, Mini App'da ham). Endi ular oxirgi
        # «Boshqa mavzular» bo'limiga yig'iladi: ikkala ekran bir xil
        # sonni ko'rsatadi. Chegara (LIMIT) qo'yilmaydi.
        topics = (await session.execute(
            select(Topic).where(Topic.subject_id == fan.id)
            .order_by(Topic.section_no, Topic.order, Topic.id))).scalars().all()
        savolli = set((await session.execute(_savolli_mavzular(fan.id))).scalars().all())
        # Bo'limsiz mavzu ro'yxatga FAQAT savoli bo'lsa chiqadi.
        # 20.09.2026 productionda ko'rindi: bo'lim raqamsiz 242 mavzuning
        # atigi 29 tasida savol bor edi — qolgani ochilsa o'quvchi bo'sh
        # ekranga urilardi. Bo'lim raqami bor mavzu avvalgidek turadi
        # (u darslik tuzilmasining bir qismi).
        bolimsiz_jami = sum(1 for t in topics if int(t.section_no or 0) == 0)
        topics = [t for t in topics
                  if int(t.section_no or 0) > 0 or t.id in savolli]
        bolimsiz_savolsiz = bolimsiz_jami - sum(
            1 for t in topics if int(t.section_no or 0) == 0)
        prog = {p.topic_id: p for p in (await session.execute(
            select(UserTopicProgress).where(
                UserTopicProgress.user_id == user.id,
                UserTopicProgress.topic_id.in_([t.id for t in topics]))
        )).scalars().all()}

        bolimlar: dict[int, dict] = {}
        for t in topics:
            no = int(t.section_no or 0)
            b = bolimlar.setdefault(no, {
                "no": no,
                "nom": (t.section or (BOLIMSIZ_NOM if no == 0 else f"{no}-bo'lim")),
                # Tarix: 61 → 6-sinf, 102 → 10-sinf, 112 → 11-sinf
                "sinf": (no // 10) if turi == "daily" and no >= 50 else None,
                "jami": 0, "yopilgan": 0, "mavzular": []})
            p = prog.get(t.id)
            if p is not None and p.mastered and turi == "mastery":
                holat = "yopilgan"
            elif p is not None and (p.total_attempts or 0) > 0:
                holat = "boshlangan"
            else:
                holat = "yangi"
            b["jami"] += 1
            b["yopilgan"] += 1 if holat == "yopilgan" else 0
            b["mavzular"].append({
                "id": t.id, "nom": t.name_uz_lat, "holat": holat,
                "foiz": int(p.accuracy_percent or 0) if p is not None and p.total_attempts else None,
                "savol_bor": t.id in savolli,
            })
        # Bo'limsiz mavzular OXIRIDA turadi (ro'yxat boshini egallab
        # olmasin), qolgan tartib esa so'rovdan kelganicha.
        bolimsiz = bolimlar.pop(0, None)
        royxat = list(bolimlar.values())
        if bolimsiz is not None or bolimsiz_savolsiz:
            # Yashirilgani ham yoziladi: bo'lim raqami qo'yilmagani
            # ham, savoli yo'qligi ham TUZATILISHI kerak bo'lgan holat.
            log.warning("SECTION_NO_MISSING: subject_id=%s mavzu=%s savolsiz=%s"
                        " manba=miniapp", fan.id,
                        bolimsiz["jami"] if bolimsiz else 0, bolimsiz_savolsiz)
        if bolimsiz is not None:
            royxat.append(bolimsiz)
        return {"fan": {"id": fan.id, "nom": fan.name_uz_lat, "turi": turi},
                "bolimlar": royxat}


async def _nazariya_qismlari(session, topic_id: int,
                             fan_id: int | None = None) -> list[dict]:
    """Mavzuning nazariya qismlari — zaxira qavatlari bilan.

    Qavat mantig'i (PDF qo'llanma → `subtopics.description` →
    `topics.description`, minimal uzunlik `nazariya.MIN_UZUNLIK`) BU
    YERDA EMAS: u `nazariya_pdf.mavzu_qavatlari` da, ya'ni bitta
    nusxada. Mini App'ning ikkala oqimi (`/api/ui/nazariya` va
    `/api/j/*`) o'sha yagona manbadan oladi — botdan ajralib qolmasin.

    Har element: `{"qism_id", "nom", "tur": "pdf"|"matn", "matn"?}`.
    THEORY_MISSING ham o'sha yerda yoziladi.
    """
    from bot.services.kontent import nazariya_pdf

    return await nazariya_pdf.mavzu_qavatlari(session, topic_id, fan_id)


@router.get("/mavzu/{topic_id}")
async def mavzu(topic_id: int, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        t = await _fan_mavzusi(session, fan, topic_id)
        premium = is_premium(user, fan.id)
        turi = davom_srv.fan_turi(fan)

        savol_soni = (await session.execute(
            select(func.count()).select_from(Test)
            .where(Test.topic_id == t.id, Test.is_published.is_(True))
        )).scalar() or 0

        qism_idlar = list((await session.execute(
            select(Subtopic.id).where(Subtopic.topic_id == t.id))).scalars().all())
        video = (await session.execute(
            select(Lesson.id).where(Lesson.topic_id == t.id,
                                    Lesson.is_published.is_(True)).limit(1))).scalar()
        if video is None and qism_idlar:
            video = (await session.execute(
                select(Lesson.id).where(Lesson.subtopic_id.in_(qism_idlar),
                                        Lesson.is_published.is_(True)).limit(1))).scalar()
            if video is None:
                video = (await session.execute(
                    select(Lesson.id).join(MethodType, MethodType.id == Lesson.method_type_id)
                    .where(MethodType.subtopic_id.in_(qism_idlar),
                           Lesson.is_published.is_(True)).limit(1))).scalar()

        nazariya = await _nazariya_qismlari(session, t.id, fan.id)
        p = (await session.execute(
            select(UserTopicProgress).where(UserTopicProgress.user_id == user.id,
                                            UserTopicProgress.topic_id == t.id)
        )).scalar_one_or_none()
        return {
            "id": t.id, "nom": t.name_uz_lat, "bolim": t.section or "",
            "fan_turi": turi, "premium": premium,
            "video_bor": video is not None,
            "nazariya_bor": bool(nazariya),
            "savol_soni": int(savol_soni),
            "holat": ("yopilgan" if p is not None and p.mastered and turi == "mastery"
                      else "boshlangan" if p is not None and (p.total_attempts or 0) > 0
                      else "yangi"),
            "foiz": int(p.accuracy_percent or 0) if p is not None and p.total_attempts else None,
            "chegara": settings.TOPIC_PASS_THRESHOLD,
            "qismlar": [{"id": q.id, "nom": q.name} for q in (await session.execute(
                select(Subtopic).where(Subtopic.topic_id == t.id)
                .order_by(Subtopic.order, Subtopic.id))).scalars().all()],
        }


@router.get("/nazariya/{topic_id}")
async def nazariya(topic_id: int, auth: AuthUser = Depends(get_current_user)):
    """Mavzuning BARCHA nazariya betlari — o'qish tartibida.

    Betlarning o'zi `/api/j/rasm/nazariya/{qism}/{bet}` dan keladi (u
    yerda ham premium tekshiriladi); bu yerda faqat tartib va soni.

    Har element `tur` bilan belgilanadi:

        {"qism_id": 7, "nom": "...", "tur": "pdf",  "betlar": 3}
        {"qism_id": 7, "nom": "...", "tur": "matn", "matn": "...", "betlar": 0}

    PREMIUM (20.09.2026). Ilgari bu yerda `is_premium(user, fan.id)`
    — o'quvchi TANLAGAN fani bo'yicha ikkinchi tekshiruv turardi.
    Kanonik zanjir esa `resurs_fani → premium_huquqi`: huquq
    RESURSNING o'z fanida o'lchanadi (journey_api `_premium_shart` ham
    shunday). Ikki xil tekshiruv ikki xil javob berishi mumkin edi.
    """
    from bot.services.kontent import nazariya_pdf
    from bot.services.sotuv import premium_huquqi, resurs_fani

    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        t = await _fan_mavzusi(session, fan, topic_id)
        resurs_fan_id = await resurs_fani.top(session, "topic", t.id)
        if resurs_fan_id is None:
            raise HTTPException(404, "Mavzu topilmadi")
        if not premium_huquqi.has_premium_access(user, resurs_fan_id):
            raise HTTPException(403, "premium_kerak")
        qismlar = await _nazariya_qismlari(session, t.id, fan.id)
        mavzu_nomi = t.name_uz_lat

    natija = []
    for q in qismlar:
        if q.get("tur") == "matn":
            natija.append({**q, "betlar": 0})
            continue
        betlar = await nazariya_pdf.qism_rasmlari(
            q["qism_id"], topic_id=topic_id, subject_id=fan.id)
        if betlar:
            natija.append({**q, "betlar": len(betlar)})
    if not natija:
        # `_nazariya_qismlari` bo'sh qaytarganda u o'zi yozadi; bu yerda
        # BETI chizilmay qolgan holat ham tushadi (PyMuPDF yo'q, PDF
        # buzilgan): ikkalasi ham jim qolmasin.
        log.warning("THEORY_MISSING: topic_id=%s subject_id=%s manba=miniapp/nazariya",
                    topic_id, fan.id)
    return {"topic_id": topic_id, "mavzu": mavzu_nomi, "qismlar": natija}


@router.get("/takrorlash")
async def takrorlash(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        holat = await takror_holati(session, user, fan.id)
        holat["fan_turi"] = davom_srv.fan_turi(fan)
        holat["premium"] = is_premium(user, fan.id)
        return holat


@router.get("/xatolar")
async def xatolar(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        return await xato_savollar(session, user, fan.id)


class MashqSorovi(BaseModel):
    topic_id: Optional[int] = None


@router.post("/xatolar/mashq")
async def xato_mashqi(req: MashqSorovi, auth: AuthUser = Depends(get_current_user)):
    """Xato qilingan savollarni qayta ishlash.

    Javob `/api/j/javob` orqali yoziladi (yagona yozuvchi `record_attempt`).
    Bepul chegara va sessiya hajmi `/api/j/olchov` dagi bilan bir xil.
    """
    from bot.services import tarif
    from webapp.journey_api import _illyustratsiyalar, _korinadigan, _savol, _variantli

    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        if not await kvota_srv.ruxsatmi(session, user, fan.id):
            raise HTTPException(403, "Bugungi bepul limit tugadi")
        xt = await xato_savollar(session, user, fan.id)
        idlar = [x["test_id"] for x in xt["bugungi"] + xt["oldingi"]
                 if req.topic_id is None or x["topic_id"] == req.topic_id]
        if not idlar:
            raise HTTPException(404, "Qayta ishlash kerak bo'lgan savol yo'q")
        testlar = {t.id: t for t in (await session.execute(
            select(Test).where(Test.id.in_(idlar)))).scalars().all()}
        toplam = _variantli([testlar[i] for i in idlar if i in testlar])
        toplam = await _korinadigan(session, toplam)
        hajm, _qisqardi = await kvota_srv.sessiya_hajmi(session, user, 10, fan.id)
        toplam = toplam[:hajm]
        if not toplam:
            raise HTTPException(404, "Qayta ishlash kerak bo'lgan savol yo'q")
        ill = await _illyustratsiyalar(session, toplam)
        return {"turi": "xato", "bilmadim_bor": False, "yechim_bor": False,
                "savollar": [_savol(t, ill) for t in toplam]}


@router.get("/natijalar")
async def natijalar(davr: str = "bugun", auth: AuthUser = Depends(get_current_user)):
    if davr not in ("bugun", "7", "umumiy"):
        raise HTTPException(400, "davr: bugun | 7 | umumiy")
    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        turi = davom_srv.fan_turi(fan)
        hozir = datetime.utcnow()
        sorov = (select(func.count(TestAttempt.id),
                        func.sum(_TOGRI),
                        func.count(func.distinct(func.date(TestAttempt.attempted_at))))
                 .join(Topic, Topic.id == TestAttempt.topic_id)
                 .where(TestAttempt.user_id == user.id, Topic.subject_id == fan.id))
        if davr == "bugun":
            sorov = sorov.where(TestAttempt.attempted_at >= davom_srv.kun_boshi_utc(hozir))
        elif davr == "7":
            sorov = sorov.where(TestAttempt.attempted_at >= davom_srv.kun_boshi_utc(hozir) - timedelta(days=6))
        soni, togri, kunlar = (await session.execute(sorov)).one()
        soni, togri = int(soni or 0), int(togri or 0)
        javob = {
            "davr": davr, "fan": fan.name_uz_lat, "fan_turi": turi,
            "javob": soni, "togri": togri,
            "aniqlik": round(100 * togri / soni) if soni else None,
            "faol_kun": int(kunlar or 0),
            "streak": int(user.streak_days or 0),
            "takror_bugun": len((await takror_holati(session, user, fan.id, hozir))["bugun"]),
        }
        if turi == "mastery":
            javob["ozlashtirish"] = await ozlashtirish(session, user, fan.id)
        else:
            from bot.services.oquv import kunlik_norma
            javob["norma"] = kunlik_norma.KUNLIK_NORMA
        return javob


@router.get("/reyting")
async def reyting(auth: AuthUser = Depends(get_current_user)):
    """Top 10 va o'quvchining O'Z o'rni — `get_leaderboard` bilan bir xil tartib (XP)."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        top = (await session.execute(
            select(User).order_by(User.xp.desc(), User.id).limit(10))).scalars().all()
        oldinda = (await session.execute(
            select(func.count()).select_from(User).where(
                (User.xp > (user.xp or 0))
                | ((User.xp == (user.xp or 0)) & (User.id < user.id))))).scalar() or 0
        return {
            "top": [{"orin": i + 1, "ism": (u.first_name or "O'quvchi")[:24],
                     "xp": int(u.xp or 0), "men": u.id == user.id}
                    for i, u in enumerate(top)],
            "men": {"orin": int(oldinda) + 1, "xp": int(user.xp or 0)},
        }


@router.get("/obuna")
async def obuna(auth: AuthUser = Depends(get_current_user)):
    from bot.services import tarif

    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        return {
            "premium": is_premium(user, fan.id),
            "fan": fan.name_uz_lat,
            "obunalar": await obuna_holati(session, user),
            "imkoniyatlar": premium_imkoniyatlari(),
            "bepul_limit": tarif.KUNLIK_BEPUL,
            "admin": settings.ADMIN_USERNAME or "",
        }


# UI hodisalari → mavjud jurnal taksonomiyasi. Yangi nom faqat mos
# tur yo'q bo'lganda qo'shildi (MINIAPP_OPEN, HOME_VIEW, CONTINUE_CLICK,
# REVIEW_OPEN, HELP_REQUEST); qolganlari mavjud turlarga tushadi —
# ikki nomdagi bir hodisa hisobotni ikkiga bo'lmasin.
HODISALAR = {
    "miniapp_open": ("MINIAPP_OPEN", "Mini App"),
    "home_view": ("HOME_VIEW", "Bosh sahifa"),
    "continue_click": ("CONTINUE_CLICK", "Bosh sahifa"),
    "topic_open": ("TOPIC_OPEN", "Mavzu"),
    "video_open": ("VIDEO_OPEN", "Video"),
    "theory_open": ("LESSON_OPEN", "Nazariya"),
    "test_start": ("TEST_START", "Test"),
    "test_finish": ("TEST_FINISH", "Natija"),
    "review_open": ("REVIEW_OPEN", "Takrorlash"),
    "mistakes_open": ("ERROR_ANALYSIS_OPEN", "Xatolar"),
    "premium_view": ("SUBSCRIPTION_VIEW", "Obuna"),
    "help_request": ("HELP_REQUEST", "Yordam"),
}


class HodisaSorovi(BaseModel):
    nom: str
    topic_id: Optional[int] = None


@router.post("/hodisa")
async def hodisa(req: HodisaSorovi, auth: AuthUser = Depends(get_current_user)):
    """Mini App hodisasi. Nom ro'yxatda bo'lmasa — jim rad (400).

    `topic_id` faqat joriy fanga tegishli bo'lsa yoziladi; ball, premium
    yoki boshqa qiymat mijozdan qabul qilinmaydi.
    """
    from bot.services.analitika import jurnal

    juft = HODISALAR.get(req.nom)
    if juft is None:
        raise HTTPException(400, "Noma'lum hodisa")
    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        topic_id = None
        if req.topic_id:
            topic_id = (await session.execute(
                select(Topic.id).where(Topic.id == req.topic_id,
                                       Topic.subject_id == fan.id))).scalar()
    jurnal.yoz(user.id, juft[0], source="MINIAPP", screen=juft[1], topic_id=topic_id)
    # Mini App alohida jarayon: botdagi `yozuv_loop` bu navbatni
    # ko'rmaydi, shuning uchun shu yerning o'zida yoziladi.
    try:
        await jurnal.flush()
    except Exception:
        log.exception("mini app hodisasi yozilmadi")
    return {"ok": True}


class YakunSorovi(BaseModel):
    topic_id: int


@router.post("/yakun")
async def yakun(req: YakunSorovi, auth: AuthUser = Depends(get_current_user)):
    """Mini App'dagi mavzu testi tugadi — holat BOTDAGI qoida bilan yangilanadi.

    Ilgari mini ilova sessiyasi `mavzuni_yakunla` ni chaqirmasdi: o'quvchi
    80% olsa ham mavzu «yopilgan» bo'lmasdi va takror soati ishga
    tushmasdi. Ball mijozdan OLINMAYDI — `mavzuni_yakunla` bazadagi
    javoblardan o'zi hisoblaydi.

    Botdagi `_finish` kabi: 80% qoidasi va takror kurs a'zolari uchun;
    bepul o'quvchida faqat bugungi hisob qaytadi. Tarixda qulf tili yo'q —
    kunlik 100 ta savol ko'rsatiladi.
    """
    from bot.services.oquv import adaptiv, kunlik_norma

    async with SessionLocal() as session:
        user, fan = await _kontekst(session, auth)
        t = await _fan_mavzusi(session, fan, req.topic_id)
        turi = davom_srv.fan_turi(fan)
        premium = is_premium(user, fan.id)
        javob = {"fan_turi": turi, "premium": premium,
                 "bugun": await bugungi_hisob(session, user, fan.id),
                 "norma": kunlik_norma.KUNLIK_NORMA if turi == "daily" else None,
                 "chegara": settings.TOPIC_PASS_THRESHOLD}
        if premium:
            tahlil = await adaptiv.mavzuni_yakunla(session, user, t.id)
            javob["yopildi"] = bool(tahlil.ozlashtirilganmi and not tahlil.zaif_qismlar)
            javob["zaif"] = [q.nom for q in tahlil.zaif_qismlar][:3]
        keyingi = await adaptiv.keyingi_mavzu(session, user, chetla=t.id)
        if keyingi is not None and keyingi.subject_id == fan.id:
            javob["keyingi"] = {"id": keyingi.id, "nom": keyingi.name_uz_lat}
        return javob
