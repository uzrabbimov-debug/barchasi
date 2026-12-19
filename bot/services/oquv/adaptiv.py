# -*- coding: utf-8 -*-
"""Adaptiv o'quv dvigateli — o'quvchi mavzu tanlamaydi, bot topadi.

Oqim (talab bo'yicha):

    /start → raqam → fan
        ↓
    daraja aniqlash (har mavzudan bitta savol)
        ↓
    bot BILMAGAN mavzuni topadi  ← bu modul
        ↓
    video dars → 30 ta test  ← bu modul tanlaydi
        ↓
    xato qilingan QISM-mavzular bo'yicha qo'shimcha test  ← bu modul
        ↓
    natija ≥ 80% → keyingi bilmagan mavzu

Uchta qat'iy qoida:

1. **Bilgan narsa qayta berilmaydi.** O'zlashtirilgan qism-mavzu keyingi
   to'plamga umuman kirmaydi — o'quvchi bilganini qayta ishlab, vaqtini
   yo'qotmasin.
2. **Yechim ko'rilgan savol ballga kirmaydi.** Javobni yechimdan ko'chirib
   yozish «o'zlashtirdim» degani emas: bunday urinish foizga ham, ZehnCoin ga
   ham qo'shilmaydi (`TestAttempt.solution_used`).
3. **Qamrov qism-mavzu bo'yicha taqsimlanadi.** 30 ta savolni bitta
   qism-mavzudan olish mavzuni «o'lchamaydi»; har qism-mavzudan kvota
   olinadi va qolgani eng zaif joylarga beriladi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import Integer, and_, cast, func, or_, select

from bot.database import (
    MethodType, Subject, Subtopic, Test, TestAttempt, Topic, User,
    UserTopicProgress,
)
from bot.services.oquv.sozlama import sukut_sozlama

# Bitta mavzu bo'yicha asosiy to'plam hajmi
MAVZU_TESTI = 30

# Sinov testida BILMAGANI aniqlangan mavzudan boshlash — qaysi fanlarda.
#
# Talab (29.09.2026): matematika va fizikada o'quvchining bilmagan
# mavzusi aniqlanib, o'qish o'shandan boshlanadi (urg'u shunga). TARIX
# esa hozirgidek — mavzular boshidan, ketma-ket: tarix xronologik,
# keyingi davr oldingisiga tayanadi va sakrab o'qish uni uzib qo'yadi.
# Ro'yxatda yo'q fan (tarix va boshqalar) ketma-ket tartibda qoladi.
ZAIFDAN_BOSHLANADIGAN_FANLAR = frozenset({"math", "math_sert", "physics"})

# Xato qilingan qism-mavzular bo'yicha qo'shimcha to'plam
QOSHIMCHA_TESTI = 10

# Mavzu o'zlashtirilgan hisoblanadigan chegara
OZLASHTIRISH = 80.0

# Qism-mavzu o'zlashtirilgan hisoblanishi uchun kamida shuncha savol
# to'g'ri ishlanishi kerak (bitta tasodifiy to'g'ri javob yetarli emas)
QISM_MIN_SAVOL = 3

# Yaqinda to'g'ri ishlangan savol qayta berilmaydi (kun)
TAKROR_ORALIGI = 30


def kerakli_urinish(mavjud: Optional[int]) -> int:
    """O'zlashtirish uchun zarur urinish — MAVJUD savoldan oshmaydi.

    `QISM_MIN_SAVOL` (3) bitta tasodifiy to'g'ri javobni o'zlashtirish
    deb hisoblamaslik uchun qo'yilgan. Lekin u SO'RALADIGAN son emas,
    balki mavjud savoldan qat'i nazar talab qilinadigan son edi — va
    savoli kam mavzuda bajarilmas shartga aylanardi.

    Tarixda (06.09.2026) savoli bor 120 mavzudan 57 tasida bittadan,
    31 tasida ikkitadan savol bor. Ularda urinish hech qachon 3 ga
    yetmasdi: mavzu «o'zlashtirilmagan» bo'lib qolar, `keyingi_mavzu`
    o'quvchini o'sha mavzuga qaytarar, o'sha ikki savol qayta-qayta
    chiqardi. Foydalanuvchi xabari aynan shu: «tarixda ikkita savol
    qayta-qayta, boshqa savol chiqmayapti».

    Savol kam bo'lsa — bor savol bilan baholanadi. Bu talabni
    yumshatish emas: mavjud savolning HAMMASI to'g'ri ishlanishi
    kerak, chunki foiz chegarasi (80%) o'z joyida qoladi.
    """
    if mavjud is None:
        return QISM_MIN_SAVOL
    return max(1, min(QISM_MIN_SAVOL, mavjud))


@dataclass
class QismHolati:
    """Bitta qism-mavzu bo'yicha o'quvchi holati."""
    subtopic_id: Optional[int]
    nom: str
    urinish: int = 0
    togri: int = 0
    # Shu qismda nashrdagi savol soni. `None` — o'lchanmagan (eski
    # chaqiruvlar): o'shanda eski qoida ishlaydi.
    mavjud: Optional[int] = None

    @property
    def foiz(self) -> float:
        return round(100 * self.togri / self.urinish, 1) if self.urinish else 0.0

    @property
    def ozlashtirilganmi(self) -> bool:
        """Yetarli savol ishlangan va foiz chegaradan yuqori."""
        return (self.urinish >= kerakli_urinish(self.mavjud)
                and self.foiz >= OZLASHTIRISH)


@dataclass
class MavzuTahlili:
    """Mavzu bo'yicha xulosa: nima o'zlashtirilgan, nima qolgan."""
    topic_id: int
    nom: str
    qismlar: list[QismHolati] = field(default_factory=list)
    # Mavzuda nashrdagi savol soni (`None` — o'lchanmagan).
    mavjud: Optional[int] = None

    @property
    def urinish(self) -> int:
        return sum(q.urinish for q in self.qismlar)

    @property
    def togri(self) -> int:
        return sum(q.togri for q in self.qismlar)

    @property
    def foiz(self) -> float:
        return round(100 * self.togri / self.urinish, 1) if self.urinish else 0.0

    @property
    def ozlashtirilganmi(self) -> bool:
        return (self.urinish >= kerakli_urinish(self.mavjud)
                and self.foiz >= OZLASHTIRISH)

    @property
    def zaif_qismlar(self) -> list[QismHolati]:
        """O'zlashtirilmagan qism-mavzular — keyingi to'plam shulardan."""
        return [q for q in self.qismlar if not q.ozlashtirilganmi]


# ---------------------------------------------------------------------------
# Tahlil: o'quvchi nimani biladi
# ---------------------------------------------------------------------------

async def mavzu_tahlili(session, user_id: int, topic_id: int,
                        kunlar: int = 90) -> MavzuTahlili:
    """Mavzu ichida qaysi qism-mavzu o'zlashtirilgan, qaysi biri yo'q.

    Qism-mavzu savolning usuli orqali aniqlanadi: `tests.method_type_id`
    → `method_types.subtopic_id`. Usuli biriktirilmagan savollar «umumiy»
    guruhga tushadi — ular ham hisobga olinadi, aks holda eski savollar
    bilan ishlagan o'quvchining mehnati ko'rinmay qoladi.
    """
    chegara = datetime.utcnow() - timedelta(days=kunlar)
    mavzu = (await session.execute(
        select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()

    sorov = (
        select(
            MethodType.subtopic_id,
            Subtopic.name,
            func.count(TestAttempt.id),
            func.sum(cast(func.coalesce(TestAttempt.is_correct, 0), Integer)),
        )
        .select_from(TestAttempt)
        .join(Test, Test.id == TestAttempt.test_id)
        .outerjoin(MethodType, MethodType.id == Test.method_type_id)
        .outerjoin(Subtopic, Subtopic.id == MethodType.subtopic_id)
        .where(TestAttempt.user_id == user_id,
               TestAttempt.topic_id == topic_id,
               TestAttempt.attempted_at >= chegara,
               # Yechim ko'rib belgilangan javob o'zlashtirish emas
               or_(TestAttempt.solution_used.is_(False),
                   TestAttempt.solution_used.is_(None)))
        .group_by(MethodType.subtopic_id, Subtopic.name)
    )

    # NASHRDAGI SAVOL SONI — qism bo'yicha. O'zlashtirish chegarasi
    # shundan oshmasligi kerak, aks holda savoli kam mavzu bajarilmas
    # shartga aylanadi (`kerakli_urinish` izohiga qarang).
    mavjud_sorov = (
        select(MethodType.subtopic_id, func.count(Test.id))
        .select_from(Test)
        .outerjoin(MethodType, MethodType.id == Test.method_type_id)
        .where(Test.topic_id == topic_id, Test.is_published.is_(True))
        .group_by(MethodType.subtopic_id)
    )
    mavjud = {sid: int(n or 0)
              for sid, n in (await session.execute(mavjud_sorov)).all()}

    # SAVOLI KAM QISMDA — OXIRGI JAVOB HAL QILADI.
    #
    # Foiz umrbod o'rtacha bo'lgani uchun bitta savolli qismda eski
    # xato javoblar uni abadiy pastda ushlab turadi: 13 urinishning
    # 3 tasi to'g'ri bo'lsa (23%), 80% ga chiqish uchun o'sha BITTA
    # savolga yana o'nlab marta to'g'ri javob berish kerak. Bu
    # o'rganish emas, aylanish — o'quvchi mavzudan chiqa olmasdi
    # (06.09.2026, tarix 342-mavzu).
    #
    # Savol ko'p bo'lganda o'rtacha ma'noli: har savol yangi dalil.
    # Bitta savol takrorlanganda esa yagona ma'noli savol —
    # «OXIRGI marta bildimi». Shuning uchun bunday qismda har
    # savolning faqat oxirgi urinishi hisoblanadi.
    # SQLite qoidasi: `max()` bo'lgan so'rovda guruhlanmagan ustunlar
    # AYNAN o'sha eng katta qatordan olinadi. Loyiha SQLite'da ishlaydi;
    # boshqa bazaga o'tilsa bu joy oyna funksiyasiga almashtiriladi.
    oxirgi = func.max(TestAttempt.attempted_at)
    oxirgi_sorov = (
        select(MethodType.subtopic_id, TestAttempt.test_id,
               TestAttempt.is_correct, oxirgi)
        .select_from(TestAttempt)
        .join(Test, Test.id == TestAttempt.test_id)
        .outerjoin(MethodType, MethodType.id == Test.method_type_id)
        .where(TestAttempt.user_id == user_id,
               TestAttempt.topic_id == topic_id,
               or_(TestAttempt.solution_used.is_(False),
                   TestAttempt.solution_used.is_(None)))
        .group_by(MethodType.subtopic_id, TestAttempt.test_id)
    )
    songgi: dict = {}
    for sid, _test_id, togri, _vaqt in (
            await session.execute(oxirgi_sorov)).all():
        n, t = songgi.get(sid, (0, 0))
        songgi[sid] = (n + 1, t + (1 if togri else 0))

    qismlar = []
    for sid, nom, n, t in (await session.execute(sorov)).all():
        bor = mavjud.get(sid, 0)
        urinish, togri = int(n or 0), int(t or 0)
        if 0 < bor < QISM_MIN_SAVOL and sid in songgi:
            urinish, togri = songgi[sid]
        qismlar.append(QismHolati(
            subtopic_id=sid, nom=nom or "Umumiy",
            urinish=urinish, togri=togri, mavjud=bor))
    return MavzuTahlili(topic_id=topic_id,
                        nom=mavzu.name_uz_lat if mavzu else "—",
                        qismlar=qismlar,
                        mavjud=sum(mavjud.values()))


async def keyingi_mavzu(session, user: User,
                        chetla: Optional[int] = None) -> Optional[Topic]:
    """O'quvchi bilmagan birinchi mavzu — tartib bo'yicha.

    Tanlash mantig'i:
      1. Boshlangan, lekin o'zlashtirilmagan mavzu (yarim qolgani yomon);
      2. Umuman ishlanmagan birinchi mavzu (fan tartibida);
      3. Hammasi o'zlashtirilgan bo'lsa — None (bot buni aytadi).

    Mavzuni o'quvchi tanlamaydi: talab shu — kirdi, tahlil bo'ldi,
    bilmagan joyidan davom etadi.

    `chetla` — shu mavzu HISOBGA OLINMAYDI. Natija ekranidagi «keyingi
    mavzu» tugmasi uchun kerak: o'zlashtirilmagan mavzu ro'yxatning
    boshida turadi, ya'ni chetlanmasa funksiya o'quvchi endigina
    chiqmoqchi bo'lgan mavzuning O'ZINI qaytaradi va tugma yana o'sha
    yerga olib borardi (06.09.2026).
    """
    subject_id = getattr(user, "current_subject_id", None) or 1

    # SAVOLI BOR mavzulargina. Bazada nomi bir xil, lekin bo'sh
    # mavzular ham bor (eski import qoldig'i). Bot o'quvchini shunday
    # mavzuga yuborsa, u «bu mavzuda savol yo'q» degan devorga urilardi.
    mavzular = (await session.execute(
        select(Topic).where(
            Topic.subject_id == subject_id,
            Topic.section_no > 0,
            Topic.id.in_(select(Test.topic_id).where(
                Test.is_published.is_(True))),
        ).order_by(Topic.order, Topic.id))).scalars().all()
    if chetla is not None:
        mavzular = [m for m in mavzular if m.id != chetla]
    if not mavzular:
        return None

    progress = {
        p.topic_id: p for p in (await session.execute(
            select(UserTopicProgress).where(
                UserTopicProgress.user_id == user.id))).scalars().all()
    }

    # 1) SINOV TESTIDA yiqilgan mavzular birinchi navbatda.
    #
    # Talab (02.09.2026): o'quvchi kirganda birinchi mavzudan emas,
    # sinov testida BILMAGANI aniqlangan mavzudan boshlasin. Sinov
    # natijasi `users.placement_weak` da nomlar ro'yxati bo'lib turadi.
    #
    # Faqat ZAIFDAN_BOSHLANADIGAN_FANLAR da (29.09.2026): tarixda sinov
    # natijasi tartibni o'zgartirmaydi — mavzular boshidan ketma-ket.
    fan_kodi = (await session.execute(
        select(Subject.code).where(Subject.id == subject_id))).scalar_one_or_none()
    zaif_nomlar = ([nom for nom in (getattr(user, "placement_weak", None) or [])]
                   if fan_kodi in ZAIFDAN_BOSHLANADIGAN_FANLAR else [])
    if zaif_nomlar:
        tartib = {nom: i for i, nom in enumerate(zaif_nomlar)}
        zaiflar = [m for m in mavzular
                   if m.name_uz_lat in tartib
                   and not (progress.get(m.id) and progress[m.id].mastered)]
        if zaiflar:
            zaiflar.sort(key=lambda m: tartib[m.name_uz_lat])
            return zaiflar[0]

    ishlanmagan = None
    for mavzu in mavzular:
        p = progress.get(mavzu.id)
        if p is None:
            if ishlanmagan is None:
                ishlanmagan = mavzu
            continue
        if not p.mastered:
            return mavzu              # boshlangan, tugallanmagan — shu

    return ishlanmagan


# ---------------------------------------------------------------------------
# Takror tekshiruvi — unutishga qarshi
# ---------------------------------------------------------------------------
#
# Mavzu o'zlashtirilgach u ilgari BOSHQA HECH QACHON qaytmasdi. Imtihonga
# tayyorgarlikda bu eng katta nuqson: sentabrda o'rganilgan mavzu mart
# imtihonida esdan chiqadi va tizim buni sezmaydi — o'quvchi «mavzular
# tugadi» degan ekranni ko'rib, aslida yarmini unutgan bo'ladi.
#
# Oraliqlar ortib boradi: har muvaffaqiyatli takror xotirani
# uzoqroqqa mustahkamlaydi.
#
# KANONIK ZINA — 3 → 7 → 30 → 90 kun (22.09.2026, 12-band). Ilgari
# birinchi pog'ona 7 kun edi va eng NOZIK oraliq tushib qolgan edi:
# yangi o'rganilgan mavzu eng ko'p birinchi hafta ichida unutiladi,
# ya'ni birinchi takror kelganda o'quvchi mavzuni allaqachon
# yo'qotgan bo'lardi va takror «eslatish» emas, qaytadan o'rganish
# bo'lib qolardi.
#
# Zina BITTA joyda — `sozlama.takror_kunlar_ozlashtirilgan`. Bu yerda
# nusxa saqlanmaydi: ikki manba bo'lsa biri jimgina eskirardi
# (12-band: «duplicate scheduler yaratma»).
TAKROR_ORALIQLARI = tuple(sukut_sozlama().takror_kunlar_ozlashtirilgan)

# Takror to'plami QISQA bo'ladi: maqsad o'lchash emas, eslatish.
TAKROR_SAVOLLARI = 5

# Takror muvaffaqiyatli hisoblanadigan chegara (foiz).
TAKROR_CHEGARASI = 60.0


def keyingi_takror(bosqich: int, sana: Optional[datetime] = None
                   ) -> tuple[Optional[datetime], int]:
    """Keyingi takror sanasi va yangi bosqich.

    `bosqich` 0 dan boshlanadi. Uchala oraliq o'tgach `None` qaytadi —
    mavzu mustahkam hisoblanadi va boshqa so'ralmaydi.
    """
    asos = sana or datetime.utcnow()
    if bosqich >= len(TAKROR_ORALIQLARI):
        return None, bosqich
    return asos + timedelta(days=TAKROR_ORALIQLARI[bosqich]), bosqich + 1


async def takror_kerak(session, user: User, hozir: Optional[datetime] = None
                       ) -> list[UserTopicProgress]:
    """Muddati kelgan takrorlar — eng eskisi birinchi."""
    hozir = hozir or datetime.utcnow()
    # FAQAT JORIY FANDAN (29.09.2026): ilgari fan filtri yo'q edi va
    # fizikani tanlagan o'quvchiga tarixdagi «Nil vodiysi» takrori
    # chiqardi. Boshqa fanning takrori o'sha fanga o'tganda chiqadi.
    fan_id = getattr(user, "current_subject_id", None) or 1
    return list((await session.execute(
        select(UserTopicProgress).where(
            UserTopicProgress.user_id == user.id,
            UserTopicProgress.mastered.is_(True),
            UserTopicProgress.takror_sanasi.isnot(None),
            UserTopicProgress.takror_sanasi <= hozir,
            UserTopicProgress.topic_id.in_(
                select(Topic.id).where(Topic.subject_id == fan_id)),
        ).order_by(UserTopicProgress.takror_sanasi))).scalars().all())


async def takror_toplami(session, user: User, topic_id: int,
                         soni: int = TAKROR_SAVOLLARI) -> list[Test]:
    """Takror uchun qisqa to'plam.

    `_yaqinda_togri` bu yerda ISHLATILMAYDI: takrorning butun maqsadi —
    ilgari to'g'ri ishlangan savolni qayta so'rash. Chetlashtirilsa
    to'plam bo'sh chiqardi.
    """
    return await _savollar(session, topic_id, None, set(), soni,
                           _premium(user))


async def takrorni_yakunla(session, user: User, topic_id: int,
                           foiz: float) -> bool:
    """Takror natijasini yozadi. Qaytaradi: mustahkamlandimi.

    To'g'ri ishlasa — keyingi bosqichga o'tadi (7 → 30 → 90).
    Yiqilsa — mavzu QAYTADAN ochiladi va bosqich noldan boshlanadi:
    unutilgan mavzuni «o'zlashtirilgan» deb qoldirish o'quvchini
    aldash bo'lardi.
    """
    holat = (await session.execute(
        select(UserTopicProgress).where(
            UserTopicProgress.user_id == user.id,
            UserTopicProgress.topic_id == topic_id))).scalar_one_or_none()
    if holat is None:
        return False

    if foiz >= TAKROR_CHEGARASI:
        sana, bosqich = keyingi_takror(holat.takror_bosqichi or 0)
        holat.takror_sanasi = sana
        holat.takror_bosqichi = bosqich
        mustahkam = True
    else:
        holat.mastered = False
        holat.takror_sanasi = None
        holat.takror_bosqichi = 0
        mustahkam = False

    await session.commit()
    return mustahkam


async def asos_mavzu(session, user: User, topic_id: int) -> Optional[Topic]:
    """Shu mavzudan OLDINGI o'zlashtirilmagan mavzu (bir qadam orqaga).

    Nega kerak. O'quvchi 80% darvozadan ikki marta o'ta olmasa, sabab
    ko'pincha SHU mavzuda emas — undan oldingi asosda. Uni o'sha
    mavzuda aylantirishda davom etish foydasiz: u yiqilaverdi va
    oxiri tashlab ketadi (hozirgi holat — chiqish yo'li yo'q).

    Qoidalar:
      • faqat bitta qadam orqaga — «zanjir bo'ylab boshigacha» emas;
      • savoli bor mavzu (aks holda o'quvchi bo'sh devorga uriladi);
      • allaqachon o'zlashtirilgan mavzuga qaytarilmaydi — u yerda
        o'rganadigan narsa yo'q.

    Mos mavzu bo'lmasa `None` — chaqiruvchi odatdagi yo'ldan davom
    etadi.
    """
    mavzu = (await session.execute(
        select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if mavzu is None:
        return None

    oldingi = (await session.execute(
        select(Topic).where(
            Topic.subject_id == mavzu.subject_id,
            Topic.section_no > 0,
            Topic.order < (mavzu.order or 0),
            Topic.id.in_(select(Test.topic_id).where(
                Test.is_published.is_(True))),
        ).order_by(Topic.order.desc(), Topic.id.desc()).limit(1)
    )).scalar_one_or_none()
    if oldingi is None:
        return None

    holat = (await session.execute(
        select(UserTopicProgress).where(
            UserTopicProgress.user_id == user.id,
            UserTopicProgress.topic_id == oldingi.id))).scalar_one_or_none()
    if holat is not None and holat.mastered:
        return None
    return oldingi


# ---------------------------------------------------------------------------
# Savol tanlash
# ---------------------------------------------------------------------------

async def _yaqinda_togri(session, user_id: int, topic_id: int) -> set[int]:
    """Yaqinda to'g'ri ishlangan savollar — takror berilmaydi."""
    chegara = datetime.utcnow() - timedelta(days=TAKROR_ORALIGI)
    qatorlar = (await session.execute(
        select(TestAttempt.test_id).where(
            TestAttempt.user_id == user_id,
            TestAttempt.topic_id == topic_id,
            TestAttempt.is_correct.is_(True),
            TestAttempt.attempted_at >= chegara))).scalars().all()
    return set(qatorlar)


async def _savollar(session, topic_id: int, subtopic_id: Optional[int],
                    chetlash: set[int], soni: int,
                    premium: bool) -> list[Test]:
    """Bitta qism-mavzudan tasodifiy savollar (oson→qiyin tartibida)."""
    sorov = select(Test).where(Test.is_published.is_(True),
                               Test.topic_id == topic_id)
    if not premium:
        sorov = sorov.where(Test.is_premium_only.is_(False))
    if chetlash:
        sorov = sorov.where(Test.id.notin_(chetlash))
    if subtopic_id is not None:
        sorov = sorov.where(Test.method_type_id.in_(
            select(MethodType.id).where(MethodType.subtopic_id == subtopic_id)))

    sorov = sorov.order_by(func.random()).limit(soni)
    savollar = list((await session.execute(sorov)).scalars().all())
    # Oson savoldan boshlanadi: birinchi savolda yiqilish ruhni tushiradi
    savollar.sort(key=lambda t: (t.difficulty if t.difficulty is not None else 0))
    return savollar


async def mavzu_toplami(session, user: User, topic_id: int,
                        soni: int = MAVZU_TESTI) -> list[Test]:
    """Mavzu bo'yicha asosiy to'plam: qism-mavzular bo'ylab taqsimlangan.

    O'zlashtirilgan qism-mavzular tushib qoladi — bilgan narsa qayta
    berilmaydi. Hamma qism o'zlashtirilgan bo'lsa, to'plam mavzu bo'ylab
    umumiy tarzda yig'iladi (takrorlash uchun).
    """
    return await _darajali_toplam(session, user, topic_id, soni)

    tahlil = await mavzu_tahlili(session, user.id, topic_id)
    ozlashtirilgan = {q.subtopic_id for q in tahlil.qismlar
                      if q.ozlashtirilganmi and q.subtopic_id is not None}

    qismlar = (await session.execute(
        select(Subtopic).where(Subtopic.topic_id == topic_id)
        .order_by(Subtopic.order, Subtopic.id))).scalars().all()
    nishon = [q for q in qismlar if q.id not in ozlashtirilgan]

    chetlash = await _yaqinda_togri(session, user.id, topic_id)
    premium = _premium(user)
    if (await session.execute(select(Topic.subject_id).where(Topic.id == topic_id))).scalar() in HAMMASI_FANLAR:
        chetlash = set()

    if not nishon:
        return await _savollar(session, topic_id, None, chetlash, soni, premium)

    # Har qismdan teng kvota; qoldiq birinchi qismlarga qo'shiladi
    kvota, qoldiq = divmod(soni, len(nishon))
    toplam: list[Test] = []
    for i, qism in enumerate(nishon):
        kerak = kvota + (1 if i < qoldiq else 0)
        if kerak <= 0:
            continue
        olingan = await _savollar(session, topic_id, qism.id,
                                  chetlash | {t.id for t in toplam},
                                  kerak, premium)
        toplam.extend(olingan)

    # Ba'zi qismlarda savol yetmasligi mumkin — qolganini umumiy zaxiradan
    if len(toplam) < soni:
        toplam.extend(await _savollar(
            session, topic_id, None,
            chetlash | {t.id for t in toplam}, soni - len(toplam), premium))

    # Hamon kam bo'lsa — chetlashtirishni yumshatamiz. Bir necha
    # sessiyadan keyin «yaqinda to'g'ri ishlangan» ro'yxati o'sib
    # ketadi va to'plam bitta savolga qisqarardi.
    if len(toplam) < min(soni, MAVZU_MIN):
        toplam.extend(await _savollar(
            session, topic_id, None, {t.id for t in toplam},
            min(soni, MAVZU_MIN) - len(toplam), premium))

    return toplam[:soni]


async def qoshimcha_toplam(session, user: User, topic_id: int,
                           soni: int = QOSHIMCHA_TESTI) -> list[Test]:
    """Xato qilingan qism-mavzular bo'yicha qo'shimcha to'plam.

    Asosiy to'plamdan keyin ishlatiladi: o'quvchi qayerda yiqilgani
    ma'lum, endi aynan o'sha joy mashq qilinadi.
    """
    tahlil = await mavzu_tahlili(session, user.id, topic_id)
    zaif = [q for q in tahlil.zaif_qismlar if q.subtopic_id is not None]

    if not zaif:
        # Qism-mavzu darajasida ma'lumot yo'q (savollarga qism
        # biriktirilmagan yoki o'quvchi hali kam ishlagan). Bo'sh
        # qaytarish tugmani o'lik qiladi — «Zaif qism topilmadi» degan
        # oyna chiqib, o'quvchi shu yerda to'xtab qolardi. Shuning
        # uchun mavzuning o'zidan qisqa to'plam beramiz.
        chetlash = await _yaqinda_togri(session, user.id, topic_id)
        return await _savollar(session, topic_id, None, chetlash,
                               soni, _premium(user))

    # Eng zaifiga ko'proq savol
    zaif.sort(key=lambda q: q.foiz)
    chetlash = await _yaqinda_togri(session, user.id, topic_id)
    premium = _premium(user)

    toplam: list[Test] = []
    kvota, qoldiq = divmod(soni, len(zaif))
    for i, qism in enumerate(zaif):
        kerak = kvota + (1 if i < qoldiq else 0)
        if kerak <= 0:
            continue
        toplam.extend(await _savollar(
            session, topic_id, qism.subtopic_id,
            chetlash | {t.id for t in toplam}, kerak, premium))
    return toplam[:soni]


def _premium(user: User) -> bool:
    from bot.services.oquv.test_engine import is_premium

    return is_premium(user)


# ---------------------------------------------------------------------------
# Natija va o'zlashtirish
# ---------------------------------------------------------------------------

async def mavzuni_yakunla(session, user: User, topic_id: int) -> MavzuTahlili:
    """To'plam tugagach mavzu holatini yangilaydi.

    `mastered` faqat ikkala shart bajarilganda qo'yiladi: umumiy foiz
    chegaradan yuqori VA zaif qism-mavzu qolmagan. Aks holda o'quvchi
    «mavzuni tugatdim» deb o'ylab, bilmagan qismi bilan qolib ketadi.
    """
    tahlil = await mavzu_tahlili(session, user.id, topic_id)

    progress = (await session.execute(
        select(UserTopicProgress).where(
            UserTopicProgress.user_id == user.id,
            UserTopicProgress.topic_id == topic_id))).scalar_one_or_none()
    if progress is None:
        progress = UserTopicProgress(user_id=user.id, topic_id=topic_id)
        session.add(progress)

    progress.total_attempts = tahlil.urinish
    progress.correct_attempts = tahlil.togri
    progress.accuracy_percent = tahlil.foiz
    progress.last_attempt_at = datetime.utcnow()

    tugallandi = tahlil.ozlashtirilganmi and not tahlil.zaif_qismlar
    if tugallandi:
        avval_ozlashtirilganmi = bool(progress.mastered)
        progress.mastered = True
        progress.consecutive_fails = 0
        # Birinchi marta o'zlashtirilganda takror soati ishga tushadi
        # (7 kundan keyin). Qayta-qayta ishlaganda sana surilmasin —
        # aks holda takror hech qachon kelmaydi.
        if not avval_ozlashtirilganmi and not progress.takror_sanasi:
            progress.takror_sanasi, progress.takror_bosqichi = keyingi_takror(0)
    else:
        progress.consecutive_fails = (progress.consecutive_fails or 0) + 1

    await session.commit()
    return tahlil


# Qism-mavzu rejimida bitta qismdan beriladigan savollar soni.
# 30 talik to'plam mavzuni O'LCHAYDI; qism-mavzu rejimi esa
# O'RGATADI — shuning uchun to'plam kichik va bitta joyga qaratilgan.
QISM_TESTI = 8

# Qism-mavzu testida HAR MISOL TURIDAN shuncha savol olinadi (talab,
# 02.09.2026). Qismda 6 ta misol turi bo'lsa — 12 ta savol. Aralash
# 30 talik to'plam bu bosqichda ortiqcha: o'quvchi endi o'rganyapti.
USUL_KVOTASI = 2

# Bitta sessiyada nechta misol turi olinadi. Fizikaning ba'zi
# qismlarida 32 ta misol turi bor: hammasini bir yo'la berish
# o'quvchini bosib qo'yadi (32 namuna + 64 test). Shuning uchun
# sessiya bo'lib beriladi — qolganlari keyingi kirishda davom etadi.
USUL_BIR_SESSIYADA = 5

# To'plam shundan kichik bo'lmasin. Yaqinda to'g'ri ishlangan savollar
# chetlashtiriladi va bir necha sessiyadan keyin qismda «1 ta savol»
# qolib ketardi: o'quvchi endi boshlaganda test tugab qolardi.
# Yetmasa — chetlashtirish yumshatiladi (takroriy savol yomon emas,
# bo'sh to'plam yomon).
QISM_MIN = 6
MAVZU_MIN = 10

# «Birga ishlaymiz» bosqichida bot yechib beradigan savol soni.
#
# Ikkita: bittasi tasodifga o'xshaydi, uchtasi zeriktiradi va mustaqil
# ishlashga vaqt qoldirmaydi. Bu savollar to'plamdan AJRATIB olinadi va
# ballga qo'shilmaydi — ular mashq, o'lchov emas.
BIRGA_SONI = 2


# Mavzu to'plami qism-mavzu soniga moslashadi: har qismdan shuncha savol.
QISM_ULUSHI = 3

# Moslashuvchi hajmning chegaralari. Pastki chegara — kamroq savol
# bilan mavzuni o'lchab bo'lmaydi; yuqorigisi — bir o'tirishda
# charchatmaslik uchun.
HAJM_ENG_KAM = 9
HAJM_ENG_KOP = 36

# Fan bo'yicha qat'iy to'plam hajmi (10.11.2026, foydalanuvchi so'rovi): fizikada har mavzudan
# 30 ta savol — bot va mini ilova shu funksiyadan oladi. Mavzuda savol kam bo'lsa — bori beriladi
# (lekin eski pastki chegaradan kam emas). Bepul o'quvchi chegarasi `tarif.sessiya_hajmi` da, o'zgarmaydi.
FAN_HAJMI = {4: 30}

# BARCHA FANLAR (15.12.2026, foydalanuvchi so'rovi): mavzu to'plami 30 ta,
# darajalar bo'yicha navbat bilan (1-2-3-4-5, 1-2-3-4-5 ...), keyingi ochishda
# avval o'quvchi ko'rmagan savollar beriladi. Daraja — `difficulty` qiymati;
# fanlarda shkala har xil, shuning uchun mavzudagi qiymatlar 5 guruhga bo'linadi.
DARAJALI_HAJM = 30

# Tarix (01.12.2026, foydalanuvchi so'rovi): son cheklovi YO'Q — mavzuga tegishli barcha
# chop etilgan savollar beriladi va «yaqinda to'g'ri ishlangan» savollar ham chetlatilmaydi.
# Bepul o'quvchi chegarasi `tarif.sessiya_hajmi` da, o'zgarmaydi.
HAMMASI_FANLAR = frozenset({5})


async def toplam_hajmi(session, topic_id: int,
                       zaxira: int = MAVZU_TESTI) -> int:
    """Mavzu uchun to'plam hajmi — qism-mavzular soniga qarab.

    Nega qat'iy 30 emas. 30 talik to'plam mavzuni O'LCHASH uchun
    o'ylangan, lekin mavzular teng emas: 3 qismli mavzuga 30 savol
    ortiqcha (bir qismdan 10 tadan — o'quvchi zerikadi va takror
    ko'radi), 12 qismli mavzuga esa kam (bir qismdan 2 ta — qaysi
    qismda qoqilgani statistik ko'rinmaydi).

    Har qismdan `QISM_ULUSHI` ta savol olinadi va natija chegaralar
    ichida ushlanadi. Qism-mavzusi yo'q mavzuda eski qiymat qoladi.
    """
    soni = (await session.execute(
        select(func.count()).select_from(Subtopic)
        .where(Subtopic.topic_id == topic_id))).scalar() or 0
    fan = (await session.execute(select(Topic.subject_id).where(Topic.id == topic_id))).scalar()
    bor = (await session.execute(select(func.count()).select_from(Test).where(
        Test.topic_id == topic_id, Test.is_published.is_(True)))).scalar() or 0
    return max(1, min(DARAJALI_HAJM, bor))
    if fan in HAMMASI_FANLAR:
        bor = (await session.execute(select(func.count()).select_from(Test).where(
            Test.topic_id == topic_id, Test.is_published.is_(True)))).scalar() or 0
        return max(1, bor)
    if fan in FAN_HAJMI:
        bor = (await session.execute(select(func.count()).select_from(Test).where(
            Test.topic_id == topic_id, Test.is_published.is_(True)))).scalar() or 0
        return max(HAJM_ENG_KAM, min(FAN_HAJMI[fan], bor))
    if soni == 0:
        return zaxira
    return max(HAJM_ENG_KAM, min(HAJM_ENG_KOP, soni * QISM_ULUSHI))


async def qismlar_royxati(session, topic_id: int,
                          faqat_savolli: bool = True) -> list[Subtopic]:
    """Mavzu ichidagi qism-mavzular — tartib bo'yicha.

    `faqat_savolli` (sukut bo'yicha yoqilgan): savoli BO'LMAGAN
    qism-mavzular ro'yxatga kirmaydi.

    Nega. Taksonomiya savol bankasidan ancha oldinda: tarixda 426
    qism-mavzu va 4 938 misol turi qurilgan, savol esa atigi 104 ta
    (02.09.2026 o'lchovi). Ro'yxatni to'liq ko'rsatish o'quvchini
    aldaydi — u qismni tanlaydi, ochadi va «savol yo'q» degan devorga
    uriladi. Bo'sh qismni umuman ko'rsatmaslik halolroq: tayyor
    bo'lgach o'zi paydo bo'ladi.

    Xodim ekranlarida (`faqat_savolli=False`) to'liq ro'yxat kerak:
    mutaxassis aynan BO'SH joyni ko'rishi shart.
    """
    sorov = select(Subtopic).where(Subtopic.topic_id == topic_id)
    if faqat_savolli:
        # Savol qism-mavzuga `method_types` orqali bog'lanadi.
        savolli = (
            select(MethodType.subtopic_id)
            .join(Test, Test.method_type_id == MethodType.id)
            .where(Test.is_published.is_(True),
                   MethodType.subtopic_id.isnot(None))
        )
        sorov = sorov.where(Subtopic.id.in_(savolli))
    return list((await session.execute(
        sorov.order_by(Subtopic.order, Subtopic.id))).scalars().all())


async def qism_rejasi(session, user: User, topic_id: int,
                      subtopic_id: int) -> list[tuple[MethodType, list[Test]]]:
    """Qism-mavzu sessiyasi: misol turlari va ularning savollari.

    Tartib — dastur tartibi (MethodType.order), har turning ichida
    oson→qiyin. Bitta sessiyaga `USUL_BIR_SESSIYADA` ta misol turi
    olinadi; savoli qolmagan turlar (hammasi yaqinda to'g'ri
    ishlangan) o'tkazib yuboriladi — ular o'zlashtirilgan.
    """
    chetlash = await _yaqinda_togri(session, user.id, topic_id)
    premium = _premium(user)

    usullar = (await session.execute(
        select(MethodType).where(MethodType.subtopic_id == subtopic_id)
        .order_by(MethodType.order, MethodType.id))).scalars().all()

    reja: list[tuple[MethodType, list[Test]]] = []
    olingan: set[int] = set()
    for usul in usullar:
        if len(reja) >= USUL_BIR_SESSIYADA:
            break
        savollar = await _usul_savollari(
            session, topic_id, usul.id, chetlash | olingan,
            USUL_KVOTASI, premium)
        if savollar:
            olingan |= {t.id for t in savollar}
            reja.append((usul, savollar))
    return reja


async def qism_toplami(session, user: User, topic_id: int, subtopic_id: int,
                       soni: int = 0) -> list[Test]:
    """Bitta qism-mavzudan to'plam: har misol turidan `USUL_KVOTASI` ta.

    O'quvchi mavzuni umuman bilmasa, uni 30 talik aralash to'plam bilan
    qiynashning ma'nosi yo'q: qismlarga bo'lib, har usul turini alohida
    mashq qildiramiz.

    `soni` berilsa — eski xatti-harakat (umumiy chegara).
    """
    chetlash = await _yaqinda_togri(session, user.id, topic_id)
    premium = _premium(user)

    usullar = (await session.execute(
        select(MethodType).where(MethodType.subtopic_id == subtopic_id)
        .order_by(MethodType.order, MethodType.id))).scalars().all()

    if usullar:
        reja = await qism_rejasi(session, user, topic_id, subtopic_id)
        toplam = [t for _, savollar in reja for t in savollar]
        if len(toplam) < QISM_MIN:
            toplam += await _savollar(
                session, topic_id, subtopic_id, {t.id for t in toplam},
                QISM_MIN - len(toplam), premium)
        if toplam:
            return toplam[:soni] if soni else toplam

    # Misol turlari biriktirilmagan qism — eski yo'l
    return await _savollar(session, topic_id, subtopic_id, chetlash,
                           soni or QISM_TESTI, premium)


async def _usul_savollari(session, topic_id: int, method_type_id: int,
                          chetlash: set[int], soni: int,
                          premium: bool) -> list[Test]:
    """Bitta misol turidan savollar (oson→qiyin)."""
    sorov = select(Test).where(Test.is_published.is_(True),
                               Test.topic_id == topic_id,
                               Test.method_type_id == method_type_id)
    if not premium:
        sorov = sorov.where(Test.is_premium_only.is_(False))
    if chetlash:
        sorov = sorov.where(Test.id.notin_(chetlash))
    qatorlar = (await session.execute(
        sorov.order_by(Test.difficulty, Test.id).limit(soni))).scalars().all()
    return list(qatorlar)


def _daraja_guruhlari(qiymatlar: list[float]) -> list[list[float]]:
    """Mavzudagi turli `difficulty` qiymatlarini ko'pi bilan 5 guruhga bo'ladi."""
    q = sorted(set(qiymatlar))
    if len(q) <= 5:
        return [[x] for x in q]
    n = len(q)
    return [q[i * n // 5:(i + 1) * n // 5] for i in range(5)]


async def _darajali_toplam(session, user: User, topic_id: int, soni: int) -> list[Test]:
    """Darajalar bo'yicha navbatli to'plam: 1-2-3-4-5, 1-2-3-4-5 ...

    Avval o'quvchi hali ko'rmagan savollar olinadi; ular tugasa —
    ko'rilganlardan tasodifiy. Shu bilan har ochishda boshqa savollar chiqadi.
    """
    import random
    premium = _premium(user)
    sorov = select(Test.id, Test.difficulty).where(
        Test.is_published.is_(True), Test.topic_id == topic_id)
    if not premium:
        sorov = sorov.where(Test.is_premium_only.is_(False))
    qatorlar = (await session.execute(sorov)).all()
    if not qatorlar:
        return []
    korilgan = set((await session.execute(
        select(TestAttempt.test_id).where(
            TestAttempt.user_id == user.id,
            TestAttempt.topic_id == topic_id))).scalars().all())
    guruhlar = _daraja_guruhlari([(d or 0.0) for _, d in qatorlar])
    soni = max(1, soni)
    kvota, qoldiq = divmod(soni, len(guruhlar))
    tanlangan: list[list[int]] = []
    for i, g in enumerate(guruhlar):
        kerak = kvota + (1 if i < qoldiq else 0)
        gs = set(g)
        idlar = [tid for tid, d in qatorlar if (d or 0.0) in gs]
        yangi = [x for x in idlar if x not in korilgan]
        eski = [x for x in idlar if x in korilgan]
        random.shuffle(yangi); random.shuffle(eski)
        tanlangan.append((yangi + eski)[:kerak])
    tartib: list[int] = []
    for k in range(max(len(t) for t in tanlangan)):
        for t in tanlangan:
            if k < len(t):
                tartib.append(t[k])
    # Ba'zi darajada savol kam bo'lsa — qolganini boshqa darajalardan
    if len(tartib) < soni:
        bor = set(tartib)
        qolgan = [tid for tid, _ in qatorlar if tid not in bor]
        qolgan.sort(key=lambda x: (x in korilgan, random.random()))
        tartib += qolgan[:soni - len(tartib)]
    tartib = tartib[:soni]
    obyekt = {t.id: t for t in (await session.execute(
        select(Test).where(Test.id.in_(tartib)))).scalars().all()}
    return [obyekt[x] for x in tartib if x in obyekt]
