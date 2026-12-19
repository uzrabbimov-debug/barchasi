# -*- coding: utf-8 -*-
"""Kontent to'liqligi matritsasi — FAN × MAVZU (17- va 42-bandlar).

NEGA KERAK. Admin bugungacha «qaysi mavzuda nima yo'q» degan savolga
javob ola olmasdi. Ma'lumot BOR edi, lekin uch xil joyda va har biri
boshqa savolga javob berardi:

    `/zaif_savollar`   qaysi savol yiqityapti  (sifat)
    `/matritsa`        kim qaysi usulda oqsayapti (o'quvchi)
    video admin        bitta mavzuga video biriktirish (bitta mavzu)

Hech biri «fizikada 165 mavzudan nechtasida video bor» demasdi.
Natijada kontent bo'shliqlari faqat O'QUVCHI devorga urilganda
ma'lum bo'lardi — foydalanuvchi xabari orqali, ya'ni eng qimmat
yo'l bilan.

QOIDA: BU MODUL FAQAT SANAYDI. Hech narsa yozmaydi, hech narsa
to'ldirmaydi va AI ga murojaat qilmaydi (16-band: yetishmagan
kontent MISSING deb ko'rsatiladi, to'qib to'ldirilmaydi).

TEZLIK. Har mavzu uchun alohida so'rov yuborilsa 390 mavzuli tarixda
bu 1500 dan ortiq so'rov bo'lardi va ekran ochilmasdi. Shu sabab
har ko'rsatkich uchun BITTA guruhlangan so'rov: natija
`{topic_id: son}` lug'ati bo'lib keladi.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from sqlalchemy import func, select

from bot.database import Lesson, Subject, Subtopic, Test, Topic

# Mavzu «test bilan ta'minlangan» hisoblanadigan eng kam savol soni.
#
# Nega 10. Mavzu to'plami 30 savoldan tuziladi (`adaptiv.MAVZU_TESTI`),
# bepul sessiya esa 5 ta. 10 tadan kam savol bo'lsa o'quvchi ikkinchi
# sessiyada aynan o'sha savollarni ko'radi va natija o'lchov emas,
# xotira sinoviga aylanadi.
TEST_YETARLI = 10

# Holat belgilari — admin ekranida bir qarashda ko'rinadi.
TOLIQ = "🟢 COMPLETE"
VIDEO_YOQ = "🟡 VIDEO MISSING"
NAZARIYA_YOQ = "🟡 THEORY MISSING"
TEST_KAM = "🟠 TEST INSUFFICIENT"
TEST_YOQ = "🔴 TEST MISSING"
BOSH = "🔴 CONTENT INCOMPLETE"


@dataclass
class MavzuToliqligi:
    """Bitta mavzuning kontent holati."""
    topic_id: int
    nom: str
    bolim: Optional[str]

    nazariya: bool          # PDF qo'llanma yoki matnli dars bor
    video: bool             # nashr qilingan videoli dars bor
    testlar: int            # nashr qilingan savollar soni
    qna: bool               # ustoz uchun kontekst yetarli
    tekshirilgan: int       # EXPERT_VERIFIED savollar soni
    korinadi: bool = True   # o'quvchi bu mavzuga yetib bora oladimi

    @property
    def test_bor(self) -> bool:
        return self.testlar > 0

    @property
    def test_yetarli(self) -> bool:
        return self.testlar >= TEST_YETARLI

    @property
    def holat(self) -> str:
        """Eng OG'IR nuqson ko'rsatiladi.

        Tartib muhim: video yo'qligi bilan test yo'qligi bir xil
        emas. Videosi yo'q mavzuda o'quvchi baribir mashq qiladi;
        testi yo'q mavzuda esa u umuman hech narsa qilmaydi.
        """
        if not self.nazariya and not self.video and not self.test_bor:
            return BOSH
        if not self.test_bor:
            return TEST_YOQ
        if not self.test_yetarli:
            return TEST_KAM
        if not self.nazariya:
            return NAZARIYA_YOQ
        if not self.video:
            return VIDEO_YOQ
        return TOLIQ

    @property
    def toliq_mi(self) -> bool:
        return self.holat == TOLIQ


@dataclass
class FanToliqligi:
    """Fan kesimidagi yig'indi — admin dashboardi uchun (42-band)."""
    subject_id: int
    fan: str
    mavzular: list

    @property
    def korinadiganlar(self) -> list:
        """O'quvchi yetib bora oladigan mavzular — QAMROV MAXRAJI.

        NEGA MAXRAJ SHU. `topics` jadvalida bot hech qachon
        ko'rsatmaydigan qatorlar bor: matematikada 108 ta bo'sh `m*`
        mavzu (`ms*` larning nomi bir xil, savoli 0 bo'lgan soyasi),
        8 ta eski yirik mavzu va `math_sert` fanining 48 mavzusi —
        hammasi `section_no = 0`, `journey` esa faqat
        `section_no > 0` ni ro'yxatlaydi.
        Ularni maxrajga qo'shish qamrovni yolg'on pasaytiradi: 22.09
        hisobotida «768 mavzudan 11 tasi to'liq» deb yozilgan edi,
        holbuki o'quvchi yeta oladigan mavzu 579 ta.
        """
        return [m for m in self.mavzular if m.korinadi]

    @property
    def korinmaydiganlar(self) -> list:
        """Yetib bo'lmaydigan mavzular — YASHIRILMAYDI, alohida ko'rsatiladi.

        Ular qamrovga kirmaydi, lekin ma'muriyat uchun muhim: bu
        tozalanishi kerak bo'lgan qoldiq.
        """
        return [m for m in self.mavzular if not m.korinadi]

    @property
    def jami(self) -> int:
        return len(self.korinadiganlar)

    @property
    def korinmas(self) -> int:
        return len(self.korinmaydiganlar)

    @property
    def toliq(self) -> int:
        return sum(1 for m in self.korinadiganlar if m.toliq_mi)

    @property
    def video_yoq(self) -> int:
        return sum(1 for m in self.korinadiganlar if not m.video)

    @property
    def nazariya_yoq(self) -> int:
        return sum(1 for m in self.korinadiganlar if not m.nazariya)

    @property
    def test_yoq(self) -> int:
        return sum(1 for m in self.korinadiganlar if not m.test_bor)

    @property
    def test_kam(self) -> int:
        """Testi BOR, lekin yetarli emas — «yo'q» bilan aralashtirilmaydi."""
        return sum(1 for m in self.korinadiganlar
                   if m.test_bor and not m.test_yetarli)

    @property
    def qna_yoq(self) -> int:
        return sum(1 for m in self.korinadiganlar if not m.qna)

    @property
    def tekshirilmagan(self) -> int:
        """Savoli bor, lekin ekspert tasdig'i yo'q mavzular."""
        return sum(1 for m in self.korinadiganlar
                   if m.test_bor and not m.tekshirilgan)

    @property
    def savollar(self) -> int:
        """Nashrdagi savollar — KO'RINADIGAN mavzular bo'yicha.

        Ko'rinmas mavzudagi savol o'quvchiga yetmaydi, shuning uchun
        u «bor kontent» sifatida sanalmaydi.
        """
        return sum(m.testlar for m in self.korinadiganlar)


