"""UZZEHN Archa — Yangi yil bilim o'yini (Milliy sertifikat).
Bot bilan bog'liq emas: alohida servis, alohida baza. 127.0.0.1:8740"""
import json, os, random, re, secrets, sqlite3, threading, time, io, html
from collections import defaultdict, deque
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

D = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(D, "data")
BASE_URL = os.environ.get("BASE_URL", "https://archa.5-189-186-153.sslip.io").rstrip("/")
ENV = {}
if os.path.exists(os.path.join(DATA, ".env")):
    for l in open(os.path.join(DATA, ".env")):
        if "=" in l: k, v = l.strip().split("=", 1); ENV[k] = v
ADMIN_KEY = os.environ.get("ARCHA_ADMIN_KEY") or ENV.get("ARCHA_ADMIN_KEY", "")

FANLAR = {
    "history": ("Tarix", "#D9962E"), "math": ("Matematika", "#A78BFA"), "physics": ("Fizika", "#38BDF8"),
    "geography": ("Geografiya", "#2DD4BF"), "biology": ("Biologiya", "#84CC16"),
}
NAMUNA = {"history": "https://t.me/karimovtarixchi/1982", "physics": "https://t.me/ruziyevakramfizika1/1786",
          "geography": "https://t.me/geograffurqat/884"}
BOT = "https://t.me/uzzehn_bot?start=archa_{code}"
BOTAPP = "https://t.me/uzzehn_bot?start=archa_{code}"
KANAL = {"history": "https://t.me/karimovtarixchi", "physics": "https://t.me/ruziyevakramfizika1",
         "geography": "https://t.me/geograffurqat", "math": "https://t.me/nurullayevms", "biology": "https://t.me/biologiyauzzehn"}

# ---------- savollar ----------
def _yaxshi(x):
    q = x["q"]
    if q.lower().startswith(("quyidagi tavsifga mos", "mavzu doirasida")): return False
    if len(q) > 220: return False
    if any(len(o["text"]) > 90 for o in x["o"]): return False
    if len(x["o"]) not in (4, 5): return False
    if x["ta"] < 5 or not (0.25 <= x["ca"] / x["ta"] <= 0.92): return False  # faqat botda sinalgan savollar
    return True

def tipo(t):
    """o' g' → o‘ g‘, boshqa apostrof → ’ ($..$ formulalar ichiga tegmaydi)"""
    if not t: return t
    qism = re.split(r"(\$[^$]*\$)", t)
    for i in range(0, len(qism), 2):
        p = re.sub(r"([OoGg])['`ʻʼ’]", lambda m: m.group(1) + "‘", qism[i])
        qism[i] = re.sub(r"(?<=\w)['`ʼ](?=\w)", "’", p)
    return "".join(qism)

POOL = defaultdict(list); QBYID = {}
_src = os.path.join(DATA, "savollar.json")
if os.path.exists(_src):
    for x in json.load(open(_src)):
        if x["fan"] in FANLAR and _yaxshi(x):
            x["q"] = tipo(x["q"]); x["q"] = x["q"][:1].upper() + x["q"][1:]; x["e"] = tipo(x.get("e") or ""); x["mavzu"] = re.sub(r"\.\s*Only .*$", "", tipo(x["mavzu"])).strip()
            for o in x["o"]: o["text"] = tipo(o["text"])
            x["id"] = str(x["id"]); POOL[x["fan"]].append(x); QBYID[x["id"]] = x

DAR = {"oson": "Oson", "orta": "O‘rta", "qiyin": "Qiyin"}
def daraja(x):
    r = x["ca"] / x["ta"] if x.get("ta") else 0.6
    return "oson" if r >= 0.7 else "orta" if r >= 0.45 else "qiyin"
for x in list(QBYID.values()):
    x["dar"] = daraja(x)
