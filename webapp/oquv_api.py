# -*- coding: utf-8 -*-
"""Mini App uchun o'qitish dvigateli — BOTDAGI HISOBNING O'ZI.

Talab §31: «Telegram bot va Mini App BIR XIL learning state
ishlatsin. Ikki xil progress hisoblama.»

Shuning uchun bu modul yangi mantiq YOZMAYDI. Har bir endpoint
`bot/services/oquv/*` dagi o'sha funksiyani chaqiradi va natijani
JSON ga aylantiradi. Qoida botda o'zgarsa Mini App'da ham o'sha
zahoti o'zgaradi — ikki nusxa hisob bo'lmaydi.

`xarita_json` / `reja_json` ATAYLAB HTTP dan ajratilgan sof
funksiyalar: `tests/test_oquv_dvigatel.py` aynan shularni botdagi
natija bilan solishtiradi.

    GET  /api/o/xarita          — bilim xaritasi
    GET  /api/o/reja            — bugungi reja
    POST /api/o/sessiya/boshla  — sessiyani ochish
    POST /api/o/sessiya/yakun   — «Bugunga yetarli»
    GET  /api/o/kartochka       — kartochka navbati
    POST /api/o/kartochka/baho  — kartochkaga baho
    GET  /api/o/xatolar         — xato daftari (toifalari bilan)
"""
from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select

from bot.database import MethodType, SessionLocal, User
from bot.models_oquv import (HOLAT_BELGISI, HOLAT_NOMI, XATO_NOMI,
                             AttemptError, Flashcard)
from bot.services.oquv import kartochka as kartochka_srv
from bot.services.oquv import mahorat, reja, sessiya
from bot.services.oquv.xato_tasnifi import INTERVENTION_NOMI
from webapp.deps import AuthUser, get_current_user, get_db_user

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/o", tags=["oquv"])


def _fan_id(user: User) -> int:
    return getattr(user, "current_subject_id", None) or 1


# ─────────────────── sof funksiyalar (test uchun) ───────────────────


async def xarita_json(session, user: User, subject_id: int) -> dict:
    """Bilim xaritasi — botdagi `mahorat.xarita` ning JSON ko'rinishi."""
    x = await mahorat.xarita(session, user, subject_id)
    return {
        "subject_id": x.subject_id,
        "umumiy_foiz": x.umumiy_foiz,
        "jami": x.jami,
        "ozlashtirgan": x.ozlashtirgan,
        "qisman": x.qisman,
        "bilmaydi": x.bilmaydi,
        "tekshirilmagan": x.tekshirilmagan,
        "bolimlar": [
            {
                "nom": b.nom,
                "section_no": b.section_no,
                "foiz": b.foiz,
                "jami": b.jami,
                "ozlashtirgan": b.ozlashtirgan,
                "qisman": b.qisman,
                "bilmaydi": b.bilmaydi,
                "tekshirilmagan": b.tekshirilmagan,
            }
            for b in x.bolimlar
        ],
        "belgilar": HOLAT_BELGISI,
        "holat_nomi": HOLAT_NOMI,
    }


async def reja_json(session, user: User, subject_id: int) -> dict:
    """Bugungi reja — botdagi `reja.tuz` ning JSON ko'rinishi."""
    r = await reja.tuz(session, user, subject_id)
    return {
        "subject_id": r.subject_id,
        "daqiqa": r.daqiqa,
        "umumiy_foiz": r.umumiy_foiz,
        "bosh": r.bosh,
        "biladi": r.biladi,
        "mustahkamlash": r.mustahkamlash,
        "noldan": r.noldan,
        "bandlar": [b.dict() for b in r.bandlar],
    }


