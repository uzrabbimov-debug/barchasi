"""Reklama bosishini bot foydalanuvchisiga bog'lash.

Yo'l: Instagram reklama → uzzehn.uz/p/<fan> → «Telegram'da testni
boshlash» → `t.me/uzzehn_bot?start=src_ig_<fan>_<kod>`.

Sahifa bosishni `ad_clicks` jadvaliga yozadi va `kod` qaytaradi
(webapp/clicks.py). Bot /start da shu kodni o'qiydi:
  1. bosish yozuviga odamning Telegram ID'sini qo'shadi (faqat bo'sh
     bo'lsa — birinchi kelgan o'zgarmaydi);
  2. Meta'ga `CompleteRegistration` signalini fonda yuboradi;
  3. daraja testi tugaganda `TestFinished` (bir marta).

Hammasi `*_xavfsiz` o'ramlari orqali chaqiriladi: bu yerdagi har qanday
xato /start yoki test oqimini BUZMAYDI.
"""
from __future__ import annotations

import asyncio
import logging
import re
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import select

from bot.models_reklama import AdClick
from bot.services.sotuv import meta_capi

log = logging.getLogger(__name__)

# Manager ham shu ko'rinishni ishlatadi: src_ig_<fan>_<raqam>, src_tga_<fan>_<raqam>.
REKLAMA_RE = re.compile(r"src_(ig|tga)_([a-z]+)_(\d{1,12})")
# Sahifasi bor fanlar (uzzehn.uz/p/<fan>).
SAHIFA_FANLAR = {"tarix", "fizika", "geografiya"}
FAN_ID = {"fizika": 4, "tarix": 5, "geografiya": 9}
# Reklama bosishi necha kun ichida «shu odamniki» hisoblanadi.
BOGLASH_MUDDATI = timedelta(days=7)
# Test signali uchun: bosish shu muddatdan eski bo'lmasin (Meta 7 kun).
TEST_MUDDATI = timedelta(days=6)


def tahlil(arg: str) -> Optional[tuple]:
    """'src_ig_tarix_123' → ('ig', 'tarix', 123). Boshqasi → None."""
    m = REKLAMA_RE.fullmatch((arg or "").strip())
    if not m:
        return None
    return m.group(1), m.group(2), int(m.group(3))


async def bogla(session, user, arg: str, *, yangi: bool,
                hozir: Optional[datetime] = None) -> Optional[dict]:
    """Bosishni odamga bog'laydi va Meta'ga start signalini yuboradi.

    Qaytaradi: {'kod', 'fan', 'birinchi', 'signal'} yoki None
    (havola reklamaniki emas, bosish topilmadi, eskirgan yoki boshqa
    odamga bog'langan).
    """
    t = tahlil(arg)
    if not t:
        return None
    manba, fan, kod = t
    if manba != "ig" or kod <= 0 or fan not in SAHIFA_FANLAR:
        return None
    tg_id = getattr(user, "tg_user_id", None)
    if not tg_id:
        return None
    hozir = hozir or datetime.utcnow()

    b = (await session.execute(select(AdClick).where(AdClick.kod == kod))).scalar_one_or_none()
    if b is None or b.fan != fan:
        return None
    if b.created_at and hozir - b.created_at > BOGLASH_MUDDATI:
        return None
    if b.tg_user_id and b.tg_user_id != tg_id:
        return None   # boshqa odam allaqachon shu havola bilan kirgan

    birinchi = b.tg_user_id is None
    if birinchi:
        b.tg_user_id = tg_id
        b.linked_at = hozir
        b.yangi = bool(yangi)

    signal = False
    if b.capi_start_at is None and meta_capi.sozlama():
        ev = meta_capi.start_hodisasi(b, tg_id, yangi=bool(b.yangi))
        b.capi_start_at = hozir
        signal = True
    else:
        ev = None
    await session.commit()
    if ev is not None:
        meta_capi.fonda([ev])
    return {"kod": kod, "fan": fan, "birinchi": birinchi, "signal": signal}


async def bogla_xavfsiz(session, user, arg: str, *, yangi: bool) -> Optional[dict]:
    try:
        return await bogla(session, user, arg, yangi=yangi)
    except Exception as e:  # noqa: BLE001
        log.warning("Reklama bosishini bog'lab bo'lmadi: %s", type(e).__name__)
        try:
            await session.rollback()
        except Exception:  # noqa: BLE001
            pass
        return None


async def oxirgi_bosish(session, tg_id: int, *, muddat: timedelta,
                        hozir: Optional[datetime] = None) -> Optional[AdClick]:
    hozir = hozir or datetime.utcnow()
    return (await session.execute(
        select(AdClick)
        .where(AdClick.tg_user_id == tg_id, AdClick.linked_at.is_not(None),
               AdClick.created_at >= hozir - muddat)
        .order_by(AdClick.linked_at.desc())
        .limit(1)
    )).scalar_one_or_none()


