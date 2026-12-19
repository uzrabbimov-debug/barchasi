# -*- coding: utf-8 -*-
"""Mock urinishlarining ma'lumotlar qatlami.

`mock_engine` sof hisob-kitob (test yozish oson), bu modul esa bazaga
tegadigan hamma narsa: urinish ochish, javob yozish, natijani saqlash,
boshqalar bilan taqqoslash va xatolardan takroriy test yig'ish.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Optional

from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database import MethodType, Test, User
from bot.mock_models import MockAnswer, MockAttempt, MockTest, MockTestItem
from bot.services import mock_engine as me
from bot.services import rasch


# ---------------------------------------------------------------------------
# Mock ro'yxati
# ---------------------------------------------------------------------------

async def ochiq_mocklar(session: AsyncSession, subject_id: int) -> list[MockTest]:
    """Fan bo'yicha e'lon qilingan mocklar (admin `is_published` bilan ochadi)."""
    q = (
        select(MockTest)
        .where(MockTest.subject_id == subject_id, MockTest.is_published == True)
        .order_by(MockTest.difficulty, MockTest.id)
    )
    return list((await session.execute(q)).scalars().all())


async def hamma_mocklar(session: AsyncSession) -> list[MockTest]:
    """Admin paneli uchun — e'lon qilinmaganlari ham."""
    return list((await session.execute(
        select(MockTest).order_by(MockTest.subject_id, MockTest.id)
    )).scalars().all())


async def mock_ol(session: AsyncSession, mock_id: int) -> Optional[MockTest]:
    return (await session.execute(
        select(MockTest).where(MockTest.id == mock_id)
    )).scalar_one_or_none()


async def slotlar(session: AsyncSession, mock_id: int) -> list[MockTestItem]:
    return list((await session.execute(
        select(MockTestItem)
        .where(MockTestItem.mock_id == mock_id)
        .order_by(MockTestItem.slot_no)
    )).scalars().all())


def pozitsiyalar_yasa(items: list[MockTestItem]) -> list[me.Pozitsiya]:
    """Slotlardan baholanadigan pozitsiyalar ro'yxati (javoblarsiz).

    Ochiq savol ikki pozitsiya beradi (a va b). Bo'laklar KALITDAN
    olinadi (`me.qismlar`), balldan emas — ball endi ixtiyoriy, rasmiy
    imtihonda savolga oldindan ball yozilmaydi.
    """
    natija: list[me.Pozitsiya] = []
    for it in items:
        kalit = me.kalit_qismlari(it.answer_key, it.test_kind)
        bandlar = getattr(it, "band_count", 0) or 0
        for part in me.qismlar(it.test_kind, it.answer_key, it.ball, bandlar):
            natija.append(me.Pozitsiya(
                slot_no=it.slot_no,
                part=part,
                test_kind=it.test_kind,
                section=it.section or "Boshqa",
                ball=me.pozitsiya_ogirligi(it.ball, part),
                # `kalit.get(part, "")` — zaxirasiz. Ilgari bu yerda
                # `or kalit.get("", "")` bor edi: bo'lak kalitda topilmasa
                # bo'sh kalitga tushib, javob doim «xato» bo'lardi va
                # nomuvofiqlik jimgina yutilardi. Endi bo'laklar kalitning
                # o'zidan olinadi, ya'ni zaxira keraksiz.
                kalit=kalit.get(part, ""),
                method_type_id=it.method_type_id,
                cognitive_level=it.cognitive_level,
                difficulty_level=it.difficulty_level,
            ))
    return natija


# ---------------------------------------------------------------------------
# Savol rasmlari
# ---------------------------------------------------------------------------
# Skanerlangan PDF'dan kesilgan savollar shu yerda yashaydi:
#     data/mock_rasm/<slug>/01.png, 02.png, …
# Kelishuv (alohida ustun emas) ataylab: papka nomi mock slug'idan
# olinadi, ya'ni kesuvchi va bot bir xil qoidaga tayanadi va bazada
# sinxronlanmaydigan yo'l saqlanmaydi.

RASM_ILDIZ = Path("data/mock_rasm")


def rasm_yoli(mock: MockTest, slot_no: int) -> Optional[Path]:
    """Slot uchun savol rasmi (yo'q bo'lsa None)."""
    if not mock.slug:
        return None
    yol = RASM_ILDIZ / mock.slug / f"{slot_no:02d}.png"
    return yol if yol.exists() else None


def rasmlar_bormi(mock: MockTest) -> bool:
    """Shu mock uchun savol rasmlari tayyorlanganmi."""
    if not mock.slug:
        return False
    papka = RASM_ILDIZ / mock.slug
    return papka.is_dir() and any(papka.glob("*.png"))


