# -*- coding: utf-8 -*-
"""Xatolar matritsasi — qaysi mavzuda, qaysi qism-mavzuda, qaysi usulda xato.

Nega kerak. «Falonchi 62% ishladi» degan raqam bilan hech narsa qilib
bo'lmaydi: nimani o'qish kerakligi ko'rinmaydi. Matritsa esa aniq manzil
beradi — mavzu → qism-mavzu → **usul**. Usul darajasida ko'rish muhim:
o'quvchi «Algebra» ni bilishi, lekin «kvadrat tenglamani diskriminant
bilan yechish» usulida doim yiqilishi mumkin.

Ma'lumot allaqachon bazada: har javob `test_attempts` ga yoziladi, har
savolda esa `method_type_id` bor (30 095 / 30 715 savolda to'ldirilgan).
Shuning uchun bu modul hech narsa yozmaydi — faqat o'qib, hisoblab beradi.

Ikki foydalanuvchisi bor:
  • admin — `/matritsa` buyrug'i bilan bitta o'quvchining yoki umumiy kesim;
  • mutaxassis digesti — har uch kunda premium o'quvchilar bo'yicha.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import Integer, cast, func, select

from bot.database import (
    MethodType, Subtopic, Test, TestAttempt, Topic, User,
)

# Shundan kam urinish bo'lsa foiz ishonchsiz — matritsada ko'rsatilmaydi.
# Bitta xato «0% o'zlashtirildi» degani emas.
MIN_URINISH = 3

# Qator shu foizdan past bo'lsa — zaif deb belgilanadi
ZAIF_CHEGARA = 60.0


@dataclass
class Qator:
    """Matritsaning bitta qatori: bitta usul bo'yicha kesim."""
    mavzu: str
    qism_mavzu: str
    usul: str
    urinish: int
    togri: int

    @property
    def foiz(self) -> float:
        return round(100 * self.togri / self.urinish, 1) if self.urinish else 0.0

    @property
    def zaifmi(self) -> bool:
        return self.foiz < ZAIF_CHEGARA

    @property
    def belgi(self) -> str:
        return "🔴" if self.foiz < 40 else ("🟡" if self.zaifmi else "🟢")


def _fan_sharti(subject_id: Optional[int]):
    """Fan bo'yicha suzgich — `TestAttempt.topic_id` orqali.

    Nega `Topic.subject_id` ga to'g'ridan-to'g'ri emas. Har kesimda
    `Topic` boshqa yo'l bilan ulanadi (biri `MethodType.topic_id`,
    biri `TestAttempt.topic_id`); bitta shart hammasiga to'g'ri
    kelishi uchun urinishning o'z mavzusi bo'yicha suziladi.
    """
    return TestAttempt.topic_id.in_(
        select(Topic.id).where(Topic.subject_id == subject_id))


async def matritsa(session, user_id: Optional[int] = None, kunlar: int = 60,
                   min_urinish: int = MIN_URINISH,
                   subject_id: Optional[int] = None) -> list[Qator]:
    """Usul kesimidagi natijalar, eng zaifi yuqorida.

    `user_id` berilmasa — hamma o'quvchilar bo'yicha umumiy kesim
    (qaysi usul ko'pchilikni qiynayotgani ko'rinadi).

    `subject_id` berilsa — faqat o'sha fan. Mutaxassis o'z faniga
    biriktirilgan: fizika mutaxassisi tarix natijalarini ko'rmasin.
    """
    chegara = datetime.utcnow() - timedelta(days=kunlar)

    sorov = (
        select(
            Topic.name_uz_lat,
            Subtopic.name,
            MethodType.name,
            func.count(TestAttempt.id),
            func.sum(cast(func.coalesce(TestAttempt.is_correct, 0), Integer)),
        )
        .select_from(TestAttempt)
        .join(Test, Test.id == TestAttempt.test_id)
        .join(MethodType, MethodType.id == Test.method_type_id)
        .outerjoin(Subtopic, Subtopic.id == MethodType.subtopic_id)
        .outerjoin(Topic, Topic.id == MethodType.topic_id)
        .where(TestAttempt.attempted_at >= chegara)
        .group_by(Topic.name_uz_lat, Subtopic.name, MethodType.name)
        .having(func.count(TestAttempt.id) >= min_urinish)
    )
    if user_id is not None:
        sorov = sorov.where(TestAttempt.user_id == user_id)
    if subject_id:
        sorov = sorov.where(_fan_sharti(subject_id))

    qatorlar = [
        Qator(mavzu=m or "—", qism_mavzu=q or "—", usul=u or "—",
              urinish=int(n or 0), togri=int(t or 0))
        for m, q, u, n, t in (await session.execute(sorov)).all()
    ]
    qatorlar.sort(key=lambda x: (x.foiz, -x.urinish))
    return qatorlar


