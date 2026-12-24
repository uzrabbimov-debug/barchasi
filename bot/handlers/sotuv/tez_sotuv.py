# -*- coding: utf-8 -*-
"""⚡ Tez sotuv — chekni forward qiling, ikki tugma bosing, tamom.

NEGA. «➕ Yangi sotuv» oqimi to'qqiz-o'n qadam: ism, familiya, telefon,
tarif, muddat… Admin kuniga o'nlab 29 000 lik qo'llanma sotadi va bu
oqimdan voz kechdi — 10-oktabrdan keyin bazaga bitta ham sotuv
yozilmagan. Bu yerda yo'l qisqa:

    chek (rasm yoki PDF) → fan → mahsulot → ✅ yozildi

Ism forward qilingan xabardan olinadi; yashirilgan bo'lsa, so'raladi.

FAQAT SOTUV YOZUVI. Obuna ochilmaydi va uzaytirilmaydi
(`obuna.sotuv_qayd`). Kurs uchun premium avvalgidek alohida beriladi.

IKKI MARTA YOZILMAYDI. Chekning `file_unique_id` si izohga
`[chek:…]` bo'lib tushadi; o'sha chek yana kelsa, bot ogohlantiradi.

XABAR YO'Q. Paneldagi «Yangi sotuv» dan farqli o'laroq, bosh adminlarga
har sotuv uchun alohida xabar ketmaydi — sotuvlar kunlik hisobotda.

XATO BO'LSA. «↩️ Bekor qilish» yozuvni o'chirmaydi — holatini `bekor`
qiladi; hisobotlar faqat `paid` ni sanaydi.

BIR NECHTA CHEK BIRDAN. Har bir chek o'z tokeni bilan `KUTISH` da
turadi, tugmalari ham o'ziniki — FSM dagi bitta joyda oxirgi chek
oldingilarini bosib ketardi. Bot qayta ishga tushsa ro'yxat bo'shaydi,
eski tugma «eskirdi» deydi.

CHEK GURUHLARI (2-noyabr). Yozilgan chek o'sha fanning yopiq guruhiga,
«📚 Kitob» yoki «🎓 Oylik kurs» mavzusiga o'zi tushadi; ostidan bitta
qator: #raqam · ism · mahsulot · summa · kim yozdi. Bekor qilinsa,
mavzuga «↩️ bekor qilindi» yoziladi. Guruhlar ro'yxati —
data/chek_guruhlar.json (botni qayta ishga tushirmasdan o'zgartirsa
bo'ladi). Guruhga tushmasa ham sotuv yozilaveradi — faqat logga xato.
"""
from __future__ import annotations

import json
import logging
import os
import re
import secrets
import time
from datetime import datetime, timedelta
from html import escape as _h
from pathlib import Path
from typing import Optional

from aiogram import F, Router
from aiogram.filters import Filter, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery
from aiogram.types import InlineKeyboardButton as KB
from aiogram.types import InlineKeyboardMarkup, Message, ReplyParameters
from sqlalchemy import func, select

from bot.database import Subject, User
from bot.handlers.sotuv.sotuv_panel import _fan_nomi, _huquqmi, _sotuv_fanlari
from bot.models_sotuv import Sale
from bot.services.sotuv import huquq as H
from bot.services.sotuv import obuna as O

log = logging.getLogger(__name__)
router = Router()


class TezSotuv(StatesGroup):
    chek = State()    # «⚡ Tez sotuv» bosildi — chek kutilmoqda
    summa = State()   # «boshqa summa» tanlandi — raqam kutilmoqda
    ism = State()     # forwarddan ism chiqmadi — ism kutilmoqda


