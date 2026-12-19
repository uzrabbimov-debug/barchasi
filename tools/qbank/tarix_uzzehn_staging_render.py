# -*- coding: utf-8 -*-
"""Staging render: batch savollari HAQIQIY bot handleri va HAQIQIY Mini App JS orqali.

PRODUCTION BAZAGA TEGMAYDI. `<batch>/staging.db` vaqtinchalik papkaga `backup()` bilan
nusxalanadi va hamma narsa o'sha NUSXADA bo'ladi: savol faqat nusxada nashr qilinadi
(`is_published=1`), mavzudagi boshqa savollar nusxada yashiriladi — `pick_test`
tasodifiy tanlagani uchun aynan shu savol chiqsin.

    python tools/qbank/tarix_uzzehn_staging_render.py --batch g08_b1

MASHINA QA — staging'dagi HAR savol (namuna emas):
  BOT. `bot.main.qur_dispatcher()` + e2e garnituri: `topic:{id}` → `tests.py`, va
       `journey.py::_send_question`. Illyustratsiya faqat tasdiqlangan assetda, kartadan
       OLDIN, caption'siz; karta + 4 ta javob tugmasi.
  MINI APP. `webapp.server:app` nusxa bazasi bilan uvicorn'da; savol `_savol`
       (haqiqiy serializatsiya) bilan olinadi va `index.html` dagi `jSessiyaBoshla`ga beriladi.
RASM DARVOZASI (teskari sinov). Bitta rasmli savolda nusxada `has_visual=0` qilinadi:
  bot ham, journey ham, Mini App ham uni o'quvchiga chiqarmasligi shart.
SKRINSHOT namunasi: kamida 10 matnli + mavjud rasmlilar (10 tagacha), telefon viewport.
"""
from __future__ import annotations

import asyncio
import base64
import html
import io
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def _batch_arg() -> str:
    for i, a in enumerate(sys.argv):
        if a == "--batch" and i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return "pilot"


from tarix_uzzehn_batch import kontekst  # noqa: E402

K = kontekst(_batch_arg())
CHIQ = K["chiq"]
PREFIX = K["prefix"]
PAPKA = Path(tempfile.mkdtemp(prefix="uzzehn_staging_render_"))
NUSXA = PAPKA / "staging_render.db"

os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{NUSXA.as_posix()}"
os.environ.setdefault("BOT_TOKEN", "1:sinov")
os.environ["DEV_AUTH_BYPASS"] = "false"

PILOT_TEXT = ["H06_T026_Q001", "H06_T026_Q009", "H09_T007_Q008", "H09_T007_Q012", "H11_T002_Q009", "H11_T002_Q013"]
PILOT_RASM = ["H06_T026_Q014", "H06_T026_Q020", "H09_T007_Q007", "H09_T007_Q015", "H11_T002_Q005", "H11_T002_Q010"]


def nusxa_tayyorla() -> list[dict]:
    manba = sqlite3.connect(f"file:{(CHIQ / 'staging.db').as_posix()}?mode=ro", uri=True)
    n = sqlite3.connect(NUSXA)
    manba.backup(n)
    manba.close()
    qatorlar = n.execute("""select s.item_id, s.test_id, t.topic_id, t.has_visual, t.primary_asset_id, t.image_path,
                                   a.asset_path, t.question_text, json_extract(s.payload, '$.visual_class')
                              from history_uzzehn_staging s join tests t on t.id = s.test_id
                              left join question_assets a on a.id = t.primary_asset_id
                             where s.test_id is not null order by s.item_id""").fetchall()
    n.close()
    return [dict(zip(("item_id", "test_id", "topic_id", "has_visual", "asset_id", "image_path", "asset_path",
                      "question_text", "visual_class"), q)) for q in qatorlar]


