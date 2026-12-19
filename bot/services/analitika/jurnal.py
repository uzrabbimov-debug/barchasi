# -*- coding: utf-8 -*-
"""Faoliyat jurnali — tugma bosish va javob natijasini `user_events` ga yozadi.

QAYERDA USHLANADI.
  · `FaoliyatMiddleware` — har yangilanish (callback yoki xabar) handlerdan
    OLDIN tasniflanadi. Callback tugmasining yozuvi xabarning o'z
    klaviaturasidan olinadi, ya'ni `callback_data` emas, o'quvchi ko'rgan matn.
  · `javob_natijasi()` — `test_engine.record_attempt` dan (javobning yagona
    yozilish nuqtasi): to'g'ri/xato natija shu yerdan keladi.

SEZILARLI KECHIKISH YO'Q. Hodisa xotiradagi navbatga qo'yiladi va
`yozuv_loop` har soniyada partiya bilan yozadi. Navbat to'lsa hodisa
tashlanadi va sanaladi; yozish yiqilsa jurnalga tushadi — bot yiqilmaydi.

ERKIN MATN SAQLANMAYDI. Xabar matni faqat handler filtrida ro'yxatdan
o'tgan TUGMA yozuvi bo'lsa yoziladi (`royxatga_ol`). Boshqa matn —
`TEXT_INPUT` va faqat uzunligi. `/start` argumenti (taklif havolasi)
ham yozilmaydi.

O'QUVCHI REJIMIDAGI XODIM yozilmaydi — `record_attempt` bilan bir xil qoida.

FAN FAQAT AKADEMIK HODISADA. `users.current_subject_id` sukut bo'yicha 1:
uni har menyu tugmasiga yopishtirsak fizikachi o'quvchi matematika
mutaxassisiga «o'z fanidagi» bo'lib ko'rinardi.
"""
from __future__ import annotations

import asyncio
import json
import logging
import operator
import re
from collections import deque
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Optional

from aiogram import BaseMiddleware

from bot.config import settings

log = logging.getLogger(__name__)

SESSIYA_TANAFFUS = timedelta(minutes=30)
NAVBAT_CHEGARA = 20000
PARTIYA = 2000
ADMIN_PREFIKS = ("an:", "fa:")

# ── Hodisa turlari ────────────────────────────────────────────────
BOT_START = "BOT_START"
SUBJECT_OPEN = "SUBJECT_OPEN"
TOPIC_OPEN = "TOPIC_OPEN"
LESSON_OPEN = "LESSON_OPEN"
VIDEO_OPEN = "VIDEO_OPEN"
TEST_START = "TEST_START"
QUESTION_VIEW = "QUESTION_VIEW"
ANSWER_SUBMIT = "ANSWER_SUBMIT"
ANSWER_CORRECT = "ANSWER_CORRECT"
ANSWER_WRONG = "ANSWER_WRONG"
NEXT_QUESTION = "NEXT_QUESTION"
TEST_FINISH = "TEST_FINISH"
MOCK_START = "MOCK_START"
MOCK_FINISH = "MOCK_FINISH"
RESULT_VIEW = "RESULT_VIEW"
ERROR_ANALYSIS_OPEN = "ERROR_ANALYSIS_OPEN"
WEAK_TOPIC_OPEN = "WEAK_TOPIC_OPEN"
PLAN_OPEN = "PLAN_OPEN"
SUBSCRIPTION_VIEW = "SUBSCRIPTION_VIEW"
PAYMENT_START = "PAYMENT_START"
BUTTON_CLICK = "BUTTON_CLICK"
COMMAND = "COMMAND"
TEXT_INPUT = "TEXT_INPUT"

NATIJA_TURLARI = (ANSWER_CORRECT, ANSWER_WRONG)

# Fan yopishtiriladigan (akademik) hodisalar.
AKADEMIK = {SUBJECT_OPEN, TOPIC_OPEN, LESSON_OPEN, VIDEO_OPEN, TEST_START,
            QUESTION_VIEW, ANSWER_SUBMIT, ANSWER_CORRECT, ANSWER_WRONG,
            NEXT_QUESTION, TEST_FINISH, MOCK_START, MOCK_FINISH,
            ERROR_ANALYSIS_OPEN, WEAK_TOPIC_OPEN, PLAN_OPEN}