# (kod, tugma, mahsulot turi, bazadagi nomi, summa; None — admin yozadi)
def mahsulotlar(fan=None) -> tuple:
    """Narxlar yagona fayldan; tugma va yoziladigan summa doim bir xil."""
    from bot.services import narxlar as N
    kod = {5: "tarix", 9: "geografiya"}.get(fan)
    nom = {4: "fizika", 5: "tarix", 9: "geografiya", 8: "onatili", 7: "biologiya", 1: "matematika"}.get(fan)
    k, oy, a = N.get("kitob", nom), N.get("kurs_oy", nom), N.get("teacher_book")
    s = lambda n: f"{n:,}".replace(",", " ")          # noqa: E731
    q = [("q1", f"📘 Qo'llanma · {s(k)}", "kitob", "Qo'llanma (1 ta)", k),
         ("q2", f"📚 2 ta qo'llanma · {s(2 * k)}", "kitob", "Qo'llanma (2 ta)", 2 * k),
         ("oy", f"🎓 Oylik kurs · {s(oy)}", "kurs", "Oylik kurs", oy)]
    if fan == 4:
        q.insert(2, ("at", f"📗 Attestatsiya to'plami · {s(a)}", "kitob", "Attestatsiya to'plami", a))
    if kod and N.bor("kurs_intensiv", kod):
        i = N.get("kurs_intensiv", kod)
        q.append(("in", f"🔥 Intensiv · {s(i)}", "kurs", "Intensiv kurs", i))
    q += [("xk", "✏️ Qo'llanma — boshqa summa", "kitob", "Qo'llanma", None), ("xs", "✏️ Kurs — boshqa summa", "kurs", "Kurs", None)]
    return tuple(q)


def _mah(d: dict) -> dict:
    """Tugmalar chizilgan paytdagi ro'yxat: keyin narx o'zgarsa ham admin ko'rgan summa yoziladi."""
    return {m[0]: m for m in d.get("mahsulotlar") or mahsulotlar(d.get("fan"))}


def _tugmalar(tok: str) -> tuple:
    d = KUTISH.get(tok)
    if d is None:
        return mahsulotlar()
    d["mahsulotlar"] = mahsulotlar(d.get("fan"))
    return d["mahsulotlar"]


KUTISH: dict[str, dict] = {}
UMR = 24 * 3600
ISMSIZ = "Ismsiz (chek)"


# ─────────────────────────── yordamchi ───────────────────────────

def _tozala() -> None:
    eski = time.time() - UMR
    for k in [k for k, v in KUTISH.items() if v["t"] < eski]:
        KUTISH.pop(k, None)


def _yuboruvchi(m: Message) -> str:
    """Forward qilingan chek kimdan kelgan — ism shundan olinadi."""
    fo = getattr(m, "forward_origin", None)
    if fo is None:
        return ""
    u = getattr(fo, "sender_user", None)
    if u is not None:
        return " ".join(x for x in (u.first_name, u.last_name) if x).strip()[:120]
    nom = getattr(fo, "sender_user_name", None)
    if nom:
        return nom.strip()[:120]
    ch = getattr(fo, "chat", None) or getattr(fo, "sender_chat", None)
    return ((getattr(ch, "title", "") or "").strip()[:120]) if ch else ""


def _yuboruvchi_id(m: Message) -> Optional[int]:
    """Chekni yuborgan o'quvchining Telegram id si (yashirilmagan bo'lsa).
    Sotuvni botdagi hisobiga bog'lash uchun: shunda o'quvchi botga qaysi
    havoladan (reklama, kanal, konkurs) kelgani sotuv bilan birga ko'rinadi."""
    u = getattr(getattr(m, "forward_origin", None), "sender_user", None)
    return int(u.id) if u is not None and getattr(u, "id", None) else None


def _toshkent(dt: Optional[datetime]) -> str:
    return (dt + timedelta(hours=5)).strftime("%d.%m %H:%M") if dt else "—"


def _bugun_boshi() -> datetime:
    """Bugun 00:00 Toshkent vaqti — UTC da (bazada vaqt UTC)."""
    t = datetime.utcnow() + timedelta(hours=5)
    return t.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(hours=5)


async def _chek_bormi(session, uid: str) -> Optional[Sale]:
    belgi = f"[chek:{uid}]"
    qator = (await session.execute(
        select(Sale).where(Sale.note.like(f"%{belgi}%"),
                           Sale.payment_status != "bekor")
        .order_by(Sale.id))).scalars().all()
    # LIKE da «_» har qanday belgiga mos keladi — aniq tekshiramiz.
    return next((s for s in qator if belgi in (s.note or "")), None)


