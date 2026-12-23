# -*- coding: utf-8 -*-
"""Moliya: tugmali kirim/xarajat kiritish va premium berishda haqiqiy to'lov (23.12.2026).

`mk:` — ➕ Xarajat / ➕ Kirim: summa → tur yoki fan → karta → sana → tasdiq.
`bt:` — premium to'lovi: qancha to'ladi → karta → chek → tasdiq.

Router boshqa matn/rasm ushlagichlaridan OLDIN ulanadi, lekin faqat o'z
holatlaridagi (FSM) xabarlarni oladi.
"""
from __future__ import annotations

import datetime as dt
import re
from contextlib import closing
from html import escape

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup, Message
from sqlalchemy import select

from bot.moliya import MoliyaError, som, tiyin
from bot.moliya.core import _today

router = Router(name="moliya_tugma")
YOZADI = ("super", "buxgalter", "admin")
TURLAR = ("Meta Target", "Telegram reklama", "Claude", "ChatGPT", "Server", "Video montaj",
          "Dizayn", "Xizmat haqi", "Administratorlar", "Bank komissiyasi", "Soliq", "Boshqa xarajatlar")
FANLAR = ("Tarix", "Fizika", "Geografiya", "Matematika", "Biologiya", "Ona tili")
KARTALAR = {"x": ("Uzum Bank", "TBC", "UZZEHN kartasi …6367", "Naqd pul"), "k": ("TBC", "Naqd pul")}
USUL = {"karta": "TBC karta", "naqd": "Naqd pul", "sovga": "Bepul"}


class Kirit(StatesGroup):
    summa = State()
    tanlov = State()
    sana = State()


class Tolov(StatesGroup):
    tanlov = State()
    summa = State()
    chek = State()


def summa_oqi(matn: str) -> int | None:
    """«199 000», «199000 so'm», «199 ming», «1,5 mln» → so'm. Tushunarsiz bo'lsa None."""
    t = re.sub(r"[‘’ʻʼ`]", "'", (matn or "").strip().lower())
    t = re.sub(r"\s*(so'm|som|sum|uzs)\.?$", "", t).strip()
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(ming|k|mln|million)", t)
    if m:
        kop = 1_000 if m.group(2) in ("ming", "k") else 1_000_000
        return round(float(m.group(1).replace(",", ".")) * kop)
    if re.fullmatch(r"\d{1,3}(?:[ \u00a0.,']\d{3})+|\d+", t):
        return int(re.sub(r"\D", "", t))
    return None


def sana_oqi(matn: str, bugun: str) -> str | None:
    """«21.12» yoki «21.12.2026». Kelajak sanasi qabul qilinmaydi."""
    m = re.fullmatch(r"(\d{1,2})[./-](\d{1,2})(?:[./-](\d{4}))?", (matn or "").strip())
    if not m:
        return None
    b = dt.date.fromisoformat(bugun)
    try:
        d = dt.date(int(m.group(3) or b.year), int(m.group(2)), int(m.group(1)))
        if not m.group(3) and d > b:
            d = d.replace(year=b.year - 1)
    except ValueError:
        return None
    return d.isoformat() if d <= b else None


def _s(n: int) -> str:
    return f"{int(n):,}".replace(",", " ")


def _kb(*qatorlar) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t, callback_data=c) for t, c in q] for q in qatorlar if q])


def _juft(xs):
    return [xs[i:i + 2] for i in range(0, len(xs), 2)]


def _moliya(uid):
    from bot.handlers.admin.moliya_bot import _m
    return _m(uid)


async def _matnmi(message: Message, state: FSMContext) -> None:
    """Raqamsiz matn — menyu tugmasi yoki buyruq: kiritish to'xtaydi, xabar o'z egasiga o'tadi."""
    if message.text.startswith("/") or not re.search(r"\d", message.text):
        await state.clear()
        raise SkipHandler


# ───────────────────── ➕ Xarajat / ➕ Kirim ─────────────────────