def variantlar(test_kind: str) -> list[str]:
    """Yopiq savol javob variantlari. Y-2 da olti variant (A–F)."""
    if test_kind == "Y-2":
        return list("ABCDEF")
    return list("ABCD")


# ---------------------------------------------------------------------------
# Urinish
# ---------------------------------------------------------------------------

async def faol_urinish(session: AsyncSession, user: User,
                       mock_id: Optional[int] = None) -> Optional[MockAttempt]:
    q = select(MockAttempt).where(
        MockAttempt.user_id == user.id, MockAttempt.is_finished == False
    )
    if mock_id:
        q = q.where(MockAttempt.mock_id == mock_id)
    return (await session.execute(
        q.order_by(MockAttempt.started_at.desc()).limit(1)
    )).scalar_one_or_none()


async def urinishlar_soni(session: AsyncSession, user: User, mock_id: int) -> int:
    return (await session.execute(
        select(func.count()).select_from(MockAttempt).where(
            MockAttempt.user_id == user.id,
            MockAttempt.mock_id == mock_id,
            MockAttempt.is_finished == True,
        )
    )).scalar() or 0


async def oxirgi_yakunlangan_urinish(session: AsyncSession, user: User,
                                     mock_id: int) -> Optional[MockAttempt]:
    """Shu mockdagi eng oxirgi YAKUNLANGAN urinish.

    Urinish chegarasiga yetgan o'quvchiga kartochkada «tugadi» deyish
    yetarli emas — u o'z natijasiga qaytadigan yo'l ko'rishi kerak.
    """
    return (await session.execute(
        select(MockAttempt).where(
            MockAttempt.user_id == user.id,
            MockAttempt.mock_id == mock_id,
            MockAttempt.is_finished == True,
        ).order_by(MockAttempt.id.desc()).limit(1)
    )).scalar_one_or_none()


async def boshqa_faol_urinish(session: AsyncSession, user: User,
                              mock_id: int) -> Optional[MockAttempt]:
    """BOSHQA mockda tugatilmagan urinish bormi.

    Bir vaqtda ikki mock ochib qo'yish imtihon sharoitini buzadi: taymer
    ikkalasida ham yuraveradi va biri albatta vaqt tugagan holda
    yakunlanadi. Shuning uchun yangi urinish boshlashdan oldin
    tekshiriladi.
    """
    return (await session.execute(
        select(MockAttempt).where(
            MockAttempt.user_id == user.id,
            MockAttempt.is_finished == False,
            MockAttempt.mock_id != mock_id,
        ).order_by(MockAttempt.started_at.desc()).limit(1)
    )).scalar_one_or_none()


async def urinish_boshla(session: AsyncSession, user: User, mock: MockTest,
                         entry_mode: str) -> MockAttempt:
    urinish = MockAttempt(
        user_id=user.id,
        mock_id=mock.id,
        entry_mode=entry_mode,
        timer_mode=mock.timer_mode or "timed",
        current_slot=1,
        max_ball=mock.total_ball or 100.0,
    )
    session.add(urinish)
    await session.commit()
    await session.refresh(urinish)
    return urinish


async def urinish_ol(session: AsyncSession, attempt_id: int) -> Optional[MockAttempt]:
    return (await session.execute(
        select(MockAttempt).where(MockAttempt.id == attempt_id)
    )).scalar_one_or_none()


async def javoblar(session: AsyncSession, attempt: MockAttempt) -> dict[tuple[int, str], MockAnswer]:
    rows = (await session.execute(
        select(MockAnswer).where(MockAnswer.attempt_id == attempt.id)
    )).scalars().all()
    return {(r.slot_no, r.part): r for r in rows}


async def javob_yoz(session: AsyncSession, attempt: MockAttempt, slot_no: int,
                    part: str, raw: Optional[str], seconds: int = 0,
                    flagged: Optional[bool] = None) -> MockAnswer:
    """Javobni yozadi yoki yangilaydi.

    `raw = None` — javobni **o'chirish** (o'quvchi fikridan qaytdi).
    Bunda satr saqlanadi, lekin `answer_raw` bo'sh bo'ladi: javobsiz holat
    natijada alohida ko'rsatiladi.
    """
    mavjud = (await session.execute(
        select(MockAnswer).where(
            MockAnswer.attempt_id == attempt.id,
            MockAnswer.slot_no == slot_no,
            MockAnswer.part == part,
        )
    )).scalar_one_or_none()

    if mavjud is None:
        mavjud = MockAnswer(attempt_id=attempt.id, slot_no=slot_no, part=part)
        session.add(mavjud)

    mavjud.answer_raw = raw
    mavjud.answered_at = datetime.utcnow()
    if seconds:
        mavjud.seconds = (mavjud.seconds or 0) + seconds
    if flagged is not None:
        mavjud.flagged = flagged

    await session.commit()
    return mavjud


