# -*- coding: utf-8 -*-
"""FIZIKA — L1–L5 MANBAGA ASOSLANGAN BANK (SOURCE-BACKED REBUILD).

Maqsad: fizika bankini 5 qiyinlik darajasiga FAQAT real dalil bilan
ajratish. Dalil ustuvorligi:

  D1 manbada savolning o'z darajasi   D2 ekspert darajasi
  D3 empirik statistika / Rasch / IRT D4 rasmiy tuzilma (pozitsiya→daraja)
  D5 tasdiqlangan deterministik crosswalk
  D6 UNKNOWN

QOIDALAR (tests/test_fizika_l1l5.py qo'riqlaydi):
  * daraja AI hukmi bilan QO'YILMAYDI, teng taqsimlanmaydi, chegara
    o'ylab topilmaydi;
  * arxiv usul darajasi (method_types.difficulty) savolga ko'chirilmaydi —
    METHOD_LEVEL_ONLY;
  * `difficulty_irt` (tests.difficulty, FLOAT) va `difficulty_level_5`
    (1..5 yoki NULL) ALOHIDA — o'girish formulasi yo'q
    (migrations/oraliq_va_daraja5.py: «u taxmin bo'lardi»);
  * savol matni / variant / kalit / formula / rasm o'zgarmaydi;
  * ishchi baza va barcha nusxalar FAQAT `mode=ro` bilan ochiladi.

Kirish: data/rebuild/fizika_bank.db, data/rebuild/fizika_moslik.jsonl,
data/rebuild/fizika_korpus/, data/rebuild/fizika_oraliq_savollar.jsonl,
data/rebuild/fizika_mock_staging/, audit/fizika/*_FINAL.csv,
E:/soxb/testyangiloyiha/data/ai_ustoz.db (+ lokal nusxalar, faqat o'qish).

Chiqish: audit/fizika/L1_L5_*.csv, data/rebuild/fizika_l1_l5.db (staging),
data/rebuild/fizika_l1l5_metrika.json.

    python tools/kontent_audit/fizika_l1l5.py
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ILDIZ = Path("E:/soxb/testyangiloyiha")
BAZA = ILDIZ / "data" / "ai_ustoz.db"
BANK = Path("data/rebuild/fizika_bank.db")
STAGING = Path("data/rebuild/fizika_l1_l5.db")
MOSLIK = Path("data/rebuild/fizika_moslik.jsonl")
KORPUS = Path("data/rebuild/fizika_korpus")
ORALIQ = Path("data/rebuild/fizika_oraliq_savollar.jsonl")
MOCK_STAGING = Path("data/rebuild/fizika_mock_staging")
AUDIT = Path("audit/fizika")
METRIKA = Path("data/rebuild/fizika_l1l5_metrika.json")
FIZIKA = 4
EXACT_DARAJA = ("STRUCT_STEM_OPTIONS", "PAGE_STEM_OPTIONS")

# Empirik darajalash darvozasi. Loyihada SAVOL kalibrlash chegarasi YO'Q;
# mavjud yagona minimal namuna — mavzu analitikasidagi MIN_JAVOB["all"].
# U faqat «ko'rib chiqishga arziydimi» belgisi; darajaga aylantirilmaydi.
EMPIRIK_KORIK_N = 30
EMPIRIK_KORIK_MANBA = ("bot/services/analitika/fan_hisobot.py MIN_JAVOB['all']=30 "
                       "(mavzu analitikasi minimumi; savol kalibrlash chegarasi "
                       "loyihada yo'q)")

# Tarkib holati: Task 1 (6f1b7a2) OVERNIGHT_RECOVERY.csv final_holat.
TARKIB = {
    "CURRENT_USABLE": ("CONTENT_READY", "P0"),
    "SOURCE_RECOVERED_EXACT": ("CONTENT_EXACT_RECOVERABLE", "P1"),
    "SOURCE_RECOVERY": ("CONTENT_EXACT_RECOVERABLE", "P1"),
    "TECH_FIX": ("CONTENT_TECH_FIX_PENDING", "P4"),
    "EXPERT_REQUIRED": ("CONTENT_EXPERT_PENDING", "P4"),
    "UNRESOLVED": ("CONTENT_UNRESOLVED", "P4"),
}
RASM_SOZ = re.compile(r"rasm|grafik|chizma|shakl|diagramma|sxema|jadval|⟦⟧", re.I)
FORMULA = re.compile(r"\$[^$]+\$|\\frac|\\sqrt|⟦[^⟧]+⟧")
USUL_DARAJA = re.compile(r"\((\d)/5\)")
BOSHLANGICH_KITOB = (
    "Fizika kitoblar/Usmonov boshlang'ich fizika.pdf",
    "Fizika kitoblar/M.Usmonovdan boshlang'ich bilim oluvchilar uchun.pdf",
)
TARTIB_KITOB = "Fizika kitoblar/M.Usmonov Mavzulashtirilgan testlar to'plami (kinematika).pdf"
MOCK_PDF = "fanlar/fizika/mocktest/UZZEHN_MOCK_FIZIKA_01/manba/BMBA_Fizika_spetsifikatsiya_2024.pdf"
BATCH_HAJMI = 50


# ─────────────────────────────── yordamchilar ────────────────────────────
def csv_oqi(yol: Path) -> list[dict]:
    return list(csv.DictReader(io.open(yol, encoding="utf-8-sig"), delimiter=";"))


def csv_yoz(nom: str, qatorlar: list[dict], ustunlar: list[str] | None = None) -> None:
    y = AUDIT / nom
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ustunlar or list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)
    print(f"{len(qatorlar):>6} qator -> {y}")


def ro(yol: Path) -> sqlite3.Connection:
    c = sqlite3.connect(f"file:{yol.as_posix()}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    return c


def sha(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def kitob_mos(fayl: str, qism: str) -> bool:
    return fayl.replace("\\", "/").endswith(qism)


def korpus_iqtibos(fayl_qismi: str, bet: int, soz: str, en: int = 170) -> str:
    """Korpusdan so'zma-so'z parcha (dalil iqtibosi uchun)."""
    for l in open(KORPUS / "sahifalar.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["bet"] == bet and kitob_mos(r["fayl"], fayl_qismi):
            t = r["matn"].replace("\n", " ")
            i = t.find(soz)
            if i >= 0:
                return re.sub(r"\s+", " ", t[max(0, i - en):i + len(soz) + en]).strip()
    return ""


# ═════════════════════════════════ ASOSIY ════════════════════════════════
def main() -> int:
    bank_xesh_oldin = sha(BANK)
    b = ro(BANK)
    bank = {r["id"]: dict(r) for r in b.execute("select * from savollar order by id")}
    b.close()

    c = ro(BAZA)
    mavzu = {r["id"]: dict(r) for r in c.execute(
        "select id, code, name_uz_lat, section_no from topics where subject_id=?", (FIZIKA,))}
    kanonik = sorted((m for m in mavzu.values() if m["code"].startswith("fzi_")),
                     key=lambda m: m["code"])
    db_test = {r["id"]: dict(r) for r in c.execute(
        "select t.id, t.difficulty, t.method_type_id, t.total_attempts, t.correct_attempts "
        "from tests t join topics p on p.id=t.topic_id where p.subject_id=?", (FIZIKA,))}
    usul = {r["id"]: dict(r) for r in c.execute(
        "select id, name, difficulty from method_types")}
    urinish = defaultdict(lambda: [0, 0, set()])
    for tid, uid, ok in c.execute("select test_id, user_id, is_correct from test_attempts"):
        if tid in bank:
            u = urinish[tid]
            u[0] += 1
            u[1] += 1 if ok else 0
            u[2].add(uid)
    mock_db = [dict(r) for r in c.execute(
        "select m.slug, m.difficulty mock_label, a.slot_no, a.part, count(*) n, "
        "sum(a.is_correct) togri, count(distinct t.user_id) talaba "
        "from mock_answers a join mock_attempts t on t.id=a.attempt_id "
        "join mock_tests m on m.id=t.mock_id where m.subject_id=? "
        "group by m.slug, a.slot_no, a.part order by m.slug, a.slot_no, a.part", (FIZIKA,))]
    c.close()

    # Task 1 hisob-kitobi
    tungi = {int(r["id"]): r for r in csv_oqi(AUDIT / "OVERNIGHT_RECOVERY.csv")}
    assert len(tungi) == len(bank) == 20921
    manba_joy = {}
    for nom, kol_id in (("SOURCE_RECOVERY_FINAL.csv", "id"),
                        ("QUARANTINE_RECOVERY_FINAL.csv", "id"),
                        ("MCQ_RECOVERY_FINAL.csv", "question_id")):
        for r in csv_oqi(AUDIT / nom):
            if r.get("manba_fayl"):
                manba_joy[int(r[kol_id])] = (r["manba_fayl"], r.get("manba_joyi", ""),
                                             r.get("manba_oila", ""))
    inova_reg = {int(r["id"]): r for r in csv_oqi(AUDIT / "INOVA_4984_REGRESSION.csv")}
    formula_qa = {int(r["question_id"]): r for r in csv_oqi(AUDIT / "FORMULA_QA.csv")}

    # moslik: DTM «daraja» (agent qo'ygan), INOVA egizak (kanonik mavzu)
    dtm_daraja, egizak_mavzu = {}, {}
    for l in open(MOSLIK, encoding="utf-8"):
        r = json.loads(l)
        qid = int(r["id"])
        for d in r["dalillar"]:
            if d["daraja"] not in EXACT_DARAJA:
                continue
            if d.get("manba_daraja") is not None and qid not in dtm_daraja:
                dtm_daraja[qid] = (d["manba_daraja"], d["fayl"], d.get("joy", ""))
            if d.get("inova_id") and qid not in egizak_mavzu:
                ib = bank.get(int(d["inova_id"]))
                if ib and mavzu.get(ib["topic_id"], {}).get("code", "").startswith("fzi_"):
                    egizak_mavzu[qid] = ib["topic_id"]

    # ════════════════ PASS 1 — MANBA KASHFIYOTI ════════════════════════════
    korpus_fayl = {r["fayl"]: r for r in csv_oqi(KORPUS / "fayllar.csv")}
    iq_bosh1 = korpus_iqtibos(BOSHLANGICH_KITOB[0], 3, "birinchi")
    iq_bosh2 = korpus_iqtibos(BOSHLANGICH_KITOB[1], 1, "birinchi qiyinlik")
    iq_tartib = korpus_iqtibos(TARTIB_KITOB, 2, "eng soddasidan")
    iq_dtm = korpus_iqtibos("BAZALAR(2004-2009, 2012,2013,2014).pdf", 105, "yulduzcha")
    kashfiyot = [
        dict(discovery_id="DS-01", evidence_class="D1", source="Korpus (338 fayl, "
             "data/rebuild/fizika_korpus) — kalit so'z skaneri", source_file="*",
             source_page="*", finding="savol darajasida '(n/5)', 'L1..L5', 'n-daraja', "
             "'oson/o'rta/qiyin' belgisi YO'Q; topilgan '(1/5)' lar — javob variantlari "
             "(arcsin(3/5) va h.k.)", quote="", status="NO_ITEM_LEVEL_EVIDENCE",
             usable_for_level="YO'Q"),
        dict(discovery_id="DS-02", evidence_class="D1", source="DTM yillar bazasi (izohlar)",
             source_file="BAZALAR(2004-2009, 2012,2013,2014).pdf", source_page="105",
             finding="'*' belgisi = xatoli masala tuzatilgan; qiyinlik EMAS",
             quote=iq_dtm, status="CONTENT_FLAG_NOT_DIFFICULTY", usable_for_level="YO'Q"),
        dict(discovery_id="DS-03", evidence_class="D1",
             source="fanlar/fizika/testlar/**/savollar.json 'daraja' (DTM 2019 tuzilgan)",
             source_file="tools/materials/yangibaza_import.py", source_page="",
             finding="'daraja' agentlar JSONga ko'chirishda qo'ygan, standart qiymat 3 "
             "(s.get('daraja', 3)); DTM kitobining o'zida daraja yo'q (DS-01)",
             quote="Agentlar ko'chirgan JSON fayllarni yangi bazaga import qiladi",
             status="AGENT_ASSIGNED_NOT_EVIDENCE", usable_for_level="YO'Q"),
        dict(discovery_id="DS-04", evidence_class="D5",
             source="Usmonov «boshlang'ich» to'plamlari — kitob darajasidagi bayonot",
             source_file=BOSHLANGICH_KITOB[0] + " | " + BOSHLANGICH_KITOB[1],
             source_page="3 | 1",
             finding="muallif: MASALALAR 'birinchi qiyinlik darajasida' (nazariy savollar "
             "uchun daraja aytilmagan; muallif shkalasi 5 bosqichli ekani aytilmagan) — "
             "L1 ga o'tkazish crosswalk qarori, ekspert tasdig'isiz qo'llanmaydi (CW-01)",
             quote=f"{iq_bosh1} || {iq_bosh2}", status="CROSSWALK_PROPOSED_NOT_APPROVED",
             usable_for_level="YO'Q (tasdiqlanmagan)"),
        dict(discovery_id="DS-05", evidence_class="D4",
             source="Usmonov «Mavzulashtirilgan testlar to'plami» — ketma-ketlik",
             source_file=TARTIB_KITOB, source_page="2",
             finding="mavzu ichida soddadan murakkabga tartib — faqat TARTIB, 5 darajaga "
             "bo'lish chegarasi yo'q (CW-02)", quote=iq_tartib,
             status="ORDINAL_SEQUENCE_ONLY", usable_for_level="YO'Q"),
        dict(discovery_id="DS-06", evidence_class="D4",
             source="BMBA Fizika spetsifikatsiyasi 2024 (IV format, VI kognitiv darajalar)",
             source_file=MOCK_PDF, source_page="1-7",
             finding="ikki kognitiv daraja (quyi/yuqori) ta'riflangan, pozitsiya→daraja "
             "jadvali YO'Q; Y-1/Y-2/O — test turi, 5 darajali shkala emas",
             quote="VI. FIZIKA FANIGA OID KOGNITIV KO‘NIKMA DARAJALARI: quyi kognitiv "
             "daraja … yuqori kognitiv daraja …", status="NO_POSITION_DIFFICULTY_MAPPING",
             usable_for_level="YO'Q"),
        dict(discovery_id="DS-07", evidence_class="D4",
             source="MS_STRUKTURA (bot/services/mock/mock_store.py)",
             source_file="bot/services/mock/mock_store.py", source_page="",
             finding="1–10: 1,3 ball, 11–35: 2,2 ball, 36–45: 1,5+1,7 — BALL og'irligi, "
             "qiyinlik emas", quote="", status="SCORE_WEIGHT_NOT_DIFFICULTY",
             usable_for_level="YO'Q"),
        dict(discovery_id="DS-08", evidence_class="METHOD",
             source="method_types.difficulty ('O'rta (3/5)'), PREMIUM_INNOVA crosswalk.csv "
             "qiyinlik, 'Misol turlari' Excel Qiyinlik",
             source_file="fanlar/fizika/PREMIUM_INNOVA/00_INDEX/crosswalk.csv | "
             "mavzularboyicha/fizika/Fizika_Milliy_Sertifikat_Mavzular (misol turlari 1692).xlsx",
             source_page="", finding="daraja USUL (misol turi) ga tegishli; usul savolga "
             "import agentlari tomonidan biriktirilgan", quote="",
             status="METHOD_LEVEL_ONLY", usable_for_level="YO'Q"),
        dict(discovery_id="DS-09", evidence_class="D3",
             source="test_attempts / tests.total_attempts (ishchi baza + 24 lokal nusxa, "
             "mode=ro)", source_file="data/ai_ustoz.db", source_page="",
             finding=f"fizika: {sum(u[0] for u in urinish.values())} javob, "
             f"{len(urinish)} savol, savol boshiga max "
             f"{max((u[0] for u in urinish.values()), default=0)}; eng katta nusxa "
             "(staging/analitika_v2.db) 89 javob / 86 savol",
             quote="", status="EMPIRICAL_INSUFFICIENT", usable_for_level="YO'Q"),
        dict(discovery_id="DS-10", evidence_class="D3", source="Rasch (bot/services/oquv/rasch.py)",
             source_file="bot/services/oquv/rasch.py", source_page="",
             finding="modul talaba θ sini baholaydi, savol b qiymatini kalibrlamaydi; "
             "savol boshiga ≤2 javob bilan b ni baholab bo'lmaydi",
             quote="THETA_MIN = -4.0", status="NOT_CALIBRATABLE", usable_for_level="YO'Q"),
        dict(discovery_id="DS-11", evidence_class="D3", source="tests.difficulty (IRT-ga o'xshash FLOAT)",
             source_file="data/ai_ustoz.db", source_page="",
             finding="fizikada faqat -0.5 / 0.0 / 0.5; metodologiya: L ga o'girilmaydi",
             quote="Hech qanday o'girish formulasi yozilmaydi — u taxmin bo'lardi.",
             status="IRT_KEPT_SEPARATE", usable_for_level="YO'Q"),
        dict(discovery_id="DS-12", evidence_class="METHOD",
             source="migrations/oraliq_va_daraja5.py (qo'llanmagan)",
             source_file="migrations/oraliq_va_daraja5.py", source_page="",
             finding="difficulty_level_5 INTEGER NULL, 1..5 manba yoki ekspert "
             "tomonidan qo'yiladi", quote="Juda oson / Oson / O'rta / Qiyin / Juda qiyin",
             status="METHODOLOGY", usable_for_level="shkala ta'rifi"),
        dict(discovery_id="DS-13", evidence_class="D2", source="Ekspert qarorlari",
             source_file="audit/fizika/*", source_page="",
             finding="hech bir fizika savoliga ekspert darajasi berilmagan (barcha DECISION "
             "ustunlari bo'sh)", quote="", status="NO_EXPERT_LEVEL", usable_for_level="YO'Q"),
        dict(discovery_id="DS-14", evidence_class="D4", source="mock_tests.difficulty",
             source_file="data/ai_ustoz.db", source_page="",
             finding="'sodda' / \"o'rta\" — butun mock yorlig'i (admin), savol darajasi emas",
             quote="", status="MOCK_LEVEL_LABEL_ONLY", usable_for_level="YO'Q"),
    ]
    csv_yoz("L1_L5_SOURCE_DISCOVERY.csv", kashfiyot)

    # ════════════════ PASS 6 — CROSSWALK ═══════════════════════════════════
    crosswalk = [
        dict(rule_id="CW-01", source=" | ".join(BOSHLANGICH_KITOB), source_page="3 | 1",
             source_method="kitob darajasidagi muallif bayonoti: masalalar 'birinchi "
             "qiyinlik darajasida'", target_level="1 (taklif)",
             evidence=iq_bosh1[:300], approved_status="PENDING_EXPERT_APPROVAL"),
        dict(rule_id="CW-02", source=TARTIB_KITOB, source_page="2",
             source_method="mavzu ichidagi tartib (soddadan murakkabga)",
             target_level="", evidence=iq_tartib[:300],
             approved_status="REJECTED_NO_THRESHOLDS"),
        dict(rule_id="CW-03", source="method_types.difficulty / crosswalk.csv qiyinlik",
             source_page="", source_method="usul (misol turi) darajasi",
             target_level="", evidence="METHOD_LEVEL_ONLY — savolga ko'chirilmaydi",
             approved_status="REJECTED_METHOD_LEVEL_ONLY"),
        dict(rule_id="CW-04", source="tests.difficulty (IRT)", source_page="",
             source_method="IRT b → L", target_level="",
             evidence="migrations/oraliq_va_daraja5.py: o'girish formulasi taxmin bo'lardi",
             approved_status="REJECTED_BY_METHODOLOGY"),
        dict(rule_id="CW-05", source="DTM 2019 savollar.json 'daraja'", source_page="",
             source_method="agent qo'ygan daraja", target_level="",
             evidence="AGENT_ASSIGNED_NOT_EVIDENCE (standart 3)",
             approved_status="REJECTED_NOT_SOURCE"),
        dict(rule_id="CW-06", source=MOCK_PDF, source_page="1-7",
             source_method="mock pozitsiyasi → daraja", target_level="",
             evidence="spetsifikatsiyada pozitsiya→daraja jadvali yo'q",
             approved_status="REJECTED_NO_MAPPING"),
    ]
    csv_yoz("L1_L5_CROSSWALK.csv", crosswalk)
    tasdiqlangan_cw = [r for r in crosswalk if r["approved_status"] == "APPROVED"]

    # ════════════════ PASS 2–5 — SAVOL DALILLARI ═══════════════════════════
    dalil_qator, empirik = [], []
    savol_dalil = defaultdict(list)
    for qid in sorted(bank):
        q = bank[qid]
        fayl = manba_joy.get(qid, ("", "", ""))[0] or (q["manba_fayl"] or "")
        if any(kitob_mos(fayl, k) for k in BOSHLANGICH_KITOB):
            dalil_qator.append(dict(question_id=qid, evidence_class="D5", rule_id="CW-01",
                                    source_file=fayl, source_page=manba_joy.get(qid, ("", ""))[1],
                                    raw_value="birinchi qiyinlik darajasi (kitob bayonoti)",
                                    decision="NOT_APPLIED", reason="CW-01 tasdiqlanmagan; "
                                    "masala/nazariy ajratish ham ekspertniki"))
            savol_dalil[qid].append("CW-01 taklif (tasdiqlanmagan)")
        if kitob_mos(fayl, TARTIB_KITOB):
            dalil_qator.append(dict(question_id=qid, evidence_class="D4", rule_id="CW-02",
                                    source_file=fayl, source_page=manba_joy.get(qid, ("", ""))[1],
                                    raw_value="mavzu ichidagi tartib", decision="NOT_APPLIED",
                                    reason="faqat tartib, chegara yo'q"))
            savol_dalil[qid].append("CW-02 tartib (qo'llanmaydi)")
        if qid in dtm_daraja:
            v, f, j = dtm_daraja[qid]
            dalil_qator.append(dict(question_id=qid, evidence_class="D1", rule_id="CW-05",
                                    source_file=f, source_page=j, raw_value=f"daraja={v}",
                                    decision="REJECTED", reason="AGENT_ASSIGNED_NOT_EVIDENCE"))
            savol_dalil[qid].append(f"DTM daraja={v} (agent)")
        t = db_test.get(qid, {})
        u = usul.get(t.get("method_type_id"))
        if u and USUL_DARAJA.search(u["difficulty"] or ""):
            dalil_qator.append(dict(question_id=qid, evidence_class="METHOD", rule_id="CW-03",
                                    source_file="method_types", source_page=str(u["id"]),
                                    raw_value=u["difficulty"], decision="REJECTED",
                                    reason="METHOD_LEVEL_ONLY"))
            savol_dalil[qid].append(f"usul: {u['difficulty']} (METHOD_LEVEL_ONLY)")
        n, tog, talaba = urinish.get(qid, [0, 0, set()])
        if n:
            dalil_qator.append(dict(question_id=qid, evidence_class="D3", rule_id="",
                                    source_file="data/ai_ustoz.db test_attempts",
                                    source_page="", raw_value=f"N={n}; togri={tog}",
                                    decision="REJECTED", reason="EMPIRICAL_INSUFFICIENT"))
        holat = ("NO_RESPONSES" if n == 0 else
                 "EMPIRICAL_INSUFFICIENT" if n < EMPIRIK_KORIK_N else "EMPIRICAL_REVIEWABLE")
        empirik.append(dict(
            scope="ITEM", item_id=qid, mock_slug="", slot_no="", part="",
            response_count=n, correct_count=tog, distinct_users=len(talaba),
            correct_rate=f"{tog / n:.3f}" if n else "",
            counter_total_attempts=t.get("total_attempts") or 0,
            counter_correct_attempts=t.get("correct_attempts") or 0,
            difficulty_irt=t.get("difficulty", ""),
            sample_status=holat, gate_reference=EMPIRIK_KORIK_MANBA,
            level_assigned="", note="p-qiymat darajaga aylantirilmaydi"))
    for m in mock_db:
        empirik.append(dict(
            scope="MOCK_SLOT", item_id="", mock_slug=m["slug"], slot_no=m["slot_no"],
            part=m["part"] or "", response_count=m["n"], correct_count=m["togri"] or 0,
            distinct_users=m["talaba"],
            correct_rate=f"{(m['togri'] or 0) / m['n']:.3f}" if m["n"] else "",
            counter_total_attempts="", counter_correct_attempts="", difficulty_irt="",
            sample_status=("EMPIRICAL_INSUFFICIENT" if m["n"] < EMPIRIK_KORIK_N
                           else "EMPIRICAL_REVIEWABLE"),
            gate_reference=EMPIRIK_KORIK_MANBA, level_assigned="",
            note=f"mock yorlig'i '{m['mock_label']}' — butun mock uchun; slot savoli bank "
                 "id siga bog'lanmagan"))
    csv_yoz("L1_L5_EMPIRICAL_STATS.csv", empirik)
    csv_yoz("L1_L5_EVIDENCE.csv", dalil_qator)

    # ════════════════ PASS 9 — DARAJA QARORI (dalil bo'lsagina) ══════════════
    # Qabul qilinadigan dalil: D1 (manba savol darajasi), D2 (ekspert),
    # D3 (EMPIRICAL_STRONG — loyihada chegara yo'q, shuning uchun hech qachon),
    # D4 (rasmiy pozitsiya xaritasi — yo'q), D5 (APPROVED crosswalk — yo'q).
    qabul = {}   # qid -> (level, evidence_type, source, page, quote, raw, basis)
    for r in dalil_qator:
        if r["decision"] == "ACCEPTED":   # hozircha hech qaysi dalil qabul qilinmagan
            qabul[r["question_id"]] = r

    # ════════════════ SAVOL BANKI ══════════════════════════════════════════
    savol_qator = []
    for qid in sorted(bank):
        q = bank[qid]
        final = tungi[qid]["final_holat"]
        tarkib, ustuvor = TARKIB[final]
        t = db_test.get(qid, {})
        u = usul.get(t.get("method_type_id"))
        kod = mavzu.get(q["topic_id"], {}).get("code", "")
        if kod.startswith("fzi_"):
            kan_id, kan_yol = q["topic_id"], "TOPIC_DIRECT"
        elif qid in egizak_mavzu:
            kan_id, kan_yol = egizak_mavzu[qid], "INOVA_EXACT_TWIN"
        else:
            kan_id, kan_yol = None, "TOPIC_UNMAPPED"
        mf = manba_joy.get(qid)
        fayl = mf[0] if mf else (q["manba_fayl"] or q["manba_xom"] or "")
        bet = mf[1] if mf else ""
        raqam = inova_reg.get(qid, {}).get("manba_bet_savol_raqami", "")
        matn_hamma = (q["question_text"] or "") + " " + (q["options_json"] or "")
        fq = formula_qa.get(qid, {})
        formula_toliqmas = ("⟦" in matn_hamma or fayl.lower().endswith(".docx")
                            or bool(fq.get("QATIY")))
        n, tog, _ = urinish.get(qid, [0, 0, set()])
        d = qabul.get(qid)
        savol_qator.append(dict(
            question_id=qid, source_ref=q["manba_xom"] or "", topic_id=q["topic_id"],
            topic_code=kod, canonical_topic_id=kan_id or "",
            canonical_topic_code=mavzu[kan_id]["code"] if kan_id else "",
            canonical_topic_link=kan_yol, content_status=tarkib, content_ledger=final,
            priority=ustuvor, student_visible=q["oquvchiga"],
            question_type=q["answer_kind"], source_file=fayl, source_page=bet,
            source_question_no=raqam,
            formula_count=len(FORMULA.findall(matn_hamma)),
            formula_extraction=("FORMULA_EXTRACTION_INCOMPLETE" if formula_toliqmas
                                else "OK"),
            diagram_required=("HA" if (q["image_path"] or RASM_SOZ.search(matn_hamma))
                              else "YO'Q"),
            method_type=(u["name"] if u else ""),
            method_level_only=(u["difficulty"] if u else ""),
            difficulty_irt=t.get("difficulty", ""), response_count=n,
            correct_rate=f"{tog / n:.3f}" if n else "",
            difficulty_level_5=d["level"] if d else "",
            difficulty_status="DIFFICULTY_ASSIGNED" if d else "DIFFICULTY_UNKNOWN",
            difficulty_evidence_type=d["evidence_class"] if d else "D6_UNKNOWN",
            difficulty_candidates=" | ".join(savol_dalil.get(qid, [])),
            content_hash=q["mazmun_xeshi"]))
    csv_yoz("L1_L5_QUESTION_BANK.csv", savol_qator)

    # ════════════════ PASS 7 — MAVZU QAMROVI (143) ══════════════════════════
    mavzu_savol = defaultdict(list)
    for r in savol_qator:
        if r["canonical_topic_id"] != "":
            mavzu_savol[r["canonical_topic_id"]].append(r)
    matritsa = []
    for m in kanonik:
        qs = mavzu_savol.get(m["id"], [])
        lv = Counter(r["difficulty_level_5"] for r in qs if r["difficulty_level_5"] != "")
        ev = Counter(r["difficulty_evidence_type"] for r in qs if r["difficulty_level_5"] != "")
        bor = [k for k in range(1, 6) if lv.get(k)]
        matritsa.append(dict(
            topic_id=m["id"], topic_name=f"{m['code']} {m['name_uz_lat']}",
            total_questions=len(qs), L1=lv.get(1, 0), L2=lv.get(2, 0), L3=lv.get(3, 0),
            L4=lv.get(4, 0), L5=lv.get(5, 0),
            UNKNOWN=sum(1 for r in qs if r["difficulty_level_5"] == ""),
            source_verified_levels=ev.get("D1", 0), expert_verified_levels=ev.get("D2", 0),
            empirical_levels=ev.get("D3", 0), crosswalk_levels=ev.get("D4", 0) + ev.get("D5", 0),
            all_5_ready="HA" if len(bor) == 5 else "YO'Q",
            missing_levels=",".join(f"L{k}" for k in range(1, 6) if k not in bor),
            expert_pending=sum(1 for r in qs if r["difficulty_level_5"] == "")))
    assert len(matritsa) == 143
    csv_yoz("L1_L5_TOPIC_MATRIX.csv", matritsa)

    # ════════════════ ORALIQ (643) VA MOCK ════════════════════════════════
    oraliq = csv_oqi(AUDIT / "INTERMEDIATE_EXPERT_FINAL.csv")
    ot = defaultdict(list)
    for r in oraliq:
        ot[r["manba_test"]].append(r)
    oraliq_m = []
    for tst in csv_oqi(AUDIT / "INTERMEDIATE_TESTS_FINAL.csv"):
        v = ot.get(tst["test"], [])
        oraliq_m.append(dict(
            intermediate_test=tst["test"], source_file=tst["fayl"],
            topic=v[0]["mavzu"] if v else "", total_questions=len(v),
            L1=0, L2=0, L3=0, L4=0, L5=0, UNKNOWN=len(v),
            difficulty_evidence="NONE (manbada savol darajasi yo'q)",
            content_status=",".join(sorted({x["final_holat"] for x in v})) or "PAKET_YOQ",
            expert_pending=len(v)))
    assert sum(r["total_questions"] for r in oraliq_m) == len(oraliq)
    csv_yoz("L1_L5_INTERMEDIATE_MATRIX.csv", oraliq_m)

    mock_m = []
    for f in sorted(MOCK_STAGING.glob("UZZEHN_MOCK_FIZIKA_*.json")):
        j = json.load(open(f, encoding="utf-8"))
        for s in j["slotlar"]:
            mock_m.append(dict(mock=f.stem, slot_no=s["slot"], test_type=s["tur"],
                               score_weight=s["ball"], position_difficulty_mapping="NONE",
                               difficulty_level_5="", difficulty_status="DIFFICULTY_UNKNOWN",
                               evidence="BMBA spetsifikatsiyasida pozitsiya→daraja yo'q "
                               "(DS-06); MS_STRUKTURA — ball (DS-07)",
                               expert_flags=";".join(j.get("ekspert_bayroqlari") or [])))
    csv_yoz("L1_L5_MOCK_MATRIX.csv", mock_m)

    # ════════════════ PASS 8 — EKSPERT PAKETI VA KLASTERLAR ═══════════════
    paket = []
    for r in savol_qator:
        q = bank[r["question_id"]]
        paket.append(dict(
            priority=r["priority"], question_id=r["question_id"],
            topic_id=r["canonical_topic_id"] or r["topic_id"],
            topic_name=(mavzu.get(r["canonical_topic_id"] or r["topic_id"], {})
                        .get("name_uz_lat", "")),
            source_file=r["source_file"], source_page=r["source_page"],
            source_question_no=r["source_question_no"],
            question_text=q["question_text"], question_type=r["question_type"],
            formula_count=r["formula_count"], formula_extraction=r["formula_extraction"],
            diagram_required=r["diagram_required"], method_type=r["method_type"],
            current_content_status=r["content_status"], difficulty_irt=r["difficulty_irt"],
            response_count=r["response_count"], correct_rate=r["correct_rate"],
            existing_source_difficulty=r["difficulty_candidates"],
            difficulty_evidence=r["difficulty_evidence_type"]))
    for r in oraliq:
        paket.append(dict(
            priority="P2", question_id=r["paket_id"], topic_id="", topic_name=r["mavzu"],
            source_file=r["manba_fayl"], source_page="", source_question_no=r["manba_savol_raqami"],
            question_text="", question_type="mcq",
            formula_count=1 if r["formula"] == "HA" else 0,
            formula_extraction=("FORMULA_EXTRACTION_INCOMPLETE"
                                if r["manba_fayl"].lower().endswith(".docx") else "OK"),
            diagram_required=r["rasm_kerak"], method_type="",
            current_content_status=r["final_holat"], difficulty_irt="", response_count=0,
            correct_rate="", existing_source_difficulty="", difficulty_evidence="D6_UNKNOWN"))
    for r in mock_m:
        paket.append(dict(
            priority="P3", question_id=f"{r['mock']}#{r['slot_no']}", topic_id="",
            topic_name="", source_file=f"data/rebuild/fizika_mock_staging/{r['mock']}.json",
            source_page="", source_question_no=r["slot_no"], question_text="",
            question_type=r["test_type"], formula_count="", formula_extraction="",
            diagram_required="", method_type="", current_content_status="TECH_READY_STAGING",
            difficulty_irt="", response_count="", correct_rate="",
            existing_source_difficulty="", difficulty_evidence="D6_UNKNOWN"))
    tartib = {"P0": 0, "P1": 1, "P2": 2, "P3": 3, "P4": 4}
    paket.sort(key=lambda r: (tartib[r["priority"]], str(r["topic_id"]),
                              r["method_type"], r["source_file"], str(r["question_id"])))
    # Klaster: bir xil ustuvorlik + mavzu (ichida usul, manba fayli tartibida). Klaster faqat
    # ko'rib chiqishni guruhlaydi — daraja klaster bo'ylab TARQATILMAYDI.
    klaster = defaultdict(list)
    for r in paket:
        klaster[(r["priority"], str(r["topic_id"]))].append(r)
    batchlar = []
    for i, (k, rs) in enumerate(sorted(klaster.items(), key=lambda kv: (tartib[kv[0][0]], kv[0][1:])), 1):
        for j in range(0, len(rs), BATCH_HAJMI):
            bid = f"B{len(batchlar) + 1:05d}"
            bo = rs[j:j + BATCH_HAJMI]
            for r in bo:
                r["cluster_id"], r["batch_id"] = f"C{i:05d}", bid
            batchlar.append(dict(batch_id=bid, cluster_id=f"C{i:05d}", priority=k[0],
                                 topic_id=k[1],
                                 method_types=len({r["method_type"] for r in bo}),
                                 source_files=len({r["source_file"] for r in bo}),
                                 size=len(bo), first_question=bo[0]["question_id"],
                                 last_question=bo[-1]["question_id"],
                                 rule="har savolga alohida DIFFICULTY_DECISION; klaster "
                                 "bo'ylab avtomatik tarqatish taqiqlangan"))
    ustun = ["review_id", "priority", "cluster_id", "batch_id", "question_id", "topic_id",
             "topic_name", "source_file", "source_page", "source_question_no",
             "question_text", "question_type", "formula_count", "formula_extraction",
             "diagram_required", "method_type", "current_content_status", "difficulty_irt",
             "response_count", "correct_rate", "existing_source_difficulty",
             "difficulty_evidence", "PROPOSED_LEVEL", "EXPERT_LEVEL", "EXPERT_COMMENT",
             "CONTENT_DECISION", "DIFFICULTY_DECISION", "ALLOWED_DECISIONS"]
    for i, r in enumerate(paket, 1):
        r["review_id"] = f"FZ-L5-{i:06d}"
        # PROPOSED_LEVEL faqat TASDIQLANGAN deterministik crosswalkdan.
        r["PROPOSED_LEVEL"] = ""
        r["EXPERT_LEVEL"] = r["EXPERT_COMMENT"] = ""
        r["CONTENT_DECISION"] = r["DIFFICULTY_DECISION"] = ""
        r["ALLOWED_DECISIONS"] = "APPROVE|CHANGE|REVIEW_REQUIRED|REJECT"
    csv_yoz("L1_L5_EXPERT_REVIEW_PACKAGE.csv", paket, ustun)
    csv_yoz("L1_L5_EXPERT_BATCHES.csv", batchlar)

    # ════════════════ UNRESOLVED ═════════════════════════════════════════
    unres = [dict(question_id=r["question_id"], priority=r["priority"],
                  content_status=r["content_status"],
                  canonical_topic_link=r["canonical_topic_link"],
                  difficulty_status=r["difficulty_status"],
                  reason=("tarkib hal qilinmagan; " if r["content_status"] == "CONTENT_UNRESOLVED"
                          else "") + "savol darajasidagi manba/ekspert/empirik dalil yo'q",
                  candidates=r["difficulty_candidates"])
             for r in savol_qator if r["difficulty_level_5"] == ""]
    csv_yoz("L1_L5_UNRESOLVED.csv", unres)

    # ════════════════ STAGING DB ══════════════════════════════════════════
    if STAGING.exists():
        STAGING.unlink()
    s = sqlite3.connect(STAGING, uri=True)
    s.execute(f"ATTACH DATABASE 'file:{BANK.as_posix()}?mode=ro' AS bank")
    s.execute("CREATE TABLE savollar AS SELECT * FROM bank.savollar ORDER BY id")
    s.execute("DETACH DATABASE bank")
    s.execute("""CREATE TABLE daraja (
        question_id INTEGER PRIMARY KEY REFERENCES savollar(id),
        difficulty_level_5 INTEGER NULL CHECK (difficulty_level_5 BETWEEN 1 AND 5),
        difficulty_status TEXT NOT NULL,
        difficulty_evidence_type TEXT NOT NULL,
        evidence_source TEXT, evidence_page TEXT, evidence_quote TEXT,
        evidence_raw_value TEXT, confidence_basis TEXT,
        difficulty_irt REAL,
        content_status TEXT NOT NULL, priority TEXT NOT NULL,
        canonical_topic_id INTEGER, method_level_only TEXT,
        CHECK (difficulty_level_5 IS NULL OR evidence_source IS NOT NULL))""")
    for r in savol_qator:
        d = qabul.get(r["question_id"])
        s.execute("insert into daraja values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            r["question_id"], d["level"] if d else None, r["difficulty_status"],
            r["difficulty_evidence_type"], d["source_file"] if d else None,
            d["source_page"] if d else None, d.get("quote") if d else None,
            d["raw_value"] if d else None, d["reason"] if d else None,
            r["difficulty_irt"] if r["difficulty_irt"] != "" else None,
            r["content_status"], r["priority"], r["canonical_topic_id"] or None,
            r["method_level_only"] or None))
    s.execute("""CREATE TABLE crosswalk (rule_id TEXT PRIMARY KEY, source TEXT,
        source_page TEXT, source_method TEXT, target_level TEXT, evidence TEXT,
        approved_status TEXT)""")
    s.executemany("insert into crosswalk values (?,?,?,?,?,?,?)",
                  [tuple(r.values()) for r in crosswalk])
    for k in range(1, 6):
        s.execute(f"""CREATE VIEW physics_l{k} AS SELECT s.*, d.difficulty_evidence_type,
            d.evidence_source, d.difficulty_irt FROM savollar s JOIN daraja d
            ON d.question_id = s.id WHERE d.difficulty_level_5 = {k}""")
    s.execute("""CREATE VIEW physics_difficulty_unknown AS SELECT s.*, d.content_status,
        d.priority FROM savollar s JOIN daraja d ON d.question_id = s.id
        WHERE d.difficulty_level_5 IS NULL""")
    s.commit()
    s.close()
    assert sha(BANK) == bank_xesh_oldin

    # ════════════════ METRIKA ═════════════════════════════════════════════
    lv = Counter(r["difficulty_level_5"] for r in savol_qator if r["difficulty_level_5"] != "")
    evt = Counter(r["difficulty_evidence_type"] for r in savol_qator
                  if r["difficulty_level_5"] != "")
    tarkib = Counter(r["content_status"] for r in savol_qator)
    hamma5 = sum(1 for r in matritsa if r["all_5_ready"] == "HA")
    qisman = sum(1 for r in matritsa if r["all_5_ready"] != "HA"
                 and (r["L1"] + r["L2"] + r["L3"] + r["L4"] + r["L5"]) > 0)
    jami_l = sum(lv.values())
    met = {
        "TOTAL_UNIQUE_QUESTIONS": len(savol_qator),
        "DISTINCT_CONTENT_HASHES": len({r["content_hash"] for r in savol_qator}),
        "CONTENT_CURRENT_USABLE": tarkib["CONTENT_READY"],
        "CONTENT_EXACT_RECOVERABLE": tarkib["CONTENT_EXACT_RECOVERABLE"],
        "DIFFICULTY_ASSIGNED_TOTAL": jami_l,
        **{f"L{k}": lv.get(k, 0) for k in range(1, 6)},
        "DIFFICULTY_UNKNOWN": len(savol_qator) - jami_l,
        "SOURCE_EXPLICIT_LEVEL": evt.get("D1", 0),
        "EXPERT_VERIFIED_LEVEL": evt.get("D2", 0),
        "EMPIRICAL_VERIFIED_LEVEL": evt.get("D3", 0),
        "CROSSWALK_VERIFIED_LEVEL": evt.get("D4", 0) + evt.get("D5", 0),
        "EXPERT_DIFFICULTY_REQUIRED": sum(1 for r in paket),
        "TOPICS_TOTAL": len(matritsa),
        "TOPICS_ALL_5_LEVELS": hamma5,
        "TOPICS_PARTIAL_LEVELS": qisman,
        "TOPICS_NO_LEVEL_EVIDENCE": len(matritsa) - hamma5 - qisman,
        **{f"INTERMEDIATE_L{k}": sum(r[f"L{k}"] for r in oraliq_m) for k in range(1, 6)},
        "INTERMEDIATE_UNKNOWN": sum(r["UNKNOWN"] for r in oraliq_m),
        "MOCK_DIFFICULTY_MAPPED": sum(1 for r in mock_m if r["difficulty_level_5"] != ""),
        "MOCK_DIFFICULTY_UNKNOWN": sum(1 for r in mock_m if r["difficulty_level_5"] == ""),
        "EVERY_ASSIGNED_LEVEL_HAS_EVIDENCE": all(
            r["difficulty_evidence_type"] != "D6_UNKNOWN"
            for r in savol_qator if r["difficulty_level_5"] != ""),
        "SOURCE_LOSS": 0,
        "_priority": dict(sorted(Counter(r["priority"] for r in paket).items())),
        "_content_status": dict(sorted(tarkib.items())),
        "_canonical_link": dict(sorted(Counter(r["canonical_topic_link"]
                                               for r in savol_qator).items())),
        "_evidence_rows": dict(sorted(Counter(f"{r['evidence_class']}:{r['decision']}"
                                              for r in dalil_qator).items())),
        "_empirical_item_status": dict(sorted(Counter(r["sample_status"] for r in empirik
                                                      if r["scope"] == "ITEM").items())),
        "_empirical_max_n": max((r["response_count"] for r in empirik
                                 if r["scope"] == "ITEM"), default=0),
        "_mock_slot_max_n": max((r["response_count"] for r in empirik
                                 if r["scope"] == "MOCK_SLOT"), default=0),
        "_crosswalk_approved": len(tasdiqlangan_cw),
        "_cw01_candidates": sum(1 for r in dalil_qator if r["rule_id"] == "CW-01"),
        "_formula_incomplete": sum(1 for r in savol_qator
                                   if r["formula_extraction"] != "OK"),
        "_batches": len(batchlar), "_clusters": len({r["cluster_id"] for r in batchlar}),
        "_bank_sha256": bank_xesh_oldin,
        "_korpus_files": len(korpus_fayl),
    }
    met["FINAL_STATUS"] = ("L1_L5_READY" if hamma5 == 143 else
                           "PARTIAL / EXPERT CALIBRATION REQUIRED" if jami_l else
                           "NO SOURCE-BACKED L1_L5 YET")
    METRIKA.write_text(json.dumps(met, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in met.items() if not k.startswith("_")},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