@router.callback_query(F.data.in_({"mk:x", "mk:k"}))
async def boshla(cb: CallbackQuery, state: FSMContext):
    m = _moliya(cb.from_user.id)
    with closing(m.con):
        if m.role_of(cb.from_user.id) not in YOZADI:
            return await cb.answer("Ruxsat yo‘q", show_alert=True)
    tur = cb.data[3:]
    await state.clear()
    await state.set_state(Kirit.summa)
    await state.update_data(tur=tur)
    await cb.message.answer(
        f"{'📤 <b>Yangi xarajat</b>' if tur == 'x' else '📥 <b>Yangi kirim</b>'}  ·  1/4\n\n"
        "Summani yozing.\n<i>Masalan: 199 000, 199 ming yoki 1,5 mln</i>",
        parse_mode="HTML", reply_markup=_kb([("❌ Bekor qilish", "mk:bekor")]))
    await cb.answer()


@router.callback_query(F.data == "mk:bekor")
async def bekor(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.message.edit_text("❌ Bekor qilindi. Hech narsa yozilmadi.")
    await cb.answer()


@router.message(Kirit.summa, F.text)
async def summa_keldi(message: Message, state: FSMContext):
    await _matnmi(message, state)
    n = summa_oqi(message.text)
    if not n or n < 1000 or n > 1_000_000_000:
        return await message.answer("Summani to‘liq yozing, masalan <code>199 000</code>.", parse_mode="HTML")
    d = await state.get_data()
    await state.update_data(summa=n)
    await state.set_state(Kirit.tanlov)
    m = _moliya(message.from_user.id)
    with closing(m.con):
        jadval, nomlar = (("expense_categories", TURLAR) if d["tur"] == "x" else ("subjects", FANLAR))
        bor = {r["name"]: r["id"] for r in m.con.execute(f"SELECT id,name FROM {jadval}")}
    tugma = [(n_, f"mk:t:{bor[n_]}") for n_ in nomlar if n_ in bor]
    if d["tur"] == "k":
        tugma.append(("❔ Fan aniq emas", "mk:t:0"))
    await message.answer(
        f"💵 <b>{_s(n)} so‘m</b>  ·  2/4\n\n" + ("Nimaga sarflandi?\n<i>Ustozga berilgan pul bu yerga yozilmaydi, "
        "u ustoz kassasiga o‘tkazma bo‘ladi.</i>" if d["tur"] == "x" else "Qaysi fandan tushdi?"),
        parse_mode="HTML", reply_markup=_kb(*_juft(tugma), [("❌ Bekor qilish", "mk:bekor")]))


async def _eskirgan(cb: CallbackQuery, state: FSMContext, *kerak) -> dict | None:
    d = await state.get_data()
    if all(k in d for k in kerak):
        return d
    await state.clear()
    await cb.answer("Bu oyna eskirgan, qaytadan boshlang", show_alert=True)
    return None


@router.callback_query(F.data.startswith("mk:t:"))
async def tur_tanlandi(cb: CallbackQuery, state: FSMContext):
    d = await _eskirgan(cb, state, "tur", "summa")
    if d is None:
        return
    tid = int(cb.data.split(":")[2])
    m = _moliya(cb.from_user.id)
    with closing(m.con):
        jadval = "expense_categories" if d["tur"] == "x" else "subjects"
        r = m.con.execute(f"SELECT name FROM {jadval} WHERE id=?", (tid,)).fetchone()
        kassa = {c["name"]: c["id"] for c in m.con.execute("SELECT id,name FROM cash_accounts WHERE active=1")}
    nom = r["name"] if r else "Fan aniq emas"
    await state.update_data(tid=tid, nom=nom)
    await cb.message.edit_text(
        f"💵 <b>{_s(d['summa'])} so‘m</b> · {escape(nom)}  ·  3/4\n\n"
        + ("Qaysi kartadan to‘landi?" if d["tur"] == "x" else "Pul qayerga tushdi?"),
        parse_mode="HTML",
        reply_markup=_kb(*_juft([(k, f"mk:c:{kassa[k]}") for k in KARTALAR[d["tur"]] if k in kassa]),
                         [("❌ Bekor qilish", "mk:bekor")]))
    await cb.answer()


@router.callback_query(F.data.startswith("mk:c:"))
async def karta_tanlandi(cb: CallbackQuery, state: FSMContext):
    d = await _eskirgan(cb, state, "tur", "summa", "nom")
    if d is None:
        return
    cid = int(cb.data.split(":")[2])
    m = _moliya(cb.from_user.id)
    with closing(m.con):
        kassa = m.con.execute("SELECT name FROM cash_accounts WHERE id=?", (cid,)).fetchone()["name"]
    await state.update_data(cid=cid, kassa=kassa)
    await cb.message.edit_text(
        f"💵 <b>{_s(d['summa'])} so‘m</b> · {escape(d['nom'])} · {escape(kassa)}  ·  4/4\n\nQaysi kuni?",
        parse_mode="HTML", reply_markup=_kb([("Bugun", "mk:d:0"), ("Kecha", "mk:d:1")],
                                             [("📅 Boshqa sana", "mk:d:x")], [("❌ Bekor qilish", "mk:bekor")]))
    await cb.answer()


@router.callback_query(F.data.startswith("mk:d:"))
async def sana_tanlandi(cb: CallbackQuery, state: FSMContext):
    d = await _eskirgan(cb, state, "tur", "summa", "nom", "cid")
    if d is None:
        return
    k = cb.data.split(":")[2]
    if k == "x":
        await state.set_state(Kirit.sana)
        await cb.message.edit_text("📅 Sanani yozing, masalan <code>21.12</code>", parse_mode="HTML",
                                   reply_markup=_kb([("❌ Bekor qilish", "mk:bekor")]))
        return await cb.answer()
    kun = (dt.date.fromisoformat(_today()) - dt.timedelta(days=int(k))).isoformat()
    await state.update_data(sana=kun)
    matn, kb = _tasdiq(cb.from_user.id, {**d, "sana": kun})
    await cb.message.edit_text(matn, parse_mode="HTML", reply_markup=kb)
    await cb.answer()


@router.message(Kirit.sana, F.text)
async def sana_keldi(message: Message, state: FSMContext):
    await _matnmi(message, state)
    kun = sana_oqi(message.text, _today())
    if not kun:
        return await message.answer("Sana tushunarsiz yoki hali kelmagan. Masalan: <code>21.12</code>", parse_mode="HTML")
    await state.set_state(Kirit.tanlov)
    await state.update_data(sana=kun)
    matn, kb = _tasdiq(message.from_user.id, await state.get_data())
    await message.answer(matn, parse_mode="HTML", reply_markup=kb)


def _tasdiq(uid: int, d: dict):
    m = _moliya(uid)
    jadval, ustun, sana = (("expense_records", "amount", "spent_at") if d["tur"] == "x"
                           else ("revenue_records", "total", "sold_at"))
    with closing(m.con):
        bor = m.con.execute(
            f"""SELECT COUNT(*) FROM {jadval} x JOIN journal_entries e ON e.id=x.entry_id
                WHERE e.status<>'void' AND e.reversed_by_id IS NULL AND x.{ustun}=? AND x.cash_account_id=?
                  AND ABS(julianday(substr(x.{sana},1,10))-julianday(?))<=1""",
            (tiyin(d["summa"]), d["cid"], d["sana"])).fetchone()[0]
    ogoh = (f"\n\n⚠️ Shu kunlarda xuddi shu summa va kartada {bor} ta yozuv bor. Takror emasligini tekshiring."
            if bor else "")
    kun = dt.date.fromisoformat(d["sana"]).strftime("%d.%m.%Y")
    return (f"{'📤 <b>Xarajat</b>' if d['tur'] == 'x' else '📥 <b>Kirim</b>'} — tekshiring\n\n"
            f"💵 <b>{_s(d['summa'])} so‘m</b>\n{'📂' if d['tur'] == 'x' else '📚'} {escape(d['nom'])}\n"
            f"💳 {escape(d['kassa'])}\n📅 {kun}{ogoh}",
            _kb([("✅ Saqlash", "mk:ok")], [("❌ Bekor qilish", "mk:bekor")]))


@router.callback_query(F.data == "mk:ok")
async def saqla(cb: CallbackQuery, state: FSMContext):
    d = await _eskirgan(cb, state, "tur", "summa", "nom", "cid", "sana")
    if d is None:
        return
    await state.clear()   # ikki marta bosilsa ikkinchi yozuv ochilmasin
    m = _moliya(cb.from_user.id)
    with closing(m.con):
        rol = m.role_of(cb.from_user.id)
        if rol not in YOZADI:
            return await cb.answer("Ruxsat yo‘q", show_alert=True)
        darrov = rol in ("super", "buxgalter")
        try:
            if d["tur"] == "x":
                eid = m.record_expense(spent_at=d["sana"], amount=tiyin(d["summa"]), title=d["nom"],
                                       category=d["tid"], cash_account_id=d["cid"], source="telegram", auto_post=darrov)
            else:
                eid = m.record_sale(sold_at=d["sana"], cash_account_id=d["cid"], unit_price=tiyin(d["summa"]),
                                    subject_id=d["tid"] or None, product_type="boshqa",
                                    product_name=f"{d['nom']} to‘lovi" if d["tid"] else "Kirim",
                                    source="telegram", auto_post=darrov)
        except (MoliyaError, ValueError) as e:
            await cb.message.edit_text(f"❌ Saqlanmadi: {escape(str(e))}")
            return await cb.answer()
    await cb.message.edit_text(
        f"✅ {'Xarajat' if d['tur'] == 'x' else 'Kirim'} #{eid} saqlandi" + ("" if darrov else " (tasdiq kutmoqda)")
        + f"\n\n💵 <b>{_s(d['summa'])} so‘m</b> · {escape(d['nom'])} · {escape(d['kassa'])}", parse_mode="HTML",
        reply_markup=_kb([("➕ Yana xarajat", "mk:x"), ("➕ Yana kirim", "mk:k")], [("📅 Bugungi hisobot", "ml:kun")]))
    await cb.answer("Saqlandi")


# ───────────────────── 💎 Premium to'lovi ─────────────────────

async def tolov_ekrani(session, state: FSMContext, target, kod: str, fan_id: int | None):
    """Premium berishning to'lov qadami. Summani admin kiritmaguncha premium ochilmaydi."""
    from bot.handlers.admin import admin_grant as G
    paket = G.PACKAGES[kod]
    hozir = dt.datetime.utcnow()
    uzaytirish = bool(target.premium_until and target.premium_until > hozir)
    if uzaytirish:
        fan_id = getattr(target, "premium_subject_id", None)
    tugash = (target.premium_until if uzaytirish else hozir) + dt.timedelta(days=paket["days"])
    bosh = (f"👤 {G._kim(target)}\n📚 Fan: <b>{await G._fan_nomi(session, fan_id)}</b>\n"
            f"📦 {paket['name']}\n📅 <b>{tugash.strftime('%d.%m.%Y')}</b> gacha ({paket['days']} kun)"
            + ("\n<i>Mavjud premium ustiga qo‘shiladi.</i>" if uzaytirish else ""))
    await state.clear()
    await state.set_state(Tolov.tanlov)
    await state.update_data(uid=target.id, kod=kod, fan=fan_id, bosh=bosh, narx=paket["price"])
    return (f"💎 <b>Premium berish</b>  ·  to‘lov\n\n{bosh}\n\n💰 <b>Qancha to‘ladi?</b>",
            _kb([(f"✅ {_s(paket['price'])} so‘m (tarif narxi)", "bt:narx")] if paket["price"] else [],
                [("✏️ Boshqa summa", "bt:boshqa"), ("🎁 Bepul", "bt:bepul")],
                [("◀️ Orqaga", f"berf:{target.id}:{fan_id or 0}"), ("❌ Bekor qilish", "bt:bekor")]))


def _karta_ekrani(d: dict):
    return (f"💎 <b>Premium berish</b>  ·  to‘lov\n\n{d['bosh']}\n💰 <b>{_s(d['summa'])} so‘m</b>\n\nPul qayerga tushdi?",
            _kb([("💳 TBC karta", "bt:k:karta"), ("💵 Naqd pul", "bt:k:naqd")], [("❌ Bekor qilish", "bt:bekor")]))


def _yakun(d: dict):
    if d["summa"]:
        tolov = (f"💰 To‘landi: <b>{_s(d['summa'])} so‘m</b> · {USUL[d['usul']]}\n"
                 + ("🧾 Chek biriktirildi" if d.get("chek") else "⚠️ Cheksiz"))
        if d["narx"] and d["summa"] != d["narx"]:
            tolov += f"\n<i>Tarif narxi {_s(d['narx'])} so‘m, farqi {_s(abs(d['narx'] - d['summa']))} so‘m.</i>"
    else:
        tolov = "🎁 <b>Bepul</b>, moliyaga kirim yozilmaydi"
    return (f"💎 <b>Premium berish</b> — tekshiring\n\n{d['bosh']}\n{tolov}\n\nTasdiqlansa, o‘quvchiga darrov xabar boradi.",
            _kb([("✅ Tasdiqlash", "bt:ok")],
                [("◀️ Summani o‘zgartirish", "bt:boshqa"), ("❌ Bekor qilish", "bt:bekor")]))


@router.callback_query(F.data.startswith("bt:"))
async def tolov_tugma(cb: CallbackQuery, state: FSMContext, session, user):
    from bot.handlers.admin import admin_grant as G
    if not G._admin(user):
        return await cb.answer("Faqat admin", show_alert=True)
    k = cb.data[3:]
    if k == "bekor":
        await state.clear()
        await cb.message.edit_text("❌ Bekor qilindi. Premium ochilmadi.")
        return await cb.answer()
    d = await _eskirgan(cb, state, "uid", "kod", "bosh")
    if d is None:
        return
    if k == "boshqa":
        await state.set_state(Tolov.summa)
        await cb.message.edit_text(f"{d['bosh']}\n\n✏️ Haqiqatda to‘langan summani yozing, masalan <code>150 000</code>",
                                   parse_mode="HTML", reply_markup=_kb([("❌ Bekor qilish", "bt:bekor")]))
        return await cb.answer()
    if k == "narx":
        d["summa"] = d["narx"]
        await state.update_data(summa=d["narx"])
        matn, kb = _karta_ekrani(d)
    elif k == "bepul":
        d.update(summa=0, usul="sovga", chek=None)
        await state.update_data(summa=0, usul="sovga", chek=None)
        matn, kb = _yakun(d)
    elif k in ("k:karta", "k:naqd") and d.get("summa"):
        await state.update_data(usul=k[2:], chek=None)
        await state.set_state(Tolov.chek)
        matn = (f"{d['bosh']}\n💰 <b>{_s(d['summa'])} so‘m</b> · {USUL[k[2:]]}\n\n"
                "🧾 Chek rasmini yoki PDF faylini yuboring.")
        kb = _kb([("Cheksiz davom etish", "bt:cheksiz")], [("❌ Bekor qilish", "bt:bekor")])
    elif k == "cheksiz" and d.get("usul"):
        await state.set_state(Tolov.tanlov)
        await state.update_data(chek=None)
        matn, kb = _yakun({**d, "chek": None})
    elif k == "ok" and "summa" in d and d.get("usul"):
        await state.clear()   # ikki marta bosilsa premium ikki marta ochilmasin
        target = (await session.execute(select(G.User).where(G.User.id == d["uid"]))).scalar_one_or_none()
        if not target:
            return await cb.answer("Foydalanuvchi topilmadi", show_alert=True)
        matn = await G._premium_ochish(session, cb.bot, target, d["kod"], user, d["fan"],
                                       summa=d["summa"], usul=d["usul"], chek=d.get("chek"))
        await cb.message.edit_text(matn, parse_mode="HTML")
        return await cb.answer()
    else:
        return await cb.answer("Bu oyna eskirgan, qaytadan boshlang", show_alert=True)
    await cb.message.edit_text(matn, parse_mode="HTML", reply_markup=kb)
    await cb.answer()


@router.message(Tolov.summa, F.text)
async def tolov_summa(message: Message, state: FSMContext):
    await _matnmi(message, state)
    n = summa_oqi(message.text)
    if n is None or (0 < n < 1000) or n > 100_000_000:
        return await message.answer("Summani to‘liq yozing, masalan <code>150 000</code>.", parse_mode="HTML")
    await state.set_state(Tolov.tanlov)
    d = await state.get_data()
    d["summa"] = n
    if n == 0:
        d.update(usul="sovga", chek=None)
    await state.set_data(d)
    matn, kb = _karta_ekrani(d) if n else _yakun(d)
    await message.answer(matn, parse_mode="HTML", reply_markup=kb)


@router.message(Tolov.chek, F.photo | F.document)
async def tolov_chek(message: Message, state: FSMContext):
    fayl = message.photo[-1].file_id if message.photo else message.document.file_id
    await state.set_state(Tolov.tanlov)
    await state.update_data(chek=fayl)
    matn, kb = _yakun(await state.get_data())
    await message.answer(matn, parse_mode="HTML", reply_markup=kb)
