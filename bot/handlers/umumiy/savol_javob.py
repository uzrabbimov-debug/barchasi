# -*- coding: utf-8 -*-
"""MAVZU BO'YICHA SAVOL-JAVOB (13.10.2026).

O'quvchi fan bo'limini → mavzuni tanlaydi va shu mavzu bo'yicha
savol-javob kartalarini birma-bir ko'radi: avval savol, «Javobni
ko'rish» bosilganda — javob va qisqa izoh.

AI/API ishlatilmaydi. Kartalar `topic_qa` jadvalidan olinadi: ular
kalitlari tekshirilgan testlardan (to'g'ri javob + izoh) va
faktlar jadvallaridan yig'ilgan. «Savolim bor» — o'quvchi yozgan
savol shu mavzu kartalari ichidan qidiriladi; topilmasa ustozlar
navbatiga (`question_reports`, kind='savol') tushadi.
"""
from __future__ import annotations

import html
import logging
import random
import re
from datetime import datetime, timezone

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from sqlalchemy import text

from bot.database import User

log = logging.getLogger(__name__)
router = Router()

FANLAR = (5, 7, 9)           # kartasi bor fanlar: tarix, biologiya, geografiya
SAHIFA = 8

SAVOL_BOSH = ("🤔 Qani, o‘ylab ko‘ring:", "🧠 Bilasizmi?", "❓ Savol:", "🎯 Mana bunisi qiziq:",
              "💭 Bir o‘ylab ko‘ring-chi:")
JAVOB_OXIR = ("Eslab qoling 👌", "Mana shunaqa! 😊", "Imtihonda shu chiqsa — tayyorsiz 💪",
              "Bitta faktga boyidingiz ✨", "Zo‘r, davom etamiz 🚀", "Bu yodda qoladigan fakt 📌")


class QaHolat(StatesGroup):
    savol_kutish = State()
    javob_kutish = State()


def _kb(*qatorlar) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=d) for t, d in q] for q in qatorlar if q])


async def _yoz(callback: CallbackQuery, matn: str, kb: InlineKeyboardMarkup) -> None:
    try:
        await callback.message.edit_text(matn, reply_markup=kb, parse_mode="HTML",
                                         disable_web_page_preview=True)
    except Exception:
        await callback.message.answer(matn, reply_markup=kb, parse_mode="HTML",
                                      disable_web_page_preview=True)


async def _bolimlar(session, fan_id: int) -> list[tuple[str, int]]:
    """[(bo'lim nomi, kartali mavzular soni)] — tartib bilan."""
    rows = (await session.execute(text("""
        select p.section, min(p.id) as tartib, count(distinct p.id)
        from topics p join topic_qa q on q.topic_id = p.id and q.is_published = 1
        where p.subject_id = :f group by p.section order by tartib"""), {"f": fan_id})).all()
    return [(r[0] or "Boshqa", r[2]) for r in rows]


async def _fan(session, user: User) -> int | None:
    f = getattr(user, "current_subject_id", None)
    if not f:
        return None
    sql = ("select 1 from topic_qa q join topics p on p.id=q.topic_id "
           "where p.subject_id=:f and q.is_published=1 limit 1")
    bor = (await session.execute(text(sql), {"f": f})).first()
    return f if bor else None


async def bosh(nishon, session, user: User, callback: CallbackQuery | None = None) -> None:
    fan = await _fan(session, user)
    if fan is None:
        matn = ("💬 <b>Savol-javob</b>\n\nBu fan uchun savol-javob kartalari hali tayyorlanmoqda. "
                "Fanni almashtirib, qaytib kiring 🙂")
        kb = _kb([("🔄 Fan almashtirish", "menu:fan")], [("🏠 Bosh menyu", "menu:bosh")])
    else:
        bol = await _bolimlar(session, fan)
        jami = (await session.execute(text("""select count(*) from topic_qa q join topics p on p.id=q.topic_id
                 where p.subject_id=:f and q.is_published=1"""), {"f": fan})).scalar()
        matn = (f"💬 <b>Mavzu bo‘yicha savol-javob</b>\n\n"
                f"Mavzuni tanlang — savolni o‘qiysiz, javobingizni yozasiz, bot tekshiradi. "
                f"Javoblar yonida qisqa izohlar ham bor.\n\n📚 Jami <b>{jami:,}</b> ta savol-javob".replace(f"{jami:,}", f"{jami:,}".replace(",", " "))
                + "\n\nBo‘limni tanlang 👇")
        kb = _kb(*[[(f"{nom[:48]} · {n}", f"qa:b:{i}:0")] for i, (nom, n) in enumerate(bol)],
                 [("🏠 Bosh menyu", "menu:bosh")])
    if callback:
        await _yoz(callback, matn, kb)
    else:
        await nishon.answer(matn, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data == "menu:qa")
