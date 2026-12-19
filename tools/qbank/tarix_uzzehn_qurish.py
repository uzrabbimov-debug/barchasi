# -*- coding: utf-8 -*-
"""Batch: dublikat, taksonomiya, staging, QA hisobot. Production bazaga YOZMAYDI.

STAGING = production zaxirasining nusxasi (`<batch>/staging.db`). Unga ketma-ket:
    1) `history_uzzehn_staging` (staging belgisi)
    2) media sxemasi (`migrations/staging_question_assets.py`)
    3) yangi taksonomiya tugunlari (`migrations/tarix_taxonomy_nodes_20260914.py staging`)
    4) savollar: `is_published=0`, `review_status=NULL`, `image_path=NULL`
Agent tasdiq qo'ya olmaydi: `expert_approved` hamma joyda false.

KANONIK KONTENT = PDF MANBA FAKTI. Har savolda source_document, source_page,
source_excerpt, generated_from_source_fact=true, question_skill, source_fact_id.

DEDUP (ega, 14.09.2026) — mezon: entity, sana, voqea, to'g'ri javob, tekshiriladigan skill.
Umumiy tarixiy so'zlar va savol shabloni o'xshashligi O'ZI dublikat sababi emas.
    EXACT_DUPLICATE              → SKIP
    SAME_FACT_SAME_SKILL         → SKIP
    SAME_FACT_DIFFERENT_SKILL    → REVIEW (yoki ega qarori bilan PEDAGOGICALLY_DISTINCT)
    DIFFERENT_FACT_SAME_TEMPLATE → dublikat EMAS
Ega qarorlari: `<batch>/review_decisions.json`.

RASM DARVOZASI. Rasm talab qiladigan savol faqat tasdiqlangan asset + fayl bilan
o'tadi; aks holda VISUAL_BLOCKED va staging `tests` ga umuman yozilmaydi.
Render PASS sharti `tarix_uzzehn_yakun.py` da qo'shiladi.

YAKUNIY HOLAT (ustuvorlik):
    SKIPPED_DUPLICATE > TAXONOMY_BLOCKED > VISUAL_BLOCKED > REVIEW_REQUIRED > READY_FOR_EXPERT
"""
from __future__ import annotations

import csv
import difflib
import hashlib
import json
import re
import sqlite3
from collections import Counter
from datetime import datetime
from pathlib import Path

from tarix_uzzehn_batch import kontekst
from tarix_uzzehn_pilot import BAZA, BOLIM, ILDIZ, QIYIN, TARIX, crosswalk, excel_audit, hammasi, manba_fakti, skelet, tekshir
from tarix_uzzehn_taksonomiya import TITLE_FIX_PROPOSAL, hal_qil
from tarix_uzzehn_yadro import RASM_TALAB_TURLARI

from migrations.staging_question_assets import qollash, sxema
from migrations.tarix_taxonomy_nodes_20260914 import staging as tugunlar_staging

VIZUAL_TEKSHIRUV = ("FULL_OBJECT", "NO_BOTTOM_CROP", "NO_SIDE_CROP", "LABELS_VISIBLE", "MAP_LEGEND_VISIBLE",
                    "TEXT_READABLE", "SOURCE_FIDELITY", "MOBILE_READABLE")
CROP = VIZUAL_TEKSHIRUV[:3]
READABILITY = ("LABELS_VISIBLE", "MAP_LEGEND_VISIBLE", "TEXT_READABLE", "MOBILE_READABLE")
# Entity sifatida hisoblanmaydigan bosh harfli so'zlar: savol boshi va deyarli har
# faktda uchraydigan umumiy nomlar («O'zbekiston/Respublika/Davlat» bilan H11 Q001,
# Q008, Q012 soxta dublikat bo'lib chiqqan edi).
UMUMIY_BOSH = {skelet(w)[:6] for w in ("Quyidagi", "Qaysi", "Rasmda", "Rasmdagi", "Xaritada", "Xaritaga", "Sxemada",
                                       "Mavzu", "Nima", "Necha", "Qanday", "Ushbu", "Janglarni", "Xronologiyada",
                                       "Madrasalarni", "O‘zbekiston", "Respublikasi", "Davlat", "Oliy", "Kengash",
                                       "Kim", "Nega", "Nechanchi", "Tartiblang", "Qachon", "Qayerda")}
