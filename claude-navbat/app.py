# -*- coding: utf-8 -*-
"""Claude navbati — sayt + Telegram bot orqali serverdagi Claude Code'ga vazifa
berish va jarayonni kuzatish (10.11.2026).

Xavfsizlik:
  * Buyruqni faqat bitta egasi beradi: bot birinchi marta bir martalik juft-kod
    bilan bog'lanadi, sayt esa bot yuborgan bir martalik kirish havolasi bilan.
  * Bot tokeni chatda yurmaydi — sozlash sahifasida bir martalik kod bilan kiritiladi.
  * Claude har vazifani o'z papkasida bajaradi; umumiy qoidalar ish/CLAUDE.md da.
"""
import asyncio
import hashlib
import html
import json
import logging
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path

from aiohttp import web

ROOT = Path("/opt/claude-navbat")
ISH, DB, ENV = ROOT / "ish", ROOT / "navbat.db", ROOT / ".env"
CLAUDE = "/root/.local/bin/claude"
BASE = "/navbat"
PUBLIC = "https://uzzehn.5-189-186-153.sslip.io/navbat"
PORT = 8420
MAX_TURNS = "200"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("navbat")

# ─────────────────────────── baza ───────────────────────────

def db():
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with db() as c:
        c.executescript("""
        create table if not exists vazifa(id integer primary key, nom text, matn text,
            holat text default 'kutmoqda', yaratildi real, boshlandi real, tugadi real,
            urinish int default 0, max_urinish int default 60, kutish_gacha real,
            xato text, oxirgi text, foiz int default 0, izoh text, xabar_foiz int default 0);
        create table if not exists sozlama(k text primary key, v text);
        create table if not exists sessiya(t text primary key, tugaydi real);
        """)
        c.execute("update vazifa set holat='kutmoqda' where holat='ishlamoqda'")


def sget(k, d=None):
    with db() as c:
        r = c.execute("select v from sozlama where k=?", (k,)).fetchone()
        return r[0] if r else d


def sset(k, v):
    with db() as c:
        if v is None:
            c.execute("delete from sozlama where k=?", (k,))
        else:
            c.execute("insert into sozlama(k,v) values(?,?) on conflict(k) do update set v=excluded.v", (k, str(v)))


def vupd(i, **kw):
    if not kw:
        return
    with db() as c:
        c.execute("update vazifa set " + ",".join(f"{k}=?" for k in kw) + " where id=?", (*kw.values(), i))


def vget(i):
    with db() as c:
        r = c.execute("select * from vazifa where id=?", (i,)).fetchone()
        return dict(r) if r else None


def vlist(n=50):
    with db() as c:
        return [dict(r) for r in c.execute("select * from vazifa order by id desc limit ?", (n,))]


def vqosh(nom, matn, max_urinish=60):
    with db() as c:
        cur = c.execute("insert into vazifa(nom,matn,yaratildi,max_urinish) values(?,?,?,?)",
                        (nom[:120], matn, time.time(), max_urinish))
        return cur.lastrowid


def env_yukla():
    d = {}
    if ENV.exists():
        for ln in ENV.read_text().splitlines():
            if "=" in ln and not ln.strip().startswith("#"):
                k, v = ln.split("=", 1)
                d[k.strip()] = v.strip()
    return d


# ─────────────────────────── bot ───────────────────────────
BOT = {"bot": None, "task": None}
KUT_MATN: dict[int, str] = {}


def ega():
    v = sget("ega")
    return int(v) if v else None


async def ega_xabar(matn, kb=None):
    b, e = BOT["bot"], ega()
    if b and e:
        try:
            await b.send_message(e, matn[:4000], reply_markup=kb, disable_web_page_preview=True)
        except Exception:
            log.exception("egaga xabar yetmadi")


PRESET = {}


def preset_yukla():
    PRESET.clear()
    p = ROOT / "presetlar.json"
    if p.exists():
        try:
            PRESET.update(json.loads(p.read_text()))
        except Exception:
            log.exception("presetlar.json o'qilmadi")


