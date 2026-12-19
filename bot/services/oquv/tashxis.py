# -*- coding: utf-8 -*-
"""Adaptiv tashxis — qisqa, lekin mahoratgacha tushadigan.

NEGA YANGI MODUL. Mavjud `placement` oqimi «har mavzudan bitta
savol» modelida ishlaydi. Matematikada bu 213 mavzu, biologiyada
esa bo'lim-mavzu-mahorat panjarasi yanada kengroq: o'quvchi 100+
savolli tashxisni oxirigacha yechmaydi, yarmida tashlab ketadi va
tizim uni umuman o'lchamay qoladi.

Bu yerdagi tashxis UCH BOSQICH:

    A. bo'lim   — har bo'limdan 3 ta keng qamrovli savol
    B. mavzu    — FAQAT zaif bo'limlarda chuqurlashuv
    C. mahorat  — FAQAT zaif mavzularda, aniq mahoratgacha

Kuchli bo'limga qo'shimcha 15 ta savol berilmaydi: uning natijasi
allaqachon aniq. Umumiy savol soni `tashxis_maks_savol` bilan
qattiq cheklangan.

Modul SAVOL BERMAYDI va javob QABUL QILMAYDI — u faqat «keyingi
qadam nima» degan qarorni beradi. Telegram va Mini App ikkalasi
ham shu qarorga tayanadi, shuning uchun ikkalasida ham natija bir
xil bo'ladi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MethodType, Test, Topic, User
from bot.models_oquv import DiagnosticRun
from bot.services.oquv.savol_tanlash import tanla
from bot.services.oquv.sozlama import Sozlama, sozlama

BOLIM = "bolim"
MAVZU = "mavzu"
MAHORAT = "mahorat"
TUGADI = "tugadi"


@dataclass
class Qadam:
    """Tashxisning keyingi qadami."""
    bosqich: str
    testlar: list = field(default_factory=list)
    tugadi: bool = False
    # Ekranda ko'rsatiladigan progress
    berilgan: int = 0
    taxminiy_jami: int = 0


def _foiz(togri: int, jami: int) -> float:
    return round(100.0 * togri / jami, 1) if jami else 0.0


async def boshla(
    session: AsyncSession, user: User, subject_id: int
) -> DiagnosticRun:
    """Ochiq tashxisni qaytaradi yoki yangisini boshlaydi.

    Ochiq tashxis QAYTA BOSHLANMAYDI: o'quvchi botni yopib qayta
    ochsa ham qayerda to'xtagani saqlanadi.
    """
    ochiq = (await session.execute(
        select(DiagnosticRun).where(
            DiagnosticRun.user_id == user.id,
            DiagnosticRun.subject_id == subject_id,
            DiagnosticRun.holat == "ochiq",
        ).order_by(DiagnosticRun.id.desc())
    )).scalars().first()
    if ochiq is not None:
        return ochiq

    run = DiagnosticRun(
        user_id=user.id, subject_id=subject_id, bosqich=BOLIM,
        holat="ochiq",
        holat_json={"javoblar": {}, "berilgan": [], "navbat": []},
    )
    session.add(run)
    await session.flush()
    return run


async def _bolimlar(session: AsyncSession, subject_id: int) -> dict[int, list[int]]:
    """{section_no: [topic_id, ...]}"""
    rows = (await session.execute(
        select(Topic.section_no, Topic.id)
        .where(Topic.subject_id == subject_id)
        .order_by(Topic.section_no, Topic.order)
    )).all()
    natija: dict[int, list[int]] = {}
    for no, tid in rows:
        natija.setdefault(no or 0, []).append(tid)
    return natija


async def keyingi_qadam(
    session: AsyncSession, user: User, run: DiagnosticRun
) -> Qadam:
    """Tashxisning keyingi savol to'plamini beradi."""
    s = await sozlama(session, run.subject_id)
    holat = dict(run.holat_json or {})
    javoblar: dict = holat.get("javoblar", {})
    berilgan: list = holat.get("berilgan", [])

    if len(berilgan) >= s.tashxis_maks_savol:
        return Qadam(bosqich=TUGADI, tugadi=True, berilgan=len(berilgan))

    bolimlar = await _bolimlar(session, run.subject_id)
    if not bolimlar:
        # Fanda kontent yo'q — tashxis o'tkazib yuboriladi, o'quvchi
        # bo'sh ekranda qolmasin.
        return Qadam(bosqich=TUGADI, tugadi=True)

    taxmin = min(s.tashxis_maks_savol,
                 len(bolimlar) * s.tashxis_bolim_savol + 12)

    # ── A. Bo'lim bosqichi ──
    if run.bosqich == BOLIM:
        for no, topic_ids in bolimlar.items():
            kalit = f"b{no}"
            olingan = javoblar.get(kalit, {})
            if olingan.get("jami", 0) >= s.tashxis_bolim_savol:
                continue
            kerak = s.tashxis_bolim_savol - olingan.get("jami", 0)
            testlar = await tanla(
                session, user, run.subject_id, soni=kerak,
                topic_ids=topic_ids, s=s,
            )
            if not testlar:
                # Bu bo'limda savol yo'q — uni «bilmaydi» deb
                # belgilamaymiz, chunki bu O'QUVCHINING emas,
                # BANKNING kamchiligi.
                javoblar[kalit] = {"jami": 0, "togri": 0, "yoq": True}
                continue
            return Qadam(bosqich=BOLIM, testlar=testlar,
                         berilgan=len(berilgan), taxminiy_jami=taxmin)
        run.bosqich = MAVZU

    # ── B. Mavzu bosqichi: faqat zaif bo'limlarda ──
    if run.bosqich == MAVZU:
        for no, topic_ids in bolimlar.items():
            n = javoblar.get(f"b{no}", {})
            if n.get("yoq") or not n.get("jami"):
                continue
            foiz = _foiz(n.get("togri", 0), n["jami"])
            if foiz >= s.tashxis_kuchli_chegara:
                continue    # kuchli bo'lim — chuqurlashmaymiz
            for tid in topic_ids:
                kalit = f"m{tid}"
                olingan = javoblar.get(kalit, {})
                if olingan.get("jami", 0) >= s.tashxis_mavzu_savol:
                    continue
                kerak = s.tashxis_mavzu_savol - olingan.get("jami", 0)
                testlar = await tanla(
                    session, user, run.subject_id, soni=kerak,
                    topic_id=tid, s=s,
                )
                if not testlar:
                    javoblar[kalit] = {"jami": 0, "togri": 0, "yoq": True}
                    continue
                return Qadam(bosqich=MAVZU, testlar=testlar,
                             berilgan=len(berilgan), taxminiy_jami=taxmin)
        run.bosqich = MAHORAT

    # ── C. Mahorat bosqichi: faqat eng zaif mavzularda ──
    if run.bosqich == MAHORAT:
        zaif_mavzular = [
            int(k[1:]) for k, v in javoblar.items()
            if k.startswith("m") and v.get("jami")
            and _foiz(v.get("togri", 0), v["jami"]) < s.tashxis_zaif_chegara
        ]
        for tid in zaif_mavzular:
            mahoratlar = list((await session.execute(
                select(MethodType.id).where(MethodType.topic_id == tid)
                .order_by(MethodType.order)
            )).scalars().all())
            for sid in mahoratlar:
                kalit = f"s{sid}"
                olingan = javoblar.get(kalit, {})
                if olingan.get("jami", 0) >= s.tashxis_mahorat_savol:
                    continue
                kerak = s.tashxis_mahorat_savol - olingan.get("jami", 0)
                testlar = await tanla(
                    session, user, run.subject_id, soni=kerak,
                    skill_ids=[sid], s=s,
                )
                if not testlar:
                    javoblar[kalit] = {"jami": 0, "togri": 0, "yoq": True}
                    continue
                return Qadam(bosqich=MAHORAT, testlar=testlar,
                             berilgan=len(berilgan), taxminiy_jami=taxmin)

    holat["javoblar"] = javoblar
    run.holat_json = holat
    return Qadam(bosqich=TUGADI, tugadi=True, berilgan=len(berilgan))


