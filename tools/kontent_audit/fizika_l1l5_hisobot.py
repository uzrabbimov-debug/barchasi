# -*- coding: utf-8 -*-
"""L1_L5_REBUILD_REPORT.md — fizika_l1l5.py metrikasi va CSVlaridan.

    python tools/kontent_audit/fizika_l1l5_hisobot.py
"""
from __future__ import annotations

import csv
import io
import json
from pathlib import Path

AUDIT = Path("audit/fizika")
METRIKA = Path("data/rebuild/fizika_l1l5_metrika.json")
ASOSIY = ["TOTAL_UNIQUE_QUESTIONS", "CONTENT_CURRENT_USABLE", "CONTENT_EXACT_RECOVERABLE",
          "DIFFICULTY_ASSIGNED_TOTAL", "L1", "L2", "L3", "L4", "L5", "DIFFICULTY_UNKNOWN",
          "SOURCE_EXPLICIT_LEVEL", "EXPERT_VERIFIED_LEVEL", "EMPIRICAL_VERIFIED_LEVEL",
          "CROSSWALK_VERIFIED_LEVEL", "EXPERT_DIFFICULTY_REQUIRED", "TOPICS_TOTAL",
          "TOPICS_ALL_5_LEVELS", "TOPICS_PARTIAL_LEVELS", "TOPICS_NO_LEVEL_EVIDENCE",
          "INTERMEDIATE_L1", "INTERMEDIATE_L2", "INTERMEDIATE_L3", "INTERMEDIATE_L4",
          "INTERMEDIATE_L5", "INTERMEDIATE_UNKNOWN", "MOCK_DIFFICULTY_MAPPED",
          "MOCK_DIFFICULTY_UNKNOWN", "EVERY_ASSIGNED_LEVEL_HAS_EVIDENCE", "SOURCE_LOSS"]


def oqi(nom: str) -> list[dict]:
    return list(csv.DictReader(io.open(AUDIT / nom, encoding="utf-8-sig"), delimiter=";"))


def jadval(qatorlar: list[dict], ustunlar: list[str]) -> list[str]:
    out = ["| " + " | ".join(ustunlar) + " |", "|" + "---|" * len(ustunlar)]
    for r in qatorlar:
        out.append("| " + " | ".join(str(r[u]).replace("|", "/").replace("\n", " ")
                                     for u in ustunlar) + " |")
    return out