# (callback prefiksi yoki aniq qiymat, hodisa, ekran, id maydoni)
# Prefiks «:» bilan tugaydi; qolganlari aniq moslik.
CALLBACK_QOIDALAR: list[tuple[str, str, str, Optional[str]]] = [
    ("setsubj:", SUBJECT_OPEN, "Fan", "subject_id"),
    ("jrn:topic:", TOPIC_OPEN, "Mavzu", "topic_id"),
    ("topic:", TOPIC_OPEN, "Mavzu", "topic_id"),
    ("jrn:start:", TEST_START, "Test", None),
    ("jrn:micro:", TEST_START, "Test", None),
    ("ans:", ANSWER_SUBMIT, "Test", "test_id"),
    ("jans:", ANSWER_SUBMIT, "Test", "test_id"),
    ("mans:", ANSWER_SUBMIT, "Xatolar", "test_id"),
    ("mock_ans:", ANSWER_SUBMIT, "Mock", None),
    ("test:next", NEXT_QUESTION, "Test", None),
    ("test:new", TEST_START, "Test", None),
    ("test:finish", TEST_FINISH, "Natija", None),
    ("mist:next", NEXT_QUESTION, "Xatolar", None),
    ("mock:start", MOCK_START, "Mock", None),
    ("mock:finish", MOCK_FINISH, "Mock", None),
    ("jrn:video:", VIDEO_OPEN, "Video", None),
    ("jrn:qvideo:", VIDEO_OPEN, "Video", None),
    ("jrn:lesson:", LESSON_OPEN, "Dars", None),
    ("jrn:dars:", LESSON_OPEN, "Dars", None),
    ("jrn:nazariya:", LESSON_OPEN, "Nazariya", None),
    ("jrn:xato:", ERROR_ANALYSIS_OPEN, "Xatolar", None),
    ("mist:open", ERROR_ANALYSIS_OPEN, "Xatolar", None),
    ("mist:start", ERROR_ANALYSIS_OPEN, "Xatolar", None),
    ("oq:xatolar", ERROR_ANALYSIS_OPEN, "Xatolar", None),
    ("oq:zaif", WEAK_TOPIC_OPEN, "Zaif mavzular", None),
    ("oq:xarita", PLAN_OPEN, "Reja", None),
    ("oq:dars", PLAN_OPEN, "Reja", None),
    ("premium:plans", SUBSCRIPTION_VIEW, "Obuna", None),
    ("service:premium", SUBSCRIPTION_VIEW, "Obuna", None),
    ("pkg:", PAYMENT_START, "To'lov", None),
    ("menu:home", BUTTON_CLICK, "Bosh menyu", None),
    ("lang:", BUTTON_CLICK, "Til", None),
    ("placement:", BUTTON_CLICK, "Daraja testi", None),
]

MATN_QOIDALAR: dict[str, tuple[str, str]] = {
    "🧪 Test ishlash": (TEST_START, "Test"),
    "📕 Xato daftari": (ERROR_ANALYSIS_OPEN, "Xatolar"),
    "💎 Premium": (SUBSCRIPTION_VIEW, "Obuna"),
    "🏠 Bosh menyu": (BUTTON_CLICK, "Bosh menyu"),
}

# `F.text.startswith(...)` filtrli reply-tugmalar (`royxatga_ol` ularni ko'rmaydi).
MATN_PREFIKSLAR: dict[str, tuple[str, str]] = {
    "🔄 Fan": (BUTTON_CLICK, "Fanlar"),
}

# Handler filtrlaridan yig'ilgan tugma yozuvlari (`royxatga_ol`).
_MATNLAR: set[str] = set()

_navbat: deque = deque()
_tashlandi = 0
_kesh_sessiya: dict[int, tuple[int, datetime]] = {}
_kesh_oxirgi: dict[int, tuple[Optional[str], Optional[str]]] = {}
_kesh_test: dict[int, Optional[int]] = {}
_kesh_mavzu: dict[int, Optional[int]] = {}
_kesh_fan: dict[int, bool] = {}
# Birinchi haqiqiy (SYNTHETIC emas) hodisa vaqti — `app_settings` da bir marta yoziladi.
KUZATUV_KALITI = "analytics:real_tracking_started_at"
_kuzatuv_belgilangan = False
_fan_yaroqsiz = 0
YAROQSIZ_FAN = "INVALID_SUBJECT_CONTEXT"


