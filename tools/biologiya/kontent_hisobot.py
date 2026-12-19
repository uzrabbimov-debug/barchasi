# -*- coding: utf-8 -*-
"""Kontent qamrovi: matritsa, manifest, ekspert navbati, hisobot.

Chiqadigan fayllar:

    03_test_baza/_manifest.json          mavzu pasportlari (§70)
    03_test_baza/_qamrov.json            196 qismiy mavzu holati
    Biology_Content_Coverage.xlsx        qamrov + navbat + QA varaqlari
    Biology_Content_Report.md            batch hisoboti (§102)

`Biology_Pilot_B02M01_Report.md` — pilot checkpointida yozilgan
tarixiy hujjat. U bu skript tomonidan qayta yozilmaydi: pilot
qaroriga asos bo'lgan raqamlar o'sha holida qolsin. Joriy holat
har doim `Biology_Content_Report.md` da.

QAMROV HOLATI (§47)

    EMPTY               nazariya ham, savol ham yo'q
    PARTIAL             biri bor, ikkinchisi yetishmaydi
    SOURCE_BLOCKED      manba yetarli emas — savol to'qilmaydi
    REVIEW_BLOCKED      QA yiqilgan, ekspertga berilmaydi
    READY_AFTER_EXPERT  nazariya + savol + AUTO_QA_PASS; qolgani
                        inson ekspert qo'lida
    TARGET_MET          ekspert tasdiqlagan va darvoza ochilgan

TARGET_MET hozir hech qayerda chiqmaydi va bu to'g'ri: 196 dan
bittasi ham inson ekspert ko'rigidan o'tmagan.

    venv/Scripts/python.exe tools/biologiya/kontent_hisobot.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
TAKS = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
MANIFEST = FAN / "03_test_baza" / "_manifest.json"
QAMROV = FAN / "03_test_baza" / "_qamrov.json"
XLSX = FAN / "Biology_Content_Coverage.xlsx"
HISOBOT = FAN / "Biology_Content_Report.md"

MAQSAD = 10


def _taks() -> tuple[dict, list]:
    d = json.loads(TAKS.read_text(encoding="utf-8"))["tugunlar"]
    return {n["id"]: n for n in d}, d


def _manba_yoq() -> dict[str, str]:
    """Manbasi yo'qligi ochiq e'lon qilingan qismiy mavzular.

    Nazariya moduli `MANBA_YOQ = {qismiy_mavzu: sabab}` deb
    yozsa, o'sha tugun `EMPTY` emas, `SOURCE_BLOCKED` deb
    sanaladi. Farqi muhim: `EMPTY` — hali ishlanmagan, ya'ni
    keyingi batchda yozilishi mumkin; `SOURCE_BLOCKED` — matn
    qatlami bor darsliklarda bu material YO'Q, shuning uchun
    savol yozish kontent to'qish bo'lardi. Ikkinchisini batch
    bilan yopib bo'lmaydi — u manba yoki ekspert qaroriga
    bog'liq.
    """
    from tools.biologiya import kontent
    r = {}
    for kod in kontent.mavzu_kodlari():
        r.update(getattr(kontent.nazariya_moduli(kod),
                         "MANBA_YOQ", {}))
    return r


def _nazariya() -> dict[str, dict]:
    r = {}
    for p in (FAN / "06_nazariya").rglob("subtopics/*.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        r[d["subtopic_id"]] = d
    return r


def _kod(topic_id: str) -> str:
    """`B02.M05` -> `b02_m05` — kontent modullarining nomi."""
    return topic_id.lower().replace(".", "_")


def yig() -> dict:
    from tools.biologiya.savol_qa import tekshir
    from tools.biologiya.savol_qur import oqi

    taks, hammasi = _taks()
    naz = _nazariya()
    manba_yoq = _manba_yoq()
    bank = oqi()
    qa = tekshir()

    savol = defaultdict(list)
    for q in bank:
        savol[q["subtopic_id"]].append(q)

    qatorlar = []
    for n in hammasi:
        if n["daraja"] != "qismiy":
            continue
        qid = n["id"]
        mavzu = taks[qid]["ota"]
        ro = savol.get(qid, [])
        d = naz.get(qid)
        qiy = Counter(x["difficulty_author_estimate"] for x in ro)
        korilgan = sum(1 for x in ro if x["expert_reviewed"])
        yaroqli = sum(1 for x in ro if x["bank_eligible"])
        if qid in manba_yoq and not ro:
            holat = "SOURCE_BLOCKED"
        elif not d and not ro:
            holat = "EMPTY"
        elif not d or not ro:
            holat = "PARTIAL"
        elif qa["auto_qa"] != "AUTO_QA_PASS":
            holat = "REVIEW_BLOCKED"
        elif yaroqli == len(ro) and ro:
            holat = "TARGET_MET"
        else:
            holat = "READY_AFTER_EXPERT"
        qatorlar.append({
            "subtopic_id": qid, "topic_id": mavzu,
            "section_id": taks[mavzu]["ota"], "nom": n["nom"],
            "theory_exists": bool(d),
            "source_refs_count": (sum(len(m["betlar"]) for m in d["manba"])
                                  if d else 0),
            "question_count": len(ro),
            "easy": qiy.get("EASY", 0), "medium": qiy.get("MEDIUM", 0),
            "hard": qiy.get("HARD", 0),
            "skill_count": len({x["skill_id"] for x in ro}),
            "image_question_count": sum(1 for x in ro
                                        if x["image_dependent"]),
            "source_verified": sum(1 for x in ro
                                   if x["source_verified_canonical"]),
            "source_draft": sum(1 for x in ro
                                if x["source_status"] == "SOURCE_OCR_DRAFT"),
            "reviewed_count": korilgan,
            "eligible_count": yaroqli,
            "coverage_status": holat,
            "source_blocked_reason": manba_yoq.get(qid),
        })

    return {"qatorlar": qatorlar, "qa": qa, "bank": bank,
            "nazariya": naz, "taks": taks}


def _mavzu_kodlari(d: dict) -> list[str]:
    """Bankda savoli bor mavzular — taksonomiya tartibida."""
    return sorted({q["topic_id"] for q in d["bank"]})


def _mavzu_pasporti(d: dict, topic_id: str) -> dict:
    from tools.biologiya import kontent
    N = kontent.nazariya_moduli(_kod(topic_id))
    ro = [x for x in d["qatorlar"] if x["topic_id"] == topic_id]
    b = [q for q in d["bank"] if q["topic_id"] == topic_id]
    qiy = Counter(x["difficulty_author_estimate"] for x in b)
    farq = [x for x in d["qa"]["tekshiruv"]["blueprint_farqi"]
            if x.startswith(topic_id)]
    kitoblar = getattr(N, "KITOBLAR", {N.DARSLIK: N.KITOB})
    return {
        "topic_id": topic_id, "topic_name": N.MAVZU["nom"],
        "textbooks": sorted(kitoblar),
        "subtopics_total": len(ro),
        "subtopics_with_theory": sum(1 for x in ro if x["theory_exists"]),
        "subtopics_with_questions": sum(1 for x in ro
                                        if x["question_count"]),
        "questions_total": len(b),
        "easy": qiy.get("EASY", 0), "medium": qiy.get("MEDIUM", 0),
        "hard": qiy.get("HARD", 0),
        "source_verified": sum(1 for x in b
                               if x["source_verified_canonical"]),
        "source_draft": sum(1 for x in b
                            if x["source_status"] == "SOURCE_OCR_DRAFT"),
        "images": sum(1 for x in b if x["image_dependent"]),
        "source_conflicts": [k for k, v in N.TERMIN_LUGAT.items()
                             if v["holat"] == "CONFLICT"],
        # Darslikdagi terish xatosi: iqtibosda saqlanadi, lekin
        # o'quvchiga ko'rinadigan matnga chiqarilmaydi.
        "source_typos": [k for k, v in N.TERMIN_LUGAT.items()
                         if v["holat"] == "TYPO"],
        "blueprint_deviations": farq,
        "expert_reviewed": sum(1 for x in b if x["expert_reviewed"]),
        "bank_eligible": sum(1 for x in b if x["bank_eligible"]),
        "mock_eligible": sum(1 for x in b if x["mock_eligible"]),
        "diagnostic_pilot_eligible": sum(
            1 for x in b if x["diagnostic_pilot_eligible"]),
        "diagnostic_eligible": sum(1 for x in b
                                   if x["diagnostic_eligible"]),
    }


def manifest(d: dict) -> dict:
    """Har mavzu uchun alohida pasport + batch yig'indisi."""
    mavzular = [_mavzu_pasporti(d, t) for t in _mavzu_kodlari(d)]
    b = d["bank"]
    qiy = Counter(x["difficulty_author_estimate"] for x in b)
    m = {
        "generated_at": date.today().isoformat(),
        "taxonomy_version": "BIO_MS_TAXONOMY_V1",
        "topics_total": len(mavzular),
        "jami": {
            "subtopics_with_theory": sum(x["subtopics_with_theory"]
                                         for x in mavzular),
            "questions_total": len(b),
            "easy": qiy.get("EASY", 0), "medium": qiy.get("MEDIUM", 0),
            "hard": qiy.get("HARD", 0),
            "source_verified": sum(1 for x in b
                                   if x["source_verified_canonical"]),
            "images": sum(1 for x in b if x["image_dependent"]),
            "auto_qa_pass": d["qa"]["auto_qa"] == "AUTO_QA_PASS",
            "expert_reviewed": sum(1 for x in b if x["expert_reviewed"]),
            "bank_eligible": sum(1 for x in b if x["bank_eligible"]),
            "mock_eligible": sum(1 for x in b if x["mock_eligible"]),
            "diagnostic_pilot_eligible": sum(
                1 for x in b if x["diagnostic_pilot_eligible"]),
            "diagnostic_eligible": sum(1 for x in b
                                       if x["diagnostic_eligible"]),
        },
        "mavzular": mavzular,
        "eslatma": "questions_total — DRAFT soni. Hech biri "
                   "productionga chiqmagan.",
    }
    MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2),
                        encoding="utf-8")
    return m


