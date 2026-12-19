# -*- coding: utf-8 -*-
"""💎 Premium o'quvchilar — har bir premium o'quvchiga kartochka (12.10.2026).

Admin menyusidagi «📊 O'quvchilar va tahlil» bo'limida. Har o'quvchi uchun:
telefon, fan, qachon va qanchaga olgan, premium muddati, botdagi natija
(jami / 7 kunlik / yopilgan mavzular / oxirgi kirish), mocklar, zaif
mavzular va tayyor topshiriq (zaif mavzu, haftalik mock, mentor chaqiruvi,
shoshilib ishlangan mock).

Ko'rish huquqi — mutaxassis va admin (`rollar.mutaxassis_mi`). Fanga
biriktirilgan mutaxassis faqat o'z fanini ko'radi.
Faqat O'QIYDI — bazaga hech narsa yozmaydi.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta
from html import escape

from aiogram import F, Router
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import text

from bot.database import User
from bot.services import rollar

log = logging.getLogger(__name__)
router = Router()

T_PREMKARTA = "💎 Premium o'quvchilar"
MAHALLIY = timedelta(hours=5)
XODIM = ("admin", "bosh_admin", "mutaxassis", "video", "expert")
ZAIF_CHEGARA = 80
ZAIF_MIN_JAVOB = 5


def _sana(v) -> str:
    if not v:
        return "—"
    if isinstance(v, str):
        try:
            v = datetime.fromisoformat(v.replace("Z", ""))
        except ValueError:
            return v[:10]
    return (v + MAHALLIY).strftime("%d.%m")


def _vaqt(v):
    if isinstance(v, str):
        try:
            return datetime.fromisoformat(v.replace("Z", ""))
        except ValueError:
            return None
    return v


def _tel(t: str) -> str:
    r = "".join(ch for ch in t if ch.isdigit())
    if len(r) == 12 and r.startswith("998"):
        return f"+998 {r[3:5]} {r[5:8]} {r[8:10]} {r[10:12]}"
    return t


def _foiz(t, j) -> int:
    return round(100 * (t or 0) / j) if j else 0


def _vergul(x: float) -> str:
    return f"{x:.1f}".replace(".", ",")


async def _rows(session, sql, **p):
    return (await session.execute(text(sql), p)).all()


async def royxat(session, fan_id=None) -> list[dict]:
    """Amaldagi premium o'quvchilar: obuna jadvali + eski `premium_until`."""
    hozir = datetime.utcnow()
    obunalar = await _rows(session, """
        select s.user_id, s.subject_id, s.starts_at, s.ends_at
        from user_subject_subscriptions s
        where s.status='active' and s.ends_at > :h""", h=hozir)
    eski = await _rows(session, """
        select id, coalesce(premium_subject_id, current_subject_id), null, premium_until from users
        where premium_until > :h""", h=hozir)
    yigim: dict[tuple, dict] = {}
    for uid, fan, bosh, oxir in list(obunalar) + list(eski):
        if fan is None:
            continue
        k = (uid, fan)
        if k not in yigim or (_vaqt(oxir) or hozir) > (_vaqt(yigim[k]["oxir"]) or hozir):
            yigim[k] = {"uid": uid, "fan": fan, "bosh": bosh, "oxir": oxir}
    natija = []
    for k, v in yigim.items():
        if fan_id and v["fan"] != fan_id:
            continue
        u = (await _rows(session, "select role from users where id=:u", u=v["uid"]))
        if not u or (u[0][0] or "") in XODIM:
            continue
        natija.append(v)
    return natija


