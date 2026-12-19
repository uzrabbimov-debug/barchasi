# -*- coding: utf-8 -*-
"""Mock testlarning ma'lumotlar modellari.

Nega `database.py` da emas. Serverda ishlab turgan kod bu yerdagidan
eskiroq bo'lishi mumkin; `database.py` ni butunlay almashtirish o'sha
faylga bog'liq hamma narsani sindiradi. Shuning uchun mock jadvallari
alohida modulda: yangilanish faqat YANGI fayl qo'shadi, mavjudiga
tegmaydi.

`Base` bir xil — demak jadvallar bitta metadata'da va `init_db` dagi
`create_all` ularni ham yaratadi.
"""
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean, DateTime, Float, ForeignKey, Integer, String, Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base


class MockTest(Base):
    """Tayyor Milliy Sertifikat mock varianti (45 topshiriq, jami 100 ball).

    Jadval `tools/mocktest/build_mock.py` tomonidan yaratiladi; bu model
    botga o'sha variantni ko'rsatish va admin sozlamalarini saqlash uchun.
    Sozlamalarni admin bot ichidan belgilaydi — kod o'zgartirilmaydi.
    """
    __tablename__ = "mock_tests"

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(64), index=True)
    name: Mapped[str] = mapped_column(String(128))
    subject_id: Mapped[int] = mapped_column(Integer, index=True)
    difficulty: Mapped[str] = mapped_column(String(16))
    version: Mapped[int] = mapped_column(Integer, default=1)
    total_ball: Mapped[float] = mapped_column(Float, default=100.0)
    question_count: Mapped[int] = mapped_column(Integer, default=45)
    time_limit_min: Mapped[int] = mapped_column(Integer, default=150)
    variant_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    solution_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    qc_rounds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    qc_fixed: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    qc_replaced: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ----- Admin bot ichidan belgilaydigan sozlamalar -----
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    # 'timed' — taymer ishlaydi, vaqt tugasa avtomatik yakunlanadi
    # 'untimed' — vaqt o'lchanadi, lekin cheklamaydi (mashq rejimi)
    timer_mode: Mapped[str] = mapped_column(String(16), default="timed")
    # 'solve' — savollar botda birma-bir; 'submit' — PDF yechib, javob kiritish;
    # 'both' — o'quvchi tanlaydi
    entry_mode: Mapped[str] = mapped_column(String(16), default="both")
    # Testni ishlash huquqi: 'free' | 'premium'
    access_level: Mapped[str] = mapped_column(String(16), default="free")
    # To'liq tahlil (bo'lim kesimi, vaqt, xato sababi, AI reja): 'free' | 'premium'
    analysis_level: Mapped[str] = mapped_column(String(16), default="premium")
    # Bir foydalanuvchi uchun ruxsat etilgan urinishlar (0 = cheksiz).
    #
    # Sukut bo'yicha BIR marta. Mock — imtihon namunasi, mashq emas:
    # natijalar kanalda e'lon qilinadi va bitta kalit hammaga bir xil.
    # Ikkinchi urinishda o'quvchi birinchisidagi xatolarini bilgan holda
    # kiradi — bu uning ballini ham, guruh o'rtachasini ham buzadi
    # (T-ball butun guruhdan hisoblanadi).
    #
    # Tugallanmagan urinish sanalmaydi: `urinishlar_soni` faqat
    # `is_finished` ni sanaydi, mini-app esa avval `faol_urinish` ni
    # qidiradi. Ya'ni aloqa uzilsa o'quvchi o'z urinishiga QAYTADI.
    max_attempts: Mapped[int] = mapped_column(Integer, default=1)

    # Kirish kodi — kanalga tashlanadigan PDF posti bilan tarqatiladi.
    # Kod bilan mock ro'yxatda ko'rinmasa ham ochiladi (yopiq tarqatish).
    code: Mapped[Optional[str]] = mapped_column(String(16), nullable=True, index=True)
    code_active_until: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Javob kiritish klaviaturasi: 'auto' (fandan aniqlanadi) | 'math' | 'text'
    keyboard_mode: Mapped[str] = mapped_column(String(8), default="auto")

    # Botda qo'lda yaratilgan mock (faqat kalit; savollar PDF da)
    is_manual: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Natija qachon ochiladi:
    #   'instant'      — o'quvchi yakunlashi bilan to'liq natija
    #   'after_close'  — faqat ball ko'rinadi; tahlil va reyting admin
    #                    testni yopgandan keyin ochiladi
    # Ikkinchisi jonli mock kuni uchun: hamma bir vaqtda ishlaydi,
    # natija esa birdan e'lon qilinadi.
    result_mode: Mapped[str] = mapped_column(String(16), default="instant")
    # Umumiy natija yuboriladigan guruh/kanal (@nom yoki raqamli id)
    result_chat: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    # Admin testni yopgan payt — shundan keyin natijalar ochiq
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class MockTestItem(Base):
    """Mock variantining bitta pozitsiyasi (slot) — ball va kalit shu yerda."""
    __tablename__ = "mock_test_items"

    mock_id: Mapped[int] = mapped_column(ForeignKey("mock_tests.id"), primary_key=True)
    slot_no: Mapped[int] = mapped_column(Integer, primary_key=True)
    question_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    test_kind: Mapped[str] = mapped_column(String(8))          # Y-1 | Y-2 | O
    # Eski mocklarning MS og'irligi ("1,3" | "2,2" | "1,5+1,7").
    # YANGI mocklarda bo'sh: rasmiy imtihonda savolga oldindan ball
    # yozilmaydi, baho Rasch shkalasida (T-ball) beriladi.
    ball: Mapped[str] = mapped_column(String(16), default="")
    # Baholanadigan bandlar soni (ochiq savolda a/b). Bu faqat KESH:
    # kalit kiritilgach bo'laklar kalitdan olinadi (`me.qismlar`).
    # Kerak, chunki `mock_yarat` qatorni kalit hali yo'q paytda yozadi.
    band_count: Mapped[int] = mapped_column(Integer, default=1)
    section: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    cognitive_level: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)
    difficulty_level: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)
    method_type_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    answer_key: Mapped[str] = mapped_column(Text)
    source_ref: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    derived: Mapped[int] = mapped_column(Integer, default=0)
    subtopic_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)