async def xatolar_json(session, user: User, subject_id: int, limit: int = 20) -> dict:
    """Xato daftari — toifasi va keyingi harakati bilan."""
    rows = (await session.execute(
        select(AttemptError)
        .where(AttemptError.user_id == user.id,
               AttemptError.subject_id == subject_id)
        .order_by(AttemptError.created_at.desc()).limit(limit)
    )).scalars().all()

    nomlar = {}
    sids = [r.skill_id for r in rows if r.skill_id]
    if sids:
        nomlar = {
            m.id: m.name for m in (await session.execute(
                select(MethodType).where(MethodType.id.in_(sids))
            )).scalars().all()
        }

    return {
        "jami": len(rows),
        "xatolar": [
            {
                "id": r.id,
                "mahorat": nomlar.get(r.skill_id, ""),
                "toifa": r.category,
                "toifa_nomi": XATO_NOMI.get(r.category, r.category),
                "harakat": r.intervention,
                "harakat_nomi": INTERVENTION_NOMI.get(r.intervention, ""),
                "bajarildi": r.bajarildi,
                "sana": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ],
    }


# ───────────────────────── HTTP endpointlar ─────────────────────────


@router.get("/xarita")
async def api_xarita(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(session, auth)
        return await xarita_json(session, user, _fan_id(user))


@router.get("/reja")
async def api_reja(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(session, auth)
        return await reja_json(session, user, _fan_id(user))


@router.get("/xatolar")
async def api_xatolar(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(session, auth)
        return await xatolar_json(session, user, _fan_id(user))


@router.post("/sessiya/boshla")
async def api_sessiya_boshla(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(session, auth)
        fan = _fan_id(user)
        r = await reja.tuz(session, user, fan)
        ss = await sessiya.boshla(session, user, fan, reja=r)
        await session.commit()
        return {"sessiya_id": ss.id, "reja": [b.dict() for b in r.bandlar],
                "daqiqa": r.daqiqa}


@router.post("/sessiya/yakun")
async def api_sessiya_yakun(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(session, auth)
        fan = _fan_id(user)
        ochiq = (await session.execute(
            select(sessiya.StudySession).where(
                sessiya.StudySession.user_id == user.id,
                sessiya.StudySession.subject_id == fan,
                sessiya.StudySession.holat == "ochiq",
            ).order_by(sessiya.StudySession.id.desc())
        )).scalars().first()
        if ochiq is None:
            raise HTTPException(404, "Ochiq sessiya yo'q")
        y = await sessiya.yakunla(session, user, ochiq)
        await session.commit()
        return {
            "daqiqa": y.daqiqa, "savol_soni": y.savol_soni,
            "togri_soni": y.togri_soni, "yangi_mahorat": y.yangi_mahorat,
            "boshlangich_foiz": y.boshlangich_foiz,
            "yakuniy_foiz": y.yakuniy_foiz, "osish": y.osish,
        }


@router.get("/kartochka")
async def api_kartochka(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(session, auth)
        navbat = await kartochka_srv.navbat(session, user, _fan_id(user))
        return {
            "kartochkalar": [
                {"id": c.id, "front": c.front, "back": c.back,
                 "manba": c.manba}
                for c in navbat
            ]
        }


class KartochkaBaho(BaseModel):
    flashcard_id: int
    rating: int   # 0 bilmadim / 1 qiyin / 2 bildim


@router.post("/kartochka/baho")
async def api_kartochka_baho(
    body: KartochkaBaho, auth: AuthUser = Depends(get_current_user)
):
    if body.rating not in (0, 1, 2):
        raise HTTPException(400, "rating 0, 1 yoki 2 bo'lishi kerak")
    async with SessionLocal() as session:
        user = await get_db_user(session, auth)
        card = (await session.execute(
            select(Flashcard).where(Flashcard.id == body.flashcard_id)
        )).scalar_one_or_none()
        if card is None or not card.is_published:
            raise HTTPException(404, "Kartochka topilmadi")
        n = await kartochka_srv.baho(session, user, card, body.rating)
        await session.commit()
        return {"bosqich": n.bosqich,
                "next_review_at": n.next_review_at.isoformat()}