async def guruh_statistikasi(session, mock_id: int) -> tuple[float, float, int]:
    """Shu mockni yakunlaganlarning θ o'rtachasi, og'ishi va soni.

    T-ball guruhga nisbatan o'lchanadi, shuning uchun statistika har
    natijada qaytadan olinadi: guruh o'sgani sayin baho aniqlashadi.
    """
    qatorlar = (await session.execute(
        select(MockAttempt.rasch_theta).where(
            MockAttempt.mock_id == mock_id,
            MockAttempt.is_finished.is_(True),
            MockAttempt.rasch_theta.isnot(None),
        ))).scalars().all()

    thetalar = [float(t) for t in qatorlar if t is not None]
    soni = len(thetalar)
    if soni == 0:
        return 0.0, 0.0, 0
    orta = sum(thetalar) / soni
    if soni < 2:
        return orta, 0.0, soni
    dispersiya = sum((t - orta) ** 2 for t in thetalar) / (soni - 1)
    return orta, dispersiya ** 0.5, soni


async def natija(session: AsyncSession, attempt: MockAttempt,
                 saqla: bool = False, vaqt_tugadi: bool = False) -> me.Natija:
    """Urinish natijasini hisoblaydi; `saqla=True` bo'lsa bazaga yozadi."""
    items = await slotlar(session, attempt.mock_id)
    poz = pozitsiyalar_yasa(items)
    berilgan = await javoblar(session, attempt)

    for p in poz:
        j = berilgan.get((p.slot_no, p.part))
        if j is not None:
            p.javob = j.answer_raw
            p.seconds = j.seconds or 0

    jami_sekund = attempt.total_seconds or int(
        (datetime.utcnow() - attempt.started_at).total_seconds()
    )
    n = me.hisobla(poz, jami_sekund=jami_sekund, vaqt_tugadi=vaqt_tugadi)

    if saqla:
        for p in poz:
            j = berilgan.get((p.slot_no, p.part))
            if j is None:
                continue
            j.is_correct = p.togri
            j.ball_earned = p.olingan_ball

        baho = rasch_baho(poz)
        attempt.rasch_theta = baho.theta
        attempt.rasch_xato = baho.xato
        attempt.rasch_kutilgan = rasch.kutilgan_ball(baho.theta, _rasch_savollar(poz))

        attempt.ball = n.ball
        attempt.max_ball = n.maksimal_ball
        attempt.percent = n.percent
        attempt.correct_count = n.togri
        attempt.wrong_count = n.xato
        attempt.blank_count = n.bosh
        attempt.total_seconds = jami_sekund
        attempt.timed_out = vaqt_tugadi
        attempt.is_finished = True
        attempt.finished_at = datetime.utcnow()

        # T-ball: θ guruh ichida standartlashtiriladi. Statistika shu
        # urinish yakunlangan deb belgilangandan KEYIN olinadi — o'quvchi
        # o'zini ham guruh ichida ko'rishi kerak. Guruh kichik bo'lsa
        # (yoki hamma bir xil natija ko'rsatib σ=0 chiqsa) taxminiy
        # shkala qoladi va natijada shu ochiq aytiladi.
        orta, ogish, soni = await guruh_statistikasi(session, attempt.mock_id)
        if soni >= me.GURUH_MIN and ogish > 0:
            n.t_ball = me.t_ball(baho.theta, orta, ogish)
            n.t_taxminiy = False
        n.guruh_soni = soni
        n.daraja = me.daraja(n.t_ball)

        attempt.level = n.daraja
        attempt.t_ball = n.t_ball
        attempt.t_guruh = soni
        await session.commit()

    return n


# ---------------------------------------------------------------------------
# Qo'lda mock yaratish (admin)
# ---------------------------------------------------------------------------
# Bu yerdagi mock savol bankasiga bog'lanmaydi: savollar PDF da, botda
# faqat KALIT bor. Shuning uchun har qanday tayyor test — o'z varianti,
# boshqa markaz testi, vebinar ishi — botda tekshiriladigan bo'ladi.

# Rasmiy MS tuzilmasi: 32 ta Y-1 (10 tasi 1,3; 22 tasi 2,2),
# 3 ta Y-2 (2,2), 10 ta ochiq (1,5+1,7) = 100,0 ball
MS_STRUKTURA = (
    [("Y-1", "1,3")] * 10 + [("Y-1", "2,2")] * 22
    + [("Y-2", "2,2")] * 3
    + [("O", "1,5+1,7")] * 10
)

