# -*- coding: utf-8 -*-
"""Vakolat — handlerlar so'raydigan YAGONA savol: «bu odam shu fanda shuni qila oladimi?».

NEGA (PROMPT 2, 17.09.2026). Huquq uch joyda tarqoq edi: `.env` ADMIN_IDS,
`users.role` (`rollar.py`) va `staff_roles` + `staff_subject_permissions`
(`huquq.py`). Ular bir-birini chaqirmasdi va har biri o'zicha kirish
berardi. Endi ma'lumot `huquq.yukla` da yig'iladi, qaror `huquq.hal_qil`
da chiqadi, handler esa faqat shu modulning ma'noli savolini beradi:

    vakolat.can_manage_video(user, subject_id)
    vakolat.can_access_subject(user, subject_id, vakolat.MANAGE_SALES)

Bayroq nomi (`can_manage_content`) handlerda turmaydi: yangi rol yoki
bayroq qo'shilganda faqat `_ROL_VAKOLATLARI` jadvali o'zgaradi.

KESH. Qaror `user` ob'ektiga yopishtirilgan `Huquq` dan o'qiladi —
botda uni `UserMiddleware` har yangilanishda yuklaydi, Mini App'da
`webapp.deps.get_db_user`. Kesh yo'q bo'lsa (masalan, `huquq.yukla`
chaqirilmagan fon vazifa) har savol RAD javobini oladi: yuklanmagan
huquq — huquq yo'q.
"""
from __future__ import annotations

from typing import Optional

from bot.models_sotuv import (EXPERT, SALES_ADMIN, SUBJECT_ADMIN, SUPER_ADMIN,
                              VIDEO_ADMIN)
from bot.services.sotuv import huquq as H

# ── kanonik rollar ────────────────────────────────────────────────
STUDENT = "student"
HEAD_ADMIN = SUPER_ADMIN

# ── semantik vakolatlar ───────────────────────────────────────────
VIEW_SUBJECT = "view_subject"
VIEW_STUDENT_ANALYTICS = "view_student_analytics"
REVIEW_TESTS = "review_tests"
EDIT_CONTENT = "edit_content"
MANAGE_VIDEO = "manage_video"
MANAGE_SALES = "manage_sales"
GRANT_SUBSCRIPTION = "grant_subscription"
EXPORT = "export"
MANAGE_STAFF = "manage_staff"
BROADCAST = "broadcast"
# Fanga bog'lanmagan kundalik boshqaruv: bulk import, mock admin,
# to'lovni tasdiqlash, promokod, sertifikat, test brauzeri.
GLOBAL_ADMIN = "global_admin"

HAMMASI = frozenset({
    VIEW_SUBJECT, VIEW_STUDENT_ANALYTICS, REVIEW_TESTS, EDIT_CONTENT,
    MANAGE_VIDEO, MANAGE_SALES, GRANT_SUBSCRIPTION, EXPORT, MANAGE_STAFF,
    BROADCAST, GLOBAL_ADMIN,
})

# Faqat bosh admin: fan doirasiga sig'maydigan amallar.
_FAQAT_BOSH_ADMIN = frozenset({MANAGE_STAFF, BROADCAST})

# Rol → {vakolat: shu vakolatni yoqadigan bayroq}.
#
# `None` — bayroq talab qilinmaydi, lekin qatorda KAMIDA BITTA bayroq
# bo'lishi shart (bo'sh qator = faqat ko'rinadigan rol, huquqsiz).
#
# GRANT_SUBSCRIPTION `can_manage_sales` dan olinadi: jonli bazada
# `can_grant_subscription` sotuvchilarda 0 va obuna berish oqimi
# ilgari ham `can_manage_sales` bilan ochilardi (regressiya bo'lmasin).
_ROL_VAKOLATLARI: dict[str, dict[str, Optional[str]]] = {
    SUBJECT_ADMIN: {
        VIEW_SUBJECT: None,
        VIEW_STUDENT_ANALYTICS: "can_view_students",
        REVIEW_TESTS: "can_review_tests",
        EDIT_CONTENT: "can_manage_content",
        MANAGE_VIDEO: "can_manage_content",
        MANAGE_SALES: "can_manage_sales",
        GRANT_SUBSCRIPTION: "can_manage_sales",
        EXPORT: "can_export",
    },
    EXPERT: {
        VIEW_SUBJECT: None,
        VIEW_STUDENT_ANALYTICS: "can_view_students",
        REVIEW_TESTS: "can_review_tests",
        EDIT_CONTENT: "can_manage_content",
        EXPORT: "can_export",
    },
    VIDEO_ADMIN: {
        VIEW_SUBJECT: None,
        MANAGE_VIDEO: "can_manage_content",
    },
    SALES_ADMIN: {
        VIEW_SUBJECT: None,
        MANAGE_SALES: "can_manage_sales",
        GRANT_SUBSCRIPTION: "can_manage_sales",
        EXPORT: "can_export",
    },
}


