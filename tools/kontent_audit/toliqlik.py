# -*- coding: utf-8 -*-
"""KONTENT TO'LIQLIGI MATRITSASI — nazariya + video + test + 5 daraja +
oraliq + mock.

Savol endi «nechta savol bor?» emas. Savol shu: HAR MAVZUDA to'liq
o'quv paketi bormi?

    MAVZU → nazariya · video · test · L1..L5 · oraliq · mock

Uch joyni ALOHIDA sanaymiz va hech qachon aralashtirmaymiz (5-band):

    DISK      — loyihada fayl bor
    BAZA      — `ai_ustoz.db` da yozuv bor
    O'QUVCHI  — bot/Mini App ko'rsatadi (nashrda + toza bankda)

«Diskda bor, bazada yo'q» — bu MISSING_INTEGRATION, MISSING_CONTENT emas.

AI hech narsa TO'QIMAYDI: na nazariya, na savol, na qiyinlik darajasi.
Qiyinlik faqat manbada yozilgan bo'lsa olinadi; aks holda UNCLASSIFIED.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import re
import sqlite3
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit import provenans as P  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

TARIX = 5

# Sinf + kitob -> `topics.section_no`. 6-sinfda bitta kitob bor.
SINF_BOLIM = {6: 61, 7: 71, 8: 81, 9: 91, 10: 101, 11: 111}

# Manbalarda uchraydigan 5 daraja yorliqlari -> 1..5.
# IKKALA manba (`tarix_5d` va `history_mocks`) AYNAN shu shkalani ishlatadi.
DARAJA_YORLIQ = {
    "juda oson": 1, "very_easy": 1, "oson": 2, "easy": 2,
    "o'rta": 3, "orta": 3, "medium": 3,
    "qiyin": 4, "hard": 4, "juda qiyin": 5, "very_hard": 5,
}
DARAJALAR = (1, 2, 3, 4, 5)

KOVALAR = ("0", "1-4", "5-9", "10-19", "20-29", "30-49", "50+")


def kova(n: int) -> str:
    if n == 0:
        return "0"
    if n < 5:
        return "1-4"
    if n < 10:
        return "5-9"
    if n < 20:
        return "10-19"
    if n < 30:
        return "20-29"
    if n < 50:
        return "30-49"
    return "50+"


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[\u2018\u2019\u02bb\u02bc'`\u00b4]", "'", s)
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def xesh(s: str) -> str:
    return hashlib.sha256(normalize(s).encode("utf-8")).hexdigest()[:16]


def savol_izi(q: dict) -> str:
    """Savolning mazmun izi: ko'rsatma + variantlar + moslashtirish bandlari.

    Variantlar TARTIBLANADI, chunki bir savolning variant tartibi ikki
    nashrda har xil bo'lishi mumkin; bu hali ham AYNAN o'sha savol.
    """
    bolaklar = [str(q.get("stem") or q.get("question_text") or "")]
    for kalit in ("opts", "options", "items"):
        v = q.get(kalit)
        if isinstance(v, (list, tuple)):
            bolaklar += sorted(str(x) for x in v)
    return " | ".join(x for x in bolaklar if x.strip())


def daraja_kodi(*nomzodlar) -> int | None:
    """Manbada yozilgan qiyinlikni 1..5 ga o'giradi. TAXMIN QILMAYDI."""
    for x in nomzodlar:
        if x is None or x == "":
            continue
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            n = int(x)
            if n in DARAJALAR:
                return n
            continue
        k = str(x).strip()
        if k.isdigit() and int(k) in DARAJALAR:
            return int(k)
        n = DARAJA_YORLIQ.get(normalize(k))
        if n:
            return n
    return None


# ═══════════════════════════════════════════════════════════════════
# MANBALARNI O'QISH
# ═══════════════════════════════════════════════════════════════════

