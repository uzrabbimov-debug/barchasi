import asyncio
import logging

from aiogram.types import ErrorEvent
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import settings
from bot.database import init_db
from bot.middlewares import TakroriyBosishMiddleware
from bot.middlewares import (CallbackXatoMiddleware, DatabaseMiddleware,
                             ThrottleMiddleware, UserMiddleware)

# Handlerlar mavzu papkalarida. Router ULANISH TARTIBI pastda —
# aiogram'da birinchi mos router yutadi, shuning uchun bu ro'yxatning
# tartibi emas, `include_router` ketma-ketligi hal qiluvchi.
from bot.handlers.admin import (admin, admin_advanced, admin_grant,
                                baza_excel,
                                admin_menyu, admin_panel, admin_video, videodars_admin,
                                bulk_import, certificate_admin, course_admin,
                                kontent_matritsa, matritsa_admin, rol_panel,
                                sotuv_admin)
from bot.handlers.ekspert import (expert_admin, expert_flow, expert_panel,
                                  mutaxassis_panel, ustoz)
from bot.handlers.mock import mock_test
from bot.handlers.oquv import (journey, karaoke, manual_test, mavzu_tahrir,
                               mavzu_ustozi, mistakes, oqish, placement,
                               tahlil)
from bot.handlers.oquv import tests as test_handlers
from bot.handlers.sotuv import (parent, premium, promocode_admin,
                                promocode_user, referral, sotuv,
                                sotuv_panel)
from bot.handlers.umumiy import (ai_handlers, common, oxirgi_chora, rejim,
                                 test_browser, test_tekshir)


async def global_error_handler(event: ErrorEvent):
    """Xatolarni log qiladi — bot qulamasin.

    Imzo aiogram 3 niki: dispatcher faqat `ErrorEvent` beradi. Ilgari bu
    yerda aiogram 2 imzosi (`event, exception`) turardi va ushlagichning
    O'ZI TypeError bilan yiqilardi — ya'ni «crash bo'lmasin» degan himoya
    umuman ishlamagan.
    """
    logging.error("Update error: %s", event.exception, exc_info=event.exception)
    return True


_MOLIYA_TASKS: list = []


async def on_startup(bot: Bot):
    me = await bot.get_me()
    logging.info(f"Bot started: @{me.username}")
    # 💰 Moliya: bot sotuvlarini har 10 daqiqada moliya.db ga sinxronlaydi
    import asyncio as _aio
    from bot.handlers.admin import moliya_bot as _mb
    _MOLIYA_TASKS.append(_aio.create_task(_mb.sinxron_loop()))
    # Bot commands
    from aiogram.types import BotCommand, BotCommandScopeChat
    commands = [
        BotCommand(command="start", description="🚀 Botni qayta ishga tushirish"),
        BotCommand(command="kurs", description="🎓 Milliy Sertifikat kursi"),
        BotCommand(command="daraja", description="🎯 Darajamni aniqlash (bepul)"),
        BotCommand(command="test", description="🧪 Tasodifiy test"),
        BotCommand(command="mock", description="🎓 Mock test (45 savol)"),
        BotCommand(command="xatolar", description="📕 Xato daftari"),
        BotCommand(command="topics", description="📚 Mavzular ro'yxati"),
        BotCommand(command="profile", description="📊 Profilim"),
        BotCommand(command="leaderboard", description="🏆 Reyting"),
        BotCommand(command="premium", description="💎 Premium tariflar"),
        BotCommand(command="privacy", description="📜 Maxfiylik siyosati"),
    ]
    await bot.set_my_commands(commands)

    # Adminlarga qo'shimcha buyruqlar (faqat ular ko'radi)
    admin_commands = commands + [
        BotCommand(command="panel", description="👑 Boshqaruv markazi"),
        BotCommand(command="moliya", description="💰 Moliya va buxgalteriya"),
        BotCommand(command="mockadmin", description="🎓 Mock testlarni boshqarish"),
        BotCommand(command="matritsa", description="📊 Xatolar matritsasi"),
        BotCommand(command="kontent", description="📋 Kontent holati"),
        BotCommand(command="hisobot", description="🧑‍🏫 Mutaxassis hisoboti"),
        BotCommand(command="rol", description="🔑 Rol berish"),
        BotCommand(command="jamoa", description="👥 Jamoa va faollik"),
        BotCommand(command="obuna", description="📣 Majburiy obuna"),
        BotCommand(command="tekshir", description="🔍 Savollarni tekshirish"),
        BotCommand(command="admin", description="⚙️ Eski admin panel"),
        BotCommand(command="grafik", description="📊 Video grafigi"),
        BotCommand(command="diagnostika", description="🩺 Tizim diagnostikasi"),
        BotCommand(command="mutaxassislar", description="🎬 Mutaxassislar ro'yxati"),
        BotCommand(command="kurs_kim", description="👥 Kurs a'zolari"),
    ]
    for _aid in settings.admin_ids_list:
        try:
            await bot.set_my_commands(admin_commands, scope=BotCommandScopeChat(chat_id=_aid))
        except Exception as e:
            logging.warning(f"Admin buyruqlarini o'rnatib bo'lmadi ({_aid}): {e}")


