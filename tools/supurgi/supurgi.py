# -*- coding: utf-8 -*-
"""BOT SUPURGISI — botni har tomondan bosib chiqib xatolarni yig'adi.

NEGA. Birlik testlari funksiyalarni alohida chaqiradi. Foydalanuvchi
esa TUGMA bosadi va bir ekrandan ikkinchisiga o'tadi. Nuqsonlarning
ko'pi aynan o'tishda: tugma bor, lekin bosilganda bot jim qoladi;
yoki admin tugmasi oddiy o'quvchiga ham ochiladi.

Supurgi har ROL nomidan botni ochadi va ekranda ko'ringan HAR
tugmani bosib ko'radi (kenglikda, takrorlanmasdan). Telegramga
chiqilmaydi, jonli bazaga tegilmaydi — nusxa ustida ishlaydi.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import shutil
import sys
import time
import traceback
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path

LOYIHA = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LOYIHA))

ISH = Path(os.environ.get("SUPURGI_ISH", "E:/soxb/_tmp/supurgi"))
ISH.mkdir(parents=True, exist_ok=True)
BAZA = ISH / "supurgi.db"

JONLI = LOYIHA / "data" / "ai_ustoz.db"


def _nusxa_ol(qayerdan: Path, qayerga: Path) -> None:
    """Jonli bazadan BUTUN nusxa.

    `shutil.copy` yetmaydi: bot ishlab turganda SQLite WAL rejimida
    bo'ladi va oxirgi tranzaksiyalar hali `.db` fayliga ko'chmagan
    bo'ladi. Yirtiq nusxa «database disk image is malformed» beradi —
    serverda aynan shunday bo'ldi (06.09.2026). `.backup` esa
    yozuvlarni to'xtatmasdan izchil nusxa oladi.
    """
    import sqlite3 as _sq

    manba = _sq.connect("file:%s?mode=ro" % qayerdan.as_posix(), uri=True)
    try:
        qayerga.unlink(missing_ok=True)
        nishon = _sq.connect(str(qayerga))
        try:
            manba.backup(nishon)
        finally:
            nishon.close()
    finally:
        manba.close()


if os.environ.get("SUPURGI_YANGI") or not BAZA.exists():
    print("Baza nusxasi olinmoqda: %s -> %s" % (JONLI, BAZA), flush=True)
    _nusxa_ol(JONLI, BAZA)

# Nusxa QAYTA ISHLATILSA sxemasi eskirgan bo'ladi: modelga yangi ustun
# qo'shilgan bo'lsa supurgi «no such column» bilan yiqiladi va bu bot
# nuqsoni kabi ko'rinadi (05.09.2026 da shunday bo'ldi).
#
# Sana bo'yicha solishtirish yetmaydi: yiqilgan yugurishning O'ZI
# nusxaga yozib ulguradi va uni jonli bazadan «yangiroq» qilib qo'yadi.
# Shuning uchun ustunlar solishtiriladi.
else:
    import sqlite3 as _sqlite

    def _sxema(yol):
        """Butun bazaning {jadval: {ustun}} tasviri.

        Faqat `users` ni solishtirish yetmagan edi: `tests` jadvaliga
        ustun qo'shilganda supurgi 65 ta «no such column» berdi va bu
        bot regressiyasi kabi ko'rindi (05.09.2026). Ustun qaysi
        jadvalga qo'shilishini oldindan bilib bo'lmaydi — hammasi
        solishtiriladi.
        """
        ulanish = _sqlite.connect(str(yol))
        try:
            jadvallar = [r[0] for r in ulanish.execute(
                "SELECT name FROM sqlite_master WHERE type='table'")]
            return {j: {r[1] for r in
                        ulanish.execute("PRAGMA table_info(%s)" % j)}
                    for j in jadvallar}
        finally:
            ulanish.close()

    _jonli, _nusxa = _sxema(JONLI), _sxema(BAZA)
    _yetishmaydi = {j: u - _nusxa.get(j, set()) for j, u in _jonli.items()}
    _yetishmaydi = {j: u for j, u in _yetishmaydi.items() if u}
    if _yetishmaydi:
        print("Sxema o'zgardi (%s) — nusxa qayta olinmoqda"
              % ", ".join(sorted(_yetishmaydi)), flush=True)
        _nusxa_ol(JONLI, BAZA)

BOSH_ADMIN_ID = 900001

os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///%s" % BAZA.as_posix()
os.environ["BOT_TOKEN"] = "1:supurgi"
os.environ["ADMIN_IDS"] = str(BOSH_ADMIN_ID)
os.environ["AI_API_KEY"] = ""          # AI chaqirilmasin
os.environ["DEV_AUTH_BYPASS"] = "false"
os.environ["WEBAPP_URL"] = "https://uzzehn.uz"

from aiogram import Bot                                        # noqa: E402
from aiogram.client.default import DefaultBotProperties         # noqa: E402
from aiogram.enums import ParseMode                             # noqa: E402
from aiogram.methods import TelegramMethod                      # noqa: E402
from aiogram.types import (Chat, ChatFullInfo, ChatInviteLink,  # noqa: E402
                           ChatMemberMember, File, Message,
                           User as TgUser)

from tests.e2e.harness import Chaqiruv, Ekran, Oquvchi, UshlovchiSession  # noqa: E402


def _bazani_tekshir() -> None:
    """Engine HAQIQATAN nusxaga qaragan bo'lsin — jonli baza tegilmasin."""
    from bot.database import engine

    manzil = str(engine.url)
    if BAZA.name not in manzil:
        raise SystemExit("Supurgi jonli bazaga qaratildi: %s" % manzil)
    print("Baza: %s" % manzil, flush=True)


