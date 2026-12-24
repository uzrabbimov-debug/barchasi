"""Narx ko‘rsatadigan tizimlar: ulardan amaldagi narxni o‘qish va tasdiqlangan narxni ularga yozish.

Yo‘llar muhit o‘zgaruvchisidan olinadi, shuning uchun sinovda haqiqiy fayllar o‘rniga nusxalari ishlatiladi.
Yozish faqat NARX_UZATISH=1 bo‘lsa yoqiladi. Kanal postlari faqat egasi tasdiqlagach tahrirlanadi (narx_post), reklama matnlariga hech qachon tegilmaydi.
"""
from __future__ import annotations

import datetime as dt
import fcntl
import json
import logging
import os
import re
import shutil
import sqlite3
import tempfile
import time
from contextlib import closing, contextmanager
from pathlib import Path

log = logging.getLogger("moliya.narx")

FAN_KOD = {1: "matematika", 4: "fizika", 5: "tarix", 7: "biologiya", 8: "onatili", 9: "geografiya"}
KITOB_FAN = {"fizika": 4, "tarix": 5, "geografiya": 9, "biologiya": 7}
TIZIMLAR = {
    "fayl": ("Yagona narx fayli", "Bot tariflari, to‘lov summasi, qo‘llanmalar do‘koni va sayt shu fayldan o‘qiydi", "avto"),
    "tarif": ("Bot bazasidagi tariflar", "Admin paneli va sotuv daftari", "avto"),
    "banner": ("Bot sotuv bannerlari", "Yangi banner o‘zi chiziladi, eskisi bilan solishtirib tasdiqlaysiz", "tasdiq"),
    "kanal": ("Telegram kanallari", "Eski narxli postlar topiladi, tasdiqlasangiz bot tahrirlaydi", "tasdiq"),
    "reklama": ("Meta reklama va Instagram", "Reklama matnidagi narx Ads Manager’da qo‘lda almashtiriladi", "qolda"),
}
TARIF = {"prem_1m": "kurs_oy", "prem_2m": "kurs_2oy"}


def yol(nom: str) -> Path:
    ildiz = Path(os.environ.get("NARX_ILDIZ", "/root/uzzehn"))
    return {"fayl": Path(os.environ.get("NARX_FAYL", "/var/www/uzzehn-site/assets/narxlar.json")),
            "baza": Path(os.environ.get("NARX_BAZA", str(ildiz / "data/ai_ustoz.db"))),
            "katalog": ildiz / "data/qollanma/katalog.json", "banner": ildiz / "data/banner/sotuv/matnlar.json",
            "premium": ildiz / "bot/handlers/sotuv/premium.py", "tez": ildiz / "bot/handlers/sotuv/tez_sotuv.py", "panel": ildiz / "bot/handlers/sotuv/sotuv_panel.py",
            "qollanma": ildiz / "bot/handlers/sotuv/qollanma.py", "sayt": Path(os.environ.get("NARX_SAYT", "/var/www/uzzehn-site/index.html"))}[nom]


def yoqilgan() -> bool:
    return os.environ.get("NARX_UZATISH") == "1"


def _json(nom):
    return json.loads(yol(nom).read_text(encoding="utf-8"))


def _kod(nom):
    try:
        return yol(nom).read_text(encoding="utf-8")
    except OSError:
        return ""


def _son(s):
    return int(re.sub(r"\D", "", s))


