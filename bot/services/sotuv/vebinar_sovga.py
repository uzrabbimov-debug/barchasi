"""Vebinar sovg'asi: kod so'z (HODISA — fizika, ZANJIR — tarix, XARITA — geografiya) -> qo'llanma PDF + intensiv narxi.

Qatnashchi botga kod so'zni yozadi -> bot qo'llanmalardan bittasini tanlashni taklif qiladi ->
tanlangan PDF shu chatga keladi (bot himoyasi: protect_content). Bir kishiga bitta sovg'a.

PDF fayllarni admin bir marta yuklaydi: botga PDF hujjat yuborib, izohiga
«/sovga fizika darslik» yozadi (yoki hujjatga javoban shu buyruqni yozadi).
«/sovga» — holat: qaysi PDF yuklangan, nechta odam kod yozgan va sovg'a olgan.

Narx fan bo'yicha SOVGA ichida: fizika 249 000 (odatda 599 000), tarix 349 000 (odatda 399 000). Bot faqat narxni aytadi va
@uzzehnadmin1 ga yo'naltiradi — to'lov va yozilish jarayoniga tegilmaydi.
Qaydlar app_settings da: sovga_pdf:<fan>, sovga_kod:<fan>, sovga_oldi:<fan>, sovga_parol:<fan> (JSON).
"""
from __future__ import annotations

import html
import json
import logging
import re
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.database import SessionLocal, get_setting, set_setting
from bot.services.sotuv.vebinar_sorov import _ruxsat

log = logging.getLogger(__name__)
router = Router()

ADMIN = "uzzehnadmin1"


SANA = {"geografiya": "27-noyabr", "tarix": "28-noyabr", "fizika": "29-noyabr"}
SOVGA = {
    "fizika": {"kod": "FORMULA", "muqobil": ("HODISA", "FORMULA"), "nom": "Fizika"},
    "tarix": {"kod": "ZANJIR", "nom": "Tarix"},
    "geografiya": {"kod": "XARITA", "muqobil": ("HARITA",), "nom": "Geografiya"},
}


def _slotlar(fan: str) -> list[tuple[str, str]]:
    """Premium qo'llanmalar do'koni katalogidan (bot/handlers/sotuv/qollanma.py) — har kitob alohida tugma."""
    from bot.handlers.sotuv import qollanma as Q
    f = Q.fan(fan) or {}
    return [(k["id"], "📘 " + k["nom"]) for k in f.get("kitoblar", []) if Q._asl_yol(fan, k["id"]).exists() or k.get("file_id")]

# Kirill yozuvida yozilgan kod so'zlar ham qabul qilinadi: ХОДИСА / ҲОДИСА, ЗАНЖИР
_KIRILL = str.maketrans({"Х": "H", "Ҳ": "H", "О": "O", "Д": "D", "И": "I", "С": "S",
                         "А": "A", "З": "Z", "Н": "N", "Ж": "J", "Р": "R", "Т": "T", "Ч": "CH"})
_YUKLASH_RE = re.compile(r"^/sovga(?:@\w+)?\s+(\w+)\s+(\w+)\s*$", re.IGNORECASE)


def kod_fan(matn: str | None) -> str | None:
    """Xabar to'liq kod so'zning o'zi bo'lsa — fan nomini qaytaradi."""
    if not matn or len(matn) > 40:
        return None
    toza = re.sub(r"[\W_]", "", matn.strip().upper().translate(_KIRILL))
    for fan, c in SOVGA.items():
        if toza == c["kod"] or toza in c.get("muqobil", ()):
            return fan
    return None


def _filtr(message: Message):
    if message.chat.type != "private" or not message.text or message.text.startswith("/"):
        return False
    fan = kod_fan(message.text)
    return {"sovga_fan": fan} if fan else False


async def _ol(kalit: str) -> dict:
    async with SessionLocal() as s:
        try:
            return json.loads(await get_setting(s, kalit) or "{}")
        except ValueError:
            log.warning("vebinar_sovga: %s buzuq JSON", kalit)
            return {}


async def _yoz(kalit: str, qiymat: dict) -> None:
    async with SessionLocal() as s:
        await set_setting(s, kalit, json.dumps(qiymat, ensure_ascii=False))


def _yozilish_tugma() -> list[InlineKeyboardButton]:
    return [InlineKeyboardButton(text="✍️ Intensivga yozilish", url=f"https://t.me/{ADMIN}")]

def _narx_matn(c: dict) -> str:
    fan = next(k for k, v in SOVGA.items() if v is c)
    from bot.services import narxlar as _N                  # vebinar narxi tugagan: amaldagi katalog narxi aytiladi
    n = _N.hammasi().get(f"kurs_intensiv_{fan}")
    return ((f"🚀 Intensiv — <b>{n:,} so‘m</b>.\n".replace(",", " ") if n else f"🎓 Oylik kurs — <b>{_N.som('kurs_oy', fan)} so‘m</b>.\n") +
            f"Yozilish: @{ADMIN} ga «Intensiv» deb yozing — admin tartibini aytadi.")


