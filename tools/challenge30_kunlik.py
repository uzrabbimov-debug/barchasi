"""30 kunlik challenge: har kuni 08:00 (Toshkent) kunlik vazifani yuboradi.
Tizim taymeri: uzzehn-ch30.timer. Bot API to'g'ridan-to'g'ri, bot jarayoniga tegmaydi.
"""
import json, sqlite3, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta

DB = "/root/uzzehn/data/ai_ustoz.db"
LOG = "/root/uzzehn/data/challenge30_yuborildi.log"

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
    except urllib.error.HTTPError as e:
        try: return json.loads(e.read().decode())
        except Exception: return {"ok": False, "description": str(e)}
    except Exception as e:
        return {"ok": False, "description": str(e)}

KUNLAR = {
 2: ("Xatolar xaritasi", "Kechagi diagnostikadagi xatolarni mavzular bo‘yicha yozib chiqing: qaysi mavzuda nechta xato. Keyin eng ko‘p xato qilingan mavzudan 10 ta test ishlang."),
 3: ("3 ta nishon", "Xatolar xaritasidan eng zaif 3 ta mavzuni tanlab, yozib qo‘ying — keyingi kunlar shu uchtasiga qaratiladi. Bugun 1-nishondan 10 ta test."),
 4: ("25 daqiqa", "Telefonni boshqa xonaga qo‘ying va 1-nishon mavzusini 25 daqiqa o‘qing. Keyin shu mavzudan 10 ta test ishlab, to‘g‘ri javoblar sonini yozing."),
 5: ("Miya qanday o‘chiradi", "Kechagi mavzuni javoblarga qaramay qayta yeching — 10 ta test. Natijani kechagisi bilan solishtiring: takrorlanmagan bilim tez unutiladi."),
 6: ("Uyqu — yashirin yarmi", "Bugun kamida 7 soat uxlang. Ertalab kechagi mavzudan 10 ta test ishlang — uyqudan keyin xotira qanday ishlashini ko‘rasiz."),
 7: ("Birinchi hisob-kitob · NAZORAT 1", "Diagnostik testni qayta ishlang va natijani 1-kundagi raqam bilan solishtiring. Farq kichik bo‘lsa ham yozib qo‘ying."),
 8: ("Xatoning 3 turi", "Bugungi xatolaringizni uchga ajrating: bilmadim, chalg‘idim, shoshildim. Har turdan nechta bo‘lganini yozing — har biriga boshqa davo kerak. 15 ta test."),
 9: ("Vaqt o‘g‘rilari", "Telefon sozlamalaridan «Ekran vaqti»ni oching va raqamni yozing. Undan 30 daqiqani bugun o‘qishga ko‘chiring: 15 ta test."),
 10: ("Tez va to‘g‘ri", "20 ta testni vaqt bilan yeching. Umumiy vaqtni va bitta savolga o‘rtacha qancha ketganini yozing."),
 11: ("Do‘stga tushuntir", "Bugungi mavzuni do‘stingizga bir daqiqalik ovozli xabarda tushuntiring. Qayerda qoqilsangiz — o‘sha joyni qayta o‘qing va 10 ta test ishlang."),
 12: ("Imtihon anatomiyasi", "O‘z faningiz bo‘yicha Milliy sertifikat imtihoni qanday bo‘limlardan iboratligini rasmiy manbadan ko‘rib, yozib chiqing. Eng qiyin bo‘limni belgilang."),
 13: ("Qiyin savoldan qochma", "Bugun ataylab qiyin mavzudan 5 ta test oling. Ikkitasini yechsangiz ham — bu bugungi g‘alaba."),
 14: ("Yarim yo‘l · NAZORAT 2", "Diagnostik testni qayta ishlang. Uchta raqamni yozing: 1-kun, 7-kun va bugun. Chiziq tepaga qarasa — tizim ishlayapti."),
 15: ("Motivatsiya tugaganda", "O‘qigingiz kelmayaptimi? Normal. Bugun «minimal kun»: atigi 10 daqiqa va 5 ta test. Asosiysi — zanjirni uzmaslik."),
 16: ("Takrorlash jadvali", "Keyingi 7 kun uchun takrorlash jadvalini tuzing: har kuni qaysi eski mavzuga 10 daqiqa qaytasiz. Bugun birinchisidan 10 ta test."),
 17: ("Ustozga savol", "Tushunmay yurgan bitta savolingizni yozing va fan kanalidagi ustozga yuboring. Javobni kutguncha 10 ta test ishlang."),
 18: ("Bitta qoida — uchta misol", "Bugungi mavzudagi bitta qoida yoki sanaga o‘zingiz uchta misol yozing — o‘z misolingiz eng mustahkam eslab qolinadi. 10 ta test."),
 19: ("Imtihon kuni simulyatsiyasi", "Ertalab, imtihon soatida 30 ta testni ketma-ket yeching — telefonga ham, kitobga ham qaramasdan."),
 20: ("Stress va nafas", "Testdan oldin bir daqiqa sekin nafas oling: 4 soniya olish, 4 soniya ushlab turish, 6 soniya chiqarish. Keyin 10 ta test."),
 21: ("Uchinchi o‘lchov · NAZORAT 3", "Diagnostik testni qayta ishlang va natijani chizig‘ingizga qo‘shing: 1, 7, 14-kunlar va bugun."),
 22: ("Kuchli tomonlar", "Bugun faqat yaxshi biladigan mavzularingizdan 15 ta test. Imtihonda bu ballarni qo‘ldan bermaslik kerak."),
 23: ("Tuzoq savollar", "Oldin xato qilgan savollaringizga qayting: nega noto‘g‘ri variant to‘g‘riga o‘xshab ko‘ringanini yozing. 10 ta test."),
 24: ("Ota-onaga hisobot", "Raqamlaringiz chizig‘ini ota-onangizga ko‘rsating va 30-kungacha nima qilishingizni aytib bering. 10 ta test."),
 25: ("Oxirgi zaif mavzu", "3-kunda tanlagan nishonlardan eng qiyinini bugun 30 ta test bilan yoping."),
 26: ("Javob varag‘i", "Imtihondagi javob varag‘i qanday to‘ldirilishini rasmiy namunadan ko‘rib chiqing — imtihon kuni bunga vaqt ketmasin. 10 ta test."),
 27: ("Tinch kun", "Bugun eng muhim vazifa — dam olish. 15 daqiqa yengil takrorlash va 8 soat uyqu."),
 28: ("Final oldidan", "Ertangi final uchun ro‘yxat tuzing: qaysi soatda, qayerda, nima bilan ishlaysiz. 15 ta test."),
 29: ("Kechagi o‘zingizga xat", "1-kundagi o‘zingizga 3 gapli xat yozing: nima o‘zgardi, nimani o‘rgandingiz. Ertaga — final."),
 30: ("Final", "Diagnostik testni oxirgi marta ishlang va natijani 1-kundagi raqam bilan solishtiring. Farq qanday bo‘lmasin — bu 30 kunlik mehnatingizning haqiqiy raqami."),
}
NAZORAT = {7, 14, 21, 30}

