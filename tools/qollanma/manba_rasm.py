# -*- coding: utf-8 -*-
"""Wikimedia Commons'dan HAQIQIY manba rasmlarini yuklab oladi.

NEGA KERAK. Qo'llanma varaqasidagi rasm uch manbadan keladi:

  1. darslikning o'zi   (`rasm_ajrat.py`) — birinchi tanlov;
  2. Commons manbasi    (SHU FAYL)      — darslikda yo'q, lekin
     dunyoda HAQIQIY surati bor obyektlar: Teshiktosh g'ori,
     neandertal bolaning kalla suyagi, Narmer palitrasi;
  3. AI illyustratsiya  (`mavzu_rasm.py`) — faqat mavhum sahna uchun.

Foydalanuvchi talabi (2026-09-04): aniq nomlangan yodgorlik yoki
topilma uchun AI rasm YARAMAYDI — u soxta obyekt chizadi. Bunday
katakka faqat haqiqiy muzey/arxiv surati qo'yiladi.

Har yuklangan rasm uchun litsenziya va muallif `manba_royxati.json`
ga yoziladi — bu foydalanish huquqining isboti.

    python tools/qollanma/manba_rasm.py --royxat
    python tools/qollanma/manba_rasm.py --yukla
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
CHIQISH = ILDIZ / "data" / "qollanma_rasmlari"
ROYXAT = ILDIZ / "data" / "manba_royxati.json"

API = "https://commons.wikimedia.org/w/api.php"
UA = "UzzehnQollanma/1.0 (ta'lim qo'llanmasi; rabbimovilyos@yahoo.com)"

# Kerakli rasm -> Commons fayl nomi. Fayl nomi QO'LDA tanlangan:
# qidiruv natijasi ko'rilib, obyektga aynan mos tushgani olingan.
# «Скалы Тешик-Таш 01.jpg» ATAYIN OLINMAYDI. Nomi mos, lekin surat
# Qorachoy-Cherkesdagi (Rossiya) Teshik-Tash qoyasi bo'lishi mumkin —
# tavsifda davlat yozilmagan, manzarasi Kavkazniki. O'zbekistondagi
# Boysun g'ori deb qo'yish o'quvchiga soxta joy ko'rsatgan bo'lardi.
KERAK = {
    "manba_teshiktosh_bola.jpg":
        "File:Skull of Teshik-Tash Boy.jpg",
    "manba_chopper.jpg":
        "File:Galet MHNT PRE.2009.0.200.1.jpg",
    "manba_orta_paleolit.jpg":
        "File:Stone industrie, Mousterian, Welcome to the Neandertals, Brno, 187906.jpg",
    "manba_narmer_palitrasi.jpg":
        "File:Narmer Palette.jpg",
    "manba_qadimgi_manzilgoh.jpg":
        "File:Jarkutan,Chilhujra,south.jpg",
    "manba_duradgorlar.jpg":
        "File:Maler der Grabkammer der Bildhauer Nebamun und Ipuki 004.jpg",
    # ── 5-10-mavzular (2026-09-04) ──────────────────────────────
    # Darslikning O'Z rasmlari (`rasm_ajrat.py`, 26-42-betlar) bu
    # mavzularni deyarli to'liq qopladi. Quyidagi beshtasi darslik
    # MATNIDA nomlangan, lekin surati berilmagan obyektlar — ular
    # uchun AI rasm yaramaydi, chunki obyekt aniq va mavjud.
    "manba_temir_xanjar.jpg":            # 5-§: «Tutanxamon maqbarasidan topilgan»
        "File:Kairo Museum Eisendolch Tutanchamun 01.jpg",
    "manba_papirus.jpg":                 # 6-§ va 10-§: papirus o'simligi
        "File:Cyperus papyrus kz07.jpg",
    "manba_apis.jpg":                    # 8-§: Ptahning yerdagi qiyofasi Apis
        "File:Apis Bull Statuette MET 17.190.62 front.jpg",
    "manba_tutanxamon_niqob.jpg":        # 9-§: «Tutanxamon. Oltin niqob»
        "File:Golden Mask of Tutankhamu00 (27).jpg",
    "manba_shampolyon.jpg":              # 10-§: iyerogliflar sirini ochgan olim
        "File:Jean-François Champollion, by Léon Cogniet.jpg",
}

KENGLIK = 1200


def _api(params: dict) -> dict:
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def _tozala(s: str) -> str:
    """extmetadata HTML qaytaradi — teglarni olib tashlaydi."""
    import re
    return re.sub(r"<[^>]+>", "", s or "").strip()


def malumot(commons_nom: str) -> dict | None:
    d = _api({
        "action": "query", "format": "json", "titles": commons_nom,
        "prop": "imageinfo", "iiprop": "url|size|extmetadata",
        "iiurlwidth": KENGLIK,
    })
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        if "missing" in p:
            return None
        ii = (p.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata", {}) or {}
        return {
            "commons": p.get("title"),
            "url": ii.get("thumburl") or ii.get("url"),
            "sahifa": ii.get("descriptionurl"),
            "litsenziya": _tozala((em.get("LicenseShortName", {}) or {}).get("value")),
            "muallif": _tozala((em.get("Artist", {}) or {}).get("value")),
            "tavsif": _tozala((em.get("ImageDescription", {}) or {}).get("value"))[:300],
        }
    return None


def yukla() -> list[dict]:
    CHIQISH.mkdir(parents=True, exist_ok=True)
    royxat = json.loads(ROYXAT.read_text(encoding="utf-8")) if ROYXAT.exists() else {}
    natija = []
    for fayl, commons_nom in KERAK.items():
        m = malumot(commons_nom)
        if not m or not m["url"]:
            print("!! TOPILMADI:", commons_nom)
            continue
        yol = CHIQISH / fayl
        req = urllib.request.Request(m["url"], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            yol.write_bytes(r.read())
        royxat[fayl] = m
        natija.append({"fayl": fayl, "kb": yol.stat().st_size // 1024, **m})
        print("OK  %-32s %6d KB  %s" % (fayl, yol.stat().st_size // 1024,
                                        m["litsenziya"]))
    ROYXAT.write_text(json.dumps(royxat, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    return natija


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yukla", action="store_true")
    p.add_argument("--royxat", action="store_true")
    a = p.parse_args(argv)
    if a.yukla:
        yukla()
        print("\nManba ro'yxati:", ROYXAT)
        return 0
    if ROYXAT.exists():
        for k, v in json.loads(ROYXAT.read_text(encoding="utf-8")).items():
            print("%-32s %-16s %s" % (k, v.get("litsenziya"), v.get("sahifa")))
    else:
        print("Ro'yxat hali yo'q — avval --yukla")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