# Fandan klaviatura turini aniqlash: matematika/fizika/kimyo — formulali
# javob, qolganlari — matn. `keyboard_mode` bilan qo'lda bekor qilinadi.
MATEMATIK_FANLAR = {"math", "matematika", "fizika", "physics", "kimyo", "chemistry"}

# Tarixda javob — ism, joy nomi yoki sana. Telefonning oddiy klaviaturasi
# kerak, lekin ikkita narsa unda qiyin: oʻzbek `oʻ`/`gʻ` harflari va rim
# raqamlari («Muhammad Rahimxon II»). Shuning uchun alohida tur.
TARIX_FANLAR = {"history", "tarix"}


def klaviatura_turi(mock: MockTest, subject_code: Optional[str]) -> str:
    """Javob varaqasi qanday klaviatura ochishi.

    'math'  — formulali javob (matematika, fizika, kimyo);
    'tarix' — matn klaviaturasi + `oʻ gʻ ʼ` va rim raqamlari yordamchisi;
    'text'  — sof matn, hech qanday yordamchisiz.
    """
    if (mock.keyboard_mode or "auto") != "auto":
        return mock.keyboard_mode
    kod = (subject_code or "").lower()
    if kod in MATEMATIK_FANLAR:
        return "math"
    if kod in TARIX_FANLAR:
        return "tarix"
    return "text"


def struktura_yasa(yopiq: int, ochiq: int, yopiq_ball: float = 1.0,
                   ochiq_ball: tuple[float, float] = (1.0, 1.0)) -> list[tuple[str, str]]:
    """Erkin tuzilma: N ta yopiq + M ta ochiq savol.

    Rasmiy MS varianti uchun `MS_STRUKTURA` ishlatiladi; bu esa boshqa
    testlar uchun (o'qituvchining o'z ishi, vebinar mashqi).
    """
    ball = f"{yopiq_ball:g}".replace(".", ",")
    a, b = (f"{x:g}".replace(".", ",") for x in ochiq_ball)
    return [("Y-1", ball)] * yopiq + [("O", f"{a}+{b}")] * ochiq


async def kod_band(session: AsyncSession, kod: str,
                   bundan_tashqari: Optional[int] = None) -> bool:
    q = select(MockTest).where(MockTest.code == kod)
    if bundan_tashqari:
        q = q.where(MockTest.id != bundan_tashqari)
    return (await session.execute(q)).scalar_one_or_none() is not None


async def kod_bilan_top(session: AsyncSession, kod: str) -> Optional[MockTest]:
    """Kod bo'yicha mock. E'lon qilinmagan mock ham kod bilan ochiladi —
    yopiq tarqatish shu bilan ishlaydi."""
    return (await session.execute(
        select(MockTest).where(MockTest.code == str(kod).strip())
    )).scalar_one_or_none()


async def mock_yarat(session: AsyncSession, *, nom: str, subject_id: int,
                     struktura: list[tuple[str, str]],
                     kalitlar: dict[tuple[int, str], str],
                     kod: Optional[str] = None, vaqt_daqiqa: int = 150,
                     qiyinlik: str = "o'rta",
                     yaratuvchi: Optional[int] = None,
                     slug: Optional[str] = None) -> MockTest:
    """Kalit asosida yangi mock yaratadi (savollarsiz).

    E'lon qilinmagan holatda yaratiladi: admin kalitni jadvalda tekshirib,
    keyin o'zi ochadi.
    """
    jami_ball = sum(sum(b for _p, b in me.ball_qismlari(ball))
                    for _kind, ball in struktura)

    mock = MockTest(
        slug=slug or f"qol-{int(datetime.utcnow().timestamp())}",
        name=nom,
        subject_id=subject_id,
        difficulty=qiyinlik,
        version=1,
        total_ball=round(jami_ball, 1),
        question_count=len(struktura),
        time_limit_min=vaqt_daqiqa,
        is_published=False,
        entry_mode="submit",          # savol matni yo'q — faqat javob varaqasi
        access_level="free",
        analysis_level="premium",
        code=kod,
        is_manual=True,
        created_by=yaratuvchi,
        created_at=datetime.utcnow().isoformat(sep=" ", timespec="seconds"),
    )
    session.add(mock)
    await session.commit()
    await session.refresh(mock)

    for slot_no, (kind, ball) in enumerate(struktura, 1):
        session.add(MockTestItem(
            mock_id=mock.id,
            slot_no=slot_no,
            test_kind=kind,
            ball=ball,
            section="Umumiy",
            answer_key=me.kalitni_yig(kalitlar, slot_no, kind) or "",
        ))
    await session.commit()
    return mock


