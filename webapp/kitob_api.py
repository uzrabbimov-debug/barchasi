# -*- coding: utf-8 -*-
"""📚 Kitoblar — Mini App API.

O'quvchi:
    GET  /api/kitoblar/fanlar                 — fan kartalari (tarix, geografiya)
    GET  /api/kitoblar/fanlar/{kod}           — shu fan kitoblari, sinf bo'yicha guruhlangan
    GET  /api/kitoblar/davom                  — «Davom ettirish» ro'yxati
    GET  /api/kitoblar/{id}                   — kitob kartasi + progress
    GET  /api/kitoblar/{id}/muqova            — muqova rasmi (avtorizatsiya bilan)
    POST /api/kitoblar/{id}/sessiya           — qisqa muddatli o'qish chiptasi + watermark
    GET  /api/kitoblar/{id}/sahifa/{n}?w=     — BITTA sahifa WebP rasmi (initData + chipta + ruxsat)
    PUT  /api/kitoblar/{id}/progress          — oxirgi sahifa (cheklov bilan)

Admin (`require_admin`):
    GET   /api/kitoblar/admin/royxat          — hamma kitob (draft ham)
    POST  /api/kitoblar/admin/kitob           — yangi kitob (multipart: PDF, muqova)
    PATCH /api/kitoblar/admin/{id}            — nom, sinf, tavsif, tartib, holat
    POST  /api/kitoblar/admin/{id}/pdf        — PDF almashtirish (yangi versiya, eskisi qoladi)
    POST  /api/kitoblar/admin/{id}/muqova     — muqova almashtirish (versiya)
    GET   /api/kitoblar/admin/{id}/versiyalar — fayl versiyalari
    POST  /api/kitoblar/admin/{id}/versiya/{asset_id} — oldingi versiyani qaytarish

Original PDF brauzerga UMUMAN berilmaydi (04.10.2026: IDM kabi yuklovchilar PDF javobini
ushlab «Скачать» oynasini chiqarardi). Fayl `data/kitoblar_private/` da (static mount emas);
reader serverda chizilgan sahifa rasmlarini oladi — har so'rovda Telegram imzosi, chipta va
kitobga ruxsat tekshiriladi, rasmga watermark yoziladi (`bot/services/kitob/sahifa.py`).
Bu nusxalashni 100% to'smaydi (ekran surati, brauzer xotirasi) — maqsad oddiy yuklab olishni
olib tashlash, URL ni yashirish, ulashishni qiyinlashtirish va watermark bilan manbani topish.
"""
from __future__ import annotations

import logging
import time
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import Response
from pydantic import BaseModel
from sqlalchemy import select

from bot.config import settings
from bot.database import SessionLocal, Subject, User
from bot.models_kitob import Book, BookAsset, UserBookProgress
from bot.services.kitob import chipta, ombor, sahifa, xizmat
from bot.services.kitob.ruxsat import FANLAR, NAMUNA_SAHIFA, fixture_korinadi, kitob_ochiqmi
from webapp.deps import AuthUser, get_current_user, get_db_user, require_admin

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api/kitoblar", tags=["kitoblar"])

