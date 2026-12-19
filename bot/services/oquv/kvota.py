# -*- coding: utf-8 -*-
"""Kunlik kvota — bepul o'quvchining kunlik zaxirasi, YAGONA MANBA.

NEGA QAYTA YOZILDI (18.09.2026).

Eski yo'l `users.daily_test_count += 1` edi — Python darajasidagi
o'qish-o'zgartirish-yozish. Bot va Mini App bir vaqtda javob yuborsa
ikkala tranzaksiya ham `19` ni o'qib `20` yozardi: bitta javob
yo'qolardi va bepul o'quvchi chegaradan oshib ketardi. Bundan tashqari
hisoblagich BITTA edi — fanga bo'linmasdi.

Endi:

  · chegara BUTUN KUNGA, HAMMA FAN BO'YICHA BIRGALIKDA
    (19.09.2026 mahsulot qarori). Hisob-kitob avvalgidek fanga
    alohida yuritiladi (`daily_subject_usage`, user × fan × sana) —
    hisobot va kunlik maqsad uchun kerak, — lekin TA'QIQ o'sha
    kungi hamma fan `bepul_answered` yig'indisiga qo'yiladi:
    10 matematika + 5 tarix + 5 fizika = 20, 21-javob rad etiladi.
    Kurs a'zosi (premium) esa AVVALGIDEK fanga bog'liq: premium fanda
    chegara umuman yo'q va u javoblar yig'indiga ham qo'shilmaydi;
  · kun chegarasi Toshkent yarim tuni (`umumiy/vaqt.py`);
  · band qilish ATOMIK: `UPDATE … WHERE (SELECT sum(bepul_answered)
    … ) < chegara` va `rowcount` ga qaraladi. Yig'indi SHU BITTA
    UPDATE ichida, korrelyatsiyalangan ost-so'rov bilan o'qiladi —
    SQLite yozuvchilarni ketma-ket qo'ygani uchun ikki parallel
    so'rovdan faqat bittasi oxirgi joyni oladi;
  · KVOTANI FAQAT QABUL QILINGAN JAVOB YEYDI. `/start`, menyu, mavzu
    ochish, nazariya, video, navigatsiya va natija ekrani — yemaydi.
    Takroriy (dublikat) javob ham yemaydi.

Kurs a'zosiga chegara YO'Q: uning `answered` hisoblagichi faqat kunlik
MAQSAD uchun yuritiladi (tarixda 100 savol).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from sqlalchemy import case, func, select, update
from sqlalchemy.orm import aliased
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import User
from bot.models_oquv import DailySubjectUsage
from bot.services.umumiy.vaqt import sana_kaliti

BAJARILDI = "YASHIL"
BAJARILMADI = "QIZIL"


@dataclass(frozen=True)
class KvotaHolati:
    """Bugungi holat. `chegara is None` — chegara yo'q (kurs a'zosi).

    `bepul_answered` — SHU FANdagi hisob (hisobot uchun), `jami_bepul`
    — o'sha kundagi HAMMA fan yig'indisi. Chegara `jami_bepul` ga
    qo'yiladi: bepul o'quvchida kuniga 20 javob, fanlar bo'ylab.
    """

    subject_id: int
    sana: str
    answered: int
    bepul_answered: int
    chegara: Optional[int]
    maqsad: Optional[int]
    jami_bepul: int = 0

    @property
    def qolgan(self) -> int:
        """Bugun yana nechta bepul savol qolgan (chegarasizda -1)."""
        if self.chegara is None:
            return -1
        return max(0, self.chegara - self.jami_bepul)

    @property
    def tugadi(self) -> bool:
        return self.chegara is not None and self.jami_bepul >= self.chegara

    @property
    def maqsad_bajarildi(self) -> Optional[bool]:
        """Kunlik maqsad holati; maqsad yo'q bo'lsa `None`."""
        if not self.maqsad:
            return None
        return self.answered >= self.maqsad


async def _fan_id(session: AsyncSession, user: User,
                  subject_id: Optional[int]) -> int:
    if subject_id:
        return int(subject_id)
    return int(getattr(user, "current_subject_id", 0) or 1)


async def _chegara_va_maqsad(session: AsyncSession, user: User,
                             subject_id: int) -> tuple[Optional[int], Optional[int]]:
    """(bepul chegara, kunlik maqsad) — fan qoidasidan."""
    from bot.services.oquv import fan_qoidasi
    from bot.services.sotuv import premium_huquqi

    qoida = await fan_qoidasi.ol_id(session, subject_id)
    # KANONIK premium xizmati (PROMPT 2). Resursning fani ANIQ
    # berilgani uchun `test_engine.is_premium` dagi «fan noma'lum →
    # ochiq» yumshoq yo'li bu yerda ishlatilmaydi.
    if getattr(user, premium_huquqi._KESH, None) is None:
        await premium_huquqi.yukla(session, user)
    premium = premium_huquqi.has_premium_access(user, subject_id)
    chegara = None if premium else (qoida.kunlik_bepul or None)
    # Maqsad faqat kurs a'zosiga ko'rsatiladi: bepul o'quvchiga
    # kuniga 100 savol maqsadi qo'yish — bajarib bo'lmaydigan talab.
    maqsad = qoida.kunlik_premium if premium else None
    return chegara, maqsad


def _jami_ost_soroq(user_id: int, sana: str):
    """Shu kundagi HAMMA fan `bepul_answered` yig'indisi — ost-so'rov.

    Alias shart: bu ost-so'rov `UPDATE daily_subject_usage` ichida
    ham ishlatiladi va aliassiz SQLAlchemy uni yangilanayotgan
    jadvalga «korrelyatsiya» qilib, FROM ni tushirib qoldiradi.
    """
    jadval = aliased(DailySubjectUsage, name="kvota_jami")
    return (select(func.coalesce(func.sum(jadval.bepul_answered), 0))
            .where(jadval.user_id == user_id, jadval.sana == sana)
            .scalar_subquery())


async def _kunlik_jami(session: AsyncSession, user_id: int, sana: str) -> int:
    """Bugun hamma fanda yeyilgan bepul javoblar soni."""
    qiymat = (await session.execute(
        select(func.coalesce(func.sum(DailySubjectUsage.bepul_answered), 0))
        .where(DailySubjectUsage.user_id == user_id,
               DailySubjectUsage.sana == sana))).scalar_one_or_none()
    return int(qiymat or 0)


async def holat(session: AsyncSession, user: User,
                subject_id: Optional[int] = None) -> KvotaHolati:
    """Bugungi kvota holati. Yozmaydi — faqat o'qiydi."""
    fan = await _fan_id(session, user, subject_id)
    sana = sana_kaliti()
    chegara, maqsad = await _chegara_va_maqsad(session, user, fan)

    qator = (await session.execute(
        select(DailySubjectUsage).where(
            DailySubjectUsage.user_id == user.id,
            DailySubjectUsage.subject_id == fan,
            DailySubjectUsage.sana == sana))).scalar_one_or_none()

    return KvotaHolati(
        subject_id=fan, sana=sana,
        answered=int(getattr(qator, "answered", 0) or 0),
        bepul_answered=int(getattr(qator, "bepul_answered", 0) or 0),
        chegara=chegara, maqsad=maqsad,
        jami_bepul=await _kunlik_jami(session, user.id, sana))


