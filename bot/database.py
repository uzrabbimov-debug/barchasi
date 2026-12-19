from datetime import datetime
from typing import AsyncGenerator, Optional
from sqlalchemy import (
    BigInteger, String, Integer, Float, Boolean, DateTime, ForeignKey, Text, JSON, select
)
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from bot.config import settings
from sqlalchemy.exc import IntegrityError


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    tg_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, index=True)
    tg_username: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    role: Mapped[str] = mapped_column(String(20), default="free")  # free/premium/admin
    # Video admin qaysi fanga biriktirilgani (faqat `video` roli uchun).
    # Bo'sh bo'lsa — cheklovsiz.
    role_subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    locale: Mapped[str] = mapped_column(String(10), default="uz_lat")
    goal: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    level: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)  # A1/A2/B1/B2/C1

    premium_until: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    # Obuna QAYSI FANGA ochilgani. Bo'sh bo'lsa — hamma fanga (eski
    # obunalar va to'liq tarif shunday). Admin obuna berganda o'zi
    # turgan fan yoziladi (05.09.2026 qarori).
    premium_subject_id: Mapped[Optional[int]] = mapped_column(Integer,
                                                              nullable=True)

    xp: Mapped[int] = mapped_column(Integer, default=0, index=True)
    streak_days: Mapped[int] = mapped_column(Integer, default=0)
    last_streak_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    total_tests: Mapped[int] = mapped_column(Integer, default=0)
    correct_tests: Mapped[int] = mapped_column(Integer, default=0)
    daily_test_count: Mapped[int] = mapped_column(Integer, default=0)
    daily_test_reset_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Daraja aniqlash (diagnostika) — bepul foydalanuvchiga haftada 1 marta
    last_placement_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    placement_level: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    placement_percent: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # Oxirgi diagnostikada aniqlangan zaif mavzular (nomlar ro'yxati)
    placement_weak: Mapped[Optional[list]] = mapped_column(JSON, nullable=True)

    age: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    region: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    referrer_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)

    # Joriy tanlangan fan (default: matematika)
    current_subject_id: Mapped[int] = mapped_column(Integer, default=1)
    # Fanni O'ZI tanladimi. `current_subject_id` buni ayta olmaydi:
    # uning sukut qiymati 1 (matematika), ya'ni «tanlagan» bilan
    # «hech qachon so'ralmagan» bir xil ko'rinadi.
    fan_tanlandi: Mapped[bool] = mapped_column(Boolean, default=False)

    onboarded: Mapped[bool] = mapped_column(Boolean, default=False)
    last_active_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Subject(Base):
    """Fan (matematika, ingliz tili, fizika va h.k.). Hozircha faqat matematika faol."""
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)  # math, english, physics
    name_uz_lat: Mapped[str] = mapped_column(String(128))
    name_uz_cyr: Mapped[str] = mapped_column(String(128))
    icon: Mapped[str] = mapped_column(String(8), default="📚")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    name_uz_lat: Mapped[str] = mapped_column(String(128))
    name_uz_cyr: Mapped[str] = mapped_column(String(128))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    icon: Mapped[str] = mapped_column(String(8), default="📚")
    order: Mapped[int] = mapped_column(Integer, default=0)   # fan bo'ylab umumiy tartib (1..N)
    target_goal: Mapped[str] = mapped_column(String(20), default="both")  # sertifikat/dtm/both
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), default=1)

    # Blok (bo'lim) — o'quv dasturi tuzilmasi: "Sonlar va arifmetika" kabi
    section_no: Mapped[int] = mapped_column(Integer, default=0, index=True)
    section: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)


class Subtopic(Base):
    """Qism mavzu — o'quv dasturining eng mayda birligi.

    Tuzilma: Bo'lim (Topic.section) → Mavzu (Topic) → Qism mavzu (Subtopic).
    Misol turlari (kanonik shablon + ishlangan misol) aynan shu darajaga bog'lanadi.
    """
    __tablename__ = "subtopics"

    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), index=True)
    name: Mapped[str] = mapped_column(String(256))
    order: Mapped[int] = mapped_column(Integer, default=0)
    # Manba faylidagi ID (misol turlarini bog'lash uchun)
    source_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    # Qism-mavzu nazariyasi — bir marta yozilib, keshlanadi
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class MethodType(Base):
    """Usul nomi / misol turi — o'quv dasturining eng aniq birligi (2140 ta).

    Tuzilma: Bo'lim → Mavzu (Topic) → Qism mavzu (Subtopic) → Usul turi (MethodType).
    Excel "Misol turlari" varag'idan olinadi. Mutaxassis aynan shu darajaga video yuklaydi:
    tugma bosilganda kanonik shablon asosida AI yangi misol generatsiya qiladi.
    """
    __tablename__ = "method_types"

    id: Mapped[int] = mapped_column(primary_key=True)
    subtopic_id: Mapped[int] = mapped_column(ForeignKey("subtopics.id"), index=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), index=True)
    section_no: Mapped[int] = mapped_column(Integer, default=0, index=True)
    name: Mapped[str] = mapped_column(String(300))              # Usul nomi (misol turi)
    canonical_template: Mapped[Optional[str]] = mapped_column(Text, nullable=True)   # Kanonik shablon
    sample_solved: Mapped[Optional[str]] = mapped_column(Text, nullable=True)        # Namunaviy ishlangan misol
    difficulty: Mapped[Optional[str]] = mapped_column(String(24), nullable=True)     # Qiyinlik: "O'rta (3/5)"
    frequency: Mapped[Optional[str]] = mapped_column(String(48), nullable=True)      # Chastota
    order: Mapped[int] = mapped_column(Integer, default=0)
    source_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)  # Excel T/r
    # Mutaxassis nomni qo'lda tahrirlagan bo'lsa — seed uni qayta yozmaydi
    name_locked: Mapped[bool] = mapped_column(Boolean, default=False)

    # ── Mahorat metadatasi (o'qitish dvigateli) ──
    #
    # `method_types` biologiyada MAHORAT (skill) sifatida ishlaydi:
    # aynan shu daraja «Genotip/fenotip nisbatini aniqlash» kabi
    # bilim birligiga to'g'ri keladi. Parallel `skills` jadvali
    # ochilmadi — batafsil izoh `bot/models_oquv.py` da.
    #
    # `competency` — 17 turdan biri (`models_oquv.KOMPETENSIYA_NOMI`).
    # NULL bo'lsa savol tanlash va xato tasnifi umumiy qoidaga
    # tushadi: eski fanlarda hech narsa buzilmaydi.
    competency: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    is_calculation: Mapped[bool] = mapped_column(Boolean, default=False)
    needs_image: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# Ochiq savolda `tests.correct_option_id` da harf emas, shu sentinel