_rs = os.path.join(DATA, "rasmiy_savollar.json")
if os.path.exists(_rs):
    for fan, L in json.load(open(_rs)).items():
        for i, y in enumerate(L):
            qid = f"m_{fan}_{i}"
            QBYID[qid] = {"id": qid, "fan": fan, "topic": qid, "q": y["q"], "a": y["a"], "e": y.get("e", ""),
                          "o": [{"id": "ABCDE"[j], "text": t} for j, t in enumerate(y["o"])],
                          "mavzu": "Milliy sertifikat mock", "dar": y["t"], "ta": 0, "ca": 0}

def tanla(fan, n):
    pool = POOL.get(fan) or []
    if len(pool) < n: raise HTTPException(400, "Bu fanda savollar yetarli emas")
    kv = {"oson": round(n * .4), "orta": round(n * .3)}; kv["qiyin"] = n - kv["oson"] - kv["orta"]
    tur = {k: [x for x in pool if x["dar"] == k] for k in kv}
    for v in tur.values(): random.shuffle(v)
    tanlov, mavzular = {k: [] for k in kv}, set()
    for k, v in tur.items():
        for x in v:
            if len(tanlov[k]) >= kv[k]: break
            if x["topic"] in mavzular: continue
            tanlov[k].append(x["id"]); mavzular.add(x["topic"])
    bor = set(sum(tanlov.values(), []))
    qolgan = [x["id"] for x in pool if x["id"] not in bor]; random.shuffle(qolgan)
    for k in kv:
        while len(tanlov[k]) < kv[k] and qolgan: tanlov[k].append(qolgan.pop())
    tart = ["oson", "oson", "orta", "qiyin", "oson", "orta", "qiyin", "oson", "orta", "qiyin"]
    out = []
    for t in tart * 3:
        if len(out) == n: break
        for k in [t, "oson", "orta", "qiyin"]:
            if tanlov.get(k): out.append(tanlov[k].pop(0)); break
    return out

SHAXSIY = [  # (o'ziga savol, do'stlariga savol, variantlar)
    ("Sevimli faning qaysi?", "Uning sevimli fani qaysi?", ["Tarix", "Matematika", "Fizika", "Biologiya"]),
    ("Kelajakda qaysi sohani tanlamoqchisan?", "U kelajakda qaysi sohani tanlamoqchi?", ["Tibbiyot", "IT", "Pedagogika", "Iqtisod"]),
    ("Imtihonda senga eng qiyin fan qaysi?", "Imtihonda unga eng qiyin fan qaysi?", ["Matematika", "Fizika", "Tarix", "Ona tili"]),
    ("Sevimli fasling?", "Uning sevimli fasli?", ["Qish", "Bahor", "Yoz", "Kuz"]),
    ("Qaysi vaqtda dars qilishni yoqtirasan?", "U qaysi vaqtda dars qilishni yoqtiradi?", ["Erta tongda", "Kunduzi", "Kechqurun", "Yarim tunda"]),
    ("Choymi yoki kofe?", "U nimani ko‘proq ichadi?", ["Ko‘k choy", "Qora choy", "Kofe", "Ikkalasi ham emas"]),
    ("Bo‘sh vaqtingda nima qilasan?", "U bo‘sh vaqtida nima qiladi?", ["Kitob o‘qish", "Sport", "Kino ko‘rish", "O‘yin o‘ynash"]),
    ("Qaysi janrdagi kinoni yoqtirasan?", "U qaysi janrdagi kinoni yoqtiradi?", ["Komediya", "Drama", "Fantastika", "Detektiv"]),
    ("Yangi yilda eng ko‘p nimani kutasan?", "U Yangi yilda eng ko‘p nimani kutadi?", ["Sovg‘alarni", "Dam olishni", "Oilaviy dasturxonni", "Qorni"]),
    ("Imtihondan oldingi kechada nima qilasan?", "U imtihondan oldingi kechada nima qiladi?", ["Tun bo‘yi takrorlash", "Yaxshilab uxlash", "Test ishlash", "Hayajonlanib yurish"]),
    ("Qaysi taomni yaxshi ko‘rasan?", "U qaysi taomni yaxshi ko‘radi?", ["Osh", "Manti", "Somsa", "Lag‘mon"]),
    ("Orzuingdagi sayohat qayerga?", "Uning orzusidagi sayohat qayerga?", ["Samarqand", "Istanbul", "Dubay", "Yevropa"]),
    ("Qanday o‘qishni yoqtirasan?", "U qanday o‘qishni yoqtiradi?", ["Yolg‘iz", "Do‘stlar bilan", "Ustoz bilan", "Video darslardan"]),
    ("Telefoningda eng ko‘p qaysi ilova ochiq turadi?", "Uning telefonida eng ko‘p qaysi ilova ochiq turadi?", ["Telegram", "Instagram", "YouTube", "O‘yinlar"]),
]

