# -*- coding: utf-8 -*-
"""Batch yakuniy holati: qurish (items/qa_report) + staging render (render_qa) + e2e → YAKUNIY_HOLAT.

    python tools/qbank/tarix_uzzehn_yakun.py --batch g08_b1

Render tekshiruvidan o'tmagan savol READY_FOR_EXPERT bo'lib qolmaydi: rasmli savol
VISUAL_BLOCKED (rasm darvozasi «render PASS» sharti), matnli savol REVIEW_REQUIRED.
e2e: ma'lum 4 ta yiqilish (KNOWN_NON_HISTORY_BASELINE) dan tashqari har yiqilish — yangi regressiya.
Hech narsa production bazaga yozilmaydi; expert_approved hamma joyda false.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tarix_uzzehn_batch import kontekst  # noqa: E402

ILDIZ = Path(__file__).resolve().parents[2]
YAKUNIY = ("READY_FOR_EXPERT", "REVIEW_REQUIRED", "SKIPPED_DUPLICATE", "TAXONOMY_BLOCKED", "VISUAL_BLOCKED")
KNOWN_NON_HISTORY_BASELINE = {
    "tests/e2e/test_oquvchi_yoli.py::test_sessiya_bitta_savolda_tugamaydi",
    "tests/e2e/test_oquvchi_yoli.py::test_javobdan_keyin_yol_bor",
    "tests/e2e/test_oquvchi_yoli.py::test_sessiya_oxirida_yakun_ekrani",
    "tests/e2e/test_uch_bosqich.py::test_qism_ochilganda_kor_bosqichi_chiqadi",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="pilot")
    a = ap.parse_args()
    K = kontekst(a.batch)
    chiq = K["chiq"]
    items = json.loads((chiq / "items.json").read_text(encoding="utf-8"))
    qa = json.loads((chiq / "qa_report.json").read_text(encoding="utf-8"))
    render = json.loads((chiq / "render_qa.json").read_text(encoding="utf-8"))
    e2e_f = ILDIZ / "data/tarix_uzzehn_batches/e2e_result.json"
    e2e = json.loads(e2e_f.read_text(encoding="utf-8")) if e2e_f.exists() else None
    yangi_regr = sorted(set(e2e["failed"]) - KNOWN_NON_HISTORY_BASELINE) if e2e else None
    eski_f = ILDIZ / "data/tarix_uzzehn_batches/old_questions_regression.json"
    eski = json.loads(eski_f.read_text(encoding="utf-8")) if eski_f.exists() else None

    qatorlar = []
    for y in items:
        r = render.get(y["item_id"])
        staging_da = y.get("staging_test_id") is not None
        bot_ok = bool(r and r.get("bot_staging_render")) if staging_da else None
        mini_ok = bool(r and r.get("miniapp_staging_render")) if staging_da else None
        holat = y["final_status"]
        if staging_da and holat in ("READY_FOR_EXPERT", "REVIEW_REQUIRED", "TAXONOMY_BLOCKED") and not (bot_ok and mini_ok):
            y["review_flags"].append("RENDER_FAILED")
            if y["visual_class"] == "VISUAL_REQUIRED":
                holat = "VISUAL_BLOCKED" if holat != "TAXONOMY_BLOCKED" else holat
            elif holat == "READY_FOR_EXPERT":
                holat = "REVIEW_REQUIRED"
        y.update(final_status=holat, workflow=holat, bot_staging_render=bot_ok, miniapp_staging_render=mini_ok,
                 image_render_gate=(None if y["visual_class"] != "VISUAL_REQUIRED" else bool(bot_ok and mini_ok)))
        qatorlar.append({
            "item_id": y["item_id"], "final_status": holat, "topic": f"{y['grade']}-{y['excel_topic_id']}",
            "mapping_status": y["mapping_status"], "topic_code": y.get("topic_code"),
            "question_skill": y["question_skill"], "source_page": y["source_page"], "source_fact_id": y["source_fact_id"],
            "generated_from_source_fact": y["generated_from_source_fact"], "status": y["status"],
            "answer_key": y["qa"]["answer_key"], "options_unique": y["qa"]["options_unique"],
            "visual_class": y["visual_class"], "asset_type": y["asset_type"],
            "no_image_reason": (y["no_image"] or {}).get("sabab", ""),
            "image_hard_gate": y["qa"]["image_hard_gate"],
            "bot_staging_render": bot_ok, "miniapp_staging_render": mini_ok,
            "dedup_status": y["dedup_status"], "dedup_action": y["dedup_action"],
            "review_flags": ";".join(y["review_flags"]), "expert_approved": False, "question": y["question_text"],
        })
    s = dict(qa["summary"])
    s.update({
        "ready_for_expert": sum(q["final_status"] == "READY_FOR_EXPERT" for q in qatorlar),
        "review_required": sum(q["final_status"] == "REVIEW_REQUIRED" for q in qatorlar),
        "duplicates_skipped": sum(q["final_status"] == "SKIPPED_DUPLICATE" for q in qatorlar),
        "taxonomy_blocked": sum(q["final_status"] == "TAXONOMY_BLOCKED" for q in qatorlar),
        "visual_failures": sum(q["final_status"] == "VISUAL_BLOCKED" for q in qatorlar),
        "new_regressions": (len(yangi_regr) if yangi_regr is not None else None)
                           if not eski else (len(yangi_regr or []) + eski["new_regressions"]),
    })
    jami = {
        "batch": a.batch, "batch_id": K["batch_id"], "summary": s,
        "final_status": {st: sum(q["final_status"] == st for q in qatorlar) for st in YAKUNIY},
        "expert_approved": 0,
        "machine_qa_all_questions": {
            "in_staging": sum(1 for y in items if y.get("staging_test_id")),
            "bot_staging_render_pass": sum(1 for q in qatorlar if q["bot_staging_render"]),
            "miniapp_staging_render_pass": sum(1 for q in qatorlar if q["miniapp_staging_render"]),
            "not_rendered_reason": dict(Counter(q["final_status"] for q in qatorlar if q["bot_staging_render"] is None)),
        },
        "render_sample_screenshots": render.get("_namuna"),
        "hard_gate_negative_test": render.get("_darvoza_sinovi"),
        "e2e": {"known_non_history_baseline": sorted(KNOWN_NON_HISTORY_BASELINE),
                "failed": e2e and e2e["failed"], "passed": e2e and e2e["passed"], "new_regressions": yangi_regr},
        "old_questions_regression": eski and {k: eski[k] for k in ("sample_size", "sample_kinds", "identical",
                                                                  "different", "image_path_cards_still_card_only", "PASS")},
        "dedup_status": dict(Counter(q["dedup_status"] for q in qatorlar)),
        "mapping_status": dict(Counter(q["mapping_status"] for q in qatorlar)),
        "production": qa["production"],
    }
    (chiq / "items.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    (chiq / "YAKUNIY_HOLAT.json").write_text(json.dumps(jami, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(chiq / "YAKUNIY_HOLAT.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]))
        w.writeheader()
        w.writerows(qatorlar)
    print(json.dumps(jami, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
