#!/usr/bin/env python3
"""Tezkor test generatori — kam token, katta natija (10.11.2026).

Har mavzu uchun bitta asbobsiz, davomli suhbat: kod kitobdan kerakli betlarni qirqib tozalaydi →
MANBA faqat 1-so'rovda yuboriladi, keyingi darajalar uni keshdan (~10% narxda) o'qiydi →
Claude har darajaga 20 tadan ixcham matn formatida test yozadi (1–3: Sonnet, 4–5: Opus; TEZKOR_OSON="" — hammasi Opus) → kod JSON'ga o'giradi (imlo, kalit muvozanati),
tekshir.py bilan tekshiradi → xato bo'lsa faqat xato bloklar qayta so'raladi.

  python3 tezkor.py fizika --chiqish /opt/claude-navbat/ish/N/natija/fizika [--mavzular fzi_006,fzi_007] [--oldingi DIR ...] [--parallel 2]
Uzilib qolsa — xuddi shu buyruqni qayta bering: tayyor mavzular o'tkaziladi, tezkor_xom dagi javoblar qayta ishlatiladi.
Chiqish kodi 75 — Claude limiti (navbat 30 daqiqa kutib qayta ishga tushiradi).
"""
import argparse, json, os, random, re, shutil, subprocess, sys, tempfile, time, unicodedata
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path("/opt/claude-navbat"); T_DIR = ROOT / "manba/test"; KITOB = ROOT / "manba/kitob"
CLAUDE = "/root/.local/bin/claude"
LIMIT_RE = re.compile(r"(usage limit|weekly limit|daily limit|hit your .{0,20}limit|rate.?limit|limit reached|resets? at|resets \d|overloaded|too many requests)", re.I)
TAQIQ = "Bash,Read,Write,Edit,MultiEdit,Glob,Grep,WebFetch,WebSearch,Task,TodoWrite,NotebookEdit,Skill"


class Limit(Exception):
    pass


TIZIM = "Sen o‘zbek fan doktori va tajribali test metodistisan. Faqat so‘ralgan formatda javob ber, ortiqcha so‘z yozma."
XOM = None   # xom javoblar papkasi (main o'rnatadi)
_JAMI = {}   # session_id -> total_cost_usd (resume da CLI jami narxni qaytaradi; jurnalga farqi yoziladi)


def claude(prompt, log, nom, tizim=None, effort="low", sid=None, cwd=None, model=None):
    """Asbobsiz, Claude Code tizim promptisiz so'rov (~500 token ortiqcha; avval ~23 000).
    sid berilsa — o'sha suhbat davom etadi. Qaytaradi: (matn, session_id)."""
    cmd = [CLAUDE, "-p", "--output-format", "json", "--max-turns", "1", "--tools", "", "--strict-mcp-config",
           "--disable-slash-commands", "--system-prompt", tizim or TIZIM, "--effort", effort]
    if sid:
        cmd += ["--resume", sid]
    if model:
        cmd += ["--model", model]
    if effort == "low" and os.environ.get("TEZKOR_FIKRSIZ", "1") == "1":
        cmd += ["--settings", '{"alwaysThinkingEnabled": false}']
    # alwaysThinkingEnabled=false yetmaydi (Sonnet baribir o‘ylaydi) — MAX_THINKING_TOKENS=0 fikrlashni to‘liq o‘chiradi
    fenv = {"MAX_THINKING_TOKENS": "0"} if effort == "low" and os.environ.get("TEZKOR_FIKRSIZ", "1") == "1" else {}
    with tempfile.TemporaryDirectory() as d:
        r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, cwd=cwd or d, timeout=1800,
                           env=dict(os.environ, HOME="/root", CLAUDE_CODE_MAX_OUTPUT_TOKENS="16000", **fenv))
    if XOM is not None:
        (XOM / f"{time.strftime('%H%M%S')}_{re.sub(r'[^a-z0-9_]+', '_', nom.lower())}.txt").write_text(
            prompt[-300:] + "\n\n===== JAVOB =====\n" + r.stdout[:200000])
    out = r.stdout.strip()
    try:
        j = json.loads(out)
    except Exception:
        if LIMIT_RE.search(out + r.stderr):
            raise Limit(out[:200])
        raise RuntimeError(f"claude javobi o'qilmadi: {(out or r.stderr)[:300]}")
    u = j.get("usage") or {}
    _jami = j.get("total_cost_usd") or 0
    _usd = max(0.0, _jami - (_JAMI.get(sid, 0) if sid else 0))
    if j.get("session_id"):
        _JAMI[j["session_id"]] = _jami
    log.write(json.dumps({"vaqt": time.strftime("%H:%M:%S"), "nom": nom, "model": model or "opus", "effort": effort,
                          "kirish": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
                          "kesh": u.get("cache_read_input_tokens", 0), "chiqish": u.get("output_tokens", 0),
                          "fikr": (u.get("output_tokens_details") or {}).get("thinking_tokens", 0),
                          "tur": j.get("num_turns"), "usd": round(_usd, 6), "usd_jami": _jami}, ensure_ascii=False) + "\n")
    log.flush()
    if j.get("is_error"):
        if LIMIT_RE.search(json.dumps(j)[:3000]):
            raise Limit(str(j.get("result"))[:200])
        raise RuntimeError(f"claude xatosi: {str(j.get('result'))[:300]}")
    return str(j.get("result") or ""), j.get("session_id")


