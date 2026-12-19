"""Meta Conversions API: bot va sahifadan Meta'ga «reklama natija berdi» signali.

Sozlama (.env, chatga yozilmaydi):
    META_DATASET_ID       — Events Manager'dagi dataset (Pixel) raqami
    META_CAPI_TOKEN       — dataset sozlamasidagi «Generate access token»
    META_TEST_EVENT_CODE  — ixtiyoriy: Test events bo'limidagi kod (sinov paytida)
    META_GRAPH_VERSION    — ixtiyoriy, masalan v25.0

Ikkalasidan biri bo'sh bo'lsa modul hech narsa yubormaydi (no-op) va
faqat DEBUG darajada jurnal yozadi — bot ishiga ta'sir qilmaydi.

Xavfsizlik:
  * token URL'ga ham, jurnalga ham tushmaydi: u POST tanasida boradi,
    xato matnidan esa `_tozala` bilan o'chiriladi;
  * Meta'ga ism, telefon, karta yuborilmaydi — faqat sha256(Telegram ID)
    va bosish ma'lumoti (fbc, fbp, IP, brauzer);
  * hodisa 7 kundan eski bo'lsa umuman yuborilmaydi: bitta eski hodisa
    Meta'da butun so'rovni rad ettiradi.

Yuborish fonda («fire-and-forget»): handler kutmaydi, xato bo'lsa
faqat jurnalga yoziladi.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import re
import time
from typing import Iterable, Optional

log = logging.getLogger(__name__)

GRAPH = "https://graph.facebook.com"
# 7 kun — Meta chegarasi. Bir soat zaxira: chegarada turgan hodisa
# yo'lda eskirib, butun so'rovni rad ettirmasin.
MAX_YOSH = 7 * 24 * 3600 - 3600
VAQT_CHEGARA = 6  # soniya: Meta javob bermasa ham bot kutib qolmaydi

_FONDA: set = set()   # fondagi vazifalarga kuchli havola (GC yeb qo'ymasin)


def sozlama() -> Optional[tuple]:
    """(dataset, token, test_kodi, versiya) yoki None (sozlanmagan)."""
    try:
        from bot.config import settings
    except Exception:  # noqa: BLE001
        return None
    ds = str(getattr(settings, "META_DATASET_ID", "") or "").strip()
    tok = str(getattr(settings, "META_CAPI_TOKEN", "") or "").strip()
    if not ds or not tok or not ds.isdigit():
        return None
    test = str(getattr(settings, "META_TEST_EVENT_CODE", "") or "").strip()
    ver = str(getattr(settings, "META_GRAPH_VERSION", "") or "v25.0").strip()
    if not re.fullmatch(r"v\d{1,3}\.\d", ver):
        ver = "v25.0"
    return ds, tok, test, ver


def sha256(qiymat) -> str:
    return hashlib.sha256(str(qiymat).strip().lower().encode("utf-8")).hexdigest()


def hodisa(event_name: str, *, event_id: str, page: str,
           event_time: Optional[float] = None, tg_id: Optional[int] = None,
           fbc: Optional[str] = None, fbp: Optional[str] = None,
           ip: Optional[str] = None, ua: Optional[str] = None,
           custom: Optional[dict] = None) -> dict:
    """Bitta server hodisasi (Meta formatida). Tarmoqqa chiqmaydi."""
    ud: dict = {}
    if tg_id:
        ud["external_id"] = [sha256(tg_id)]
    if fbc:
        ud["fbc"] = fbc
    if fbp:
        ud["fbp"] = fbp
    if ip:
        ud["client_ip_address"] = ip
    if ua:
        ud["client_user_agent"] = ua
    ev = {
        "event_name": event_name,
        "event_time": int(event_time if event_time is not None else time.time()),
        "event_id": str(event_id),
        # Yo'l sahifadan boshlanadi — `website` + majburiy `event_source_url`.
        # `business_messaging` Telegram uchun ishlamaydi.
        "action_source": "website",
        "event_source_url": page,
        "user_data": ud,
    }
    if custom:
        ev["custom_data"] = custom
    return ev


def eskimi(ev: dict, hozir: Optional[float] = None) -> bool:
    hozir = time.time() if hozir is None else hozir
    t = ev.get("event_time") or 0
    return (hozir - t) > MAX_YOSH or (t - hozir) > 60


def manzil(ds: str, ver: str) -> str:
    """So'rov manzili — tokensiz."""
    return f"{GRAPH}/{ver}/{ds}/events"