# turadi. Shu tufayli `record_attempt` dagi
# `selected_option_id == test.correct_option_id` solishtiruvi ochiq
# savolda ham o'zgarishsiz ishlaydi: javob to'g'ri bo'lsa oqim
# `OCHIQ_TOGRI`, xato bo'lsa `OCHIQ_XATO` uzatadi.
# DIQQAT: `tools/qbank/bank_to_bot.py` da ayni shu qiymat takrorlangan
# (u sof sqlite skripti va `bot` paketini import qilmaydi) —
# `tests/test_ochiq_savol.py` ikkalasi bir xilligini qo'riqlaydi.
OCHIQ_TOGRI = "="
OCHIQ_XATO = "x"


class Test(Base):
    __tablename__ = "tests"

    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), index=True)
    # Savol qaysi usul turiga (misol turiga) tegishli. Mutaxassis videosi aynan shu
    # daraja bo'yicha topiladi — NULL bo'lsa savolga usulga xos video berilmaydi.
    method_type_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("method_types.id"), nullable=True, index=True
    )

    # O'qituvchi tekshiruvi: savol inson ko'zi bilan ko'rilganmi va kim
    # ko'rgani. NULL — hali tekshirilmagan (tekshiruvga shular chiqadi).
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True)
    reviewed_by: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Nazorat qarori: tasdiq / tuzatish / xato (NULL — hali ko'rilmagan).
    # `reviewed_at` ning o'zi «ko'rildi» deydi, lekin NIMA deb
    # hal qilinganini aytmaydi — «tuzatish kerak» deb belgilangan
    # savol tekshirilgan ro'yxatida turib qolardi.
    # Qaror tarixi `bot/models_sotuv.py::TestReview` da.
    review_status: Mapped[Optional[str]] = mapped_column(
        String(16), nullable=True)
    review_reason: Mapped[Optional[str]] = mapped_column(
        String(24), nullable=True)

    question_text: Mapped[str] = mapped_column(Text)
    options: Mapped[list] = mapped_column(JSON)  # [{"id":"A","text":"..."}]
    correct_option_id: Mapped[str] = mapped_column(String(2))
    explanation: Mapped[str] = mapped_column(Text)

    # Savol turi: 'mcq' — variantli, 'ochiq' — javob matn bilan yoziladi.
    # Ochiq savolda `options` bo'sh, javob kaliti esa `open_answer` da:
    # `correct_option_id` atigi 2 belgi va javob matnini sig'dirmaydi.
    # Unda harf o'rniga sentinel turadi (`journey.OCHIQ_TOGRI`), shunda
    # `record_attempt` ning `selected == correct_option_id` solishtiruvi
    # ochiq savolda ham o'zgarishsiz ishlaydi.
    answer_kind: Mapped[str] = mapped_column(
        String(8), default="mcq", server_default="mcq")
    open_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Oldindan xelatex bilan tayyorlangan savol rasmi (loyiha ildiziga
    # nisbatan yo'l). Bor bo'lsa bot Pillow kartasi o'rniga SHU rasmni
    # yuboradi: kartada TikZ chizma va mavzuga xos makrolar chiqmaydi
    # (`\yad{4}{2}{He}` kartada jimgina `yad42He` bo'lardi).
    # Fayl topilmasa oddiy karta chiziladi — savol baribir ko'rinadi.
    image_path: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)

    difficulty: Mapped[float] = mapped_column(Float, default=0.0)
    source: Mapped[str] = mapped_column(String(32), default="admin")
    is_premium_only: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=False)

    total_attempts: Mapped[int] = mapped_column(Integer, default=0)
    correct_attempts: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class TestAttempt(Base):
    __tablename__ = "test_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    test_id: Mapped[int] = mapped_column(ForeignKey("tests.id"), index=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), index=True)

    selected_option_id: Mapped[Optional[str]] = mapped_column(String(2))
    is_correct: Mapped[bool] = mapped_column(Boolean)
    time_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # Yechim ko'rilgandan keyin belgilangan javob: foizga ham, ZehnCoin ga ham
    # qo'shilmaydi va «o'zlashtirildi» deb hisoblanmaydi.
    solution_used: Mapped[bool] = mapped_column(Boolean, default=False)

    attempted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)