class Suhbat:
    """Bitta mavzu uchun davomli suhbat: MANBA faqat birinchi so'rovda yuboriladi."""
    def __init__(self, log, nom, model=None):
        self.log, self.nom, self.sid, self.model = log, nom, None, model
        self.cwd = tempfile.mkdtemp(prefix="tezkor_")

    def __call__(self, prompt, effort="low", izoh=""):
        t, sid = claude(prompt, self.log, f"{self.nom} {izoh}".strip(), effort=effort, sid=self.sid, cwd=self.cwd, model=self.model)
        self.sid = sid or self.sid
        return t

    def yop(self):
        shutil.rmtree(self.cwd, ignore_errors=True)


# ─────────────────────────── manba ───────────────────────────
def sahifalar(fayl):
    return ["\n".join(" ".join(x.split()) for x in p.splitlines() if x.strip())
            for p in open(fayl, encoding="utf-8").read().split("\f")]


def betlar_matni(pg, a, b, chegara=36000):
    """Kerakli betlar: kolontitul, bezak va 1–3 belgili «qoldiq» qatorlar olib tashlanadi, «N A Z A R I Y A» → «NAZARIYA»."""
    rng = range(max(1, a), min(len(pg), b) + 1)
    norm = lambda l: re.sub(r"[\d\s]+", "", l.lower())
    ch = Counter(n for i in rng for n in {norm(l) for l in pg[i - 1].splitlines()})
    tez = {n for n, k in ch.items() if k >= max(3, len(rng) * 0.5)}
    qism = []
    for i in rng:
        L = []
        for l in pg[i - 1].splitlines():
            t = l.strip()
            if (len(t) <= 3 and "=" not in t) or norm(t) in tez:
                continue
            if re.fullmatch(r"(?:\S ){3,}\S", t):
                t = t.replace(" ", "")
            L.append(t)
        qism.append(f"=== {i}-bet ===\n" + "\n".join(L))
    return "\n".join(qism)[:chegara]


def bet_boshi(pg):
    """Har bet uchun qisqa ko'rsatkich. Ko'p betda takrorlanadigan sarlavha/kolontitul qatorlari olib tashlanadi;
    bo'lim sarlavhasi bor betlar «**» bilan belgilanadi. Sarlavhalar ko'p bo'lsa — faqat ular ko'rsatiladi."""
    norm = lambda l: re.sub(r"[\d\s]+", "", l.lower())
    ch = Counter(n for s in pg for n in {norm(l) for l in s.splitlines()})
    tez = {n for n, k in ch.items() if k > max(5, len(pg) * 0.2)}
    qator, sarlavhali = [], 0
    for i, s in enumerate(pg, 1):
        L = [l for l in s.splitlines() if norm(l) not in tez and len(l) > 3 and not re.fullmatch(r"[\d /|·.-]+", l)]
        sar = next((l for l in L[:14] if re.match(r"^(\d+\.\d+|\d+-§\.?|§ ?\d+)\s", l)), None)
        sarlavhali += bool(sar)
        qator.append((i, sar, " / ".join(L[:2])))
    if sarlavhali >= 20:
        return "\n".join(f"{i}: ** {sar[:110]}" for i, sar, _ in qator if sar) + f"\n(jami {len(pg)} bet)"
    return "\n".join(f"{i}: " + (f"** {sar}" if sar else matn)[:110] for i, sar, matn in qator)