# ---------- baza ----------
DB = os.path.join(DATA, "archa.db"); _lock = threading.Lock()
def db():
    c = sqlite3.connect(DB, timeout=10, check_same_thread=False); c.row_factory = sqlite3.Row; return c
with db() as c:
    c.execute("pragma journal_mode=wal")
    c.executescript("""
    create table if not exists archa(code text primary key, mode text, fan text, title text, creator text,
      qids text, shaxsiy text, tkey text, ckey text, created real, ip text);
    create table if not exists play(id integer primary key, code text, name text, pid text, score int, total int,
      answers text, creator int default 0, created real);
    create index if not exists i_play on play(code);
    create unique index if not exists u_play on play(code,pid);
    create table if not exists click(code text, kind text, ts real);
    create table if not exists shaxsiy_javob(code text primary key, javob text);
    """)
CON = db()

# ---------- himoya ----------
RL = defaultdict(deque)
def limit(req, tur, n, sek=3600):
    ip = req.headers.get("x-real-ip") or (req.client.host if req.client else "?")
    k = (ip, tur); q = RL[k]; now = time.time()
    while q and q[0] < now - sek: q.popleft()
    if len(q) >= n: raise HTTPException(429, "Biroz kuting — juda ko‘p so‘rov yuborildi")
    q.append(now); return ip

YOMON = re.compile(r"(https?|www\.|\.com|\.uz|t\.me|@|<|>|\d{5,})", re.I)
def ism_ok(s, mx=20):
    s = re.sub(r"\s+", " ", (s or "").strip())
    if not (2 <= len(s) <= mx) or YOMON.search(s): raise HTTPException(400, "Ismni to‘g‘ri yozing (2–%d harf)" % mx)
    return s

ALF = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
def yangi_kod():
    while True:
        k = "".join(random.choice(ALF) for _ in range(6))
        if not CON.execute("select 1 from archa where code=?", (k,)).fetchone(): return k

def savol_pub(x):
    return {"id": x["id"], "q": x["q"], "o": [{"id": o["id"], "text": o["text"]} for o in x["o"]], "mavzu": x["mavzu"], "dar": DAR.get(x.get("dar"), "")}

def get_archa(code):
    r = CON.execute("select * from archa where code=?", (code.upper(),)).fetchone()
    if not r: raise HTTPException(404, "Archa topilmadi")
    return r

def savollar(a):
    out = []
    if a["mode"] == "shaxsiy":
        for i, (q, opts) in enumerate(json.loads(a["shaxsiy"])):
            out.append({"id": "s%d" % i, "q": q, "o": [{"id": "ABCD"[j], "text": t} for j, t in enumerate(opts)],
                        "mavzu": "Shaxsiy savol", "shaxsiy": True})
    for qid in json.loads(a["qids"]):
        if qid in QBYID: out.append(savol_pub(QBYID[qid]))
    return out

def reyting(code, n=50):
    rs = CON.execute("select name,score,total,creator from play where code=? order by score desc, created asc limit ?", (code, n)).fetchall()
    return [dict(r) for r in rs]

# ---------- ilova ----------
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=[])
app.mount("/static", StaticFiles(directory=os.path.join(D, "static")), name="static")
INDEX = open(os.path.join(D, "static", "index.html"), encoding="utf-8").read()

