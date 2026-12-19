"""Savol illyustratsiyasi — savol matni va variantlardan ALOHIDA rasm.

IKKI XIL RASM BOR, ARALASHTIRILMAYDI:
  * `tests.image_path` — tayyor savol KARTASI (fizika INOVA: savol va
    variantlar rasmning ichida). Bor bo'lsa bot matnni chiqarmaydi.
  * `question_assets` — illyustratsiya (tarix xaritasi, fotosi, sxemasi).
    Savol matni va A/B/C/D baribir alohida chiqadi, rasm ularning USTIDA.

`question_assets` jadvali va `tests.has_visual` / `tests.primary_asset_id`
ustunlari hozircha FAQAT staging bazada bor
(`migrations/staging_question_assets.py`). Production'da jadval yo'q —
funksiyalar `None` qaytaradi va bot eskicha ishlaydi. Shu sababli ORM
modeliga ustun qo'shilmagan: xom SQL, avval sxema tekshiriladi.

Uchala tekshiruv (kesish, o'qilishi, manbaga sodiqlik) belgilanmagan asset
hech qachon o'quvchiga chiqmaydi.

USTUVORLIK (ega, 14.09.2026):
    image_path bor              → eski tayyor karta
    tasdiqlangan question_asset → rasm + savol matni va variantlar
    aks holda                   → faqat matn
QAT'IY DARVOZA. Savolga asset biriktirilgan (`primary_asset_id`), lekin u
tasdiqlanmagan / fayli yo'q bo'lsa — savol o'quvchiga UMUMAN chiqmaydi
(`korinmaydi`): rasmsiz «Rasmdagi madrasa…» savoli javobsiz qoladi.
"""
from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Optional

from sqlalchemy import text

ILDIZ = Path(__file__).resolve().parents[3]

_SXEMA_KESH: dict[str, bool] = {}


async def _sxema_bor(session) -> bool:
    kalit = str(session.bind.url)
    if kalit not in _SXEMA_KESH:
        jadval = (await session.execute(text(
            "select 1 from sqlite_master where type='table' and name='question_assets'"))).first()
        ustun = False
        if jadval:
            ustun = any(r[1] == "primary_asset_id" for r in (await session.execute(
                text("pragma table_info(tests)"))).all())
        _SXEMA_KESH[kalit] = bool(jadval and ustun)
    return _SXEMA_KESH[kalit]


def fayl_yoli(asset_path: str) -> Optional[Path]:
    """Loyiha ildizidan tashqariga chiqadigan yo'l qabul qilinmaydi."""
    yol = (ILDIZ / asset_path).resolve()
    if not str(yol).startswith(str(ILDIZ) + os.sep) or not yol.is_file():
        return None
    return yol


async def illyustratsiya(session, test) -> Optional[dict]:
    """Tasdiqlangan illyustratsiya: {id, asset_type, path} yoki None.

    `image_path` bo'lsa — None: tayyor karta semantikasi ustun, ikkinchi
    rasm qo'shilmaydi.
    """
    if test is None or getattr(test, "image_path", None):
        return None
    try:
        if not await _sxema_bor(session):
            return None
    except Exception:
        return None                      # sqlite bo'lmagan baza — eski oqim
    qator = (await session.execute(text(
        """select a.id, a.asset_type, a.asset_path
             from tests t join question_assets a on a.id = t.primary_asset_id
            where t.id = :id and t.has_visual = 1 and a.question_id = t.id
              and a.crop_verified = 1 and a.readability_verified = 1
              and a.source_fidelity_verified = 1"""), {"id": test.id})).first()
    if not qator:
        return None
    yol = fayl_yoli(qator[2])
    if yol is None:
        return None
    return {"id": qator[0], "asset_type": qator[1], "path": yol}


async def korinmaydi(session, test) -> bool:
    """Rasm talab qiladigan savol, lekin tasdiqlangan asset yoki fayl yo'q → True."""
    if test is None or getattr(test, "image_path", None):
        return False
    try:
        if not await _sxema_bor(session):
            return False
    except Exception:
        return False
    q = (await session.execute(text(
        """select t.primary_asset_id, t.has_visual, a.asset_path, a.question_id,
                  a.crop_verified * a.readability_verified * a.source_fidelity_verified
             from tests t left join question_assets a on a.id = t.primary_asset_id
            where t.id = :id"""), {"id": test.id})).first()
    if not q or q[0] is None:
        return False
    if not q[1] or q[2] is None or q[3] != test.id or not q[4]:
        return True
    return fayl_yoli(q[2]) is None


async def illyustratsiya_url(session, test) -> Optional[str]:
    """Mini App uchun manzil (`/api/savol-illyustratsiya/{id}`) yoki None."""
    return f"/api/savol-illyustratsiya/{test.id}" if await illyustratsiya(session, test) else None


async def yubor(bot, chat_id: int, session, test) -> Optional[int]:
    """Illyustratsiyani ALOHIDA xabar qilib yuboradi, message_id qaytaradi.

    Caption yo'q: savol matni va variantlar keyingi kartada. Rasm bo'lmasa
    yoki yuborilmasa None — savol baribir matn bilan chiqadi.
    """
    ill = await illyustratsiya(session, test)
    if not ill:
        return None
    from aiogram.types import BufferedInputFile

    try:
        xabar = await bot.send_photo(
            chat_id, BufferedInputFile(telegram_jpeg(ill["path"]), filename="rasm.jpg"))
    except Exception:
        return None
    return xabar.message_id


def telegram_jpeg(yol: Path) -> bytes:
    """WEBP ni Telegram `sendPhoto` uchun JPEG ga o'giradi (piksellar o'zgarmaydi)."""
    from PIL import Image

    with Image.open(yol) as im:
        b = io.BytesIO()
        im.convert("RGB").save(b, "JPEG", quality=90, optimize=True)
        return b.getvalue()
