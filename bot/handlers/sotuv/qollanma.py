# -*- coding: utf-8 -*-
"""📚 Qo'llanma do'koni — reklama/kanal havolasidan kelganlar uchun (11.11.2026).

HAVOLA. t.me/<bot>?start=qollanma_fizika | _tarix | _geografiya | _biologiya
(yoki ?start=qollanma — fan tanlanadi). Bu havoladan kirgan odam faqat
qo'llanma oqimini ko'radi: ma'lumot → namuna → kitob tanlash → to'lov →
chek → admin tasdig'i → PDF kodi bilan.

KATALOG. data/qollanma/katalog.json (chmod 600): narx, karta matni, har fan
uchun tavsif va kitoblar (PDF file_id, kod, namuna file_id). Hammasi admin
panelidan (/qadmin) to'ldiriladi — kodda karta raqami ham, PDF kodlari ham
yo'q.

BUYURTMA. `qollanma_buyurtma` jadvali (o'zi yaratiladi). Holatlar:
tanlandi → tekshiruvda → tasdiqlandi | rad | bekor.

TASDIQ. Admin «✅ Tasdiqlash» bosganda: sotuv `obuna.sotuv_qayd` bilan
yoziladi (kitob — obuna ochilmaydi), chek fan guruhiga tushadi (tez sotuv
bilan bir xil), o'quvchiga har bir kitob PDF'i kodi bilan boradi. Chek
oldin tez sotuvda yozilgan bo'lsa — ikkinchi marta yozilmaydi.

ESLATMA. Kitob tanlab chek yubormaganlarga: 2 soatdan keyin bir marta,
24 soatdan keyin namuna bilan yana bir marta. Boshqa xabar yo'q.
"""
from __future__ import annotations

import asyncio
import io
import json
import logging
import os
import re
import secrets
import tempfile
import time
from datetime import datetime, timedelta
from html import escape as _esc
from pathlib import Path
from typing import Any, Optional

from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject, CommandStart, Filter, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile, CallbackQuery
from aiogram.types import InlineKeyboardButton as KB
from aiogram.types import InlineKeyboardMarkup, Message
from sqlalchemy import select, text

from bot.config import settings
from bot.database import SessionLocal, User, engine

log = logging.getLogger(__name__)
router = Router()


def _h(s) -> str:
    return _esc(str(s), quote=False)


ILDIZ = Path(__file__).resolve().parents[3]
PAPKA = ILDIZ / "data" / "qollanma"
KATALOG = PAPKA / "katalog.json"
ASL = PAPKA / "asl"                    # shaxsiy nusxa uchun asl PDF'lar (chmod 600)
FANLAR = ("fizika", "tarix", "geografiya", "biologiya")
NAMUNA_MAX = 19 * 1024 * 1024          # Bot API faqat 20 MB gacha yuklab oladi
YUKLASH_MAX = 49 * 1024 * 1024         # bot 50 MB gacha fayl yubora oladi
YENGIL_CHEGARA = 45 * 1024 * 1024      # bundan katta asl fayl rasmlari siqiladi
NAMUNA_BET = 6
SHRIFT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_ALIFBO = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

# ─────────────────────────── katalog ───────────────────────────

_SINF_T = [("t6", "6-sinf · Qadimgi dunyo tarixi")] + [
    (f"t{s}{k}", f"{s}-sinf · {n}") for s in range(7, 12)
    for k, n in (("u", "O'zbekiston tarixi"), ("j", "Jahon tarixi"))]

BOSHLANGICH = {
    "narx": 29000,          # qattiq-narx: ruxsat, ishlatilmaydi: narx yagona fayldan olinadi
    "karta": "",
    "fanlar": {
        "fizika": {
            "nom": "Fizika", "emoji": "⚡", "subject_id": 4, "guruh": "physics",
            "tavsif": [
                "Mavzulashtirilgan darslik-qo'llanma va Milliy sertifikat mock testlari qo'llanmasi",
                "Milliy sertifikat talablari asosida tuzilgan",
                "Elektron PDF — telefon va kompyuterda o'qiladi",
            ],
            "kitoblar": [
                {"id": "f1", "nom": "Fizika · mavzulashtirilgan darslik-qo'llanma"},
                {"id": "f2", "nom": "Fizika · Milliy sertifikat mock testlari"},
            ],
        },
        "tarix": {
            "nom": "Tarix", "emoji": "🏛", "subject_id": 5, "guruh": "history",
            "tavsif": [
                "6-sinf Qadimgi dunyo tarixi, 7–11-sinf O'zbekiston va Jahon tarixi",
                "335 mavzu, 2 182 bet",
                "Elektron PDF — telefon va kompyuterda o'qiladi",
            ],
            "kitoblar": [{"id": i, "nom": n} for i, n in _SINF_T],
        },
        "geografiya": {
            "nom": "Geografiya", "emoji": "🌍", "subject_id": 9, "guruh": "geography",
            "tavsif": [
                "5–10-sinf darsliklari mavzuma-mavzu, Avezov amaliy mashg'ulotlari va MS variantlari",
                "434 mavzu, 1 362 bet",
                "Xarita bilan ishlash va hisoblar — alohida",
                "Elektron PDF — telefon va kompyuterda o'qiladi",
            ],
            "kitoblar": [{"id": f"g{s}", "nom": f"{s}-sinf · Geografiya"} for s in range(5, 11)] + [
                {"id": "gav", "nom": "Avezov · amaliy mashg'ulotlar"},
                {"id": "gms", "nom": "Milliy sertifikat variantlari"},
            ],
        },
        "biologiya": {
            "nom": "Biologiya", "emoji": "🧬", "subject_id": 7, "guruh": "biology",
            "tavsif": [
                "5-sinfdan 11-sinfgacha barcha mavzular",
                "364 mavzu, 1 498 bet",
                "Rasmlar, jadvallar va qisqa xulosalar",
                "Milliy sertifikat talablari asosida tuzilgan",
                "Elektron PDF — telefon va kompyuterda o'qiladi",
            ],
            "kitoblar": [{"id": f"b{s}", "nom": f"{s}-sinf · Biologiya"} for s in range(5, 12)],
        },
    },
}

_kesh: dict[str, Any] = {"mt": None, "d": None}


def katalog() -> dict:
    """Katalogni o'qiydi (fayl o'zgarsa — qayta)."""
    try:
        mt = KATALOG.stat().st_mtime
    except OSError:
        PAPKA.mkdir(parents=True, exist_ok=True)
        saqla(json.loads(json.dumps(BOSHLANGICH)))
        mt = KATALOG.stat().st_mtime
    if mt != _kesh["mt"]:
        _kesh["d"] = json.loads(KATALOG.read_text(encoding="utf-8"))
        _kesh["mt"] = mt
    return _kesh["d"]


