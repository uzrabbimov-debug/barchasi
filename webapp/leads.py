"""Landing sahifasidan kelgan lead'larni qabul qilish.

Ulash (webapp/server.py):
    from webapp.leads import router as leads_router
    app.include_router(leads_router)

Jadval `Base.metadata` orqali init_db() da avtomatik yaratiladi.
"""
import logging
import re
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, field_validator
from sqlalchemy import BigInteger, DateTime, Integer, String, func, select
from sqlalchemy.orm import Mapped, mapped_column

from bot.config import settings
from bot.database import Base, SessionLocal
from webapp.auth import validate_init_data

log = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["lead"])

PHONE_RE = re.compile(r"^\+998\d{9}$")
RATE_LIMIT_PER_HOUR = 5  # bitta IP'dan soatiga


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Sotuv landingida faqat telefon so'raladi — ism ixtiyoriy.
    name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    phone: Mapped[str] = mapped_column(String(20), index=True)

    utm_source: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    utm_medium: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    utm_campaign: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    utm_content: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True)
    variant: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)
    fbclid: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    page: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    ip: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    status: Mapped[str] = mapped_column(String(20), default="new")  # new/joined/attended/paid
    tg_user_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    notified_count: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class LeadIn(BaseModel):
    name: str = ""          # ixtiyoriy: sotuv landingi faqat telefon yuboradi
    phone: str
    utm_source: str = ""
    utm_medium: str = ""
    utm_campaign: str = ""
    utm_content: str = ""
    variant: str = "a"
    fbclid: str = ""
    page: str = ""

    @field_validator("name")
    @classmethod
    def _name(cls, v: str) -> str:
        v = (v or "").strip()
        if v and len(v) > 128:
            raise ValueError("name")
        return v

    @field_validator("phone")
    @classmethod
    def _phone(cls, v: str) -> str:
        v = re.sub(r"\s|-|\(|\)", "", v.strip())
        if not v.startswith("+") and v.startswith("998"):
            v = "+" + v
        if not PHONE_RE.match(v):
            raise ValueError("phone")
        return v


async def require_lead_admin(
    x_telegram_init_data: Optional[str] = Header(None, alias="X-Telegram-Init-Data"),
) -> int:
    """Lead'lar — shaxsiy ma'lumot. Faqat ADMIN_IDS ro'yxatidagilar ko'radi."""
    if not x_telegram_init_data:
        raise HTTPException(401, "Missing init data")
    user = validate_init_data(x_telegram_init_data)
    if not user:
        raise HTTPException(401, "Invalid init data")
    if user["id"] not in (settings.admin_ids_list or []):
        raise HTTPException(403, "Admin only")
    return user["id"]


