import logging
import time
from collections import defaultdict, deque
from typing import Any, Awaitable, Callable, Deque, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Update, Message, CallbackQuery

from bot.database import SessionLocal, get_or_create_user, User
from bot.config import settings

log = logging.getLogger(__name__)


class ThrottleMiddleware(BaseMiddleware):
    """Bir foydalanuvchidan keladigan so'rovlar tezligini cheklaydi.

    Nega kerak. Har yangilanish uchun `DatabaseMiddleware` bazaga
    ulanish ochadi va handler'lar savol tanlash, hisobot yasash kabi
    og'ir so'rovlar yuboradi. Tugmani ketma-ket bosgan bitta
    foydalanuvchi SQLite ni yozuv navbatida ushlab turishi va butun
    botni sekinlashtirishi mumkin. Hech qanday cheklov yo'q edi.

    Ishlashi: har foydalanuvchi uchun oxirgi `OYNA` soniyadagi
    hodisalar sanaladi. Chegaradan oshsa hodisa TASHLANADI —
    handler umuman chaqirilmaydi, ya'ni baza ham, AI ham yuklanmaydi.

    Adminlar cheklanmaydi: ular ommaviy import va hisobot buyruqlarini
    ketma-ket yuboradi va bu qonuniy ish.

    Xotirada saqlanadi (jarayon ichida). Bot qayta ishga tushsa
    hisoblagich nolga tushadi — bu maqsadga zid emas: cheklov
    xavfsizlik chegarasi emas, yuk qalqoni.
    """

    OYNA = 10.0          # soniya
    CHEGARA = 20         # shu oyna ichida ruxsat etilgan hodisa soni
    # Ogohlantirish shu oraliqda bir marta yuboriladi — aks holda
    # cheklov xabarining o'zi yangi yuk manbaiga aylanadi.
    OGOH_ORALIQ = 5.0

    def __init__(self) -> None:
        self._hodisalar: Dict[int, Deque[float]] = defaultdict(deque)
        self._ogoh: Dict[int, float] = {}

    def _tg_user(self, event: TelegramObject):
        """Hodisadan foydalanuvchini oladi.

        TURGA emas, MAYDONGA qarab ishlaydi. `isinstance(event, Update)`
        ga tayanish mo'rt: hodisa boshqa turga o'ralgan bo'lsa (yoki
        sinovda soxta ob'ekt bo'lsa) cheklov jimgina O'CHIB QOLADI va
        buni hech narsa bildirmaydi — cheklov ishlayotgandek ko'rinadi.
        """
        for maydon in ("message", "callback_query", "pre_checkout_query",
                       "inline_query"):
            obj = getattr(event, maydon, None)
            if obj is not None:
                fu = getattr(obj, "from_user", None)
                if fu is not None:
                    return fu
        return getattr(event, "from_user", None)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        tg_user = self._tg_user(event)
        if tg_user is None or tg_user.id in settings.admin_ids_list:
            return await handler(event, data)

        hozir = time.monotonic()
        navbat = self._hodisalar[tg_user.id]
        while navbat and hozir - navbat[0] > self.OYNA:
            navbat.popleft()

        if len(navbat) >= self.CHEGARA:
            oxirgi = self._ogoh.get(tg_user.id, 0.0)
            if hozir - oxirgi > self.OGOH_ORALIQ:
                self._ogoh[tg_user.id] = hozir
                log.warning("Tezlik cheklovi: tg_id=%s (%d hodisa/%.0fs)",
                            tg_user.id, len(navbat), self.OYNA)
                # Bu yerda ham turga emas, maydonga qaraladi (yuqoridagi
                # `_tg_user` bilan bir xil sabab).
                cb = getattr(event, "callback_query", None)
                if cb is None and hasattr(event, "answer") \
                        and hasattr(event, "data"):
                    cb = event
                if cb is not None:
                    try:
                        await cb.answer("Biroz sekinroq — bir necha soniya kuting.",
                                        show_alert=False)
                    except Exception:      # javob berish muddati o'tgan bo'lishi mumkin
                        pass
            return None

        navbat.append(hozir)
        return await handler(event, data)


class DatabaseMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        async with SessionLocal() as session:
            data["session"] = session
            return await handler(event, data)


