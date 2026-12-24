"""Yagona narx manbai: narxlar.json. Uni UZZEHN Control Center («Mahsulotlar va narxlar») yozadi.
Bot, sayt va postlar narxni shu fayldan oladi. Fayl o'zgarsa — keyingi chaqiriqda yangisi o'qiladi, botni qayta yoqish shart emas."""
import json, logging, os
YOL = os.environ.get("NARX_FAYL", "/var/www/uzzehn-site/assets/narxlar.json")
_DEF = {"kurs_oy": 199000, "kurs_2oy": 343000, "kitob": 39000, "teacher_book": 49000,
        "bot_premium_oy": 49000, "bot_premium_birinchi_oy": 39000, "bot_premium_2fan": 89000,
        "kurs_intensiv_tarix": 119000, "kurs_intensiv_geografiya": 119000}
_kesh = {"mtime": None, "d": None}
ZAXIRA = os.environ.get("NARX_OXIRGI", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../data/narxlar_oxirgi.json"))
_log = logging.getLogger(__name__)

def _tekshir(d) -> dict:
    """Buzuq qiymatli fayl butunlay rad etiladi: noto'g'ri narxda sotilgandan ko'ra oxirgi to'g'ri narx qoladi."""
    if not isinstance(d, dict) or not d.get("kitob") or not d.get("kurs_oy"):
        raise ValueError("narxlar to'liq emas")
    for k, v in d.items():
        if k not in ("versiya", "yangilandi", "izoh") and (type(v) is not int or not 1000 <= v <= 100_000_000):
            raise ValueError(f"{k} narxi noto'g'ri")
    return d

def hammasi() -> dict:
    try:
        m = os.stat(YOL).st_mtime_ns
        if m == _kesh["mtime"]:
            return _kesh["d"]
        d = _tekshir(json.load(open(YOL, encoding="utf-8")))
        _kesh.update(mtime=m, d={**{k: v for k, v in _DEF.items() if not k.startswith("kurs_intensiv")}, **d})       # intensiv faylda yo'q bo'lsa — sotuvdan olingan
        try:
            with open(ZAXIRA + ".tmp", "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
            os.replace(ZAXIRA + ".tmp", ZAXIRA)
        except OSError:
            _log.warning("oxirgi narxlar nusxasi saqlanmadi")
    except Exception:
        _log.exception("narxlar.json o'qilmadi, oxirgi to'g'ri narxlar ishlatilmoqda")
        if _kesh["d"] is None:
            try:
                _kesh["d"] = {**_DEF, **_tekshir(json.load(open(ZAXIRA, encoding="utf-8")))}
            except Exception:
                _kesh["d"] = dict(_DEF)
    return _kesh["d"]

def get(kalit: str, fan: str = None) -> int:
    """Fanning alohida narxi bo'lsa — o'sha, bo'lmasa umumiy narx."""
    d = hammasi()
    x = (fan and d.get(f"{kalit}_{fan}")) or d.get(kalit) or 0
    return int(x)

def bor(kalit: str, fan: str = None) -> bool:
    return get(kalit, fan) > 0

def som(kalit: str, fan: str = None) -> str:
    return f"{get(kalit, fan):,}".replace(",", " ")

def html(kalit: str, fan: str = None) -> str:
    """Chegirma yoki e'lon narxi bo'lsa: <s>eski</s> yangi. Bo'lmasa faqat narx."""
    d = hammasi()
    e = (fan and d.get(f"{kalit}_{fan}_eski")) or (None if fan and d.get(f"{kalit}_{fan}") else d.get(f"{kalit}_eski"))
    return (f"<s>{e:,}</s> ".replace(",", " ") if e and e > get(kalit, fan) else "") + som(kalit, fan)

FAN = {4: "fizika", 5: "tarix", 9: "geografiya", 8: "onatili", 7: "biologiya", 1: "matematika"}

def fani(user):
    """O'quvchi turgan fanning narxlar.json'dagi nomi."""
    return FAN.get(getattr(user, "current_subject_id", None))

def uchun(pkg, user) -> int:
    """To'lov oynasidagi summa: tarif fanga bog'lanmagan bo'lsa, o'quvchi turgan fanning narxi olinadi."""
    if isinstance(pkg, Paket) and not pkg.fan:
        return get(pkg.kalit, fani(user))
    return int(pkg["price"])

class Paket(dict):
    """Tarif: `price` har o'qilganda fayldagi amaldagi narxni beradi."""
    def __init__(self, kalit, fan=None, **kw):
        super().__init__(price=get(kalit, fan), **kw); self.kalit, self.fan = kalit, fan
    def __getitem__(self, k):
        return get(self.kalit, self.fan) if k == "price" else super().__getitem__(k)
    def get(self, k, d=None):
        return self[k] if k == "price" else super().get(k, d)