async def karta(session, v: dict, fan_nomi: str, n: int) -> str:
    uid, fan = v["uid"], v["fan"]
    hozir = datetime.utcnow()
    u = (await _rows(session, """select first_name, tg_username, phone, last_active_at
                                 from users where id=:u""", u=uid))[0]
    ism, un, tel, oxirgi = u
    if not tel:
        c = await _rows(session, "select phone from customers where user_id=:u and phone is not null order by id desc limit 1", u=uid)
        tel = c[0][0] if c else None
    # Sotuv
    s = await _rows(session, """
        select s.created_at, s.amount_paid from sales s
        left join customers c on c.id = s.customer_id
        where (s.user_id=:u or c.user_id=:u) and (s.subject_id=:f or s.subject_id is null)
          and coalesce(s.product,'kurs') != 'kitob' and coalesce(s.payment_status,'paid')='paid'
        order by s.created_at desc limit 1""", u=uid, f=fan)
    if s:
        olgan = _sana(s[0][0]) + (f" ({int(s[0][1]):,} so'm)".replace(",", " ") if s[0][1] else "")
    else:
        p = await _rows(session, """select coalesce(activated_at, created_at), amount_uzs from payments
                                     where user_id=:u and status='verified' order by created_at limit 1""", u=uid)
        if v["bosh"]:
            olgan = _sana(v["bosh"])
        elif p:
            olgan = _sana(p[0][0]) + (f" ({int(p[0][1]):,} so'm)".replace(",", " ") if p[0][1] else "")
        else:
            olgan = "—"
    # Bot natijasi (shu fan)
    jami = (await _rows(session, """
        select count(*), sum(a.is_correct) from test_attempts a join topics t on t.id=a.topic_id
        where a.user_id=:u and t.subject_id=:f""", u=uid, f=fan))[0]
    hafta = (await _rows(session, """
        select count(*), sum(a.is_correct) from test_attempts a join topics t on t.id=a.topic_id
        where a.user_id=:u and t.subject_id=:f and a.attempted_at >= :d""",
        u=uid, f=fan, d=hozir - timedelta(days=7)))[0]
    yopilgan = (await _rows(session, """
        select count(*) from user_topic_progress p join topics t on t.id=p.topic_id
        where p.user_id=:u and t.subject_id=:f and p.mastered=1""", u=uid, f=fan))[0][0]
    # Holat belgisi — oxirgi kirish bo'yicha
    ox = _vaqt(oxirgi)
    kun = (hozir - ox).days if ox else 999
    belgi = "🟢" if kun <= 3 else ("🟡" if kun <= 7 else "🔴")
    # Mock
    mk = await _rows(session, """
        select m.percent, m.finished_at, m.correct_count, m.wrong_count, m.blank_count,
               m.total_seconds, t.time_limit_min, t.name, m.entry_mode
        from mock_attempts m join mock_tests t on t.id=m.mock_id
        where m.user_id=:u and t.subject_id=:f and m.is_finished=1
          and coalesce(m.correct_count,0) + coalesce(m.wrong_count,0) > 0
          and coalesce(m.is_preview,0)=0
        order by m.finished_at""", u=uid, f=fan)
    # Zaif mavzular
    zaif = await _rows(session, """
        select t.name_uz_lat, count(*) n, sum(a.is_correct) c
        from test_attempts a join topics t on t.id=a.topic_id
        where a.user_id=:u and t.subject_id=:f
        group by t.id having n >= :m and 100.0*c/n < :ch
        order by 100.0*c/n, n desc limit 3""", u=uid, f=fan, m=ZAIF_MIN_JAVOB, ch=ZAIF_CHEGARA)
    mentor = (await _rows(session, "select count(*) from mentor_alerts where user_id=:u and status='open'", u=uid))[0][0]

    nom = escape(ism or "—") + (f" (@{escape(un)})" if un else "")
    q = [f"{belgi} <b>{n}. {nom}</b> — {escape(_tel(tel)) if tel else 'raqam yoʻq'} · {escape(fan_nomi)}",
         f"Olgan: {olgan} · Premium {_sana(v['oxir'])} gacha",
         f"Bot: {jami[0]} test, {_foiz(jami[1], jami[0])}% · 7 kunda {hafta[0]} ta "
         f"({_foiz(hafta[1], hafta[0])}%) · {yopilgan} mavzu yopilgan · oxirgi kirish {_sana(oxirgi)}"]
    if mk:
        eng = max(float(r[0] or 0) for r in mk)
        o = mk[-1]
        q.append(f"Mock: {len(mk)} ta · eng yaxshi {_vergul(eng)}% · oxirgi {_vergul(float(o[0] or 0))}% "
                 f"({_sana(o[1])}, {o[2] or 0}✓ {o[3] or 0}✗ {o[4] or 0} boʻsh)")
    else:
        q.append("Mock: ishlamagan")
    if zaif:
        q.append("Zaif: " + " · ".join(f"{escape(z[0])} {_foiz(z[2], z[1])}%" for z in zaif))

    vazifa = []
    if zaif:
        vazifa.append(f"«{escape(zaif[0][0])}» mavzusini qayta: video + 30 test, {ZAIF_CHEGARA}% ga chiqarish")
    hafta_mock = [r for r in mk if (_vaqt(r[1]) or datetime.min) >= hozir - timedelta(days=7)]
    if not hafta_mock:
        bajarilgan = {r[7] for r in mk}
        tavsiya = await _rows(session, """
            select name from mock_tests where subject_id=:f and is_published=1
              and name like '%Premium Mock%' order by id desc""", f=fan)
        tanlov = next((r[0] for r in tavsiya if r[0] not in bajarilgan), None)
        if tanlov:
            vazifa.append(f"Shu hafta toʻliq vaqtda 1 ta mock: {escape(tanlov)}")
    if mentor:
        vazifa.append(f"Mentor chaqiruvi: {mentor} ta ochiq — ustoz shaxsan bogʻlansin")
    if mk:
        o = mk[-1]
        if o[8] != "submit" and o[5] and o[6] and o[5] < 0.4 * o[6] * 60:
            vazifa.append(f"Oxirgi mock {round(o[5] / 60)} daqiqada tugatilgan — toʻliq vaqtda, shoshilmasdan ishlash")
    if vazifa:
        q.append("📌 <b>Topshiriq:</b> " + "; ".join(vazifa))
    return "\n".join(q)


