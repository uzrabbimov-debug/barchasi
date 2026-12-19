# -*- coding: utf-8 -*-
"""UZZEHN tarix — Excel test bazasidan savol quvuri (pilot va batch'lar).

PRODUCTION BAZAGA YOZMAYDI. Hamma natija batch papkasida (`tarix_uzzehn_batch.py`):
staging bazasi zaxiradan nusxa olinib yasaladi, savollar `is_published=0`
bilan faqat o'sha nusxaga qo'shiladi. Jonli bazaga faqat O'QISH uchun ulaniladi.

Bosqichlar (tartib bilan):
    python tools/qbank/tarix_uzzehn_pilot.py --batch g08_b1 tekshir   # manba moslik, kalit, distraktor
    python tools/qbank/tarix_uzzehn_pilot.py --batch g08_b1 rasm      # PDF'dan kesish + brend ramka, webp
    (vizual ko'rik → <batch>/vizual_qa.json)
    python tools/qbank/tarix_uzzehn_pilot.py --batch g08_b1 qurish    # dublikat, taksonomiya, staging, QA
    python tools/qbank/tarix_uzzehn_staging_render.py --batch g08_b1  # bot + Mini App render QA
    python tools/qbank/tarix_uzzehn_yakun.py --batch g08_b1           # yakuniy holat

Excel = seed/qamrov indeksi. Kanonik kontent = PDF manba fakti (`tarix_uzzehn_yadro.py`).
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import random
import re
import sqlite3
import sys
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ILDIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tarix_uzzehn_batch import kontekst, mavzular  # noqa: E402
from tarix_uzzehn_yadro import TALABAGA_TAQIQ, bet_matnlari, skelet, tekshir_item  # noqa: E402,F401

EXCEL = ILDIZ / "fanlar/tarix/TEST/UZZEHN_Tarix_Mavzulashtirilgan_Test_Bazasi_6_11_sinf.xlsx"
BAZA = ILDIZ / "data/ai_ustoz.db"
TARIX = 5
QIYIN = {"Oson": -0.5, "O‘rta": 0.0, "Qiyin": 0.5}
BOLIM = {6: 61, 7: 71, 8: 81, 9: 91, 10: 101, 11: 111}
# Pilot bilan orqaga moslik (eski skriptlar shu nomlarni import qiladi)
BATCH = "HISTORY_UZZEHN_2026_09_PILOT_V1"
SOURCE_PREFIX = "HUZ26P1"
CHIQ = ILDIZ / "data/tarix_uzzehn_pilot"


# ---------------------------------------------------------------- manba

_BET_KESH: dict[tuple, dict[int, str]] = {}


def betlar(m: dict) -> dict[int, str]:
    k = (m["pdf"], *m["betlar"])
    if k not in _BET_KESH:
        _BET_KESH[k] = bet_matnlari(m["pdf"], *m["betlar"])
    return _BET_KESH[k]


def mavzu_kodi(m: dict) -> str:
    return str(m["excel_topic"]).zfill(3)


def item_id(m: dict, n: int) -> str:
    return f"H{m['sinf']:02d}_T{mavzu_kodi(m)}_Q{n:03d}"


# ---------------------------------------------------------------- tekshir

def tekshir(nom: str = "pilot") -> dict:
    """Har savol uchun manba dalili. Xato bo'lsa ro'yxatga yoziladi, to'xtamaydi."""
    natija = {}
    for mv in mavzular(nom):
        m = mv["m"]
        bet_sk = {p: skelet(t) for p, t in betlar(m).items()}
        hammasi_sk = "".join(bet_sk.values())
        for n, it in enumerate(mv["items"], 1):
            xato, topildi = tekshir_item(it, bet_sk, hammasi_sk)
            natija[item_id(m, n)] = {"xato": xato, "topilgan_bet": topildi}
    return natija


def excel_qatorlar() -> dict[str, list[dict]]:
    import openpyxl                                             # noqa: PLC0415
    wb = openpyxl.load_workbook(EXCEL, read_only=True)
    out: dict[str, list[dict]] = {}
    for sheet in ("6_sinf", "7_sinf", "8_sinf", "9_sinf", "10_sinf", "11_sinf"):
        rows = list(wb[sheet].iter_rows(values_only=True))
        bosh = rows[0]
        out[sheet] = [dict(zip(bosh, r)) for r in rows[1:] if r[0]]
    return out


def excel_mavzular() -> list[dict]:
    import openpyxl                                             # noqa: PLC0415
    wb = openpyxl.load_workbook(EXCEL, read_only=True)
    rows = [r for r in wb["Mavzular"].iter_rows(values_only=True) if r and r[0] is not None]
    # 1-qator — varaq sarlavhasi («UZZEHN TARIX — ...»), ustun nomlari undan keyin.
    bosh = next(r for r in rows if r[0] == "Sinf")
    return [dict(zip(bosh, r)) for r in rows if isinstance(r[0], int)]


