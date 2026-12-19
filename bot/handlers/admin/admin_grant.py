# -*- coding: utf-8 -*-
"""Admin tarif tanlab premium beradi — chek va tasdiqlashsiz.

Sotuv oqimi: o'quvchi bepul ishlaydi, bot zaif tomonlarini ko'rsatadi va
kursni taklif qiladi. O'quvchi **admin bilan gaplashib** kelishadi (pul
bot tashqarisida o'tadi), so'ng admin shu yerda tarifni tanlaydi va
o'quvchining premiumi darrov ochiladi.

Farqi: `premium.py` dagi eski oqimda o'quvchi chek rasmini yuborardi va
admin uni tasdiqlardi. Bu yerda admin o'zi boshlaydi — chek kerak emas.

Kirish yo'llari:
    /ber @username           — tarif tugmalari chiqadi
    /ber 8309493312
    /ber @username prem_3m   — to'g'ridan-to'g'ri berish
    admin_advanced user kartasidagi «Premium berish» tugmasi
"""
from __future__ import annotations

import html
from datetime import datetime, timedelta

from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.filters import Command
from aiogram.types import (CallbackQuery, InlineKeyboardButton,
                           InlineKeyboardMarkup, Message)
from sqlalchemy import select, update

from bot.database import Payment, User
from bot.handlers.sotuv.premium import PACKAGES

router = Router()


def _admin(user: User) -> bool:
    """Premium berish huquqi — `rollar` moduli hal qiladi.

    Ilgari bu yerda `user.role == "admin"` turardi: bosh adminning
    roli boshqacha yozilgan bo'lsa, u o'z botida premium bera olmasdi.
    """
    from bot.services import rollar

    return rollar.admin_mi(user)


async def _topish(session, sorov: str) -> User | None:
    """@username, raqamli Telegram ID yoki ichki id bo'yicha topadi."""
    sorov = sorov.strip()

    if sorov.startswith("@"):
        return (await session.execute(
            select(User).where(User.tg_username.ilike(sorov[1:]))
        )).scalar_one_or_none()

    if sorov.isdigit():
        raqam = int(sorov)
        # Telegram ID odatda katta raqam; ichki id kichik
        u = (await session.execute(
            select(User).where(User.tg_user_id == raqam)
        )).scalar_one_or_none()
        if u:
            return u
        return (await session.execute(
            select(User).where(User.id == raqam)
        )).scalar_one_or_none()

    return (await session.execute(
        select(User).where(User.tg_username.ilike(sorov))
    )).scalar_one_or_none()


def tarif_tugmalari(target_id: int, fan_id: int | None = None) -> InlineKeyboardMarkup:
    """Tarif tanlash tugmalari. `target_id` — users.id (ichki).

    FAN ALLAQACHON TANLANGAN holda keladi (06.09.2026). Ilgari admin
    tarifni bosgach ikkinchi ekranda fanni ham tanlardi — kuniga
    o'nlab marta bosiladigan ortiqcha qadam. Endi fan oldindan
    qo'yiladi (`_standart_fan`), yuqorida ko'rinib turadi va bir
    tugma bilan almashtiriladi. Bosish soni: 2 dan 1 ga tushdi.
    """
    qatorlar = []
    for kod, p in PACKAGES.items():
        if p.get("sotuvda_yoq"):   # 29.09 dan sotuvda yo'q eski tariflar (199/499/899/1 599 ming)
            continue
        # Bepul tarifda «0 so'm» yozuvi chalkash: admin uni narx deb
        # o'qiydi. Shuning uchun ochiq «BEPUL» deb yoziladi.
        narx = ("BEPUL" if not p["price"]
                else f"{p['price']:,} so'm".replace(",", " "))
        qatorlar.append([InlineKeyboardButton(
            text=f"{p['name']} — {narx}",
            # Avval tasdiq ekrani (`berq:`), keyin ochiladi — bitta
            # noto'g'ri bosish bilan premium ochilib ketmasin (10.10.2026).
            callback_data=f"berq:{target_id}:{kod}:{fan_id or 0}",
        )])
    qatorlar.append([InlineKeyboardButton(
        text="🔄 Fanni almashtirish", callback_data=f"berf:{target_id}")])
    qatorlar.append([InlineKeyboardButton(text="❌ Bekor qilish", callback_data="ber:bekor")])
    return InlineKeyboardMarkup(inline_keyboard=qatorlar)


