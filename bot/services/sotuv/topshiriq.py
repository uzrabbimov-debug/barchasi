"""Ustoz topshirig'i → fokus guruh (/topshiriq) va o'quvchi shikoyatlarini yopish tugmalari (qr:*).

/fokus [fan] <matn>  — mutaxassis yoki admin; jamoa guruhida yoki botning shaxsiy chatida.
  Matndagi «8-sinf 15-20-mavzular», «5-sinfni tugatish» kabi joylarga botdagi mavzular ro'yxati qo'shiladi.
  Ko'rinish ustozning o'ziga keladi: ✅ hozir | 🌅 ertalab 07:30 | ❌ bekor.
qr:ok:<test_id> / qr:fix:<test_id> — shu savol bo'yicha ochiq shikoyatlar «yopildi» bo'ladi.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from datetime import datetime, timedelta
from html import escape as _h

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from sqlalchemy import text

from bot.config import settings
from bot.database import SessionLocal, get_setting, set_setting
from bot.services.uzz_emoji import uz as _uz

log = logging.getLogger(__name__)
router = Router()

FAN = {1: "Matematika", 3: "Matematika", 4: "Fizika", 5: "Tarix", 7: "Biologiya", 9: "Geografiya"}
SOZ = {"fizika": 4, "tarix": 5, "geografiya": 9, "biologiya": 7, "matematika": 1}
JAMOA_GURUH = {-5418805794: 4, -5513829955: 5, -5137152949: 9}
QOSHIMCHA = {4: [-5186839456], 1: [-1004409687255]}  # /kursguruh bilan ulanmagan fokus guruhlar


async def _xodim(session, tg_id: int):
    r = (await session.execute(text("select id, role, role_subject_id, first_name from users where tg_user_id=:t"),
                               {"t": int(tg_id)})).first()
    if int(tg_id) in settings.admin_ids_list:
        return r or (None, "admin", None, ""), True
    if r and r[1] in ("mutaxassis", "admin"):
        return r, True
    return r, False


async def guruhlar(session, sid: int) -> list[int]:
    out = []
    for s in ({sid, 3} if sid == 1 else {sid}):
        v = await get_setting(session, f"kurs_guruh:{s}")
        if v:
            try:
                out.append(int(v))
            except ValueError:
                pass
    return list(dict.fromkeys(out + QOSHIMCHA.get(sid, [])))


async def _mavzular(session, sid: int, matn: str) -> list[str]:
    qator = []
    for m in re.finditer(r"(\d{1,2})\s*-?\s*sinf\w*(?:\s*[,:]?\s*(\d{1,3})\s*[-–—]\s*(\d{1,3})\s*-?\s*mavzu)?", matn, re.I):
        g, a, b = int(m.group(1)), m.group(2), m.group(3)
        sec = (await session.execute(text(
            "select section_no, section from topics where subject_id=:s and section like :p group by section_no order by section_no limit 1"),
            {"s": sid, "p": f"{g}-sinf%"})).first()
        if not sec:
            continue
        rows = (await session.execute(text(
            """select t.name_uz_lat, (select count(*) from tests x where x.topic_id=t.id and x.is_published=1)
               from topics t where t.subject_id=:s and t.section_no=:n order by t."order", t.id"""), {"s": sid, "n": sec[0]})).all()
        if a and b:
            a, b = int(a), int(b)
            tanlov = rows[a - 1:b]
            if not tanlov:
                continue
            qator.append(f"<b>{_h(sec[1])}</b>, {a}–{b}-mavzular:")
            qator += [f"{a + i}. {_h(n)} — {k} ta test" for i, (n, k) in enumerate(tanlov)]
            qator.append(f"Jami: {sum(k for _, k in tanlov)} ta test")
        else:
            qator.append(f"<b>{_h(sec[1])}</b> — {len(rows)} ta mavzu, {sum(k for _, k in rows)} ta test")
        qator.append("")
    return qator[:-1] if qator else []


async def _post(session, sid: int, matn: str, ustoz: str) -> str:
    q = [f"📌 <b>{FAN.get(sid, 'Fan').upper()} · TOPSHIRIQ</b>" + (f" — {_h(ustoz)} ustozdan" if ustoz else ""), "", _h(matn.strip())]
    mv = await _mavzular(session, sid, matn)
    if mv:
        q += ["", "📚 <b>@uzzehn_bot dagi mavzular:</b>"] + mv
    q += ["", "📊 Natijalar har kuni 21:30 da shu guruhda e’lon qilinadi. Omad! 🚀"]
    return "\n".join(q)


def _kb(tid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Hozir yuborish", callback_data=f"tsh:now:{tid}")],
        [InlineKeyboardButton(text="🌅 Ertalab 07:30 da", callback_data=f"tsh:am:{tid}")],
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data=f"tsh:no:{tid}")]])


@router.message(Command("fokus"))
async def cmd_topshiriq(message: Message, command: CommandObject):
    if not message.from_user:
        return
    async with SessionLocal() as session:
        r, ruxsat = await _xodim(session, message.from_user.id)
        if not ruxsat:
            return
        matn = (command.args or "").strip()
        sid = None
        bosh = matn.split(maxsplit=1)
        if bosh and bosh[0].lower().strip(":,") in SOZ:
            sid = SOZ[bosh[0].lower().strip(":,")]
            matn = bosh[1] if len(bosh) > 1 else ""
        sid = sid or JAMOA_GURUH.get(message.chat.id) or (r[2] if r else None)
        if not matn or not sid:
            await message.reply("Yozish tartibi:\n/fokus [fan] matn\n\nMasalan:\n/fokus geografiya 5-sinfni tugatish\n"
                                "8-sinf 15-20-mavzular — botdan shu mavzular testi\n\n(Fan nomi ustoz o‘z fanini yozsa shart emas.)")
            return
        post = await _post(session, sid, matn, (r[3] or "") if r else "")
        gr = await guruhlar(session, sid)
        if not gr:
            await message.reply(f"⚠️ {FAN.get(sid)} uchun fokus guruh ulanmagan (/kursguruh).")
            return
        tid = str(int(time.time() * 1000))[-10:]
        await set_setting(session, f"topshiriq:{tid}", json.dumps({"sid": sid, "post": post, "by": message.from_user.id, "holat": "kutmoqda",
                                                             "at": datetime.utcnow().isoformat(timespec="seconds")}))
    await message.reply(_uz(post) + f"\n\n— — —\n👆 Ko‘rinish. {len(gr)} ta fokus guruhga yuboriladi.", reply_markup=_kb(tid),
                        disable_web_page_preview=True)


async def _yubor(bot: Bot, sid: int, post: str) -> int:
    n = 0
    async with SessionLocal() as session:
        gr = await guruhlar(session, sid)
    for g in gr:
        try:
            await bot.send_message(g, _uz(post))
            n += 1
        except Exception as e:  # noqa: BLE001
            log.warning("topshiriq yuborilmadi %s: %s", g, e)
        await asyncio.sleep(1)
    return n


@router.callback_query(F.data.startswith("tsh:"))
async def cb_topshiriq(callback: CallbackQuery, bot: Bot):
    _, act, tid = callback.data.split(":", 2)
    if act == "x":
        await callback.answer()
        return
    async with SessionLocal() as session:
        _, ruxsat = await _xodim(session, callback.from_user.id)
        raw = await get_setting(session, f"topshiriq:{tid}")
        if not ruxsat or not raw:
            await callback.answer("Ruxsat yo‘q yoki topshiriq topilmadi", show_alert=True)
            return
        d = json.loads(raw)
        if d.get("holat") != "kutmoqda":
            await callback.answer(f"Allaqachon: {d.get('holat')}")
            return
        if act == "no":
            d["holat"] = "bekor"
        elif act == "am":
            d["holat"] = "ertalab"
            h = datetime.utcnow() + timedelta(hours=5)
            nishon = datetime(h.year, h.month, h.day, 7, 30)
            if h >= nishon:
                nishon += timedelta(days=1)
            d["vaqt"] = nishon.isoformat()
            navbat = json.loads(await get_setting(session, "topshiriq_navbat") or "[]")
            navbat.append(tid)
            await set_setting(session, "topshiriq_navbat", json.dumps(navbat))
        else:
            d["holat"] = "yuborildi"
        await set_setting(session, f"topshiriq:{tid}", json.dumps(d))
    if act == "now":
        n = await _yubor(bot, d["sid"], d["post"])
        izoh = f"✅ {n} ta fokus guruhga yuborildi"
    else:
        izoh = "🌅 Ertalab 07:30 da yuboriladi" if act == "am" else "❌ Bekor qilindi"
    await callback.answer(izoh)
    try:
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
            inline_keyboard=[[InlineKeyboardButton(text=izoh, callback_data="tsh:x:0")]]))
    except Exception:
        pass


async def navbat_loop(bot: Bot) -> None:
    """Ertalabki navbat: har kuni 07:30 (Toshkent) dan keyin bir marta yuboradi."""
    await asyncio.sleep(90)
    while True:
        try:
            hozir = datetime.utcnow() + timedelta(hours=5)
            items = []
            async with SessionLocal() as session:
                navbat = json.loads(await get_setting(session, "topshiriq_navbat") or "[]")
                qoldi = []
                for tid in navbat:
                    raw = await get_setting(session, f"topshiriq:{tid}")
                    if not raw:
                        continue
                    d = json.loads(raw)
                    if d.get("holat") != "ertalab":
                        continue
                    if datetime.fromisoformat(d.get("vaqt", hozir.isoformat())) <= hozir:
                        d["holat"] = "yuborildi"
                        await set_setting(session, f"topshiriq:{tid}", json.dumps(d))
                        items.append(d)
                    else:
                        qoldi.append(tid)
                if qoldi != navbat:
                    await set_setting(session, "topshiriq_navbat", json.dumps(qoldi))
            if True:
                for d in items:
                    await _yubor(bot, d["sid"], d["post"])
        except Exception:  # noqa: BLE001
            log.exception("topshiriq navbat")
        await asyncio.sleep(300)


# ─────────────── o'quvchi shikoyatlarini yopish ───────────────

@router.callback_query(F.data.startswith("qr:"))
async def cb_shikoyat(callback: CallbackQuery):
    try:
        _, act, tid = callback.data.split(":", 2)
        tid = int(tid)
    except ValueError:
        await callback.answer()
        return
    if act == "x":
        await callback.answer()
        return
    async with SessionLocal() as session:
        r, ruxsat = await _xodim(session, callback.from_user.id)
        if not ruxsat:
            await callback.answer("Ruxsat yo‘q", show_alert=True)
            return
        res = await session.execute(text("""update question_reports set status='yopildi', handled_by=:u, handled_at=:t
                                            where test_id=:q and status='ochiq'"""),
                                    {"u": r[0] if r else None, "t": datetime.utcnow(), "q": tid})
        await session.commit()
    belgi = "✔️ to‘g‘ri" if act == "ok" else "🛠 tuzatildi"
    await callback.answer(f"#{tid}: {res.rowcount} ta shikoyat yopildi")
    try:
        kb = callback.message.reply_markup.inline_keyboard
        yangi = []
        for row in kb:
            if any(b.callback_data and b.callback_data.endswith(f":{tid}") for b in row):
                yangi.append([InlineKeyboardButton(text=f"#{tid} — {belgi}", callback_data="qr:x:0")])
            else:
                yangi.append(row)
        await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=yangi))
    except Exception:
        pass
