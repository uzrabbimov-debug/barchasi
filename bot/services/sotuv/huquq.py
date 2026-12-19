# -*- coding: utf-8 -*-
"""Xodim huquqlari — bir odamda bir NECHTA rol.

NEGA YANGI MODUL. Yonidagi `rollar.py` `users.role` — bitta satr —
ustiga qurilgan. Unda «matematika mutaxassisi VA matematika
sotuvchisi» degan holatni ifodalab bo'lmaydi: ikkinchi rol
birinchisini o'chirib yozadi. `rollar.py` O'CHIRILMAYDI va eski
kod u bilan ishlashda davom etadi; bu modul esa yangi jadvallarni
(`staff_roles`, `staff_subject_permissions`) o'qiydi.

NEGA KESH. Huquq tekshiruvi har ekranda, ba'zan bir ekranda o'nlab
marta chaqiriladi. Har chaqiruvda bazaga borish tugma bosilishini
sezilarli sekinlashtirardi. Shuning uchun huquq bir marta o'qiladi
va `user` ob'ektiga yopishtiriladi: `user` har yangilanish uchun
qaytadan yuklanadi, ya'ni kesh bir yangilanishdan uzoq yashamaydi
va bosh admin bergan rol keyingi bosishdayoq kuchga kiradi.

`.env` DAGI ADMIN_IDS — eng yuqori qatlam. Bazada roli bo'lmasa
ham o'sha ro'yxatdagi odam bosh admin bo'lib qoladi: bu qulfdan
chiqish yo'li, uni botdan o'zgartirib bo'lmaydi.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Optional

from sqlalchemy import select

from bot.config import settings
from bot.database import User
from bot.models_sotuv import (EXPERT, SALES_ADMIN, SUBJECT_ADMIN, SUPER_ADMIN,
                              VIDEO_ADMIN, ROL_TUGMALARI, StaffRole,
                              StaffSubjectPermission)

# Huquq bayroqlarining nomlari — `StaffSubjectPermission` ustunlari.
BAYROQLAR = (
    "can_view_students",
    "can_review_tests",
    "can_manage_content",
    "can_manage_sales",
    "can_grant_subscription",
    "can_export",
    "can_manage_roles",
)

# `user` ob'ektidagi kesh maydoni.
_KESH = "_huquq_keshi"


@dataclass
class Ruxsat:
    """Bitta rol + fan doirasi + huquqlar."""

    role: str
    subject_id: Optional[int] = None
    all_subjects: bool = False
    bayroqlar: set[str] = field(default_factory=set)

    def fanga_tegishlimi(self, subject_id: Optional[int]) -> bool:
        if self.all_subjects:
            return True
        if subject_id is None:
            # Fan aytilmagan savol: «umuman shu huquq bormi?»
            return True
        return self.subject_id == int(subject_id)


@dataclass
class Huquq:
    """Odamning barcha rollari va fan doiralari.

    `bosh_admin` alohida bayroq: u `.env` dan ham kelishi mumkin,
    ya'ni `ruxsatlar` bo'sh bo'lsa ham rost bo'ladi.
    """

    tg_user_id: int
    ruxsatlar: list[Ruxsat] = field(default_factory=list)
    bosh_admin: bool = False

    # ── rollar ──

    @property
    def rollar(self) -> list[str]:
        """Rollar — ko'rsatish tartibida, takrorsiz."""
        # Bosh adminda BOSHQA rol ko'rsatilmaydi: u allaqachon
        # hammasini ko'radi va «fan admini» tugmasi unga faqat
        # tor ko'rinish beradi. Ekranda ikki tugma qoladi:
        # «👑 Bosh admin» va «👤 O'quvchi rejimi».
        if self.bosh_admin:
            return [SUPER_ADMIN]
        tartib = (SUPER_ADMIN, SUBJECT_ADMIN, EXPERT, VIDEO_ADMIN, SALES_ADMIN)
        bor = {r.role for r in self.ruxsatlar}
        return [r for r in tartib if r in bor]

    def rol_bormi(self, rol: str) -> bool:
        if rol == SUPER_ADMIN and self.bosh_admin:
            return True
        return any(r.role == rol for r in self.ruxsatlar)

    @property
    def xodimmi(self) -> bool:
        return bool(self.rollar)

    @property
    def kop_rolli(self) -> bool:
        """Rejim tanlash ekrani kerakmi."""
        return len(self.rollar) > 1

    def tugmalar(self) -> list[tuple[str, str]]:
        """[(rol, tugma matni)] — rejim tanlash ekrani uchun."""
        return [(r, ROL_TUGMALARI[r]) for r in self.rollar if r in ROL_TUGMALARI]

    # ── huquqlar ──

    def qila_oladimi(self, bayroq: str, subject_id: Optional[int] = None,
                     rol: Optional[str] = None) -> bool:
        """Shu huquq shu fanda bormi.

        Bosh adminda fan chegarasi YO'Q — u hamma narsani ko'radi.
        `rol` berilsa faqat o'sha rol doirasida tekshiriladi: sotuv
        adminining fanlari mutaxassislik fanlaridan farq qilishi
        mumkin va ularni aralashtirib yuborish teshik ochardi.
        """
        if self.bosh_admin:
            return True
        for r in self.ruxsatlar:
            if rol is not None and r.role != rol:
                continue
            if bayroq in r.bayroqlar and r.fanga_tegishlimi(subject_id):
                return True
        return False

    def fanlari(self, bayroq: str, rol: Optional[str] = None) -> Optional[set[int]]:
        """Shu huquq qaysi fanlarda bor.

        `None` qaytsa — CHEGARA YO'Q (barcha fanlar). Bo'sh to'plam
        qaytsa — huquq umuman yo'q. Ikkovini farqlash muhim: `None`
        ni bo'sh to'plam deb o'qigan kod bosh adminga hech narsa
        ko'rsatmasdi.
        """
        if self.bosh_admin:
            return None
        idlar: set[int] = set()
        for r in self.ruxsatlar:
            if rol is not None and r.role != rol:
                continue
            if bayroq not in r.bayroqlar:
                continue
            if r.all_subjects:
                return None
            if r.subject_id is not None:
                idlar.add(int(r.subject_id))
        return idlar

    def yagona_fan(self, bayroq: str, rol: Optional[str] = None) -> Optional[int]:
        """Aynan bitta fan bo'lsa — uning id si, aks holda None.

        Sotuv oqimida ishlatiladi: admin bitta fanga biriktirilgan
        bo'lsa «qaysi fan?» degan savol ortiqcha qadam bo'ladi.
        """
        idlar = self.fanlari(bayroq, rol)
        if idlar and len(idlar) == 1:
            return next(iter(idlar))
        return None