async def _standart_fan(session, target: User, admin: User) -> int | None:
    """Obuna sukut bo'yicha qaysi fanga ochilsin.

    Tartib ataylab shunday:

      1. UZAYTIRISH — mavjud obuna fani. O'quvchi to'lagan fani
         qo'ldan ketmasin.
      2. O'quvchi fanni O'ZI tanlagan bo'lsa — o'sha fan.
      3. Aks holda ADMIN turgan fan. O'quvchining `current_subject_id`
         si sukut bo'yicha 1 (matematika) — uni olish tarix sotayotgan
         adminda har safar noto'g'ri fan taklif qilardi.
    """
    hozir = datetime.utcnow()
    if target.premium_until and target.premium_until > hozir:
        mavjud = getattr(target, "premium_subject_id", None)
        if mavjud:
            return int(mavjud)
    if getattr(target, "fan_tanlandi", False):
        joriy = getattr(target, "current_subject_id", None)
        if joriy:
            return int(joriy)
    return (getattr(admin, "current_subject_id", None)
            or getattr(target, "current_subject_id", None) or None)


async def _tarif_ekrani(session, target: User, admin: User,
                        fan_id: int | None = None) -> tuple[str, InlineKeyboardMarkup]:
    """«Kimga · qaysi fanga» sarlavhasi + tarif tugmalari."""
    if fan_id is None:
        fan_id = await _standart_fan(session, target, admin)

    holat = ""
    hozir = datetime.utcnow()
    if target.premium_until and target.premium_until > hozir:
        qoldi = (target.premium_until - hozir).days
        holat = (f"\n⚠️ Hozir premiumi bor — {qoldi} kun qolgan. "
                 f"Yangi tarif ustiga qo'shiladi, fan o'zgarmaydi.")

    matn = (f"💎 <b>Premium berish</b>  ·  2/3\n\n"
            f"👤 {_kim(target)}\n"
            f"📚 Fan: <b>{await _fan_nomi(session, fan_id)}</b>{holat}\n"
            f"<i>Fan boshqa bo'lsa — «🔄 Fanni almashtirish».</i>\n\n"
            f"📦 <b>QAYSI TARIF?</b>")
    return matn, tarif_tugmalari(target.id, fan_id)


async def fan_tugmalari(session, prefix: str) -> list[list[InlineKeyboardButton]]:
    """Obuna QAYSI FANGA ochilishini tanlash tugmalari.

    NEGA ALOHIDA QADAM. Ilgari fan admin turgan fandan olinardi. Amalda
    admin kun bo'yi bir fanda ishlaydi (kontent tayyorlaydi), premiumni
    esa boshqa fan o'quvchisiga beradi — va obuna jimgina noto'g'ri
    fanga yozilardi. O'quvchi buni faqat test ishlaganda, «bepul rejim»
    xabarini ko'rib bilardi (05.09.2026 shikoyati).

    Endi fan admin turgan joydan EMAS, shu yerdagi tanlovdan olinadi.
    `0` — barcha fanlar (fan cheklovisiz obuna).
    """
    from bot.database import Subject

    fanlar = (await session.execute(
        select(Subject).where(Subject.is_active == True)  # noqa: E712
        .order_by(Subject.order))).scalars().all()
    qatorlar = [[InlineKeyboardButton(
        text=f"{f.icon or '📘'} {f.name_uz_lat}",
        callback_data=f"{prefix}:{f.id}")] for f in fanlar]
    qatorlar.append([InlineKeyboardButton(
        text="🌐 Barcha fanlar", callback_data=f"{prefix}:0")])
    qatorlar.append([InlineKeyboardButton(
        text="✖️ Bekor", callback_data="ber:bekor")])
    return qatorlar


async def fan_idsi(session, matn: str) -> int | None:
    """Buyruqdagi fan yozuvini id ga aylantiradi: `4`, `fizika`, `physics`."""
    from bot.database import Subject

    xom = (matn or "").strip().lower()
    if not xom:
        return None
    if xom.isdigit():
        fan = (await session.execute(
            select(Subject).where(Subject.id == int(xom)))).scalar_one_or_none()
        return fan.id if fan else None
    fanlar = (await session.execute(select(Subject))).scalars().all()
    for f in fanlar:
        nomlar = {(f.code or "").lower(), (f.name_uz_lat or "").lower()}
        if xom in nomlar or any(n.startswith(xom) for n in nomlar if n):
            return f.id
    return None


