# -*- coding: utf-8 -*-
"""Admin analytics v2 — Checkpoint 1 STAGING sinovi.

FAQAT NUSXADA ISHLAYDI. `data/ai_ustoz.db` sqlite backup API bilan
`data/staging/analitika_v2.db` ga ko'chiriladi; manba faqat o'qish
rejimida ochiladi va uning SHA256 i boshida va oxirida solishtiriladi.

Nima qiladi:
  1. ko'chirma (`--zaxirasiz`, nusxada) + takroriy yugurish (idempotent)
  2. 10 sintetik o'quvchi + 5 xodim (tg 990001–990010, 990100–990104)
  3. A va B o'quvchilar HAQIQIY dispatcher orqali bosib o'tadi
  4. admin ekranlari → ko'rinish (markdown), boshi berk ekran qidiruvi
  5. huquq sinovlari, 100k hodisa yuk sinovi, EXPLAIN QUERY PLAN
  6. DATA_LOSS: manba xeshi, nusxada qator soni kamaymagani

    python tools/analitika/staging.py
"""
from __future__ import annotations

import asyncio
import hashlib
import html
import io
import json
import os
import random
import re
import sqlite3
import sys
import time
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
MANBA = ILDIZ / "data" / "ai_ustoz.db"
STAGING = ILDIZ / "data" / "staging" / "analitika_v2.db"
CHIQISH = Path(os.environ.get("CP1_CHIQISH") or (ILDIZ / "data" / "staging"))

assert STAGING.resolve() != MANBA.resolve()

# ── bot import qilinishidan OLDIN: muhit ─────────────────────────
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{STAGING.as_posix()}"
os.environ["BOT_TOKEN"] = "1:sinov"
os.environ["ADMIN_IDS"] = "990100"
os.environ["ADMIN_ANALYTICS_V2_ENABLED"] = "true"
os.environ["ADMIN_ANALYTICS_V2_ALLOWLIST"] = ""
os.environ["USER_EVENTS_ENABLED"] = "true"
os.environ["DEV_AUTH_BYPASS"] = "false"
os.environ["AI_API_KEY"] = ""

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BOSH_ADMIN, EKSPERT, SOTUV, VIDEO, KOP_ROL = 990100, 990101, 990102, 990103, 990104
MAT, FIZ, TARIX = 1, 4, 5
MAT_MAVZU = 87          # ms03_026 Logarifmik tenglamalar
FIZ_MAVZU = 682         # fzi_004 Harakatning nisbiyligi (KINEMATIKA)
A_XATO = {2, 6, 10, 14, 18}   # 0-asosli: 5 ta xato → 15/20

natija: dict = {"boshlandi": datetime.now().isoformat(timespec="seconds")}
korinishlar: list[tuple[str, object]] = []
barcha_ekranlar: list[tuple[str, object]] = []


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def hozir_s(dt: datetime | None = None) -> str:
    return (dt or datetime.utcnow()).strftime("%Y-%m-%d %H:%M:%S.%f")


def qatorlar(conn) -> dict[str, int]:
    return {n: conn.execute(f'select count(*) from "{n}"').fetchone()[0] for (n,) in conn.execute(
        "select name from sqlite_master where type='table' and name not like 'sqlite_%'")}


def qosh(conn, jadval: str, qiymat: dict) -> int:
    q = dict(qiymat)
    for _, nom, tur, notnull, dflt, pk in conn.execute(f'pragma table_info("{jadval}")'):
        if pk or nom in q or not notnull or dflt is not None:
            continue
        t = (tur or "").upper()
        if "DATE" in t or "TIME" in t:
            q[nom] = hozir_s()
        elif any(x in t for x in ("INT", "BOOL", "FLOAT", "NUM", "REAL")):
            q[nom] = 0
        else:
            q[nom] = ""
    ustun = ",".join(f'"{k}"' for k in q)
    conn.execute(f'insert into "{jadval}" ({ustun}) values ({",".join("?" * len(q))})', list(q.values()))
    return conn.execute("select last_insert_rowid()").fetchone()[0]


# ── 1. nusxa + ko'chirma ──────────────────────────────────────────

def nusxa_ol() -> None:
    STAGING.parent.mkdir(parents=True, exist_ok=True)
    for suf in ("", "-wal", "-shm", "-journal"):
        p = Path(str(STAGING) + suf)
        if p.exists():
            p.unlink()
    manba = sqlite3.connect(f"file:{MANBA.as_posix()}?mode=ro", uri=True)
    nishon = sqlite3.connect(STAGING)
    manba.backup(nishon)
    nishon.close()
    manba.close()


def kochirma() -> None:
    from migrations import admin_analytics_v2_20260914 as M

    for bosqich in ("birinchi", "takror"):
        buf = io.StringIO()
        with redirect_stdout(buf):
            kod = M.main(["--yoz", "--baza", str(STAGING), "--zaxirasiz"])
        matn = buf.getvalue()
        j = json.loads(matn[matn.index("{"):]) if "{" in matn else {}
        natija[f"kochirma_{bosqich}"] = {
            "kod": kod, "qoshilgan_obyektlar": j.get("qoshilgan_obyektlar"),
            "mavjud_jadval_qator_kamaygan": j.get("mavjud_jadval_qator_kamaygan"),
            "mavjud_jadval_mazmun_ozgargan": j.get("mavjud_jadval_mazmun_ozgargan"),
            "mavjud_jadval_soni": j.get("mavjud_jadval_soni"),
            "jami_qator_oldin": j.get("jami_qator_oldin"), "jami_qator_keyin": j.get("jami_qator_keyin"),
            "sxema_xeshi_oldin": j.get("sxema_xeshi_oldin"), "sxema_xeshi_keyin": j.get("sxema_xeshi_keyin")}
        assert kod == 0, matn