class UserMiddleware(BaseMiddleware):
    """Foydalanuvchini DB'dan yuklaydi yoki yangi yaratadi."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        session = data.get("session")
        tg_user = None

        if isinstance(event, Update):
            if event.message:
                tg_user = event.message.from_user
            elif event.callback_query:
                tg_user = event.callback_query.from_user
            elif event.pre_checkout_query:
                tg_user = event.pre_checkout_query.from_user
        elif isinstance(event, (Message, CallbackQuery)):
            tg_user = event.from_user

        if tg_user and session is not None:
            user = await get_or_create_user(
                session,
                tg_user_id=tg_user.id,
                tg_username=tg_user.username,
                first_name=tg_user.first_name,
            )

            # Admin tekshiruvi
            if tg_user.id in settings.admin_ids_list and user.role != "admin":
                user.role = "admin"
                await session.commit()

            data["user"] = user

        return await handler(event, data)


class CallbackXatoMiddleware(BaseMiddleware):
    """Handler ichidagi xato tugmani abadiy «aylanib» qoldirmasin.

    Muammo. Aiogram'da tugma bosilganda handler xato bersa, callback
    javobsiz qoladi: Telegram tugma ustida aylanma ko'rsatib turadi va
    foydalanuvchi «bot qotib qoldi» deb o'ylaydi. Xato jurnalga tushadi,
    lekin odam buni bilmaydi va nima qilishni ham bilmaydi.

    Yechim: xato bo'lsa ham callback'ga JAVOB qaytariladi — tushunarli
    o'zbekcha ogohlantirish bilan. Xato o'zi yuqoriga uzatiladi, ya'ni
    jurnalga tushadi va yashirilmaydi.
    """

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        try:
            return await handler(event, data)
        except Exception:
            callback = None
            if isinstance(event, CallbackQuery):
                callback = event
            elif isinstance(event, Update) and event.callback_query:
                callback = event.callback_query

            if callback is not None:
                await self._ogohlantir(callback)
            raise

    @staticmethod
    async def _ogohlantir(callback) -> None:
        """Foydalanuvchiga xato haqida AYTADI — ikki yo'ldan biri bilan.

        Qalqib chiquvchi oyna (`callback.answer`) faqat callback HALI
        javobsiz bo'lsa ko'rinadi. Ko'p handler esa ish boshida
        `bildirgi.bildir(callback)` chaqirib callbackni ALLAQACHON
        yopib qo'yadi (tugma «aylanib» qolmasin deb). Shunda xato yuz
        bersa ogohlantirish oynasi CHIQMAYDI va foydalanuvchi mutlaqo
        hech narsa ko'rmaydi — tugma bosildi, bot jim.

        Shuning uchun oyna chiqmasa, chatga oddiy xabar yuboriladi.
        """
        matn = ("⚠️ Xatolik yuz berdi. Qayta urinib ko'ring yoki "
                "/start bosing.")
        try:
            if await callback.answer(matn, show_alert=True):
                return
        except Exception:
            pass          # callback allaqachon javob berilgan yoki eskirgan

        xabar = getattr(callback, "message", None)
        if xabar is None:
            return
        try:
            await xabar.answer(matn)
        except Exception:
            log.debug("xato haqida xabar ham yuborilmadi", exc_info=True)


class TakroriyBosishMiddleware(BaseMiddleware):
    """Tugmani ikki marta bosish natijani buzmasin (10.10.2026).

    Muammo. Polling'da yangilanishlar parallel ishlanadi. O'quvchi javob
    tugmasini tez ikki marta bossa, ikkala callback bir vaqtda bir xil
    FSM holatini o'qiydi: javob ikki marta yoziladi, keyingi savol ikki
    marta chiqadi va natija «8/11» kabi buziladi.

    Yechim. (1) Aynan shu xabardagi aynan shu tugma 2 soniya ichida
    qayta bosilsa — jim tashlanadi. (2) Bitta foydalanuvchining
    callback'lari navbat bilan ishlanadi; shu xabar hali ishlanayotgan
    paytda undagi boshqa tugma bosilsa ham tashlanadi. Boshqa xabardagi
    tugmalar navbat kutadi (ko'pi bilan 20 soniya — uzun AI javobi
    hammasini qotirib qo'ymasin).
    """

    OYNA = 2.0
    KUTISH = 20.0

    def __init__(self) -> None:
        self._oxirgi: Dict[tuple, float] = {}
        self._qulf: Dict[int, "asyncio.Lock"] = {}
        self._band: Dict[int, Any] = {}

    async def __call__(self, handler, event, data):
        import asyncio
        cb = event.callback_query if isinstance(event, Update) else (
            event if isinstance(event, CallbackQuery) else None)
        if cb is None or cb.from_user is None:
            return await handler(event, data)

        uid = cb.from_user.id
        mid = cb.message.message_id if cb.message else None
        hozir = time.monotonic()
        kalit = (uid, mid, cb.data)
        if hozir - self._oxirgi.get(kalit, -99.0) < self.OYNA:
            await self._jim_javob(cb)
            return None
        self._oxirgi[kalit] = hozir
        if len(self._oxirgi) > 5000:
            chegara = hozir - 30
            self._oxirgi = {k: v for k, v in self._oxirgi.items() if v > chegara}

        qulf = self._qulf.setdefault(uid, asyncio.Lock())
        if qulf.locked() and mid is not None and self._band.get(uid) == mid:
            await self._jim_javob(cb, "⏳ Javob qabul qilinmoqda…")
            return None
        try:
            await asyncio.wait_for(qulf.acquire(), timeout=self.KUTISH)
        except asyncio.TimeoutError:
            return await handler(event, data)
        self._band[uid] = mid
        try:
            return await handler(event, data)
        finally:
            self._band.pop(uid, None)
            qulf.release()

    @staticmethod
    async def _jim_javob(cb, matn=None) -> None:
        try:
            await cb.answer(matn) if matn else await cb.answer()
        except Exception:
            pass


class TelefonMiddleware(BaseMiddleware):
    """Telefon raqami MAJBURIY (15.10.2026, #task 77077 / 98003).

    O'quvchi (free/premium) ro'yxatdan o'tib bo'lgach, raqamini ulashmaguncha
    botdan foydalana olmaydi: har qanday xabar yoki tugmaga «📱 Raqamni
    yuborish» so'rovi qaytadi. Xodimlar (admin, mutaxassis, video) va
    guruh/kanal yangilanishlari tekshirilmaydi.
    """

    O_QUVCHI_ROLLARI = ("free", "premium")

    async def __call__(self, handler, event, data):
        user = data.get("user")
        session = data.get("session")
        if not isinstance(event, Update) or user is None or session is None:
            return await handler(event, data)
        msg, cb = event.message, event.callback_query
        chat = msg.chat if msg else (cb.message.chat if cb and cb.message else None)
        if (chat is None or chat.type != "private" or user.phone
                or not getattr(user, "onboarded", False)
                or (user.role or "free") not in self.O_QUVCHI_ROLLARI):
            return await handler(event, data)
        # 01.12.2026: raqam birinchi savol yechilgandan KEYIN so'raladi —
        # yangi odam savolni ko'rmasdan raqam so'rovida to'xtab qolardi.
        from bot.handlers.umumiy.bosh_menyu import test_ishlaganmi as _ti
        if not await _ti(session, user):
            return await handler(event, data)
        from bot.handlers.sotuv.qollanma import qollanma_hodisasimi
        if qollanma_hodisasimi(event, data):   # qo'llanma xaridori — 11.11.2026
            return await handler(event, data)

        from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
        if msg and msg.contact:
            if msg.contact.user_id == msg.from_user.id:
                user.phone = (msg.contact.phone_number or "")[:20]
                await session.commit()
                await msg.answer("✅ Rahmat! Raqamingiz saqlandi.\nDavom etish uchun /start ni bosing.",
                                 reply_markup=ReplyKeyboardRemove())
                return await handler(event, data)
            await msg.answer("⚠️ Iltimos, <b>o'zingizning</b> raqamingizni pastdagi tugma orqali yuboring.")
            return None

        kb = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]],
            resize_keyboard=True, one_time_keyboard=True)
        matn = ("📱 <b>Telefon raqamingizni yuboring</b>\n\n"
                "Botdan foydalanish uchun raqamingiz kerak — natijalaringiz, "
                "premium va sovg'alar shu raqamga bog'lanadi.\n\n"
                "Pastdagi «📱 Raqamni yuborish» tugmasini bosing 👇")
        if cb:
            try:
                await cb.answer("Avval telefon raqamingizni yuboring 📱", show_alert=True)
            except Exception:
                pass
            if cb.message:
                await cb.message.answer(matn, reply_markup=kb)
        else:
            await msg.answer(matn, reply_markup=kb)
        return None