def _kim(u: User) -> str:
    nom = u.first_name or "Ismsiz"
    if u.tg_username:
        return f"{nom} (@{u.tg_username})"
    return f"{nom} (<code>{u.tg_user_id}</code>)"


# ─────────────────────── /ber ───────────────────────

@router.message(Command("ber"))
async def cmd_ber(message: Message, session, user: User):
    if not _admin(user):
        return

    qismlar = (message.text or "").split()
    if len(qismlar) < 2:
        await message.answer(
            "🎓 <b>Premium berish</b>\n\n"
            "<code>/ber @username</code> — tarif, keyin fan tugmalari\n"
            "<code>/ber 8309493312</code>\n"
            "<code>/ber @username prem_3m</code> — fan so'raladi\n"
            "<code>/ber @username prem_3m fizika</code> — darrov beradi\n\n"
            "Tariflar: " + ", ".join(f"<code>{k}</code>" for k in PACKAGES)
        )
        return

    target = await _topish(session, qismlar[1])
    if not target:
        await message.answer(
            f"❌ <code>{qismlar[1]}</code> topilmadi.\n\n"
            "Odam kamida bir marta botga <b>/start</b> bosgan bo'lishi kerak — "
            "shundagina bazada yozuvi paydo bo'ladi."
        )
        return

    # Tarif ham berilgan bo'lsa
    if len(qismlar) >= 3:
        kod = qismlar[2].strip()
        if kod not in PACKAGES:
            await message.answer(f"❌ Noma'lum tarif: <code>{kod}</code>")
            return

        # Fan ham yozilgan bo'lsa — darrov beriladi. Yozilmagan bo'lsa
        # fan SO'RALADI: admin turgan fanni jimgina olish noto'g'ri
        # obunaga olib kelardi.
        if len(qismlar) >= 4:
            fan_id = await fan_idsi(session, qismlar[3])
            if fan_id is None:
                await message.answer(
                    f"❌ Fan topilmadi: <code>{html.escape(qismlar[3])}</code>\n"
                    "Masalan: <code>fizika</code>, <code>matematika</code>, "
                    "<code>tarix</code> yoki fan id raqami.")
                return
            matn = await _premium_ochish(session, message.bot, target,
                                         kod, user, fan_id)
            await message.answer(matn)
            return

        # Fan yozilmagan: SO'RALMAYDI, sukut bo'yicha qo'yiladi va
        # bitta tasdiq tugmasi bilan beriladi. Fan ekranda turadi —
        # ko'r-ko'rona berilmaydi.
        fan_id = await _standart_fan(session, target, admin=user)
        await message.answer(
            f"👤 {_kim(target)}\n📦 {PACKAGES[kod]['name']}\n"
            f"📚 <b>{await _fan_nomi(session, fan_id)}</b>",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(
                    text="✅ Berish",
                    callback_data=f"ber:{target.id}:{kod}:{fan_id or 0}")],
                [InlineKeyboardButton(
                    text="🔄 Fanni almashtirish",
                    callback_data=f"berf:{target.id}")],
                [InlineKeyboardButton(text="✖️ Bekor",
                                      callback_data="ber:bekor")],
            ]))
        return

    matn, kb = await _tarif_ekrani(session, target, admin=user)
    await message.answer(matn, reply_markup=kb)


# ─────────────────────── forward orqali ───────────────────────

def _forward_egasi(message: Message) -> tuple[int | None, str | None]:
    """Forward qilingan xabar KIMDAN kelganini aniqlaydi.

    Qaytaradi: (telegram id, yashiringan odam nomi). Ikkalasi ham
    bo'sh bo'lsa — forward emas.

    Bot API 7.0 dan boshlab manba `forward_origin` da keladi; eski
    `forward_from` esa hamon to'ldiriladi. Ikkalasi ham qaraladi:
    faqat bittasiga tayanish Telegram tomonidan jimgina buziladigan
    turdagi bog'liqlik.

    Odam profilida «forward qilinganda havola qo'yilmasin» yoqilgan
    bo'lsa Telegram ID BERMAYDI — faqat ismini beradi. Bu holat
    alohida ushlanadi, aks holda admin «nega ishlamadi» deb qolardi.
    """
    manba = getattr(message, "forward_origin", None)
    if manba is not None:
        yuboruvchi = getattr(manba, "sender_user", None)
        if yuboruvchi is not None:
            return yuboruvchi.id, None
        nom = getattr(manba, "sender_user_name", None)
        if nom:
            return None, nom

    eski = getattr(message, "forward_from", None)
    if eski is not None:
        return eski.id, None
    yashirin = getattr(message, "forward_sender_name", None)
    if yashirin:
        return None, yashirin
    return None, None


