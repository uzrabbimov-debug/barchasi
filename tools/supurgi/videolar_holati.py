# -*- coding: utf-8 -*-
"""Videolar ko'rinadimi — serverda ishlatiladigan tekshiruv.

Nega kerak. «Video yuklandi» degan xabar bazaga yozuv tushganini
bildiradi, o'quvchi uni KO'RGANINI emas. Video ekranga chiqmasligining
to'rtta sababi bor va ularning hech biri bazaga qarab bilinmaydi:

  1. `kind='micro'` — mavzu ekranida CHIQMAYDI. U faqat «Tushunmadim»
     bosilganda va savolning usuli mos kelganda chiqadi. Mavzu boshida
     ko'rinishi uchun `kind='main'` bo'lishi shart.
  2. `is_published=0` — yangi video yuklanganda eskisi shunday
     belgilanadi. Bazada turadi, lekin ko'rinmaydi.
  3. `tg_file_id` BOSHQA bot ostida yuklangan — Telegram uni tanimaydi
     («wrong file identifier»). Baza ko'chirilganda yoki bot tokeni
     almashganda aynan shu bo'ladi. Bu skript file_id ni Telegram'dan
     SO'RAB ko'radi — taxmin qilmaydi.
  4. Hech qanday yetkazish yo'li yo'q: na file_id, na kanal nusxasi,
     na havola. Bunda kod `False` qaytaradi va o'quvchi videosiz qoladi.

Foydalanish (server yoki lokal, loyiha papkasida):

    python -m tools.supurgi.videolar_holati            # baza + Telegram tekshiruvi
    python -m tools.supurgi.videolar_holati --tez      # faqat baza (tarmoqsiz)

Hech narsani o'zgartirmaydi — faqat o'qiydi va hisobot beradi.
"""
from __future__ import annotations

import asyncio
import sys

from sqlalchemy import func, select

from bot.config import settings
from bot.database import Lesson, SessionLocal, Topic


BELGI = {"ok": "✅", "ogoh": "⚠️", "xato": "❌"}

# Windows konsoli sukut bo'yicha cp1251 da yozadi va birinchi emoji'da
# yiqiladi — hisobot umuman chiqmaydi. Serverda (UTF-8) bu satr hech
# narsani o'zgartirmaydi.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


async def _kanal_sozlamasi() -> str:
    """Zaxira kanali id si — `app_settings` jadvalidan."""
    from bot.database import get_setting

    async with SessionLocal() as s:
        try:
            return await get_setting(s, "example_channel_id") or ""
        except Exception:
            return ""


def _yol(dars: Lesson) -> str:
    """Videoni yetkazish yo'li — kod qaysi tartibda sinaydi."""
    if dars.tg_file_id:
        return "file_id"
    if dars.tg_channel_id and dars.tg_message_id:
        return "kanal nusxasi"
    if dars.video_url:
        return "havola"
    return "YO'Q"


async def _telegram_tekshiruvi(darslar: list[Lesson]) -> dict[int, str]:
    """Har file_id ni Telegram'dan so'rab ko'radi.

    `get_file` faylni yuklab olmaydi — faqat «bu file_id shu bot uchun
    haqiqiymi» degan savolga javob beradi. Shuning uchun tez va xavfsiz.
    """
    natija: dict[int, str] = {}
    if not settings.BOT_TOKEN:
        return {d.id: "tokensiz" for d in darslar}

    from aiogram import Bot

    bot = Bot(token=settings.BOT_TOKEN)
    try:
        me = await bot.get_me()
        print(f"Tekshirilayotgan bot: @{me.username}\n")
        for dars in darslar:
            if not dars.tg_file_id:
                continue
            try:
                await bot.get_file(dars.tg_file_id)
                natija[dars.id] = "ok"
            except Exception as xato:
                natija[dars.id] = str(xato)[:80]
    finally:
        await bot.session.close()
    return natija


