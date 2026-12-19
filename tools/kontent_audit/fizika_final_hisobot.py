# -*- coding: utf-8 -*-
"""FINAL_CLEAN_REPORT.md — fizika_final_clean.py metrikasi va CSVlaridan.

    python tools/kontent_audit/fizika_final_hisobot.py
"""
from __future__ import annotations

import csv
import io
import json
from collections import Counter
from pathlib import Path

AUDIT = Path("audit/fizika")
METRIKA = Path("data/rebuild/fizika_final_metrika.json")
ASOSIY = ["TOTAL_RAW", "TOTAL_UNIQUE", "ACTIVATION_READY", "CONTENT_READY_EXPERT_PENDING",
          "TECH_RECOVERABLE", "REAL_EXPERT_REQUIRED", "QUARANTINE", "INVALID",
          "AUTO_FIXED_FROM_SOURCE", "KEY_VERIFIED", "KEY_CONFLICT", "KEY_MISSING",
          "TOPIC_MAPPED", "TOPIC_UNMAPPED", "IMAGE_READY", "IMAGE_PENDING", "FORMULA_PASS",
          "FORMULA_PENDING", "DUPLICATE_GROUPS", "L1", "L2", "L3", "L4", "L5",
          "DIFFICULTY_UNKNOWN", "EXPERT_PENDING_BEFORE", "AUTO_RESOLVED_FROM_EXPERT_QUEUE",
          "REAL_EXPERT_REQUIRED_AFTER", "SOURCE_LOSS", "ALL_INVARIANTS_PASS"]


def oqi(nom: str) -> list[dict]:
    return list(csv.DictReader(io.open(AUDIT / nom, encoding="utf-8-sig"), delimiter=";"))