def harf(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"[^a-zа-яё]+", "", re.sub("[‘’'ʻʼ`]", "", s))


def xarita_kod(mavzular):
    """Tarix: mavzu nomini BARCHA kitoblardan kod bilan qidiradi (bazadagi sinf raqami kitob nashriga mos
    kelmasligi mumkin). Bo'lim uchun eng ko'p topilgan kitob olinadi, betlar tartib bo'yicha (monoton) beriladi."""
    H = {f.name: [harf(p) for p in sahifalar(f)] for f in sorted(KITOB.glob("tarix_*.txt"))}
    kalit = {m["mavzu_kodi"]: harf(m["mavzu"])[:28] for m in mavzular}
    toc = {(f, i) for f, hs in H.items() for i, h in enumerate(hs)
           if sum(1 for k in kalit.values() if len(k) >= 10 and k in h) >= 4}

    def topil(k):
        return [(f, i) for f, hs in H.items() for i, h in enumerate(hs) if (f, i) not in toc and k in h] if len(k) >= 10 else []
    out, bolimlar = {}, {}
    for m in mavzular:
        bolimlar.setdefault(m["bolim_no"], []).append(m)
    for ms in bolimlar.values():
        nom = {}
        for m in ms:
            c = topil(kalit[m["mavzu_kodi"]])
            if not c:
                for x in (m.get("kichik_mavzular") or [])[:2]:
                    c = topil(harf(x)[:24])
                    if c:
                        break
            nom[m["mavzu_kodi"]] = c
        ovoz = Counter(f for c in nom.values() for f in {ff for ff, _ in c})
        for f, _ in ovoz.most_common(2):
            boshlar, oldingi = {}, 0
            for m in ms:
                k = m["mavzu_kodi"]
                if k in out:
                    continue
                c = sorted(i for ff, i in nom[k] if ff == f and i >= oldingi)
                if c:
                    boshlar[k] = c[0]; oldingi = c[0]
            kodlar = [m["mavzu_kodi"] for m in ms if m["mavzu_kodi"] in boshlar]
            for j, k in enumerate(kodlar):
                a = boshlar[k]
                nxt = boshlar[kodlar[j + 1]] if j + 1 < len(kodlar) else a + 6
                b = min(max(nxt - 1, a + 1), a + 12, len(H[f]) - 1)
                out[k] = {"fayl": f, "bet": [a + 1, b + 1], "usul": "kod"}
    return out


def xarita(fan, mavzular, log):
    """Mavzu → kitob fayli va betlar. Bir marta Claude bilan tuziladi, keyin keshdan."""
    p = T_DIR / f"xarita_{fan}.json"
    out = json.loads(p.read_text()) if p.exists() else {}
    mavzular = [m for m in mavzular if m["mavzu_kodi"] not in out]
    if not mavzular:
        return out
    if fan == "tarix":       # kod bilan topiladi; topilmaganlari keyingi ishga tushirishda qayta qidiriladi
        out.update(xarita_kod(mavzular))
        p.write_text(json.dumps(out, ensure_ascii=False, indent=1))
        return out
    if fan == "fizika":
        kitoblar = {"fizika_premium_qollanma.txt": mavzular}
    elif fan == "geografiya":
        kitoblar = {}
        for m in mavzular:
            f = GEO_KITOB.get(int(m["bolim_no"]))
            if f:
                kitoblar.setdefault(f, []).append(m)
    else:
        kitoblar = {}
        for m in mavzular:
            g = int(m["bolim_no"]) // 10 if int(m["bolim_no"]) > 61 else 6
            tur = "ozbekiston" if int(m["bolim_no"]) % 10 == 1 and g > 6 else ("jahon" if g > 6 else "qadimgi_dunyo")
            kitoblar.setdefault(f"tarix_{g:02d}_{tur}.txt", []).append(m)
    for fayl, ms in kitoblar.items():
        pg = sahifalar(KITOB / fayl)
        bosh = bet_boshi(pg)
        ro = "\n".join(f"{m['mavzu_kodi']}: {m['mavzu']}" for m in ms)
        prompt = (f"Quyida kitobning har beti boshidagi qisqa matn (bet raqami: matn) va mavzular ro‘yxati bor.\n"
                  f"«**» bilan boshlangan qator — bo‘lim sarlavhasi. Har mavzu kitobning qaysi betlarida yoritilganini top (odatda 3–10 bet). Faqat JSON qaytar, boshqa hech narsa yozma:\n"
                  f'{{"<mavzu_kodi>": [boshlanish_bet, tugash_bet], ...}}. Topilmasa — null.\n\nMAVZULAR:\n{ro}\n\nBETLAR:\n{bosh}')
        t, _ = claude(prompt, log, f"xarita {fayl}")
        j = json.loads(t[t.find("{"): t.rfind("}") + 1])
        for k, v in j.items():
            if v and isinstance(v, list) and len(v) == 2:
                a, b = int(v[0]), int(v[1])
                if 1 <= a <= b <= len(pg) and b - a <= 25:
                    out[k] = {"fayl": fayl, "bet": [a, b]}
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


