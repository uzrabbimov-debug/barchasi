# UZZEHN: to'lovni tashlab ketganlarga shaxsiy eslatma.  /root/uzzehn dan venv bilan:
#   venv/bin/python _tolov_eslatma.py --namuna | --sinov | --yubor
import sqlite3, json, sys, re, html, time, os, urllib.request, urllib.parse, collections
os.chdir("/root/uzzehn")
ENV = dict(l.strip().split("=", 1) for l in open(".env") if "=" in l and not l.lstrip().startswith("#"))
TOKEN = ENV.get("BOT_TOKEN", "").strip().strip('"')
BOT, ADMIN_TG, SALES = "uzzehn_bot", 8309493312, "uzzehnadmin1"
LOG = f"data/tolov_eslatma_{time.strftime('%Y%m%d')}_log.json"
d = sqlite3.connect("file:data/ai_ustoz.db?mode=ro", uri=True)
FAN = {1: "matematika", 4: "fizika", 5: "tarix", 7: "biologiya", 9: "geografiya"}
e = html.escape

rows = d.execute("""
 SELECT u.id, u.tg_user_id, u.first_name, u.current_subject_id, p.package_code, p.created_at,
   (SELECT COUNT(*) FROM test_attempts t WHERE t.user_id=u.id) tests,
   (SELECT ROUND(100.0*SUM(is_correct)/COUNT(*)) FROM test_attempts t WHERE t.user_id=u.id) foiz
 FROM payments p JOIN users u ON u.id=p.user_id
 WHERE p.status='pending_payment' AND u.role='free' AND COALESCE(u.premium_until,'') < datetime('now')
   AND NOT EXISTS (SELECT 1 FROM payments v WHERE v.user_id=u.id AND v.status='verified' AND v.package_code!='prem_55d' AND v.created_at>p.created_at)
   AND p.id = (SELECT MAX(id) FROM payments x WHERE x.user_id=u.id AND x.status='pending_payment')
 ORDER BY p.created_at DESC""").fetchall()


def ism(n):
    for w in re.split(r"[\s.,!?|/]+", n or ""):
        w = w.strip("-‘’'ʻʼ")
        if w and "_" not in w and re.fullmatch(r"[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ‘’'ʻʼ-]{2,20}", w) \
                and not (len(w) > 4 and re.search(r"(ov|ova|yev|yeva|ev|eva|ов|ова|ев|ева)$", w.lower())):
            return e(w[:1].upper() + w[1:].lower())
    return ""


def xabar(r):
    uid, tg, name, cur, pkg, created, tests, foiz = r
    fid = int(pkg.split(":")[1]) if pkg.startswith("bp1:") and pkg.split(":")[1].isdigit() else cur
    fan = FAN.get(fid, "tanlagan faningiz")
    i = ism(name); sal = f"{i}, " if i else "Assalomu alaykum! "
    if not i: fan = fan[:1].upper() + fan[1:]
    natija = (f"Siz botda allaqachon <b>{tests} ta test</b> yechgansiz" + (f", to‘g‘ri javoblar {int(foiz)}%" if foiz is not None and tests >= 10 and foiz >= 60 else "") + ". ") if tests >= 5 else ""
    if pkg.startswith("bp1:"):
        seg = "bot_premium"
        t = (f"{sal}{fan} bo‘yicha Bot Premium’ni tanlagan edingiz, lekin to‘lov oxiriga yetmay qoldi.\n\n"
             f"{natija}Premium’da kunlik test cheklovi olib tashlanadi va mock testlarning to‘liq tahlili ochiladi.\n\n"
             "💎 Birinchi oy — 39 000 so‘m, keyin oyiga 49 000 so‘m.\n"
             "To‘lagan bo‘lsangiz, chekni botga yuboring: admin tasdiqlashi bilan darhol ochiladi.")
        kb = [[{"text": "💎 Premium’ni ochish", "url": f"https://t.me/{BOT}?start=premium"}]]
    else:
        seg = "kurs"
        t = (f"{sal}{fan} bo‘yicha kursimizga qiziqqan edingiz, lekin to‘lov yakunlanmagan.\n\n"
             f"{natija}Imtihongacha vaqt borida tayyorgarlikni ustoz bilan davom ettirish mumkin. "
             "Narxlar va bo‘sh joylarni admin aniq aytib beradi.\n\n"
             "Avval sinab ko‘rmoqchi bo‘lsangiz, Bot Premium bor: birinchi oyi 39 000 so‘m.")
        kb = [[{"text": "✍️ Admin bilan bog‘lanish", "url": f"https://t.me/{SALES}"}],
              [{"text": "💎 Bot Premium", "url": f"https://t.me/{BOT}?start=premium"}]]
    return seg, t, {"inline_keyboard": kb}


def send(chat, t, kb):
    data = urllib.parse.urlencode({"chat_id": chat, "text": t, "parse_mode": "HTML", "reply_markup": json.dumps(kb, ensure_ascii=False)}).encode()
    try:
        r = json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", data, timeout=20)); return bool(r.get("ok")), ""
    except urllib.error.HTTPError as ex:
        return False, ex.read().decode(errors="ignore")[:200]


rejim = sys.argv[1] if len(sys.argv) > 1 else "--namuna"
print("odamlar:", len(rows), dict(collections.Counter(xabar(r)[0] for r in rows)))
if rejim == "--namuna":
    for r in rows:
        seg, t, kb = xabar(r)
        print(f"\n== {seg} · {r[4]} · {r[5][:10]} · tg …{str(r[1])[-4:]} ==\n{t}")
elif rejim == "--sinov":
    seen = set()
    for r in rows:
        seg, t, kb = xabar(r)
        if seg in seen: continue
        seen.add(seg); print(seg, send(ADMIN_TG, f"🧪 <b>Sinov · {seg}</b>\n— — —\n{t}", kb))
elif rejim == "--yubor":
    log = json.load(open(LOG)) if os.path.exists(LOG) else []
    done = {x["tg"] for x in log}
    for r in rows:
        if r[1] in done: continue
        seg, t, kb = xabar(r); ok, err = send(r[1], t, kb)
        log.append({"seg": seg, "tg": r[1], "user": r[0], "ok": ok, "err": err, "t": int(time.time())}); time.sleep(0.3)
    json.dump(log, open(LOG, "w")); print("natija:", collections.Counter((x["seg"], x["ok"]) for x in log))
