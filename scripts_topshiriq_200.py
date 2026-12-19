# -*- coding: utf-8 -*-
import asyncio, sys, json
from datetime import datetime, timedelta
from html import escape as _h
sys.path.insert(0, "/root/uzzehn")
from sqlalchemy import select, func, Integer
from bot.database import SessionLocal, User, get_setting, TestAttempt, Topic
from bot.handlers.ekspert.kunlik_topshiriq import premium_oquvchilar, _mention, _bugun, GURUH_PAUZA
from bot.models_topshiriq import KunlikTopshiriq, TopshiriqIjro

FANLAR = [int(x) for x in sys.argv[1].split(",")]
YUBOR = len(sys.argv) > 2 and sys.argv[2] == "yubor"
NOM = {9: "🌍 Geografiya", 5: "🏛 Tarix", 4: "⚡ Fizika"}
UMUMIY = "Bugun kamida 200 ta test — @uzzehn_bot da. Nazariyani o‘qib, keyin testga o‘ting; xato qilgan savolingizning izohini albatta o‘qing."

async def tahlil(s, u, fan):
    boshi = datetime.utcnow() - timedelta(days=21)
    q = (select(Topic.id, Topic.name_uz_lat, Topic.order, func.count(TestAttempt.id),
                func.coalesce(func.sum(func.cast(TestAttempt.is_correct, Integer)), 0))
         .join(Topic, Topic.id == TestAttempt.topic_id)
         .where(TestAttempt.user_id == u.id, Topic.subject_id == fan, TestAttempt.attempted_at >= boshi)
         .group_by(Topic.id))
    rows = (await s.execute(q)).all()
    jami = sum(r[3] for r in rows); togri = sum(r[4] for r in rows)
    zaif = sorted([r for r in rows if r[3] >= 5 and r[4] / r[3] < 0.8], key=lambda r: r[4] / r[3])[:3]
    ishlangan = {r[0] for r in rows if r[3] >= 10}
    from bot.database import Test
    testli = select(Test.topic_id).where(Test.is_published == True).group_by(Test.topic_id).having(func.count(Test.id) >= 20)
    keyingi = (await s.execute(select(Topic.id, Topic.name_uz_lat).where(Topic.subject_id == fan, Topic.id.notin_(ishlangan or {0}),
                               Topic.id.in_(testli)).order_by(Topic.order, Topic.id).limit(3))).all()
    return jami, togri, zaif, keyingi

import re as _re
def mention(u):
    n = u.first_name or ""
    if not n or _re.fullmatch(r"[+\d\s()-]{7,}", n):
        n = ("@" + u.tg_username) if u.tg_username else "O‘quvchi"
    return f'<a href="tg://user?id={u.tg_user_id}">{_h(n)}</a>'

BOT = "https://t.me/uzzehn_bot?start=t"
def L(tid, nom): return f'<a href="{BOT}{tid}">{_h(nom)}</a>'

def reja(jami, togri, zaif, keyingi):
    q = []; tug = []
    if zaif:
        ulush = [70, 50, 40][:len(zaif)]
        for (tid, nom, _, n, t), k in zip(zaif, ulush):
            q.append(f"• {L(tid, nom)} — hozir {round(100*t/n)}% → nazariyani qayta o‘qib, <b>{k} ta</b> test"); tug.append((tid, nom))
        qoldi = 200 - sum(ulush)
        if keyingi:
            q.append(f"• Yangi mavzu: {L(*keyingi[0])} — <b>{qoldi} ta</b> test"); tug.append(tuple(keyingi[0]))
        else:
            q.append(f"• Aralash takrorlash — <b>{qoldi} ta</b> test")
    else:
        ulush = [80, 60, 60][:max(1, len(keyingi))]
        if len(keyingi) < 3 and keyingi: ulush[-1] += 200 - sum(ulush)
        for (tid, nom), k in zip(keyingi, ulush):
            q.append(f"• {L(tid, nom)} — <b>{k} ta</b> test"); tug.append((tid, nom))
        if not keyingi:
            q.append("• Barcha mavzular bo‘yicha aralash takrorlash — <b>200 ta</b> test")
    return q, tug

def matn(u, fan, jami, togri, zaif, keyingi, kun):
    hol = (f"📊 So‘nggi 3 hafta: {jami} ta test, aniqlik {round(100*togri/jami)}%" if jami
           else "📊 So‘nggi 3 haftada botda test ishlamagansiz — bugundan boshlaymiz!")
    rq, tug = reja(jami, togri, zaif, keyingi)
    L = [f"📌 <b>{NOM[fan]} · shaxsiy topshiriq · {kun.strftime('%d.%m')}</b>", f"👤 {mention(u)}", hol, "",
         "🎯 <b>Bugungi reja (kamida 200 ta test):</b>"] + rq + [
         "", "👆 Mavzu nomini yoki pastdagi tugmani bossangiz, bot shu mavzuni ochadi.",
         "Bajarganingizdan keyin «✅ Bajardim» ni bosing."]
    return "\n".join(L), tug