def _versiya() -> Optional[str]:
    try:
        return Path("VERSION").read_text(encoding="utf-8").strip()[:24] or None
    except Exception:
        return None


APP_VERSION = _versiya()


# ── Tasniflash (sof funksiyalar) ─────────────────────────────────

def _birinchi_son(qoldiq: str) -> Optional[int]:
    bosh = qoldiq.split(":", 1)[0]
    return int(bosh) if bosh.isdigit() else None


def callback_hodisasi(data: str, tugma_matni: Optional[str]) -> Optional[dict]:
    """`callback_data` → hodisa maydonlari. Admin analytics bosishlari — `None`."""
    data = data or ""
    if data.startswith(ADMIN_PREFIKS):
        return None
    for naqsh, turi, ekran, maydon in CALLBACK_QOIDALAR:
        moslik = data.startswith(naqsh) if naqsh.endswith(":") else data == naqsh
        if not moslik:
            continue
        e: dict[str, Any] = {"event_type": turi, "screen": ekran,
                             "button_text": tugma_matni, "button_code": data[:64]}
        if maydon:
            son = _birinchi_son(data[len(naqsh):])
            if son:
                e[maydon] = son
        if turi == ANSWER_SUBMIT:
            bolak = data[len(naqsh):].split(":")
            if len(bolak) > 1 and len(bolak[1]) <= 4:
                e["metadata_json"] = {"variant": bolak[1]}
        return e
    return {"event_type": BUTTON_CLICK, "screen": None,
            "button_text": tugma_matni, "button_code": data[:64]}


def havola_manba(matn: str) -> dict:
    """/start havolasi qayerdan kelganini qayd etadi: mock80804 -> manba "mock", src_tarix -> "src_tarix".
    Shaxsiy raqamlar (6+ xonali id) saqlanmaydi; foydalanuvchining erkin matni ham saqlanmaydi."""
    qism = matn.split(maxsplit=1)
    if len(qism) < 2:
        return {"havola": False}
    p = qism[1].strip()[:64]
    if not re.fullmatch(r"[A-Za-z0-9_-]+", p):
        return {"havola": True, "manba": "boshqa"}
    manba = re.sub(r"\d+", "", p).strip("_-")[:24] or "raqam"
    md = {"havola": True, "manba": manba}
    if not re.search(r"\d{6,}", p):
        md["kod"] = p[:40]
    return md


def matn_hodisasi(matn: str) -> Optional[dict]:
    """Xabar matni → hodisa. Erkin matnning O'ZI hech qachon qaytmaydi."""
    if not matn:
        return None
    if matn.startswith("/"):
        buyruq = matn[1:].split(maxsplit=1)[0].split("@", 1)[0][:30] if len(matn) > 1 else ""
        if buyruq == "start":
            return {"event_type": BOT_START, "screen": "Start", "button_code": "/start",
                    "metadata_json": havola_manba(matn)}
        return {"event_type": COMMAND, "screen": None, "button_code": f"/{buyruq}"}
    if matn in MATN_QOIDALAR:
        turi, ekran = MATN_QOIDALAR[matn]
        return {"event_type": turi, "screen": ekran, "button_text": matn[:96],
                "button_code": "text"}
    if matn in _MATNLAR:
        return {"event_type": BUTTON_CLICK, "screen": None, "button_text": matn[:96],
                "button_code": "text"}
    for prefiks, (turi, ekran) in MATN_PREFIKSLAR.items():
        if matn.startswith(prefiks):
            # Faqat prefiks yoziladi: tugmaning qolgan qismi (fan nomi) ham
            # ekrandan keladi, lekin `startswith` filtri erkin matnni ham ushlaydi.
            return {"event_type": turi, "screen": ekran, "button_text": prefiks,
                    "button_code": "text"}
    return {"event_type": TEXT_INPUT, "screen": None,
            "metadata_json": {"uzunlik": len(matn)}}


def _routerlar(router):
    yield router
    for ichki in getattr(router, "sub_routers", []) or []:
        yield from _routerlar(ichki)


