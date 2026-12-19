"""1 kunlik bepul Premium: birinchi testini ishlagan YANGI o'quvchiga 24 soat (12.12.2026).
Shart: 12.12.2026 dan keyin kelgan, kamida 3 ta savolga javob bergan, hech qachon Premium
bo'lmagan, oddiy o'quvchi. Har kimga bir marta (`sinov_premium` jadvali).
Tizim taymeri: uzzehn-sinov.timer (har 15 daqiqa, 09:00–22:00 Toshkent).
"""
import json, sqlite3, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta

DB = "/root/uzzehn/data/ai_ustoz.db"
BOSHLANISH = "2026-12-12 05:00:00"     # 12.12.2026 10:00 Toshkent (UTC)
MIN_JAVOB = 3
XODIM = ("admin", "video", "mutaxassis", "expert", "bosh_admin", "super_admin")

def env():
    e = {}
    for l in open("/root/uzzehn/.env", encoding="utf-8"):
        l = l.strip()
        if "=" in l and not l.startswith("#"):
            k, v = l.split("=", 1); e[k.strip()] = v.strip().strip('"').strip("'")
    return e

API = "https://api.telegram.org/bot" + env()["BOT_TOKEN"] + "/"

def call(m, **p):
    d = urllib.parse.urlencode({k: (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v) for k, v in p.items()}).encode()
    try:
        return json.load(urllib.request.urlopen(API + m, d, timeout=30))
    except Exception as e:
        return {"ok": False, "description": str(e)}

def main(dry=False):
    soat = (datetime.utcnow() + timedelta(hours=5)).hour
    if not dry and not (9 <= soat < 22):
        return
    db = sqlite3.connect(DB, timeout=30)
    db.execute("CREATE TABLE IF NOT EXISTS sinov_premium (user_id INTEGER PRIMARY KEY, given_at TEXT)")
    db.commit()
    rows = db.execute(f"""
      SELECT u.id, u.tg_user_id, u.first_name FROM users u
      WHERE u.created_at >= ? AND u.premium_until IS NULL
        AND coalesce(u.role,'free') NOT IN ({','.join('?' * len(XODIM))})
        AND NOT EXISTS (SELECT 1 FROM sinov_premium s WHERE s.user_id=u.id)
        AND (SELECT count(*) FROM test_attempts a WHERE a.user_id=u.id) >= ?
      LIMIT 50""", (BOSHLANISH, *XODIM, MIN_JAVOB)).fetchall()
    n = 0
    for uid, tg, ism in rows:
        if dry:
            print("nomzod", uid); continue
        tugash = datetime.utcnow() + timedelta(hours=24)
        cur = db.execute("UPDATE users SET premium_until=? WHERE id=? AND premium_until IS NULL",
                         (tugash.strftime("%Y-%m-%d %H:%M:%S.%f"), uid))
        db.execute("INSERT OR IGNORE INTO sinov_premium(user_id, given_at) VALUES (?, ?)", (uid, datetime.utcnow().isoformat()))
        db.commit()
        if cur.rowcount != 1:
            continue
        mahalliy = (tugash + timedelta(hours=5)).strftime("%H:%M")
        matn = ("🎁 <b>Birinchi testingiz uchun sovg‘a — 24 soat Premium!</b>\n\n"
                f"Ertaga soat {mahalliy} gacha sizga ochiq: cheksiz testlar, AI Tutor, Mock test "
                "va boshqa Premium imkoniyatlar.\n\nVaqtdan unumli foydalaning 👇")
        call("sendMessage", chat_id=tg, text=matn, parse_mode="HTML",
             reply_markup={"inline_keyboard": [[{"text": "⚡ Testni davom ettirish", "callback_data": "menu:test"}]]})
        n += 1
        time.sleep(0.1)
    if n:
        print("berildi", n)

if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