def sahifa(title, desc, img, url):
    m = (f'<meta property="og:title" content="{html.escape(title)}">'
         f'<meta property="og:description" content="{html.escape(desc)}">'
         f'<meta property="og:image" content="{img}"><meta property="og:url" content="{url}">'
         f'<meta name="twitter:card" content="summary_large_image">')
    return HTMLResponse(INDEX.replace("<!--OG-->", m).replace("<title>Yangi yil archasi</title>", f"<title>{html.escape(title)}</title>"),
                        headers={"Cache-Control": "no-cache"})

@app.get("/")
def home():
    return sahifa("Yangi yil archasi · Milliy sertifikat", "Do‘stlaring seni qanchalik yaxshi biladi — fanni-chi? Archa yarat va do‘stlaringni chaqir.",
                  BASE_URL + "/static/og.png", BASE_URL + "/")

@app.get("/a/{code}")
def archa_page(code: str):
    a = get_archa(code)
    return sahifa(a["title"], "Meni yengib ko‘r! 10 ta savolga javob ber va archa tepasiga chiq.",
                  f"{BASE_URL}/og/{a['code']}.png?v={CON.execute('select count(*) from play where code=?', (a['code'],)).fetchone()[0]}",
                  f"{BASE_URL}/a/{a['code']}")

@app.get("/api/meta")
def meta():
    n = CON.execute("select count(*) from play").fetchone()[0]
    return {"fanlar": {k: {"nom": v[0], "rang": v[1], "bor": len(POOL.get(k, [])) >= 10} for k, v in FANLAR.items()},
            "shaxsiy": [{"q": q, "o": o} for q, _, o in SHAXSIY], "oynadi": n if n >= 100 else None}

@app.post("/api/create")
async def create(req: Request):
    ip = limit(req, "create", 10)
    b = await req.json(); mode = b.get("mode"); fan = b.get("fan")
    if mode not in ("bilim", "shaxsiy", "sinf"): raise HTTPException(400, "Rejim noto‘g‘ri")
    if fan not in FANLAR: raise HTTPException(400, "Fanni tanlang")
    name = ism_ok(b.get("name"))
    shaxsiy = []
    if mode == "shaxsiy":
        tan = b.get("shaxsiy") or []
        if len(tan) != 7: raise HTTPException(400, "7 ta shaxsiy savolga javob bering")
        for t in tan:
            i, a = int(t.get("i", -1)), t.get("a")
            if not (0 <= i < len(SHAXSIY)) or not a or a not in "ABCD": raise HTTPException(400, "Javoblar to‘liq emas")
            shaxsiy.append([SHAXSIY[i][1], SHAXSIY[i][2], a])
        qids = tanla(fan, 3)
        title = f"{name}ning archasi"
    elif mode == "sinf":
        sinf = ism_ok(b.get("sinf"), 24); qids = tanla(fan, 10); title = f"{sinf} archasi"
    else:
        qids = tanla(fan, 10); title = f"{name}ning archasi"
    code = yangi_kod(); tkey = secrets.token_urlsafe(9); ckey = secrets.token_urlsafe(9)
    with _lock, CON:
        CON.execute("insert into archa values(?,?,?,?,?,?,?,?,?,?,?)",
                    (code, mode, fan, title, name, json.dumps(qids), json.dumps([[q, o] for q, o, _ in shaxsiy] if shaxsiy else []),
                     tkey, ckey, time.time(), ip))
        if shaxsiy:
            CON.execute("insert into shaxsiy_javob values(?,?)", (code, json.dumps([a for _, _, a in shaxsiy])))
    r = {"code": code, "url": f"{BASE_URL}/a/{code}", "ckey": ckey}
    if mode == "sinf": r["teacher"] = f"{BASE_URL}/a/{code}?k={tkey}"
    return r