def matn_filtri_qiymati(filtr) -> Optional[str]:
    """`F.text == "X"` filtridan "X" ni oladi, boshqa filtr uchun `None`."""
    # aiogram 3.x: `FilterObject.magic` — asl MagicFilter; `callback` esa uning
    # bog'langan `resolve` usuli (o'zida `_operations` yo'q).
    sehr = getattr(filtr, "magic", None) or getattr(getattr(filtr, "callback", None), "__self__", None)
    amallar = getattr(sehr, "_operations", None)
    if not amallar or len(amallar) != 2:
        return None
    olish, solish = amallar
    if getattr(olish, "name", None) != "text":
        return None
    if getattr(solish, "comparator", None) is not operator.eq:
        return None
    qiymat = getattr(solish, "right", None)
    return qiymat if isinstance(qiymat, str) else None


def royxatga_ol(dispatcher) -> int:
    """Barcha routerlardagi `F.text == "..."` qiymatlarini tugma deb yig'adi."""
    for router in _routerlar(dispatcher):
        for handler in router.message.handlers:
            for filtr in handler.filters or []:
                q = matn_filtri_qiymati(filtr)
                if q:
                    _MATNLAR.add(q)
    return len(_MATNLAR)


def yangi_sessiyami(oxirgi_faollik: Optional[datetime], vaqt: datetime) -> bool:
    return oxirgi_faollik is None or vaqt - oxirgi_faollik > SESSIYA_TANAFFUS


# ── Navbat ────────────────────────────────────────────────────────

def yoz(user_id: int, event_type: str, **maydonlar) -> None:
    """Hodisani navbatga qo'yadi. Hech qachon istisno chiqarmaydi."""
    global _tashlandi
    if not settings.USER_EVENTS_ENABLED or not (user_id or maydonlar.get("_tg")):
        return
    try:
        if len(_navbat) >= NAVBAT_CHEGARA:
            _tashlandi += 1
            return
        e = {k: v for k, v in maydonlar.items() if v is not None}
        e.update(user_id=int(user_id) if user_id else None, event_type=event_type,
                 event_time=maydonlar.get("event_time") or datetime.utcnow())
        e.setdefault("source", "BOT")
        if APP_VERSION:
            e.setdefault("app_version", APP_VERSION)
        _navbat.append(e)
    except Exception:
        log.exception("faoliyat jurnali: hodisa navbatga qo'yilmadi")


def javob_natijasi(user, test, tanlangan: str, togri: bool,
                   vaqt_s: Optional[int], yechim_korilgan: bool = False) -> None:
    """`record_attempt` dan: javobning to'g'ri/xato natijasi."""
    try:
        yoz(user.id, ANSWER_CORRECT if togri else ANSWER_WRONG,
            screen="Test", test_id=test.id, question_id=test.id,
            topic_id=test.topic_id, result="correct" if togri else "wrong",
            metadata_json={"variant": (tanlangan or "")[:4], "vaqt_s": vaqt_s,
                           **({"yechim": True} if yechim_korilgan else {})})
    except Exception:
        log.exception("faoliyat jurnali: javob natijasi yozilmadi")


def statistika() -> dict:
    return {"navbatda": len(_navbat), "tashlandi": _tashlandi,
            "tugmalar_royxati": len(_MATNLAR), "fan_yaroqsiz": _fan_yaroqsiz}


# ── Yozish ────────────────────────────────────────────────────────

async def _sessiya(s, uid: int, vaqt: datetime, manba: str, fan: Optional[int],
                   tegilgan: dict[int, datetime]) -> int:
    """`tegilgan` — partiya oxirida bitta UPDATE bilan yoziladigan last_activity_at."""
    from sqlalchemy import select, update

    from bot.models_analitika import UserSession

    kesh = _kesh_sessiya.get(uid)
    if kesh is None:
        qator = (await s.execute(
            select(UserSession.session_id, UserSession.last_activity_at, UserSession.ended_at)
            .where(UserSession.user_id == uid)
            .order_by(UserSession.last_activity_at.desc()).limit(1))).first()
        if qator is not None and qator.ended_at is None:
            kesh = (qator.session_id, qator.last_activity_at)

    if kesh is not None and not yangi_sessiyami(kesh[1], vaqt):
        tegilgan[kesh[0]] = max(vaqt, tegilgan.get(kesh[0], vaqt))
        _kesh_sessiya[uid] = (kesh[0], vaqt)
        return kesh[0]
    if kesh is not None:
        await s.execute(update(UserSession).where(UserSession.session_id == kesh[0])
                        .values(ended_at=kesh[1]))
    yangi = UserSession(user_id=uid, started_at=vaqt, last_activity_at=vaqt,
                        source=manba, subject_id=fan)
    s.add(yangi)
    await s.flush()
    _kesh_sessiya[uid] = (yangi.session_id, vaqt)
    return yangi.session_id