def mavzular_oqi(ish) -> tuple[list[dict], dict]:
    """390 kanonik mavzu + (bo'lim, tartib) bo'yicha indeks."""
    mavzular = [dict(r) for r in ish.execute(
        'select id, code, name_uz_lat nom, section_no, "order" tartib'
        " from topics where subject_id=? order by section_no, \"order\"", (TARIX,))]
    # Har bo'lim ichida mavzular tartib bo'yicha 1-dan sanaladi; manbalardagi
    # «§ raqami» aynan shu ichki o'rin.
    ichki = defaultdict(list)
    for m in mavzular:
        ichki[m["section_no"] or 0].append(m)
    indeks = {}
    for bolim, royxat in ichki.items():
        royxat.sort(key=lambda x: x["tartib"])
        for i, m in enumerate(royxat, 1):
            indeks[(bolim, i)] = m
    return mavzular, indeks


def nazariya_diskda(csv_yoli: Path) -> tuple[dict, dict]:
    """THEORY_INVENTORY.csv -> mavzu id bo'yicha fayl va bet soni."""
    fayl = defaultdict(int)
    det = defaultdict(int)
    if not csv_yoli.exists():
        return fayl, det
    for q in csv.DictReader(io.open(csv_yoli, encoding="utf-8-sig"), delimiter=";"):
        tid = q.get("existing_topic_id")
        if not tid:
            continue
        fayl[int(tid)] += 1
        if q.get("deterministic_link") == "HA":
            det[int(tid)] += 1
    return fayl, det


def bes_daraja_5d(yol: Path, indeks: dict) -> tuple[dict, dict]:
    """`data/tarix_5d` — mavzu bo'yicha L1..L5.

    Bu EXPERIMENTAL to'plam: mavzuga bog'lanishi deterministik
    (sinf + mavzu tartibi), lekin savollari mashina aralashtirgan.
    Shuning uchun alohida ustunda beriladi, usable bilan qo'shilmaydi.
    """
    if not yol.exists():
        return {}, {}
    d = json.loads(yol.read_text(encoding="utf-8"))
    items = d["items"] if isinstance(d, dict) else d
    daraja = defaultdict(Counter)
    boglanmadi = Counter()
    for x in items:
        sinf = int(x["grade"])
        xom = str(x["topic_id"]).strip()
        # «015a» kabi qo'shimchali kod bor: darslikda mavzu ikkiga bo'lingan,
        # ya'ni tartib raqami bazadagi o'rin bilan siljiydi. TAXMIN
        # QILMAYMIZ — bunday yozuv bog'lanmagan deb sanaladi.
        if not xom.isdigit():
            boglanmadi[f"{sinf}:{xom}"] += 1
            continue
        m = indeks.get((SINF_BOLIM.get(sinf, 0), int(xom)))
        n = daraja_kodi(x.get("difficulty_code"), x.get("difficulty"))
        if not m:
            boglanmadi[sinf] += 1
            continue
        daraja[m["id"]][n or 0] += 1
    return daraja, dict(boglanmadi)


