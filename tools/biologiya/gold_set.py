# -*- coding: utf-8 -*-
"""BIOLOGY_GOLD_MAPPING — o'zgarmas etalon to'plam va benchmark.

IKKI VAZIFA
1. `snapshot` — inson ekspert 30/30 ni tugatgach, EXPERT_FINAL
   qarorlarini O'ZGARMAS faylga muhrlaydi. Bu keyingi mapping
   algoritmlari uchun etalon bo'ladi.
2. `benchmark` — agent taklifining aniqligini shu etalonga qarab
   o'lchaydi.

NEGA IKKALASI HAM QULFLANGAN
Master prompt §14: inson ko'rigi tugamaguncha «agent accuracy»
hisoblanmaydi. Yarim to'ldirilgan ma'lumotdan chiqarilgan foiz
chalg'ituvchi bo'ladi — 3 ta savol bo'yicha «67 % aniqlik» degan
raqam hech narsani anglatmaydi. Shuning uchun ikkala amal ham
30/30 shartini tekshiradi va bajarilmasa TO'XTAYDI.

§40: snapshot immutable. Mavjud fayl ustiga yozilmaydi; mapping
keyin o'zgarsa V2 yaratiladi, eski label o'chirilmaydi.

    venv/Scripts/python.exe tools/biologiya/gold_set.py snapshot
    venv/Scripts/python.exe tools/biologiya/gold_set.py benchmark
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
GOLD_DIR = FAN / "08_gold"
QAROR = FAN / "05_taksonomiya" / "_ekspert_qarorlar.json"

RUXSAT = {"APPROVED", "CHANGED"}


class GateYopiq(SystemExit):
    """Inson ko'rigi tugamagan — amal bajarilmadi."""


def _qarorlar() -> list[dict]:
    return json.loads(QAROR.read_text(encoding="utf-8"))["qarorlar"]


def _gate(q: list[dict]) -> None:
    korilgan = [x for x in q if x.get("expert_reviewed")]
    if len(korilgan) != len(q):
        raise GateYopiq(
            f"TO'XTATILDI: inson ko'rigi {len(korilgan)}/{len(q)}.\n"
            f"Gold set ham, benchmark ham 30/30 tugagandan keyin.\n"
            f"Yarim ma'lumotdan chiqarilgan aniqlik foizi chalg'itadi.")
    ochiq = [x["question_id"] for x in q
             if x.get("expert_status") not in RUXSAT]
    if ochiq:
        raise GateYopiq(
            f"TO'XTATILDI: {len(ochiq)} savol hamon APPROVED/CHANGED "
            f"emas: {', '.join(ochiq[:8])}"
            + (" …" if len(ochiq) > 8 else ""))


def _versiya() -> int:
    GOLD_DIR.mkdir(parents=True, exist_ok=True)
    bor = sorted(GOLD_DIR.glob("BIOLOGY_GOLD_MAPPING_V*.json"))
    return len(bor) + 1