async def _oldingi(s, uid: int) -> tuple[Optional[str], Optional[str]]:
    if uid in _kesh_oxirgi:
        return _kesh_oxirgi[uid]
    from sqlalchemy import select

    from bot.models_analitika import UserEvent

    tugma = (await s.execute(
        select(UserEvent.button_text, UserEvent.button_code).where(
            UserEvent.user_id == uid,
            (UserEvent.button_text.is_not(None)) | (UserEvent.button_code.is_not(None)))
        .order_by(UserEvent.id.desc()).limit(1))).first()
    ekran = (await s.execute(
        select(UserEvent.screen).where(UserEvent.user_id == uid, UserEvent.screen.is_not(None))
        .order_by(UserEvent.id.desc()).limit(1))).scalar()
    natija = ((tugma.button_text or tugma.button_code) if tugma else None, ekran)
    _kesh_oxirgi[uid] = natija
    return natija


async def _mavzu_fani(s, mid: int) -> Optional[int]:
    from sqlalchemy import select

    from bot.database import Topic

    if mid not in _kesh_mavzu:
        _kesh_mavzu[mid] = (await s.execute(
            select(Topic.subject_id).where(Topic.id == mid))).scalar()
    return _kesh_mavzu[mid]


async def _fan_va_mavzu(s, e: dict, joriy_fan: Optional[int] = None) -> None:
    """Akademik hodisaning fani — FAQAT kanonik bog'lanishdan.

        obyekt     test → mavzu → fan, yoki mavzu → fan
        tanlov     `setsubj:<id>` — o'quvchi bosgan fan (subjects da bo'lsa)
        joriy_fan  obyektsiz ekran (xato daftari, reja, «🧪 Test ishlash»):
                   bot uni aynan `current_subject_id` bo'yicha chizadi.

    Obyektli hodisa joriy fanga HECH QACHON suyanmaydi: savol topilmasa
    yoki savol va mavzu fani zid bo'lsa — `subject_id=NULL` va
    INVALID_SUBJECT_CONTEXT. Analyticsga kirmaydi, oqim yiqilmaydi.
    """
    global _fan_yaroqsiz
    from sqlalchemy import select

    from bot.database import Subject, Test

    for kesh in (_kesh_test, _kesh_mavzu, _kesh_fan):
        if len(kesh) > 20000:
            kesh.clear()
    sabab: Optional[str] = None
    fanlar: set = set()
    tid = e.get("test_id") or e.get("question_id")
    if tid:
        if tid not in _kesh_test:
            _kesh_test[tid] = (await s.execute(
                select(Test.topic_id).where(Test.id == tid))).scalar()
        if _kesh_test[tid] is None:
            sabab = "savol_topilmadi"
        else:
            fanlar.add(await _mavzu_fani(s, _kesh_test[tid]))
            e.setdefault("topic_id", _kesh_test[tid])
    mid = e.get("topic_id")
    if mid and sabab is None:
        fanlar.add(await _mavzu_fani(s, mid))
    obyektli = bool(tid or mid)
    if None in fanlar:
        sabab = sabab or "mavzu_fani_yoq"
    tanlangan = e.get("subject_id")
    if tanlangan is not None and sabab is None:
        if tanlangan not in _kesh_fan:
            _kesh_fan[tanlangan] = (await s.execute(
                select(Subject.id).where(Subject.id == tanlangan))).scalar() is not None
        if _kesh_fan[tanlangan]:
            fanlar.add(tanlangan)
        else:
            sabab = "fan_topilmadi"
    fanlar.discard(None)
    manba = None
    if sabab is None and len(fanlar) > 1:
        sabab = "fanlar_zid"
    elif sabab is None and fanlar:
        e["subject_id"], manba = next(iter(fanlar)), ("obyekt" if obyektli else "tanlov")
    elif sabab is None and not obyektli and joriy_fan:
        e["subject_id"], manba = joriy_fan, "joriy_fan"
    elif sabab is None:
        sabab = "fan_aniqlanmadi"
    meta = dict(e.get("metadata_json") or {})
    if sabab:
        _fan_yaroqsiz += 1
        e["subject_id"] = None
        meta.update(subject_status=YAROQSIZ_FAN, sabab=sabab)
        log.info("%s %s", YAROQSIZ_FAN, json.dumps(
            {"event_type": e.get("event_type"), "sabab": sabab, "user_id": e.get("user_id"),
             "test_id": tid, "topic_id": mid}))
    else:
        meta["fan_manba"] = manba
    e["metadata_json"] = meta