async def _mavzular(session, subject_id: int) -> list[Topic]:
    return list((await session.execute(
        select(Topic).where(Topic.subject_id == subject_id)
        .order_by(Topic.section_no, Topic.order, Topic.id))).scalars().all())


async def _savol_sanogi(session, subject_id: int) -> dict[int, int]:
    """{topic_id: nashrdagi savollar soni} — bitta so'rov."""
    return {r[0]: int(r[1]) for r in (await session.execute(
        select(Test.topic_id, func.count())
        .join(Topic, Test.topic_id == Topic.id)
        .where(Topic.subject_id == subject_id,
               Test.is_published.is_(True))
        .group_by(Test.topic_id))).all()}


async def _tekshirilgan_sanogi(session, subject_id: int) -> dict[int, int]:
    """{topic_id: ekspert tasdiqlagan savollar soni}.

    AI_VALIDATED ≠ EXPERT_VERIFIED (40-band): faqat `reviewed_by`
    qo'yilgan, ya'ni ODAM ko'rgan savol sanaladi.
    """
    return {r[0]: int(r[1]) for r in (await session.execute(
        select(Test.topic_id, func.count())
        .join(Topic, Test.topic_id == Topic.id)
        .where(Topic.subject_id == subject_id,
               Test.is_published.is_(True),
               Test.reviewed_by.is_not(None))
        .group_by(Test.topic_id))).all()}


async def _video_bor(session, subject_id: int) -> set[int]:
    """Nashr qilingan videoli darsi bor mavzular.

    Shart `journey._get_main_lesson` bilan bir xil bo'lishi kerak:
    `video_url` YOKI `tg_file_id`. Faqat `video_url` qaralsa matritsa
    o'quvchi ko'radigan holatdan ajralib ketardi — Telegram'ga
    yuklangan videolarning ko'pida `video_url` yo'q.
    """
    return {r[0] for r in (await session.execute(
        select(Lesson.topic_id)
        .join(Topic, Lesson.topic_id == Topic.id)
        .where(Topic.subject_id == subject_id,
               Lesson.is_published.is_(True),
               (Lesson.video_url.is_not(None)
                | Lesson.tg_file_id.is_not(None)))
        .group_by(Lesson.topic_id))).all()}