def namuna(savollar: list[dict]) -> tuple[list[str], list[str]]:
    if K["pilot"]:
        return PILOT_TEXT, PILOT_RASM
    rasmli = [s["item_id"] for s in savollar if s["has_visual"]][:10]
    matnli_mavzu: dict[int, list[str]] = {}
    for s in savollar:
        if not s["has_visual"]:
            matnli_mavzu.setdefault(s["topic_id"], []).append(s["item_id"])
    matnli = []
    while len(matnli) < 10 and any(matnli_mavzu.values()):
        for t in list(matnli_mavzu):
            if matnli_mavzu[t] and len(matnli) < 12:
                royxat = matnli_mavzu[t]
                matnli.append(royxat.pop(len(royxat) // 2))
    return matnli, rasmli


def sql(sorov: str, *p) -> None:
    c = sqlite3.connect(NUSXA)
    c.execute(sorov, p)
    c.commit()
    c.close()


def faqat_shuni_nashr(test_id: int | None, topiclar: set[int], hammasi: bool = False) -> None:
    c = sqlite3.connect(NUSXA)
    joy = ",".join("?" * len(topiclar))
    c.execute(f"update tests set is_published = 0 where topic_id in ({joy})", tuple(topiclar))
    if hammasi:
        c.execute("update tests set is_published = 1 where source like ?", (f"{PREFIX}:%",))
    elif test_id:
        c.execute("update tests set is_published = 1 where id = ?", (test_id,))
    c.commit()
    c.close()


# ============================================================ BOT

async def bot_render(savollar: list[dict]) -> dict:
    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    from aiogram.fsm.context import FSMContext
    from aiogram.fsm.storage.base import StorageKey
    from aiogram.types import Chat, Message, User as TgUser
    from PIL import Image

    from bot.database import SessionLocal
    from bot.handlers.oquv import journey
    from bot.main import qur_dispatcher
    from bot.middlewares import get_or_create_user
    from tests.e2e.harness import Oquvchi, UshlovchiSession

    class Ushlovchi(UshlovchiSession):
        def __init__(self):
            super().__init__()
            self.usullar = []

        async def make_request(self, bot, method, timeout=None):
            self.usullar.append(method)
            return await super().make_request(bot, method, timeout)

    session = Ushlovchi()
    bot = Bot(token="1:sinov", session=session, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = qur_dispatcher()
    topiclar = {s["topic_id"] for s in savollar}

    def xabarlar(boshi: int) -> list[dict]:
        out = []
        for m in session.usullar[boshi:]:
            nom = type(m).__name__
            if nom not in ("SendPhoto", "SendMessage", "EditMessageMedia", "EditMessageText"):
                continue
            rasm = m.media.media if nom == "EditMessageMedia" else getattr(m, "photo", None)
            kb = getattr(m, "reply_markup", None)
            tugmalar = [[(b.text, b.callback_data) for b in q] for q in kb.inline_keyboard] \
                if kb is not None and hasattr(kb, "inline_keyboard") else []
            out.append({"usul": nom, "bayt": getattr(rasm, "data", None),
                        "caption": getattr(m, "caption", None) or getattr(getattr(m, "media", None), "caption", None),
                        "text": getattr(m, "text", None), "tugmalar": tugmalar})
        return out

    async def tests_oqimi(s, tg):
        o = Oquvchi(dp, bot, session, tg_id=tg, ism=f"R{tg}")
        boshi = len(session.usullar)
        await o.bos(f"topic:{s['topic_id']}")
        return xabarlar(boshi)

    async def journey_oqimi(s, tg):
        async with SessionLocal() as db:
            user = await get_or_create_user(db, tg_user_id=tg, tg_username=f"j{tg}", first_name="Jrn")
            state = FSMContext(storage=dp.storage, key=StorageKey(bot_id=bot.id, chat_id=tg, user_id=tg))
            await state.update_data(jrn_test_ids=[s["test_id"]], jrn_index=0, jrn_qism_id=None)
            msg = Message(message_id=1, date=0, chat=Chat(id=tg, type="private"),
                          from_user=TgUser(id=tg, is_bot=False, first_name="Jrn"), text="—").as_(bot)
            boshi = len(session.usullar)
            await journey._send_question(msg, state, db, user)
            return xabarlar(boshi), await state.get_data()

    natija = {}
    for i, s in enumerate(savollar):
        faqat_shuni_nashr(s["test_id"], topiclar)
        kutilgan_rasm = bool(s["has_visual"])
        x = await tests_oqimi(s, 910000 + i)
        rasmlar = [y for y in x if y["usul"] == "SendPhoto"]
        karta = next((y for y in x if y["tugmalar"]), None)
        ill = rasmlar[0] if (len(rasmlar) == 2 and not rasmlar[0]["tugmalar"]) else None
        tugma_data = [d for q in (karta["tugmalar"] if karta else []) for _, d in q]
        tests_ok = bool(karta and karta["bayt"]
                        and [d.rsplit(":", 1)[0] for d in tugma_data] == [f"ans:{s['test_id']}:{h}" for h in "ABCD"]
                        and bool(ill) == kutilgan_rasm and (not ill or (x.index(ill) < x.index(karta) and not ill["caption"])))
        ill_px = None
        if ill:
            ill_px = list(Image.open(io.BytesIO(ill["bayt"])).size)
            tests_ok = tests_ok and ill_px == list(Image.open(ILDIZ / s["asset_path"]).size)
        jx, data = await journey_oqimi(s, 920000 + i)
        j_karta = next((y for y in jx if y["tugmalar"]), None)
        j_ill = jx[0] if (len(jx) == 2 and jx[0]["usul"] == "SendPhoto" and not jx[0]["tugmalar"]) else None
        journey_ok = bool(j_karta and any(d and d.startswith(f"jans:{s['test_id']}:") for q in j_karta["tugmalar"] for _, d in q)
                          and bool(j_ill) == kutilgan_rasm
                          and (not j_ill or len(data.get("jrn_eski_kartalar") or []) == 1))
        natija[s["item_id"]] = {
            "test_id": s["test_id"], "expected_visual": kutilgan_rasm, "image_path": s["image_path"],
            "tests_flow": {"calls": [y["usul"] for y in x], "illustration_sent": bool(ill), "illustration_px": ill_px,
                           "illustration_before_card": bool(ill and karta and x.index(ill) < x.index(karta)),
                           "card_buttons": tugma_data, "ok": tests_ok},
            "journey_flow": {"calls": [y["usul"] for y in jx], "illustration_sent": bool(j_ill),
                             "illustration_tracked_for_cleanup": bool(j_ill) and len(data.get("jrn_eski_kartalar") or []) == 1,
                             "ok": journey_ok},
            "bot_staging_render": tests_ok and journey_ok,
            "_preview": {"ill": ill["bayt"] if ill else None, "karta": karta["bayt"] if karta else None,
                         "caption": karta["caption"] if karta else "", "tugmalar": karta["tugmalar"] if karta else [],
                         "calls_tests": [y["usul"] for y in x], "calls_journey": [y["usul"] for y in jx]},
        }
        print(s["item_id"], "bot", "OK" if tests_ok and journey_ok else "FAIL", [y["usul"] for y in x], [y["usul"] for y in jx])

    # ---- rasm darvozasi, teskari sinov
    darvoza = None
    rasmli = [s for s in savollar if s["has_visual"]]
    if rasmli:
        s = rasmli[0]
        faqat_shuni_nashr(s["test_id"], topiclar)
        sql("update tests set has_visual = 0 where id = ?", s["test_id"])
        from bot.services.kontent import savol_illyustratsiya
        x = await tests_oqimi(s, 990001)
        jx, _ = await journey_oqimi(s, 990002)
        chiqdi_tests = any(d and d.startswith(f"ans:{s['test_id']}:") for y in x for q in y["tugmalar"] for _, d in q)
        chiqdi_journey = any(d and d.startswith(f"jans:{s['test_id']}:") for y in jx for q in y["tugmalar"] for _, d in q)
        sql("update tests set has_visual = 1 where id = ?", s["test_id"])
        darvoza = {"item_id": s["item_id"], "has_visual_forced": 0, "tests_flow_shown": chiqdi_tests,
                   "journey_flow_shown": chiqdi_journey, "tests_calls": [y["usul"] for y in x],
                   "PASS": not chiqdi_tests and not chiqdi_journey}
        print("DARVOZA", darvoza)
    return natija, darvoza


def _b64(b: bytes, tur: str) -> str:
    return f"data:{tur};base64,{base64.b64encode(b).decode()}"


def telegram_html(item_id: str, r: dict) -> str:
    p = r["_preview"]
    ill = f'<div class="bub rasm"><img src="{_b64(p["ill"], "image/jpeg")}"></div>' if p["ill"] else ""
    tugmalar = "".join('<div class="qator">' + "".join(f'<span class="tg">{html.escape(t)}</span>' for t, _ in q)
                       + "</div>" for q in p["tugmalar"])
    return f"""<!doctype html><meta charset="utf-8"><style>
body{{margin:0;background:#8fb3cf;font-family:Segoe UI,Arial,sans-serif;width:390px}}
.top{{background:#517da2;color:#fff;padding:12px 14px;font-weight:600}} .top small{{display:block;font-weight:400;opacity:.8}}
.chat{{padding:10px 8px 14px}} .bub{{background:#fff;border-radius:12px;overflow:hidden;margin:6px 0;max-width:330px}}
.bub img{{display:block;width:100%}} .cap{{padding:8px 10px;font-size:14px;line-height:1.35}}
.qator{{display:flex;gap:4px;margin-top:4px;max-width:330px}} .tg{{flex:1;text-align:center;background:rgba(0,40,70,.35);color:#fff;border-radius:8px;padding:9px 0;font-size:14px}}
.meta{{font:11px monospace;color:#123;padding:4px 10px;background:#dfe9f2}}
</style><div class="top">UZZEHN bot<small>staging render · {item_id}</small></div>
<div class="meta">tests.py: {" → ".join(p["calls_tests"])} · journey: {" → ".join(p["calls_journey"])}</div>
<div class="chat">{ill}<div class="bub"><img src="{_b64(p["karta"], "image/png")}"><div class="cap">{p["caption"]}</div></div>{tugmalar}</div>"""


def telegram_png(natija: dict, matnli: list[str], rasmli: list[str]) -> None:
    from playwright.sync_api import sync_playwright
    papka = CHIQ / "previews_staging"
    papka.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 390, "height": 600}, device_scale_factor=2)
        for guruh, royxat in (("BOT_TEXT", matnli), ("BOT_IMAGE", rasmli)):
            for iid in royxat:
                pg.set_content(telegram_html(iid, natija[iid]))
                pg.wait_for_timeout(150)
                pg.screenshot(path=str(papka / f"{guruh}__{iid}.png"), full_page=True)
        br.close()


# ============================================================ MINI APP

def _bosh_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


async def _serializatsiya(savollar: list[dict]) -> dict:
    from sqlalchemy import select

    from bot.database import SessionLocal, Test, Topic
    from webapp.journey_api import _illyustratsiyalar, _korinadigan, _savol
    out = {}
    async with SessionLocal() as db:
        for s in savollar:
            t = (await db.execute(select(Test).where(Test.id == s["test_id"]))).scalar_one()
            topic = (await db.execute(select(Topic).where(Topic.id == t.topic_id))).scalar_one()
            out[s["item_id"]] = {"savol": _savol(t, await _illyustratsiyalar(db, [t])),
                                 "korinadi": bool(await _korinadigan(db, [t])),
                                 "mavzu": {"nom": topic.name_uz_lat, "belgi": topic.icon or "📜"}}
    return out


async def _darvoza_miniapp(s: dict) -> bool:
    from sqlalchemy import select

    from bot.database import SessionLocal, Test
    from webapp.journey_api import _korinadigan
    async with SessionLocal() as db:
        t = (await db.execute(select(Test).where(Test.id == s["test_id"]))).scalar_one()
        return bool(await _korinadigan(db, [t]))


def miniapp_render(savollar: list[dict], skrin: set[str]) -> tuple[dict, dict | None]:
    from playwright.sync_api import sync_playwright

    topiclar = {s["topic_id"] for s in savollar}
    faqat_shuni_nashr(None, topiclar, hammasi=True)
    seriya = asyncio.run(_serializatsiya(savollar))
    port = _bosh_port()
    log = open(PAPKA / "uvicorn.log", "w", encoding="utf-8")
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "webapp.server:app", "--port", str(port),
                            "--log-level", "warning"], cwd=ILDIZ, env=os.environ.copy(), stdout=log, stderr=log)
    baza = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen(baza + "/", timeout=1)
                break
            except Exception:
                time.sleep(0.5)
        else:
            raise RuntimeError("uvicorn ko'tarilmadi: " + (PAPKA / "uvicorn.log").read_text(encoding="utf-8"))

        def holat(url):
            try:
                with urllib.request.urlopen(baza + url) as r:
                    return r.status, r.headers.get("content-type")
            except urllib.error.HTTPError as e:
                return e.code, None

        def qatorlar(m):
            return [" ".join(q.split()) for q in (m or "").split("\n")]

        natija = {}
        (CHIQ / "previews_staging").mkdir(exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            pg = br.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            pg.goto(baza + "/", wait_until="load")
            pg.wait_for_function("typeof jSessiyaBoshla === 'function'")
            for s in savollar:
                d = seriya[s["item_id"]]
                sv = d["savol"]
                pg.evaluate("""([s, m]) => { navigate('journey', false); J.mavzu = m;
                                jSessiyaBoshla({savollar: [s], bilmadim_bor: false, yechim_bor: false}, 'olchov', null); }""",
                            [sv, d["mavzu"]])
                if sv["illyustratsiya"]:
                    pg.wait_for_function("() => { const i = document.querySelector('.j-illyustratsiya img');"
                                         " return i && i.complete && i.naturalWidth > 0; }", timeout=15000)
                dom = pg.evaluate("""() => { const r = document.getElementById('journey-root');
                    const img = r.querySelector('.j-illyustratsiya img'); const q = r.querySelector('.test-question');
                    return { savol: q ? q.innerText.trim() : null, savol_ichida_img: !!(q && q.querySelector('img')),
                             variantlar: [...r.querySelectorAll('.option-btn .option-text')].map(e => e.innerText.trim()),
                             img: img ? img.naturalWidth : 0,
                             img_ustida: !!(img && q && (img.compareDocumentPosition(q) & Node.DOCUMENT_POSITION_FOLLOWING)) }; }""")
                ill_http = holat(f"/api/savol-illyustratsiya/{s['test_id']}")
                karta_http = holat(f"/api/savol-rasm/{s['test_id']}")
                kutilgan = bool(s["has_visual"])
                ok = (qatorlar(dom["savol"]) == qatorlar(s["question_text"]) and not dom["savol_ichida_img"]
                      and dom["variantlar"] == [o["text"] for o in sv["variantlar"]] and len(dom["variantlar"]) == 4
                      and sv["rasm"] is None and d["korinadi"] and bool(dom["img"]) == kutilgan
                      and (not kutilgan or dom["img_ustida"])
                      and ill_http[0] == (200 if kutilgan else 404) and karta_http[0] == 404
                      and (not kutilgan or ill_http[1] == "image/webp"))
                natija[s["item_id"]] = {"serialized": {k: sv[k] for k in ("rasm", "illyustratsiya")}, "dom": dom,
                                        "illustration_http": ill_http, "card_image_http": karta_http[0],
                                        "miniapp_visible": d["korinadi"], "miniapp_staging_render": ok}
                if s["item_id"] in skrin:
                    pg.add_style_tag(content=".bottom-nav{position:static!important}")
                    pg.evaluate("window.scrollTo(0, 0)")
                    pg.screenshot(path=str(CHIQ / "previews_staging" / f"MINIAPP__{s['item_id']}.png"), full_page=True)
                print(s["item_id"], "miniapp", "OK" if ok else f"FAIL {dom} {ill_http} {karta_http}")
            br.close()
        darvoza = None
        rasmli = [s for s in savollar if s["has_visual"]]
        if rasmli:
            s = rasmli[0]
            sql("update tests set has_visual = 0 where id = ?", s["test_id"])
            korinadi = asyncio.run(_darvoza_miniapp(s))
            ill = holat(f"/api/savol-illyustratsiya/{s['test_id']}")
            sql("update tests set has_visual = 1 where id = ?", s["test_id"])
            darvoza = {"item_id": s["item_id"], "miniapp_visible": korinadi, "illustration_http": ill[0],
                       "PASS": not korinadi and ill[0] == 404}
            print("DARVOZA MINIAPP", darvoza)
        return natija, darvoza
    finally:
        srv.terminate()
        srv.wait(10)
        log.close()


def main():
    shutil.rmtree(CHIQ / "previews_staging", ignore_errors=True)
    savollar = nusxa_tayyorla()
    matnli, rasmli = namuna(savollar)
    bot_n, bot_darvoza = asyncio.run(bot_render(savollar))
    telegram_png(bot_n, matnli, rasmli)
    mini_n, mini_darvoza = miniapp_render(savollar, set(matnli) | set(rasmli))
    hisobot = {}
    for s in savollar:
        b = {k: v for k, v in bot_n[s["item_id"]].items() if k != "_preview"}
        hisobot[s["item_id"]] = {**b, **mini_n[s["item_id"]]}
    jami = {"bot_ok": sum(v["bot_staging_render"] for v in hisobot.values()),
            "miniapp_ok": sum(v["miniapp_staging_render"] for v in hisobot.values()), "savollar": len(hisobot)}
    hisobot["_namuna"] = {"text": matnli, "visual": rasmli, "visual_available": sum(1 for s in savollar if s["has_visual"])}
    hisobot["_darvoza_sinovi"] = {"bot": bot_darvoza, "miniapp": mini_darvoza}
    hisobot["_jami"] = jami
    (CHIQ / "render_qa.json").write_text(json.dumps(hisobot, ensure_ascii=False, indent=1), encoding="utf-8")
    print("BOT OK:", jami["bot_ok"], "/", jami["savollar"], "MINIAPP OK:", jami["miniapp_ok"], "/", jami["savollar"])
    print("DARVOZA:", hisobot["_darvoza_sinovi"])


if __name__ == "__main__":
    main()