async def flush(chegara: int = PARTIYA) -> int:
    """Navbatdagi hodisalarni bitta tranzaksiyada yozadi. Yozilganlar soni."""
    if not _navbat:
        return 0
    partiya = []
    while _navbat and len(partiya) < chegara:
        partiya.append(_navbat.popleft())

    from bot.database import SessionLocal
    from bot.models_analitika import UserEvent

    global _kuzatuv_belgilangan
    kesh_nusxa = dict(_kesh_oxirgi)
    tegilgan: dict[int, datetime] = {}
    haqiqiy: list[datetime] = []
    try:
        from sqlalchemy import update

        from bot.models_analitika import UserSession

        async with SessionLocal() as s:
            for e in partiya:
                e = dict(e)
                zaxira_fan = e.pop("_fan_zaxira", None)
                tg = e.pop("_tg", None)
                if not e.get("user_id"):
                    topildi = await _tg_dan(s, tg)
                    if topildi is None:
                        continue
                    e["user_id"] = topildi[0]
                    zaxira_fan = zaxira_fan or topildi[1]
                if e["event_type"] in AKADEMIK:
                    await _fan_va_mavzu(s, e, zaxira_fan)
                else:
                    e.pop("subject_id", None)
                uid = e["user_id"]
                sid = await _sessiya(s, uid, e["event_time"], e.get("source", "BOT"),
                                     e.get("subject_id"), tegilgan)
                oldingi_tugma, oldingi_ekran = await _oldingi(s, uid)
                s.add(UserEvent(session_id=sid, previous_button=oldingi_tugma,
                                previous_screen=oldingi_ekran, **e))
                if e.get("source", "BOT") != SYNTHETIC:
                    haqiqiy.append(e["event_time"])
                if e["event_type"] not in NATIJA_TURLARI:
                    tugma = e.get("button_text") or e.get("button_code")
                    _kesh_oxirgi[uid] = (tugma or oldingi_tugma,
                                         e.get("screen") or oldingi_ekran)
            for sid, vaqt in tegilgan.items():
                await s.execute(update(UserSession).where(UserSession.session_id == sid)
                                .values(last_activity_at=vaqt))
            if haqiqiy and not _kuzatuv_belgilangan:
                await _kuzatuv_boshini_yoz(s, min(haqiqiy))
            await s.commit()
        if haqiqiy:
            _kuzatuv_belgilangan = True
    except Exception:
        log.exception("faoliyat jurnali: %d hodisa yozilmadi", len(partiya))
        _kesh_sessiya.clear()
        _kesh_oxirgi.clear()
        _kesh_oxirgi.update(kesh_nusxa)
        return 0
    return len(partiya)


async def _kuzatuv_boshini_yoz(s, vaqt: datetime) -> None:
    """Faqat birinchi marta: mavjud qiymat hech qachon qayta yozilmaydi."""
    from bot.database import AppSetting

    if await s.get(AppSetting, KUZATUV_KALITI) is None:
        s.add(AppSetting(key=KUZATUV_KALITI, value=vaqt.isoformat(timespec="seconds")))


async def kuzatuv_boshi(s) -> Optional[datetime]:
    """REAL_TRACKING_STARTED_AT (UTC). Jurnal hali yozmagan bo'lsa None."""
    from bot.database import AppSetting

    x = await s.get(AppSetting, KUZATUV_KALITI)
    try:
        return datetime.fromisoformat(x.value) if x and x.value else None
    except ValueError:
        return None


def keshni_tozala() -> None:
    global _kuzatuv_belgilangan
    _kuzatuv_belgilangan = False
    _kesh_sessiya.clear()
    _kesh_oxirgi.clear()
    _kesh_tg.clear()
    _oxirgi_savol.clear()
    _kesh_test.clear()
    _kesh_mavzu.clear()
    _kesh_fan.clear()