# ── 2. sintetik foydalanuvchilar ──────────────────────────────────

OQUVCHILAR = [
    # tg, ism, username, fan, telefon, familiya
    (990001, "Ali", "ali_sinov", MAT, "+998901234567", "Valiyev"),
    (990002, "Bekzod", "bekzod_sinov", FIZ, "+998911112233", "Rahimov"),
    (990003, "Charos", None, FIZ, None, None),
    (990004, "Dilnoza", "dilnoza_s", TARIX, None, None),
    (990005, "Eldor", None, MAT, None, None),
    (990006, "Farruh", "farruh_s", TARIX, None, None),
    (990007, "Gulnora", None, MAT, None, None),
    (990008, "Hasan", None, MAT, None, None),
    (990009, "Iroda", "iroda_s", MAT, "+998935556677", "Nazarova"),
    (990010, "Jasur", None, FIZ, "+998977654321", "Karimov"),
]

# rol, (view, review, content, sales, grant, export, roles)
HUQUQ = {
    "expert": (1, 1, 0, 0, 0, 1, 0),
    "sales_admin": (0, 0, 0, 1, 1, 1, 0),
    "video_admin": (0, 0, 1, 0, 0, 0, 0),
}
BAYROQ = ("can_view_students", "can_review_tests", "can_manage_content", "can_manage_sales",
          "can_grant_subscription", "can_export", "can_manage_roles")


def sintetik() -> dict[int, int]:
    conn = sqlite3.connect(STAGING)
    idlar: dict[int, int] = {}
    kelajak = hozir_s(datetime.utcnow() + timedelta(days=365))
    for tg, ism, un, fan, tel, fam in OQUVCHILAR:
        uid = qosh(conn, "users", dict(
            tg_user_id=tg, tg_username=un, first_name=ism, phone=None, role="free",
            locale="uz_lat", onboarded=1, fan_tanlandi=1, current_subject_id=fan,
            premium_until=kelajak, created_at=hozir_s(datetime.utcnow() - timedelta(days=20))))
        idlar[tg] = uid
        if tel:
            qosh(conn, "customers", dict(user_id=uid, first_name=ism, last_name=fam, phone=tel))
    qosh(conn, "user_subject_subscriptions", dict(
        user_id=idlar[990009], subject_id=MAT, status="active", source="staging",
        ends_at=hozir_s(datetime.utcnow() + timedelta(days=30))))

    xodimlar = [
        (BOSH_ADMIN, "SuperAdmin", "free", []),
        (EKSPERT, "MatMutaxassis", "mutaxassis", [("expert", MAT)]),
        (SOTUV, "MatSotuv", "admin", [("sales_admin", MAT)]),
        (VIDEO, "FizVideo", "video", [("video_admin", FIZ)]),
        (KOP_ROL, "KopRol", "mutaxassis", [("expert", MAT), ("sales_admin", FIZ)]),
    ]
    for tg, ism, rol, ruxsatlar in xodimlar:
        uid = qosh(conn, "users", dict(
            tg_user_id=tg, tg_username=None, first_name=ism, role=rol, locale="uz_lat",
            onboarded=1, fan_tanlandi=1, current_subject_id=MAT))
        idlar[tg] = uid
        for r, fan in ruxsatlar:
            qosh(conn, "staff_roles", dict(user_id=uid, tg_user_id=tg, role=r, is_active=1))
            qosh(conn, "staff_subject_permissions", dict(
                user_id=uid, tg_user_id=tg, role=r, subject_id=fan, all_subjects=0,
                **dict(zip(BAYROQ, HUQUQ[r]))))

    # G: jurnaldan OLDINGI 12 javob (10 kun oldin) — «— jurnaldan oldin» holati
    testlar = [r[0] for r in conn.execute(
        "select id from tests where topic_id=70 and is_published=1 and answer_kind='mcq' limit 12")]
    t0 = datetime.utcnow() - timedelta(days=10)
    for i, tid in enumerate(testlar):
        togri = conn.execute("select correct_option_id from tests where id=?", (tid,)).fetchone()[0]
        qosh(conn, "test_attempts", dict(
            user_id=idlar[990007], test_id=tid, topic_id=70,
            selected_option_id=togri if i % 3 else "Z", is_correct=1 if i % 3 else 0,
            time_seconds=30 + i * 4, solution_used=0,
            attempted_at=hozir_s(t0 + timedelta(minutes=i))))
    conn.commit()
    conn.close()
    natija["sintetik"] = {"oquvchi": len(OQUVCHILAR), "xodim": len(xodimlar),
                          "G_jurnaldan_oldin_javob": len(testlar)}
    return idlar


# ── 3. harness ────────────────────────────────────────────────────

def _tugma_qatorlari(ekran) -> list[list[str]]:
    from aiogram.types import InlineKeyboardMarkup, ReplyKeyboardMarkup

    for c in reversed(ekran.chaqiruvlar):
        kb = c.klaviatura
        if isinstance(kb, InlineKeyboardMarkup):
            return [[b.text for b in q] for q in kb.inline_keyboard]
        if isinstance(kb, ReplyKeyboardMarkup):
            return [[b.text for b in q] for q in kb.keyboard]
        if isinstance(kb, dict):
            for k in ("inline_keyboard", "keyboard"):
                if k in kb:
                    return [[b.get("text", "") for b in q] for q in kb[k]]
    return []


