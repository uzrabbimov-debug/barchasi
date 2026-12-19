# -*- coding: utf-8 -*-
"""YouTube'ga video yuklash — qo'shimcha kutubxonasiz.

NEGA `google-api-python-client` EMAS. U o'zi bilan `google-auth`,
`google-auth-httplib2`, `httplib2`, `uritemplate` va `protobuf` ni
tortadi — deploy arxivi va ishga tushish vaqti shuncha uchun oshadi,
holbuki bizga ikkita HTTP so'rov kerak: token yangilash va resumable
yuklash. `httpx` allaqachon loyihada bor.

REJIM — `unlisted`. YouTube'ning `private` rejimi faqat siz ruxsat
bergan Google hisoblariga ochiladi (ko'pi 50 ta): o'quvchilar Google
bilan kirmaydi, ya'ni videoni umuman ko'ra olmasdi. `unlisted` esa
qidiruvda chiqmaydi, lekin havola bilan ochiladi.

    Bu HIMOYANI PASAYTIRADI. Telegram nusxasi `protect_content` bilan
    uzatilmaydi va skrinshotga tushmaydi; unlisted havola bir marta
    chiqib ketsa, uni qaytarib bo'lmaydi. Qaror egasiniki
    (06.09.2026).

SOZLANMAGAN BO'LSA — quvur JIM turadi. `sozlangan()` `False` qaytaradi
va navbat umuman ishga tushmaydi: hech narsa buzilmaydi, videolar
hozirgidek Telegram'da qolaveradi.
"""
from __future__ import annotations

import logging
from typing import Optional

import httpx

from bot.config import settings

log = logging.getLogger(__name__)

TOKEN_URL = "https://oauth2.googleapis.com/token"
YUKLASH_URL = ("https://www.googleapis.com/upload/youtube/v3/videos"
               "?uploadType=resumable&part=snippet,status")

# Telegram Bot API `getFile` chegarasi. Undan kattasini bot UMUMAN
# yuklab ololmaydi — bu bizning tanlovimiz emas, API cheklovi.
TG_FAYL_CHEGARA = 20 * 1024 * 1024

# Bitta bo'lakda yuboriladigan hajm. Resumable yuklash bo'laklarni
# 256 KB ga karrali qilishni talab qiladi.
BOLAK = 4 * 1024 * 1024


def sozlangan() -> bool:
    """Uchala maxfiy qiymat ham bormi."""
    return bool(settings.YOUTUBE_CLIENT_ID
                and settings.YOUTUBE_CLIENT_SECRET
                and settings.YOUTUBE_REFRESH_TOKEN)


async def _token(mijoz: httpx.AsyncClient) -> Optional[str]:
    """Refresh token'dan qisqa muddatli access token oladi.

    Kesh qilinmaydi: yuklash kuniga bir necha marta bo'ladi, token
    esa bir soat yashaydi — keshning foydasi yo'q, xatosi bor
    (eskirgan token bilan yarim yo'lda to'xtash).
    """
    javob = await mijoz.post(TOKEN_URL, data={
        "client_id": settings.YOUTUBE_CLIENT_ID,
        "client_secret": settings.YOUTUBE_CLIENT_SECRET,
        "refresh_token": settings.YOUTUBE_REFRESH_TOKEN,
        "grant_type": "refresh_token",
    })
    if javob.status_code != 200:
        log.error("YouTube token olinmadi: %s %s",
                  javob.status_code, javob.text[:200])
        return None
    return javob.json().get("access_token")


async def yukla(baytlar: bytes, sarlavha: str,
                izoh: str = "") -> tuple[Optional[str], str]:
    """Videoni yuklaydi. Qaytaradi: (video_id, xato_matni).

    Ikki bosqich: avval metama'lumot bilan sessiya ochiladi va
    `Location` sarlavhasida yuklash manzili keladi, keyin fayl o'sha
    manzilga bo'lak-bo'lak yuboriladi. Bir so'rovda yuborish ham
    mumkin edi, lekin 100 MB li fayl uzilsa hammasi boshidan
    ketardi.
    """
    if not sozlangan():
        return None, "YouTube sozlanmagan"

    async with httpx.AsyncClient(timeout=httpx.Timeout(300.0)) as mijoz:
        token = await _token(mijoz)
        if not token:
            return None, "token olinmadi"

        bosh = {"Authorization": "Bearer %s" % token}
        ochish = await mijoz.post(
            YUKLASH_URL,
            headers={**bosh,
                     "X-Upload-Content-Length": str(len(baytlar)),
                     "X-Upload-Content-Type": "video/*"},
            json={
                "snippet": {
                    "title": sarlavha[:100],
                    "description": izoh[:4900],
                    # 27 = Education
                    "categoryId": "27",
                },
                "status": {
                    "privacyStatus": "unlisted",
                    "selfDeclaredMadeForKids": False,
                },
            })
        if ochish.status_code not in (200, 201):
            return None, "sessiya ochilmadi: %s %s" % (
                ochish.status_code, ochish.text[:160])

        manzil = ochish.headers.get("Location")
        if not manzil:
            return None, "yuklash manzili kelmadi"

        jami = len(baytlar)
        boshlanish = 0
        while boshlanish < jami:
            oxir = min(boshlanish + BOLAK, jami) - 1
            javob = await mijoz.put(
                manzil,
                headers={
                    "Content-Length": str(oxir - boshlanish + 1),
                    "Content-Range": "bytes %d-%d/%d" % (
                        boshlanish, oxir, jami),
                },
                content=baytlar[boshlanish:oxir + 1])
            if javob.status_code in (200, 201):
                return javob.json().get("id"), ""
            if javob.status_code != 308:
                return None, "yuklash uzildi: %s %s" % (
                    javob.status_code, javob.text[:160])
            # 308 — davom et. Server qayergacha olganini aytadi.
            oraliq = javob.headers.get("Range")
            if oraliq and "-" in oraliq:
                try:
                    boshlanish = int(oraliq.split("-")[1]) + 1
                    continue
                except ValueError:
                    pass
            boshlanish = oxir + 1

    return None, "yuklash tugamadi"


def havola(video_id: str) -> str:
    return "https://www.youtube.com/watch?v=%s" % video_id
