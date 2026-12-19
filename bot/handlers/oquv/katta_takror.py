# -*- coding: utf-8 -*-
"""🔁 Katta takror — har 10 ta o'zlashtirilgan mavzudan keyin (matematika, fizika).

Oddiy, alohida oqim (xato daftari kabi): savol → javob → baho → izoh. Javob
OLDINDAN ko'rsatilmaydi. Har javob `record_attempt` orqali yoziladi: kunlik
kvota, xato daftari, mahorat va javob vaqti bot/Mini App bilan bir xil.

PAST NATIJA HECH NARSANI YOPMAYDI: joriy mavzu yo'li o'zgarmaydi, faqat
qaysi mavzularda ko'proq xato bo'lgani va nazariya/video tavsiyasi chiqadi.
"""
from datetime import datetime
from html import escape as _h

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import select

from bot.database import Test, Topic, User
from bot.services import bildirgi, latex_render, ui
from bot.services.oquv.test_engine import record_attempt

router = Router()


def _kb(rows):
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _takror(session, user: User, review_id: int):
    from bot.models_analitika import LearningReview
    from bot.services.oquv import takrorlash as T

    r = await session.get(LearningReview, review_id)
    if r is None or r.user_id != user.id or r.review_type != T.CUMULATIVE:
        return None
    return r


@router.callback_query(F.data.startswith("ktk:open:"))
async def cb_open(callback: CallbackQuery, session, user: User):
    from bot.services.oquv import takrorlash as T

    r = await _takror(session, user, int(callback.data.split(":")[2]))
    if r is None or r.status not in T.OCHIQ:
        await bildirgi.bildir(callback, "Bu takror yakunlangan", ogoh=True)
        return
    savollar = await T.katta_takror_savollari(session, user, r)
    await session.commit()
    if not savollar:
        await bildirgi.bildir(callback, "Bu mavzularda hozircha savol yo'q", ogoh=True)
        return
    await callback.message.answer(
        f"🔁 <b>Katta takror</b>\n\n"
        f"Oxirgi <b>{len(r.source_topic_ids or [])}</b> ta o'zlashtirilgan mavzudan "
        f"<b>{len(savollar)}</b> ta savol. Maqsad — esda qolganini ko'rish, baho qo'yish emas.",
        reply_markup=_kb([[InlineKeyboardButton(text="▶️ Boshlash", callback_data=f"ktk:start:{r.id}")],
                          [InlineKeyboardButton(text="⏭ Keyinroq", callback_data="jrn:topics")]]))
    await bildirgi.bildir(callback)


@router.callback_query(F.data.startswith("ktk:start:"))
async def cb_start(callback: CallbackQuery, state: FSMContext, session, user: User):
    from bot.services.analitika import jurnal as J
    from bot.services.oquv import takrorlash as T

    r = await _takror(session, user, int(callback.data.split(":")[2]))
    if r is None or r.status not in T.OCHIQ:
        await bildirgi.bildir(callback, "Bu takror yakunlangan", ogoh=True)
        return
    savollar = await T.katta_takror_savollari(session, user, r)
    await T.boshla(session, r)
    await session.commit()
    J.yoz(user.id, J.REVIEW_START, subject_id=r.subject_id, screen="Katta takror",
          idempotency_key=f"review_start:{r.id}", metadata_json={"turi": T.CUMULATIVE, "blok": r.block_no})
    await state.update_data(ktk_id=r.id, ktk_q=savollar, ktk_i=0, ktk_javob={}, ktk_vaqt=None,
                            # Kvota FAN bo'yicha hisoblanadi — takrorning fani
                            # eslab qolinadi, aks holda joriy fan ishlatilardi.
                            ktk_fan=r.subject_id)
    await bildirgi.bildir(callback)
    await _savol(callback.message, state, session, user)


async def _savol(message, state: FSMContext, session, user: User):
    from bot.services.oquv import kvota as kvota_srv

    data = await state.get_data()
    q, i = data.get("ktk_q", []), data.get("ktk_i", 0)
    if i >= len(q):
        await _yakun(message, state, session, user)
        return
    # 19.09.2026: kunlik chegaraning YAGONA manbasi `oquv/kvota.py`.
    # `tarif.chegara_tugadimi` eski `users.daily_test_count` ustuniga
    # qarardi va u bilan bu ekran boshqa oqimlardan uzilib qolgandi.
    if not await kvota_srv.ruxsatmi(session, user, data.get("ktk_fan")):
        await message.answer("Bugungi bepul savollar tugadi. Takrorni ertaga shu joyidan davom ettiramiz.",
                             reply_markup=_kb([[InlineKeyboardButton(text="🏠 Bosh sahifa",
                                                                     callback_data="jrn:topics")]]))
        return
    test = await session.get(Test, q[i])
    if test is None or not test.is_published:
        await state.update_data(ktk_i=i + 1)
        await _savol(message, state, session, user)
        return
    await state.update_data(ktk_vaqt=datetime.utcnow().isoformat())
    rows = [[InlineKeyboardButton(
        text=f"{o['id']}) {ui.qisqart(latex_render.to_unicode_inline(o['text']), 58)}",
        callback_data=f"ktk:ans:{data['ktk_id']}:{i}:{o['id']}")] for o in (test.options or [])]
    bosh = f"🔁 <b>Katta takror</b> · {i + 1}/{len(q)}\n"
    await message.answer(bosh + "\n" + _h(latex_render.to_unicode_inline(test.question_text)),
                         reply_markup=_kb(rows))


