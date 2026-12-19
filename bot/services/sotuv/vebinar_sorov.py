"""Vebinar so'rovnomalari paneli: /sorovnoma fizika|tarix — admin bitta bosishda kanalga so'rovnoma chiqaradi.
So'rovnomalar oddiy (quiz emas): kanalda javob kaliti oshkor qilinmaydi, ustoz javobni jonli aytadi."""
from __future__ import annotations

import json

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.config import settings
from bot.database import SessionLocal, get_setting, set_setting

router = Router()
DARAJA = ["A+ (70 va undan yuqori)", "A (65–69,9)", "B+ (60–64,9)", "B (55–59,9)", "C+ (50–54,9)", "C (46–49,9)", "Hali bilmayman"]
SOROV = {
    "fizika": {"kanal": "@ruziyevakramfizika1", "items": [
        ("☀️ Kunduzi · qiyin bo‘lim", "Fizikada sizni eng ko‘p qaysi bo‘lim qiynaydi? Bugun 20:00 dagi vebinarda aynan shularni yechamiz 👇",
         ["Mexanika", "Molekulyar fizika va termodinamika", "Elektrostatika va o‘zgarmas tok", "Magnetizm va EM tebranishlar", "Optika", "Atom va yadro fizikasi"], True),
        ("0–3 daq · imtihonga tayyorgarlik", "24-noyabrdagi imtihonga tayyorgarligingiz qanday?",
         ["Yozildim, tayyorlanyapman", "Yozildim, lekin hali boshlamadim", "Hali yozilmadim", "Keyingi imtihonga tayyorlanyapman"], False),
        ("~19 daq · birinchi qadam", "Masala yechayotganda birinchi nima qilasiz?",
         ["Formula qidiraman", "Berilganlarni yozib chiqaman", "Chizma chizaman", "Nima sodir bo‘layotganini tushunishga harakat qilaman", "Variantlardan taxmin qilaman"], False),
        ("1-savol · optika", "1-savol. Obyektivdan ekrangacha masofa 12,4 m, fokus masofasi 0,4 m. Proyeksion apparat qanday kattalashtirish beradi? Javobingiz:",
         ["A) 25", "B) 40", "C) 30", "D) 20", "E) 24"], False),
        ("2-savol · elektrostatika", "2-savol. Kondensator qoplamalari orasiga qalinligi masofaning yarmiga teng o‘tkazuvchi plastina kiritildi. Sig‘im qanday o‘zgaradi? Javobingiz:",
         ["A) 4 marta ortadi", "B) 4 marta kamayadi", "C) o‘zgarmaydi", "D) 2 marta kamayadi", "E) 2 marta ortadi"], False),
        ("3-savol · EM tebranishlar", "3-savol. Ramka: 300 cm², 200 o‘ram, B = 15 mT, EYuK maksimal qiymati 1,5 V. Aylanish davri (ms)? 1 daqiqa — o‘zingiz yeching:",
         ["A) 656,2", "B) 122,7", "C) 477,6", "D) 376,8", "E) 200,3"], False),
        ("Savollardan keyin · yangi qadam", "«Hodisa → qonun → tenglama» usulining qaysi qadami siz uchun yangilik bo‘ldi?",
         ["Hodisani aniqlash", "To‘g‘ri qonunni tanlash", "Tenglamani tuzish", "Hammasi tanish edi"], False),
        ("32–36 daq · daraja", "Hozir o‘zingizni qaysi darajada deb bilasiz?", DARAJA, False),
        ("~50 daq · qaysi yo‘l", "24-noyabrgacha qaysi yo‘l sizga mos?",
         ["🚀 Intensiv — ustoz bilan, imtihongacha", "⭐ Oylik kurs", "📚 Qo‘llanmalar bilan mustaqil", "🤖 Hozircha bepul bot bilan"], False),
        ("Vebinardan keyin · baho", "Bugungi vebinar sizga qanchalik foydali bo‘ldi?",
         ["🔥 Juda foydali", "👍 Foydali", "🙂 O‘rtacha", "😐 Kutganimdek emas"], False),
        ("Vebinardan keyin · keyingi mavzu", "Keyingi bepul vebinarda qaysi mavzuni yechaylik?",
         ["Optika masalalari", "Elektromagnit tebranishlar", "Mexanika masalalari", "Molekulyar fizika", "Mock test tahlili"], False),
    ]},
    "tarix": {"kanal": "@karimovtarixchi", "items": [
        ("☀️ Kunduzi · qiyin qism", "Tarixda sizni eng ko‘p nima qiynaydi? Bugun 20:00 dagi vebinarda aynan shularni yechamiz 👇",
         ["Sanalar va xronologiya", "Atamalar va shaxslar", "Sabab-natija bog‘lanishlari", "Jahon tarixi", "O‘zbekiston tarixi (XX asr)", "Mustaqillik davri"], True),
        ("0–3 daq · imtihonga tayyorgarlik", "29-dekabrdagi imtihonga tayyorgarligingiz qanday?",
         ["Yozildim, tayyorlanyapman", "Yozildim, lekin hali boshlamadim", "Hali yozilmadim", "Keyingi imtihonga tayyorlanyapman"], False),
        ("~19 daq · nimaga tayanasiz", "Tarix savolini yechayotganda nimaga tayanasiz?",
         ["Sanalarni yodlayman", "Voqealar ketma-ketligini tasavvur qilaman", "Sabab va natijani bog‘layman", "Variantlardan taxmin qilaman"], False),
        ("1-savol · xronologik", "1-savol. To‘g‘ri xronologik ketma-ketlik: 1) O‘zSSR Fanlar komiteti tuzildi; 2) yakka dehqon xo‘jaliklariga barham berildi; 3) quloqlashtirish boshlandi; 4) «Yer-suv islohoti»ning 2-bosqichi. Javobingiz:",
         ["A) 4,1,3,2", "B) 4,1,2,3", "C) 1,4,3,2", "D) 1,4,2,3"], False),
        ("2-savol · atamali", "2-savol. «Turkiston komiteti, ishchi va askar deputatlari Sovetlari, Sho‘royi islomiya — Milliy Markaz» qaysi atamaga tegishli? Javobingiz:",
         ["A) Muvaqqat hukumat", "B) Uch hokimiyatchilik", "C) Jamoat xavfsizligi", "D) Delegat"], False),
        ("3-savol · mustaqillik davri", "3-savol. Islom Karimov BMT Bosh Assambleyasida ilk bor ma’ruza qilganda BMT Bosh kotibi kim edi? 1 daqiqa — o‘zingiz yeching:",
         ["A) Kofi Annan", "B) Pan Gi Mun", "C) Butros Butros-G‘oliy", "D) Antoniu Guterrish"], False),
        ("Savollardan keyin · yangi qadam", "«Sabab → voqea → natija» zanjirining qaysi qismi siz uchun yangilik bo‘ldi?",
         ["Sababni topish", "Voqeani o‘z davriga joylash", "Natijadan orqaga yurish", "Hammasi tanish edi"], False),
        ("32–36 daq · daraja", "Hozir o‘zingizni qaysi darajada deb bilasiz?", DARAJA, False),
        ("~50 daq · qaysi yo‘l", "29-dekabrgacha qaysi yo‘l sizga mos?",
         ["🚀 Intensiv — jadval bo‘yicha, 29-dekabrgacha", "⭐ Oylik kurs", "📚 Qo‘llanmalar bilan mustaqil", "🤖 Hozircha bepul bot bilan"], False),
        ("Vebinardan keyin · baho", "Bugungi vebinar sizga qanchalik foydali bo‘ldi?",
         ["🔥 Juda foydali", "👍 Foydali", "🙂 O‘rtacha", "😐 Kutganimdek emas"], False),
        ("Vebinardan keyin · keyingi mavzu", "Keyingi bepul vebinarda qaysi mavzuni yechaylik?",
         ["Mustaqillik davri", "XX asr O‘zbekiston tarixi", "Jahon tarixi", "Xronologik savollar", "Mock test tahlili"], False),
    ]},
}