@router.message(_filtr)
async def kod_keldi(message: Message, sovga_fan: str):
    fan, c = sovga_fan, SOVGA[sovga_fan]
    uid = str(message.from_user.id)
    kodlar = await _ol(f"sovga_kod:{fan}")
    if uid not in kodlar:
        kodlar[uid] = datetime.utcnow().isoformat(timespec="seconds")
        await _yoz(f"sovga_kod:{fan}", kodlar)
    oldi = await _ol(f"sovga_oldi:{fan}")
    slotlar = _slotlar(fan); nomlar = dict(slotlar)
    avval = (oldi.get(uid) or {}).get("slot")
    if avval:
        await message.answer(f"🎁 Sovg‘angizni olgansiz: <b>{html.escape(nomlar.get(avval, avval))}</b>.\n"
                             f"Kitob shu chatda yuqorida turibdi.\n\n{_narx_matn(c)}",
                             reply_markup=InlineKeyboardMarkup(inline_keyboard=[_yozilish_tugma()]))
        return
    if not slotlar:
        await message.answer(f"🎁 <b>Kod so‘z qabul qilindi!</b>\n\n@{ADMIN} ga «{c['kod']}» deb yozing — "
                             f"admin qo‘llanmani yuboradi.\n\n{_narx_matn(c)}",
                             reply_markup=InlineKeyboardMarkup(inline_keyboard=[_yozilish_tugma()]))
        return
    tugmalar = [[InlineKeyboardButton(text=nom[:60], callback_data=f"svg:{fan}:{slot}")] for slot, nom in slotlar]
    tugmalar.append(_yozilish_tugma())
    await message.answer(
        f"🎁 <b>{c['nom']} vebinari sovg‘asi sizniki!</b>\n\n"
        f"Premium qo‘llanmalardan <b>bittasini</b> tanlang — shaxsiy nusxa shu yerga keladi.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=tugmalar))


@router.callback_query(F.data.startswith("svg:"))
async def tanlandi(callback: CallbackQuery):
    try:
        _, fan, slot = callback.data.split(":", 2)
        c = SOVGA[fan]
    except (ValueError, KeyError):
        await callback.answer()
        return
    uid = str(callback.from_user.id)
    nomlar = dict(_slotlar(fan))
    if slot not in nomlar:
        await callback.answer("Bu qo‘llanma hozircha tayyor emas", show_alert=True)
        return
    oldi = await _ol(f"sovga_oldi:{fan}")
    avval = (oldi.get(uid) or {}).get("slot")
    if avval:
        await callback.answer(f"Sovg‘a bitta — siz «{nomlar.get(avval, avval)[2:]}» ni olgansiz.", show_alert=True)
        return
    oldi[uid] = {"slot": slot, "at": datetime.utcnow().isoformat(timespec="seconds")}
    await _yoz(f"sovga_oldi:{fan}", oldi)
    await callback.answer("✅ Tayyorlanyapti")
    from bot.handlers.sotuv import qollanma as Q
    tg = callback.from_user
    ok = False
    try:
        async with SessionLocal() as s:
            r = await Q._q(s, "INSERT INTO qollanma_buyurtma (tg_id, ism, username, fan, kitoblar, summa, holat, manba) "
                              "VALUES (:t, :i, :n, :f, :k, 0, 'sovga', 'vebinar_sovga')",
                           t=tg.id, i=(tg.full_name or "")[:120], n=(tg.username or "")[:64], f=fan, k=json.dumps([slot]))
            await s.commit()
            b = await Q.buyurtma(s, r.lastrowid)
        if callback.message:
            await callback.message.answer(f"🎁 Sovg‘angiz tayyorlanyapti: <b>{html.escape(nomlar[slot][2:])}</b>\n"
                                          f"Shaxsiy nusxa — har betida ismingiz bilan. Bir daqiqa…")
        ok = await Q._bitta_kitob(callback.bot, b, slot)
    except Exception as e:  # noqa: BLE001
        log.exception("vebinar_sovga: kitob yuborilmadi %s/%s: %s", fan, slot, e)
    if callback.message:
        if ok:
            await callback.message.answer(f"✅ Sovg‘a yuborildi.\n\n{_narx_matn(c)}",
                                          reply_markup=InlineKeyboardMarkup(inline_keyboard=[_yozilish_tugma()]))
        else:
            await callback.message.answer(f"⚠️ Kitob hozir yuborilmadi. @{ADMIN} ga «{c['kod']}» deb yozing — admin yuboradi.")


@router.message(Command("sovga"), F.chat.type == "private")
async def sovga_buyruq(message: Message, command: CommandObject):
    if not await _ruxsat(message.from_user.id):
        return
    qatorlar = ["🎁 <b>Vebinar sovg‘alari</b> (premium qo‘llanmalardan biri)\n"]
    for fan, c in SOVGA.items():
        kodlar = await _ol(f"sovga_kod:{fan}"); oldi = await _ol(f"sovga_oldi:{fan}")
        qatorlar.append(f"<b>{c['nom']}</b> · kod <code>{c['kod']}</code> · yozganlar: {len(kodlar)} · "
                        f"sovg‘a olganlar: {len(oldi)} · kitoblar: {len(_slotlar(fan))}")
    await message.answer("\n".join(qatorlar))

