"""Reklama bosishlari: Instagram → uzzehn.uz/p/<fan> → @uzzehn_bot.

Nima saqlanadi. Faqat reklama natijasini o'lchash uchun kerak bo'lgan
bosish ma'lumoti: fbclid, _fbc, _fbp, UTM belgilari, IP va brauzer nomi.
Ism, telefon va boshqa shaxsiy ma'lumot SO'RALMAYDI va SAQLANMAYDI.

Nega `leads` emas. `leads.phone` majburiy ustun (NOT NULL) va u telefon
qoldirgan odamlar uchun. Bosish esa telefonsiz bo'ladi — shuning uchun
alohida kichik jadval.

`kod` — botga boradigan ochiq raqam (`start=src_ig_<fan>_<kod>`).
U tasodifiy 9 xonali: ketma-ket `id` bo'lsa, begona odam raqamlarni
terib, boshqalarning bosishini «o'ziniki» qilib olardi va reklama
hajmi ham ko'rinib qolardi.

Jadval `init_db()` dagi `create_all` orqali yaratiladi (faqat yangi
jadval, mavjudlariga tegilmaydi) yoki qo'lda:
`migrations/ad_clicks_20261105.py`.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Boolean, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base


class AdClick(Base):
    __tablename__ = "ad_clicks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kod: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    manba: Mapped[str] = mapped_column(String(8), default="ig")
    fan: Mapped[str] = mapped_column(String(16), index=True)

    fbclid: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    fbc: Mapped[Optional[str]] = mapped_column(String(320), nullable=True)
    fbp: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    utm_source: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    utm_medium: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    utm_campaign: Mapped[Optional[str]] = mapped_column(String(128), nullable=True, index=True)
    utm_content: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    utm_term: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    page: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    ip: Mapped[Optional[str]] = mapped_column(String(64), nullable=True, index=True)
    user_agent: Mapped[Optional[str]] = mapped_column(String(320), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    # Bot tomoni: kim bu bosish bilan kirdi (birinchi kelgan — o'zgarmaydi).
    tg_user_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True, index=True)
    linked_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    # Shu bosishgacha botda tanishuvdan o'tmagan (yangi) odammidi.
    yangi: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    # Meta'ga yuborilgan signallar (bir bosish uchun bir martadan).
    capi_lead_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    capi_start_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    capi_test_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