async def _fanlar(session, user: User) -> list[Subject]:
    ruxsat = await _sotuv_fanlari(session, user)
    q = select(Subject).order_by(Subject.order)
    if ruxsat is None:
        q = q.where(Subject.is_active.is_(True))
    else:
        q = q.where(Subject.id.in_(list(ruxsat) or [-1]))
    return list((await session.execute(q)).scalars())


async def _bugun(session, user: User) -> tuple[int, int]:
    n, s = (await session.execute(
        select(func.count(Sale.id), func.coalesce(func.sum(Sale.amount_paid), 0))
        .where(Sale.sales_admin_id == user.id, Sale.payment_status == "paid",
               Sale.created_at >= _bugun_boshi()))).one()
    return int(n or 0), int(s or 0)


def _x_kb(tok: str) -> list:
    return [KB(text="✖️ Bu sotuv cheki emas", callback_data=f"tz:x:{tok}")]


async def _eskirdi(callback: CallbackQuery) -> None:
    await callback.answer(
        "Bu tugma eskirdi (bot yangilangan bo'lishi mumkin). "
        "Chekni qaytadan forward qiling.", show_alert=True)


async def _tahrir(nishon: Message, matn: str, kb: Optional[InlineKeyboardMarkup]) -> None:
    try:
        await nishon.edit_text(matn, reply_markup=kb)
    except Exception:
        await nishon.answer(matn, reply_markup=kb)


# ─────────────────────────── chek guruhlari ───────────────────────────

GURUH_FAYL = Path(os.environ.get("CHEK_GURUHLAR", "/root/uzzehn/data/chek_guruhlar.json"))
_kesh: list = [None, {}]   # [mtime, ma'lumot]


def _guruhlar() -> dict:
    """{fan kodi: {"chat": -100…, "nom": "Tarix", "kitob": 2, "kurs": 3}}"""
    try:
        mt = GURUH_FAYL.stat().st_mtime
    except OSError:
        return {}
    if mt != _kesh[0]:
        try:
            _kesh[1] = json.loads(GURUH_FAYL.read_text(encoding="utf-8"))
            _kesh[0] = mt
        except Exception:
            log.exception("chek_guruhlar.json o'qilmadi")
    return _kesh[1] if isinstance(_kesh[1], dict) else {}


async def _fan_kodi(session, fan_id) -> Optional[str]:
    try:
        s = await session.get(Subject, int(fan_id))
        return s.code if s is not None else None
    except Exception:
        return None


def _mavzu(g: dict, tur: str) -> dict:
    m = g.get(tur)
    return {"message_thread_id": int(m)} if m else {}


async def _guruhga(bot, d: dict, fan_kod: Optional[str], tur: str, sale_id: int,
                   nom: str, sotuvchi: str) -> Optional[str]:
    """Chekni fan guruhiga tashlaydi. Qaytaradi: guruh nomi yoki None."""
    g = _guruhlar().get(fan_kod or "")
    if not g or bot is None:
        return None
    chat, k = int(g["chat"]), _mavzu(g, tur)
    imzo = (f"<b>#{sale_id}</b> · {_h(d.get('ism') or ISMSIZ)} · {_h(nom)} · "
            f"<b>{O.pul(d.get('summa') or 0)}</b> · ✍️ {_h(sotuvchi or '—')}")
    yub = None
    if d.get("msg_chat") and d.get("msg_id"):
        try:   # forward — o'quvchining ismi «kimdan» bo'lib qoladi
            yub = await bot.forward_message(chat, d["msg_chat"], d["msg_id"],
                                            disable_notification=True, **k)
        except Exception:
            log.warning("Chek guruhga forward bo'lmadi — fayl qilib yuboriladi", exc_info=True)
    try:
        if yub is not None:
            await bot.send_message(chat, imzo, disable_notification=True,
                                   reply_parameters=ReplyParameters(
                                       message_id=yub.message_id,
                                       allow_sending_without_reply=True), **k)
        else:
            yubor = bot.send_photo if d.get("chek_tur") == "photo" else bot.send_document
            await yubor(chat, d["chek_id"], caption=imzo, disable_notification=True, **k)
    except Exception:
        log.exception("Chek guruhga tushmadi (sotuv #%s)", sale_id)
        return None if yub is None else g.get("nom") or fan_kod
    return g.get("nom") or fan_kod