async def mavzu_kesimi(session, user_id: Optional[int] = None,
                       kunlar: int = 60,
                       min_urinish: int = 1,
                       subject_id: Optional[int] = None) -> list[Qator]:
    """Mavzu darajasidagi qisqa kesim (usulga bo'lmasdan)."""
    chegara = datetime.utcnow() - timedelta(days=kunlar)
    sorov = (
        select(
            Topic.name_uz_lat,
            func.count(TestAttempt.id),
            func.sum(cast(func.coalesce(TestAttempt.is_correct, 0), Integer)),
        )
        .select_from(TestAttempt)
        .outerjoin(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.attempted_at >= chegara)
        .group_by(Topic.name_uz_lat)
        .having(func.count(TestAttempt.id) >= min_urinish)
    )
    if user_id is not None:
        sorov = sorov.where(TestAttempt.user_id == user_id)
    if subject_id:
        sorov = sorov.where(_fan_sharti(subject_id))
    qatorlar = [
        Qator(mavzu=m or "—", qism_mavzu="", usul="", urinish=int(n or 0),
              togri=int(t or 0))
        for m, n, t in (await session.execute(sorov)).all()
    ]
    qatorlar.sort(key=lambda x: (x.foiz, -x.urinish))
    return qatorlar


async def kesim(session, user_id: Optional[int] = None, kunlar: int = 60,
                subject_id: Optional[int] = None
                ) -> tuple[list[Qator], str]:
    """Eng batafsil mavjud kesim: usul bo'lmasa mavzu darajasiga tushadi.

    Eski «seed» savollarda usul biriktirilmagan. Faqat usul kesimiga
    tayanilsa, bunday o'quvchida ekran bo'sh chiqadi va admin «matritsa
    ishlamayapti» deb o'ylaydi. Shuning uchun daraja ham qaytariladi.
    """
    qatorlar = await matritsa(session, user_id=user_id, kunlar=kunlar,
                              subject_id=subject_id)
    if qatorlar:
        return qatorlar, "usul"

    qatorlar = await mavzu_kesimi(session, user_id=user_id, kunlar=kunlar,
                                  subject_id=subject_id)
    return qatorlar, "mavzu"


def matn(qatorlar: list[Qator], sarlavha: str, chegara: int = 12,
         daraja: str = "usul") -> str:
    """Matritsani Telegram xabari qilib chizadi."""
    if not qatorlar:
        return (f"📊 <b>{sarlavha}</b>\n\n"
                f"Hozircha yetarli ma'lumot yo'q "
                f"(usul bo'yicha kamida {MIN_URINISH} ta urinish kerak).")

    zaif = [q for q in qatorlar if q.zaifmi]
    izoh = ("Usul kesimi" if daraja == "usul"
            else "Mavzu kesimi (bu javoblarda usul biriktirilmagan)")
    satrlar = [f"📊 <b>{sarlavha}</b>",
               f"<i>{izoh} · zaif: {len(zaif)} / {len(qatorlar)}</i>", ""]

    oxirgi_mavzu = None
    for q in qatorlar[:chegara]:
        if q.mavzu != oxirgi_mavzu:
            satrlar.append(f"<b>{q.mavzu}</b>")
            oxirgi_mavzu = q.mavzu
        if not q.usul:                       # mavzu darajasidagi kesim
            satrlar[-1] = (f"{q.belgi} <b>{q.mavzu}</b> "
                           f"<code>{q.foiz:>5.1f}%</code> "
                           f"({q.togri}/{q.urinish})")
            continue
        joy = f" · {q.qism_mavzu}" if q.qism_mavzu and q.qism_mavzu != "—" else ""
        satrlar.append(f"{q.belgi} {q.usul}{joy}\n"
                       f"     <code>{q.foiz:>5.1f}%</code> "
                       f"({q.togri}/{q.urinish})")

    if len(qatorlar) > chegara:
        satrlar.append(f"\n<i>… yana {len(qatorlar) - chegara} ta usul</i>")
    return "\n".join(satrlar)


