# -*- coding: utf-8 -*-
"""Test sessiyasi chatda BITTA karta bo'lib qolishi.

Nega. 30 talik sessiyada har savol, har javob va har video alohida xabar
bo'lsa, chatda 60–90 ta xabar to'planadi: o'quvchi oldingi savollarni
aylantirib yuradi, ekran chalkashadi. Shuning uchun savol → javob izohi →
keyingi savol bitta xabarning O'RNIGA yoziladi, ko'rilgan videolar esa
keyingi qadamda o'chiriladi.
"""
import asyncio
import functools

from bot.handlers import journey


def aio(fn):
    @functools.wraps(fn)
    def wrapper():
        asyncio.run(fn())
    return wrapper


class SoxtaXabar:
    def __init__(self, message_id: int):
        self.message_id = message_id


class SoxtaBot:
    """Telegram o'rniga: qaysi chaqiruv bo'lganini yozib boradi."""

    def __init__(self, tahrir_ishlaydi: bool = True):
        self.tahrir_ishlaydi = tahrir_ishlaydi
        self.amallar: list[str] = []
        self._id = 100

    async def send_message(self, chat_id, matn, reply_markup=None, **kw):
        self._id += 1
        self.amallar.append("send_message")
        return SoxtaXabar(self._id)

    async def send_photo(self, chat_id, photo, caption=None, reply_markup=None,
                         **kw):
        self._id += 1
        self.amallar.append("send_photo")
        return SoxtaXabar(self._id)

    async def edit_message_text(self, matn, chat_id=None, message_id=None,
                                reply_markup=None, **kw):
        if not self.tahrir_ishlaydi:
            raise RuntimeError("tahrir bo'lmadi")
        self.amallar.append("edit_text")

    async def edit_message_media(self, chat_id=None, message_id=None,
                                 media=None, reply_markup=None, **kw):
        if not self.tahrir_ishlaydi:
            raise RuntimeError("tahrir bo'lmadi")
        self.amallar.append("edit_media")

    async def delete_message(self, chat_id, message_id):
        self.amallar.append(f"delete:{message_id}")


class SoxtaHolat:
    """FSM o'rniga oddiy lug'at."""

    def __init__(self):
        self.data: dict = {}

    async def get_data(self):
        return dict(self.data)

    async def update_data(self, **kw):
        self.data.update(kw)
        return dict(self.data)


PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


@aio
async def test_ikkinchi_savol_birinchisining_ornida_chiqadi():
    bot, holat = SoxtaBot(), SoxtaHolat()

    await journey._karta(bot, 1, holat, matn="1-savol", png=PNG)
    await journey._karta(bot, 1, holat, matn="2-savol", png=PNG)

    assert bot.amallar == ["send_photo", "edit_media"]     # yangi xabar yo'q
    assert holat.data["jrn_msg_turi"] == "photo"


@aio
async def test_javob_izohi_ham_shu_kartada():
    """Rasmdan matnga o'tishda eski xabar o'chiriladi — ekranda bitta karta."""
    bot, holat = SoxtaBot(), SoxtaHolat()

    await journey._karta(bot, 1, holat, matn="savol", png=PNG)
    xabar_id = holat.data["jrn_msg_id"]
    await journey._karta(bot, 1, holat, matn="✅ To'g'ri")

    assert bot.amallar == ["send_photo", f"delete:{xabar_id}", "send_message"]
    assert holat.data["jrn_msg_turi"] == "text"
    assert holat.data["jrn_msg_id"] != xabar_id


@aio
async def test_tahrir_bolmasa_yangi_xabar_yuboriladi():
    """Telegram tahrirni rad etsa (eski xabar), sessiya to'xtab qolmaydi."""
    bot, holat = SoxtaBot(tahrir_ishlaydi=False), SoxtaHolat()

    await journey._karta(bot, 1, holat, matn="1-savol", png=PNG)
    await journey._karta(bot, 1, holat, matn="2-savol", png=PNG)

    assert bot.amallar.count("send_photo") == 2
    assert any(a.startswith("delete:") for a in bot.amallar)


@aio
async def test_korilgan_video_keyingi_savolda_ochiriladi():
    bot, holat = SoxtaBot(), SoxtaHolat()

    await journey._karta(bot, 1, holat, matn="1-savol", png=PNG)
    await journey._video_eslab_qol(holat, 555)
    await journey._video_eslab_qol(holat, 556)

    bot.amallar.clear()
    await journey._karta(bot, 1, holat, matn="2-savol", png=PNG)

    assert "delete:555" in bot.amallar and "delete:556" in bot.amallar
    assert holat.data["jrn_video_ids"] == []


@aio
async def test_ochirilmagan_video_qayta_ochirilmaydi():
    """Ro'yxat tozalangach ikkinchi marta o'chirishga urinilmaydi."""
    bot, holat = SoxtaBot(), SoxtaHolat()
    await journey._video_eslab_qol(holat, 777)
    await journey._videolarni_tozala(bot, 1, holat)
    bot.amallar.clear()

    await journey._videolarni_tozala(bot, 1, holat)
    assert bot.amallar == []