class MockAttempt(Base):
    """Foydalanuvchining bitta mock urinishi."""
    __tablename__ = "mock_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    mock_id: Mapped[int] = mapped_column(ForeignKey("mock_tests.id"), index=True)

    entry_mode: Mapped[str] = mapped_column(String(16), default="solve")
    timer_mode: Mapped[str] = mapped_column(String(16), default="timed")
    current_slot: Mapped[int] = mapped_column(Integer, default=1)

    # Yakuniy natija (yakunlangach to'ldiriladi)
    ball: Mapped[float] = mapped_column(Float, default=0.0)
    max_ball: Mapped[float] = mapped_column(Float, default=100.0)
    percent: Mapped[float] = mapped_column(Float, default=0.0)
    level: Mapped[Optional[str]] = mapped_column(String(8), nullable=True)   # A+ | A | B | C | —
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    wrong_count: Mapped[int] = mapped_column(Integer, default=0)
    blank_count: Mapped[int] = mapped_column(Integer, default=0)

    # Rasch (1PL IRT) bahosi — turli variantlardagi natijalarni solishtirish
    # uchun. Xom ball variant qiyinligiga bog'liq, θ esa bitta shkalada
    # o'lchanadi: "mock-2 da ball tushdi" — o'zim tushdimmi yoki variant
    # qiyinroq edimi degan savolga javob shundan chiqadi.
    rasch_theta: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rasch_xato: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    rasch_kutilgan: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    # Rasmiy shkala: T = 50 + 10·(θ−μ)/σ. `t_guruh` — o'sha payt guruhda
    # nechta yakunlangan urinish bo'lgani: T shundan hisoblangan va
    # guruh o'sgani sayin aniqlashadi.
    t_ball: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    t_guruh: Mapped[int] = mapped_column(Integer, default=0)

    # Yuborilgan vaqt ogohlantirishlari: "30,10,5". Bazada saqlanadi —
    # bot qayta ishga tushsa ogohlantirish takrorlanmasin.
    warned: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)

    is_finished: Mapped[bool] = mapped_column(Boolean, default=False)
    timed_out: Mapped[bool] = mapped_column(Boolean, default=False)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    total_seconds: Mapped[int] = mapped_column(Integer, default=0)
    ai_feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)


class MockAnswer(Base):
    """Bitta pozitsiyaga berilgan javob.

    Javob berilmagan pozitsiya uchun satr YOZILMAYDI yoki `answer_raw`
    bo'sh bo'ladi — "javobsiz" holati "noto'g'ri" bilan aralashmasin.
    """
    __tablename__ = "mock_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("mock_attempts.id"), index=True)
    slot_no: Mapped[int] = mapped_column(Integer, index=True)
    part: Mapped[str] = mapped_column(String(2), default="")     # "" | "a" | "b"

    answer_raw: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    ball_earned: Mapped[float] = mapped_column(Float, default=0.0)
    seconds: Mapped[int] = mapped_column(Integer, default=0)
    flagged: Mapped[bool] = mapped_column(Boolean, default=False)
    answered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