@router.message(F.forward_date, F.chat.type == "private")
async def forward_bilan_ber(message: Message, session, user: User):
    """O'quvchining xabarini forward qilib premium berish.

    NEGA. Eng ko'p vaqt username yoki ID ni topib yozishga ketardi:
    o'quvchi @username qo'ymagan bo'lsa admin uni chatdan qidirib,
    profilidan ID ko'chirishi kerak edi. Forward — bitta harakat.

    XODIM BO'LMASA O'TKAZILADI. O'quvchilar ham forward qiladi
    (AI ustozga savol tashlaydi) — `SkipHandler` bo'lmasa ularning
    xabari shu yerda yutilib ketardi.
    """
    if not _admin(user):
        raise SkipHandler

    tg_id, yashirin_nom = _forward_egasi(message)

    if tg_id is None:
        if yashirin_nom:
            await message.answer(
                f"🔒 <b>{html.escape(yashirin_nom)}</b> profilida forward "
                f"havolasi yopiq — Telegram uning ID sini bermaydi.\n\n"
                f"Shu odamdan ID so'rang yoki <code>/ber @username</code> "
                f"yozing.")
            return
        raise SkipHandler

    target = (await session.execute(
        select(User).where(User.tg_user_id == tg_id))).scalar_one_or_none()
    if not target:
        await message.answer(
            f"❌ <code>{tg_id}</code> bazada yo'q.\n\n"
            "Odam kamida bir marta botga <b>/start</b> bosgan bo'lishi "
            "kerak — shundagina yozuvi paydo bo'ladi.")
        return

    matn, kb = await _tarif_ekrani(session, target, admin=user)
    await message.answer(matn, reply_markup=kb)


# ─────────────────────── tugma orqali ───────────────────────

@router.callback_query(F.data == "ber:bekor")
async def ber_bekor(callback: CallbackQuery):
    await callback.message.edit_text("✖️ Bekor qilindi.")
    await callback.answer()


@router.callback_query(F.data.startswith("berf:"))
async def ber_fanni_almashtir(callback: CallbackQuery, session, user: User):
    """«🔄 Fanni almashtirish» — sukutdagi fan noto'g'ri bo'lsa.

    `berf:<uid>` — fanlar ro'yxati; `berf:<uid>:<fan_id>` — tanlandi,
    tarif ekraniga qaytadi. Fan tarifdan OLDIN tanlanadi: tarif
    bosilishi bilan obuna ochiladi, keyin tuzatib bo'lmaydi —
    o'quvchiga xabar allaqachon ketgan bo'ladi.
    """
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    qismlar = callback.data.split(":")
    target = (await session.execute(
        select(User).where(User.id == int(qismlar[1]))
    )).scalar_one_or_none()
    if not target:
        await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
        return

    if len(qismlar) == 2:
        await callback.message.edit_text(
            f"👤 {_kim(target)}\n\n📚 <b>Qaysi fanga ochilsin?</b>",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=await fan_tugmalari(
                    session, f"berf:{target.id}")))
        await callback.answer()
        return

    fan_id = int(qismlar[2]) or None
    matn, kb = await _tarif_ekrani(session, target, admin=user, fan_id=fan_id)
    await callback.message.edit_text(matn, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data.startswith("berq:"))
