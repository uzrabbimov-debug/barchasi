# -*- coding: utf-8 -*-
"""Fan doirasi — akademik analytics'ning yagona darvozasi.

QOIDA. Akademik natija USER + FAN + OBYEKT uchalasi aniq bo'lmaguncha
hisoblanmaydi. Fan — faqat `subjects.id`; nom yoki belgi mantiqda
ishlatilmaydi, tugma matnidan ham taxmin qilinmaydi.

    assert_subject_access        — admin shu fanda shu huquqqa egami.
                                   Callback ichidagi id ga ishonilmaydi:
                                   har bosishda rol qaytadan tekshiriladi.
    validate_subject_consistency — so'ralgan fan == obyektning kanonik fani.
    SubjectContext               — admin tanlagan fan (FSM; FSM kaliti
                                   chat+user, ya'ni admin bo'yicha alohida).
    kesh_kaliti / FanKeshi       — fan id siz kalit yasab ham, o'qib ham
                                   bo'lmaydi.

Fan topilmasa — `FanKontekstiYoq` va so'rov TO'XTAYDI: «hammasini
chiqar» degan zaxira yo'l YO'Q.

Buzilish `SUBJECT_SCOPE_VIOLATION` bilan tuzilgan (JSON) jurnalga
yoziladi; faqat id va kodlar — erkin matn yo'q.
"""
from __future__ import annotations

import json
import logging
import re
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any, Optional

from bot.config import settings
from bot.services.analitika import kirish as K

log = logging.getLogger(__name__)

AKADEMIK = "academic"     # test, javob, xato, mock, progress, yo'l
SOTUV = "sales"           # obuna, telefon — akademik tafsilot YO'Q
KONTENT = "content"
RUXSATLAR = (AKADEMIK, SOTUV, KONTENT)


class FanKontekstiYoq(ValueError):
    """Fan aniqlanmadi — analytics so'rovi to'xtaydi."""


class FanRuxsatiYoq(PermissionError):
    """Admin bu fanda bu huquqqa ega emas."""


class FanNomuvofiq(Exception):
    """SUBJECT_INTEGRITY_ERROR — obyekt fani so'ralgan fanga mos emas."""


def yoqilganmi(user) -> bool:
    """`SUBJECT_ISOLATED_ANALYTICS_ENABLED` yoki canary allowlist."""
    tg = int(getattr(user, "tg_user_id", 0) or 0)
    ruxsat = {int(x) for x in re.findall(r"\d+", settings.SUBJECT_ISOLATED_ANALYTICS_ALLOWLIST or "")}
    return bool(settings.SUBJECT_ISOLATED_ANALYTICS_ENABLED) or bool(tg and tg in ruxsat)


def fan_id(qiymat: Any) -> int:
    """Kanonik fan id. `None`, 0, bool, matn — `FanKontekstiYoq`."""
    if qiymat is None or isinstance(qiymat, bool):
        raise FanKontekstiYoq("subject_id yo'q")
    try:
        n = int(qiymat)
    except (TypeError, ValueError):
        raise FanKontekstiYoq("subject_id son emas") from None
    if n <= 0 or str(qiymat).strip() not in (str(n), f"+{n}"):
        raise FanKontekstiYoq("subject_id yaroqsiz")
    return n


def buzilish(sabab: str, **maydonlar) -> None:
    """Tuzilgan jurnal yozuvi. Faqat son va qisqa kodlar o'tadi."""
    toza = {k: v for k, v in maydonlar.items()
            if v is None or isinstance(v, int) or (isinstance(v, str) and len(v) <= 40)}
    log.warning("SUBJECT_SCOPE_VIOLATION %s",
                json.dumps({"reason": sabab, **toza}, ensure_ascii=False, sort_keys=True))


def ruxsatli_fanlar(d: K.Doira, ruxsat: str) -> Optional[set]:
    """`None` — chegara yo'q (bosh admin yoki all_subjects); to'plam — shu fanlar."""
    if d.bosh:
        return None
    return {AKADEMIK: d.akademik, SOTUV: d.sotuv, KONTENT: d.kontent}[ruxsat]


def ruxsat_bormi(d: K.Doira, subject_id: Any, ruxsat: str) -> bool:
    if ruxsat not in RUXSATLAR:
        return False
    try:
        sid = fan_id(subject_id)
    except FanKontekstiYoq:
        return False
    fanlar = ruxsatli_fanlar(d, ruxsat)
    return fanlar is None or sid in fanlar