async def bot_ishga(token):
    from aiogram import Bot, Dispatcher, F, Router
    from aiogram.client.default import DefaultBotProperties
    from aiogram.filters import Command, CommandObject, CommandStart
    from aiogram.types import CallbackQuery
    from aiogram.types import InlineKeyboardButton as KB
    from aiogram.types import InlineKeyboardMarkup, Message

    bot = Bot(token, default=DefaultBotProperties(parse_mode="HTML"))
    r = Router()

    def egami(uid):
        return ega() is not None and uid == ega()

    def menyu():
        rows = [[KB(text=f"🧪 {v['nom']}", callback_data=f"p:{k}")] for k, v in PRESET.items()]
        rows.append([KB(text="📋 Holat", callback_data="h"), KB(text="🌐 Saytga kirish", callback_data="k")])
        return InlineKeyboardMarkup(inline_keyboard=rows)

    @r.message(CommandStart())
    async def start(m: Message, command: CommandObject):
        juft = sget("juft")
        if ega() is None:
            if juft and command.args and secrets.compare_digest(command.args.strip(), juft):
                sset("ega", m.from_user.id)
                sset("juft", None)
                sset("setup", None)
                await m.answer("✅ Bot sizga bog‘landi. Endi vazifani oddiy matn qilib yozing yoki tugmani tanlang.",
                               reply_markup=menyu())
            return
        if not egami(m.from_user.id):
            return
        await m.answer("🤖 <b>Claude navbati</b>\nVazifani matn qilib yozing — tasdiqlasangiz navbatga tushadi.",
                       reply_markup=menyu())

    @r.message(Command("holat"))
    async def holat_cmd(m: Message):
        if egami(m.from_user.id):
            await m.answer(holat_matni())

    @r.callback_query(F.data == "h")
    async def holat_cb(c: CallbackQuery):
        if egami(c.from_user.id):
            await c.message.answer(holat_matni())
        await c.answer()

    @r.message(Command("kirish"))
    async def kirish_cmd(m: Message):
        if egami(m.from_user.id):
            await m.answer(kirish_havola())

    @r.callback_query(F.data == "k")
    async def kirish_cb(c: CallbackQuery):
        if egami(c.from_user.id):
            await c.message.answer(kirish_havola())
        await c.answer()

    @r.message(Command("toxtat", "davom"))
    async def boshqar(m: Message, command: CommandObject):
        if not egami(m.from_user.id):
            return
        try:
            i = int((command.args or "").strip())
        except ValueError:
            await m.answer("Masalan: /toxtat 3 yoki /davom 3")
            return
        await m.answer(toxtat(i) if command.command == "toxtat" else davom(i))

    @r.callback_query(F.data.startswith("p:"))
    async def preset_cb(c: CallbackQuery):
        if not egami(c.from_user.id):
            return await c.answer()
        p = PRESET.get(c.data[2:])
        if p:
            i = vqosh(p["nom"], p["matn"], p.get("max_urinish", 400))
            await c.message.answer(f"✅ Navbatga qo‘shildi: <b>#{i}</b> {html.escape(p['nom'])}")
        await c.answer()

    @r.message(F.text & ~F.text.startswith("/"))
    async def matn(m: Message):
        if not egami(m.from_user.id):
            return
        KUT_MATN[m.message_id] = m.text
        await m.answer("Shu matnni vazifa qilib navbatga qo‘shaymi?",
                       reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                           KB(text="✅ Qo‘shish", callback_data=f"q:{m.message_id}"),
                           KB(text="❌ Yo‘q", callback_data=f"n:{m.message_id}")]]))

    @r.callback_query(F.data.startswith(("q:", "n:")))
    async def qosh_cb(c: CallbackQuery):
        if not egami(c.from_user.id):
            return await c.answer()
        t = KUT_MATN.pop(int(c.data[2:]), None)
        if c.data.startswith("q:") and t:
            i = vqosh(t.split("\n")[0][:80], t)
            await c.message.edit_text(f"✅ Navbatga qo‘shildi: <b>#{i}</b>\nJarayon: {PUBLIC}/v/{i}")
        else:
            await c.message.edit_text("Bekor qilindi.")
        await c.answer()

    dp = Dispatcher()
    dp.include_router(r)
    BOT["bot"] = bot
    me = await bot.get_me()
    sset("bot_nomi", me.username)
    log.info("bot @%s ishga tushdi", me.username)
    await dp.start_polling(bot, handle_signals=False)


