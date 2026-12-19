
import asyncio, sys, json
from datetime import datetime, timedelta
from html import escape as _h
sys.path.insert(0,'.')
MODE=sys.argv[1]
async def main():
    from bot.database import SessionLocal, User, TestAttempt, Topic, get_setting
    from bot.models_sotuv import UserSubjectSubscription, Sale
    from bot.handlers.ekspert.kunlik_topshiriq import premium_oquvchilar
    from sqlalchemy import select, func, Integer
    try:
        from bot.database import UserTopicProgress
    except Exception:
        UserTopicProgress=None
    hozir=datetime.utcnow()
    out={}
    async with SessionLocal() as s:
        for fan in (5,4,9,1):
            chat=await get_setting(s,f"fokus_chat_{fan}")
            if not chat: continue
            rows=[]
            for u in await premium_oquvchilar(s,fan):
                sub=(await s.execute(select(UserSubjectSubscription).where(UserSubjectSubscription.user_id==u.id, UserSubjectSubscription.subject_id==fan).order_by(UserSubjectSubscription.starts_at))).scalars().all()
                sale=(await s.execute(select(func.min(Sale.created_at)).where(Sale.user_id==u.id, Sale.subject_id==fan))).scalar()
                base=select(TestAttempt.attempted_at, TestAttempt.is_correct, TestAttempt.time_seconds).join(Topic,Topic.id==TestAttempt.topic_id).where(TestAttempt.user_id==u.id, Topic.subject_id==fan)
                att=(await s.execute(base.order_by(TestAttempt.attempted_at))).all()
                boshlar=[x for x in [sale]+[x.starts_at for x in sub if x.source!='legacy_premium'] if x]
                if not boshlar and att: boshlar=[att[0][0]]
                if not boshlar: boshlar=[getattr(u,'created_at',None) or hozir]
                start=min(boshlar)
                att=[a for a in att if a[0]>=start-timedelta(days=1)]
                n=len(att); tog=sum(1 for a in att if a[1]); vaqt=sum((a[2] or 0) for a in att if (a[2] or 0)<600)
                first=att[:50]; last=[a for a in att if a[0]>=hozir-timedelta(days=7)]
                acc1=round(100*sum(1 for a in first if a[1])/len(first)) if len(first)>=15 else None
                lastacc=[a for a in att[-50:]]
                acc2=round(100*sum(1 for a in lastacc if a[1])/len(lastacc)) if len(lastacc)>=15 and n>=65 else None
                mast=0
                if UserTopicProgress is not None:
                    mast=(await s.execute(select(func.count()).select_from(UserTopicProgress).join(Topic,Topic.id==UserTopicProgress.topic_id).where(UserTopicProgress.user_id==u.id, UserTopicProgress.mastered==True, Topic.subject_id==fan))).scalar() or 0
                ends=[x.ends_at for x in sub if x.status=='active' and x.ends_at and x.ends_at>hozir]
                if u.premium_until and u.premium_until>hozir: ends.append(u.premium_until)
                end=max(ends) if ends else None
                rows.append(dict(tg=u.tg_user_id, ism=u.first_name or (u.tg_username or str(u.tg_user_id)), start=start.isoformat(), n=n, acc=round(100*tog/n) if n else None,
                    acc1=acc1, acc2=acc2, vaqt=vaqt, mast=mast, week=len(last), end=end.isoformat() if end else None))
            out[fan]=dict(chat=chat, rows=rows)
    json.dump(out,open('/root/uzzehn_stage/_progress.json','w'),ensure_ascii=False)
    for fan,v in out.items():
        print(fan, v['chat'], len(v['rows']))
        for r in v['rows'][:4]: print('  ',r)
asyncio.run(main())