async def ber_tasdiq_ekrani(callback: CallbackQuery, session, user: User):
    """3/3 — tasdiqlash: kimga, qaysi fan, tarif, narx, qachongacha."""
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True)
        return
    _, tid, kod, fan = callback.data.split(":")
    target = (await session.execute(
        select(User).where(User.id == int(tid)))).scalar_one_or_none()
    if not target or kod not in PACKAGES:
        await callback.answer("Topilmadi", show_alert=True)
        return
    paket = PACKAGES[kod]
    hozir = datetime.utcnow()
    uzaytirish = bool(target.premium_until and target.premium_until > hozir)
    boshlanish = target.premium_until if uzaytirish else hozir
    tugash = boshlanish + timedelta(days=paket["days"])
    fan_id = (getattr(target, "premium_subject_id", None) if uzaytirish
              else (int(fan) or None))
    narx = ("BEPUL" if not paket["price"]
            else f"{paket['price']:,} so'm".replace(",", " "))
    izoh = "\n<i>Mavjud premium ustiga qo'shiladi.</i>" if uzaytirish else ""
    await callback.message.edit_text(
        f"💎 <b>Premium berish</b>  ·  3/3\n\n"
        f"👤 {_kim(target)}\n"
        f"📚 Fan: <b>{await _fan_nomi(session, fan_id)}</b>\n"
        f"📦 Tarif: <b>{paket['name']}</b>\n"
        f"💰 Narx: <b>{narx}</b>\n"
        f"📅 <b>{tugash.strftime('%d.%m.%Y')}</b> gacha ({paket['days']} kun){izoh}\n\n"
        f"To'g'rimi? Tasdiqlansa o'quvchiga darrov xabar boradi.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Tasdiqlash — premium ochish",
                                  callback_data=f"ber:{tid}:{kod}:{fan}")],
            [InlineKeyboardButton(text="◀️ Orqaga",
                                  callback_data=f"berf:{tid}:{fan}")],
            [InlineKeyboardButton(text="❌ Bekor qilish",
                                  callback_data="ber:bekor")]]))
    await callback.answer()


@router.callback_query(F.data.startswith("ber:"))
async def ber_tanlandi(callback: CallbackQuery, session, user: User):
    if not _admin(user):
        await callback.answer("Faqat admin", show_alert=True)
        return

    qismlar = callback.data.split(":")
    if len(qismlar) not in (3, 4):
        await callback.answer("Noto'g'ri buyruq", show_alert=True)
        return

    target_id, kod = int(qismlar[1]), qismlar[2]
    target = (await session.execute(
        select(User).where(User.id == target_id)
    )).scalar_one_or_none()
    if not target:
        await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
        return
    if kod not in PACKAGES:
        await callback.answer("Tarif topilmadi", show_alert=True)
        return

    # Tarif tanlandi — endi FAN so'raladi (`ber:<uid>:<kod>:<fan_id>`).
    if len(qismlar) == 3:
        await callback.message.edit_text(
            f"👤 {_kim(target)}\n📦 {PACKAGES[kod]['name']}\n\n"
            f"📚 <b>Qaysi fanga ochilsin?</b>",
            reply_markup=InlineKeyboardMarkup(
                inline_keyboard=await fan_tugmalari(
                    session, f"ber:{target.id}:{kod}")))
        await callback.answer()
        return

    fan_id = int(qismlar[3]) or None
    matn = await _premium_ochish(session, callback.bot, target, kod, user, fan_id)
    await callback.message.edit_text(matn)
    await callback.answer("✅ Berildi", show_alert=False)


async def _fan_nomi(session, fan_id) -> str:
    """Fan nomi (bo'lmasa — «barcha fanlar»).

    Admin obunani KO'R-KO'RONA bermasin: qaysi fan
    ochilayotgani tasdiq ekranida ham, o'quvchiga ketadigan
    xabarda ham turadi.
    """
    if not fan_id:
        return "barcha fanlar"
    from bot.database import Subject

    nom = (await session.execute(
        select(Subject.name_uz_lat)
        .where(Subject.id == int(fan_id)))).scalar()
    return nom or f"fan #{fan_id}"


# ─────────────────────── asosiy amal ───────────────────────

