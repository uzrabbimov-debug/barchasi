
import asyncio,json,sys,datetime,os
sys.path.insert(0,"/root/uzzehn")
from bot.config import settings
from aiogram import Bot
from aiogram.types import FSInputFile
D="/root/uzzehn/vebinar_eslatma"; CH="@karimovtarixchi"
async def main(k):
    b=Bot(settings.BOT_TOKEN)
    try:
        if k=="test":
            ch=await b.get_chat(CH); m=await b.get_chat_member(CH,(await b.get_me()).id); print(ch.title,m.status); return
        P=json.load(open(D+"/postlar.json")); p=P[k]; done=D+f"/.done_{k}"
        if os.path.exists(done): print("allaqachon",k); return
        await b.send_photo(CH,FSInputFile(D+"/"+p["img"]),caption=p["text"])
        if "poll" in p: await b.send_poll(CH,p["poll"]["q"],p["poll"]["o"],is_anonymous=True)
        open(done,"w").write(str(datetime.datetime.now())); print(datetime.datetime.now(),"yuborildi",k)
    finally: await b.session.close()
asyncio.run(main(sys.argv[1]))
