# -*- coding: utf-8 -*-
"""UZZEHN tarix batch'lari: qaysi mavzular, qaysi chiqish papkasi, qaysi source prefiksi.

Batch tugamaguncha keyingisi boshlanmaydi (ega qoidasi). Har batch 100–200 savol.
Tartib: 8 → 9 → 10 → 11 → 6 → 7 (6–7 da production dublikati ko'p).
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
ITEMS_PAPKA = Path(__file__).resolve().parent / "tarix_uzzehn_items"

BATCHLAR = {
    "pilot": {"batch_id": "HISTORY_UZZEHN_2026_09_PILOT_V1", "prefix": "HUZ26P1",
              "chiq": "data/tarix_uzzehn_pilot", "manba": "pilot"},
    "g08_b1": {"batch_id": "HISTORY_UZZEHN_2026_09_G08_B1", "prefix": "HUZ26G8B1",
               "chiq": "data/tarix_uzzehn_batches/g08_b1",
               "fayllar": [f"g08_t{n:03d}" for n in range(1, 7)]},
}


def kontekst(nom: str) -> dict:
    b = BATCHLAR[nom]
    return {"nom": nom, "batch_id": b["batch_id"], "prefix": b["prefix"], "chiq": ILDIZ / b["chiq"],
            "pilot": b.get("manba") == "pilot"}


def _yukla(yol: Path):
    spec = importlib.util.spec_from_file_location(yol.stem, yol)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def mavzular(nom: str) -> list[dict]:
    """[{"m": {sinf, excel_topic, pdf, betlar, yorliq, sheet}, "items": [...]}] — mavzu tartibida."""
    b = BATCHLAR[nom]
    if b.get("manba") == "pilot":
        from tarix_uzzehn_pilot_items import ITEMS, MANBA  # noqa: PLC0415
        return [{"m": {"sinf": s, "excel_topic": MANBA[s]["excel_topic"], "pdf": MANBA[s]["pdf"],
                       "betlar": MANBA[s]["betlar"], "yorliq": MANBA[s]["yorliq"], "sheet": MANBA[s]["sheet"]},
                 "items": ITEMS[s]} for s in ITEMS]
    natija = []
    for f in b["fayllar"]:
        mod = _yukla(ITEMS_PAPKA / f"{f}.py")
        m = dict(mod.MAVZU)
        m.setdefault("sheet", f"{m['sinf']}_sinf")
        natija.append({"m": m, "items": mod.ITEMS})
    return natija