# ─────────────────────────── format ───────────────────────────
FORMAT = """FORMAT (faqat shu bloklarni yoz, kirish/xulosa so‘zi yo‘q; bloklar orasida bo‘sh qator):
# <daraja 1-5> <tur> <bet>
S: savol matni
+ to‘g‘ri javob
- noto‘g‘ri javob
- noto‘g‘ri javob
- noto‘g‘ri javob
I: izoh (1–2 qisqa jumla, ≤200 belgi: nega to‘g‘ri, asosiy xato nimada)
T: python ifoda (faqat sonli masalada; to‘g‘ri javob sonini hisoblaydi, masalan 2*sqrt(2); faqat + - * / ** ( ) sqrt log ln log2 log10 exp sin cos tan pi e)
R: {"tur":"grafik","x":"t, s","y":"v, m/s","x_min":0,"x_max":6,"y_min":0,"y_max":12,"qadam_x":1,"qadam_y":2,"chiziqlar":[{"nuqtalar":[[0,0],[2,10],[6,10]]}]}
   yoki R: {"tur":"jadval","ustunlar":["t, s","x, m"],"qatorlar":[[0,0],[1,5]]}   (faqat rasmli savolda, BIR qatorda)
<tur>: Fakt · Tushuncha · Sabab-oqibat · Xronologiya · Taqqoslash · Masala · Grafik/jadval · Qo‘llash (bo‘sh joysiz: Grafik/jadval)"""