def saqla(d: dict) -> None:
    PAPKA.mkdir(parents=True, exist_ok=True)
    fd, yol = tempfile.mkstemp(dir=str(PAPKA), prefix=".k", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.chmod(yol, 0o600)
    os.replace(yol, KATALOG)
    _kesh["mt"] = None


def fan(kod: str) -> Optional[dict]:
    return katalog()["fanlar"].get(kod)


def kitob(kod: str, bid: str) -> Optional[dict]:
    f = fan(kod)
    if not f:
        return None
    return next((k for k in f["kitoblar"] if k["id"] == bid), None)


def narx(kod=None, bid=None) -> int:
    """Bitta kitob narxi: yagona narx faylidan. Attestatsiya to'plami (fx3) o'z narxida."""
    from bot.services import narxlar as _N
    return _N.get("teacher_book") if bid == "fx3" else _N.get("kitob", kod)


TOPLAM_CHEGIRMA = 50_000   # 18.11.2026: to'liq to'plam = kitoblar soni × narx − 50 000


def jami(kod: str, n: int, ids=None) -> int:
    """Tanlangan kitoblar summasi. Fanning HAMMA kitobi olinsa — katalogda tasdiqlangan to'plam narxi."""
    hamma = [k["id"] for k in (fan(kod) or {}).get("kitoblar") or []]
    if n > 1 and n == len(hamma):
        from bot.services import narxlar as _N
        s = sum(narx(kod, k) for k in hamma)
        return int(_N.hammasi().get(f"toplam_{kod}") or (s - TOPLAM_CHEGIRMA if n >= 6 else s))
    return sum(narx(kod, k) for k in ids) if ids else n * narx(kod)


def pul(son: int) -> str:
    return f"{int(son or 0):,}".replace(",", " ") + " so'm"


def admin_url() -> str:
    return f"https://t.me/{settings.ADMIN_USERNAME}"


def admin_buyurtma_url(bid: int) -> str:
    """Buyurtma uchun admin chati; biologiya — @uzrabbimov (16.11.2026)."""
    from urllib.parse import quote
    import sqlite3
    u = settings.ADMIN_USERNAME
    try:
        r = sqlite3.connect("file:data/ai_ustoz.db?mode=ro", uri=True).execute(
            "SELECT fan FROM qollanma_buyurtma WHERE id=?", (bid,)).fetchone()
        if r and r[0] == "biologiya":
            u = "uzrabbimov"
    except Exception:
        pass
    return f"https://t.me/{u}?text=" + quote(f"Assalomu alaykum! Qo'llanma buyurtmasi #{bid}")


# ─────────────────────────── jadval ───────────────────────────

JADVAL = """
CREATE TABLE IF NOT EXISTS qollanma_buyurtma (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tg_id INTEGER NOT NULL,
    user_id INTEGER,
    ism TEXT,
    username TEXT,
    fan TEXT NOT NULL,
    kitoblar TEXT NOT NULL,
    summa INTEGER NOT NULL DEFAULT 0,
    holat TEXT NOT NULL DEFAULT 'tanlandi',
    chek_file_id TEXT,
    chek_tur TEXT,
    chek_uid TEXT,
    chek_msg_id INTEGER,
    admin_xabarlar TEXT,
    sale_id INTEGER,
    admin_tg INTEGER,
    sabab TEXT,
    eslatma INTEGER NOT NULL DEFAULT 0,
    manba TEXT,
    yaratildi TEXT NOT NULL DEFAULT (datetime('now')),
    yangilandi TEXT
)"""


NUSXA_JADVAL = """
CREATE TABLE IF NOT EXISTS qollanma_nusxa (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    buyurtma_id INTEGER NOT NULL,
    tg_id INTEGER NOT NULL,
    fan TEXT NOT NULL,
    kitob_id TEXT NOT NULL,
    kod TEXT NOT NULL,
    file_id TEXT,
    yaratildi TEXT NOT NULL DEFAULT (datetime('now'))
)"""


async def jadval_tayyorla() -> None:
    async with engine.begin() as conn:
        await conn.execute(text(JADVAL))
        await conn.execute(text(NUSXA_JADVAL))
        await conn.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_qb_tg_holat ON qollanma_buyurtma (tg_id, holat)"))
        await conn.execute(text(
            "CREATE INDEX IF NOT EXISTS ix_qn_buyurtma ON qollanma_nusxa (buyurtma_id)"))


async def _q(session, sql: str, **p):
    return await session.execute(text(sql), p)


async def buyurtma(session, bid: int) -> Optional[dict]:
    r = (await _q(session, "SELECT * FROM qollanma_buyurtma WHERE id=:i", i=int(bid))).mappings().first()
    return dict(r) if r else None


async def _yangila(session, bid: int, **ustun) -> None:
    ustun["yangilandi"] = datetime.utcnow().isoformat(sep=" ", timespec="seconds")
    qism = ", ".join(f"{k}=:{k}" for k in ustun)
    await _q(session, f"UPDATE qollanma_buyurtma SET {qism} WHERE id=:id", id=int(bid), **ustun)
    await session.commit()


# ─────────────────────────── holatlar ───────────────────────────

class QollanmaFlow(StatesGroup):
    chek = State()


class QAdmin(StatesGroup):
    pdf = State()
    kod = State()
    namuna = State()
    nom = State()
    yangi = State()
    karta = State()
    ommaviy = State()


def qollanma_hodisasimi(event: Any, data: dict) -> bool:
    """Middleware'lar uchun: bu hodisa qo'llanma oqimigami?

    Majburiy obuna, fan so'rovi va telefon so'rovi qo'llanma xaridorini
    to'xtatmasin — u reklamadan faqat kitob uchun kelgan.
    """
    try:
        xabar = getattr(event, "message", None)
        tugma = getattr(event, "callback_query", None)
        if tugma is not None:
            d = tugma.data or ""
            return d.startswith("ql:") or d.startswith("qla:")
        if xabar is not None:
            matn = (xabar.text or "").strip()
            if matn.startswith("/start qollanma") or matn.startswith("/qadmin"):
                return True
            holat = data.get("raw_state") or ""
            return holat.startswith("QollanmaFlow:") or holat.startswith("QAdmin:")
    except Exception:
        log.exception("qollanma_hodisasimi")
    return False


# ─────────────────────────── klaviaturalar ───────────────────────────

def kirish_kb(kod: str) -> InlineKeyboardMarkup:
    f = fan(kod)
    n = len(f["kitoblar"])
    q = [
        [KB(text="📖 Namunani ko'rish", callback_data=f"ql:nam:{kod}"),
         KB(text="🛒 Kitob tanlash", callback_data=f"ql:tan:{kod}")],
    ]
    if n > 1:
        q.append([KB(text=f"📦 To'liq to'plam · {pul(jami(kod, n))}", callback_data=f"ql:hamma:{kod}")])
    q.append([KB(text="❓ Savol berish", url=admin_url())])
    return InlineKeyboardMarkup(inline_keyboard=q)


def kirish_matn(kod: str) -> str:
    f = fan(kod)
    n = len(f["kitoblar"])
    satr = "\n".join(f"• {_h(t)}" for t in f.get("tavsif", []))
    m = (f"{f['emoji']} <b>{_h(f['nom'])} · UZZEHN premium qo'llanmalari</b>\n\n"
         f"{satr}\n\n"
         f"💰 Har bir kitob — <b>{pul(narx(kod))}</b>\n")
    if any(k["id"] == "fx3" for k in f["kitoblar"]) and narx(kod, "fx3") != narx(kod):
        m += f"📗 Attestatsiya to'plami — <b>{pul(narx(kod, 'fx3'))}</b>\n"
    if n > 1:
        m += f"📦 To'liq to'plam ({n} ta kitob) — <b>{pul(jami(kod, n))}</b>\n"
    m += ("\nAvval namunani ko'ring, keyin kerakli kitobni tanlang. To'lov kartaga "
          "qilinadi, chekni shu chatga yuborasiz — admin tasdiqlashi bilan qo'llanma "
          "kodi bilan birga shu yerga keladi.")
    return m


def tanlov_kb(kod: str, tanlov: list[str]) -> InlineKeyboardMarkup:
    f = fan(kod)
    q = []
    for k in f["kitoblar"]:
        belgi = "✅" if k["id"] in tanlov else "▫️"
        q.append([KB(text=f"{belgi} {k['nom']}", callback_data=f"ql:t:{kod}:{k['id']}")])
    if tanlov:
        _davom = [KB(text=f"➡️ Davom etish · {len(tanlov)} ta · {pul(jami(kod, len(tanlov), tanlov))}",
                     callback_data=f"ql:davom:{kod}")]
        q.insert(0, _davom)
        q.append(list(_davom))
    if len(tanlov) < len(f["kitoblar"]):
        q.append([KB(text="📦 Hammasini belgilash", callback_data=f"ql:hamma:{kod}")])
    q.append([KB(text="⬅️ Orqaga", callback_data=f"ql:bosh:{kod}")])
    return InlineKeyboardMarkup(inline_keyboard=q)


def tolov_matn(b: dict) -> str:
    f = fan(b["fan"])
    ids = json.loads(b["kitoblar"])
    nomlar = "\n".join(f"  • {_h((kitob(b['fan'], i) or {'nom': i})['nom'])}" for i in ids)
    karta = (katalog().get("karta") or "").strip()
    m = (f"🧾 <b>Buyurtma #{b['id']}</b> · {f['emoji']} {_h(f['nom'])}\n\n"
         f"{nomlar}\n\n"
         f"💰 Jami: <b>{pul(b['summa'])}</b>\n\n")
    if karta:
        k_raqam, _, k_egasi = karta.partition(" — ")
        m += (f"💳 Karta: <code>{_h(k_raqam.strip())}</code>\n"
              + (f"👤 {_h(k_egasi.strip())}\n" if k_egasi.strip() else "")
              +
              "<i>(raqam ustiga bossangiz, nusxa olinadi)</i>\n\n"
              "1️⃣ Shu summani kartaga o'tkazing\n"
              "2️⃣ Chekni (skrinshot yoki PDF) <b>shu chatga</b> yuboring\n\n"
              "Admin tasdiqlashi bilan qo'llanma sizning kodingiz bilan shu yerga keladi.")
    else:
        m += ("✍️ <b>Buyurtmani rasmiylashtirish uchun adminga yozing</b> — pastdagi tugmani bosing.\n"
              "To'lov tartibini admin aytadi, qo'llanma kodi bilan shu yerga keladi.")
    return m


def tolov_kb(bid: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [KB(text="💬 Adminga yozish", url=admin_buyurtma_url(bid))],
        [KB(text="✖️ Buyurtmani bekor qilish", callback_data=f"ql:bekor:{bid}")],
    ])


def admin_kb(bid: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[
        KB(text="✅ Tasdiqlash", callback_data=f"qla:ok:{bid}"),
        KB(text="❌ Rad etish", callback_data=f"qla:no:{bid}"),
    ]])


RAD_SABAB = (
    ("summa", "Summa mos emas"),
    ("oqilmaydi", "Chek o'qilmaydi"),
    ("tushmagan", "To'lov hali tushmagan"),
    ("boshqa", "Boshqa sabab"),
)


# ─────────────────────────── kirish ───────────────────────────

async def _kirish_yubor(message: Message, kod: str) -> None:
    await message.answer(kirish_matn(kod), reply_markup=kirish_kb(kod))


def _fan_tanlash_kb() -> InlineKeyboardMarkup:
    q = [[KB(text=f"{fan(k)['emoji']} {fan(k)['nom']}", callback_data=f"ql:bosh:{k}")] for k in FANLAR]
    return InlineKeyboardMarkup(inline_keyboard=q)


@router.message(CommandStart(deep_link=True, magic=F.args.regexp(r"^qollanma(_[a-z]+)?$")))
async def deep_qollanma(message: Message, command: CommandObject, state: FSMContext):
    if message.chat.type != "private":
        return
    await state.clear()
    kod = (command.args or "").partition("_")[2]
    if kod in FANLAR:
        await _kirish_yubor(message, kod)
    else:
        await message.answer("📚 <b>UZZEHN premium qo'llanmalari</b>\n\nQaysi fan kerak?",
                             reply_markup=_fan_tanlash_kb())


@router.callback_query(F.data.startswith("ql:bosh:"))
async def cb_bosh(callback: CallbackQuery, state: FSMContext):
    kod = callback.data.split(":")[2]
    if kod not in FANLAR:
        await callback.answer()
        return
    await state.update_data(ql_tanlov=[], ql_fan=kod)
    try:
        await callback.message.edit_text(kirish_matn(kod), reply_markup=kirish_kb(kod))
    except Exception:
        await callback.message.answer(kirish_matn(kod), reply_markup=kirish_kb(kod))
    await callback.answer()


# ─────────────────────────── namuna ───────────────────────────

@router.callback_query(F.data.startswith("ql:nam:"))
async def cb_namuna(callback: CallbackQuery):
    kod = callback.data.split(":")[2]
    f = fan(kod)
    if not f:
        await callback.answer()
        return
    bor = [k for k in f["kitoblar"] if k.get("namuna_file_id")]
    if not bor:
        await callback.answer()
        await callback.message.answer(
            "📖 Namunalar shu kunlarda qo'shiladi. Hozircha savolingizni adminga yozing — "
            "kitob ichidan bir necha betni ko'rsatib beradi.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [KB(text="❓ Adminga yozish", url=admin_url())],
                [KB(text="🛒 Kitob tanlash", callback_data=f"ql:tan:{kod}")]]))
        return
    if len(bor) == 1:
        await callback.answer()
        await _namuna_yubor(callback.message, kod, bor[0])
        return
    q = [[KB(text=f"📖 {k['nom']}", callback_data=f"ql:n1:{kod}:{k['id']}")] for k in bor]
    q.append([KB(text="⬅️ Orqaga", callback_data=f"ql:bosh:{kod}")])
    await callback.answer()
    await callback.message.answer("Qaysi kitobning namunasini ko'rasiz?",
                                  reply_markup=InlineKeyboardMarkup(inline_keyboard=q))


@router.callback_query(F.data.startswith("ql:n1:"))
async def cb_namuna_bir(callback: CallbackQuery):
    _, _, kod, bid = callback.data.split(":", 3)
    k = kitob(kod, bid)
    await callback.answer()
    if k and k.get("namuna_file_id"):
        await _namuna_yubor(callback.message, kod, k)


async def _namuna_yubor(message: Message, kod: str, k: dict) -> None:
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [KB(text=f"🛒 Shu kitobni olish · {pul(narx(kod, k['id']))}", callback_data=f"ql:bir:{kod}:{k['id']}")],
        [KB(text="📚 Barcha kitoblar", callback_data=f"ql:tan:{kod}")],
    ])
    try:
        await message.answer_document(
            k["namuna_file_id"],
            caption=(f"📖 <b>Namuna</b> · {_h(k['nom'])}\n\n"
                     "Bu kitobdan bir necha bet. To'liq kitob PDF ko'rinishida, kodi bilan beriladi."),
            reply_markup=kb)
    except Exception:
        log.exception("Namuna yuborilmadi (%s/%s)", kod, k.get("id"))
        await message.answer("Namunani yuborib bo'lmadi — adminga yozing.",
                             reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                                 [KB(text="❓ Adminga yozish", url=admin_url())]]))


# ─────────────────────────── tanlash ───────────────────────────

async def _tanlov_korsat(callback: CallbackQuery, kod: str, tanlov: list[str]) -> None:
    matn = (f"🛒 <b>{_h(fan(kod)['nom'])} qo'llanmalari</b>\n\n"
            f"Kerakli kitoblarni belgilang. Har biri — {pul(narx(kod))}.")
    try:
        await callback.message.edit_text(matn, reply_markup=tanlov_kb(kod, tanlov))
    except Exception:
        await callback.message.answer(matn, reply_markup=tanlov_kb(kod, tanlov))


@router.callback_query(F.data.startswith("ql:tan:"))
async def cb_tanla(callback: CallbackQuery, state: FSMContext):
    kod = callback.data.split(":")[2]
    if not fan(kod):
        await callback.answer()
        return
    d = await state.get_data()
    tanlov = d.get("ql_tanlov") if d.get("ql_fan") == kod else []
    await state.update_data(ql_fan=kod, ql_tanlov=tanlov or [])
    await callback.answer()
    await _tanlov_korsat(callback, kod, tanlov or [])


@router.callback_query(F.data.startswith("ql:t:"))
async def cb_belgi(callback: CallbackQuery, state: FSMContext):
    _, _, kod, bid = callback.data.split(":", 3)
    if not kitob(kod, bid):
        await callback.answer()
        return
    d = await state.get_data()
    tanlov = list(d.get("ql_tanlov") or []) if d.get("ql_fan") == kod else []
    if bid in tanlov:
        tanlov.remove(bid)
    else:
        tanlov.append(bid)
    await state.update_data(ql_fan=kod, ql_tanlov=tanlov)
    await callback.answer()
    try:
        await callback.message.edit_reply_markup(reply_markup=tanlov_kb(kod, tanlov))
    except Exception:
        pass