async def ruxsatmi(session: AsyncSession, user: User,
                   subject_id: Optional[int] = None) -> bool:
    """Bugun yana javob berish mumkinmi (yozmaydi).

    Bu — EKRAN uchun. Haqiqiy qaror `band_qil` da, chunki faqat
    o'sha yerda tekshirish va yozish bitta atomik amalda bo'ladi.
    """
    return not (await holat(session, user, subject_id)).tugadi


async def _qator_bor_qil(session: AsyncSession, user_id: int,
                         subject_id: int, sana: str, maqsad: Optional[int]) -> None:
    """Kunlik qator bo'lmasa yaratadi. Poygada ikkinchi INSERT jim o'tadi."""
    stmt = sqlite_insert(DailySubjectUsage).values(
        user_id=user_id, subject_id=subject_id, sana=sana,
        answered=0, bepul_answered=0, target=maqsad,
        status=None, limit_korsatildi=False,
        updated_at=datetime.utcnow(),
    ).on_conflict_do_nothing()
    await session.execute(stmt)


async def band_qil(session: AsyncSession, user: User,
                   subject_id: Optional[int] = None) -> bool:
    """Bitta javob uchun kvotani ATOMIK band qiladi.

    `True` — javob qabul qilinsin. `False` — bugungi zaxira tugagan.

    Kurs a'zosida hech qachon `False` qaytmaydi: uning hisoblagichi
    faqat kunlik maqsad uchun o'sadi.
    """
    fan = await _fan_id(session, user, subject_id)
    sana = sana_kaliti()
    chegara, maqsad = await _chegara_va_maqsad(session, user, fan)

    await _qator_bor_qil(session, user.id, fan, sana, maqsad)

    shart = [DailySubjectUsage.user_id == user.id,
             DailySubjectUsage.subject_id == fan,
             DailySubjectUsage.sana == sana]
    qiymat = {
        DailySubjectUsage.answered: DailySubjectUsage.answered + 1,
        DailySubjectUsage.updated_at: datetime.utcnow(),
    }
    if chegara is None:
        # Chegarasiz: maqsad holati ham shu yerda yangilanadi.
        if maqsad:
            qiymat[DailySubjectUsage.target] = maqsad
            qiymat[DailySubjectUsage.status] = BAJARILMADI
    else:
        # ATOMIK SHART — poygada ikkinchi so'rov 0 qator yangilaydi.
        #
        # Shart SHU FANdagi hisoblagichga emas, o'sha kungi HAMMA fan
        # yig'indisiga qo'yiladi: chegara global (19.09.2026 qarori).
        # Yig'indi ost-so'rovi aynan shu UPDATE ichida o'qiladi —
        # Pythonda oldin o'qib keyin yozish poygaga chidamsiz edi.
        shart.append(_jami_ost_soroq(user.id, sana) < chegara)
        qiymat[DailySubjectUsage.bepul_answered] = DailySubjectUsage.bepul_answered + 1

    natija = await session.execute(update(DailySubjectUsage).where(*shart).values(qiymat))
    if natija.rowcount:
        if chegara is None and maqsad:
            await _maqsadni_yangila(session, user.id, fan, sana, maqsad)
        return True
    return False


