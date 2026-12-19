
import asyncio,sys,json
sys.path.insert(0,"/root/uzzehn")
from bot.config import settings
from aiogram import Bot
CH="@karimovtarixchi"
async def m():
    b=Bot(settings.BOT_TOKEN)
    try:
        r=await b.send_message(CH,"⏰ Diqqat, vaqt o‘zgardi!\n\nBugungi bepul tarix vebinari soat 20:00 da emas, 19:00 da boshlanadi.\nYouTube havolasi shu kanalda chiqadi — bir soatdan keyin ko‘rishamiz 🔔\n#vebinar #tarix")
        print("e'lon",r.message_id)
        P=json.load(open("/root/uzzehn/vebinar_eslatma/postlar.json"))
        for mid,k in ((1839,"1300"),(1840,"1500"),(1842,"1700")):
            try: await b.edit_message_caption(chat_id=CH,message_id=mid,caption=P[k]["text"].replace("20:00","19:00")); print("tahrir",mid)
            except Exception as ex: print("xato",mid,ex)
    finally: await b.session.close()
asyncio.run(m())
