# -*- coding: utf-8 -*-
"""Kanonik taksonomiyani BIO_MS_TAXONOMY_V1 sifatida muzlatadi.

NEGA MUZLATISH KERAK
Taksonomiya — savol, mahorat, diagnostika va qamrov hisobotining
tayanchi. Agar tugun nomi yoki tartibi jimgina o'zgarsa, unga
bog'langan hamma narsa buziladi va buni sezish qiyin. Shuning uchun:

  * har tugunga BARQAROR id beriladi (`B02.M03.Q05`);
  * har tugun qayerdan kelgani (fayl, bet, usul) yoziladi;
  * manba faylning SHA-256 i saqlanadi — spec01 almashsa bilinadi;
  * fayl bir marta yoziladi. Qayta yozish uchun `--qayta` va sabab
    kerak, eski qiymat esa revizyon jurnaliga tushadi, o'chmaydi.

CHIQISH
  `05_taksonomiya/BIO_MS_TAXONOMY_V1.json`        muzlatilgan holat
  `05_taksonomiya/BIO_MS_TAXONOMY_revisions.jsonl` faqat qo'shiladi

ID QOIDASI
  B02              — 2-bo'lim
  B02.M03          — o'sha bo'limning 3-mavzusi
  B02.M03.Q05      — o'sha mavzuning 5-qismiy mavzusi
Raqamlar spec01 dagi tartibga bog'liq va o'zgarmaydi.

    venv/Scripts/python.exe tools/biologiya/taksonomiya_muzlat.py
    venv/Scripts/python.exe tools/biologiya/taksonomiya_muzlat.py \
        --qayta "sabab matni"
"""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
PAPKA = ILDIZ / "fanlar" / "biologiya" / "05_taksonomiya"

MANBA = PAPKA / "_spec_taksonomiya.json"
SPEC_PDF = PAPKA / "spec01.pdf"
MUZLATILGAN = PAPKA / "BIO_MS_TAXONOMY_V1.json"
JURNAL = PAPKA / "BIO_MS_TAXONOMY_revisions.jsonl"

VERSIYA = "BIO_MS_TAXONOMY_V1"


def _sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with yol.open("rb") as f:
        for bolak in iter(lambda: f.read(1 << 20), b""):
            h.update(bolak)
    return h.hexdigest()


def _hozir() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def tugunlar(spec: dict) -> list[dict]:
    """spec01 daraxtini yassi tugunlar ro'yxatiga aylantiradi."""
    natija: list[dict] = []
    for i, bolim in enumerate(spec["taksonomiya"], 1):
        bid = f"B{i:02d}"
        natija.append({
            "id": bid, "daraja": "bolim", "ota": None, "nom": bolim["nom"],
            "manba": {"fayl": "spec01.pdf", "bet": bolim["bet"],
                      "bolim": "V (mazmun tarkibi)", "usul": "PDF_PARSE"},
            "korib_chiqish": "OK",
        })
        for j, mavzu in enumerate(bolim["mavzular"], 1):
            mid = f"{bid}.M{j:02d}"
            # spec01 ning oxirgi ikki bo'limida mavzu nomi qalin
            # ajratilmagan — chegara ishonchsiz, ekspert tekshirsin
            holat = "NEEDS_REVIEW" if mavzu.get("qalinsiz") else "OK"
            natija.append({
                "id": mid, "daraja": "mavzu", "ota": bid, "nom": mavzu["nom"],
                "manba": {"fayl": "spec01.pdf", "bet": mavzu["bet"],
                          "bolim": "V (mazmun tarkibi)",
                          "usul": "PDF_PARSE_QALIN"
                                  if not mavzu.get("qalinsiz")
                                  else "PDF_PARSE_QALINSIZ"},
                "korib_chiqish": holat,
            })
            for k, q in enumerate(mavzu["qismiy"], 1):
                natija.append({
                    "id": f"{mid}.Q{k:02d}", "daraja": "qismiy", "ota": mid,
                    "nom": q,
                    "manba": {"fayl": "spec01.pdf", "bet": mavzu["bet"],
                              "bolim": "V (mazmun tarkibi)",
                              "usul": "PDF_PARSE_TAVSIF"},
                    "korib_chiqish": holat,
                })
    return natija


def muzlat(qayta: str | None) -> tuple[Path, dict]:
    spec = json.loads(MANBA.read_text(encoding="utf-8"))
    yangi = {
        "versiya": VERSIYA,
        "yaratilgan": _hozir(),
        "manba_fayl": "spec01.pdf",
        "manba_sha256": _sha256(SPEC_PDF),
        "izoh": "Faqat spec01.pdf dan. Model bilimi qo'shilmagan.",
        "tugunlar": tugunlar(spec),
    }
    yangi["soni"] = {
        d: sum(1 for t in yangi["tugunlar"] if t["daraja"] == d)
        for d in ("bolim", "mavzu", "qismiy")
    }

    if MUZLATILGAN.exists():
        eski = json.loads(MUZLATILGAN.read_text(encoding="utf-8"))
        if not qayta:
            return MUZLATILGAN, {"holat": "mavjud", "eski": eski}
        # Eski holat jurnaliga to'liq ko'chiriladi — hech narsa o'chmaydi
        with JURNAL.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "vaqt": _hozir(), "sabab": qayta,
                "eski_yaratilgan": eski.get("yaratilgan"),
                "eski_soni": eski.get("soni"),
                "eski_manba_sha256": eski.get("manba_sha256"),
                "eski_tugunlar": eski.get("tugunlar"),
            }, ensure_ascii=False) + "\n")

    MUZLATILGAN.write_text(json.dumps(yangi, ensure_ascii=False, indent=2),
                           encoding="utf-8")
    return MUZLATILGAN, {"holat": "yozildi", "yangi": yangi}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--qayta", metavar="SABAB",
                   help="mavjud faylni qayta yozish; sabab majburiy")
    a = p.parse_args()

    yol, natija = muzlat(a.qayta)
    if natija["holat"] == "mavjud":
        e = natija["eski"]
        print(f"{VERSIYA} allaqachon muzlatilgan: "
              f"{yol.relative_to(ILDIZ)}")
        print(f"   yaratilgan {e['yaratilgan']}, tugun {e['soni']}")
        print("   qayta yozish uchun: --qayta \"sabab\"")
        return 0

    y = natija["yangi"]
    print(f"Muzlatildi: {yol.relative_to(ILDIZ)}")
    print(f"   versiya  {y['versiya']}")
    print(f"   tugun    {y['soni']}")
    print(f"   spec01   sha256 {y['manba_sha256'][:16]}...")
    kerak = sum(1 for t in y["tugunlar"]
                if t["korib_chiqish"] == "NEEDS_REVIEW")
    print(f"   NEEDS_REVIEW tugun: {kerak}")
    if JURNAL.exists():
        print(f"   jurnal   {JURNAL.relative_to(ILDIZ)} "
              f"({len(JURNAL.read_text(encoding='utf-8').splitlines())} yozuv)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
