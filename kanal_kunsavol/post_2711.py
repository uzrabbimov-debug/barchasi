
import asyncio,sys,json
sys.path.insert(0,"/root/uzzehn")
from bot.config import settings
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.types import FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
KANAL="@uzzehnmilliysertifikat"
CAP=("📜 <b>Kun savoli · Tarix</b>\n\n"
"Bugun qiyin savol: mo‘g‘ullar yurishi voqealarini to‘g‘ri tartibga qo‘ya olasizmi?\n\n"
"Javobni pastdagi so‘rovnomada belgilang, nega aynan shu tartibda ekanini izohga yozing. "
"Eng aniq tushuntirgan javobni ertangi kun savoli bilan birga nomi bilan chiqaramiz.\n\n"
"✍️ Savollar bo‘yicha: @uzzehnadmin1")
Q=("Voqealarni xronologik tartibda joylang:\n1 — O‘tror voqeasi\n2 — Temuchin «Chingizxon» deb e’lon qilindi\n"
"3 — Samarqand mo‘g‘ullar qo‘liga o‘tdi\n4 — Jaloliddinning Sind bo‘yidagi jangi")
OPT=["2 → 1 → 3 → 4","1 → 2 → 3 → 4","2 → 3 → 1 → 4","1 → 2 → 4 → 3"]
EXP="1206 — Chingizxon, 1218 — O‘tror, 1220 — Samarqand, 1221 — Sind bo‘yidagi jang."
KB=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="▶️ Shu mavzu bo‘yicha savollar davom etadi",url="https://t.me/uzzehn_bot?start=mavzu_444_kanal")]])
async def m():
    b=Bot(settings.BOT_TOKEN,default=DefaultBotProperties(parse_mode="HTML"))
    p=await b.send_photo(KANAL,FSInputFile("/root/uzzehn/kanal_kunsavol/ks_2711.jpg"),caption=CAP)
    q=await b.send_poll(KANAL,Q,OPT,type="quiz",correct_option_id=0,explanation=EXP,is_anonymous=True,reply_markup=KB)
    json.dump({"photo":p.message_id,"poll":q.message_id,"poll_id":q.poll.id},open("/root/uzzehn/kanal_kunsavol/post_2711.json","w"))
    print("ok",p.message_id,q.message_id)
    await b.session.close()
asyncio.run(m())