def _envda(tg_user_id: Optional[int]) -> bool:
    return bool(tg_user_id) and int(tg_user_id) in settings.admin_ids_list


async def yukla(session, user: User, *, yangila: bool = False) -> Huquq:
    """Huquqni bazadan o'qiydi (bir yangilanishda bir marta).

    `yangila=True` — keshni chetlab o'tadi. Rol berilgandan keyin
    darrov kuchga kirishi kerak bo'lgan joyda ishlatiladi.
    """
    kesh = getattr(user, _KESH, None)
    if kesh is not None and not yangila:
        return kesh

    tg = int(getattr(user, "tg_user_id", 0) or 0)
    huquq = Huquq(tg_user_id=tg, bosh_admin=_envda(tg))

    if tg:
        qatorlar = (await session.execute(
            select(StaffSubjectPermission)
            .where(StaffSubjectPermission.tg_user_id == tg)
        )).scalars().all()

        # Faol rollar — huquq qatori bo'lmasa ham rol ko'rinishi kerak
        # (masalan yangi rol berilgan, huquqlar keyin sozlanadi).
        faol = {r.role for r in (await session.execute(
            select(StaffRole)
            .where(StaffRole.tg_user_id == tg)
            .where(StaffRole.is_active == True)  # noqa: E712
        )).scalars().all()}

        for q in qatorlar:
            if faol and q.role not in faol:
                continue
            huquq.ruxsatlar.append(Ruxsat(
                role=q.role,
                subject_id=q.subject_id,
                all_subjects=bool(q.all_subjects),
                bayroqlar={b for b in BAYROQLAR if getattr(q, b, False)},
            ))
        if huquq.rol_bormi(SUPER_ADMIN):
            huquq.bosh_admin = True

        # Rol bor, huquq qatori yo'q — rolni baribir ko'rsatamiz.
        korilgan = {r.role for r in huquq.ruxsatlar}
        for rol in faol - korilgan:
            huquq.ruxsatlar.append(Ruxsat(role=rol))

    try:
        setattr(user, _KESH, huquq)
    except Exception:
        # `user` ORM ob'ekti — begona maydon qo'yib bo'lmasa,
        # keshsiz ishlaymiz. Sekinroq, lekin to'g'ri.
        pass
    return huquq


def keshni_tozala(user: User) -> None:
    """Rol o'zgargandan keyin chaqiriladi."""
    try:
        setattr(user, _KESH, None)
    except Exception:
        pass


async def fan_nomlari(session, idlar: Optional[Iterable[int]]) -> list[tuple[int, str]]:
    """[(id, «➗ Matematika»)] — fan tanlash tugmalari uchun.

    `idlar=None` — barcha faol fanlar (bosh admin, kontent admini).
    """
    from bot.database import Subject

    so = select(Subject).where(Subject.is_active == True).order_by(Subject.order)  # noqa: E712
    if idlar is not None:
        idlar = list(idlar)
        if not idlar:
            return []
        # Biriktirilgan fan o'chirilgan bo'lsa ham ko'rinsin: aks
        # holda xodim o'z fanini yo'qotib, hech narsa qila olmasdi.
        so = select(Subject).where(Subject.id.in_(idlar)).order_by(Subject.order)

    return [(s.id, f"{s.icon} {s.name_uz_lat}")
            for s in (await session.execute(so)).scalars().all()]