def sorov_tanasi(events: Iterable[dict], token: str, test_kodi: str = "") -> dict:
    """POST tanasi (form). Token shu yerda — URL'da emas."""
    tana = {"data": json.dumps(list(events), ensure_ascii=False, separators=(",", ":")),
            "access_token": token}
    if test_kodi:
        tana["test_event_code"] = test_kodi
    return tana


def _tozala(matn: str, token: str) -> str:
    if token:
        matn = matn.replace(token, "***")
    # Har ehtimolga qarshi: URL'dagi `access_token=` qiymati ham yashirinadi.
    return re.sub(r"(access_token=)[^&\s\"']+", r"\1***", matn)


async def yubor(events: list) -> bool:
    """Hodisalarni yuboradi. True — Meta 200 qaytardi."""
    cfg = sozlama()
    if not cfg:
        log.debug("Meta CAPI sozlanmagan — %d hodisa o'tkazib yuborildi", len(events))
        return False
    ds, tok, test, ver = cfg
    yangi = [e for e in events if not eskimi(e)]
    if len(yangi) < len(events):
        log.info("Meta CAPI: %d ta eski hodisa tashlandi", len(events) - len(yangi))
    if not yangi:
        return False
    try:
        import aiohttp
        async with aiohttp.ClientSession() as s:
            async with s.post(manzil(ds, ver), data=sorov_tanasi(yangi, tok, test),
                              timeout=aiohttp.ClientTimeout(total=VAQT_CHEGARA)) as r:
                if r.status != 200:
                    matn = (await r.text())[:400]
                    log.warning("Meta CAPI javobi %s: %s", r.status, _tozala(matn, tok))
                    return False
                log.info("Meta CAPI: %s yuborildi%s",
                         ",".join(e["event_name"] for e in yangi),
                         " (test)" if test else "")
                return True
    except Exception as e:  # noqa: BLE001 — signal yo'qolsa ham bot ishlayveradi
        log.warning("Meta CAPI xato: %s", _tozala(f"{type(e).__name__}: {e}", tok)[:300])
        return False


def fonda(events: list) -> Optional[asyncio.Task]:
    """Kutmasdan yuborish. Sozlanmagan bo'lsa None."""
    if not sozlama():
        log.debug("Meta CAPI sozlanmagan — fon vazifasi ochilmadi")
        return None
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        return None
    t = loop.create_task(yubor(events))
    _FONDA.add(t)
    t.add_done_callback(_FONDA.discard)
    return t


# ── Tayyor hodisalar ────────────────────────────────────────────────
#
# Hammasi `bot.models_reklama.AdClick` qatoridan (yoki uning dict
# nusxasidan) quriladi: fbc/fbp/IP/brauzer sahifadagi bosishdan olinadi,
# chunki botda ular yo'q.

def _bosish(b) -> dict:
    g = (lambda k: b.get(k)) if isinstance(b, dict) else (lambda k: getattr(b, k, None))
    return {"kod": g("kod"), "fan": g("fan"), "page": g("page") or "https://uzzehn.uz/",
            "fbc": g("fbc"), "fbp": g("fbp"), "ip": g("ip"), "ua": g("user_agent")}


def lead_hodisasi(b, *, event_time: Optional[float] = None) -> dict:
    """Sahifada «Telegram'da testni boshlash» bosildi. event_id = kod —
    Pixel'dagi `Lead` ham shu eventID bilan ketadi, Meta ikkalasini bitta deb oladi."""
    x = _bosish(b)
    return hodisa("Lead", event_id=str(x["kod"]), page=x["page"], event_time=event_time,
                  fbc=x["fbc"], fbp=x["fbp"], ip=x["ip"], ua=x["ua"],
                  custom={"content_category": x["fan"]})


