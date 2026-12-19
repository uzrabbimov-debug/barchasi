"""Reklama sahifasidagi bosishni yozish: uzzehn.uz/p/<fan> → POST /api/click.

Javob: {"id": <kod>} — sahifa odamni
`t.me/uzzehn_bot?start=src_ig_<fan>_<kod>` ga o'tkazadi, bot esa shu
kod bo'yicha bosishni odamga bog'laydi (bot/services/sotuv/reklama_bosish.py).

Ism va telefon QABUL QILINMAYDI: yuborilsa ham e'tiborsiz qoladi.

CORS. Sahifa boshqa domenda (uzzehn.uz, 2-server), API esa
uzzehn-bot.uz da. Umumiy `CORSMiddleware` faqat Mini App domeniga
ruxsat beradi va uni o'zgartirmaymiz. Shuning uchun sahifa «oddiy»
so'rov yuboradi (`Content-Type: text/plain`, maxsus sarlavhasiz) —
brauzer oldindan OPTIONS so'ramaydi — va ruxsat sarlavhasini shu
marshrutning o'zi faqat https://uzzehn.uz uchun qo'yadi.

Ulash (webapp/server.py):
    from webapp.clicks import router as _clicks_router
    app.include_router(_clicks_router)
"""
from __future__ import annotations

import json
import logging
import re
import secrets
import time
from collections import deque
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select

from bot.database import SessionLocal
from bot.models_reklama import AdClick
from bot.services.sotuv import meta_capi
from webapp.leads import _client_ip

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["reklama"])

RUXSAT_ORIGIN = "https://uzzehn.uz"
FANLAR = {"tarix", "fizika", "geografiya"}
MAX_TANA = 4096            # bayt
# Bitta IP: 10 daqiqada ko'pi bilan 20 bosish (oila/sinf bitta Wi-Fi'da
# bo'lishi mumkin — shuning uchun juda qattiq emas).
LIMIT_SONI, LIMIT_OYNA = 20, 600
_IZ: dict = {}

FBCLID_RE = re.compile(r"[A-Za-z0-9_\-]{8,255}")
FBC_RE = re.compile(r"fb\.[0-9]\.[0-9]{10,13}\.[A-Za-z0-9_\-]{8,255}")
FBP_RE = re.compile(r"fb\.[0-9]\.[0-9]{10,13}\.[0-9]{5,24}")
UTM_RE = re.compile(r"[^A-Za-z0-9_\-.~%+ ]")


def _limitdan_oshdi(ip: str, hozir: Optional[float] = None) -> bool:
    if not ip:
        return False
    hozir = time.monotonic() if hozir is None else hozir
    if len(_IZ) > 20000:  # xotira o'smasin: eski izlarni tozalaymiz
        for k in [k for k, q in _IZ.items() if not q or hozir - q[-1] > LIMIT_OYNA]:
            _IZ.pop(k, None)
    q = _IZ.setdefault(ip, deque())
    while q and hozir - q[0] > LIMIT_OYNA:
        q.popleft()
    if len(q) >= LIMIT_SONI:
        return True
    q.append(hozir)
    return False


def _toza(qiymat, uzunlik: int, naqsh: Optional[re.Pattern] = None) -> Optional[str]:
    if not isinstance(qiymat, str):
        return None
    v = qiymat.strip()[:uzunlik]
    if not v:
        return None
    if naqsh is not None:
        return v if naqsh.fullmatch(v) else None
    return UTM_RE.sub("", v)[:uzunlik] or None


def _javob(request: Request, tana: dict, holat: int = 200) -> JSONResponse:
    r = JSONResponse(tana, status_code=holat)
    r.headers["Cache-Control"] = "no-store"
    r.headers["Vary"] = "Origin"
    if request.headers.get("origin") == RUXSAT_ORIGIN:
        r.headers["Access-Control-Allow-Origin"] = RUXSAT_ORIGIN
    return r


async def _yangi_kod(session) -> int:
    for _ in range(8):
        kod = 100_000_000 + secrets.randbelow(900_000_000)
        bor = (await session.execute(select(AdClick.id).where(AdClick.kod == kod))).first()
        if not bor:
            return kod
    raise RuntimeError("kod")


@router.post("/click")
async def bosish(request: Request, fon: BackgroundTasks):
    tana_b = await request.body()
    if len(tana_b) > MAX_TANA:
        return _javob(request, {"ok": False, "xato": "katta"}, 413)
    try:
        d = json.loads(tana_b.decode("utf-8") or "{}")
    except (ValueError, UnicodeDecodeError):
        return _javob(request, {"ok": False, "xato": "format"}, 400)
    if not isinstance(d, dict):
        return _javob(request, {"ok": False, "xato": "format"}, 400)

    fan = d.get("fan")
    if fan not in FANLAR:
        return _javob(request, {"ok": False, "xato": "fan"}, 400)

    ip = _client_ip(request)
    if _limitdan_oshdi(ip):
        return _javob(request, {"ok": False, "xato": "kop"}, 429)

    ua = (request.headers.get("user-agent") or "")[:320] or None
    fbclid = _toza(d.get("fbclid"), 255, FBCLID_RE)
    fbc = _toza(d.get("fbc"), 320, FBC_RE)
    if fbc is None and fbclid:
        # Pixel o'chiq bo'lsa ham Meta formatidagi fbc bo'lsin.
        fbc = f"fb.1.{int(time.time() * 1000)}.{fbclid}"

    async with SessionLocal() as session:
        b = AdClick(
            kod=await _yangi_kod(session),
            manba="ig",
            fan=fan,
            fbclid=fbclid,
            fbc=fbc,
            fbp=_toza(d.get("fbp"), 64, FBP_RE),
            utm_source=_toza(d.get("utm_source"), 64),
            utm_medium=_toza(d.get("utm_medium"), 64),
            utm_campaign=_toza(d.get("utm_campaign"), 128),
            utm_content=_toza(d.get("utm_content"), 128),
            utm_term=_toza(d.get("utm_term"), 128),
            # Manzil serverda quriladi: so'rovdagi `page` ga ishonmaymiz.
            page=f"{RUXSAT_ORIGIN}/p/{fan}",
            ip=ip or None,
            user_agent=ua,
        )
        session.add(b)
        await session.commit()
        await session.refresh(b)
        kod = b.kod
        if meta_capi.sozlama():
            ev = meta_capi.lead_hodisasi(b)
            b.capi_lead_at = b.created_at
            await session.commit()
            fon.add_task(meta_capi.yubor, [ev])

    return _javob(request, {"ok": True, "id": kod})