async def yozuv_loop(oraliq: float = 1.0) -> None:
    """Fon vazifa: har `oraliq` soniyada navbatni yozadi."""
    while True:
        await asyncio.sleep(oraliq)
        try:
            while await flush():
                if len(_navbat) < PARTIYA:
                    break
        except Exception:
            log.exception("faoliyat jurnali: fon yozuv xatosi")


# ── Middleware ────────────────────────────────────────────────────

def _tugma_matni(callback) -> Optional[str]:
    kb = getattr(getattr(callback, "message", None), "reply_markup", None)
    for qator in getattr(kb, "inline_keyboard", None) or []:
        for b in qator:
            if getattr(b, "callback_data", None) == callback.data:
                return (b.text or "")[:96] or None
    return None


class FaoliyatMiddleware(BaseMiddleware):
    """Har yangilanishni handlerdan OLDIN jurnalga qo'yadi (bloklamaydi)."""

    async def __call__(self, handler, event, data):
        if settings.USER_EVENTS_ENABLED:
            try:
                await self._yoz(event, data)
            except Exception:
                log.exception("faoliyat jurnali: middleware xatosi")
        return await handler(event, data)

    async def _yoz(self, event, data) -> None:
        user = data.get("user")
        if user is None or not getattr(user, "id", None):
            return
        callback = getattr(event, "callback_query", None)
        xabar = getattr(event, "message", None)
        if callback is None and xabar is None:
            return

        session = data.get("session")
        if session is not None:
            from bot.services.umumiy import preview

            tg = int(getattr(user, "tg_user_id", 0) or 0)
            if await preview.yoqilganmi(session, user):
                _preview_tg.add(tg)     # bu odamga chiqqan savol ham yozilmasin
                return
            _preview_tg.discard(tg)

        if callback is not None:
            e = callback_hodisasi(callback.data or "", _tugma_matni(callback))
        else:
            if xabar.text is None:
                return
            e = matn_hodisasi(xabar.text)
        if e is None:
            return
        if e["event_type"] in AKADEMIK and getattr(user, "fan_tanlandi", True):
            e["_fan_zaxira"] = getattr(user, "current_subject_id", None)
        turi = e.pop("event_type")
        yoz(user.id, turi, **e)


# ── Admin ekranidagi nomlar ───────────────────────────────────────

# Staging va yuk sinovi hodisalari shu manba bilan yoziladi: ular ekranda
# ko'rinadi, lekin «Faoliyat loglari: ... dan boshlab» sanasiga kirmaydi.
SYNTHETIC = "SYNTHETIC"

TUGMA_NOMLARI = {
    BOT_START: "Start", SUBJECT_OPEN: "Fan tanlandi", TOPIC_OPEN: "Mavzu ochildi",
    LESSON_OPEN: "Dars", VIDEO_OPEN: "Video", TEST_START: "Test boshlandi",
    QUESTION_VIEW: "👁 Savol ko'rsatildi", ANSWER_SUBMIT: "Javob", NEXT_QUESTION: "➡️ Keyingi savol",
    TEST_FINISH: "🏁 Tugatish", MOCK_START: "Mock boshlandi", MOCK_FINISH: "Mock tugadi",
    RESULT_VIEW: "Natija", ERROR_ANALYSIS_OPEN: "Xatolar tahlili", WEAK_TOPIC_OPEN: "Zaif mavzular",
    PLAN_OPEN: "Reja", SUBSCRIPTION_VIEW: "Obuna", PAYMENT_START: "To'lov", TEXT_INPUT: "matn yozdi",
}


def tugma_nomi(e) -> str:
    """Admin ko'radigan nom. `button_code` (callback_data) HECH QACHON chiqmaydi.

    Yozuv yo'q bo'lsa (klaviaturasiz xabar, eski mijoz) hodisa turining
    o'zbekcha nomi olinadi. Faqat foydalanuvchi o'zi yozgan `/buyruq` ko'rsatiladi.
    """
    if e.button_text:
        return e.button_text
    if e.event_type == COMMAND:
        kod = e.button_code or ""
        return kod if kod.startswith("/") else "buyruq"
    if e.event_type == BUTTON_CLICK:
        return f"tugma · {e.screen}" if e.screen else "tugma"
    return TUGMA_NOMLARI.get(e.event_type, "harakat")


