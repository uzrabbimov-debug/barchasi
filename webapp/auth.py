"""Telegram WebApp initData validation (HMAC-SHA256)."""
import hashlib
import hmac
import json
import logging
import time
from urllib.parse import parse_qsl
from typing import Optional, Tuple

from bot.config import settings

log = logging.getLogger(__name__)


def tekshir(init_data: str,
            max_age_seconds: int = 86400) -> Tuple[Optional[dict], str]:
    """initData ni tekshiradi va SABABINI ham qaytaradi.

    Ilgari bu funksiya har xil nosozlikda bir xil `None` qaytarardi:
    imzo mos kelmadimi, muddat o'tdimi yoki token boshqamiy — bilib
    bo'lmasdi. O'quvchi esa «kirish tasdiqlanmadi» degan bir xil
    yozuvni ko'rardi va biz sababini topa olmasdik.

    Qaytaradi: (user, sabab). `user` bo'lsa — hammasi joyida.
    """
    if not init_data:
        return None, "init_data_yoq"
    if not settings.BOT_TOKEN:
        return None, "server_tokensiz"

    try:
        parsed = dict(parse_qsl(init_data, strict_parsing=True))
    except Exception:
        return None, "buzuq_format"

    received_hash = parsed.pop("hash", None)
    if not received_hash:
        return None, "imzo_yoq"

    try:
        auth_date = int(parsed.get("auth_date", "0"))
    except ValueError:
        return None, "sana_buzuq"
    if auth_date == 0:
        return None, "sana_yoq"
    yosh = time.time() - auth_date
    if yosh < -300:
        return None, "sana_kelajakda"
    if yosh > max_age_seconds:
        return None, f"eskirgan_{int(yosh // 3600)}soat"

    data_check = "\n".join(f"{k}={v}" for k, v in sorted(parsed.items()))
    secret_key = hmac.new("WebAppData".encode(),
                          settings.BOT_TOKEN.encode(), hashlib.sha256).digest()
    computed = hmac.new(secret_key, data_check.encode(),
                        hashlib.sha256).hexdigest()
    if not hmac.compare_digest(computed, received_hash):
        return None, "imzo_mos_emas"

    try:
        user_data = json.loads(parsed.get("user", "{}"))
    except Exception:
        return None, "user_buzuq"
    if not user_data.get("id"):
        return None, "user_yoq"

    return user_data, "ok"


def validate_init_data(init_data: str,
                       max_age_seconds: int = 86400) -> Optional[dict]:
    """Eski nomdagi qisqa shakl — sababni jurnalga yozadi."""
    user, sabab = tekshir(init_data, max_age_seconds)
    if user is None:
        log.warning("initData tekshiruvidan o'tmadi: %s", sabab)
    return user
