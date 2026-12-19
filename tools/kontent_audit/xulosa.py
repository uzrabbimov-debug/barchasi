# -*- coding: utf-8 -*-
"""Inventar xulosasi — turi, formati, dublikatlari va katta papkalari."""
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


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--inventar", required=True)
    p.add_argument("--chiqish", default=None, help="dublikat guruhlari JSON")
    a = p.parse_args(argv)

    qatorlar = [json.loads(l) for l in io.open(a.inventar, encoding="utf-8")]
    print(f"jami fayl: {len(qatorlar)}")

    xatolilar = [q for q in qatorlar if q.get("xato")]
    if xatolilar:
        print(f"o'qilmagan fayl: {len(xatolilar)}")

    print("\n-- format bo'yicha --")
    for k, v in Counter(q.get("format") for q in qatorlar).most_common():
        print(f"{v:>7}  {k}")

    print("\n-- tur bo'yicha --")
    for k, v in Counter(q.get("tur") for q in qatorlar).most_common():
        print(f"{v:>7}  {k}")

    print("\n-- kengaytma (eng ko'p 12) --")
    for k, v in Counter(q.get("kengaytma") for q in qatorlar).most_common(12):
        print(f"{v:>7}  {k or '(yo‘q)'}")

    print("\n-- eng katta papkalar (2 daraja) --")
    papka = Counter()
    for q in qatorlar:
        papka["/".join(q["yol"].split("/")[:2])] += 1
    for k, v in papka.most_common(15):
        print(f"{v:>7}  {k}")

    # ── Dublikatlar: bir xil SHA-256 turli yo'llarda ──
    guruh = defaultdict(list)
    for q in qatorlar:
        if q.get("sha256"):
            guruh[q["sha256"]].append(q["yol"])
    dubl = {h: yollar for h, yollar in guruh.items() if len(yollar) > 1}
    ortiqcha = sum(len(v) - 1 for v in dubl.values())
    bayt = 0
    hajm = {q["yol"]: q.get("hajm", 0) for q in qatorlar}
    for yollar in dubl.values():
        bayt += hajm.get(yollar[0], 0) * (len(yollar) - 1)
    print(f"\n-- bir xil mazmunli fayl guruhi: {len(dubl)}"
          f" (ortiqcha nusxa: {ortiqcha}, ~{bayt / 1048576:.1f} MB) --")
    for h, yollar in sorted(dubl.items(), key=lambda kv: -len(kv[1]))[:8]:
        print(f"  {len(yollar)}x  {yollar[0]}")
        for y in yollar[1:4]:
            print(f"        = {y}")

    bosh = [q["yol"] for q in qatorlar if q.get("holat") == "BOSH_FAYL"]
    print(f"\n-- bo'sh fayl: {len(bosh)} --")
    for y in bosh[:6]:
        print(f"  {y}")

    if a.chiqish:
        with io.open(a.chiqish, "w", encoding="utf-8") as f:
            json.dump({"dublikat": dubl, "bosh_fayl": bosh},
                      f, ensure_ascii=False, indent=1)
        print(f"\n-> {a.chiqish}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