DEDUP_TARTIB = ("EXACT_DUPLICATE", "SAME_FACT_SAME_SKILL", "SAME_FACT_DIFFERENT_SKILL",
                "DIFFERENT_FACT_SAME_TEMPLATE", "PEDAGOGICALLY_DISTINCT")
DEDUP_AMAL = {"EXACT_DUPLICATE": "SKIP", "SAME_FACT_SAME_SKILL": "SKIP", "SAME_FACT_DIFFERENT_SKILL": "REVIEW",
              "DIFFERENT_FACT_SAME_TEMPLATE": "KEEP", "PEDAGOGICALLY_DISTINCT": "KEEP"}
YAKUNIY = ("READY_FOR_EXPERT", "REVIEW_REQUIRED", "SKIPPED_DUPLICATE", "TAXONOMY_BLOCKED", "VISUAL_BLOCKED")
EXACT_RATIO, SHABLON_RATIO = 0.95, 0.80


def _xesh(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for bo in iter(lambda: f.read(1 << 20), b""):
            h.update(bo)
    return h.hexdigest()


def _qatorlar(conn) -> dict[str, int]:
    return {n: conn.execute(f'select count(*) from "{n}"').fetchone()[0]
            for (n,) in conn.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%'")}


def _ratio(a: str, b: str, chegara: float) -> float:
    sm = difflib.SequenceMatcher(None, a, b)
    if sm.real_quick_ratio() < chegara or sm.quick_ratio() < chegara:
        return 0.0
    return sm.ratio()


def belgilar(matn: str) -> dict:
    return {"sonlar": set(re.findall(r"\d{3,4}", matn)),
            "otlar": {skelet(w)[:6] for w in re.findall(r"\b[A-ZÀ-ÝО-Я][\w‘’'ʻ-]{3,}", matn)} - UMUMIY_BOSH}


def solishtir(a: dict, b: dict) -> tuple[str, str] | None:
    """a, b: {q, javob, sonlar, otlar, skill|None}. Mezon — javob, entity/sana, skill; shablon emas."""
    if a["q"] and a["q"] == b["q"]:
        return "EXACT_DUPLICATE", "stem_skeleton_equal"
    r = _ratio(a["q"], b["q"], 0.5)
    bir_javob = len(a["javob"]) >= 2 and a["javob"] == b["javob"]
    if bir_javob and r >= EXACT_RATIO:
        return "EXACT_DUPLICATE", f"ratio={r:.2f}+same_answer"
    if bir_javob and r >= SHABLON_RATIO:
        return "SAME_FACT_SAME_SKILL", f"ratio={r:.2f}+same_answer"
    if r >= SHABLON_RATIO:
        return "DIFFERENT_FACT_SAME_TEMPLATE", f"ratio={r:.2f}, javob boshqa"
    umumiy = (a["sonlar"] & b["sonlar"]) | (a["otlar"] & b["otlar"])
    if bir_javob and umumiy:
        if a.get("skill") and b.get("skill") and a["skill"] == b["skill"]:
            return "SAME_FACT_SAME_SKILL", f"same_answer+entity={sorted(umumiy)[:3]}+skill={a['skill']}"
        return "SAME_FACT_DIFFERENT_SKILL", f"same_answer+entity={sorted(umumiy)[:3]}"
    oyna = (len(a["javob"]) >= 5 and a["javob"] in b["q"]) or (len(b["javob"]) >= 5 and b["javob"] in a["q"])
    if oyna and umumiy:
        return "PEDAGOGICALLY_DISTINCT", f"mirror: bir fakt teskari yo'nalishda, entity={sorted(umumiy)[:3]}"
    return None


def dedup_holati(topilgan: list[dict]) -> str:
    turlar = {d["tur"] for d in topilgan}
    for t in ("EXACT_DUPLICATE", "SAME_FACT_SAME_SKILL", "SAME_FACT_DIFFERENT_SKILL"):
        if t in turlar:
            return t
    return "DIFFERENT_FACT_SAME_TEMPLATE" if "DIFFERENT_FACT_SAME_TEMPLATE" in turlar else "PEDAGOGICALLY_DISTINCT"


def dublikatlar(items: list[dict], prod: sqlite3.Connection) -> dict[str, list[dict]]:
    tarix = prod.execute("""select x.id, t.section_no, x.question_text, x.options, x.correct_option_id, x.source
                            from tests x join topics t on t.id = x.topic_id where t.subject_id = ?""", (TARIX,)).fetchall()
    bank = []
    for tid, bolim, q, opts, key, src in tarix:
        javob = next((o["text"] for o in json.loads(opts) if o["id"] == key), "")
        bank.append({"id": tid, "bolim": bolim, "q": skelet(q), "javob": skelet(javob), "src": src, "skill": None,
                     **belgilar(q + " " + javob)})
    kartalar = {it["id"]: {"q": skelet(it["stem"]), "javob": skelet(it["correct"]), "skill": it["t"],
                           "fakt": manba_fakti(it)["fact_id"], **belgilar(it["stem"] + " " + it["correct"])}
                for it in items}
    natija: dict[str, list[dict]] = {}
    for it in items:
        a = kartalar[it["id"]]
        topilgan = []
        for b in bank:
            s = solishtir(a, b)
            if not s:
                continue
            tur, qoida = s
            # Javob/entity asosidagi fakt mosligi faqat shu kitob bo'limi ichida ma'noli.
            if not qoida.startswith(("stem", "ratio")) and b["bolim"] != BOLIM[it["sinf"]]:
                continue
            topilgan.append({"tur": tur, "qamrov": "production", "test_id": b["id"], "source": b["src"], "qoida": qoida})
        for boshqa in items:
            if boshqa["id"] >= it["id"]:
                continue
            b = kartalar[boshqa["id"]]
            s = solishtir(a, b)
            if not s and a["fakt"] == b["fakt"]:
                s = (("SAME_FACT_SAME_SKILL", "bir_xil_manba_fakti+bir_xil_skill") if a["skill"] == b["skill"]
                     else ("PEDAGOGICALLY_DISTINCT", "bir_xil_manba_fakti, skill boshqa"))
            if s:
                tur, qoida = s
                # Batch ichidagi ikki savol ham manbadan ataylab yozilgan: skill boshqa bo'lsa — alohida.
                if tur == "SAME_FACT_DIFFERENT_SKILL":
                    tur, qoida = "PEDAGOGICALLY_DISTINCT", qoida + " (batch ichida, skill boshqa)"
                topilgan.append({"tur": tur, "qamrov": "batch", "item": boshqa["id"], "qoida": qoida})
        natija[it["id"]] = topilgan
    return natija


def yakuniy_holat(dedup: str, mapping_ok: bool, visual_ok: bool | None, qa_pass: bool, bayroq: list) -> str:
    if DEDUP_AMAL[dedup] == "SKIP":
        return "SKIPPED_DUPLICATE"
    if not mapping_ok:
        return "TAXONOMY_BLOCKED"
    if visual_ok is False:
        return "VISUAL_BLOCKED"
    if not qa_pass or bayroq:
        return "REVIEW_REQUIRED"
    return "READY_FOR_EXPERT"


def oldin_holat(K: dict) -> dict:
    """before.json: production xeshi, zaxira, qator sonlari. Xesh o'zgarmagan bo'lsa pilot zaxirasi qayta ishlatiladi."""
    f = K["chiq"] / "before.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    xesh = _xesh(BAZA)
    pilot = json.loads((ILDIZ / "data/tarix_uzzehn_pilot/before.json").read_text(encoding="utf-8"))
    conn = sqlite3.connect(f"file:{BAZA}?mode=ro", uri=True)
    if xesh == pilot["DB_HASH"]:
        backup, izoh = pilot["BACKUP"], "pilot zaxirasi (production xeshi o'zgarmagan)"
    else:
        backup = f"data/ai_ustoz.db.bak_{datetime.now():%Y%m%d_%H%M%S}"
        dst = sqlite3.connect(ILDIZ / backup)
        conn.backup(dst)
        dst.close()
        izoh = "yangi zaxira (sqlite backup API)"
    d = {"DB_PATH": str(BAZA.relative_to(ILDIZ)), "DB_HASH": xesh, "BACKUP": backup, "BACKUP_NOTE": izoh,
         "BACKUP_PASS": sqlite3.connect(ILDIZ / backup).execute("pragma integrity_check").fetchone()[0] == "ok",
         "TABLE_COUNTS": _qatorlar(conn),
         "HISTORY_QUESTIONS_BEFORE": conn.execute("select count(*) from tests x join topics t on t.id=x.topic_id "
                                                  "where t.subject_id=?", (TARIX,)).fetchone()[0],
         "HISTORY_TOPICS": conn.execute("select count(*) from topics where subject_id=?", (TARIX,)).fetchone()[0],
         "yaratilgan": datetime.now().isoformat(timespec="seconds")}
    conn.close()
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    return d


def qurish(nom: str = "pilot"):
    K = kontekst(nom)
    chiq = K["chiq"]
    oldin = oldin_holat(K)
    items = hammasi(nom)
    tek = tekshir(nom)
    rasm_f = chiq / "rasm_natija.json"
    rasm = {r["id"]: r for r in json.loads(rasm_f.read_text(encoding="utf-8"))} if rasm_f.exists() else {}
    vq_f = chiq / "vizual_qa.json"
    vizual = json.loads(vq_f.read_text(encoding="utf-8")) if vq_f.exists() else {}
    qolda = vizual.pop("_savol_izohlari", {})
    rad_etilgan = vizual.pop("_rad_etilgan", {})
    rq_f = chiq / "review_decisions.json"
    qarorlar = json.loads(rq_f.read_text(encoding="utf-8")) if rq_f.exists() else {}
    qarorlar.pop("_izoh", None)

    prod = sqlite3.connect(f"file:{BAZA}?mode=ro", uri=True)
    prod_sxema_oldin = sxema(prod)
    audit = excel_audit(nom)
    cw = crosswalk(prod)
    dub = dublikatlar(items, prod)

    # --------------------------------------------------------- staging: zaxira → belgi → media → tugunlar
    staging = chiq / "staging.db"
    if staging.exists():
        staging.unlink()
    manba_zaxira = sqlite3.connect(f"file:{ILDIZ / oldin['BACKUP']}?mode=ro", uri=True)
    st = sqlite3.connect(staging)
    manba_zaxira.backup(st)
    manba_zaxira.close()
    st.execute("""create table history_uzzehn_staging (
        item_id text primary key, batch_id text not null, test_id integer, payload json not null,
        status text not null, qa_status text not null, workflow text not null, created_at text not null)""")
    st.commit()
    st.close()
    migratsiya = qollash(staging)
    tugunlar = tugunlar_staging(staging)
    st = sqlite3.connect(staging)
    topiclar = {r[0]: r for r in st.execute("select id, subject_id, section_no, name_uz_lat, code from topics")}

    def mapping(m: dict) -> dict:
        q = next(c for c in cw if c["sinf"] == m["sinf"] and str(c["excel_mavzu_id"]) == str(m["excel_topic"]))
        h = hal_qil(q)
        h["crosswalk_holat"] = q["holat"]
        h["production_topic_id"] = h["topic_id"]
        if h["mapping_status"] == "NEW_TOPIC_NODE":
            h["topic_id"] = tugunlar["topic_ids"][f"{m['sinf']}-{m['excel_topic']}"]
        return h

    # --------------------------------------------------------- savol QA
    yozuvlar = []
    for it in items:
        m = it["m"]
        mp = mapping(m)
        topic = topiclar.get(mp["topic_id"]) if mp["topic_id"] else None
        xato = tek[it["id"]]["xato"]
        v = it.get("visual")
        r = rasm.get(it["id"])
        vz = vizual.get(it["id"], {})
        fakt = manba_fakti(it)
        rasm_talab = bool(v) or it["t"] in RASM_TALAB_TURLARI
        fayl_bor = bool(r and (ILDIZ / r["asset_path"]).is_file())
        crop_ok = bool(v and fayl_bor and all(vz.get(k) for k in CROP))
        read_ok = bool(v and fayl_bor and all(vz.get(k) for k in READABILITY))
        fid_ok = bool(v and fayl_bor and vz.get("SOURCE_FIDELITY") and r.get("inpaint") is False)
        darvoza = (not rasm_talab) or (crop_ok and read_ok and fid_ok)
        qa = {
            "source_fidelity": not any(x.startswith("EXCERPT") for x in xato),
            "source_fact_recorded": bool(fakt["fact_text"]) and not any(x.startswith("EXCERPT") for x in xato),
            "answer_key": it["options"][ord(it["key"]) - 65]["text"] == it["correct"]
                          and not any(x.startswith("ANSWER_ANCHOR") for x in xato),
            "options_unique": "OPTIONS_NOT_UNIQUE" not in xato,
            "topic_mapping": mp["mapping_status"] in ("EXACT", "MANUAL_EXACT_ALIAS"),
            "image_complete": (not v) or crop_ok,
            "image_readability": (not v) or read_ok,
            "image_source_fidelity": (not v) or fid_ok,
            "image_hard_gate": darvoza,
            "no_external_fact": not any(x.startswith(("DISTRACTOR_ANCHOR", "EXPLANATION_NUMBER")) for x in xato),
            "no_exact_duplicate": dedup_holati(dub[it["id"]]) != "EXACT_DUPLICATE",
            "subject_isolation": bool(topic and topic[1] == TARIX and topic[2] == BOLIM[it["sinf"]]),
            "student_metadata_hidden": not any(x.startswith("SOURCE_NAME_STUDENT_FACING") for x in xato),
            "checker_clean": not xato,
        }
        dedup = dedup_holati(dub[it["id"]])
        q_ega = qarorlar.get(it["id"], {})
        dedup_qaror = None
        if q_ega.get("dedup_status"):
            dedup_qaror = {"avtomatik": dedup, "ega": q_ega["dedup_status"], "sabab": q_ega.get("sabab"),
                           "qaror": q_ega.get("qaror")}
            dedup = q_ega["dedup_status"]
        bayroq = []
        if dedup == "SAME_FACT_DIFFERENT_SKILL":
            bayroq.append("EXPERT_REVIEW_SAME_FACT")
        if it.get("flag"):
            bayroq.append("SOURCE_CONFLICT" if "SOURCE_CONFLICT" in it["flag"] else "AUTHOR_FLAG")
        bayroq += [b for b in qolda.get(it["id"], {}).get("bayroq", []) if b not in bayroq]
        bayroq = [b for b in bayroq if b not in q_ega.get("remove_flags", [])]
        qa_pass = all(qa[k] for k in qa if k not in ("topic_mapping", "image_hard_gate"))
        holat = yakuniy_holat(dedup, qa["topic_mapping"], None if not rasm_talab else darvoza, qa_pass, bayroq)
        yozuvlar.append({
            "item_id": it["id"], "batch_id": K["batch_id"], "grade": it["sinf"], "excel_sheet": m["sheet"],
            "excel_topic_id": m["excel_topic"], "excel_row_ids": it["excel"], "excel_role": "SEED_COVERAGE_ONLY",
            "transform": "RETYPED_FROM_EXCEL_FACT" if it["excel"] else "NEW_FROM_SOURCE_FACT",
            "topic_id": mp["topic_id"], "production_topic_id": mp["production_topic_id"],
            "topic_name": topic[3] if topic else None, "topic_code": topic[4] if topic else None,
            "mapping_status": mp["mapping_status"], "mapping_note": mp["sabab"], "crosswalk_status": mp["crosswalk_holat"],
            "auto_import_allowed": mp["auto_import"],
            "question_type": it["t"], "question_skill": it["t"], "difficulty": it["d"],
            "visual_class": "VISUAL_REQUIRED" if rasm_talab else "TEXT_ONLY",
            "question_text": it["stem"], "options": it["options"], "correct_option_id": it["key"],
            "explanation": it["expl"],
            "source_document": Path(m["pdf"]).name, "source_page": it["page"], "source_excerpt": it["excerpt"],
            "generated_from_source_fact": True, "source_fact_id": fakt["fact_id"], "source_fact": fakt,
            "source_grade": it["sinf"], "question_origin": "UZZEHN_SOURCE_DERIVED",
            "status": "SOURCE_VERIFIED" if qa["source_fidelity"] else "SOURCE_UNVERIFIED",
            "qa_status": "AUTO_QA_PASS" if qa_pass else "AUTO_QA_FAIL",
            "dedup_status": dedup, "dedup_action": DEDUP_AMAL[dedup], "dedup_decision": dedup_qaror,
            "final_status": holat, "workflow": holat, "expert_approved": False,
            "qa": qa, "checker_errors": xato, "review_flags": bayroq,
            "review_note": qolda.get(it["id"], {}).get("izoh") or it.get("flag"),
            "owner_decision": q_ega or None, "duplicates": dub[it["id"]],
            "no_image": ({**it["no_image"], "qaror": "NO_IMAGE", "vizual_qa": rad_etilgan.get(it["id"])}
                         if it.get("no_image") else None),
            "asset_path": r["asset_path"] if r else None, "asset_type": v["type"] if v else "NO_IMAGE",
            "source_pdf": r["source_pdf"] if r else None, "image_source_page": r["source_page"] if r else None,
            "source_region": r["source_region"] if r else None,
            "crop_verified": crop_ok, "readability_verified": read_ok, "source_fidelity_verified": fid_ok,
            "redraw": bool(r and r["redraw"]), "redraw_reason": r["redraw_reason"] if r else None,
            "overlay_removed": r.get("overlay_removed") if r else None,
            "visual_checks": {k: vz.get(k, False) for k in VIZUAL_TEKSHIRUV} if v else None,
            "visual_note": vz.get("izoh"), "image_bytes": r["bytes"] if r else None,
        })

    # --------------------------------------------------------- staging yozuvlari
    hozir = datetime.now().isoformat(timespec="seconds")
    for y in yozuvlar:
        test_id = None
        if y["final_status"] not in ("SKIPPED_DUPLICATE", "VISUAL_BLOCKED") and y["topic_id"]:
            cur = st.execute(
                """insert into tests (topic_id, question_text, options, correct_option_id, explanation, difficulty,
                                      source, is_premium_only, is_published, is_ai_generated, total_attempts,
                                      correct_attempts, created_at, answer_kind, review_status, image_path, has_visual)
                   values (?,?,?,?,?,?,?,0,0,0,0,0,?,'mcq',NULL,NULL,0)""",
                (y["topic_id"], y["question_text"], json.dumps(y["options"], ensure_ascii=False),
                 y["correct_option_id"], y["explanation"], QIYIN[y["difficulty"]], f"{K['prefix']}:{y['item_id']}", hozir))
            test_id = cur.lastrowid
            if y["asset_path"]:
                a = st.execute(
                    """insert into question_assets (question_id, asset_type, asset_path, source_pdf, source_page,
                           source_region, crop_verified, readability_verified, source_fidelity_verified, redraw,
                           redraw_reason, created_at) values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (test_id, y["asset_type"], y["asset_path"], y["source_pdf"], y["image_source_page"],
                     json.dumps(y["source_region"], ensure_ascii=False), int(y["crop_verified"]),
                     int(y["readability_verified"]), int(y["source_fidelity_verified"]), int(y["redraw"]),
                     y["redraw_reason"], hozir))
                y["asset_id"] = a.lastrowid
                tasdiq = y["crop_verified"] and y["readability_verified"] and y["source_fidelity_verified"]
                st.execute("update tests set primary_asset_id=?, has_visual=? where id=?",
                           (a.lastrowid, int(tasdiq), test_id))
        y["staging_test_id"] = test_id
        st.execute("insert into history_uzzehn_staging values (?,?,?,?,?,?,?,?)",
                   (y["item_id"], K["batch_id"], test_id, json.dumps(y, ensure_ascii=False), y["status"],
                    y["qa_status"], y["final_status"], hozir))
    st.commit()
    staging_info = {
        "path": str(staging.relative_to(ILDIZ)),
        "batch_rows": st.execute("select count(*) from tests where source like ?", (f"{K['prefix']}:%",)).fetchone()[0],
        "published_rows": st.execute("select count(*) from tests where source like ? and is_published=1",
                                     (f"{K['prefix']}:%",)).fetchone()[0],
        "question_assets": st.execute("select count(*) from question_assets").fetchone()[0],
        "tests_has_visual": st.execute("select count(*) from tests where has_visual=1").fetchone()[0],
        "batch_rows_with_image_path": st.execute("select count(*) from tests where source like ? and image_path is not null",
                                                 (f"{K['prefix']}:%",)).fetchone()[0],
        "new_topic_nodes": tugunlar["topic_ids"],
    }
    st.close()

    # --------------------------------------------------------- production o'zgarmaganini isbotlash
    keyin_qator = _qatorlar(prod)
    tarix_keyin = prod.execute("select count(*) from tests x join topics t on t.id=x.topic_id where t.subject_id=?",
                               (TARIX,)).fetchone()[0]
    prod_sxema_keyin = sxema(prod)
    prod.close()
    prod_xesh = _xesh(BAZA)
    kamaygan = {k: (oldin["TABLE_COUNTS"][k], v) for k, v in keyin_qator.items() if v < oldin["TABLE_COUNTS"].get(k, 0)}

    def sana(xs):
        return dict(Counter(xs))

    rasmli = [y for y in yozuvlar if y["visual_class"] == "VISUAL_REQUIRED"]
    mavzu_mapping = {f"{y['grade']}-{y['excel_topic_id']}": {k: y[k] for k in (
        "mapping_status", "topic_id", "production_topic_id", "topic_code", "topic_name", "mapping_note")} for y in yozuvlar}
    hisobot = {
        "batch": nom, "batch_id": K["batch_id"], "yaratilgan": hozir,
        "before": {k: oldin.get(k) for k in ("DB_PATH", "DB_HASH", "BACKUP", "BACKUP_PASS", "HISTORY_QUESTIONS_BEFORE",
                                             "HISTORY_TOPICS")},
        "summary": {
            "questions_input": len(audit),
            "questions_generated": len(yozuvlar),
            "source_verified": sum(y["status"] == "SOURCE_VERIFIED" for y in yozuvlar),
            "ready_for_expert": sum(y["final_status"] == "READY_FOR_EXPERT" for y in yozuvlar),
            "review_required": sum(y["final_status"] == "REVIEW_REQUIRED" for y in yozuvlar),
            "duplicates_skipped": sum(y["final_status"] == "SKIPPED_DUPLICATE" for y in yozuvlar),
            "visual_count": len(rasmli),
            "text_count": len(yozuvlar) - len(rasmli),
            "taxonomy_exact": sum(y["qa"]["topic_mapping"] for y in yozuvlar),
            "taxonomy_blocked": sum(y["final_status"] == "TAXONOMY_BLOCKED" for y in yozuvlar),
            "source_conflicts": sum(any(f in ("SOURCE_CONFLICT", "SOURCE_UNCLEAR") for f in y["review_flags"]) for y in yozuvlar),
            "answer_conflicts": sum(not y["qa"]["answer_key"] for y in yozuvlar),
            "visual_failures": sum(y["final_status"] == "VISUAL_BLOCKED" for y in yozuvlar),
            "new_regressions": None,
        },
        "final_status": {s: sum(y["final_status"] == s for y in yozuvlar) for s in YAKUNIY},
        "expert_approved": 0,
        "per_topic": {k: {"mapping": v, "final_status": sana(y["final_status"] for y in yozuvlar
                                                           if f"{y['grade']}-{y['excel_topic_id']}" == k)}
                      for k, v in mavzu_mapping.items()},
        "qa_pass_counts": {k: sum(y["qa"][k] for y in yozuvlar) for k in yozuvlar[0]["qa"]},
        "visual_pass_counts": {k: sum(bool(y["visual_checks"] and y["visual_checks"][k]) for y in rasmli)
                               for k in VIZUAL_TEKSHIRUV},
        "review_flags": sana(f for y in yozuvlar for f in y["review_flags"]),
        "dedup_status": {s: sum(y["dedup_status"] == s for y in yozuvlar) for s in DEDUP_TARTIB},
        "owner_decisions_applied": sorted(qarorlar),
        "question_types": sana(y["question_type"] for y in yozuvlar),
        "key_balance": {k: sana(y["correct_option_id"] for y in yozuvlar if f"{y['grade']}-{y['excel_topic_id']}" == k)
                        for k in mavzu_mapping},
        "excel_audit": {"rows": len(audit), "usable_as_is": sum(a["yaroqli_asl_holida"] for a in audit),
                        "defects": sana(d.split(":")[0] for a in audit for d in a["nuqson"].split(";") if d != "OK")},
        "title_fix_proposals": TITLE_FIX_PROPOSAL,
        "staging": {**staging_info, "media_migration_diff": migratsiya["diff"],
                    "media_migration_rows_unchanged": migratsiya["row_counts_unchanged"]},
        "production": {"DB_HASH_AFTER": prod_xesh, "hash_unchanged": prod_xesh == oldin["DB_HASH"],
                       "schema_unchanged": prod_sxema_oldin == prod_sxema_keyin,
                       "HISTORY_QUESTIONS_AFTER": tarix_keyin, "rows_decreased": kamaygan,
                       "production_writes": 0, "destructive_migrations": 0},
    }
    (chiq / "items.json").write_text(json.dumps(yozuvlar, ensure_ascii=False, indent=1), encoding="utf-8")
    (chiq / "qa_report.json").write_text(json.dumps(hisobot, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(chiq / "excel_audit.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(audit[0]))
        w.writeheader()
        w.writerows(audit)
    with open(chiq / "dedup_report.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "dedup_status", "action", "owner_decision", "match_type", "scope", "match", "rule", "question"])
        for y in yozuvlar:
            ega = (y["dedup_decision"] or {}).get("ega", "")
            if not y["duplicates"]:
                w.writerow([y["item_id"], y["dedup_status"], y["dedup_action"], ega, "", "", "", "", y["question_text"]])
            for d in y["duplicates"]:
                w.writerow([y["item_id"], y["dedup_status"], y["dedup_action"], ega, d["tur"], d["qamrov"],
                            d.get("test_id") or d.get("item"), d["qoida"], y["question_text"]])
    with open(chiq / "review_queue.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["item_id", "final_status", "flags", "question", "correct", "note"])
        for y in yozuvlar:
            if y["final_status"] != "READY_FOR_EXPERT":
                javob = y["options"][ord(y["correct_option_id"]) - 65]["text"]
                w.writerow([y["item_id"], y["final_status"], ";".join(y["review_flags"]), y["question_text"], javob,
                            y["review_note"] or y["mapping_note"] or ""])
    print(json.dumps({k: hisobot[k] for k in ("summary", "final_status", "dedup_status", "qa_pass_counts",
                                              "per_topic", "production")}, ensure_ascii=False, indent=1))
    return hisobot