def holat_matni():
    q = vlist(10)
    if not q:
        return "Navbat bo‘sh."
    b = {"kutmoqda": "⏳", "ishlamoqda": "⚙️", "kutish": "⏸", "tugadi": "✅", "xato": "❌", "toxtatildi": "⛔"}
    return "\n".join(f"{b.get(v['holat'], '•')} <b>#{v['id']}</b> {html.escape(v['nom'])} — {v['foiz'] or 0}%"
                     for v in q) + f"\n\n🌐 {PUBLIC}/"


def kirish_havola():
    t = secrets.token_urlsafe(24)
    sset("kirish:" + hashlib.sha256(t.encode()).hexdigest(), str(time.time() + 600))
    return f"🔐 Saytga kirish (10 daqiqa, bir marta):\n{PUBLIC}/kirish/{t}"


# ─────────────────────────── ishchi ───────────────────────────
JORIY = {"id": None, "proc": None, "toxtat": False}

BOSH = ("VAZIFA.md faylidagi vazifani bajar. Umumiy qoidalar ../CLAUDE.md da — avval o‘qi. "
        "Ish katta bo‘lsa bo‘laklab bajar: qilinganini HOLAT.md ga yoz, progress.json ni "
        "{\"foiz\": 0-100, \"izoh\": \"qisqa\"} ko‘rinishida yangilab bor. Natija fayllari — natija/ papkasiga. "
        "Hammasi tugagandagina TUGADI fayliga qisqa hisobot yoz.")
DAVOM = ("VAZIFA.md dagi vazifani DAVOM ettir. Avval ../CLAUDE.md, HOLAT.md va progress.json ni o‘qi — "
         "nima qilinganini bil, qolganini bajar. Qilinganini qayta qilma. HOLAT.md va progress.json ni yangilab bor. "
         "Hammasi tugagandagina TUGADI fayliga qisqa hisobot yoz.")


def toxtat(i):
    v = vget(i)
    if not v:
        return "Topilmadi."
    if JORIY["id"] == i and JORIY["proc"]:
        JORIY["toxtat"] = True
        try:
            JORIY["proc"].terminate()
        except Exception:
            pass
    vupd(i, holat="toxtatildi")
    return f"⛔ #{i} to‘xtatildi."


def davom(i):
    v = vget(i)
    if not v:
        return "Topilmadi."
    vupd(i, holat="kutmoqda", kutish_gacha=None, xato=None)
    return f"▶️ #{i} yana navbatda."


LIMIT_RE = re.compile(r"(usage limit|rate.?limit|limit reached|resets? at|overloaded|529|too many requests)", re.I)


async def ishchi():
    while True:
        try:
            with db() as c:
                r = c.execute("select * from vazifa where holat in ('kutmoqda','kutish') and "
                              "(kutish_gacha is null or kutish_gacha < ?) order by id limit 1",
                              (time.time(),)).fetchone()
            if not r:
                await asyncio.sleep(8)
                continue
            await bajar(dict(r))
        except Exception:
            log.exception("ishchi xatosi")
            await asyncio.sleep(30)