async def kalitni_yangila(session: AsyncSession, mock: MockTest,
                          kalitlar: dict[tuple[int, str], str]) -> int:
    """Mavjud mockning kalitini almashtiradi. Nechta slot to'ldirilgani
    qaytadi — admin yetishmaganini darhol ko'radi."""
    items = await slotlar(session, mock.id)
    toldirilgan = 0
    for it in items:
        yangi = me.kalitni_yig(kalitlar, it.slot_no, it.test_kind)
        if yangi:
            it.answer_key = yangi
            toldirilgan += 1
    await session.commit()
    return toldirilgan


def kalit_holati(struktura_items, kalitlar: dict[tuple[int, str], str]) -> dict:
    """Kiritilgan kalitni tuzilma bilan solishtiradi (saqlashdan oldingi
    ko'rik). Nima to'ldirilgani, nima yetishmagani, nima ortiqcha."""
    toliq, yetishmaydi = [], []
    for it in struktura_items:
        kind = it[0] if isinstance(it, tuple) else it.test_kind
        slot = struktura_items.index(it) + 1 if isinstance(it, tuple) else it.slot_no
        if me.kalitni_yig(kalitlar, slot, kind):
            toliq.append(slot)
        else:
            yetishmaydi.append(slot)

    kutilgan = {s for s in toliq} | {s for s in yetishmaydi}
    ortiqcha = sorted({slot for slot, _p in kalitlar if slot not in kutilgan})
    return {"toliq": toliq, "yetishmaydi": yetishmaydi, "ortiqcha": ortiqcha}


# ---------------------------------------------------------------------------
# Rasch bahosi
# ---------------------------------------------------------------------------
# Nega kerak. Xom ball variantga bog'liq: «murakkab» variantda 55 ball
# olish «sodda» variantdagi 65 balldan kuchliroq natija bo'lishi mumkin.
# Rasch qobiliyatni (θ) savol qiyinligi bilan bitta shkalada o'lchaydi,
# shuning uchun MS-M-01 va MS-M-02 natijalari solishtiriladigan bo'ladi.
#
# ⚠️ Cheklov (`rasch.py` da batafsil): bitta variant ichida θ faqat
# to'g'ri javoblar og'irliklari yig'indisiga bog'liq — «qaysi savolni
# yechgani» ni farqlamaydi. Ya'ni Rasch xom ballni ANIQLASHTIRMAYDI,
# u faqat variantlararo solishtirishni beradi.

def _rasch_savollar(pozitsiyalar: list[me.Pozitsiya]) -> list[rasch.Savol]:
    """Pozitsiyalarni Rasch savollariga aylantiradi.

    Qiyinlik rasmiy ball og'irligidan olinadi (1,3 → oson, 2,2 → qiyin) —
    javoblar to'plangach `tools/rasch_calibrate.py` bilan qayta hisoblanadi.
    """
    return [
        rasch.Savol(
            id=p.slot_no,
            ball=p.ball,
            b=rasch.qiyinlik_ballan(p.ball),
            taxminiy_ball=False,
        )
        for p in pozitsiyalar
    ]


def rasch_baho(pozitsiyalar: list[me.Pozitsiya]) -> rasch.Natija:
    """Urinishning Rasch bahosi. Javobsiz pozitsiya xato deb qaraladi —
    baholashda «bo'sh» ham ball bermaydi."""
    savollar = _rasch_savollar(pozitsiyalar)
    javoblar = [p.togri for p in pozitsiyalar]
    return rasch.baho(savollar, javoblar)


async def oldingi_urinish(session: AsyncSession, user: User,
                          attempt: MockAttempt) -> Optional[MockAttempt]:
    """Shu foydalanuvchining shundan oldingi yakunlangan mock urinishi
    (fandan qat'i nazar) — o'sish/tushishni ko'rsatish uchun.

    Tartib faqat vaqtga tayanmaydi: ketma-ket topshirilgan ikki urinishning
    `finished_at` i bir soniyaga to'g'ri kelishi mumkin. Bunday holatda
    `id` ajratadi — u har doim o'sib boradi.
    """
    joriy_vaqt = attempt.finished_at or datetime.utcnow()
    return (await session.execute(
        select(MockAttempt).where(
            MockAttempt.user_id == user.id,
            MockAttempt.is_finished == True,
            MockAttempt.id != attempt.id,
            or_(
                MockAttempt.finished_at < joriy_vaqt,
                and_(MockAttempt.finished_at == joriy_vaqt,
                     MockAttempt.id < attempt.id),
            ),
        ).order_by(MockAttempt.finished_at.desc(), MockAttempt.id.desc()).limit(1)
    )).scalar_one_or_none()


# ---------------------------------------------------------------------------
# Reyting
# ---------------------------------------------------------------------------