def start_hodisasi(b, tg_id: int, *, yangi: bool, event_time: Optional[float] = None) -> dict:
    """Bot /start bilan ochildi — asosiy optimallashtirish hodisasi."""
    x = _bosish(b)
    return hodisa("CompleteRegistration", event_id=f"{x['kod']}-start", page=x["page"],
                  event_time=event_time, tg_id=tg_id, fbc=x["fbc"], fbp=x["fbp"],
                  ip=x["ip"], ua=x["ua"],
                  custom={"content_category": x["fan"], "new_user": 1 if yangi else 0})


def test_hodisasi(b, tg_id: int, *, foiz: Optional[int] = None,
                  event_time: Optional[float] = None) -> dict:
    """10 savollik daraja testi tugadi (o'z hodisamiz)."""
    x = _bosish(b)
    custom = {"content_category": x["fan"]}
    if foiz is not None:
        custom["score"] = int(foiz)
    return hodisa("TestFinished", event_id=f"{x['kod']}-test", page=x["page"],
                  event_time=event_time, tg_id=tg_id, fbc=x["fbc"], fbp=x["fbp"],
                  ip=x["ip"], ua=x["ua"], custom=custom)


def xarid_valyutasi(summa_uzs) -> Optional[tuple]:
    """Purchase uchun (value, currency). None — yuborilmaydi.

    Meta: `currency` — «valid ISO 4217 three-digit currency code» (UZS shunday),
    lekin reklama kabinetlari valyutalari ro'yxatida UZS yo'q:
    https://developers.facebook.com/documentation/ads-commerce/marketing-api/currencies.md
    Shuning uchun valyuta sozlanadi (.env):
      META_CURRENCY=UZS (odatiy) — summa so'mda ketadi;
      META_CURRENCY=USD — summa META_UZS_PER_USD kursi bilan o'giriladi.
    Kodda qat'iy kurs yo'q: USD tanlansa-yu kurs bo'lmasa, hodisa yuborilmaydi.
    Qaysi biri ishlashini ishga tushirishdagi Test events tekshiruvi hal qiladi.
    """
    try:
        summa = int(summa_uzs or 0)
    except (TypeError, ValueError):
        return None
    if summa <= 0:
        return None
    from bot.config import settings
    cur = str(getattr(settings, "META_CURRENCY", "") or "UZS").strip().upper()
    if cur == "UZS":
        return summa, "UZS"
    if cur == "USD":
        xom = str(getattr(settings, "META_UZS_PER_USD", "") or "").replace(" ", "").replace(",", ".")
        try:
            kurs = float(xom) if xom else 0.0
        except ValueError:
            kurs = 0.0
        if kurs <= 0:
            log.warning("Meta CAPI: META_CURRENCY=USD, lekin META_UZS_PER_USD yo'q — Purchase yuborilmadi")
            return None
        return round(summa / kurs, 2), "USD"
    log.warning("Meta CAPI: META_CURRENCY qiymati qo'llanmaydi (UZS yoki USD bo'lsin)")
    return None


def xarid_hodisasi(b, tg_id: int, *, value, valyuta: str, sotuv_id: int,
                   event_time: Optional[float] = None) -> dict:
    """Admin to'lovni tasdiqladi (value/valyuta — `xarid_valyutasi` dan).

    Ulangan joylar (sotuv `commit` bo'lgandan keyin, `reklama_bosish.xarid_fonda`):
      * bot/handlers/sotuv/sotuv_panel.py — `q_saqla` (kurs) va `_kitob_saqla`;
      * bot/handlers/sotuv/tez_sotuv.py — `_saqla`.
    event_id `<kod>-purchase-<sotuv_id>` — har sotuv uchun yagona, takror yuborilsa
    Meta bittasini oladi.
    """
    x = _bosish(b)
    return hodisa("Purchase", event_id=f"{x['kod']}-purchase-{int(sotuv_id)}", page=x["page"],
                  event_time=event_time, tg_id=tg_id, fbc=x["fbc"], fbp=x["fbp"],
                  ip=x["ip"], ua=x["ua"],
                  custom={"content_category": x["fan"], "value": value,
                          "currency": valyuta})
