# -*- coding: utf-8 -*-
"""Fan qoidasi — pedagogik qoidalar uchun YAGONA tikuv joyi (seam).

NEGA (PROMPT 2, 12-band, 17.09.2026). Matematika, fizika va tarix bir xil
pedagogikaga ega bo'lmaydi. Keyingi sprintlarda:

    matematika, fizika  80% o'zlashtirish majburiy, bosqich qulfi bor
    tarix               mavzular erkin, 80% qulfi qo'llanmaydi,
                        kurs a'zosiga kunlik 100 savol maqsadi
    bepul o'quvchi      barcha fanlarda kunlik 20 savol

Agar bu farqlar handlerlarga `if subject == math` bo'lib tarqalsa, har
yangi fan o'nlab joyni ochishni talab qiladi va bittasi unutilsa qoida
jimgina buziladi. Shuning uchun BITTA o'quv dvigateli qoladi, farq esa
shu yerdagi qoidaga ko'chadi.

MUHIM: hozirgi qiymatlar O'ZGARTIRILMAGAN. Jadvaldagi raqamlar bugun
kodda amal qilayotgan qiymatlarning o'zi (`adaptiv.OZLASHTIRISH`,
`tarif.KUNLIK_BEPUL`, `config.TOPIC_PASS_THRESHOLD`) va ular shu
modulda bir joyga yig'ilgan — yangi mahsulot qoidasi keyingi promptda
faqat shu jadvalda yoqiladi.

Ishlatish:

    qoida = fan_qoidasi.ol(fan_kodi)          # yoki ol_id(session, subject_id)
    if qoida.progressiya_qulfi and foiz < qoida.ozlashtirish_foizi: ...
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Optional

from bot.services.oquv.kunlik_norma import KUNLIK_NORMA as _KUNLIK_NORMA


@dataclass(frozen=True)
class FanQoidasi:
    """Bitta fanning o'quv qoidalari. Yangi maydon — sukut qiymati bilan."""

    kod: str = "asos"
    nom: str = "Asosiy qoida"

    # O'zlashtirish chegarasi (%) — mavzu/qism «o'zlashtirildi» deyilishi uchun.
    ozlashtirish_foizi: float = 80.0
    # Keyingi mavzu shu chegaradan keyin ochiladimi.
    progressiya_qulfi: bool = True
    # Mavzular bo'ylab erkin yurish (tartib majburiy emas).
    erkin_navigatsiya: bool = False

    # Kunlik maqsad: (bepul, kurs a'zosi). `None` — maqsad qo'yilmaydi.
    #
    # `kunlik_bepul` — CHEGARA (bepul o'quvchi shuncha savoldan keyin
    # to'xtaydi). `kunlik_premium` — MAQSAD (kurs a'zosiga chegara yo'q,
    # lekin tarixda kunlik 100 savol «bajarildi/bajarilmadi» deb
    # o'lchanadi va mutaxassis hisobotiga tushadi).
    kunlik_bepul: Optional[int] = None
    kunlik_premium: Optional[int] = None

    # Urinish HISOBLI (mastery bera oladigan) bo'lishi uchun eng kam
    # mustaqil javob. 18.09.2026: «2 tadan 2 ta» tuzog'ini yopadi —
    # kvota qisqartirgan ikki savollik to'plam mavzuni yopa olmasin.
    mastery_min: int = 10

    # To'plam hajmi va eng kam savol.
    toplam_hajmi: int = 30
    qism_eng_kam: int = 6

    # Savol tanlash usuli: "adaptiv" (qism-mavzu rejasi) yoki "tasodifiy".
    savol_tanlash: str = "adaptiv"
    # Takror (interval bilan qaytarish) kunlari; 0 — takror yo'q.
    takror_kunlari: int = 30
    # Dars ketma-ketligi: "darslik" (§ tartibi) yoki "erkin".
    dars_tartibi: str = "darslik"
    # Daraja testi (diagnostika) shu fanda ishlaydimi.
    diagnostika: bool = True
    # «Ishlangan namuna» bosqichi bormi (tarixda misol turi tushunchasi yo'q).
    namuna_bosqichi: bool = True