async def _ruxsat(tg_id: int) -> bool:
    if int(tg_id) in settings.admin_ids_list:
        return True
    from sqlalchemy import text
    async with SessionLocal() as s:
        r = (await s.execute(text("select role from users where tg_user_id=:t"), {"t": int(tg_id)})).first()
    return bool(r and r[0] in ("admin", "mutaxassis"))


async def _kb(fan: str) -> InlineKeyboardMarkup:
    async with SessionLocal() as s:
        chiqqan = json.loads(await get_setting(s, f"sorov_chiqdi:{fan}") or "{}")
    rows = []
    for i, (label, *_r) in enumerate(SOROV[fan]["items"]):
        belgi = "✅ " if str(i) in chiqqan else ""
        rows.append([InlineKeyboardButton(text=f"{belgi}{i + 1}. {label}", callback_data=f"srv:{fan}:{i}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.message(Command("sorovnoma"))
async def cmd_sorov(message: Message, command: CommandObject):
    if not message.from_user or not await _ruxsat(message.from_user.id):
        return
    qism = (command.args or "").strip().lower().split()
    fan = qism[0] if qism else ""
    if fan in SOROV and len(qism) > 1 and qism[1] in ("sinov", "test"):
        rows = [[InlineKeyboardButton(text=f"🧪 {i + 1}. {label}", callback_data=f"srvs:{fan}:{i}")]
                for i, (label, *_r) in enumerate(SOROV[fan]["items"])]
        await message.answer(f"🧪 <b>SINOV · {fan.upper()}</b>\n\n"
                             "So‘rovnomalar faqat shu chatga chiqadi — kanalga emas, ✅ belgisi ham qo‘yilmaydi. "
                             f"Haqiqiy vebinarda <code>/sorovnoma {fan}</code> ni oching.",
                             reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
        return
    if fan not in SOROV:
        await message.reply("Yozish: /sorovnoma fizika  yoki  /sorovnoma tarix\nSinov uchun: /sorovnoma fizika sinov")
        return
    await message.answer(f"📊 <b>{fan.upper()} vebinari so‘rovnomalari</b> → {SOROV[fan]['kanal']}\n\n"
                         "Ustoz shu joyga yetganda tugmani bosing — so‘rovnoma darhol kanalga chiqadi. "
                         "Chiqqanlari ✅ bilan belgilanadi. Javob kaliti kanalda ko‘rsatilmaydi.",
                         reply_markup=await _kb(fan))


@router.callback_query(F.data.startswith("srv:"))
async def cb_sorov(callback: CallbackQuery, bot: Bot):
    if not await _ruxsat(callback.from_user.id):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    _, fan, i = callback.data.split(":")
    i = int(i)
    async with SessionLocal() as s:
        chiqqan = json.loads(await get_setting(s, f"sorov_chiqdi:{fan}") or "{}")
    if str(i) in chiqqan:
        await callback.answer("Bu so‘rovnoma allaqachon chiqqan", show_alert=True)
        return
    label, savol, variantlar, kopi = SOROV[fan]["items"][i]
    try:
        m = await bot.send_poll(SOROV[fan]["kanal"], savol, variantlar, is_anonymous=True, allows_multiple_answers=kopi)
    except Exception as e:  # noqa: BLE001
        await callback.answer(f"Chiqmadi: {str(e)[:150]}", show_alert=True)
        return
    chiqqan[str(i)] = m.message_id
    async with SessionLocal() as s:
        await set_setting(s, f"sorov_chiqdi:{fan}", json.dumps(chiqqan))
    await callback.answer("✅ Kanalga chiqdi")
    try:
        await callback.message.edit_reply_markup(reply_markup=await _kb(fan))
    except Exception:
        pass


@router.callback_query(F.data.startswith("srvs:"))
async def cb_sinov(callback: CallbackQuery, bot: Bot):
    """Sinov: so'rovnoma bosgan adminning o'z chatiga chiqadi, hech narsa qayd etilmaydi."""
    if not await _ruxsat(callback.from_user.id):
        await callback.answer("Ruxsat yo‘q", show_alert=True)
        return
    try:
        _, fan, i = callback.data.split(":")
        label, savol, variantlar, kopi = SOROV[fan]["items"][int(i)]
    except (ValueError, KeyError, IndexError):
        await callback.answer()
        return
    try:
        await bot.send_poll(callback.from_user.id, f"🧪 SINOV · {savol}"[:300], variantlar,
                            is_anonymous=False, allows_multiple_answers=kopi)
    except Exception as e:  # noqa: BLE001
        await callback.answer(f"Chiqmadi: {str(e)[:150]}", show_alert=True)
        return
    await callback.answer("🧪 Sinov so‘rovnomasi shu chatga chiqdi")