YOPIQ_SARLAVHA = {
    "Cache-Control": "private, no-store, max-age=0",
    "Pragma": "no-cache",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


def _admin_mi(auth: AuthUser, user: User) -> bool:
    return auth.tg_id in settings.admin_ids_list or user.role == "admin"


def _korinadigan(q):
    """Oddiy ro'yxatlarda: faqat nashr qilingan, test fixture — faqat staging bayrog'i bilan."""
    q = q.where(Book.status == "published")
    return q if fixture_korinadi() else q.where(Book.is_test_fixture.is_(False))


def _karta(b: Book, fan: Optional[Subject], p: Optional[UserBookProgress] = None) -> dict:
    kod = fan.code if fan else None
    return {
        "id": b.id, "nom": b.title, "tavsif": b.description, "sinf": b.grade,
        "sahifalar": b.page_count, "muqova": bool(b.cover_asset_id),
        "fan": {"kod": kod, "nom": FANLAR.get(kod, (0, "📚", fan.name_uz_lat if fan else ""))[2],
                "ikonka": FANLAR.get(kod, (0, "📚"))[1]},
        "holat": b.status, "test": bool(b.is_test_fixture),
        "premium": b.access_policy in ("premium", "paid"),
        "progress": None if p is None else {
            "sahifa": p.last_page, "jami": p.total_pages or b.page_count,
            "foiz": p.progress_percent, "tugatilgan": p.completed_at is not None},
    }


async def _progresslar(session, user_id: int, ids: list[int]) -> dict[int, UserBookProgress]:
    if not ids:
        return {}
    rows = (await session.execute(select(UserBookProgress).where(
        UserBookProgress.user_id == user_id, UserBookProgress.book_id.in_(ids)))).scalars().all()
    return {p.book_id: p for p in rows}


async def _kitob_ruxsat(session, auth: AuthUser, book_id: int) -> tuple[Book, User, bool, str]:
    """Kitob + foydalanuvchi; ruxsat bo'lmasa 404/403. Yo'q kitob va yashirin test fixture
    bir xil 404 beradi (bor-yo'qligi oshkor bo'lmasin)."""
    user = await get_db_user(auth, session)
    admin = _admin_mi(auth, user)
    book = await session.get(Book, book_id)
    ok, sabab = await kitob_ochiqmi(session, book, user, admin=admin)
    if not ok:
        if sabab in ("topilmadi", "nashr_qilinmagan"):
            raise HTTPException(404, "Kitob topilmadi")
        raise HTTPException(403, "Bu kitobga ruxsat yo'q")
    return book, user, admin, sabab


# ─────────────────────────────── o'quvchi ───────────────────────────────


@router.get("/fanlar")
async def fanlar(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        await get_db_user(auth, session)
        fan_qatorlar = {f.code: f for f in (await session.execute(
            select(Subject).where(Subject.code.in_(list(FANLAR))))).scalars()}
        natija = []
        for kod, (tartib, ikonka, nom) in sorted(FANLAR.items(), key=lambda x: x[1][0]):
            fan = fan_qatorlar.get(kod)
            soni = 0
            if fan is not None:
                soni = len((await session.execute(_korinadigan(
                    select(Book.id).where(Book.subject_id == fan.id)))).all())
            natija.append({"kod": kod, "nom": nom, "ikonka": ikonka, "kitoblar": soni})
        return {"fanlar": natija}


@router.get("/fanlar/{kod}")
async def fan_kitoblari(kod: str, auth: AuthUser = Depends(get_current_user)):
    if kod not in FANLAR:
        raise HTTPException(404, "Bu fan kitoblar bo'limida yo'q")
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        fan = (await session.execute(select(Subject).where(Subject.code == kod))).scalar_one_or_none()
        kitoblar = [] if fan is None else (await session.execute(_korinadigan(
            select(Book).where(Book.subject_id == fan.id)).order_by(
            Book.grade.is_(None), Book.grade, Book.sort_order, Book.id))).scalars().all()
        prog = await _progresslar(session, user.id, [b.id for b in kitoblar])
        sinflar: dict = {}
        for b in kitoblar:                         # faqat kitobi bor sinflar
            sinflar.setdefault(b.grade, []).append(_karta(b, fan, prog.get(b.id)))
        tartib, ikonka, nom = FANLAR[kod]
        return {"fan": {"kod": kod, "nom": nom, "ikonka": ikonka},
                "sinflar": [{"sinf": s, "kitoblar": k} for s, k in sinflar.items()]}


@router.get("/davom")
async def davom(auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        user = await get_db_user(auth, session)
        rows = (await session.execute(_korinadigan(
            select(UserBookProgress, Book, Subject)
            .join(Book, Book.id == UserBookProgress.book_id)
            .join(Subject, Subject.id == Book.subject_id)
            # Faqat ochib qo'yilgan (1-betda qolgan) kitob «davom» emas — ro'yxatni to'ldirmasin
            .where(UserBookProgress.user_id == user.id, UserBookProgress.completed_at.is_(None),
                   UserBookProgress.last_page > 1,
                   Subject.code.in_(list(FANLAR))))
            .order_by(UserBookProgress.last_opened_at.desc()).limit(5))).all()
        return {"kitoblar": [_karta(b, f, p) for p, b, f in rows]}


@router.get("/{book_id}")
async def kitob(book_id: int, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        book, user, _, sabab = await _kitob_ruxsat(session, auth, book_id)
        fan = await session.get(Subject, book.subject_id)
        prog = await _progresslar(session, user.id, [book.id])
        return _karta(book, fan, prog.get(book.id))


@router.get("/{book_id}/muqova")
async def muqova(book_id: int, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        book, _, _, _ = await _kitob_ruxsat(session, auth, book_id)
        a = await session.get(BookAsset, book.cover_asset_id) if book.cover_asset_id else None
    if a is None:
        raise HTTPException(404, "Muqova yo'q")
    yol = ombor.toliq_yol(a.storage_path)
    if not yol.is_file():
        raise HTTPException(404, "Muqova yo'q")
    return Response(yol.read_bytes(), media_type=a.mime,
                    headers={"Cache-Control": "private, max-age=3600",
                             "X-Content-Type-Options": "nosniff"})


@router.post("/{book_id}/sessiya")
async def sessiya(book_id: int, request: Request, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        book, user, _, sabab = await _kitob_ruxsat(session, auth, book_id)
        pdf_asset = await session.get(BookAsset, book.pdf_asset_id) if book.pdf_asset_id else None
        if pdf_asset is None:
            raise HTTPException(404, "Kitob fayli hali yuklanmagan")
        token, tugash = chipta.yasa(auth.tg_id, book.id, pdf_asset.id)
        await xizmat.kirish_qayd(session, user.id, book, pdf_asset.id,
                                 request.client.host if request.client else None,
                                 request.headers.get("user-agent"))
        prog = await _progresslar(session, user.id, [book.id])
        p = prog.get(book.id)
        boshlash = p.last_page if p and p.completed_at is None else 1
    olcham = await run_in_threadpool(sahifa.olchamlar, pdf_asset.storage_path, pdf_asset.sha256)
    return {
        "chipta": token, "tugash": tugash, "muddat": chipta.AMAL_MUDDATI,
        "nom": book.title, "sinf": book.grade, "sahifalar": len(olcham),
        # Har sahifa nisbati (balandlik/kenglik) — reader joyni oldindan to'g'ri ajratadi.
        # PDF fayl manzili YO'Q: reader faqat sahifa rasmlarini so'raydi.
        "nisbatlar": [round(h / w, 4) if w else 1.414 for w, h in olcham],
        "kengliklar": list(sahifa.KENGLIKLAR),
        "boshlash": (min(max(boshlash, 1), NAMUNA_SAHIFA) if sabab == "namuna"
                     else min(max(boshlash, 1), max(len(olcham), 1))),
        "namuna": sabab == "namuna",
        "namuna_sahifa": NAMUNA_SAHIFA,
        # Watermark: bot nomi (sozlamadan) va ICHKI foydalanuvchi raqami — ism/telefon/username
        # ko'rsatilmaydi (keragidan ortiq shaxsiy ma'lumot yo'q, username o'ylab topilmaydi).
        "watermark": {"bot": f"@{settings.BRAND_BOT_USERNAME}", "user_id": user.id},
    }


# Suiiste'mol cheklovi: bitta foydalanuvchi daqiqasiga shuncha sahifa rasmi oladi.
# Odam o'qishda daqiqasiga bir necha bet varaqlaydi; zoom va oldindan yuklash bilan ham
# 240 dan oshmaydi. Butun kitobni skript bilan tortib olishni sekinlashtiradi.
SAHIFA_LIMIT = 240
_SAHIFA_SORO: dict[int, list[float]] = {}


def _limit_otdimi(tg_id: int) -> bool:
    hozir = time.monotonic()
    q = [t for t in _SAHIFA_SORO.get(tg_id, []) if hozir - t < 60]
    if len(q) >= SAHIFA_LIMIT:
        _SAHIFA_SORO[tg_id] = q
        return True
    q.append(hozir)
    _SAHIFA_SORO[tg_id] = q
    return False


@router.get("/{book_id}/sahifa/{n}")
async def sahifa_rasmi(book_id: int, n: int, w: int = 960, auth: AuthUser = Depends(get_current_user),
                       x_kitob_chipta: Optional[str] = Header(None, alias="X-Kitob-Chipta")):
    """Bitta sahifa — WebP rasm (watermark bilan). Original PDF baytlari hech qachon berilmaydi."""
    asset_id, sabab = chipta.tekshir(x_kitob_chipta, auth.tg_id, book_id)
    if asset_id is None:
        raise HTTPException(403, f"O'qish chiptasi yaroqsiz ({sabab})")
    async with SessionLocal() as session:
        _, user, _, sabab = await _kitob_ruxsat(session, auth, book_id)  # ruxsat chiptadan keyin olinsa ham
        if sabab == "namuna" and n > NAMUNA_SAHIFA:
            raise HTTPException(403, "namuna")
        a = await session.get(BookAsset, asset_id)
    if a is None or a.book_id != book_id or a.kind != "pdf":
        raise HTTPException(404, "Sahifa topilmadi")
    if not 1 <= n <= (a.page_count or 0):
        raise HTTPException(404, "Sahifa topilmadi")
    if not ombor.toliq_yol(a.storage_path).is_file():
        log.error("Kitob fayli omborda yo'q: book=%s asset=%s", book_id, asset_id)
        raise HTTPException(404, "Sahifa topilmadi")
    if _limit_otdimi(auth.tg_id):
        log.warning("Kitob sahifa limiti: tg=%s book=%s", auth.tg_id, book_id)
        raise HTTPException(429, "Juda tez varaqlanyapti — biroz kuting")
    wm = f"@{settings.BRAND_BOT_USERNAME}  ·  User ID: {user.id}"
    rasm = await run_in_threadpool(sahifa.sahifa_rasmi, a.id, a.storage_path, n, max(1, w), wm)
    return Response(rasm, media_type="image/webp", headers=YOPIQ_SARLAVHA)


class ProgressSorov(BaseModel):
    sahifa: int
    yakuniy: bool = False


@router.put("/{book_id}/progress")
async def progress(book_id: int, body: ProgressSorov, auth: AuthUser = Depends(get_current_user)):
    async with SessionLocal() as session:
        book, user, _, sabab = await _kitob_ruxsat(session, auth, book_id)
        try:
            return await xizmat.progress_yoz(session, user.id, book, body.sahifa, body.yakuniy)
        except xizmat.KitobXatosi as e:
            raise HTTPException(400, str(e))


# ──────────────────────────────── admin ────────────────────────────────


def _admin_karta(b: Book, fan: Optional[Subject]) -> dict:
    k = _karta(b, fan)
    k.update({"tartib": b.sort_order, "siyosat": b.access_policy, "manba": b.source_ref,
              "pdf_asset_id": b.pdf_asset_id, "muqova_asset_id": b.cover_asset_id})
    return k


async def _admin_kitob(session, book_id: int) -> Book:
    b = await session.get(Book, book_id)
    if b is None:
        raise HTTPException(404, "Kitob topilmadi")
    return b


@router.get("/admin/royxat")
async def admin_royxat(auth: AuthUser = Depends(require_admin)):
    async with SessionLocal() as session:
        rows = (await session.execute(
            select(Book, Subject).join(Subject, Subject.id == Book.subject_id)
            .order_by(Subject.code, Book.grade, Book.sort_order, Book.id))).all()
        return {"kitoblar": [_admin_karta(b, f) for b, f in rows],
                "fanlar": [{"kod": k, "nom": v[2]} for k, v in FANLAR.items()]}


@router.post("/admin/kitob")
async def admin_qosh(fan: str = Form(...), nom: str = Form(...), sinf: Optional[int] = Form(None),
                     tavsif: Optional[str] = Form(None), tartib: int = Form(0),
                     holat: str = Form("draft"), pdf: UploadFile = File(...),
                     muqova: Optional[UploadFile] = File(None),
                     auth: AuthUser = Depends(require_admin)):
    async with SessionLocal() as session:
        try:
            b = await xizmat.kitob_qosh(
                session, fan_kod=fan, sinf=sinf, nom=nom, tavsif=tavsif, tartib=tartib, holat=holat,
                pdf=pdf.file, muqova=muqova.file if muqova and muqova.filename else None,
                muqova_mime=muqova.content_type if muqova else "", kim=auth.tg_id,
                manba="admin_upload")
        except xizmat.KitobXatosi as e:
            raise HTTPException(400, str(e))
        log.info("Kitob qo'shildi: id=%s admin=%s", b.id, auth.tg_id)
        return _admin_karta(b, await session.get(Subject, b.subject_id))


class TahrirSorov(BaseModel):
    nom: Optional[str] = None
    sinf: Optional[int] = None
    tavsif: Optional[str] = None
    tartib: Optional[int] = None
    holat: Optional[str] = None


@router.patch("/admin/{book_id}")
async def admin_tahrir(book_id: int, body: TahrirSorov, auth: AuthUser = Depends(require_admin)):
    async with SessionLocal() as session:
        b = await _admin_kitob(session, book_id)
        try:
            await xizmat.kitob_tahrir(session, b, **body.model_dump())
        except xizmat.KitobXatosi as e:
            raise HTTPException(400, str(e))
        return _admin_karta(b, await session.get(Subject, b.subject_id))


@router.post("/admin/{book_id}/pdf")
async def admin_pdf(book_id: int, pdf: UploadFile = File(...), auth: AuthUser = Depends(require_admin)):
    async with SessionLocal() as session:
        b = await _admin_kitob(session, book_id)
        try:
            a = await xizmat.pdf_almashtir(session, b, pdf.file, kim=auth.tg_id)
        except xizmat.KitobXatosi as e:
            raise HTTPException(400, str(e))
        return {"asset_id": a.id, "versiya": a.version, "sahifalar": a.page_count}


@router.post("/admin/{book_id}/muqova")
async def admin_muqova(book_id: int, muqova: UploadFile = File(...),
                       auth: AuthUser = Depends(require_admin)):
    async with SessionLocal() as session:
        b = await _admin_kitob(session, book_id)
        try:
            a = await xizmat.muqova_almashtir(session, b, muqova.file, muqova.content_type,
                                              kim=auth.tg_id)
        except xizmat.KitobXatosi as e:
            raise HTTPException(400, str(e))
        return {"asset_id": a.id, "versiya": a.version}


@router.get("/admin/{book_id}/versiyalar")
async def admin_versiyalar(book_id: int, auth: AuthUser = Depends(require_admin)):
    async with SessionLocal() as session:
        await _admin_kitob(session, book_id)
        rows = (await session.execute(select(BookAsset).where(BookAsset.book_id == book_id)
                                      .order_by(BookAsset.kind, BookAsset.version))).scalars().all()
        return {"versiyalar": [{"asset_id": a.id, "tur": a.kind, "versiya": a.version,
                                "joriy": bool(a.is_current), "hajm": a.size_bytes,
                                "sahifalar": a.page_count, "sha256": a.sha256,
                                "sana": a.created_at.isoformat() if a.created_at else None}
                               for a in rows]}


@router.post("/admin/{book_id}/versiya/{asset_id}")
async def admin_versiyaga_qayt(book_id: int, asset_id: int, auth: AuthUser = Depends(require_admin)):
    async with SessionLocal() as session:
        b = await _admin_kitob(session, book_id)
        try:
            a = await xizmat.versiyaga_qayt(session, b, asset_id)
        except xizmat.KitobXatosi as e:
            raise HTTPException(400, str(e))
        return {"asset_id": a.id, "versiya": a.version, "tur": a.kind}