# ───────────────────────── O‘qish ─────────────────────────
def oqi() -> tuple[list[dict], list[dict]]:
    """Har bir tizim hozir qaysi narxni ko‘rsatayotgani. Qaytaradi: (kuzatuvlar, tizimlar holati)."""
    out, holat = [], []

    def q(platforma, joy, kalit, narx, fan=None, eski=None, izoh=None, havola=None, sana=None):
        out.append({"sana": sana, "platforma": platforma, "joy": joy, "kalit": kalit, "fan_id": fan, "narx": narx * 100 if narx is not None else None, "eski_narx": eski * 100 if eski else None, "izoh": izoh, "havola": havola})

    def bolim(nom, fn):
        try:
            n = len(out)
            fn()
            holat.append({"nomi": nom, "ok": True, "soni": len(out) - n})
        except Exception as e:  # noqa: BLE001 — bitta manba o‘qilmasa, qolganlari ko‘rinaveradi
            holat.append({"nomi": nom, "ok": False, "xato": "o‘qilmadi"})
            log.warning("narx manbasi o‘qilmadi: %s: %r", nom, e)

    F = _F = {}

    def fayl():
        F.update(_json("fayl"))

    def sayt():
        html, url, F = _kod("sayt"), "https://uzzehn.uz", dict(_F)
        if os.environ.get("NARX_SAYT_URL"):                      # mijoz ko‘radigan jonli sahifa: fayl nusxasi emas, serverning javobi
            import urllib.request
            url = os.environ["NARX_SAYT_URL"].rstrip("/")
            html = urllib.request.urlopen(url + "/", timeout=15).read(2_000_000).decode("utf-8", "replace")
            F = json.loads(urllib.request.urlopen(url + "/assets/narxlar.json", timeout=15).read(200_000))
        if not html:
            raise FileNotFoundError("sayt sahifasi")
        for k in ("kurs_oy", "kurs_2oy"):
            for fan in (5, 4, 9):
                kf = f"{k}_{FAN_KOD[fan]}"
                if f'data-narx="{kf}"' in html or f'data-narx="{k}"' in html:
                    q("Sayt", "Kurslar bo‘limi", k, int(F.get(kf) or F[k]) if f'data-narx="{kf}"' in html else int(F[k]), fan, havola=url + "/#kurslar")
        for belgi, fan in (("tarix", 5), ("fizika", 4), ("geo", 9), ("bio", 7)):
            i = html.find(f'data-g="{belgi}"')
            if i < 0:
                continue
            blok = html[i:i + 1200]
            kk = re.search(r'data-narx="(kitob(?:_\w+)?)"', blok)
            if kk:
                q("Sayt", "Qo‘llanmalar bo‘limi", "kitob", int(F.get(kk[1]) or F["kitob"]), fan, havola=url + "/#qollanmalar")
            m = re.search(r'class="p alt"><b>(.*?)</b><span>(.*?)</span>', blok, re.S)
            if m:
                k = re.search(r'data-narx="(toplam_\w+)"', m[1])
                q("Sayt", "Qo‘llanmalar bo‘limi", "toplam", int(F[k[1]]) if k and F.get(k[1]) else _son(re.sub(r"<.*?>", "", m[1])), fan, izoh=re.sub(r"<.*?>", "", m[2]).strip() + (" (saytda 2 kitob, botda 3 kitob)" if belgi == "fizika" else ""), havola=url + "/#qollanmalar")

    def bot():
        kod = _kod("premium")
        for k in ("bot_premium_birinchi_oy", "bot_premium_2fan"):
            q("Bot", "Tariflar sahifasi", k, int(F[k]))
        fanli = "_narx.uchun(pkg, user)" in kod and "premium_packages_kb(_narx.fani(user))" in kod                 # yangilangan bot summani o‘quvchi turgan fan bo‘yicha oladi
        for k in ("kurs_oy", "kurs_2oy", "bot_premium_oy"):
            for fan, f in FAN_KOD.items():
                q("Bot", "Tariflar sahifasi", k, int(F.get(f"{k}_{f}") or F[k]) if fanli else int(F[k]), fan)
        for kk, fan in (("int_tarix", 5), ("int_geo", 9)):
            m = re.search(rf'PACKAGES\["{kk}"\]\s*=\s*\{{.*?"price":\s*([\d_]+|[^,]+),', kod, re.S)
            narx = _son(m[1]) if m and re.fullmatch(r"[\d_]+", m[1]) else int(F.get(f"kurs_intensiv_{FAN_KOD[fan]}") or 0) if 'Paket("kurs_intensiv"' in kod else None
            if narx:
                q("Bot", "Tariflar sahifasi", "kurs_intensiv", narx, fan, eski=int(F.get(f"kurs_intensiv_{FAN_KOD[fan]}_eski") or 0) or (599000 if "<s>599 000</s>" in kod else None))

    def katalog():
        d, kod = _json("katalog"), _kod("qollanma")
        eskicha = "def narx(kod=None" not in kod                     # yangilanmagan bot to‘plamni o‘zi hisoblaydi
        for f, x in d["fanlar"].items():
            fan, n = KITOB_FAN.get(f), len(x["kitoblar"])
            kitob = int(d["narx"]) if eskicha else int(F.get(f"kitob_{f}") or F["kitob"])
            if not fan:
                continue
            q("Bot", "Qo‘llanmalar do‘koni", "kitob", kitob, fan)
            if any(b["id"] == "fx3" for b in x["kitoblar"]):
                q("Bot", "Qo‘llanmalar do‘koni", "teacher_book", kitob if eskicha else int(F["teacher_book"]), fan)
            s = n * kitob - (50000 if n >= 6 else 0)
            q("Bot", "Qo‘llanmalar do‘koni", "toplam", s if eskicha else int(F.get(f"toplam_{f}") or s), fan, izoh=f"{n} kitob")

    def tolov():
        with closing(sqlite3.connect(yol("baza").resolve().as_uri() + "?mode=ro", uri=True)) as c:
            for kod, summa, oxirgi in c.execute("""SELECT package_code, amount_uzs, MAX(created_at) FROM payments WHERE amount_uzs>0 AND created_at>=date('now','-30 day') GROUP BY package_code"""):
                k, fan = {"prem_1oy": ("kurs_oy", None), "prem_2oy": ("kurs_2oy", None), "int_tarix": ("kurs_intensiv", 5), "int_geo": ("kurs_intensiv", 9)}.get(kod, (None, None))
                if kod.startswith("bp2:"):
                    k = "bot_premium_2fan"
                elif kod.startswith("bp1:"):
                    k = "bot_premium_birinchi_oy" if summa * 1 == int(F.get("bot_premium_birinchi_oy", 0)) else "bot_premium_oy"
                if k and not any(o["platforma"] == "To‘lov sahifasi" and o["kalit"] == k and o["fan_id"] == fan for o in out):
                    q("To‘lov sahifasi", "Botda yaratilgan oxirgi hisob", k, summa, fan, sana=str(oxirgi)[:10])

    def tariflar():
        with closing(sqlite3.connect(yol("baza").resolve().as_uri() + "?mode=ro", uri=True)) as c:
            for kod, narx in c.execute("SELECT code,price FROM tariffs WHERE is_active=1 AND price>0"):
                q("Bot admini", "Tariflar jadvali", {**TARIF, "intensiv": "kurs_intensiv"}.get(kod, kod), int(narx), izoh="«Intensiv kurs» tarifi" if kod == "intensiv" else None)

    def tez():
        kod = _kod("tez")
        ulangan = "def mahsulotlar(" in kod                    # yangilangan bot tugmalarni ham narx faylidan yig‘adi
        for belgi, k, fan in (("q1", "kitob", None), ("at", "teacher_book", 4), ("oy", "kurs_oy", None), ("in", "kurs_intensiv", 5), ("in", "kurs_intensiv", 9)):
            if ulangan and k in ("kitob", "kurs_oy"):
                for f_, n_ in FAN_KOD.items():
                    if F.get(f"{k}_{n_}"):
                        q("Bot admini", "«Tez sotuv» tugmalari", k, int(F[f"{k}_{n_}"]), f_)
                continue
            m = None if ulangan else re.search(rf'\("{belgi}",.*?,\s*([\d_]+)\)', kod)
            narx = _son(m[1]) if m else int(F.get(f"{k}_{FAN_KOD[fan]}" if k == "kurs_intensiv" else k) or 0) if ulangan else 0
            if narx:
                q("Bot admini", "«Tez sotuv» tugmalari", k, narx, fan, izoh="«Intensiv» tugmasi" if belgi == "in" else None)

    def banner():
        turi = {"intensiv": "kurs_intensiv", "qollanma": "kitob", "premium": "bot_premium_birinchi_oy", "kurs": "kurs_oy"}
        fanlar = {v: k for k, v in FAN_KOD.items()}
        for x in _json("banner"):
            if x["tur"] == "qollanma" and x["fan"] == "onatili":
                q("Bot bannerlari", "Sotuv bannerlari", "toplam_asar", _son(x["price"]), 8, izoh=x.get("note"))
            elif x["tur"] in turi:
                q("Bot bannerlari", "Sotuv bannerlari", turi[x["tur"]], _son(x["price"]), fanlar.get(x["fan"]))

    bolim("Yagona narx fayli", fayl)
    for nom, fn in (("Sayt uzzehn.uz", sayt), ("Bot tariflari", bot), ("Bot qo‘llanmalar do‘koni", katalog), ("Bot to‘lov oynasi", tolov), ("Bot tariflar jadvali", tariflar), ("Admin «Tez sotuv»", tez), ("Bot bannerlari", banner)):
        bolim(nom, fn)
    return out, holat