async def main() -> None:
    manba_oldin = sha(MANBA)
    natija["manba_sha256_oldin"] = manba_oldin
    nusxa_ol()
    c = sqlite3.connect(STAGING)
    nusxa_qator = qatorlar(c)
    c.close()
    natija["nusxa_jami_qator"] = sum(nusxa_qator.values())
    kochirma()
    idlar = sintetik()

    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    from aiogram.fsm.storage.base import StorageKey
    from aiogram.types import CallbackQuery, Chat, InlineKeyboardMarkup, Message, Update
    from aiogram.types import User as TgUser
    from sqlalchemy import select

    from bot.config import settings
    from bot.database import SessionLocal, Test, Topic, engine
    from bot.keyboards import topics_keyboard
    from bot.middlewares import ThrottleMiddleware
    from bot.services.analitika import jurnal as J
    from bot.services.analitika import sorov as S
    from bot.models_analitika import AdminAuditLog, UserEvent
    from tests.e2e.harness import Chaqiruv, Ekran, Oquvchi, UshlovchiSession

    assert "staging" in str(engine.url), engine.url
    ThrottleMiddleware.CHEGARA = 10 ** 6       # sintetik tez bosish; faqat shu jarayonda

    class Staging(Oquvchi):
        """`bos` xabarga ekrandagi klaviaturani biriktiradi — tugma YOZUVI yozilsin."""

        async def bos(self, manzil: str):
            kb = None
            for ch in reversed(self.oxirgi.chaqiruvlar):
                k = ch.klaviatura
                if isinstance(k, dict) and "inline_keyboard" in k:
                    try:
                        k = InlineKeyboardMarkup.model_validate(k)
                    except Exception:
                        k = None
                if isinstance(k, InlineKeyboardMarkup) and any(
                        b.callback_data == manzil for q in k.inline_keyboard for b in q):
                    kb = k
                    break
            self._update_id += 1
            self._xabar_id += 1
            xabar = Message(message_id=self._xabar_id, date=datetime.now(),
                            chat=Chat(id=self.tg_id, type="private"),
                            from_user=TgUser(id=1, is_bot=True, first_name="Bot"),
                            text="—", reply_markup=kb)
            cb = CallbackQuery(id=str(self._update_id), from_user=self._foydalanuvchi(),
                               chat_instance="1", message=xabar, data=manzil)
            e = await self._yubor(Update(update_id=self._update_id, callback_query=cb))
            await J.flush()
            return e

        async def matn(self, matn: str):
            e = await super().matn(matn)
            await J.flush()
            return e

        tugma = matn

        async def start(self, arg: str = ""):
            return await self.matn(f"/start {arg}".strip())

    session = UshlovchiSession()
    bot = Bot(token="1:sinov", session=session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    J.botga_ulash(bot)
    from bot.main import qur_dispatcher

    dp = qur_dispatcher()
    natija["tugma_royxati"] = J.statistika()["tugmalar_royxati"]

    def odam(tg: int, ism: str) -> Staging:
        return Staging(dp, bot, session, tg_id=tg, ism=ism)

    async def togri_javob(tid: int) -> str:
        async with SessionLocal() as s:
            return (await s.get(Test, tid)).correct_option_id

    async def vaqt_qoy(tg: int, soniya: int) -> None:
        key = StorageKey(bot_id=bot.id, chat_id=tg, user_id=tg)
        await dp.storage.update_data(key, {"question_sent_at":
                                           (datetime.utcnow() - timedelta(seconds=soniya)).isoformat()})

    async def mavzular_ekrani(fan: int, bolim: str | None, soni: int) -> Ekran:
        async with SessionLocal() as s:
            so = select(Topic).where(Topic.subject_id == fan, Topic.section_no > 0)
            if bolim:
                so = so.where(Topic.section == bolim)
            mavzular = list((await s.execute(so.order_by(Topic.order, Topic.id).limit(soni))).scalars())
        return Ekran([Chaqiruv("SendMessage", {"text": "📚 Mavzular",
                                               "reply_markup": topics_keyboard(mavzular)})])

    async def javob_ber(o: Staging, togri_bolsin: bool, soniya: int, variant: str | None = None):
        ans = [m for m in o.oxirgi.manzillar if m.startswith("ans:")]
        assert ans, f"savol ekrani yo'q: {o.oxirgi!r}"
        tid = int(ans[0].split(":")[1])
        kalit = await togri_javob(tid)
        if variant:
            tanlov = next((m for m in ans if m.split(":")[2] == variant), ans[0])
        else:
            tanlov = next(m for m in ans if (m.split(":")[2] == kalit) == togri_bolsin)
        await vaqt_qoy(o.tg_id, soniya)
        return await o.bos(tanlov)

    # ── A: Matematika → mavzu → 20 savol → 15 to'g'ri → tugatish ──
    A = odam(990001, "Ali")
    await A.start()
    await A.tugma("🔄 Fan")
    await A.bos(f"setsubj:{MAT}")
    A.oxirgi = await mavzular_ekrani(MAT, None, 40)
    if not A.oxirgi.manzil_bor(f"topic:{MAT_MAVZU}"):
        async with SessionLocal() as s:
            t = await s.get(Topic, MAT_MAVZU)
        A.oxirgi = Ekran([Chaqiruv("SendMessage", {"text": "📚", "reply_markup": topics_keyboard([t])})])
    await A.bos(f"topic:{MAT_MAVZU}")
    vaqtlar = [42, 35, 88, 51, 27, 64, 120, 39, 45, 58, 73, 31, 49, 36, 95, 41, 29, 67, 102, 38]
    javob_ekrani_ok = 0
    for i in range(20):
        ej = await javob_ber(A, i not in A_XATO, vaqtlar[i])
        javob_ekrani_ok += ej.tugma_bor("Keyingi savol") and ej.tugma_bor("Tugatish")
        await A.bos("test:next" if i < 19 else "test:finish")
    natija["JAVOB_EKRANI_KEYINGI_TUGMASI"] = f"{javob_ekrani_ok}/20"

    # ── B: Start → Fanlar → Fizika → Kinematika mavzusi → A → Keyingi ──
    B = odam(990002, "Bekzod")
    await B.start()
    await B.tugma("🔄 Fan")
    await B.bos(f"setsubj:{FIZ}")
    B.oxirgi = await mavzular_ekrani(FIZ, "KINEMATIKA", 12)
    await B.bos(f"topic:{FIZ_MAVZU}")
    await javob_ber(B, True, 30, variant="A")
    await B.bos("test:next")

    # ── C, F: hozir faol (jonli dispatcher), D/E/I: o'tmishga surilgan hodisalar ──
    C = odam(990003, "Charos")
    await C.start()
    C.oxirgi = await mavzular_ekrani(FIZ, "KINEMATIKA", 12)
    await C.bos("topic:685")
    await javob_ber(C, False, 55)            # tashlab chiqadi
    F_ = odam(990006, "Farruh")
    await F_.start()
    F_.oxirgi = await mavzular_ekrani(TARIX, None, 30)
    tarix_mavzu = next(m for m in F_.oxirgi.manzillar if m.startswith("topic:") and m != "topic:0")
    await F_.bos(tarix_mavzu)
    ef = await javob_ber(F_, True, 20)
    natija["F_javob_ekrani_tugmalari"] = ef.tugmalar
    natija["F_javob_ekrani_chaqiruvlar"] = [(c.usul, c.matn[:120], c.parametrlar.get("show_alert"))
                                            for c in ef.chaqiruvlar]
    await F_.bos("test:next")

    hozir = datetime.utcnow()
    for uid, siljish, voqealar in (
        (idlar[990004], timedelta(minutes=40), [(J.BOT_START, dict(screen="Start", button_code="/start")),
                                                (J.SUBJECT_OPEN, dict(screen="Fan", button_text="📜 Tarix",
                                                                     button_code="setsubj:5", subject_id=TARIX))]),
        (idlar[990005], timedelta(days=3), [(J.BOT_START, dict(screen="Start", button_code="/start")),
                                            (J.BUTTON_CLICK, dict(button_text="📈 Rivojim", button_code="text"))]),
        (idlar[990005], timedelta(days=2), [(J.BOT_START, dict(screen="Start", button_code="/start"))]),
        (idlar[990009], timedelta(hours=2), [(J.BOT_START, dict(screen="Start", button_code="/start")),
                                             (J.SUBSCRIPTION_VIEW, dict(screen="Obuna", button_text="💎 Premium",
                                                                        button_code="text"))]),
    ):
        for k, (tur, maydon) in enumerate(voqealar):
            J.yoz(uid, tur, event_time=hozir - siljish + timedelta(seconds=20 * k), source=J.SYNTHETIC,
                  **maydon)
        await J.flush()
    J.keshni_tozala()

    # ── H: journey oqimi (jans:) — QUESTION_VIEW boshqa oqimda ham ──
    H = odam(990008, "Hasan")
    journey_holat = {}
    try:
        await H.start()
        eh = await H.tugma("🚀 O'rganish")
        journey_holat["organish_tugmalari"] = eh.tugmalar[:6]
        for qadam in range(6):
            jans = [m for m in H.oxirgi.manzillar if m.startswith("jans:")]
            if jans:
                journey_holat["savol_chiqdi_qadam"] = qadam
                await H.bos(jans[0])
                break
            keyingi = next((m for m in H.oxirgi.manzillar if m.startswith(("jrn:start:", "jrn:micro:"))), None) \
                or next((m for m in H.oxirgi.manzillar if m.startswith("jrn:topic:")), None)
            if not keyingi:
                break
            await H.bos(keyingi)
    except Exception as xato:
        journey_holat["xato"] = repr(xato)[:200]

    # ── QA: A ──
    async with SessionLocal() as s:
        runlar = await S.runlar_ol(s, idlar[990001], None)
        r = runlar[0]
        a_hod = list((await s.execute(select(UserEvent.event_type).where(
            UserEvent.user_id == idlar[990001]))).scalars())
        b_zanjir = [(e.event_type, e.button_text, e.button_code, e.subject_id, e.topic_id)
                    for e in (await s.execute(select(UserEvent).where(
                        UserEvent.user_id == idlar[990002]).order_by(UserEvent.id))).scalars()]
        b_oldingi = [e.previous_button for e in (await s.execute(select(UserEvent).where(
            UserEvent.user_id == idlar[990002]).order_by(UserEvent.id))).scalars()]
        g_runlar = await S.runlar_ol(s, idlar[990007], None)
        qv = (await s.execute(select(UserEvent.user_id, UserEvent.test_id, UserEvent.screen, UserEvent.subject_id)
                              .where(UserEvent.event_type == J.QUESTION_VIEW))).all()
        from bot.database import TestAttempt
        a_urinish = set((await s.execute(select(TestAttempt.test_id).where(
            TestAttempt.user_id == idlar[990001]))).scalars())
        jurnal_boshi = await S.boshlanish(s)
    a_qv = [x for x in qv if x.user_id == idlar[990001]]
    natija["QUESTION_VIEW"] = {
        "A_soni": len(a_qv), "A_test_idlari_urinishlarga_mos": {x.test_id for x in a_qv} == a_urinish,
        "A_fan": sorted({x.subject_id for x in a_qv}),
        "B_soni": sum(1 for x in qv if x.user_id == idlar[990002]),
        "C_soni": sum(1 for x in qv if x.user_id == idlar[990003]),
        "F_soni": sum(1 for x in qv if x.user_id == idlar[990006]),
        "H_journey_soni": sum(1 for x in qv if x.user_id == idlar[990008]),
        "H_journey_holat": journey_holat,
        "xodimlar_soni": sum(1 for x in qv if x.user_id in {idlar[t] for t in (BOSH_ADMIN, EKSPERT, SOTUV, VIDEO,
                                                                              KOP_ROL)}),
        "PASS": len(a_qv) == 20 and {x.test_id for x in a_qv} == a_urinish}
    natija["JURNAL_BOSHI"] = {"sana": str(jurnal_boshi),
                              "bugun": jurnal_boshi is not None
                              and jurnal_boshi.date() >= (datetime.utcnow() - timedelta(minutes=30)).date()}
    natija["QA_A"] = {
        "javoblar": r.n, "togri": r.togri, "xato": r.xato, "foiz": r.foiz, "holat": r.holat,
        "mavzu": r.mavzu, "fan": r.fan,
        "ANSWER_CORRECT": a_hod.count(J.ANSWER_CORRECT), "ANSWER_WRONG": a_hod.count(J.ANSWER_WRONG),
        "ANSWER_SUBMIT": a_hod.count(J.ANSWER_SUBMIT), "NEXT_QUESTION": a_hod.count(J.NEXT_QUESTION),
        "TEST_FINISH": a_hod.count(J.TEST_FINISH),
        "PASS": (r.n, r.togri, r.xato, r.foiz) == (20, 15, 5, 75) and r.holat.startswith("✅")}
    natija["QA_B_zanjir"] = [{"tur": t, "tugma": bt, "kod": bc, "fan": f, "mavzu": m}
                             for t, bt, bc, f, m in b_zanjir]
    natija["QA_B_previous_button"] = b_oldingi
    natija["QA_G_jurnaldan_oldin"] = [x.holat for x in g_runlar]

    # ── admin ekranlari ──
    settings.USER_EVENTS_ENABLED = False     # xodim bosishlari QA hisobini aralashtirmasin

    async def ol(o: Staging, nom: str, manzil: str | None = None, matn: str | None = None,
                 korinish: bool = False):
        e = await (o.bos(manzil) if manzil else o.tugma(matn))
        barcha_ekranlar.append((nom, e))
        if korinish:
            korinishlar.append((nom, e))
        return e

    SA = odam(BOSH_ADMIN, "SuperAdmin")
    ua, ub = idlar[990001], idlar[990002]
    await ol(SA, "0. Admin reply-menyu (👑 Admin)", matn="👑 Admin", korinish=True)
    await ol(SA, "1. 🧠 UZZEHN ADMIN — bosh sahifa", matn="🧠 UZZEHN ADMIN", korinish=True)
    await ol(SA, "2. 🟢 Hozir online", "an:on:0", korinish=True)
    await ol(SA, "3a. 🔎 Qidiruv — so'rov", "an:s", korinish=True)
    await ol(SA, "3b. 🔎 Qidiruv — «Valiyev» (familiya, customers)", matn="Valiyev", korinish=True)
    await ol(SA, "4. 👤 O'quvchi kartasi (bosh admin)", f"an:u:{ua}", korinish=True)
    await ol(SA, "5. 📌 Umumiy", f"an:u:{ua}:um", korinish=True)
    await ol(SA, "6. 🕒 Faoliyat (bugun)", f"an:u:{ua}:f:b:0", korinish=True)
    await ol(SA, "7. 🧭 User yo'li (oxirgi sessiya)", f"an:u:{ua}:y:0", korinish=True)
    et = await ol(SA, "8. 🧪 Testlar ro'yxati", f"an:u:{ua}:t:0", korinish=True)
    kalit = next(m for m in et.manzillar if m.startswith(f"an:r:{ua}:")).split(":")[3]
    await ol(SA, "9. 🧪 Test detali", f"an:r:{ua}:{kalit}", korinish=True)
    await ol(SA, "10. ❌ Xato savollar", f"an:r:{ua}:{kalit}:x:0", korinish=True)
    eq = await ol(SA, "11. 📊 Savolma-savol", f"an:r:{ua}:{kalit}:q:0", korinish=True)
    await ol(SA, "12. ⏱ Vaqt tahlili", f"an:r:{ua}:{kalit}:v", korinish=True)
    xato_aid = next(m for m, t in zip(eq.manzillar, [x for x in eq.tugmalar if x.startswith("Q")])
                    if "❌" in t and m.startswith("an:a:"))
    await ol(SA, "13. ❓ Xato savol detali", xato_aid, korinish=True)
    await ol(SA, "14. 🧭 User yo'li — B (fizika)", f"an:u:{ub}:y:0", korinish=True)
    await ol(SA, "15. 🕒 Faoliyat — B", f"an:u:{ub}:f:a:0", korinish=True)
    await ol(SA, "16. 🧪 Testlar — G (jurnaldan oldin)", f"an:u:{idlar[990007]}:t:0", korinish=True)
    await ol(SA, "17. 🔎 Qidiruv — telefon qismi «7654»", "an:s")
    await ol(SA, "17. 🔎 Qidiruv — telefon qismi «7654»", matn="7654", korinish=True)

    # ── boshi berk ekran qidiruvi (bosh admin, an:h dan BFS) ──
    SA2 = odam(BOSH_ADMIN, "SuperAdmin")
    await SA2.tugma("🧠 UZZEHN ADMIN")
    navbat, korildi, berk, jami_ekran = ["an:h"], set(), [], 0
    while navbat and jami_ekran < 450:
        m = navbat.pop(0)
        if m in korildi or m == "an:noop":
            continue
        korildi.add(m)
        e = await SA2.bos(m)
        jami_ekran += 1
        if not e.matn.strip():
            berk.append((m, "bo'sh"))
            continue
        if m != "an:h" and not (e.tugma_bor("⬅️ Orqaga") and e.tugma_bor("🏠 Admin bosh sahifa")):
            berk.append((m, "navigatsiya yo'q"))
        for yangi in e.manzillar:
            if yangi.startswith("an:") and yangi not in korildi:
                navbat.append(yangi)
    natija["DEAD_END"] = {"tekshirilgan_ekran": jami_ekran, "boshi_berk": berk,
                          "qolgan_navbat": len(set(navbat) - korildi)}

    # ── huquq sinovlari ──
    async def huquq(tg: int, ism: str, manzil: str) -> tuple[bool, str]:
        o = odam(tg, ism)
        await o.tugma("🧠 UZZEHN ADMIN")
        e = await o.bos(manzil)
        barcha_ekranlar.append((f"huquq {ism} {manzil}", e))
        return ("Ruxsat yo'q" not in e.matn and "yoqilmagan" not in e.matn), e.matn

    ug, uc = idlar[990007], idlar[990003]
    holatlar = [
        ("MATH_EXPERT → fizika o'quvchisi testlari", EKSPERT, f"an:u:{ub}:t:0", False),
        ("MATH_EXPERT → fizika o'quvchisi kartasi", EKSPERT, f"an:u:{ub}", False),
        ("MATH_EXPERT → fizika o'quvchisi yo'li", EKSPERT, f"an:u:{ub}:y:0", False),
        ("MATH_EXPERT → matematika o'quvchisi testlari", EKSPERT, f"an:u:{ua}:t:0", True),
        ("MATH_EXPERT → matematika testi savollari", EKSPERT, f"an:r:{ua}:{kalit}:q:0", True),
        ("SALES_MATH → test javoblari (testlar)", SOTUV, f"an:u:{ua}:t:0", False),
        ("SALES_MATH → test detali", SOTUV, f"an:r:{ua}:{kalit}", False),
        ("SALES_MATH → savolma-savol", SOTUV, f"an:r:{ua}:{kalit}:q:0", False),
        ("SALES_MATH → savol detali", SOTUV, xato_aid, False),
        ("SALES_MATH → faoliyat", SOTUV, f"an:u:{ua}:f:7:0", False),
        ("SALES_MATH → matematika kartasi", SOTUV, f"an:u:{ua}", True),
        ("SALES_MATH → fizika kartasi", SOTUV, f"an:u:{ub}", False),
        ("VIDEO_PHYS → fizika kartasi", VIDEO, f"an:u:{ub}", True),
        ("VIDEO_PHYS → fizika testlari", VIDEO, f"an:u:{ub}:t:0", False),
        ("VIDEO_PHYS → matematika kartasi", VIDEO, f"an:u:{ua}", False),
        ("MULTI (mat ekspert + fiz sotuv) → fizika kartasi", KOP_ROL, f"an:u:{ub}", True),
        ("MULTI → fizika testlari", KOP_ROL, f"an:u:{ub}:t:0", False),
        ("MULTI → matematika testlari", KOP_ROL, f"an:u:{ua}:t:0", True),
        ("SUPERADMIN → fizika testlari", BOSH_ADMIN, f"an:u:{ub}:t:0", True),
        ("SUPERADMIN → matematika savol detali", BOSH_ADMIN, xato_aid, True),
        ("STUDENT (A) → an:h", 990001, "an:h", False),
        ("STUDENT (A) → boshqa o'quvchi kartasi", 990001, f"an:u:{uc}", False),
    ]
    huquq_natija = []
    for nom, tg, manzil, kutilgan in holatlar:
        ok, matn = await huquq(tg, nom.split(" ")[0], manzil)
        huquq_natija.append({"holat": nom, "kutilgan": "ALLOWED" if kutilgan else "DENIED",
                             "amalda": "ALLOWED" if ok else "DENIED", "PASS": ok == kutilgan})

    # maxfiylik: ekspert kartasida telefon maskali, sotuvchida akademik 🔒; ekspert online/qidiruvda fizika yo'q
    ex = odam(EKSPERT, "MatMutaxassis")
    await ex.tugma("🧠 UZZEHN ADMIN")
    karta_ex = await ex.bos(f"an:u:{ua}")
    onl_ex = await ex.bos("an:on:0")
    await ex.bos("an:s")
    qid_ex = await ex.tugma("Bekzod")
    sv = odam(SOTUV, "MatSotuv")
    await sv.tugma("🧠 UZZEHN ADMIN")
    karta_sv = await sv.bos(f"an:u:{ua}")
    korinishlar.append(("18. 👤 Karta — MATH_EXPERT ko'rinishi (telefon maskali)", karta_ex))
    korinishlar.append(("19. 👤 Karta — SALES_MATH ko'rinishi (akademik 🔒)", karta_sv))
    korinishlar.append(("20. 🟢 Online — MATH_EXPERT (faqat matematika)", onl_ex))
    maxfiy = [
        {"holat": "MATH_EXPERT kartada telefon maskali", "PASS": "+998901234567" not in karta_ex.matn
         and "** 67" in karta_ex.matn},
        {"holat": "SALES_MATH kartada telefon to'liq", "PASS": "+998901234567" in karta_sv.matn},
        {"holat": "SALES_MATH kartada progress/daraja 🔒", "PASS": "Umumiy progress: 🔒" in karta_sv.matn},
        {"holat": "MATH_EXPERT online ro'yxatida fizika o'quvchilari yo'q",
         "PASS": "Bekzod" not in onl_ex.matn and "Charos" not in onl_ex.matn and "Ali" in onl_ex.matn},
        {"holat": "MATH_EXPERT qidiruvda fizika o'quvchisi topilmaydi", "PASS": "Bekzod" not in qid_ex.matn
         .replace("«Bekzod»", "")},
        {"holat": "online ro'yxatida telefon yo'q", "PASS": not re.search(r"\+?998\d{6,}", onl_ex.matn)},
    ]
    async with SessionLocal() as s:
        audit = dict((await s.execute(select(AdminAuditLog.action, __import__("sqlalchemy").func.count())
                                      .group_by(AdminAuditLog.action))).all())
        erkin = (await s.execute(select(UserEvent).where(UserEvent.event_type == J.TEXT_INPUT))).scalars().all()
    natija["PERMISSION_TESTS"] = huquq_natija
    naqsh = re.compile(r"(?<![\w/])(?:ans|jans|mans|mock_ans|plans|topic|setsubj|test|jrn|mist|oq|pkg|premium|"
                       r"service|lang|placement|menu|an|as|yuk):[\w:]+")
    sizish = sorted({(nom, m.group(0)) for nom, e in barcha_ekranlar + korinishlar
                     for m in naqsh.finditer(_toza(e.matn))})
    natija["RAW_CODE_LEAK"] = {"tekshirilgan_ekran": len(barcha_ekranlar) + len(korinishlar),
                               "topildi": sizish[:20], "soni": len(sizish)}
    natija["PRIVACY_TESTS"] = maxfiy
    natija["AUDIT_LOG"] = audit
    natija["TEXT_INPUT_metadata"] = [e.metadata_json for e in erkin]

    # ── 100k yuk sinovi ──
    natija["PERFORMANCE"] = await yuk(idlar, J, S, SessionLocal, settings)

    # ── DATA_LOSS ──
    await engine.dispose()
    c = sqlite3.connect(STAGING)
    oxir = qatorlar(c)
    ic = c.execute("pragma integrity_check").fetchone()[0]
    c.close()
    kamaygan = {k: (v, oxir.get(k, 0)) for k, v in nusxa_qator.items() if oxir.get(k, 0) < v}
    natija["DATA_LOSS"] = {
        "manba_sha256_oldin": manba_oldin, "manba_sha256_keyin": sha(MANBA),
        "manba_ozgarmadi": manba_oldin == sha(MANBA),
        "staging_qator_kamaygan_jadvallar": kamaygan, "staging_integrity": ic,
        "oshgan": {k: (nusxa_qator.get(k, 0), v) for k, v in oxir.items() if v != nusxa_qator.get(k, 0)}}

    yoz_chiqish()


async def yuk(idlar, J, S, SessionLocal, settings) -> dict:
    """100k hodisa (bulk) + yozuvchi o'tkazuvchanligi + so'rov vaqtlari + EXPLAIN."""
    rnd = random.Random(14092026)
    oquvchi = [(idlar[tg], fan) for tg, _, _, fan, _, _ in OQUVCHILAR]
    turlar = [J.BUTTON_CLICK] * 5 + [J.ANSWER_SUBMIT, J.ANSWER_CORRECT, J.ANSWER_WRONG, J.TOPIC_OPEN,
                                     J.NEXT_QUESTION, J.TEST_START, J.BOT_START]
    hozir = datetime.utcnow()
    c = sqlite3.connect(STAGING)
    t0 = time.perf_counter()
    qatorlar_ = []
    for uid, fan in oquvchi:
        for kun in range(1, 31):
            for sess in range(3):
                bosh = hozir - timedelta(days=kun, hours=sess * 4)
                c.execute("insert into user_sessions (user_id, started_at, last_activity_at, ended_at, source, "
                          "subject_id) values (?,?,?,?,?,?)",
                          (uid, hozir_s(bosh), hozir_s(bosh + timedelta(minutes=37)),
                           hozir_s(bosh + timedelta(minutes=37)), J.SYNTHETIC, fan))
                sid = c.execute("select last_insert_rowid()").fetchone()[0]
                for k in range(111):
                    tur = rnd.choice(turlar)
                    qatorlar_.append((uid, sid, hozir_s(bosh + timedelta(seconds=20 * k)), J.SYNTHETIC,
                                      fan if tur in J.AKADEMIK else None, tur, "yuk", "yuk:1"))
    qatorlar_ = qatorlar_[:100_000]
    c.executemany("insert into user_events (user_id, session_id, event_time, source, subject_id, event_type, "
                  "button_text, button_code) values (?,?,?,?,?,?,?,?)", qatorlar_)
    c.commit()
    bulk_s = time.perf_counter() - t0
    jami = c.execute("select count(*) from user_events").fetchone()[0]
    c.execute("analyze")
    c.commit()

    rejalar = {}
    for nom, sql, par in (
        ("user_id,event_time", "select * from user_events where user_id=? order by event_time desc limit 10",
         (idlar[990001],)),
        ("event_type,event_time", "select count(*) from user_events where event_type=? and event_time>=?",
         (J.TEST_FINISH, hozir_s(hozir - timedelta(days=7)))),
        ("subject_id,event_time", "select count(*) from user_events where subject_id=? and event_time>=?",
         (1, hozir_s(hozir - timedelta(days=7)))),
        ("online (event_time)", "select user_id, max(id) from user_events where event_time>=? group by user_id",
         (hozir_s(hozir - timedelta(minutes=5)),)),
        ("user_sessions(user_id,last_activity_at)",
         "select * from user_sessions where user_id=? order by last_activity_at desc limit 1",
         (idlar[990001],)),
    ):
        rejalar[nom] = [r[3] for r in c.execute("explain query plan " + sql, par)]
    c.close()

    async def olch(fn, marta=3):
        eng = None
        for _ in range(marta):
            t = time.perf_counter()
            async with SessionLocal() as s:
                await fn(s)
            ms = (time.perf_counter() - t) * 1000
            eng = ms if eng is None else min(eng, ms)
        return round(eng, 1)

    ua = idlar[990001]
    vaqtlar = {
        "online(bosh admin)": await olch(lambda s: S.online(s, None, 0, 8)),
        "online(matematika filtri)": await olch(lambda s: S.online(s, {1}, 0, 8)),
        "qidir('Ali')": await olch(lambda s: S.qidir(s, "Ali", None)),
        "qidir('Ali', matematika)": await olch(lambda s: S.qidir(s, "Ali", {1})),
        "karta(A)": await olch(lambda s: S.karta(s, ua, None)),
        "umumiy(A)": await olch(lambda s: S.umumiy(s, ua, None)),
        "faoliyat(A, hammasi, 1-bet)": await olch(lambda s: S.faoliyat(s, ua, None, "a", 0, 10)),
        "faoliyat(A, hammasi, 900-bet)": await olch(lambda s: S.faoliyat(s, ua, None, "a", 9000, 10)),
        "yol(A)": await olch(lambda s: S.yol(s, ua, None, 0)),
        "runlar_ol(A)": await olch(lambda s: S.runlar_ol(s, ua, None)),
    }

    settings.USER_EVENTS_ENABLED = True
    J.keshni_tozala()
    for i in range(5000):
        uid, fan = oquvchi[i % len(oquvchi)]
        J.yoz(uid, J.BUTTON_CLICK, button_text="yuk-yozuvchi", button_code="yuk:2", source=J.SYNTHETIC)
    t = time.perf_counter()
    yozildi = 0
    while True:
        n = await J.flush()
        if not n:
            break
        yozildi += n
    yozuv_s = time.perf_counter() - t
    settings.USER_EVENTS_ENABLED = False
    return {
        "bulk_qoshildi": len(qatorlar_), "bulk_soniya": round(bulk_s, 2),
        "user_events_jami": jami,
        "yozuvchi_flush": {"hodisa": yozildi, "soniya": round(yozuv_s, 2),
                           "hodisa_sekundiga": round(yozildi / yozuv_s) if yozuv_s else None},
        "sorov_ms_eng_yaxshi_3dan": vaqtlar, "explain": rejalar,
        "indeks_ishlatildi": {k: any("INDEX" in x for x in v) for k, v in rejalar.items()},
    }


def _toza(matn: str) -> str:
    matn = re.sub(r"<[^>]+>", "", matn)
    return html.unescape(matn)


def yoz_chiqish() -> None:
    CHIQISH.mkdir(parents=True, exist_ok=True)
    satr = ["# UZZEHN ADMIN ANALYTICS V2 — Checkpoint 1 ko'rinishlari (STAGING)", "",
            f"Baza: `{STAGING.relative_to(ILDIZ).as_posix()}` (lokal nusxa). Sintetik foydalanuvchilar: "
            "990001–990010. Ekranlar HAQIQIY dispatcher orqali olingan.", ""]
    for nom, e in korinishlar:
        satr += [f"## {nom}", "", "```", _toza(e.matn).strip() or "(matn yo'q)", "```"]
        qatorlar_ = _tugma_qatorlari(e)
        if qatorlar_:
            satr += ["", "Tugmalar:", "```"] + [" | ".join(f"[{t}]" for t in q) for q in qatorlar_] + ["```"]
        satr.append("")
    (CHIQISH / "CP1_KORINISHLAR.md").write_text("\n".join(satr), encoding="utf-8")
    natija["tugadi"] = datetime.now().isoformat(timespec="seconds")
    (CHIQISH / "cp1_natija.json").write_text(json.dumps(natija, ensure_ascii=False, indent=1, default=str),
                                            encoding="utf-8")
    print(json.dumps({k: natija[k] for k in ("QA_A", "DEAD_END", "DATA_LOSS")}, ensure_ascii=False,
                     indent=1, default=str))
    print("huquq PASS:", sum(x["PASS"] for x in natija["PERMISSION_TESTS"]), "/",
          len(natija["PERMISSION_TESTS"]))
    print("maxfiylik PASS:", sum(x["PASS"] for x in natija["PRIVACY_TESTS"]), "/",
          len(natija["PRIVACY_TESTS"]))


if __name__ == "__main__":
    asyncio.run(main())
