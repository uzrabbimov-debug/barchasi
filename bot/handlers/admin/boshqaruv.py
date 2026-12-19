# -*- coding: utf-8 -*-
"""🛠 Boshqaruv — admin panelining «amal» yarmi (`bq:` prefiksi).

Admin ikki xil ish qiladi: KO'RADI yoki O'ZGARTIRADI. Hozirgacha bu
ikkisi har panelda aralash yotardi — «premium berish» qayerda,
«video joylash» qayerda ekanini eslab qolish kerak edi.

Endi:
    🧠 UZZEHN ADMIN (an:)  — ko'rish: tahlil, hisobot, qidiruv
    🛠 Boshqaruv    (bq:)  — amal:   odam, kontent, sotuv, jamoa, tizim

Bu modul — birlashtirishning 1-bosqichi: ramka va huquq chegaralari
qo'yildi, bo'limlar ichi keyingi bosqichlarda ko'chiriladi. Shu
sababli hozir ko'p tugma «ko'chirilmoqda» ekranini ochadi va hozir
qayerdan topish mumkinligini aytadi — boshi berk ekran bo'lmasin.

Reja: `tasks/task-2026-09-16-admin-panel-birlashtirish/`
"""
from __future__ import annotations

import logging

from aiogram import F, Router
from aiogram.types import CallbackQuery

from bot.database import User
from bot.handlers.admin import panel_ui as ui
from bot.services import rollar
from bot.services.analitika import kirish as K

log = logging.getLogger(__name__)
router = Router()

UY = "bq:h"


# ── bo'limlar ta'rifi ─────────────────────────────────────────────
#
# Bitta jadval: nom, manzil, kimga ochiq, bir qatorlik izoh. Tugma
# ham, sarlavha ham, huquq tekshiruvi ham shundan oladi — uchta
# joyda uchta xil matn bo'lib ketmasin.

BOLIMLAR = {
    "odam": {
        "nom": "👥 Odamlar",
        "izoh": "O'quvchiga premium, sertifikat, kurs berish va shaxsiy xabar.",
        "kim": lambda u: rollar.admin_mi(u),
    },
    "kontent": {
        "nom": "📚 Kontent",
        "izoh": "Video joylash, savol yuklash, mavzular va testlar holati.",
        "kim": lambda u: rollar.admin_mi(u) or rollar.video_yuklay_oladi(u),
    },
    "sotuv": {
        "nom": "💰 Sotuv",
        "izoh": "Sotuvlar kesimi, promokod, to'lovlar va Excel hisobot.",
        "kim": lambda u: rollar.admin_mi(u),
    },
    "jamoa": {
        "nom": "👔 Jamoa",
        "izoh": "Xodimlar ro'yxati, rol berish, video kanalini bog'lash.",
        "kim": lambda u: rollar.bosh_admin_mi(u),
    },
    "tizim": {
        "nom": "🩺 Tizim",
        "izoh": "Diagnostika, baza nusxasi, Excel jadvallar, sozlamalar.",
        "kim": lambda u: rollar.bosh_admin_mi(u),
    },
}

# Bo'lim ichidagi amallar: (nom, kod, hozir qayerda). Uchinchi qiymat
# ko'chirilmaguncha adminni to'g'ri joyga yuboradi.
AMALLAR = {
    "odam": [
        ("💎 Premium berish", "bq:a:premium", "👑 Admin → 💎 Premium berish"),
        ("🏅 Sertifikat berish", "bq:a:sertifikat", "<code>/grant</code>"),
        ("🎓 Kursga qo'shish", "bq:a:kurs", "<code>/kurs</code>"),
        ("🔎 O'quvchi ma'lumoti", "bq:a:user", "<code>/user_info</code>"),
        ("👨‍👩‍👧 Ota-onalar", "bq:a:otaona", "<code>/admin_pro</code> → Ota-onalar"),
        ("📢 Xabar yuborish", "bq:a:broadcast", "<code>/admin_pro</code> → Broadcast"),
    ],
    "kontent": [
        ("🎬 Video joylash", "bq:a:video", "👑 Admin → 🎬 Video joylash"),
        ("📥 Savol yuklash (bulk)", "bq:a:bulk", "<code>/bulk</code>"),
        ("🧪 Testlar", "bq:a:testlar", "<code>/admin_pro</code> → Kontent menejer"),
        ("📂 Mavzular holati", "bq:a:mavzular", "<code>/mavzular_holati</code>"),
        ("📊 Xatolar matritsasi", "bq:a:matritsa", "👑 Admin → 📊 Xatolar matritsasi"),
    ],
    "sotuv": [
        ("📈 Sotuvlar kesimi", "bq:a:sotuvlar", "👑 Admin → 💰 Sotuvlar"),
        ("🎟 Promokodlar", "bq:a:promokod", "<code>/create_promocode</code>"),
        ("💳 Kutilayotgan to'lovlar", "bq:a:tolov", "📈 Boshqaruv markazi → 💰 Sotuv"),
        ("📥 Sotuv Excel", "bq:a:sotuv_excel", "👑 Admin → 💰 Sotuvlar → 📥 Excel"),
    ],
    "jamoa": [
        ("👥 Xodimlar ro'yxati", "bq:a:jamoa", "<code>/jamoa</code>"),
        ("🔑 Rol berish", "bq:a:rol", "👑 Admin → 🔑 Rol berish"),
        ("📡 Video kanali", "bq:a:kanal", "<code>/kanal</code>"),
    ],
    "tizim": [
        ("🩺 Diagnostika", "bq:a:diag", "📈 Boshqaruv markazi → 🩺 Tizim"),
        ("💾 Baza nusxasi", "bq:a:baza", "📈 Boshqaruv markazi → 🩺 Tizim"),
        ("📊 Excel jadvallar", "bq:a:excel", "📈 Boshqaruv markazi → 🩺 Tizim"),
        ("⚙️ Sozlamalar", "bq:a:sozlama", "<code>/admin_pro</code> → Sozlamalar"),
    ],
}


