# -*- coding: utf-8 -*-
"""Mock modullarini serverdagi mavjud kodga ulaydi.

    python -m migrations.mock_wire

Nega bu skript kerak. Ilgari yangilanish `bot/main.py` va
`webapp/server.py` ni **almashtirardi**. Serverdagi kod bu yerdagidan
eskiroq bo'lgani uchun almashtirilgan `main.py` mavjud bo'lmagan
`ThrottleMiddleware` ni chaqirdi va bot ishga tushmay qoldi.

Endi hech narsa almashtirilmaydi: shu skript ikki faylga bir necha qator
qo'shadi, xolos. Qayta ishga tushirilsa hech narsa qilmaydi (idempotent).

Nima qo'shiladi:
  bot/main.py      — mock router'lari, boshqa router'lardan OLDIN
                     (`/start?start=mock275` havolasi umumiy `/start` dan
                      oldin ushlanishi kerak)
  webapp/server.py — mock API router'i va `/mock` sahifasi
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BELGI = "mock_wire"          # ikki marta qo'shilmasligi uchun

BOT_MAIN = Path("bot/main.py")
WEB_SERVER = Path("webapp/server.py")

BOT_QOSIMCHA = """\
    # --- mock javob varaqasi (mock_wire) ---
    # Mock router'lari birinchi: `?start=mock275` havolasi umumiy `/start`
    # dan oldin ushlanishi kerak. Mock'ga tegishli bo'lmagan `/start`
    # `SkipHandler` bilan o'z egasiga uzatiladi.
    from bot.handlers import mock_admin as _mock_admin
    from bot.handlers import mock_premium as _mock_premium
    dp.include_router(_mock_admin.router)
    dp.include_router(_mock_premium.router)

"""

WEB_QOSIMCHA = '''

# --- mock javob varaqasi (mock_wire) ---
import os as _mock_os
from fastapi.responses import FileResponse as _MockFileResponse

from webapp.mock_api import router as _mock_router

app.include_router(_mock_router)


@app.get("/mock")
async def _mock_sheet():
    """Javob varaqasi — alohida sahifa (asosiy Mini App'dan ajratilgan)."""
    return _MockFileResponse(
        _mock_os.path.join(_mock_os.path.dirname(__file__), "static", "mock.html"))
'''


def _bot_main() -> str:
    if not BOT_MAIN.exists():
        return f"✗ {BOT_MAIN} topilmadi"

    matn = BOT_MAIN.read_text(encoding="utf-8")
    if BELGI in matn:
        return "= bot/main.py allaqachon ulangan"

    # Birinchi `dp.include_router(` qatoridan OLDIN qo'yamiz
    mos = re.search(r"^([ \t]*)dp\.include_router\(", matn, re.M)
    if not mos:
        return ("✗ bot/main.py da `dp.include_router(` topilmadi — "
                "qo'lda ulash kerak")

    boshi = mos.start()
    yangi = matn[:boshi] + BOT_QOSIMCHA + matn[boshi:]
    BOT_MAIN.write_text(yangi, encoding="utf-8")
    return "+ bot/main.py ga mock router'lari qo'shildi"


def _web_server() -> str:
    if not WEB_SERVER.exists():
        return f"  ! {WEB_SERVER} topilmadi — Mini App varaqasi ishlamaydi"

    matn = WEB_SERVER.read_text(encoding="utf-8")
    if BELGI in matn:
        return "= webapp/server.py allaqachon ulangan"

    if "app = FastAPI" not in matn:
        return "✗ webapp/server.py da `app = FastAPI` topilmadi — qo'lda ulash kerak"

    WEB_SERVER.write_text(matn.rstrip() + "\n" + WEB_QOSIMCHA, encoding="utf-8")
    return "+ webapp/server.py ga mock API va /mock sahifasi qo'shildi"


def main() -> None:
    for xabar in (_bot_main(), _web_server()):
        print("▶", xabar)
        if xabar.startswith("✗"):
            raise SystemExit(1)


if __name__ == "__main__":
    main()