async def _fanlar(session) -> dict[int, str]:
    return {r[0]: r[1] for r in await _rows(session, "select id, name_uz_lat from subjects")}


def _fan_kb(fanlar: dict[int, str], soni: dict[int, int]) -> InlineKeyboardMarkup:
    t = [[InlineKeyboardButton(text=f"{fanlar.get(f, f)} — {n} ta", callback_data=f"pkarta:{f}")]
         for f, n in sorted(soni.items(), key=lambda x: -x[1])]
    t.append([InlineKeyboardButton(text=f"📋 Hammasi — {sum(soni.values())} ta", callback_data="pkarta:0")])
    return InlineKeyboardMarkup(inline_keyboard=t)


@router.message(F.text == T_PREMKARTA)
async def btn_premkarta(message: Message, session, user: User):
    if not rollar.mutaxassis_mi(user):
        return
    cheklov = rollar.fan_cheklovi(user)
    if cheklov:
        await _chiqar(message, session, cheklov)
        return
    r = await royxat(session)
    soni: dict[int, int] = {}
    for v in r:
        soni[v["fan"]] = soni.get(v["fan"], 0) + 1
    if not soni:
        await message.answer("Hozir amaldagi premium o'quvchi yo'q.")
        return
    await message.answer(
        "💎 <b>Premium o'quvchilar</b>\n\nHar bir o'quvchiga kartochka: telefon, to'lov, "
        "premium muddati, bot va mock natijasi, zaif mavzular va tayyor topshiriq.\n\n"
        "🟢 3 kun ichida kirgan · 🟡 4–7 kun · 🔴 7 kundan ko'p kirmagan\n\nFanni tanlang 👇",
        reply_markup=_fan_kb(await _fanlar(session), soni))


@router.callback_query(F.data.startswith("pkarta:"))
async def cb_premkarta(callback: CallbackQuery, session, user: User):
    if not rollar.mutaxassis_mi(user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    fan = int(callback.data.split(":")[1]) or None
    cheklov = rollar.fan_cheklovi(user)
    if cheklov:
        fan = cheklov
    await callback.answer("Tayyorlanmoqda…")
    await _chiqar(callback.message, session, fan)


async def _chiqar(message: Message, session, fan_id) -> None:
    fanlar = await _fanlar(session)
    r = await royxat(session, fan_id)
    if not r:
        await message.answer("Bu fanda amaldagi premium o'quvchi yo'q.")
        return
    r.sort(key=lambda v: (fanlar.get(v["fan"], ""), str(v["bosh"] or "")))
    holat = await message.answer(f"⏳ {len(r)} ta kartochka tayyorlanmoqda…")
    kartalar = []
    for i, v in enumerate(r, 1):
        try:
            kartalar.append(await karta(session, v, fanlar.get(v["fan"], "—"), i))
        except Exception:
            log.exception("premium karta: user=%s fan=%s", v["uid"], v["fan"])
    try:
        await holat.delete()
    except Exception:
        pass
    sarlavha = (f"💎 <b>Premium o'quvchilar</b> · "
                f"{escape(fanlar.get(fan_id, 'barcha fanlar')) if fan_id else 'barcha fanlar'} · "
                f"{len(kartalar)} ta · {(datetime.utcnow() + MAHALLIY).strftime('%d.%m %H:%M')}")
    bolak = sarlavha
    for k in kartalar:
        if len(bolak) + len(k) + 2 > 3900:
            await message.answer(bolak, disable_web_page_preview=True)
            bolak = k
        else:
            bolak += "\n\n" + k
    if bolak:
        await message.answer(bolak, disable_web_page_preview=True)