QOIDA = {"umumiy": """Sen o‘zbek fan doktori va tajribali test metodistisan. Ona tilida, adabiy o‘zbek tilida yoz — tarjima ohangi, kalka ibora yo‘q.
Darajalar: 1 juda oson (ta’rif, fakt) · 2 oson (bir qadam qo‘llash) · 3 o‘rta (ikki qadam, taqqoslash) · 4 qiyin (ko‘p qadam, grafik/jadval, sabab-oqibat) · 5 juda qiyin (Milliy sertifikatning eng murakkab topshirig‘i, tuzoqli).
Qoidalar: faqat MANBA matnidagi fakt, atama va formulalar; yo‘q faktni to‘qima. Noto‘g‘ri javoblar — o‘quvchi haqiqatan adashadigan tipik xatolar, bir jinsli, uzunligi teng. «Barcha javoblar», «hech biri» yo‘q. Savol ≤300, javob ≤120 belgi. Bir xil faktni ikki marta so‘rama. O‘quvchi ko‘rmaydigan rasmga tayanma («kitobdagi rasmda» yo‘q) — rasm kerak bo‘lsa R: qatori. Lotin yozuvi, kirill yo‘q.""",
         "fizika": "Fizika: hodisa → qonun → tenglama; birliklarni tekshir; javobni ichingda hisobla. 5–10 ta savol grafik yoki jadvalga tayansin (R: qatori, qiymatlar javob bilan mos). Sonli masalada T: majburiy. Formulalar Unicode bilan: v₀, a = Δv/Δt, 10⁵ Pa.",
         "geografiya": "Geografiya: qo‘llanmadagi rasm, xarita, sxema va jadvallarga havola qilma («rasmda», «xaritada ko‘rsatilgan», «jadvalda berilgan» yo‘q) — o‘quvchi ularni ko‘rmaydi; kerakli ma’lumotni savolning o‘ziga yoz. Joy nomlari, atamalar va statistik raqamlar MANBAdagidek — raqamni o‘zgartirma va to‘qima. 3–6 ta savol jadvalga tayansin (R: jadval — aholi, maydon, ishlab chiqarish, iqlim ko‘rsatkichlari; qiymatlar faqat MANBAdan). Hisobli savolda (masshtab, aholi zichligi, harorat va bosim o‘zgarishi, vaqt farqi) T: majburiy. Sun’iy arifmetika yo‘q (yillar ayirmasi, «nechanchi yillik», sonlar yig‘indisi) — hisob faqat geografik ko‘nikmani tekshirsin. Mavzudan chetga chiqma: huquq, siyosat, umumiy iqtisod atamalarini emas, geografik bilimni so‘ra. Javob variantlari tuzilishi bir xil bo‘lsin — to‘g‘ri javobga izoh qo‘shma.",
         "tarix": "Tarix: darslik/qo‘llanmadagi rasm, xarita, sxema va jadvallarga havola qilma («rasmda», «xaritada ko‘rsatilgan», «jadvalda berilgan» yo‘q) — o‘quvchi ularni ko‘rmaydi; kerak ma’lumotni savol matnining o‘ziga yoz. Sana, shaxs, joy nomlari kitobdagidek; anaxronizm yo‘q; xronologik savolda variantlar bir xil ko‘rinishda. T: va R: odatda kerak emas (xronologik jadval bo‘lsa R: jadval mumkin)."}


def tuz(s):
    s = re.sub(r"([oOgG])['`ʻ’]", "\\1‘", s)
    return s.replace("'", "’").strip()


def bloklar(txt):
    out = []
    for b in re.split(r"\n\s*\n(?=#)", "\n" + txt.strip()):
        L = [l.rstrip() for l in b.strip().splitlines() if l.strip()]
        if not L or not L[0].startswith("#"):
            continue
        try:
            _, d, tur, *bet = L[0].split()
            t = {"daraja": int(d), "tur": tuz(tur.replace("_", " ")), "savol": "", "to": None, "xato": [], "izoh": "",
                 "tekshiruv": None, "rasm": None, "manba_bet": (bet or [""])[0]}
            for l in L[1:]:
                if l.startswith("S:"): t["savol"] += tuz(l[2:]) + " "
                elif l.startswith("+"): t["to"] = tuz(l[1:])
                elif l.startswith("-"): t["xato"].append(tuz(l[1:]))
                elif l.startswith("I:"): t["izoh"] = tuz(l[2:])
                elif l.startswith("T:"): t["tekshiruv"] = l[2:].strip() or None
                elif l.startswith("R:"): t["rasm"] = json.loads(tuz(l[2:]).replace("’", "'").replace("‘", "'")) if l[2:].strip() else None
                else: t["savol"] += tuz(l) + " "
            t["savol"] = t["savol"].strip()
            if t["to"] and len(t["xato"]) == 3 and t["savol"] and 1 <= t["daraja"] <= 5:
                out.append(t)
        except Exception:
            continue
    return out


def blok_matn(t):
    s = f"# {t['daraja']} {t['tur'].replace(' ', '_')} {t['manba_bet']}\nS: {t['savol']}\n+ {t['to']}\n" + \
        "".join(f"- {x}\n" for x in t["xato"]) + f"I: {t['izoh']}\n"
    if t["tekshiruv"]: s += f"T: {t['tekshiruv']}\n"
    if t["rasm"]: s += "R: " + json.dumps(t["rasm"], ensure_ascii=False) + "\n"
    return s