def klaviatura(tug, ijro_id):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    rows = []
    for k, (tid, nom) in enumerate(tug, 1):
        n = nom if len(nom) <= 34 else nom[:32] + "…"
        rows.append([InlineKeyboardButton(text=f"📖 {k}. {n}", url=f"{BOT}{tid}")])
    rows.append([InlineKeyboardButton(text="✅ Bajardim", callback_data=f"kt:ok:{ijro_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)

async def main():
    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    REJIM = sys.argv[2] if len(sys.argv) > 2 else "quruq"
    tok = [l.split("=", 1)[1].strip() for l in open("/root/uzzehn/.env") if l.startswith("BOT_TOKEN=")][0]
    bot = Bot(tok, default=DefaultBotProperties(parse_mode="HTML")) if REJIM != "quruq" else None
    kun = _bugun()
    for fan in FANLAR:
        async with SessionLocal() as s:
            chat = int(await get_setting(s, f"fokus_chat_{fan}"))
            if REJIM == "tahrir":
                kt = (await s.execute(select(KunlikTopshiriq).where(KunlikTopshiriq.subject_id == fan,
                      KunlikTopshiriq.sana == kun.strftime("%Y-%m-%d"), KunlikTopshiriq.maqsad_test == 200)
                      .order_by(KunlikTopshiriq.id.desc()))).scalars().first()
                ijrolar = (await s.execute(select(TopshiriqIjro).where(TopshiriqIjro.topshiriq_id == kt.id))).scalars().all()
                ok = 0
                for i in ijrolar:
                    u = await s.get(User, i.user_id)
                    m, tug = matn(u, fan, *(await tahlil(s, u, fan)), kun)
                    if i.holat == "bajarildi":
                        m += "\n\n✅ <b>Bajarildi</b>"
                    try:
                        await bot.edit_message_text(m, chat_id=chat, message_id=i.msg_id, disable_web_page_preview=True,
                                                    reply_markup=klaviatura(tug, i.id) if i.holat != "bajarildi" else None)
                        ok += 1
                    except Exception as e:
                        print("xato", i.id, str(e)[:80]); ra = getattr(e, "retry_after", None)
                        if ra: await asyncio.sleep(int(ra) + 1)
                    await asyncio.sleep(GURUH_PAUZA)
                print(NOM[fan], "tahrirlandi", ok, "/", len(ijrolar)); continue
            oq = await premium_oquvchilar(s, fan)
            print(f"===== {NOM[fan]} chat={chat} o‘quvchilar={len(oq)}")
            ish = []
            for u in oq:
                j, t, z, k = await tahlil(s, u, fan)
                m, tug = matn(u, fan, j, t, z, k, kun)
                ish.append((u, m, z, tug))
            if REJIM == "quruq":
                for u, m, z, tug in ish[:2]: print(m, tug, "\n---")
                continue
            kt = KunlikTopshiriq(subject_id=fan, author_tg_id=8309493312, matn=UMUMIY, sana=kun.strftime("%Y-%m-%d"), maqsad_test=200)
            s.add(kt); await s.flush()
            ijro = []
            for u, m, z, tug in ish:
                i = TopshiriqIjro(topshiriq_id=kt.id, user_id=u.id, tg_user_id=u.tg_user_id,
                                  shaxsiy=(z[0][1] if z else None), chat_id=chat)
                s.add(i); ijro.append((i, m, tug))
            await s.commit()
            ok = 0
            await bot.send_message(chat, f"📌 <b>{NOM[fan]} — bugungi shaxsiy topshiriqlar</b>\n\nHar biringizga natijangizga qarab alohida reja yozildi. {UMUMIY}")
            await asyncio.sleep(GURUH_PAUZA)
            for i, m, tug in ijro:
                try:
                    r = await bot.send_message(chat, m, disable_web_page_preview=True, reply_markup=klaviatura(tug, i.id))
                    i.msg_id = r.message_id; ok += 1
                except Exception as e:
                    print("xato", i.tg_user_id, e); ra = getattr(e, "retry_after", None)
                    if ra: await asyncio.sleep(int(ra) + 1)
                await asyncio.sleep(GURUH_PAUZA)
            await s.commit()
            print(NOM[fan], "yuborildi", ok, "/", len(ijro))
    if bot: await bot.session.close()

asyncio.run(main())
