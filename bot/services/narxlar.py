"""Yagona narx manbai: saytdagi assets/narxlar.json (18.11.2026).
Bot, sayt va postlar narxni shu fayldan oladi. Fayl o'zgarsa — keyingi chaqiriqda yangisi o'qiladi."""
import json, os
YOL = "/var/www/uzzehn-site/assets/narxlar.json"
_DEF = {"kurs_oy": 199000, "kurs_2oy": 343000, "kitob": 39000, "teacher_book": 49000,
        "bot_premium_oy": 49000, "bot_premium_birinchi_oy": 39000, "bot_premium_2fan": 89000}
_kesh = {"mtime": None, "d": dict(_DEF)}

def hammasi() -> dict:
    try:
        m = os.path.getmtime(YOL)
        if m != _kesh["mtime"]:
            d = dict(_DEF); d.update(json.load(open(YOL, encoding="utf-8")))
            _kesh.update(mtime=m, d=d)
    except Exception:
        pass
    return _kesh["d"]

def get(kalit: str) -> int:
    return int(hammasi().get(kalit) or _DEF.get(kalit) or 0)

def som(kalit: str) -> str:
    return f"{get(kalit):,}".replace(",", " ")