@router.callback_query(F.data.startswith("ktk:ans:"))
async def cb_answer(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, rid, idx, tanlov = callback.data.split(":", 4)
    data = await state.get_data()
    q, i = data.get("ktk_q", []), data.get("ktk_i", 0)
    javoblar = dict(data.get("ktk_javob") or {})
    # Ikki marta bosish yoki eski xabardagi tugma — yozilmaydi.
    if int(rid) != data.get("ktk_id") or int(idx) != i or i >= len(q) or str(q[i]) in javoblar:
        await bildirgi.bildir(callback)
        return
    test = await session.get(Test, q[i])
    if test is None:
        await bildirgi.bildir(callback)
        return
    soniya = None
    if data.get("ktk_vaqt"):
        soniya = max(0, int((datetime.utcnow() - datetime.fromisoformat(data["ktk_vaqt"])).total_seconds()))
    javoblar[str(q[i])] = None
    await state.update_data(ktk_javob=javoblar)
    from bot.services.oquv import javob_qabul as _qabul

    _natija = await _qabul.qabul_qil(session, user, test, tanlov, soniya)
    if _natija.holat == _qabul.KVOTA:
        await callback.answer(
            "Bugungi bepul savollaringiz yakunlandi", show_alert=True)
        return
    ok = _natija.togri
    javoblar[str(q[i])] = bool(ok)
    await state.update_data(ktk_javob=javoblar)
    belgi = "✅ To'g'ri" if ok else f"❌ Noto'g'ri. To'g'ri javob: <b>{_h(test.correct_option_id)}</b>"
    izoh = _h(latex_render.to_unicode_inline(test.explanation or ""))
    matn = f"{belgi}\n\n{izoh}" if izoh else belgi
    kb = _kb([[InlineKeyboardButton(text="➡️ Keyingisi", callback_data=f"ktk:next:{rid}:{i}")]])
    try:
        await callback.message.edit_text(matn[:4000], reply_markup=kb)
    except Exception:
        await callback.message.answer(matn[:4000], reply_markup=kb)
    await bildirgi.bildir(callback)


@router.callback_query(F.data.startswith("ktk:next:"))
async def cb_next(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, rid, idx = callback.data.split(":", 3)
    data = await state.get_data()
    if int(rid) != data.get("ktk_id") or int(idx) != data.get("ktk_i", 0):
        await bildirgi.bildir(callback)
        return
    await state.update_data(ktk_i=int(idx) + 1)
    await bildirgi.bildir(callback)
    await _savol(callback.message, state, session, user)


async def _yakun(message, state: FSMContext, session, user: User):
    from bot.services.analitika import jurnal as J
    from bot.services.oquv import takrorlash as T

    data = await state.get_data()
    r = await _takror(session, user, data.get("ktk_id") or 0)
    await state.update_data(ktk_id=None, ktk_q=[], ktk_i=0, ktk_javob={})
    if r is None:
        return
    javoblar = {int(k): bool(v) for k, v in (data.get("ktk_javob") or {}).items() if v is not None}
    natija = await T.katta_takrorni_yakunla(session, r, javoblar)
    await session.commit()
    J.yoz(user.id, J.REVIEW_FINISH, subject_id=r.subject_id, screen="Katta takror",
          idempotency_key=f"review_finish:{r.id}",
          metadata_json={"turi": T.CUMULATIVE, "foiz": natija.foiz, "zaif": len(natija.zaif_mavzular)})
    satrlar = [f"🏁 <b>Katta takror yakunlandi</b>", "",
               f"To'g'ri: <b>{natija.togri}/{natija.jami}</b> · {natija.foiz}%"]
    rows = []
    if natija.yaxshi:
        satrlar += ["", "✅ Mavzular esda turibdi. Davom etamiz!"]
    else:
        nomlar = dict((await session.execute(select(Topic.id, Topic.name_uz_lat).where(
            Topic.id.in_(natija.zaif_mavzular or [-1])))).all())
        satrlar += ["", f"Takrorlashda <b>{len(natija.zaif_mavzular)}</b> ta mavzuda ko'proq xato bo'ldi:"]
        satrlar += [f"   • {_h(nomlar.get(m, '—'))}" for m in natija.zaif_mavzular[:5]]
        satrlar += ["", "<i>Joriy mavzuingiz o'z joyida — bu faqat tavsiya.</i>"]
        if natija.zaif_mavzular:
            m = natija.zaif_mavzular[0]
            rows += [[InlineKeyboardButton(text="📖 Nazariyani qayta ko'rish", callback_data=f"jrn:nazariya:{m}")],
                     [InlineKeyboardButton(text="🎬 Videoni qayta ko'rish", callback_data=f"jrn:video:{m}")],
                     [InlineKeyboardButton(text="🔁 Yana mashq", callback_data=f"jrn:start:{m}")]]
    rows.append([InlineKeyboardButton(text="📚 Davom etish", callback_data="jrn:topics")])
    await message.answer("\n".join(satrlar), reply_markup=_kb(rows))