class UserTopicProgress(Base):
    __tablename__ = "user_topic_progress"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), primary_key=True)

    total_attempts: Mapped[int] = mapped_column(Integer, default=0)
    correct_attempts: Mapped[int] = mapped_column(Integer, default=0)
    accuracy_percent: Mapped[int] = mapped_column(Integer, default=0)
    last_attempt_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Adaptiv sikl holati
    main_video_watched: Mapped[bool] = mapped_column(Boolean, default=False)
    # Nazariya (PDF qo'llanma, qism darsi yoki matnli dars) ochilganmi.
    # Test tugmasi shu belgiga qarab ochiladi: talab (06.09.2026) —
    # «o'quvchi mavzu bilan tanishib chiqdi, videoni ko'rdi,
    # qo'llanmani ham o'qib chiqdi; KEYIN o'sha mavzuning testi
    # chiqsin». Tayyorgarliksiz testga kirish mavzuni «bilinmadi»
    # qilib qo'yardi va o'quvchi sababini bilmasdi.
    nazariya_korildi: Mapped[bool] = mapped_column(Boolean, default=False)
    mastered: Mapped[bool] = mapped_column(Boolean, default=False)  # ≥80% olib o'zlashtirdi
    consecutive_fails: Mapped[int] = mapped_column(Integer, default=0)  # mentor eskalatsiyasi uchun

    # ── Takror tekshiruvi (unutishga qarshi) ──
    #
    # Mavzu o'zlashtirilgach u ilgari BOSHQA HECH QACHON qaytmasdi:
    # sentabrda o'rganilgan mavzu mart imtihonida esdan chiqadi va
    # tizim buni sezmaydi. Endi 7 → 30 → 90 kundan keyin qisqa
    # tekshiruv beriladi.
    #
    # `takror_sanasi` — keyingi tekshiruv qachon ochilishi;
    # `takror_bosqichi` — 0/1/2/3 (3 = uch bosqich ham o'tildi).
    takror_sanasi: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, index=True)
    takror_bosqichi: Mapped[int] = mapped_column(Integer, default=0)


class MentorAlert(Base):
    """O'quvchi bir mavzuda bir necha marta yiqilganda — mentor/adminga qo'ng'iroq ro'yxati."""
    __tablename__ = "mentor_alerts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), index=True)
    fails_count: Mapped[int] = mapped_column(Integer, default=0)
    last_score_percent: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(16), default="open", index=True)  # open/resolved
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    package_code: Mapped[str] = mapped_column(String(32))
    amount_uzs: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(String(32), default="pending_payment", index=True)

    receipt_file_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    payment_method: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    verified_by: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    activated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Sotuv(Base):
    """Fanni sotib olgan odam — sotuv admini yozib boradi.

    NEGA `Payment` EMAS. `Payment.user_id` majburiy va `users` ga
    bog'langan. Sotuv esa botdan TASHQARIDA bo'ladi: admin ism,
    telefon va summani yozadi, o'sha odamning Telegram hisobi
    hali yo'q bo'lishi mumkin. Ikkalasini bitta jadvalga tiqish
    `user_id` ni ixtiyoriy qilishni talab qilardi va to'lov
    hisobotini buzardi.

    Obuna bu yerda OCHILMAYDI (05.09.2026 qarori): ism va telefondan
    Telegram hisobini ishonchli topib bo'lmaydi. Ro'yxat yig'iladi,
    obunani admin `/ber` bilan ochadi.
    """

    __tablename__ = "sotuvlar"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(Integer, index=True)

    ism: Mapped[str] = mapped_column(String(128))
    telefon: Mapped[str] = mapped_column(String(32), index=True)
    summa: Mapped[int] = mapped_column(BigInteger, default=0)
    izoh: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Kim yozgani — hisobotda «kim sotdi» ko'rinsin.
    yozgan_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime,
                                                 default=datetime.utcnow,
                                                 index=True)


class AiChat(Base):
    __tablename__ = "ai_chats"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    role: Mapped[str] = mapped_column(String(16))  # user/assistant
    content: Mapped[str] = mapped_column(Text)
    tokens_in: Mapped[int] = mapped_column(Integer, default=0)
    tokens_out: Mapped[int] = mapped_column(Integer, default=0)
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Lesson(Base):
    __tablename__ = "lessons"

    id: Mapped[int] = mapped_column(primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id"), index=True)
    title: Mapped[str] = mapped_column(String(256))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    video_url: Mapped[Optional[str]] = mapped_column(String(512), nullable=True)
    tg_channel_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    tg_message_id: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)

    # Adaptiv sikl uchun:
    # kind = "main"  — mavzu boshidagi katta mutaxassis videosi (test oldidan ko'riladi)
    # kind = "micro" — "Tushunmadim" bosilganda yuboriladigan kichik (shablon) video
    kind: Mapped[str] = mapped_column(String(16), default="main", index=True)
    # micro video aynan bitta savol/shablonga bog'lanishi mumkin (NULL — mavzu darajasidagi micro)
    test_id: Mapped[Optional[int]] = mapped_column(ForeignKey("tests.id"), nullable=True, index=True)
    # Yangi tuzilma: video aynan bitta usul turiga (misol turi) bog'lanadi
    method_type_id: Mapped[Optional[int]] = mapped_column(ForeignKey("method_types.id"), nullable=True, index=True)
    # Asosiy daraja: video qism mavzuga biriktiriladi. Mutaxassis qism
    # mavzuni bosib videoni shu yerga yuklaydi; usul turi darajasi
    # (`method_type_id`) ixtiyoriy aniqlashtirish bo'lib qoladi.
    subtopic_id: Mapped[Optional[int]] = mapped_column(ForeignKey("subtopics.id"), nullable=True, index=True)
    # Mutaxassis video yuklaganda tasdiqlagan qiyinlik darajasi (1..5)
    difficulty_level: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    # Kompozit misol ID: "Bo'lim-Mavzu-Qism-Usul-misol" (masalan "1-2-1-3-4")
    example_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    # Video bilan bog'liq generatsiya qilingan (yoki tahrirlangan) misol matni + javobi
    example_question: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    example_answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # Admin videoni to'g'ridan-to'g'ri botga yuborsa — file_id shu yerda saqlanadi (copy_message shart emas)
    tg_file_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)

    # ── YouTube nusxasi ──
    #
    # Telegram nusxasi (`tg_file_id`) ZAXIRA bo'lib QOLADI: YouTube
    # tushsa yoki kanal bloklansa bot o'shani beradi va dars
    # yo'qolmaydi (talab, 06.09.2026).
    #
    # `youtube_holat`:
    #   NULL / "navbatda" — hali yuklanmagan
    #   "yuklandi"        — `youtube_id` bor
    #   "katta"           — 20 MB dan katta: Telegram Bot API uni
    #                       YUKLAB BERMAYDI, ya'ni bot faylni ololmaydi
    #   "xato"            — urinildi, bo'lmadi (`youtube_xato` da sabab)
    youtube_id: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    youtube_holat: Mapped[Optional[str]] = mapped_column(String(16), nullable=True, index=True)
    youtube_urinish: Mapped[int] = mapped_column(Integer, default=0)
    youtube_xato: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    # YouTube'ga KETGAN payt. Kunlik kvota shu bo'yicha sanaladi:
    # `created_at` darsning bazaga qo'shilgan sanasi bo'lib, eski
    # videolarni ko'chirganda kvota hisobini butunlay buzardi.
    youtube_sana: Mapped[Optional[datetime]] = mapped_column(
        DateTime, nullable=True, index=True)

    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    promocode: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    required_role: Mapped[str] = mapped_column(String(20), default="free")
    order: Mapped[int] = mapped_column(Integer, default=0)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Badge(Base):
    __tablename__ = "badges"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True)
    name: Mapped[str] = mapped_column(String(128))
    description: Mapped[str] = mapped_column(Text)
    icon: Mapped[str] = mapped_column(String(8))
    xp_reward: Mapped[int] = mapped_column(Integer, default=0)