@app.get("/api/archa/{code}")
def archa_info(code: str, pid: str = "", k: str = ""):
    a = get_archa(code)
    me = CON.execute("select name,score,total from play where code=? and pid=?", (a["code"], pid)).fetchone() if pid else None
    fan = FANLAR[a["fan"]]
    r = {"code": a["code"], "mode": a["mode"], "fan": a["fan"], "fan_nom": fan[0], "rang": fan[1], "title": a["title"],
         "creator": a["creator"], "reyting": reyting(a["code"]),
         "count": CON.execute("select count(*) from play where code=?", (a["code"],)).fetchone()[0],
         "url": f"{BASE_URL}/a/{a['code']}", "share": BOTAPP.format(code=a["code"]), "me": dict(me) if me else None,
         "namuna": bool(NAMUNA.get(a["fan"]))}
    if not me: r["savollar"] = savollar(a)
    if k and secrets.compare_digest(k, a["tkey"]): r["teacher"] = teacher(a)
    return r

def teacher(a):
    rows = CON.execute("select answers from play where code=?", (a["code"],)).fetchall()
    st = defaultdict(lambda: [0, 0])
    for r in rows:
        for qid, ok in json.loads(r["answers"]).items(): st[qid][0] += 1; st[qid][1] += ok
    out = []
    for s in savollar(a):
        t, ok = st.get(str(s["id"]), [0, 0])
        out.append({"q": s["q"], "mavzu": s["mavzu"], "foiz": round(ok * 100 / t) if t else None, "n": t})
    out.sort(key=lambda x: (x["foiz"] is None, x["foiz"] if x["foiz"] is not None else 0))
    return {"oquvchilar": len(rows), "savollar": out}

@app.post("/api/archa/{code}/answer")
async def answer(code: str, req: Request):
    limit(req, "answer", 60)
    a = get_archa(code); b = await req.json()
    pid = str(b.get("pid") or "")[:40]
    if len(pid) < 8: raise HTTPException(400, "Qayta urinib ko‘ring")
    if CON.execute("select 1 from play where code=? and pid=?", (a["code"], pid)).fetchone():
        raise HTTPException(409, "Siz bu archada allaqachon o‘ynagansiz")
    is_creator = bool(b.get("ckey")) and secrets.compare_digest(str(b.get("ckey")), a["ckey"])
    if a["mode"] == "shaxsiy" and is_creator: raise HTTPException(400, "O‘z archangizga javob bera olmaysiz")
    name = a["creator"] if is_creator else ism_ok(b.get("name"))
    jav = b.get("javoblar") or {}
    ss = savollar(a); natija = []; ok_map = {}; score = 0; xato_mavzu = []
    sj = []
    if a["mode"] == "shaxsiy":
        r = CON.execute("select javob from shaxsiy_javob where code=?", (a["code"],)).fetchone(); sj = json.loads(r[0]) if r else []
    for s in ss:
        if s.get("shaxsiy"):
            tog = sj[int(s["id"][1:])]; izoh = ""
        else:
            x = QBYID[s["id"]]; tog = x["a"]; izoh = x["e"]
        tan = str(jav.get(str(s["id"]), ""))
        ok = int(tan == tog); score += ok; ok_map[str(s["id"])] = ok
        if not ok and not s.get("shaxsiy") and s["mavzu"] not in xato_mavzu: xato_mavzu.append(s["mavzu"])
        natija.append({"id": s["id"], "q": s["q"], "tanlov": tan, "togri": tog, "ok": bool(ok), "izoh": izoh,
                       "o": s["o"], "mavzu": s["mavzu"]})
    with _lock, CON:
        try:
            CON.execute("insert into play(code,name,pid,score,total,answers,creator,created) values(?,?,?,?,?,?,?,?)",
                        (a["code"], name, pid, score, len(ss), json.dumps(ok_map), int(is_creator), time.time()))
        except sqlite3.IntegrityError:
            raise HTTPException(409, "Siz bu archada allaqachon o‘ynagansiz")
    rey = reyting(a["code"], 500); orin = next((i + 1 for i, r in enumerate(rey) if r["name"] == name and r["score"] == score), None)
    return {"score": score, "total": len(ss), "orin": orin, "natija": natija, "xato_mavzular": xato_mavzu[:5]}