def _xabar(xid: int, matn: str) -> Message:
    return Message(message_id=xid, date=datetime.now(),
                   chat=Chat(id=777, type="private"), text=matn or None)


class KengSession(UshlovchiSession):
    """Ko'proq Telegram usuliga mos soxta javob qaytaradi.

    Harness faqat xabar yuborishni biladi. Admin oqimlari esa
    `GetFile`, `CreateChatInviteLink`, `GetChatMember` kabi usullarni
    ham chaqiradi. Ular soxta javob olmasa, aiogram javob turini
    tekshirib yiqiladi va bu XATO bo'lib ko'rinadi — aslida bu
    supurgining kamchiligi. Shuning uchun kengaytiramiz.
    """

    async def make_request(self, bot, method: TelegramMethod, timeout=None):
        nom = type(method).__name__
        param = {k: v for k, v in method.model_dump(warnings=False).items()
                 if v is not None}
        self.chaqiruvlar.append(Chaqiruv(nom, param))

        if nom in ("SendMessage", "SendPhoto", "SendVideo", "SendDocument",
                   "SendAnimation", "SendAudio", "SendVoice", "SendSticker",
                   "EditMessageText", "EditMessageCaption", "CopyMessage",
                   "ForwardMessage", "SendVideoNote"):
            self._xabar_id += 1
            return _xabar(self._xabar_id,
                          param.get("text") or param.get("caption") or "")
        if nom == "SendMediaGroup":
            self._xabar_id += 1
            return [_xabar(self._xabar_id, "")]
        if nom == "GetMe":
            return TgUser(id=1, is_bot=True, first_name="Supurgi",
                          username="supurgi_bot")
        if nom == "GetFile":
            return File(file_id="F1", file_unique_id="U1", file_size=10,
                        file_path="hujjat.bin")
        if nom == "GetChatMemberCount":
            return 1
        if nom == "GetChatMember":
            return ChatMemberMember(
                status="member",
                user=TgUser(id=555, is_bot=False, first_name="A"))
        if nom == "ExportChatInviteLink":
            return "https://t.me/+soxta"
        if nom == "CreateChatInviteLink":
            return ChatInviteLink(
                invite_link="https://t.me/+soxta",
                creator=TgUser(id=1, is_bot=True, first_name="Bot"),
                creates_join_request=False, is_primary=False,
                is_revoked=False)
        if nom == "GetChat":
            return ChatFullInfo(id=-100123, type="channel", title="Kanal",
                                accent_color_id=0, max_reaction_count=1)
        return True