async def reyting(session: AsyncSession, mock_id: int,
                  limit: int = 10) -> list[dict]:
    """Bitta variant bo'yicha qatnashchilar jadvali.

    Tartib: ball bo'yicha, teng bo'lsa **tezroq tugatgan** yuqorida —
    imtihonda vaqt ham natijaning bir qismi.

    Har foydalanuvchining faqat **eng yaxshi** urinishi olinadi: uchta
    urinish qilgan odam jadvalni egallab qo'ymaydi.
    """
    urinishlar = (await session.execute(
        select(MockAttempt, User)
        .join(User, User.id == MockAttempt.user_id)
        .where(MockAttempt.mock_id == mock_id, MockAttempt.is_finished == True)
        .order_by(MockAttempt.ball.desc(), MockAttempt.total_seconds.asc())
    )).all()

    eng_yaxshi: dict[int, tuple] = {}
    for a, u in urinishlar:
        if a.user_id not in eng_yaxshi:
            eng_yaxshi[a.user_id] = (a, u)

    saralangan = sorted(
        eng_yaxshi.values(),
        key=lambda x: (-(x[0].ball or 0), x[0].total_seconds or 0),
    )

    jadval = []
    for orin, (a, u) in enumerate(saralangan, 1):
        jadval.append({
            "orin": orin,
            "user_id": u.id,
            "ism": (u.first_name or "Anonim").strip(),
            "ball": round(a.ball or 0, 1),
            "percent": round(a.percent or 0, 1),
            "togri": a.correct_count or 0,
            # T-ball — e'lon qilinadigan rasmiy raqam. `testni_yop`
            # uni butun guruh bo'yicha qayta hisoblab qo'yadi.
            "t_ball": round(a.t_ball, 1) if a.t_ball is not None else None,
            "daraja": a.level or "—",
            "sekund": a.total_seconds or 0,
            "urinish_id": a.id,
        })
    return jadval[:limit] if limit else jadval


def natija_ochiqmi(mock: MockTest) -> bool:
    """O'quvchi to'liq natijani ko'ra oladimi.

    `result_mode = 'after_close'` bo'lsa, o'quvchi yakunlagach faqat
    **ballini** ko'radi. Tahlil, javoblar xaritasi va reyting admin
    testni yopgandan keyin ochiladi — jonli mock kunida hamma bir vaqtda
    ishlashi va natija birdan e'lon qilinishi uchun.
    """
    if (mock.result_mode or "instant") != "after_close":
        return True
    return mock.closed_at is not None


def kalit_ochiqmi(mock: MockTest) -> bool:
    """To'g'ri javoblarni o'quvchiga ko'rsatish mumkinmi.

    Faqat admin testni YOPGANDAN keyin. Sabab jonli mock kunida:
    birinchi bo'lib tugatgan o'quvchi kalitni ko'rsa, uni kanalga
    tashlashi mumkin va qolganlar uchun mock ma'nosini yo'qotadi.

    `natija_ochiqmi` dan qat'iyroq: u `result_mode='instant'` bo'lsa
    darhol ochadi, kalit esa unda ham yopiq turadi. Ball va tahlil —
    o'quvchining O'Z natijasi, kalit esa hammaniki.
    """
    return mock.closed_at is not None


def ball_ochiqmi(mock: MockTest, n: me.Natija) -> bool:
    """T-ballni ko'rsatish mumkinmi. IKKALA shart ham bajarilishi kerak.

    1) Natija rejimi ochiq (`natija_ochiqmi`) — jonli mock kuni admin
       testni yopmaguncha hech kim ball ko'rmaydi.
    2) Guruh statistikasi yetarli (`t_taxminiy` False).

    Ikkinchi shart nega muhim. T-ball bitta odamdan chiqmaydi: u guruh
    o'rtachasi (mu) va og'ishiga (sigma) nisbatan o'lchanadi. Guruh
    `GURUH_MIN` ga to'lmaguncha kod `t_ball_taxminiy(percent)` ni
    ishlatadi — bu foizdan to'qilgan raqam, sertifikat balli emas, lekin
    undan daraja va OTM balli ham chiqarilardi. Shunday raqamni
    ko'rsatgandan ko'ra ko'rsatmagan yaxshi.
    """
    return natija_ochiqmi(mock) and not n.t_taxminiy


