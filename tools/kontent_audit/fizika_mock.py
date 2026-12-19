# -*- coding: utf-8 -*-
"""FIZIKA MOCK INVENTARI VA TAKRORLANISH O'LCHOVI (20–22-band).

Nima o'lchanadi:

  · diskda nechta mock qurilgan va ularning manbasi nima;
  · bazada nechta mock bor (bot ko'radigani);
  · mocklar orasida NECHTA savol umumiy;
  · mock savollari test bankiga sizib o'tganmi (leakage).

TAKRORLANISH XEShI. Tarixda yo'l qo'yilgan xato bu yerda ATAYLAB
takrorlanmaydi: faqat savol matni («stem») bo'yicha xesh olinsa,
umumiy ko'rsatma bilan boshlanadigan savollar bir xil ko'rinadi va
takrorlanish darajasi soxta oshib ketadi. Shuning uchun xesh TO'LIQ
O'XSHASHLIK bo'yicha:

    NFKC(stem) + NFKC(body) + tartiblangan NFKC(variantlar)

MUALLIF. Mock manbasi va muallifi FAQAT hujjatda yozilgan bo'lsa
qayd etiladi. `README.md` da muallif ochiq ko'rsatilgan (Ruziyev
Akram) — shu sababli u `MUALLIF_HUJJATDA` dalili bilan yoziladi.
Papka nomi yoki taxmin asosida muallif YOZILMAYDI.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

FIZIKA = 4
TEG = re.compile(r"<[^>]+>")
BOSHLIQ = re.compile(r"\s+")


def tozala(s: str) -> str:
    s = unicodedata.normalize("NFKC", TEG.sub(" ", s or ""))
    return BOSHLIQ.sub(" ", s).strip().casefold()


def izi(savol: dict) -> str:
    """To'liq o'xshashlik xeshi — stem + body + tartiblangan variantlar."""
    variantlar = sorted(tozala(v) for v in (savol.get("opts") or []))
    xom = "\u241f".join([tozala(savol.get("stem")), tozala(savol.get("body"))]
                        + variantlar)
    return hashlib.sha256(xom.encode("utf-8")).hexdigest()


def mock_yukla(yol: Path):
    """`build/savollar.py` dagi `SAVOLLAR` ro'yxatini oladi."""
    nom = "mock_" + yol.parent.parent.name
    spec = importlib.util.spec_from_file_location(nom, yol)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(yol.parent))
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.path.pop(0)
    return list(getattr(mod, "SAVOLLAR", []))


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--baza", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--ildiz", default="E:/soxb/testyangiloyiha")
    p.add_argument("--maqsad", type=int, default=50)
    p.add_argument("--csv", default="audit/fizika/MOCK_INVENTORY.csv")
    p.add_argument("--ustma", default="audit/fizika/MOCK_OVERLAP.csv")
    a = p.parse_args(argv)

    ildiz = Path(a.ildiz)
    mocktest = ildiz / "fanlar/fizika/mocktest"
    bosh_readme = (mocktest / "README.md").read_text(encoding="utf-8") \
        if (mocktest / "README.md").exists() else ""
    muallif_hujjatda = "Ruziyev Akram" in bosh_readme

    c = sqlite3.connect(f"file:{a.baza}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    bazadagi = {r["slug"]: dict(r) for r in c.execute(
        "select * from mock_tests where subject_id=?", (FIZIKA,))}

    qatorlar, xeshlar = [], {}
    for papka in sorted(mocktest.glob("UZZEHN_MOCK_FIZIKA_*")):
        savollar_py = papka / "build" / "savollar.py"
        readme = papka / "README.md"
        savollar = mock_yukla(savollar_py) if savollar_py.exists() else []
        xeshlar[papka.name] = {izi(s): s.get("n") for s in savollar}
        ichki = len(savollar) - len(xeshlar[papka.name])

        # Manba dalili: mock papkasidagi `manba/` va bosh README qatori.
        manba_fayllar = sorted(f.name for f in (papka / "manba").glob("*")) \
            if (papka / "manba").exists() else []
        raqam = papka.name.split("_")[-1]
        satr = next((l for l in bosh_readme.splitlines()
                     if l.startswith("|") and raqam in l.split("|")[1]), "")
        pdf = sorted(papka.glob("*_savollar.pdf"))
        holat = ("VALID_UNIQUE" if savollar and not ichki and pdf
                 else "NEEDS_REVIEW")
        qatorlar.append({
            "mock": papka.name,
            "savol_soni": len(savollar),
            "ichki_dublikat": ichki,
            "savollar_pdf": pdf[0].name if pdf else "",
            "yechim_pdf": "HA" if list(papka.glob("*_yechim.pdf")) else "YO'Q",
            "bot_kaliti": "HA" if (papka / "bot_kaliti.md").exists() else "YO'Q",
            "manba_fayl": " | ".join(manba_fayllar)[:200],
            "manba_qatori": satr.strip()[:200],
            "muallif": "Ruziyev Akram" if (muallif_hujjatda and "Ruziyev" in satr)
                       else "",
            "muallif_dalili": "MUALLIF_HUJJATDA: mocktest/README.md manbalar "
                              "jadvali" if (muallif_hujjatda and "Ruziyev" in satr)
                              else "DALIL YO'Q — muallif yozilmaydi",
            "bazada": "HA" if any(papka.name.lower() in s.lower()
                                  for s in bazadagi) else "YO'Q",
            "holat": holat,
        })

    # ── mocklar orasidagi to'liq o'xshashlik ─────────────────────
    ustma = []
    for x, y in combinations(sorted(xeshlar), 2):
        umumiy = set(xeshlar[x]) & set(xeshlar[y])
        if umumiy:
            ustma.append({
                "mock_a": x, "mock_b": y, "umumiy_savol": len(umumiy),
                "a_savol": len(xeshlar[x]), "b_savol": len(xeshlar[y]),
                "ulush_%": round(100 * len(umumiy) / max(1, min(
                    len(xeshlar[x]), len(xeshlar[y]))), 1),
                "a_raqamlari": ",".join(str(xeshlar[x][h]) for h in sorted(umumiy)),
                "b_raqamlari": ",".join(str(xeshlar[y][h]) for h in sorted(umumiy)),
            })
    ustma.sort(key=lambda r: -r["umumiy_savol"])

    # ── bank bilan sizish (leakage) ──────────────────────────────
    bank_xesh = {}
    for r in c.execute(
            "select t.id, t.question_text, t.options from tests t"
            " join topics tp on tp.id=t.topic_id where tp.subject_id=?",
            (FIZIKA,)):
        try:
            v = [o.get("text") or "" for o in json.loads(r["options"] or "[]")]
        except Exception:                                   # noqa: BLE001
            v = []
        bank_xesh.setdefault(izi({"stem": r["question_text"], "opts": v}),
                             r["id"])
    sizish = Counter()
    for nom, h in xeshlar.items():
        sizish[nom] = len(set(h) & set(bank_xesh))

    for yol, qat in ((a.csv, qatorlar), (a.ustma, ustma)):
        y = Path(yol)
        y.parent.mkdir(parents=True, exist_ok=True)
        if not qat:
            y.write_text("", encoding="utf-8-sig")
            continue
        with open(y, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qat[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(qat)

    toliq = [q for q in qatorlar if q["holat"] == "VALID_UNIQUE"]
    jami = sum(q["savol_soni"] for q in qatorlar)
    hammasi = set()
    for h in xeshlar.values():
        hammasi |= set(h)
    print(f"diskdagi mock       : {len(qatorlar)}")
    print(f"VALID_UNIQUE        : {len(toliq)}")
    print(f"GAP_TO_{a.maqsad}            : {max(0, a.maqsad - len(toliq))}")
    print(f"bazadagi mock       : {len(bazadagi)} "
          f"(nashrda {sum(1 for m in bazadagi.values() if m['is_published'])})")
    print(f"mock savoli jami    : {jami}, noyob: {len(hammasi)}")
    print(f"\n-- ustma-ust tushgan juftliklar: {len(ustma)} --")
    for r in ustma[:8]:
        print(f"   {r['mock_a'][-2:]} ~ {r['mock_b'][-2:]}  "
              f"{r['umumiy_savol']:>2} savol ({r['ulush_%']}%)")
    print(f"   eng katta juftlik: "
          f"{max((r['umumiy_savol'] for r in ustma), default=0)} savol")
    print(f"\n-- bank bilan sizish --")
    print(f"   {sum(sizish.values())} savol mock va bankda BIR XIL")
    print(f"\n-> {a.csv}\n-> {a.ustma}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