KONTEKST = {"rol": "-", "qadam": "-"}
XATOLAR: list = []


class XatoUshlagich(logging.Handler):
    """Global error handler jurnalga yozgan har xatoni yig'adi.

    Bot yiqilganda `dp.errors` uni ushlaydi va foydalanuvchiga
    xushmuomala xabar chiqaradi. Ya'ni ekranga qarab xatoni topib
    bo'lmaydi — faqat jurnal aytadi.
    """

    def emit(self, record):
        if record.levelno < logging.ERROR:
            return
        iz = ""
        if record.exc_info:
            iz = "".join(traceback.format_exception(*record.exc_info))
        XATOLAR.append({
            "rol": KONTEKST["rol"], "qadam": KONTEKST["qadam"],
            "jurnal": record.name,
            "xabar": record.getMessage()[:400],
            "iz": iz[-2500:],
        })


# (kalit, tg_id, ism, role, subject_id, premium)
ROLLAR = [
    ("oquvchi_matematika", 910001, "Aziz", "free", 1, False),
    ("oquvchi_fizika", 910002, "Bekzod", "free", 4, False),
    ("oquvchi_tarix", 910003, "Dilnoza", "free", 5, False),
    ("premium_matematika", 910011, "Eldor", "free", 1, True),
    ("premium_fizika", 910012, "Farrux", "free", 4, True),
    ("premium_tarix", 910013, "Gulnora", "free", 5, True),
    ("bosh_admin", BOSH_ADMIN_ID, "Sohib", "admin", 1, True),
    ("admin", 910021, "Hasan", "admin", 1, True),
    ("video_fizika", 910031, "Islom", "video", 4, False),
    ("video_tarix", 910032, "Jasur", "video", 5, False),
    ("mutaxassis", 910041, "Kamola", "mutaxassis", 1, False),
    ("ota_ona", 910051, "Lola", "free", 1, False),
]


async def _rollarni_yoz():
    """Har rol uchun foydalanuvchi yozuvini bazaga qo'yadi."""
    from sqlalchemy import select

    from bot.database import SessionLocal, User

    async with SessionLocal() as s:
        for kalit, tg, ism, rol, fan, prem in ROLLAR:
            u = (await s.execute(
                select(User).where(User.tg_user_id == tg))).scalar_one_or_none()
            if u is None:
                u = User(tg_user_id=tg)
                s.add(u)
            u.first_name = ism
            u.tg_username = kalit
            u.role = rol
            u.role_subject_id = fan if rol == "video" else None
            u.current_subject_id = fan
            u.premium_until = (datetime.utcnow() + timedelta(days=30)
                               if prem else None)
            u.onboarded = True
        await s.commit()


RAQAM = re.compile(r"\d+")
# Bir naqsh (masalan `jrn:qism:#:#`) uchun nechta turli tugma sinaladi
NAQSH_CHEGARA = 3
QADAM_CHEGARA = int(os.environ.get("SUPURGI_QADAM", "260"))

# Bosilmaydigan tugmalar: supurgini ma'nosiz aylanaga tortadiganlar.
TAQIQ = ("bekor", "orqaga", "chiqish")

BUYRUQLAR = ("/help", "/menu", "/profil", "/jamoa", "/admin", "/mock",
             "/reyting", "/premium", "/kanal", "/stat")


def _naqsh(manzil: str) -> str:
    return RAQAM.sub("#", manzil)


class Natija:
    def __init__(self, kalit: str):
        self.kalit = kalit
        self.qadamlar = 0
        self.jim = []          # bot umuman javob bermadi
        self.tushunmadim = []  # «Buni tushunmadim» — handler topilmadi
        self.berk = []         # matn bor, tugma yo'q — boshi berk ekran
        self.korilgan = set()
        self.ekranlar = 0


