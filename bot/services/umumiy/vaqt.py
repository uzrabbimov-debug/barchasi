# -*- coding: utf-8 -*-
"""Vaqt — «BUGUN» degan so'zning YAGONA ta'rifi.

NEGA. Bot ikki xil kun bilan ishlardi va ikkisi ham bir-birini
bilmasdi:

    `test_engine.check_daily_limit`  → `datetime.utcnow().date()`
    `premium_eslatma.kun_boshi_utc`  → Toshkent yarim kechasi

UTC kuni Toshkentdan besh soat orqada. Ya'ni kunlik bepul zaxira
tunda emas, ERTALAB SOAT 05:00 da yangilanardi: 00:30 da ishlagan
o'quvchining javoblari «kechagi» kunga tushib, zaxirasi ikki
barobar ko'rinardi; 04:00 da tugatgani esa bir soat kutishi
kerakligini bilmasdi. Admin ekranidagi «bugun ishladi» ro'yxati
ham shu sababdan noto'g'ri kesimda edi.

Kanonik qoida (24-band): hamma joyda **Asia/Tashkent**. Bu modul
faqat shu qoidani beradi, hisobni esa chaqiruvchi o'zi qiladi.

Baza UTC saqlaydi (`datetime.utcnow()`), shuning uchun funksiyalar
UTC qabul qiladi va UTC qaytaradi — SQL solishtirishlari
o'zgarmasin. Faqat KUN CHEGARASI Toshkent bo'yicha topiladi.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

try:                                    # pragma: no cover
    from zoneinfo import ZoneInfo
    TOSHKENT = ZoneInfo("Asia/Tashkent")
except Exception:                       # pragma: no cover
    # Windows'da tzdata bo'lmasligi mumkin. O'zbekiston 1992 yildan
    # buyon UTC+5 da, yozgi vaqt qo'llanmaydi — qat'iy siljish xavfsiz.
    TOSHKENT = timezone(timedelta(hours=5), "Asia/Tashkent")

# Eski kod `TZ` ni siljish sifatida ishlatadi (`hozir_utc + TZ`).
SILJISH = timedelta(hours=5)


def hozir_utc() -> datetime:
    """Hozir, UTC (naive) — bazadagi ustunlar bilan bir xil turda."""
    return datetime.utcnow()


def mahalliy(hozir: datetime | None = None) -> datetime:
    """UTC paytni Toshkent devor soatiga o'giradi (naive)."""
    return (hozir or hozir_utc()) + SILJISH


def bugun(hozir: datetime | None = None) -> date:
    """Toshkent bo'yicha bugungi sana.

    Aynan shu funksiya «bugun nechta savol ishladi» va «bugun
    ishladimi» savollariga bitta javob beradi.
    """
    return mahalliy(hozir).date()


def kun_boshi_utc(hozir: datetime | None = None) -> datetime:
    """Toshkent yarim kechasi — UTC da (naive).

    `today 00:00 Asia/Tashkent → now` oralig'i uchun quyi chegara.
    """
    m = mahalliy(hozir).replace(hour=0, minute=0, second=0, microsecond=0)
    return m - SILJISH


def kun_boshi_utc_sanadan(kun: date) -> datetime:
    """Berilgan Toshkent sanasining boshi — UTC da (naive)."""
    return datetime(kun.year, kun.month, kun.day) - SILJISH


def oxirgi_24_soat(hozir: datetime | None = None) -> datetime:
    """Aylanuvchi 24 soatning boshi — UTC da.

    «Bugun» BILAN ARALASHTIRILMAYDI (29-band): bu — hozirdan orqaga
    24 soat, u — Toshkent yarim kechasidan hozirgacha.
    """
    return (hozir or hozir_utc()) - timedelta(hours=24)
