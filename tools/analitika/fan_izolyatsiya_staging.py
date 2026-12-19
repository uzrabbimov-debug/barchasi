# -*- coding: utf-8 -*-
"""Fan izolyatsiyasi — STAGING (Checkpoint 1). Production'ga TEGMAYDI.

  1. `data/staging/fan_izolyatsiya.db` — sintetik to'plam (`fan_dataset.py`)
  2. crawler: Matematika / Fizika / Tarix — har ekran; rol × fan huquq matritsasi
  3. checkpoint ko'rinishlari (11 ekran) → `fan_izolyatsiya_preview.json`
  4. production NUSXASI: `data/ai_ustoz.db` backup API bilan ko'chiriladi
     (manba read-only, SHA256 oldin/keyin) → quruq audit → NUSXADA indeks
     ko'chirmasi → EXPLAIN QUERY PLAN va so'rov vaqtlari
  5. `fan_izolyatsiya_hisobot.json`

    python tools/analitika/fan_izolyatsiya_staging.py
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import os
import sqlite3
import sys
import time
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
MANBA = ILDIZ / "data" / "ai_ustoz.db"
PAPKA = ILDIZ / "data" / "staging"
STAGING = PAPKA / "fan_izolyatsiya.db"
NUSXA = PAPKA / "fan_izolyatsiya_prodnusxa.db"
assert MANBA.resolve() not in (STAGING.resolve(), NUSXA.resolve())

os.environ.update(DATABASE_URL=f"sqlite+aiosqlite:///{STAGING.as_posix()}", BOT_TOKEN="1:sinov", ADMIN_IDS="",
                  SUBJECT_ISOLATED_ANALYTICS_ENABLED="true", USER_EVENTS_ENABLED="false", AI_API_KEY="",
                  DEV_AUTH_BYPASS="false")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

KORINISHLAR = (   # (nom, tg, callback) — {fiz_test} va {mat_urinish} keyin to'ldiriladi
    ("1. Admin fan tanlash", "SUPER", "fa:h"),
    ("2. Tarix dashboard", "SUPER", "fa:d:5:7"),
    ("3. Fizika dashboard", "SUPER", "fa:d:4:7"),
    ("4. Matematika dashboard", "SUPER", "fa:d:1:7"),
    ("5. Tarix user card", "SUPER", "fa:u:5:1"),
    ("6. Fizika user card", "SUPER", "fa:u:4:1"),
    ("7. Tarix xatolar", "SUPER", "fa:x:5:7"),
    ("8. Fizika xatolar", "SUPER", "fa:x:4:7"),
    ("9. Test detail (Fizika)", "SUPER", "fa:ur:4:1:{fiz_test}"),
    ("10. Mock detail (Tarix)", "SUPER", "fa:md:5:1:5003"),
    ("11. Cross-subject denied (Mat eksperti → Tarix)", "MAT_EKSPERT", "fa:ux:5:1"),
    ("+ User 360 (fan tablari)", "SUPER", "fa:us:1"),
    ("+ Barcha fanlar — kesimda", "SUPER", "fa:g:a"),
    ("+ Tarix: individual xatolar", "SUPER", "fa:ux:5:1"),
    ("+ INTEGRITY_ERROR (Mat javobi Fizika ekranida)", "SUPER", "fa:ua:4:1:{mat_urinish}"),
    ("+ Aniqlanmagan eski ma'lumotlar", "SUPER", "fa:lg"),
)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


async def sintetik() -> dict:
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

    import bot.mock_models  # noqa: F401
    import bot.models_analitika  # noqa: F401
    import bot.models_oquv  # noqa: F401
    import bot.models_sotuv  # noqa: F401
    from bot.database import Base
    from bot.handlers.admin import fan_tahlili as FT
    from bot.services.analitika import fan_doirasi as FD
    from bot.services.analitika import fan_xizmati as FX
    from tools.analitika import fan_dataset as DS

    PAPKA.mkdir(parents=True, exist_ok=True)
    if STAGING.exists():
        STAGING.unlink()
    engine = create_async_engine(os.environ["DATABASE_URL"])
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    s = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)()
    hozir = await DS.yarat(s)
    hisob: dict = {"staging": str(STAGING), "yaratildi": hozir.isoformat()}

    sup = await DS.admin(s, DS.SUPER)
    crawl = {}
    for sid in DS.AKTIV_NATIJALI:
        FD.KESH.tozala()
        t = time.perf_counter()
        r = await DS.crawl(s, sup, [f"fa:d:{sid}:7"], chegara=400, excel=True)
        crawl[DS.FANLAR[sid][1]] = {"ekran": len(r), "xato": DS.tekshir_crawl(r, sid),
                                    "excel": [x["hujjat"] for x in r if x["hujjat"]],
                                    "soniya": round(time.perf_counter() - t, 1)}
    hisob["crawl"] = crawl
    matritsa = await DS.huquq_matritsasi(s)
    hisob["huquq"] = {k: v for k, v in matritsa.items() if k != "qatorlar"}

    svc = FX.AnalyticsService(s)
    hisob["p0_kartalar"] = {DS.FANLAR[sid][1]: {"savol": k.savollar, "togri": k.togri, "xato": k.xato,
                                                "accuracy": k.accuracy, "mock": k.mock}
                            for sid in DS.AKTIV_NATIJALI if (k := await svc.get_user_card(DS.ALI, sid))}
    hisob["audit_sintetik"] = await FX.integrity_audit(s)

    to_ldir = {"fiz_test": (await svc.get_user_tests(DS.ALI, DS.FIZ))[0].kalit,
               "mat_urinish": (await svc.get_user_tests(DS.ALI, DS.MAT))[-1].attempt_idlar[0]}
    korinish = []
    for nom, rol, cb in KORINISHLAR:
        cb = cb.format(**to_ldir)
        FD.KESH.tozala()
        ekran, st = await FT.ekran_ol(s, await DS.admin(s, getattr(DS, rol)), cb, DS.SoxtaHolat())
        korinish.append({"nom": nom, "rol": DS.XODIMLAR[getattr(DS, rol)][1], "callback": cb, "holat": st,
                         "matn": ekran.matn, "tugmalar": [[b.text for b in q] for q in ekran.tugmalar if q]})
    (PAPKA / "fan_izolyatsiya_preview.json").write_text(
        json.dumps(korinish, ensure_ascii=False, indent=1), encoding="utf-8")
    hisob["korinishlar"] = [(k["nom"], k["holat"]) for k in korinish]
    await s.close()
    await engine.dispose()
    return hisob


def prod_nusxa() -> dict:
    from migrations import fan_izolyatsiya_20260915 as M

    oldin = sha(MANBA)
    if NUSXA.exists():
        NUSXA.unlink()
    manba = sqlite3.connect(f"file:{MANBA.as_posix()}?mode=ro", uri=True)
    nusxa = sqlite3.connect(NUSXA)
    try:
        manba.backup(nusxa)
    finally:
        nusxa.close()
        manba.close()
    quruq, yoz = PAPKA / "fan_izolyatsiya_audit_quruq.json", PAPKA / "fan_izolyatsiya_kochirma_nusxada.json"
    with redirect_stdout(io.StringIO()):
        kod_quruq = M.main(["--baza", str(NUSXA), "--json", str(quruq)])
        kod_yoz = M.main(["--yoz", "--baza", str(NUSXA), "--zaxirasiz", "--json", str(yoz)])
    q, y = json.loads(quruq.read_text(encoding="utf-8")), json.loads(yoz.read_text(encoding="utf-8"))
    kamaygan = {k: (v, y["qatorlar_keyin"].get(k)) for k, v in q["qatorlar_oldin"].items()
                if y["qatorlar_keyin"].get(k, 0) < v}
    return {"manba_sha_oldin": oldin, "manba_sha_keyin": sha(MANBA), "manba_ozgarmadi": oldin == sha(MANBA),
            "quick_check": q["quick_check"], "fan_audit": q["fan_audit"], "reja": q["reja"],
            "kod_quruq": kod_quruq, "kod_yoz": kod_yoz, "qoshildi": y.get("qoshilgan_obyektlar"),
            "row_decrease": kamaygan, "asosiy_qatorlar": {k: q["qatorlar_oldin"].get(k) for k in (
                "users", "test_attempts", "user_topic_progress", "mock_attempts", "mock_answers",
                "user_subject_subscriptions", "staff_roles", "staff_subject_permissions", "user_events")}}


async def nusxa_tahlil() -> dict:
    from sqlalchemy import distinct, func
    from sqlalchemy.dialects import sqlite as dialekt
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

    from bot.database import Test, TestAttempt, User
    from bot.models_analitika import UserEvent
    from bot.services.analitika import fan_doirasi as FD
    from bot.services.analitika import fan_xizmati as FX
    from bot.services.analitika import jurnal as J
    from sqlalchemy import select

    engine = create_async_engine(f"sqlite+aiosqlite:///{NUSXA.as_posix()}")
    s = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)()
    svc = FX.AnalyticsService(s, kesh=FD.FanKeshi(ttl=0))
    uid = (await s.execute(select(TestAttempt.user_id).join(FX.TA, FX.TA.id == TestAttempt.topic_id)
                           .group_by(TestAttempt.user_id).having(func.count(distinct(FX.TA.subject_id)) > 2)
                           .order_by(func.count().desc()).limit(1))).scalar()
    if uid is None:
        uid = (await s.execute(select(TestAttempt.user_id).limit(1))).scalar()
    fanlar = [f.id for f in await svc.subjects(None)]
    vaqt, kesim = {}, {}
    for sid in fanlar:
        for nom, chaqir in (("dashboard_30", lambda sid=sid: svc.get_subject_dashboard(sid, "30")),
                            ("xatolar_30", lambda sid=sid: svc.get_subject_mistakes(sid, "30")),
                            ("mavzular_30", lambda sid=sid: svc.get_topic_stats(sid, "30")),
                            ("savollar_30", lambda sid=sid: svc.get_question_stats(sid, "30")),
                            ("online", lambda sid=sid: svc.get_online(sid)),
                            ("user_karta", lambda sid=sid: svc.get_user_card(uid, sid)),
                            ("user_xatolar", lambda sid=sid: svc.get_user_mistakes(uid, sid)),
                            ("user_testlar", lambda sid=sid: svc.get_user_tests(uid, sid))):
            t = time.perf_counter()
            await chaqir()
            vaqt[f"{sid}:{nom}"] = round((time.perf_counter() - t) * 1000, 1)
        k = await svc.get_user_card(uid, sid)
        kesim[sid] = {"savol": k.savollar, "togri": k.togri, "accuracy": k.accuracy}
    jami = (await s.execute(select(func.count(TestAttempt.id)).where(TestAttempt.user_id == uid))).scalar()
    await s.close()
    await engine.dispose()

    chegara = datetime.utcnow() - timedelta(minutes=5)
    oxirgi = (select(UserEvent.user_id, func.max(UserEvent.id).label("eid"))
              .where(UserEvent.event_time >= chegara, UserEvent.source != J.SYNTHETIC)
              .group_by(UserEvent.user_id).subquery())
    sorovlar = {
        "user_mistakes": FX.javoblar(func.count(TestAttempt.id), sid=5).where(
            TestAttempt.user_id == uid, TestAttempt.is_correct.is_not(True)),
        "subject_dashboard": FX.javoblar(func.count(TestAttempt.id), func.count(distinct(TestAttempt.user_id)),
                                         sid=5).where(TestAttempt.attempted_at >= datetime.utcnow() - timedelta(days=30)),
        "topic_stats": FX.javoblar(FX.TA.id, func.count(TestAttempt.id), sid=5).group_by(FX.TA.id),
        "question_stats": FX.javoblar(Test.id, func.count(TestAttempt.id), sid=5).group_by(Test.id),
        "online_list": select(UserEvent.id, User.first_name).join(oxirgi, UserEvent.id == oxirgi.c.eid)
        .join(User, User.id == UserEvent.user_id).where(UserEvent.subject_id == 5),
    }
    rejalar = {}
    conn = sqlite3.connect(f"file:{NUSXA.as_posix()}?mode=ro", uri=True)
    for nom, so in sorovlar.items():
        c = so.compile(dialect=dialekt.dialect())
        qiymat = [c.params[k] for k in c.positiontup]
        qiymat = [v.isoformat(sep=" ") if isinstance(v, datetime) else v for v in qiymat]
        rejalar[nom] = [r[3] for r in conn.execute("EXPLAIN QUERY PLAN " + str(c), qiymat)]
    conn.close()
    return {"sinov_user_id": uid, "user_jami_javob": jami, "user_fan_kesimi": kesim,
            "fan_kesimi_yigindisi": sum(v["savol"] for v in kesim.values()),
            "vaqt_ms": vaqt, "eng_sekin_ms": max(vaqt.values()) if vaqt else None, "rejalar": rejalar}


async def main() -> None:
    hisob = {"sintetik": await sintetik()}
    if MANBA.exists():
        hisob["prod_nusxa"] = prod_nusxa()
        hisob["nusxa_tahlil"] = await nusxa_tahlil()
    (PAPKA / "fan_izolyatsiya_hisobot.json").write_text(
        json.dumps(hisob, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(hisob, ensure_ascii=False, indent=1, default=str)[:6000])


if __name__ == "__main__":
    asyncio.run(main())
