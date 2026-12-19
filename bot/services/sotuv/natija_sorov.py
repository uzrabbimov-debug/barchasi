"""Imtihon natijasi so'rovi: o'quvchi tugma bilan natijasini belgilaydi, kanalda tabriklashga rozilik beradi.

Xabarni /root/natija_sorov_send.py yuboradi (bir martalik, tasdiq bilan). Bu yerda faqat tugmalar va admin buyrug'i.
Qayd: app_settings «natija:<fan>:<sana>» = {tg_id: {"daraja", "rozilik", "ism", "at"}} (JSON).
Admin: /natijalar tarix — yig'indi va kanalda tabriklashga rozilik berganlar.
"""
from __future__ import annotations

import json
import logging
from datetime import datetime
from html import escape

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message

from bot.database import SessionLocal, get_setting, set_setting
from bot.services.sotuv.vebinar_sorov import _ruxsat

log = logging.getLogger(__name__)
router = Router()

SOROV = {"tarix": {"sana": "2026-10-27", "nom": "Tarix", "keyingi": "29-dekabr", "oqim": "9-noyabr"}}
DARAJA = ["A+", "A", "B+", "B", "C+", "C"]
ADMIN = "uzzehnadmin1"


def kalit(fan: str) -> str:
    return f"natija:{fan}:{SOROV[fan]['sana']}"


def klaviatura(fan: str) -> InlineKeyboardMarkup:
    d = [InlineKeyboardButton(text=x, callback_data=f"nat:{fan}:{x}") for x in DARAJA]
    return InlineKeyboardMarkup(inline_keyboard=[
        d[:3], d[3:],
        [InlineKeyboardButton(text="Sertifikat ololmadim", callback_data=f"nat:{fan}:yoq")],
        [InlineKeyboardButton(text="Natijani hali ko‘rmadim", callback_data=f"nat:{fan}:kut")]])


async def _ol(k: str) -> dict:
    async with SessionLocal() as s:
        try:
            return json.loads(await get_setting(s, k) or "{}")
        except ValueError:
            log.warning("natija_sorov: %s buzuq JSON", k)
            return {}


async def _yoz(k: str, v: dict) -> None:
    async with SessionLocal() as s:
        await set_setting(s, k, json.dumps(v, ensure_ascii=False))


@router.callback_query(F.data.startswith("nat:"))
async def natija_tugma(callback: CallbackQuery):
    try:
        _, fan, kod = callback.data.split(":", 2)
    except ValueError:
        await callback.answer()
        return
    if fan not in SOROV or (kod not in DARAJA and kod not in ("yoq", "kut")):
        await callback.answer()
        return
    c = SOROV[fan]
    d = await _ol(kalit(fan))
    uid = str(callback.from_user.id)
    yoz = d.get(uid, {})
    yoz.update({"daraja": kod, "ism": (callback.from_user.first_name or "")[:40],
                "at": datetime.utcnow().isoformat(timespec="seconds")})
    d[uid] = yoz
    await _yoz(kalit(fan), d)
    await callback.answer("Qayd etildi ✅")
    if not callback.message:
        return
    if kod in DARAJA:
        await callback.message.answer(
            f"🎉 Tabriklaymiz — <b>{kod}</b>! Mehnatingiz zoe ketmadi.\n\n"
            "Ruxsat bersangiz, natijangizni kanalda boshqa o‘quvchilarga namuna qilib tabriklaymiz. Qanday qilaylik?",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Ismim bilan tabriklang", callback_data=f"natr:{fan}:ism")],
                [InlineKeyboardButton(text="Ismsiz, faqat natija", callback_data=f"natr:{fan}:ismsiz")],
                [InlineKeyboardButton(text="Kanalda kerak emas", callback_data=f"natr:{fan}:yoq")]]))
    elif kod == "yoq":
        await callback.message.answer(
            "Rahmat, ochiq yozganingiz uchun. Bu oxiri emas: "
            f"{c['keyingi']}da yana imkoniyat bor. Intensiv jadval bo‘yicha davom etmoqda, o‘tgan darslar yozuvi botda.\n\n"
            f"Qaysi bo‘limlar qiyin bo‘lganini @{ADMIN} ga yozsangiz, keyingi tayyorgarlikni shunga qarab moslaymiz.")
    else:
        await callback.message.answer("Rahmat! Natija chiqqach, yuqoridagi tugmalardan birini bosing — xabar o‘chmaydi.")


@router.callback_query(F.data.startswith("natr:"))
async def rozilik_tugma(callback: CallbackQuery):
    try:
        _, fan, r = callback.data.split(":", 2)
    except ValueError:
        await callback.answer()
        return
    if fan not in SOROV or r not in ("ism", "ismsiz", "yoq"):
        await callback.answer()
        return
    d = await _ol(kalit(fan))
    uid = str(callback.from_user.id)
    if uid not in d:
        await callback.answer()
        return
    d[uid]["rozilik"] = r
    await _yoz(kalit(fan), d)
    await callback.answer("Qayd etildi ✅")
    if not callback.message:
        return
    if r == "yoq":
        await callback.message.answer("Tushunarli — natijangiz kanalda e’lon qilinmaydi. Yana bir bor tabriklaymiz!")
    else:
        await callback.message.answer(
            "Rahmat! Bir-ikki gapda fikringizni yozib qoldirsangiz — kurs va bot sizga nima berdi — postga qo‘shamiz. "
            f"Fikringizni @{ADMIN} ga yuboring.")


@router.message(Command("natijalar"), F.chat.type == "private")
async def natijalar(message: Message, command: CommandObject):
    if not await _ruxsat(message.from_user.id):
        return
    fan = (command.args or "tarix").strip().lower()
    if fan not in SOROV:
        await message.reply("Yozish: /natijalar tarix")
        return
    d = await _ol(kalit(fan))
    hisob = {x: 0 for x in DARAJA + ["yoq", "kut"]}
    ismli, ismsiz = [], []
    for v in d.values():
        hisob[v.get("daraja", "kut")] = hisob.get(v.get("daraja", "kut"), 0) + 1
        if v.get("daraja") in DARAJA and v.get("rozilik") == "ism":
            ismli.append(f"• {escape(v.get('ism') or '—')} — {v['daraja']}")
        elif v.get("daraja") in DARAJA and v.get("rozilik") == "ismsiz":
            ismsiz.append(v["daraja"])
    L = [f"📋 <b>{SOROV[fan]['nom']} · {SOROV[fan]['sana']} imtihoni natijalari</b>", f"Javob berganlar: {len(d)}", ""]
    L += [f"{x}: {hisob[x]}" for x in DARAJA if hisob[x]]
    L += [f"Sertifikat ololmadi: {hisob['yoq']}", f"Hali bilmaydi: {hisob['kut']}"]
    if ismli:
        L += ["", "✅ <b>Kanalda ismi bilan tabriklashga rozi:</b>"] + ismli
    if ismsiz:
        L += ["", "▫️ Ismsiz tabriklashga rozi: " + ", ".join(ismsiz)]
    await message.answer("\n".join(L))
