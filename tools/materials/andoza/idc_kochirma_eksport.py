# -*- coding: utf-8 -*-
"""IDC bob ko'chirmasini `fanlar/matematika/qollanma/` ga qo'yadi.

Ko'chirma `oquv_materiallari/matematika/IDC_geometriya_<N>-mavzu_asl.pdf`
da yasaladi, lekin kontentning yagona ombori `fanlar/` --- telegram
papkasini yig'adigan `idc_geo_telegram.py` ham, boshqa vositalar ham
o'sha yerdagi MANIFEST dan o'qiydi. Fayl ko'chirilib, manifest
yangilanmasa, ko'chirma hech qayerda ko'rinmaydi.

Papka yo'li slugdan qayta tuzilmaydi --- manifestdan o'sha qism-mavzuning
mavjud yozuvi topilib, uning papkasi olinadi. Slug qoidasi o'zgarsa ham
shu yo'l to'g'ri qoladi.

    python tools/materials/andoza/idc_kochirma_eksport.py 19
    python tools/materials/andoza/idc_kochirma_eksport.py 19 20 --tekshir
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from idc_boblar import BOBLAR  # noqa: E402

MATN = ILDIZ / "oquv_materiallari" / "matematika"
QOLLANMA = ILDIZ / "fanlar" / "matematika" / "qollanma"
MANIFEST = QOLLANMA / "MANIFEST.json"


def sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with yol.open("rb") as f:
        for bolak in iter(lambda: f.read(1 << 20), b""):
            h.update(bolak)
    return h.hexdigest()


def qism_papkasi(fayllar: list[dict], qism_id: int) -> str:
    """Shu qism-mavzuning manifestdagi papkasi (`.../qism-NN_slug`)."""
    for f in fayllar:
        if f.get("qism_id") == qism_id:
            return str(Path(f["yol"]).parent).replace("\\", "/")
    raise SystemExit(f"XATO: {qism_id}-qism mavzu manifestda yo'q")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("boblar", nargs="+", type=int)
    ap.add_argument("--tekshir", action="store_true")
    args = ap.parse_args()

    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    fayllar = man["fayllar"]

    qoshildi = yangilandi = 0
    for raqam in sorted(set(args.boblar)):
        b = BOBLAR[raqam]
        manba = MATN / f"IDC_geometriya_{raqam}-mavzu_asl.pdf"
        if not manba.exists():
            print(f"OGOH: {raqam}-bob ko'chirmasi yasalmagan ({manba.name})")
            continue

        papka = qism_papkasi(fayllar, b.subtopic)
        yol = f"{papka}/IDC-{raqam:02d}-bob_kochirma.pdf"
        nishon = QOLLANMA / yol

        yozuv = {
            "yol": yol,
            "tur": "pdf",
            "mavzu_id": next(f["mavzu_id"] for f in fayllar
                             if f.get("qism_id") == b.subtopic),
            "qism_id": b.subtopic,
            "manba": f"oquv_materiallari/matematika/{manba.name}",
            "bayt": manba.stat().st_size,
            "sha256": sha256(manba),
        }

        bor = next((f for f in fayllar if f["yol"] == yol), None)
        if bor:
            yangilandi += 1
        else:
            qoshildi += 1
        print(f"{raqam:2d}-bob -> {yol}"
              + ("  (yangilanadi)" if bor else "  (yangi)"))

        if args.tekshir:
            continue
        nishon.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(manba, nishon)
        if bor:
            bor.update(yozuv)
        else:
            fayllar.append(yozuv)

    if not args.tekshir and (qoshildi or yangilandi):
        fayllar.sort(key=lambda f: f["yol"])
        man["jami_pdf"] = sum(1 for f in fayllar if f.get("tur") == "pdf")
        MANIFEST.write_text(
            json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")

    holat = "TEKSHIRUV" if args.tekshir else "BAJARILDI"
    print(f"[{holat}] yangi: {qoshildi}, yangilangan: {yangilandi}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