@router.callback_query(F.data.startswith("ql:hamma:"))
async def cb_hamma(callback: CallbackQuery, state: FSMContext, session, user: User):
    kod = callback.data.split(":")[2]
    f = fan(kod)
    if not f:
        await callback.answer()
        return
    await callback.answer()
    await _buyurtma_och(callback, state, session, user, kod, [k["id"] for k in f["kitoblar"]], "toplam")


@router.callback_query(F.data.startswith("ql:bir:"))
async def cb_bir(callback: CallbackQuery, state: FSMContext, session, user: User):
    _, _, kod, bid = callback.data.split(":", 3)
    if not kitob(kod, bid):
        await callback.answer()
        return
    await callback.answer()
    await _buyurtma_och(callback, state, session, user, kod, [bid], "namuna")


@router.callback_query(F.data.startswith("ql:davom:"))
async def cb_davom(callback: CallbackQuery, state: FSMContext, session, user: User):
    kod = callback.data.split(":")[2]
    d = await state.get_data()
    tanlov = [b for b in (d.get("ql_tanlov") or []) if kitob(kod, b)] if d.get("ql_fan") == kod else []
    if not tanlov:
        await callback.answer("Avval kamida bitta kitobni belgilang", show_alert=True)
        return
    await callback.answer()
    await _buyurtma_och(callback, state, session, user, kod, tanlov, "tanlov")


async def _buyurtma_och(callback: CallbackQuery, state: FSMContext, session, user: User,
                        kod: str, ids: list[str], manba: str) -> None:
    tg = callback.from_user
    # Shu odamning shu fandagi ochiq (chek kelmagan) buyurtmasi yopiladi — bittasi qolsin.
    await _q(session, "UPDATE qollanma_buyurtma SET holat='bekor', sabab='yangisi ochildi' "
                      "WHERE tg_id=:t AND fan=:f AND holat='tanlandi'", t=tg.id, f=kod)
    r = await _q(session,
                 "INSERT INTO qollanma_buyurtma (tg_id, user_id, ism, username, fan, kitoblar, summa, manba) "
                 "VALUES (:t, :u, :i, :n, :f, :k, :s, :m)",
                 t=tg.id, u=getattr(user, "id", None), i=(tg.full_name or "")[:120],
                 n=(tg.username or "")[:64], f=kod, k=json.dumps(ids), s=jami(kod, len(ids), ids), m=manba)
    await session.commit()
    bid = r.lastrowid
    b = await buyurtma(session, bid)
    await state.set_state(QollanmaFlow.chek)
    await state.update_data(ql_buyurtma=bid, ql_fan=kod, ql_tanlov=[])
    await callback.message.answer(tolov_matn(b), reply_markup=tolov_kb(bid))


@router.callback_query(F.data.startswith("ql:bekor:"))
async def cb_bekor(callback: CallbackQuery, state: FSMContext, session):
    bid = int(callback.data.split(":")[2])
    b = await buyurtma(session, bid)
    if not b or b["tg_id"] != callback.from_user.id:
        await callback.answer()
        return
    if b["holat"] in ("tanlandi", "rad"):
        await _yangila(session, bid, holat="bekor", sabab="o'quvchi bekor qildi")
        await state.clear()
        await callback.answer("Bekor qilindi")
        try:
            await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [KB(text="📚 Qo'llanmalarga qaytish", callback_data=f"ql:bosh:{b['fan']}")]]))
        except Exception:
            pass
    else:
        await callback.answer("Bu buyurtma allaqachon ko'rib chiqilgan", show_alert=True)


@router.callback_query(F.data.startswith("ql:tolov:"))
async def cb_tolov_qayta(callback: CallbackQuery, state: FSMContext, session):
    """Eslatmadagi «💳 To'lov ma'lumoti» yoki rad etilgandan keyin qayta yuborish."""
    bid = int(callback.data.split(":")[2])
    b = await buyurtma(session, bid)
    if not b or b["tg_id"] != callback.from_user.id or b["holat"] not in ("tanlandi", "rad"):
        await callback.answer("Bu buyurtma yopilgan", show_alert=True)
        return
    if b["holat"] == "rad":
        await _yangila(session, bid, holat="tanlandi")
        b = await buyurtma(session, bid)
    await state.set_state(QollanmaFlow.chek)
    await state.update_data(ql_buyurtma=bid, ql_fan=b["fan"])
    await callback.answer()
    await callback.message.answer(tolov_matn(b), reply_markup=tolov_kb(bid))


# ─────────────────────────── chek ───────────────────────────

class OchiqBuyurtma(Filter):
    """Bot qayta ishga tushib FSM tozalangan bo'lsa ham: ochiq buyurtmasi bor
    odamning rasm/PDF'i chek deb olinadi (faqat holat bo'sh bo'lsa)."""

    async def __call__(self, message: Message, session=None, raw_state: Optional[str] = None) -> Any:
        if session is None or raw_state or message.chat.type != "private":
            return False
        r = (await _q(session,
                      "SELECT id FROM qollanma_buyurtma WHERE tg_id=:t AND holat='tanlandi' "
                      "AND yaratildi >= datetime('now','-3 days') ORDER BY id DESC LIMIT 1",
                      t=message.from_user.id)).first()
        return {"ochiq_bid": r[0]} if r else False


def _chek_ol(message: Message) -> Optional[tuple[str, str, str]]:
    if message.photo:
        p = message.photo[-1]
        return p.file_id, "photo", p.file_unique_id
    if message.document:
        mime = (message.document.mime_type or "").lower()
        if mime.startswith("image/") or mime == "application/pdf":
            return message.document.file_id, "document", message.document.file_unique_id
    return None


@router.message(QollanmaFlow.chek, F.photo | F.document)
async def chek_keldi(message: Message, state: FSMContext, session, user: User, bot: Bot):
    d = await state.get_data()
    await _chek_qabul(message, state, session, user, bot, d.get("ql_buyurtma"))


# ─────────── kitob PDF'i /qadmin'siz kelsa (15.11.2026) ───────────
# Admin kitob PDF'ini oddiy chatga forward qilsa, u tez sotuvda «chek» deb
# olinardi. Endi bot uni taniydi va mos kitobga bir bosishda biriktiradi.

_KITOB_BELGI = ("UZZEHN", "PROTECT", "QOLLANMA", "PREMIUM")


def kitob_faylimi(doc) -> bool:
    """PDF kitob fayliga o'xshaydimi (chek emasmi): nomida UZZEHN / PROTECTED /
    QOLLANMA / PREMIUM bor yoki katalogdagi biror kitobga aniq mos keladi."""
    if doc is None or (getattr(doc, "mime_type", None) or "").lower() != "application/pdf":
        return False
    nom = getattr(doc, "file_name", None) or ""
    bosh = re.sub(r"[\u2018\u2019'`]", "", nom.upper())
    if any(b in bosh for b in _KITOB_BELGI):
        return True
    try:
        return _kitob_nomdan(nom) is not None
    except Exception:
        log.exception("kitob_faylimi")
        return False


class KitobFayl(Filter):
    """Holati bo'sh admin yuborgan kitob PDF'i (tez sotuvdan oldin ushlanadi)."""

    async def __call__(self, message: Message, user: Optional[User] = None) -> bool:
        if message.chat.type != "private" or message.from_user is None:
            return False
        return _adminmi(user, message.from_user.id) and kitob_faylimi(message.document)


@router.message(StateFilter(None), F.document, KitobFayl())
async def kitob_pdf_keldi(message: Message, bot: Bot):
    await kitob_pdf_qabul(message, bot)


@router.message(StateFilter(None), F.photo | F.document, OchiqBuyurtma())
async def chek_keldi_holatsiz(message: Message, state: FSMContext, session, user: User, bot: Bot,
                              ochiq_bid: int):
    await _chek_qabul(message, state, session, user, bot, ochiq_bid)


@router.message(QollanmaFlow.chek, F.text, ~F.text.startswith("/"))
async def chek_matn(message: Message):
    await message.answer("🧾 Chekni <b>rasm</b> yoki <b>PDF</b> ko'rinishida yuboring. "
                         f"Savol bo'lsa — @{settings.ADMIN_USERNAME}")


async def _chek_qabul(message: Message, state: FSMContext, session, user: User, bot: Bot,
                      bid: Optional[int]) -> None:
    b = await buyurtma(session, bid) if bid else None
    if not b or b["tg_id"] != message.from_user.id or b["holat"] not in ("tanlandi", "rad"):
        await state.clear()
        await message.answer("Buyurtma topilmadi. Qo'llanmalarni qaytadan oching: /start qollanma")
        return
    ch = _chek_ol(message)
    if ch is None:
        await message.answer("🧾 Chekni rasm yoki PDF ko'rinishida yuboring.")
        return
    fid, tur, uid = ch
    takror = (await _q(session, "SELECT id FROM qollanma_buyurtma WHERE chek_uid=:u AND id<>:i LIMIT 1",
                       u=uid, i=b["id"])).first()
    await _yangila(session, b["id"], holat="tekshiruvda", chek_file_id=fid, chek_tur=tur,
                   chek_uid=uid, chek_msg_id=message.message_id)
    await state.clear()
    await message.answer(
        f"✅ <b>Chek qabul qilindi</b> · buyurtma #{b['id']}\n\n"
        "Admin tekshirmoqda. Tasdiqlanishi bilan qo'llanma kodi bilan shu yerga keladi — "
        "odatda ko'p kutmaysiz. Tun paytida biroz kechikishi mumkin.")
    b = await buyurtma(session, b["id"])
    await _adminlarga(bot, session, b, takror[0] if takror else None)


async def _tasdiqlovchilar(session, subject_id: int) -> list[int]:
    from bot.services.sotuv import huquq as H
    ids = list(dict.fromkeys(settings.admin_ids_list))
    rows = (await session.execute(select(User).where(User.role == "admin"))).scalars().all()
    for u in rows:
        try:
            h = await H.yukla(session, u)
            if h.qila_oladimi("can_manage_sales", subject_id) and u.tg_user_id not in ids:
                ids.append(u.tg_user_id)
        except Exception:
            log.exception("huquq tekshirilmadi: %s", u.tg_user_id)
    return ids


async def _tasdiqlay_oladimi(session, user: Optional[User], tg_id: int, subject_id: int) -> bool:
    if tg_id in settings.admin_ids_list:
        return True
    if user is None or (user.role or "") != "admin":
        return False
    from bot.services.sotuv import huquq as H
    try:
        return (await H.yukla(session, user)).qila_oladimi("can_manage_sales", subject_id)
    except Exception:
        return False


def _admin_matn(b: dict, takror: Optional[int] = None) -> str:
    f = fan(b["fan"])
    ids = json.loads(b["kitoblar"])
    nom = "\n".join(f"• {_h((kitob(b['fan'], i) or {'nom': i})['nom'])}" for i in ids)
    m = (f"📚 <b>Qo'llanma · chek #{b['id']}</b>\n\n"
         f"👤 {_h(b['ism'] or '—')}" + (f" (@{_h(b['username'])})" if b.get("username") else "") +
         f"\n🆔 <code>{b['tg_id']}</code>\n"
         f"{f['emoji']} {_h(f['nom'])} · {len(ids)} ta kitob\n{nom}\n"
         f"💰 Kutilgan summa: <b>{pul(b['summa'])}</b>")
    if takror:
        m += f"\n\n⚠️ <b>Diqqat:</b> bu chek avval #{takror} buyurtmada ham yuborilgan."
    return m