async def _matnli_dars_bor(session, subject_id: int) -> set[int]:
    """Matnli (videosiz) darsi bor mavzular — nazariya o'rnini bosadi.

    Shart `journey.cb_text_lesson` bilan bir xil: `kind == "text"` va
    `description` to'la. Bu daraja AI tomonidan bir marta yozilib
    SAQLANGAN matn bo'lishi mumkin — shu sabab u «nazariya bor» deb
    sanaladi, lekin ekspert tasdig'i bilan aralashtirilmaydi
    (`tekshirilgan` alohida ustun).
    """
    return {r[0] for r in (await session.execute(
        select(Lesson.topic_id)
        .join(Topic, Lesson.topic_id == Topic.id)
        .where(Topic.subject_id == subject_id,
               Lesson.kind == "text",
               Lesson.description.is_not(None))
        .group_by(Lesson.topic_id))).all()}


async def _pdf_qollanmasi_bor(session, subject_id: int) -> set[int]:
    """PDF qo'llanmasi bor mavzular.

    Fayl tizimiga QARAYDI (`nazariya_pdf.qism_fayli`), shuning uchun
    bitta so'rov bilan barcha qism-mavzular olinadi va fayl tekshiruvi
    xotirada bajariladi — aks holda har qism uchun alohida so'rov
    ketardi.
    """
    from bot.services.kontent import nazariya_pdf as npdf

    juftlar = list((await session.execute(
        select(Subtopic.topic_id, Subtopic.id)
        .join(Topic, Subtopic.topic_id == Topic.id)
        .where(Topic.subject_id == subject_id))).all())
    natija: set[int] = set()
    for topic_id, subtopic_id in juftlar:
        if topic_id in natija:
            continue
        try:
            if npdf.qism_fayli(subtopic_id) is not None:
                natija.add(topic_id)
        except Exception:
            # Fayl tizimi xatosi butun matritsani yiqitmasin.
            continue
    return natija


async def fan_matritsasi(session, subject_id: int) -> FanToliqligi:
    """Bitta fanning to'liq matritsasi."""
    fan = (await session.execute(
        select(Subject.name_uz_lat).where(Subject.id == subject_id)
    )).scalar() or f"#{subject_id}"

    mavzular = await _mavzular(session, subject_id)
    savollar = await _savol_sanogi(session, subject_id)
    tekshirilgan = await _tekshirilgan_sanogi(session, subject_id)
    videolar = await _video_bor(session, subject_id)
    matnli = await _matnli_dars_bor(session, subject_id)
    pdflar = await _pdf_qollanmasi_bor(session, subject_id)

    qatorlar = []
    for t in mavzular:
        nazariya = (t.id in pdflar) or (t.id in matnli)
        soni = savollar.get(t.id, 0)
        qatorlar.append(MavzuToliqligi(
            topic_id=t.id,
            nom=t.name_uz_lat or t.code or f"#{t.id}",
            bolim=t.section,
            nazariya=nazariya,
            video=t.id in videolar,
            testlar=soni,
            # Q&A KONTEKSTI: ustoz nazariya yoki savollarga tayanadi
            # (`ustoz_konteksti.kontekst_yig`). Ikkalasi ham yo'q
            # bo'lsa suhbat mazmunsiz bo'ladi — shuning uchun «yo'q».
            qna=nazariya or soni > 0,
            tekshirilgan=tekshirilgan.get(t.id, 0),
            # `journey._darslik_royxati` aynan shu shartni qo'yadi:
            # `Topic.section_no > 0`. Shart shu yerda TAKRORLANMASIN
            # deb emas, o'lchov o'sha ko'rinishga bog'langani uchun
            # yoziladi — agar journey filtri o'zgarsa, bu ham
            # o'zgarishi kerak.
            korinadi=bool(t.section_no and t.section_no > 0),
        ))
    return FanToliqligi(subject_id=subject_id, fan=fan, mavzular=qatorlar)


async def faol_fanlar(session) -> list[tuple[int, str]]:
    """Aktiv fanlar — matritsa qaysi fanlar uchun ko'rsatilishi.

    Fanlar BAZADAN olinadi, kodda ro'yxat yozilmaydi (6-band): yangi
    fan qo'shilganda matritsa uni o'z-o'zidan ko'radi.
    """
    return [(r[0], r[1]) for r in (await session.execute(
        select(Subject.id, Subject.name_uz_lat)
        .where(Subject.is_active.is_(True))
        .order_by(Subject.order, Subject.id))).all()]


async def barcha_fanlar(session) -> list[FanToliqligi]:
    return [await fan_matritsasi(session, sid)
            for sid, _ in await faol_fanlar(session)]