def jsonga(m, T, manba):
    rnd = random.Random(m["mavzu_kodi"])
    out = []
    for d in range(1, 6):
        q = [t for t in T if t["daraja"] == d][:20]
        harf = list("ABCD" * 5)[:len(q)]; rnd.shuffle(harf)
        for t, k in zip(q, harf):
            v = t["xato"][:]; rnd.shuffle(v); v.insert("ABCD".index(k), t["to"])
            out.append({"daraja": d, "tur": t["tur"], "savol": t["savol"], **dict(zip("ABCD", v)), "kalit": k,
                        "izoh": t["izoh"], "manba_bet": t["manba_bet"], "tekshiruv": t["tekshiruv"],
                        **({"rasm": t["rasm"]} if t["rasm"] else {})})
    return {"mavzu_id": m["mavzu_id"], "mavzu_kodi": m["mavzu_kodi"], "mavzu": m["mavzu"], "bolim": m["bolim"],
            "manba": manba, "testlar": out}


def tekshir(p):
    r = subprocess.run([sys.executable, str(T_DIR / "tekshir.py"), str(p)], capture_output=True, text=True)
    xato = {}
    for l in r.stdout.splitlines():
        mm = re.match(r"#(\d+): (.*)", l)
        if mm:
            xato.setdefault(int(mm.group(1)), []).append(mm.group(2))
    umumiy = [l for l in r.stdout.splitlines()[1:] if not l.startswith("#")]
    return r.returncode == 0, xato, umumiy


# ─────────────────────────── asosiy ───────────────────────────
GEO_KITOB = {51: "geografiya_q_05.txt", 61: "geografiya_q_06.txt", 71: "geografiya_q_07.txt", 72: "geografiya_q_07b.txt",
             81: "geografiya_q_08.txt", 91: "geografiya_q_09.txt", 101: "geografiya_q_10.txt", 121: "geografiya_q_av.txt"}
GEO_NOM = {f: "UZZEHN Geografiya premium qo‘llanmasi (" + ("Amaliy mashg‘ulotlar" if f.endswith("av.txt") else f[13:15].lstrip("0") + "-sinf") + ")"
           for f in GEO_KITOB.values()}
EFFORT = {1: "low", 2: "low", 3: "low", 4: "low", 5: "low"}      # fikrlash faqat «mos emas» tuzatishida (kam token rejimi, 11.11)
OSON = os.environ.get("TEZKOR_OSON", "") or None   # 1–3-daraja modeli (bo‘sh — hammasi Opus low; sinov 11.11: Sonnet ko‘p o‘ylab qimmatroq, bitta suhbatda: MANBA bir marta keshlanadi)
MODEL = {1: OSON, 2: OSON, 3: OSON, 4: None, 5: None}           # 4-darajada Sonnet ko‘p o‘ylab qimmatga tushdi (sinov 11.11) — 4–5 Opus


def mavzu_ishla(fan, m, xr, chiq, log):
    mf = T_DIR / "tarix_manba" / f"{m['mavzu_kodi']}.txt"     # yangi darslik + UZZEHN qo'llanma (qur_manba.py)
    x = {"manba_fayl": mf} if fan == "tarix" and mf.exists() and mf.stat().st_size > 1500 else xr.get(m["mavzu_kodi"])
    if not x:
        return "manba topilmadi"
    S = {k: Suhbat(log, m["mavzu_kodi"], k) for k in set(MODEL.values())}
    try:
        return _ishla(fan, m, x, chiq, S)
    finally:
        for v in S.values():
            v.yop()


def xomdan(kod):
    """tezkor_xom dagi shu mavzuga oid daraja javoblari (jarayon uzilganda qayta pul to'lamaslik uchun).
    Mavzuni noldan yozdirish kerak bo'lsa — tezkor_xom/*_<kod>_* fayllarini o'chiring."""
    T = []
    if XOM is None:
        return T
    for f in sorted(XOM.glob(f"*_{kod}_*daraja*.txt")):
        mm = re.search(r"_(\d)_daraja", f.name)
        s = f.read_text(); i = s.find("===== JAVOB =====")
        try:
            j = json.loads(s[i + 18:])
        except Exception:
            continue
        if mm and not j.get("is_error"):
            T += [t for t in bloklar(str(j.get("result") or "")) if t["daraja"] == int(mm.group(1))]
    return T


def nrm(q):   # tekshir.py dagi norm() bilan bir xil
    q = unicodedata.normalize("NFKC", q or "").lower()
    return re.sub(r"[\W_]+", " ", q.replace("‘", "").replace("’", "").replace("'", "")).strip()


