# -*- coding: utf-8 -*-
"""Bitta mavzu savollar faylini manba bilan tekshiradi (yozuvchining o'zi yurgizadi).

    python tools/qbank/tarix_uzzehn_item_check.py tools/qbank/tarix_uzzehn_items/g08_t001.py

Fayl ichida:
    MAVZU = {"sinf": 8, "excel_topic": "001", "pdf": "...pdf", "betlar": (3, 7), "yorliq": "8-SINF · 1-MAVZU"}
    ITEMS = [dict(t=..., d=..., excel=[...], page=..., stem=..., correct=..., distractors=[3 ta],
                  excerpt=..., anchors=[...], d_anchors=[[...], [...], [...]], expl=..., visual=None|{...}), ...]

Chiqish kodi 0 — xato yo'q. Xatosiz bo'lguncha tuzating; xatoni «yashirish» uchun
parchani qisqartirib ma'nosini yo'qotmang.
"""
from __future__ import annotations

import difflib
import importlib.util
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarix_uzzehn_yadro import bet_matnlari, bet_rasmlari, skelet, tekshir_item  # noqa: E402


def yukla(yol: str):
    spec = importlib.util.spec_from_file_location(Path(yol).stem, yol)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tekshir_fayl(yol: str) -> dict:
    mod = yukla(yol)
    m, items = mod.MAVZU, mod.ITEMS
    a, b = m["betlar"]
    bet_sk = {p: skelet(t) for p, t in bet_matnlari(m["pdf"], a, b).items()}
    hammasi = "".join(bet_sk.values())
    natija, umumiy = {}, []
    if len(items) != 20:
        umumiy.append(f"ITEM_COUNT:{len(items)}")
    for n, it in enumerate(items, 1):
        xato, _ = tekshir_item(it, bet_sk, hammasi)
        v = it.get("visual")
        if v:
            if not a <= v["page"] <= b + 1:
                xato.append(f"VISUAL_PAGE_OUT_OF_TOPIC:{v['page']}")
            elif v.get("type") != "VECTOR_REDRAW" and v["img"] >= len(bet_rasmlari(m["pdf"], v["page"])):
                xato.append(f"VISUAL_IMG_INDEX:{v['img']}")
        for k, boshqa in enumerate(items[:n - 1], 1):
            r = difflib.SequenceMatcher(None, skelet(it["stem"]), skelet(boshqa["stem"])).ratio()
            if r >= 0.8 and skelet(it["correct"]) == skelet(boshqa["correct"]):
                xato.append(f"SAME_QUESTION_AS:Q{k:03d}")
        natija[f"Q{n:03d}"] = xato
    return {"umumiy": umumiy, "savollar": natija,
            "turlar": dict(Counter(it["t"] for it in items)), "qiyinlik": dict(Counter(it["d"] for it in items)),
            "rasmli": sum(bool(it.get("visual")) for it in items)}


if __name__ == "__main__":
    r = tekshir_fayl(sys.argv[1])
    yomon = {k: v for k, v in r["savollar"].items() if v}
    for k, v in yomon.items():
        print(k, v)
    print("UMUMIY:", r["umumiy"], "TURLAR:", r["turlar"], "QIYINLIK:", r["qiyinlik"], "RASMLI:", r["rasmli"])
    print(f"NATIJA: {len(r['savollar'])} savol, xatosiz {len(r['savollar']) - len(yomon)}")
    sys.exit(1 if yomon or r["umumiy"] else 0)
