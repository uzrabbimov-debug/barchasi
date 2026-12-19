"""Botni haqiqiy polling rejimida qisqa ishga tushirib startup'ni tekshirish, keyin test userini tozalash."""
import asyncio
import logging


async def run_bot_briefly():
    from bot.main import main
    try:
        await asyncio.wait_for(main(), timeout=7)
    except asyncio.TimeoutError:
        print("\n>>> LAUNCH OK: bot 7 soniya polling qildi, startup crash YO'Q")
    except Exception as e:
        print(f"\n>>> LAUNCH FAIL: {type(e).__name__}: {e}")
        raise


async def cleanup_test_user():
    from bot.database import SessionLocal, User, TestAttempt
    from sqlalchemy import select, delete
    async with SessionLocal() as s:
        u = (await s.execute(select(User).where(User.tg_user_id == 999999001))).scalar_one_or_none()
        if u:
            await s.execute(delete(TestAttempt).where(TestAttempt.user_id == u.id))
            await s.execute(delete(User).where(User.id == u.id))
            await s.commit()
            print(">>> CLEANUP: test foydalanuvchisi (SmokeTester) bazadan o'chirildi")
        else:
            print(">>> CLEANUP: test foydalanuvchisi topilmadi (toza)")


async def main():
    logging.disable(logging.WARNING)  # log shovqinini kamaytiramiz
    await run_bot_briefly()
    await cleanup_test_user()


if __name__ == "__main__":
    asyncio.run(main())