async def digest(session, kunlar: int = 3, limit: int = 15,
                 subject_id: Optional[int] = None) -> str:
    """Mutaxassis uchun uch kunlik hisobot: premium o'quvchilar natijasi.

    Faqat SHU davrda ishlagan o'quvchilar ko'rsatiladi — jimlar ro'yxatni
    to'ldirib, ishlaganlarni ko'rinmas qilib qo'ymasin.
    """
    chegara = datetime.utcnow() - timedelta(days=kunlar)

    sorov = (
        select(
            User.id, User.first_name, User.tg_user_id,
            func.count(TestAttempt.id),
            func.sum(cast(func.coalesce(TestAttempt.is_correct, 0), Integer)),
        )
        .select_from(TestAttempt)
        .join(User, User.id == TestAttempt.user_id)
        .where(TestAttempt.attempted_at >= chegara,
               User.premium_until.isnot(None),
               User.premium_until > datetime.utcnow())
        .group_by(User.id, User.first_name, User.tg_user_id)
    )
    if subject_id:
        sorov = sorov.where(_fan_sharti(subject_id))
    qatorlar = (await session.execute(sorov)).all()
    if not qatorlar:
        return (f"🧑‍🏫 <b>Mutaxassis hisoboti · {kunlar} kun</b>\n\n"
                "Bu davrda premium o'quvchilardan hech kim test ishlamadi.")

    qatorlar = sorted(qatorlar, key=lambda r: (r[4] or 0) / max(1, r[3]))
    satrlar = [f"🧑‍🏫 <b>Mutaxassis hisoboti · so'nggi {kunlar} kun</b>",
               f"<i>Ishlagan premium o'quvchilar: {len(qatorlar)} ta · "
               "eng past aniqlik yuqorida</i>", ""]

    for _uid, ism, tg, soni, togri in qatorlar[:limit]:
        foiz = round(100 * (togri or 0) / soni, 1) if soni else 0.0
        belgi = "🔴" if foiz < 40 else ("🟡" if foiz < 60 else "🟢")
        satrlar.append(f"{belgi} <b>{ism or 'Ismsiz'}</b> · "
                       f"<code>{foiz:>5.1f}%</code> ({togri}/{soni}) · "
                       f"<code>{tg}</code>")

    zaif_usullar = await matritsa(session, kunlar=kunlar, min_urinish=5,
                                  subject_id=subject_id)
    if zaif_usullar:
        satrlar.append("\n<b>Ko'pchilikni qiynayotgan usullar:</b>")
        for q in zaif_usullar[:5]:
            satrlar.append(f"{q.belgi} {q.usul} — <code>{q.foiz:.1f}%</code> "
                           f"({q.urinish} urinish)")

    satrlar.append("\n<i>Bitta o'quvchi kesimi: "
                   "<code>/matritsa &lt;tg_id&gt;</code></i>")
    return "\n".join(satrlar)


# ---------------------------------------------------------------------------
# KIM oqsayapti — o'quvchi × mavzu kesimi
# ---------------------------------------------------------------------------
#
# Nega alohida kesim kerak. `matritsa()` usul bo'yicha yig'adi va
# «Diskriminant — 34%» deb aytadi, lekin BU KIM ekanini aytmaydi.
# Mutaxassis esa aynan odam bilan ishlaydi: kimga qo'ng'iroq qilish,
# kimga qo'shimcha dars kerakligini bilishi shart.


@dataclass
class OquvchiQatori:
    """Bitta o'quvchining bitta mavzudagi holati."""
    user_id: int
    ism: str
    tg_id: int
    mavzu: str
    urinish: int
    togri: int

    @property
    def foiz(self) -> float:
        return round(100 * self.togri / self.urinish, 1) if self.urinish else 0.0

    @property
    def belgi(self) -> str:
        return "🔴" if self.foiz < 40 else ("🟡" if self.foiz < ZAIF_CHEGARA else "🟢")


