# -*- coding: utf-8 -*-
"""Mock javob varaqasi API — Mini App uchun.

Butun hisob-kitob `bot/services/mock/mock_engine.py` va `mock_store.py` da:
bu modul faqat HTTP qatlami. Shuning uchun bot va Mini App **bir xil**
ball, daraja va tahlilni beradi — ikki xil haqiqat bo'lishi mumkin emas.

Uchta qat'iy qoida bu yerda ham saqlanadi:

1. Hech qanday javob oldindan tanlanmaydi; javobsiz pozitsiya "noto'g'ri"
   emas.
2. Taymer **serverdan** hisoblanadi (`started_at` dan) — sahifani
   yangilash yoki ilovani yopib-ochish vaqtni qaytarmaydi.
3. Har bosish darhol saqlanadi — telefon o'chsa ham javoblar joyida.
"""
from __future__ import annotations

import asyncio

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select

from bot.database import SessionLocal, Subject
from bot.services import mock_engine as me
from bot.services import mock_rasm
from bot.services import mock_store as store
from bot.services.oquv.test_engine import is_premium
from webapp.deps import AuthUser, get_current_user, get_db_user

router = APIRouter(prefix="/api/mock", tags=["mock"])


# ---------------------------------------------------------------------------
# So'rov modellari
# ---------------------------------------------------------------------------