async def test_tugadi(session, user, *, foiz: Optional[int] = None,
                      hozir: Optional[datetime] = None) -> bool:
    """Daraja testi tugadi → `TestFinished` (har bosish uchun bir marta).

    Ulangan joy: bot/handlers/oquv/placement.py → `_finish()`, natija
    `commit` qilingandan keyin.
    """
    if not meta_capi.sozlama():
        return False
    tg_id = getattr(user, "tg_user_id", None)
    if not tg_id:
        return False
    hozir = hozir or datetime.utcnow()
    b = await oxirgi_bosish(session, tg_id, muddat=TEST_MUDDATI, hozir=hozir)
    if b is None or b.capi_test_at is not None:
        return False
    ev = meta_capi.test_hodisasi(b, tg_id, foiz=foiz)
    b.capi_test_at = hozir
    await session.commit()
    meta_capi.fonda([ev])
    return True


async def test_tugadi_xavfsiz(session, user, *, foiz: Optional[int] = None) -> bool:
    try:
        return await test_tugadi(session, user, foiz=foiz)
    except Exception as e:  # noqa: BLE001
        log.warning("TestFinished signali yuborilmadi: %s", type(e).__name__)
        try:
            await session.rollback()
        except Exception:  # noqa: BLE001
            pass
        return False


# Xarid signali: bosish 28 kun ichida bo'lgan va shu odamga bog'langan bo'lsa.
XARID_MUDDATI = timedelta(days=28)
_SESSIYA = None   # testlar uchun sessiya fabrikasi (odatda bot.database.SessionLocal)


async def xarid_tasdiqlandi(session, *, tg_id: int, summa: int, sotuv_id: int,
                            hozir: Optional[datetime] = None) -> Optional[dict]:
    """To'lov tasdiqlandi → `Purchase`.

    Faqat shu Telegram ID ga oxirgi 28 kunda yaratilgan reklama bosishi
    bog'langan bo'lsa yuboriladi; reklamasiz xaridorlar uchun hech narsa
    ketmaydi. Meta'ga sha256(Telegram ID) va bosishdagi fbc/fbp/IP/brauzer
    boradi — ism, telefon, karta va chek ma'lumoti yuborilmaydi.
    Qaytaradi: yuborilgan hodisa yoki None.
    """
    if not meta_capi.sozlama() or not tg_id:
        return None
    b = await oxirgi_bosish(session, int(tg_id), muddat=XARID_MUDDATI, hozir=hozir)
    if b is None:
        return None
    vq = meta_capi.xarid_valyutasi(summa)
    if vq is None:
        return None
    ev = meta_capi.xarid_hodisasi(b, int(tg_id), value=vq[0], valyuta=vq[1],
                                  sotuv_id=int(sotuv_id))
    await meta_capi.yubor([ev])
    return ev


async def _xarid_ish(sotuv_id: int, user_id: int, summa: int) -> Optional[dict]:
    """Fondagi ish — o'z sessiyasi bilan (sotuv sessiyasiga tegmaydi)."""
    try:
        from bot.database import User
        if _SESSIYA is not None:
            fabrika = _SESSIYA
        else:
            from bot.database import SessionLocal as fabrika
        async with fabrika() as s:
            tg_id = (await s.execute(
                select(User.tg_user_id).where(User.id == int(user_id)))).scalar_one_or_none()
            if not tg_id:
                return None
            return await xarid_tasdiqlandi(s, tg_id=tg_id, summa=summa, sotuv_id=sotuv_id)
    except Exception as e:  # noqa: BLE001 — signal yo'qolsa ham sotuv o'z joyida
        log.warning("Purchase signali yuborilmadi: %s", type(e).__name__)
        return None


def xarid_fonda(sale) -> Optional[asyncio.Task]:
    """Sotuv `commit` bo'lgandan keyin chaqiriladi (sotuv_panel.py, tez_sotuv.py).

    Kutmaydi va hech qachon xato chiqarmaydi: Meta ishlamasa ham sotuv
    oqimi o'zgarmaydi. Sotuvdan faqat id, user_id va summa olinadi.
    """
    try:
        if not meta_capi.sozlama():
            return None
        user_id = getattr(sale, "user_id", None)
        summa = int(getattr(sale, "amount_paid", 0) or 0)
        sotuv_id = int(getattr(sale, "id", 0) or 0)
        if not user_id or summa <= 0 or sotuv_id <= 0:
            return None
        t = asyncio.get_running_loop().create_task(_xarid_ish(sotuv_id, int(user_id), summa))
        meta_capi._FONDA.add(t)
        t.add_done_callback(meta_capi._FONDA.discard)
        return t
    except Exception as e:  # noqa: BLE001
        log.warning("Purchase signali rejalashtirilmadi: %s", type(e).__name__)
        return None