class UserBadge(Base):
    __tablename__ = "user_badges"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    badge_id: Mapped[int] = mapped_column(ForeignKey("badges.id"), primary_key=True)
    awarded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


# =====================================================================
# PROMOCODE SYSTEM (maxfiy kanal + 20 ta AI test + 80% lock)
# =====================================================================

class Promocode(Base):
    __tablename__ = "promocodes"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(256))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Qaysi kanal a'zolari kira oladi (@username yoki -100... id)
    required_channel: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)

    # 80% — o'tkazish chegarasi
    pass_threshold_percent: Mapped[int] = mapped_column(Integer, default=80)

    # Misol test (admin yuborgan)
    example_test_json: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # YANGI: asosiy bazaga link (mode = "linked")
    # NULL bo'lsa — promocode_tests jadvalidan ishlatadi (eski AI gen rejim)
    linked_subject_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    linked_topic_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    linked_test_count: Mapped[int] = mapped_column(Integer, default=20)  # nechta test sessiyada

    # Statistika
    total_attempts: Mapped[int] = mapped_column(Integer, default=0)
    total_passed: Mapped[int] = mapped_column(Integer, default=0)

    created_by_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PromocodeTest(Base):
    """Promokod uchun saqlangan AI testlari (admin tasdiqlangan)."""
    __tablename__ = "promocode_tests"

    id: Mapped[int] = mapped_column(primary_key=True)
    promocode_id: Mapped[int] = mapped_column(ForeignKey("promocodes.id"), index=True)

    question_text: Mapped[str] = mapped_column(Text)
    options: Mapped[list] = mapped_column(JSON)
    correct_option_id: Mapped[str] = mapped_column(String(2))
    explanation: Mapped[str] = mapped_column(Text)
    difficulty: Mapped[float] = mapped_column(Float, default=0.0)

    order: Mapped[int] = mapped_column(Integer, default=0)
    is_ai_generated: Mapped[bool] = mapped_column(Boolean, default=True)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class PromocodeAttempt(Base):
    """User'ning promokod test sessiyasi."""
    __tablename__ = "promocode_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    promocode_id: Mapped[int] = mapped_column(ForeignKey("promocodes.id"), index=True)

    current_index: Mapped[int] = mapped_column(Integer, default=0)
    correct_count: Mapped[int] = mapped_column(Integer, default=0)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)

    # Linked mode: asosiy bazadan tanlangan test IDlari (JSON list)
    selected_test_ids: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    score_percent: Mapped[int] = mapped_column(Integer, default=0)
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_finished: Mapped[bool] = mapped_column(Boolean, default=False)

    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)


