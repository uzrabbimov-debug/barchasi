# -*- coding: utf-8 -*-
"""Mavzu topshirig'i: ustoz bot orqali mavzuning video darsi, qo'llanmasi va testini
kurs (fokus) guruhiga topshiriq qilib yuboradi.  (12.12.2026)

    /vazifa  — mutaxassis (o'z fani) yoki admin (fanni tanlaydi)

Oqim: bo'lim → mavzu → muddat → izoh (ixtiyoriy) → ustozga ko'rinish
      → ✅ hozir | 🌅 07:30 | ❌ bekor.
Guruhga: topshiriq matni + «📝 Testni ishlash» tugmasi, video dars, qo'llanma PDF.
Muddat tugagach guruhga «kim bajardi» hisoboti (faqat ismlar) chiqadi.
Holat `settings` jadvalida: mtp:<tid> (JSON), mtp_faol (ro'yxat).
"""
from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from html import escape as _h

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, FSInputFile, InlineKeyboardButton as KB,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import text

from bot.database import SessionLocal, get_setting, set_setting
from bot.services.sotuv.topshiriq import FAN, _xodim, guruhlar

log = logging.getLogger(__name__)
router = Router(name="mavzu_topshiriq")

BET = 8
BOT_USER = "uzzehn_bot"
TZ = timedelta(hours=5)


class MTP(StatesGroup):
    izoh = State()


def _kb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _hozir() -> datetime:          # Toshkent vaqti (naive)
    return datetime.utcnow() + TZ


async def _faol(session) -> list[str]:
    return json.loads(await get_setting(session, "mtp_faol") or "[]")


async def _saqla(session, tid: str, d: dict) -> None:
    await set_setting(session, f"mtp:{tid}", json.dumps(d, ensure_ascii=False))


async def _ol(session, tid: str) -> dict | None:
    raw = await get_setting(session, f"mtp:{tid}")
    return json.loads(raw) if raw else None


# ───────────────────────── boshlash ─────────────────────────
@router.message(Command("vazifa"))
async def cmd(message: Message, state: FSMContext):
    if not message.from_user or message.chat.type != "private":
        return
    await state.clear()
    async with SessionLocal() as session:
        r, ruxsat = await _xodim(session, message.from_user.id)
    if not ruxsat:
        return
    sid = r[2] if r else None
    if sid:
        await _bolimlar(message, sid, 0, yangi=True)
        return
    q = [[KB(text=n, callback_data=f"mtp:f:{s}")] for s, n in FAN.items() if s != 3]
    await message.answer("📤 <b>Mavzu topshirig‘i</b>\nQaysi fan?", reply_markup=_kb(q))


async def _ruxsat(cb: CallbackQuery) -> bool:
    async with SessionLocal() as session:
        _, ok = await _xodim(session, cb.from_user.id)
    if not ok:
        await cb.answer("Ruxsat yo‘q", show_alert=True)
    return ok


async def _bolimlar(msg: Message, sid: int, page: int, yangi: bool = False):
    async with SessionLocal() as session:
        rows = (await session.execute(text(
            "select section_no, min(section), count(*) from topics where subject_id=:s "
            "and section is not null group by section_no order by section_no"), {"s": sid})).all()
    qism = rows[page * BET:(page + 1) * BET]
    q = [[KB(text=f"{(sec or '—')[:45]} · {n}", callback_data=f"mtp:b:{sid}:{no}:0")] for no, sec, n in qism]
    nav = []
    if page:
        nav.append(KB(text="⬅️", callback_data=f"mtp:s:{sid}:{page - 1}"))
    if (page + 1) * BET < len(rows):
        nav.append(KB(text="➡️", callback_data=f"mtp:s:{sid}:{page + 1}"))
    if nav:
        q.append(nav)
    matn = f"📤 <b>{FAN.get(sid, 'Fan')} · mavzu topshirig‘i</b>\nBo‘limni tanlang:"
    if yangi:
        await msg.answer(matn, reply_markup=_kb(q))
    else:
        await msg.edit_text(matn, reply_markup=_kb(q))


