import sys, json, html, urllib.request, urllib.parse
sys.path.insert(0, "/root/uzzehn")
import os; os.chdir("/root/uzzehn")
from bot.handlers.sotuv.qollanma import katalog
ENV = dict(l.strip().split("=", 1) for l in open(".env") if "=" in l and not l.lstrip().startswith("#"))
TOKEN = ENV.get("BOT_TOKEN", "").strip().strip('"')
karta = (katalog().get("karta") or "").strip()
k_raqam, _, k_egasi = karta.partition(" — ")
t = ("🧪 <b>Sinov · yangi to‘lov ekrani (kurs/intensiv tugmasi bosilganda)</b>\n\n"
     "📦 <b>Tarix intensiv — 29-dekabr imtihonigacha</b>\n\n💰 Narxi: <b>119 000 so'm</b>\n📅 Muddati: <b>14 kun</b>\n\n"
     f"💳 Karta: <code>{html.escape(k_raqam.strip())}</code>\n" + (f"👤 {html.escape(k_egasi.strip())}\n" if k_egasi.strip() else "")
     + "<i>(raqam ustiga bossangiz, nusxa olinadi)</i>\n\n1️⃣ Shu summani kartaga o'tkazing\n"
     "2️⃣ Chekni (skrinshot yoki PDF) <b>shu chatga</b> yuboring\n\nAdmin chekni tekshirgach, kurs ochiladi va yopiq guruh havolasi shu yerga keladi.")
kb = {"inline_keyboard": [[{"text": "💬 Adminga yozish (@uzzehnadmin1)", "url": "https://t.me/uzzehnadmin1"}], [{"text": "⬅️ Tariflar", "callback_data": "premium:plans"}]]}
d = urllib.parse.urlencode({"chat_id": 8309493312, "text": t, "parse_mode": "HTML", "reply_markup": json.dumps(kb, ensure_ascii=False)}).encode()
print(json.load(urllib.request.urlopen(f"https://api.telegram.org/bot{TOKEN}/sendMessage", d, timeout=20)).get("ok"))