def _ishla(fan, m, x, chiq, S):
    if x.get("manba_fayl"):
        manba_nomi, a, b = "Yangi darslik + UZZEHN premium qo‘llanma", None, None
        bet_izoh = "<bet> — darslik beti; fakt faqat qo‘llanmadan olingan bo‘lsa «Q». Darslik va qo‘llanma farq qilsa — darslikka tayan."
        manba = "MANBA (yangi nashr darslik va UZZEHN qo‘llanmasi):\n" + x["manba_fayl"].read_text()[:38000]
    else:
        pg = sahifalar(KITOB / x["fayl"])
        a, b = x["bet"]
        if fan == "geografiya":      # qo‘llanmada mavzu 2–3 bet — 100 test uchun kamida 5 bet beriladi
            b = min(len(pg), max(b, a + 4))
        manba_nomi = {"fizika_premium_qollanma.txt": "UZZEHN Fizika Premium qo‘llanma", **GEO_NOM}.get(x["fayl"], x["fayl"].replace(".txt", ""))
        bet_izoh = "<bet> — manbadagi bet raqami."
        manba = f"MANBA ({a}–{b}-betlar):\n{betlar_matni(pg, a, b)}"
    kirish = (f"{QOIDA['umumiy']}\n{QOIDA[fan]}\n\n{FORMAT}\n\nMAVZU: «{m['mavzu']}» ({m['bolim']}). {bet_izoh}\n"
              "Testlarni darajama-daraja so‘rayman: har safar faqat so‘ralgan darajani yoz, oldingi testlarni takrorlama.\n\n"
              f"{manba}\n\n")
    def sor(model, matn, effort, izoh):      # suhbatning birinchi so'rovi MANBA bilan boshlanadi
        s_ = S[model]
        return s_(matn if s_.sid else kirish + matn, effort, izoh)

    T = xomdan(m["mavzu_kodi"])              # uzilib qolgan oldingi urinish javoblari — bepul tiklanadi
    for d in range(1, 6):
        bor = sum(1 for t in T if t["daraja"] == d)
        if bor >= 20:
            continue
        so = f"{d}-daraja: {20 - bor} ta YANGI test yoz (har blok «# {d} <tur> <bet>» bilan boshlansin)."
        T += [t for t in bloklar(sor(MODEL[d], so, EFFORT[d], f"{d}-daraja")) if t["daraja"] == d]
    for urinish in range(7):
        korilgan = set()
        T = [t for t in T if not (nrm(t["savol"]) in korilgan or korilgan.add(nrm(t["savol"])))]
        sanoq = Counter(t["daraja"] for t in T)
        kam = {d: 20 - sanoq.get(d, 0) for d in range(1, 6) if sanoq.get(d, 0) < 20}
        if kam and urinish < 6:
            for d, n in kam.items():
                T += [t for t in bloklar(sor(MODEL[d], f"{d}-darajadan yana {n} ta yangi test yoz (oldingilarini takrorlama).",
                                           EFFORT[d], f"{d}-daraja qo‘shimcha")) if t["daraja"] == d]
            continue
        T.sort(key=lambda t: t["daraja"])
        T = [t for d in range(1, 6) for t in [q for q in T if q["daraja"] == d][:20]]
        j = jsonga(m, T, manba_nomi if a is None else f"{manba_nomi}, {a}–{b}-betlar")
        p = chiq / "json" / f"{m['mavzu_kodi']}.json"
        p.write_text(json.dumps(j, ensure_ascii=False, indent=1))
        ok, xato, umumiy = tekshir(p)
        if ok:
            return "OK"
        if not xato or urinish == 6:
            return "xato: " + "; ".join(umumiy[:3] + [f"#{k} {v[0]}" for k, v in list(xato.items())[:3]])
        if urinish >= 2:      # ikki marta tuzatilib ham o'tmagan testlar tashlanadi — o'rniga yangilari yoziladi
            T = [t for n, t in enumerate(T, 1) if n not in xato]
            continue
        # faqat xato bloklar qayta yoziladi; MANBA suhbatda bor (keshdan)
        bl = "\n".join(f"[{k}]\n{blok_matn(T[k - 1])}XATO: {'; '.join(v)}\n" for k, v in xato.items() if k <= len(T))
        chuqur = any("mos emas" in x for v in xato.values() for x in v)   # javob noto'g'ri — o'ylash kerak
        javob = sor(None, "Quyidagi testlarda xato topildi. Har birini MANBA asosida tuzatib, [raqam] bilan qaytar "
                        "(format o‘sha, faqat tuzatilgan bloklar):\n\n" + bl, "medium" if chuqur else "low", "tuzatish")
        for raq, matn in re.findall(r"\[(\d+)\]\s*\n(#.*?)(?=\n\[\d+\]|\Z)", javob, re.S):
            yangi = bloklar(matn)
            if yangi and 1 <= int(raq) <= len(T):
                T[int(raq) - 1] = yangi[0]
    return "xato"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("fan", choices=["fizika", "tarix", "geografiya"])
    ap.add_argument("--chiqish", required=True)
    ap.add_argument("--mavzular")
    ap.add_argument("--oldingi", nargs="*", default=[])
    ap.add_argument("--parallel", type=int, default=1, help="bir vaqtda nechta mavzu (har biri alohida suhbat)")
    a = ap.parse_args()
    chiq = Path(a.chiqish); (chiq / "json").mkdir(parents=True, exist_ok=True)
    ish = chiq.parent.parent if chiq.parent.name == "natija" else chiq
    mv = json.loads(subprocess.run([sys.executable, str(T_DIR / "mavzular.py"), a.fan], capture_output=True, text=True).stdout)
    if a.mavzular:
        tanlov = set(a.mavzular.split(","))
        mv = [m for m in mv if m["mavzu_kodi"] in tanlov]
    for d in a.oldingi:      # boshqa vazifada tayyor bo'lganlarini ko'chirib olamiz
        for f in Path(d).glob("*.json"):
            if not (chiq / "json" / f.name).exists() and tekshir(f)[0]:
                (chiq / "json" / f.name).write_text(f.read_text())
    global XOM
    XOM = ish / "tezkor_xom"; XOM.mkdir(exist_ok=True)
    log = open(ish / "tezkor_jurnal.jsonl", "a")
    holat_p = ish / "tezkor_holat.json"
    holat = json.loads(holat_p.read_text()) if holat_p.exists() else {}
    try:
        xr = xarita(a.fan, mv, log)
        def yoz(k):
            tayyor = sum(1 for v in holat.values() if v == "OK")
            holat_p.write_text(json.dumps(holat, ensure_ascii=False, indent=1))
            (ish / "progress.json").write_text(json.dumps({"foiz": int(tayyor * 100 / len(mv)), "izoh": f"{tayyor}/{len(mv)} tayyor · oxirgi: {k} {holat[k]}"}, ensure_ascii=False))
            if tayyor and tayyor % 10 == 0 and holat[k] == "OK":
                subprocess.run([str(ROOT / "venv/bin/python"), str(T_DIR / "yig.py"), str(chiq)], capture_output=True)
        navbat = []
        for m in mv:
            k = m["mavzu_kodi"]
            if (chiq / "json" / f"{k}.json").exists() and tekshir(chiq / "json" / f"{k}.json")[0]:
                holat[k] = "OK"; yoz(k)
            else:
                navbat.append(m)
        ex = ThreadPoolExecutor(max(1, a.parallel))
        fut = {ex.submit(mavzu_ishla, a.fan, m, xr, chiq, log): m["mavzu_kodi"] for m in navbat}
        try:
            for f in as_completed(fut):
                k = fut[f]
                try:
                    holat[k] = f.result()
                except Limit:
                    raise
                except Exception as e:
                    holat[k] = f"xato: {str(e)[:150]}"
                yoz(k)
        finally:
            ex.shutdown(wait=True, cancel_futures=True)
    except Limit as e:
        print("LIMIT:", e); sys.exit(75)
    subprocess.run([str(ROOT / "venv/bin/python"), str(T_DIR / "yig.py"), str(chiq)], capture_output=True)
    c = Counter(holat.values())
    (ish / "TUGADI").write_text(f"{a.fan}: {c.get('OK', 0)}/{len(mv)} mavzu tayyor. Qolgani: "
                                + ", ".join(f"{k} — {v}" for k, v in holat.items() if v != "OK")[:1200])
    print("TUGADI", dict(c))


if __name__ == "__main__":
    main()