async def _premium_ochish(session, bot, target: User, kod: str, admin: User,
                          fan_id: int | None = None) -> str:
    """Premiumni ochadi, to'lov yozuvini qoldiradi va o'quvchiga xabar beradi.

    Muddat mavjud premium ustiga qo'shiladi: odam muddati tugamasdan
    uzaytirsa, qolgan kunlari yonib ketmasligi kerak.
    """
    paket = PACKAGES[kod]
    hozir = datetime.utcnow()
    boshlanish = (target.premium_until
                  if target.premium_until and target.premium_until > hozir
                  else hozir)
    tugash = boshlanish + timedelta(days=paket["days"])

    # Obuna QAYSI FANGA ochilishi — chaqiruvchi ANIQ uzatadi (tugma yoki
    # buyruq argumenti). Ilgari bu yerda admin turgan fan olinardi va
    # obuna jimgina noto'g'ri fanga yozilardi. Uzaytirishda fan
    # O'ZGARMAYDI: o'quvchi to'lagan fani qo'ldan ketmasin.
    uzaytirish = bool(target.premium_until and target.premium_until > hozir)
    if uzaytirish:
        fan_id = getattr(target, "premium_subject_id", None)

    # O'QUVCHI TO'LAGAN FANIGA O'TKAZILADI (06.09.2026 tuzatishi).
    #
    # `current_subject_id` sukut bo'yicha 1 (matematika). Obuna esa
    # 05.09.2026 dan fanga bog'langan: `is_premium()` obuna fani bilan
    # JORIY fanni solishtiradi. Ya'ni tarixga yozilgan, lekin fanni
    # hech qachon tanlamagan o'quvchi butun botni QULFDA ko'rardi —
    # to'lagani holda. Serverda shunday 2 ta o'quvchi topildi
    # (`fan_tanlandi = 0`), bittasi shundan keyin qaytib kelmagan.
    #
    # Yangi obunada o'quvchi to'lagan faniga o'tkaziladi. Uzaytirishda
    # esa faqat fanni hech qachon O'ZI tanlamagan bo'lsa: ataylab
    # boshqa fanga o'tgan odamni joyidan surish noto'g'ri bo'lardi.
    kochirilsin = bool(fan_id) and (
        not uzaytirish or not getattr(target, "fan_tanlandi", False))

    qiymatlar = dict(role=paket["role"], premium_until=tugash,
                     premium_subject_id=fan_id)
    if kochirilsin:
        qiymatlar["current_subject_id"] = fan_id
        qiymatlar["fan_tanlandi"] = True

    # Ikki admin bir vaqtda bermasin: faqat premium_until o'zgarmagan bo'lsa yozamiz
    natija = await session.execute(
        update(User)
        .where(User.id == target.id,
               (User.premium_until == target.premium_until)
               if target.premium_until is not None else User.premium_until.is_(None))
        .values(**qiymatlar)
    )
    if natija.rowcount == 0:
        await session.rollback()
        return "⚠️ Bu foydalanuvchi holati hozirgina o'zgardi — qaytadan urinib ko'ring."

    # Hisobot uchun to'lov yozuvi: pul bot tashqarisida o'tgan
    session.add(Payment(
        user_id=target.id,
        package_code=kod,
        amount_uzs=paket["price"],
        status="verified",
        payment_method="admin",
        verified_by=admin.id,
        verified_at=hozir,
        activated_at=hozir,
        expires_at=tugash,
    ))
    await session.commit()
    await session.refresh(target)

    fan_nomi = await _fan_nomi(session, fan_id)
    await _oquvchiga_xabar(bot, target, paket, tugash, fan_nomi)
    from bot.services.sotuv import kurs_guruh as KG
    kg = (await KG.kurs_berildi(bot, session, user_id=target.id, subject_id=fan_id,
                                tugaydi=tugash, tarif_nomi=paket["name"])
          if paket.get("kurs", True) else None)

    izoh = " <i>(uzaytirildi — fan o'zgarmadi)</i>" if uzaytirish else ""

    return (
        f"✅ <b>Premium ochildi</b>\n\n"
        f"👤 {_kim(target)}\n"
        f"📚 {fan_nomi}{izoh}\n"
        f"📦 {paket['name']}\n"
        f"📅 {tugash.strftime('%d.%m.%Y')} gacha\n"
        f"💰 {paket['price']:,} so'm".replace(",", " ")
    ) + (f"\n\n{kg}" if kg else "")


async def _oquvchiga_xabar(bot, target: User, paket: dict,
                           tugash: datetime,
                           fan_nomi: str = "barcha fanlar") -> None:
    """O'quvchiga premium ochilgani va nimadan boshlashi haqida."""
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Darsni boshlash", callback_data="jrn:topics")],
        [InlineKeyboardButton(text="🎯 Mock test", callback_data="ai:mock")],
        [InlineKeyboardButton(text="🔄 Fan tanlash", callback_data="open_subject_menu")],
    ])
    matn = (
        f"🎉 <b>Premium ochildi!</b>\n\n"
        f"📦 {paket['name']}\n"
        f"📚 <b>{fan_nomi}</b>\n"
        f"📅 <b>{tugash.strftime('%d.%m.%Y')}</b> gacha\n\n"
        f"Endi sizga ochiq:\n"
        f"• Shu fanning barcha mavzulari va cheksiz testlari\n"
        f"• Shu fandagi mock testlar\n"
        f"• Xatolaringiz tahlili va tutor\n\n"
        f"Qaysi biridan boshlaymiz?"
    )
    try:
        await bot.send_message(target.tg_user_id, matn, reply_markup=kb)
    except Exception:
        # Odam botni bloklagan bo'lishi mumkin — premium baribir ochiq qoladi
        pass
