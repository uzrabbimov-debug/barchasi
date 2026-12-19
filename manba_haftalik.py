"""Haftalik manbalar hisoboti: dushanba ertalab adminlarga (systemd timer)."""
import asyncio
import sys

sys.path.insert(0, "/root/uzzehn")
from aiogram import Bot  # noqa: E402
from aiogram.client.default import DefaultBotProperties  # noqa: E402

from bot.config import settings  # noqa: E402
from bot.services.sotuv import manba, manba_moliya  # noqa: E402
from aiogram.types import BufferedInputFile  # noqa: E402


async def main():
    matn = manba.hisobot(7)
    if "--namuna" in sys.argv:
        print(matn)
        return
    bot = Bot(settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    kimga = [8309493312] if "--sinov" in sys.argv else settings.admin_ids_list
    try:
        for tg in kimga:
            try:
                try:
                    await bot.send_photo(tg, BufferedInputFile(manba_moliya.grafik(7), "manbalar.png"))
                except Exception as ex:
                    print("grafik xato", ex)
                await bot.send_message(tg, "🗓 <b>Haftalik</b>\n" + matn, disable_web_page_preview=True)
                print("yuborildi", tg)
            except Exception as ex:
                print("xato", tg, ex)
    finally:
        await bot.session.close()


asyncio.run(main())
