# UZZEHN: to'lovni boshlab, chek yubormaganlarga avtomatik eslatma (1-soat va 24-soat).
#   /root/uzzehn dan:  venv/bin/python tolov_eslatma_avto.py --namuna | --sinov | --yubor
import sqlite3, json, sys, os, time, html, re, urllib.request, urllib.error, datetime as dt
os.chdir("/root/uzzehn")
ENV = dict(l.strip().split("=", 1) for l in open(".env") if "=" in l and not l.lstrip().startswith("#"))
TOKEN = ENV.get("BOT_TOKEN", "").strip().strip('"')
SINOV_TG = 8309493312
BANNER = "data/banner/tolov_eslatma.jpg"
LOG = "data/tolov_avto_log.json"
FAN = {1: "matematika", 4: "fizika", 5: "tarix", 7: "biologiya", 8: "ona tili", 9: "geografiya"}
e = html.escape

def ism(n):
    for w in re.split(r"[\s.,!?|/]+", n or ""):
        w = w.strip("-‘’'ʻʼ")
        if w and "_" not in w and re.fullmatch(r"[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ‘’'ʻʼ-]{2,20}", w) \
                and not (len(w) > 4 and re.search(r"(ov|ova|yev|yeva|ev|eva|ов|ова|ев|ева)$", w.lower())):
            return e(w[:1].upper() + w[1:].lower())
    return ""

def nomzodlar(d):
    return d.execute("""
     SELECT p.id, p.package_code, p.amount_uzs, p.created_at, u.tg_user_id, u.first_name, u.current_subject_id,
            (julianday('now')-julianday(p.created_at))*24 AS soat
     FROM payments p JOIN users u ON u.id=p.user_id
     WHERE p.status='pending_payment' AND p.receipt_file_id IS NULL AND p.package_code!='prem_55d'
       AND p.created_at >= datetime('now','-48 hours')
       AND COALESCE(u.premium_until,'') < datetime('now')
       AND NOT EXISTS (SELECT 1 FROM payments v WHERE v.user_id=p.user_id AND v.id>p.id)
     ORDER BY p.created_at""").fetchall()

def bosqich(soat):
    if 1 <= soat < 20: return 1
    if 24 <= soat < 48: return 2
    return 0

def xabar(r, step):
    pid, pkg, summa, _, tg, name, cur, _ = r
    i = ism(name); sal = f"{i}, " if i else "Assalomu alaykum! "
    narx = f"{summa:,}".replace(",", " ")
    if pkg.startswith(("bp1:", "bp2:")):
        fid = int(pkg.split(":")[1].split("-")[0]) if pkg.split(":")[1].split("-")[0].isdigit() else cur
        fan = FAN.get(fid, "tanlagan faningiz")
        if step == 1:
            t = (f"{sal}{fan} bo‘yicha Bot Premium’ni tanladingiz, lekin to‘lov hali yakunlanmagan.\n\n"
                 f"💰 {narx} so‘m — kartaga o‘tkazib, chekni botga yuborsangiz, admin tasdiqlashi bilan Premium ochiladi.")
        else:
            t = (f"{sal}kecha Bot Premium’ni tanlagan edingiz. Premium’da kunlik test cheklovi yo‘q, "
                 f"mock testlarning to‘liq tahlili ochiq.\n\nTo‘lagan bo‘lsangiz, chekni botga yuboring. "
                 f"Savolingiz bo‘lsa, admin yordam beradi.")
        kb = [[{"text": "💳 To‘lovni yakunlash", "url": "https://t.me/uzzehn_bot?start=premium"}]]
    else:
        if step == 1:
            t = (f"{sal}kursni tanladingiz, lekin to‘lov hali yakunlanmagan.\n\n"
                 f"💰 {narx} so‘m. Pastdagi tugmani bossangiz, karta raqami chiqadi: summani o‘tkazib, "
                 f"chekni shu botga yuborasiz. Admin tekshirgach, yopiq guruh havolasi keladi.")
        else:
            t = (f"{sal}kecha kursimizni tanlagan edingiz. Joyingiz hali saqlanib turibdi.\n\n"
                 f"To‘lagan bo‘lsangiz, chekni shu botga yuboring. Savol bo‘lsa, admin bilan gaplashing.")
        kb = [[{"text": "💳 To‘lovni yakunlash", "callback_data": f"pkg:{pkg}"}]]
    kb.append([{"text": "💬 Admin bilan bog‘lanish", "url": "https://t.me/uzzehnadmin1"}])
    return t, {"inline_keyboard": kb}

def yubor(chat, t, kb):
    bnd = "----uzz" + str(int(time.time()))
    parts = []
    for k, v in (("chat_id", str(chat)), ("caption", t), ("parse_mode", "HTML"),
                 ("reply_markup", json.dumps(kb, ensure_ascii=False))):
        parts.append(f'--{bnd}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode())
    parts.append(f'--{bnd}\r\nContent-Disposition: form-data; name="photo"; filename="b.jpg"\r\nContent-Type: image/jpeg\r\n\r\n'.encode()
                 + open(BANNER, "rb").read() + b"\r\n")
    parts.append(f"--{bnd}--\r\n".encode())
    req = urllib.request.Request(f"https://api.telegram.org/bot{TOKEN}/sendPhoto", b"".join(parts),
                                 {"Content-Type": f"multipart/form-data; boundary={bnd}"})
    try:
        r = json.load(urllib.request.urlopen(req, timeout=30)); return bool(r.get("ok")), ""
    except urllib.error.HTTPError as ex:
        return False, ex.read().decode(errors="ignore")[:200]

if __name__ == "__main__":
    rejim = sys.argv[1] if len(sys.argv) > 1 else "--namuna"
    d = sqlite3.connect("file:data/ai_ustoz.db?mode=ro", uri=True)
    rows = nomzodlar(d)
    log = json.load(open(LOG)) if os.path.exists(LOG) else {}
    soat_tk = (dt.datetime.utcnow() + dt.timedelta(hours=5)).hour
    if rejim == "--namuna":
        for r in rows:
            s = bosqich(r[7])
            print(f"#{r[0]} {r[1]} {r[7]:.1f} soat -> bosqich {s} {'(yuborilgan)' if str(s) in log.get(str(r[0]), []) else ''}")
    elif rejim == "--sinov":
        for pkg in ("int_tarix", "bp1:5"):
            for s in (1, 2):
                t, kb = xabar((0, pkg, 119000 if pkg == "int_tarix" else 39000, "", 0, "Javohir", 5, 0), s)
                print(pkg, s, yubor(SINOV_TG, f"🧪 <b>Sinov · {pkg} · {s}-eslatma</b>\n\n{t}", kb))
    elif rejim == "--yubor":
        if not (9 <= soat_tk < 21):
            print("tungi vaqt, yuborilmadi"); sys.exit(0)
        n = 0
        for r in rows:
            s = bosqich(r[7]); k = str(r[0])
            if not s or str(s) in log.get(k, []): continue
            t, kb = xabar(r, s); ok, err = yubor(r[4], t, kb)
            log.setdefault(k, []).append(str(s)); n += 1
            print(k, s, ok, err); time.sleep(0.4)
        json.dump(log, open(LOG, "w")); print("yuborildi:", n)
