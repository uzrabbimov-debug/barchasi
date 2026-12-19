# -*- coding: utf-8 -*-
"""Kitoblar: admin amallari (qo'shish, PDF/muqova almashtirish, holat) va o'qish progressi.

Fayl almashtirish XAVFSIZ: yangi fayl yangi versiya bo'lib yoziladi, eski `book_assets`
qatori va fayli QOLADI (`is_current=0`). Kerak bo'lsa `versiyaga_qayt` bilan qaytariladi.
"""
from __future__ import annotations

import shutil
import time
from datetime import datetime
from typing import BinaryIO, Optional

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import Subject
from bot.models_kitob import HOLATLAR, SIYOSATLAR, Book, BookAsset, BookAccessLog, UserBookProgress
from bot.services.kitob import ombor
from bot.services.kitob.ruxsat import FANLAR

NOM_MAKS = 255


class KitobXatosi(ValueError):
    pass


async def fan_top(session: AsyncSession, kod: str) -> Subject:
    if kod not in FANLAR:
        raise KitobXatosi(f"bu fan kitoblar bo'limida yo'q: {kod}")
    fan = (await session.execute(select(Subject).where(Subject.code == kod))).scalar_one_or_none()
    if fan is None:
        raise KitobXatosi(f"bazada fan yo'q: {kod}")
    return fan


def _tekshir_maydon(nom: Optional[str], sinf: Optional[int], holat: Optional[str],
                    siyosat: Optional[str] = None) -> None:
    if nom is not None and not nom.strip():
        raise KitobXatosi("kitob nomi bo'sh")
    if nom is not None and len(nom.strip()) > NOM_MAKS:
        raise KitobXatosi("kitob nomi juda uzun")
    if sinf is not None and not 1 <= sinf <= 11:
        raise KitobXatosi("sinf 1–11 oralig'ida bo'lishi kerak")
    if holat is not None and holat not in HOLATLAR:
        raise KitobXatosi(f"holat: {', '.join(HOLATLAR)}")
    if siyosat is not None and siyosat not in SIYOSATLAR:
        raise KitobXatosi(f"siyosat: {', '.join(SIYOSATLAR)}")


async def _keyingi_versiya(session: AsyncSession, book_id: int, kind: str) -> int:
    v = (await session.execute(select(func.max(BookAsset.version)).where(
        BookAsset.book_id == book_id, BookAsset.kind == kind))).scalar_one_or_none()
    return (v or 0) + 1


async def _asset_qosh(session: AsyncSession, book: Book, kind: str, malumot: dict,
                      versiya: int, kim: Optional[int]) -> BookAsset:
    await session.execute(update(BookAsset).where(
        BookAsset.book_id == book.id, BookAsset.kind == kind).values(is_current=False))
    a = BookAsset(book_id=book.id, kind=kind, version=versiya, is_current=True, created_by=kim,
                  **{k: malumot[k] for k in ("storage_path", "sha256", "size_bytes", "mime")},
                  page_count=malumot.get("page_count"))
    session.add(a)
    await session.flush()
    if kind == "pdf":
        book.pdf_asset_id, book.page_count = a.id, a.page_count or 0
    else:
        book.cover_asset_id = a.id
    book.updated_at = datetime.utcnow()
    return a


async def kitob_qosh(session: AsyncSession, *, fan_kod: str, sinf: Optional[int], nom: str,
                     pdf: BinaryIO, muqova: Optional[BinaryIO] = None, muqova_mime: str = "",
                     tavsif: Optional[str] = None, tartib: int = 0, holat: str = "draft",
                     kim: Optional[int] = None, manba: Optional[str] = None,
                     test_fixture: bool = False) -> Book:
    """Yangi kitob. Muqova berilmasa PDF ning 1-sahifasidan olinadi."""
    _tekshir_maydon(nom, sinf, holat)
    fan = await fan_top(session, fan_kod)
    book = Book(subject_id=fan.id, grade=sinf, title=nom.strip(), description=tavsif,
                sort_order=tartib, status="draft", access_policy="free", source_ref=manba,
                is_test_fixture=test_fixture)
    session.add(book)
    await session.flush()
    try:
        await _asset_qosh(session, book, "pdf", ombor.pdf_saqla(pdf, book.id, 1), 1, kim)
        if muqova is not None:
            m = ombor.muqova_saqla(muqova, book.id, 1, muqova_mime)
        else:
            m = ombor.muqova_pdfdan(book.id, f"{book.id}/pdf_v1.pdf", 1)
        await _asset_qosh(session, book, "cover", m, 1, kim)
    except ombor.OmborXatosi as e:
        bid = book.id
        await session.rollback()
        # Qator qaytarildi — id qayta ishlatilishi mumkin, yarim yozilgan papka qolmasin
        shutil.rmtree(ombor.toliq_yol(str(bid)), ignore_errors=True)
        raise KitobXatosi(str(e)) from e
    book.status = holat
    await session.commit()
    return book


