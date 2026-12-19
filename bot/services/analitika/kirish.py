# -*- coding: utf-8 -*-
"""Admin analytics huquqi — mavjud `huquq.py` bayroqlari ustida.

    akademik  can_view_students  — test, javob, faoliyat, yo'l
    sotuv     can_manage_sales   — telefon to'liq, obuna
    kontent   can_manage_content — kartaning asosiy qismi, akademik YO'Q

Har bayroq uchun `None` = barcha fanlar, bo'sh to'plam = huquq yo'q
(`huquq.Huquq.fanlari` semantikasi). Ko'p rol — birlashma: bayroqlar
har rol bo'yicha yig'iladi.

FLAG. `ADMIN_ANALYTICS_V2_ENABLED=false` bo'lsa bo'lim faqat
`ADMIN_ANALYTICS_V2_ALLOWLIST` dagi Telegram ID larga ochiladi.
"""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Optional

from bot.config import settings

log = logging.getLogger(__name__)

T_ANALITIKA = "🧠 UZZEHN ADMIN"

AKADEMIK = "can_view_students"
SOTUV = "can_manage_sales"
KONTENT = "can_manage_content"


def allowlist() -> set[int]:
    return {int(x) for x in re.findall(r"\d+", settings.ADMIN_ANALYTICS_V2_ALLOWLIST or "")}


def yoqilganmi(user) -> bool:
    tg = int(getattr(user, "tg_user_id", 0) or 0)
    return bool(settings.ADMIN_ANALYTICS_V2_ENABLED) or (tg and tg in allowlist())


def tugma_korinsinmi(user) -> bool:
    """Admin menyusidagi tugma (sinxron; aniq huquq handler ichida tekshiriladi)."""
    if not yoqilganmi(user):
        return False
    from bot.services import rollar

    return rollar.jamoa_mi(user)


@dataclass
class Doira:
    bosh: bool
    akademik: Optional[set] = field(default_factory=set)
    sotuv: Optional[set] = field(default_factory=set)
    kontent: Optional[set] = field(default_factory=set)
    rollar: list = field(default_factory=list)


def _kesishadi(ruxsat: Optional[set], fanlar: set) -> bool:
    return ruxsat is None or bool(ruxsat & fanlar)


def kira_oladimi(d: Doira) -> bool:
    return d.bosh or any(x is None or bool(x) for x in (d.akademik, d.sotuv, d.kontent))


def akademik_ruxsat(d: Doira, user_fanlari: set) -> bool:
    return d.bosh or _kesishadi(d.akademik, user_fanlari)


def fanda_akademik(d: Doira, subject_id: Optional[int]) -> bool:
    return d.bosh or d.akademik is None or (subject_id is not None and subject_id in d.akademik)


def karta_ruxsat(d: Doira, user_fanlari: set) -> bool:
    return d.bosh or any(_kesishadi(x, user_fanlari) for x in (d.akademik, d.sotuv, d.kontent))


def telefon_ruxsat(d: Doira, user_fanlari: set) -> bool:
    return d.bosh or _kesishadi(d.sotuv, user_fanlari)


def akademik_filtr(d: Doira) -> Optional[set]:
    """So'rovlar uchun: `None` — filtr yo'q, to'plam — shu fanlar."""
    return None if d.bosh else d.akademik


def maskala(telefon: Optional[str]) -> str:
    if not telefon:
        return "—"
    raqam = re.sub(r"\D", "", telefon)
    if len(raqam) < 4:
        return "***"
    return f"+{raqam[:3]} ** *** ** {raqam[-2:]}"


async def doira(session, user) -> Doira:
    from bot.services.sotuv import huquq as H

    h = await H.yukla(session, user)
    return Doira(bosh=bool(h.bosh_admin), akademik=h.fanlari(AKADEMIK),
                 sotuv=h.fanlari(SOTUV), kontent=h.fanlari(KONTENT),
                 rollar=[n for _, n in h.tugmalar()])


async def audit(session, admin, action: str, target_user_id: Optional[int] = None,
                target_subject_id: Optional[int] = None, meta: Optional[dict] = None) -> None:
    """Audit yozuvi. Yozilmasa ekran baribir ochiladi (jurnalga tushadi)."""
    try:
        from bot.models_analitika import AdminAuditLog

        session.add(AdminAuditLog(admin_id=admin.id, action=action[:40],
                                  target_user_id=target_user_id,
                                  target_subject_id=target_subject_id,
                                  metadata_json=meta))
        await session.commit()
    except Exception:
        log.exception("admin audit yozilmadi: %s", action)
        try:
            await session.rollback()
        except Exception:
            pass
