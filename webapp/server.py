"""FastAPI server for Mini App. Serves static files + JSON API."""
import os
import random
import re
from datetime import datetime
from typing import Optional, List
from fastapi import FastAPI, Header, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from bot.config import settings
from bot.database import (init_db, get_or_create_user, SessionLocal,
                          User, Topic, Test, AiChat, Subject, Lesson)
from bot.services.oquv.test_engine import (
    get_user_stats, get_leaderboard, get_weak_topics,
    pick_test, record_attempt, check_daily_limit, is_premium, DAILY_FREE_LIMIT
)
from bot.services import ai as ai_service
from bot.services.oquv.subject import fan_mavzu_idlari
from webapp.auth import validate_init_data
from webapp.leads import router as leads_router


app = FastAPI(title="AI USTOZ Mini App", version="1.0.0")

# CORS: faqat Mini App origin'iga ruxsat (WEBAPP_URL). "*" + credentials xavfli.
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["X-Telegram-Init-Data", "Content-Type"],
)

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


@app.on_event("startup")
async def on_startup():
    await init_db()


# ===== Auth dependency =====
# Ta'rif `webapp/deps.py` da — mock API moduli ham shuni ishlatadi.
from webapp.deps import (  # noqa: E402
    AuthUser, get_current_user, get_db_user, require_admin,
)


# ===== Static files =====
#
# Nginx butun `/` ni FastAPI ga uzatadi, shuning uchun CSS va JS ni ham
# shu yerda berish kerak. Ulanmagan bo'lsa sahifa ochiladi-yu, uslub va
# skript 404 bo'ladi: Mini App «ishlamayapti» ko'rinadi — barcha bo'limlar
# bir vaqtda ochiq, tugmalar esa jonsiz.
app.mount("/css", StaticFiles(directory=os.path.join(STATIC_DIR, "css")),
          name="css")
app.mount("/js", StaticFiles(directory=os.path.join(STATIC_DIR, "js")),
          name="js")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def _versiya() -> str:
    """Kod versiyasi — JS/CSS manzillariga qo'shiladi.

    Nega. Telegram ichidagi brauzer `app.js` ni keshlab qo'yadi va
    yangilanishdan keyin ham ESKI faylni ishlatadi: serverda yangi kod
    turadi, ekranda esa o'zgarish ko'rinmaydi. Manzilga versiya
    qo'shilsa, u boshqa fayl hisoblanadi va qaytadan yuklanadi.
    """
    global _VERSIYA_KESH
    if _VERSIYA_KESH:
        return _VERSIYA_KESH
    yol = os.path.join(os.path.dirname(STATIC_DIR), "..", "VERSION")
    try:
        with open(os.path.abspath(yol), encoding="utf-8") as f:
            asos = f.read().strip().replace(" ", "-").replace(":", "")
    except Exception:
        asos = str(int(os.path.getmtime(
            os.path.join(STATIC_DIR, "js", "app.js"))))
    # v2 (03.11.2026): JS/CSS endi brauzerda bir yil saqlanadi (pastdagi
    # `_kesh_sozlamasi`). Shuning uchun versiyaga fayllar MAZMUNIDAN
    # qisqa xesh qo'shiladi: VERSION yangilanmay qolsa ham, fayl
    # o'zgarsa manzil o'zgaradi va eski nusxa ekranda qolib ketmaydi.
    try:
        import hashlib

        xesh = hashlib.sha1()
        for papka in ("js", "css"):
            for joy, _ichki, fayllar in sorted(os.walk(os.path.join(STATIC_DIR, papka))):
                for nom in sorted(fayllar):
                    if nom.endswith((".js", ".css")):
                        with open(os.path.join(joy, nom), "rb") as fh:
                            xesh.update(nom.encode() + fh.read())
        asos += "-" + xesh.hexdigest()[:10]
    except Exception:
        pass
    _VERSIYA_KESH = asos
    return _VERSIYA_KESH


_VERSIYA_KESH = ""


@app.get("/")
async def index():
    """Bosh sahifa — JS/CSS manzillariga versiya qo'shib beriladi."""
    yol = os.path.join(STATIC_DIR, "index.html")
    try:
        with open(yol, encoding="utf-8") as f:
            html = f.read()
    except Exception:
        return FileResponse(yol)

    v = _versiya()
    html = re.sub(r'(src|href)="(/(?:js|css)/[^"?]+)"',
                  rf'\1="\2?v={v}"', html)
    return HTMLResponse(html, headers={"Cache-Control": "no-store"})