class PromocodeAnswer(Base):
    __tablename__ = "promocode_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    attempt_id: Mapped[int] = mapped_column(ForeignKey("promocode_attempts.id"), index=True)
    promocode_test_id: Mapped[int] = mapped_column(ForeignKey("promocode_tests.id"))

    selected_option_id: Mapped[Optional[str]] = mapped_column(String(2), nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)
    answered_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class UserUnlockedStage(Base):
    """User 80%+ olgan promokodlar — keyingi bosqichga ruxsat."""
    __tablename__ = "user_unlocked_stages"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    promocode_id: Mapped[int] = mapped_column(ForeignKey("promocodes.id"), primary_key=True)
    unlocked_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ParentLink(Base):
    """Ota-ona ↔ bola bog'lanishi (verifikatsiyalangan)."""
    __tablename__ = "parent_links"

    id: Mapped[int] = mapped_column(primary_key=True)
    parent_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    child_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    relationship: Mapped[str] = mapped_column(String(32), default="parent")  # ona/ota/qarindosh
    parent_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Maxfiylik nazorati
    can_see_progress: Mapped[bool] = mapped_column(Boolean, default=True)
    can_see_payments: Mapped[bool] = mapped_column(Boolean, default=True)
    weekly_report_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    daily_summary_enabled: Mapped[bool] = mapped_column(Boolean, default=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    verified_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class ParentLinkCode(Base):
    """6-raqamli bog'lanish kodi (15 daqiqa amal qiladi)."""
    __tablename__ = "parent_link_codes"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(8), unique=True, index=True)
    child_user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)

    expires_at: Mapped[datetime] = mapped_column(DateTime)
    used_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    used_by_parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("users.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SpeakingPhrase(Base):
    """Karaoke speaking — bot yuboradigan matn/so'z."""
    __tablename__ = "speaking_phrases"

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id"), default=1)
    text: Mapped[str] = mapped_column(Text)  # English/Uzbek matn
    language: Mapped[str] = mapped_column(String(8), default="en")  # en/uz
    level: Mapped[str] = mapped_column(String(8), default="A1")  # A1, A2, B1, B2, C1

    category: Mapped[str] = mapped_column(String(32), default="general")
    audio_file_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class SpeakingAttempt(Base):
    __tablename__ = "speaking_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    phrase_id: Mapped[int] = mapped_column(ForeignKey("speaking_phrases.id"))

    transcribed_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    score_percent: Mapped[int] = mapped_column(Integer, default=0)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    cost_usd: Mapped[float] = mapped_column(Float, default=0.0)
    attempted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Referral(Base):
    """Sodda referal — ZehnCoin rewards only."""
    __tablename__ = "referrals"

    id: Mapped[int] = mapped_column(primary_key=True)
    referrer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    referred_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)

    referred_paid: Mapped[bool] = mapped_column(Boolean, default=False)
    referrer_xp_given: Mapped[int] = mapped_column(Integer, default=0)
    bonus_days_given: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class CertificateGrant(Base):
    """
    Admin tomonidan to'g'ridan-to'g'ri berilgan ruxsat.

    Milliy Sertifikat xizmati uchun: user admin'ga offline to'laydi,
    admin user_id va promokodni belgilab ruxsat beradi.
    """
    __tablename__ = "certificate_grants"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    promocode_id: Mapped[Optional[int]] = mapped_column(ForeignKey("promocodes.id"), nullable=True)

    # Agar promocode_id NULL bo'lsa — barcha promokodlarga ruxsat (umumiy ruxsat)
    all_promocodes: Mapped[bool] = mapped_column(Boolean, default=False)

    amount_paid_uzs: Mapped[Optional[int]] = mapped_column(BigInteger, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    granted_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    granted_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False)


class QuestionBank(Base):
    """Matnli PDF (mock/kitob)lardan ajratilgan HAQIQIY savollar bankasi.

    "🎲 Misol ber" bosilganda avval shu bankdan usul turiga mos savol olinadi;
    topilmasa AI generatsiya qiladi. Javob ko'rsatishda AI yechib beradi (mutaxassis tahrirlaydi).
    """
    __tablename__ = "question_bank"

    id: Mapped[int] = mapped_column(primary_key=True)
    source: Mapped[str] = mapped_column(String(128))                # fayl nomi
    page: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # savol raqami PDFda
    stem: Mapped[str] = mapped_column(Text)                         # savol matni (qidiruv/moslash uchun)
    full_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # to'liq blok (variantlar bilan)
    difficulty_ball: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)  # "2,2 ball"
    answer: Mapped[Optional[str]] = mapped_column(Text, nullable=True)     # topilsa yoki AI yechsa
    method_type_id: Mapped[Optional[int]] = mapped_column(ForeignKey("method_types.id"), nullable=True, index=True)
    match_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # moslik darajasi
    used_count: Mapped[int] = mapped_column(Integer, default=0)      # nechта marta ko'rsatilgan
    # Manba ustuvorligi: 1 = mock/original testlar (avval), 2 = IDC kitoblar (keyin)
    priority: Mapped[int] = mapped_column(Integer, default=1, index=True)
    # IDC kitoblar uchun: kitobdan kesib olingan ORIGINAL rasm (data/idc_images ichida).
    # Rasm bo'lsa — mutaxassisga o'sha yuboriladi (matematika buzilmaydi), matn faqat moslash uchun.
    image_path: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    # Telegram'ga bir marta yuborilgach — qayta yuklamaslik uchun file_id
    tg_file_id: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class AppSetting(Base):
    """Runtime sozlamalar (key/value). .env o'zgartirmasdan botdan sozlash uchun.

    Masalan: example_channel_id — misol+javob+video yuboriladigan yopiq kanal.
    """
    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


async def get_setting(session, key: str, default: str = None):
    obj = (await session.execute(
        select(AppSetting).where(AppSetting.key == key)
    )).scalar_one_or_none()
    return obj.value if obj and obj.value is not None else default


async def set_setting(session, key: str, value: str):
    obj = (await session.execute(
        select(AppSetting).where(AppSetting.key == key)
    )).scalar_one_or_none()
    if obj:
        obj.value = value
    else:
        session.add(AppSetting(key=key, value=value))
    await session.commit()


