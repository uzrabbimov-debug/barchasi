# UZZEHN: bitta ham test yechmagan, 14 kundan beri jim o'quvchilar uchun 3 qadamli qayta faollashtirish.
# Kunlik eslatma (notifier.send_daily_reminders) faqat oxirgi 14 kunda faol bo'lganlarga boradi,
# shuning uchun bu zanjir aynan o'sha eslatma yetmaydigan odamlarni oladi — takror bo'lmaydi.
#
#   1-qadam: daraja testi taklifi          (birinchi yuborish)
#   2-qadam: «bitta savol — 1 daqiqa»       (1-qadamdan 3 kun keyin, hali test yo'q bo'lsa)
#   3-qadam: Bot Premium, birinchi oyi 39 000 (2-qadamdan 4 kun keyin, hali test yo'q bo'lsa)
# Test yechgan yoki botni bloklagan odamga zanjir to'xtaydi.
#
# /root/uzzehn dan venv bilan:
#   venv/bin/python faollashtirish.py --namuna   # kimga nechta xabar ketishini va matnlarni ko'rsatadi
#   venv/bin/python faollashtirish.py --sinov    # 3 ta xabarni faqat adminga (8309493312) yuboradi
#   venv/bin/python faollashtirish.py --yubor    # haqiqiy yuborish; data/faollashtirish_RUXSAT fayli bo'lmasa ishlamaydi
import sqlite3, json, sys, os, re, html, time, urllib.request, urllib.parse, urllib.error
from datetime import datetime, timedelta

os.chdir("/root/uzzehn")
ENV = dict(l.strip().split("=", 1) for l in open(".env") if "=" in l and not l.lstrip().startswith("#"))
TOKEN = ENV.get("BOT_TOKEN", "").strip().strip('"')
ADMIN_TG = 8309493312
LOG = "data/faollashtirish_log.json"
RUXSAT = "data/faollashtirish_RUXSAT"
KUNLIK_CHEK = 400
e = html.escape

db = sqlite3.connect("file:data/ai_ustoz.db?mode=ro", uri=True)
FANLAR = {r[0]: r[1] for r in db.execute("SELECT id, name_uz_lat FROM subjects")}
SAVOLLAR = dict(db.execute("""SELECT tp.subject_id, COUNT(*) FROM tests t JOIN topics tp ON tp.id=t.topic_id
                               WHERE t.is_published=1 GROUP BY tp.subject_id""").fetchall())


def ism(n):
    for w in re.split(r"[\s.,!?|/]+", n or ""):
        w = w.strip("-‘’'ʻʼ")
        if w and "_" not in w and re.fullmatch(r"[A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ‘’'ʻʼ-]{2,20}", w):
            return e(w[:1].upper() + w[1:].lower())
    return ""


def fan(sid):
    return FANLAR.get(sid or 1, "Matematika").split(" (")[0]


def xabar(qadam, name, sid):
    i = ism(name)
    salom = f"👋 {i}, " if i else "👋 Assalomu alaykum! "
    f = e(fan(sid))
    if qadam == 1:
        t = (f"{salom}UZZEHN’da <b>{f}</b> bo‘yicha tayyorgarlikni boshlagan edingiz, "
             "lekin hali bitta ham savol yechilmagan.\n\n"
             "Bugun <b>10 savollik daraja testi</b>ni ishlab ko‘ring: 4 daqiqacha vaqt oladi, bepul.\n\n"
             "Natijada qaysi mavzularni bilishingiz va qayerdan boshlash kerakligi aniq ko‘rinadi.")
        kb = [[{"text": "🎯 Darajamni aniqlash", "callback_data": "placement:start"}]]
    elif qadam == 2:
        n = SAVOLLAR.get(sid or 1, 0)
        soni = f"<b>{n:,}</b> ta savol".replace(",", " ") if n >= 100 else "savollar"
        t = (f"📚 {f} bo‘yicha botda sizni {soni} va ustozlarning video darslari kutyapti.\n\n"
             "Har bir savoldan keyin izoh chiqadi: xato qayerda ekanini darhol ko‘rasiz.\n\n"
             "Bitta savoldan boshlang, bir daqiqa ham ketmaydi 👇")
        kb = [[{"text": "⚡ Bitta savol — 1 daqiqa", "callback_data": "menu:test"}]]
    else:
        t = (f"💎 {f} bo‘yicha jiddiy tayyorlanayotgan bo‘lsangiz, <b>Bot Premium</b> qo‘l keladi: "
             "cheksiz test, mock imtihon va zaif mavzularingiz tahlili.\n\n"
             "Birinchi oyi <b>39 000 so‘m</b>.\n\n"
             "Avval bepul sinab ko‘rmoqchi bo‘lsangiz, bitta test kifoya 👇")
        kb = [[{"text": "⚡ Bepul sinab ko‘rish", "callback_data": "menu:test"}],
              [{"text": "💎 Premium haqida", "url": "https://t.me/uzzehn_bot?start=premium"}]]
    return t, {"inline_keyboard": kb}