def excel(d: dict, m: dict) -> Path:
    from openpyxl import Workbook
    from tools.biologiya.hisobot_v2 import _jadval, versiya_varaq

    wb = Workbook()
    ws = wb.active
    ws.title = "Qamrov_196"
    ust = ["subtopic_id", "section_id", "topic_id", "nom",
           "theory_exists", "source_refs_count", "question_count",
           "easy", "medium", "hard", "skill_count",
           "image_question_count", "source_verified", "source_draft",
           "reviewed_count", "eligible_count", "coverage_status"]
    _jadval(ws, ust, [16, 10, 12, 54, 14, 17, 15, 8, 9, 7, 12, 20,
                      16, 14, 15, 15, 22])
    for r in d["qatorlar"]:
        ws.append([r[k] for k in ust])

    ws0 = wb.create_sheet("Mavzu_pasporti")
    ust0 = ["topic_id", "topic_name", "textbooks", "subtopics_total",
            "subtopics_with_theory", "questions_total",
            "easy", "medium", "hard", "source_verified", "images",
            "source_conflicts", "source_typos",
            "blueprint_deviations",
            "expert_reviewed", "bank_eligible"]
    _jadval(ws0, ust0, [12, 50, 18, 16, 22, 16, 8, 9, 7, 16, 9,
                        44, 44, 16, 15])
    for x in m["mavzular"]:
        ws0.append([x["topic_id"], x["topic_name"],
                    ", ".join(x["textbooks"]), x["subtopics_total"],
                    x["subtopics_with_theory"], x["questions_total"],
                    x["easy"], x["medium"], x["hard"],
                    x["source_verified"], x["images"],
                    ", ".join(x["source_conflicts"]),
                    ", ".join(x["source_typos"]),
                    " | ".join(x["blueprint_deviations"]),
                    x["expert_reviewed"], x["bank_eligible"]])

    # Ekspert navbati — §57
    ws2 = wb.create_sheet("Ekspert_navbati")
    ust2 = ["question_id", "subtopic_id", "skill_id", "answer_type",
            "difficulty_author_estimate", "question_text",
            "A", "B", "C", "D", "E", "correct_answer", "explanation",
            "source_betlar", "source_fact", "image_dependent",
            "image_review_status", "question_origin", "review_status",
            "EKSPERT >>", "expert_status", "expert_corrected_text",
            "expert_correct_answer", "expert_taxonomy_mapping",
            "expert_note", "expert_name", "reviewed_at"]
    _jadval(ws2, ust2, [30, 16, 16, 15, 12, 80, 40, 40, 40, 40, 40,
                        8, 70, 14, 70, 14, 22, 26, 16,
                        4, 18, 60, 10, 18, 44, 16, 12])
    for q in d["bank"]:
        o = q["options"]
        ws2.append([
            q["question_id"], q["subtopic_id"], q["skill_id"],
            q["answer_type"], q["difficulty_author_estimate"],
            q["question_text"], o["A"], o["B"], o["C"], o["D"], o["E"],
            q["correct_answer"], q["explanation"],
            ", ".join(str(x) for x in q["source_refs"][0]["betlar"]),
            q["source_refs"][0]["source_fact"],
            q["image_dependent"], q["image_review_status"],
            q["question_origin"], q["review_status"],
            None, None, None, None, None, None, None, None])

    ws3 = wb.create_sheet("QA_natija")
    _jadval(ws3, ["tekshiruv", "topilma soni", "tafsilot"],
            [30, 14, 120])
    for k, v in d["qa"]["tekshiruv"].items():
        ws3.append([k, len(v), " | ".join(v[:6]) if v else "toza"])
    for k, v in d["qa"]["olchov"].items():
        ws3.append([f"o'lchov: {k}", "", json.dumps(v,
                                                    ensure_ascii=False)])

    versiya_varaq(wb, "content-1.0.0-draft",
                  "AGENT_DRAFT — inson ekspert ko'rigi kutilmoqda",
                  f"{m['topics_total']} mavzu, "
                  f"{m['jami']['subtopics_with_theory']} qismiy mavzu "
                  f"nazariyasi va {m['jami']['questions_total']} draft "
                  "savol. Productionga yozilmagan.")
    wb.save(XLSX)
    return XLSX


