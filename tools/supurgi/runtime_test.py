"""Runtime test: Telegram ulanish + test_engine + ma'lum buglar (tarmoq + DB)."""
import asyncio

results = []
def ok(n):  results.append((n, True, "")); print("OK   ", n)
def bad(n, e): results.append((n, False, repr(e))); print("FAIL ", n, "->", repr(e))


async def main():
    from bot.database import init_db, SessionLocal, User, Referral
    from bot.config import settings
    from sqlalchemy import select, func
    await init_db()

    # 1) Telegram ulanish
    from aiogram import Bot
    from aiogram.client.default import DefaultBotProperties
    from aiogram.enums import ParseMode
    try:
        bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
        me = await bot.get_me()
        ok(f"Telegram get_me: @{me.username} (id={me.id})")
        await bot.session.close()
    except Exception as e:
        bad("Telegram get_me", e)

    # 2) test_engine funksiyalari
    from bot.services import test_engine as te
    async with SessionLocal() as s:
        u = (await s.execute(select(User).where(User.tg_user_id == 999999001))).scalar_one_or_none()
        if not u:
            u = User(tg_user_id=999999001, first_name="SmokeTester")
            s.add(u); await s.commit(); await s.refresh(u)

        try: ok(f"check_daily_limit -> {await te.check_daily_limit(s, u)}")
        except Exception as e: bad("check_daily_limit", e)

        t = None
        try:
            t = await te.pick_test(s, u, topic_id=None)
            ok(f"pick_test -> {'test#'+str(t.id) if t else 'None (test bazasi bosh?)'}")
        except Exception as e: bad("pick_test", e)

        if t:
            try:
                isc, xp = await te.record_attempt(s, u, t, t.correct_option_id, 5)
                ok(f"record_attempt -> correct={isc} xp={xp}")
            except Exception as e: bad("record_attempt", e)

        try: await te.get_user_stats(s, u); ok("get_user_stats")
        except Exception as e: bad("get_user_stats", e)

        try:
            lb = await te.get_leaderboard(s, limit=5); ok(f"get_leaderboard -> {len(lb)} rows")
        except Exception as e: bad("get_leaderboard", e)

        try:
            wt = await te.get_weak_topics(s, u); ok(f"get_weak_topics -> {len(wt)}")
        except Exception as e: bad("get_weak_topics", e)

        # 3) Referral leaderboard so'rovi (tuzatilgan: case bilan)
        from sqlalchemy import case
        try:
            rows = (await s.execute(
                select(
                    Referral.referrer_id,
                    func.count().label("total"),
                    func.sum(case((Referral.referred_paid == True, 1), else_=0)).label("paid"),
                ).group_by(Referral.referrer_id).order_by(func.count().desc()).limit(10)
            )).all()
            ok(f"referral ref:leaderboard so'rovi (tuzatilgan) -> {len(rows)} rows")
        except Exception as e:
            bad("referral ref:leaderboard so'rovi", e)

    fails = [r for r in results if not r[1]]
    print("\n=== SUMMARY ===")
    print(f"{len(results)-len(fails)}/{len(results)} OK")
    for n, _, msg in fails:
        print("  FAIL:", n, "->", msg)


if __name__ == "__main__":
    asyncio.run(main())