def assert_subject_access(d: K.Doira, subject_id: Any, ruxsat: str, *,
                          admin_id: Optional[int] = None, user_id: Optional[int] = None,
                          object_type: Optional[str] = None,
                          object_id: Optional[int] = None) -> int:
    """Ruxsat bo'lsa kanonik fan id; aks holda jurnal + istisno."""
    try:
        sid = fan_id(subject_id)
    except FanKontekstiYoq:
        buzilish("SUBJECT_MISSING", admin_id=admin_id, user_id=user_id, requested_subject_id=None,
                 object_type=object_type, object_id=object_id, permission=ruxsat)
        raise
    if not ruxsat_bormi(d, sid, ruxsat):
        buzilish("ACCESS_DENIED", admin_id=admin_id, user_id=user_id, requested_subject_id=sid,
                 object_type=object_type, object_id=object_id, permission=ruxsat)
        raise FanRuxsatiYoq(ruxsat)
    return sid


def validate_subject_consistency(requested_subject_id: Any, object_subject_id: Optional[int], *,
                                 object_type: str, object_id: Optional[int] = None,
                                 admin_id: Optional[int] = None,
                                 user_id: Optional[int] = None) -> int:
    """Obyektning kanonik fani so'ralgan fan bilan bir xil bo'lishi shart."""
    sid = fan_id(requested_subject_id)
    if object_subject_id is None or int(object_subject_id) != sid:
        buzilish("SUBJECT_INTEGRITY_ERROR", admin_id=admin_id, user_id=user_id,
                 requested_subject_id=sid, object_subject_id=object_subject_id,
                 object_type=object_type, object_id=object_id)
        raise FanNomuvofiq(object_type)
    return sid


@dataclass(frozen=True)
class SubjectContext:
    admin_id: int
    subject_id: int
    role_scope: str
    selected_at: str

    @classmethod
    def yangi(cls, admin_id: int, subject_id: int, role_scope: str) -> "SubjectContext":
        return cls(int(admin_id), fan_id(subject_id), role_scope,
                   datetime.utcnow().isoformat(timespec="seconds"))

    def holatga(self) -> dict:
        return {"fa_ctx": asdict(self)}

    @classmethod
    def holatdan(cls, data: Optional[dict], admin_id: int) -> Optional["SubjectContext"]:
        """Boshqa adminning konteksti hech qachon qaytmaydi."""
        x = (data or {}).get("fa_ctx")
        if not isinstance(x, dict) or x.get("admin_id") != admin_id:
            return None
        try:
            return cls(**x)
        except TypeError:
            return None


# ── kesh ──────────────────────────────────────────────────────────

_KALIT_NAQSH = re.compile(r"(^|:)subject:\d+(:|$)")


def kesh_kaliti(tur: str, subject_id: Any, user_id: Optional[int] = None, **qismlar) -> str:
    """`user:123:subject:5:mistakes` yoki `analytics:subject:5:dashboard`."""
    sid = fan_id(subject_id)
    bosh = f"user:{int(user_id)}:subject:{sid}" if user_id is not None else f"analytics:subject:{sid}"
    dum = "".join(f":{k}={qismlar[k]}" for k in sorted(qismlar))
    return f"{bosh}:{tur}{dum}"


class FanKeshi:
    """Qisqa TTL kesh. Fan segmentisiz kalit — `ValueError` (yozishda ham, o'qishda ham)."""

    def __init__(self, ttl: float = 30.0, chegara: int = 5000):
        self.ttl = ttl
        self.chegara = chegara
        self._d: dict[str, tuple[float, Any]] = {}

    @staticmethod
    def _tekshir(kalit: str) -> None:
        if not isinstance(kalit, str) or not _KALIT_NAQSH.search(kalit):
            raise ValueError("akademik kesh kalitida subject_id yo'q")

    def ol(self, kalit: str) -> Any:
        self._tekshir(kalit)
        q = self._d.get(kalit)
        if q is None or time.monotonic() - q[0] > self.ttl:
            self._d.pop(kalit, None)
            return None
        return q[1]

    def qoy(self, kalit: str, qiymat: Any) -> None:
        self._tekshir(kalit)
        if len(self._d) >= self.chegara:
            self._d.clear()
        self._d[kalit] = (time.monotonic(), qiymat)

    def tozala(self) -> None:
        self._d.clear()

    def kalitlar(self) -> list[str]:
        return list(self._d)


KESH = FanKeshi()