def oraliq_testlar(ildiz: Path, indeks: dict) -> list[dict]:
    """`data/history_mocks` — 5–10 mavzulik ORALIQ (blok) testlar.

    Manbaning O'Z grouping'i saqlanadi (20-band): 1-10-§, 11-20-§ va h.k.
    AI har 5 mavzuda yangi test YASAMAYDI.
    """
    natija = []
    for js in sorted(ildiz.glob("*/mock_*/questions.json")):
        d = json.loads(js.read_text(encoding="utf-8"))
        savollar = d.get("questions", [])
        daraja = Counter()
        mavzu_nomlari = Counter()
        kalitsiz = 0
        manbasiz = 0
        for q in savollar:
            n = daraja_kodi(q.get("difficulty"), q.get("difficulty_design"),
                            q.get("difficulty_label"))
            daraja[n or 0] += 1
            mavzu_nomlari[str(q.get("topic_id") or "")] += 1
            if not (q.get("correct_key") or q.get("correct_answer")):
                kalitsiz += 1
            if not (q.get("source_page") or q.get("sources")
                    or q.get("source_file")):
                manbasiz += 1

        # Manbadagi § raqamlari -> kanonik mavzu id lari.
        sinf = int(d.get("grade") or 0)
        bolim = SINF_BOLIM.get(sinf, 0)
        # 9-sinf jahon tarixi uchun bo'lim kodi 92 (91 = O'zbekiston tarixi).
        if "jahon" in str(js.parent.parent.name).lower():
            bolim = sinf * 10 + 2
        mavzu_idlari, topilmadi = [], []
        for t in sorted(mavzu_nomlari, key=lambda x: int(x) if x.isdigit() else 0):
            if not t.isdigit():
                continue
            m = indeks.get((bolim, int(t)))
            (mavzu_idlari if m else topilmadi).append(m["id"] if m else int(t))

        natija.append({
            "intermediate_id": d.get("mock_code", js.parent.name),
            "subject": "tarix",
            "title": f"{d.get('subject_uz','')} {d.get('topic_range','')}".strip(),
            "grade": sinf,
            "topic_range": d.get("topic_range", ""),
            "covered_topic_ids": ",".join(str(x) for x in mavzu_idlari),
            "covered_topic_count": len(mavzu_idlari),
            "unmapped_source_topics": ",".join(str(x) for x in topilmadi),
            "question_count": len(savollar),
            "questions_without_key": kalitsiz,
            "questions_without_source": manbasiz,
            "L1": daraja[1], "L2": daraja[2], "L3": daraja[3],
            "L4": daraja[4], "L5": daraja[5], "unclassified": daraja[0],
            "source_file": d.get("source_file", ""),
            "expert_approved": bool(d.get("expert_approved")),
            "published": bool(d.get("published")),
            "db_status": "IMPORT QILINMAGAN",
            "gap_type": "SOURCE_EXISTS_NOT_IMPORTED",
            "yol": str(js.parent).replace("\\", "/"),
        })
    return natija


def uzzehn_mocklar(ildiz: Path) -> list[dict]:
    """`fanlar/tarix/mocktest/UZZEHN_MOCK_TARIX_NN` — savollar `build/savollar.py` da."""
    natija = []
    for papka in sorted(ildiz.glob("UZZEHN_MOCK_TARIX_*")):
        fayl = papka / "build" / "savollar.py"
        savollar = []
        if fayl.exists():
            spec = importlib.util.spec_from_file_location(
                f"_mock_{papka.name}", fayl)
            mod = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mod)
                savollar = list(getattr(mod, "SAVOLLAR", []))
            except Exception as e:                       # noqa: BLE001
                savollar = []
                print(f"  ! {papka.name}: {e}")
        kalit = papka / "bot_kaliti.md"
        natija.append({
            "mock_id": papka.name,
            "source_dir": str(papka).replace("\\", "/"),
            "question_count": len(savollar),
            "has_key_file": kalit.exists(),
            "kinds": dict(Counter(q.get("tur", "?") for q in savollar)),
            # Ustma-ustlik xeshi stem + variantlar + bandlar ustidan
            # olinadi. FAQAT `stem` xato natija beradi: moslashtirish
            # savollarida stem umumiy ko'rsatma bo'lib, mazmuni butunlay
            # boshqa savollar bir xil bo'lib chiqadi.
            "xeshlar": [xesh(savol_izi(q)) for q in savollar if savol_izi(q)],
        })
    return natija


def mock_bazada(ish) -> list[dict]:
    return [dict(r) for r in ish.execute(
        "select id, slug, name, question_count, is_published, is_manual,"
        " (select count(*) from mock_test_items i where i.mock_id=m.id) slot,"
        " (select count(i.question_id) from mock_test_items i where i.mock_id=m.id) bogli"
        " from mock_tests m where subject_id=? order by id", (TARIX,))]


# ═══════════════════════════════════════════════════════════════════
# ASOSIY
# ═══════════════════════════════════════════════════════════════════

