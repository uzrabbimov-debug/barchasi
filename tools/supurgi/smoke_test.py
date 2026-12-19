"""Bot smoke-test: import + router registratsiya + DB init + seed (tarmoqsiz).

main.py'dagi ulanish/pollingdan tashqari hamma narsani tekshiradi:
- har bir handler/servis moduli xatosiz import bo'ladimi
- barcha routerlar Dispatcher'ga ulanadimi (decorator/filter xatolari)
- init_db + seed ishlaydimi
"""
import asyncio
import sys
import traceback


async def main():
    errors = []

    # 1) Servis modullari
    print("=== 1. Servis modullari ===")
    for mod in ["bot.services.ai.ai", "bot.services.oquv.test_engine", "bot.services.ai.speaking",
                "bot.services.sotuv.channel_check", "bot.services.kontent.document_extractor",
                "bot.services.kontent.latex_render"]:
        try:
            __import__(mod)
            print(f"  OK  {mod}")
        except Exception as e:
            errors.append((mod, e))
            print(f"  XATO {mod}: {e}")

    # 2) DB init + seed
    print("=== 2. Database init + seed ===")
    try:
        from bot.database import init_db
        await init_db()
        print("  OK  init_db")
        from migrations.seed import run_seed
        await run_seed()
        print("  OK  run_seed")
    except Exception as e:
        errors.append(("db/seed", e))
        print(f"  XATO db/seed: {e}")
        traceback.print_exc()

    # 3) Handler modullari + Dispatcher (main.py ketma-ketligi)
    print("=== 3. Handlerlar + Dispatcher ===")
    try:
        from aiogram import Dispatcher
        from aiogram.fsm.storage.memory import MemoryStorage
        from bot.handlers import (
            common, tests as test_handlers, premium, admin, admin_advanced, ai_handlers,
            mock_test, promocode_admin, promocode_user, certificate_admin, parent,
            karaoke, referral, bulk_import, test_browser, manual_test,
        )
        from bot.middlewares import DatabaseMiddleware, UserMiddleware
        dp = Dispatcher(storage=MemoryStorage())
        dp.update.outer_middleware(DatabaseMiddleware())
        dp.update.outer_middleware(UserMiddleware())
        for r in [parent, referral, karaoke, bulk_import, test_browser, manual_test,
                  admin_advanced, certificate_admin, promocode_admin, promocode_user,
                  common, test_handlers, premium, mock_test, ai_handlers, admin]:
            dp.include_router(r.router)
        print("  OK  16 router ulandi, Dispatcher qurildi")
    except Exception as e:
        errors.append(("dispatcher", e))
        print(f"  XATO dispatcher: {e}")
        traceback.print_exc()

    # 4) Keyboards
    print("=== 4. Keyboards ===")
    try:
        import bot.keyboards as kb
        print("  OK  keyboards")
    except Exception as e:
        errors.append(("keyboards", e))
        print(f"  XATO keyboards: {e}")

    print("\n=== NATIJA ===")
    if errors:
        print(f"❌ {len(errors)} ta xato:")
        for name, e in errors:
            print(f"   - {name}: {type(e).__name__}: {e}")
        sys.exit(1)
    else:
        print("✅ Hammasi import/registratsiyadan o'tdi (tarmoqsiz qism toza)")


if __name__ == "__main__":
    asyncio.run(main())
