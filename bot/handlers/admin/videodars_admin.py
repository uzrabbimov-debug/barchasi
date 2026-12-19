# -*- coding: utf-8 -*-
"""Admin: qisqa video dars yasash (API'siz shablonlar).

  🎞 Video dars yasash  (yoki /videodars) → fan → mavzu → bot 48 soniyalik
  vertikal video (720x1280) yasab yuboradi.

Video tayyor shablondan kod bilan chiziladi — AI yoki tashqi API yo'q.
Render alohida jarayonda (`nice`) ishlaydi, bot javob berishda davom etadi.
Bir vaqtda faqat bitta render — server yuklanib qolmasin.

Kesh: tayyor video `data/videodars/<kod>.mp4` da saqlanadi va Telegram
`file_id` si eslab qolinadi — ikkinchi so'rov darhol yuboriladi. Shablon
kodi o'zgarsa (fayl vaqti yangilansa), video qayta yasaladi.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import sys
import time

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (CallbackQuery, FSInputFile, InlineKeyboardButton, InlineKeyboardMarkup,
                           Message)

from bot.database import User
from bot.services import rollar

log = logging.getLogger(__name__)
router = Router()

TUGMA = "🎞 Video dars yasash"
ILDIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
KESH = os.path.join(ILDIZ, "data", "videodars")
FID = os.path.join(KESH, "file_id.json")
_qulf = asyncio.Lock()
FAN_NOMI = {"fizika": "⚡ Fizika", "matematika": "📐 Matematika"}


def _huquq(user: User) -> bool:
    return rollar.admin_mi(user) or rollar.video_yuklay_oladi(user)


def _vd():
    from bot.services import videodars
    return videodars


def _versiya() -> str:
    """Shablon fayllarining eng so'nggi o'zgarish vaqti — kesh kaliti."""
    d = os.path.dirname(_vd().__file__)
    return str(int(max(os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d) if f.endswith(".py"))))


def _fid_ol() -> dict:
    try:
        with open(FID, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _fid_yoz(data: dict) -> None:
    os.makedirs(KESH, exist_ok=True)
    tmp = FID + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, FID)


def _fan_kb() -> InlineKeyboardMarkup:
    vd = _vd()
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{FAN_NOMI[f]} ({len(k)} ta)", callback_data=f"vdars:fan:{f}")]
        for f, k in vd.FANLAR.items()])


async def _menyu(message: Message, user: User):
    if not _huquq(user):
        return
    await message.answer(
        "🎞 <b>Qisqa video dars</b>\n"
        "Bot tayyor shablondan 48 soniyalik vertikal video yasaydi "
        "(Telegram, Reels, Shorts uchun). AI ishlatilmaydi.\n\nFanni tanlang 👇",
        reply_markup=_fan_kb())


@router.message(Command("videodars"))
async def cmd_videodars(message: Message, user: User):
    await _menyu(message, user)


@router.message(F.text == TUGMA)
async def btn_videodars(message: Message, user: User):
    await _menyu(message, user)


@router.callback_query(F.data.startswith("vdars:fan:"))
async def cb_fan(callback: CallbackQuery, user: User):
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    vd = _vd()
    fan = callback.data.split(":")[2]
    kodlar = vd.FANLAR.get(fan, [])
    fids = _fid_ol()
    ver = _versiya()
    rows = []
    for k in kodlar:
        sh = vd.SHABLONLAR[k]
        tayyor = "✅ " if fids.get(k, {}).get("v") == ver else ""
        nom = sh.nom.capitalize() if sh.nom.isupper() else sh.nom
        rows.append([InlineKeyboardButton(text=f"{tayyor}{nom}", callback_data=f"vdars:sh:{k}")])
    rows.append([InlineKeyboardButton(text="⬅️ Fanlar", callback_data="vdars:fanlar")])
    await callback.message.edit_text(
        f"{FAN_NOMI.get(fan, fan)} — <b>mavzuni tanlang</b>\n"
        "<i>✅ — tayyor, darhol yuboriladi. Qolganlari ~2–3 daqiqada yasaladi.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))
    await callback.answer()


@router.callback_query(F.data == "vdars:fanlar")
async def cb_fanlar(callback: CallbackQuery, user: User):
    if not _huquq(user):
        return
    await callback.message.edit_text("🎞 <b>Qisqa video dars</b>\nFanni tanlang 👇", reply_markup=_fan_kb())
    await callback.answer()


def _caption(sh) -> str:
    teg = "#fizika" if sh.fan == "FIZIKA" else "#matematika"
    nom = sh.nom.capitalize() if sh.nom.isupper() else sh.nom
    return (f"🎬 <b>{nom}</b> — qisqa video dars\n"
            f"<i>{sh.tavsif}</i>\n\n6 bosqich · 48 soniya · {teg}\n🤖 @uzzehn_bot")


@router.callback_query(F.data.startswith("vdars:sh:"))
async def cb_shablon(callback: CallbackQuery, user: User):
    if not _huquq(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    vd = _vd()
    kod = callback.data.split(":")[2]
    sh = vd.SHABLONLAR.get(kod)
    if not sh:
        await callback.answer("Topilmadi", show_alert=True)
        return
    ver = _versiya()
    fids = _fid_ol()
    rec = fids.get(kod)
    if rec and rec.get("v") == ver and rec.get("fid"):
        await callback.answer("Yuborilmoqda…")
        try:
            await callback.message.answer_video(rec["fid"], caption=_caption(sh), width=720, height=1280,
                                                supports_streaming=True)
            return
        except Exception as e:  # file_id eskirgan bo'lsa — qayta yuklaymiz
            log.warning("videodars file_id ishlamadi: %s", e)

    if _qulf.locked():
        await callback.answer("Hozir boshqa video yasalyapti — 1–2 daqiqadan so'ng urinib ko'ring.",
                              show_alert=True)
        return
    await callback.answer("Boshlandi")
    holat = await callback.message.answer(f"⏳ <b>{sh.nom}</b> yasalmoqda… (~2–3 daqiqa)")
    os.makedirs(KESH, exist_ok=True)
    out = os.path.join(KESH, f"{kod}.mp4")
    async with _qulf:
        t0 = time.time()
        try:
            mp4_ok = os.path.exists(out) and os.path.getmtime(out) >= float(ver)
            if not mp4_ok:
                tmp = out + ".tmp.mp4"
                proc = await asyncio.create_subprocess_exec(
                    "nice", "-n", "10", sys.executable, "-m", "bot.services.videodars.cli", kod, tmp,
                    cwd=ILDIZ, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
                try:
                    _, err = await asyncio.wait_for(proc.communicate(), timeout=600)
                except asyncio.TimeoutError:
                    proc.kill()
                    raise RuntimeError("render 10 daqiqadan oshdi")
                if proc.returncode != 0 or not os.path.exists(tmp):
                    raise RuntimeError((err or b"").decode("utf-8", "ignore")[-300:] or "render xatosi")
                os.replace(tmp, out)
            msg = await callback.message.answer_video(
                FSInputFile(out, filename=f"{kod}.mp4"), caption=_caption(sh), width=720, height=1280,
                duration=48, supports_streaming=True)
            fids = _fid_ol()
            fids[kod] = {"v": ver, "fid": msg.video.file_id if msg.video else None}
            _fid_yoz(fids)
            try:
                await holat.delete()
            except Exception:
                pass
            log.info("videodars %s tayyor: %.0f s", kod, time.time() - t0)
        except Exception as e:
            log.exception("videodars xatosi")
            await holat.edit_text(f"⚠️ Video yasalmadi: <code>{str(e)[:200]}</code>")