def kb(kun):
    if kun in NAZORAT:
        b = [{"text": "🎯 Diagnostik test (10 savol)", "callback_data": "placement:start"}]
    else:
        b = [{"text": "⚡ Bugungi mashq", "callback_data": "menu:test"}]
    return {"inline_keyboard": [b, [{"text": "⏹ To‘xtatish", "callback_data": "ch30:stop"}]]}

def main(dry=False):
    db = sqlite3.connect(DB, timeout=30)
    db.execute("CREATE TABLE IF NOT EXISTS challenge30 (tg_user_id INTEGER PRIMARY KEY, user_id INTEGER, started_at TEXT, last_day INTEGER DEFAULT 1, stopped INTEGER DEFAULT 0)")
    db.commit()
    bugun = (datetime.utcnow() + timedelta(hours=5)).date()
    rows = db.execute("SELECT c.tg_user_id, c.started_at, c.last_day, coalesce(u.streak_days,0) FROM challenge30 c LEFT JOIN users u ON u.id=c.user_id WHERE c.stopped=0").fetchall()
    st = {"ok": 0, "xato": 0, "otkazildi": 0}
    for tg, start, last, streak in rows:
        try:
            kun = (bugun - (datetime.fromisoformat(start) + timedelta(hours=5)).date()).days + 1
        except Exception:
            st["otkazildi"] += 1; continue
        if kun < 2 or kun > 30 or (last or 1) >= kun:
            st["otkazildi"] += 1; continue
        nom, vazifa = KUNLAR[kun]
        matn = f"🎯 <b>{kun:02d}/30 · {nom}</b>\n\n{vazifa}"
        if streak and streak > 1:
            matn += f"\n\n🔥 Seriyangiz: {streak} kun — uzmang!"
        if dry:
            print(tg, kun, nom); continue
        r = call("sendMessage", chat_id=tg, text=matn, parse_mode="HTML", reply_markup=kb(kun))
        if r.get("ok"):
            st["ok"] += 1
        else:
            st["xato"] += 1
            d = str(r.get("description", ""))
            if "retry after" in d:
                time.sleep(int(r.get("parameters", {}).get("retry_after", 5)) + 1)
            if "blocked" in d or "deactivated" in d:
                db.execute("UPDATE challenge30 SET stopped=1 WHERE tg_user_id=?", (tg,))
        db.execute("UPDATE challenge30 SET last_day=? WHERE tg_user_id=?", (kun, tg))
        db.commit()
        with open(LOG, "a") as f:
            f.write(f"{datetime.utcnow().isoformat()} {tg} {kun} {r.get('ok')}\n")
        time.sleep(0.07)
    print(json.dumps(st))

if __name__ == "__main__":
    main(dry="--dry" in sys.argv)