async def _mavzular(msg: Message, sid: int, no: int, page: int):
    async with SessionLocal() as session:
        rows = (await session.execute(text(
            """select t.id, t."order", t.name_uz_lat,
                      (select count(*) from lessons l where l.topic_id=t.id and l.is_published=1
                         and (l.tg_message_id is not null or l.tg_file_id is not null)),
                      (select count(*) from tests x where x.topic_id=t.id and x.is_published=1)
               from topics t where t.subject_id=:s and t.section_no=:n order by t."order", t.id"""),
            {"s": sid, "n": no})).all()
    qism = rows[page * BET:(page + 1) * BET]
    q = [[KB(text=f"{'🎬' if v else '▫️'} {o}. {(n or '')[:38]} · {k} test",
             callback_data=f"mtp:t:{tid}")] for tid, o, n, v, k in qism]
    nav = []
    if page:
        nav.append(KB(text="⬅️", callback_data=f"mtp:b:{sid}:{no}:{page - 1}"))
    if (page + 1) * BET < len(rows):
        nav.append(KB(text="➡️", callback_data=f"mtp:b:{sid}:{no}:{page + 1}"))
    if nav:
        q.append(nav)
    q.append([KB(text="⬅️ Bo‘limlar", callback_data=f"mtp:s:{sid}:0")])
    await msg.edit_text("Mavzuni tanlang (🎬 — video darsi bor):", reply_markup=_kb(q))


MUDDAT = {"b": "Bugun 21:00", "e": "Ertaga 21:00", "2": "2 kundan keyin 21:00", "0": "Muddatsiz"}


def _muddat(kod: str) -> str | None:
    if kod == "0":
        return None
    h = _hozir()
    kun = {"b": 0, "e": 1, "2": 2}[kod]
    m = datetime(h.year, h.month, h.day, 21, 0) + timedelta(days=kun)
    if m <= h:
        m += timedelta(days=1)
    return m.isoformat(timespec="minutes")


@router.callback_query(F.data.startswith("mtp:"))
async def cb(callback: CallbackQuery, state: FSMContext, bot: Bot):
    p = callback.data.split(":")
    act = p[1]
    if act == "x":
        await callback.answer()
        return
    if not await _ruxsat(callback):
        return
    if act == "f":
        await callback.answer()
        await _bolimlar(callback.message, int(p[2]), 0)
    elif act == "s":
        await callback.answer()
        await _bolimlar(callback.message, int(p[2]), int(p[3]))
    elif act == "b":
        await callback.answer()
        await _mavzular(callback.message, int(p[2]), int(p[3]), int(p[4]))
    elif act == "t":
        await callback.answer()
        q = []
        for k, v in MUDDAT.items():
            m = _muddat(k)
            yorliq = f"{v.split()[0]} · {datetime.fromisoformat(m):%d.%m %H:%M}" if m else v
            q.append([KB(text=yorliq, callback_data=f"mtp:d:{p[2]}:{k}")])
        await callback.message.edit_text("⏳ Topshiriq muddati?", reply_markup=_kb(q))
    elif act == "d":
        await callback.answer()
        await state.set_state(MTP.izoh)
        await state.update_data(topic_id=int(p[2]), muddat=_muddat(p[3]))
        await callback.message.edit_text(
            "✍️ O‘quvchilarga izohingizni yozing (masalan: «Videoni oxirigacha ko‘ring, 3-misolga e’tibor bering»).",
            reply_markup=_kb([[KB(text="⏭ Izohsiz davom etish", callback_data="mtp:iz")]]))
    elif act == "iz":
        await callback.answer()
        await _korinish(callback.message, callback.from_user.id, state, "", bot)
    elif act in ("now", "am", "no"):
        await _qaror(callback, bot, act, p[2])