async def _adminlarga(bot: Bot, session, b: dict, takror: Optional[int]) -> None:
    f = fan(b["fan"])
    xabarlar = []
    for tg in await _tasdiqlovchilar(session, int(f["subject_id"])):
        try:
            yub = bot.send_photo if b["chek_tur"] == "photo" else bot.send_document
            m = await yub(tg, b["chek_file_id"], caption=_admin_matn(b, takror), reply_markup=admin_kb(b["id"]))
            xabarlar.append([tg, m.message_id])
        except Exception:
            log.warning("Admin %s ga chek yetmadi", tg, exc_info=True)
    await _yangila(session, b["id"], admin_xabarlar=json.dumps(xabarlar))
    if not xabarlar:
        log.error("Qo'llanma chek #%s: birorta adminga yetmadi", b["id"])


async def _admin_xabarlarni_yop(bot: Bot, b: dict, izoh: str) -> None:
    try:
        xabarlar = json.loads(b.get("admin_xabarlar") or "[]")
    except Exception:
        xabarlar = []
    for chat, mid in xabarlar:
        try:
            await bot.edit_message_caption(chat_id=chat, message_id=mid,
                                           caption=_admin_matn(b) + f"\n\n{izoh}", reply_markup=None)
        except Exception:
            pass


# ─────────────────────────── admin: tasdiq / rad ───────────────────────────

_qulf: dict[int, asyncio.Lock] = {}


@router.callback_query(F.data.startswith("qla:ok:"))
async def cb_tasdiq(callback: CallbackQuery, session, user: User, bot: Bot):
    bid = int(callback.data.split(":")[2])
    qulf = _qulf.setdefault(bid, asyncio.Lock())
    async with qulf:
        b = await buyurtma(session, bid)
        if not b:
            await callback.answer("Buyurtma topilmadi", show_alert=True)
            return
        f = fan(b["fan"])
        if not await _tasdiqlay_oladimi(session, user, callback.from_user.id, int(f["subject_id"])):
            await callback.answer("Bu fanda sotuv huquqingiz yo'q", show_alert=True)
            return
        if b["holat"] != "tekshiruvda":
            await callback.answer(f"Bu chek allaqachon ko'rib chiqilgan: {b['holat']}", show_alert=True)
            return
        sale_id = await _sotuv_yoz(bot, session, user, b)
        await _yangila(session, bid, holat="tasdiqlandi", sale_id=sale_id, admin_tg=callback.from_user.id)
        b = await buyurtma(session, bid)
    await callback.answer("✅ Tasdiqlandi")
    kim = _h(callback.from_user.full_name or "admin")
    await _admin_xabarlarni_yop(bot, b, f"✅ <b>Tasdiqlandi</b> — {kim}" + (f" · sotuv #{sale_id}" if sale_id else ""))
    yetmadi = await _kitoblarni_yubor(bot, b)
    if yetmadi:
        nomlar = ", ".join(_h(x) for x in yetmadi)
        try:
            await bot.send_message(callback.from_user.id,
                                   f"⚠️ #{bid}: botda fayli yo'q kitoblar — <b>{nomlar}</b>. "
                                   f"Ularni o'quvchiga qo'lda yuboring (🆔 <code>{b['tg_id']}</code>) "
                                   "yoki /qadmin orqali PDF'ni yuklang.")
        except Exception:
            pass


async def _sotuv_yoz(bot: Bot, session, admin: User, b: dict) -> Optional[int]:
    """Sotuvni bazaga yozadi (tez sotuv bilan bir xil). Xato bo'lsa — kitob baribir boradi."""
    try:
        from bot.handlers.sotuv import tez_sotuv as T
        from bot.services.sotuv import obuna as O
        f = fan(b["fan"])
        bor = await T._chek_bormi(session, b["chek_uid"]) if b.get("chek_uid") else None
        if bor is not None:
            return bor.id
        ids = json.loads(b["kitoblar"])
        nom = (f"Qo'llanma ({len(ids)} ta): " +
               ", ".join((kitob(b["fan"], i) or {"nom": i})["nom"] for i in ids))[:255]
        u = (await session.execute(select(User).where(User.tg_user_id == int(b["tg_id"])))).scalar_one_or_none()
        sale, mijoz = await O.sotuv_qayd(
            session, first_name=(b["ism"] or "Bot xaridori")[:120], last_name="",
            phone=(getattr(u, "phone", None) or ""), subject_id=int(f["subject_id"]),
            product="kitob", product_name=nom, amount_paid=int(b["summa"]), payment_method="karta",
            note=f"🤖 bot qo'llanma #{b['id']} [chek:{b['chek_uid']}]", sales_admin_id=admin.id,
            receipt_file_id=b["chek_file_id"], receipt_kind=b["chek_tur"])
        if u is not None:
            if mijoz.user_id is None:
                mijoz.user_id = u.id
            sale.user_id = u.id
        await session.commit()
        try:
            from bot.services.sotuv import reklama_bosish as _rb
            _rb.xarid_fonda(sale)
        except Exception:
            pass
        try:
            d = {"ism": b["ism"], "summa": b["summa"], "chek_id": b["chek_file_id"],
                 "chek_tur": b["chek_tur"], "msg_chat": b["tg_id"], "msg_id": b["chek_msg_id"]}
            await T._guruhga(bot, d, f.get("guruh"), "kitob", sale.id, nom,
                             getattr(admin, "first_name", "") or "bot")
        except Exception:
            log.exception("Chek guruhga tushmadi (#%s)", b["id"])
        return sale.id
    except Exception:
        await session.rollback()
        log.exception("Qo'llanma sotuvi yozilmadi (#%s)", b["id"])
        return None


# ─────────────────────────── shaxsiy nusxa ───────────────────────────

def _asl_yol(fan_kod: str, kitob_id: str) -> Path:
    return ASL / f"{fan_kod}__{kitob_id}.pdf"


def _yangi_kod() -> str:
    import secrets
    s = "".join(secrets.choice(_ALIFBO) for _ in range(8))
    return f"{s[:4]}-{s[4:]}"


def _toza_ism(s: str) -> str:
    """Emoji va maxsus belgilarsiz ism (shrift chiqara oladigani)."""
    s = "".join(ch for ch in (s or "") if ch.isprintable() and ord(ch) < 0x2E80)
    return (" ".join(s.split()) or "Xaridor")[:40]