BUZUQ_BELGI = re.compile(r"____|\d+\s*‑?\s*bet\)|Darslikda aytilgani|Mavzudagi roli|Jihat\b|qarorlar ketma", re.I)
SARLAVHA_JAVOB = {"tuzilishi", "saqlanishi", "bezagi", "xonalar", "atama", "oziga xosligi", "darslikda aytilgani",
                  "darslikda aytilgani davomi", "fors tomonda", "yunon tomonda", "sharq peshtoqi"}


def excel_audit(nom: str = "pilot") -> list[dict]:
    """Batch mavzularining ASL Excel qatorlari — manba va tuzilish tekshiruvi."""
    qatorlar = excel_qatorlar()
    natija = []
    for mv in mavzular(nom):
        m = mv["m"]
        bet_sk = {p: skelet(t) for p, t in betlar(m).items()}
        rows = [r for r in qatorlar[m["sheet"]] if str(r["Mavzu_ID"]) == str(m["excel_topic"])]
        faktlar: dict[str, int] = {}
        for r in rows:
            nuqson = []
            parcha = skelet(r["Manba_parcha"])
            bet = r["Manba_beti"]
            if parcha not in bet_sk.get(bet, ""):
                boshqa = [p for p, s in bet_sk.items() if parcha in s]
                nuqson.append("SOURCE_CONFLICT" if not boshqa else f"PAGE_SHIFT:{bet}->{boshqa}")
            variantlar = [str(r[k]) for k in "ABCD"]
            if any(BUZUQ_BELGI.search(v) for v in variantlar + [str(r["Savol"])]):
                nuqson.append("TABLE_FRAGMENT")
            if skelet(r["To‘g‘ri javob"]) in SARLAVHA_JAVOB:
                nuqson.append("HEADER_AS_ANSWER")
            if any(len(v) > 110 for v in variantlar):
                nuqson.append("OPTION_TOO_LONG")
            sk = [skelet(v) for v in variantlar]
            if any(a != b and a and a in b for a in sk for b in sk):
                nuqson.append("OPTION_CONTAINS_OPTION")
            kalit = r["Kalit"]
            if skelet(r[kalit]) != skelet(r["To‘g‘ri javob"]):
                nuqson.append("KEY_MISMATCH")
            if parcha in faktlar:
                nuqson.append(f"SAME_FACT_AS_Q{faktlar[parcha]}")
            else:
                faktlar[parcha] = r["Savol_№"]
            natija.append({"sinf": m["sinf"], "mavzu": m["excel_topic"], "savol": r["Savol_№"], "tur": r["Savol_turi"],
                           "bet": bet, "nuqson": ";".join(nuqson) or "OK",
                           "yaroqli_asl_holida": not nuqson})
    return natija


def _mavzu_nomi(s: str) -> str:
    s = re.sub(r"^\d+\s*[‑–-]\s*\d*\s*[‑–-]?\s*§\.?\s*", "", s or "")
    return skelet(s)


def _tartib(mavzu_id) -> int:
    m = re.match(r"\d+", str(mavzu_id))
    return int(m.group()) if m else 0


def crosswalk_moslash(excel: list[dict], topics: dict[int, list[tuple]]) -> list[dict]:
    """Excel mavzulari → taksonomiya. Toza funksiya: bazaga tegmaydi (regression uchun).

    excel  — [{Sinf, Mavzu_ID, Mavzu}]; topics — {section_no: [(id, nom, order), ...]}.

    EXACT faqat nom skeleti AYNAN teng va yagona bo'lsa. Qolganida taklif BALL
    bilan tanlanadi: ratio + 0.3·ichida_bor + 0.3·tartib_yaqinligi. Faqat ratio
    bilan «Xiva xonligining tashqi siyosati» → «Qo'qon xonligining tashqi
    siyosati» (524) chiqardi — so'z ko'p mos, lekin boshqa xonlik. To'g'risi
    509 «Tashqi siyosat»: nom Excel nomining ichida va bo'limdagi o'rni bir xil.
    EXACT bo'lmagan hech narsa avtomatik import qilinmaydi (ega qarorlari:
    `tarix_uzzehn_taksonomiya.py`).
    """
    natija = []
    for m in excel:
        bolim = BOLIM[m["Sinf"]]
        rows = sorted(topics.get(bolim, []), key=lambda r: (r[2], r[0]))
        e = _mavzu_nomi(m["Mavzu"])
        exact = [r for r in rows if _mavzu_nomi(r[1]) == e]
        if len(exact) == 1:
            t, holat, ball, nomzodlar = exact[0], "EXACT", None, []
        else:
            e_tartib = _tartib(m["Mavzu_ID"])

            def baho(juft):
                i, r = juft
                n = _mavzu_nomi(r[1])
                ratio = difflib.SequenceMatcher(None, e, n).ratio()
                ichida = 1.0 if n and (n in e or e in n) else 0.0
                yaqin = max(0.0, 1 - abs((i + 1) - e_tartib) / 10) if e_tartib else 0.0
                return round(ratio + 0.3 * ichida + 0.3 * yaqin, 3), round(ratio, 3), ichida
            baholar = sorted(((baho(j), j[1]) for j in enumerate(rows)), key=lambda x: -x[0][0])
            ball, t = baholar[0][0][0], baholar[0][1]
            # Holat — eng yaqin NOM (ratio) bo'yicha, taklif — ball bo'yicha.
            # «ichida bor» holatni ko'tarmaydi: 8-005 «Jaloliddin Manguberdi
            # Xorazmshohlar davlatini tiklash yo'lida» nomida 8-004 mavzusi bor,
            # lekin bu alohida mavzu — taksonomiyada o'rni yo'q (GAP).
            holat = "NEAR_MATCH" if max(b[0][1] for b in baholar) >= 0.75 else "TAXONOMY_GAP"
            nomzodlar = [{"topic_id": r[0], "nom": r[1], "ball": b[0]} for b, r in baholar[:3]]
        natija.append({"sinf": m["Sinf"], "excel_mavzu_id": m["Mavzu_ID"], "excel_mavzu": m["Mavzu"],
                       "holat": holat, "topic_id": t[0], "topic_nomi": t[1], "section_no": bolim,
                       "auto_import": holat == "EXACT", "ball": ball,
                       "nomzodlar": json.dumps(nomzodlar, ensure_ascii=False) if nomzodlar else ""})
    band = {(c["section_no"], c["topic_id"]): c["excel_mavzu_id"] for c in natija if c["holat"] == "EXACT"}
    for c in natija:
        egasi = band.get((c["section_no"], c["topic_id"])) if c["holat"] != "EXACT" else None
        c["izoh"] = f"TOPIC_ALREADY_EXACT_FOR:{c['sinf']}-{egasi}" if egasi else ""
    return natija


