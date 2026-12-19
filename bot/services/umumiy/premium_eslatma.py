# -*- coding: utf-8 -*-
"""Premium o'quvchi bugun ishlamasa — 3 ta eslatma, keyin jamoaga xabar.

TARTIB (Toshkent vaqti, har kuni):
    13:00  1-eslatma      («obeddan» keyin)
    14:00  2-eslatma      (oldingisidan kamida 1 soat)
    15:00  3-eslatma
    16:00  hali ham 0 ta javob → o'quvchi fani bo'yicha barcha jamoa
           a'zolariga: ism, @username, telefon, fan, obuna muddati.
O'quvchi bitta bo'lsa ham test ishlasa — shu kun uchun zanjir to'xtaydi.
`KECH_SOAT` dan keyin hech narsa yuborilmaydi (bot kechqurun qayta
ishga tushsa ham o'quvchini tunda bezovta qilmaydi).

«PREMIUM» — `test_engine.is_premium` bilan bir xil manba: faol fan
obunasi (`user_subject_subscriptions`) YOKI `users.premium_until`.
Jamoa a'zolari (admin, mutaxassis, video…) o'quvchi hisoblanmaydi.

HOLAT migratsiyasiz saqlanadi: `app_settings` da kunlik bitta kalit,
JSON {user_id: {"n": yuborilgan eslatma, "t": oxirgisi (UTC), "admin": bool}}.
Bot qayta ishga tushsa ham eslatma ikki marta ketmaydi.
"""
from __future__ import annotations

import asyncio
import json
import logging
from collections import defaultdict
from datetime import datetime, timedelta
from html import escape as h
from typing import Optional

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import func, select

from bot.database import Subject, TestAttempt, User, get_setting, set_setting
from bot.services.oquv import kunlik_norma as KN

log = logging.getLogger(__name__)

from bot.services.umumiy import vaqt as _vaqt

TZ = _vaqt.SILJISH
BOSHLASH_SOAT = 13
KECH_SOAT = 22
ORALIQ = timedelta(hours=1)
BAG = timedelta(minutes=1)          # fon tsikli bir necha soniya kechiksa ham soat o'tkazib yuborilmasin
ESLATMA_SONI = 3
SEND_DELAY = 0.05
XABAR_CHEGARA = 3500                # bitta admin xabari (Telegram 4096)

MATNLAR = (
    "👋 <b>{ism}</b>, bugun hali test ishlamadingiz.\n\n"
    "Kunlik norma — <b>{norma} ta test</b>. Hozir boshlaymizmi? 🚀",
    "⏰ <b>Eslatma:</b> bugungi {norma} ta testdan hali birortasi bajarilmadi.\n\n"
    "Premium natija beradi, faqat har kuni mashq qilinsa. 15 daqiqa ajrating 💪",
    "❗ <b>Oxirgi eslatma:</b> bugun hali boshlamadingiz.\n\n"
    "Bir soat ichida boshlanmasa, kuratoringizga xabar beriladi va u siz bilan bog'lanadi.",
)


def _kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🚀 Testni boshlash",
                                                                       callback_data="jrn:topics")]])


def kalit(sana) -> str:
    return f"premium_eslatma:{sana.isoformat()}"


def kun_boshi_utc(hozir_utc: datetime) -> datetime:
    """Toshkent yarim kechasi (UTC) — kanonik moduldan.

    Hisob `services/umumiy/vaqt.py` da. Bu yerda faqat eski nom
    saqlanadi: chaqiruv joylari unga tayanadi.
    """
    return _vaqt.kun_boshi_utc(hozir_utc)


async def premium_oquvchilar(session, hozir_utc: datetime) -> dict[int, dict]:
    """{user_id: {"user": User, "fanlar": {fan_id: tugash}}} — jamoa a'zolarisiz."""
    from bot.models_sotuv import StaffRole, UserSubjectSubscription
    from bot.services import rollar

    fanlar: dict[int, dict] = defaultdict(dict)
    for uid, fid, tugash in (await session.execute(
            select(UserSubjectSubscription.user_id, UserSubjectSubscription.subject_id,
                   UserSubjectSubscription.ends_at)
            .where(UserSubjectSubscription.user_id.is_not(None),
                   UserSubjectSubscription.status == "active",
                   UserSubjectSubscription.ends_at > hozir_utc))).all():
        eski = fanlar[uid].get(fid)
        fanlar[uid][fid] = max(filter(None, (eski, tugash)))

    eski_premium = (await session.execute(select(User).where(User.premium_until > hozir_utc))).scalars().all()
    for u in eski_premium:
        fid = u.premium_subject_id or u.current_subject_id
        if fid and fid not in fanlar[u.id]:
            fanlar[u.id][fid] = u.premium_until

    if not fanlar:
        return {}
    jamoa_tg = set((await session.execute(
        select(StaffRole.tg_user_id).where(StaffRole.is_active.is_(True)))).scalars().all())
    natija = {}
    for u in (await session.execute(select(User).where(User.id.in_(list(fanlar))))).scalars().all():
        if rollar.jamoa_mi(u) or (u.tg_user_id and int(u.tg_user_id) in jamoa_tg):
            continue
        natija[u.id] = {"user": u, "fanlar": fanlar[u.id]}
    return natija