async def _maqsadni_yangila(session: AsyncSession, user_id: int, subject_id: int,
                            sana: str, maqsad: int) -> None:
    """Kunlik maqsad bajarilgan bo'lsa holatni YASHIL qiladi (99 ≠ 100)."""
    await session.execute(
        update(DailySubjectUsage)
        .where(DailySubjectUsage.user_id == user_id,
               DailySubjectUsage.subject_id == subject_id,
               DailySubjectUsage.sana == sana,
               DailySubjectUsage.answered >= maqsad)
        .values({DailySubjectUsage.status: BAJARILDI}))


async def qaytar(session: AsyncSession, user: User,
                 subject_id: Optional[int] = None) -> None:
    """Band qilingan kvotani qaytaradi (javob yozilmay qolgan holat).

    Faqat javob yozish MUVAFFAQIYATSIZ tugaganda chaqiriladi: kvota
    yeyilib, javob yozilmay qolsa o'quvchi zaxirasini bekorga
    yo'qotardi.
    """
    fan = await _fan_id(session, user, subject_id)
    sana = sana_kaliti()
    await session.execute(
        update(DailySubjectUsage)
        .where(DailySubjectUsage.user_id == user.id,
               DailySubjectUsage.subject_id == fan,
               DailySubjectUsage.sana == sana,
               DailySubjectUsage.answered > 0)
        .values({
            DailySubjectUsage.answered: DailySubjectUsage.answered - 1,
            # MANFIYGA TUSHMASIN. Kurs a'zosida `bepul_answered`
            # umuman o'smaydi, shuning uchun shartsiz `- 1` uni
            # manfiy qilardi — chegara endi YIG'INDIga qo'yilgani
            # uchun bitta manfiy qator boshqa fanning zaxirasini
            # sun'iy ravishda kattalashtirib yuborardi.
            DailySubjectUsage.bepul_answered: case(
                (DailySubjectUsage.bepul_answered > 0,
                 DailySubjectUsage.bepul_answered - 1),
                else_=0),
            DailySubjectUsage.updated_at: datetime.utcnow(),
        }))


async def limit_ekrani_korsatildimi(session: AsyncSession, user: User,
                                    subject_id: Optional[int] = None) -> bool:
    """To'liq «zaxira tugadi» ekrani bugun ko'rsatilganmi.

    Birinchi marta to'liq natija + yumshoq taklif chiqadi; keyin
    bitta qator. «Har bosishda sotuv» qilinmaydi.
    """
    fan = await _fan_id(session, user, subject_id)
    sana = sana_kaliti()
    korsatildi = (await session.execute(
        select(DailySubjectUsage.limit_korsatildi).where(
            DailySubjectUsage.user_id == user.id,
            DailySubjectUsage.subject_id == fan,
            DailySubjectUsage.sana == sana))).scalar_one_or_none()
    if korsatildi:
        return True
    await _qator_bor_qil(session, user.id, fan, sana, None)
    await session.execute(
        update(DailySubjectUsage)
        .where(DailySubjectUsage.user_id == user.id,
               DailySubjectUsage.subject_id == fan,
               DailySubjectUsage.sana == sana)
        .values({DailySubjectUsage.limit_korsatildi: True}))
    return False


async def sessiya_hajmi(session: AsyncSession, user: User, toliq: int,
                        subject_id: Optional[int] = None) -> tuple[int, bool]:
    """(shu sessiyada beriladigan savol soni, kvota sabab qisqardimi).

    Ikkinchi qiymat MUHIM: kvota qisqartirgan to'plam mavzuni YOPA
    OLMAYDI (`mastery.baholash` `intended` ni ishlatadi).
    """
    from bot.services.sotuv import tarif

    h = await holat(session, user, subject_id)
    if h.chegara is None:
        return toliq, False

    mo_ljal = min(int(tarif.BEPUL_SESSIYA), toliq)
    if h.qolgan >= mo_ljal:
        return mo_ljal, False
    return max(1, h.qolgan), True