def main() -> int:
    m = json.loads(METRIKA.read_text(encoding="utf-8"))
    L = ["# FIZIKA — L1–L5 SOURCE-BACKED BANK REBUILD", "", "```"]
    for k in ASOSIY:
        v = m[k]
        L.append(f"{k} = {str(v).upper() if isinstance(v, bool) else v}")
    L += [f"FINAL_STATUS = {m['FINAL_STATUS']}", "```", ""]
    L += [
        "## Xulosa", "",
        "Fizika bankidagi hech bir savol uchun savol darajasidagi manba, ekspert, "
        "empirik yoki tasdiqlangan crosswalk dalili topilmadi. Shuning uchun "
        "`difficulty_level_5` hamma joyda NULL, L1..L5 = 0. Daraja o'ylab "
        "topilmadi, teng taqsimlanmadi, IRT va usul darajasi savolga "
        "ko'chirilmadi. Keyingi qadam — ekspert kalibrlashi "
        "(`L1_L5_EXPERT_REVIEW_PACKAGE.csv`, P0 dan boshlab).", "",
        "Tarkib holati va qiyinlik holati alohida: masalan 4 984 savol "
        "`CONTENT_READY` + `DIFFICULTY_UNKNOWN`.", "",
        "## Dalil kashfiyoti (PASS 1–6)", "",
    ]
    L += jadval(oqi("L1_L5_SOURCE_DISCOVERY.csv"),
                ["discovery_id", "evidence_class", "source", "status", "finding"])
    L += ["", "## Crosswalk qoidalari", ""]
    L += jadval(oqi("L1_L5_CROSSWALK.csv"),
                ["rule_id", "source_method", "target_level", "approved_status"])
    L += ["",
          f"CW-01 (Usmonov «boshlang'ich» kitoblari, masalalar «birinchi qiyinlik "
          f"darajasida») — {m['_cw01_candidates']} savol nomzod, lekin qoida ekspert "
          "tomonidan tasdiqlanmagan, muallif shkalasi 5 bosqichli ekani aytilmagan "
          "va nazariy savollar uchun daraja yo'q. Shu sabab PROPOSED_LEVEL ham bo'sh "
          "qoldirildi (u faqat TASDIQLANGAN crosswalkdan to'ldiriladi).", "",
          "## Empirik ma'lumot (PASS 4–5)", "",
          f"* savol javoblari: {m['_empirical_item_status']}; savol boshiga max N = "
          f"{m['_empirical_max_n']};",
          f"* mock slotlari: slot boshiga max N = {m['_mock_slot_max_n']};",
          "* darvoza: loyihada savol kalibrlash chegarasi yo'q; ko'rib chiqish belgisi "
          "uchun mavjud yagona minimum — `fan_hisobot.py MIN_JAVOB['all']=30`. "
          "EMPIRICAL_STRONG chegarasi loyihada yo'q, shuning uchun hech qachon qo'yilmaydi;",
          "* Rasch: `rasch.py` talaba θ ni baholaydi, savol b sini kalibrlamaydi;",
          "* `difficulty_irt` xom holida saqlandi (-0.5 / 0.0 / 0.5), L ga o'girilmadi.", "",
          "## Ustuvorlik va ekspert paketi (PASS 8)", "",
          f"* ustuvorlik: {m['_priority']}",
          f"* tarkib holati: {m['_content_status']}",
          f"* klasterlar: {m['_clusters']}, batchlar: {m['_batches']} (≤50). Klaster "
          "faqat ko'rib chiqishni guruhlaydi — daraja klaster bo'ylab tarqatilmaydi, "
          "har savolga alohida DIFFICULTY_DECISION;",
          f"* FORMULA_EXTRACTION_INCOMPLETE: {m['_formula_incomplete']} savol (DOCX OMML "
          "yo'qolishi ehtimoli yoki formula QA qat'iy nuqsoni) — belgilar qaror emas;",
          "* CONTENT_DECISION va DIFFICULTY_DECISION ustunlari alohida va bo'sh; "
          "ruxsat: APPROVE / CHANGE / REVIEW_REQUIRED / REJECT.", "",
          "## Mavzu qamrovi (PASS 7)", "",
          f"* kanonik mavzuga bog'lanish: {m['_canonical_link']}. Arxiv (fz0*) "
          "savollari kanonik mavzuga faqat INOVA savoli bilan AYNAN egizak bo'lsa "
          "bog'landi; qolganlari TOPIC_UNMAPPED (taksonomiya qarori ekspertniki).",
          "* 143 mavzuning hech birida daraja dalili yo'q.", "",
          "## Himoyalar", "",
          "* 4 984 / 7 455 tarkib, oraliq 643, mock 11×45 — o'zgartirilmadi;",
          "* 64 INOVA kalit konflikti — ANSWER_EXPERT_REQUIRED, tegilmadi;",
          "* Ruziyev 2.6/2.7 kalit jadvali — SOURCE_SUSPICIOUS, ishlatilmadi;",
          f"* bank SHA-256 o'zgarmadi: `{m['_bank_sha256']}`;",
          "* ishchi baza va 24 lokal nusxa faqat `mode=ro` bilan o'qildi; production "
          "baza, deploy, push, Telegram — yo'q;",
          "* staging: `data/rebuild/fizika_l1_l5.db` (savollar nusxasi + `daraja`, "
          "`crosswalk`, viewlar `physics_l1..l5`, `physics_difficulty_unknown`).", "",
          "## Fayllar", ""]
    for nom in sorted(p.name for p in AUDIT.glob("L1_L5_*.csv")):
        L.append(f"* `audit/fizika/{nom}`")
    (AUDIT / "L1_L5_REBUILD_REPORT.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("-> audit/fizika/L1_L5_REBUILD_REPORT.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