@app.get("/go/{kind}")
def go(kind: str, a: str = "", f: str = ""):
    a = re.sub(r"[^A-Z0-9]", "", a.upper())[:6]
    if kind == "namuna": url = NAMUNA.get(f) or "https://t.me/uzzehn_bot"
    elif kind == "bot": url = BOT.format(code=a or "menu")
    elif kind == "kanal": url = KANAL.get(f) or "https://t.me/uzzehnmilliysertifikat"
    else: raise HTTPException(404)
    with _lock, CON: CON.execute("insert into click values(?,?,?)", (a, kind + (":" + f if f else ""), time.time()))
    return RedirectResponse(url, 302)

@app.get("/stats")
def stats(k: str = ""):
    if not ADMIN_KEY or not secrets.compare_digest(k, ADMIN_KEY): raise HTTPException(404)
    q = lambda s, p=(): [dict(r) for r in CON.execute(s, p).fetchall()]
    return {"archalar": CON.execute("select count(*) from archa").fetchone()[0],
            "oyinlar": CON.execute("select count(*) from play").fetchone()[0],
            "rejim_fan": q("select mode,fan,count(*) n from archa group by 1,2 order by n desc"),
            "bosishlar": q("select kind,count(*) n from click group by 1 order by n desc"),
            "top": q("select a.code,a.title,a.mode,a.fan,count(p.id) n from archa a left join play p on p.code=a.code group by a.code order by n desc limit 15"),
            "kunlik": q("select date(created,'unixepoch','+5 hours') kun,count(*) n from play group by 1 order by 1 desc limit 14")}

# ---------- rasmiy fan archalari ----------
RASMIY_F = os.path.join(DATA, "rasmiy.json")
def rasmiy():
    try: return json.load(open(RASMIY_F))
    except Exception: return {}

@app.get("/api/panel")
def panel():
    out = []
    for fan, code in rasmiy().items():
        r = CON.execute("select code,title from archa where code=?", (code,)).fetchone()
        if not r: continue
        n = CON.execute("select count(*) from play where code=?", (code,)).fetchone()[0]
        out.append({"fan": fan, "fan_nom": FANLAR[fan][0], "rang": FANLAR[fan][1], "code": code, "title": r["title"],
                    "count": n, "top": [{"name": x["name"], "score": x["score"], "total": x["total"]} for x in reyting(code, 3)],
                    "url": f"{BASE_URL}/a/{code}"})
    return {"archalar": out, "url": BASE_URL}

def rasmiy_yarat(fan, title):
    code = yangi_kod()
    with _lock, CON:
        CON.execute("insert into archa values(?,?,?,?,?,?,?,?,?,?,?)",
                    (code, "bilim", fan, title, "UZZEHN", json.dumps(tanla(fan, 10)), "[]",
                     secrets.token_urlsafe(9), secrets.token_urlsafe(9), time.time(), "rasmiy"))
    return code

# ---------- rasmlar ----------
import rasm
_og = os.path.join(D, "static", "og.png")
if not os.path.exists(_og):
    open(_og, "wb").write(rasm.og("Yangi yil archasi", [], "#D9962E"))
@app.get("/og/{code}.png")
def og(code: str):
    a = get_archa(code)
    return Response(rasm.og(a["title"], reyting(a["code"], 7), FANLAR[a["fan"]][1]), media_type="image/png",
                    headers={"Cache-Control": "public, max-age=120"})

@app.get("/story/{code}.png")
def story(code: str):
    a = get_archa(code)
    return Response(rasm.story(a["title"], reyting(a["code"], 7), FANLAR[a["fan"]][0], FANLAR[a["fan"]][1], f"{BASE_URL.split('//')[1]}/a/{a['code']}"),
                    media_type="image/png", headers={"Cache-Control": "public, max-age=60",
                                                     "Content-Disposition": f'inline; filename="archa_{a["code"]}.png"'})

@app.get("/health")
def health(): return {"ok": True, "savollar": {k: len(v) for k, v in POOL.items()}}
