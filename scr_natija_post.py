import asyncio,sys,json,urllib.request,re
sys.path.insert(0,"/root/uzzehn")
from datetime import datetime,timedelta
from html import escape as H
from sqlalchemy import select,func,Integer,text
from bot.database import SessionLocal,TestAttempt,Topic,get_setting
from bot.handlers.ekspert.kunlik_topshiriq import premium_oquvchilar
YUBOR=len(sys.argv)>1 and sys.argv[1]=="yubor"
tok=[l.split("=",1)[1].strip() for l in open("/root/uzzehn/.env") if l.startswith("BOT_TOKEN=")][0]
def api(m,**p):
    r=urllib.request.Request(f"https://api.telegram.org/bot{tok}/{m}",data=json.dumps(p).encode(),headers={"Content-Type":"application/json"})
    return json.load(urllib.request.urlopen(r,timeout=20))
def ism(u):
    n=u.first_name or ""
    if not n or re.fullmatch(r"[+\d\s()-]{7,}",n): n=("@"+u.tg_username) if u.tg_username else "O‘quvchi"
    return f'<a href="tg://user?id={u.tg_user_id}">{H(n)}</a>'
def b(x): return f"{x:g}".replace(".",",")
SERT={5:"🎓 <b>Milliy sertifikat topshirganmisiz?</b> Sertifikatingiz rasmini (yoki ball va darajangizni) shu guruhga yuboring — eng yaxshi natijalarni kanalda e’tirof etamiz 🏆",
      4:"🎓 <b>29–30-sentabrdagi Milliy sertifikat natijangiz chiqdimi?</b> Sertifikatingiz rasmini (yoki ball va darajangizni) shu guruhga yuboring — natijangizga qarab keyingi rejani birga tuzamiz 🏆"}
NOM={5:"🏛 TARIX",4:"⚡ FIZIKA"}
async def main():
    async with SessionLocal() as s:
        for fan in (5,4):
            chat=int(await get_setting(s,f"fokus_chat_{fan}"))
            Q=[]
            for u in await premium_oquvchilar(s,fan):
                hf=(await s.execute(select(func.count(TestAttempt.id),func.coalesce(func.sum(func.cast(TestAttempt.is_correct,Integer)),0)).join(Topic,Topic.id==TestAttempt.topic_id).where(TestAttempt.user_id==u.id,Topic.subject_id==fan,TestAttempt.attempted_at>=datetime.utcnow()-timedelta(days=7)))).one()
                mk=(await s.execute(text("select a.ball,a.max_ball,a.finished_at from mock_attempts a join mock_tests m on m.id=a.mock_id where a.user_id=:u and m.subject_id=:f and a.finished_at is not null and coalesce(a.is_preview,0)=0 and a.ball>0 order by a.finished_at desc"),{"u":u.id,"f":fan})).all()
                best=max(mk,key=lambda r:r[0]/(r[1] or 100)) if mk else None
                Q.append((u,hf[0],hf[1],mk[0] if mk else None,best))
            Q.sort(key=lambda q:(-(q[4][0]/(q[4][1] or 100)) if q[4] else 1, -q[1]))
            L=[f"🏆 <b>{NOM[fan]} · ENG YANGI VA ENG YUQORI NATIJALAR</b>","<i>So‘nggi 7 kun testlari va mock imtihondagi eng yaxshi natija</i>",""]
            for k,(u,n,t,last,best) in enumerate(Q,1):
                q=f"{k}. {ism(u)} — "
                q+=f"7 kunda <b>{n}</b> ta test ({round(100*t/n)}%)" if n else "7 kunda test yo‘q ⚠️"
                if best: q+=f" · eng yuqori mock: <b>{b(best[0])}/{b(best[1])}</b>"
                if last and last is not best: q+=f" · oxirgisi: {b(last[0])}"
                L.append(q)
            L+=["","👏 Yuqoridagilarga — barakalla! Testsiz o‘tgan kunlar ⚠️ bilan belgilangan: bugundan qaytamiz, kamida 200 ta test.","",SERT[fan]]
            msgs=[]; cur=""
            for line in L:
                if len(cur)+len(line)>3800: msgs.append(cur); cur=""
                cur+=line+"\n"
            msgs.append(cur)
            if not YUBOR:
                print(chat, len(msgs)); print(msgs[0][:1500]); continue
            for m in msgs:
                r=api("sendMessage",chat_id=chat,text=m,parse_mode="HTML",disable_web_page_preview=True); print(fan,r.get("ok"),r.get("result",{}).get("message_id"))
asyncio.run(main())