def ol(user) -> Optional[H.Huquq]:
    """Keshdagi kanonik huquq (yuklanmagan bo'lsa None)."""
    return H.yuklanganmi(user) if user is not None else None


async def yukla(session, user, *, yangila: bool = False) -> H.Huquq:
    return await H.yukla(session, user, yangila=yangila)


def _ruxsat_beradimi(r: H.Ruxsat, vakolat: str) -> bool:
    jadval = _ROL_VAKOLATLARI.get(r.role)
    if not jadval or vakolat not in jadval or not r.bayroqlar:
        return False
    bayroq = jadval[vakolat]
    return bayroq is None or bayroq in r.bayroqlar


def can(user, vakolat: str, subject_id: Optional[int] = None) -> bool:
    """Asosiy savol. `subject_id=None` — «biror fanda bormi» (menyu uchun).

    Himoyalangan AMAL oldidan har doim resursning o'z fani bilan
    chaqiring (`can_access_subject`): fan aytilmagan savolga «ha»
    javobi hali shu fanga ruxsat degani emas.
    """
    if vakolat not in HAMMASI:
        return False
    h = ol(user)
    if h is None:
        return False
    if h.bosh_admin:
        return True
    if vakolat in _FAQAT_BOSH_ADMIN:
        return False
    if vakolat == GLOBAL_ADMIN:
        return h.global_admin
    return any(_ruxsat_beradimi(r, vakolat) and r.fanga_tegishlimi(subject_id)
               for r in h.ruxsatlar)


def can_access_subject(user, subject_id: Optional[int], vakolat: str = VIEW_SUBJECT) -> bool:
    """Aniq fan bo'yicha savol — fan noma'lum bo'lsa RAD.

    Callback yoki API'dan kelgan `subject_id` ga emas, resursning bazadagi
    faniga qarab chaqiriladi.
    """
    if subject_id is None:
        h = ol(user)
        # Bosh admin fanga bog'lanmagan resursni ham ko'ra oladi.
        return bool(h and h.bosh_admin and vakolat in HAMMASI)
    try:
        fan = int(subject_id)
    except (TypeError, ValueError):
        return False
    return can(user, vakolat, fan)


def subjects_for(user, vakolat: str) -> Optional[set[int]]:
    """Vakolat qaysi fanlarda bor. `None` — chegara yo'q, `set()` — hech qayerda."""
    h = ol(user)
    if h is None:
        return set()
    if h.bosh_admin:
        return None
    if vakolat not in HAMMASI or vakolat in _FAQAT_BOSH_ADMIN:
        return set()
    if vakolat == GLOBAL_ADMIN:
        return None if h.global_admin else set()
    idlar: set[int] = set()
    for r in h.ruxsatlar:
        if not _ruxsat_beradimi(r, vakolat):
            continue
        if r.all_subjects:
            return None
        if r.subject_id is not None:
            idlar.add(int(r.subject_id))
    return idlar


def is_staff(user) -> bool:
    h = ol(user)
    return bool(h and (h.bosh_admin or any(r.bayroqlar for r in h.ruxsatlar)))


def is_head_admin(user) -> bool:
    h = ol(user)
    return bool(h and h.bosh_admin)


def canonical_roles(user) -> list[str]:
    """[HEAD_ADMIN] | [SUBJECT_ADMIN, EXPERT, …] | [STUDENT]."""
    h = ol(user)
    if h is None or not h.rollar:
        return [STUDENT]
    return list(h.rollar)


# ── ma'noli qisqa nomlar ──────────────────────────────────────────

def can_view_subject(user, subject_id) -> bool:
    return can_access_subject(user, subject_id, VIEW_SUBJECT)


def can_manage_video(user, subject_id) -> bool:
    return can_access_subject(user, subject_id, MANAGE_VIDEO)


def can_edit_content(user, subject_id) -> bool:
    return can_access_subject(user, subject_id, EDIT_CONTENT)


def can_review_tests(user, subject_id) -> bool:
    return can_access_subject(user, subject_id, REVIEW_TESTS)


def can_manage_sales(user, subject_id) -> bool:
    return can_access_subject(user, subject_id, MANAGE_SALES)


def can_view_student_analytics(user, subject_id) -> bool:
    return can_access_subject(user, subject_id, VIEW_STUDENT_ANALYTICS)


def can_export(user, subject_id) -> bool:
    return can_access_subject(user, subject_id, EXPORT)


def can_manage_staff(user) -> bool:
    return can(user, MANAGE_STAFF)


def can_broadcast(user) -> bool:
    return can(user, BROADCAST)


def is_global_admin(user) -> bool:
    return can(user, GLOBAL_ADMIN)