async def main(tez: bool = False) -> int:
    async with SessionLocal() as session:
        darslar = list((await session.execute(
            select(Lesson).order_by(Lesson.topic_id, Lesson.id))).scalars().all())

        mavzular = {
            t.id: t.name_uz_lat for t in (await session.execute(
                select(Topic))).scalars().all()
        }
        mavzu_soni = (await session.execute(
            select(func.count()).select_from(Topic))).scalar() or 0

    if not darslar:
        print("Bazada bironta dars yozuvi yo'q.")
        return 1

    print("═" * 62)
    print(f"VIDEOLAR HOLATI · {len(darslar)} yozuv · {mavzu_soni} mavzu")
    print("═" * 62)

    turlar: dict[str, int] = {}
    for d in darslar:
        turlar[d.kind or "—"] = turlar.get(d.kind or "—", 0) + 1
    print("Turlari:", ", ".join(f"{k}={v}" for k, v in sorted(turlar.items())))

    asosiy = [d for d in darslar if d.kind == "main" and d.is_published]
    mavzuli = {d.topic_id for d in asosiy}
    print(f"Mavzu ekranida chiqadigan video: {len(mavzuli)} / {mavzu_soni} mavzu")

    tg: dict[int, str] = {}
    if not tez:
        print()
        tg = await _telegram_tekshiruvi(darslar)

    print("\n" + "─" * 62)
    muammo: list[str] = []

    for d in darslar:
        nomi = mavzular.get(d.topic_id, f"mavzu #{d.topic_id}")
        yol = _yol(d)
        holat = "ok"
        izohlar = []

        if yol == "YO'Q":
            holat = "xato"
            izohlar.append("yetkazish yo'li yo'q (file_id/kanal/havola — hech biri)")
        if not d.is_published:
            holat = "ogoh" if holat == "ok" else holat
            izohlar.append("is_published=0 — ko'rinmaydi")
        if d.kind == "micro":
            izohlar.append("micro — faqat «Tushunmadim» bosilganda chiqadi")
        elif d.kind not in ("main", "micro"):
            holat = "ogoh" if holat == "ok" else holat
            izohlar.append(f"kind='{d.kind}' — mavzu ekrani buni o'qimaydi")

        tg_holat = tg.get(d.id)
        if tg_holat and tg_holat != "ok":
            zaxira = bool((d.tg_channel_id and d.tg_message_id) or d.video_url)
            holat = "ogoh" if zaxira else "xato"
            izohlar.append(f"file_id ishlamadi ({tg_holat})"
                           + (" — zaxira yo'l bor" if zaxira else " — ZAXIRA YO'Q"))

        satr = (f"{BELGI[holat]} #{d.id} [{d.kind}] {nomi[:34]} · {yol}"
                + (" · " + "; ".join(izohlar) if izohlar else ""))
        print(satr)
        if holat != "ok":
            muammo.append(satr)

    print("─" * 62)

    # Zaxira kanali BAZADA saqlanadi (`app_settings.example_channel_id`),
    # `.env` da emas. `.env` dagi `LESSON_VIDEO_CHANNEL_ID` — o'lik
    # sozlama: u e'lon qilingan, lekin kodda hech qayerda o'qilmaydi.
    # Ilgari shu yerda aynan o'sha tekshirilardi va kanal sozlangan
    # bo'lsa ham «bo'sh» deb ogohlantirardi (03.09.2026).
    kanal = await _kanal_sozlamasi()
    if not kanal:
        print("⚠️ Zaxira kanali sozlanmagan — videolar FAQAT file_id da "
              "saqlanmoqda.\n   Bot tokeni almashsa yoki baza boshqa botga "
              "ko'chirilsa, hammasi bir yo'la ishlamay qoladi.\n"
              "   Sozlash: botda /kanal <kanal_id> yoki kanal ichida /kanal")
    else:
        nusxali = sum(1 for d in darslar
                      if d.tg_channel_id and d.tg_message_id)
        print(f"Zaxira kanali: {kanal} · kanaldagi nusxasi bor: "
              f"{nusxali}/{len(darslar)}")
        if nusxali < len(darslar):
            print("   Nusxasi yo'q videolar `file_id` ga bog'liq: u "
                  "ishlamay qolsa, ular ochilmaydi.")
    if muammo:
        print(f"\n{len(muammo)} ta yozuvda muammo bor (yuqorida ❌ va ⚠️).")
        return 1
    print("\nHamma video joyida.")
    return 0


if __name__ == "__main__":
    kod = asyncio.run(main(tez="--tez" in sys.argv))
    sys.exit(kod)