def hisobot(d: dict, m: dict) -> Path:
    qa = d["qa"]
    j = m["jami"]
    q = ["# Biologiya kontent hisoboti — draft batch", "",
         f"Sana: {m['generated_at']} · taksonomiya: "
         f"`{m['taxonomy_version']}` · mavzu: {m['topics_total']}", "",
         "> **CONTENT_DRAFT_READY.** PRODUCTION_READY emas. "
         "Bu yerdagi hamma narsa `AGENT_DRAFT`; inson ekspert "
         "ko'rigidan oldin kanonik emas.", "",
         "> Pilot checkpointining o'z hujjati — "
         "`Biology_Pilot_B02M01_Report.md` — o'zgarishsiz qoldi.",
         "", "---", "",
         "## 1. Hajm", "", "| ko'rsatkich | qiymat |", "|---|---|",
         f"| Mavzu | {m['topics_total']} |",
         f"| Nazariya yozilgan qismiy mavzu | "
         f"{j['subtopics_with_theory']} |",
         f"| Savol yaratilgan | **{j['questions_total']}** |",
         f"| EASY / MEDIUM / HARD | {j['easy']} / {j['medium']} / "
         f"{j['hard']} |",
         f"| Rasmga bog'liq savol | {j['images']} |",
         f"| Manba tasdiqlangan savol | {j['source_verified']}/"
         f"{j['questions_total']} |", "",
         "## 2. Mavzular", "",
         "| mavzu | nom | darslik | qismiy mavzu | savol | E/M/H | "
         "nizo |", "|---|---|---|---|---|---|---|"]
    for x in m["mavzular"]:
        q.append(f"| `{x['topic_id']}` | {x['topic_name'][:40]} | "
                 f"{', '.join(x['textbooks'])} | "
                 f"{x['subtopics_with_theory']}/{x['subtopics_total']} | "
                 f"{x['questions_total']} | {x['easy']}/{x['medium']}/"
                 f"{x['hard']} | {len(x['source_conflicts'])} |")
    q += ["", "## 3. Manba provenansi", "",
          "Har savolda `source_refs` bor: kitob, bet va o'sha betdagi "
          "aniq fakt. Iqtibosli faktlar mexanik tekshirildi — "
          "matn ko'rsatilgan betda haqiqatan bormi:", "",
          f"* `manba_fidelity` topilmasi: "
          f"**{len(qa['tekshiruv']['manba_fidelity'])}**",
          f"* `hisob` (calculation savollari qayta hisoblandi): "
          f"**{len(qa['tekshiruv']['hisob'])}** topilma",
          f"* `nazariya_alignment` (§45): "
          f"**{len(qa['tekshiruv']['nazariya_alignment'])}** topilma",
          "",
          "Bu tekshiruv bet raqamini shunchaki yozib qo'yishni "
          "imkonsiz qiladi: iqtibos betda topilmasa QA yiqiladi.", "",
          "## 4. Avtomatik QA", "", f"**{qa['auto_qa']}** — qattiq "
          f"xato: {qa['qattiq_xato']}", "",
          "| tekshiruv | topilma |", "|---|---|"]
    for k, v in qa["tekshiruv"].items():
        q.append(f"| `{k}` | {len(v)} |")
    q += ["", "AUTO_QA_PASS — texnik darvoza. U publish EMAS va "
              "hech bir eligibility bayrog'ini ochmaydi.", "",
          "## 5. Taqsimotlar", "",
          "| o'lchov | qiymat |", "|---|---|"]
    for k, v in qa["olchov"].items():
        q.append(f"| {k} | {json.dumps(v, ensure_ascii=False)} |")
    q += ["", "To'g'ri javob o'rni determinatsiyalangan aylantirish "
              "bilan tenglashtiriladi: variantlar tartibi saqlanadi, "
              "javob o'rni teng taqsimlanadi.", "",
          "## 6. Blueprint bilan farq", ""]
    farq = qa["tekshiruv"]["blueprint_farqi"]
    if farq:
        q += ["Reja har qismiy mavzuda 4 EASY / 4 MEDIUM / 2 HARD "
              "va oldindan sanalgan mahoratlar edi. Mos tushmagan "
              "joylar:", ""]
        q += [f"* {x}" for x in farq]
        q += ["", "Bu raqam **bo'yalmadi**. Qiyinlik — muallif "
                  "bahosi (`difficulty_author_estimate`); uni "
                  "kvotaga moslash uchun o'zgartirish baholashni "
                  "soxtalashtirardi. Blueprint ham savolga moslab "
                  "qayta yozilmadi: reja bilan natija orasidagi "
                  "farq ekspertga ko'rinib tursin.", ""]
    else:
        q += ["Farq yo'q.", ""]
    q += ["## 7. Terminologiya nizolari", "",
          "Agent qaysi shakl to'g'ri ekanini hukm qilmadi — har biri "
          "`TERMIN_LUGAT` da `CONFLICT` / `EXPERT_REVIEW_REQUIRED` "
          "sifatida yozildi.", "", "| mavzu | nizoli termin |",
          "|---|---|"]
    for x in m["mavzular"]:
        if x["source_conflicts"]:
            q.append(f"| `{x['topic_id']}` | "
                     f"{', '.join(x['source_conflicts'])} |")
    q += ["", "## 8. Qismiy mavzular", "",
          "| qismiy mavzu | savol | E/M/H | mahorat | rasm | holat |",
          "|---|---|---|---|---|---|"]
    for r in d["qatorlar"]:
        if not r["question_count"] and not r["theory_exists"]:
            continue
        q.append(f"| `{r['subtopic_id']}` {r['nom'][:44]} | "
                 f"{r['question_count']} | {r['easy']}/{r['medium']}/"
                 f"{r['hard']} | {r['skill_count']} | "
                 f"{r['image_question_count']} | {r['coverage_status']} |")
    q += ["", "## 9. Darvozalar", "", "| darvoza | son |", "|---|---|",
          f"| bank_eligible | {j['bank_eligible']}/"
          f"{j['questions_total']} |",
          f"| mock_eligible | {j['mock_eligible']}/"
          f"{j['questions_total']} |",
          f"| diagnostic_pilot_eligible | "
          f"{j['diagnostic_pilot_eligible']}/{j['questions_total']} |",
          f"| diagnostic_eligible | {j['diagnostic_eligible']}/"
          f"{j['questions_total']} |",
          f"| expert_reviewed | {j['expert_reviewed']}/"
          f"{j['questions_total']} |", "",
          "Hammasi nol va bu kutilgan holat: AUTO_QA_PASS "
          "darvozani ochmaydi.", "",
          "## 10. Aktivatsiya", "",
          "`biology.is_active = 0` · `topics(subject_id = 7) = 0` · "
          "production DBga yozuv yo'q · draft bank faqat fayl "
          "qatlamida (`03_test_baza/draft/`).", "",
          "## 11. Umumiy qamrov", ""]
    holatlar = Counter(x["coverage_status"] for x in d["qatorlar"])
    q += ["| holat | qismiy mavzu |", "|---|---|"]
    for k, v in holatlar.most_common():
        q.append(f"| {k} | {v} |")
    q += ["", f"196 dan {holatlar.get('EMPTY', 0)} tasi hali bo'sh.",
          ""]
    HISOBOT.write_text("\n".join(q) + "\n", encoding="utf-8")
    return HISOBOT


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    d = yig()
    QAMROV.write_text(json.dumps(d["qatorlar"], ensure_ascii=False,
                                 indent=2), encoding="utf-8")
    m = manifest(d)
    x = excel(d, m)
    h = hisobot(d, m)
    print(f"Yozildi: {QAMROV.relative_to(ILDIZ)}")
    print(f"Yozildi: {MANIFEST.relative_to(ILDIZ)}")
    print(f"Yozildi: {x.relative_to(ILDIZ)}")
    print(f"Yozildi: {h.relative_to(ILDIZ)}")
    print("   qamrov:", dict(Counter(r["coverage_status"]
                                     for r in d["qatorlar"])))
    j = m["jami"]
    print(f"   mavzu {m['topics_total']} · savol "
          f"{j['questions_total']} · {d['qa']['auto_qa']} · "
          f"bank {j['bank_eligible']} · mock {j['mock_eligible']} · "
          f"pilot {j['diagnostic_pilot_eligible']} · "
          f"diag {j['diagnostic_eligible']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
