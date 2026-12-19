# -*- coding: utf-8 -*-
"""FAQAT KONTENT dublikatlari — kod va snapshot nusxalari chiqarib tashlanadi.

Nega kerak. Umumiy inventarda eng katta «dublikat» guruhlari kod
fayllari bo'lib chiqdi: `data/staging/baseline_head/` va
`scratchpad/integration-recovery-*/baselines/*/` — bular git
worktree suratlari, ya'ni kutilgan takror. Ular kontent qarorini
xiralashtiradi, shuning uchun alohida ajratiladi.
"""
from __future__ import annotations

import argparse
import io
import json
import sys
from collections import Counter, defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Kod / surat yo'llari — kontent emas.
SURAT_BOSHLARI = ("data/staging/", "scratchpad/", "tools/", "migrations/",
                  "tests/", "bot/", "webapp/", "docs/", "scripts/",
                  "product-docs/", "spec/", "tasks/")
KOD_KENGAYTMA = {".py", ".js", ".md", ".html", ".yml", ".yaml", ".log", ".sh"}


def kontentmi(q: dict) -> bool:
    yol = q["yol"]
    if any(yol.startswith(b) for b in SURAT_BOSHLARI):
        return False
    if q.get("kengaytma") in KOD_KENGAYTMA:
        return False
    return True


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--inventar", required=True)
    p.add_argument("--chiqish", required=True)
    a = p.parse_args(argv)

    hammasi = [json.loads(l) for l in io.open(a.inventar, encoding="utf-8")]
    kontent = [q for q in hammasi if kontentmi(q)]
    print(f"jami {len(hammasi)} fayl, shundan KONTENT: {len(kontent)}")

    print("\n-- kontent turi --")
    for k, v in Counter(q.get("tur") for q in kontent).most_common():
        print(f"{v:>7}  {k}")

    print("\n-- kontent papkalari --")
    papka = Counter("/".join(q["yol"].split("/")[:3]) for q in kontent)
    for k, v in papka.most_common(18):
        print(f"{v:>7}  {k}")

    guruh = defaultdict(list)
    hajm = {}
    for q in kontent:
        if q.get("sha256"):
            guruh[q["sha256"]].append(q["yol"])
            hajm[q["yol"]] = q.get("hajm", 0)
    dubl = {h: y for h, y in guruh.items() if len(y) > 1}
    ortiqcha = sum(len(v) - 1 for v in dubl.values())
    bayt = sum(hajm.get(v[0], 0) * (len(v) - 1) for v in dubl.values())

    print(f"\n-- KONTENT dublikat guruhi: {len(dubl)}"
          f" (ortiqcha nusxa {ortiqcha}, ~{bayt / 1048576:.1f} MB) --")
    for h, yollar in sorted(dubl.items(), key=lambda kv: -hajm.get(kv[1][0], 0))[:12]:
        mb = hajm.get(yollar[0], 0) / 1048576
        print(f"  {len(yollar)}x  {mb:7.2f} MB  {yollar[0]}")
        for y in yollar[1:3]:
            print(f"                      = {y}")

    with io.open(a.chiqish, "w", encoding="utf-8") as f:
        json.dump({"kontent_fayl_soni": len(kontent),
                   "dublikat_guruhlari": dubl,
                   "ortiqcha_nusxa": ortiqcha,
                   "ortiqcha_bayt": bayt}, f, ensure_ascii=False, indent=1)
    print(f"\n-> {a.chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
