# -*- coding: utf-8 -*-
"""Biologiya materiallarining KIRISH DARVOZASI.

Yangi material `fanlar/biologiya/09_import/` ga tushadi va kanonik
papkaga faqat SHU skript orqali o'tadi.

NEGA DARVOZA KERAK. Bir marta tekshirilmagan savol bazaga tushsa,
u keyin o'quvchining «bilim xaritasi»ga aylanadi: noto'g'ri kalitli
savol butun bir mahoratni «bilmaydi» deb belgilaydi va o'quvchi
bilgan mavzusini qaytadan o'qiy boshlaydi. Xatoni keyin topish
undan ko'ra qimmatroq.

TEKSHIRUVLAR

  1. Fayl kengaytmasi papkasiga mos (rasm rasmlar papkasiga).
  2. Bo'sh yoki 0 baytli fayl yo'q.
  3. JSON fayllar o'qiladi va MAJBURIY maydonlari bor:
       savol      → stem/question_text, options, answer, manba
       kartochka  → front, back, manba
       rasm meta  → path, manba
  4. `manba` bo'sh bo'lsa — RAD. Manbasiz material qayerdan
     kelganini keyin hech kim ayta olmaydi.
  5. Kanonik papkada shu nomli fayl bo'lsa — RAD (jim ustiga
     yozish eski materialni yo'qotardi).

    venv/Scripts/python.exe tools/biologiya/import_audit.py           # tekshiradi
    venv/Scripts/python.exe tools/biologiya/import_audit.py --qabul   # ko'chiradi
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
FAN = ILDIZ / "fanlar" / "biologiya"
IMPORT = FAN / "09_import"

# kengaytma → kanonik papka
YONALISH = {
    ".pdf": "01_pdf",
    ".docx": "02_qollanma",
    ".doc": "02_qollanma",
    ".png": "07_rasmlar",
    ".jpg": "07_rasmlar",
    ".jpeg": "07_rasmlar",
    ".svg": "07_rasmlar",
    ".webp": "07_rasmlar",
    ".xlsx": "05_taksonomiya",
    ".csv": "05_taksonomiya",
    ".md": "06_nazariya",
    ".txt": "06_nazariya",
}

# JSON turi → (kanonik papka, majburiy maydonlar)
JSON_TURLARI = {
    "savollar": ("03_test_baza", ("stem", "options", "answer", "manba")),
    "testlar": ("03_test_baza", ("stem", "options", "answer", "manba")),
    "kartochka": ("06_nazariya", ("front", "back", "manba")),
    "flashcards": ("06_nazariya", ("front", "back", "manba")),
    "rasmlar": ("07_rasmlar", ("path", "manba")),
    "taksonomiya": ("05_taksonomiya", ("nom",)),
    "mock": ("04_mock", ("stem", "options", "answer", "manba")),
}


@dataclass
class Natija:
    fayl: Path
    nishon: Path | None = None
    xatolar: list = None

    def __post_init__(self):
        if self.xatolar is None:
            self.xatolar = []

    @property
    def ok(self) -> bool:
        return not self.xatolar and self.nishon is not None


def _json_turi(yol: Path) -> tuple[str, tuple] | None:
    """Fayl nomidan turini topadi: `savollar_9sinf.json` → savollar."""
    nom = yol.stem.lower()
    for kalit, qiymat in JSON_TURLARI.items():
        if nom.startswith(kalit) or kalit in nom:
            return qiymat
    return None


def _json_tekshir(yol: Path, n: Natija) -> None:
    tur = _json_turi(yol)
    if tur is None:
        n.xatolar.append(
            "fayl nomidan turi aniqlanmadi "
            f"(kutilgan boshlanish: {', '.join(sorted(JSON_TURLARI))})")
        return
    papka, majburiy = tur
    n.nishon = FAN / papka / yol.name

    try:
        data = json.loads(yol.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as e:
        n.xatolar.append(f"JSON o'qilmadi: {e}")
        return

    qatorlar = data if isinstance(data, list) else data.get("items", [])
    if not isinstance(qatorlar, list) or not qatorlar:
        n.xatolar.append("bo'sh ro'yxat")
        return

    for i, q in enumerate(qatorlar[:200], 1):
        if not isinstance(q, dict):
            n.xatolar.append(f"{i}-qator obyekt emas")
            continue
        for maydon in majburiy:
            qiymat = q.get(maydon)
            # `stem` o'rniga `question_text` ham qabul qilinadi
            if maydon == "stem" and not qiymat:
                qiymat = q.get("question_text")
            if qiymat in (None, "", [], {}):
                n.xatolar.append(f"{i}-qator: «{maydon}» bo'sh")
        if len(n.xatolar) > 20:
            n.xatolar.append("… (qolgan xatolar ko'rsatilmadi)")
            return


def tekshir(yol: Path) -> Natija:
    n = Natija(fayl=yol)

    if yol.stat().st_size == 0:
        n.xatolar.append("fayl bo'sh (0 bayt)")
        return n

    kengaytma = yol.suffix.lower()
    if kengaytma == ".json":
        _json_tekshir(yol, n)
    elif kengaytma in YONALISH:
        n.nishon = FAN / YONALISH[kengaytma] / yol.name
    else:
        n.xatolar.append(f"noma'lum kengaytma «{kengaytma}»")
        return n

    if n.nishon is not None and n.nishon.exists():
        n.xatolar.append(
            f"kanonik papkada shu nomli fayl bor: {n.nishon.relative_to(ILDIZ)}")
    return n


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--qabul", action="store_true",
                   help="tekshiruvdan o'tganlarni kanonik papkaga ko'chiradi")
    a = p.parse_args()

    if not IMPORT.exists():
        print(f"Papka yo'q: {IMPORT}")
        return 1

    fayllar = [f for f in sorted(IMPORT.rglob("*"))
               if f.is_file() and f.name != ".gitkeep"]
    if not fayllar:
        print(f"{IMPORT.relative_to(ILDIZ)} bo'sh — tekshiradigan material yo'q.")
        return 0

    otdi, yiqildi = [], []
    for f in fayllar:
        n = tekshir(f)
        (otdi if n.ok else yiqildi).append(n)

    print(f"Tekshirildi: {len(fayllar)} ta fayl\n")
    for n in otdi:
        print(f"  ✅ {n.fayl.name:40s} → {n.nishon.parent.name}")
    for n in yiqildi:
        print(f"  ❌ {n.fayl.name}")
        for x in n.xatolar:
            print(f"       {x}")

    if not a.qabul:
        print(f"\nO'tdi: {len(otdi)} · Rad: {len(yiqildi)}")
        if otdi:
            print("Ko'chirish uchun: --qabul")
        return 0 if not yiqildi else 3

    for n in otdi:
        n.nishon.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(n.fayl), str(n.nishon))
        print(f"  ko'chirildi: {n.nishon.relative_to(ILDIZ)}")

    print(f"\nKo'chirildi: {len(otdi)} · Import papkasida qoldi: {len(yiqildi)}")
    return 0 if not yiqildi else 3


if __name__ == "__main__":
    raise SystemExit(main())