def yubor(tg, text, kb):
    d = urllib.parse.urlencode({"chat_id": tg, "text": text, "parse_mode": "HTML",
                                "reply_markup": json.dumps(kb, ensure_ascii=False)}).encode()
    try:
        r = json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", d, timeout=20))
        return "ok" if r.get("ok") else "xato"
    except urllib.error.HTTPError as x:
        body = x.read().decode("utf-8", "ignore")
        if x.code == 403:
            return "blok"
        if x.code == 429:
            m = re.search(r'"retry_after":(\d+)', body)
            time.sleep(int(m.group(1)) + 1 if m else 5)
            return "qayta"
        return "xato"
    except Exception:
        return "xato"


def nomzodlar():
    """Onboarding'dan o'tgan, bepul, bitta ham test yechmagan, 14 kundan beri jim odamlar."""
    return db.execute("""
        SELECT u.id, u.tg_user_id, u.first_name, u.current_subject_id FROM users u
        WHERE u.onboarded=1 AND u.role='free' AND COALESCE(u.reminder_opt_out,0)=0
          AND COALESCE(u.premium_until,'') < datetime('now')
          AND u.last_active_at < datetime('now','-14 day')
          AND NOT EXISTS (SELECT 1 FROM test_attempts t WHERE t.user_id=u.id)
        ORDER BY u.created_at DESC""").fetchall()


def reja(log):
    hozir = datetime.utcnow()
    out = []
    for uid, tg, name, sid in nomzodlar():
        h = log.get(str(uid), {})
        if "blok" in h:
            continue
        if "q1" not in h:
            out.append((1, uid, tg, name, sid))
        elif "q2" not in h and hozir - datetime.fromisoformat(h["q1"]) >= timedelta(days=3):
            out.append((2, uid, tg, name, sid))
        elif "q2" in h and "q3" not in h and hozir - datetime.fromisoformat(h["q2"]) >= timedelta(days=4):
            out.append((3, uid, tg, name, sid))
    return out


def main():
    log = json.load(open(LOG)) if os.path.exists(LOG) else {}
    rj = reja(log)
    mode = sys.argv[1] if len(sys.argv) > 1 else "--namuna"
    if mode == "--namuna":
        print("Bugungi reja:", {q: sum(1 for r in rj if r[0] == q) for q in (1, 2, 3)}, "| jami nomzod:", len(nomzodlar()))
        for q in (1, 2, 3):
            print(f"\n== {q}-qadam (namuna: Tarix) ==\n" + xabar(q, "Javohir", 5)[0])
        return
    if mode == "--sinov":
        for q in (1, 2, 3):
            t, kb = xabar(q, "Javohir", 5)
            print(q, yubor(ADMIN_TG, f"🧪 <i>Sinov · {q}-qadam</i>\n\n" + t, kb))
        return
    if mode == "--yubor":
        if not os.path.exists(RUXSAT):
            sys.exit("Ruxsat fayli yo'q — yuborilmadi (egasining «ha»sini kuting).")
        soat = (datetime.utcnow() + timedelta(hours=5)).hour
        if not (10 <= soat < 20):
            sys.exit("Toshkent vaqti 10:00–20:00 emas — yuborilmadi.")
        stat = {"ok": 0, "blok": 0, "xato": 0}
        for q, uid, tg, name, sid in rj[:KUNLIK_CHEK]:
            t, kb = xabar(q, name, sid)
            r = yubor(tg, t, kb)
            if r == "qayta":
                r = yubor(tg, t, kb)
            h = log.setdefault(str(uid), {})
            if r == "ok":
                h[f"q{q}"] = datetime.utcnow().isoformat()
            elif r == "blok":
                h["blok"] = datetime.utcnow().isoformat()
            stat[r if r in stat else "xato"] += 1
            if (stat["ok"] + stat["blok"]) % 20 == 0:
                json.dump(log, open(LOG, "w"))
            time.sleep(0.08)
        json.dump(log, open(LOG, "w"))
        print(datetime.now().isoformat(timespec="minutes"), stat)


if __name__ == "__main__":
    main()