async def oqsayotganlar(session, subject_id: Optional[int] = None,
                        kunlar: int = 30, min_urinish: int = MIN_URINISH,
                        chegara: float = ZAIF_CHEGARA) -> list[OquvchiQatori]:
    """Kim qaysi mavzuda oqsayapti — eng past foiz yuqorida.

    Faqat `chegara` dan past qatorlar qaytadi: yaxshi ishlayotgan
    o'quvchi-mavzu juftliklari ro'yxatni to'ldirib, muammoli joylarni
    ko'rinmas qilib qo'ymasin.
    """
    boshlanish = datetime.utcnow() - timedelta(days=kunlar)

    sorov = (
        select(
            User.id, User.first_name, User.tg_user_id,
            Topic.name_uz_lat,
            func.count(TestAttempt.id),
            func.sum(cast(func.coalesce(TestAttempt.is_correct, 0), Integer)),
        )
        .select_from(TestAttempt)
        .join(User, User.id == TestAttempt.user_id)
        .outerjoin(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.attempted_at >= boshlanish)
        .group_by(User.id, User.first_name, User.tg_user_id, Topic.name_uz_lat)
        .having(func.count(TestAttempt.id) >= min_urinish)
    )
    if subject_id:
        sorov = sorov.where(_fan_sharti(subject_id))

    qatorlar = [
        OquvchiQatori(user_id=uid, ism=ism or "Ismsiz", tg_id=tg,
                      mavzu=mavzu or "—", urinish=int(n or 0),
                      togri=int(t or 0))
        for uid, ism, tg, mavzu, n, t in (await session.execute(sorov)).all()
    ]
    qatorlar = [q for q in qatorlar if q.foiz < chegara]
    qatorlar.sort(key=lambda x: (x.foiz, -x.urinish))
    return qatorlar


def oqsayotganlar_matni(qatorlar: list[OquvchiQatori], sarlavha: str,
                        chegara: int = 15) -> str:
    """Ro'yxatni o'quvchi bo'yicha guruhlab chizadi."""
    if not qatorlar:
        return (f"📉 <b>{sarlavha}</b>\n\n"
                f"Chegaradan past natija yo'q "
                f"(kamida {MIN_URINISH} ta urinish bo'lgan mavzular hisobga olinadi).")

    # O'quvchi bo'yicha guruhlash: bitta odam bir necha mavzuda
    # oqsayotgan bo'lsa, ular yonma-yon tursin — mutaxassis odamni
    # ko'radi, tarqoq qatorlarni emas.
    guruh: dict[int, list[OquvchiQatori]] = {}
    for q in qatorlar:
        guruh.setdefault(q.user_id, []).append(q)

    tartib = sorted(guruh.values(), key=lambda g: min(x.foiz for x in g))

    satrlar = [f"📉 <b>{sarlavha}</b>",
               f"<i>{len(tartib)} o'quvchi · {len(qatorlar)} zaif mavzu</i>", ""]
    korsatilgan = 0
    for g in tartib:
        if korsatilgan >= chegara:
            break
        bosh = g[0]
        satrlar.append(f"👤 <b>{bosh.ism}</b> · <code>{bosh.tg_id}</code>")
        for q in sorted(g, key=lambda x: x.foiz)[:4]:
            satrlar.append(f"   {q.belgi} {q.mavzu} — "
                           f"<code>{q.foiz:>5.1f}%</code> ({q.togri}/{q.urinish})")
            korsatilgan += 1
        satrlar.append("")

    if len(tartib) > chegara:
        satrlar.append(f"<i>… yana {len(tartib) - chegara} o'quvchi</i>")
    satrlar.append("<i>Bitta o'quvchi kesimi: <code>/matritsa &lt;tg_id&gt;</code></i>")
    return "\n".join(satrlar)


# ---------------------------------------------------------------------------
# QAYSI SAVOL yiqityapti — savol darajasidagi kesim
# ---------------------------------------------------------------------------
#
# Ikki xil xabar beradi:
#   • savol qiyin  — ko'pchilik yiqiladi, lekin to'g'ri javob berganlar bor;
#   • savol BUZUQ  — deyarli hech kim topolmaydi (kalit noto'g'ri
#     bo'lishi mumkin). Bunday savol o'quvchini adashtiradi va uni
#     tekshirmasdan qoldirib bo'lmaydi.