@router.callback_query(F.data == "qa:bosh")
async def cb_bosh(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    await callback.answer()
    await bosh(callback.message, session, user, callback if callback.data == "qa:bosh" else None)


@router.message(F.text.in_({"💬 Savol-javob", "Savol-javob", "savol-javob", "savol javob"}))
async def msg_bosh(message: Message, state: FSMContext, session, user: User):
    await state.clear()
    await bosh(message, session, user)


@router.callback_query(F.data.startswith("qa:b:"))
async def cb_bolim(callback: CallbackQuery, session, user: User):
    await callback.answer()
    _, _, i, sah = callback.data.split(":")
    i, sah = int(i), int(sah)
    fan = await _fan(session, user)
    bol = await _bolimlar(session, fan) if fan else []
    if not bol or i >= len(bol):
        return await bosh(callback.message, session, user, callback)
    nom = bol[i][0]
    rows = (await session.execute(text("""
        select p.id, p.name_uz_lat, count(q.id) from topics p join topic_qa q on q.topic_id=p.id and q.is_published=1
        where p.subject_id=:f and coalesce(p.section,'Boshqa')=:s group by p.id order by p.id"""),
        {"f": fan, "s": nom})).all()
    jami_sah = max(1, (len(rows) + SAHIFA - 1) // SAHIFA)
    sah = max(0, min(sah, jami_sah - 1))
    bu = rows[sah * SAHIFA:(sah + 1) * SAHIFA]
    nav = []
    if sah > 0:
        nav.append(("⬅️", f"qa:b:{i}:{sah-1}"))
    if sah < jami_sah - 1:
        nav.append(("➡️", f"qa:b:{i}:{sah+1}"))
    matn = (f"📂 <b>{html.escape(nom)}</b>\n\nMavzuni tanlang 👇"
            + (f"\n<i>{sah+1}/{jami_sah}-sahifa</i>" if jami_sah > 1 else ""))
    kb = _kb(*[[(f"{n[:46]} · {k}", f"qa:q:{tid}:-1")] for tid, n, k in bu], nav,
             [("◀️ Bo‘limlar", "qa:bosh")])
    await _yoz(callback, matn, kb)


async def _karta(session, topic_id: int, pos: int, user: User):
    ids = [r[0] for r in (await session.execute(text(
        "select id from topic_qa where topic_id=:t and is_published=1 order by id"), {"t": topic_id})).all()]
    if not ids:
        return None, 0, 0
    if pos < 0:                                   # har o'quvchi har xil joydan boshlaydi
        pos = random.randrange(len(ids))
    pos %= len(ids)
    r = (await session.execute(text("""select q.id,q.savol,q.javob,q.izoh,p.name_uz_lat from topic_qa q
            join topics p on p.id=q.topic_id where q.id=:i"""), {"i": ids[pos]})).first()
    return r, pos, len(ids)


@router.callback_query(F.data.startswith("qa:q:"))
async def cb_savol(callback: CallbackQuery, state: FSMContext, session, user: User):
    await callback.answer()
    _, _, tid, pos = callback.data.split(":")
    r, pos, n = await _karta(session, int(tid), int(pos), user)
    if r is None:
        return await bosh(callback.message, session, user, callback)
    await state.set_state(QaHolat.javob_kutish)
    await state.update_data(qa_id=r[0], qa_topic=int(tid), qa_pos=pos)
    matn = (f"💬 <i>{html.escape(r[4])}</i>\n\n{random.choice(SAVOL_BOSH)}\n"
            f"<b>{html.escape(r[1])}</b>\n\n✍️ <i>Javobingizni yozib yuboring — tekshirib beraman. "
            f"Bilmasangiz, «Javobni ko‘rish»ni bosing</i> 👇")
    kb = _kb([("👀 Javobni ko‘rish", f"qa:j:{tid}:{pos}")],
             [("⏭ O‘tkazib yuborish", f"qa:q:{tid}:{pos+1}"), ("✍️ Savolim bor", f"qa:s:{tid}")],
             [("📋 Boshqa mavzu", "qa:bosh")])
    await _yoz(callback, matn, kb)


@router.callback_query(F.data.startswith("qa:j:"))
async def cb_javob(callback: CallbackQuery, state: FSMContext, session, user: User):
    await state.clear()
    await callback.answer()
    _, _, tid, pos = callback.data.split(":")
    r, pos, n = await _karta(session, int(tid), int(pos), user)
    if r is None:
        return await bosh(callback.message, session, user, callback)
    try:
        await session.execute(text("update topic_qa set korildi=korildi+1 where id=:i"), {"i": r[0]})
        await session.commit()
    except Exception:
        log.warning("korildi yangilanmadi", exc_info=True)
    izoh = f"\n\n💡 {html.escape(r[3])}" if r[3] else ""
    matn = (f"💬 <i>{html.escape(r[4])}</i>\n\n❓ <b>{html.escape(r[1])}</b>\n\n"
            f"✅ <b>{html.escape(r[2])}</b>{izoh}\n\n{random.choice(JAVOB_OXIR)}\n"
            f"<i>{pos+1}/{n}</i>")
    kb = _kb([("➡️ Keyingi savol", f"qa:q:{tid}:{pos+1}")],
             [("✍️ Savolim bor", f"qa:s:{tid}"), ("📋 Boshqa mavzu", "qa:bosh")],
             [("📝 Shu mavzudan test", "menu:test")])
    await _yoz(callback, matn, kb)


# ───────────────────────── «Savolim bor» ─────────────────────────

_KIR = dict(zip("абвгдеёжзийклмнопрстуфхцчшъыьэюяўқғҳ",
                ["a", "b", "v", "g", "d", "e", "yo", "j", "z", "i", "y", "k", "l", "m", "n", "o", "p", "r", "s", "t", "u",
                 "f", "x", "ts", "ch", "sh", "", "i", "", "e", "yu", "ya", "o'", "q", "g'", "h"]))


def _soz(s: str) -> set[str]:
    s = "".join(_KIR.get(ch, ch) for ch in (s or "").lower())
    s = re.sub(r"[‘’ʻʼ`´']", "", s)
    return {w[:6] for w in re.findall(r"[a-z0-9]{4,}", s)}


@router.callback_query(F.data.startswith("qa:s:"))
async def cb_soray(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(QaHolat.savol_kutish)
    await state.update_data(qa_topic=int(callback.data.split(":")[2]))
    await callback.message.answer(
        "✍️ Savolingizni bitta xabarda yozing — shu mavzu bo‘yicha javob qidiraman.\n"
        "Masalan: <i>«Amir Temur qachon vafot etgan?»</i>", parse_mode="HTML",
        reply_markup=_kb([("❌ Bekor qilish", "qa:bosh")]))


@router.message(QaHolat.savol_kutish, F.text)
async def msg_soray(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    tid = data.get("qa_topic")
    await state.clear()
    sor = _soz(message.text)
    rows = (await session.execute(text(
        "select id,savol,javob,izoh from topic_qa where topic_id=:t and is_published=1"), {"t": tid})).all()
    natija = []
    for r in rows:
        ball = len(sor & _soz(r[1])) * 2 + len(sor & _soz(r[2] + " " + (r[3] or "")))
        if ball >= 4:
            natija.append((ball, r))
    natija.sort(key=lambda x: -x[0])
    if natija:
        qism = []
        for _, r in natija[:2]:
            izoh = f"\n💡 {html.escape(r[3])}" if r[3] else ""
            qism.append(f"❓ <b>{html.escape(r[1])}</b>\n✅ {html.escape(r[2])}{izoh}")
        await message.answer("🔎 Shu mavzuda topganlarim:\n\n" + "\n\n".join(qism)
                             + "\n\nJavob bo‘lmadimi? «✍️ Savolim bor» ni yana bosib, boshqacharoq yozib ko‘ring.",
                             parse_mode="HTML",
                             reply_markup=_kb([("➡️ Savol-javobni davom ettirish", f"qa:q:{tid}:-1")],
                                              [("📋 Boshqa mavzu", "qa:bosh")]))
        return
    try:
        await session.execute(text("""insert into question_reports (kind,test_id,user_id,subject_id,topic_id,reason,comment,status,created_at)
            values ('savol',null,:u,(select subject_id from topics where id=:t),:t,'Savol-javob: o‘quvchi savoli',:c,'ochiq',:d)"""),
            {"u": user.id, "t": tid, "c": message.text[:1000],
             "d": datetime.now(timezone.utc).replace(tzinfo=None)})
        await session.commit()
    except Exception:
        log.warning("savol saqlanmadi", exc_info=True)
    await message.answer(
        "🙌 Bu savolga tayyor javob topolmadim — uni ustozlarga yubordim. "
        "Bunday savollar asosida yangi kartalar qo‘shib boramiz.\n\n"
        "Hozircha shu mavzudagi boshqa savollarni ko‘rib turing 👇",
        reply_markup=_kb([("➡️ Savol-javobni davom ettirish", f"qa:q:{tid}:-1")],
                         [("📋 Boshqa mavzu", "qa:bosh")]))


# ───────────────────── O‘quvchi javobini tekshirish ─────────────────────

_SON = re.compile(r"\d+(?:[.,]\d+)?")


_UMUMIY = {w[:5] for w in ("yil", "yilda", "yillar", "asr", "asrda", "yulduz", "turkumi", "shahar", "shahri", "daryo",
            "daryosi", "ko'li", "koli", "tog'i", "togi", "davlati", "davlat", "xonligi", "sulolasi", "viloyati",
            "orol", "oroli", "okeani", "dengizi", "bilan", "uchun", "hamda")}


def _norm(s: str) -> str:
    s = "".join(_KIR.get(ch, ch) for ch in (s or "").lower())
    s = re.sub(r"[‘’ʻʼ`´'\"«»“”]", "", s)
    return re.sub(r"[^a-z0-9 ]+", " ", s).strip()


def baho(javob: str, togri: str) -> str:
    """'togri' | 'qisman' | 'xato' — API'siz, so'z va son mosligiga qarab."""
    from difflib import SequenceMatcher
    j, t = _norm(javob), _norm(togri)
    if not j:
        return "xato"
    tson, json_ = set(_SON.findall(togri.replace(",", "."))), set(_SON.findall(javob.replace(",", ".")))
    if tson and not (tson & json_):
        return "xato"
    if tson and tson <= json_:
        return "togri"
    if SequenceMatcher(None, j, t).ratio() >= 0.8 or (len(t) >= 4 and t in j):
        return "togri"
    tw = {w[:5] for w in t.split() if len(w) >= 3} - _UMUMIY
    jw = {w[:5] for w in j.split() if len(w) >= 3} - _UMUMIY
    if not tw:
        return "togri" if j == t else "xato"
    ulush = len(tw & jw) / len(tw)
    if ulush >= 0.6:
        return "togri"
    if ulush >= 0.3 or any(SequenceMatcher(None, a, b).ratio() >= 0.85 for a in jw for b in tw):
        return "qisman"
    return "xato"


TOGRI = ("✅ To‘g‘ri! Barakalla 👏", "✅ Aynan shunday! 🔥", "✅ Zo‘r, to‘ppa-to‘g‘ri! 💪")
QISMAN = ("🟡 Yaqin! Javobingizda to‘g‘ri qism bor.", "🟡 Deyarli topdingiz 🙂")
XATO = ("❌ Unchalik emas — lekin endi eslab qolasiz 🙂", "❌ Bu safar topilmadi. Keling, to‘g‘risini ko‘ramiz 👇")


@router.message(QaHolat.javob_kutish, F.text, ~F.text.startswith("/"))
async def msg_javob(message: Message, state: FSMContext, session, user: User):
    data = await state.get_data()
    qid, tid, pos = data.get("qa_id"), data.get("qa_topic"), data.get("qa_pos", 0)
    await state.clear()
    r = (await session.execute(text("""select q.savol,q.javob,q.izoh,p.name_uz_lat from topic_qa q
            join topics p on p.id=q.topic_id where q.id=:i"""), {"i": qid})).first()
    if r is None:
        return await bosh(message, session, user)
    natija = baho(message.text, r[1])
    sarlavha = random.choice({"togri": TOGRI, "qisman": QISMAN, "xato": XATO}[natija])
    try:
        await session.execute(text("update topic_qa set korildi=korildi+1 where id=:i"), {"i": qid})
        await session.commit()
    except Exception:
        log.warning("korildi yangilanmadi", exc_info=True)
    izoh = f"\n\n💡 {html.escape(r[2])}" if r[2] else ""
    matn = (f"{sarlavha}\n\n❓ <b>{html.escape(r[0])}</b>\n"
            f"✍️ Sizning javobingiz: <i>{html.escape(message.text[:200])}</i>\n"
            f"✅ To‘g‘ri javob: <b>{html.escape(r[1])}</b>{izoh}")
    await message.answer(matn, parse_mode="HTML", reply_markup=_kb(
        [("➡️ Keyingi savol", f"qa:q:{tid}:{pos+1}")],
        [("✍️ Savolim bor", f"qa:s:{tid}"), ("📋 Boshqa mavzu", "qa:bosh")]))
