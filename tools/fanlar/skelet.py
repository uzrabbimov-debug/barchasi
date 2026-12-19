# -*- coding: utf-8 -*-
"""Fan papkalari skeleti, README va manifest — qo'shimcha, xavfsiz.

Hech qanday faylni ko'chirmaydi va o'chirmaydi. Faqat:

  · `data/fanlar/<fan>/01_pdf … 99_archive` papkalarini yaratadi;
  · har fan ildizida `README.md` yozadi (kim uchun qaysi papka);
  · `manifest.json` da fayl sanog'ini yangilaydi.

Manifest har safar QAYTA hisoblanadi — u holat oynasi, tarix emas.
`README.md` esa mavjud bo'lsa qayta yozilmaydi: qo'lda qo'shilgan
izohlar yo'qolmasin (`--readme-yangila` bilan majburlash mumkin).

    venv/Scripts/python.exe tools/fanlar/skelet.py          # quruq
    venv/Scripts/python.exe tools/fanlar/skelet.py --yoz
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bot.services.kontent.fan_yollari import (  # noqa: E402
    FAN_PAPKALARI, FANLAR_ILDIZI, KATEGORIYALAR, KATEGORIYA_IZOHI,
    fan_ildizi, fan_yoli)

README_ANDOZA = """# {nom}

**Fan papkasi:** `{papka}`
**Bazadagi kodi (`subjects.code`):** `{kod}`
**Holati:** {holat}
**Oxirgi audit:** {sana}

## Papkalar

| papka | nima turadi |
|---|---|
{jadval}

## Import qoidasi

Yangi material **to'g'ridan-to'g'ri** kanonik papkaga (01–08)
tashlanmaydi. Tartib:

```
yangi fayl → 09_import/ → fan aniqlash → tur aniqlash →
dublikat tekshirish → sifat tekshirish → taksonomiyaga moslik →
mutaxassis/admin tasdig'i → kanonik papka
```

Import qilingan original nusxa `99_archive/imported_originals/` da
saqlanadi: savol bazaga o'tgandan keyin ham manba fayl, bet raqami
va savol raqami bo'yicha iz qolishi kerak.

Dublikat topilsa fayl **o'chirilmaydi** — tasdiqdan keyin
`99_archive/duplicates/` ga o'tadi.

## Manba izi

Savollar `question_bank` va `tests` jadvallarida `source`,
`source_file`, `page`, `question_no`, `image_path` maydonlari bilan
saqlanadi. Fayl ko'chirilganda bu qiymatlar yangi yo'lga
moslashtiriladi — savol qayerdan kelganini keyin ham tiklash
mumkin bo'lsin.

<!-- Bu fayl `tools/fanlar/skelet.py` tomonidan yaratilgan.
     Qo'lda tahrirlash mumkin: skript mavjud faylni qayta yozmaydi. -->
"""


def _sanoq(yol: Path) -> tuple[int, int]:
    """(fayl soni, umumiy hajm)."""
    soni = hajm = 0
    if not yol.exists():
        return 0, 0
    for f in yol.rglob("*"):
        if f.is_file():
            soni += 1
            try:
                hajm += f.stat().st_size
            except OSError:
                pass
    return soni, hajm


def _fan_nomi(papka: str) -> str:
    return {"matematika": "Matematika", "fizika": "Fizika",
            "tarix": "Tarix", "biologiya": "Biologiya",
            "ona_tili": "Ona tili"}.get(papka, papka.title())


def _holat(kod: str) -> str:
    """Fan botda ochiqmi — bazadan o'qiydi (baza bo'lmasa `?`)."""
    import sqlite3

    baza = Path(__file__).resolve().parents[2] / "data" / "ai_ustoz.db"
    if not baza.exists():
        return "?"
    try:
        conn = sqlite3.connect(f"file:{baza}?mode=ro", uri=True)
        qator = conn.execute(
            "select is_active from subjects where code=?", (kod,)).fetchone()
        conn.close()
    except Exception:
        return "?"
    if qator is None:
        return "bazada yo'q"
    return "faol (o'quvchilarga ochiq)" if qator[0] else "tez orada (yopiq)"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--yoz", action="store_true")
    p.add_argument("--readme-yangila", action="store_true",
                   help="mavjud README.md ni ham qayta yozadi")
    a = p.parse_args()

    if not a.yoz:
        print("QURUQ YUGURISH — disk o'zgarmaydi.\n")

    sana = datetime.now().strftime("%Y-%m-%d")
    jadval = "\n".join(f"| `{k}` | {KATEGORIYA_IZOHI[k]} |" for k in KATEGORIYALAR)

    for papka, kod in FAN_PAPKALARI.items():
        ildiz = fan_ildizi(papka)
        yangi_papka = []
        for kategoriya in KATEGORIYALAR:
            yol = fan_yoli(papka, kategoriya)
            if not yol.exists():
                yangi_papka.append(kategoriya)
                if a.yoz:
                    yol.mkdir(parents=True, exist_ok=True)

        # README
        readme = ildiz / "README.md"
        readme_holat = "bor"
        if a.yoz and (not readme.exists() or a.readme_yangila):
            ildiz.mkdir(parents=True, exist_ok=True)
            readme.write_text(README_ANDOZA.format(
                nom=_fan_nomi(papka), papka=papka, kod=kod,
                holat=_holat(kod), sana=sana, jadval=jadval), encoding="utf-8")
            readme_holat = "yozildi"
        elif not readme.exists():
            readme_holat = "yoziladi"

        # Manifest — har safar qayta hisoblanadi
        kesim = {}
        jami_fayl = jami_hajm = 0
        for kategoriya in KATEGORIYALAR:
            soni, hajm = _sanoq(fan_yoli(papka, kategoriya))
            kesim[kategoriya] = {"files": soni, "bytes": hajm}
            jami_fayl += soni
            jami_hajm += hajm

        manifest = {
            "subject": papka,
            "display_name": _fan_nomi(papka),
            "subject_code": kod,
            "status": _holat(kod),
            "categories": kesim,
            "pdf_count": kesim["01_pdf"]["files"],
            "guide_count": kesim["02_qollanma"]["files"],
            "test_bank_count": kesim["03_test_baza"]["files"],
            "mock_count": kesim["04_mock"]["files"],
            "taxonomy_version": None,
            "total_files": jami_fayl,
            "total_bytes": jami_hajm,
            "updated_at": datetime.now().isoformat(timespec="seconds"),
        }
        if a.yoz:
            ildiz.mkdir(parents=True, exist_ok=True)
            (ildiz / "manifest.json").write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2),
                encoding="utf-8")

        print(f"{papka:12s} papka+{len(yangi_papka):2d}  README:{readme_holat:8s} "
              f"fayl={jami_fayl:6d}  {jami_hajm / 1e6:8.1f} MB")

    print(f"\nIldiz: {FANLAR_ILDIZI}")
    if not a.yoz:
        print("Quruq yugurish tugadi. Yozish: --yoz")
    return 0


if __name__ == "__main__":
    sys.exit(main())
