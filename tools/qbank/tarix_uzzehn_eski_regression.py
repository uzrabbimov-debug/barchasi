# -*- coding: utf-8 -*-
"""Eski savollar: media migratsiyasidan OLDIN va KEYIN bot / Mini App aynan bir xil chiqadimi.

    python tools/qbank/tarix_uzzehn_eski_regression.py

Production zaxirasidan ikki nusxa: A (o'zgarishsiz) va B (production media migratsiyasi
qo'llangan). Namuna — nashr qilingan, premium bo'lmagan MCQ savollar: `image_path`
(tayyor karta) bor va yo'q, turli fanlardan. Har savol har nusxada:
    * bot `topic:{id}` → `tests.py` (ushlangan chaqiruvlar: usul, rasm sha256, caption, tugmalar)
    * bot `journey._send_question`
    * Mini App `journey_api._savol` + `_korinadigan`
Imzolar teng bo'lsa — regressiya 0. Production faqat o'qiladi.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import random
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
CHIQ = ILDIZ / "data/tarix_uzzehn_batches"


def _namuna(conn) -> list[dict]:
    rng = random.Random("UZZEHN_OLD_REGRESSION_20260914")
    kartali = conn.execute("""select x.id, x.topic_id from tests x where x.is_published=1 and x.is_premium_only=0
                              and x.answer_kind='mcq' and x.image_path is not null order by x.id""").fetchall()
    matnli = conn.execute("""select x.id, x.topic_id, t.subject_id from tests x join topics t on t.id=x.topic_id
                             where x.is_published=1 and x.is_premium_only=0 and x.answer_kind='mcq'
                             and x.image_path is null order by x.id""").fetchall()
    fanlar: dict[int, list] = {}
    for r in matnli:
        fanlar.setdefault(r[2], []).append(r)
    tanlov = [{"test_id": i, "topic_id": t, "kind": "image_path_card"} for i, t in rng.sample(kartali, min(20, len(kartali)))]
    for fan, qatorlar in sorted(fanlar.items()):
        tanlov += [{"test_id": i, "topic_id": t, "kind": f"text_subject_{fan}"} for i, t, _ in rng.sample(qatorlar, min(5, len(qatorlar)))]
    # Bir mavzuda bittadan (faqat shu savol nashr qoldiriladi)
    korilgan, natija = set(), []
    for s in tanlov:
        if s["topic_id"] not in korilgan:
            korilgan.add(s["topic_id"])
            natija.append(s)
    return natija


def worker(db: str, namuna_f: str, out: str) -> None:
    os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{Path(db).as_posix()}"
    os.environ.setdefault("BOT_TOKEN", "1:sinov")
    os.environ["DEV_AUTH_BYPASS"] = "false"
    sys.path.insert(0, str(ILDIZ))
    namuna = json.loads(Path(namuna_f).read_text(encoding="utf-8"))

    async def yur():
        from aiogram import Bot
        from aiogram.client.default import DefaultBotProperties
        from aiogram.enums import ParseMode
        from aiogram.fsm.context import FSMContext
        from aiogram.fsm.storage.base import StorageKey
        from aiogram.types import Chat, Message, User as TgUser
        from sqlalchemy import select

        from bot.database import SessionLocal, Test, get_or_create_user
        from bot.handlers.oquv import journey
        from bot.main import qur_dispatcher
        from tests.e2e.harness import Oquvchi, UshlovchiSession
        from webapp import journey_api
        _savol = journey_api._savol
        _korinadigan = getattr(journey_api, "_korinadigan", None)     # server kodida hali yo'q

        class Ushlovchi(UshlovchiSession):
            def __init__(self):
                super().__init__()
                self.usullar = []

            async def make_request(self, bot, method, timeout=None):
                self.usullar.append(method)
                return await super().make_request(bot, method, timeout)

        def imzo(usullar):
            out = []
            for m in usullar:
                nom = type(m).__name__
                rasm = getattr(m, "photo", None) or getattr(getattr(m, "media", None), "media", None)
                bayt = getattr(rasm, "data", None)
                kb = getattr(m, "reply_markup", None)
                out.append([nom, hashlib.sha256(bayt).hexdigest() if bayt else None,
                            getattr(m, "caption", None), getattr(m, "text", None),
                            [[(b.text, b.callback_data) for b in q] for q in kb.inline_keyboard] if kb else None])
            return out

        session = Ushlovchi()
        bot = Bot(token="1:sinov", session=session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
        dp = qur_dispatcher()
        conn = sqlite3.connect(db)
        natija = {}
        for i, s in enumerate(namuna):
            conn.execute("update tests set is_published=0 where topic_id=? and id!=?", (s["topic_id"], s["test_id"]))
            conn.commit()
            o = Oquvchi(dp, bot, session, tg_id=930000 + i, ism=f"Eski{i}")
            b0 = len(session.usullar)
            await o.bos(f"topic:{s['topic_id']}")
            tests_flow = imzo(session.usullar[b0:])
            tg = 940000 + i
            async with SessionLocal() as db_s:
                user = await get_or_create_user(db_s, tg_user_id=tg, tg_username=f"e{tg}", first_name="Eski")
                state = FSMContext(storage=dp.storage, key=StorageKey(bot_id=bot.id, chat_id=tg, user_id=tg))
                await state.update_data(jrn_test_ids=[s["test_id"]], jrn_index=0, jrn_qism_id=None)
                msg = Message(message_id=1, date=0, chat=Chat(id=tg, type="private"),
                              from_user=TgUser(id=tg, is_bot=False, first_name="Eski"), text="—").as_(bot)
                b0 = len(session.usullar)
                await journey._send_question(msg, state, db_s, user)
                journey_flow = imzo(session.usullar[b0:])
                t = (await db_s.execute(select(Test).where(Test.id == s["test_id"]))).scalar_one()
                korinadi = [x.id for x in await _korinadigan(db_s, [t])] if _korinadigan else None
                mini = _savol(t)
            natija[str(s["test_id"])] = {"kind": s["kind"], "tests_flow": tests_flow, "journey_flow": journey_flow,
                                         "miniapp": mini, "miniapp_visible": korinadi}
        conn.close()
        Path(out).write_text(json.dumps(natija, ensure_ascii=False, default=str), encoding="utf-8")

    asyncio.run(yur())


def main(a_db: str | None = None, b_db: str | None = None, chiq: str | None = None):
    """Standart: pilot zaxirasidan A va B (B ga migratsiya qo'llanadi).
    Server: `--a-db` (migratsiyadan OLDINGI zaxira) va `--b-db` (production migratsiyasidan KEYINGI zaxira) —
    ikkalasi nusxalanadi, B ga hech narsa qo'llanmaydi."""
    sys.path.insert(0, str(ILDIZ))
    from migrations.question_assets_prod_20260914 import _backup, _qollash
    papka = Path(tempfile.mkdtemp(prefix="uzzehn_old_regr_"))
    a, b = papka / "A_oldin.db", papka / "B_migratsiya.db"
    if a_db and b_db:
        _backup(Path(a_db), a)
        _backup(Path(b_db), b)
        bajarildi = "production migratsiyasidan keyingi zaxira (B ga qayta qo'llanmagan)"
    else:
        oldin = json.loads((ILDIZ / "data/tarix_uzzehn_pilot/before.json").read_text(encoding="utf-8"))
        _backup(ILDIZ / oldin["BACKUP"], a)
        _backup(ILDIZ / oldin["BACKUP"], b)
        cb = sqlite3.connect(b, isolation_level=None)
        bajarildi = _qollash(cb)
        cb.close()
    namuna = _namuna(sqlite3.connect(a))
    nf = papka / "namuna.json"
    nf.write_text(json.dumps(namuna), encoding="utf-8")
    for db, out in ((a, papka / "A.json"), (b, papka / "B.json")):
        r = subprocess.run([sys.executable, __file__, "--worker", str(db), str(nf), str(out)], cwd=ILDIZ,
                           capture_output=True, text=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"), timeout=1800)
        if r.returncode:
            raise SystemExit(f"worker xato ({db.name}):\n{r.stderr[-3000:]}")
    A = json.loads((papka / "A.json").read_text(encoding="utf-8"))
    B = json.loads((papka / "B.json").read_text(encoding="utf-8"))
    farq = [k for k in A if A[k] != B.get(k)]
    bosh = [k for k in A if not A[k]["tests_flow"] or not A[k]["journey_flow"]]
    hisobot = {
        "migration_statements_on_B": bajarildi, "sample_size": len(namuna),
        "sample_kinds": {k: sum(1 for s in namuna if s["kind"] == k) for k in sorted({s["kind"] for s in namuna})},
        "identical": len(A) - len(farq), "different": farq, "empty_flows": bosh,
        "image_path_cards_still_card_only": all(
            A[k]["tests_flow"] and sum(1 for c in A[k]["tests_flow"] if c[0] == "SendPhoto") == 1
            for k in A if A[k]["kind"] == "image_path_card"),
        "new_regressions": len(farq), "PASS": not farq and not bosh, "papka": str(papka),
    }
    (CHIQ / "old_questions_regression.json").write_text(json.dumps(hisobot, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(hisobot, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        worker(*sys.argv[2:5])
    else:
        import argparse
        ap = argparse.ArgumentParser()
        ap.add_argument("--a-db")
        ap.add_argument("--b-db")
        ap.add_argument("--out")
        arg = ap.parse_args()
        if arg.out:
            CHIQ = Path(arg.out)
            CHIQ.mkdir(parents=True, exist_ok=True)
        main(arg.a_db, arg.b_db)
