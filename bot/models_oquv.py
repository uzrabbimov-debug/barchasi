# -*- coding: utf-8 -*-
"""O'qitish dvigateli — mahorat (skill) darajasidagi modellar.

NEGA ALOHIDA FAYL. `bot/database.py` 935 satr va u mavzu darajasidagi
eski siklni saqlaydi (`UserTopicProgress`). Bu yerdagi jadvallar
ULARNING USTIGA qo'shiladi, hech narsani almashtirmaydi:

    UserTopicProgress   bitta mavzu = bitta foiz
    UserSkillMastery    bitta MAHORAT = ball + ishonch + holat

    tests.is_correct    «to'g'ri / xato»
    AttemptError        xato NEGA bo'lgani (12 toifa) va nima qilish kerak

    Lesson (video)      butun mavzuga bitta uzun video
    LessonBlock         2-5 daqiqalik mikro bloklar

TAKSONOMIYA TAKRORLANMAYDI. Mahorat uchun yangi jadval OCHILMADI:
mavjud `method_types` (Bo'lim → Mavzu → Qism mavzu → Usul turi) aynan
shu daraja va u kengaytirildi (`competency`, `is_calculation`,
`needs_image`). Ya'ni `skill_id` hamma joyda `method_types.id`.

Ko'chirma: `migrations/oquv_dvigatel_20260909.py`.
"""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (Boolean, DateTime, Float, ForeignKey, Integer, JSON,
                        String, Text, UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column

from bot.database import Base

# ─────────────────────── mahorat holatlari ───────────────────────

TEKSHIRILMAGAN = "unknown"
BILMAYDI = "zero"
QISMAN = "partial"
OZLASHTIRGAN = "mastered"

HOLAT_BELGISI = {
    TEKSHIRILMAGAN: "⚪",
    BILMAYDI: "🔴",
    QISMAN: "🟡",
    OZLASHTIRGAN: "🟢",
}

HOLAT_NOMI = {
    TEKSHIRILMAGAN: "Tekshirilmagan",
    BILMAYDI: "Bilmaydi",
    QISMAN: "Qisman biladi",
    OZLASHTIRGAN: "O'zlashtirgan",
}

# ─────────────────── kompetensiya (savol turi) ───────────────────
#
# Biologiyada «mavzuni biladi/bilmaydi» yetarli emas: bir mavzuda
# terminni bilib, jarayon ketma-ketligini bilmaslik mumkin. Shuning
# uchun har mahorat shu 17 turdan biriga tegishli
# (`method_types.competency`).

TERMIN = "termin"
TUZILISH = "tuzilish"
FUNKSIYA = "funksiya"
TUZILISH_FUNKSIYA = "tuzilish_funksiya"
JARAYON = "jarayon"
KETMA_KETLIK = "ketma_ketlik"
SABAB_OQIBAT = "sabab_oqibat"
TAQQOSLASH = "taqqoslash"
KLASSIFIKATSIYA = "klassifikatsiya"
RASM_TAHLIL = "rasm_tahlil"
JADVAL_TAHLIL = "jadval_tahlil"
GRAFIK_TAHLIL = "grafik_tahlil"
TAJRIBA = "tajriba"
GENETIK_MASALA = "genetik_masala"
HISOBLASH = "hisoblash"
INTEGRATSION = "integratsion"
QOLLASH = "qollash"

KOMPETENSIYA_NOMI = {
    TERMIN: "Termin / tushuncha",
    TUZILISH: "Tuzilish",
    FUNKSIYA: "Funksiya",
    TUZILISH_FUNKSIYA: "Tuzilish ↔ funksiya",
    JARAYON: "Jarayon",
    KETMA_KETLIK: "Jarayon ketma-ketligi",
    SABAB_OQIBAT: "Sabab → oqibat",
    TAQQOSLASH: "Taqqoslash",
    KLASSIFIKATSIYA: "Klassifikatsiya",
    RASM_TAHLIL: "Rasm / sxema tahlili",
    JADVAL_TAHLIL: "Jadval tahlili",
    GRAFIK_TAHLIL: "Grafik tahlili",
    TAJRIBA: "Tajriba tahlili",
    GENETIK_MASALA: "Genetik masala",
    HISOBLASH: "Hisoblash",
    INTEGRATSION: "Integratsion savol",
    QOLLASH: "Real vaziyatga qo'llash",
}

# Rasmsiz berib bo'lmaydigan kompetensiyalar
RASM_SHART = (RASM_TAHLIL, JADVAL_TAHLIL, GRAFIK_TAHLIL)

# Hisoblash talab qiladigan kompetensiyalar
HISOB_KOMPETENSIYA = (HISOBLASH, GENETIK_MASALA)

# ───────────────────────── xato toifalari ─────────────────────────

BILIM_BOSHLIGI = "knowledge_gap"
TERMIN_ARALASHUVI = "term_confusion"
TUZILISH_FUNKSIYA_XATO = "structure_function"
KETMA_KETLIK_XATO = "sequence_error"
SABAB_OQIBAT_XATO = "cause_effect"
KLASSIFIKATSIYA_XATO = "classification"
RASM_XATO = "image_error"
HISOB_XATO = "calculation"
GENETIKA_USUL_XATO = "genetics_method"
ETIBORSIZLIK = "careless"
VAQT_XATO = "time"
ANIQLANMAGAN = "unknown"

XATO_NOMI = {
    BILIM_BOSHLIGI: "Tushunchani bilmaydi",
    TERMIN_ARALASHUVI: "Terminlarni aralashtirdi",
    TUZILISH_FUNKSIYA_XATO: "Tuzilish/funksiyani aralashtirdi",
    KETMA_KETLIK_XATO: "Jarayon ketma-ketligi xato",
    SABAB_OQIBAT_XATO: "Sabab-oqibat xato",
    KLASSIFIKATSIYA_XATO: "Klassifikatsiya xato",
    RASM_XATO: "Rasm/sxemani noto'g'ri tushundi",
    HISOB_XATO: "Hisoblash xatosi",
    GENETIKA_USUL_XATO: "Genetika usuli xato",
    ETIBORSIZLIK: "E'tiborsizlik",
    VAQT_XATO: "Vaqt yetmadi",
    ANIQLANMAGAN: "Aniqlanmagan",
}

# ───────────────────────── dars bloklari ─────────────────────────

BLOK_TURLARI = (
    "TITLE", "INTRO", "KEY_TERM", "TEXT", "IMAGE", "DIAGRAM",
    "STRUCTURE_FUNCTION", "PROCESS", "SEQUENCE", "COMPARISON", "TABLE",
    "FORMULA", "CALCULATION", "EXAMPLE", "COMMON_ERROR", "MICRO_QUIZ",
    "SUMMARY", "FLASHCARD", "APPLICATION",
)


# ══════════════════════════ jadvallar ══════════════════════════


class UserSkillMastery(Base):
    """O'quvchining bitta mahorat bo'yicha holati.

    `skill_id` = `method_types.id`. Mavzu darajasidagi
    `UserTopicProgress` o'chirilmaydi — u eski oqim uchun ishlashda
    davom etadi, bu jadval undan MAYDAROQ darajani o'lchaydi.
    """
    __tablename__ = "user_skill_mastery"
    __table_args__ = (UniqueConstraint("user_id", "skill_id", name="uq_usm_user_skill"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), index=True)
    skill_id: Mapped[int] = mapped_column(ForeignKey("method_types.id"), index=True)

    # 0..100 — `bot/services/oquv/mahorat.py` hisoblaydi
    mastery_score: Mapped[float] = mapped_column(Float, default=0.0)
    # 0..1 — nechta va qanchalik ishonchli dalil borligi.
    # Yechim ko'rilgan urinish ishonchni pasaytiradi.
    confidence: Mapped[float] = mapped_column(Float, default=0.0)
    state: Mapped[str] = mapped_column(String(16), default=TEKSHIRILMAGAN, index=True)

    urinish: Mapped[int] = mapped_column(Integer, default=0)
    togri: Mapped[int] = mapped_column(Integer, default=0)
    yechim_korilgan: Mapped[int] = mapped_column(Integer, default=0)
    ketma_ket_togri: Mapped[int] = mapped_column(Integer, default=0)

    last_attempt_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    # Spaced repetition: keyingi tekshiruv sanasi va bosqichi
    next_review_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, index=True)
    review_bosqich: Mapped[int] = mapped_column(Integer, default=0)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SkillPrerequisite(Base):
    """Mahoratlar orasidagi bog'liqlik grafi.

    «Genetik masalada xato» ning asl sababi «gameta tuzishni
    bilmaslik» bo'lishi mumkin. Shu graf orqali tizim o'quvchini
    aynan o'sha asosga qaytaradi.
    """
    __tablename__ = "skill_prerequisites"
    __table_args__ = (
        UniqueConstraint("skill_id", "prerequisite_skill_id", name="uq_sp_pair"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    skill_id: Mapped[int] = mapped_column(ForeignKey("method_types.id"), index=True)
    prerequisite_skill_id: Mapped[int] = mapped_column(
        ForeignKey("method_types.id"), index=True)
    # 1..5 — qanchalik majburiy asos (5 = ususiz keyingisi mumkin emas)
    importance: Mapped[int] = mapped_column(Integer, default=3)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class LessonBlock(Base):
    """Darsning bitta mikro bloki — 1 ekran = 1 fikr.

    Mavjud `lessons` jadvali bitta uzun videoni saqlaydi va uni
    bloklarga bo'la olmaydi. Bu jadval o'sha darsning ICHIGA
    joylashadi (`lesson_id`) yoki to'g'ridan-to'g'ri mahoratga
    bog'lanadi (video hali yo'q bo'lsa — o'quvchi bloklanmasin).
    """
    __tablename__ = "lesson_blocks"

    id: Mapped[int] = mapped_column(primary_key=True)
    lesson_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("lessons.id"), nullable=True, index=True)
    topic_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("topics.id"), nullable=True, index=True)
    subtopic_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("subtopics.id"), nullable=True, index=True)
    skill_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("method_types.id"), nullable=True, index=True)

    kind: Mapped[str] = mapped_column(String(24), index=True)   # BLOK_TURLARI
    order: Mapped[int] = mapped_column(Integer, default=0)
    title: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    body: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # IMAGE/DIAGRAM bloklari uchun
    image_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("learning_images.id"), nullable=True)
    # MICRO_QUIZ bloki uchun — bank savoliga havola
    test_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("tests.id"), nullable=True)
    # taxminiy o'qish vaqti (soniya) — «bugungi reja» shuni yig'adi
    davomiylik: Mapped[int] = mapped_column(Integer, default=60)

    manba: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class LearningImage(Base):
    """Rasm/sxema va uning MANBASI.

    Biologiya rasmsiz o'qitilmaydi, lekin rasm manbasi yo'qolsa
    savolni ham, darsni ham qayta tekshirib bo'lmaydi. Shuning uchun
    asl fayl yo'li va manba ma'lumoti majburiy saqlanadi.

    DIQQAT: `labels` — rasmda nima belgilangani (oldindan INSON
    tekshirgan). AI rasmni «taxmin qilib» tahlil qilmaydi: bu maydon
    bo'sh bo'lsa, rasmli savol generatsiyasi umuman ishlamaydi.
    """
    __tablename__ = "learning_images"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), index=True)
    topic_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("topics.id"), nullable=True, index=True)
    subtopic_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("subtopics.id"), nullable=True)
    skill_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("method_types.id"), nullable=True, index=True)

    path: Mapped[str] = mapped_column(String(512))          # repo ichidagi yo'l
    tg_file_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    caption: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    labels: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    manba: Mapped[str] = mapped_column(String(256))          # kitob/bet — majburiy
    huquq: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    tekshirgan: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AttemptError(Base):
    """Xato NEGA bo'lgani va keyin nima qilingani.

    «Noto'g'ri» degan bitta bit o'quvchiga hech narsa o'rgatmaydi.
    Toifa qoidaga asoslanib aniqlanadi (`xato_tasnifi.py`), AI faqat
    yordamchi — uning hukmi `ai_taklif` da alohida turadi va
    interventionni O'ZI belgilamaydi.
    """
    __tablename__ = "attempt_errors"

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("test_attempts.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), index=True)
    skill_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("method_types.id"), nullable=True, index=True)

    category: Mapped[str] = mapped_column(String(24), index=True)
    ai_taklif: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)
    intervention: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)
    bajarildi: Mapped[bool] = mapped_column(Boolean, default=False)
    izoh: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True)