@router.message(MTP.izoh, F.text)
async def izoh(message: Message, state: FSMContext, bot: Bot):
    await _korinish(message, message.from_user.id, state, message.text.strip()[:600], bot)


# ───────────────────────── tarkib ─────────────────────────
async def _tarkib(session, topic_id: int) -> dict:
    t = (await session.execute(text(
        "select t.id, t.name_uz_lat, t.subject_id, t.section from topics t where t.id=:i"), {"i": topic_id})).first()
    v = (await session.execute(text(
        """select tg_channel_id, tg_message_id, tg_file_id from lessons where topic_id=:i and is_published=1
           and (tg_message_id is not null or tg_file_id is not null) order by "order", id limit 1"""),
        {"i": topic_id})).first()
    k = (await session.execute(text(
        "select count(*) from tests where topic_id=:i and is_published=1"), {"i": topic_id})).scalar() or 0
    pdf = []
    try:
        from bot.services import nazariya_pdf as npdf
        qismlar = await npdf.mavzu_qismlari(session, topic_id)
        pdf = [str(f) for _, f in qismlar][:2]
    except Exception:  # noqa: BLE001
        log.exception("qo'llanma topilmadi %s", topic_id)
    return {"nomi": t[1], "sid": t[2], "bolim": t[3] or "",
            "video": list(v) if v else None, "test": int(k), "pdf": pdf}


def _matn(d: dict) -> str:
    q = [f"📌 <b>{FAN.get(d['sid'], 'Fan').upper()} · TOPSHIRIQ</b>"
         + (f" — {_h(d['ustoz'])} ustozdan" if d.get("ustoz") else ""), "",
         f"📖 Mavzu: <b>{_h(d['nomi'])}</b>"]
    if d.get("bolim"):
        q.append(f"<i>{_h(d['bolim'])}</i>")
    q.append("")
    ish = []
    if d.get("video"):
        ish.append("🎬 video darsni oxirigacha ko‘ring")
    if d.get("pdf"):
        ish.append("📘 qo‘llanmani o‘qing")
    if d.get("test"):
        ish.append(f"📝 botda mavzu testini ishlang (bazada {d['test']} ta savol)")
    q += [f"{i}. {s}" for i, s in enumerate(ish, 1)]
    if d.get("izoh"):
        q += ["", f"💬 <i>{_h(d['izoh'])}</i>"]
    if d.get("muddat"):
        m = datetime.fromisoformat(d["muddat"])
        q += ["", f"⏳ Muddat: <b>{m:%d.%m} soat {m:%H:%M}</b> gacha. Shundan keyin kim bajarganini shu guruhda e’lon qilamiz."]
    return "\n".join(q)


def _test_kb(d: dict) -> InlineKeyboardMarkup | None:
    if not d.get("test"):
        return None
    return _kb([[KB(text="📝 Testni ishlash", url=f"https://t.me/{BOT_USER}?start=mavzu_{d['topic_id']}_tsh")]])


async def _jonat(bot: Bot, chat_id: int, d: dict) -> None:
    await bot.send_message(chat_id, _matn(d), reply_markup=_test_kb(d), disable_web_page_preview=True)
    v = d.get("video")
    if v:
        try:
            if v[0] and v[1]:
                await bot.copy_message(chat_id, v[0], v[1])
            elif v[2]:
                await bot.send_video(chat_id, v[2])
        except Exception as e:  # noqa: BLE001
            log.warning("video yuborilmadi %s: %s", chat_id, e)
    for f in d.get("pdf") or []:
        try:
            await bot.send_document(chat_id, FSInputFile(f, filename=d['nomi'][:50].translate(str.maketrans({"‘": "'", "’": "'", "ʻ": "'", "ʼ": "'"})) + ".pdf"),
                                    caption=f"📘 Qo‘llanma · {_h(d['nomi'][:80])}")
        except Exception as e:  # noqa: BLE001
            log.warning("qo'llanma yuborilmadi %s: %s", chat_id, e)