def qur_dispatcher() -> Dispatcher:
    """Dispatcher va uning routerlarini quradi.

    Nega alohida funksiya. Ilgari bu blok `main()` ichida edi va
    unga faqat haqiqiy bot ishga tushganda yetib borish mumkin
    edi. Natijada router TARTIBINI test qilib bo'lmasdi — aynan
    shu tartib sabab «Video joylash» tugmasi ro'yxat ochmay
    qolgan edi (ikki handler bir matnni ushlaydi, birinchisi
    yutadi). Endi test ham, bot ham AYNAN shu funksiyani
    chaqiradi: sinovdagi tartib jonlisidan farq qilmaydi.
    """
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # Middleware
    # Tezlik cheklovi ENG BIRINCHI: cheklangan hodisa uchun baza ulanishi
    # ham ochilmasin (`DatabaseMiddleware` har yangilanishda ulanish ochadi).
    # Tugma xatosi jimlikka aylanmasin: handler yiqilsa ham callback'ga
    # javob qaytariladi, aks holda tugma abadiy «aylanadi».
    dp.update.outer_middleware(CallbackXatoMiddleware())
    dp.update.outer_middleware(ThrottleMiddleware())
    # Ikki marta bosish: bazaga ulanishdan OLDIN tashlanadi.
    dp.update.outer_middleware(TakroriyBosishMiddleware())
    dp.update.outer_middleware(DatabaseMiddleware())
    dp.update.outer_middleware(UserMiddleware())
    # Reklama/havola manbasi: /start belgisini yozib olib tozalaydi (19.12.2026).
    from bot.middlewares_manba import ManbaMiddleware
    dp.update.outer_middleware(ManbaMiddleware())
    from bot.middlewares import TelefonMiddleware
    dp.update.outer_middleware(TelefonMiddleware())
    # Faoliyat jurnali (admin analytics v2): foydalanuvchi aniqlangandan
    # keyin, qutqaruv va fan so'rovidan OLDIN — ular hodisani to'xtatsa
    # ham bosish yozilsin. `USER_EVENTS_ENABLED=false` da hech narsa qilmaydi.
    from bot.services.analitika.jurnal import FaoliyatMiddleware
    dp.update.outer_middleware(FaoliyatMiddleware())
    # Qutqaruv ENG OXIRIDA ulanadi — ya'ni handlerlarga eng yaqin
    # bo'lib ishlaydi va `raw_state` ni ular o'qishidan oldin
    # to'g'rilaydi. FSM holatida qolgan odam `/bekor`, boshqa buyruq
    # yoki menyu tugmasi bilan chiqib keta olsin.
    from bot.handlers.umumiy.qutqaruv import QutqaruvMiddleware
    dp.update.outer_middleware(QutqaruvMiddleware())

    # Majburiy obuna: qutqaruvdan keyin (/bekor ishlasin), fan so'rovidan
    # oldin — obunasiz odamga fan so'rovi ham chiqmasin.
    # Konkurs referali: majburiy obunadan OLDIN (deep-link yo'qolmasin) — 14.10.2026
    from bot.handlers.sotuv.konkurs import KonkursRefMiddleware
    dp.update.outer_middleware(KonkursRefMiddleware())
    from bot.handlers.admin.majburiy_obuna import MajburiyObunaMiddleware
    dp.update.outer_middleware(MajburiyObunaMiddleware())

    # Fan so'rovi qutqaruvdan KEYIN: `/bekor` va menyu tugmalari
    # so'rov ekranida ham ishlashi kerak, aks holda fan tanlamagan
    # odam hech qayerga chiqa olmasdi.
    from bot.handlers.oquv.fan_tanlash import FanTanlashMiddleware

    dp.update.outer_middleware(FanTanlashMiddleware())

    # Global error handler
    dp.errors.register(global_error_handler)

    # Routers
    # IMPORTANT: deep-link handlerlari common'dan oldin (parent_XXX, ref_XXX uchun)
    # --- mock javob varaqasi (mock_wire) ---
    # Mock router'lari birinchi: `?start=mock275` havolasi umumiy `/start`
    # dan oldin ushlanishi kerak. Mock'ga tegishli bo'lmagan `/start`
    # `SkipHandler` bilan o'z egasiga uzatiladi.
    from bot.handlers.mock import mock_admin as _mock_admin
    from bot.handlers.mock import mock_premium as _mock_premium
    from bot.handlers.sotuv import tez_sotuv as _tez_q
    dp.include_router(_tez_q.qorovul)   # chek guruhlarida bot jim (eng birinchi)
    from bot.handlers.sotuv import manba_admin as _manba_admin
    dp.include_router(_manba_admin.router)   # /manbalar, /havola (19.12.2026)
    from bot.handlers.admin import moliya_bot as _moliya_bot
    from bot.handlers.admin import moliya_tugma as _moliya_tugma
    dp.include_router(_moliya_tugma.router)   # ➕ kirim/xarajat va premium to'lovi (faqat o'z holatida)
    dp.include_router(_moliya_bot.router)   # 💰 Moliya: /moliya, /kirim, /chiqim, #chek
    from bot.services.sotuv import kurs_guruh as _kurs_guruh
    dp.include_router(_kurs_guruh.router)   # /kursguruh (guruhda), /kurslar
    from bot.services.sotuv import topshiriq as _topshiriq
    dp.include_router(_topshiriq.router)   # /topshiriq, shikoyat tugmalari
    try:
        from bot.services.sotuv import mavzu_topshiriq as _mtp
        dp.include_router(_mtp.router)   # /vazifa — ustoz mavzu topshirig‘i (12.12.2026)
    except Exception:
        logging.getLogger(__name__).exception("mavzu_topshiriq ulanmadi")
        _mtp = None
    from bot.services.sotuv import vebinar_sorov as _vsorov
    dp.include_router(_vsorov.router)   # /sorovnoma (vebinar so'rovnomalari)
    from bot.services.sotuv import vebinar_sovga as _vsovga
    dp.include_router(_vsovga.router)   # vebinar sovg'asi: HODISA / ZANJIR, /sovga
    from bot.services.sotuv import natija_sorov as _natija
    dp.include_router(_natija.router)   # imtihon natijasi so'rovi tugmalari, /natijalar
    dp.include_router(_mock_admin.router)
    dp.include_router(_mock_premium.router)
    # Kanal tugmasi: ?start=mavzu_<id> — to'g'ri shu mavzuga (27.11.2026)
    from bot.handlers.oquv import mavzu_havola as _mavzu_havola
    dp.include_router(_mavzu_havola.router)
    # 🎄 Yangi yil archasi: ?start=archa_<KOD> (07.12.2026)
    from bot.handlers.oquv import archa_havola as _archa_havola
    dp.include_router(_archa_havola.router)
    # 12.12.2026: 30 kunlik challenge (?start=a30, /challenge) va tezkor 3 savol
    from bot.handlers.umumiy import challenge30 as _ch30, tezkor3 as _tz3
    dp.include_router(_ch30.router)
    dp.include_router(_tz3.router)
    from bot.handlers.sotuv import konkurs as _konkurs
    dp.include_router(_konkurs.router)
    # 📚 Qo'llanma do'koni (?start=qollanma_<fan>) — 11.11.2026
    from bot.handlers.sotuv import qollanma as _qollanma
    from bot.handlers.sotuv import bot_premium as _bot_premium
    dp.include_router(_bot_premium.router)   # 💎 Bot Premium: fan → karta → chek
    dp.include_router(_qollanma.router)

    # Yangi panellar (rejim tanlash, sotuv, mutaxassis) ESKI
    # handlerlardan OLDIN: ular `sa:` / `mp:` / `rejim:` prefiksli
    # o'z callback'larini ushlaydi va boshqa hech narsaga tegmaydi.
    # Keyinroq ulansa, eski panellarning keng filtrlar ostida
    # qolib ketish xavfi bor edi.
    dp.include_router(rejim.router)
    # 🧠 UZZEHN ADMIN (analytics v2) — qidiruv holatidagi matn umumiy
    # matn handlerlaridan oldin ushlansin.
    from bot.handlers.admin import analitika as analitika_admin
    dp.include_router(analitika_admin.router)
    # 🛠 Boshqaruv (`bq:`) — panelning amal yarmi. Analitika bilan bir
    # oilada, shuning uchun darhol keyin: ikkalasi bitta bosh sahifaga
    # («🏠 an:h») qaytadi.
    from bot.handlers.admin import boshqaruv as boshqaruv_admin
    dp.include_router(boshqaruv_admin.router)
    # 📚 Fanlar bo'yicha tahlil (fa:) — SUBJECT_ISOLATED_ANALYTICS flagi ichida.
    from bot.handlers.admin import fan_tahlili as fan_tahlili_admin
    dp.include_router(fan_tahlili_admin.router)
    dp.include_router(sotuv_admin.router)
    dp.include_router(sotuv_panel.router)
    from bot.handlers.sotuv import tez_sotuv as _tez_sotuv
    dp.include_router(_tez_sotuv.router)   # ⚡ tez sotuv: chek forward → fan → mahsulot
    dp.include_router(mutaxassis_panel.router)
    from bot.handlers.ekspert import kunlik_topshiriq as _kt
    dp.include_router(_kt.router)

    dp.include_router(parent.router)
    dp.include_router(referral.router)
    dp.include_router(karaoke.router)
    dp.include_router(bulk_import.router)
    dp.include_router(test_browser.router)
    dp.include_router(manual_test.router)
    # Mavzu ustozi journey'dan OLDIN: suhbat holatidagi matn
    # o'quv oqimining erkin matn handlerlariga tushmasin.
    dp.include_router(mavzu_ustozi.router)
    # O'qitish dvigateli journey'dan OLDIN: uning `oq:` prefiksli
    # tugmalari journey'ning umumiy ushlagichlariga tushib
    # ketmasin. Ikkalasi bir-biriga xalaqit bermaydi — prefikslar
    # ajratilgan (`oq:` va `jrn:`).
    dp.include_router(oqish.router)
    dp.include_router(journey.router)
    dp.include_router(placement.router)
    # Admin menyusi eski panellardan OLDIN turadi: /admin va /panel
    # shu yerdan ochilsin, eski inline panellar tugma ostida qolsin.
    from bot.handlers.admin import majburiy_obuna
    dp.include_router(majburiy_obuna.router)
    from bot.handlers.admin import baza_zaxira as _baza_zaxira
    dp.include_router(_baza_zaxira.router)
    dp.include_router(admin_menyu.router)
    # 30.11.2026: 🎓 Kurs o'quvchilari — fan bo'yicha soni, tugash sanasi, Excel
    from bot.handlers.admin import kurs_oquvchilar as _kurs_oquvchilar
    dp.include_router(_kurs_oquvchilar.router)
    # 12.10.2026: 💎 Premium o'quvchilar kartochkalari
    from bot.handlers.admin import premium_karta as _premium_karta
    dp.include_router(_premium_karta.router)
    dp.include_router(course_admin.router)
    dp.include_router(admin_video.router)
    dp.include_router(videodars_admin.router)
    dp.include_router(expert_admin.router)
    dp.include_router(expert_flow.router)
    dp.include_router(expert_panel.router)
    dp.include_router(admin_panel.router)
    dp.include_router(baza_excel.router)
    from bot.handlers.admin import tahlil_excel as tahlil_excel_admin
    dp.include_router(tahlil_excel_admin.router)
    dp.include_router(mistakes.router)
    dp.include_router(tahlil.router)
    dp.include_router(admin_grant.router)
    dp.include_router(sotuv.router)
    dp.include_router(test_tekshir.router)
    dp.include_router(mavzu_tahrir.router)
    dp.include_router(rol_panel.router)
    dp.include_router(matritsa_admin.router)
    # Kontent to'liqligi matritsasi (17-/42-bandlar). Matritsa
    # yonida turadi: ikkalasi ham xodim ekrani va fan cheklovini
    # bir xil `rollar` orqali tekshiradi.
    dp.include_router(kontent_matritsa.router)
    dp.include_router(admin_advanced.router)
    dp.include_router(certificate_admin.router)
    dp.include_router(promocode_admin.router)
    dp.include_router(promocode_user.router)
    dp.include_router(common.router)
    dp.include_router(test_handlers.router)
    dp.include_router(premium.router)
    dp.include_router(mock_test.router)
    dp.include_router(ai_handlers.router)
    dp.include_router(admin.router)

    # ENG OXIRIDA: hech kim ushlamagan xabar jimlikda qolmasin
    # Erkin savol — oxirgi choradan OLDIN: hech kim javob
    # bermagan matn AI ustozga boradi.
    # Bosh menyu inline tugmalari (menu:*). 12.10.2026: router ulanmay qolgan edi.
    from bot.handlers.umumiy import bosh_menyu as _bosh_menyu
    dp.include_router(_bosh_menyu.router)
    from bot.handlers.umumiy import savol_javob as _savol_javob
    dp.include_router(_savol_javob.router)
    dp.include_router(ustoz.router)
    dp.include_router(oxirgi_chora.router)
    from bot.services.analitika.jurnal import royxatga_ol
    royxatga_ol(dp)
    return dp


