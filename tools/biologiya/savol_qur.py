# -*- coding: utf-8 -*-
"""Draft savol bankini yozadi: 03_test_baza/draft/<qismiy>.jsonl

Bu skript savol O'YLAB TOPMAYDI. U kontent modulidagi savollarni
kanonik sxemaga soladi, provenans qo'shadi va barcha eligibility
bayrog'ini `false` qilib yozadi.

ID NAMESPACE. Yaratilgan savollar `BIO-DRAFT-...` bilan boshlanadi
va mavjud `NMT02-Qxx` rasmiy savollar bilan hech qayerda
aralashmaydi (§85, §86).

    BIO-DRAFT-B02-M01-Q05-T003

DARVOZALAR. Har savolda to'rttasi ham `false`:
`bank_eligible`, `mock_eligible`, `diagnostic_pilot_eligible`,
`diagnostic_eligible`. AUTO_QA_PASS ularni OCHMAYDI (§60) —
faqat inson ekspert ko'rigidan keyin qayta hisoblanadi.

    venv/Scripts/python.exe tools/biologiya/savol_qur.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
FAN = ILDIZ / "fanlar" / "biologiya"
TAKS = FAN / "05_taksonomiya" / "BIO_MS_TAXONOMY_V1.json"
BAZA = FAN / "03_test_baza" / "draft"
BATCHLAR = FAN / "03_test_baza" / "_batchlar.json"

SUBJECT_ID = 7
GENERATOR = "uzzehn-bio-savol/1.0"
CONTENT_VERSION = "1.0.0-draft"
HARFLAR = ["A", "B", "C", "D", "E"]
QIYINLIK = ("EASY", "MEDIUM", "HARD")


def _hash(p: Path) -> str | None:
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def _batch_xaritasi() -> dict[str, str]:
    """mavzu -> batch_id. Reyestrda yo'q mavzu XATO beradi.

    Shu xarita tufayli bankdagi har qator qaysi batchda paydo
    bo'lganini ko'rsatadi va batchlar yig'indisi bank hajmi bilan
    yarashtiriladi.
    """
    d = json.loads(BATCHLAR.read_text(encoding="utf-8"))
    r = {}
    for b in d["batchlar"]:
        for m in b["mavzular"]:
            r[m] = b["batch_id"]
    return r


def _eski_sanalar() -> dict[str, str]:
    """question_id -> ilk yozilgan vaqti.

    Bank har safar qaytadan quriladi. Agar `created_at` har qurishda
    yangilansa, savolning qachon paydo bo'lgani yo'qoladi — shuning
    uchun mavjud qatorlarning sanasi saqlanadi.
    """
    r = {}
    for yol in BAZA.glob("*.jsonl"):
        for satr in yol.read_text(encoding="utf-8").splitlines():
            if satr.strip():
                x = json.loads(satr)
                if x.get("created_at"):
                    r[x["question_id"]] = x["created_at"]
    return r


def _taksonomiya() -> dict:
    return {n["id"]: n for n in
            json.loads(TAKS.read_text(encoding="utf-8"))["tugunlar"]}


def savollar() -> dict[str, tuple[str, list[dict]]]:
    """qismiy_mavzu -> (mavzu kodi, savollar ro'yxati)."""
    from tools.biologiya import kontent
    return kontent.hamma_savollar()


def _id(qid: str, n: int) -> str:
    return f"BIO-DRAFT-{qid.replace('.', '-')}-T{n:03d}"


def _balansla(v: list[str], j: str, xato: dict, nishon: str) -> tuple:
    """Variantlarni aylantirib, to'g'ri javobni `nishon` harfiga oladi.

    Muallif savol yozganda to'g'ri javobni beixtiyor bir joyga
    qo'yadi: shu bankda dastlab 80 savoldan 58 tasida javob B edi.
    Bunday bank bilimni emas, odatni tekshiradi.

    Tasodifiy aralashtirish emas, AYLANTIRISH ishlatiladi: variantlar
    tartibi saqlanadi (sonli oraliqlar o'sish tartibida qolsin), faqat
    boshlanish nuqtasi suriladi. Amal determinatsiyalangan — qayta
    ishga tushirilganda aynan o'sha natija chiqadi.
    """
    eski = HARFLAR.index(j)
    surish = (HARFLAR.index(nishon) - eski) % len(HARFLAR)
    yangi_v = [None] * len(HARFLAR)
    yangi_xato = {}
    for k, matn in enumerate(v):
        yangi_v[(k + surish) % len(HARFLAR)] = matn
    for harf, izoh in xato.items():
        k = HARFLAR.index(harf)
        yangi_xato[HARFLAR[(k + surish) % len(HARFLAR)]] = izoh
    return yangi_v, nishon, yangi_xato


def qur() -> dict:
    from bot.models_oquv import KOMPETENSIYA_NOMI
    from tools.biologiya import kontent

    taks = _taksonomiya()
    batchlar = _batch_xaritasi()
    fayl_xarita = kontent.savol_fayllari()
    eski = _eski_sanalar()
    hozir = datetime.now().isoformat(timespec="seconds")
    BAZA.mkdir(parents=True, exist_ok=True)
    pasport = {
        "content_version": CONTENT_VERSION,
        "generated_at": hozir,
        "generator_version": GENERATOR,
        "taxonomy_version": "BIO_MS_TAXONOMY_V1",
        "taxonomy_sha256": _hash(TAKS),
        "source_manifest_sha256": _hash(
            FAN / "05_taksonomiya" / "_darslik_manbalari.json"),
    }

    xato: list[str] = []
    jami = 0
    fayllar = []
    for qid, (kod, ro) in savollar().items():
        N = kontent.nazariya_moduli(kod)
        if qid not in taks:
            xato.append(f"{qid}: taksonomiyada yo'q")
            continue
        mavzu = taks[qid]["ota"]
        bolim = taks[mavzu]["ota"]
        if mavzu not in batchlar:
            xato.append(f"{mavzu}: _batchlar.json reyestrida yo'q")
        batch = batchlar.get(mavzu)
        manba_fayl = fayl_xarita.get(qid)
        satrlar = []
        # Har qismiy mavzuda javob o'rni A—E bo'ylab teng taqsimlanadi;
        # surilma qismiy mavzu raqamiga bog'liq, shunda butun bank
        # bo'yicha ham bir harf ustun chiqib qolmaydi.
        siljish = int(qid[-2:]) - 1
        for i, s in enumerate(ro, start=1):
            nishon = HARFLAR[(i - 1 + siljish) % len(HARFLAR)]
            s = dict(s)
            s["v"], s["j"], s["xato"] = _balansla(
                s["v"], s["j"], s.get("xato", {}), nishon)
            if s["m"] not in KOMPETENSIYA_NOMI:
                xato.append(f"{qid}/T{i:03d}: kanonik bo'lmagan "
                            f"mahorat «{s['m']}»")
            if s["q"] not in QIYINLIK:
                xato.append(f"{qid}/T{i:03d}: noma'lum qiyinlik "
                            f"«{s['q']}»")
            if len(s["v"]) != 5:
                xato.append(f"{qid}/T{i:03d}: variant soni "
                            f"{len(s['v'])}, 5 bo'lishi kerak")
            if s["j"] not in HARFLAR:
                xato.append(f"{qid}/T{i:03d}: javob harfi noto'g'ri")
            yetmagan = [h for h in HARFLAR
                        if h != s["j"] and h not in s.get("xato", {})]
            if yetmagan:
                xato.append(f"{qid}/T{i:03d}: why_others_wrong "
                            f"yetishmaydi: {yetmagan}")

            rasmli = bool(s.get("rasm"))
            satrlar.append({
                "question_id": _id(qid, i),
                "created_at": eski.get(_id(qid, i), hozir),
                "batch_id": batch,
                "source_file": manba_fayl,
                "subject_id": SUBJECT_ID,
                "section_id": bolim,
                "topic_id": mavzu,
                "subtopic_id": qid,
                "skill_id": s["m"],
                "answer_type": s["tur"],
                "question_text": s["t"],
                "options": dict(zip(HARFLAR, s["v"])),
                "correct_answer": s["j"],
                "explanation": s["izoh"],
                "why_correct": s["izoh"],
                "why_others_wrong": s.get("xato", {}),
                "difficulty_author_estimate": s["q"],
                # --- provenans ---
                "source_refs": [{
                    "kitob": s.get("kitob", N.DARSLIK),
                    "kitob_nomi": N.KITOBLAR.get(
                        s.get("kitob", N.DARSLIK), N.KITOB),
                    "betlar": s["bet"],
                    "source_fact": s["fakt"],
                    "evidence_type": "DERIVED_FROM_SOURCE",
                }],
                "source_status": "SOURCE_TEXTLAYER_MATCH",
                "source_verified_canonical": True,
                "requires_source_review": False,
                "content_origin": "UZZEHN_DERIVED",
                "question_origin": "UZZEHN_GENERATED_DRAFT",
                # --- rasm ---
                "image_dependent": rasmli,
                "image_review_status": ("IMAGE_ASSET_REQUIRED"
                                        if rasmli else None),
                # --- holat va darvozalar ---
                "review_status": "AGENT_DRAFT",
                "auto_qa_status": None,
                "expert_status": None,
                "expert_name": None,
                "reviewed_at": None,
                "taxonomy_verified": False,
                "expert_reviewed": False,
                "bank_eligible": False,
                "mock_eligible": False,
                "diagnostic_pilot_eligible": False,
                "diagnostic_eligible": False,
                "item_calibration_available": False,
                **pasport,
            })
        yol = BAZA / f"{qid}.jsonl"
        yol.write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in satrlar)
            + "\n", encoding="utf-8")
        fayllar.append(yol)
        jami += len(satrlar)

    return {"jami": jami, "fayllar": fayllar, "xato": xato}


def oqi() -> list[dict]:
    """Yozilgan draft bankni qaytaradi."""
    r = []
    for p in sorted(BAZA.glob("*.jsonl")):
        for satr in p.read_text(encoding="utf-8").splitlines():
            if satr.strip():
                r.append(json.loads(satr))
    return r


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    r = qur()
    print(f"Yozildi: {BAZA.relative_to(ILDIZ)}  —  {r['jami']} savol, "
          f"{len(r['fayllar'])} fayl")
    b = oqi()
    print("   qiyinlik:", dict(Counter(
        x["difficulty_author_estimate"] for x in b)))
    print("   to'g'ri javob o'rni:", dict(sorted(Counter(
        x["correct_answer"] for x in b).items())))
    print("   rasmga bog'liq:", sum(1 for x in b if x["image_dependent"]))
    print("   bank_eligible:", sum(1 for x in b if x["bank_eligible"]),
          "· mock:", sum(1 for x in b if x["mock_eligible"]),
          "· pilot:", sum(1 for x in b if x["diagnostic_pilot_eligible"]),
          "· diag:", sum(1 for x in b if x["diagnostic_eligible"]))
    for x in r["xato"]:
        print("   XATO:", x)
    return 1 if r["xato"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
