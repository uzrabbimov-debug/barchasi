# -*- coding: utf-8 -*-
"""Ko'rib chiqish varag'i: har savol turidan bittadan karta (turli sinflar) — bitta PNG.

    python tools/qbank/tarix_5d_preview.py
Chiqish: data/tarix_5d/PREVIEW_turlar.png
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ILDIZ = Path(__file__).resolve().parents[2]
ENI, USTUN = 540, 3


def main():
    items = json.loads((ILDIZ / "data/tarix_5d/qa/items.json").read_text(encoding="utf-8"))
    natija = json.loads((ILDIZ / "data/tarix_5d/rasm/natija.json").read_text(encoding="utf-8"))
    tanlov, korilgan = [], set()
    for sinf in (8, 6, 9, 11, 10, 7):
        for it in items:
            r = natija.get(it["item_id"], {})
            if it["grade"] == sinf and it["status"] == "PASS" and r.get("ok") and it["question_type"] not in korilgan:
                korilgan.add(it["question_type"])
                tanlov.append(Image.open(ILDIZ / r["yol"]))
    kichik = [im.resize((ENI, int(im.height * ENI / im.width))) for im in tanlov]
    qatorlar = [kichik[i:i + USTUN] for i in range(0, len(kichik), USTUN)]
    bal = [max(im.height for im in q) for q in qatorlar]
    varaq = Image.new("RGB", (USTUN * ENI + (USTUN + 1) * 20, sum(bal) + (len(bal) + 1) * 20), (225, 229, 236))
    y = 20
    for q, b in zip(qatorlar, bal):
        for j, im in enumerate(q):
            varaq.paste(im, (20 + j * (ENI + 20), y))
        y += b + 20
    chiq = ILDIZ / "data/tarix_5d/PREVIEW_turlar.png"
    varaq.save(chiq, optimize=True)
    print(chiq, len(tanlov), sorted(korilgan))


if __name__ == "__main__":
    main()