async def _korinish(msg: Message, tg_id: int, state: FSMContext, izoh_matn: str, bot: Bot):
    data = await state.get_data()
    await state.clear()
    if not data.get("topic_id"):
        await msg.answer("Topshiriq eskirdi. /vazifa dan qayta boshlang.")
        return
    async with SessionLocal() as session:
        r, _ = await _xodim(session, tg_id)
        d = await _tarkib(session, data["topic_id"])
        gr = await guruhlar(session, d["sid"])
        tid = str(int(time.time() * 1000))[-10:]
        d.update({"topic_id": data["topic_id"], "muddat": data.get("muddat"), "izoh": izoh_matn,
                  "ustoz": (r[3] or "") if r else "", "by": tg_id, "holat": "kutmoqda", "guruhlar": gr})
        await _saqla(session, tid, d)
    if not gr:
        await msg.answer(f"⚠️ {FAN.get(d['sid'])} uchun kurs guruhi ulanmagan (/kursguruh).")
        return
    await msg.answer("👇 <b>Guruhga shunday boradi:</b>")
    await _jonat(bot, tg_id, d)
    yoq = []
    if not d.get("video"):
        yoq.append("video dars")
    if not d.get("pdf"):
        yoq.append("qo‘llanma")
    ogoh = f"\n⚠️ Bu mavzuda {' va '.join(yoq)} yo‘q — faqat bor narsasi yuboriladi." if yoq else ""
    await msg.answer(f"— — —\n{len(gr)} ta guruhga yuborilsinmi?{ogoh}", reply_markup=_kb([
        [KB(text="✅ Hozir yuborish", callback_data=f"mtp:now:{tid}")],
        [KB(text="🌅 Ertalab 07:30 da", callback_data=f"mtp:am:{tid}")],
        [KB(text="❌ Bekor qilish", callback_data=f"mtp:no:{tid}")]]))


async def _yubor(bot: Bot, tid: str, d: dict) -> int:
    n = 0
    for g in d.get("guruhlar") or []:
        try:
            await _jonat(bot, g, d)
            n += 1
        except Exception as e:  # noqa: BLE001
            log.warning("topshiriq yuborilmadi %s: %s", g, e)
        await asyncio.sleep(1)
    d["holat"] = "yuborildi"
    d["yuborildi"] = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    async with SessionLocal() as session:
        await _saqla(session, tid, d)
        if d.get("muddat"):
            f = await _faol(session)
            f.append(tid)
            await set_setting(session, "mtp_faol", json.dumps(f))
    return n


async def _qaror(callback: CallbackQuery, bot: Bot, act: str, tid: str):
    async with SessionLocal() as session:
        d = await _ol(session, tid)
        if not d or d.get("holat") != "kutmoqda":
            await callback.answer("Allaqachon hal qilingan", show_alert=True)
            return
        if act == "no":
            d["holat"] = "bekor"
        elif act == "am":
            h = _hozir()
            nishon = datetime(h.year, h.month, h.day, 7, 30)
            if h >= nishon:
                nishon += timedelta(days=1)
            d["holat"], d["vaqt"] = "ertalab", nishon.isoformat(timespec="minutes")
            f = await _faol(session)
            f.append(tid)
            await set_setting(session, "mtp_faol", json.dumps(f))
        await _saqla(session, tid, d)
    if act == "now":
        await callback.answer("Yuborilmoqda…")
        n = await _yubor(bot, tid, d)
        izoh = f"✅ {n} ta guruhga yuborildi"
    else:
        izoh = "🌅 Ertalab 07:30 da yuboriladi" if act == "am" else "❌ Bekor qilindi"
        await callback.answer(izoh)
    try:
        await callback.message.edit_reply_markup(reply_markup=_kb([[KB(text=izoh, callback_data="mtp:x")]]))
    except Exception:  # noqa: BLE001
        pass