def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ishchi", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--bank", default="data/rebuild/tarix_bank.db")
    p.add_argument("--loyiha", default="E:/soxb/testyangiloyiha")
    p.add_argument("--nazariya", default="audit/tarix/THEORY_INVENTORY.csv")
    p.add_argument("--chiqish", default="audit/tarix")
    a = p.parse_args(argv)

    loyiha = Path(a.loyiha)
    chiq = Path(a.chiqish)
    chiq.mkdir(parents=True, exist_ok=True)

    ish = sqlite3.connect(f"file:{a.ishchi}?mode=ro", uri=True)
    ish.row_factory = sqlite3.Row
    bank = sqlite3.connect(f"file:{a.bank}?mode=ro", uri=True)
    bank.row_factory = sqlite3.Row

    mavzular, indeks = mavzular_oqi(ish)

    # ── NAZARIYA ──────────────────────────────────────────────────
    nz_disk, nz_det = nazariya_diskda(Path(a.nazariya))
    nz_baza = Counter()
    nz_nashr = Counter()
    for r in ish.execute(
            "select l.topic_id, l.is_published from lessons l join topics t"
            " on t.id=l.topic_id where t.subject_id=?", (TARIX,)):
        nz_baza[r["topic_id"]] += 1
        if r["is_published"]:
            nz_nashr[r["topic_id"]] += 1
    bloklar = Counter(r[0] for r in ish.execute(
        "select lb.topic_id from lesson_blocks lb join topics t"
        " on t.id=lb.topic_id where t.subject_id=?", (TARIX,)))

    # ── VIDEO ─────────────────────────────────────────────────────
    video = Counter()
    video_nashr = Counter()
    for r in ish.execute(
            "select l.topic_id, l.is_published, l.video_url, l.youtube_id,"
            " l.tg_file_id from lessons l join topics t on t.id=l.topic_id"
            " where t.subject_id=?", (TARIX,)):
        if r["video_url"] or r["youtube_id"] or r["tg_file_id"]:
            video[r["topic_id"]] += 1
            if r["is_published"]:
                video_nashr[r["topic_id"]] += 1

    # ── SAVOLLAR (toza bankdan) ───────────────────────────────────
    savol_jami = Counter()
    savol_usable = Counter()
    savol_practice = Counter()
    savol_tasdiq = Counter()
    savol_karantin = Counter()
    for r in bank.execute("select topic_id, oquvchiga, tasnif, tasdiq,"
                          " count(*) n from savollar group by 1,2,3,4"):
        savol_jami[r["topic_id"]] += r["n"]
        if r["oquvchiga"]:
            savol_usable[r["topic_id"]] += r["n"]
        if r["tasnif"] == P.UZZEHN_PRACTICE:
            if r["tasdiq"] == P.TASDIQ_BERILDI:
                savol_tasdiq[r["topic_id"]] += r["n"]
            else:
                savol_practice[r["topic_id"]] += r["n"]
        if r["tasnif"] in (P.QUARANTINED, P.INVALID):
            savol_karantin[r["topic_id"]] += r["n"]

    # ── 5 DARAJA ──────────────────────────────────────────────────
    # BAZADA `tests.difficulty` FLOAT (IRT), 1..5 EMAS — shuning uchun
    # bazadan daraja OLINMAYDI. Faqat manbalarda yozilgani sanaladi.
    d5, d5_boglanmadi = bes_daraja_5d(
        loyiha / "data" / "tarix_5d" / "qa" / "items.json", indeks)

    oraliq = oraliq_testlar(loyiha / "data" / "history_mocks", indeks)
    oraliq_daraja = defaultdict(Counter)
    oraliq_mavzu = defaultdict(list)
    for t in oraliq:
        for tid in (t["covered_topic_ids"].split(",") if t["covered_topic_ids"] else []):
            oraliq_mavzu[int(tid)].append(t["intermediate_id"])

    # ── MOCK ──────────────────────────────────────────────────────
    disk_mock = uzzehn_mocklar(loyiha / "fanlar" / "tarix" / "mocktest")
    baza_mock = mock_bazada(ish)

    # ═══ 1. CONTENT_COMPLETENESS.csv ══════════════════════════════
    qatorlar = []
    for m in mavzular:
        tid = m["id"]
        dd = d5.get(tid, Counter())
        usable = savol_usable[tid]
        # NAZARIYA holati — 16-band lug'ati. «Yuklash kutilmoqda» va
        # «kontent yo'q» ATAYLAB ajratilgan: birinchisida fayl bor.
        if nz_baza[tid]:
            nazariya = "THEORY_IN_DB"
        elif nz_det[tid]:
            nazariya = "THEORY_READY_UPLOAD_PENDING"
        elif nz_disk[tid]:
            nazariya = "THEORY_MAPPING_REVIEW"
        else:
            nazariya = "THEORY_MISSING"

        # VIDEO holati. Tarixda diskda video fayl YO'Q, shuning uchun
        # VIDEO_NOT_LINKED hech qachon chiqmaydi — sun'iy qo'yilmaydi.
        vid = ("VIDEO_READY" if video_nashr[tid] else
               "VIDEO_NOT_LINKED" if video[tid] else "VIDEO_MISSING")

        oraliq_bor = oraliq_mavzu.get(tid, [])

        bloker = []
        if nazariya == "THEORY_MISSING":
            bloker.append("MISSING_THEORY")
        elif nazariya == "THEORY_READY_UPLOAD_PENDING":
            bloker.append("CONTENT_READY_UPLOAD_PENDING")
        elif nazariya == "THEORY_MAPPING_REVIEW":
            bloker.append("MAPPING_REVIEW_REQUIRED")
        if vid == "VIDEO_MISSING":
            bloker.append("MISSING_VIDEO")
        if savol_jami[tid] == 0:
            bloker.append("MISSING_SOURCE")
        elif usable == 0:
            bloker.append("UNVERIFIED")
        if not oraliq_bor:
            bloker.append("MISSING_INTERMEDIATE_TEST")
        yoq = [f"NO_L{n}" for n in DARAJALAR if not dd.get(n)]
        if len(yoq) == 5:
            bloker.append("MISSING_DIFFICULTY")

        holat = ("COMPLETE" if (nazariya == "THEORY_IN_DB"
                                and vid == "VIDEO_READY"
                                and usable > 0 and not yoq and oraliq_bor)
                 else "EMPTY" if (savol_jami[tid] == 0
                                  and nazariya == "THEORY_MISSING"
                                  and vid == "VIDEO_MISSING")
                 else "BLOCKED" if usable == 0 and savol_jami[tid] > 0
                 else "PARTIAL")

        qatorlar.append({
            "topic_id": tid,
            "topic_code": m["code"],
            "taxonomy_family": "trd_" if (m["code"] or "").startswith("trd_") else "tr_",
            "class_section_no": m["section_no"] or "",
            "topic": m["nom"],
            "theory": nazariya,
            "theory_files_on_disk": nz_disk[tid],
            "theory_deterministic": nz_det[tid],
            "theory_in_db": nz_baza[tid],
            "theory_published": nz_nashr[tid],
            "theory_blocks": bloklar[tid],
            "video": vid,
            "video_count": video[tid],
            "video_published": video_nashr[tid],
            "questions_total": savol_jami[tid],
            "questions_usable": usable,
            # 16-band: mashq savollari holat bo'yicha ajratiladi.
            "PRACTICE_APPROVED": savol_tasdiq[tid],
            "PRACTICE_PENDING": savol_practice[tid],
            "PRACTICE_QUARANTINED": savol_karantin[tid],
            "questions_bucket": kova(usable),
            "L1": dd.get(1, 0), "L2": dd.get(2, 0), "L3": dd.get(3, 0),
            "L4": dd.get(4, 0), "L5": dd.get(5, 0),
            "L_source": "tarix_5d (EXPERIMENTAL)" if dd else "",
            "unclassified": savol_jami[tid],   # bazada 1..5 daraja YO'Q
            "intermediate_test": ",".join(oraliq_bor),
            "intermediate_question_count": sum(
                t["question_count"] for t in oraliq
                if t["intermediate_id"] in oraliq_bor),
            # Bloklar hali tasdiqlanmagan; tasdiqlangani bo'lsa,
            # INTERMEDIATE_APPROVED ga o'tadi.
            "intermediate_status": (
                "INTERMEDIATE_APPROVED" if any(
                    t["expert_approved"] for t in oraliq
                    if t["intermediate_id"] in oraliq_bor)
                else "INTERMEDIATE_PENDING" if oraliq_bor
                else "INTERMEDIATE_NONE"),
            "mock_coverage": "YO'Q (mock savollari bankka bog'lanmagan)",
            "status": holat,
            "blocker": "|".join(bloker),
        })

    yoz(chiq / "CONTENT_COMPLETENESS.csv", qatorlar)

    # ═══ 2. INTERMEDIATE_INVENTORY.csv ════════════════════════════
    if oraliq:
        yoz(chiq / "INTERMEDIATE_INVENTORY.csv",
            [{k: v for k, v in t.items()} for t in oraliq])

    # ═══ 3. MOCK_INVENTORY.csv ════════════════════════════════════
    mock_qatorlar = []
    for d in disk_mock:
        mock_qatorlar.append({
            "mock": d["mock_id"], "joy": "DISK",
            "question_count": d["question_count"],
            "has_key": "HA" if d["has_key_file"] else "YO'Q",
            "kinds": json.dumps(d["kinds"], ensure_ascii=False),
            "db_status": "IMPORT QILINMAGAN",
            "gap_type": "SOURCE_EXISTS_NOT_IMPORTED",
            "source": d["source_dir"],
        })
    for t in oraliq:
        mock_qatorlar.append({
            "mock": t["intermediate_id"], "joy": "DISK (oraliq)",
            "question_count": t["question_count"], "has_key": "HA",
            "kinds": "oraliq/blok", "db_status": "IMPORT QILINMAGAN",
            "gap_type": "SOURCE_EXISTS_NOT_IMPORTED", "source": t["yol"]})
    for b in baza_mock:
        mock_qatorlar.append({
            "mock": b["name"], "joy": "BAZA",
            "question_count": b["question_count"],
            "has_key": "HA" if b["slot"] else "YO'Q",
            "kinds": f"slot={b['slot']} bogli_savol={b['bogli']}",
            "db_status": "NASHRDA" if b["is_published"] else "NASHRDA EMAS",
            "gap_type": "" if b["bogli"] else "IMPORTED_NOT_LINKED",
            "source": b["slug"]})
    yoz(chiq / "MOCK_INVENTORY.csv", mock_qatorlar)

    # ═══ 4. MOCK_OVERLAP.csv ══════════════════════════════════════
    bor = [d for d in disk_mock if d["xeshlar"]]
    ustma = []
    for i in range(len(bor)):
        for j in range(i + 1, len(bor)):
            a_, b_ = set(bor[i]["xeshlar"]), set(bor[j]["xeshlar"])
            if not a_ or not b_:
                continue
            k = len(a_ & b_)
            foiz = 100.0 * k / min(len(a_), len(b_))
            if k:
                ustma.append({"mock_a": bor[i]["mock_id"],
                              "mock_b": bor[j]["mock_id"],
                              "shared_questions": k,
                              "overlap_pct": round(foiz, 1),
                              "flag": "NEAR_IDENTICAL" if foiz >= 80 else
                                      "PARTIAL" if foiz >= 20 else "LOW"})
    ustma.sort(key=lambda x: -x["overlap_pct"])
    if ustma:
        yoz(chiq / "MOCK_OVERLAP.csv", ustma)

    # ═══ 5. XULOSA ════════════════════════════════════════════════
    jami = len(qatorlar)
    nz_b = sum(1 for q in qatorlar if q["theory"] == "THEORY_IN_DB")
    nz_d = sum(1 for q in qatorlar
               if q["theory"] in ("THEORY_READY_UPLOAD_PENDING",
                                  "THEORY_MAPPING_REVIEW"))
    vd = sum(1 for q in qatorlar if q["video"] == "VIDEO_READY")
    us = sum(1 for q in qatorlar if q["questions_usable"] > 0)
    or_ = sum(1 for q in qatorlar if q["intermediate_test"])
    d5_bor = sum(1 for q in qatorlar if any(q[f"L{n}"] for n in DARAJALAR))
    d5_toliq = sum(1 for q in qatorlar if all(q[f"L{n}"] for n in DARAJALAR))

    print("=== MAVZU QAMROVI (390) ===")
    print(f"  nazariya BAZADA          : {nz_b}")
    print(f"  nazariya faqat DISKDA    : {nz_d}   <- MISSING_INTEGRATION")
    print(f"  nazariya umuman YO'Q     : {jami - nz_b - nz_d}")
    print(f"  video BAZADA             : {vd}")
    print(f"  usable savol bor         : {us}")
    print(f"  oraliq test qamragan     : {or_}")
    print(f"  5 daraja (5d, EXPERIMENTAL): bor {d5_bor}, to'liq L1-L5 {d5_toliq}")
    print(f"  5d bog'lanmadi           : {d5_boglanmadi}")

    print("\n=== SAVOL KOVASI (usable) ===")
    kv = Counter(q["questions_bucket"] for q in qatorlar)
    for k in KOVALAR:
        print(f"  {kv.get(k, 0):>4} mavzu  {k}")

    print("\n=== HOLAT ===")
    for k, v in Counter(q["status"] for q in qatorlar).most_common():
        print(f"  {v:>4}  {k}")

    print("\n=== ORALIQ TEST ===")
    print(f"  topildi: {len(oraliq)}  savol: {sum(t['question_count'] for t in oraliq)}")
    print(f"  bazaga import qilingan: 0")
    print(f"  kalitsiz savol: {sum(t['questions_without_key'] for t in oraliq)}")

    print("\n=== MOCK ===")
    print(f"  diskda UZZEHN mock  : {len(disk_mock)}  "
          f"(savoli o'qilgan: {len(bor)})")
    print(f"  diskda oraliq blok  : {len(oraliq)}")
    print(f"  bazada              : {len(baza_mock)} "
          f"(nashrda {sum(1 for b in baza_mock if b['is_published'])})")
    print(f"  savol bankka bog'langan: "
          f"{sum(b['bogli'] for b in baza_mock)} / "
          f"{sum(b['slot'] for b in baza_mock)} slot")
    print(f"  ustma-ust juftlik   : {len(ustma)} "
          f"(NEAR_IDENTICAL {sum(1 for x in ustma if x['flag']=='NEAR_IDENTICAL')})")

    xulosa = {
        "mavzu_jami": jami,
        "nazariya": {"bazada": nz_b, "diskda_import_qilinmagan": nz_d,
                     "yoq": jami - nz_b - nz_d},
        "video": {"bazada": vd, "yoq": jami - vd},
        "savol": {"usable_mavzu": us, "kova": dict(kv)},
        "daraja_5": {"manba": "tarix_5d (EXPERIMENTAL) + history_mocks",
                     "bazada_1_5_shkala": False,
                     "bazadagi_difficulty": "FLOAT (IRT), 1..5 EMAS",
                     "mavzu_bor": d5_bor, "mavzu_toliq": d5_toliq,
                     "boglanmadi": d5_boglanmadi},
        "oraliq": {"topildi": len(oraliq),
                   "savol": sum(t["question_count"] for t in oraliq),
                   "import_qilingan": 0,
                   "qamragan_mavzu": or_},
        "mock": {"disk_uzzehn": len(disk_mock), "disk_oraliq": len(oraliq),
                 "bazada": len(baza_mock),
                 "bazada_nashrda": sum(1 for b in baza_mock if b["is_published"]),
                 "savol_boglangan_slot": sum(b["bogli"] for b in baza_mock),
                 "jami_slot": sum(b["slot"] for b in baza_mock),
                 "ustma_ust_juftlik": len(ustma)},
        "holat": dict(Counter(q["status"] for q in qatorlar)),
    }
    (chiq / "toliqlik.json").write_text(
        json.dumps(xulosa, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\n-> {chiq}/CONTENT_COMPLETENESS.csv va boshqalar")
    return 0


def yoz(yol: Path, qatorlar: list[dict]) -> None:
    if not qatorlar:
        return
    ustunlar = list(qatorlar[0])
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ustunlar, delimiter=";",
                           lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(qatorlar)


if __name__ == "__main__":
    raise SystemExit(main())