def _koradigan_bolimlar(user: User) -> list:
    return [(kod, b) for kod, b in BOLIMLAR.items() if b["kim"](user)]


# ── ekranlar ──────────────────────────────────────────────────────

async def bosh(nishon, session, user: User) -> None:
    """🛠 Boshqaruv bosh ekrani — faqat rolga tegishli bo'limlar."""
    koriniladi = _koradigan_bolimlar(user)
    if not koriniladi:
        await ui.rad(nishon, session, user, ui.UY, "BOSHQARUV")
        return

    matn = ("🛠 <b>BOSHQARUV</b>\n"
            "<i>Bu yerda o'zgartiriladi. Ko'rish va hisobot — "
            "🏠 bosh sahifadagi tahlil bo'limlarida.</i>\n\n")
    matn += "\n".join(f"{b['nom']} — {b['izoh']}" for _, b in koriniladi)

    qatorlar = [[ui.b(b["nom"], f"bq:b:{kod}")] for kod, b in koriniladi]
    qatorlar.append(ui.nav(ui.UY))
    await ui.ekran(nishon, matn, ui.kb(qatorlar))


@router.callback_query(F.data == UY)
async def cb_bosh(callback: CallbackQuery, session, user: User):
    await bosh(callback, session, user)


@router.callback_query(F.data.startswith("bq:b:"))
async def cb_bolim(callback: CallbackQuery, session, user: User):
    """Bo'lim ichi — amallar ro'yxati."""
    kod = callback.data.split(":")[2]
    bolim = BOLIMLAR.get(kod)
    if bolim is None:
        await ui.ekran(callback, "Bunday bo'lim yo'q.", ui.kb([ui.nav(UY)]))
        return
    if not bolim["kim"](user):
        await ui.rad(callback, session, user, UY, f"BOSHQARUV:{kod.upper()}")
        return

    matn = (f"{bolim['nom']}\n<i>{bolim['izoh']}</i>\n\nAmalni tanlang 👇")
    qatorlar = [[ui.b(nom, manzil)] for nom, manzil, _ in AMALLAR.get(kod, [])]
    qatorlar.append(ui.nav(UY))
    await ui.ekran(callback, matn, ui.kb(qatorlar))


@router.callback_query(F.data.startswith("bq:a:"))
async def cb_amal(callback: CallbackQuery, session, user: User):
    """Amal — 1-bosqichda hammasi «ko'chirilmoqda» ekraniga tushadi."""
    kod = callback.data.split(":")[2]
    for bolim_kod, ro_yxat in AMALLAR.items():
        for nom, manzil, qayerda in ro_yxat:
            if manzil != callback.data:
                continue
            if not BOLIMLAR[bolim_kod]["kim"](user):
                await ui.rad(callback, session, user, UY,
                             f"BOSHQARUV:{bolim_kod.upper()}")
                return
            await K.audit(session, user, "BOSHQARUV_OCHILDI", None,
                          meta={"amal": kod})
            await ui.keyingi_bosqich(callback, f"bq:b:{bolim_kod}", nom, qayerda)
            return
    await ui.ekran(callback, "Bunday amal yo'q.", ui.kb([ui.nav(UY)]))
