# -*- coding: utf-8 -*-
"""Rollar — kim nima qila oladi. Yagona manba.

Talab bo'yicha to'rt daraja bor:

    bosh_admin   Bitta odam. FAQAT u boshqalarga rol beradi. Hamma
                 funksiyani ko'radi va kim ishlayotganini kuzatadi.
    admin        Botning kundalik boshqaruvi: premium berish, promokod,
                 sertifikat, savol bankasi. Rol bera OLMAYDI.
    video        Video yuklaydi — FAQAT o'ziga biriktirilgan fan bo'yicha.
                 Fizika videochisi tarix mavzulariga tega olmaydi.
    mutaxassis   Faqat tahlil: xatolar matritsasi, o'quvchilar holati,
                 qaysi mavzu qoqilyapti. Boshqa hech narsa.

Nega bitta modul. Ilgari tekshiruvlar 12 ta faylda tarqoq edi
(`user.role == "admin"`, `role in ("admin", "expert")` …). Bitta rol
qo'shilganda hammasini topib chiqish kerak bo'lardi va bittasi
unutilsa — teshik qolardi. Endi qoida shu yerda, qolgan joyda faqat
`rollar.admin_mi(user)` kabi chaqiruv turadi.

Eski nomlar bilan moslik: bazada `expert` deb yozilganlar `video` roli
sifatida o'qiladi (migratsiya ularni ko'chiradi).
"""
from __future__ import annotations

from typing import Optional

from bot.config import settings
from bot.database import User

BOSH_ADMIN = "bosh_admin"
ADMIN = "admin"
VIDEO = "video"
MUTAXASSIS = "mutaxassis"
FOYDALANUVCHI = "free"

# Bazadagi eski nomlar → yangi rol
ESKI_NOMLAR = {"expert": VIDEO}

NOMLAR = {
    BOSH_ADMIN: "Bosh admin",
    ADMIN: "Admin",
    VIDEO: "Video admin",
    MUTAXASSIS: "Mutaxassis",
    FOYDALANUVCHI: "O'quvchi",
}

IZOHLAR = {
    BOSH_ADMIN: "hamma funksiya + rol berish",
    ADMIN: "premium, promokod, sertifikat, savol bankasi",
    VIDEO: "faqat o'z faniga video yuklash",
    MUTAXASSIS: "faqat tahlil va o'quvchilar holati",
    FOYDALANUVCHI: "oddiy foydalanuvchi",
}

# Rol berish mumkin bo'lgan qiymatlar (bosh admin o'zini bera olmaydi —
# u `.env` dagi ADMIN_IDS orqali belgilanadi)
BERILADIGAN = (ADMIN, VIDEO, MUTAXASSIS, FOYDALANUVCHI)


def rol(user: User) -> str:
    """Foydalanuvchining amaldagi roli (eski nomlar ko'chirilgan holda)."""
    xom = (getattr(user, "role", "") or FOYDALANUVCHI).strip()
    xom = ESKI_NOMLAR.get(xom, xom)
    if xom == ADMIN and _envda(user):
        return BOSH_ADMIN
    return xom


def _envda(user: User) -> bool:
    """`.env` dagi ADMIN_IDS ro'yxatidami.

    Bosh admin shu ro'yxat orqali belgilanadi: uni botdan berib
    bo'lmaydi, ya'ni birov o'zini bosh admin qilib qo'ya olmaydi.
    """
    tg_id = getattr(user, "tg_user_id", None)
    return bool(tg_id) and int(tg_id) in settings.admin_ids_list


def bosh_admin_mi(user: User) -> bool:
    return rol(user) == BOSH_ADMIN or _envda(user)


def admin_mi(user: User) -> bool:
    """Kundalik boshqaruv huquqi (bosh admin ham kiradi)."""
    return rol(user) in (BOSH_ADMIN, ADMIN) or _envda(user)


def mutaxassis_mi(user: User) -> bool:
    """Tahlilni ko'rish huquqi: mutaxassis, admin va bosh admin."""
    return rol(user) in (BOSH_ADMIN, ADMIN, MUTAXASSIS) or _envda(user)