async def bajar(v):
    i = v["id"]
    d = ISH / str(i)
    (d / "natija").mkdir(parents=True, exist_ok=True)
    if not (d / "VAZIFA.md").exists():
        (d / "VAZIFA.md").write_text(v["matn"], encoding="utf-8")
    vupd(i, holat="ishlamoqda", boshlandi=v["boshlandi"] or time.time())
    if not v["boshlandi"]:
        await ega_xabar(f"⚙️ <b>#{i}</b> boshlandi: {html.escape(v['nom'])}")
    cmd = [CLAUDE, "-p", BOSH if v["urinish"] == 0 else DAVOM, "--output-format", "stream-json",
           "--verbose", "--max-turns", MAX_TURNS,
           "--allowedTools", "Bash,Read,Write,Edit,MultiEdit,Glob,Grep,TodoWrite"]
    env = dict(os.environ, HOME="/root", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    p = await asyncio.create_subprocess_exec(*cmd, cwd=str(d), stdout=asyncio.subprocess.PIPE,
                                             stderr=asyncio.subprocess.STDOUT, env=env, limit=2 ** 24)
    JORIY.update(id=i, proc=p, toxtat=False)
    natija_matn, limit = "", False
    with open(d / "jurnal.jsonl", "ab") as jf:
        while True:
            line = await p.stdout.readline()
            if not line:
                break
            jf.write(line)
            jf.flush()
            try:
                e = json.loads(line)
            except Exception:
                if LIMIT_RE.search(line.decode("utf-8", "ignore")):
                    limit = True
                continue
            if e.get("type") == "assistant":
                for blk in (e.get("message") or {}).get("content") or []:
                    if blk.get("type") == "text" and blk.get("text", "").strip():
                        vupd(i, oxirgi=blk["text"].strip()[-600:])
            elif e.get("type") == "result":
                natija_matn = str(e.get("result") or "")
                if e.get("is_error") and LIMIT_RE.search(natija_matn + json.dumps(e)[:2000]):
                    limit = True
            _progress(i, d)
    rc = await p.wait()
    JORIY.update(id=None, proc=None)
    v = vget(i)
    _progress(i, d)
    ur = (v["urinish"] or 0) + 1
    if JORIY.get("toxtat") or v["holat"] == "toxtatildi":
        vupd(i, holat="toxtatildi", urinish=ur)
        return
    if (d / "TUGADI").exists():
        hisobot = (d / "TUGADI").read_text(encoding="utf-8", errors="ignore")[:1500]
        vupd(i, holat="tugadi", tugadi=time.time(), urinish=ur, foiz=100)
        fl = [x.name for x in (d / "natija").rglob("*") if x.is_file()]
        await ega_xabar(f"✅ <b>#{i}</b> tugadi: {html.escape(v['nom'])}\n\n{html.escape(hisobot)}\n\n"
                        f"📎 Natija: {len(fl)} ta fayl — {PUBLIC}/v/{i}")
        return
    if limit:
        vupd(i, holat="kutish", kutish_gacha=time.time() + 1800, urinish=ur, xato="Claude limiti — 30 daqiqadan keyin davom etadi")
        return
    if ur >= (v["max_urinish"] or 60):
        vupd(i, holat="xato", urinish=ur, xato=f"{ur} marta ishga tushdi, lekin tugamadi (rc={rc})")
        await ega_xabar(f"❌ <b>#{i}</b> to‘xtadi: urinishlar tugadi. {PUBLIC}/v/{i}")
        return
    vupd(i, holat="kutmoqda", urinish=ur, xato=(f"rc={rc}: {natija_matn[:300]}" if rc else None))
    if rc:
        await asyncio.sleep(60)


def _progress(i, d):
    try:
        pj = json.loads((d / "progress.json").read_text(encoding="utf-8"))
        f = max(0, min(100, int(pj.get("foiz", 0))))
        v = vget(i)
        vupd(i, foiz=f, izoh=str(pj.get("izoh", ""))[:300])
        if f // 10 > (v["xabar_foiz"] or 0) // 10 and f < 100:
            vupd(i, xabar_foiz=f)
            asyncio.get_event_loop().create_task(
                ega_xabar(f"⏳ <b>#{i}</b> — {f}% · {html.escape(str(pj.get('izoh', ''))[:200])}"))
    except Exception:
        pass


# ─────────────────────────── sayt ───────────────────────────
CSS = """
:root{--bg:#0f1220;--card:#171b2e;--ink:#e9ecf6;--mut:#9aa3c0;--acc:#d99b1f;--ok:#3ddc97;--bad:#ff6b6b;--line:#2a3050}
@media (prefers-color-scheme: light){:root{--bg:#f6f5f1;--card:#fff;--ink:#14172a;--mut:#5d6380;--line:#e3e1da}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
.w{max-width:980px;margin:0 auto;padding:20px 16px 60px}h1{font-size:22px;margin:4px 0 18px}h1 b{color:var(--acc)}
.c{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:10px 0}
.r{display:flex;gap:10px;align-items:center;justify-content:space-between;flex-wrap:wrap}
.m{color:var(--mut);font-size:13px}.bar{height:8px;background:var(--line);border-radius:6px;overflow:hidden;margin:8px 0}
.bar i{display:block;height:100%;background:var(--acc)}a{color:var(--acc);text-decoration:none}
textarea,input{width:100%;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:10px;padding:10px;font:inherit}
button{background:var(--acc);color:#1b1300;border:0;border-radius:10px;padding:9px 16px;font-weight:700;cursor:pointer}
button.s{background:transparent;color:var(--ink);border:1px solid var(--line)}
pre{white-space:pre-wrap;word-break:break-word;background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px;font-size:13px;max-height:420px;overflow:auto}
.t{display:inline-block;padding:2px 9px;border-radius:20px;border:1px solid var(--line);font-size:12px}
"""
BELGI = {"kutmoqda": "⏳ navbatda", "ishlamoqda": "⚙️ ishlamoqda", "kutish": "⏸ limit kutilmoqda",
         "tugadi": "✅ tugadi", "xato": "❌ xato", "toxtatildi": "⛔ to‘xtatilgan"}


def sahifa(body, refresh=False):
    r = '<meta http-equiv="refresh" content="15">' if refresh else ""
    return web.Response(text=f"""<!doctype html><html lang="uz"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">{r}
<title>Claude navbati</title><style>{CSS}</style></head><body><div class="w">{body}</div></body></html>""",
                        content_type="text/html", headers={"Cache-Control": "no-store", "X-Robots-Tag": "noindex"})


def kirganmi(req):
    t = req.cookies.get("nv")
    if not t:
        return False
    with db() as c:
        r = c.execute("select tugaydi from sessiya where t=?", (hashlib.sha256(t.encode()).hexdigest(),)).fetchone()
    return bool(r and r[0] > time.time())


def tok(req):
    return req.cookies.get("nv_csrf", "")


async def bosh(req):
    if sget("ega") is None:
        raise web.HTTPFound(BASE + "/setup")
    if not kirganmi(req):
        return sahifa("<h1>Claude <b>navbati</b></h1><div class='c'>Kirish uchun botga <b>/kirish</b> yozing — "
                      "bir martalik havola keladi.</div>")
    q = vlist()
    li = "".join(
        f"<div class='c'><div class='r'><a href='{BASE}/v/{v['id']}'><b>#{v['id']}</b> {html.escape(v['nom'])}</a>"
        f"<span class='t'>{BELGI.get(v['holat'], v['holat'])}</span></div>"
        f"<div class='bar'><i style='width:{v['foiz'] or 0}%'></i></div>"
        f"<div class='m'>{v['foiz'] or 0}% · {html.escape(v['izoh'] or '')}</div></div>" for v in q) or \
        "<div class='c m'>Hozircha vazifa yo‘q.</div>"
    pr = "".join(f"<button class='s' name='preset' value='{k}'>🧪 {html.escape(p['nom'])}</button> "
                 for k, p in PRESET.items())
    return sahifa(f"""<h1>Claude <b>navbati</b></h1>
<form class='c' method='post' action='{BASE}/yangi'><input type='hidden' name='csrf' value='{tok(req)}'>
<div class='m'>Yangi vazifa</div><input name='nom' placeholder='Qisqa nomi' style='margin:6px 0'>
<textarea name='matn' rows='4' placeholder='Vazifani batafsil yozing'></textarea>
<div class='r' style='margin-top:8px'><button>Navbatga qo‘shish</button><span>{pr}</span></div></form>{li}""", True)


async def yangi(req):
    if not kirganmi(req):
        raise web.HTTPForbidden()
    f = await req.post()
    if not secrets.compare_digest(str(f.get("csrf", "")), tok(req) or "x"):
        raise web.HTTPForbidden()
    if f.get("preset") in PRESET:
        p = PRESET[f["preset"]]
        vqosh(p["nom"], p["matn"], p.get("max_urinish", 400))
    elif (f.get("matn") or "").strip():
        vqosh((f.get("nom") or f["matn"].split("\n")[0])[:80], f["matn"])
    raise web.HTTPFound(BASE + "/")


async def vazifa_sahifa(req):
    if not kirganmi(req):
        raise web.HTTPFound(BASE + "/")
    i = int(req.match_info["i"])
    v = vget(i)
    if not v:
        raise web.HTTPNotFound()
    d = ISH / str(i)
    fl = sorted(x for x in (d / "natija").rglob("*") if x.is_file()) if (d / "natija").exists() else []
    fls = "".join(f"<div><a href='{BASE}/f/{i}/{html.escape(str(x.relative_to(d / 'natija')))}'>"
                  f"{html.escape(str(x.relative_to(d / 'natija')))}</a> <span class='m'>{x.stat().st_size // 1024} KB</span></div>"
                  for x in fl[:300]) or "<div class='m'>Hali fayl yo‘q</div>"
    holat_md = (d / "HOLAT.md").read_text(encoding="utf-8", errors="ignore")[-3000:] if (d / "HOLAT.md").exists() else ""
    btn = (f"<button name='a' value='toxtat' class='s'>⛔ To‘xtatish</button>" if v["holat"] in ("kutmoqda", "ishlamoqda", "kutish")
           else f"<button name='a' value='davom'>▶️ Davom ettirish</button>")
    return sahifa(f"""<h1><a href='{BASE}/'>←</a> #{i} <b>{html.escape(v['nom'])}</b></h1>
<div class='c'><div class='r'><span class='t'>{BELGI.get(v['holat'], v['holat'])}</span>
<span class='m'>urinish: {v['urinish']} / {v['max_urinish']}</span></div>
<div class='bar'><i style='width:{v['foiz'] or 0}%'></i></div><div class='m'>{v['foiz'] or 0}% · {html.escape(v['izoh'] or '')}</div>
{('<div class=m style=color:var(--bad)>' + html.escape(v['xato']) + '</div>') if v['xato'] else ''}
<form method='post' action='{BASE}/v/{i}/b' style='margin-top:8px'><input type='hidden' name='csrf' value='{tok(req)}'>{btn}</form></div>
<div class='c'><div class='m'>Claude oxirgi yozgani</div><pre>{html.escape(v['oxirgi'] or '—')}</pre></div>
<div class='c'><div class='m'>HOLAT.md</div><pre>{html.escape(holat_md or '—')}</pre></div>
<div class='c'><div class='m'>Natija fayllari</div>{fls}</div>
<div class='c'><div class='m'>Vazifa matni</div><pre>{html.escape(v['matn'])}</pre></div>""", v["holat"] in ("ishlamoqda", "kutmoqda"))


async def vazifa_boshqar(req):
    if not kirganmi(req):
        raise web.HTTPForbidden()
    f = await req.post()
    if not secrets.compare_digest(str(f.get("csrf", "")), tok(req) or "x"):
        raise web.HTTPForbidden()
    i = int(req.match_info["i"])
    toxtat(i) if f.get("a") == "toxtat" else davom(i)
    raise web.HTTPFound(f"{BASE}/v/{i}")


async def fayl(req):
    if not kirganmi(req):
        raise web.HTTPForbidden()
    i = int(req.match_info["i"])
    asos = (ISH / str(i) / "natija").resolve()
    p = (asos / req.match_info["p"]).resolve()
    if not str(p).startswith(str(asos) + os.sep) or not p.is_file():
        raise web.HTTPNotFound()
    return web.FileResponse(p, headers={"Content-Disposition": f'attachment; filename="{p.name}"'})


async def kirish(req):
    t = req.match_info["t"]
    k = "kirish:" + hashlib.sha256(t.encode()).hexdigest()
    v = sget(k)
    sset(k, None)
    if not v or float(v) < time.time():
        return sahifa("<div class='c'>Havola eskirgan. Botga yana <b>/kirish</b> yozing.</div>")
    s = secrets.token_urlsafe(32)
    with db() as c:
        c.execute("insert into sessiya(t,tugaydi) values(?,?)", (hashlib.sha256(s.encode()).hexdigest(), time.time() + 30 * 86400))
    r = web.Response(status=302, headers={"Location": BASE + "/", "Cache-Control": "no-store"})
    r.set_cookie("nv", s, max_age=30 * 86400, path=BASE, secure=True, httponly=True, samesite="Lax")
    r.set_cookie("nv_csrf", secrets.token_urlsafe(16), max_age=30 * 86400, path=BASE, secure=True, samesite="Strict")
    return r


URINISH = {"n": 0, "gacha": 0.0}


async def setup(req):
    if sget("ega") is not None:
        raise web.HTTPFound(BASE + "/")
    xabar = ""
    if req.method == "POST":
        if URINISH["gacha"] > time.time():
            return sahifa("<div class='c'>Ko‘p xato urinish. 1 soatdan keyin.</div>")
        f = await req.post()
        kod, token = str(f.get("kod", "")).strip(), str(f.get("token", "")).strip()
        s = sget("setup")
        if not s or not secrets.compare_digest(hashlib.sha256(kod.encode()).hexdigest(), s):
            URINISH["n"] += 1
            if URINISH["n"] >= 5:
                URINISH.update(n=0, gacha=time.time() + 3600)
            xabar = "<div class='m' style='color:var(--bad)'>Kod noto‘g‘ri.</div>"
        elif not re.fullmatch(r"\d{6,12}:[A-Za-z0-9_-]{30,60}", token):
            xabar = "<div class='m' style='color:var(--bad)'>Token ko‘rinishi noto‘g‘ri.</div>"
        else:
            e = env_yukla()
            e["BOT_TOKEN"] = token
            ENV.write_text("".join(f"{k}={v}\n" for k, v in e.items()))
            os.chmod(ENV, 0o600)
            juft = secrets.token_urlsafe(12)
            sset("juft", juft)
            await bot_qayta(token)
            for _ in range(20):
                if sget("bot_nomi"):
                    break
                await asyncio.sleep(0.5)
            nomi = sget("bot_nomi") or "botingiz"
            return sahifa(f"<h1>✅ Bot ulandi</h1><div class='c'>Endi shu tugmani bosing — bot sizga bog‘lanadi:<br><br>"
                          f"<a href='https://t.me/{nomi}?start={juft}'><button>Telegramda ochish</button></a></div>")
    return sahifa(f"""<h1>Claude <b>navbati</b> — sozlash</h1><form class='c' method='post'>
<div class='m'>Bir martalik kod (chatda berilgan)</div><input name='kod' autocomplete='off' style='margin:6px 0 12px'>
<div class='m'>@BotFather bergan bot tokeni</div><input name='token' autocomplete='off' style='margin:6px 0 12px'>
{xabar}<button>Ulash</button></form>""")


async def bot_qayta(token):
    if BOT["task"]:
        BOT["task"].cancel()
    BOT["task"] = asyncio.get_event_loop().create_task(bot_ishga(token))


async def main():
    ISH.mkdir(parents=True, exist_ok=True)
    init_db()
    preset_yukla()
    app = web.Application(client_max_size=2 * 1024 * 1024)
    app.add_routes([web.get(BASE + "/", bosh), web.post(BASE + "/yangi", yangi),
                    web.get(BASE + "/v/{i:\\d+}", vazifa_sahifa), web.post(BASE + "/v/{i:\\d+}/b", vazifa_boshqar),
                    web.get(BASE + "/f/{i:\\d+}/{p:.+}", fayl), web.get(BASE + "/kirish/{t}", kirish),
                    web.get(BASE + "/setup", setup), web.post(BASE + "/setup", setup)])
    run = web.AppRunner(app)
    await run.setup()
    await web.TCPSite(run, "127.0.0.1", PORT).start()
    tkn = env_yukla().get("BOT_TOKEN")
    if tkn:
        await bot_qayta(tkn)
    log.info("navbat ishga tushdi :%s", PORT)
    await ishchi()


if __name__ == "__main__":
    asyncio.run(main())
