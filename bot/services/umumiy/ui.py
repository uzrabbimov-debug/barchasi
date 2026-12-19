"""UI yordamchilari — zamonaviy, jonli ko'rinish uchun.

Progress bar, daraja (level), jonli maqtov va combo matnlari.
Bularning hammasi sof matn — Telegram HTML bilan ishlaydi, qo'shimcha kutubxona kerak emas.
"""
import random


# ==================== DARAJALAR (LEVELS) ====================

# (eng kam Zehan Coin, emoji, nom) — kamayuvchi tartibda tekshiriladi
LEVELS = [
    (7000, "👑", "Legenda"),
    (3500, "💎", "Usta"),
    (1500, "🥇", "Bilimdon"),
    (500, "🥈", "Harakatchan"),
    (0, "🥉", "Yangi boshlovchi"),
]


def level_for_xp(xp: int) -> dict:
    """XP bo'yicha daraja + keyingi darajagacha progress.

    Returns: {emoji, name, floor, next_floor, in_level, level_span, is_max}
    """
    xp = max(0, int(xp or 0))
    for i, (floor, emoji, name) in enumerate(LEVELS):
        if xp >= floor:
            # LEVELS kamayuvchi — keyingi (yuqori) daraja oldingi indeksда
            is_max = (i == 0)
            next_floor = floor if is_max else LEVELS[i - 1][0]
            span = max(1, next_floor - floor)
            return {
                "emoji": emoji,
                "name": name,
                "floor": floor,
                "next_floor": next_floor,
                "in_level": xp - floor,
                "level_span": span,
                "is_max": is_max,
            }
    # bu yerga yetmaydi
    return {"emoji": "🥉", "name": "Yangi boshlovchi", "floor": 0,
            "next_floor": 500, "in_level": xp, "level_span": 500, "is_max": False}


# ==================== PROGRESS BAR ====================

def progress_bar(value: int, total: int, width: int = 10) -> str:
    """Vizual progress bar: ▰▰▰▰▰▱▱▱▱▱"""
    total = max(1, total)
    ratio = min(1.0, max(0.0, value / total))
    filled = round(ratio * width)
    return "▰" * filled + "▱" * (width - filled)


def percent_bar(percent: int, width: int = 10) -> str:
    """Foiz bo'yicha bar (0-100)."""
    return progress_bar(percent, 100, width)


def streak_flames(days: int, cap: int = 7) -> str:
    """Streak — olov emojilar (cap gacha), keyin raqam."""
    days = max(0, int(days or 0))
    if days == 0:
        return "—"
    flames = "🔥" * min(days, cap)
    return f"{flames} {days} kun"


def level_block(xp: int) -> str:
    """Daraja + Zehan Coin progress bari (start/profil uchun tayyor blok)."""
    lv = level_for_xp(xp)
    xp = max(0, int(xp or 0))
    son = lambda n: f"{n:,}".replace(",", " ")  # 1 641 — o'qish oson
    if lv["is_max"]:
        return f"{lv['emoji']} <b>{lv['name']}</b> · 💎 {son(xp)} Zehan Coin (eng yuqori daraja!)"
    bar = progress_bar(lv["in_level"], lv["level_span"])
    return (f"{lv['emoji']} <b>{lv['name']}</b>  {bar}\n"
            f"💎 {son(xp)} Zehan Coin · keyingi darajagacha {son(lv['next_floor'] - xp)} Zehan Coin")


# ==================== JONLI MAQTOV (varied feedback) ====================

PRAISE_CORRECT = [
    "Zo'r! 🔥", "Aniq! 🎯", "Olov! 🔥", "Barakalla! 👏",
    "Ajoyib! ✨", "Mana bu boshqa gap! 🚀", "Aniq topdingiz! 💪", "Zo'r ketyapsiz! ⭐",
]

ENCOURAGE_WRONG = [
    "Hechqisi yo'q, o'rganamiz 💪", "Zarari yo'q — qaraylik 👇",
    "Mayli, keyingisida! 📚", "Bu ham tajriba — yechimga qara 👀",
]


def praise() -> str:
    """Tasodifiy to'g'ri-javob maqtovi (har safar har xil)."""
    return random.choice(PRAISE_CORRECT)


def encourage() -> str:
    """Tasodifiy yumshoq dalda (noto'g'ri javobда)."""
    return random.choice(ENCOURAGE_WRONG)


def combo_line(combo: int) -> str:
    """Ketma-ket to'g'ri javoblar uchun combo matni (3+ dan boshlab)."""
    if combo >= 10:
        return f"\n🔥🔥🔥 <b>COMBO x{combo}!</b> To'xtovsiz!"
    if combo >= 5:
        return f"\n🔥🔥 <b>COMBO x{combo}!</b> Zo'r ketyapsiz!"
    if combo >= 3:
        return f"\n🔥 <b>COMBO x{combo}!</b>"
    return ""