async def t_ballarni_qayta_hisobla(session: AsyncSession, mock_id: int) -> int:
    """Guruh to'lgach BARCHA yakunlangan urinishlarning T-ballini yangilaydi.

    Nega kerak. `natija(saqla=True)` T-ballni urinish YAKUNLANGAN
    paytdagi guruhdan oladi. Birinchi 14 kishi uchun guruh yetmaydi va
    ularda taxminiy shkala saqlanib qoladi — keyin hech qachon qayta
    hisoblanmasdi. Test yopilganda guruh to'liq bo'ladi; eski urinishlar
    ham shu yakuniy mu va sigma bilan qayta o'lchanmasa, guruhga eskirgan,
    o'zaro solishtirib bo'lmaydigan ballar e'lon qilinardi.

    Javoblar QAYTA baholanmaydi: theta allaqachon saqlangan, faqat shkala
    almashadi. Shuning uchun bu amal xavfsiz va takrorlanadigan.
    """
    orta, ogish, soni = await guruh_statistikasi(session, mock_id)
    if soni < me.GURUH_MIN or ogish <= 0:
        return 0

    urinishlar = (await session.execute(
        select(MockAttempt).where(
            MockAttempt.mock_id == mock_id,
            MockAttempt.is_finished.is_(True),
            MockAttempt.rasch_theta.isnot(None),
        ))).scalars().all()

    for u in urinishlar:
        u.t_ball = me.t_ball(float(u.rasch_theta), orta, ogish)
        u.level = me.daraja(u.t_ball)
        u.t_guruh = soni
    await session.commit()
    return len(urinishlar)


async def testni_yop(session: AsyncSession, mock: MockTest) -> int:
    """Testni yopadi: natijalar ochiladi, yangi urinish qabul qilinmaydi.

    Tugatilmagan urinishlar ham yakunlanadi — aks holda ular abadiy
    «davom etmoqda» holatida qolib, reytingga tushmaydi.
    """
    hozir = datetime.utcnow()
    mock.closed_at = hozir
    mock.code_active_until = hozir

    tugallanmagan = (await session.execute(
        select(MockAttempt).where(
            MockAttempt.mock_id == mock.id, MockAttempt.is_finished == False)
    )).scalars().all()

    for urinish in tugallanmagan:
        await natija(session, urinish, saqla=True, vaqt_tugadi=True)

    await session.commit()

    # Guruh endi to'liq — eski urinishlarning T-balli ham shu yakuniy
    # mu va sigma bilan qayta o'lchanadi. Tugallanmaganlarni yakunlash
    # siklidan KEYIN chaqiriladi, aks holda ular guruhdan tashqarida
    # qolardi.
    await t_ballarni_qayta_hisobla(session, mock.id)
    return len(tugallanmagan)


def reyting_matni(mock: MockTest, jadval: list[dict], jami: int,
                  limit: int = 20) -> str:
    """Guruhga yuboriladigan umumiy natija matni."""
    if not jadval:
        return f"🎓 <b>{mock.name}</b>\n\nBu testni hech kim yakunlamadi."

    # E'lon qilinadigan raqam — T-ball (rasmiy shkala). Xom ball ichki
    # hisob: variantlar orasida solishtirib bo'lmaydi. T-ball hali
    # hisoblanmagan bo'lsa (guruh yetmagan) to'g'ri javoblar soni bilan
    # cheklanamiz — to'qilgan raqam e'lon qilinmaydi.
    tballar = [q["t_ball"] for q in jadval if q.get("t_ball") is not None]

    if tballar:
        ortacha = round(sum(tballar) / len(tballar), 1)
        sarlavha = (f"o'rtacha T-ball: <b>{ortacha:g}</b> · "
                    f"eng yuqori: <b>{max(tballar):g}</b>")
    else:
        togrilar = [q.get("togri", 0) for q in jadval]
        sarlavha = (f"o'rtacha to'g'ri javob: "
                    f"<b>{round(sum(togrilar) / len(togrilar), 1):g}</b>")

    matn = (f"🎓 <b>{mock.name} — NATIJALAR</b>\n"
            f"Qatnashchilar: <b>{jami}</b> · {sarlavha}\n\n")
    medal = {1: "🥇", 2: "🥈", 3: "🥉"}
    for q in jadval[:limit]:
        belgi = medal.get(q["orin"], f"{q['orin']}.")
        if q.get("t_ball") is not None:
            baho = f"<b>{q['t_ball']:g} T-ball</b> ({q['daraja']})"
        else:
            baho = f"<b>{q.get('togri', 0)}</b> ta to'g'ri"
        matn += f"{belgi} {q['ism'][:24]} — {baho}\n"
    if jami > limit:
        matn += f"\n… va yana {jami - limit} qatnashchi\n"

    matn += ("\n📊 Har kim o'z tahlilini botda ko'radi: bo'lim kesimi, "
             "xato sababi va tayyorgarlik rejasi.")
    return matn