async def pdf_almashtir(session: AsyncSession, book: Book, pdf: BinaryIO,
                        kim: Optional[int] = None) -> BookAsset:
    v = await _keyingi_versiya(session, book.id, "pdf")
    try:
        m = ombor.pdf_saqla(pdf, book.id, v)
    except ombor.OmborXatosi as e:
        raise KitobXatosi(str(e)) from e
    a = await _asset_qosh(session, book, "pdf", m, v, kim)
    await session.commit()
    return a


async def muqova_almashtir(session: AsyncSession, book: Book, muqova: BinaryIO, mime: str,
                           kim: Optional[int] = None) -> BookAsset:
    v = await _keyingi_versiya(session, book.id, "cover")
    try:
        m = ombor.muqova_saqla(muqova, book.id, v, mime)
    except ombor.OmborXatosi as e:
        raise KitobXatosi(str(e)) from e
    a = await _asset_qosh(session, book, "cover", m, v, kim)
    await session.commit()
    return a


async def versiyaga_qayt(session: AsyncSession, book: Book, asset_id: int) -> BookAsset:
    """Admin xato fayl yuklasa — oldingi versiyani yana joriy qiladi (fayl o'chirilmagan)."""
    a = await session.get(BookAsset, asset_id)
    if a is None or a.book_id != book.id:
        raise KitobXatosi("versiya topilmadi")
    if not ombor.toliq_yol(a.storage_path).is_file():
        raise KitobXatosi("versiya fayli omborda yo'q")
    await session.execute(update(BookAsset).where(
        BookAsset.book_id == book.id, BookAsset.kind == a.kind).values(is_current=False))
    a.is_current = True
    if a.kind == "pdf":
        book.pdf_asset_id, book.page_count = a.id, a.page_count or 0
    else:
        book.cover_asset_id = a.id
    book.updated_at = datetime.utcnow()
    await session.commit()
    return a


async def kitob_tahrir(session: AsyncSession, book: Book, *, nom: Optional[str] = None,
                       sinf: Optional[int] = None, tavsif: Optional[str] = None,
                       tartib: Optional[int] = None, holat: Optional[str] = None) -> Book:
    _tekshir_maydon(nom, sinf, holat)
    if holat == "published" and not book.pdf_asset_id:
        raise KitobXatosi("PDF siz kitobni nashr qilib bo'lmaydi")
    if nom is not None:
        book.title = nom.strip()
    if sinf is not None:
        book.grade = sinf
    if tavsif is not None:
        book.description = tavsif.strip() or None
    if tartib is not None:
        book.sort_order = tartib
    if holat is not None:
        book.status = holat
    book.updated_at = datetime.utcnow()
    await session.commit()
    return book


# ─────────────────────────── o'qish progressi ───────────────────────────

# Server tomoni cheklovi: bitta (user, kitob) uchun 1 soniyada ko'pi bilan bitta yozuv.
# Reader o'zi 1,5 s debounce qiladi — bu himoya buzuq yoki yovuz mijoz uchun.
_OXIRGI_YOZUV: dict[tuple[int, int], float] = {}
CHEKLOV_SONIYA = 1.0


async def progress_yoz(session: AsyncSession, user_id: int, book: Book, sahifa: int,
                       yakuniy: bool = False, hozir: Optional[float] = None) -> dict:
    jami = book.page_count or 0
    if jami < 1:
        raise KitobXatosi("kitobda sahifa yo'q")
    sahifa = max(1, min(int(sahifa), jami))
    t = hozir if hozir is not None else time.monotonic()
    kalit = (user_id, book.id)
    if not yakuniy and t - _OXIRGI_YOZUV.get(kalit, -1e9) < CHEKLOV_SONIYA:
        return {"saqlandi": False, "sabab": "cheklov"}
    p = (await session.execute(select(UserBookProgress).where(
        UserBookProgress.user_id == user_id, UserBookProgress.book_id == book.id))).scalar_one_or_none()
    hozir_dt = datetime.utcnow()
    if p is None:
        p = UserBookProgress(user_id=user_id, book_id=book.id)
        session.add(p)
    p.last_page, p.total_pages = sahifa, jami
    p.progress_percent = round(sahifa * 100.0 / jami, 1)
    p.last_opened_at = p.updated_at = hozir_dt
    if sahifa >= jami and p.completed_at is None:
        p.completed_at = hozir_dt
    await session.commit()
    _OXIRGI_YOZUV[kalit] = t
    return {"saqlandi": True, "last_page": p.last_page, "total_pages": jami,
            "progress_percent": p.progress_percent,
            "completed": p.completed_at is not None}


async def kirish_qayd(session: AsyncSession, user_id: int, book: Book, asset_id: Optional[int],
                      ip: Optional[str], ua: Optional[str]) -> None:
    session.add(BookAccessLog(user_id=user_id, book_id=book.id, asset_id=asset_id,
                              ip=(ip or "")[:64] or None, user_agent=(ua or "")[:255] or None))
    p = (await session.execute(select(UserBookProgress).where(
        UserBookProgress.user_id == user_id, UserBookProgress.book_id == book.id))).scalar_one_or_none()
    if p is not None:
        p.last_opened_at = datetime.utcnow()
    await session.commit()