# ── QUESTION_VIEW: bot yuborgan savol ─────────────────────────────
#
# Savol beshta oqimda (test, journey, xato daftari, mock, daraja testi)
# har xil joyda yuboriladi. Yagona umumiy nuqta — botning CHIQUVCHI
# so'rovi: javob tugmalari (`ans:` `jans:` `mans:` `mock_ans:` `plans:`)
# bor xabar = o'quvchiga savol ko'rsatildi. Telegram qabul qilgandan
# keyin yoziladi.

SAVOL_NAQSH = re.compile(r"^(ans|jans|mock_ans|plans):(\d+):")
SAVOL_EKRANI = {"ans": "Test", "jans": "Test", "mock_ans": "Mock", "plans": "Daraja testi",
                "mans": "Xatolar"}
YUBORISH_USULLARI = {"SendMessage", "SendPhoto", "SendDocument", "EditMessageText",
                     "EditMessageCaption", "EditMessageMedia", "EditMessageReplyMarkup"}
TAKROR_OYNA = timedelta(minutes=30)

_preview_tg: set[int] = set()
_oxirgi_savol: dict[int, tuple[tuple, datetime]] = {}
_kesh_tg: dict[int, tuple[int, Optional[int]]] = {}


def savol_kaliti(reply_markup) -> Optional[tuple[str, Optional[int]]]:
    """Klaviaturadan (ekran, test_id). Savol klaviaturasi bo'lmasa `None`."""
    qatorlar = getattr(reply_markup, "inline_keyboard", None)
    if qatorlar is None and isinstance(reply_markup, dict):
        qatorlar = reply_markup.get("inline_keyboard")
    for qator in qatorlar or []:
        for b in qator:
            data = b.get("callback_data") if isinstance(b, dict) else getattr(b, "callback_data", None)
            if not data:
                continue
            m = SAVOL_NAQSH.match(data)
            if m:
                return SAVOL_EKRANI[m.group(1)], int(m.group(2))
            if data.startswith("mans:"):
                return SAVOL_EKRANI["mans"], None
    return None


def savol_korsatildi(method) -> None:
    """Chiqqan so'rov savol bo'lsa QUESTION_VIEW navbatga qo'yiladi."""
    if not settings.USER_EVENTS_ENABLED or type(method).__name__ not in YUBORISH_USULLARI:
        return
    kalit = savol_kaliti(getattr(method, "reply_markup", None))
    chat = getattr(method, "chat_id", None)
    if kalit is None or not isinstance(chat, int) or chat <= 0 or chat in _preview_tg:
        return
    hozir = datetime.utcnow()
    oldingi = _oxirgi_savol.get(chat)
    # Bir savol xabari tahrirlanganda (tugma belgilash) qayta sanalmaydi.
    if kalit[1] is not None and oldingi and oldingi[0] == kalit and hozir - oldingi[1] < TAKROR_OYNA:
        return
    if len(_oxirgi_savol) > 50000:
        _oxirgi_savol.clear()
    _oxirgi_savol[chat] = (kalit, hozir)
    yoz(None, QUESTION_VIEW, _tg=chat, screen=kalit[0], test_id=kalit[1], question_id=kalit[1],
        event_time=hozir)


try:
    from aiogram.client.session.middlewares.base import BaseRequestMiddleware
except Exception:  # pragma: no cover
    BaseRequestMiddleware = object


class SavolKuzatuvchi(BaseRequestMiddleware):
    async def __call__(self, make_request, bot, method):
        javob = await make_request(bot, method)
        try:
            savol_korsatildi(method)
        except Exception:
            log.exception("faoliyat jurnali: QUESTION_VIEW yozilmadi")
        return javob


def botga_ulash(bot) -> None:
    bot.session.middleware(SavolKuzatuvchi())


async def _tg_dan(s, tg: Optional[int]) -> Optional[tuple[int, Optional[int]]]:
    """Telegram ID → (users.id, tanlangan fan yoki None)."""
    if not tg:
        return None
    if tg not in _kesh_tg:
        from sqlalchemy import select

        from bot.database import User

        q = (await s.execute(select(User.id, User.current_subject_id, User.fan_tanlandi)
                             .where(User.tg_user_id == tg))).first()
        if q is None:
            return None
        if len(_kesh_tg) > 50000:
            _kesh_tg.clear()
        _kesh_tg[tg] = (q.id, q.current_subject_id if q.fan_tanlandi else None)
    return _kesh_tg[tg]
