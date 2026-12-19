# -*- coding: utf-8 -*-
"""Kanaldagi videolarni QAYTA joylaydi — himoyasiz nusxa yasash uchun.

NEGA KERAK. `bot/protect.py` botdan chiqadigan har bir xabarga
`protect_content=True` qo'yardi va istisno faqat adminning shaxsiy
chati uchun edi. Zaxira kanali istisnoga kirmagani uchun u yerdagi
videolarni hech kim — mutaxassisning o'zi ham — yuklab ololmasdi.
Ya'ni «zaxira» kanali o'z vazifasini bajarmasdi (03.09.2026).

Kod tuzatildi, lekin Telegram himoyani xabar YUBORILGAN paytda
muhrlaydi: mavjud xabarlarni ochib bo'lmaydi. Yagona yo'l — ularni
qaytadan joylash.

Video qayta YUKLANMAYDI: `tg_file_id` bazada turibdi, ya'ni Telegram
faylni o'zi ko'chiradi. Eski xabarlar kanalda QOLADI — o'chirilmaydi.
Bazadagi `tg_message_id` yangisiga ko'rsatadi.

Ishlatish (loyiha papkasida):

    python -m tools.video.kanalga_qayta_joyla              # quruq yurish
    python -m tools.video.kanalga_qayta_joyla --soni 3 --apply   # sinov uchun 3 ta
    python -m tools.video.kanalga_qayta_joyla --apply     # hammasi
"""
from __future__ import annotations

import argparse
import asyncio
import sys

from sqlalchemy import select

from bot.config import settings
from bot.database import Lesson, SessionLocal, Subtopic, get_setting

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


async def _royxat(session):
    """Kanalga nusxasi bor va file_id si bor darslar."""
    return list((await session.execute(
        select(Lesson).where(
            Lesson.is_published.is_(True),
            Lesson.tg_file_id.isnot(None),
        ).order_by(Lesson.id))).scalars().all())


async def main(apply: bool, soni: int = 0) -> int:
    """`soni` — nechta video qayta joylanadi (0 = hammasi).

    Sinov uchun kerak: avval 2-3 tasi joylanadi va kanalda yuklab
    olinishi tekshiriladi. Ishlasa qolgani bir buyruq bilan.
    """
    async with SessionLocal() as session:
        kanal = await get_setting(session, "example_channel_id")
        if not kanal:
            print("Zaxira kanali sozlanmagan. Botda: /kanal")
            return 1
        darslar = await _royxat(session)
        if soni:
            darslar = darslar[:soni]
        nomlar = {
            s.id: s.name for s in (await session.execute(
                select(Subtopic))).scalars().all()
        }

    print("═" * 60)
    print(f"Kanal: {kanal}")
    print(f"Qayta joylanadigan video: {len(darslar)} ta"
          + (f"  (--soni {soni})" if soni else ""))
    print("═" * 60)
    for d in darslar[:10]:
        nom = nomlar.get(d.subtopic_id, d.title or "—")
        print(f"  #{d.id:>3}  {str(nom)[:48]}")
    if len(darslar) > 10:
        print(f"  ... yana {len(darslar) - 10} ta")

    if not apply:
        print("\nQuruq yurish — hech narsa yuborilmadi.")
        print("Yuborish uchun: --apply")
        return 0
    if not darslar:
        return 0

    from aiogram import Bot

    from bot.handlers.ekspert.expert_flow import _qism_videosini_kanalga
    from bot.protect import kanalni_ozod_qil

    # Himoya middleware'i shu jarayonda ham o'chirilgan bo'lsin —
    # aks holda yangi nusxalar ham qulflangan chiqadi.
    kanalni_ozod_qil(kanal)

    bot = Bot(token=settings.BOT_TOKEN)
    from bot.protect import setup_protection

    setup_protection(bot)

    yangilandi = xato = 0
    try:
        async with SessionLocal() as session:
            hammasi = await _royxat(session)
            for d in (hammasi[:soni] if soni else hammasi):
                nom = nomlar.get(d.subtopic_id) or d.title or "Video dars"
                soxta_qism = type("Q", (), {"name": str(nom)})()
                ok, chat_id, msg_id = await _qism_videosini_kanalga(
                    bot, session, soxta_qism, "Video arxiv", d.tg_file_id)
                if ok and msg_id:
                    d.tg_channel_id = chat_id
                    d.tg_message_id = msg_id
                    yangilandi += 1
                    print(f"  ✅ #{d.id} → xabar {msg_id}")
                else:
                    xato += 1
                    print(f"  ❌ #{d.id} yuborilmadi")
                # Telegram cheklovi: sekundiga ~20 xabar
                await asyncio.sleep(1.2)
            await session.commit()
    finally:
        await bot.session.close()

    print(f"\n{yangilandi} ta qayta joylandi, {xato} tasida xato.")
    print("Eski xabarlar kanalda qoldi — kerak bo'lsa qo'lda o'chiring.")
    return 0 if not xato else 1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", action="store_true", help="rostdan yuboradi")
    p.add_argument("--soni", type=int, default=0,
                   help="nechta video (0 = hammasi) — sinov uchun")
    a = p.parse_args()
    sys.exit(asyncio.run(main(a.apply, a.soni)))