def snapshot() -> Path:
    q = _qarorlar()
    _gate(q)
    n = _versiya()
    yol = GOLD_DIR / f"BIOLOGY_GOLD_MAPPING_V{n}.json"
    if yol.exists():                      # ehtiyot chorasi
        raise SystemExit(f"mavjud fayl ustiga yozilmaydi: {yol}")

    yozuvlar = [{
        "question_id": x["question_id"],
        "expert_section_id": x["expert_section_id"],
        "expert_topic_id": x["expert_topic_id"],
        "expert_subtopic_id": x["expert_subtopic_id"],
        "expert_skill_id": x["expert_skill_id"],
        "expert_status": x["expert_status"],
        "expert_confidence": x["expert_confidence"],
        "expert_name": x["expert_name"],
        "reviewed_at": x["reviewed_at"],
    } for x in q]

    gavda = json.dumps(yozuvlar, ensure_ascii=False, sort_keys=True)
    d = {
        "version": f"BIOLOGY_GOLD_MAPPING_V{n}",
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "reviewed_at": max((x["reviewed_at"] or "") for x in q) or None,
        "reviewer": sorted({x["expert_name"] for x in q if x["expert_name"]}),
        "status": "IMMUTABLE",
        "taxonomy_version": "BIO_MS_TAXONOMY_V1",
        "source_hash": hashlib.sha256(gavda.encode("utf-8")).hexdigest(),
        "izoh": "O'zgarmas etalon. Mapping keyin o'zgarsa yangi versiya "
                "yaratiladi; bu fayl va uning labeli o'chirilmaydi.",
        "mappings": yozuvlar,
    }
    yol.write_text(json.dumps(d, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    # Faylni faqat o'qishga qoldiramiz — tasodifiy ustiga yozishdan
    yol.chmod(0o444)
    return yol


def _oxirgi_gold() -> dict | None:
    bor = sorted(GOLD_DIR.glob("BIOLOGY_GOLD_MAPPING_V*.json"))
    if not bor:
        return None
    return json.loads(bor[-1].read_text(encoding="utf-8"))


def benchmark() -> dict:
    q = _qarorlar()
    _gate(q)
    gold = _oxirgi_gold()
    etalon = ({m["question_id"]: m for m in gold["mappings"]} if gold
              else {x["question_id"]: x for x in q})

    n = len(etalon)
    mos = {"section": 0, "topic": 0, "subtopic": 0, "skill": 0, "full": 0}
    farq = []
    for x in q:
        e = etalon.get(x["question_id"])
        if not e:
            continue
        s = x["agent_section_id"] == e["expert_section_id"]
        t = x["agent_topic_id"] == e["expert_topic_id"]
        u = x["agent_subtopic_id"] == e["expert_subtopic_id"]
        k = x["agent_skill_id"] == e["expert_skill_id"]
        mos["section"] += s
        mos["topic"] += t
        mos["subtopic"] += u
        mos["skill"] += k
        mos["full"] += s and t and u and k
        if not (s and t and u and k):
            farq.append({
                "question_id": x["question_id"],
                "agent": [x["agent_section_id"], x["agent_topic_id"],
                          x["agent_subtopic_id"], x["agent_skill_id"]],
                "expert": [e["expert_section_id"], e["expert_topic_id"],
                           e["expert_subtopic_id"], e["expert_skill_id"]],
            })
    natija = {
        "etalon": gold["version"] if gold else "EXPERT_FINAL (snapshot yo'q)",
        "savol": n,
        "aniqlik": {k: round(v / n, 4) for k, v in mos.items()},
        "sanoq": mos,
        "farqlar": farq,
    }
    yol = GOLD_DIR / "agent_benchmark.json"
    yol.write_text(json.dumps(natija, ensure_ascii=False, indent=2),
                   encoding="utf-8")
    return natija


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("amal", choices=["snapshot", "benchmark", "holat"])
    a = p.parse_args()

    q = _qarorlar()
    if a.amal == "holat":
        korilgan = sum(1 for x in q if x.get("expert_reviewed"))
        print(f"inson ko'rigi: {korilgan}/{len(q)}")
        g = _oxirgi_gold()
        print(f"gold set: {g['version'] if g else 'yo‘q'}")
        print("gold set / benchmark: "
              + ("ochiq" if korilgan == len(q) else "YOPIQ (30/30 kerak)"))
        return 0

    try:
        if a.amal == "snapshot":
            yol = snapshot()
            print(f"Yozildi: {yol.relative_to(ILDIZ)} (faqat o'qish)")
        else:
            r = benchmark()
            print(f"Etalon: {r['etalon']}  ({r['savol']} savol)")
            for k, v in r["aniqlik"].items():
                print(f"   {k:10s} {v:6.1%}  ({r['sanoq'][k]}/{r['savol']})")
            print(f"   farq: {len(r['farqlar'])} savol")
    except GateYopiq as x:
        print(x)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