def _shaxsiy_nusxa(yol: str, asl_kod: str, ism: str, tg_id: int, bid: int,
                   yangi_kod: str) -> Optional[list[bytes]]:
    """Asl PDF'dan shaxsiy nusxa: har bet pastida xaridor belgisi + yangi kod bilan qulf.

    Qaytaradi: fayl qismlari ro'yxati. Bot 50 MB dan katta fayl yubora olmaydi —
    katta kitob teng qismlarga bo'linadi, kod hammasiga bir xil. None — asl kod noto'g'ri.
    """
    import secrets

    import pymupdf
    doc = pymupdf.open(yol)
    if doc.needs_pass and not (asl_kod and doc.authenticate(asl_kod)):
        return None
    belgi = f"Shaxsiy nusxa · {ism} · ID {tg_id} · #{bid} · UZZEHN"
    shrift = os.path.exists(SHRIFT)
    for p in doc:
        r = p.rect
        fs = max(6.0, min(r.width, r.height) / 85)
        nuqta = (r.width * 0.06, r.height - fs * 0.9)
        try:
            if shrift:
                p.insert_text(nuqta, belgi, fontsize=fs, fontname="dvs", fontfile=SHRIFT,
                              color=(0.42, 0.42, 0.48), fill_opacity=0.9)
            else:
                raise RuntimeError
        except Exception:
            p.insert_text(nuqta, belgi.encode("ascii", "ignore").decode(), fontsize=fs,
                          color=(0.42, 0.42, 0.48))
    try:
        doc.subset_fonts()
    except Exception:
        pass
    ruxsat = int(pymupdf.PDF_PERM_ACCESSIBILITY | pymupdf.PDF_PERM_PRINT | pymupdf.PDF_PERM_PRINT_HQ)

    def _qulfla(d) -> bytes:
        return d.tobytes(garbage=3, deflate=True, encryption=pymupdf.PDF_ENCRYPT_AES_256,
                         user_pw=yangi_kod, owner_pw=secrets.token_hex(16), permissions=ruxsat)

    butun = _qulfla(doc)
    if len(butun) <= YUKLASH_MAX:
        return [butun]
    jami = doc.page_count
    for n in range(max(2, -(-len(butun) // YENGIL_CHEGARA)), 9):
        qadam = -(-jami // n)
        qismlar = []
        for bosh in range(0, jami, qadam):
            q = pymupdf.open()
            q.insert_pdf(doc, from_page=bosh, to_page=min(bosh + qadam, jami) - 1)
            qismlar.append(_qulfla(q))
            q.close()
        if all(len(x) <= YUKLASH_MAX for x in qismlar):
            return qismlar
    return []


def _yengillat(yol: Path) -> None:
    """45 MB dan katta asl faylning rasmlarini siqadi (bot 50 MB gacha yubora oladi)."""
    if yol.stat().st_size <= YENGIL_CHEGARA:
        return
    import pymupdf
    doc = pymupdf.open(str(yol))
    if doc.needs_pass:
        return
    doc.rewrite_images(dpi_threshold=160, dpi_target=130, quality=72)
    vaqt = yol.with_suffix(".tmp")
    doc.save(str(vaqt), garbage=3, deflate=True)
    doc.close()
    os.chmod(vaqt, 0o600)
    os.replace(vaqt, yol)


async def asl_saqla(bot: Bot, fan_kod: str, kitob_id: str, file_id: str) -> bool:
    """20 MB gacha bo'lgan PDF'ni serverga asl nusxa sifatida yuklab oladi."""
    try:
        ASL.mkdir(parents=True, exist_ok=True)
        os.chmod(ASL, 0o700)
        yol = _asl_yol(fan_kod, kitob_id)
        vaqt = yol.with_suffix(".yuk")
        await bot.download(file_id, destination=str(vaqt))
        os.chmod(vaqt, 0o600)
        os.replace(vaqt, yol)
        return True
    except Exception:
        log.exception("Asl PDF saqlanmadi (%s/%s)", fan_kod, kitob_id)
        return False


async def _nusxa_yoz(b: dict, kitob_id: str, kod: str, file_id: Optional[str]) -> None:
    try:
        async with SessionLocal() as s:
            await _q(s, "INSERT INTO qollanma_nusxa (buyurtma_id, tg_id, fan, kitob_id, kod, file_id) "
                        "VALUES (:b, :t, :f, :k, :c, :i)",
                     b=b["id"], t=b["tg_id"], f=b["fan"], k=kitob_id, c=kod, i=file_id)
            await s.commit()
    except Exception:
        log.exception("Nusxa yozilmadi (#%s/%s)", b["id"], kitob_id)


def _qulflimi(k: dict, asl: Path) -> bool:
    """PDF parolli-mi: asl fayl bo'lsa ochib ko'riladi, bo'lmasa fayl nomidan (PROTECTED)."""
    if asl.exists():
        try:
            import pymupdf
            return bool(pymupdf.open(str(asl)).needs_pass)
        except Exception:
            return True
    return "PROTECT" in (k.get("fayl_nomi") or "").upper()


async def _bitta_kitob(bot: Bot, b: dict, kitob_id: str) -> bool:
    """Bitta kitobni yuboradi: imkon bo'lsa shaxsiy nusxa, bo'lmasa umumiy fayl + kod."""
    k = kitob(b["fan"], kitob_id) or {"nom": kitob_id}
    asl = _asl_yol(b["fan"], kitob_id)
    if asl.exists():
        yangi = _yangi_kod()
        try:
            data = await asyncio.to_thread(_shaxsiy_nusxa, str(asl), k.get("kod") or "",
                                           _toza_ism(b.get("ism") or ""), b["tg_id"], b["id"], yangi)
        except Exception:
            log.exception("Shaxsiy nusxa yasalmadi (#%s/%s)", b["id"], kitob_id)
            data = None
        if data:
            asos = re.sub(r"[^\w\-]+", "_", k["nom"]).strip("_")[:60]
            jami = len(data)
            try:
                birinchi = None
                for n, qism in enumerate(data, 1):
                    nomi = asos + (f"_{n}-qism" if jami > 1 else "") + "_UZZEHN.pdf"
                    izoh = f"📘 <b>{_h(k['nom'])}</b>" + (f" · {n}/{jami}-qism" if jami > 1 else "")
                    izoh += f"\n🔑 Shaxsiy kodingiz: <code>{yangi}</code>"
                    if n == 1:
                        izoh += "\n\nBu nusxa faqat siz uchun tayyorlandi — har betida ismingiz yozilgan."
                        if jami > 1:
                            izoh += f" Kitob hajmi katta, shuning uchun {jami} qismga bo'lindi — kod hammasiga bir xil."
                    m = await bot.send_document(b["tg_id"], BufferedInputFile(qism, filename=nomi), caption=izoh)
                    birinchi = birinchi or m.document.file_id
                    await asyncio.sleep(0.4)
                await _nusxa_yoz(b, kitob_id, yangi, birinchi)
                return True
            except Exception:
                log.exception("Shaxsiy nusxa yuborilmadi (#%s/%s)", b["id"], kitob_id)
        elif data is None:
            log.warning("Asl PDF kodi noto'g'ri yoki yo'q (#%s/%s) — umumiy fayl yuboriladi", b["id"], kitob_id)
    if not k.get("file_id"):
        return False
    if not k.get("kod") and _qulflimi(k, asl):
        log.warning("Kod kiritilmagan, qulfli PDF yuborilmadi (#%s/%s)", b["id"], kitob_id)
        return False
    izoh = f"📘 <b>{_h(k['nom'])}</b>"
    if k.get("kod"):
        izoh += f"\n🔑 Kod: <code>{_h(k['kod'])}</code>"
    try:
        await bot.send_document(b["tg_id"], k["file_id"], caption=izoh)
        return True
    except Exception:
        log.exception("Kitob yuborilmadi (#%s, %s)", b["id"], kitob_id)
        return False


async def _kitoblarni_yubor(bot: Bot, b: dict, qayta: bool = False) -> list[str]:
    """Har bir kitobni yuboradi. Qaytaradi: yuborilmagan kitob nomlari."""
    f = fan(b["fan"])
    ids = json.loads(b["kitoblar"])
    yetmadi = []
    if qayta:
        await bot.send_message(b["tg_id"], f"🔁 <b>Qo'llanmalaringiz yangilandi</b> · buyurtma #{b['id']}\n\n"
                                           "Har bir kitob yangi shaxsiy kod bilan keladi — eski kodlar endi "
                                           "yangi fayllarga mos kelmaydi.")
    else:
        await bot.send_message(
            b["tg_id"],
            f"🎉 <b>To'lovingiz tasdiqlandi!</b> · buyurtma #{b['id']}\n\n"
            f"{f['emoji']} {_h(f['nom'])} qo'llanmalari hozir shu yerga keladi. Har bir kitob "
            "siz uchun alohida tayyorlanadi: o'z kodi bilan qulflanadi, kod fayl ostida yoziladi — "
            "PDF ochilganda shu kodni kiritasiz.\n\n🔒 Kod faqat sizga berilgan, uni boshqalarga bermang.")
    for i in ids:
        if not await _bitta_kitob(bot, b, i):
            yetmadi.append((kitob(b["fan"], i) or {"nom": i})["nom"])
        await asyncio.sleep(0.4)
    if qayta:
        return yetmadi
    if yetmadi:
        await bot.send_message(
            b["tg_id"], "⏳ Qolgan kitob(lar)ni admin shu yerga o'zi yuboradi — biroz kuting.\n"
                        f"Savol bo'lsa: @{settings.ADMIN_USERNAME}")
    qolgan = [k for k in f["kitoblar"] if k["id"] not in ids]
    if qolgan and len(ids) < len(f["kitoblar"]):
        await bot.send_message(
            b["tg_id"],
            f"📚 {_h(f['nom'])} bo'yicha yana <b>{len(qolgan)} ta</b> kitob bor — "
            f"{pul(sum(narx(b['fan'], k['id']) for k in qolgan))}. Kerak bo'lsa, istalgan payt shu yerdan olasiz.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [KB(text="🛒 Qolgan kitoblarni ko'rish", callback_data=f"ql:tan:{b['fan']}")]]))
    else:
        await bot.send_message(
            b["tg_id"],
            "📌 Qo'llanma bilan birga bepul testlarni ham ishlang — bot mavzular bo'yicha "
            "Milliy sertifikat formatidagi testlar beradi. Boshlash uchun: /start")
    return yetmadi


@router.callback_query(F.data.startswith("qla:no:"))
async def cb_rad(callback: CallbackQuery, session, user: User):
    bid = int(callback.data.split(":")[2])
    b = await buyurtma(session, bid)
    if not b:
        await callback.answer()
        return
    if not await _tasdiqlay_oladimi(session, user, callback.from_user.id, int(fan(b["fan"])["subject_id"])):
        await callback.answer("Bu fanda sotuv huquqingiz yo'q", show_alert=True)
        return
    if b["holat"] != "tekshiruvda":
        await callback.answer(f"Bu chek allaqachon ko'rib chiqilgan: {b['holat']}", show_alert=True)
        return
    q = [[KB(text=n, callback_data=f"qla:r:{bid}:{k}")] for k, n in RAD_SABAB]
    q.append([KB(text="⬅️ Orqaga", callback_data=f"qla:orq:{bid}")])
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(inline_keyboard=q))


@router.callback_query(F.data.startswith("qla:orq:"))
async def cb_rad_orqa(callback: CallbackQuery):
    bid = int(callback.data.split(":")[2])
    await callback.answer()
    await callback.message.edit_reply_markup(reply_markup=admin_kb(bid))


@router.callback_query(F.data.startswith("qla:r:"))
async def cb_rad_sabab(callback: CallbackQuery, session, user: User, bot: Bot):
    _, _, bid, kod = callback.data.split(":", 3)
    bid = int(bid)
    b = await buyurtma(session, bid)
    if not b or b["holat"] != "tekshiruvda":
        await callback.answer("Allaqachon ko'rib chiqilgan", show_alert=True)
        return
    if not await _tasdiqlay_oladimi(session, user, callback.from_user.id, int(fan(b["fan"])["subject_id"])):
        await callback.answer("Bu fanda sotuv huquqingiz yo'q", show_alert=True)
        return
    sabab = dict(RAD_SABAB).get(kod, "Boshqa sabab")
    await _yangila(session, bid, holat="rad", sabab=sabab, admin_tg=callback.from_user.id)
    b = await buyurtma(session, bid)
    await callback.answer("Rad etildi")
    await _admin_xabarlarni_yop(bot, b, f"❌ <b>Rad etildi</b> — {_h(sabab)} · {_h(callback.from_user.full_name or '')}")
    try:
        await bot.send_message(
            b["tg_id"],
            f"⚠️ <b>Chek tasdiqlanmadi</b> · buyurtma #{bid}\n\nSabab: {_h(sabab)}.\n\n"
            "To'g'ri chekni qayta yuboring yoki adminga yozing — birga hal qilamiz.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [KB(text="🔁 Chekni qayta yuborish", callback_data=f"ql:tolov:{bid}")],
                [KB(text="❓ Adminga yozish", url=admin_url())]]))
    except Exception:
        log.warning("Rad xabari o'quvchiga yetmadi (#%s)", bid, exc_info=True)


# ─────────────────────────── eslatma ───────────────────────────

ESLATMA_1 = ("📚 <b>{fan} qo'llanmasi</b> buyurtmangiz (#{id}) kutib turibdi.\n\n"
             "To'lovni qilgan bo'lsangiz, chek rasmini shu yerga yuboring — admin tasdiqlashi "
             "bilan kitob kodi bilan keladi. Savol tug'ilsa, adminga yozing.")
ESLATMA_2 = ("👋 {fan} qo'llanmasining namunasini ko'rdingizmi? Bir necha betini ochib ko'ring — "
             "tanlash osonlashadi.\n\nBuyurtma #{id} hali ochiq. Kerak bo'lmasa, bir bosishda yopiladi.")


async def eslatma_aylanasi(bot: Bot) -> None:
    await asyncio.sleep(60)
    while True:
        try:
            await _eslatma_bir_marta(bot)
        except Exception:
            log.exception("Qo'llanma eslatmasi")
        await asyncio.sleep(15 * 60)


async def _eslatma_bir_marta(bot: Bot) -> None:
    async with SessionLocal() as session:
        r1 = (await _q(session,
                       "SELECT id, tg_id, fan FROM qollanma_buyurtma WHERE holat='tanlandi' AND eslatma=0 "
                       "AND yaratildi <= datetime('now','-2 hours') AND yaratildi >= datetime('now','-3 days')")).all()
        r2 = (await _q(session,
                       "SELECT id, tg_id, fan FROM qollanma_buyurtma WHERE holat='tanlandi' AND eslatma=1 "
                       "AND yaratildi <= datetime('now','-24 hours') AND yaratildi >= datetime('now','-4 days')")).all()
        for bid, tg, kod in r1:
            f = fan(kod) or {"nom": kod}
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [KB(text="💳 To'lov ma'lumoti", callback_data=f"ql:tolov:{bid}")],
                [KB(text="❓ Adminga yozish", url=admin_url())]])
            await _eslat(bot, session, bid, tg, ESLATMA_1.format(fan=_h(f["nom"]), id=bid), kb, 1)
        for bid, tg, kod in r2:
            f = fan(kod) or {"nom": kod}
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [KB(text="📖 Namunani ko'rish", callback_data=f"ql:nam:{kod}"),
                 KB(text="💳 To'lov ma'lumoti", callback_data=f"ql:tolov:{bid}")],
                [KB(text="✖️ Kerak emas", callback_data=f"ql:bekor:{bid}")]])
            await _eslat(bot, session, bid, tg, ESLATMA_2.format(fan=_h(f["nom"]), id=bid), kb, 2)


async def _eslat(bot: Bot, session, bid: int, tg: int, matn: str, kb, n: int) -> None:
    await _q(session, "UPDATE qollanma_buyurtma SET eslatma=:n WHERE id=:i", n=n, i=bid)
    await session.commit()
    try:
        await bot.send_message(tg, matn, reply_markup=kb)
    except Exception:
        log.info("Eslatma yetmadi (#%s)", bid)
    await asyncio.sleep(0.3)


@router.startup()
async def _ishga_tushir(bot: Bot) -> None:
    try:
        await jadval_tayyorla()
        katalog()
    except Exception:
        log.exception("Qo'llanma jadvali/katalogi tayyorlanmadi")
    # 19.11.2026: avto eslatma to'xtatildi
    # asyncio.create_task(eslatma_aylanasi(bot))


# ─────────────────────────── admin panel (/qadmin) ───────────────────────────

def _adminmi(user: Optional[User], tg_id: int) -> bool:
    return tg_id in settings.admin_ids_list or (user is not None and (user.role or "") == "admin")


def _p_fanlar_kb() -> InlineKeyboardMarkup:
    q = []
    for k in FANLAR:
        f = fan(k)
        tayyor = sum(1 for x in f["kitoblar"] if x.get("file_id"))
        q.append([KB(text=f"{f['emoji']} {f['nom']} · {tayyor}/{len(f['kitoblar'])} PDF",
                     callback_data=f"ql:p:f:{k}")])
    q.append([KB(text="📥 PDF va kodlarni ommaviy yuklash", callback_data="ql:p:ommaviy")])
    q.append([KB(text="💳 Karta matni" + (" ✅" if katalog().get("karta") else " ❌"),
                 callback_data="ql:p:karta")])
    q.append([KB(text="🔗 Havolalar", callback_data="ql:p:havola"),
              KB(text="📊 Buyurtmalar", callback_data="ql:p:stat")])
    return InlineKeyboardMarkup(inline_keyboard=q)


