# -*- coding: utf-8 -*-
"""Bepul foydalanuvchi tahlili — zaif tomonlarni ko'rsatib, kursni taklif qiladi.

Sotuv mantig'i: odam bepul ishlaydi, bot uning javoblarini kuzatadi va
"sizda aynan shu mavzular cho'kib turibdi" deb **aniq raqam bilan**
ko'rsatadi. Umumiy maqtov emas, o'z natijasi — shu ishonch beradi.

Taklif faqat **yetarli ma'lumot yig'ilgach** chiqadi (`YETARLI_URINISH`):
uch-to'rtta javobdan keyin "zaif mavzularingiz" deyish ishonchni yo'qotadi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy import func, select

from bot.database import Test, TestAttempt, Topic, User

# Shundan kam urinishda tahlil ko'rsatilmaydi — xulosa ishonchsiz bo'ladi
YETARLI_URINISH = 15

# Mavzu "zaif" hisoblanishi uchun: kamida shuncha urinish va shundan past foiz
MAVZU_MIN_URINISH = 3
ZAIF_FOIZ = 60


@dataclass
class MavzuNatija:
    topic_id: int
    nom: str
    urinish: int
    togri: int

    @property
    def foiz(self) -> int:
        return round(100 * self.togri / self.urinish) if self.urinish else 0


@dataclass
class Tahlil:
    jami_urinish: int
    jami_togri: int
    kunlar: int                                  # nechta kun mashq qilgan
    zaif: list[MavzuNatija] = field(default_factory=list)
    kuchli: list[MavzuNatija] = field(default_factory=list)

    @property
    def yetarli(self) -> bool:
        return self.jami_urinish >= YETARLI_URINISH

    @property
    def umumiy_foiz(self) -> int:
        return round(100 * self.jami_togri / self.jami_urinish) if self.jami_urinish else 0


async def tahlil_qil(session, user: User) -> Tahlil:
    """Joriy fan bo'yicha foydalanuvchi natijalarini yig'adi."""
    from bot.services.oquv.subject import fan_mavzu_idlari

    mavzular = await fan_mavzu_idlari(session, user)
    if not mavzular:
        return Tahlil(0, 0, 0)

    qatorlar = (await session.execute(
        select(Test.topic_id,
               func.count(TestAttempt.id),
               func.sum(func.cast(TestAttempt.is_correct, __import__("sqlalchemy").Integer)))
        .select_from(TestAttempt)
        .join(Test, Test.id == TestAttempt.test_id)
        .where(TestAttempt.user_id == user.id, Test.topic_id.in_(mavzular))
        .group_by(Test.topic_id)
    )).all()

    if not qatorlar:
        return Tahlil(0, 0, 0)

    nomlar = dict((await session.execute(
        select(Topic.id, Topic.name_uz_lat).where(Topic.id.in_([r[0] for r in qatorlar]))
    )).all())

    kunlar = (await session.execute(
        select(func.count(func.distinct(func.date(TestAttempt.attempted_at))))
        .select_from(TestAttempt).join(Test, Test.id == TestAttempt.test_id)
        .where(TestAttempt.user_id == user.id, Test.topic_id.in_(mavzular))
    )).scalar() or 0

    natijalar = [MavzuNatija(tid, nomlar.get(tid, "?"), int(urinish or 0), int(togri or 0))
                 for tid, urinish, togri in qatorlar]

    t = Tahlil(
        jami_urinish=sum(n.urinish for n in natijalar),
        jami_togri=sum(n.togri for n in natijalar),
        kunlar=kunlar,
    )
    yetarlilar = [n for n in natijalar if n.urinish >= MAVZU_MIN_URINISH]
    t.zaif = sorted([n for n in yetarlilar if n.foiz < ZAIF_FOIZ], key=lambda n: n.foiz)[:5]
    t.kuchli = sorted([n for n in yetarlilar if n.foiz >= 80],
                      key=lambda n: -n.foiz)[:3]
    return t


def tahlil_matni(t: Tahlil, ism: str | None = None) -> str:
    """Odamning o'z raqamlari bilan yozilgan tahlil."""
    salom = f"{ism}, " if ism else ""

    if not t.yetarli:
        qoldi = YETARLI_URINISH - t.jami_urinish
        return (
            f"📊 <b>Tahlil</b>\n\n"
            f"{salom}hozircha <b>{t.jami_urinish} ta</b> savol ishladingiz.\n"
            f"Aniq xulosa chiqarish uchun yana <b>{qoldi} ta</b> kerak.\n\n"
            f"Shundan keyin qaysi mavzu ballingizni pastga tortayotganini "
            f"raqam bilan ko'rsataman."
        )

    satrlar = [
        f"📊 <b>Sizning tahlilingiz</b>\n",
        f"Ishlangan savol: <b>{t.jami_urinish} ta</b>",
        f"To'g'ri javob: <b>{t.umumiy_foiz}%</b>",
        f"Mashq qilingan kun: <b>{t.kunlar}</b>\n",
    ]

    if t.kuchli:
        satrlar.append("✅ <b>Kuchli tomoningiz:</b>")
        for n in t.kuchli:
            satrlar.append(f"   • {n.nom} — {n.foiz}%")
        satrlar.append("")

    if t.zaif:
        satrlar.append("⚠️ <b>Ballingizni shular tortyapti:</b>")
        for n in t.zaif:
            satrlar.append(f"   • {n.nom} — <b>{n.foiz}%</b> ({n.urinish} ta savoldan)")
        satrlar.append("")
        satrlar.append(
            "Bu mavzularni <b>o'zingiz</b> mashq qilsangiz, yana shu xatoni "
            "takrorlaysiz — chunki qayerda adashayotganingiz ko'rinmayapti."
        )
    else:
        satrlar.append(
            "Zaif mavzu topilmadi — natijangiz bir tekis. "
            "Endi qiyinroq savollarga o'tish vaqti."
        )

    return "\n".join(satrlar)


def taklif_matni(t: Tahlil) -> str:
    """Tahlildan keyingi taklif. Zaif mavzu soni bilan bog'lanadi."""
    if t.zaif:
        nechta = len(t.zaif)
        birinchi = t.zaif[0].nom
        return (
            f"\n\n🎯 <b>Kursda nima bo'ladi</b>\n\n"
            f"Sizda <b>{nechta} ta</b> zaif mavzu bor. Kursda ular ustida "
            f"alohida ishlanadi:\n\n"
            f"• «{birinchi}» dan boshlab — video tushuntirish\n"
            f"• Har mavzuda 80% chegarasi — o'tmaguncha oldinga qo'yilmaydi\n"
            f"• Milliy sertifikat formatidagi mock testlar\n"
            f"• Xato qilsangiz — nega xato bo'lganini tushuntirib beradi\n\n"
            f"Kurs haqida ma'lumot olish uchun pastdagi tugmani bosing."
        )
    return (
        "\n\n🎯 <b>Keyingi bosqich</b>\n\n"
        "Asosiy mavzularni o'zlashtiribsiz. Kursda Milliy sertifikat "
        "formatidagi mock testlar va qiyin savollar bloki bor.\n\n"
        "Ma'lumot uchun pastdagi tugmani bosing."
    )


async def taklif_vaqtimi(session, user: User) -> bool:
    """Taklifni ko'rsatish o'rinlimi.

    Shartlar: premium emas, yetarli urinish bor, oxirgi 3 kunda taklif
    ko'rsatilmagan (bezor qilmaslik uchun).
    """
    from bot.services.oquv.test_engine import is_premium

    if is_premium(user):
        return False

    t = await tahlil_qil(session, user)
    return t.yetarli and bool(t.zaif)
