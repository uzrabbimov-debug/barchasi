# -*- coding: utf-8 -*-
"""ORALIQ TEST modellari — 5–10 mavzudan keyingi blok nazorati.

Nega `database.py` da emas. `mock_models.py` bilan bir xil sabab:
serverda ishlab turgan kod bu yerdagidan eskiroq bo'lishi mumkin,
shuning uchun yangilanish faqat YANGI fayl qo'shadi. `Base` bir xil,
demak `init_db` dagi `create_all` bu jadvallarni ham yaratadi.

UCH JADVAL VA NEGA UCHTA

    OraliqTest      blokning o'zi: manba, qamrov, ruxsat
    OraliqTarkib    qaysi savol qaysi blokda, NECHANCHI o'rinda
    OraliqQamrov    blok qaysi mavzularni qoplaydi

Savolning O'ZI bu jadvallarda YO'Q. Savol `tests` jadvalida qoladi va
`OraliqTarkib.test_id` orqali bog'lanadi. Shu sababli bitta savol ham
mavzu mashqida, ham oraliq testda, ham mockda ishlatilishi mumkin —
jismoniy nusxa yasalmaydi va o'quvchi tarixi ikkiga bo'linmaydi.

RUXSAT IKKI BOSQICHLI, ataylab:

    expert_approved   fan o'qituvchisi mazmunni tasdiqladi
    student_visible   admin o'quvchiga ochdi

Ikkalasi ham `True` bo'lmaguncha blok hech qanday o'quvchi oqimida
ko'rinmaydi. Bitta bayroq yetarli bo'lsa, tasdiqlash bilan e'lon
qilish bir narsaga aylanib qolardi: ekspert tasdiqlaganini admin
kelishilgan vaqtda ochishi kerak.

IKKI QIYINLIK ALOHIDA SAQLANADI. `tests.difficulty` — IRT uslubidagi
FLOAT va u o'quvchi javoblaridan hisoblanadi. Manba/ekspert bergan
1..5 daraja esa BOSHQA o'lchov. Ular ustma-ust yozilmaydi: 1..5
uchun alohida `difficulty_level_5` maydoni ishlatiladi
(`migrations/oraliq_va_daraja5_taklif.py` ga qarang).
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey, Integer, String, Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base


class OraliqTest(Base):
    """Manba bergan blok. Bo'linishni AI o'ylab topmaydi.

    `mavzu_oraligi` — manbadagi yozuvning O'ZI («1–10-§»), qayta
    hisoblanmaydi. Agar manba «1–5» desa, blok 1–5 bo'ladi; «11–20»
    desa, 11–20. «Har 5 mavzuda bitta test» degan qoida yo'q.
    """
    __tablename__ = "oraliq_testlar"

    id: Mapped[int] = mapped_column(primary_key=True)
    kod: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    sarlavha: Mapped[str] = mapped_column(String(256))
    subject_id: Mapped[int] = mapped_column(Integer, index=True)
    sinf: Mapped[Optional[int]] = mapped_column(Integer)
    kitob: Mapped[Optional[str]] = mapped_column(String(64))
    mavzu_oraligi: Mapped[str] = mapped_column(String(64))

    savol_soni: Mapped[int] = mapped_column(Integer, default=0)
    vaqt_daqiqa: Mapped[Optional[int]] = mapped_column(Integer)
    ball_har_savol: Mapped[float] = mapped_column(Float, default=1.0)

    manba_fayl: Mapped[str] = mapped_column(String(512))
    muallif: Mapped[Optional[str]] = mapped_column(String(128))
    manba_izohi: Mapped[Optional[str]] = mapped_column(Text)
    tasnif: Mapped[str] = mapped_column(String(24), default="SOURCE_VERIFIED")

    # Ikki bosqichli ruxsat — moduldagi izohga qarang.
    expert_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    student_visible: Mapped[bool] = mapped_column(Boolean, default=False)
    tasdiqlagan: Mapped[Optional[int]] = mapped_column(Integer)
    tasdiq_vaqti: Mapped[Optional[datetime]] = mapped_column(DateTime)

    versiya: Mapped[int] = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime,
                                                 default=datetime.utcnow)


class OraliqTarkib(Base):
    """Blok tarkibi. Savol MAZMUNI bu yerda emas — faqat havola.

    `tartib` manbadagi savol raqamining O'ZI. Blok ichidagi tartib
    ma'noli: oson savollar boshida, integratsiyalangan savollar
    oxirida. Aralashtirilmaydi.
    """
    __tablename__ = "oraliq_tarkib"
    __table_args__ = (UniqueConstraint("oraliq_id", "test_id",
                                       name="uq_oraliq_savol"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    oraliq_id: Mapped[int] = mapped_column(
        ForeignKey("oraliq_testlar.id"), index=True)
    tartib: Mapped[int] = mapped_column(Integer)
    # `tests.id` — savol kanonik bankda qoladi.
    test_id: Mapped[int] = mapped_column(ForeignKey("tests.id"), index=True)
    ball: Mapped[float] = mapped_column(Float, default=1.0)


class OraliqQamrov(Base):
    """Blok qaysi mavzularni qoplaydi.

    `manba_kodi` — manbadagi § raqami; `topic_id` esa kanonik mavzu.
    Bog'lanmagan § uchun `topic_id` NULL qoladi va bu YASHIRILMAYDI:
    natijada o'sha qism qamrovga kirmaydi, taxmin bilan biriktirilmaydi.
    """
    __tablename__ = "oraliq_qamrov"
    __table_args__ = (UniqueConstraint("oraliq_id", "manba_kodi",
                                       name="uq_oraliq_qamrov"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    oraliq_id: Mapped[int] = mapped_column(
        ForeignKey("oraliq_testlar.id"), index=True)
    topic_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("topics.id"), index=True)
    manba_kodi: Mapped[str] = mapped_column(String(16))
    savol_soni: Mapped[int] = mapped_column(Integer, default=0)
    boglanish: Mapped[str] = mapped_column(String(16), default="DETERMINISTIK")


class OraliqUrinish(Base):
    """Blok nazoratining natijasi.

    NEGA MAVZU MASTERY GA YOZILMAYDI. Oraliq test bir mavzudan 2–5 ta
    savol beradi. Bloknı topshirgan o'quvchi qamrovdagi 10 mavzuni
    «o'zlashtirgan» bo'lib qolmaydi — bu mavzu darajasidagi statistikani
    buzardi va takrorlash jadvalini yolg'on «bilaman» bilan to'ldirardi.
    Shuning uchun natija SHU JADVALDA qoladi, `user_topic_progress` ga
    avtomatik ko'chirilmaydi (5-band).
    """
    __tablename__ = "oraliq_urinishlar"

    id: Mapped[int] = mapped_column(primary_key=True)
    oraliq_id: Mapped[int] = mapped_column(
        ForeignKey("oraliq_testlar.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    boshlandi: Mapped[datetime] = mapped_column(DateTime,
                                                default=datetime.utcnow)
    tugadi: Mapped[Optional[datetime]] = mapped_column(DateTime)
    yakunlandi: Mapped[bool] = mapped_column(Boolean, default=False)

    togri: Mapped[int] = mapped_column(Integer, default=0)
    xato: Mapped[int] = mapped_column(Integer, default=0)
    javobsiz: Mapped[int] = mapped_column(Integer, default=0)
    ball: Mapped[float] = mapped_column(Float, default=0.0)
    # Mavzu kesimi JSON: {"topic_id": [togri, jami]} — kuchsiz mavzuni
    # shu yerdan hisoblanadi, mastery jadvaliga tegmasdan.
    mavzu_kesimi: Mapped[Optional[str]] = mapped_column(Text)


class OraliqJavob(Base):
    __tablename__ = "oraliq_javoblar"
    __table_args__ = (UniqueConstraint("urinish_id", "tartib",
                                       name="uq_oraliq_javob"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    urinish_id: Mapped[int] = mapped_column(
        ForeignKey("oraliq_urinishlar.id"), index=True)
    tartib: Mapped[int] = mapped_column(Integer)
    test_id: Mapped[int] = mapped_column(ForeignKey("tests.id"))
    javob: Mapped[Optional[str]] = mapped_column(String(8))
    togrimi: Mapped[bool] = mapped_column(Boolean, default=False)