def main() -> int:
    m = json.loads(METRIKA.read_text(encoding="utf-8"))
    bank = oqi("FINAL_CLEAN_QUESTION_BANK.csv")
    L = ["# FIZIKA — FINAL CLEAN BANK", "", "```"]
    for k in ASOSIY:
        v = m[k]
        L.append(f"{k} = {str(v).upper() if isinstance(v, bool) else v}")
    L += ["```", ""]
    uniq = [r for r in bank if r["status_code"] != "DUP"]
    L += ["## Holatlar", "",
          "| kod | holat | soni |", "|---|---|---|"]
    for k, n in sorted(Counter((r["status_code"], r["content_status"]) for r in bank).items()):
        L.append(f"| {k[0]} | {k[1]} | {n} |")
    L += ["", "4 984 ochiq savol holati: " + ", ".join(
        f"{k}={v}" for k, v in sorted(m["_4984_status"].items())), "",
          "## Javob QA", "",
          "| answer_status | soni (unikal) |", "|---|---|"]
    for k, v in sorted(m["_answer_status"].items()):
        L.append(f"| {k} | {v} |")
    L += ["", "Manba kalitlari: INOVA kitobi (v2 — jadval hujjat tartibi bo'yicha), fayl "
          "ichidagi kalit jadvallari (Ruziyev «(j.b.)», Milliy sertifikat PDF), Ruziyev "
          "«30 talik» KALITLARI va DTM 2019 tuzilgan kalitlari. Ruziyev 2.6 jadvali "
          "(SOURCE_SUSPICIOUS) ishlatilmadi.", ""]
    konf = oqi("FINAL_ANSWER_CONFLICTS.csv") if (AUDIT / "FINAL_ANSWER_CONFLICTS.csv").exists() else []
    diag = json.loads((AUDIT / "FINAL_DIAGNOSTIK_YECHIMLAR.json").read_text(encoding="utf-8"))
    fbid = {r["question_id"]: r["status_code"] for r in bank}
    konf_dup = sum(fbid.get(r["question_id"]) == "DUP" for r in konf)
    L += [f"### Kalit konfliktlari: {len(konf) - konf_dup} unikal ({len(konf)} qator, "
          f"{konf_dup} tasi dublikat yozuv)", "",
          "Oldingi fazadagi 64 INOVA «konflikt»ning ko'pi PARSER xatosi edi (v2 dan keyin "
          "INOVA konfliktlari 40 ta): kanonik "
          "bo'lim kitobning ikki bo'limini birlashtirgan (ikki kalit jadvali), v1 esa "
          "birinchi jadvalni olgan; INNOVA_095 da oldingi bo'lim jadvali sahifa "
          "tartibi sabab savollar orasiga tushgan. v2 jadvalni HUJJAT TARTIBI bo'yicha "
          "bog'laydi. Qolgan konfliktlarning har biri uchun mustaqil fizik yechim "
          f"qilindi ({len(diag)} ta, DIAGNOSTIC_ONLY): "
          + ", ".join(f"{k}={v}" for k, v in Counter(d['agrees_with'] for d in diag).items())
          + " (INOVA 40 tasi — uchta mustaqil yechim; INOVA'dan tashqari 13 tasi — kalit "
          "ko'rsatilmagan ko'r yechim; UNDETERMINED = shart yetishmaydi / noaniq). BANK "
          "bilan mos kelganlarida manba kaliti xato bo'lishi ehtimoli (SOURCE_ERROR_CANDIDATE) — "
          "bank kaliti O'ZGARTIRILMADI, qaror ekspertniki (`FINAL_ANSWER_CONFLICTS.csv`).", ""]
    L += ["## Manba", "", "| source_status | soni (unikal) |", "|---|---|"]
    for k, v in sorted(m["_source_status"].items()):
        L.append(f"| {k} | {v} |")
    L += ["", "OCR-bardosh moslik qoidasi: barcha raqamlar AYNAN teng, farq qilgan "
          "harflar (ikki tomon) ≤ 6, farqda raqam yo'q, VA bankning barcha variantlari "
          "manbada. Farq `source_evidence` ustunida saqlangan.", "",
          "## Ekspert navbati", "",
          f"* oldin EXPERT_PENDING: {m['EXPERT_PENDING_BEFORE']} → hozir: "
          + ", ".join(f"{k}={v}" for k, v in sorted(m["_before_expert_now"].items())),
          f"* AUTO_RESOLVED_FROM_EXPERT_QUEUE = {m['AUTO_RESOLVED_FROM_EXPERT_QUEUE']} "
          "(A / C / dublikat / manba kaliti tasdiqlangan B)",
          "* manbasi topilmaganlar ekspertga emas, QUARANTINE ga (ekspert manbasiz savolni "
          "tasdiqlay olmaydi; manba topilsa qayta tekshiriladi)",
          f"* REAL_EXPERT_REQUIRED = {m['REAL_EXPERT_REQUIRED']} — muammo turi: "
          + ", ".join(f"{k}={v}" for k, v in sorted(m["_expert_problem"].items())),
          f"* batchlar: {m['_batches']} (≤50; muammo turi + mavzu + manba bo'yicha)", "",
          "## Mavzu", "",
          "Bog'lash: " + ", ".join(f"{k}={v}" for k, v in sorted(m["_topic_link"].items()))
          + ". Arxiv (fz0*) bob kodi `subtopic_code` da saqlanadi. Fuzzy o'xshashlik bilan "
          "bog'lanmadi — dalilsiz holat MAPPING_PENDING.", "",
          "## L1–L5", "",
          "Manbada savol darajasidagi 5 bosqichli daraja yo'q (3fde465 hisoboti) — "
          "hamma `difficulty_level_5` NULL. Ekspert uchun fizika rubrikasi xususiyatlari "
          "(`RF_*` ustunlari: concept recall, direct formula, unit conversion, single-law, "
          "multi-step, graph, multiple-law, model, experiment, non-routine) — "
          "RUBRIC_CANDIDATE, daraja emas.", "",
          "## Staging", "",
          "`data/rebuild/fizika_final_clean.db`: `asl_savollar` (bank nusxasi, o'zgarmagan), "
          "`savollar` (tuzatilgan), `tuzatishlar`; viewlar activation_ready, expert_pending, "
          "tech_recoverable, quarantine, invalid, duplicates, difficulty_unknown. "
          f"PRAGMA: {m['_pragma']}. Bank SHA-256 o'zgarmadi: `{m['_bank_sha256']}`.", "",
          "## Invariantlar", ""]
    for k, v in m["_invariantlar"].items():
        L.append(f"* {k}: {'PASS' if v else 'FAIL'}")
    L += ["", "Production baza, deploy, push, Telegram — tegilmadi. student_visible = 0, "
          "expert_approved = 0.", "", "## Fayllar", ""]
    for nom in sorted(p.name for p in AUDIT.glob("FINAL_*")):
        L.append(f"* `audit/fizika/{nom}`")
    (AUDIT / "FINAL_CLEAN_REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("-> audit/fizika/FINAL_CLEAN_REPORT.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