async def javob_yoz(
    session: AsyncSession,
    run: DiagnosticRun,
    test: Test,
    *,
    togri: bool,
) -> None:
    """Tashxis javobini yozadi — bo'lim/mavzu/mahorat kesimida birdaniga.

    Bitta javob uchta kesimga ham tushadi: keyingi qadam qarori
    aynan shu uchta raqamga qarab qabul qilinadi.
    """
    holat = dict(run.holat_json or {})
    javoblar: dict = dict(holat.get("javoblar", {}))
    berilgan: list = list(holat.get("berilgan", []))

    topic = (await session.execute(
        select(Topic).where(Topic.id == test.topic_id)
    )).scalar_one_or_none()

    kalitlar = [f"m{test.topic_id}"]
    if topic is not None:
        kalitlar.append(f"b{topic.section_no or 0}")
    if test.method_type_id:
        kalitlar.append(f"s{test.method_type_id}")

    for k in kalitlar:
        v = dict(javoblar.get(k, {"jami": 0, "togri": 0}))
        v["jami"] = v.get("jami", 0) + 1
        v["togri"] = v.get("togri", 0) + (1 if togri else 0)
        v.pop("yoq", None)
        javoblar[k] = v

    berilgan.append(test.id)
    holat["javoblar"] = javoblar
    holat["berilgan"] = berilgan
    run.holat_json = holat


async def yakunla(
    session: AsyncSession, user: User, run: DiagnosticRun
) -> dict:
    """Tashxisni yopadi va natijani `natija_json` ga yozadi.

    Natija: bo'limlar foizi + mahoratlarning boshlang'ich holati.
    Mahorat holatlari `mahorat.yangila` orqali javob berilganda
    allaqachon yozilgan — bu yerda faqat XULOSA saqlanadi.
    """
    from bot.services.oquv.mahorat import xarita

    holat = dict(run.holat_json or {})
    javoblar: dict = holat.get("javoblar", {})

    bolim_foizi = {
        k[1:]: _foiz(v.get("togri", 0), v.get("jami", 0))
        for k, v in javoblar.items()
        if k.startswith("b") and v.get("jami")
    }
    x = await xarita(session, user, run.subject_id)

    natija = {
        "bolim_foizi": bolim_foizi,
        "umumiy_foiz": x.umumiy_foiz,
        "ozlashtirgan": x.ozlashtirgan,
        "qisman": x.qisman,
        "bilmaydi": x.bilmaydi,
        "tekshirilmagan": x.tekshirilmagan,
        "savol_soni": len(holat.get("berilgan", [])),
    }
    run.natija_json = natija
    run.holat = "tugadi"
    run.finished_at = datetime.utcnow()
    await session.flush()
    return natija
