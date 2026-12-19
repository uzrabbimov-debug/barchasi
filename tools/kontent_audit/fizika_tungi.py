# -*- coding: utf-8 -*-
"""FIZIKA — TUNGI TIKLASH VA TO'LIQLIK (OVERNIGHT RECOVERY + COMPLETION).

Aktivatsiya paketi (7ba274d) ustida ishlaydi — auditni qaytadan
boshlamaydi. Kirish:

  data/rebuild/fizika_bank.db              qayta qurilgan bank (20 921)
  data/rebuild/fizika_moslik.jsonl         fizika_tungi_korpus_moslik.py
  data/rebuild/fizika_korpus/              fizika_korpus.py (manba betlari)
  E:/soxb/testyangiloyiha/data/ai_ustoz.db ishchi baza — FAQAT O'QISH
  audit/fizika/*.csv                       oldingi faza manifestlari

Chiqish: audit/fizika/ ostida 12 fayl (OVERNIGHT_*, *_FINAL) va
data/rebuild/fizika_mock_staging/ (staging paketi, gitignore).

QOIDALAR (sinovda qo'riqlanadi):
  * variant, javob, kalit, daraja TO'QILMAYDI — faqat manbadan so'zma-so'z;
  * «EXACT» = normallashgan savol matni manbada TO'LIQ uchraydi VA
    variantlar ham manbada; fuzzy (PAGE_NEAR) hech qachon EXACT emas;
  * bazaga yozilmaydi, nashr qilinmaydi, Telegramga yuklanmaydi,
    hech narsa o'chirilmaydi.

    python tools/kontent_audit/fizika_tungi.py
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

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.kontent_audit.fizika_tungi_moslik import norm, variant_toza  # noqa: E402
from tools.kontent_audit.fizika_inova_kalit import inova_joylashuv  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ILDIZ = Path("E:/soxb/testyangiloyiha")
BAZA = ILDIZ / "data" / "ai_ustoz.db"
BANK = Path("data/rebuild/fizika_bank.db")
AUDIT = Path("audit/fizika")
FIZIKA = 4
JAVOB_DALILI = re.compile(r"javob(?:i|:|\s)|\(([A-E])\s*variant|kalit\s*[A-E]\b",
                          re.I)
EXACT_DARAJA = ("STRUCT_STEM_OPTIONS", "PAGE_STEM_OPTIONS")
TARTIB = ["STRUCT_STEM_OPTIONS", "PAGE_STEM_OPTIONS", "STRUCT_STEM_ONLY",
          "PAGE_STEM_ONLY", "PAGE_NEAR"]
# Bir xil darajada qaysi oila birinchi ko'rsatiladi: tuzilgan (savol
# darajasida ajratilgan, bet raqamli) manba avval.
OILA_TARTIB = ["DTM_2019_TUZILGAN", "INOVA_2023_TUZILGAN",
               "RUZIYEV_NAZORAT_TUZILGAN", "RUZIYEV_MAVZU_30", "RUZIYEV_NAZORAT",
               "RUZIYEV_MOCK", "RUZIYEV_KITOB", "DTM_YILLAR", "YANGI_TOPLAM",
               "MAKTAB_DARSLIK", "TELEGRAM_TOPLAM", "BOSHQA_MANBA"]


# ─────────────────────────────── yordamchilar ────────────────────────────
def csv_oqi(yol: Path) -> list[dict]:
    if not yol.exists():
        return []
    return list(csv.DictReader(io.open(yol, encoding="utf-8-sig"), delimiter=";"))


def csv_yoz(nom: str, qatorlar: list[dict]) -> None:
    y = AUDIT / nom
    y.parent.mkdir(parents=True, exist_ok=True)
    with open(y, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(qatorlar[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(qatorlar)
    print(f"{len(qatorlar):>6} qator -> {y}")


_XESH: dict[str, str] = {}


def fayl_xesh(nisbiy: str) -> str:
    """Manba faylining SHA-256 si (korpus ro'yxatidan yoki hisoblab)."""
    nisbiy = nisbiy.replace("\\", "/")
    if not _XESH:
        for r in csv_oqi(Path("data/rebuild/fizika_korpus/fayllar.csv")):
            _XESH[r["fayl"]] = r["sha256"]
    if nisbiy not in _XESH:
        y = ILDIZ / nisbiy
        if y.exists():
            h = hashlib.sha256()
            with open(y, "rb") as f:
                for b in iter(lambda: f.read(1 << 20), b""):
                    h.update(b)
            _XESH[nisbiy] = h.hexdigest()
        else:
            _XESH[nisbiy] = "FAYL_YOQ"
    return _XESH[nisbiy]


def variantlar(oj: str) -> list[tuple[str, str]]:
    try:
        return [(o.get("id", ""), o.get("text", "")) for o in json.loads(oj or "[]")]
    except Exception:
        return []


def eng_kuchli(dalillar: list[dict]) -> dict | None:
    if not dalillar:
        return None
    return sorted(dalillar, key=lambda d: (
        TARTIB.index(d["daraja"]),
        OILA_TARTIB.index(d["oila"]) if d["oila"] in OILA_TARTIB else 99,
        str(d.get("fayl")), str(d.get("bet"))))[0]


def joy_matni(d: dict | None) -> str:
    if not d:
        return ""
    return d.get("joy") or (f"bet {d.get('bet')}" if d.get("bet") else "")


def parcha_xesh(d: dict | None) -> str:
    if not d:
        return ""
    matn = d.get("xom_parcha") or json.dumps(d.get("manba_variantlar", []),
                                              ensure_ascii=False)
    return hashlib.sha256(matn.encode("utf-8")).hexdigest()[:16]


RAQAM_OLDIN = re.compile(r"(\d{1,3})\s*[.)]\s*$")
_RK: dict = {}
_JOY: dict = {}


def manba_kaliti(d: dict | None) -> tuple[str, str]:
    """Manba joyining O'Z kaliti: (harf, dalil). Ikki manba turi:
    tuzilgan manba (`manba_kalit`) va Ruziyev «30 talik» kalit hujjati
    (savol raqami manba matnidagi «N.» dan o'qiladi)."""
    if not d:
        return "", ""
    mk = (d.get("manba_kalit") or "").strip().upper()[:1]
    if mk and d.get("oila") == "INOVA_2023_TUZILGAN":
        # INOVA egizagining bankdagi kaliti faqat KITOB kalit jadvali uni
        # tasdiqlagan bo'lsa manba kaliti hisoblanadi (001–068 da bankda
        # chiqarilgan javob turadi).
        j = _JOY.get(d.get("inova_id"), {})
        if j.get("holat") == "KALIT_MANBAGA_MOS":
            return mk, (f"INOVA kitobi kalit jadvali (bet {j.get('src_kalit_bet')}, "
                        f"{j.get('cid')} №{j.get('src_raqam')})")
        return "", ""
    if mk:
        return mk, f"{d['oila']} kaliti"
    if d.get("oila") == "RUZIYEV_MAVZU_30" and d.get("oldin_parcha") is not None:
        if not _RK:
            from tools.kontent_audit.fizika_ruziyev_kalit import ruziyev_kalitlari
            _RK.update(ruziyev_kalitlari())
        from tools.kontent_audit.fizika_ruziyev_kalit import test_kaliti
        tk = test_kaliti(_RK, d["fayl"])
        m = RAQAM_OLDIN.search(d["oldin_parcha"] or "")
        if tk and tk["ishonchli"] and m:
            h = tk["kalit"].get(int(m.group(1)))
            if h:
                return h, (f"{tk['fayl'].split('/')[-1]} | «{tk['sarlavha'][:40]}» "
                           f"({tk['usul']}) | №{m.group(1)}")
    return "", ""


def manba_kalit_tekshiruvi(bank_v, bank_kalit, d) -> str:
    """Manba joyida kalit bo'lsa: kalit MATNI bank kalit matniga tengmi."""
    if not d or d["daraja"] not in EXACT_DARAJA:
        return "MANBA_JOYIDA_KALIT_YOQ"
    mk, _ = manba_kaliti(d)
    if not mk:
        return "MANBA_JOYIDA_KALIT_YOQ"
    mv = dict(tuple(v) for v in (d.get("manba_variantlar") or []))
    bv = dict(bank_v)
    if mk not in mv or bank_kalit not in bv:
        return "KALIT_TEKSHIRIB_BOLMADI"
    return ("KALIT_MANBAGA_MOS" if norm(mv[mk]) == norm(bv[bank_kalit])
            else "KALIT_MANBADAN_FARQ")


# ─────────────────────────────── asosiy ──────────────────────────────────
def main() -> int:
    c = sqlite3.connect(f"file:{BAZA}?mode=ro", uri=True)
    c.row_factory = sqlite3.Row
    b = sqlite3.connect(f"file:{BANK}?mode=ro", uri=True)
    b.row_factory = sqlite3.Row

    bank = {r["id"]: dict(r) for r in b.execute("select * from savollar")}
    moslik = {}
    for x in open("data/rebuild/fizika_moslik.jsonl", encoding="utf-8"):
        m = json.loads(x)
        moslik[m["id"]] = m
    db_test = {r["id"]: dict(r) for r in c.execute(
        "select t.* from tests t join topics p on p.id=t.topic_id"
        " where p.subject_id=?", (FIZIKA,))}
    mavzu = {r["id"]: dict(r) for r in c.execute(
        "select * from topics where subject_id=?", (FIZIKA,))}
    kanonik = sorted((m for m in mavzu.values() if m["code"].startswith("fzi_")),
                     key=lambda m: m["code"])
    metrika: dict[str, object] = {}

    # ════════════════ 1. 4 984 INOVA — REGRESSIYA HIMOYASI ════════════════
    joy = inova_joylashuv(b)
    _JOY.update(joy)
    reyestr = {k["question_id"] for k in json.loads((ILDIZ / (
        "fanlar/fizika/PREMIUM_INNOVA/00_INDEX/source_key_conflicts.json")).read_text(
        encoding="utf-8"))["konfliktlar"]}
    ochiq = [r for r in bank.values() if r["oquvchiga"] == 1]
    rq, kalit_holat = [], Counter()
    for r in sorted(ochiq, key=lambda r: r["id"]):
        t = db_test.get(r["id"]) or {}
        rasm = r["image_path"] or ""
        rasm_bor = bool(rasm) and (ILDIZ / rasm).exists()
        j = joy.get(r["id"], {})
        kalit_holat[j.get("holat", "?")] += 1
        izi = hashlib.sha256("\x1f".join(str(r[k] or "") for k in (
            "question_text", "options_json", "correct_option_id", "image_path",
            "topic_id", "manba_xom")).encode("utf-8")).hexdigest()
        try:
            db_opts = json.loads(t.get("options") or "[]")
        except Exception:
            db_opts = None
        bank_opts = json.loads(r["options_json"] or "[]")
        rq.append({
            "id": r["id"], "topic_id": r["topic_id"],
            "topic_code": mavzu.get(r["topic_id"], {}).get("code", ""),
            "source": r["manba_xom"],
            "savol_xesh": hashlib.sha256((r["question_text"] or "").encode()).hexdigest()[:16],
            "variant_xesh": hashlib.sha256((r["options_json"] or "").encode()).hexdigest()[:16],
            "kalit": r["correct_option_id"],
            "formula_bormi": "HA" if ("$" in (r["question_text"] or "") or "\\" in (r["question_text"] or "")) else "YO'Q",
            "rasm": rasm, "rasm_diskda": "HA" if rasm_bor else "YO'Q",
            "yozuv_izi": izi,
            "ishchi_bazada_savol_teng": "HA" if t.get("question_text") == r["question_text"] else "YO'Q",
            "ishchi_bazada_variant_teng": "HA" if db_opts == bank_opts else "YO'Q",
            "ishchi_bazada_kalit_teng": "HA" if t.get("correct_option_id") == r["correct_option_id"] else "YO'Q",
            "ishchi_bazada_rasm_teng": "HA" if (t.get("image_path") or "") == rasm else "YO'Q",
            "ishchi_bazada_mavzu_teng": "HA" if t.get("topic_id") == r["topic_id"] else "YO'Q",
            "ishchi_bazada_manba_teng": "HA" if t.get("source") == r["manba_xom"] else "YO'Q",
            "manba_bet_savol_raqami": j.get("src_raqam") or "",
            "manba_kalit_jadvali": j.get("src_kalit") or "",
            "kalit_manba_jadvaliga": j.get("holat", ""),
            "konflikt_reyestrida": ("HA" if j.get("src_raqam") and
                                    f"{j['cid']}_Q{j['src_raqam']}" in reyestr else "YO'Q"),
            "ozgartirildimi": "YO'Q",
        })
    csv_yoz("INOVA_4984_REGRESSION.csv", rq)
    metrika["CURRENT_USABLE"] = len(ochiq)
    metrika["_regressiya_buzilgan"] = sum(
        1 for r in rq if "YO'Q" in (r["ishchi_bazada_savol_teng"],
                                    r["ishchi_bazada_variant_teng"],
                                    r["ishchi_bazada_kalit_teng"],
                                    r["ishchi_bazada_rasm_teng"],
                                    r["ishchi_bazada_mavzu_teng"],
                                    r["ishchi_bazada_manba_teng"],
                                    r["rasm_diskda"]))
    metrika["_kalit_manba_jadvali"] = dict(kalit_holat)
    metrika["_kalit_farq_reyestrda"] = sum(
        1 for r in rq if r["kalit_manba_jadvaliga"] == "KALIT_MANBADAN_FARQ"
        and r["konflikt_reyestrida"] == "HA")
    metrika["_regressiya_xesh"] = hashlib.sha256(
        "".join(r["yozuv_izi"] for r in rq).encode()).hexdigest()

    # ════════════════ 2. 328 MCQ — VARIANTLARNI MANBADAN QIDIRISH ═════════
    mcq_eski = csv_oqi(AUDIT / "MCQ_OPTION_RECOVERY.csv")
    mq = []
    for e in mcq_eski:
        qid = int(e["question_id"])
        dal = moslik.get(qid, {}).get("dalillar", [])
        nomzod = []   # (dalil, [(harf, matn)])
        yoqotishli = []   # variantlar bor, lekin formula/rasm obyekti bilan
        for d in dal:
            if d["daraja"] not in ("STRUCT_STEM_ONLY", "STRUCT_STEM_OPTIONS",
                                   "PAGE_STEM_ONLY", "PAGE_STEM_OPTIONS"):
                continue
            mv = [tuple(v) for v in (d.get("manba_variantlar") or [])]
            if len(mv) >= 3 and all(variant_toza(t) for _, t in mv):
                nomzod.append((d, mv))
            elif len(mv) >= 3:
                yoqotishli.append((d, mv))
        stem_topildi = any(d["daraja"] in ("STRUCT_STEM_ONLY", "STRUCT_STEM_OPTIONS",
                                           "PAGE_STEM_ONLY", "PAGE_STEM_OPTIONS")
                           for d in dal)
        toplamlar = {frozenset(norm(t) for _, t in mv) for _, mv in nomzod}
        izoh = bank[qid]["explanation"] or ""
        if nomzod and len(toplamlar) == 1:
            holat = "RECOVERABLE_EXACT"
            d, mv = sorted(nomzod, key=lambda x: (
                TARTIB.index(x[0]["daraja"]),
                OILA_TARTIB.index(x[0]["oila"]) if x[0]["oila"] in OILA_TARTIB else 99))[0]
            nega = (f"savol matni manbada TO'LIQ topildi va {len(mv)} ta variant "
                    f"manbadan so'zma-so'z ajratildi ({len(nomzod)} manba joyi, "
                    "hammasida bir xil)")
        elif nomzod:
            holat = "AMBIGUOUS"
            d, mv = nomzod[0]
            nega = f"manba joylarida variantlar {len(toplamlar)} xil — qaysi biri asl ekani aniq emas"
        elif yoqotishli:
            holat = "AMBIGUOUS"
            d, mv = yoqotishli[0]
            nega = ("savol va variantlar manbada BOR, lekin variantda formula/rasm "
                    "obyekti yoki yassilangan daraja (⟦…⟧, «10−19») — matn qatlami "
                    "formulani yo'qotadi, so'zma-so'z tiklab bo'lmaydi; ekspert "
                    "asl hujjatdan ko'chiradi")
        elif stem_topildi:
            holat = "AMBIGUOUS"
            d, mv = eng_kuchli(dal), []
            nega = "savol manbada topildi, lekin variantlar ketma-ket A)..D) sifatida ajralmadi"
        elif e["tiklash_holati"] == "SOURCE_FOUND_BUT_AMBIGUOUS":
            holat = "AMBIGUOUS"
            d, mv = None, []
            nega = "javob faqat izohda — variantlar yo'q ekan, EXACT emas"
        else:
            holat = "SOURCE_NOT_FOUND"
            d, mv = eng_kuchli(dal), []
            nega = ("manba korpusida savol matni topilmadi" if not d else
                    "faqat o'xshash (fuzzy) matn — sonlari o'zgargan, EXACT emas")
        # Kalit: FAQAT dalil sifatida (yozilmaydi).
        kalit_dalili = ""
        if holat == "RECOVERABLE_EXACT":
            mk, mdalil = manba_kaliti(d)
            if mk:
                kalit_dalili = f"MANBA_KALITI={mk} ({mdalil})"
            elif e["izohdagi_harf"]:
                harflar = [h for h, _ in mv]
                kalit_dalili = (f"IZOHDAGI_HARF={e['izohdagi_harf']} "
                                + ("(manba variantlarida bor — EKSPERT TASDIQLAYDI)"
                                   if e["izohdagi_harf"] in harflar
                                   else "(manba variantlarida YO'Q)"))
            else:
                kalit_dalili = "KALIT_DALILI_YOQ — ekspert"
        mq.append({
            "question_id": qid, "topic_code": e["topic_code"], "source": e["source"],
            "oldingi_holat": e["tiklash_holati"],
            "final_holat": holat,
            "manba_oila": d["oila"] if d else "",
            "manba_fayl": d["fayl"] if d else "",
            "manba_sha256": fayl_xesh(d["fayl"]) if d else "",
            "manba_joyi": joy_matni(d),
            "moslik_darajasi": d["daraja"] if d else "",
            "manba_variantlari": " || ".join(f"{h}) {t}" for h, t in mv),
            "variant_soni_manbada": len(mv),
            "manba_joylari_soni": len(nomzod),
            "kalit_dalili": kalit_dalili,
            "izohdagi_harf": e["izohdagi_harf"],
            "nega": nega,
            "parcha_xesh": parcha_xesh(d),
            "ai_variant_yaratdimi": "YO'Q",
            "bazaga_yozildimi": "YO'Q",
            "savol": (bank[qid]["question_text"] or "")[:200],
        })
    csv_yoz("MCQ_RECOVERY_FINAL.csv", mq)
    ms = Counter(r["final_holat"] for r in mq)
    metrika["MCQ"] = dict(ms)

    # ════════════════ 3. 393 OCHIQ JAVOB — EKSPERT PAKETI ═════════════════
    ochiq_eski = csv_oqi(AUDIT / "OPEN_RESPONSE_RECOVERY.csv")
    oq = []
    for e in ochiq_eski:
        qid = int(e["question_id"])
        izoh = bank[qid]["explanation"] or ""
        javob_qatorlari = [q.strip() for q in izoh.splitlines()
                           if re.search(r"\bjavob", q, re.I)]
        dal = moslik.get(qid, {}).get("dalillar", [])
        d = eng_kuchli([x for x in dal if x["daraja"] != "PAGE_NEAR"])
        manba_javob = ""
        if d:
            # Faqat savoldan KEYINGI manba matnida, «Javob:» shaklida.
            keyin = d.get("keyin_parcha") or ""
            m = re.search(r"(?i)javob\w*\s*[:\-–]\s*(.{1,160})", keyin)
            if m:
                manba_javob = "manba matni: " + re.sub(r"\s+", " ", m.group(0)).strip()
            mk = (d.get("manba_kalit") or "").strip().upper()[:1]
            mv = dict(tuple(v) for v in (d.get("manba_variantlar") or []))
            if not manba_javob and mk and mk in mv:
                manba_javob = (f"manbada bu savol TESTLI: kalit {mk}) «{mv[mk]}» "
                               f"({d['oila']})")
        if manba_javob:
            holat = "SOURCE_ANSWER_EVIDENCE"
        elif e["tiklash_holati"] == "ANSWER_EVIDENCE_IN_RECORD":
            holat = "EXPERT_REQUIRED"
        elif e["tiklash_holati"] == "PARTIAL_ANSWER_EVIDENCE":
            holat = "AMBIGUOUS"
        else:
            holat = "UNRESOLVED"
        oq.append({
            "question_id": qid, "topic_code": e["topic_code"], "source": e["source"],
            "band_soni": e["band_soni"], "bandlar": e["bandlar"],
            "izohda_qoplangan_band": e["izohda_qoplangan_band"],
            "answer_kind_taklifi": e["answer_kind_taklifi"],
            "YOZUV_IZOH_DALILI": " | ".join(javob_qatorlari)[:500],
            "yozuv_izoh_dalili_turi": ("YOZUV_ICHIDAGI_IZOH — manba EMAS"
                                       if javob_qatorlari else "YO'Q"),
            "MANBA_JOYI": (f"{d['oila']} | {d['fayl']} | {joy_matni(d)}" if d else ""),
            "manba_sha256": fayl_xesh(d["fayl"]) if d else "",
            "MANBA_JAVOB_DALILI": manba_javob,
            "manba_parchasi": ((d.get("xom_parcha") or "")[:400] if d else ""),
            "oldingi_holat": e["tiklash_holati"],
            "final_holat": holat,
            "DECISION": "", "TOGRI_JAVOB_BANDMA_BAND": "", "EKSPERT_IZOHI": "",
            "EKSPERT_ISMI": "", "KORIK_SANASI": "",
            "ai_javob_yaratdimi": "YO'Q",
            "savol": (bank[qid]["question_text"] or "")[:300],
        })
    csv_yoz("OPEN_RESPONSE_EXPERT_FINAL.csv", oq)
    metrika["OPEN"] = dict(Counter(r["final_holat"] for r in oq))

    # ════════════════ 4. 13 BOSHQA NOSOZ — INDIVIDUAL ═════════════════════
    m13 = []
    for e in csv_oqi(AUDIT / "MALFORMED_13_REVIEW.csv"):
        qid = int(e["question_id"])
        j = joy.get(qid, {})
        stem = bank[qid]["question_text"] or ""
        qismli = bool(re.search(r"\(\d\)\s*~", stem))
        if j.get("holat") == "KALIT_MANBAGA_MOS" or j.get("bank_harfi_manba_kalitiga"):
            holat = "KEY_FROM_SOURCE_TABLE_EXACT"
        elif qismli:
            holat = "EXPERT_REQUIRED"
        elif e["tiklash_holati"] == "KEY_DERIVABLE_UNIQUE_MATCH":
            holat = "EXPERT_REQUIRED"
        elif e["tiklash_holati"] == "KEY_AMBIGUOUS_MULTIPLE_MATCH":
            holat = "AMBIGUOUS"
        else:
            holat = "EXPERT_REQUIRED"
        m13.append({
            "question_id": qid, "source": e["source"], "topic_code": e["topic_code"],
            "manba_bet": e["source_page"],
            "manba_kalit_jadvali_beti": j.get("src_kalit_bet", ""),
            "manba_matnida_topildimi": ("HA" if j.get("src_raqam") else
                                        "YO'Q — " + j.get("holat", "")),
            "yozuv_tuzilishi": ("KO'P QISMLI «(1)~ … (2)~ …» — manbaning so'zma-so'z "
                                "nusxasi emas" if qismli else "bitta savol"),
            "izohdan_mexanik_mos_variant": e["mexanik_mos_variant"],
            "oldingi_holat": e["tiklash_holati"],
            "final_holat": holat,
            "nega": ("manba kalit jadvalidan variant MATNI orqali aniq bog'landi"
                     if holat == "KEY_FROM_SOURCE_TABLE_EXACT" else
                     "yozuv INOVA savolining qayta tuzilgan ko'p qismli shakli: kitob "
                     "kaliti bitta savolga tegishli, bu yozuvga mexanik ko'chirilmaydi"
                     if qismli else
                     "izohdagi son bitta variantga mos, lekin manba kaliti bog'lanmadi — "
                     "bu hisob-kitob, manba EMAS" if e["tiklash_holati"] ==
                     "KEY_DERIVABLE_UNIQUE_MATCH" else
                     "izohdagi son bir nechta variantga mos keladi"),
            "taklif_etilgan_kalit": "",
            "qaror": "", "ekspert_izohi": "",
            "jimgina_tuzatildimi": "YO'Q", "ai_kalit_qoydimi": "YO'Q",
            "savol": stem[:200],
        })
    csv_yoz("MALFORMED_13_FINAL.csv", m13)
    metrika["M13"] = dict(Counter(r["final_holat"] for r in m13))

    # ════════════════ 5. SOURCE_UNRESOLVED 12 133 ═════════════════════════
    su = []
    su_old = Counter()
    for r in sorted((r for r in bank.values() if r["tasnif"] == "SOURCE_UNRESOLVED"),
                    key=lambda r: r["id"]):
        t = db_test.get(r["id"], {})
        try:
            n = len(json.loads(t.get("options") or "[]"))
        except Exception:
            n = -1
        struktura = ("STRUCTURE_OK" if n >= 2 else "NO_OPTIONS" if n == 0
                     else "TOO_FEW_OPTIONS")
        dalil_bor = bool(JAVOB_DALILI.search(t.get("explanation") or ""))
        oldingi = ("EXPERT_OR_SOURCE_DECISION_REQUIRED"
                   if struktura == "STRUCTURE_OK" and dalil_bor else "UNRESOLVED")
        su_old[oldingi] += 1
        dal = moslik.get(r["id"], {}).get("dalillar", [])
        bv = variantlar(r["options_json"])
        bn = {norm(t) for _, t in bv}
        # Qisqa variant («1», «25») tor oynada tasodifan uchrashi mumkin:
        # bunday joy faqat manbadan AJRATILGAN variantlar bankdagilarni to'liq
        # o'z ichiga olsa EXACT bo'ladi, aks holda STEM_ONLY ga tushadi.
        for x in dal:
            if (x["daraja"] == "PAGE_STEM_OPTIONS"
                    and x.get("usul") == "TOR_OYNADA_HAMMA_VARIANT"
                    and min((len(t) for t in bn), default=0) <= 2
                    and not bn <= {norm(t) for _, t in (x.get("manba_variantlar") or [])}):
                x["daraja"] = "PAGE_STEM_ONLY"
                x["usul"] = "QISQA_VARIANT_AJRATILMADI"
        d = eng_kuchli(dal)
        lv = d["daraja"] if d else "NONE"
        if lv in EXACT_DARAJA:
            holat = "SOURCE_RECOVERED_EXACT"
        elif lv in ("STRUCT_STEM_ONLY", "PAGE_STEM_ONLY"):
            holat = "EXPERT_REQUIRED"
        elif lv == "PAGE_NEAR":
            holat = "EXPERT_REQUIRED"
        else:
            holat = "UNRESOLVED"
        oilalar = sorted({x["oila"] for x in dal if x["daraja"] in EXACT_DARAJA})
        mvs = {norm(t) for _, t in ((d or {}).get("manba_variantlar") or [])}
        mazmun_farqi = ""
        if lv in EXACT_DARAJA and mvs and bn <= mvs and len(mvs) > len(bn):
            mazmun_farqi = (f"MANBADA_VARIANT_KOP: manbada {len(mvs)}, bankda {len(bn)} "
                            "(bank bitta chalg'ituvchini tushirgan)")
        su.append({
            "id": r["id"], "source": r["manba_xom"], "topic_id": r["topic_id"],
            "arxiv_topic_code": mavzu.get(r["topic_id"], {}).get("code", ""),
            "import_bloki": f"bank:{(int(r['manba_xom'].split(':')[1]) // 1000) * 1000}",
            "struktura": struktura,
            "javob_dalili": "BOR" if dalil_bor else "YO'Q",
            "oldingi_daraja": oldingi,
            "moslik_darajasi": lv,
            "moslik_usuli": (d or {}).get("usul", "TUZILGAN_MANBA_AYNAN_TENG"
                                          if lv.startswith("STRUCT") else ""),
            "manba_oila": d["oila"] if d else "",
            "manba_fayl": d["fayl"] if d else "",
            "manba_sha256": fayl_xesh(d["fayl"]) if d else "",
            "manba_joyi": joy_matni(d),
            "exact_manba_oilalari": " ".join(oilalar),
            "exact_manba_joylari_soni": sum(1 for x in dal if x["daraja"] in EXACT_DARAJA),
            "inova_bank_id": (d or {}).get("inova_id") or "",
            "kalit_manbaga": manba_kalit_tekshiruvi(bv, r["correct_option_id"], d),
            "manba_kalit_dalili": manba_kaliti(d)[1] if lv in EXACT_DARAJA else "",
            "parcha_xesh": parcha_xesh(d),
            "mazmun_farqi": mazmun_farqi,
            "final_holat": holat,
            "keyingi_qadam": {
                "SOURCE_RECOVERED_EXACT": "provenans tiklandi; kalit/sifat ekspert namunasi bilan tasdiqlansin (nashr yo'q)",
                "EXPERT_REQUIRED": ("manbada o'zgartirilgan shakli bor (son/so'z farqi) — ekspert"
                                    if lv == "PAGE_NEAR" else
                                    "savol matni manbada, variantlar tasdiqlanmadi — ekspert"),
                "UNRESOLVED": "diskdagi manbalarda topilmadi",
            }[holat],
            "oquvchiga_ochildimi": "YO'Q",
        })
    # Kalit jadvali tashqi tekshiruvi: bitta test jadvalida farq mosdan KO'P
    # bo'lsa (>=5 solishtiruv), jadval o'sha testga tegishli emas yoki manbada
    # nusxa xatosi — kalit dalili sifatida ISHLATILMAYDI.
    jadval_stat = defaultdict(Counter)
    for x in su:
        if x["manba_kalit_dalili"] and x["manba_oila"] == "RUZIYEV_MAVZU_30":
            jadval_stat[x["manba_kalit_dalili"].split(" | ")[1]][x["kalit_manbaga"]] += 1
    shubhali = {t for t, v in jadval_stat.items()
                if sum(v.values()) >= 5 and v["KALIT_MANBADAN_FARQ"] > v["KALIT_MANBAGA_MOS"]}
    for x in su:
        if (x["manba_kalit_dalili"] and x["manba_oila"] == "RUZIYEV_MAVZU_30"
                and x["manba_kalit_dalili"].split(" | ")[1] in shubhali):
            x["kalit_manbaga"] = "MANBA_KALIT_JADVALI_SHUBHALI"
    metrika["_shubhali_kalit_jadvallari"] = sorted(shubhali)
    for x in mq:
        if any(t in x["kalit_dalili"] for t in shubhali):
            x["kalit_dalili"] += " — KALIT JADVALI SHUBHALI (manbada 2.7 nusxasi), ISHLATILMAYDI"
    csv_yoz("MCQ_RECOVERY_FINAL.csv", mq)
    csv_yoz("SOURCE_RECOVERY_FINAL.csv", su)
    metrika["SOURCE_UNRESOLVED_BEFORE"] = len(su)
    metrika["_su_oldingi"] = dict(su_old)
    metrika["SU"] = dict(Counter(r["final_holat"] for r in su))
    metrika["SU_by_oldingi"] = {k: dict(Counter(r["final_holat"] for r in su
                                                if r["oldingi_daraja"] == k))
                                for k in su_old}
    metrika["SU_oila"] = dict(Counter(r["manba_oila"] for r in su
                                      if r["final_holat"] == "SOURCE_RECOVERED_EXACT"))
    metrika["SU_kalit"] = dict(Counter(r["kalit_manbaga"] for r in su
                                       if r["final_holat"] == "SOURCE_RECOVERED_EXACT"))

    # ════════════════ 6. KARANTIN 3 804 ═══════════════════════════════════
    mcq_holat = {r["question_id"]: r["final_holat"] for r in mq}
    open_holat = {r["question_id"]: r["final_holat"] for r in oq}
    m13_holat = {r["question_id"]: r["final_holat"] for r in m13}
    xesh_ochiq = defaultdict(list)
    for r in bank.values():
        if r["karantin_sababi"] != "DUBLIKAT":
            xesh_ochiq[r["mazmun_xeshi"]].append(r)
    kq = []
    for r in sorted((r for r in bank.values() if r["tasnif"] == "QUARANTINED"),
                    key=lambda r: r["id"]):
        kodlar = json.loads(r["nuqson_json"] or "[]")
        dal = moslik.get(r["id"], {}).get("dalillar", [])
        d = eng_kuchli(dal)
        lv = d["daraja"] if d else "NONE"
        dalil_bor = bool(JAVOB_DALILI.search(r["explanation"] or ""))
        egizak = ""
        tur = ""
        if r["karantin_sababi"] == "DUBLIKAT":
            eg = xesh_ochiq.get(r["mazmun_xeshi"], [])
            if eg:
                egizak = ",".join(str(x["id"]) for x in eg[:3])
                holat = "TECH_FIX"
                tur = ("DUBLIKAT — mazmun asl nusxada saqlangan (mazmun_xeshi teng), "
                       "karantinda qolishi texnik jihatdan to'g'ri")
            else:
                holat = "UNRESOLVED"
                tur = "DUBLIKAT deb belgilangan, lekin karantindan tashqarida egizagi yo'q"
        elif r["id"] in mcq_holat:
            holat = {"RECOVERABLE_EXACT": "SOURCE_RECOVERY",
                     "AMBIGUOUS": "EXPERT_REQUIRED",
                     "SOURCE_NOT_FOUND": "UNRESOLVED"}[mcq_holat[r["id"]]]
            tur = f"variant yo'qolgan MCQ -> MCQ_RECOVERY_FINAL: {mcq_holat[r['id']]}"
        elif r["id"] in open_holat:
            holat = {"SOURCE_ANSWER_EVIDENCE": "EXPERT_REQUIRED",
                     "EXPERT_REQUIRED": "EXPERT_REQUIRED",
                     "AMBIGUOUS": "EXPERT_REQUIRED",
                     "UNRESOLVED": "UNRESOLVED"}[open_holat[r["id"]]]
            tur = f"ochiq javob -> OPEN_RESPONSE_EXPERT_FINAL: {open_holat[r['id']]}"
        elif r["id"] in m13_holat:
            holat = "EXPERT_REQUIRED"
            tur = f"kalitsiz INOVA -> MALFORMED_13_FINAL: {m13_holat[r['id']]}"
        elif "DUPLICATE_OPTIONS" in kodlar:
            mv = [tuple(v) for v in (d or {}).get("manba_variantlar") or []]
            if r["manba_prefiksi"] == "inova":
                # INOVA yozuvi: manba = kitob beti (inova_joylashuv), savol
                # matni kitobda TO'LIQ topilgan bo'lsa variantlar shu yerdan.
                j = joy.get(r["id"], {})
                if j.get("src_raqam"):
                    mv = [tuple(v) for v in j.get("src_variantlar") or []]
                    lv = "INOVA_KITOB_MATNI"
                    d = {"oila": "INOVA_2023", "fayl": "fanlar/fizika/INOVA/Innova to'plam 2023.pdf",
                         "daraja": lv, "joy": f"bo'lim {j['cid']} №{j['src_raqam']}",
                         "manba_variantlar": mv}
            bv = variantlar(r["options_json"])
            bn = [norm(t) for _, t in bv]
            yakka = {t for t in bn if t and bn.count(t) == 1}
            sn = [norm(t) for _, t in mv]
            # Manba variantlari: soni teng, hammasi toza (formula/rasm
            # obyektisiz), o'zaro takrorsiz VA bankdagi takrorlanmagan har bir
            # variant manbada bor — ya'ni manba faqat buzilgan joyni to'ldiradi.
            manba_toza = (len(mv) == len(bv) and len(mv) >= 3
                          and all(variant_toza(t) for _, t in mv)
                          and len(set(sn)) == len(sn) and yakka <= set(sn))
            if lv in ("STRUCT_STEM_OPTIONS", "STRUCT_STEM_ONLY", "PAGE_STEM_OPTIONS",
                      "PAGE_STEM_ONLY", "INOVA_KITOB_MATNI") and manba_toza:
                holat = "SOURCE_RECOVERY"
                tur = ("takror variant: manbada shu savolning variantlari TAKRORSIZ — "
                       "manbadan so'zma-so'z tiklanadi")
            elif lv in ("STRUCT_STEM_OPTIONS", "PAGE_STEM_OPTIONS") and mv:
                holat = "EXPERT_REQUIRED"
                tur = "takror variant manbaning O'ZIDA ham bor — ekspert"
            else:
                holat = "EXPERT_REQUIRED" if dalil_bor else "UNRESOLVED"
                tur = "takror variant; manbada toza nusxa topilmadi"
        else:
            holat = "EXPERT_REQUIRED" if (dalil_bor or lv != "NONE") else "UNRESOLVED"
            tur = "+".join(kodlar) + " — mazmun nuqsoni, ekspert"
        kq.append({
            "id": r["id"], "source": r["manba_xom"], "prefiks": r["manba_prefiksi"],
            "karantin_sababi": r["karantin_sababi"], "nuqson_kodlari": "+".join(kodlar),
            "moslik_darajasi": lv,
            "manba_oila": d["oila"] if d else "",
            "manba_fayl": d["fayl"] if d else "",
            "manba_sha256": fayl_xesh(d["fayl"]) if d else "",
            "manba_joyi": joy_matni(d),
            "manba_variantlari": " || ".join(f"{h}) {t}" for h, t in (
                d or {}).get("manba_variantlar") or [])[:400],
            "egizak_id": egizak,
            "final_holat": holat, "izoh": tur,
            "oquvchiga_ochildimi": "YO'Q", "ochirildimi": "YO'Q",
        })
    csv_yoz("QUARANTINE_RECOVERY_FINAL.csv", kq)
    metrika["QUARANTINE_BEFORE"] = len(kq)
    metrika["Q"] = dict(Counter(r["final_holat"] for r in kq))

    # ════════════════ 7. NAZARIYA 143/143 ═════════════════════════════════
    import fitz
    tq = []
    for e in csv_oqi(AUDIT / "THEORY_UPLOAD_MANIFEST.csv"):
        num = e["canonical_id"].split("_")[1]
        tekshir = {}
        for tur_, yol in (("oquvchi", e["oquvchi_pdf"]), ("oqituvchi", e["oqituvchi_pdf"])):
            y = ILDIZ / yol.replace("\\", "/")
            r = {"bor": y.exists(), "sha": "", "bet": 0, "render": False,
                 "matn": 0, "bayt": 0, "nom_mos": False}
            if y.exists():
                r["bayt"] = y.stat().st_size
                r["sha"] = fayl_xesh(str(y.relative_to(ILDIZ)))
                r["nom_mos"] = y.name.startswith(num + "_")
                try:
                    with fitz.open(y) as doc:
                        r["bet"] = doc.page_count
                        pm = doc[0].get_pixmap(matrix=fitz.Matrix(0.25, 0.25))
                        r["render"] = pm.width > 0 and pm.height > 0
                        r["matn"] = sum(len(doc[i].get_text()) for i in range(min(3, doc.page_count)))
                except Exception:
                    r["render"] = False
            tekshir[tur_] = r
        o, q = tekshir["oquvchi"], tekshir["oqituvchi"]
        to_siq = []
        for nom_, r in (("oquvchi", o), ("oqituvchi", q)):
            if not r["bor"]:
                to_siq.append(f"{nom_}_FAYL_YOQ")
            elif not r["render"]:
                to_siq.append(f"{nom_}_RENDER_XATO")
            elif r["bet"] == 0:
                to_siq.append(f"{nom_}_BETSIZ")
            elif r["bayt"] >= 50 * 1024 * 1024:
                to_siq.append(f"{nom_}_50MB_DAN_KATTA")
            if r["bor"] and not r["nom_mos"]:
                to_siq.append(f"{nom_}_NOM_MAVZUGA_MOS_EMAS")
            if r["bor"] and r["matn"] == 0:
                to_siq.append(f"{nom_}_MATN_QATLAMI_YOQ")
        tq.append({
            "topic_id": e["topic_id"], "topic_code": e["topic_code"], "topic": e["topic"],
            "canonical_id": e["canonical_id"],
            "oquvchi_pdf": e["oquvchi_pdf"], "oquvchi_bor": "HA" if o["bor"] else "YO'Q",
            "oquvchi_sha256": o["sha"], "oquvchi_bet": o["bet"], "oquvchi_bayt": o["bayt"],
            "oquvchi_render": "HA" if o["render"] else "YO'Q",
            "oqituvchi_pdf": e["oqituvchi_pdf"], "oqituvchi_bor": "HA" if q["bor"] else "YO'Q",
            "oqituvchi_sha256": q["sha"], "oqituvchi_bet": q["bet"], "oqituvchi_bayt": q["bayt"],
            "oqituvchi_render": "HA" if q["render"] else "YO'Q",
            "mavzu_moslik": ("FAYL_NOMI_RAQAMI=CANONICAL_ID" if o["nom_mos"] and q["nom_mos"]
                             else "MOS_EMAS"),
            "telegram_50mb_limitida": "HA" if max(o["bayt"], q["bayt"]) < 50 * 1024 * 1024 else "YO'Q",
            "to_siqlar": " ".join(to_siq),
            "holat": "UPLOAD_READY" if not to_siq else "BLOCKED",
            "yuklandimi": "YO'Q — production upload yo'q",
        })
    csv_yoz("THEORY_DELIVERY_FINAL.csv", tq)
    metrika["THEORY_READY"] = sum(1 for r in tq if r["holat"] == "UPLOAD_READY")
    metrika["THEORY_TOTAL"] = len(tq)

    # ════════════════ 8. VIDEO ════════════════════════════════════════════
    cw = list(csv.DictReader(io.open(
        ILDIZ / "fanlar/fizika/PREMIUM_INNOVA/00_INDEX/crosswalk.csv", encoding="utf-8-sig")))
    cw_mavzu = defaultdict(Counter)
    for r in cw:
        cw_mavzu[norm(r["mavzu"])][(r["canonical_id"], r["moslik"])] += 1
    darslar = [dict(r) for r in c.execute(
        "select l.*, t.code tcode, t.name_uz_lat tname, s.name sname from lessons l"
        " join topics t on t.id=l.topic_id left join subtopics s on s.id=l.subtopic_id"
        " where t.subject_id=?", (FIZIKA,))]
    oquvchi_soni = Counter(r["topic_id"] for r in ochiq)
    nazariya_holat = {r["topic_code"]: r["holat"] for r in tq}
    vq = []
    video_mavzu = {}
    for dl in sorted(darslar, key=lambda x: x["id"]):
        tgf = bool(dl["tg_file_id"])
        if dl["tcode"].startswith("fzi_") and tgf and dl["is_published"]:
            holat, dalil = "CANONICAL_READY", "dars kanonik mavzuga bog'langan, tg_file_id bor, nashrda"
            video_mavzu[dl["tcode"]] = holat
        else:
            mos = cw_mavzu.get(norm(dl["sname"] or ""), Counter())
            kodlar = sorted({cid for cid, _ in mos})
            mosliklar = sorted({ms_ for _, ms_ in mos})
            if len(kodlar) == 1 and set(mosliklar) <= {"EXACT", "STRONG"}:
                holat = "MAPPING_EXACT_FOUND"
                dalil = f"crosswalk: qism «{dl['sname']}» -> {kodlar[0]} ({'/'.join(mosliklar)})"
            else:
                holat = "MAPPING_PENDING"
                dalil = (f"crosswalk: qism «{dl['sname']}» -> {len(kodlar)} kanonik mavzu "
                         f"({', '.join(kodlar)}; moslik {'/'.join(mosliklar) or 'yo`q'}) — "
                         "yagona aniq moslik YO'Q, taxmin qilinmadi")
        vq.append({
            "tur": "DARS", "lesson_id": dl["id"], "topic_code": dl["tcode"],
            "topic": dl["tname"], "subtopic": dl["sname"] or "", "title": dl["title"],
            "tg_file_id_bormi": "HA" if tgf else "YO'Q", "nashrda": "HA" if dl["is_published"] else "YO'Q",
            "holat": holat, "moslik_dalili": dalil,
            "ustuvorlik": "", "nazariya": "", "oquvchi_savol": "", "daraja_boshligi": "",
            "video_yaratildimi": "YO'Q",
        })
    # 135 videosiz mavzu uchun yozish rejasi
    videosiz = [m for m in kanonik if m["code"] not in video_mavzu]
    tartib = sorted(videosiz, key=lambda m: (-oquvchi_soni.get(m["id"], 0), m["code"]))
    for i, m in enumerate(tartib):
        ust = "P1" if i < 45 else "P2" if i < 90 else "P3"
        vq.append({
            "tur": "YOZISH_REJASI", "lesson_id": "", "topic_code": m["code"],
            "topic": m["name_uz_lat"], "subtopic": "", "title": "",
            "tg_file_id_bormi": "YO'Q", "nashrda": "YO'Q",
            "holat": "VIDEO_MISSING",
            "moslik_dalili": "",
            "ustuvorlik": ust,
            "nazariya": nazariya_holat.get(m["code"], "?"),
            "oquvchi_savol": oquvchi_soni.get(m["id"], 0),
            "daraja_boshligi": "L1..L5 hammasi 0 (manbada daraja yo'q)",
            "video_yaratildimi": "YO'Q",
        })
    csv_yoz("VIDEO_FINAL.csv", vq)
    vs = Counter(r["holat"] for r in vq)
    metrika["VIDEO_READY"] = vs["CANONICAL_READY"]
    metrika["VIDEO_PENDING"] = vs["MAPPING_PENDING"]
    metrika["VIDEO_EXACT_FOUND"] = vs["MAPPING_EXACT_FOUND"]
    metrika["VIDEO_MISSING"] = vs["VIDEO_MISSING"]
    metrika["VIDEO_KANONIK_QOPLANGAN"] = len(video_mavzu)

    # ════════════════ 9. QIYINLIK ═════════════════════════════════════════
    DARAJA = re.compile(r"\((\d)/5\)")
    cw_cid = defaultdict(list)
    for r in cw:
        cw_cid[r["canonical_id"]].append(r)
    korik = {r["topic_code"]: r for r in csv_oqi(AUDIT / "DIFFICULTY_MAPPING_REVIEW.csv")}
    taks = {r["topic_code"]: r for r in csv_oqi(AUDIT / "TAXONOMY_MAPPING.csv")}
    # Arxiv egizagi: arxiv (bank:) yozuvi INOVA savoli bilan AYNAN teng va
    # arxiv yozuvining usul turida metodik daraja bor.
    usul_daraja = {r["id"]: r["difficulty"] for r in c.execute(
        "select id, difficulty from method_types")}
    egizak_daraja = defaultdict(Counter)
    for qid, m in moslik.items():
        for d in m["dalillar"]:
            if d["daraja"] == "STRUCT_STEM_OPTIONS" and d.get("inova_id"):
                t = db_test.get(qid, {})
                dm = DARAJA.search(usul_daraja.get(t.get("method_type_id")) or "")
                inova = bank.get(d["inova_id"])
                if inova:
                    egizak_daraja[inova["topic_id"]][int(dm.group(1)) if dm else 0] += 1
    dq = []
    for m in kanonik:
        kod = m["code"]
        cid = "INNOVA_" + kod.split("_")[1]
        qs = cw_cid.get(cid, [])
        darajali = [r for r in qs if DARAJA.search(r["qiyinlik"] or "")]
        ms_ = Counter(r["moslik"] for r in darajali)
        korik_q = sum(1 for r in qs if r["status"] == "REVIEW_REQUIRED")
        if korik_q:
            sinf = "AMBIGUOUS"
        elif not darajali:
            sinf = "NO_MATCH"
        elif ms_.get("PARTIAL"):
            sinf = "PARTIAL"
        elif set(ms_) <= {"EXACT"}:
            sinf = "EXACT_SAFE"
        else:
            sinf = "STRONG_SOURCE_BACKED"
        xavfsiz = sinf in ("EXACT_SAFE", "STRONG_SOURCE_BACKED")
        inson = taks.get(kod, {}).get("human_review_required") == "1"
        eg = egizak_daraja.get(m["id"], Counter())
        dq.append({
            "topic_id": m["id"], "topic_code": kod, "topic": m["name_uz_lat"],
            "crosswalk_darajali_qator": len(darajali),
            "moslik_EXACT": ms_.get("EXACT", 0), "moslik_STRONG": ms_.get("STRONG", 0),
            "moslik_PARTIAL": ms_.get("PARTIAL", 0), "REVIEW_REQUIRED": korik_q,
            "sinf": sinf,
            "mavzu_moslik_holati": ("SAFE_RECOVERABLE" if xavfsiz and not inson else
                                    "SAFE_BUT_TAXONOMY_REVIEW" if xavfsiz else
                                    "HUMAN_MAPPING_PENDING"),
            "dastlabki_korik_royxatida": "HA" if kod in korik else "YO'Q",
            "arxiv_egizak_savol": sum(eg.values()),
            "arxiv_egizak_L1": eg.get(1, 0), "arxiv_egizak_L2": eg.get(2, 0),
            "arxiv_egizak_L3": eg.get(3, 0), "arxiv_egizak_L4": eg.get(4, 0),
            "arxiv_egizak_L5": eg.get(5, 0), "arxiv_egizak_darajasiz": eg.get(0, 0),
            "arxiv_darajasi_manbasi": ("usul turi (method_types.difficulty) — usul "
                                       "import agentlari tomonidan biriktirilgan, "
                                       "SAVOL darajasidagi manba dalili EMAS"),
            "kanonik_L1": 0, "kanonik_L2": 0, "kanonik_L3": 0, "kanonik_L4": 0,
            "kanonik_L5": 0,
            "IRT_difficulty": "alohida (tests.difficulty, FLOAT) — L1..L5 ga aylantirilmadi",
            "final_holat": ("SAFE_RECOVERABLE_NO_QUESTION_LEVEL_SOURCE" if xavfsiz
                            else "HUMAN_MAPPING_PENDING"),
            "ai_daraja_qoydimi": "YO'Q", "qaror": "",
        })
    csv_yoz("DIFFICULTY_FINAL.csv", dq)
    metrika["DIFF_SAFE"] = sum(1 for r in dq if r["final_holat"].startswith("SAFE"))
    metrika["DIFF_HUMAN"] = sum(1 for r in dq if r["final_holat"] == "HUMAN_MAPPING_PENDING")
    metrika["DIFF_SINF"] = dict(Counter(r["sinf"] for r in dq))
    metrika["DIFF_EGIZAK"] = sum(r["arxiv_egizak_savol"] for r in dq)
    for k in range(1, 6):
        metrika[f"L{k}"] = sum(r[f"kanonik_L{k}"] for r in dq)

    # ════════════════ 10. ORALIQ TEST — EKSPERT PAKETI ════════════════════
    instans = [json.loads(x) for x in open("data/rebuild/fizika_oraliq_savollar.jsonl",
                                           encoding="utf-8")]
    izi_instans = defaultdict(list)
    for q in instans:
        izi_instans[q["izi"][:16]].append(q)
    # Boshqa manbalardagi aynan shu savol (kalit dalili uchun)
    dtm = []
    for f in sorted((ILDIZ / "fanlar/fizika/testlar").rglob("savollar.json")):
        dd = json.loads(f.read_text(encoding="utf-8"))
        for s in dd.get("savollar", []):
            dtm.append((norm(s.get("matn", "")),
                        frozenset(norm(s.get(f"variant_{h}") or "") for h in "abcde"
                                  if s.get(f"variant_{h}")),
                        s, str(f.relative_to(ILDIZ)).replace("\\", "/")))
    dtm_idx = defaultdict(list)
    for n_, vs_, s, f in dtm:
        dtm_idx[n_].append((vs_, s, f))
    inova_idx = defaultdict(list)
    for r in bank.values():
        if r["manba_prefiksi"] == "inova":
            inova_idx[norm(r["question_text"])].append(r)
    iq = []
    for e in csv_oqi(AUDIT / "EXPERT_REVIEW_PACKAGE.csv"):
        ins = izi_instans.get(e["mazmun_izi"], [])
        q0 = ins[0] if ins else {}
        ns = norm(e["savol_matni"])
        vset_ = frozenset(norm(e[f"variant_{h}"]) for h in "ABCDE" if e[f"variant_{h}"])
        kalit_dalil = []
        for vs_, s, f in dtm_idx.get(ns, []):
            if vs_ == vset_ and s.get("javob"):
                mv = {h.upper(): s.get(f"variant_{h}") for h in "abcde"}
                matn = mv.get(s["javob"].upper(), "")
                harf = [h for h in "ABCDE" if e[f"variant_{h}"] and norm(e[f"variant_{h}"]) == norm(matn)]
                kalit_dalil.append(f"DTM_2019 {s.get('kalit')} bet {s.get('manba_bet')}: "
                                   f"javob «{matn}»" + (f" = shu paketda {harf[0]}" if len(harf) == 1 else ""))
        for r in inova_idx.get(ns, []):
            j = joy.get(r["id"], {})
            if j.get("holat") == "KALIT_MANBAGA_MOS" and frozenset(
                    norm(t) for _, t in variantlar(r["options_json"])) == vset_:
                bv = dict(variantlar(r["options_json"]))
                matn = bv.get(r["correct_option_id"], "")
                harf = [h for h in "ABCDE" if e[f"variant_{h}"] and norm(e[f"variant_{h}"]) == norm(matn)]
                kalit_dalil.append(f"INOVA {r['manba_xom']} kitob №{j.get('src_raqam')} "
                                   f"kalit jadvali bet {j.get('src_kalit_bet')}: javob «{matn}»"
                                   + (f" = shu paketda {harf[0]}" if len(harf) == 1 else ""))
        rasm_kerak = int(q0.get("rasm_soni", 0) or 0) > 0 if q0 else e["rasm_bormi"] == "HA"
        rasm_yoq = int(q0.get("rasm_yoq", 0) or 0) if q0 else 0
        to_siq = []
        if not ns:
            to_siq.append("SAVOL_MATNI_YOQ")
        if int(e["variant_soni"] or 0) < 2:
            to_siq.append("VARIANT_KAM")
        if rasm_kerak and rasm_yoq:
            to_siq.append("RASM_UZILGAN")
        if e["chegara_shubhali"] == "1":
            to_siq.append("VARIANT_CHEGARASI_SHUBHALI")
        if not e["kanonik_topic_code"] and not e["kanonik_bolim"]:
            to_siq.append("MAVZU_MOSLIGI_YOQ")
        to_siq.append("KALIT_MANBADA_YOQ")
        iq.append({
            "paket_id": e["paket_id"], "manba_test": e["manba_test"],
            "manba_fayl": e["manba_fayl"],
            "manba_sha256": fayl_xesh(e["manba_fayl"]),
            "manba_savol_raqami": e["manba_savol_raqami"],
            "instansiya_soni": len(ins),
            "savol_bor": "HA" if ns else "YO'Q",
            "variant_soni": e["variant_soni"],
            "formula": e["formula_bormi"],
            "rasm_kerak": "HA" if rasm_kerak else "YO'Q",
            "rasm_butun": ("HA" if rasm_kerak and not rasm_yoq else
                           "YO'Q" if rasm_kerak else "-"),
            "mavzu": e["kanonik_topic_code"] or e["kanonik_bolim"] or "",
            "mavzu_moslik": e["kanonik_moslik"],
            "kalit_holati": e["kalit_holati"],
            "BOSHQA_MANBADA_KALIT_DALILI": " || ".join(kalit_dalil),
            "boshqa_manba_kaliti_bormi": "HA" if kalit_dalil else "YO'Q",
            "chegara_shubhali": e["chegara_shubhali"],
            "to_siqlar": " ".join(to_siq),
            "final_holat": "EXPERT_PENDING",
            "ai_kalit_yaratdimi": "YO'Q",
            "mazmun_izi": e["mazmun_izi"],
            "DECISION": e["DECISION"], "TOGRI_JAVOB": e["TOGRI_JAVOB"],
            "EKSPERT_IZOHI": e["EKSPERT_IZOHI"],
        })
    csv_yoz("INTERMEDIATE_EXPERT_FINAL.csv", iq)
    metrika["INTERMEDIATE_TESTS"] = len({r["manba_test"] for r in iq})
    metrika["INTERMEDIATE_QUESTIONS"] = len(iq)
    metrika["INTERMEDIATE_EXPERT_PENDING"] = sum(1 for r in iq if r["final_holat"] == "EXPERT_PENDING")
    metrika["INTERMEDIATE_KEY_OTHER_SOURCE"] = sum(1 for r in iq if r["boshqa_manba_kaliti_bormi"] == "HA")
    metrika["INTERMEDIATE_TESTS_FILE"] = len(csv_oqi(AUDIT / "INTERMEDIATE_TESTS_FINAL.csv"))

    # ════════════════ 11. MOCK ════════════════════════════════════════════
    from tools.kontent_audit.fizika_mock_staging import mock_staging
    mockq, ms_metrika = mock_staging(csv_oqi(AUDIT / "MOCK_ACTIVATION_GAPS.csv"))
    csv_yoz("MOCK_FINAL.csv", mockq)
    metrika.update(ms_metrika)

    # ════════════════ 12. MATRITSA ════════════════════════════════════════
    savol_jami = Counter(r["topic_id"] for r in bank.values())
    karantin_mavzu = Counter(r["topic_id"] for r in bank.values() if r["tasnif"] == "QUARANTINED")
    formula_mavzu = Counter(r["topic_id"] for r in ochiq if "$" in (r["question_text"] or ""))
    rasm_mavzu = Counter(r["topic_id"] for r in ochiq if r["image_path"])
    tiklangan_mavzu = Counter()
    for r in su:
        if r["final_holat"] == "SOURCE_RECOVERED_EXACT" and r["inova_bank_id"]:
            tiklangan_mavzu[bank[int(r["inova_bank_id"])]["topic_id"]] += 1
    tiklangan_mavzusiz = sum(1 for r in su if r["final_holat"] == "SOURCE_RECOVERED_EXACT"
                             and not r["inova_bank_id"])
    oraliq_mavzu = Counter()
    oraliq_bolim = Counter()
    for r in iq:
        if r["mavzu"].startswith("fzi_"):
            oraliq_mavzu[r["mavzu"]] += 1
        elif r["mavzu"]:
            oraliq_bolim[r["mavzu"]] += 1
    daraja_mavzu = {r["topic_code"]: r for r in dq}
    xq = []
    for m in kanonik:
        kod = m["code"]
        sec = m["section"] or ""
        och = oquvchi_soni.get(m["id"], 0)
        v = video_mavzu.get(kod)
        th = nazariya_holat.get(kod, "?")
        orl = oraliq_mavzu.get(kod, 0) + oraliq_bolim.get(sec, 0)
        dm = daraja_mavzu[kod]
        to_siq = []
        if th != "UPLOAD_READY":
            to_siq.append("THEORY_BLOCKED")
        else:
            to_siq.append("THEORY_UPLOAD_PENDING")
        if not v:
            to_siq.append("VIDEO_MISSING")
        to_siq.append("L1_L5_NO_SOURCE_LEVEL")
        if dm["final_holat"] == "HUMAN_MAPPING_PENDING":
            to_siq.append("DIFFICULTY_MAPPING_HUMAN")
        if orl:
            to_siq.append("INTERMEDIATE_EXPERT_PENDING")
        else:
            to_siq.append("INTERMEDIATE_NOT_MAPPED")
        to_siq.append("MOCK_TOPIC_MAPPING_UNKNOWN")
        if och == 0:
            to_siq.append("NO_STUDENT_VISIBLE_QUESTION")
        xq.append({
            "topic_id": m["id"], "topic_code": kod, "topic": m["name_uz_lat"],
            "section": sec,
            "theory": th,
            "video": v or "MISSING",
            "usable_questions": och,
            "recoverable_source_exact": tiklangan_mavzu.get(m["id"], 0),
            "quarantine": karantin_mavzu.get(m["id"], 0),
            "L1": 0, "L2": 0, "L3": 0, "L4": 0, "L5": 0,
            "difficulty_mapping": dm["final_holat"],
            "intermediate_questions": orl,
            "mock": "UNKNOWN — mock savollari mavzuga bog'lanmagan",
            "formula_questions": formula_mavzu.get(m["id"], 0),
            "image_questions": rasm_mavzu.get(m["id"], 0),
            "expert_pending": orl + (1 if dm["final_holat"] == "HUMAN_MAPPING_PENDING" else 0),
            "blockers": " ".join(to_siq),
            "blocker_count": len(to_siq),
            "status": ("ACTIVE_FULL" if not to_siq else
                       "ACTIVE_PARTIAL" if och else "BLOCKED"),
        })
    csv_yoz("OVERNIGHT_CONTENT_MATRIX.csv", xq)
    metrika["MATRIX"] = dict(Counter(r["status"] for r in xq))
    metrika["_tiklangan_kanonik_mavzuga"] = sum(tiklangan_mavzu.values())
    metrika["_tiklangan_arxiv_mavzuda"] = tiklangan_mavzusiz

    # ════════════════ 13. YAGONA DAFTAR (OVERNIGHT_RECOVERY.csv) ══════════
    su_h = {r["id"]: r for r in su}
    kq_h = {r["id"]: r for r in kq}
    rq_h = {r["id"]: r for r in rq}
    ledger = []
    for r in sorted(bank.values(), key=lambda r: r["id"]):
        if r["tasnif"] == "SOURCE_VERIFIED":
            x = rq_h[r["id"]]
            final = "CURRENT_USABLE"
            bo_lim = "1_INOVA_4984"
            dal = f"{x['source']} | kalit jadvali: {x['kalit_manba_jadvaliga']}"
        elif r["tasnif"] == "SOURCE_UNRESOLVED":
            x = su_h[r["id"]]
            final = x["final_holat"]
            bo_lim = "5_SOURCE_UNRESOLVED"
            dal = f"{x['manba_oila']} | {x['manba_fayl']} | {x['manba_joyi']}".strip(" |")
        else:
            x = kq_h[r["id"]]
            final = x["final_holat"]
            bo_lim = ("2_MCQ_328" if r["id"] in mcq_holat else
                      "3_OPEN_393" if r["id"] in open_holat else
                      "4_MALFORMED_13" if r["id"] in m13_holat else "6_QUARANTINE")
            dal = f"{x['manba_oila']} | {x['manba_fayl']} | {x['manba_joyi']}".strip(" |")
            if x["egizak_id"]:
                dal = f"egizak: {x['egizak_id']}"
        ledger.append({
            "id": r["id"], "source": r["manba_xom"], "tasnif_oldin": r["tasnif"],
            "karantin_sababi": r["karantin_sababi"] or "",
            "bo_lim": bo_lim, "final_holat": final, "dalil": dal[:300],
            "oquvchiga_oldin": r["oquvchiga"], "oquvchiga_keyin": r["oquvchiga"],
            "ochirildimi": "YO'Q",
        })
    csv_yoz("OVERNIGHT_RECOVERY.csv", ledger)

    Path("data/rebuild/fizika_tungi_metrika.json").write_text(
        json.dumps(metrika, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(metrika, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
