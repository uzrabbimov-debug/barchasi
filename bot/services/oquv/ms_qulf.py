# -*- coding: utf-8 -*-
"""Geografiya MS bloklari qulfi.

QOIDA (13.10.2026, egasi tanlagan): «Milliy sertifikat: mavzu testlari»
bo'limidagi har bir blok (geo_ms_t01..t14) faqat unga tegishli darslik
mavzularining HAR BIRI 80% bilan tugatilgandan keyin ochiladi.
«📝 Test» (aralash) va MOCK bunga kirmaydi.

Mavzu «tugatilgan» hisoblanadi, agar:
  * `user_topic_progress.mastered = 1` (adaptiv sessiya 80%+ va zaif qism yo'q), YOKI
  * `accuracy_percent >= 80` va urinishlar soni >= min(10, mavzudagi test soni).

Testi yo'q mavzular, «Amaliy mashg'ulot», «Takrorlash», «Umumlashtiruvchi»,
«Loyiha» darslari talabga kirmaydi (ularni tugatib bo'lmaydi).

Darslikning ikki nashri bor joyda (6-sinf 2017 / 7-sinf 2022,
9-sinf / 10-sinf) — bittasini to'liq tugatish yetarli.
"""
from __future__ import annotations

import re

from sqlalchemy import text

CHEGARA = 80
MIN_URINISH = 10
ISTISNO = re.compile(r"amaliy|takrorlash|umumlashtiruvchi|loyiha", re.I)


def _r(prefix: str, a: int, b: int, *skip: int) -> list[str]:
    return [f"{prefix}_{i:03d}" for i in range(a, b + 1) if i not in skip]


# blok kodi -> guruhlar; guruh = muqobil ro'yxatlar (bittasi to'liq bo'lsa yetarli)
XARITA: dict[str, list[list[list[str]]]] = {
    "geo_ms_t01": [[_r("geo_05", 1, 2) + _r("geo_07", 1, 2)]],
    "geo_ms_t02": [
        [_r("geo_05", 6, 12) + _r("geo_07b", 5, 11) + _r("geo_av", 1, 7)],
        [["geo_06_002"], _r("geo_07", 3, 6)],
    ],
    "geo_ms_t03": [[_r("geo_05", 3, 5) + ["geo_07b_010", "geo_av_019", "geo_av_021"]]],
    "geo_ms_t04": [
        [_r("geo_05", 13, 16)],
        [_r("geo_06", 3, 6) + ["geo_06_009"], ["geo_07_007", "geo_07_008", "geo_07_009", "geo_07_011"]],
    ],
    "geo_ms_t05": [
        [_r("geo_05", 21, 27) + _r("geo_av", 12, 16) + ["geo_av_020"]],
        [["geo_06_008"], ["geo_07_010"]],
    ],
    "geo_ms_t06": [
        [_r("geo_05", 17, 19) + _r("geo_av", 9, 11)],
        [["geo_06_007"] + _r("geo_06", 11, 15), _r("geo_07", 13, 16)],
    ],
    "geo_ms_t07": [
        [["geo_05_028", "geo_05_029"]],
        [_r("geo_06", 16, 66), _r("geo_07", 18, 59)],
    ],
    "geo_ms_t08": [[_r("geo_07b", 1, 34)]],
    "geo_ms_t09": [[_r("geo_07b", 35, 68)]],
    "geo_ms_t10": [[_r("geo_08", 1, 60)]],
    "geo_ms_t11": [
        [["geo_av_025", "geo_av_027"]],
        [_r("geo_09", 13, 22), _r("geo_10", 13, 21)],
    ],
    "geo_ms_t12": [[_r("geo_09", 23, 60), _r("geo_10", 22, 60)]],
    "geo_ms_t13": [
        [_r("geo_av", 22, 24) + ["geo_06_010"]],
        [_r("geo_09", 8, 12), _r("geo_10", 8, 12)],
    ],
    "geo_ms_t14": [[_r("geo_09", 1, 7), _r("geo_10", 1, 7)]],
}

_MAVZULAR: dict[str, tuple[int, str, int]] | None = None  # code -> (id, nom, testlar)
_KOD: dict[int, str] = {}  # MS blok id -> kod


async def _yukla(session) -> None:
    global _MAVZULAR
    if _MAVZULAR is not None:
        return
    rows = (await session.execute(text(
        "select p.id, p.code, p.name_uz_lat, "
        "(select count(*) from tests t where t.topic_id=p.id and t.is_published=1) "
        "from topics p where p.subject_id=9 and p.code like 'geo_%'"))).all()
    m = {}
    for tid, code, nom, n in rows:
        m[code] = (tid, nom or code, int(n or 0))
        if code in XARITA:
            _KOD[tid] = code
    _MAVZULAR = m


def _kerakli(codes: list[str]) -> list[tuple[int, str, int]]:
    out = []
    for c in codes:
        v = _MAVZULAR.get(c)
        if not v or v[2] <= 0 or ISTISNO.search(v[1]):
            continue
        out.append(v)
    return out