# Shuncha urinishdan keyin natija ishonchli deb hisoblanadi
SAVOL_MIN_URINISH = 5

# Shu foizdan past — kalit xato bo'lishi mumkin, tekshirilsin
SHUBHA_CHEGARASI = 15.0


@dataclass
class SavolQatori:
    """Bitta savolning hamma o'quvchilar bo'yicha natijasi."""
    test_id: int
    mavzu: str
    savol: str
    urinish: int
    togri: int

    @property
    def foiz(self) -> float:
        return round(100 * self.togri / self.urinish, 1) if self.urinish else 0.0

    @property
    def shubhali(self) -> bool:
        """Kalit xato bo'lishi mumkin — deyarli hech kim topolmadi."""
        return self.foiz < SHUBHA_CHEGARASI

    @property
    def belgi(self) -> str:
        return "🛑" if self.shubhali else ("🔴" if self.foiz < 40 else "🟡")


async def zaif_savollar(session, subject_id: Optional[int] = None,
                        kunlar: int = 90,
                        min_urinish: int = SAVOL_MIN_URINISH,
                        chegara: float = ZAIF_CHEGARA) -> list[SavolQatori]:
    """Ko'pchilik yiqilayotgan savollar — eng pasti yuqorida."""
    boshlanish = datetime.utcnow() - timedelta(days=kunlar)

    sorov = (
        select(
            Test.id, Topic.name_uz_lat, Test.question_text,
            func.count(TestAttempt.id),
            func.sum(cast(func.coalesce(TestAttempt.is_correct, 0), Integer)),
        )
        .select_from(TestAttempt)
        .join(Test, Test.id == TestAttempt.test_id)
        .outerjoin(Topic, Topic.id == TestAttempt.topic_id)
        .where(TestAttempt.attempted_at >= boshlanish)
        .group_by(Test.id, Topic.name_uz_lat, Test.question_text)
        .having(func.count(TestAttempt.id) >= min_urinish)
    )
    if subject_id:
        sorov = sorov.where(_fan_sharti(subject_id))

    qatorlar = [
        SavolQatori(test_id=tid, mavzu=mavzu or "—",
                    savol=(savol or "").strip(), urinish=int(n or 0),
                    togri=int(t or 0))
        for tid, mavzu, savol, n, t in (await session.execute(sorov)).all()
    ]
    qatorlar = [q for q in qatorlar if q.foiz < chegara]
    qatorlar.sort(key=lambda x: (x.foiz, -x.urinish))
    return qatorlar


def zaif_savollar_matni(qatorlar: list[SavolQatori], sarlavha: str,
                        chegara: int = 12) -> str:
    """Zaif savollar ro'yxatini Telegram xabari qilib chizadi."""
    if not qatorlar:
        return (f"🧪 <b>{sarlavha}</b>\n\n"
                f"Chegaradan past savol yo'q "
                f"(kamida {SAVOL_MIN_URINISH} ta urinish bo'lgan "
                f"savollar hisobga olinadi).")

    shubhali = [q for q in qatorlar if q.shubhali]
    satrlar = [f"🧪 <b>{sarlavha}</b>",
               f"<i>{len(qatorlar)} ta zaif savol</i>"]
    if shubhali:
        satrlar.append(f"🛑 <b>{len(shubhali)} tasida kalit xato bo'lishi "
                       "mumkin</b> — tekshirish kerak")
    satrlar.append("")

    for q in qatorlar[:chegara]:
        qisqa = " ".join(q.savol.split())
        if len(qisqa) > 70:
            qisqa = qisqa[:70] + "…"
        satrlar.append(f"{q.belgi} <code>#{q.test_id}</code> "
                       f"<code>{q.foiz:>5.1f}%</code> ({q.togri}/{q.urinish})\n"
                       f"     <i>{q.mavzu}</i> · {qisqa}")

    if len(qatorlar) > chegara:
        satrlar.append(f"\n<i>… yana {len(qatorlar) - chegara} ta savol</i>")
    return "\n".join(satrlar)