class ProfilSorovi(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None


class OchishSorovi(BaseModel):
    code: Optional[str] = None
    mock_id: Optional[int] = None


class JavobSorovi(BaseModel):
    attempt_id: int
    slot: int
    part: str = ""
    value: Optional[str] = None      # None — javobni o'chirish
    seconds: int = 0
    flagged: Optional[bool] = None


class YakunSorovi(BaseModel):
    attempt_id: int


# ---------------------------------------------------------------------------
# Yordamchilar
# ---------------------------------------------------------------------------

async def _qolgan_sekund(urinish, mock) -> Optional[int]:
    """Taymersiz rejimda None. Vaqt serverdagi `started_at` dan olinadi."""
    if (urinish.timer_mode or mock.timer_mode) != "timed":
        return None
    ketgan = (datetime.utcnow() - urinish.started_at).total_seconds()
    return max(0, int(mock.time_limit_min * 60 - ketgan))


def _varaqa_sxemasi(items, klaviatura: str, mock=None) -> list[dict]:
    """Varaqaning har qatori: nechanchi savol, qanday javob kutilmoqda."""
    qatorlar = []
    for it in items:
        qismlar = me.ball_qismlari(it.ball)
        ochiq = it.test_kind == "O"
        qatorlar.append({
            "slot": it.slot_no,
            "kind": it.test_kind,
            "section": it.section or "",
            "ball": round(sum(b for _p, b in qismlar), 2),
            "options": [] if ochiq else store.variantlar(it.test_kind),
            "parts": [
                {"part": p, "ball": b} for p, b in qismlar
            ] if ochiq else [{"part": "", "ball": qismlar[0][1]}],
            "input": ("math" if klaviatura == "math" else "text") if ochiq else "choice",
            # Savol rasmi mavjudligini oldindan aytamiz: varaqa faqat
            # bor rasmni so'raydi, yo'q joyga bo'sh quti chizmaydi.
            "has_image": bool(mock is not None
                              and store.rasm_yoli(mock, it.slot_no)),
        })
    return qatorlar


async def _holat(session, urinish, mock, items) -> dict:
    berilgan = await store.javoblar(session, urinish)
    fan = (await session.execute(
        select(Subject).where(Subject.id == mock.subject_id))).scalar_one_or_none()
    klaviatura = store.klaviatura_turi(mock, fan.code if fan else None)

    return {
        "attempt_id": urinish.id,
        "mock": {
            "id": mock.id,
            "name": mock.name,
            "code": mock.code,
            "subject": fan.name_uz_lat if fan else "",
            "question_count": mock.question_count,
            "total_ball": mock.total_ball,
            "timer": (urinish.timer_mode or mock.timer_mode) == "timed",
            "time_limit_min": mock.time_limit_min,
            "keyboard": klaviatura,
        },
        "rows": _varaqa_sxemasi(items, klaviatura, mock),
        "answers": [
            {"slot": s, "part": p, "value": j.answer_raw or "", "flagged": bool(j.flagged)}
            for (s, p), j in berilgan.items()
        ],
        "remaining_seconds": await _qolgan_sekund(urinish, mock),
    }


# ---------------------------------------------------------------------------
# Endpointlar
# ---------------------------------------------------------------------------

@router.get("/profile")
async def profil(auth: AuthUser = Depends(get_current_user)):
    """Varaqani ochishdan oldin nima yetishmayotgani.

    Ism reyting jadvalida ko'rinadi, telefon esa natija va sertifikat
    masalasida yagona ishonchli aloqa. Ilgari ularni faqat botda kiritish
    mumkin edi va havola bilan kelgan o'quvchi mini-app ostonasida
    to'xtab qolardi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        return {
            "name": user.first_name or "",
            "phone": user.phone or "",
            "needs": [k for k, v in (("name", user.first_name),
                                     ("phone", user.phone))
                      if not (v or "").strip()],
        }


@router.post("/profile")
async def profil_saqla(req: ProfilSorovi,
                       auth: AuthUser = Depends(get_current_user)):
    """Ism va telefonni saqlaydi (bot bilan bir xil normallashtirish)."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)

        if req.name is not None:
            ism = " ".join(req.name.strip().split())[:64]
            if len(ism) < 2:
                raise HTTPException(422, "Ismni to'liqroq yozing")
            user.first_name = ism

        if req.phone is not None:
            raqam = me.telefon_normallash(req.phone)
            if not raqam:
                raise HTTPException(
                    422, "Raqam tushunarsiz. Masalan: +998901234567")
            user.phone = raqam

        await session.commit()
        return {"ok": True, "name": user.first_name or "",
                "phone": user.phone or ""}


@router.post("/open")
async def ochish(req: OchishSorovi, auth: AuthUser = Depends(get_current_user)):
    """Kod (yoki mock_id) bo'yicha varaqani ochadi.

    Tugatilmagan urinish bo'lsa **o'sha davom etadi** — ilova yopilib
    qolsa ham javoblar yo'qolmaydi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)

        if req.code:
            mock = await store.kod_bilan_top(session, req.code.strip().upper())
        elif req.mock_id:
            mock = await store.mock_ol(session, req.mock_id)
        else:
            raise HTTPException(400, "Kod yoki mock_id kerak")

        if not mock:
            raise HTTPException(404, "Bunday test topilmadi")
        if not mock.is_published and not mock.code:
            raise HTTPException(404, "Test hali ochilmagan")
        if mock.access_level == "premium" and not is_premium(user):
            raise HTTPException(403, "Bu variant premium foydalanuvchilar uchun")

        # Ism va telefon — reyting va aloqa uchun; botdagi darvoza bilan bir xil
        if not (user.first_name or "").strip() or not (user.phone or "").strip():
            raise HTTPException(
                428, "profil")   # sahifa o'zi ism/telefon ekranini ochadi

        if mock.code_active_until and mock.code_active_until < datetime.utcnow():
            raise HTTPException(410, "Bu testning muddati tugagan")

        urinish = await store.faol_urinish(session, user, mock.id)
        if urinish is None:
            oldingi = await store.urinishlar_soni(session, user, mock.id)
            if mock.max_attempts and oldingi >= mock.max_attempts:
                # Matn o'quvchiga TO'G'RIDAN-TO'G'RI ko'rsatiladi (mock.js
                # `detail` ni ekranga chiqaradi), shuning uchun u sababni
                # ham aytadi — «tugadi» yolg'iz o'zi xatodek ko'rinadi.
                raise HTTPException(409, (
                    "Siz bu testni allaqachon ishlagansiz. Mock bir marta "
                    "ishlanadi — natijangizni botdan ko'ring."
                    if mock.max_attempts == 1 else
                    f"Urinishlar tugadi ({mock.max_attempts} ta)"))
            urinish = await store.urinish_boshla(session, user, mock, "submit")

        items = await store.slotlar(session, mock.id)
        return await _holat(session, urinish, mock, items)


@router.post("/answer")
async def javob(req: JavobSorovi, auth: AuthUser = Depends(get_current_user)):
    """Bitta pozitsiyaning javobini saqlaydi (yoki o'chiradi)."""
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        urinish = await store.urinish_ol(session, req.attempt_id)
        if urinish is None or urinish.user_id != user.id:
            raise HTTPException(404, "Urinish topilmadi")
        if urinish.is_finished:
            raise HTTPException(409, "Urinish yakunlangan")

        mock = await store.mock_ol(session, urinish.mock_id)
        qolgan = await _qolgan_sekund(urinish, mock)
        if qolgan is not None and qolgan <= 0:
            n = await store.natija(session, urinish, saqla=True, vaqt_tugadi=True)
            raise HTTPException(410, "Vaqt tugadi — test avtomatik yakunlandi")

        qiymat = (req.value or "").strip()[:200] or None
        await store.javob_yoz(session, urinish, req.slot, req.part, qiymat,
                              seconds=max(0, min(req.seconds, 1800)),
                              flagged=req.flagged)

        berilgan = await store.javoblar(session, urinish)
        toldirilgan = sum(1 for j in berilgan.values() if (j.answer_raw or "").strip())
        return {"ok": True, "answered": toldirilgan, "remaining_seconds": qolgan}


@router.post("/finish")
async def yakunlash(req: YakunSorovi, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        urinish = await store.urinish_ol(session, req.attempt_id)
        if urinish is None or urinish.user_id != user.id:
            raise HTTPException(404, "Urinish topilmadi")

        mock = await store.mock_ol(session, urinish.mock_id)
        if not urinish.is_finished:
            qolgan = await _qolgan_sekund(urinish, mock)
            await store.natija(session, urinish, saqla=True,
                               vaqt_tugadi=qolgan is not None and qolgan <= 0)

        return await _natija_javobi(session, user, urinish, mock)


@router.get("/rasm/{attempt_id}/{slot}/bolaklar")
async def savol_bolaklari(attempt_id: int, slot: int, k: float = 1.0,
                          auth: AuthUser = Depends(get_current_user)):
    """Kartaning telefonga moslangan bo'laklari.

    A4 betdan kesilgan karta telefonda ikki-uch barobar kichrayadi va
    savol o'qilmaydi. Karta bo'sh satrlar bo'yicha bo'laklarga bo'linadi;
    har bo'lak o'z eniga qarab ekranga cho'ziladi — matn kattalashadi,
    chizma esa buzilmaydi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        urinish = await store.urinish_ol(session, attempt_id)
        if urinish is None or urinish.user_id != user.id:
            raise HTTPException(404, "Urinish topilmadi")

        mock = await store.mock_ol(session, urinish.mock_id)
        yol = store.rasm_yoli(mock, slot) if mock else None
        if yol is None:
            raise HTTPException(404, "Savol rasmi yo'q")

        try:
            # PIL ishi (A4 rasmni bo'laklash) — uvicorn'ning yagona
            # loop'ini bloklamasligi uchun alohida oqimda bajariladi:
            # jonli imtihonda har rasm so'rovi javob saqlashni navbatga
            # qo'yib qo'yardi.
            bolaklar = await asyncio.to_thread(mock_rasm.telefon_bolaklari, yol, k)
        except Exception:
            # Bo'lish qandaydir sababga ko'ra bo'lmasa — butun karta.
            # Savolsiz qolishdan ko'ra kichikroq karta yaxshi.
            bolaklar = []

        if not bolaklar:
            return {"parts": [{"index": -1, "width": 0, "height": 0,
                               "share": 100.0}]}
        return {"parts": [{"index": i, "width": b.kenglik,
                           "height": b.balandlik, "share": b.ulush}
                          for i, b in enumerate(bolaklar)]}


@router.get("/rasm/{attempt_id}/{slot}")
async def savol_rasmi(attempt_id: int, slot: int, bolak: int = -1, k: float = 1.0,
                      auth: AuthUser = Depends(get_current_user)):
    """Savol rasmi — Mini App ichida ko'rsatish uchun.

    Rasm faqat SHU urinish egasiga beriladi: aks holda e'lon qilinmagan
    mockning savollari havola orqali tarqalib ketardi. Shuning uchun
    sahifa rasmni `<img src>` bilan emas, `fetch` bilan (initData
    sarlavhasi bilan) oladi.
    """
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        urinish = await store.urinish_ol(session, attempt_id)
        if urinish is None or urinish.user_id != user.id:
            raise HTTPException(404, "Urinish topilmadi")

        mock = await store.mock_ol(session, urinish.mock_id)
        yol = store.rasm_yoli(mock, slot) if mock else None
        if yol is None:
            raise HTTPException(404, "Savol rasmi yo'q")

        if bolak >= 0:
            qismlar = await asyncio.to_thread(mock_rasm.telefon_bolaklari, yol, k)
            if bolak >= len(qismlar):
                raise HTTPException(404, "Bunday bo'lak yo'q")
            yol = qismlar[bolak].fayl

        return FileResponse(yol, media_type="image/png",
                            headers={"Cache-Control": "private, max-age=86400"})


@router.get("/result/{attempt_id}")
async def natija(attempt_id: int, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        urinish = await store.urinish_ol(session, attempt_id)
        if urinish is None or urinish.user_id != user.id:
            raise HTTPException(404, "Natija topilmadi")
        mock = await store.mock_ol(session, urinish.mock_id)
        return await _natija_javobi(session, user, urinish, mock)


async def _natija_javobi(session, user, urinish, mock) -> dict:
    n = await store.natija(session, urinish, vaqt_tugadi=urinish.timed_out)
    # Jonli/kanal mock (`result_mode='after_close'`): test yopilmaguncha
    # na ball, na javoblar xaritasi ko'rsatiladi — aks holda birinchi
    # topshirganlar qaysi javobi xato ekanini bilib, kalitni tarqatardi.
    if not store.natija_ochiqmi(mock):
        return {
            "attempt_id": urinish.id, "mock_name": mock.name, "pending": True,
            "answered": n.togri + n.xato, "blank": n.bosh,
            "seconds": n.vaqt.jami_sekund, "timed_out": bool(urinish.timed_out),
        }
    toliq = not (mock.analysis_level == "premium" and not is_premium(user))

    javob = {
        "attempt_id": urinish.id,
        "mock_name": mock.name,
        "ball": n.ball,
        "max_ball": n.maksimal_ball,
        "percent": n.percent,
        "level": n.daraja,
        # Rasmiy shkala: T-ball va undan chiqadigan OTM balli. `t_estimated`
        # — guruh hali kichik, baho aniqlashadi.
        "t_ball": n.t_ball,
        "t_estimated": n.t_taxminiy,
        "t_group": n.guruh_soni,
        "otm": {"1-fan": n.otm("1-fan"), "2-fan": n.otm("2-fan")},
        "correct": n.togri,
        "wrong": n.xato,
        "blank": n.bosh,
        "seconds": n.vaqt.jami_sekund,
        "timed_out": bool(urinish.timed_out),
        "map": [
            {"belgi": p.belgi,
             "holat": "togri" if p.togri else ("bosh" if p.javobsiz else "xato")}
            for p in n.pozitsiyalar
        ],
        "full_analysis": toliq,
    }

    keyingi = n.keyingi
    if keyingi:
        nom, farq = keyingi
        javob["next_level"] = {"name": nom, "t_needed": farq}

    orin = await store.reytingdagi_orin(session, mock.id, user.id)
    if orin:
        javob["rank"] = {"orin": orin["orin"], "jami": orin["jami"]}
    javob["top"] = await store.reyting(session, mock.id, limit=10)

    if toliq:
        javob["sections"] = [
            {"nom": b.nom, "olingan": b.olingan, "maksimal": b.maksimal,
             "foiz": b.foiz, "togri": b.togri, "xato": b.xato, "bosh": b.bosh,
             "yoqotilgan": b.yoqotilgan}
            for b in n.bolimlar
        ]
        javob["reasons"] = [
            {"sabab": s, "izoh": me.SABAB_IZOH.get(s, ""), "savollar": belgilar}
            for s, belgilar in sorted(n.sabablar.items(), key=lambda x: -len(x[1]))
        ]
        javob["time"] = {
            "measured": n.vaqt.olchandimi,
            "average": n.vaqt.ortacha_sekund,
            "longest": [{"belgi": b, "sekund": s} for b, s in n.vaqt.eng_uzun],
            "rushed": n.vaqt.tez_xatolar,
            "ran_out": n.vaqt.vaqt_yetmadi,
        }

    return javob