def kutayotgan_hisoblar(guruh) -> int:
    """Oxirgi 7 kunda botda ochilgan, hali to‘lanmagan hisoblar: ularda eski summa ko‘rinib turadi. guruh: {(kalit, fan_id)}. Oylik kurs hisobida fan yozilmagan, u hamma fan bo‘yicha sanaladi."""
    q = set()
    for k, f in guruh:
        q |= {"kurs_oy": {"prem_1oy"}, "kurs_2oy": {"prem_2oy"}, "kurs_intensiv": {{5: "int_tarix", 9: "int_geo"}.get(f)}, "bot_premium_birinchi_oy": {"bp1:%"}, "bot_premium_oy": {f"bp1:{f}" if f else "bp1:%"}, "bot_premium_2fan": {"bp2:%"}}.get(k, set())
    q = sorted(x for x in q if x)
    if not q:
        return 0
    try:
        with closing(sqlite3.connect(yol("baza").resolve().as_uri() + "?mode=ro", uri=True, timeout=3)) as c:
            return c.execute("SELECT COUNT(*) FROM payments WHERE status='pending_payment' AND created_at>=datetime('now','-7 day') AND (" + " OR ".join("package_code LIKE ?" for _ in q) + ")", q).fetchone()[0]
    except sqlite3.Error:
        return 0


