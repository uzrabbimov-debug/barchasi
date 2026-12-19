# -*- coding: utf-8 -*-
"""Bosh admin paneli — rollarni ID bo'yicha berish va jamoani kuzatish.

    /jamoa                       kim qanday rolda va nima qilgani
    /rol 1702918533 video 4      fizikaga video admin qilib qo'yish
    /rol 1702918533 mutaxassis   tahlil ko'ruvchi
    /rol 1702918533 free         rolni olib tashlash

Faqat BOSH ADMIN rol bera oladi. Bosh adminning o'zi `.env` dagi
`ADMIN_IDS` orqali belgilanadi — ya'ni botning ichidan hech kim o'zini
bosh admin qilib qo'ya olmaydi.

Video admin fanga biriktiriladi: fizika videochisi tarix mavzulariga
tega olmaydi. Fan raqami `/jamoa` da ko'rsatiladi.
"""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from sqlalchemy import Integer, cast, func, select

from bot.database import Lesson, Subject, TestAttempt, User
from bot.services import rollar

log = logging.getLogger(__name__)
router = Router()


async def _fanlar(session) -> dict[int, str]:
    qatorlar = (await session.execute(
        select(Subject.id, Subject.name_uz_lat).order_by(Subject.id))).all()
    return {i: nom for i, nom in qatorlar}


@router.message(Command("jamoa"))
async def cmd_jamoa(message: Message, session, user: User):
    """Kim qanday rolda va nima qilgani — bosh admin uchun."""
    if not rollar.bosh_admin_mi(user):
        # Xodim uchun jim qolmaymiz: u buyruqni biladi (hujjatda bor)
        # va javobsizlikni «bot buzilibdi» deb tushunardi. Begonaga
        # esa baribir hech narsa aytmaymiz — buyruq borligi ham
        # ma'lum bo'lmasin.
        if rollar.jamoa_mi(user):
            await message.answer("🔒 Jamoa ro'yxatini bosh admin ko'radi.")
        return

    fanlar = await _fanlar(session)
    hafta = datetime.utcnow() - timedelta(days=7)

    xodimlar = (await session.execute(
        select(User).where(User.role.notin_(("free", "premium")))
        .order_by(User.role, User.id))).scalars().all()

    if not xodimlar:
        await message.answer(
            "👥 <b>Jamoa</b>\n\nHozircha rol berilgan odam yo'q.\n"
            "Qo'shish: <code>/rol &lt;tg_id&gt; &lt;rol&gt;</code>")
        return

    satrlar = ["👥 <b>Jamoa</b>", ""]
    for xodim in xodimlar:
        nomi = rollar.NOMLAR.get(rollar.rol(xodim), rollar.rol(xodim))
        qator = [f"<b>{xodim.first_name or 'Ismsiz'}</b> — {nomi}"]

        if rollar.rol(xodim) == rollar.VIDEO:
            fan = fanlar.get(xodim.role_subject_id or 0)
            qator.append(f"   fan: {fan or '⚠️ biriktirilmagan'}")
            videolar = (await session.execute(
                select(func.count(Lesson.id)).where(
                    Lesson.created_at >= hafta))).scalar() or 0
            qator.append(f"   shu hafta video: {videolar}")

        oxirgi = xodim.last_active_at
        qator.append(f"   oxirgi faollik: "
                     f"{oxirgi.strftime('%d.%m %H:%M') if oxirgi else '—'}")
        qator.append(f"   <code>{xodim.tg_user_id}</code>")
        satrlar.append("\n".join(qator))
        satrlar.append("")

    satrlar.append("<i>Rol berish: /rol &lt;tg_id&gt; &lt;rol&gt; [fan_id]</i>")
    await message.answer("\n".join(satrlar))


@router.message(Command("rol"))
async def cmd_rol(message: Message, command: CommandObject, session, user: User):
    """Rol berish — faqat bosh admin.

    Ilgari bu buyruq `matritsa_admin` da edi va har qanday adminga
    ochiq edi. Talab bo'yicha rolni faqat bitta odam — bosh admin —
    beradi, aks holda huquqlar nazoratdan chiqadi.
    """
    if not rollar.bosh_admin_mi(user):
        if rollar.admin_mi(user):
            await message.answer("🔒 Rolni faqat bosh admin beradi.")
        return

    bolaklar = (command.args or "").split()
    fanlar = await _fanlar(session)

    if len(bolaklar) < 2 or not bolaklar[0].isdigit() \
            or bolaklar[1] not in rollar.BERILADIGAN:
        rol_izoh = "\n".join(
            f"  <code>{k}</code> — {rollar.IZOHLAR[k]}"
            for k in rollar.BERILADIGAN)
        fan_izoh = "\n".join(f"  <code>{i}</code> — {n}"
                             for i, n in fanlar.items())
        await message.answer(
            "<b>Rol berish</b>\n"
            "<code>/rol &lt;tg_id&gt; &lt;rol&gt; [fan_id]</code>\n\n"
            f"Rollar:\n{rol_izoh}\n\n"
            f"Fanlar (video admin va mutaxassis uchun):\n{fan_izoh}\n\n"
            "Masalan: <code>/rol 1702918533 video 4</code>")
        return

    tg_id, yangi_rol = int(bolaklar[0]), bolaklar[1]
    fan_id = None
    if len(bolaklar) > 2 and bolaklar[2].isdigit():
        fan_id = int(bolaklar[2])
        if fan_id not in fanlar:
            await message.answer(f"❌ <code>{fan_id}</code> — bunday fan yo'q.")
            return

    if yangi_rol in (rollar.VIDEO, rollar.MUTAXASSIS) and fan_id is None:
        await message.answer(
            "⚠️ Video admin va mutaxassis fanga biriktirilishi kerak.\n"
            "Masalan: <code>/rol " + str(tg_id) + " " + yangi_rol + " 4</code>")
        return

    nishon = (await session.execute(
        select(User).where(User.tg_user_id == tg_id))).scalar_one_or_none()
    if nishon is None:
        await message.answer(
            f"❌ <code>{tg_id}</code> topilmadi. "
            "U avval botga <code>/start</code> yozishi kerak.")
        return

    eski = rollar.tavsif(nishon)
    nishon.role = yangi_rol
    nishon.role_subject_id = (fan_id if yangi_rol in (rollar.VIDEO, rollar.MUTAXASSIS)
                              else None)
    await session.commit()

    # Kontent himoyasi jamoa a'zosiga qo'llanmaydi. Ro'yxat xotirada
    # turadi, ya'ni rol o'zgarishi uni O'ZI yangilamaydi — qayta ishga
    # tushirishni kutmaslik uchun shu yerda aytamiz.
    from bot import protect

    if yangi_rol == rollar.FOYDALANUVCHI:
        protect.jamoadan_ol(tg_id)
    else:
        protect.jamoaga_qosh(tg_id)

    log.info("Rol: %s %s -> %s (fan %s), bergan %s",
             tg_id, eski, yangi_rol, fan_id, message.from_user.id)

    qosimcha = f" · {fanlar[fan_id]}" if fan_id else ""
    await message.answer(
        f"✅ <b>{nishon.first_name or tg_id}</b> — "
        f"{rollar.NOMLAR[yangi_rol]}{qosimcha}\n"
        f"<i>oldingi: {eski}</i>")

    try:
        await message.bot.send_message(
            tg_id,
            f"👋 Sizga <b>{rollar.NOMLAR[yangi_rol]}</b> huquqi berildi"
            f"{qosimcha}.\n/start bosing.")
    except Exception:
        pass          # bloklagan bo'lsa — jim o'tamiz