async def bugungi_javoblar(session, uidlar: list[int], hozir_utc: datetime) -> dict[int, int]:
    if not uidlar:
        return {}
    return dict((await session.execute(
        select(TestAttempt.user_id, func.count())
        .where(TestAttempt.user_id.in_(uidlar), TestAttempt.attempted_at >= kun_boshi_utc(hozir_utc))
        .group_by(TestAttempt.user_id))).all())


async def qabul_qiluvchilar(session, fan_idlar: set[int]) -> dict[int, set[int]]:
    """{tg_id: shu odam ko'radigan fanlar} — `None` o'rniga barcha `fan_idlar`.

    «Barcha rol»: bosh admin va admin — hamma fan; fanga biriktirilgan
    xodim (fan admini, mutaxassis, video, sotuv) — faqat o'z fani.
    """
    from bot.config import settings
    from bot.models_sotuv import SUPER_ADMIN, StaffRole, StaffSubjectPermission
    from bot.services import rollar

    kimga: dict[int, set[int]] = defaultdict(set)
    for tg in settings.admin_ids_list:
        kimga[int(tg)] |= fan_idlar

    for u in (await session.execute(select(User).where(User.role.in_(
            (rollar.BOSH_ADMIN, rollar.ADMIN, rollar.VIDEO, rollar.MUTAXASSIS, "expert"))))).scalars().all():
        if not u.tg_user_id:
            continue
        cheklov = rollar.fan_cheklovi(u)
        if rollar.admin_mi(u) or not cheklov:
            kimga[int(u.tg_user_id)] |= fan_idlar
        elif cheklov in fan_idlar:
            kimga[int(u.tg_user_id)].add(cheklov)

    faol = {(tg, rol) for tg, rol in (await session.execute(
        select(StaffRole.tg_user_id, StaffRole.role).where(StaffRole.is_active.is_(True)))).all()}
    faol_tg = {tg for tg, _ in faol}
    for tg, _ in faol:
        if (tg, SUPER_ADMIN) in faol:
            kimga[int(tg)] |= fan_idlar
    for q in (await session.execute(select(StaffSubjectPermission))).scalars().all():
        if q.tg_user_id not in faol_tg or (q.tg_user_id, q.role) not in faol:
            continue
        if q.all_subjects or q.role == SUPER_ADMIN:
            kimga[int(q.tg_user_id)] |= fan_idlar
        elif q.subject_id in fan_idlar:
            kimga[int(q.tg_user_id)].add(int(q.subject_id))
    return {tg: f for tg, f in kimga.items() if f}


async def _telefonlar(session, uidlar: list[int]) -> dict[int, tuple]:
    from bot.models_sotuv import Customer

    natija: dict[int, tuple] = {}
    for c in (await session.execute(select(Customer).where(Customer.user_id.in_(uidlar))
                                    .order_by(Customer.id))).scalars():
        natija[c.user_id] = (c.phone, c.last_name)
    return natija


def oquvchi_bloki(u: User, fanlar: dict, fan_nomi: dict, mijoz: Optional[tuple], soni: int) -> str:
    telefon = (mijoz[0] if mijoz and mijoz[0] else None) or u.phone or "—"
    familiya = mijoz[1] if mijoz and mijoz[1] else ""
    ism = " ".join(x for x in (u.first_name, familiya) if x) or "Ismsiz"
    username = f"@{u.tg_username}" if u.tg_username else "— (username yo'q)"
    fan = ", ".join(f"{fan_nomi.get(f, f)} · {(t + TZ):%d.%m.%Y} gacha" if t else str(fan_nomi.get(f, f))
                    for f, t in sorted(fanlar.items()))
    return (f"👤 <b>{h(ism, quote=False)}</b>\n"
            f"🔗 {h(username, quote=False)}\n"
            f"📞 <code>{h(telefon, quote=False)}</code>\n"
            f"📚 {h(fan, quote=False)}\n"
            f"🧪 Bugun: {soni} / {KN.KUNLIK_NORMA} · 🆔 <code>{u.tg_user_id}</code>")


async def _yubor(bot, tg_id: int, matn: str, kb=None) -> bool:
    try:
        await bot.send_message(tg_id, matn, reply_markup=kb)
        return True
    except Exception:
        return False