def crosswalk(conn: sqlite3.Connection) -> list[dict]:
    """191 Excel mavzusi → production tarix taksonomiyasi (faqat o'qish)."""
    topics: dict[int, list[tuple]] = {}
    for tid, nom, tartib, bolim in conn.execute(
            'select id, name_uz_lat, "order", section_no from topics where subject_id=?', (TARIX,)):
        topics.setdefault(bolim, []).append((tid, nom, tartib))
    return crosswalk_moslash(excel_mavzular(), topics)


def manba_fakti(it: dict) -> dict:
    """Savol yasalgan manba fakti — kanonik kontent (Excel faqat seed/qamrov).

    fact_id parcha skeletidan: bir faktdan yasalgan ikki savol bir xil id oladi.
    """
    m = it["m"]
    matn = re.sub(r"(\w)‑\s+(\w)", r"\1\2", it["excerpt"]).replace("ϐ", "f").replace("ϔ", "f")
    matn = re.sub(r"\s+", " ", matn).strip()
    return {"fact_id": f"G{m['sinf']:02d}P{it['page']:03d}-{hashlib.sha1(skelet(it['excerpt']).encode()).hexdigest()[:10]}",
            "source_document": Path(m["pdf"]).name, "source_page": it["page"], "fact_text": matn,
            "answer_anchors": it.get("anchors") or [it["correct"]]}


# ---------------------------------------------------------------- kalit

def kalit_joylash(K: dict, m: dict, items: list[dict]) -> list[dict]:
    """Har mavzuda A/B/C/D = 5/5/5/5. Distraktorlar tartibi saqlanadi.

    Pilot urug'i o'zgarmaydi (kalitlar ko'rib chiqilgan); batch'da mavzu kodi qo'shiladi.
    """
    urug = f"{K['batch_id']}:{m['sinf']}" if K["pilot"] else f"{K['batch_id']}:{m['sinf']}:{m['excel_topic']}"
    harflar = list("ABCD" * (len(items) // 4 + 1))[:len(items)]
    random.Random(urug).shuffle(harflar)
    chiqish = []
    for n, (it, h) in enumerate(zip(items, harflar), 1):
        dist = list(it["distractors"])
        options = [{"id": harf, "text": it["correct"] if harf == h else dist.pop(0)} for harf in "ABCD"]
        chiqish.append({**it, "id": item_id(m, n), "sinf": m["sinf"], "m": m, "key": h, "options": options})
    return chiqish


def hammasi(nom: str = "pilot") -> list[dict]:
    K = kontekst(nom)
    return [x for mv in mavzular(nom) for x in kalit_joylash(K, mv["m"], mv["items"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", default="pilot")
    ap.add_argument("bosqich", choices=["tekshir", "rasm", "qurish"])
    a = ap.parse_args()
    K = kontekst(a.batch)
    K["chiq"].mkdir(parents=True, exist_ok=True)
    if a.bosqich == "tekshir":
        t = tekshir(a.batch)
        yomon = {k: v for k, v in t.items() if v["xato"]}
        for k, v in yomon.items():
            print(k, v["xato"])
        print(f"TEKSHIR: {len(t)} savol, xatosiz {len(t) - len(yomon)}")
    elif a.bosqich == "rasm":
        from tarix_uzzehn_rasm import rasmlar                   # noqa: PLC0415
        rasmlar(hammasi(a.batch), K["chiq"], K["chiq"] / "_qa_png")
    else:
        from tarix_uzzehn_qurish import qurish                  # noqa: PLC0415
        qurish(a.batch)


if __name__ == "__main__":
    main()
