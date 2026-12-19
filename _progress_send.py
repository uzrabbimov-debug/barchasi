
import asyncio, json, sys
from datetime import datetime
from html import escape as _h
sys.path.insert(0,'.')
EXCL={293625540}
def kun(iso): return datetime.fromisoformat(iso)
def vaqt(s):
    h,m=divmod(int(s)//60,60); return (f"{h} soat " if h else "")+f"{m} daqiqa"
def matn(r, fan):
    hozir=datetime.utcnow()
    st=kun(r['start']); kunlar=(hozir-st).days
    ism=_h(r['ism'])
    q=[f"📈 <a href=\"tg://user?id={r['tg']}\">{ism}</a> — kursdagi yo'lingiz", "",
       f"📅 Kursga qo'shilgan: <b>{st.strftime('%d.%m.%Y')}</b> ({kunlar} kun)"]
    if r['n']:
        q.append(f"🧮 Ishlangan testlar: <b>{r['n']:,}</b> ta · aniqlik <b>{r['acc']}%</b>".replace(',', ' '))
        if r['acc1'] is not None and r['acc2'] is not None:
            farq=r['acc2']-r['acc1']
            q.append(f"📊 O'sish: boshida <b>{r['acc1']}%</b> → hozir <b>{r['acc2']}%</b> ({'+' if farq>=0 else ''}{farq}%)")
        if r['vaqt']>=60: q.append(f"⏱ Botda ishlagan vaqt: <b>{vaqt(r['vaqt'])}</b>")
        if r['mast']: q.append(f"✅ O'zlashtirilgan mavzular: <b>{r['mast']}</b> ta")
        q.append(f"🔥 So'nggi 7 kun: <b>{r['week']}</b> ta test")
    else:
        q.append("🧮 Hali botda test ishlanmagan")
    if r['end']:
        e=kun(r['end']); qoldi=(e-hozir).days
        q.append(f"💳 Premium muddati: <b>{e.strftime('%d.%m.%Y')}</b> gacha ({qoldi} kun qoldi)")
    q.append("")
    if not r['n']:
        q.append("👉 Bugundan boshlaylik: @uzzehn_bot → «📚 O'rganish» → birinchi mavzu, 20 ta test. Birinchi qadam eng muhimi!")
    elif r['acc1'] is not None and r['acc2'] is not None and r['acc2']-r['acc1']>=5:
        q.append("👏 Zo'r o'sish! Shu sur'atda davom eting — natija albatta bo'ladi 💪")
        if r['week']==0: q.append("⏳ Faqat so'nggi haftada test ishlanmadi — bugundan qaytaylik, sur'atni yo'qotmaylik.")
    elif r['acc1'] is not None and r['acc2'] is not None and r['acc2']-r['acc1']<=-5:
        q.append("🧭 Aniqlik biroz tushdi. Shoshilmasdan ishlang, xato qilgan mavzuni nazariyadan qayta o'qib, keyin testga qayting.")
    elif r['week']==0:
        q.append("⏳ So'nggi haftada test ishlanmadi — bugundan qaytaylik: kuniga kamida 100 ta test.")
    elif r['week']<300:
        q.append(f"🎯 Maqsad — kuniga 100+ test. Shu hafta {r['week']} ta, yana ozgina tezlashamiz!")
    else:
        q.append("🔥 Ajoyib faollik! Shunday davom eting.")
    if r['end'] and (kun(r['end'])-datetime.utcnow()).days<=10:
        q.append("⚠️ Premium tez orada tugaydi — uzaytirish uchun @uzzehnadmin1 ga yozing.")
    return "\n".join(q)
async def main():
    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from bot.config import settings
    data=json.load(open('/root/uzzehn_stage/_progress.json'))
    if sys.argv[1]=='preview':
        for fan,v in data.items():
            for r in v['rows'][:2]: print(fan, '\n'+matn(r,fan)+'\n-----')
        return
    bot=Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode='HTML'))
    ok=0
    for fan,v in data.items():
        chat=int(v['chat'])
        await bot.send_message(chat, "📊 <b>Har bir o'quvchining kursdagi natijasi</b>\n\nQuyida har biringiz uchun alohida: qachon qo'shilgansiz, nechta test ishlagansiz, qanchalik o'sgansiz va premium muddatingiz. O'zingiznikini toping 👇", disable_notification=True)
        await asyncio.sleep(3.2)
        for r in v['rows']:
            if r['tg'] in EXCL: continue
            try:
                await bot.send_message(chat, matn(r,fan), disable_notification=True, disable_web_page_preview=True); ok+=1
            except Exception as e:
                print('ERR',r['tg'],e); ra=getattr(e,'retry_after',None)
                if ra: await asyncio.sleep(ra+1)
            await asyncio.sleep(3.2)
        print('fan',fan,'done',flush=True)
    print('OK',ok); await bot.session.close()
asyncio.run(main())
