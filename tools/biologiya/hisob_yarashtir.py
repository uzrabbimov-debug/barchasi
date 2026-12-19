# -*- coding: utf-8 -*-
"""Draft bank hisobini batchlar bo'yicha yarashtiradi.

SAVOL. Oldingi hisobotda 80 savol / 8 qismiy mavzu edi, hozir
960 / 96. Farq qayerdan keldi va tushuntirilmagan qator bormi?

USUL. Har qator olti o'lchov bo'yicha tekshiriladi:

    question_id   sxemaga mos va yagona
    topic_id      taksonomiyada bor
    subtopic_id   question_id ichidagi kod bilan bir xil
    created_at    mavjud
    batch_id      `_batchlar.json` reyestrida bor
    source_file   diskda bor va shu qismiy mavzuni yozgan

Bittasi bajarilmasa qator TUSHUNTIRILMAGAN deb sanaladi.
Maqsad: tushuntirilmagan = 0.

    venv/Scripts/python.exe tools/biologiya/hisob_yarashtir.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
BAZA = FAN / "03_test_baza" / "draft"
BATCHLAR = FAN / "03_test_baza" / "_batchlar.json"
TAKS = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"

ID_NAQSH = re.compile(r"^BIO-DRAFT-(B\d\d)-(M\d\d)-(Q\d\d)-T(\d{3})$")


def yarashtir() -> dict:
    reyestr = json.loads(BATCHLAR.read_text(encoding="utf-8"))["batchlar"]
    mavzu_batch = {m: b["batch_id"] for b in reyestr for m in b["mavzular"]}
    taks = {n["id"] for n in
            json.loads(TAKS.read_text(encoding="utf-8"))["tugunlar"]}

    qatorlar = []
    for yol in sorted(BAZA.glob("*.jsonl")):
        for satr in yol.read_text(encoding="utf-8").splitlines():
            if satr.strip():
                qatorlar.append(json.loads(satr))

    korilgan = Counter(x["question_id"] for x in qatorlar)
    tushuntirilmagan = []
    for x in qatorlar:
        sabab = []
        q = ID_NAQSH.match(x.get("question_id", ""))
        if not q:
            sabab.append("question_id sxemaga mos emas")
        elif korilgan[x["question_id"]] > 1:
            sabab.append("question_id takrorlangan")
        if x.get("topic_id") not in taks:
            sabab.append("topic_id taksonomiyada yo'q")
        if q and x.get("subtopic_id") != f"{q[1]}.{q[2]}.{q[3]}":
            sabab.append("subtopic_id question_id ga mos emas")
        if not x.get("created_at"):
            sabab.append("created_at yo'q")
        if x.get("batch_id") != mavzu_batch.get(x.get("topic_id")):
            sabab.append("batch_id reyestrga mos emas")
        sf = x.get("source_file")
        if not sf or not (ILDIZ / sf).exists():
            sabab.append("source_file topilmadi")
        elif x.get("subtopic_id") not in (
                ILDIZ / sf).read_text(encoding="utf-8"):
            sabab.append("source_file ichida bu qismiy mavzu yo'q")
        if sabab:
            tushuntirilmagan.append((x.get("question_id"), sabab))

    bo_savol: dict[str, int] = defaultdict(int)
    bo_qism: dict[str, set] = defaultdict(set)
    for x in qatorlar:
        bo_savol[x.get("batch_id")] += 1
        bo_qism[x.get("batch_id")].add(x.get("subtopic_id"))

    satrlar, jam_s, jam_q = [], 0, 0
    for b in reyestr:
        bid = b["batch_id"]
        jam_s += bo_savol[bid]
        jam_q += len(bo_qism[bid])
        satrlar.append({
            "batch_id": bid, "sana": b["sana"],
            "mavzular": b["mavzular"],
            "yangi_qismiy_mavzu": len(bo_qism[bid]),
            "yangi_savol": bo_savol[bid],
            "jami_qismiy_mavzu": jam_q, "jami_savol": jam_s,
        })

    return {
        "batchlar": satrlar,
        "qator": len(qatorlar),
        "qismiy_mavzu": len({x.get("subtopic_id") for x in qatorlar}),
        "reyestrsiz_batch": sorted(
            k for k in bo_savol if k not in mavzu_batch.values()),
        "tushuntirilmagan": tushuntirilmagan,
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    r = yarashtir()
    print("batch                  mavzu  yangi qism  yangi savol  "
          "jami qism  jami savol")
    for b in r["batchlar"]:
        print(f"{b['batch_id']:<22} {len(b['mavzular']):>5} "
              f"{b['yangi_qismiy_mavzu']:>11} {b['yangi_savol']:>12} "
              f"{b['jami_qismiy_mavzu']:>10} {b['jami_savol']:>11}")
    print(f"\nbankdagi qator: {r['qator']} · "
          f"qismiy mavzu: {r['qismiy_mavzu']}")
    if r["reyestrsiz_batch"]:
        print("REYESTRSIZ BATCH:", r["reyestrsiz_batch"])
    print(f"TUSHUNTIRILMAGAN QATOR: {len(r['tushuntirilmagan'])}")
    for qid, sabab in r["tushuntirilmagan"][:20]:
        print("   ", qid, "—", "; ".join(sabab))
    return 1 if r["tushuntirilmagan"] or r["reyestrsiz_batch"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