async def _guruhga_bekor(bot, session, sale: Sale) -> None:
    if bot is None or "tez sotuv" not in (sale.note or ""):
        return
    g = _guruhlar().get(await _fan_kodi(session, sale.subject_id) or "")
    if not g:
        return
    try:
        await bot.send_message(int(g["chat"]),
                               f"↩️ <b>#{sale.id} bekor qilindi</b> — hisobga kirmaydi.",
                               disable_notification=True, **_mavzu(g, sale.product or ""))
    except Exception:
        log.exception("Bekor xabari guruhga tushmadi (sotuv #%s)", sale.id)


class Sotuvchi(Filter):
    """Faqat sotuv huquqi borlar. Boshqalarning rasmi keyingi
    handlerlarga (oxir-oqibat `oxirgi_chora` ga) o'tib ketadi."""

    async def __call__(self, message: Message, session=None,
                       user: Optional[User] = None) -> bool:
        if session is None or user is None:
            return False
        try:
            return await _huquqmi(session, user)
        except Exception:
            log.exception("Tez sotuv: huquq tekshirilmadi")
            return False


# ─────────────────────────── kirish ───────────────────────────

@router.callback_query(F.data == "tz:boshla")
async def cb_boshla(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not await _huquqmi(session, user):
        await callback.answer("Ruxsat yo'q", show_alert=True)
        return
    await state.set_state(TezSotuv.chek)
    await callback.answer()
    await callback.message.answer(
        "⚡ <b>Tez sotuv</b>\n\n"
        "O'quvchi yuborgan chekni — rasm yoki PDF — shu yerga <b>forward</b> qiling.\n"
        "Bir nechtasini birdan tashlasangiz ham bo'ladi: har biriga o'z tugmalari chiqadi.\n\n"
        "<i>Keyingi safar bu tugmani bosish shart emas — chekni botga "
        "to'g'ridan-to'g'ri forward qilsangiz kifoya.</i>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [KB(text="◀️ Orqaga", callback_data="sa:bosh")]]))


@router.message(TezSotuv.chek, F.text)
async def chek_kutilmoqda(message: Message):
    await message.answer(
        "🧾 Chekni <b>rasm yoki PDF</b> qilib forward qiling — matn emas.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [KB(text="◀️ Sotuv paneli", callback_data="sa:bosh")]]))


@router.message(StateFilter(None, TezSotuv.chek, TezSotuv.summa, TezSotuv.ism),
                F.chat.type == "private", F.photo | F.document, Sotuvchi())
async def chek_keldi(message: Message, state: FSMContext, session, user: User):
    if message.document is not None:
        from bot.handlers.sotuv import qollanma as _ql
        if _ql.kitob_faylimi(message.document):
            # Kitob PDF'i chek emas (15.11.2026). Holati bo'sh adminni qo'llanma oqimi
            # oldinroq ushlaydi; bu yerga tez sotuv holatidagi admin yoki sotuvchi keladi.
            if _ql._adminmi(user, message.from_user.id):
                await _ql.kitob_pdf_qabul(message, message.bot)
            else:
                await message.reply("📚 Bu fayl kitob PDF'iga o'xshaydi — chek sifatida yozilmadi.\n"
                                    "Chek bo'lsa, rasm (skrinshot) qilib yuboring.")
            return
    if message.photo:
        f = message.photo[-1]
        fid, tur = f.file_id, "photo"
    else:
        f = message.document
        fid, tur = f.file_id, "document"
    uid = f.file_unique_id
    _tozala()

    bor = await _chek_bormi(session, uid)
    if bor is not None:
        await message.reply(
            f"⚠️ Bu chek allaqachon yozilgan: <b>#{bor.id}</b> · {O.pul(bor.amount_paid)} · "
            f"{_toshkent(bor.created_at)}.\nQayta yozilmadi.")
        return

    tok = secrets.token_hex(4)
    KUTISH[tok] = dict(t=time.time(), chek_id=fid, chek_tur=tur, uid=uid,
                       ism=_yuboruvchi(message), tg=_yuboruvchi_id(message),
                       fan=None, mah=None, summa=None,
                       izoh=" ".join((message.caption or "").split())[:200],
                       msg_chat=getattr(getattr(message, "chat", None), "id", None),
                       msg_id=getattr(message, "message_id", None))
    fanlar = await _fanlar(session, user)
    if not fanlar:
        KUTISH.pop(tok, None)
        await message.reply("Sizga sotuv uchun fan biriktirilmagan — bosh adminga yozing.")
        return
    if len(fanlar) == 1:
        KUTISH[tok]["fan"] = fanlar[0].id
        await message.reply(await _mahsulot_matn(session, tok),
                            reply_markup=_mahsulot_kb(tok))
        return
    qatorlar, juft = [], []
    for s in fanlar:
        juft.append(KB(text=f"{s.icon} {s.name_uz_lat}", callback_data=f"tz:f:{tok}:{s.id}"))
        if len(juft) == 2:
            qatorlar.append(juft)
            juft = []
    if juft:
        qatorlar.append(juft)
    qatorlar.append(_x_kb(tok))
    ism = KUTISH[tok]["ism"]
    await message.reply(
        "🧾 <b>Chek qabul qilindi</b>\n"
        f"👤 {_h(ism) if ism else '<i>ism ko‘rinmadi — keyin so‘rayman</i>'}\n\n"
        "📚 <b>Qaysi fan?</b>",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))


# ─────────────────────────── fan va mahsulot ───────────────────────────

def _mahsulot_kb(tok: str) -> InlineKeyboardMarkup:
    qatorlar = [[KB(text=m[1], callback_data=f"tz:m:{tok}:{m[0]}")] for m in _tugmalar(tok)]
    qatorlar.append(_x_kb(tok))
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def _mahsulot_matn(session, tok: str) -> str:
    d = KUTISH[tok]
    return ("🧾 <b>Chek qabul qilindi</b>\n"
            f"👤 {_h(d['ism']) if d['ism'] else '<i>ism ko‘rinmadi — keyin so‘rayman</i>'}\n"
            f"📚 {_h(await _fan_nomi(session, d['fan']))}\n\n"
            "🛒 <b>Nima sotildi?</b>")


@router.callback_query(F.data.startswith("tz:f:"))
async def cb_fan(callback: CallbackQuery, session, user: User):
    _, _, tok, fan = callback.data.split(":")
    d = KUTISH.get(tok)
    if d is None:
        await _eskirdi(callback)
        return
    if not await _huquqmi(session, user, int(fan)):
        await callback.answer("Bu fanda ruxsatingiz yo'q", show_alert=True)
        return
    d["fan"] = int(fan)
    await callback.answer()
    await _tahrir(callback.message, await _mahsulot_matn(session, tok), _mahsulot_kb(tok))


@router.callback_query(F.data.startswith("tz:m:"))
async def cb_mahsulot(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, tok, kod = callback.data.split(":")
    d = KUTISH.get(tok)
    if d is None or not d.get("fan") or kod not in _mah(d):
        await _eskirdi(callback)
        return
    d["mah"] = kod
    MAH = _mah(d)
    await callback.answer()
    if MAH[kod][4] is None:
        await state.set_state(TezSotuv.summa)
        await state.update_data(tz_tok=tok)
        await _tahrir(callback.message,
                      f"✏️ <b>{_h(MAH[kod][3])}</b> — necha so'm to'landi?\n"
                      "Faqat summani yozing, masalan: <code>80000</code>",
                      InlineKeyboardMarkup(inline_keyboard=[_x_kb(tok)]))
        return
    d["summa"] = MAH[kod][4]
    await _davom(callback.message, state, session, user, tok)


@router.message(TezSotuv.summa, F.text)
async def q_summa(message: Message, state: FSMContext, session, user: User):
    tok = (await state.get_data()).get("tz_tok")
    d = KUTISH.get(tok or "")
    if d is None:
        await state.set_state(None)
        await message.answer("Bu chek eskirdi — qaytadan forward qiling.")
        return
    m = re.search(r"\d[\d\s.,]*", message.text or "")
    summa = int(re.sub(r"\D", "", m.group())) if m else 0
    if not 1_000 <= summa <= 50_000_000:
        await message.answer("Summani raqam bilan yozing, masalan: <code>80000</code>")
        return
    d["summa"] = summa
    await state.set_state(None)
    await _davom(message, state, session, user, tok, yangi=True)


async def _davom(nishon: Message, state: FSMContext, session, user: User,
                 tok: str, yangi: bool = False) -> None:
    d = KUTISH[tok]
    if d["ism"]:
        await _saqla(nishon, session, user, tok, yangi=yangi)
        return
    await state.set_state(TezSotuv.ism)
    await state.update_data(tz_tok=tok)
    matn = (f"👤 O'quvchining <b>ismi</b>? ({O.pul(d['summa'])}, "
            f"{_h(_mah(d)[d['mah']][3])})\nYozing yoki pastdagi tugmani bosing.")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [KB(text="Ismsiz saqlash", callback_data=f"tz:i:{tok}")], _x_kb(tok)])
    if yangi:
        await nishon.answer(matn, reply_markup=kb)
    else:
        await _tahrir(nishon, matn, kb)


@router.message(TezSotuv.ism, F.text)
async def q_ism(message: Message, state: FSMContext, session, user: User):
    tok = (await state.get_data()).get("tz_tok")
    d = KUTISH.get(tok or "")
    if d is None:
        await state.set_state(None)
        await message.answer("Bu chek eskirdi — qaytadan forward qiling.")
        return
    ism = " ".join((message.text or "").split())[:120]
    if len(ism) < 2:
        await message.answer("Ismni yozing (kamida 2 harf).")
        return
    d["ism"] = ism
    await state.set_state(None)
    await _saqla(message, session, user, tok, yangi=True)


@router.callback_query(F.data.startswith("tz:i:"))
async def cb_ismsiz(callback: CallbackQuery, state: FSMContext, session, user: User):
    tok = callback.data.split(":")[2]
    d = KUTISH.get(tok)
    if d is None or not d.get("summa"):
        await _eskirdi(callback)
        return
    d["ism"] = ISMSIZ
    if await state.get_state() == TezSotuv.ism.state:
        await state.set_state(None)
    await callback.answer()
    await _saqla(callback.message, session, user, tok)


@router.callback_query(F.data.startswith("tz:x:"))
async def cb_emas(callback: CallbackQuery, state: FSMContext):
    tok = callback.data.split(":")[2]
    KUTISH.pop(tok, None)
    if await state.get_state() in (TezSotuv.summa.state, TezSotuv.ism.state):
        await state.set_state(None)
    await callback.answer("Yozilmadi")
    await _tahrir(callback.message, "✖️ Bu chek sotuv sifatida yozilmadi.", None)


# ─────────────────────────── saqlash ───────────────────────────

async def _saqla(nishon: Message, session, user: User, tok: str, yangi: bool = False) -> None:
    d = KUTISH.get(tok)
    if d is None:
        await nishon.answer("Bu chek eskirdi — qaytadan forward qiling.")
        return
    _, _, tur, nom, _ = _mah(d)[d["mah"]]
    if not await _huquqmi(session, user, d["fan"]):
        await nishon.answer("Bu fanda sotuv huquqingiz yo'q.")
        return
    bor = await _chek_bormi(session, d["uid"])
    if bor is not None:
        KUTISH.pop(tok, None)
        await nishon.answer(f"⚠️ Bu chek allaqachon yozilgan: <b>#{bor.id}</b>. Qayta yozilmadi.")
        return
    izoh = f"⚡ tez sotuv [chek:{d['uid']}]" + (f" · {d['izoh']}" if d["izoh"] else "")
    try:
        sale, mijoz = await O.sotuv_qayd(
            session, first_name=d["ism"], last_name="", phone="",
            subject_id=int(d["fan"]), product=tur, product_name=nom,
            amount_paid=int(d["summa"]), payment_method="karta", note=izoh,
            sales_admin_id=user.id, receipt_file_id=d["chek_id"],
            receipt_kind=d["chek_tur"])
        if d.get("tg"):
            # O'quvchi botda bo'lsa — sotuv uning hisobiga bog'lanadi.
            u = (await session.execute(
                select(User).where(User.tg_user_id == int(d["tg"])))).scalar_one_or_none()
            if u is not None:
                if mijoz.user_id is None:
                    mijoz.user_id = u.id
                sale.user_id = u.id
        await session.commit()
    except Exception:
        await session.rollback()
        log.exception("Tez sotuv saqlanmadi")
        await nishon.answer("❌ Saqlashda xato — hech narsa yozilmadi. "
                            "Chekni qaytadan forward qiling.")
        return
    # Meta'ga «xarid» signali: faqat reklama orqali kelgan xaridorga, fonda.
    # Kutmaydi va xato chiqarmaydi — sotuv oqimi o‘zgarmaydi.
    try:
        from bot.services.sotuv import reklama_bosish as _rb
        _rb.xarid_fonda(sale)
    except Exception:  # noqa: BLE001
        pass
    KUTISH.pop(tok, None)
    fan = await _fan_nomi(session, d["fan"])
    n, s = await _bugun(session, user)
    guruh = await _guruhga(getattr(nishon, "bot", None), d, await _fan_kodi(session, d["fan"]),
                           tur, sale.id, nom, getattr(user, "first_name", "") or "")
    matn = ("✅ <b>Yozildi</b> · #{id}\n\n"
            "👤 {ism}\n📚 {fan} · {nom}\n💰 <b>{pul}</b>\n\n"
            "📊 Bugun siz yozgan sotuvlar: <b>{n} ta</b> · {s}").format(
        id=sale.id, ism=_h(d["ism"]), fan=_h(fan), nom=_h(nom),
        pul=O.pul(d["summa"]), n=n, s=O.pul(s))
    if guruh:
        matn += f"\n📥 Chek «{_h(guruh)} cheklari» guruhiga tushdi"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [KB(text="↩️ Bekor qilish", callback_data=f"tz:b:{sale.id}")]])
    # Bosh adminlarga har sotuv haqida alohida xabar YUBORILMAYDI
    # (1-noyabr qarori): ular sotuvlarni kunlik hisobotdan ko'radi.
    if yangi:
        await nishon.answer(matn, reply_markup=kb)
    else:
        await _tahrir(nishon, matn, kb)