@app.middleware("http")
async def _kesh_sozlamasi(request, call_next):
    """JS/CSS keshi.

    Manzilda JORIY versiya (`?v=`) bo'lsa fayl o'zgarmaydi — brauzer uni
    bir yil saqlaydi va Mini App keyingi ochilishda tarmoqsiz chiziladi.
    Versiyasiz so'rov va sahifaning o'zi (`/`) — har doim yangidan
    (index.html har ochilishda yangi versiyali manzillarni beradi).
    """
    javob = await call_next(request)
    yol = request.url.path
    if yol.startswith(("/js/", "/css/")) and request.query_params.get("v") == _versiya():
        javob.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    elif yol.startswith(("/js/", "/css/")) or yol == "/":
        javob.headers["Cache-Control"] = "no-store, must-revalidate"
    return javob


class _TanlanganGzip:
    """Matnli javoblarni gzip bilan siqadi (v2, 03.11.2026).

    nginx'da `gzip_types` yoqilmagan, ya'ni JS/CSS (~250 KB) va JSON
    siqilmasdan ketardi — sekin internetda Mini App shuning uchun
    ochilishi uzoq edi. Rasm, PDF va kitob betlari siqilmaydi: ular
    allaqachon siqilgan, qayta siqish faqat protsessorni yeydi.
    """

    _RASMLI = ("/api/j/rasm/", "/api/savol-rasm/", "/api/savol-illyustratsiya/",
               "/api/kitoblar", "/api/mock")

    def __init__(self, app):
        from fastapi.middleware.gzip import GZipMiddleware

        self.app = app
        self.gz = GZipMiddleware(app, minimum_size=1024, compresslevel=6)

    async def __call__(self, scope, receive, send):
        if scope.get("type") == "http":
            yol = scope.get("path", "")
            if (yol in ("/", "/mock") or yol.startswith(("/js/", "/css/"))
                    or (yol.startswith("/api/") and not yol.startswith(self._RASMLI))):
                return await self.gz(scope, receive, send)
        return await self.app(scope, receive, send)


app.add_middleware(_TanlanganGzip)


# ===== API =====

@app.get("/api/sozlama")
async def api_sozlama():
    """Sahifaga kerak bo'ladigan ochiq sozlamalar.

    Bot nomi shu yerdan olinadi: ilgari u JS ichiga QO'LDA yozilgan edi
    va boshqa botga ishora qilardi — «Premium olish» tugmasi butunlay
    begona botni ochardi.
    """
    from bot.services import tarif

    return {
        "bot": settings.BRAND_BOT_USERNAME,
        "admin": settings.ADMIN_USERNAME or "",
        # Tarif raqamlari ham shu yerdan: ilgari «kuniga 20 ta test»
        # JS ichiga QO'LDA yozilgan edi va chegara 10 ga tushirilganda
        # ekranda eski raqam qolib ketdi.
        "kunlik_bepul": tarif.KUNLIK_BEPUL,
        "bepul_sessiya": tarif.BEPUL_SESSIYA,
    }