def _p_fan_kb(kod: str) -> InlineKeyboardMarkup:
    q = []
    for k in fan(kod)["kitoblar"]:
        b = ("📄" if k.get("file_id") else "▫️") + ("🔑" if k.get("kod") else "▫️") + \
            ("👁" if k.get("namuna_file_id") else "▫️")
        q.append([KB(text=f"{b} {k['nom']}", callback_data=f"ql:p:k:{kod}:{k['id']}")])
    q.append([KB(text="➕ Kitob qo'shish", callback_data=f"ql:p:yangi:{kod}")])
    q.append([KB(text="⬅️ Fanlar", callback_data="ql:p:bosh")])
    return InlineKeyboardMarkup(inline_keyboard=q)


def _p_kitob_kb(kod: str, bid: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [KB(text="📄 PDF yuklash", callback_data=f"ql:p:pdf:{kod}:{bid}"),
         KB(text="🔑 Kod", callback_data=f"ql:p:kod:{kod}:{bid}")],
        [KB(text="👁 Namuna yuklash", callback_data=f"ql:p:nam:{kod}:{bid}"),
         KB(text="✏️ Nomi", callback_data=f"ql:p:nom:{kod}:{bid}")],
        [KB(text="🗑 O'chirish", callback_data=f"ql:p:del:{kod}:{bid}")],
        [KB(text="⬅️ Kitoblar", callback_data=f"ql:p:f:{kod}")],
    ])


PANEL_MATN = ("📚 <b>Qo'llanma do'koni — boshqaruv</b>\n\n"
              "📄 PDF yuklangan · 🔑 kod qo'yilgan · 👁 namuna bor\n"
              "Kitob PDF'ini botga forward qilsangiz kifoya — fayl Telegram'da saqlanadi.")


@router.message(Command("qadmin"))
async def cmd_qadmin(message: Message, state: FSMContext, user: User):
    if not _adminmi(user, message.from_user.id) or message.chat.type != "private":
        return
    await state.clear()
    await message.answer(PANEL_MATN, reply_markup=_p_fanlar_kb())


@router.callback_query(F.data.startswith("ql:p:"))
async def cb_panel(callback: CallbackQuery, state: FSMContext, session, user: User):
    if not _adminmi(user, callback.from_user.id):
        await callback.answer()
        return
    q = callback.data.split(":")
    amal = q[2]
    m = callback.message
    await callback.answer()
    if amal == "bosh":
        await state.clear()
        await m.edit_text(PANEL_MATN, reply_markup=_p_fanlar_kb())
    elif amal == "f":
        await state.clear()
        f = fan(q[3])
        await m.edit_text(f"{f['emoji']} <b>{_h(f['nom'])}</b> — kitoblar", reply_markup=_p_fan_kb(q[3]))
    elif amal == "k":
        k = kitob(q[3], q[4])
        if not k:
            return
        holat = (f"📄 PDF: {'✅ ' + _h(k.get('fayl_nomi') or '') if k.get('file_id') else '❌'}\n"
                 f"🔑 Kod: {'✅ qo‘yilgan' if k.get('kod') else '❌'}\n"
                 f"👁 Namuna: {'✅' if k.get('namuna_file_id') else '❌'}\n"
                 f"🧩 Shaxsiy nusxa: {'✅ asl fayl serverda' if _asl_yol(q[3], q[4]).exists() else '❌ umumiy kod bilan'}")
        await m.edit_text(f"📘 <b>{_h(k['nom'])}</b>\n\n{holat}", reply_markup=_p_kitob_kb(q[3], q[4]))
    elif amal in ("pdf", "kod", "nam", "nom"):
        st = {"pdf": QAdmin.pdf, "kod": QAdmin.kod, "nam": QAdmin.namuna, "nom": QAdmin.nom}[amal]
        await state.set_state(st)
        await state.update_data(qa_fan=q[3], qa_kitob=q[4])
        sorov = {
            "pdf": "📄 Kitobning to'liq PDF'ini yuboring yoki forward qiling.",
            "kod": "🔑 PDF kodini yozing. Xaridorga PDF bilan birga shu kod boradi.",
            "nam": "👁 Namuna PDF'ini yuboring (5–6 bet).",
            "nom": "✏️ Kitobning yangi nomini yozing.",
        }[amal]
        await m.answer(sorov + "\n\nBekor qilish: /bekor")
    elif amal == "del":
        d = katalog()
        f = d["fanlar"][q[3]]
        f["kitoblar"] = [x for x in f["kitoblar"] if x["id"] != q[4]]
        saqla(d)
        await m.edit_text(f"{f['emoji']} <b>{_h(f['nom'])}</b> — kitoblar", reply_markup=_p_fan_kb(q[3]))
    elif amal == "yangi":
        await state.set_state(QAdmin.yangi)
        await state.update_data(qa_fan=q[3])
        await m.answer("➕ Yangi kitob nomini yozing (masalan: «7-sinf · Geografiya»).\n\nBekor qilish: /bekor")
    elif amal == "ommaviy":
        await state.set_state(QAdmin.ommaviy)
        await m.answer(
            "📥 <b>Ommaviy yuklash</b>\n\n"
            "Kitob PDF'larini va kodlar yozilgan xabarlarni shu chatga istalgan tartibda forward qiling. "
            "Bot o'zi aniqlaydi:\n"
            "• PDF qaysi kitobligini — fayl nomi va kodi bo'yicha;\n"
            "• kod qaysi kitobniki ekanini — «7 / Jahon tarixi / kod» kabi yozuvdan yoki PDF'ni ochib ko'rib.\n\n"
            "Kodli xabarlar tekshirilgach chatdan o'chiriladi, bot kodlarni hech qayerda qaytarib yozmaydi.\n\n"
            "Tugatish: /bekor")
    elif amal == "karta":
        await state.set_state(QAdmin.karta)
        await m.answer("💳 To'lov kartasi matnini yozing — karta raqami va egasining ismi. "
                       "Xaridorlarga aynan shu matn ko'rsatiladi.\n\nBekor qilish: /bekor")
    elif amal == "havola":
        me = await callback.bot.get_me()
        satr = "\n".join(f"{fan(k)['emoji']} <code>https://t.me/{me.username}?start=qollanma_{k}</code>"
                         for k in FANLAR)
        await m.answer(f"🔗 <b>Qo'llanma havolalari</b>\n\n{satr}\n\n"
                       f"Hammasi bitta joyda: <code>https://t.me/{me.username}?start=qollanma</code>")
    elif amal == "stat":
        r = (await _q(session, "SELECT fan, holat, COUNT(*), COALESCE(SUM(summa),0) FROM qollanma_buyurtma "
                               "WHERE yaratildi >= datetime('now','-30 days') GROUP BY fan, holat")).all()
        if not r:
            await m.answer("📊 Oxirgi 30 kunda buyurtma yo'q.")
            return
        satr = "\n".join(f"• {fan(a)['nom'] if fan(a) else a} · {h}: {n} ta · {pul(s)}" for a, h, n, s in r)
        await m.answer(f"📊 <b>Oxirgi 30 kun</b>\n\n{satr}")


def _kitob_yangila(fan_kod: str, kitob_id: str, **ustun) -> Optional[dict]:
    d = katalog()
    for k in d["fanlar"][fan_kod]["kitoblar"]:
        if k["id"] == kitob_id:
            k.update(ustun)
            saqla(d)
            return k
    return None


@router.message(QAdmin.pdf, F.document)
async def qa_pdf(message: Message, state: FSMContext, bot: Bot):
    d = await state.get_data()
    doc = message.document
    if (doc.mime_type or "") != "application/pdf":
        await message.answer("Bu PDF emas. PDF faylni yuboring.")
        return
    k = _kitob_yangila(d["qa_fan"], d["qa_kitob"], file_id=doc.file_id, fayl_nomi=doc.file_name or "",
                       hajm=doc.file_size or 0)
    await state.clear()
    eski = _asl_yol(d["qa_fan"], d["qa_kitob"])
    if eski.exists():
        eski.unlink()          # yangi PDF keldi — eski asl nusxa endi to'g'ri emas
    if (doc.file_size or 0) <= NAMUNA_MAX:
        ok = await asl_saqla(bot, d["qa_fan"], d["qa_kitob"], doc.file_id)
        qism = ("🧩 Har xaridorga shaxsiy kodli nusxa tayyorlanadi." if ok else
                "⚠️ Asl nusxa serverga yuklanmadi — xaridorga umumiy fayl va kod boradi.")
    else:
        qism = ("ℹ️ Fayl 20 MB dan katta: bot uni serverga o'zi yuklab ololmaydi. Shaxsiy kodli "
                "nusxa uchun asl faylni serverga joylash kerak — ungacha umumiy kod bilan yuboriladi.")
    await message.answer(f"✅ PDF saqlandi: <b>{_h(k['nom'] if k else '')}</b>\n{qism}",
                         reply_markup=_p_kitob_kb(d["qa_fan"], d["qa_kitob"]))
    if k and not k.get("namuna_file_id"):
        asyncio.create_task(_namuna_avto(bot, message.chat.id, d["qa_fan"], d["qa_kitob"]))


@router.message(Command("qnusxa"))
async def cmd_qnusxa(message: Message, command: CommandObject, session, user: User, bot: Bot):
    """/qnusxa <buyurtma №> — xaridorga barcha kitoblarni YANGI shaxsiy kod bilan qayta yuboradi."""
    if not _adminmi(user, message.from_user.id) or message.chat.type != "private":
        return
    arg = (command.args or "").strip().lstrip("#")
    if not arg.isdigit():
        await message.answer("Foydalanish: <code>/qnusxa 57</code> — buyurtma raqami bilan.")
        return
    b = await buyurtma(session, int(arg))
    if not b or b["holat"] != "tasdiqlandi":
        await message.answer("Bunday tasdiqlangan buyurtma topilmadi.")
        return
    await message.answer(f"⏳ #{b['id']}: yangi kodli nusxalar tayyorlanmoqda…")
    yetmadi = await _kitoblarni_yubor(bot, b, qayta=True)
    await message.answer(f"✅ #{b['id']}: yuborildi." + (
        f"\n⚠️ Yuborilmadi: {_h(', '.join(yetmadi))}" if yetmadi else ""))


@router.message(QAdmin.kod, F.text, ~F.text.startswith("/"))
async def qa_kod(message: Message, state: FSMContext, bot: Bot):
    d = await state.get_data()
    kod = message.text.strip()[:64]
    k = _kitob_yangila(d["qa_fan"], d["qa_kitob"], kod=kod)
    await state.clear()
    try:
        await message.delete()       # kod chatda ochiq turmasin
    except Exception:
        pass
    await message.answer(f"✅ Kod saqlandi: <b>{_h(k['nom'] if k else '')}</b>",
                         reply_markup=_p_kitob_kb(d["qa_fan"], d["qa_kitob"]))
    if k and k.get("file_id") and not k.get("namuna_file_id"):
        asyncio.create_task(_namuna_avto(bot, message.chat.id, d["qa_fan"], d["qa_kitob"]))


@router.message(QAdmin.namuna, F.document)
async def qa_namuna(message: Message, state: FSMContext):
    d = await state.get_data()
    k = _kitob_yangila(d["qa_fan"], d["qa_kitob"], namuna_file_id=message.document.file_id)
    await state.clear()
    await message.answer(f"✅ Namuna saqlandi: <b>{_h(k['nom'] if k else '')}</b>",
                         reply_markup=_p_kitob_kb(d["qa_fan"], d["qa_kitob"]))


@router.message(QAdmin.nom, F.text, ~F.text.startswith("/"))
async def qa_nom(message: Message, state: FSMContext):
    d = await state.get_data()
    _kitob_yangila(d["qa_fan"], d["qa_kitob"], nom=message.text.strip()[:80])
    await state.clear()
    await message.answer("✅ Nomi o'zgardi.", reply_markup=_p_kitob_kb(d["qa_fan"], d["qa_kitob"]))