def _client_ip(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()[:64]
    return (request.client.host if request.client else "")[:64]


async def _notify_admin(lead: Lead) -> None:
    """Adminlarga darhol Telegram xabar. Xato bo'lsa lead saqlanganicha qoladi."""
    token = getattr(settings, "BOT_TOKEN", None)
    admins = getattr(settings, "admin_ids_list", []) or []
    if not token or not admins:
        return
    text = (
        "🆕 <b>Yangi lead</b>\n"
        f"👤 {lead.name or '—'}\n"
        f"📱 <code>{lead.phone}</code>\n"
        f"📊 {lead.utm_source or '—'} / {lead.utm_campaign or '—'} / {lead.utm_content or '—'}\n"
        f"🔀 variant: {lead.variant or '—'}"
    )
    try:
        import aiohttp
        async with aiohttp.ClientSession() as s:
            for admin_id in admins:
                await s.post(
                    f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id": admin_id, "text": text, "parse_mode": "HTML"},
                    timeout=aiohttp.ClientTimeout(total=5),
                )
    except Exception as e:  # noqa: BLE001 — xabar yuborilmasa ham lead yo'qolmasin
        log.warning("Lead admin notify failed: %s", e)


@router.post("/lead")
async def create_lead(data: LeadIn, request: Request):
    ip = _client_ip(request)
    ua = (request.headers.get("user-agent") or "")[:255]

    async with SessionLocal() as session:
        # Rate limit: bitta IP soatiga N marta
        if ip:
            hour_ago = datetime.utcnow() - timedelta(hours=1)
            recent = (await session.execute(
                select(func.count(Lead.id)).where(Lead.ip == ip, Lead.created_at >= hour_ago)
            )).scalar_one()
            if recent >= RATE_LIMIT_PER_HOUR:
                raise HTTPException(429, "Juda ko'p urinish. Birozdan keyin qayta urinib ko'ring.")

        # Takror: shu raqam oxirgi 24 soatda bo'lsa — yangi yozuv yaratmaymiz
        day_ago = datetime.utcnow() - timedelta(hours=24)
        dup = (await session.execute(
            select(Lead).where(Lead.phone == data.phone, Lead.created_at >= day_ago)
        )).scalar_one_or_none()
        if dup:
            return {"ok": True, "duplicate": True}

        lead = Lead(
            name=data.name or None,
            phone=data.phone,
            utm_source=data.utm_source[:64] or None,
            utm_medium=data.utm_medium[:64] or None,
            utm_campaign=data.utm_campaign[:128] or None,
            utm_content=data.utm_content[:128] or None,
            variant=data.variant[:8] or None,
            fbclid=data.fbclid[:255] or None,
            page=data.page[:128] or None,
            ip=ip or None,
            user_agent=ua or None,
        )
        session.add(lead)
        await session.commit()
        await session.refresh(lead)

    await _notify_admin(lead)
    return {"ok": True, "id": lead.id}


@router.get("/admin/leads", dependencies=[Depends(require_lead_admin)])
async def list_leads(limit: int = 100, offset: int = 0):
    limit = max(1, min(limit, 500))
    async with SessionLocal() as session:
        rows = (await session.execute(
            select(Lead).order_by(Lead.created_at.desc()).limit(limit).offset(offset)
        )).scalars().all()
        total = (await session.execute(select(func.count(Lead.id)))).scalar_one()

    return {
        "total": total,
        "items": [
            {
                "id": r.id, "name": r.name, "phone": r.phone, "status": r.status,
                "utm_source": r.utm_source, "utm_campaign": r.utm_campaign,
                "utm_content": r.utm_content, "variant": r.variant,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ],
    }


@router.get("/admin/leads/stats", dependencies=[Depends(require_lead_admin)])
async def lead_stats():
    """Video (utm_content) va variant (A/B) kesimida lead soni."""
    async with SessionLocal() as session:
        by_content = (await session.execute(
            select(Lead.utm_content, func.count(Lead.id)).group_by(Lead.utm_content)
        )).all()
        by_variant = (await session.execute(
            select(Lead.variant, func.count(Lead.id)).group_by(Lead.variant)
        )).all()
        by_status = (await session.execute(
            select(Lead.status, func.count(Lead.id)).group_by(Lead.status)
        )).all()

    return {
        "by_video": {(k or "—"): v for k, v in by_content},
        "by_variant": {(k or "—"): v for k, v in by_variant},
        "by_status": {(k or "—"): v for k, v in by_status},
    }


@router.get("/admin/leads/export", dependencies=[Depends(require_lead_admin)])
async def export_leads():
    """Excel/Google Sheets uchun CSV. Ustunlar `;` bilan ajratilgan (Excel uz/ru locale)."""
    async with SessionLocal() as session:
        rows = (await session.execute(select(Lead).order_by(Lead.created_at.desc()))).scalars().all()

    def gen():
        yield "﻿"  # BOM — Excel kirillcha/lotincha matnni to'g'ri ochsin
        yield "Sana;Telefon;Ism;Manba;Kampaniya;Video;Variant;Holat\n"
        for r in rows:
            cells = [
                r.created_at.strftime("%Y-%m-%d %H:%M"),
                r.phone,
                (r.name or "").replace(";", ","),
                r.utm_source or "",
                r.utm_campaign or "",
                r.utm_content or "",
                r.variant or "",
                r.status,
            ]
            yield ";".join(cells) + "\n"

    return StreamingResponse(
        gen(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="leads.csv"'},
    )


@router.post("/admin/leads/{lead_id}/status", dependencies=[Depends(require_lead_admin)])
async def set_status(lead_id: int, status: str):
    """Holat: new / called / joined / attended / paid / rejected"""
    allowed = {"new", "called", "joined", "attended", "paid", "rejected"}
    if status not in allowed:
        raise HTTPException(400, f"status: {', '.join(sorted(allowed))}")
    async with SessionLocal() as session:
        lead = await session.get(Lead, lead_id)
        if not lead:
            raise HTTPException(404, "Lead topilmadi")
        lead.status = status
        await session.commit()
    return {"ok": True, "id": lead_id, "status": status}