# ───────────────────────── Yozish ─────────────────────────
def _zaxira_papka() -> Path:
    papka = Path(os.environ.get("NARX_ZAXIRA") or Path(os.environ.get("NARX_ILDIZ", "/root/uzzehn")) / "backup/narx")      # sayt papkasidan tashqarida
    papka.mkdir(parents=True, exist_ok=True)
    return papka


def _zaxira(p: Path):
    papka = _zaxira_papka()
    z = papka / f"{p.name}.{dt.datetime.now():%Y%m%d_%H%M%S_%f}"
    shutil.copy2(p, z)
    for eski in sorted(papka.glob(p.name + ".*"))[:-30]:
        eski.unlink()
    return z


def _atomik(p: Path, d: dict):
    """Yarim yozilgan fayl hech qachon ko‘rinmaydi: avval yonida yoziladi, keyin o‘rniga qo‘yiladi."""
    huquq = p.stat().st_mode & 0o777 if p.exists() else 0o644
    fd, vaqtincha = tempfile.mkstemp(dir=p.parent, prefix=".narx_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(vaqtincha, huquq)
        os.replace(vaqtincha, p)
    except BaseException:
        Path(vaqtincha).unlink(missing_ok=True)
        raise


def fayl_oqi() -> dict | None:
    """Narx faylini tekshirib o‘qiydi; buzuq bo‘lsa None."""
    try:
        d = json.loads(yol("fayl").read_text(encoding="utf-8"))
        return d if isinstance(d, dict) and all(type(v) is int and 1000 <= v <= 10 ** 8 for k, v in d.items() if _NARX_KALITI.match(k)) and d.get("kitob") else None
    except (OSError, ValueError):
        return None


def _yoz_fayl(narxlar: dict) -> str:
    p = yol("fayl").resolve()
    d = fayl_oqi() or {}
    eski = {k: v for k, v in d.items() if _NARX_KALITI.match(k)}
    if eski == narxlar:
        return "o‘zgarish yo‘q"
    if p.exists():
        _zaxira(p)
    begona = {k: v for k, v in d.items() if k not in eski and k not in ("versiya", "yangilandi", "izoh")}
    ver = max(int(d.get("versiya") or 0) + 1, int(dt.datetime.now().timestamp()))       # doim o‘sadi, fayl yo‘qolganda ham
    _atomik(p, {**narxlar, **begona, "versiya": ver, "yangilandi": dt.datetime.now().isoformat(timespec="seconds"),
                "izoh": "Yagona narx manbai: UZZEHN Control Center, «Mahsulotlar va narxlar». Qo‘lda tahrirlanmaydi."})
    return f"{sum(1 for k, v in narxlar.items() if eski.get(k) != v)} ta narx yangilandi"


_NARX_KALITI = re.compile(r"(kurs_|kitob|teacher_book|bot_premium_|toplam|mock)")


def _tariflar(narxlar: dict) -> dict:
    out = {kod: narxlar[k] for kod, k in TARIF.items() if narxlar.get(k)}
    t, g = narxlar.get("kurs_intensiv_tarix"), narxlar.get("kurs_intensiv_geografiya")
    return out | ({"intensiv": t} if t and t == g else {})          # bitta umumiy tarif: ikki fan narxi teng bo‘lsagina


def _yoz_tarif(narxlar: dict) -> str:
    n = 0
    with closing(sqlite3.connect(yol("baza"), timeout=3)) as c:
        for kod, v in _tariflar(narxlar).items():
            n += c.execute("UPDATE tariffs SET price=?, updated_at=datetime('now') WHERE code=? AND price<>?", (int(v), kod, int(v))).rowcount
        c.commit()
    return f"{n} ta tarif yangilandi" if n else "o‘zgarish yo‘q"


YOZUVCHI = {"fayl": _yoz_fayl, "tarif": _yoz_tarif}


def farqi(narxlar: dict) -> list[tuple]:
    """Katalog bilan tizimlardagi haqiqiy holat farqi: [(joy, kalit, eski, yangi)]. Fayl qo‘lda o‘zgartirilgan bo‘lsa ham ko‘rinadi."""
    d = fayl_oqi() or {}
    bor = {k: v for k, v in d.items() if _NARX_KALITI.match(k)}
    out = [("Narx fayli", k, bor.get(k), v) for k, v in narxlar.items() if bor.get(k) != v] + [("Narx fayli", k, v, 0) for k, v in bor.items() if k not in narxlar]
    with closing(sqlite3.connect(yol("baza").resolve().as_uri() + "?mode=ro", uri=True, timeout=3)) as c:
        t = dict(c.execute("SELECT code,price FROM tariffs"))
    return out + [("Bot tariflari", k, t[k], v) for k, v in _tariflar(narxlar).items() if k in t and t[k] != v]


def mosmi(narxlar: dict) -> bool:
    try:
        return bool(fayl_oqi()) and not farqi(narxlar)
    except sqlite3.Error:
        return False


@contextmanager
def qulf():
    """Panel va bot jarayoni bir vaqtda yozmasin: eskirgan nusxa yangisining ustiga tushmaydi."""
    p = _zaxira_papka() / "uzatish.lock"
    with open(p, "w") as f:
        for i in range(50):
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                time.sleep(0.1)
        else:
            raise TimeoutError("boshqa uzatish tugamadi")
        yield


def yoz(narxlar: dict) -> list[dict]:
    """Har bir avtomatik tizimga yozadi. Biri xato bersa, qolganlari baribir yangilanadi va xato ko‘rsatiladi."""
    natija = []
    for t, fn in YOZUVCHI.items():
        if not yoqilgan():
            natija.append({"tizim": t, "holat": "xato", "natija": "Uzatish o‘chirilgan (NARX_UZATISH)"})
            continue
        try:
            natija.append({"tizim": t, "holat": "uzatildi", "natija": fn(narxlar)})
        except Exception as e:  # noqa: BLE001
            natija.append({"tizim": t, "holat": "xato", "natija": "Yozib bo‘lmadi, 5 daqiqada qayta uriniladi"})
            log.exception("narx uzatilmadi: %s", t)
    return natija