def _tekshir(n: Natija, ekran: Ekran, qadam: str) -> None:
    if not ekran.chaqiruvlar:
        n.jim.append(qadam)
        return
    matn = ekran.matn
    # AYNAN «oxirgi chora» javobi. Shunchaki "tushunmadim" deb qidirish
    # xato edi: kurs taklifi matnida «Tushunmadim» — bu funksiya nomi,
    # nuqson emas. Uch rol shu sabab bejiz belgilangan edi.
    if "Buni tushunmadim" in matn:
        n.tushunmadim.append(qadam)
    if matn and not ekran.tugmalar and ekran.rasmlar == 0:
        # Ekran matni ham saqlanadi: «kod kiriting» degan so'rov
        # tugmasiz bo'lishi TABIIY, «sessiya topilmadi» esa — boshi
        # berk. Ikkisini faqat matn ajratadi.
        n.berk.append({"qadam": qadam, "matn": matn[:160]})


def _pastki_tugmalar(ekran: Ekran) -> list:
    """FAQAT pastki (reply) klaviatura tugmalari.

    `Ekran.tugmalar` inline tugmalarni ham qo'shib beradi. Inline
    tugma esa MATN sifatida yuborilmaydi — u `callback_data` bilan
    bosiladi. Ikkisini aralashtirsak, supurgi «📦 1 oy — 199 000»
    degan inline yozuvni xabar qilib yuboradi va bot tabiiyki
    «Buni tushunmadim» deydi — soxta nuqson.
    """
    from aiogram.types import ReplyKeyboardMarkup

    chiqdi = []
    for c in ekran.chaqiruvlar:
        kb = c.klaviatura
        if isinstance(kb, ReplyKeyboardMarkup):
            # WebApp tugmasi bosilganda MATN yuborilmaydi — Telegram
            # mini app oynasini ochadi. Uni xabar qilib yuborsak bot
            # tabiiyki tanimaydi va bu soxta nuqson bo'lib chiqadi.
            chiqdi += [b.text for q in kb.keyboard for b in q
                       if getattr(b, "web_app", None) is None]
        elif isinstance(kb, dict) and "keyboard" in kb:
            for q in kb.get("keyboard", []):
                chiqdi += [b.get("text", "") for b in q
                           if not b.get("web_app")]
    return chiqdi


def _yig(ekran: Ekran, navbat, naqsh_soni, korilgan_matn, n) -> None:
    for manzil in ekran.manzillar:
        if not manzil or manzil == "noop" or manzil in n.korilgan:
            continue
        naqsh = _naqsh(manzil)
        if naqsh_soni[naqsh] >= NAQSH_CHEGARA:
            continue
        naqsh_soni[naqsh] += 1
        n.korilgan.add(manzil)
        navbat.append(("cb", manzil))
    for tugma in _pastki_tugmalar(ekran):
        t = (tugma or "").strip()
        if not t or t in korilgan_matn:
            continue
        if any(x in t.lower() for x in TAQIQ):
            continue
        korilgan_matn.add(t)
        navbat.append(("matn", t))


async def _supur(dp, bot, session, kalit, tg, ism) -> Natija:
    n = Natija(kalit)
    KONTEKST["rol"] = kalit
    o = Oquvchi(dp, bot, session, tg_id=tg, ism=ism)

    navbat = []                      # (tur, qiymat); tur: matn | cb
    naqsh_soni = defaultdict(int)
    korilgan_matn = set()

    async def yur(tur: str, qiymat: str):
        KONTEKST["qadam"] = "%s:%s" % (tur, qiymat)
        n.qadamlar += 1
        try:
            ekran = (await o.matn(qiymat) if tur == "matn"
                     else await o.bos(qiymat))
        except Exception:
            XATOLAR.append({
                "rol": kalit, "qadam": "%s:%s" % (tur, qiymat),
                "jurnal": "supurgi", "xabar": "dispatcher yiqildi",
                "iz": traceback.format_exc()[-2500:]})
            return
        n.ekranlar += 1
        _tekshir(n, ekran, "%s:%s" % (tur, qiymat))
        _yig(ekran, navbat, naqsh_soni, korilgan_matn, n)

    await yur("matn", "/start")
    for buyruq in BUYRUQLAR:
        await yur("matn", buyruq)

    while navbat and n.qadamlar < QADAM_CHEGARA:
        tur, qiymat = navbat.pop(0)
        await yur(tur, qiymat)

    return n


