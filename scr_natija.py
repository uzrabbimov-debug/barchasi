import asyncio,sys
sys.path.insert(0,"/root/uzzehn")
from datetime import datetime,timedelta
from sqlalchemy import select,func,Integer,text
from bot.database import SessionLocal,User,TestAttempt,Topic
from bot.handlers.ekspert.kunlik_topshiriq import premium_oquvchilar
async def main():
    async with SessionLocal() as s:
        for fan in (5,4):
            oq=await premium_oquvchilar(s,fan); print("===== fan",fan,len(oq))
            for u in oq:
                jt=(await s.execute(select(func.count(TestAttempt.id),func.coalesce(func.sum(func.cast(TestAttempt.is_correct,Integer)),0)).join(Topic,Topic.id==TestAttempt.topic_id).where(TestAttempt.user_id==u.id,Topic.subject_id==fan))).one()
                hf=(await s.execute(select(func.count(TestAttempt.id),func.coalesce(func.sum(func.cast(TestAttempt.is_correct,Integer)),0)).join(Topic,Topic.id==TestAttempt.topic_id).where(TestAttempt.user_id==u.id,Topic.subject_id==fan,TestAttempt.attempted_at>=datetime.utcnow()-timedelta(days=7)))).one()
                mk=(await s.execute(text("select m.name,a.ball,a.max_ball,a.t_ball,a.finished_at from mock_attempts a join mock_tests m on m.id=a.mock_id where a.user_id=:u and m.subject_id=:f and a.finished_at is not null and coalesce(a.is_preview,0)=0 order by a.finished_at desc"),{"u":u.id,"f":fan})).all()
                best=max(mk,key=lambda r:(r[1] or 0)/(r[2] or 100)) if mk else None
                print(f"{u.id}|{(u.first_name or '')[:16]}|@{u.tg_username}|jami {jt[0]} ({round(100*jt[1]/jt[0]) if jt[0] else 0}%)|7kun {hf[0]} ({round(100*hf[1]/hf[0]) if hf[0] else 0}%)|mock {len(mk)}|oxirgi {mk[0][0][-22:]+' '+str(mk[0][1]) if mk else '-'}|eng {best[0][-22:]+' '+str(best[1])+'/'+str(best[2]) if best else '-'}")
asyncio.run(main())