def _asos() -> FanQoidasi:
    """Bugungi amaldagi qiymatlar — kodning o'zidan olinadi."""
    from bot.services.oquv import adaptiv
    from bot.services.sotuv import tarif

    return FanQoidasi(
        ozlashtirish_foizi=float(adaptiv.OZLASHTIRISH),
        toplam_hajmi=int(adaptiv.MAVZU_TESTI),
        qism_eng_kam=int(adaptiv.QISM_MIN),
        takror_kunlari=int(adaptiv.TAKROR_ORALIGI),
        kunlik_bepul=int(tarif.KUNLIK_BEPUL),
    )


# Fan kodi → qoidadagi FARQLAR (qolgani asosdan olinadi).
#
# 18.09.2026 mahsulot qarori shu yerda YOQILDI:
#
#   matematika, fizika  ketma-ket qulf: keyingi mavzu oldingisi 80%
#                       bilan yopilmaguncha ochilmaydi;
#   tarix               qulf YO'Q — sinf → mavzu erkin navigatsiya,
#                       kurs a'zosiga kunlik 100 savol maqsadi;
#   bepul o'quvchi      hamma fanda kuniga 20 savol (asosdan).
#
# `math_sert` va biologiya kabi fanlar sukut qoidada qoladi (bugungi
# xulq saqlanadi) — ular bu sprint doirasidan tashqarida.
FARQLAR: dict[str, dict] = {
    "math": {"nom": "Matematika"},
    "math_sert": {"nom": "Matematika (MS)"},
    "physics": {"nom": "Fizika"},
    "history": {
        "nom": "Tarix",
        "namuna_bosqichi": False,
        # Tarixda 80% ketma-ket qulfi QO'LLANMAYDI: mavzular
        # xronologik, lekin bir davrni «yopmasdan» keyingisini
        # o'qish pedagogik xato emas.
        "progressiya_qulfi": False,
        "erkin_navigatsiya": True,
        # Kurs a'zosining kunlik maqsadi — 100 ta JAVOB BERILGAN savol.
        # 99 — bajarilmagan, 100 va undan yuqori — bajarilgan.
        # Raqam `kunlik_norma.KUNLIK_NORMA` dan olinadi: analitika,
        # Excel va premium eslatma allaqachon o'sha chegarani
        # ishlatadi — ikkinchi «100» yozib qo'yilmaydi.
        "kunlik_premium": _KUNLIK_NORMA,
    },
    # Geografiya (06.10.2026): darslik bo'yicha 434 ta nazariya darsi (testsiz) + 14 ta MS mavzu testi.
    # Ketma-ket qulf testsiz darsni hech qachon «yopilgan» deb bilmaydi va butun fanni birinchi
    # darsdan keyin qulflab qo'yardi — tarixdagidek erkin navigatsiya.
    "geography": {
        "nom": "Geografiya",
        "namuna_bosqichi": False,
        "progressiya_qulfi": False,
        "erkin_navigatsiya": True,
    },
}


def ol(fan_kodi: Optional[str]) -> FanQoidasi:
    """Fan kodi bo'yicha qoida. Noma'lum fan — asosiy qoida."""
    asos = _asos()
    farq = FARQLAR.get((fan_kodi or "").strip())
    if not farq:
        return asos
    return replace(asos, kod=fan_kodi, **farq)


async def ol_id(session, subject_id: Optional[int]) -> FanQoidasi:
    """Fan id si bo'yicha qoida (bazadan kodni o'qiydi)."""
    from sqlalchemy import select

    from bot.database import Subject

    if not subject_id:
        return _asos()
    kod = (await session.execute(
        select(Subject.code).where(Subject.id == int(subject_id)))).scalar_one_or_none()
    return ol(kod)