async def tekshir(bot, hozir_utc: Optional[datetime] = None, session_maker=None) -> dict:
    """Bir marta o'tadi: kerakli eslatmalarni va jamoa xabarini yuboradi."""
    from bot.config import settings

    natija = {"eslatma": 0, "yetkazilmadi": 0, "admin_xabar": 0, "oquvchi_adminga": 0}
    if not settings.PREMIUM_ESLATMA_ENABLED:
        return natija
    hozir = hozir_utc or datetime.utcnow()
    mahalliy = hozir + TZ
    if not (BOSHLASH_SOAT <= mahalliy.hour < KECH_SOAT):
        return natija
    if session_maker is None:
        from bot.database import SessionLocal as session_maker

    async with session_maker() as session:
        k = kalit(mahalliy.date())
        try:
            holat = json.loads(await get_setting(session, k) or "{}")
        except ValueError:
            holat = {}
        premium = await premium_oquvchilar(session, hozir)
        bugun = await bugungi_javoblar(session, list(premium), hozir)

        adminga: list[int] = []
        for uid, p in premium.items():
            if bugun.get(uid, 0) > 0:
                continue                      # ishladi — zanjir to'xtaydi
            hl = holat.setdefault(str(uid), {"n": 0})
            oxirgi = datetime.fromisoformat(hl["t"]) if hl.get("t") else None
            vaqti_keldi = oxirgi is None or hozir - oxirgi >= ORALIQ - BAG
            if hl["n"] < ESLATMA_SONI:
                if not vaqti_keldi:
                    continue
                u = p["user"]
                matn = MATNLAR[hl["n"]].format(ism=h(u.first_name or "Do'stim", quote=False), norma=KN.KUNLIK_NORMA)
                ok = await _yubor(bot, u.tg_user_id, matn, _kb())
                hl["n"] += 1
                hl["t"] = hozir.isoformat()
                natija["eslatma" if ok else "yetkazilmadi"] += 1
                if not ok:
                    hl["yetkazilmadi"] = hl.get("yetkazilmadi", 0) + 1
                await set_setting(session, k, json.dumps(holat))   # har yuborishdan keyin — takror bo'lmasin
                await asyncio.sleep(SEND_DELAY)
            elif not hl.get("admin") and vaqti_keldi:
                adminga.append(uid)

        if adminga:
            fan_nomi = dict((await session.execute(select(Subject.id, Subject.name_uz_lat))).all())
            mijoz = await _telefonlar(session, adminga)
            fanlar_hammasi = {f for uid in adminga for f in premium[uid]["fanlar"]}
            kimga = await qabul_qiluvchilar(session, fanlar_hammasi)
            for uid in adminga:
                holat[str(uid)]["admin"] = True
            await set_setting(session, k, json.dumps(holat))       # yuborishdan OLDIN: ikki marta ketmasin
            natija["oquvchi_adminga"] = len(adminga)

            for tg, fanlari in kimga.items():
                bloklar = [oquvchi_bloki(premium[uid]["user"], premium[uid]["fanlar"], fan_nomi,
                                         mijoz.get(uid), bugun.get(uid, 0))
                           for uid in adminga if set(premium[uid]["fanlar"]) & fanlari]
                if not bloklar:
                    continue
                sarlavha = (f"⚠️ <b>Premium o'quvchi bugun ishlamadi</b> · {len(bloklar)} ta\n"
                            f"<i>{ESLATMA_SONI} ta eslatmaga (soat {BOSHLASH_SOAT}:00 dan har soatda) "
                            f"javob bo'lmadi. Bog'laning.</i>\n\n")
                qism = sarlavha
                for b in bloklar:
                    if len(qism) + len(b) > XABAR_CHEGARA and qism != sarlavha:
                        natija["admin_xabar"] += await _yubor(bot, tg, qism.rstrip())
                        await asyncio.sleep(SEND_DELAY)
                        qism = "⚠️ <b>davomi</b>\n\n"
                    qism += b + "\n\n"
                natija["admin_xabar"] += await _yubor(bot, tg, qism.rstrip())
                await asyncio.sleep(SEND_DELAY)

    if any(natija.values()):
        log.info("Premium eslatma: %s", natija)
    return natija


async def bugun_zanjirdagilar(session, hozir_utc: Optional[datetime] = None) -> set[int]:
    """Bugun premium eslatma olgan o'quvchilar — 18:00 umumiy eslatma ularga takrorlanmasin."""
    hozir = hozir_utc or datetime.utcnow()
    try:
        holat = json.loads(await get_setting(session, kalit((hozir + TZ).date())) or "{}")
    except ValueError:
        return set()
    return {int(uid) for uid, hl in holat.items() if hl.get("n")}