@router.message(QAdmin.yangi, F.text, ~F.text.startswith("/"))
async def qa_yangi(message: Message, state: FSMContext):
    d = await state.get_data()
    kat = katalog()
    f = kat["fanlar"][d["qa_fan"]]
    bid = f"{d['qa_fan'][0]}x{len(f['kitoblar']) + 1}"
    while any(x["id"] == bid for x in f["kitoblar"]):
        bid += "x"
    f["kitoblar"].append({"id": bid, "nom": message.text.strip()[:80]})
    saqla(kat)
    await state.clear()
    await message.answer("✅ Kitob qo'shildi.", reply_markup=_p_fan_kb(d["qa_fan"]))


@router.message(QAdmin.karta, F.text, ~F.text.startswith("/"))
async def qa_karta(message: Message, state: FSMContext):
    d = katalog()
    d["karta"] = message.text.strip()[:300]
    saqla(d)
    await state.clear()
    try:
        await message.delete()
    except Exception:
        pass
    await message.answer("✅ Karta matni saqlandi. Endi xaridorlar to'lovni shu kartaga qiladi.",
                         reply_markup=_p_fanlar_kb())


# ─────────────────────────── avtomatik namuna ───────────────────────────

def _namuna_yasash(manba: bytes, kod: str, nom: str) -> Optional[bytes]:
    import pymupdf
    doc = pymupdf.open(stream=manba, filetype="pdf")
    if doc.needs_pass and not (kod and doc.authenticate(kod)):
        return None
    n = doc.page_count
    if n == 0:
        return None
    # muqova + mundarija emas, ichki betlardan ham ko'rinsin: 1–3 va o'rtadan 3 bet
    betlar = list(range(min(3, n)))
    orta = n // 3
    betlar += [b for b in range(orta, min(orta + NAMUNA_BET - len(betlar), n)) if b not in betlar]
    yangi = pymupdf.open()
    for b in betlar:
        yangi.insert_pdf(doc, from_page=b, to_page=b)
    for p in yangi:
        r = p.rect
        p.insert_text((r.width * 0.12, r.height * 0.62), "NAMUNA · UZZEHN", fontsize=min(r.width, r.height) / 9,
                      rotate=0, color=(0.75, 0.75, 0.80), fill_opacity=0.35, stroke_opacity=0.35,
                      morph=(pymupdf.Point(r.width / 2, r.height / 2), pymupdf.Matrix(-30)))
        p.insert_text((24, r.height - 14), f"Namuna · {nom} · to'liq kitob: @{settings.BRAND_BOT_USERNAME or 'uzzehn_bot'}",
                      fontsize=8, color=(0.3, 0.3, 0.4))
    return yangi.tobytes(garbage=3, deflate=True)


async def _namuna_avto(bot: Bot, chat_id: int, kod_fan: str, bid: str) -> None:
    k = kitob(kod_fan, bid)
    if not k or not k.get("file_id"):
        return
    if (k.get("hajm") or 0) > NAMUNA_MAX:
        await bot.send_message(chat_id, f"ℹ️ «{_h(k['nom'])}» 20 MB dan katta — namunani avtomatik "
                                        "yasab bo'lmaydi. 5–6 betlik namuna PDF'ini «👁 Namuna yuklash» "
                                        "orqali yuboring.")
        return
    try:
        buf = io.BytesIO()
        await bot.download(k["file_id"], destination=buf)
        tayyor = await asyncio.to_thread(_namuna_yasash, buf.getvalue(), k.get("kod") or "", k["nom"])
        if tayyor is None:
            await bot.send_message(chat_id, f"🔑 «{_h(k['nom'])}» kodli PDF — namuna yasash uchun avval "
                                            "kodini kiriting (🔑 Kod).")
            return
        nomi = re.sub(r"[^\w\-]+", "_", k["nom"])[:60] + "_NAMUNA.pdf"
        m = await bot.send_document(chat_id, BufferedInputFile(tayyor, filename=nomi),
                                    caption=f"👁 Namuna avtomatik tayyorlandi: <b>{_h(k['nom'])}</b>\n"
                                            "Yoqmasa, «👁 Namuna yuklash» orqali o'zingiznikini yuboring.")
        _kitob_yangila(kod_fan, bid, namuna_file_id=m.document.file_id)
    except Exception:
        log.exception("Avto namuna yasalmadi (%s/%s)", kod_fan, bid)


# ─────────────────────────── ommaviy yuklash (PDF + kodlar) ───────────────────────────
#
# Admin PDF'lar va kodli xabarlarni istalgan tartibda forward qiladi. Kod qaysi
# kitobniki ekani «7 / Jahon tarixi / KOD» yozuvidan yoki PDF'ni shu kod bilan
# ochib ko'rishdan aniqlanadi. Kodlar hech qachon javobda qaytarilmaydi.

KOD_RE = re.compile(r"^[A-Za-z0-9]{10,32}$")
_FAN_KALIT = (("fizika", "fizik"), ("tarix", "tarix"), ("geografiya", "geograf"), ("biologiya", "biolog"),
              ("biologiya", "botanik"), ("biologiya", "zoolog"), ("biologiya", "odam"), ("biologiya", "sitolog"),
              ("biologiya", "genetik"))


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def _kalitlar(nom: str) -> set[str]:
    n = _norm(nom)
    k = {str(int(x)) for x in re.findall(r"(?<!\d)(\d{1,2})(?=sinf)", n)}
    for so in ("ozbekiston", "jahon", "qadimgi", "mock", "attestatsiya", "darslik", "premium", "avezov",
               "variant", "amaliy", "materik", "okean", "ortaosiyo", "iqtisodiy", "tabiiy", "sertifikat"):
        if so in n or (so == "ozbekiston" and "uzbekiston" in n) or (so == "ortaosiyo" and "urtaosiyo" in n):
            k.add(so)
    return k


def _kod_ochadimi(yol: str, kod: str) -> bool:
    import pymupdf
    try:
        d = pymupdf.open(yol)
        return (not d.needs_pass) or bool(d.authenticate(kod))
    except Exception:
        return False


def _kitob_nomdan(fayl_nomi: str) -> Optional[tuple[str, str]]:
    """Fayl nomidan kitobni topadi: avval aynan shu nom, keyin kalit so'zlar (bittasi aniq bo'lsa)."""
    kat = katalog()["fanlar"]
    for f, v in kat.items():
        for k in v["kitoblar"]:
            if k.get("fayl_nomi") and k["fayl_nomi"] == fayl_nomi:
                return f, k["id"]
    n = _norm(fayl_nomi)
    fanlar = [f for f, kal in _FAN_KALIT if kal in n]
    fk = _kalitlar(fayl_nomi)
    if not fk:
        return None
    eng, topildi = 0, []
    for f, v in kat.items():
        if fanlar and f not in fanlar:
            continue
        for k in v["kitoblar"]:
            ball = len(fk & _kalitlar(k["nom"]))
            if ball > eng:
                eng, topildi = ball, [(f, k["id"])]
            elif ball == eng and ball:
                topildi.append((f, k["id"]))
    return topildi[0] if len(topildi) == 1 and (eng >= 2 or (fanlar and eng >= 1)) else None


def _yorliqli_kodlar(matn: str) -> list[tuple[Optional[tuple[str, str]], str]]:
    """«7 / Jahon tarixi / KOD» ketma-ketligidan (kitob, kod) juftlarini oladi."""
    nat, sinf, nom = [], None, None
    for satr in [s.strip() for s in (matn or "").splitlines() if s.strip()]:
        if re.fullmatch(r"\d{1,2}(\s*-?\s*sinf)?", satr, flags=re.I):
            sinf, nom = re.match(r"\d{1,2}", satr).group(0), None
        elif KOD_RE.fullmatch(satr):
            kitob_ = None
            if sinf and nom:
                kitob_ = _kitob_nomdan(f"{sinf}-sinf {nom}") or _kitob_nomdan(f"{sinf}-sinf {nom} tarix")
            nat.append((kitob_, satr))
            nom = None
        else:
            nom = satr
    return nat


def _kutish() -> list[str]:
    return list(katalog().get("kutish_kodlar") or [])


def _kutish_saqla(kodlar: list[str]) -> None:
    d = katalog()
    d["kutish_kodlar"] = list(dict.fromkeys(kodlar))[-200:]
    saqla(d)


def _kirim() -> list[dict]:
    return list(katalog().get("kirim") or [])


def _kirim_saqla(r: list[dict]) -> None:
    d = katalog()
    d["kirim"] = r
    saqla(d)


def _moslashtir() -> list[str]:
    """Kodsiz asl PDF'larga kutilayotgan kodlarni sinaydi; egasiz PDF'larni ma'lum kodlar bilan aniqlaydi."""
    xabar = []
    kutish = _kutish()
    ishlatilgan = set()
    for f, v in katalog()["fanlar"].items():
        for k in v["kitoblar"]:
            yol = _asl_yol(f, k["id"])
            if not yol.exists():
                continue
            if k.get("kod") and _kod_ochadimi(str(yol), k["kod"]):
                continue
            for kod in kutish:
                if _kod_ochadimi(str(yol), kod):
                    _kitob_yangila(f, k["id"], kod=kod)
                    ishlatilgan.add(kod)
                    xabar.append(f"🔑 {k['nom']} — kod mos keldi")
                    break
    # egasiz (kirim) PDF'lar: katalogdagi kodlar va kutilayotganlar bilan sinab, kitobini topish
    qolgan = []
    for r in _kirim():
        yol = Path(r["yol"])
        topildi = None
        if yol.exists():
            for f, v in katalog()["fanlar"].items():
                for k in v["kitoblar"]:
                    if k.get("kod") and not _asl_yol(f, k["id"]).exists() and _kod_ochadimi(str(yol), k["kod"]):
                        topildi = (f, k["id"])
                        break
                if topildi:
                    break
        if not topildi and yol.exists():
            nomdan = _kitob_nomdan(r.get("fayl_nomi") or "")
            if nomdan and not _asl_yol(*nomdan).exists():
                topildi = nomdan
        if topildi:
            f, bid = topildi
            os.replace(yol, _asl_yol(f, bid))
            _kitob_yangila(f, bid, file_id=r["file_id"], fayl_nomi=r["fayl_nomi"], hajm=r["hajm"])
            xabar.append(f"📄 {kitob(f, bid)['nom']} — PDF kodi orqali topildi")
        else:
            qolgan.append(r)
    _kirim_saqla(qolgan)
    if ishlatilgan:
        _kutish_saqla([k for k in kutish if k not in ishlatilgan])
    return xabar


_OM_LOCK = asyncio.Lock()


@router.message(QAdmin.ommaviy, F.document)
async def om_pdf(message: Message, bot: Bot, user: User):
    if not _adminmi(user, message.from_user.id):
        return
    async with _OM_LOCK:
        await _om_pdf(message, bot)


