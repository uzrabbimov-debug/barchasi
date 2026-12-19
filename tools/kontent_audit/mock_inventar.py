# -*- coding: utf-8 -*-
"""MOCK INVENTARI, TASNIFI VA KONTENT USTMA-USTLIGI (10- va 11-band).

SOXTA MOCK YARATILMAYDI. 50 gacha bo'lgan farq — bo'shliq, uni
ko'rsatamiz, savol to'qib yopmaymiz.

Har nomzod to'rt holatdan biriga tushadi:

    VALID_UNIQUE   kaliti bor, ustma-ustligi past, ma'lum muammosi yo'q
    NEEDS_REVIEW   kaliti yetishmaydi yoki manba README si muammo yozgan
    DUPLICATE      boshqa mock bilan >=80% ustma-ust
    INVALID        savoli o'qilmadi yoki tuzilmasi buzilgan

USTMA-USTLIK (leakage) to'rt yo'nalishda o'lchanadi:

    mavzu mashqi  <-> oraliq
    mavzu mashqi  <-> mock
    oraliq        <-> mock
    mock          <-> mock

Xesh SAVOLNING TO'LIQ O'ZIGA olinadi: ko'rsatma + variantlar +
moslashtirish bandlari, variantlar tartiblangan holda. Faqat
ko'rsatma bo'yicha xeshlash xato natija beradi — moslashtirish
savollarida ko'rsatma umumiy («quyida berilgan ma'lumotlarni o'qing»)
va butunlay boshqa savollar bir xil ko'rinadi.

Ustma-ustlik TOPILSA HAM hech narsa o'chirilmaydi — faqat yoziladi.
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
from collections import Counter
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

TARIX = 5
DUBLIKAT_CHEGARASI = 80.0      # foiz; shundan yuqorisi DUPLICATE


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[\u2018\u2019\u02bb\u02bc'`\u00b4]", "'", s)
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def savol_izi(korsatma: str, variantlar, bandlar=None) -> str:
    """Savolning to'liq mazmun izi. Variantlar TARTIBLANADI."""
    bolaklar = [normalize(korsatma)]
    bolaklar += sorted(normalize(str(x)) for x in (variantlar or []) if x)
    bolaklar += sorted(normalize(str(x)) for x in (bandlar or []) if x)
    return hashlib.sha256("|".join(b for b in bolaklar if b)
                          .encode("utf-8")).hexdigest()[:20]


# ═══════════════════════════════════════════════════════════════════

def bloklangan_mocklar(ildiz: Path) -> dict[str, str]:
    """To'plamning bosh README sidan BLOKLANGAN mocklarni o'qiydi.

    Nega bosh README. Har mock papkasidagi README da ham `⚠️` bor,
    lekin u yerda u sarlavha belgisi — har faylda ikkitadan uchraydi
    va hech narsani anglatmaydi. Qaysi mock haqiqatan to'siqda ekanini
    faqat bosh jadval `⛔` bilan yozadi.
    """
    fayl = ildiz / "README.md"
    if not fayl.exists():
        return {}
    natija = {}
    for satr in fayl.read_text(encoding="utf-8", errors="replace").splitlines():
        if "⛔" not in satr or not satr.startswith("|"):
            continue
        ustun = [x.strip() for x in satr.strip("|").split("|")]
        if not ustun or not ustun[0].isdigit():
            continue
        sabab = " ".join(x for x in ustun[1:] if "⛔" in x) or satr
        natija[f"UZZEHN_MOCK_TARIX_{int(ustun[0]):02d}"] = (
            sabab.replace("⛔", "").replace("**", "").strip())
    return natija


def uzzehn_mocklar(ildiz: Path) -> list[dict]:
    bloklangan = bloklangan_mocklar(ildiz)
    natija = []
    for papka in sorted(ildiz.glob("UZZEHN_MOCK_TARIX_*")):
        fayl = papka / "build" / "savollar.py"
        savollar, xato = [], ""
        if fayl.exists():
            spec = importlib.util.spec_from_file_location(f"_m_{papka.name}", fayl)
            mod = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mod)
                savollar = list(getattr(mod, "SAVOLLAR", []))
            except Exception as e:                       # noqa: BLE001
                xato = str(e)[:120]
        else:
            xato = "build/savollar.py yo'q"

        # Bloklanganligi BOSH README dan olinadi (yuqoridagi izohga qarang).
        ogoh = bloklangan.get(papka.name, "")
        kalit_fayli = (papka / "bot_kaliti.md").exists()

        natija.append({
            "mock_id": papka.name,
            "papka": str(papka).replace("\\", "/"),
            "savollar": savollar,
            "xato": xato,
            "kalit_fayli": kalit_fayli,
            "ogohlantirish": ogoh,
            "turlar": Counter(q.get("tur", "?") for q in savollar),
            "xeshlar": [savol_izi(q.get("stem", ""), q.get("opts"),
                                  q.get("items"))
                        for q in savollar if q.get("stem")],
        })
    return natija