# Xodim rollari — AYNAN sanaladi. «`free` emas» deb olish xato:
# bazada `premium` ham ROL sifatida saqlanadi va o'sha shart obunachi
# o'quvchini xodim deb hisoblardi (05.09.2026 da jonli bazada
# aniqlandi — obunaning fan chegarasi ishlamay qolgan edi).
JAMOA_ROLLARI = (BOSH_ADMIN, ADMIN, VIDEO, MUTAXASSIS)


def jamoa_mi(user: User) -> bool:
    """Jamoa a'zosimi (o'quvchi emasmi).

    `rol()` yolg'iz yetarli emas: bosh admin `.env` dagi `ADMIN_IDS`
    orqali belgilanadi va bazadagi roli `free` bo'lishi mumkin —
    o'shanda satr solishtiruvi uni o'quvchi deb hisoblaydi.
    """
    return rol(user) in JAMOA_ROLLARI or _envda(user)


def video_yuklay_oladi(user: User, subject_id: Optional[int] = None) -> bool:
    """Video yuklash huquqi.

    Video admin FAQAT o'ziga biriktirilgan fan bo'yicha ishlaydi:
    fizika videochisi tarix mavzusiga video qo'ya olmaydi. Admin va bosh
    admin uchun fan cheklovi yo'q.
    """
    if admin_mi(user):
        return True
    # 12.10.2026: fanga biriktirilmagan (umumiy) kontent mutaxassisi ham video
    # qo'ya oladi. Fanga biriktirilgan mutaxassislar (tarix, fizika...) avvalgidek.
    if rol(user) == MUTAXASSIS and not getattr(user, "role_subject_id", None):
        return True
    if rol(user) != VIDEO:
        return False
    if subject_id is None:
        return True
    biriktirilgan = getattr(user, "role_subject_id", None)
    return biriktirilgan is None or int(biriktirilgan) == int(subject_id)


def sotuv_fani(user: User) -> Optional[int]:
    """Sotuv admini qaysi fanni sotadi.

    `fan_cheklovi` bu yerga to'g'ri kelmaydi: u admin uchun ataylab
    `None` qaytaradi (adminga TAHRIRLASH chegarasi yo'q). Sotuv esa
    boshqa o'lcham — har fanning o'z sotuvchisi bor va uning
    ro'yxati aralashmasligi kerak.

    Biriktirilgan fan bo'lmasa (bosh admin) o'zi turgan fan olinadi —
    obuna berish ham xuddi shunday ishlaydi, ikki joyda ikki xil
    qoida bo'lmasin.
    """
    biriktirilgan = getattr(user, "role_subject_id", None)
    if biriktirilgan:
        return int(biriktirilgan)
    joriy = getattr(user, "current_subject_id", None)
    return int(joriy) if joriy else None


def fan_cheklovi(user: User) -> Optional[int]:
    """Xodimga biriktirilgan fan id si (yo'q bo'lsa None).

    Video admin ham, MUTAXASSIS ham faqat o'z fani bilan ishlaydi:
    fizika mutaxassisi tarix o'quvchilarining natijasini ko'rmasin —
    aks holda ro'yxat begona fanlar bilan to'lib, o'z fanidagi
    oqsayotgan o'quvchi ko'zdan qochadi.

    Admin va bosh admin uchun cheklov yo'q.
    """
    if admin_mi(user) or rol(user) not in (VIDEO, MUTAXASSIS):
        return None
    qiymat = getattr(user, "role_subject_id", None)
    return int(qiymat) if qiymat else None


def tavsif(user: User) -> str:
    """Rolning odam o'qiydigan nomi."""
    return NOMLAR.get(rol(user), rol(user))


def faol_fan(user: User) -> Optional[int]:
    """Xodim hozir qaysi fan bilan ishlayapti.

    Admin ekranlarida mavzular ro'yxati shu fan bo'yicha suziladi:
    matematikani tanlab turib fizika va tarix mavzularini ko'rish
    chalkashlik keltirib chiqaradi (mavzular soni 60 dan oshadi va
    qaysi fanniki ekani tugmada ko'rinmaydi).

    Video admin uchun biriktirilgan fan — qat'iy chegara; qolganlar
    uchun o'zi tanlagan joriy fan.
    """
    biriktirilgan = fan_cheklovi(user)
    if biriktirilgan:
        return biriktirilgan
    qiymat = getattr(user, "current_subject_id", None)
    return int(qiymat) if qiymat else None