# ---------------------------------------------------------------------------
# Premium taklifi — bitta joyda
# ---------------------------------------------------------------------------
# Yechim, tahlil va video darslar kurs a'zolariga ochiq. Bepul odam ularga
# tegib ko'rganda dashnom emas, iliq taklif ko'rishi kerak: nima
# olayotgani va kim bilan gaplashishi aniq yozilsin.

async def boshqa_fan_ogohi(session, user) -> str:
    """Obunasi bor, lekin BOSHQA fanga — shuni ochiq aytadi.

    Bunisiz o'quvchi «men obuna oldim-ku, nega yopiq» deb adminga
    yozadi. Obuna 05.09.2026 dan fanga bog'langan, ya'ni bu holat
    endi muntazam uchraydi: sabab ko'rinib tursin.
    """
    from datetime import datetime

    from sqlalchemy import select

    from bot.database import Subject

    fan_id = getattr(user, "premium_subject_id", None)
    muddat = getattr(user, "premium_until", None)
    if not fan_id or not (muddat and muddat > datetime.utcnow()):
        return ""
    hozirgi = getattr(user, "current_subject_id", None)
    if hozirgi and int(hozirgi) == int(fan_id):
        return ""

    nom = (await session.execute(
        select(Subject.name_uz_lat).where(Subject.id == int(fan_id)))).scalar()
    if not nom:
        return ""
    return (f"\n\nℹ️ Obunangiz <b>{nom}</b> faniga ochilgan. "
            f"O'sha fanga qaytish uchun «🔄 Fan» tugmasini bosing.")


def premium_taklifi(nima: str = "Bu bo'lim", fan=None) -> str:
    """Qulflangan bo'limga tushganda ko'rinadigan matn.

    `fan` berilsa taklif shu fanning tilida yoziladi (tarixchiga vaqt
    chizig'i, fizikachiga formulalar xaritasi) — bir xil quruq ro'yxat
    hammaga birdek tegmaydi.
    """
    from bot import matnlar
    from bot.config import settings
    from bot.services import tarif

    kunlik = getattr(tarif, "KUNLIK_BEPUL", 10)
    return (
        f"{matnlar.qulf(nima, fan)}\n\n"
        f"Narx va tafsilot: @{settings.ADMIN_USERNAME}\n"
        f"<i>Bepul rejimda kuniga {kunlik} ta test ishlashda davom etasiz.</i>"
    )


def premium_tugmalari():
    """Taklif ostidagi tugmalar: admin bilan aloqa va kurs haqida."""
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

    from bot.config import settings

    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Adminga yozish",
                              url=f"https://t.me/{settings.ADMIN_USERNAME}")],
        [InlineKeyboardButton(text="🎓 Kurs haqida", callback_data="course:info")],
    ])


def brend() -> str:
    """Xabar ostidagi brend qatori.

    Bitta joyda turadi: nom yoki manzil o'zgarsa hamma xabar bir vaqtda
    yangilanadi va turli joyda turlicha yozilib qolmaydi.
    """
    from bot.config import settings

    return (f"<i>{settings.BRAND_NAME} · {settings.BRAND_SITE} · "
            f"@{settings.BRAND_BOT_USERNAME}</i>")


def qisqart(matn: str, uzunlik: int, belgi: str = "…") -> str:
    """Matnni kesadi va kesilganini KO'RSATADI.

    Muammo. Kod bo'ylab `nom[:60]` ko'rinishidagi kesishlar tarqoq
    edi. Ular so'z o'rtasidan kesardi va hech qanday belgi
    qo'ymasdi: tugmada «Tub ko'paytuvchilarga ajratish, EKUB va E»
    turardi va o'quvchi buni bazadagi buzuq yozuv deb o'ylardi.

    Bu yerda ikki qoida bor:
      • kesilgan joyga «…» qo'yiladi — matn davom etishi bilinsin;
      • imkon bo'lsa SO'Z chegarasidan kesiladi, harf o'rtasidan emas.

    Chegara belgining o'ziga ham tegishli: natija hech qachon
    `uzunlik` dan oshmaydi (Telegram tugma matni cheklangan).
    """
    matn = (matn or "").strip()
    if uzunlik <= 0:
        return ""
    if len(matn) <= uzunlik:
        return matn
    if uzunlik <= len(belgi):
        return matn[:uzunlik]

    kesim = matn[:uzunlik - len(belgi)].rstrip()
    # So'z o'rtasida qolgan bo'lsak, oxirgi to'liq so'zgacha qaytamiz —
    # lekin matnning yarmidan ko'pini yo'qotmasak.
    bosh_joy = kesim.rfind(" ")
    if bosh_joy >= len(kesim) // 2:
        kesim = kesim[:bosh_joy].rstrip()
    return kesim + belgi