def oraliq_mocklar(bank) -> list[dict]:
    natija = []
    for t in bank.execute("select * from oraliq_test order by test_id"):
        savollar = list(bank.execute(
            "select s.* from oraliq_tarkib k join oraliq_savol s"
            " on s.savol_id=k.savol_id where k.test_id=? order by k.tartib",
            (t["test_id"],)))
        natija.append({
            "mock_id": t["test_id"],
            "papka": t["papka"],
            "savol_soni": len(savollar),
            "kalit_fayli": all((s["kalit"] or "").strip() for s in savollar),
            "ogohlantirish": 0,
            "expert_approved": t["expert_approved"],
            "xeshlar": [s["mazmun_xeshi"][:20] for s in savollar],
            "daraja": Counter(s["daraja_5"] for s in savollar),
            "mavzu": Counter(s["topic_id"] for s in savollar),
        })
    return natija


def ustma_ust(a_xesh: list[str], b_xesh: list[str]) -> tuple[int, float]:
    a_, b_ = set(a_xesh), set(b_xesh)
    if not a_ or not b_:
        return 0, 0.0
    k = len(a_ & b_)
    return k, 100.0 * k / min(len(a_), len(b_))


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bank", default="data/rebuild/tarix_bank.db")
    p.add_argument("--ishchi", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--mocktest",
                   default="E:/soxb/testyangiloyiha/fanlar/tarix/mocktest")
    p.add_argument("--csv", default="audit/tarix/MOCK_INVENTORY.csv")
    p.add_argument("--ustma-csv", default="audit/tarix/CONTENT_OVERLAP.csv")
    p.add_argument("--target", type=int, default=50)
    a = p.parse_args(argv)

    bank = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    bank.row_factory = sqlite3.Row
    ish = sqlite3.connect(f"file:{a.ishchi}?mode=ro", uri=True)
    ish.row_factory = sqlite3.Row

    uz = uzzehn_mocklar(Path(a.mocktest))
    ora = oraliq_mocklar(bank)

    # ── Mock <-> mock ustma-ustligi ───────────────────────────────
    juftlar = []
    hamma = ([{"id": m["mock_id"], "tur": "UZZEHN_MOCK", "xesh": m["xeshlar"]}
              for m in uz]
             + [{"id": m["mock_id"], "tur": "ORALIQ", "xesh": m["xeshlar"]}
                for m in ora])
    for i in range(len(hamma)):
        for j in range(i + 1, len(hamma)):
            k, foiz = ustma_ust(hamma[i]["xesh"], hamma[j]["xesh"])
            if k:
                juftlar.append({
                    "set_a": hamma[i]["tur"], "id_a": hamma[i]["id"],
                    "set_b": hamma[j]["tur"], "id_b": hamma[j]["id"],
                    "shared_questions": k, "overlap_pct": round(foiz, 1),
                    "flag": ("NEAR_IDENTICAL" if foiz >= DUBLIKAT_CHEGARASI
                             else "PARTIAL" if foiz >= 20 else "LOW"),
                })
    dublikat = {x["id_b"] for x in juftlar if x["flag"] == "NEAR_IDENTICAL"}

    # ── Mavzu mashqi <-> boshqalar ────────────────────────────────
    mashq = {r["mazmun_xeshi"][:20]: r["id"]
             for r in bank.execute("select id, mazmun_xeshi from savollar")}
    for nom, royxat in (("ORALIQ", ora), ("UZZEHN_MOCK", uz)):
        for m in royxat:
            k = len(set(m["xeshlar"]) & set(mashq))
            if k:
                juftlar.append({
                    "set_a": "TOPIC_PRACTICE", "id_a": "tarix_bank.savollar",
                    "set_b": nom, "id_b": m["mock_id"],
                    "shared_questions": k,
                    "overlap_pct": round(100.0 * k / max(len(m["xeshlar"]), 1), 1),
                    "flag": "LEAKAGE",
                })
    juftlar.sort(key=lambda x: -x["overlap_pct"])

    # ── Tasnif ────────────────────────────────────────────────────
    qatorlar = []
    for m in uz:
        eng = max((x["overlap_pct"] for x in juftlar
                   if m["mock_id"] in (x["id_a"], x["id_b"])), default=0.0)
        if m["xato"] or not m["savollar"]:
            holat, sabab = "INVALID", m["xato"] or "savol o'qilmadi"
        elif m["mock_id"] in dublikat:
            holat, sabab = "DUPLICATE", f"boshqa mock bilan {eng}% ustma-ust"
        elif not m["kalit_fayli"]:
            holat, sabab = "NEEDS_REVIEW", "bot kaliti fayli yo'q"
        elif m["ogohlantirish"]:
            holat, sabab = "NEEDS_REVIEW", m["ogohlantirish"]
        else:
            holat, sabab = "VALID_UNIQUE", ""
        qatorlar.append({
            "mock": m["mock_id"], "set": "UZZEHN_MOCK", "joy": "DISK",
            "question_count": len(m["savollar"]),
            "answer_key": "HA" if m["kalit_fayli"] else "YO'Q",
            "question_types": json.dumps(dict(m["turlar"]), ensure_ascii=False),
            "topic_distribution": "o'lchanmaydi (savollar mavzuga bog'lanmagan)",
            "difficulty_distribution": "o'lchanmaydi (daraja yozilmagan)",
            "max_overlap_pct": eng,
            "db_status": "IMPORT QILINMAGAN",
            "status": holat, "reason": sabab,
            "source": m["papka"],
        })
    for m in ora:
        eng = max((x["overlap_pct"] for x in juftlar
                   if m["mock_id"] in (x["id_a"], x["id_b"])), default=0.0)
        holat = ("NEEDS_REVIEW" if not m["expert_approved"] else "VALID_UNIQUE")
        qatorlar.append({
            "mock": m["mock_id"], "set": "ORALIQ", "joy": "DISK + STAGING",
            "question_count": m["savol_soni"],
            "answer_key": "HA" if m["kalit_fayli"] else "YO'Q",
            "question_types": "oraliq blok (30 savol)",
            "topic_distribution": json.dumps(
                {str(k): v for k, v in m["mavzu"].items() if k},
                ensure_ascii=False),
            "difficulty_distribution": json.dumps(
                {f"L{k}": v for k, v in sorted(m["daraja"].items()) if k},
                ensure_ascii=False),
            "max_overlap_pct": eng,
            "db_status": "STAGING (oraliq_test)",
            "status": holat,
            "reason": "" if m["expert_approved"] else "ekspert tasdig'i yo'q",
            "source": m["papka"],
        })
    for r in ish.execute(
            "select id, slug, name, question_count, is_published, is_manual,"
            " (select count(*) from mock_test_items i where i.mock_id=m.id) slot,"
            " (select count(i.question_id) from mock_test_items i"
            "  where i.mock_id=m.id) bogli"
            " from mock_tests m where subject_id=? order by id", (TARIX,)):
        qatorlar.append({
            "mock": r["name"], "set": "DB_MOCK", "joy": "BAZA",
            "question_count": r["question_count"],
            "answer_key": "HA" if r["slot"] else "YO'Q",
            "question_types": f"slot={r['slot']} bogli_savol={r['bogli']}",
            "topic_distribution": "o'lchanmaydi (question_id NULL)",
            "difficulty_distribution": "o'lchanmaydi (question_id NULL)",
            "max_overlap_pct": 0.0,
            "db_status": "NASHRDA" if r["is_published"] else "NASHRDA EMAS",
            "status": "VALID_UNIQUE" if r["is_published"] else "NEEDS_REVIEW",
            "reason": "" if r["is_published"] else "nashrda emas",
            "source": r["slug"],
        })

    def yoz(yol_s, qat):
        yol_ = Path(yol_s)
        yol_.parent.mkdir(parents=True, exist_ok=True)
        with open(yol_, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(qat[0]), delimiter=";",
                               lineterminator="\n")
            w.writeheader()
            w.writerows(qat)
        return yol_

    yoz(a.csv, qatorlar)
    if juftlar:
        yoz(a.ustma_csv, juftlar)

    uz_qatorlar = [q for q in qatorlar if q["set"] == "UZZEHN_MOCK"]
    yaroqli = sum(1 for q in uz_qatorlar if q["status"] == "VALID_UNIQUE")

    print("=== MOCK TASNIFI ===")
    for k, v in Counter(q["status"] for q in uz_qatorlar).most_common():
        print(f"  {v:>3}  {k}   (UZZEHN mock)")
    print(f"\n  ORALIQ blok      : {len(ora)} (hammasi ekspert kutmoqda)")
    print(f"  BAZADAGI mock    : {sum(1 for q in qatorlar if q['set']=='DB_MOCK')}")

    print("\n=== 50 GA NISBATAN ===")
    print(f"  VALID_UNIQUE / TARGET : {yaroqli} / {a.target}")
    print(f"  GAP_TO_{a.target:<15}: {max(0, a.target - yaroqli)}")

    print("\n=== KONTENT USTMA-USTLIGI ===")
    for k, v in Counter(x["flag"] for x in juftlar).most_common():
        print(f"  {v:>4}  {k}")
    print(f"  eng yuqori: {juftlar[0]['overlap_pct'] if juftlar else 0}%")
    sizish = [x for x in juftlar if x["flag"] == "LEAKAGE"]
    print(f"  mavzu mashqi bilan sizish: {len(sizish)} "
          f"({'YO`Q' if not sizish else 'BOR'})")
    print(f"\n-> {a.csv}")
    print(f"-> {a.ustma_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