# ----- Engine setup -----
engine = create_async_engine(settings.DATABASE_URL, echo=False, future=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


# ----- Arxivlangan testlar (01.12.2026) -----
# 9–11-sinf tarix testlari `review_status='arxiv_eski_darslik'` bilan arxivlangan
# (`migrations/tarix_9_11_arxiv.py`). Test ASOSIY obyekt bo'lgan har qanday ORM so'rovida
# (ro'yxat, ID bo'yicha olish, tasodifiy tanlash) ular ko'rinmaydi — eski tugma yoki
# havola orqali ham. Join orqali (natija, statistika) o'qish o'zgarmaydi. Admin uchun:
# `.execution_options(arxiv_korinsin=True)` yoki `migrations/tarix_9_11_arxiv.py`.
ARXIV_HOLATI = "arxiv_eski_darslik"


def _arxiv_filtri_ulash():
    from sqlalchemy import event as _ev, or_ as _or
    from sqlalchemy.orm import Session as _Session, with_loader_criteria as _wlc

    @_ev.listens_for(_Session, "do_orm_execute")
    def _arxivni_yashir(st):  # noqa: ANN001
        if not st.is_select or st.execution_options.get("arxiv_korinsin"):
            return
        try:
            asosiy = any(d.get("entity") is Test for d in st.statement.column_descriptions)
        except Exception:
            asosiy = False
        if asosiy:
            st.statement = st.statement.options(_wlc(
                Test, lambda cls: _or(cls.review_status.is_(None), cls.review_status != ARXIV_HOLATI),
                include_aliases=True))


_arxiv_filtri_ulash()


if settings.DATABASE_URL.startswith("sqlite"):
    from sqlalchemy import event as _event

    @_event.listens_for(engine.sync_engine, "connect")
    def _sqlite_pragmalar(dbapi_conn, _rec):  # noqa: ANN001
        """Har ulanishda SQLite sozlamalari.

        NEGA KERAK. Bitta `.db` faylga uchta jarayon tegadi: bot,
        mini ilova serveri va offline vositalar (import, render,
        migratsiya). Vositalar `busy_timeout=120000` qo'yadi, bot esa
        HECH NARSA qo'ymasdi — SQLite'da bu 0 degani. Ya'ni kimdir
        yozayotgan payt botning har bir so'rovi darhol
        «database is locked» bilan yiqilardi: o'quvchi tugma bosadi,
        javob kelmaydi, u esa «bot buzuq» deb o'ylaydi.

        `busy_timeout` 15 soniya: vositalardagi 120 soniya bu yerda
        to'g'ri kelmaydi — Telegram tugmasi ikki minut «aylanib»
        turgandan ko'ra tez xato qaytargan afzal. 15 soniya odatdagi
        yozuvni kutib olishga yetadi.

        `journal_mode=WAL` — o'quvchilar yozuvchini kutmaydi (bazada
        allaqachon WAL, bu chaqiruv uni tasdiqlaydi).
        `synchronous=NORMAL` — WAL bilan xavfsiz va sezilarli tez.
        """
        kursor = dbapi_conn.cursor()
        try:
            kursor.execute("PRAGMA journal_mode=WAL")
            kursor.execute("PRAGMA busy_timeout=15000")
            kursor.execute("PRAGMA synchronous=NORMAL")
        finally:
            kursor.close()


async def init_db() -> None:
    import os
    os.makedirs("data", exist_ok=True)
    # Sotuv/rol modellari alohida faylda — import qilinmasa
    # `create_all` ularni KO'RMAYDI va yangi bazada jadval
    # yaratilmasdi (jonli bazada ular ko'chirma bilan qo'yilgan).
    from bot import models_sotuv  # noqa: F401
    # O'qitish dvigateli modellari ham shunday: jonli bazada ular
    # `migrations/oquv_dvigatel_20260909.py` bilan qo'yilgan, yangi
    # bazada esa shu import orqali yaratiladi.
    from bot import models_oquv  # noqa: F401
    # Admin analytics v2 jadvallari (faqat qo'shimcha; SQL DEFAULT lari bor).
    from bot import models_analitika  # noqa: F401
    # Kitoblar (books, book_assets, user_book_progress, …) — faqat yangi jadvallar.
    from bot import models_kitob  # noqa: F401
    # Kunlik topshiriq (10.10.2026) — faqat yangi jadvallar.
    from bot import models_topshiriq  # noqa: F401
    # Reklama bosishlari (04.11.2026) — faqat yangi jadval `ad_clicks`.
    from bot import models_reklama  # noqa: F401
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

        # SQLite migratsiya
        from sqlalchemy import text
        # sales: chek va muddat ustunlari (10.10.2026). Faqat qo'shiladi.
        try:
            _res = await conn.execute(text("PRAGMA table_info(sales)"))
            _sc = [row[1] for row in _res.fetchall()]
            for _u, _t in (("receipt_file_id", "VARCHAR(256)"),
                           ("receipt_kind", "VARCHAR(16)"),
                           ("days", "INTEGER"),
                           ("product", "VARCHAR(16)"),
                           ("product_name", "VARCHAR(255)")):
                if _sc and _u not in _sc:
                    await conn.execute(text(f"ALTER TABLE sales ADD COLUMN {_u} {_t}"))
        except Exception:
            pass
        try:
            # subject_id mavjudligini tekshirish
            res = await conn.execute(text("PRAGMA table_info(topics)"))
            cols = [row[1] for row in res.fetchall()]
            if "subject_id" not in cols:
                await conn.execute(text("ALTER TABLE topics ADD COLUMN subject_id INTEGER DEFAULT 1"))
                await conn.execute(text("""
                    INSERT OR IGNORE INTO subjects (id, code, name_uz_lat, name_uz_cyr, icon, "order", is_active)
                    VALUES (1, 'math', 'Matematika', 'Математика', '🧮', 1, 1)
                """))
                await conn.execute(text("UPDATE topics SET subject_id = 1 WHERE subject_id IS NULL"))

            # users.current_subject_id
            res = await conn.execute(text("PRAGMA table_info(users)"))
            user_cols = [row[1] for row in res.fetchall()]
            if "current_subject_id" not in user_cols:
                await conn.execute(text("ALTER TABLE users ADD COLUMN current_subject_id INTEGER DEFAULT 1"))
                await conn.execute(text("UPDATE users SET current_subject_id = 1 WHERE current_subject_id IS NULL"))

            # users: daraja aniqlash (diagnostika) tarixi
            if "fan_tanlandi" not in user_cols:
                await conn.execute(text(
                    "ALTER TABLE users ADD COLUMN fan_tanlandi "
                    "BOOLEAN NOT NULL DEFAULT 0"))

            if "premium_subject_id" not in user_cols:
                await conn.execute(text(
                    "ALTER TABLE users ADD COLUMN premium_subject_id INTEGER"))

            if "last_placement_at" not in user_cols:
                await conn.execute(text("ALTER TABLE users ADD COLUMN last_placement_at DATETIME"))
            if "placement_level" not in user_cols:
                await conn.execute(text("ALTER TABLE users ADD COLUMN placement_level VARCHAR(32)"))
            if "placement_percent" not in user_cols:
                await conn.execute(text("ALTER TABLE users ADD COLUMN placement_percent INTEGER"))
            if "placement_weak" not in user_cols:
                await conn.execute(text("ALTER TABLE users ADD COLUMN placement_weak JSON"))

            # promocodes.linked_*
            res = await conn.execute(text("PRAGMA table_info(promocodes)"))
            promo_cols = [row[1] for row in res.fetchall()]
            if "linked_topic_id" not in promo_cols:
                await conn.execute(text("ALTER TABLE promocodes ADD COLUMN linked_subject_id INTEGER"))
                await conn.execute(text("ALTER TABLE promocodes ADD COLUMN linked_topic_id INTEGER"))
                await conn.execute(text("ALTER TABLE promocodes ADD COLUMN linked_test_count INTEGER DEFAULT 20"))

            # promocode_attempts.selected_test_ids
            res = await conn.execute(text("PRAGMA table_info(promocode_attempts)"))
            att_cols = [row[1] for row in res.fetchall()]
            if "selected_test_ids" not in att_cols:
                await conn.execute(text("ALTER TABLE promocode_attempts ADD COLUMN selected_test_ids TEXT"))

            # lessons — adaptiv sikl uchun yangi ustunlar (kind/test_id/tg_file_id)
            res = await conn.execute(text("PRAGMA table_info(lessons)"))
            lesson_cols = [row[1] for row in res.fetchall()]
            if "kind" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN kind VARCHAR(16) DEFAULT 'main'"))
            if "test_id" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN test_id INTEGER"))
            if "tg_file_id" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN tg_file_id VARCHAR(256)"))
            # YouTube nusxasi — mavjud qatorlarda NULL bo'lib qoladi,
            # ya'ni ular navbatga TUSHMAYDI. Eski videolarni ko'chirish
            # alohida ko'chirma bilan boshlanadi.
            for ustun, tur in (("youtube_id", "VARCHAR(32)"),
                               ("youtube_holat", "VARCHAR(16)"),
                               ("youtube_urinish", "INTEGER DEFAULT 0"),
                               ("youtube_xato", "TEXT"),
                               ("youtube_sana", "DATETIME")):
                if ustun not in lesson_cols:
                    await conn.execute(text(
                        "ALTER TABLE lessons ADD COLUMN %s %s" % (ustun, tur)))
            if "method_type_id" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN method_type_id INTEGER"))
            if "difficulty_level" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN difficulty_level INTEGER"))
            if "example_code" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN example_code VARCHAR(32)"))
            if "example_question" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN example_question TEXT"))
            if "example_answer" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN example_answer TEXT"))
            # Video endi qism mavzuga biriktiriladi — asosiy daraja shu
            if "subtopic_id" not in lesson_cols:
                await conn.execute(text("ALTER TABLE lessons ADD COLUMN subtopic_id INTEGER"))
                await conn.execute(text(
                    "CREATE INDEX IF NOT EXISTS ix_lessons_subtopic_id ON lessons (subtopic_id)"
                ))

            # tests.method_type_id — savolni usul turiga bog'lash (mos videoni topish uchun)
            res = await conn.execute(text("PRAGMA table_info(tests)"))
            test_cols = [row[1] for row in res.fetchall()]
            if "method_type_id" not in test_cols:
                await conn.execute(text("ALTER TABLE tests ADD COLUMN method_type_id INTEGER"))
                await conn.execute(text(
                    "CREATE INDEX IF NOT EXISTS ix_tests_method_type_id ON tests (method_type_id)"
                ))
            # Savol nazorati qarori (migrations/sotuv_rollar_20260909.py
            # ham qo'yadi — bu yerda mavjud bazalar uchun takrorlanadi,
            # ko'chirma yugurtirilmagan bo'lsa ham bot ishlab ketsin).
            if "review_status" not in test_cols:
                await conn.execute(text("ALTER TABLE tests ADD COLUMN review_status VARCHAR(16)"))
            if "review_reason" not in test_cols:
                await conn.execute(text("ALTER TABLE tests ADD COLUMN review_reason VARCHAR(24)"))
            # Tayyor savol rasmi (migrations/fizika_inova_import.py yozadi)
            if "image_path" not in test_cols:
                await conn.execute(text("ALTER TABLE tests ADD COLUMN image_path VARCHAR(256)"))

            # question_bank — manba ustuvorligi (mock=1, IDC=2)
            try:
                res = await conn.execute(text("PRAGMA table_info(question_bank)"))
                qb_cols = [row[1] for row in res.fetchall()]
                if qb_cols and "priority" not in qb_cols:
                    await conn.execute(text("ALTER TABLE question_bank ADD COLUMN priority INTEGER DEFAULT 1"))
                if qb_cols and "image_path" not in qb_cols:
                    await conn.execute(text("ALTER TABLE question_bank ADD COLUMN image_path VARCHAR(256)"))
                if qb_cols and "tg_file_id" not in qb_cols:
                    await conn.execute(text("ALTER TABLE question_bank ADD COLUMN tg_file_id VARCHAR(256)"))
            except Exception:
                pass

            # method_types — mutaxassis tahrirlagan nomni qulflash
            try:
                res = await conn.execute(text("PRAGMA table_info(method_types)"))
                mt_cols = [row[1] for row in res.fetchall()]
                if mt_cols and "name_locked" not in mt_cols:
                    await conn.execute(text("ALTER TABLE method_types ADD COLUMN name_locked BOOLEAN DEFAULT 0"))
                # Mahorat metadatasi — o'qitish dvigateli uchun.
                # Ko'chirma (`migrations/oquv_dvigatel_20260909.py`) uni
                # allaqachon qo'ygan bo'lishi mumkin; bu yerda faqat
                # ko'chirma yugurtirilmagan o'rnatmalar uchun.
                if mt_cols and "competency" not in mt_cols:
                    await conn.execute(text("ALTER TABLE method_types ADD COLUMN competency VARCHAR(32)"))
                if mt_cols and "is_calculation" not in mt_cols:
                    await conn.execute(text("ALTER TABLE method_types ADD COLUMN is_calculation BOOLEAN DEFAULT 0"))
                if mt_cols and "needs_image" not in mt_cols:
                    await conn.execute(text("ALTER TABLE method_types ADD COLUMN needs_image BOOLEAN DEFAULT 0"))
            except Exception:
                pass

            # topics — o'quv dasturi bloklari
            res = await conn.execute(text("PRAGMA table_info(topics)"))
            topic_cols = [row[1] for row in res.fetchall()]
            if "section_no" not in topic_cols:
                await conn.execute(text("ALTER TABLE topics ADD COLUMN section_no INTEGER DEFAULT 0"))
            if "section" not in topic_cols:
                await conn.execute(text("ALTER TABLE topics ADD COLUMN section VARCHAR(64)"))

            # user_topic_progress — adaptiv sikl holati
            res = await conn.execute(text("PRAGMA table_info(user_topic_progress)"))
            utp_cols = [row[1] for row in res.fetchall()]
            if "main_video_watched" not in utp_cols:
                await conn.execute(text("ALTER TABLE user_topic_progress ADD COLUMN main_video_watched BOOLEAN DEFAULT 0"))
            if "mastered" not in utp_cols:
                await conn.execute(text("ALTER TABLE user_topic_progress ADD COLUMN mastered BOOLEAN DEFAULT 0"))
            if "consecutive_fails" not in utp_cols:
                await conn.execute(text("ALTER TABLE user_topic_progress ADD COLUMN consecutive_fails INTEGER DEFAULT 0"))
            # Takror tekshiruvi (7/30/90 kun). Mavjud qatorlarda
            # `takror_sanasi` NULL bo'lib qoladi — ular takrorga
            # kirmaydi, keyingi o'zlashtirishda sana yoziladi.
            if "takror_sanasi" not in utp_cols:
                await conn.execute(text("ALTER TABLE user_topic_progress ADD COLUMN takror_sanasi DATETIME"))
                await conn.execute(text("CREATE INDEX IF NOT EXISTS ix_utp_takror ON user_topic_progress (takror_sanasi)"))
            if "takror_bosqichi" not in utp_cols:
                await conn.execute(text("ALTER TABLE user_topic_progress ADD COLUMN takror_bosqichi INTEGER DEFAULT 0"))
            # Nazariya ochilganmi — test tugmasi shu belgiga qarab
            # ochiladi. Mavjud qatorlarda 0 bo'lib qoladi: ular
            # nazariyani bir marta ochib, keyin testga o'tadi.
            if "nazariya_korildi" not in utp_cols:
                await conn.execute(text(
                    "ALTER TABLE user_topic_progress "
                    "ADD COLUMN nazariya_korildi BOOLEAN DEFAULT 0"))

            # Indekslar (mavjud bazada — create_all faqat yangi jadvalga qo'shadi).
            # 100+ userda leaderboard/test tanlash/to'lovlar tez bo'lishi uchun.
            for idx_sql in (
                "CREATE INDEX IF NOT EXISTS ix_users_xp ON users (xp)",
                "CREATE INDEX IF NOT EXISTS ix_tests_is_published ON tests (is_published)",
                "CREATE INDEX IF NOT EXISTS ix_tests_is_premium_only ON tests (is_premium_only)",
                "CREATE INDEX IF NOT EXISTS ix_test_attempts_test_id ON test_attempts (test_id)",
                "CREATE INDEX IF NOT EXISTS ix_test_attempts_topic_id ON test_attempts (topic_id)",
                "CREATE INDEX IF NOT EXISTS ix_payments_status ON payments (status)",
            ):
                await conn.execute(text(idx_sql))
        except Exception as e:
            import logging
            logging.warning(f"Migration skipped: {e}")


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session


async def get_or_create_user(session: AsyncSession, tg_user_id: int, **kwargs) -> User:
    result = await session.execute(select(User).where(User.tg_user_id == tg_user_id))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(tg_user_id=tg_user_id, **kwargs)
        session.add(user)
        try:
            await session.commit()
        except IntegrityError:
            # Bir vaqtda kelgan ikki yangilanish (masalan /start va tugma)
            # bitta odamni ikki marta yaratmoqchi bo'ldi — UNIQUE cheklovi
            # ikkinchisini to'xtatdi (jurnal, 02.11.2026). Birinchisi
            # yaratgan yozuv olinadi: yangilanish yo'qolmaydi.
            await session.rollback()
            user = (await session.execute(
                select(User).where(User.tg_user_id == tg_user_id))).scalar_one()
            return user
        await session.refresh(user)
    return user