async def ms_blokmi(session, topic_id: int) -> bool:
    await _yukla(session)
    return topic_id in _KOD


async def holat(session, user, topic_id: int):
    """MS blok bo'lmasa None. Aks holda dict:
    ochiq, tugagan, jami, keyingi (id, nom) | None, nomi."""
    await _yukla(session)
    kod = _KOD.get(topic_id)
    if not kod:
        return None
    try:
        from bot.config import settings
        if getattr(user, "tg_user_id", None) in settings.admin_ids_list:
            return {"ochiq": True, "tugagan": 0, "jami": 0, "keyingi": None}
    except Exception:
        pass
    guruhlar = [[_kerakli(alt) for alt in g] for g in XARITA[kod]]
    ids = {v[0] for g in guruhlar for alt in g for v in alt}
    if not ids:
        return {"ochiq": True, "tugagan": 0, "jami": 0, "keyingi": None}
    rows = (await session.execute(text(
        "select topic_id, coalesce(mastered,0), coalesce(accuracy_percent,0), "
        "coalesce(total_attempts,0) from user_topic_progress "
        f"where user_id=:u and topic_id in ({','.join(str(i) for i in ids)})"),
        {"u": user.id})).all()
    pr = {r[0]: r for r in rows}

    def tugadi(v) -> bool:
        r = pr.get(v[0])
        if not r:
            return False
        if r[1]:
            return True
        return r[2] >= CHEGARA and r[3] >= min(MIN_URINISH, v[2])

    tugagan = jami = 0
    keyingi = None
    for g in guruhlar:
        g = [alt for alt in g if alt]
        if not g:
            continue
        # eng ko'p tugatilgan nashr; teng bo'lsa — yangisi (oxirgisi)
        eng = max(reversed(g), key=lambda alt: sum(tugadi(v) for v in alt) / len(alt))
        tugagan += sum(tugadi(v) for v in eng)
        jami += len(eng)
        if keyingi is None:
            for v in eng:
                if not tugadi(v):
                    keyingi = (v[0], v[1])
                    break
    return {"ochiq": tugagan >= jami, "tugagan": tugagan, "jami": jami,
            "keyingi": keyingi}


def qulf_matni(nomi: str, h: dict) -> str:
    from html import escape
    qolgan = h["jami"] - h["tugagan"]
    s = (f"🔒 <b>{escape(nomi)}</b> bloki hozircha yopiq.\n\n"
         f"Bu blok — Milliy sertifikat darajasidagi umumlashtiruvchi test. "
         f"Unga kirishdan oldin shu bo'limga tegishli darslik mavzularining "
         f"har birini kamida <b>{CHEGARA}%</b> natija bilan tugatish kerak.\n\n"
         f"📊 Tugatilgan: <b>{h['tugagan']}/{h['jami']}</b> mavzu"
         f" (yana {qolgan} ta qoldi)\n")
    if h.get("keyingi"):
        s += f"\n👉 Navbatdagi mavzu: <b>{escape(h['keyingi'][1])}</b>"
    return s


def qulf_tugmalari(h: dict):
    from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
    q = []
    if h.get("keyingi"):
        q.append([InlineKeyboardButton(text="▶️ Navbatdagi mavzuni boshlash",
                                       callback_data=f"jrn:topic:{h['keyingi'][0]}")])
    q.append([InlineKeyboardButton(text="📚 Mavzular", callback_data="jrn:topics")])
    return InlineKeyboardMarkup(inline_keyboard=q)


async def ekran(message, session, user, topic_id: int, edit: bool = True) -> bool:
    """Blok yopiq bo'lsa xabar (message) o'rniga qulf ekranini chiqaradi."""
    h = await holat(session, user, topic_id)
    if not h or h["ochiq"]:
        return False
    nomi = (await session.execute(text("select name_uz_lat from topics where id=:i"),
                                  {"i": topic_id})).scalar() or "MS"
    matn, kb = qulf_matni(nomi, h), qulf_tugmalari(h)
    if edit:
        try:
            await message.edit_text(matn, reply_markup=kb)
            return True
        except Exception:
            pass
    await message.answer(matn, reply_markup=kb)
    return True


async def tekshir(callback, session, user, topic_id: int) -> bool:
    """Callback uchun: blok yopiq bo'lsa qulf ekrani va True."""
    if not await ms_blokmi(session, topic_id):
        return False
    yopiq = await ekran(callback.message, session, user, topic_id, edit=True)
    if yopiq:
        try:
            await callback.answer(f"🔒 Avval darslik mavzularini {CHEGARA}% bilan tugating")
        except Exception:
            pass
    return yopiq


async def yopiqlar(session, user, topic_ids) -> set[int]:
    out = set()
    for tid in topic_ids:
        h = await holat(session, user, tid)
        if h and not h["ochiq"]:
            out.add(tid)
    return out