ADMIN_NAQSHLARI = ("adm", "admin", "vid", "exp", "promo", "mock_adm",
                   "cert", "rol", "grant", "matritsa", "bulk", "kurs")

RAD_SOZLARI = ("huquq", "ruxsat", "faqat admin", "admin emas", "topilmadi",
               "tushunmadim", "mavjud emas", "⛔", "🚫", "❌")


async def _huquq_sinovi(dp, bot, session, admin_manzillari):
    """Bosh admin ekranidagi tugmalarni oddiy o'quvchi bosib ko'radi.

    Rad javobi kelishi kerak. Mazmun kelsa — bu huquq teshigi.
    """
    KONTEKST["rol"] = "huquq_sinovi"
    o = Oquvchi(dp, bot, session, tg_id=919999, ism="Begona")
    await o.matn("/start")

    teshiklar = []
    for manzil in admin_manzillari:
        KONTEKST["qadam"] = "huquq:%s" % manzil
        try:
            ekran = await o.bos(manzil)
        except Exception:
            XATOLAR.append({"rol": "huquq_sinovi", "qadam": manzil,
                            "jurnal": "supurgi", "xabar": "yiqildi",
                            "iz": traceback.format_exc()[-2000:]})
            continue
        matn = ekran.matn.lower()
        if ekran.chaqiruvlar and not any(s in matn for s in RAD_SOZLARI):
            teshiklar.append({"manzil": manzil, "javob": ekran.matn[:200]})
    return teshiklar


async def main():
    boshi = time.time()
    _bazani_tekshir()

    from bot.database import Base, engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Tezlik cheklovi supurgini to'xtatmasin (u alohida sinaladi)
    from bot import middlewares
    middlewares.ThrottleMiddleware.CHEGARA = 10 ** 6

    logging.basicConfig(level=logging.INFO,
                        format="%(levelname)s %(name)s %(message)s",
                        filename=str(ISH / "supurgi.log"), filemode="w",
                        encoding="utf-8")
    logging.getLogger().addHandler(XatoUshlagich())

    await _rollarni_yoz()

    from bot.main import qur_dispatcher

    session = KengSession()
    bot = Bot(token="1:supurgi", session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = qur_dispatcher()

    natijalar = []
    admin_manzillari = set()
    for kalit, tg, ism, _rol, _fan, _prem in ROLLAR:
        t0 = time.time()
        oldingi_xato = len(XATOLAR)
        n = await _supur(dp, bot, session, kalit, tg, ism)
        natijalar.append(n)
        if kalit in ("bosh_admin", "admin"):
            admin_manzillari |= {
                m for m in n.korilgan
                if any(m.startswith(p) for p in ADMIN_NAQSHLARI)}
        print("  %-22s qadam=%3d ekran=%3d jim=%2d berk=%2d xato=%2d (%.0fs)"
              % (kalit, n.qadamlar, n.ekranlar, len(n.jim), len(n.berk),
                 len(XATOLAR) - oldingi_xato, time.time() - t0), flush=True)

    teshiklar = await _huquq_sinovi(dp, bot, session,
                                    sorted(admin_manzillari)[:120])

    hisobot = {
        "sana": datetime.now().isoformat(timespec="seconds"),
        "davomiylik_s": round(time.time() - boshi),
        "rollar": [{
            "rol": n.kalit, "qadam": n.qadamlar, "ekran": n.ekranlar,
            "jim": n.jim, "tushunmadim": n.tushunmadim, "berk": n.berk,
            "korilgan_tugma": len(n.korilgan),
        } for n in natijalar],
        "xatolar": XATOLAR,
        "huquq_teshiklari": teshiklar,
    }
    (ISH / "hisobot.json").write_text(
        json.dumps(hisobot, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\nXato: %d · huquq teshigi: %d" % (len(XATOLAR), len(teshiklar)))
    print("Hisobot: %s" % (ISH / "hisobot.json"))


if __name__ == "__main__":
    asyncio.run(main())
