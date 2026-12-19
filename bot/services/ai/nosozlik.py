# -*- coding: utf-8 -*-
"""AI so'rovlarining tuzilgan jurnali (8-band).

MUAMMO. Ustoz javob bermaganda o'quvchi «Hozir javob bera olmadim»
ko'rardi, jurnalda esa faqat shu qolardi:

    ERROR  Mavzu ustozi javob bermadi: ...

Bu satrdan nima BUZILGANINI bilib bo'lmasdi: kalit tugadimi, model
nomi xatomi, tarmoq uzildimi, yoki so'rov 45 soniyada ulgurmadimi.
Har xato bir xil ko'rinardi va shu sabab birortasi ham
tuzatilmasdi — muammo «AI ba'zan ishlamaydi» bo'lib qolardi.

ENDI har so'rov uchun bir qatorda: provayder, model, so'rov turi,
fan, mavzu, kechikish, xato SINFI, urinish va zaxira natijasi.

    ai.sorov turi=mavzu_ustozi fan=Fizika mavzu=11 model=gpt-4o-mini
              provayder=openai kechikish=1832ms holat=ok urinish=1
    ai.sorov turi=mavzu_ustozi fan=Tarix mavzu=88 model=gpt-4o-mini
              provayder=openai kechikish=45021ms holat=xato
              xato_sinfi=APITimeoutError urinish=1 zaxira=matn

SIR JURNALGA TUSHMAYDI (8-band). Kalit, `Authorization` sarlavhasi
va so'rov matni yozilmaydi: jurnal fayli ko'pincha eng kam
himoyalangan joy bo'ladi. Xato matni ham yozilmaydi — faqat SINFI,
chunki provayder xato matniga kalit bo'lagini qo'shib yuborishi
mumkin.
"""
from __future__ import annotations

import logging
import time
from contextlib import contextmanager
from typing import Optional

log = logging.getLogger("ai.sorov")

# Jurnalda ko'rinmasligi kerak bo'lgan maydonlar — ehtiyot chorasi:
# chaqiruvchi tasodifan uzatsa ham tashlab yuboriladi.
TAQIQ = frozenset({"api_key", "key", "token", "authorization", "prompt",
                   "savol", "matn", "messages"})


def _tozala(qoshimcha: dict) -> dict:
    return {k: v for k, v in (qoshimcha or {}).items()
            if k.lower() not in TAQIQ}


def provayder(base_url: Optional[str]) -> str:
    """Provayder nomi — manzildan, kalitdan EMAS."""
    if not base_url:
        return "openai"
    manzil = str(base_url).lower()
    for nom in ("openrouter", "groq", "azure", "anthropic", "together",
                "deepseek", "mistral", "ollama", "localhost"):
        if nom in manzil:
            return nom
    return "boshqa"


def yoz(turi: str, *, model: str = "", base_url: Optional[str] = None,
        kechikish_ms: int = 0, holat: str = "ok",
        xato_sinfi: str = "", urinish: int = 1,
        zaxira: str = "", **qoshimcha) -> None:
    """Bitta AI so'rovining natijasini yozadi.

    `holat` — "ok" yoki "xato". Xato bo'lsa `xato_sinfi` ham
    yoziladi (`type(x).__name__`), lekin xato MATNI yozilmaydi.
    """
    bolaklar = [f"turi={turi}"]
    for kalit, qiymat in _tozala(qoshimcha).items():
        if qiymat not in (None, ""):
            bolaklar.append(f"{kalit}={qiymat}")
    bolaklar += [
        f"model={model or '—'}",
        f"provayder={provayder(base_url)}",
        f"kechikish={kechikish_ms}ms",
        f"holat={holat}",
        f"urinish={urinish}",
    ]
    if xato_sinfi:
        bolaklar.append(f"xato_sinfi={xato_sinfi}")
    if zaxira:
        bolaklar.append(f"zaxira={zaxira}")

    satr = " ".join(bolaklar)
    if holat == "ok":
        log.info(satr)
    else:
        log.warning(satr)


@contextmanager
def kuzat(turi: str, *, model: str = "", base_url: Optional[str] = None,
          urinish: int = 1, **qoshimcha):
    """So'rovni o'raydi va natijasini o'zi yozadi.

    Ishlatilishi:

        with kuzat("mavzu_ustozi", model=..., fan=..., mavzu=...) as k:
            javob = await client.chat.completions.create(...)
            k["zaxira"] = ""          # zaxiraga tushmadi

    XATONI YUTMAYDI: `raise` chaqiruvchiga o'tadi va u o'zining
    zaxira yo'lini tanlaydi. Bu modul faqat KUZATADI — qaror
    qabul qilmaydi.
    """
    holat = {"zaxira": ""}
    boshi = time.monotonic()
    try:
        yield holat
    except Exception as x:
        yoz(turi, model=model, base_url=base_url,
            kechikish_ms=int((time.monotonic() - boshi) * 1000),
            holat="xato", xato_sinfi=type(x).__name__, urinish=urinish,
            zaxira=holat.get("zaxira", ""), **qoshimcha)
        raise
    else:
        yoz(turi, model=model, base_url=base_url,
            kechikish_ms=int((time.monotonic() - boshi) * 1000),
            holat="ok", urinish=urinish,
            zaxira=holat.get("zaxira", ""), **qoshimcha)
