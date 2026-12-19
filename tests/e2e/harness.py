# -*- coding: utf-8 -*-
"""O'quvchi yo'lini Telegramsiz bosib o'tish uchun asbob.

NEGA KERAK. 03.09.2026 gacha topilgan nuqsonlarning HAMMASINI
foydalanuvchi topdi, testlar emas:

    • sessiya bitta savolda tugab qolishi
    • «Video joylash» tugmasi ro'yxat ochmasligi
    • «Bu qismda savol qolmadi» — boshi berk ekran

Ularning birortasi ham sintaksis yoki import xatosi emas: kod
yuklanadi, testlar o'tadi, bot «ishlayapti» ko'rinadi — lekin
o'quvchi devorga uriladi. Bunday nuqsonni faqat BUTUN YO'LNI bosib
o'tish tutadi.

QANDAY ISHLAYDI. Telegram serveriga umuman chiqilmaydi. Botning
tarmoq qatlami (`session`) almashtiriladi: har chaqiruv ushlanadi va
javob soxta qilib qaytariladi. Dispatcher esa HAQIQIY — `main.py`
dagi `qur_dispatcher()` chaqiriladi, ya'ni router tartibi ham,
middleware ham jonlisi bilan bir xil.

    ekran = await bosh.start()
    ekran = await bosh.tugma("🚀 O'rganish")
    ekran = await bosh.bos("jrn:start:189")

Har chaqiruv `Ekran` qaytaradi: bot yuborgan matn, tugmalar va
rasmlar. Shundan keyin tekshirish oddiy:

    assert ekran.tugmalar, "javobda bironta tugma yo'q"
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from aiogram import Bot
from aiogram.client.session.base import BaseSession
from aiogram.methods import TelegramMethod
from aiogram.types import (CallbackQuery, Chat, InlineKeyboardMarkup, Message,
                           ReplyKeyboardMarkup, Update, User as TgUser)


# ---------------------------------------------------------------------------
# Bot chaqiruvlarini ushlaydigan qatlam
# ---------------------------------------------------------------------------

@dataclass
class Chaqiruv:
    """Bot Telegramga yubormoqchi bo'lgan bitta so'rov."""
    usul: str
    parametrlar: dict[str, Any]

    @property
    def matn(self) -> str:
        return (self.parametrlar.get("text")
                or self.parametrlar.get("caption") or "")

    @property
    def klaviatura(self):
        return self.parametrlar.get("reply_markup")


class UshlovchiSession(BaseSession):
    """Tarmoqqa chiqmaydi — har chaqiruvni yozib oladi.

    `aiogram` javob turini tekshiradi, shuning uchun eng ko'p
    ishlatiladigan usullar uchun mos soxta natija qaytariladi.
    """

    def __init__(self) -> None:
        super().__init__()
        self.chaqiruvlar: list[Chaqiruv] = []
        self._xabar_id = 1000

    async def close(self) -> None:  # pragma: no cover
        pass

    async def make_request(self, bot: Bot, method: TelegramMethod, timeout=None):
        nom = type(method).__name__
        param = {k: v for k, v in method.model_dump(warnings=False).items()
                 if v is not None}
        self.chaqiruvlar.append(Chaqiruv(nom, param))

        if nom in ("SendMessage", "SendPhoto", "SendVideo", "SendDocument",
                   "EditMessageText", "EditMessageCaption", "CopyMessage"):
            self._xabar_id += 1
            return _xabar(self._xabar_id, param.get("text")
                          or param.get("caption") or "")
        if nom == "GetMe":
            return TgUser(id=1, is_bot=True, first_name="Sinov",
                          username="sinov_bot")
        if nom == "GetFile":
            raise RuntimeError("GetFile sinovda ishlatilmaydi")
        return True

    async def stream_content(self, *a, **kw):  # pragma: no cover
        raise NotImplementedError


def _xabar(xid: int, matn: str) -> Message:
    return Message(
        message_id=xid, date=datetime.now(),
        chat=Chat(id=777, type="private"), text=matn or None,
    )


# ---------------------------------------------------------------------------
# Ekran — bot javobining o'qish uchun qulay ko'rinishi
# ---------------------------------------------------------------------------

@dataclass
class Ekran:
    chaqiruvlar: list[Chaqiruv] = field(default_factory=list)

    @property
    def matnlar(self) -> list[str]:
        return [c.matn for c in self.chaqiruvlar if c.matn]

    @property
    def matn(self) -> str:
        """Barcha matn bitta satrda — qidirish uchun."""
        return "\n".join(self.matnlar)

    @property
    def rasmlar(self) -> int:
        return sum(1 for c in self.chaqiruvlar if c.usul == "SendPhoto")

    @property
    def tugmalar(self) -> list[str]:
        """Ekrandagi barcha tugma matnlari (inline va oddiy)."""
        chiqdi = []
        for c in self.chaqiruvlar:
            kb = c.klaviatura
            if isinstance(kb, InlineKeyboardMarkup):
                chiqdi += [b.text for q in kb.inline_keyboard for b in q]
            elif isinstance(kb, ReplyKeyboardMarkup):
                chiqdi += [b.text for q in kb.keyboard for b in q]
            elif isinstance(kb, dict):
                for kalit in ("inline_keyboard", "keyboard"):
                    for q in kb.get(kalit, []):
                        chiqdi += [b.get("text", "") for b in q]
        return chiqdi

    @property
    def manzillar(self) -> list[str]:
        """Inline tugmalarning `callback_data` lari."""
        chiqdi = []
        for c in self.chaqiruvlar:
            kb = c.klaviatura
            if isinstance(kb, InlineKeyboardMarkup):
                chiqdi += [b.callback_data for q in kb.inline_keyboard
                           for b in q if b.callback_data]
            elif isinstance(kb, dict):
                for q in kb.get("inline_keyboard", []):
                    chiqdi += [b["callback_data"] for b in q
                               if b.get("callback_data")]
        return chiqdi

    def tugma_bor(self, qism: str) -> bool:
        return any(qism in t for t in self.tugmalar)

    def manzil_bor(self, qism: str) -> bool:
        return any(m.startswith(qism) for m in self.manzillar)

    def __repr__(self) -> str:  # xato xabarida o'qilsin
        return (f"<Ekran matn={self.matn[:120]!r} "
                f"tugmalar={self.tugmalar} rasm={self.rasmlar}>")


# ---------------------------------------------------------------------------
# O'quvchi — yo'lni bosib o'tuvchi
# ---------------------------------------------------------------------------

class Oquvchi:
    """Bitta foydalanuvchi nomidan bot bilan «gaplashadi»."""

    def __init__(self, dp, bot: Bot, session: UshlovchiSession,
                 tg_id: int = 555001, ism: str = "Sinovchi"):
        self.dp = dp
        self.bot = bot
        self.session = session
        self.tg_id = tg_id
        self.ism = ism
        self._update_id = 0
        self._xabar_id = 0
        self.oxirgi: Ekran = Ekran()

    def _foydalanuvchi(self) -> TgUser:
        return TgUser(id=self.tg_id, is_bot=False, first_name=self.ism,
                      username=f"u{self.tg_id}")

    async def _yubor(self, update: Update) -> Ekran:
        oldin = len(self.session.chaqiruvlar)
        await self.dp.feed_update(self.bot, update)
        self.oxirgi = Ekran(self.session.chaqiruvlar[oldin:])
        return self.oxirgi

    async def matn(self, matn: str) -> Ekran:
        """Oddiy xabar yuboradi (tugma bosish ham shu — reply tugmalar)."""
        self._update_id += 1
        self._xabar_id += 1
        xabar = Message(
            message_id=self._xabar_id, date=datetime.now(),
            chat=Chat(id=self.tg_id, type="private"),
            from_user=self._foydalanuvchi(), text=matn,
        )
        return await self._yubor(
            Update(update_id=self._update_id, message=xabar))

    async def start(self, arg: str = "") -> Ekran:
        return await self.matn(f"/start {arg}".strip())

    tugma = matn   # reply-tugma bosish = matn yuborish

    async def bos(self, manzil: str) -> Ekran:
        """Inline tugmani bosadi (`callback_data` bo'yicha)."""
        self._update_id += 1
        self._xabar_id += 1
        xabar = Message(
            message_id=self._xabar_id, date=datetime.now(),
            chat=Chat(id=self.tg_id, type="private"),
            from_user=TgUser(id=1, is_bot=True, first_name="Bot"),
            text="—",
        )
        cb = CallbackQuery(
            id=str(self._update_id), from_user=self._foydalanuvchi(),
            chat_instance="1", message=xabar, data=manzil,
        )
        return await self._yubor(
            Update(update_id=self._update_id, callback_query=cb))

    async def bos_tugmani(self, qism: str) -> Ekran:
        """Oxirgi ekrandagi tugmani MATNI bo'yicha bosadi.

        Foydalanuvchi ham shunday qiladi: u `callback_data` ni emas,
        yozuvni ko'radi.
        """
        for c in self.oxirgi.chaqiruvlar:
            kb = c.klaviatura
            qatorlar = []
            if isinstance(kb, InlineKeyboardMarkup):
                qatorlar = [[(b.text, b.callback_data) for b in q]
                            for q in kb.inline_keyboard]
            elif isinstance(kb, dict):
                qatorlar = [[(b.get("text", ""), b.get("callback_data"))
                             for b in q]
                            for q in kb.get("inline_keyboard", [])]
            for qator in qatorlar:
                for matn, manzil in qator:
                    if qism in matn and manzil:
                        return await self.bos(manzil)
        raise AssertionError(
            f"«{qism}» tugmasi topilmadi. Ekranda: {self.oxirgi.tugmalar}")