# ───────────────────────── hisobot ─────────────────────────
async def _hisobot(bot: Bot, d: dict) -> None:
    async with SessionLocal() as session:
        rows = (await session.execute(text(
            """select u.first_name, 100.0*sum(a.is_correct)/count(*), count(*)>=10 and 100.0*sum(a.is_correct)/count(*)>=80
               from test_attempts a join users u on u.id=a.user_id
               where a.topic_id=:t and a.attempted_at>=:s
               group by u.id order by 2 desc, count(*) desc"""),
            {"t": d["topic_id"], "s": d.get("yuborildi") or "1970"})).all()
        ids = {int(r[0]) for r in (await session.execute(text(
            "select distinct user_id from test_attempts where topic_id=:t and attempted_at>=:s"),
            {"t": d["topic_id"], "s": d.get("yuborildi") or "1970"})).all()}
        try:
            from bot.services.sotuv.kurs_guruh import faol_obunalar
            fanlar = {1, 3} if d["sid"] in (1, 3) else {d["sid"]}
            azolar = {u for (s_, u) in (await faol_obunalar(session)).keys() if s_ in fanlar}
        except Exception:  # noqa: BLE001
            log.exception("kurs a'zolari sanalmadi")
            azolar = set()
    q = [f"📊 <b>TOPSHIRIQ NATIJASI · {FAN.get(d['sid'], '').upper()}</b>", f"📖 {_h(d['nomi'])}", ""]
    if azolar:
        bajardi = len(ids & azolar)
        q += [f"👥 Kurs a’zolari: <b>{len(azolar)}</b> kishi", f"✅ Bajardi: <b>{bajardi}</b> ({round(100 * bajardi / len(azolar))}%)",
              f"⏳ Bajarmadi: <b>{len(azolar) - bajardi}</b>", ""]
    if rows:
        q.append(f"✅ Testni ishlaganlar — {len(rows)} kishi:")
        for i, (ism, ball, o) in enumerate(rows[:60], 1):
            ism = _h((ism or "O‘quvchi").split()[0][:20])
            q.append(f"{i}. {ism} — {round(ball or 0)}%" + (" 🏆" if o else ""))
        if len(rows) > 60:
            q.append(f"… va yana {len(rows) - 60} kishi")
    else:
        q.append("Hali hech kim testni ishlamadi 😔 Kech emas — pastdagi tugma orqali boshlang.")
    for g in d.get("guruhlar") or []:
        try:
            await bot.send_message(g, "\n".join(q), reply_markup=_test_kb(d))
        except Exception as e:  # noqa: BLE001
            log.warning("hisobot yuborilmadi %s: %s", g, e)
        await asyncio.sleep(1)


async def loop(bot: Bot) -> None:
    """Ertalabki navbat va muddat tugagach hisobot. Har 2 daqiqada."""
    await asyncio.sleep(120)
    while True:
        try:
            h = _hozir()
            async with SessionLocal() as session:
                faol = await _faol(session)
                ishlar = [(tid, await _ol(session, tid)) for tid in faol]
            qoldi = []
            for tid, d in ishlar:
                if not d:
                    continue
                if d.get("holat") == "ertalab" and datetime.fromisoformat(d["vaqt"]) <= h:
                    await _yubor(bot, tid, d)
                    if d.get("muddat"):
                        qoldi.append(tid)
                    continue
                if d.get("holat") == "yuborildi" and d.get("muddat") and datetime.fromisoformat(d["muddat"]) <= h:
                    await _hisobot(bot, d)
                    d["holat"] = "hisobot"
                    async with SessionLocal() as session:
                        await _saqla(session, tid, d)
                    continue
                if d.get("holat") in ("ertalab", "yuborildi"):
                    qoldi.append(tid)
            async with SessionLocal() as session:
                hozirgi = await _faol(session)
                yangi = [t for t in hozirgi if t not in faol]
                await set_setting(session, "mtp_faol", json.dumps(list(dict.fromkeys(qoldi + yangi))))
        except Exception:  # noqa: BLE001
            log.exception("mavzu topshiriq loop")
        await asyncio.sleep(120)