async def qatnashchilar(session: AsyncSession, mock_id: int) -> list[dict]:
    """Admin uchun to'liq ro'yxat — **hamma** urinish, cheklovsiz.

    Reytingdan farqi: bu yerda har urinish alohida qator (bir odam uch
    marta ishlagan bo'lsa uchtasi ham ko'rinadi), telefon raqami va
    yakunlash vaqti ham bor.
    """
    satrlar = (await session.execute(
        select(MockAttempt, User)
        .join(User, User.id == MockAttempt.user_id)
        .where(MockAttempt.mock_id == mock_id, MockAttempt.is_finished == True)
        .order_by(MockAttempt.ball.desc(), MockAttempt.total_seconds.asc())
    )).all()

    natija = []
    for orin, (a, u) in enumerate(satrlar, 1):
        natija.append({
            "orin": orin,
            "user_id": u.id,
            "tg_id": u.tg_user_id,
            "ism": (u.first_name or "Anonim").strip(),
            "telefon": u.phone or "—",
            "ball": round(a.ball or 0, 1),
            "percent": round(a.percent or 0, 1),
            "daraja": a.level or "—",
            "togri": a.correct_count or 0,
            "xato": a.wrong_count or 0,
            "bosh": a.blank_count or 0,
            "sekund": a.total_seconds or 0,
            "yakunlagan": a.finished_at,
            "vaqt_tugadi": bool(a.timed_out),
            "urinish_id": a.id,
        })
    return natija


async def qatnashchi_javoblari(session: AsyncSession, attempt_id: int) -> list[dict]:
    """Bitta qatnashchining har pozitsiya bo'yicha javobi va vaqti.

    «Qachon to'g'ri topgan» shu yerdan ko'rinadi: `answered_at`.
    """
    urinish = await urinish_ol(session, attempt_id)
    if urinish is None:
        return []
    items = await slotlar(session, urinish.mock_id)
    poz = pozitsiyalar_yasa(items)
    berilgan = await javoblar(session, urinish)

    natija = []
    for p in poz:
        j = berilgan.get((p.slot_no, p.part))
        if j is not None:
            p.javob = j.answer_raw
            p.seconds = j.seconds or 0
        natija.append({
            "belgi": p.belgi,
            "javob": p.javob or "",
            "kalit": p.kalit,
            "holat": "togri" if p.togri else ("bosh" if p.javobsiz else "xato"),
            "ball": p.olingan_ball,
            "sekund": p.seconds,
            "vaqt": j.answered_at if j is not None else None,
        })
    return natija


async def reytingdagi_orin(session: AsyncSession, mock_id: int,
                           user_id: int) -> Optional[dict]:
    """Foydalanuvchining shu variantdagi o'rni (jadval tashqarisida qolsa ham)."""
    toliq = await reyting(session, mock_id, limit=0)
    for qator in toliq:
        if qator["user_id"] == user_id:
            qator["jami"] = len(toliq)
            return qator
    return None


# ---------------------------------------------------------------------------
# Taqqoslash va tavsiyalar
# ---------------------------------------------------------------------------

async def taqqoslash(session: AsyncSession, mock_id: int, ball: float) -> Optional[dict]:
    """Shu mockni ishlagan boshqalar bilan taqqoslash.

    Ikki kishidan kam bo'lsa None — "o'rtacha" bir kishidan chiqmaydi.
    """
    ballar = list((await session.execute(
        select(MockAttempt.ball).where(
            MockAttempt.mock_id == mock_id, MockAttempt.is_finished == True
        )
    )).scalars().all())
    if len(ballar) < 2:
        return None

    pastroq = sum(1 for b in ballar if b < ball)
    return {
        "qatnashchi": len(ballar),
        "ortacha": round(sum(ballar) / len(ballar), 1),
        "eng_yuqori": round(max(ballar), 1),
        "foiz_orin": round(100 * pastroq / len(ballar)),
    }


async def usul_nomlari(session: AsyncSession, ids: list[int]) -> dict[int, str]:
    if not ids:
        return {}
    rows = (await session.execute(
        select(MethodType).where(MethodType.id.in_(ids))
    )).scalars().all()
    return {r.id: (getattr(r, "name", None) or f"#{r.id}") for r in rows}


async def retest_savollari(session: AsyncSession, n: me.Natija,
                           limit: int = 10) -> list[Test]:
    """Xato qilingan usul turlari bo'yicha yangi mashq savollari.

    Mock savollarining o'zi takrorlanmaydi — maqsad kalitni yodlash emas,
    o'sha usulni boshqa savolda qo'llay olish.
    """
    usullar = [mt for mt, _ in n.usul_bosliqlari][:6]
    if not usullar:
        return []
    q = (
        select(Test)
        # Mock varaqasi variantli savolga qurilgan.
        .where(Test.is_published == True, Test.answer_kind == "mcq",
               Test.method_type_id.in_(usullar))
        .order_by(func.random())
        .limit(limit)
    )
    return list((await session.execute(q)).scalars().all())
