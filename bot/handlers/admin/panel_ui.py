# -*- coding: utf-8 -*-
"""Admin panelining umumiy ekran qismlari — bitta manba.

Nima uchun alohida modul. Admin yuzasi to'rt panelga bo'linib ketgan
edi (`ap:`, `adv:`, `as:`, `an:`) va har biri o'z tugmasini, o'z
«orqaga» sini, o'z rad javobini yozgan. Natijada bir ekranda «🏠»
bor, boshqasida yo'q; bir joyda huquq yetmasa sabab aytiladi,
boshqasida bot jim qoladi.

Endi shu yerda: tugma, klaviatura, navigatsiya, ekran chizish, rad
javobi va sahifalash. `analitika.py` (ko'rish yarmi) ham,
`boshqaruv.py` (amal yarmi) ham shundan oladi.

Qoida: HAR ekranda `nav()` bo'ladi — ⬅️ Orqaga va 🏠 Admin bosh
sahifa. Boshi berk ekran bo'lmasin.
"""
from __future__ import annotations

from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

# Panelning yagona uyi — `analitika.cb_bosh` ushlaydi.
UY = "an:h"


def b(matn: str, manzil: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=matn, callback_data=manzil)


def nav(orqaga: str) -> list:
    """Har ekranning pastki qatori."""
    return [b("⬅️ Orqaga", orqaga), b("🏠 Admin bosh sahifa", UY)]


def kb(qatorlar: list) -> InlineKeyboardMarkup:
    """Bo'sh qatorlar tushib qoladi — `sahifalar()` bitta sahifada [] qaytaradi."""
    return InlineKeyboardMarkup(inline_keyboard=[q for q in qatorlar if q])


def sahifalar(prefiks: str, sahifa: int, jami_sahifa: int,
              yangila: bool = False) -> list:
    """«◀️ 2/7 ▶️» qatori. Bitta sahifa bo'lsa — qator umuman chiqmaydi."""
    if jami_sahifa <= 1 and not yangila:
        return []
    qator = []
    if sahifa > 0:
        qator.append(b("◀️", f"{prefiks}{sahifa - 1}"))
    qator.append(b(f"{sahifa + 1}/{max(jami_sahifa, 1)}", "an:noop"))
    if yangila:
        qator.append(b("🔄", f"{prefiks}{sahifa}"))
    if sahifa + 1 < jami_sahifa:
        qator.append(b("▶️", f"{prefiks}{sahifa + 1}"))
    return qator


def sahifa_soni(jami: int, hajm: int) -> int:
    return max(1, (jami + hajm - 1) // hajm)


async def ekran(nishon, matn: str, klaviatura: InlineKeyboardMarkup) -> None:
    """Xabarni tahrirlab ko'rsatadi; tahrirlash imkonsiz bo'lsa — yangisini.

    Inline tugma bosilganda ekran ALMASHADI, yangi xabar qo'shilmaydi —
    admin chatida o'nlab eski ekran qolib ketmasin.
    """
    if isinstance(nishon, CallbackQuery):
        try:
            await nishon.message.edit_text(matn, reply_markup=klaviatura,
                                           disable_web_page_preview=True)
        except Exception:
            await nishon.message.answer(matn, reply_markup=klaviatura,
                                        disable_web_page_preview=True)
        try:
            await nishon.answer()
        except Exception:
            pass
    else:
        await nishon.answer(matn, reply_markup=klaviatura,
                            disable_web_page_preview=True)


async def rad(nishon, session, user, orqaga: str, bolim: str, target=None) -> None:
    """«Ruxsat yo'q» — sababi bilan.

    Ilgari huquq yetmasa handler shunchaki `return` qilardi va admin
    ekranda HECH NARSA ko'rmasdi: tugma o'likdek tuyulardi. Endi har
    rad audit jurnaliga ham tushadi.
    """
    from bot.services.analitika import kirish as K

    await K.audit(session, user, "ACCESS_DENIED", target, meta={"bolim": bolim})
    await ekran(nishon,
                "⛔ <b>Ruxsat yo'q</b>\n\n"
                "Bu bo'lim sizning rolingiz yoki faningiz doirasidan tashqarida.\n"
                "<i>Kerak bo'lsa bosh admindan rol so'rang.</i>",
                kb([nav(orqaga)]))


async def keyingi_bosqich(nishon, orqaga: str, nom: str, izoh: str = "") -> None:
    """Hali ko'chirilmagan bo'lim — bo'sh ekran o'rniga rost javob.

    Birlashtirish bosqichma-bosqich ketadi. Yarim yo'lda tugma bor-u
    ortida hech narsa yo'q holat bo'lmasin: admin nima kutayotganini
    va hozir qayerdan topishini bilsin.
    """
    matn = f"🚧 <b>{nom}</b>\n\n<i>Bu bo'lim ko'chirilmoqda.</i>"
    if izoh:
        matn += f"\n\nHozircha: {izoh}"
    await ekran(nishon, matn, kb([nav(orqaga)]))