async def main():
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    if not settings.BOT_TOKEN:
        logging.error("BOT_TOKEN .env faylida belgilanmagan!")
        return

    os.makedirs("data", exist_ok=True)
    await init_db()
    logging.info("Database initialized")

    # Seed data — agar bo'sh bo'lsa
    from migrations.seed import run_seed
    await run_seed()

    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    from bot.services.analitika.jurnal import botga_ulash
    botga_ulash(bot)   # QUESTION_VIEW; flag o'chiq bo'lsa hech narsa yozmaydi
    # Kontent himoyasi: uzatish/saqlash bloklanadi (admindan tashqari)
    from bot.protect import (jamoani_belgila, kanalni_ozod_qil,
                             setup_protection)
    setup_protection(bot)
    # Inline tugmalarda UZZEHN premium emoji belgisi (faqat shaxsiy chatlar)
    from bot.services.uzz_emoji import TugmaEmoji as _TugmaEmoji
    if _TugmaEmoji:
        bot.session.middleware(_TugmaEmoji())
    # Kechikkan tugma javobi («query is too old») handlerni yarmida
    # to'xtatmasin — jurnaldagi eng ko'p xato (v2, 03.11.2026).
    from bot.services.umumiy.eski_sorov import EskiSorovniYut
    bot.session.middleware(EskiSorovniYut())

    # Jamoa a'zolari himoyadan ozod: ular botdagi videoni bir-biriga
    # uzatishi va misol rasmini skrinshotga olishi kerak. Ro'yxat
    # xotirada saqlanadi — himoya har bir chiquvchi xabarda
    # tekshiriladi, u yerda bazaga so'rov yuborib bo'lmaydi.
    try:
        from bot.database import SessionLocal as _SL
        from bot.database import User as _U
        from sqlalchemy import select as _select

        # Rollar AYNAN sanaladi. «`free` emas» deb olinsa bazadagi
        # `premium` roli ham tushib qoladi — u o'quvchi, jamoa emas:
        # o'shanda himoya o'nlab obunachidan ochilib ketardi.
        from bot.services import rollar as _rollar

        _jamoa_rollari = [_rollar.BOSH_ADMIN, _rollar.ADMIN,
                          _rollar.VIDEO, _rollar.MUTAXASSIS,
                          *_rollar.ESKI_NOMLAR]
        async with _SL() as _s:
            _idlar = (await _s.execute(
                _select(_U.tg_user_id).where(
                    _U.role.in_(_jamoa_rollari)))).scalars().all()
        jamoani_belgila(_idlar)
        logging.info("Jamoa himoyadan ozod: %s a'zo", len(_idlar))
    except Exception:
        logging.exception("Jamoa ro'yxati yuklanmadi")

    # Zaxira kanali himoyadan ozod: mutaxassis o'zi yuklagan videoni
    # kanaldan qayta yuklab olishi kerak. Himoya qo'yilganda kanal
    # «yozib qo'yish» joyi bo'lib qolardi, undan foydalanib bo'lmasdi.
    try:
        from bot.database import SessionLocal, get_setting

        async with SessionLocal() as _s:
            _kanal = await get_setting(_s, "example_channel_id")
        if _kanal:
            kanalni_ozod_qil(_kanal)
            logging.info("Zaxira kanali himoyadan ozod: %s", _kanal)
    except Exception:
        logging.exception("Zaxira kanalini ozod qilib bo'lmadi")

    dp = qur_dispatcher()

    await on_startup(bot)
    await bot.delete_webhook(drop_pending_updates=True)

    # Avtomatik xabarlar (kunlik eslatma + haftalik hisobot) — fon vazifa
    from bot.services.umumiy.notifier import scheduler_loop
    # 19.11.2026: foydalanuvchi so'rovi bilan avto xabarlar to'xtatildi
    # asyncio.create_task(scheduler_loop(bot))

    # Mock vaqt qorovuli: 30/10/5 daqiqa ogohlantirishi va vaqt tugaganda
    # urinishni avtomatik yakunlash.
    from bot.services.mock.mock_soat import mock_soat_loop
    asyncio.create_task(mock_soat_loop(bot))

    # Video navbati: botga kelgan darsni YouTube'ga ko'chiradi.
    # YouTube sozlanmagan bo'lsa vazifa darrov tugaydi.
    from bot.services.kontent.video_navbat import navbat_loop
    asyncio.create_task(navbat_loop(bot))

    # Faoliyat jurnali navbatini har soniyada partiya bilan yozadi.
    from bot.services.analitika.hisobot_yetkazish import hisobot_loop
    asyncio.create_task(hisobot_loop(bot))   # SUBJECT_REPORTS_ENABLED ichida
    from bot.services.analitika.jurnal import yozuv_loop
    asyncio.create_task(yozuv_loop())
    # Kurs: yopiq guruh havolalari, muddat eslatmasi va chiqarish.
    from bot.services.sotuv import kurs_guruh as _kg_loop
    from bot.services.sotuv import topshiriq as _tsh_loop
    asyncio.create_task(_tsh_loop.navbat_loop(bot))
    try:
        from bot.services.sotuv import mavzu_topshiriq as _mtp_loop
        asyncio.create_task(_mtp_loop.loop(bot))
    except Exception:
        logging.getLogger(__name__).exception("mavzu_topshiriq loop ulanmadi")
    asyncio.create_task(_kg_loop.kurs_loop(bot))

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped")
