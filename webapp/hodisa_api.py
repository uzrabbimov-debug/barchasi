# -*- coding: utf-8 -*-
"""Mini App o'quv hodisalari va «davom etish» konteksti.

    POST /api/hodisa   — mijoz tomonidagi harakat (ilova ochildi, nazariya, video…)
    GET  /api/davom    — oxirgi mazmunli o'quv holati (UI keyingi sprintda)

FOYDALANUVCHI FAQAT IMZODAN. So'rov tanasida `user_id` yo'q va qabul
qilinmaydi: kim ekanligi `get_current_user` (Telegram initData yoki bot belgisi)
dan olinadi. Fan ham mijozdan olinmaydi — jurnal uni mavzuning kanonik fanidan
hisoblaydi (`jurnal._fan_va_mavzu`).

TAKROR SO'ROV. Mijoz har harakatga `client_event_id` beradi; kalit
`mini:<user_id>:<client_event_id>` UNIQUE — tarmoq qayta urinishi ikkinchi
qator yaratmaydi, bir foydalanuvchining kaliti boshqasinikini to'smaydi.

Javoblar (`question_answered`) bu yerdan EMAS — ular serverda
`record_attempt` ichida yoziladi (mijozga ishonilmaydi).
"""
from __future__ import annotations

import re
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from bot.services.analitika import jurnal as J
from webapp.deps import AuthUser, get_current_user, get_db_user

router = APIRouter(prefix="/api", tags=["hodisa"])

RUXSATLI = {
    "miniapp_open": J.MINIAPP_OPEN,
    "subject_open": J.SUBJECT_OPEN,
    "topic_open": J.TOPIC_OPEN,
    "theory_open": J.LESSON_OPEN,
    "video_open": J.VIDEO_OPEN,
    "test_start": J.TEST_START,
    "test_finish": J.TEST_FINISH,
    "review_start": J.REVIEW_START,
    "review_finish": J.REVIEW_FINISH,
}
KALIT_NAQSH = re.compile(r"^[A-Za-z0-9_-]{8,64}$")


class HodisaSorovi(BaseModel):
    turi: str
    client_event_id: str
    topic_id: Optional[int] = None


def _db():
    from bot import database

    return database.SessionLocal


@router.post("/hodisa")
async def hodisa(req: HodisaSorovi, auth: AuthUser = Depends(get_current_user)):
    turi = RUXSATLI.get(req.turi)
    if turi is None:
        raise HTTPException(400, "Noma'lum hodisa turi")
    if not KALIT_NAQSH.match(req.client_event_id or ""):
        raise HTTPException(400, "client_event_id yaroqsiz")
    async with _db()() as session:
        user = await get_db_user(auth, session)
        oquv = turi in J.OQUV_FAOLLIK
        try:
            from bot.services.oquv import faollik

            await faollik.belgila(session, user.id, oquv=oquv)
        except Exception:
            pass
        J.yoz(user.id, turi, source=J.MINIAPP, screen="MiniApp",
              topic_id=req.topic_id if req.topic_id and req.topic_id > 0 else None,
              idempotency_key=f"mini:{user.id}:{req.client_event_id}",
              _fan_zaxira=user.current_subject_id if getattr(user, "fan_tanlandi", False) else None)
    return {"ok": True, "yozildi": bool(J.settings.USER_EVENTS_ENABLED)}


@router.get("/davom")
async def davom(auth: AuthUser = Depends(get_current_user)):
    from bot.services.oquv import davom as D

    async with _db()() as session:
        user = await get_db_user(auth, session)
        k = await D.davom_konteksti(session, user)
    if k is None:
        return {"bor": False}
    return {"bor": True, "turi": k.turi, "subject_id": k.subject_id, "topic_id": k.topic_id,
            "topic_nomi": k.topic_nomi, "review_id": k.review_id, "oxirgi_ball": k.oxirgi_ball,
            "sana_matni": k.sana_matni}
