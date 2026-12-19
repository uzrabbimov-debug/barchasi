"""Darslik mavzulari orasiga mock testlar (Rufat aka talabi, 23.11.2026).

Mavzular ro'yxatida belgilangan mavzudan KEYIN shu oraliqning mock testlari
tugma bo'lib chiqadi (mk:open:<id> — mock kartochkasini ochadi).
Bog'lanish mavzu ID si bo'yicha: botdagi tartib raqami darslik §
raqamidan farq qilishi mumkin, shuning uchun aniq mavzuga ilinadi.
"""
from aiogram.types import InlineKeyboardButton
from sqlalchemy import select

from bot.mock_models import MockTest

# topic_id -> (sarlavha, [mock_id, ...])
ORALIQ = {
    501: ("1–10 test", [216, 217, 218, 219, 220]),   # 9-sinf O'zb tarixi: Ashtarxoniylarning hukmronlik davri (§10)
    511: ("11–20 test", [227, 228, 229, 230, 231]),  # 9-sinf O'zb tarixi: Qo'ng'irotlar davrida Xiva me'morchiligi (§20)
}


def _qisqa(nom: str) -> str:
    return nom.split("— ", 1)[-1] if "— " in nom else nom


async def qoshish(session, kb, topics) -> None:
    ids = {t.id for t in topics} & set(ORALIQ)
    if not ids:
        return
    kerak = [m for tid in ids for m in ORALIQ[tid][1]]
    mocklar = {m.id: m for m in (await session.execute(
        select(MockTest).where(MockTest.id.in_(kerak), MockTest.is_published == True)  # noqa: E712
    )).scalars().all()}
    for tid in ids:
        sarlavha, mids = ORALIQ[tid]
        qatorlar = [[InlineKeyboardButton(text=f"📝 {sarlavha} · {_qisqa(mocklar[i].name)}", callback_data=f"mk:open:{i}")]
                    for i in mids if i in mocklar]
        if not qatorlar:
            continue
        for n, q in enumerate(kb.inline_keyboard):
            if q and (q[0].callback_data or "") == f"jrn:topic:{tid}":
                kb.inline_keyboard[n + 1:n + 1] = qatorlar
                break



# ───────── BOBLASHGAN TESTLAR (Rufat aka talabi, 16.12.2026) ─────────
# Darslik mavzulari ro'yxatining OXIRIDA alohida «📚 BOBLASHGAN TESTLAR»
# bo'limi. Bob mocklari nomidan topiladi: «6-sinf Qadimgi dunyo tarixi
# I BOB MOCK TEST» → blok «6-sinf. Qadimgi dunyo tarixi».
import re as _re


def _norm(s: str) -> str:
    s = (s or "").lower()
    for ch in "‘’ʻʼ`´":
        s = s.replace(ch, "'")
    s = s.replace(".", " ")
    return _re.sub(r"\s+", " ", s).strip()


async def bob_mocklar(session, topics) -> list:
    if not topics:
        return []
    sec = _norm(topics[0].section or "")
    if not sec:
        return []
    rows = (await session.execute(
        select(MockTest).where(MockTest.subject_id == topics[0].subject_id,
                               MockTest.is_published == True,  # noqa: E712
                               MockTest.name.like("%BOB%"))
        .order_by(MockTest.id))).scalars().all()
    return [m for m in rows if _norm(m.name).startswith(sec + " ")]


def bob_qisqa(m, sec: str = "") -> str:
    r = _re.search(r"([IVX]+\s+BOB.*)$", m.name)
    nom = r.group(1) if r else m.name
    nom = _re.sub(r"\s*MOCK TEST", "", nom, flags=_re.I)
    nom = _re.sub(r"\bBOB\b", "bob", nom).strip(" —-")
    return nom or m.name


async def bob_tugma(session, kb, topics, no: int) -> None:
    mocklar = await bob_mocklar(session, topics)
    if mocklar:
        kb.inline_keyboard.append([InlineKeyboardButton(
            text=f"📚 BOBLASHGAN TESTLAR · {len(mocklar)} ta",
            callback_data=f"jrn:bob:{no}")])
