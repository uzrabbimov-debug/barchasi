# -*- coding: utf-8 -*-
"""Tarif qoidalari — YAGONA MANBA.

Nega alohida modul. Bir xil qoida ikki joyda yozilgan edi va ular
bir-biridan uzilib qoldi:

    bot/handlers/oquv/journey.py   bepul sessiya = 5 savol
    webapp/journey_api.py     bepul sessiya = 30 savol (JOURNEY_QUESTIONS)

Ya'ni botda chegaralangan o'quvchi mini ilovaga o'tib, o'sha chegarani
chetlab o'tardi. Bunday teshik ekranga qarab bilinmaydi: ikkala oqim
ham «ishlayapti».

Endi qoida faqat shu yerda. Bot ham, mini ilova ham shu funksiyalarni
chaqiradi; raqam o'zgarganda bitta joy tahrirlanadi.

Qarang: `docs/TARIF_VA_OQUV_SIKLI_QARORI.md` (1-bo'lim).
"""
from __future__ import annotations

from bot.database import User

# Bepul o'quvchi bir KUNDA nechta savol ishlay oladi.
#
# QOIDA GLOBAL (22.09.2026 kanonik talabi): 20 ta qabul qilingan
# javob BARCHA FANLAR BO'YICHA JAMI — fan boshiga 20 ta EMAS.
# Matematikada 8, fizikada 7, tarixda 5 ishlagan o'quvchi
# zaxirasini tugatgan bo'ladi. Hisob `users.daily_test_count` da,
# ya'ni bitta ustunda: fan kesimi yo'q, chetlab o'tish yo'li ham yo'q.
#
# 02.09.2026 da qiymat 10 ga tushirilgan edi (sessiya 30 ta bo'lib,
# birinchi to'plam kunlik zaxirani yeb qo'yardi). Sabab yo'qoldi:
# `BEPUL_SESSIYA` endi 5 ta, ya'ni o'quvchi kun davomida to'rt marta
# qaytadi va devorga kutilmaganda urilmaydi.
KUNLIK_BEPUL = 30   # 19.12.2026: egasi qarori — bepul kunlik 30 ta   # 11.10.2026: kanallarda e'lon qilingan limit

# Bepul o'quvchining BITTA sessiyasidagi savollar soni.
#
# Kunlik chegaradan KICHIK bo'lishi shart. Ilgari sessiya 30 ta,
# kunlik chegara 20 ta edi — birinchi sessiya kunlik zaxiraning
# hammasini yeb qo'yardi va o'quvchi bitta testdan keyin devorga
# urilib, botni buzuq deb o'ylardi («bepulda 1 test, keyin boshqa
# test chiqmayapti», foydalanuvchi xabari 02.09.2026).
BEPUL_SESSIYA = 5


def _premium(user: User) -> bool:
    # Kech import: `test_engine` bu modulni ham ishlatadi (aylanma
    # importning oldini olamiz).
    from bot.services.oquv.test_engine import is_premium

    return is_premium(user)


def qolgan_savol(user: User) -> int:
    """Bugun yana nechta bepul savol qolgan (premiumga cheksiz → -1)."""
    if _premium(user):
        return -1
    return max(0, KUNLIK_BEPUL - (getattr(user, "daily_test_count", 0) or 0))


def sessiya_hajmi(user: User, toliq: int) -> int:
    """Shu sessiyada nechta savol beriladi.

    `toliq` — kurs a'zosi uchun mo'ljallangan to'liq hajm (mavzuni
    o'lchash uchun). Bepul o'quvchi undan kichik, tugatib bo'ladigan
    to'plam oladi va kun davomida bir necha marta qaytadi.

    Hech qachon 0 qaytarmaydi: chegara tugagani `chegara_tugadimi`
    bilan ALOHIDA tekshiriladi, bu yerda esa bo'sh sessiya yasalmasin.
    """
    if _premium(user):
        return toliq
    return min(BEPUL_SESSIYA, qolgan_savol(user)) or 1


def chegara_tugadimi(user: User) -> bool:
    """Bugungi bepul zaxira tugadimi (premiumda hech qachon yo'q)."""
    if _premium(user):
        return False
    return qolgan_savol(user) <= 0


def bepul_xabari(user: User, hajm: int) -> str:
    """Sessiya boshida ko'rsatiladigan qator.

    O'quvchi devorga KUTILMAGANDA urilmasin: nechta savol borligi va
    bugun yana nechtasi qolishi oldindan aytiladi.
    """
    keyin = max(0, qolgan_savol(user) - hajm)
    satr = f"🆓 Bepul mashq: <b>{hajm} ta savol</b>.\n"
    satr += (f"Bugun yana <b>{keyin} ta</b> savol qoladi.\n"
             if keyin else "Bu bugungi oxirgi to'plam.\n")
    return satr + f"Cheksiz — 💎 Bot Premium, birinchi oy {__import__('bot.services.narxlar', fromlist=['som']).som('bot_premium_birinchi_oy')} so'm: /botpremium"