@router.callback_query(F.data.startswith("tz:b:"))
async def cb_bekor(callback: CallbackQuery, session, user: User):
    try:
        sid = int(callback.data.split(":")[2])
    except ValueError:
        await _eskirdi(callback)
        return
    sale = (await session.execute(select(Sale).where(Sale.id == sid))).scalar_one_or_none()
    if sale is None or sale.payment_status != "paid":
        await callback.answer("Bu sotuv allaqachon bekor qilingan.", show_alert=True)
        return
    h = await H.yukla(session, user)
    if sale.sales_admin_id != user.id and not h.bosh_admin:
        await callback.answer("Faqat o'zingiz yozgan sotuvni bekor qila olasiz.", show_alert=True)
        return
    if datetime.utcnow() - sale.created_at > timedelta(hours=24):
        await callback.answer("24 soatdan oshgan — bosh adminga yozing.", show_alert=True)
        return
    sale.payment_status = "bekor"
    sale.note = (sale.note or "") + f" · bekor qilindi {_toshkent(datetime.utcnow())}"
    sale.updated_at = datetime.utcnow()
    await session.commit()
    await _guruhga_bekor(getattr(callback, "bot", None) or getattr(callback.message, "bot", None),
                         session, sale)
    await callback.answer("Bekor qilindi")
    await _tahrir(callback.message,
                  f"↩️ <b>#{sale.id} bekor qilindi</b> — hisobotga kirmaydi.\n"
                  "Chek to'g'ri bo'lsa, qaytadan forward qilib yozing.", None)


# ─────────────────────────── qorovul ───────────────────────────
# Chek guruhlarida bot JIM turadi: u yerda faqat o'zi chek tashlaydi.
# 2-noyabr: guruhga forward qilingan chekni admin_grant «💎 Premium
# berish» deb ushlab, tarif tugmalarini guruhga chiqarib yuborgan edi.
# Bu router dispetcherda ENG BIRINCHI turadi.

qorovul = Router()


def _guruh_chatlari() -> set:
    try:
        return {int(g["chat"]) for g in _guruhlar().values() if g.get("chat")}
    except Exception:
        return set()


@qorovul.message(F.chat.func(lambda c: c.type != "private" and c.id in _guruh_chatlari()))
async def chek_guruhida_jim(message: Message) -> None:
    return