@app.get("/api/me")
async def api_me(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        stats = await get_user_stats(session, user)
        return stats


@app.get("/api/topics")
async def api_topics(auth: AuthUser = Depends(get_current_user)):
    """Mavzular ro'yxati — O'QUVCHI TANLAGAN fandan.

    Ilgari bu yerda `subject_id == 1` qotib turardi. Botda tarixni
    tanlagan o'quvchi Mini App'ni ochib matematika mavzularini
    ko'rardi (05.09.2026 shikoyati). Fan bot va Mini App'da bitta
    bo'lishi kerak — ikkalasi ham `users.current_subject_id` ga
    tayanadi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        fan_id = getattr(user, "current_subject_id", None) or 1

        # FAQAT savoli bor mavzular. Ilgari ro'yxatda savolsiz mavzular
        # ham turardi: o'quvchi ustiga bosardi va «No tests available»
        # olardi — mini-appda «testlar umuman ishlamayapti» degan taassurot
        # aynan shundan.
        savoli_bor = (
            select(Test.topic_id)
            .where(Test.is_published.is_(True))
            .group_by(Test.topic_id)
        )
        topics = (await session.execute(
            select(Topic)
            .where(Topic.subject_id == fan_id, Topic.section_no > 0,
                   # Tarix (01.12.2026): eski testlar arxivda, mavzular baribir
                   # ko'rinsin — test boshlanganda «yangilanmoqda» xabari chiqadi.
                   Topic.id.in_(savoli_bor) if fan_id != 5 else Topic.id.isnot(None))
            .order_by(Topic.order)
        )).scalars().all()

        if not topics:
            # Zaxira: mavzu tuzilishi boshqacha bo'lsa (bo'lim raqami
            # qo'yilmagan) ham bo'sh ekran chiqmasin. Lekin FAN
            # chegarasi saqlanadi — begona fan mavzusi chiqib ketsa
            # tuzatilgan nuqson qaytadi.
            topics = (await session.execute(
                select(Topic)
                .where(Topic.subject_id == fan_id,
                       Topic.id.in_(savoli_bor))
                .order_by(Topic.order).limit(120)
            )).scalars().all()
        return [
            {
                "id": t.id,
                "code": t.code,
                "name": t.name_uz_lat,
                "icon": t.icon,
                "description": t.description,
            }
            for t in topics
        ]


@app.get("/api/topic-video/{topic_id}")
async def api_topic_video(topic_id: int,
                          auth: AuthUser = Depends(get_current_user)):
    """Mavzuning video darsi — Mini App shu yerdan oladi.

    Talab (06.09.2026): «aynan o'sha [mavzu] kelganda mini appda
    o'sha yuklangan videoni ochish».

    Ikki manba, shu tartibda:

      1. `youtube_id` — brauzerda o'z joyida ochiladi;
      2. Telegram nusxasi — YouTube hali yuklanmagan yoki tushgan
         bo'lsa. Bunda Mini App videoni O'ZI ko'rsata olmaydi
         (`tg_file_id` brauzerga yaramaydi), shuning uchun botga
         o'tish taklif qilinadi. Dars YO'QOLMAYDI — talab shu edi.

    KURS A'ZOLARIGA. Video — pullik qism; tekshiruv botdagi bilan
    bir xil funksiyadan o'tadi, aks holda Mini App orqali chetlab
    o'tish yo'li ochilardi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        mavzu = (await session.execute(
            select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
        if mavzu is None:
            return {"holat": "yoq"}

        if not is_premium(user, mavzu.subject_id):
            return {"holat": "qulf"}

        dars = (await session.execute(
            select(Lesson)
            .where(Lesson.topic_id == topic_id,
                   Lesson.kind == "main",
                   Lesson.is_published.is_(True))
            .order_by(Lesson.order, Lesson.id).limit(1))).scalar_one_or_none()
        if dars is None:
            return {"holat": "yoq"}

        if dars.youtube_id:
            return {"holat": "youtube", "video_id": dars.youtube_id,
                    "nom": dars.title}
        return {"holat": "telegram", "nom": dars.title}


@app.get("/api/leaderboard")
async def api_leaderboard(
    limit: int = 50,
    auth: AuthUser = Depends(get_current_user),
):
    # Auth talab qilinadi + limit cheklangan (butun bazani dump qilish oldini olish).
    limit = max(1, min(limit, 100))
    async with SessionLocal() as session:
        return await get_leaderboard(session, limit=limit)


@app.get("/api/weak-topics")
async def api_weak_topics(auth: AuthUser = Depends(get_current_user)):
    """Zaif mavzular tahlili — KURS A'ZOLARIGA (talab, 02.09.2026).

    Bepul o'quvchi testlarni ishlaydi, lekin «qaysi mavzuda zaifsiz»
    degan tahlil kursning qiymati — u sotib olinadi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        if not is_premium(user):
            raise HTTPException(403, "premium_kerak")
        return await get_weak_topics(session, user)


def savol_rasm_url(test) -> Optional[str]:
    """Tayyor savol rasmi manzili (`tests.image_path` bo'lsa)."""
    if getattr(test, "image_path", None):
        return f"/api/savol-rasm/{test.id}"
    return None


@app.get("/api/savol-rasm/{test_id}")
async def api_savol_rasm(test_id: int):
    """Savol rasmi (chizma, formula). Faqat NASHR qilingan savolniki beriladi."""
    from bot.database import Test as _Test

    async with SessionLocal() as session:
        test = (await session.execute(
            select(_Test).where(_Test.id == test_id,
                                _Test.is_published.is_(True)))).scalar_one_or_none()
    if not test or not test.image_path:
        raise HTTPException(404, "Rasm yo'q")
    ildiz = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    yol = os.path.abspath(os.path.join(ildiz, test.image_path))
    if not yol.startswith(ildiz + os.sep) or not os.path.isfile(yol):
        raise HTTPException(404, "Rasm yo'q")
    return FileResponse(yol, media_type="image/jpeg",
                        headers={"Cache-Control": "public, max-age=86400"})


@app.get("/api/savol-illyustratsiya/{test_id}")
async def api_savol_illyustratsiya(test_id: int):
    """Savol illyustratsiyasi (tarix xaritasi, foto). Faqat NASHR qilingan va
    uchala tekshiruvdan o'tgan asset. Production'da `question_assets` yo'q — 404."""
    from bot.database import Test as _Test
    from bot.services.kontent import savol_illyustratsiya

    async with SessionLocal() as session:
        test = (await session.execute(
            select(_Test).where(_Test.id == test_id,
                                _Test.is_published.is_(True)))).scalar_one_or_none()
        ill = await savol_illyustratsiya.illyustratsiya(session, test)
    if not ill:
        raise HTTPException(404, "Rasm yo'q")
    tur = "image/webp" if ill["path"].suffix == ".webp" else "image/jpeg"
    return FileResponse(str(ill["path"]), media_type=tur,
                        headers={"Cache-Control": "public, max-age=86400"})


class TestRequest(BaseModel):
    topic_id: int = 0


@app.post("/api/test/next")
async def api_next_test(
    req: TestRequest,
    auth: AuthUser = Depends(get_current_user),
):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)

        if not await check_daily_limit(session, user):
            raise HTTPException(403, "Daily limit reached. Upgrade to premium for unlimited tests.")

        test = await pick_test(session, user,
                               topic_id=req.topic_id if req.topic_id else None)

        # Tanlangan mavzuda savol tugagan bo'lsa — butun fandan beramiz.
        # Ilgari bu yerda 404 chiqardi va sahifada hech narsa ko'rinmasdi.
        boshqa_mavzudan = False
        if not test and req.topic_id:
            test = await pick_test(session, user, topic_id=None)
            boshqa_mavzudan = test is not None

        if not test:
            raise HTTPException(404, "Bu fanda savol topilmadi")

        # `scalar_one()` mavzu o'chirilgan bo'lsa 500 berardi
        topic = (await session.execute(
            select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()

        return {
            "test_id": test.id,
            "topic_id": topic.id if topic else 0,
            "topic_name": topic.name_uz_lat if topic else "Savol",
            "topic_icon": topic.icon if topic else "📝",
            "other_topic": boshqa_mavzudan,
            "question_text": test.question_text,
            "options": test.options,
            "difficulty": test.difficulty,
            "image_url": savol_rasm_url(test),
        }


class AnswerRequest(BaseModel):
    test_id: int
    selected_option_id: str
    time_seconds: int = 0


@app.post("/api/test/answer")
async def api_answer(
    req: AnswerRequest,
    auth: AuthUser = Depends(get_current_user),
):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)

        test = (await session.execute(select(Test).where(Test.id == req.test_id))).scalar_one_or_none()
        if not test:
            raise HTTPException(404, "Test not found")

        is_correct, xp_gain = await record_attempt(
            session, user, test, req.selected_option_id, req.time_seconds
        )

        correct_text = next(
            (o["text"] for o in test.options if o["id"] == test.correct_option_id),
            "?"
        )

        return {
            "is_correct": is_correct,
            "correct_option_id": test.correct_option_id,
            "correct_option_text": correct_text,
            "explanation": test.explanation,
            "xp_gain": xp_gain,
            "user_xp": user.xp,
            "user_streak": user.streak_days,
            "daily_remaining": max(0, DAILY_FREE_LIMIT - user.daily_test_count) if not is_premium(user) else None,
        }


@app.get("/api/topic/{topic_id}/progress")
async def api_topic_progress(
    topic_id: int,
    auth: AuthUser = Depends(get_current_user),
):
    """Mavzu bo'yicha o'zlashtirish — kurs a'zolariga."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        if not is_premium(user):
            raise HTTPException(403, "premium_kerak")
        from bot.database import UserTopicProgress
        progress = (await session.execute(
            select(UserTopicProgress).where(
                UserTopicProgress.user_id == user.id,
                UserTopicProgress.topic_id == topic_id,
            )
        )).scalar_one_or_none()

        if not progress:
            return {"accuracy": 0, "total_attempts": 0, "correct_attempts": 0}

        return {
            "accuracy": progress.accuracy_percent,
            "total_attempts": progress.total_attempts,
            "correct_attempts": progress.correct_attempts,
            "last_attempt": progress.last_attempt_at.isoformat() if progress.last_attempt_at else None,
        }


# ===== AI TUTOR =====

class TutorMessage(BaseModel):
    message: str
    history: List[dict] = []


@app.post("/api/tutor/chat")
async def api_tutor_chat(
    req: TutorMessage,
    auth: AuthUser = Depends(get_current_user),
):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        if not is_premium(user):
            raise HTTPException(403, "AI Tutor — premium funksiya")
        if not ai_service.is_available():
            raise HTTPException(503, "AI servisi mavjud emas")

        # Tarixni client'dan EMAS, server'dagi AiChat'dan tiklaymiz (jailbreak/soxta
        # system-turn injection oldini olish uchun req.history e'tiborga olinmaydi).
        prev = (await session.execute(
            select(AiChat)
            .where(AiChat.user_id == user.id)
            .order_by(AiChat.id.desc())
            .limit(6)
        )).scalars().all()
        history = [{"role": m.role, "content": m.content} for m in reversed(prev)]

        # Save user message
        session.add(AiChat(user_id=user.id, role="user", content=req.message))

        result = await ai_service.chat_tutor(req.message, history=history)
        if not result:
            raise HTTPException(500, "AI'dan javob olib bo'lmadi")

        cost = ai_service.estimate_cost_usd(result["tokens_in"], result["tokens_out"])
        session.add(AiChat(
            user_id=user.id,
            role="assistant",
            content=result["text"],
            tokens_in=result["tokens_in"],
            tokens_out=result["tokens_out"],
            cost_usd=cost,
        ))
        await session.commit()

        return {"reply": result["text"]}


# ===== MOCK TEST =====

class MockStartResponse(BaseModel):
    session_id: str
    test_ids: List[int]
    time_minutes: int


@app.post("/api/mock/start")
async def api_mock_start(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        if not is_premium(user):
            raise HTTPException(403, "Mock Test — premium funksiya")

        # Savollar O'QUVCHI TANLAGAN fandan (29.09.2026 shikoyati: tarixda
        # «Mock test» bosilsa matematika chiqardi — fan filtri yo'q edi).
        # Bot mocki bilan bir xil: fan yordamchisi va faqat variantli savol.
        mavzu_idlari = await fan_mavzu_idlari(session, user)
        if not mavzu_idlari:
            raise HTTPException(404, "Bu fanda mavzular hali yo'q")
        q = (select(Test).where(Test.is_published == True,
                                Test.answer_kind == "mcq",
                                Test.topic_id.in_(mavzu_idlari))
             .order_by(func.random()).limit(10))
        tests = (await session.execute(q)).scalars().all()
        if len(tests) < 10:
            raise HTTPException(404, "Yetarli test yo'q")

        result = []
        for t in tests:
            topic = (await session.execute(select(Topic).where(Topic.id == t.topic_id))).scalar_one_or_none()
            result.append({
                "test_id": t.id,
                "topic_name": topic.name_uz_lat if topic else "",
                "topic_icon": topic.icon if topic else "📚",
                "question_text": t.question_text,
                "options": t.options,
                "image_url": savol_rasm_url(t),
            })

        return {"questions": result, "time_minutes": 20, "total": 10}


class MockSubmitRequest(BaseModel):
    answers: List[dict]  # [{"test_id": 1, "selected": "A"}, ...]
    elapsed_seconds: int = 0


@app.post("/api/mock/submit")
async def api_mock_submit(
    req: MockSubmitRequest,
    auth: AuthUser = Depends(get_current_user),
):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        if not is_premium(user):
            raise HTTPException(403, "Premium kerak")

        correct = 0
        total = len(req.answers)
        by_topic = {}

        for ans in req.answers:
            test = (await session.execute(select(Test).where(Test.id == ans["test_id"]))).scalar_one_or_none()
            if not test:
                continue
            is_correct_ans = (ans.get("selected") == test.correct_option_id)
            if is_correct_ans:
                correct += 1

            topic = (await session.execute(select(Topic).where(Topic.id == test.topic_id))).scalar_one_or_none()
            if topic:
                k = topic.name_uz_lat
                by_topic.setdefault(k, {"icon": topic.icon, "total": 0, "correct": 0})
                by_topic[k]["total"] += 1
                if is_correct_ans:
                    by_topic[k]["correct"] += 1

            await record_attempt(session, user, test, ans.get("selected", "?"), 0, award_xp=False)

        full_total = 10
        score_percent = int(correct * 100 / full_total) if full_total else 0
        dtm_ball = int(score_percent * 1.89)

        return {
            "correct": correct,
            "total": full_total,
            "answered": total,
            "score_percent": score_percent,
            "dtm_ball": dtm_ball,
            "elapsed_seconds": req.elapsed_seconds,
            "by_topic": [
                {"name": k, "icon": v["icon"], "total": v["total"], "correct": v["correct"],
                 "accuracy": int(v["correct"] * 100 / v["total"])}
                for k, v in by_topic.items()
            ],
        }


# ===== EXPLAIN TOPIC =====

@app.post("/api/explain/{topic_id}")
async def api_explain_topic(topic_id: int, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        if not is_premium(user):
            raise HTTPException(403, "Premium kerak")
        if not ai_service.is_available():
            raise HTTPException(503, "AI mavjud emas")

        topic = (await session.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
        if not topic:
            raise HTTPException(404, "Mavzu topilmadi")

        explanation = await ai_service.explain_topic(topic.name_uz_lat)
        if not explanation:
            raise HTTPException(500, "AI javob bermadi")

        return {"topic": topic.name_uz_lat, "icon": topic.icon, "explanation": explanation}


# ═══════════════════════ ADMIN API ═══════════════════════

@app.get("/api/admin/check")
async def admin_check(auth: AuthUser = Depends(get_current_user)):
    """Foydalanuvchi admin/mutaxassismi — UI shunga qarab tugma ko'rsatadi."""
    role = "user"
    if auth.tg_id in settings.admin_ids_list:
        role = "admin"
    else:
        async with SessionLocal() as s:
            u = (await s.execute(select(User).where(User.tg_user_id == auth.tg_id))).scalar_one_or_none()
            if u and u.role in ("admin", "video", "mutaxassis"):
                role = u.role
    return {"role": role, "is_admin": role == "admin", "is_expert": role == "video"}


@app.get("/api/admin/overview")
async def admin_overview(auth: AuthUser = Depends(require_admin)):
    """Dashboard: asosiy raqamlar + 14 kunlik faollik grafigi."""
    from datetime import timedelta
    from bot.database import Lesson, TestAttempt, MentorAlert, Subtopic

    async with SessionLocal() as s:
        async def c(q):
            return (await s.execute(q)).scalar() or 0

        now = datetime.utcnow()
        topics = await c(select(func.count()).select_from(Topic).where(Topic.section_no > 0))
        subs = await c(select(func.count()).select_from(Subtopic))
        with_video = await c(select(func.count(func.distinct(Lesson.topic_id))))
        with_test = await c(select(func.count(func.distinct(Test.topic_id))))
        tests = await c(select(func.count()).select_from(Test))
        videos = await c(select(func.count()).select_from(Lesson))

        users = await c(select(func.count()).select_from(User))
        members = await c(select(func.count()).select_from(User)
                          .where(User.premium_until.isnot(None), User.premium_until > now))
        experts = await c(select(func.count()).select_from(User).where(User.role == "video"))
        alerts = await c(select(func.count()).select_from(MentorAlert)
                         .where(MentorAlert.status == "open"))
        act_day = await c(select(func.count(func.distinct(TestAttempt.user_id)))
                          .where(TestAttempt.attempted_at >= now - timedelta(days=1)))
        act_week = await c(select(func.count(func.distinct(TestAttempt.user_id)))
                           .where(TestAttempt.attempted_at >= now - timedelta(days=7)))

        # 14 kunlik faollik (grafik uchun)
        series = []
        for i in range(13, -1, -1):
            d0 = (now - timedelta(days=i)).replace(hour=0, minute=0, second=0, microsecond=0)
            d1 = d0 + timedelta(days=1)
            n = await c(select(func.count()).select_from(TestAttempt)
                        .where(TestAttempt.attempted_at >= d0, TestAttempt.attempted_at < d1))
            series.append({"date": d0.strftime("%d.%m"), "count": n})

    return {
        "content": {"topics": topics, "subtopics": subs, "with_video": with_video,
                    "with_test": with_test, "videos": videos, "tests": tests},
        "people": {"users": users, "members": members, "experts": experts,
                   "alerts": alerts, "active_day": act_day, "active_week": act_week},
        "activity": series,
    }


@app.get("/api/admin/topics")
async def admin_topics(auth: AuthUser = Depends(require_admin)):
    """Jadval: har mavzu bo'yicha qism mavzu / video / test holati."""
    from bot.database import Lesson, Subtopic

    async with SessionLocal() as s:
        topics = (await s.execute(
            select(Topic).where(Topic.section_no > 0).order_by(Topic.order)
        )).scalars().all()

        vid = {}
        for tid, kind, cnt in (await s.execute(
            select(Lesson.topic_id, Lesson.kind, func.count()).group_by(Lesson.topic_id, Lesson.kind)
        )).all():
            m, mi = vid.get(tid, (0, 0))
            vid[tid] = (m + cnt, mi) if kind != "micro" else (m, mi + cnt)
        tst = dict((await s.execute(
            select(Test.topic_id, func.count()).group_by(Test.topic_id))).all())
        sub = dict((await s.execute(
            select(Subtopic.topic_id, func.count()).group_by(Subtopic.topic_id))).all())

        out = []
        for t in topics:
            m, mi = vid.get(t.id, (0, 0))
            out.append({
                "id": t.id, "section_no": t.section_no, "section": t.section or "—",
                "topic": t.name_uz_lat, "icon": t.icon,
                "subs": sub.get(t.id, 0), "main": m, "micro": mi,
                "tests": tst.get(t.id, 0),
                "status": "ok" if m else ("partial" if mi else "none"),
            })
    return out


@app.get("/api/admin/users")
async def admin_users(
    q: Optional[str] = None,
    filter: str = "all",
    limit: int = 50,
    auth: AuthUser = Depends(require_admin),
):
    """Foydalanuvchilar: qidiruv + filtr (all/members/experts/active)."""
    from datetime import timedelta
    from bot.database import TestAttempt

    limit = max(1, min(limit, 200))
    now = datetime.utcnow()
    async with SessionLocal() as s:
        stmt = select(User)
        if filter == "members":
            stmt = stmt.where(User.premium_until.isnot(None), User.premium_until > now)
        elif filter == "experts":
            stmt = stmt.where(User.role == "video")
        elif filter == "active":
            stmt = stmt.where(User.last_active_at >= now - timedelta(days=7))
        if q:
            like = f"%{q.strip()}%"
            stmt = stmt.where(User.first_name.ilike(like) | User.tg_username.ilike(like))
        rows = (await s.execute(stmt.order_by(User.last_active_at.desc()).limit(limit))).scalars().all()

        ids = [u.id for u in rows]
        att = {}
        if ids:
            att = dict((await s.execute(
                select(TestAttempt.user_id, func.count())
                .where(TestAttempt.user_id.in_(ids)).group_by(TestAttempt.user_id)
            )).all())

        out = []
        for u in rows:
            is_member = bool(u.premium_until and u.premium_until > now)
            out.append({
                "tg_id": u.tg_user_id, "name": u.first_name or "—",
                "username": u.tg_username, "role": u.role,
                "member": is_member,
                "until": u.premium_until.strftime("%d.%m.%Y") if is_member else None,
                "xp": u.xp or 0, "streak": u.streak_days or 0,
                "attempts": att.get(u.id, 0),
                "level": u.placement_level, "percent": u.placement_percent,
                "last": u.last_active_at.strftime("%d.%m %H:%M") if u.last_active_at else None,
            })
    return out




# ═══════════════════ MUTAXASSIS TAHLILI ═══════════════════
#
# Botda bu kesimlar bor (`/oqsayotganlar`, `/zaif_savollar`), lekin
# Telegram xabarida uzun ro'yxatni o'qish qiyin: har qator ikki satrga
# bo'linadi va o'nta o'quvchidan keyin ekran to'lib ketadi. Telefon
# ekranida jadval ancha qulay — shuning uchun o'sha xizmat mini
# ilovaga ham chiqariladi.
#
# Huquq: `require_mutaxassis` — mutaxassis, admin va bosh admin.
# Fan cheklovi `rollar.faol_fan` orqali: fizika mutaxassisiga tarix
# o'quvchilarining ro'yxati kerak emas va ko'rsatilmaydi.


async def require_mutaxassis(auth: AuthUser = Depends(get_current_user)) -> AuthUser:
    """Tahlilni ko'rish huquqi."""
    from bot.services import rollar

    async with SessionLocal() as s:
        user = (await s.execute(
            select(User).where(User.tg_user_id == auth.tg_id))).scalar_one_or_none()
        if user is not None and rollar.mutaxassis_mi(user):
            return auth
    if auth.tg_id in settings.admin_ids_list:
        return auth
    raise HTTPException(403, "Faqat mutaxassis va admin uchun")


async def _tahlil_foydalanuvchisi(tg_id: int):
    """Xodim obyekti va uning fan cheklovi."""
    from bot.services import rollar

    async with SessionLocal() as s:
        user = (await s.execute(
            select(User).where(User.tg_user_id == tg_id))).scalar_one_or_none()
    fan_id = rollar.faol_fan(user) if user is not None else None
    return user, fan_id


@app.get("/api/tahlil/oqsayotganlar")
async def tahlil_oqsayotganlar(auth: AuthUser = Depends(require_mutaxassis)):
    """Kim qaysi mavzuda oqsayapti — o'quvchi bo'yicha guruhlangan."""
    from bot.services import matritsa as mx

    _user, fan_id = await _tahlil_foydalanuvchisi(auth.tg_id)
    async with SessionLocal() as s:
        qatorlar = await mx.oqsayotganlar(s, subject_id=fan_id)
        fan = None
        if fan_id:
            fan = (await s.execute(
                select(Subject).where(Subject.id == fan_id))).scalar_one_or_none()

    guruh: dict[int, dict] = {}
    for q in qatorlar:
        yozuv = guruh.setdefault(q.user_id, {
            "ism": q.ism, "tg_id": q.tg_id, "mavzular": []})
        yozuv["mavzular"].append({"mavzu": q.mavzu, "foiz": q.foiz,
                                  "togri": q.togri, "urinish": q.urinish})
    ro = sorted(guruh.values(),
                key=lambda g: min(m["foiz"] for m in g["mavzular"]))
    return {"fan": fan.name_uz_lat if fan else "Hamma fan",
            "oquvchi_soni": len(ro), "qator_soni": len(qatorlar),
            "oquvchilar": ro[:30]}


@app.get("/api/tahlil/zaif-savollar")
async def tahlil_zaif_savollar(auth: AuthUser = Depends(require_mutaxassis)):
    """Ko'pchilik yiqilayotgan savollar; shubhalilari alohida belgilanadi."""
    from bot.services import matritsa as mx

    _user, fan_id = await _tahlil_foydalanuvchisi(auth.tg_id)
    async with SessionLocal() as s:
        qatorlar = await mx.zaif_savollar(s, subject_id=fan_id)

    return {
        "jami": len(qatorlar),
        "shubhali": sum(1 for q in qatorlar if q.shubhali),
        "savollar": [
            {"id": q.test_id, "mavzu": q.mavzu,
             "savol": " ".join(q.savol.split())[:120],
             "foiz": q.foiz, "togri": q.togri, "urinish": q.urinish,
             "shubhali": q.shubhali}
            for q in qatorlar[:40]
        ],
    }


@app.get("/api/zehan")
async def api_zehan(auth: AuthUser = Depends(get_current_user)):
    """Zehan Coin sahifasi — FAQAT KO'RSATISH (v2, 03.11.2026).

    Balans — `users.xp`; o'rin — `get_user_stats` dagi hisobning o'zi
    (ko'proq yig'ganlar soni + 1); daraja — `ui.level_for_xp`. Faollik —
    so'nggi 14 kundagi javoblar soni (`test_attempts`, Toshkent vaqti).
    Tanga tarixi bazada alohida saqlanmaydi, shuning uchun kunlik
    «tanga summasi» ataylab KO'RSATILMAYDI — taxminiy raqam chiqmasin.
    Hech narsa yozilmaydi.
    """
    from datetime import timedelta

    from sqlalchemy import case

    from bot.database import TestAttempt
    from bot.services.umumiy.ui import LEVELS, level_for_xp

    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        xp = int(user.xp or 0)
        orin = int((await session.execute(
            select(func.count()).select_from(User)
            .where(User.xp > xp))).scalar() or 0) + 1

        bugun = (datetime.utcnow() + timedelta(hours=5)).date()
        boshi = bugun - timedelta(days=13)
        chegara = datetime.combine(boshi, datetime.min.time()) - timedelta(hours=5)
        kun = func.date(TestAttempt.attempted_at, "+5 hours")
        qatorlar = (await session.execute(
            select(kun, func.count(),
                   func.sum(case((TestAttempt.is_correct.is_(True), 1), else_=0)))
            .where(TestAttempt.user_id == user.id,
                   TestAttempt.attempted_at >= chegara)
            .group_by(kun))).all()
        sanoq = {str(k): (int(n or 0), int(t or 0)) for k, n, t in qatorlar}

    faollik = []
    for i in range(14):
        sana = (boshi + timedelta(days=i)).isoformat()
        n, t = sanoq.get(sana, (0, 0))
        faollik.append({"sana": sana, "javob": n, "togri": t})

    # Qoidalar `record_attempt` (test_engine.py) dagi raqamlarning
    # aynan o'zi: to'g'ri +15, noto'g'ri +3, har 7 kunlik zanjir +50.
    # Referal mukofotlari — `referral.REWARDS` dan.
    qoidalar = [
        {"belgi": "✅", "matn": "To‘g‘ri javob", "qiymat": "+15"},
        {"belgi": "✍️", "matn": "Noto‘g‘ri javob ham — urinish uchun", "qiymat": "+3"},
        {"belgi": "🔥", "matn": "Har 7 kun ketma-ket shug‘ullanganda", "qiymat": "+50"},
    ]
    try:
        from bot.handlers.sotuv.referral import REWARDS as _REF

        if _REF.get("signup"):
            qoidalar.append({"belgi": "🎁", "matn": "Taklif qilgan do‘stingiz ro‘yxatdan o‘tsa",
                             "qiymat": f"+{_REF['signup']}"})
        if _REF.get("active"):
            qoidalar.append({"belgi": "🏅", "matn": "Do‘stingiz 10 ta test ishlasa",
                             "qiymat": f"+{_REF['active']}"})
    except Exception:
        pass

    return {
        "balans": xp,
        "orin": orin,
        "daraja": level_for_xp(xp),
        "darajalar": [{"chegara": f, "belgi": e, "nom": n}
                      for f, e, n in sorted(LEVELS)],
        "qoidalar": qoidalar,
        "eslatma": "Yechim ko‘rib belgilangan javob va mock test Zehan Coin bermaydi.",
        "faollik": faollik,
    }


@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "time": datetime.utcnow().isoformat(),
        "ai_available": ai_service.is_available(),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "webapp.server:app",
        host=settings.WEB_HOST,
        port=settings.WEB_PORT,
        reload=False,
    )


# --- mock javob varaqasi (mock_wire) ---
import os as _mock_os
from fastapi.responses import FileResponse as _MockFileResponse

from webapp.mock_api import router as _mock_router

app.include_router(_mock_router)

# --- o'rganish oqimi (botdagi dvigatelning o'zi) ---
from webapp.journey_api import router as _journey_router  # noqa: E402

app.include_router(_journey_router)

# --- o'qitish dvigateli (bot bilan AYNI hisob) ---
from webapp.oquv_api import router as _oquv_router  # noqa: E402

app.include_router(_oquv_router)

# --- kitoblar (yopiq sahifa reader) ---
from webapp.kitob_api import router as _kitob_router  # noqa: E402

app.include_router(_kitob_router)

# --- reklama bosishi: uzzehn.uz/p/<fan> → POST /api/click → bot ---
from webapp.clicks import router as _clicks_router  # noqa: E402

app.include_router(_clicks_router)


@app.get("/mock")
async def _mock_sheet():
    """Javob varaqasi — alohida sahifa (asosiy Mini App'dan ajratilgan)."""
    return _MockFileResponse(
        _mock_os.path.join(_mock_os.path.dirname(__file__), "static", "mock.html"))


# 💰 Moliya va buxgalteriya paneli (/moliya, /api/moliya/*)
from webapp.moliya_api import mount as _moliya_mount
_moliya_mount(app)