async def _om_pdf(message: Message, bot: Bot):
    doc = message.document
    if (doc.mime_type or "") != "application/pdf":
        await message.answer("Bu PDF emas — o'tkazib yuborildi.")
        return
    nom = doc.file_name or "nomsiz.pdf"
    topildi = _kitob_nomdan(nom)
    katta = (doc.file_size or 0) > NAMUNA_MAX
    if topildi:
        f, bid = topildi
        _kitob_yangila(f, bid, file_id=doc.file_id, fayl_nomi=nom, hajm=doc.file_size or 0)
        holat = f"📄 <b>{_h(kitob(f, bid)['nom'])}</b> — PDF saqlandi"
        if not katta and not _asl_yol(f, bid).exists():
            await asl_saqla(bot, f, bid, doc.file_id)
        elif katta and not _asl_yol(f, bid).exists():
            holat += " (20 MB dan katta — shaxsiy nusxa uchun asl fayl serverga qo'yiladi)"
    elif not katta:
        ASL.mkdir(parents=True, exist_ok=True)
        yol = ASL / f"kirim_{doc.file_unique_id}.pdf"
        try:
            await bot.download(doc.file_id, destination=str(yol))
            os.chmod(yol, 0o600)
        except Exception:
            log.exception("Kirim PDF yuklanmadi")
        r = [x for x in _kirim() if x["file_id"] != doc.file_id]
        r.append({"file_id": doc.file_id, "fayl_nomi": nom, "hajm": doc.file_size or 0, "yol": str(yol)})
        _kirim_saqla(r)
        holat = f"📄 «{_h(nom)}» — qaysi kitobligi kodi kelganda aniqlanadi"
    else:
        holat = (f"⚠️ «{_h(nom)}» — kitobi aniqlanmadi va 20 MB dan katta. "
                 "/qadmin → kitob → «PDF yuklash» orqali qo'lda biriktiring.")
    if message.caption:
        juftlar = _yorliqli_kodlar(message.caption)
        if juftlar:
            kutish = _kutish()
            for kitob_, kod in juftlar:
                if kitob_:
                    _kitob_yangila(kitob_[0], kitob_[1], kod=kod)
                    holat += f"\n🔑 {_h(kitob(*kitob_)['nom'])} — kod saqlandi"
                else:
                    kutish.append(kod)
            _kutish_saqla(kutish)
            try:
                await message.delete()
            except Exception:
                pass
    qo = await asyncio.to_thread(_moslashtir)
    await message.answer(holat + ("\n" + "\n".join(_h(x) for x in qo) if qo else ""))


@router.message(QAdmin.ommaviy, F.text, ~F.text.startswith("/"))
async def om_kod(message: Message, user: User):
    if not _adminmi(user, message.from_user.id):
        return
    async with _OM_LOCK:
        await _om_kod(message)


async def _om_kod(message: Message):
    juftlar = _yorliqli_kodlar(message.text)
    if not juftlar:
        await message.answer("Bu xabarda kod topilmadi.")
        return
    try:
        await message.delete()
    except Exception:
        pass
    satrlar, kutish = [], _kutish()
    for kitob_, kod in juftlar:
        if kitob_:
            f, bid = kitob_
            _kitob_yangila(f, bid, kod=kod)
            satrlar.append(f"🔑 {kitob(f, bid)['nom']} — kod saqlandi")
        else:
            kutish.append(kod)
    _kutish_saqla(kutish)
    qo = await asyncio.to_thread(_moslashtir)
    satrlar += qo
    yangi_kutish = len(_kutish())
    if yangi_kutish:
        satrlar.append(f"⏳ {yangi_kutish} ta kod hali biror PDF'ga mos kelmadi — PDF kelganda yana sinaladi")
    await message.answer("\n".join(_h(s) for s in satrlar) or "Saqlandi.")


# ─────────── kitob PDF'ini bir bosishda biriktirish (15.11.2026) ───────────

KITOB_KUTISH: dict[str, dict] = {}
_KK_MUDDAT = 6 * 3600


def _kk_tozala() -> None:
    chegara = time.time() - _KK_MUDDAT
    for t in [t for t, v in KITOB_KUTISH.items() if v["t"] < chegara]:
        KITOB_KUTISH.pop(t, None)


def _mb(hajm) -> str:
    return f"{(hajm or 0) / 1048576:.1f} MB"


def _kk_fanlari(nom: str) -> list[str]:
    n = _norm(nom)
    return list(dict.fromkeys(f for f, kal in _FAN_KALIT if kal in n))


def _kk_bosh(tok: str) -> str:
    r = KITOB_KUTISH[tok]
    return (f"📚 <b>Kitob fayli keldi</b> — chek emas, sotuvga yozilmaydi.\n\n"
            f"📄 {_h(r['nom'])} · {_mb(r['hajm'])}\n")


def _kk_matn(tok: str, f: str, bid: str) -> str:
    r = KITOB_KUTISH[tok]
    k = kitob(f, bid) or {"nom": bid}
    s = _kk_bosh(tok) + f"➡️ Kitob: {(fan(f) or {}).get('emoji', '')} <b>{_h(k['nom'])}</b>"
    if k.get("file_id"):
        s += (f"\n\nℹ️ Bu kitobda PDF allaqachon bor: {_h(k.get('fayl_nomi') or '—')} · {_mb(k.get('hajm'))}. "
              "«Almashtirish» bosilsa yangisi qo'yiladi, eskisi zaxiraga olinadi.")
    if "PROTECT" in (r["nom"] or "").upper() and not k.get("kod"):
        s += ("\n\n⚠️ Fayl qulfli (PROTECTED), bu kitobning kodi esa hali kiritilmagan. Kod kiritilmaguncha "
              "kitob xaridorga yuborilmaydi — kodni /qadmin → kitob → «🔑 Kod» orqali o'zingiz kiriting.")
    return s


def _kk_tasdiq_kb(tok: str, f: str, bid: str) -> InlineKeyboardMarkup:
    k = kitob(f, bid) or {}
    amal = "♻️ Almashtirish" if k.get("file_id") else "✅ Biriktirish"
    return InlineKeyboardMarkup(inline_keyboard=[
        [KB(text=amal, callback_data=f"ql:ko:{tok}:{f}:{bid}")],
        [KB(text="📚 Boshqa kitob", callback_data=f"ql:kt:{tok}:0"),
         KB(text="❌ Bekor qilish", callback_data=f"ql:kx:{tok}")],
    ])


def _kk_fan_kb(tok: str) -> InlineKeyboardMarkup:
    q = [[KB(text=f"{fan(k)['emoji']} {fan(k)['nom']}", callback_data=f"ql:kf:{tok}:{k}")]
         for k in FANLAR if fan(k)]
    q.append([KB(text="❌ Bekor qilish", callback_data=f"ql:kx:{tok}")])
    return InlineKeyboardMarkup(inline_keyboard=q)


def _kk_kitob_kb(tok: str, f: str) -> InlineKeyboardMarkup:
    q = [[KB(text=("📄 " if k.get("file_id") else "▫️ ") + k["nom"], callback_data=f"ql:kb:{tok}:{f}:{k['id']}")]
         for k in fan(f)["kitoblar"]]
    q.append([KB(text="⬅️ Fanlar", callback_data=f"ql:kt:{tok}:0"),
              KB(text="❌ Bekor qilish", callback_data=f"ql:kx:{tok}")])
    return InlineKeyboardMarkup(inline_keyboard=q)


def _kk_tanlov(tok: str, hamma: bool) -> tuple[str, InlineKeyboardMarkup]:
    fanlar = [] if hamma else [f for f in _kk_fanlari(KITOB_KUTISH[tok]["nom"]) if fan(f)]
    if len(fanlar) == 1:
        return _kk_bosh(tok) + f"Qaysi kitobga biriktiray? ({_h(fan(fanlar[0])['nom'])})", _kk_kitob_kb(tok, fanlar[0])
    return _kk_bosh(tok) + "Qaysi fanning kitobi?", _kk_fan_kb(tok)


async def kitob_pdf_qabul(message: Message, bot: Bot) -> None:
    """Kitob PDF'ini qabul qiladi: mos kitobni taklif qiladi yoki tanlatadi. Hech narsa
    admin bosmaguncha yozilmaydi."""
    doc = message.document
    _kk_tozala()
    tok = secrets.token_hex(4)
    KITOB_KUTISH[tok] = dict(t=time.time(), file_id=doc.file_id, nom=doc.file_name or "nomsiz.pdf",
                             hajm=doc.file_size or 0)
    topildi = _kitob_nomdan(doc.file_name or "")
    if topildi:
        await message.reply(_kk_matn(tok, *topildi), reply_markup=_kk_tasdiq_kb(tok, *topildi))
        return
    matn, kb = _kk_tanlov(tok, False)
    await message.reply(matn, reply_markup=kb)


async def _pdf_biriktir(bot: Bot, chat_id: int, f: str, bid: str, r: dict) -> tuple[Optional[dict], str]:
    """Kitobga yangi PDF qo'yadi («PDF yuklash» bilan bir xil). Eski file_id katalogda
    «oldingi» bo'lib, eski asl nusxa esa asl/eski/ papkasida saqlanib qoladi."""
    oldin = kitob(f, bid) or {}
    ustun = dict(file_id=r["file_id"], fayl_nomi=r["nom"], hajm=r["hajm"])
    if oldin.get("file_id") and oldin["file_id"] != r["file_id"]:
        ustun["oldingi"] = {**{x: oldin.get(x) for x in ("file_id", "fayl_nomi", "hajm")},
                            "vaqt": datetime.now().isoformat(timespec="seconds")}
    k = _kitob_yangila(f, bid, **ustun)
    eski = _asl_yol(f, bid)
    if eski.exists():
        zaxira = ASL / "eski"
        zaxira.mkdir(parents=True, exist_ok=True)
        os.chmod(zaxira, 0o700)
        os.replace(eski, zaxira / f"{f}__{bid}_{datetime.now():%Y%m%d_%H%M%S}.pdf")
    if (r["hajm"] or 0) <= NAMUNA_MAX:
        ok = await asl_saqla(bot, f, bid, r["file_id"])
        qism = ("🧩 Har xaridorga shaxsiy kodli nusxa tayyorlanadi." if ok else
                "⚠️ Asl nusxa serverga yuklanmadi — xaridorga umumiy fayl va kod boradi.")
    else:
        qism = ("ℹ️ Fayl 20 MB dan katta: bot uni serverga o'zi yuklab ololmaydi. Shaxsiy kodli "
                "nusxa uchun asl faylni serverga joylash kerak — ungacha umumiy kod bilan yuboriladi.")
    if k and "PROTECT" in (r["nom"] or "").upper() and not k.get("kod"):
        qism += "\n🔑 Endi kodini kiriting — pastdagi «🔑 Kod» tugmasi. Kodsiz kitob xaridorga yuborilmaydi."
    if k and not k.get("namuna_file_id"):
        asyncio.create_task(_namuna_avto(bot, chat_id, f, bid))
    return k, qism


@router.callback_query(F.data.startswith("ql:k"))
async def cb_kitob_pdf(callback: CallbackQuery, user: User, bot: Bot):
    if not _adminmi(user, callback.from_user.id):
        await callback.answer()
        return
    q = (callback.data or "").split(":")
    amal, tok = q[1], (q[2] if len(q) > 2 else "")
    m = callback.message
    if tok not in KITOB_KUTISH:
        await callback.answer("Bu so'rov eskirgan — PDF'ni qaytadan yuboring.", show_alert=True)
        try:
            await m.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        return
    if amal == "kx":
        KITOB_KUTISH.pop(tok, None)
        await m.edit_text("❌ Bekor qilindi — PDF hech qayerga yozilmadi.", reply_markup=None)
    elif amal == "kt":
        matn, kb = _kk_tanlov(tok, len(q) > 3)
        await m.edit_text(matn, reply_markup=kb)
    elif amal == "kf" and len(q) > 3 and fan(q[3]):
        await m.edit_text(_kk_bosh(tok) + f"Qaysi kitobga biriktiray? ({_h(fan(q[3])['nom'])})",
                          reply_markup=_kk_kitob_kb(tok, q[3]))
    elif amal == "kb" and len(q) > 4 and kitob(q[3], q[4]):
        await m.edit_text(_kk_matn(tok, q[3], q[4]), reply_markup=_kk_tasdiq_kb(tok, q[3], q[4]))
    elif amal == "ko" and len(q) > 4 and kitob(q[3], q[4]):
        r = KITOB_KUTISH.pop(tok)
        async with _OM_LOCK:
            k, qism = await _pdf_biriktir(bot, m.chat.id, q[3], q[4], r)
        await m.edit_text(f"✅ PDF saqlandi: <b>{_h(k['nom'] if k else '')}</b>\n{qism}",
                          reply_markup=_p_kitob_kb(q[3], q[4]))
    await callback.answer()