class Flashcard(Base):
    """Termin/olim/organ/bosqich kartochkasi.

    Manba majburiy: kartochka ham savol kabi REAL materialdan olinadi.
    """
    __tablename__ = "flashcards"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), index=True)
    topic_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("topics.id"), nullable=True, index=True)
    subtopic_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("subtopics.id"), nullable=True)
    skill_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("method_types.id"), nullable=True, index=True)

    front: Mapped[str] = mapped_column(Text)
    back: Mapped[str] = mapped_column(Text)
    difficulty: Mapped[int] = mapped_column(Integer, default=2)   # 1..5
    manba: Mapped[str] = mapped_column(String(256))
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class FlashcardReview(Base):
    """Kartochka takrori — SM-2 uslubidagi soddalashtirilgan interval."""
    __tablename__ = "flashcard_reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    flashcard_id: Mapped[int] = mapped_column(ForeignKey("flashcards.id"), index=True)
    # 0 = bilmadim, 1 = qiyin, 2 = bildim
    rating: Mapped[int] = mapped_column(Integer)
    bosqich: Mapped[int] = mapped_column(Integer, default=0)
    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True)
    next_review_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, index=True)


class DiagnosticRun(Base):
    """Adaptiv tashxis sessiyasi.

    «Har mavzudan bitta savol» modeli biologiyada 100+ savolga
    aylanadi va o'quvchi tashlab ketadi. Bu yerda uch bosqich
    (bo'lim → mavzu → mahorat) va faqat ZAIF joyda chuqurlashuv
    saqlanadi.
    """
    __tablename__ = "diagnostic_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), index=True)
    bosqich: Mapped[str] = mapped_column(String(16), default="bolim")  # bolim/mavzu/mahorat
    holat: Mapped[str] = mapped_column(String(16), default="ochiq", index=True)  # ochiq/tugadi
    # {"savollar": [test_id...], "javoblar": {...}, "navbat": [...]}
    holat_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    natija_json: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class StudySession(Base):
    """Bitta o'qish sessiyasi — «bugungi dars».

    Sessiya YOPILADI: o'quvchi «Bugunga yetarli» bossa progress
    saqlanadi va u qayerda to'xtagani eslab qolinadi. Zeriktirmaslik
    qoidalari (format almashinuvi, charchoq) shu qatordagi
    hisoblagichlarga qarab ishlaydi.
    """
    __tablename__ = "study_sessions"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), index=True)

    # Reja tuzilganda muzlatiladi: [{"kind": "...", "skill_id": .., "davomiylik": ..}]
    reja_json: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)
    qadam: Mapped[int] = mapped_column(Integer, default=0)

    savol_soni: Mapped[int] = mapped_column(Integer, default=0)
    togri_soni: Mapped[int] = mapped_column(Integer, default=0)
    ketma_ket_xato: Mapped[int] = mapped_column(Integer, default=0)
    oxirgi_kompetensiya: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    bir_xil_ketma_ket: Mapped[int] = mapped_column(Integer, default=0)

    # Sessiya boshidagi va oxiridagi fan foizi — «41% → 48%» uchun
    boshlangich_foiz: Mapped[float] = mapped_column(Float, default=0.0)

    holat: Mapped[str] = mapped_column(String(16), default="ochiq", index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


# ───────────────────── o'quvchi xabari (10-band) ─────────────────────
#
# Ikki tur xabar, BITTA jadval:
#
#     XATO_XABARI   ⚠️ «Savolda xato» — savolning o'zida nuqson
#     FIKR_XABARI   💬 «Fikr bildirish» — erkin izoh
#
# NEGA JADVAL KERAK. Ilgari «savolda xato» tugmasi bosilganda xabar
# faqat adminlarga TELEGRAM XABARI bo'lib ketardi. U navbat emas:
# o'qilmagan xabar chatda ko'milib qolardi, kim nimani ko'rib
# chiqqani bilinmasdi, bir savol haqida o'n kishi yozganini esa
# hech kim sanamasdi. Endi xabar bazada, holati bilan turadi —
# mutaxassis uni ro'yxat sifatida ko'radi va yopadi.
#
# `TestReview` bilan aralashtirilmaydi: u MUTAXASSIS qarorining
# tarixi (kim tasdiqladi/rad etdi), bu esa O'QUVCHI signali.

XATO_XABARI = "xato"
FIKR_XABARI = "fikr"

XABAR_OCHIQ = "ochiq"
XABAR_KORILDI = "korildi"
XABAR_YOPILDI = "yopildi"


class QuestionReport(Base):
    """O'quvchining savol haqidagi xabari — moderator navbati.

    Maydonlar 10-band talabi bo'yicha: `question_id`, `user_id`,
    `subject`, `topic`, `reason`, `timestamp`. Fan va mavzu xabar
    yozilgan PAYTDA yozib olinadi: savol keyin boshqa mavzuga
    ko'chirilsa ham signal qaysi kontekstda kelganini yo'qotmaymiz.
    """
    __tablename__ = "question_reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(8), default=XATO_XABARI,
                                      index=True)

    test_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True,
                                                   index=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True)
    subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True,
                                                      index=True)
    topic_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True,
                                                    index=True)

    # `reason` — qisqa sabab kodi yoki o'quvchi yozgan matn boshi.
    reason: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    status: Mapped[str] = mapped_column(String(16), default=XABAR_OCHIQ,
                                        index=True)
    handled_by: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    handled_at: Mapped[Optional[datetime]] = mapped_column(DateTime,
                                                           nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime,
                                                 default=datetime.utcnow,
                                                 index=True)
