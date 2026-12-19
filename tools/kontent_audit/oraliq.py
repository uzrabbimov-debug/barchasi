# -*- coding: utf-8 -*-
"""ORALIQ TESTLAR — kanonik staging sxemasi va manifest.

`data/history_mocks` dagi 9 blok (har biri 30 savol) STAGING bankka
yoziladi. Ishchi bazaga TEGILMAYDI.

UCH JADVAL, sabab bilan:

    oraliq_savol   — savol MAZMUNI bir marta saqlanadi
    oraliq_test    — blokning o'zi (manba, muallif, qamrov, ruxsat)
    oraliq_tarkib  — qaysi savol qaysi blokda, NECHANCHI o'rinda

Nega uchta. Bitta savol kelajakda ham mavzu mashqida, ham oraliq
testda ishlatilishi mumkin. Agar savol blok bilan birga nusxalansa,
bazada ikkita jismoniy savol paydo bo'lardi va o'quvchi tarixi
ikkiga bo'linardi. Shuning uchun a'zolik MUNOSABAT orqali beriladi
(3-band), nusxa orqali emas.

TARTIB SAQLANADI: `oraliq_tarkib.tartib` manbadagi `n` ning O'ZI.
AI blokni qayta guruhlamaydi va «har 5 mavzuda bitta test» qoidasini
o'ylab topmaydi (20-band) — manbaning o'z bo'linishi kanonik.

RUXSAT: ekspert tasdig'igacha `expert_approved=0`, `student_visible=0`.
Ikkalasi ham 0 bo'lgani uchun bu savollar hech qanday o'quvchi
oqimiga tushmaydi.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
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
SINF_BOLIM = {6: 61, 7: 71, 8: 81, 9: 91, 10: 101, 11: 111}

# Manba 5 darajali shkalani shu yorliqlar bilan yozadi.
DARAJA_YORLIQ = {"juda oson": 1, "oson": 2, "o'rta": 3, "qiyin": 4,
                 "juda qiyin": 5}

# Manba hujjatlari muallifi. Faqat manba shuni yozsa qo'yiladi.
MUALLIF = "Karimov Rufat"

SXEMA = """
CREATE TABLE oraliq_test (
  test_id           TEXT PRIMARY KEY,      -- manbadagi `mock_code`
  sarlavha          TEXT NOT NULL,
  fan_id            INTEGER NOT NULL,
  sinf              INTEGER,
  kitob             TEXT,
  mavzu_oraligi     TEXT NOT NULL,         -- manbadagi «1-10-§»
  savol_soni        INTEGER NOT NULL,
  vaqt_daqiqa       INTEGER,
  ball_har_savol    REAL,
  manba_fayl        TEXT NOT NULL,
  muallif           TEXT,
  muallif_dalili    TEXT,
  yasalgan          TEXT,
  expert_approved   INTEGER NOT NULL DEFAULT 0,
  student_visible   INTEGER NOT NULL DEFAULT 0,
  tasnif            TEXT NOT NULL,
  qamrov_manbada    TEXT,                  -- manbadagi xom § raqamlari
  papka             TEXT NOT NULL
);

CREATE TABLE oraliq_qamrov (
  test_id     TEXT NOT NULL REFERENCES oraliq_test(test_id),
  topic_id    INTEGER,                     -- kanonik mavzu; NULL = bog'lanmadi
  manba_kodi  TEXT NOT NULL,               -- manbadagi § raqami
  mavzu_nomi  TEXT,
  savol_soni  INTEGER NOT NULL,
  boglanish   TEXT NOT NULL,               -- DETERMINISTIK | BOGLANMADI
  PRIMARY KEY (test_id, manba_kodi)
);

CREATE TABLE oraliq_savol (
  savol_id          TEXT PRIMARY KEY,      -- manbadagi `id`, masalan H6-01-10-Q01
  fan_id            INTEGER NOT NULL,
  sinf              INTEGER,
  topic_id          INTEGER,
  manba_mavzu_kodi  TEXT,
  mavzu_nomi        TEXT,
  savol_matni       TEXT NOT NULL,
  variant_a         TEXT, variant_b TEXT, variant_c TEXT, variant_d TEXT,
  variant_e         TEXT,                  -- manbada yo'q, ustun bo'sh qoladi
  bandlar_json      TEXT,                  -- moslashtirish savollari uchun
  kalit             TEXT NOT NULL,
  kalit_matni       TEXT,
  izoh              TEXT,
  savol_turi        TEXT,
  -- IKKI QIYINLIK ALOHIDA SAQLANADI (6-band):
  daraja_5          INTEGER,               -- ekspert/manba shkalasi 1..5
  daraja_5_yorlig   TEXT,
  daraja_5_sababi   TEXT,
  irt_difficulty    REAL,                  -- `tests.difficulty` FLOAT; hozir NULL
  manba_fayl        TEXT NOT NULL,
  manba_bet         TEXT,
  manba_iqtibos     TEXT,
  manba_tekshirildi INTEGER,
  javob_tekshirildi INTEGER,
  tasnif            TEXT NOT NULL,
  tasdiq            TEXT NOT NULL,
  oquvchiga         INTEGER NOT NULL,
  mazmun_xeshi      TEXT NOT NULL,
  holat             TEXT
);

CREATE TABLE oraliq_tarkib (
  test_id   TEXT NOT NULL REFERENCES oraliq_test(test_id),
  tartib    INTEGER NOT NULL,              -- manbadagi `n` — O'ZGARTIRILMAYDI
  savol_id  TEXT NOT NULL REFERENCES oraliq_savol(savol_id),
  PRIMARY KEY (test_id, tartib),
  UNIQUE (test_id, savol_id)
);

CREATE INDEX ix_oraliq_savol_mavzu ON oraliq_savol (topic_id);
CREATE INDEX ix_oraliq_savol_daraja ON oraliq_savol (daraja_5);
CREATE INDEX ix_oraliq_qamrov_mavzu ON oraliq_qamrov (topic_id);

-- O'quvchiga ko'rinish YAGONA joydan hisoblanadi: blok tasdiqlangan
-- VA ochiq bo'lishi kerak, savolning o'zi ham ochiq bo'lishi kerak.
CREATE VIEW oraliq_korinadigan AS
  SELECT t.test_id, t.sarlavha, k.tartib, s.*
    FROM oraliq_test t
    JOIN oraliq_tarkib k ON k.test_id = t.test_id
    JOIN oraliq_savol  s ON s.savol_id = k.savol_id
   WHERE t.expert_approved = 1 AND t.student_visible = 1 AND s.oquvchiga = 1;
"""


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[\u2018\u2019\u02bb\u02bc'`\u00b4]", "'", s)
    s = re.sub(r"[^\w\s']", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def mazmun_xeshi(savol: str, variantlar: list, kalit_matni: str) -> str:
    """Mazmun izi — `tekshir.mazmun_xeshi` bilan bir xil qoida.

    Variantlar TARTIBLANADI va javob HARFI emas, MATNI olinadi: bir
    savolning variant tartibi ikki nashrda har xil bo'lishi mumkin.
    """
    v = sorted(normalize(x) for x in variantlar if x)
    xom = "|".join([normalize(savol)] + v + [normalize(kalit_matni)])
    return hashlib.sha256(xom.encode("utf-8")).hexdigest()


def mavzu_indeksi(ish) -> dict:
    ichki = defaultdict(list)
    for r in ish.execute(
            'select id, name_uz_lat nom, section_no, "order" tartib'
            " from topics where subject_id=?", (TARIX,)):
        ichki[r["section_no"] or 0].append(dict(r))
    indeks = {}
    for bolim, royxat in ichki.items():
        royxat.sort(key=lambda x: x["tartib"])
        for i, m in enumerate(royxat, 1):
            indeks[(bolim, i)] = m
    return indeks


def bloklar(ildiz: Path, indeks: dict) -> list[dict]:
    natija = []
    for js in sorted(ildiz.glob("*/mock_*/questions.json")):
        d = json.loads(js.read_text(encoding="utf-8"))
        sinf = int(d.get("grade") or 0)
        jahonmi = "jahon" in js.parent.parent.name.lower()
        bolim = (sinf * 10 + 2) if jahonmi else SINF_BOLIM.get(sinf, 0)
        d["_bolim"] = bolim
        d["_papka"] = str(js.parent).replace("\\", "/")
        d["_kitob"] = "Jahon tarixi" if jahonmi else (
            "Qadimgi dunyo tarixi" if sinf == 6 else "O'zbekiston tarixi")
        natija.append(d)
    return natija


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ishchi", default="E:/soxb/testyangiloyiha/data/ai_ustoz.db")
    p.add_argument("--bank", default="data/rebuild/tarix_bank.db")
    p.add_argument("--manba", default="E:/soxb/testyangiloyiha/data/history_mocks")
    p.add_argument("--manifest", default="audit/tarix/INTERMEDIATE_TESTS_MANIFEST.csv")
    a = p.parse_args(argv)

    ish = sqlite3.connect(f"file:{a.ishchi}?mode=ro", uri=True)
    ish.row_factory = sqlite3.Row
    indeks = mavzu_indeksi(ish)

    b = sqlite3.connect(a.bank)
    b.row_factory = sqlite3.Row
    # Idempotentlik: jadvallar qayta quriladi, bankdagi boshqa narsalarga
    # tegilmaydi.
    for nom in ("oraliq_korinadigan",):
        b.execute(f"DROP VIEW IF EXISTS {nom}")
    for nom in ("oraliq_tarkib", "oraliq_qamrov", "oraliq_savol", "oraliq_test"):
        b.execute(f"DROP TABLE IF EXISTS {nom}")
    b.executescript(SXEMA)

    # Mavzu mashqi bankidagi mazmun xeshlari — takrorlanishni topish uchun.
    mashq_xesh = {r["mazmun_xeshi"]: r["id"]
                  for r in b.execute("select id, mazmun_xeshi from savollar")}

    manifest, jami_savol, ustma_ust = [], 0, []
    for d in bloklar(Path(a.manba), indeks):
        savollar = d["questions"]
        test_id = d["mock_code"]
        bolim = d["_bolim"]

        # Qamrov: manbadagi § raqamlari -> kanonik mavzu.
        mavzu_sanoq = Counter(str(q.get("topic_id") or "") for q in savollar)
        qamrov = []
        for kod, n in sorted(mavzu_sanoq.items(),
                             key=lambda kv: int(kv[0]) if kv[0].isdigit() else 0):
            m = indeks.get((bolim, int(kod))) if kod.isdigit() else None
            qamrov.append((kod, m, n))

        muallif_dalili = ""
        # Muallifni FAQAT manba tasdiqlasa yozamiz. `history_mocks`
        # hujjatlari mualliflik nomini yozmaydi — ular darslik matnidan
        # tuzilgan; shuning uchun muallif bu yerda NULL bo'ladi.
        muallif = None
        if MUALLIF.lower() in json.dumps(d, ensure_ascii=False).lower():
            muallif = MUALLIF
            muallif_dalili = "manba faylining o'zida yozilgan"
        else:
            muallif_dalili = ("manba faylida muallif yozilmagan; "
                              "savollar darslik matnidan tuzilgan")

        b.execute(
            "insert into oraliq_test values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (test_id, f"{d.get('subject_uz','')} — {d.get('topic_range','')}".strip(" —"),
             TARIX, d.get("grade"), d["_kitob"], d.get("topic_range", ""),
             len(savollar), d.get("time_minutes"), d.get("points_per_question"),
             d.get("source_file", ""), muallif, muallif_dalili,
             d.get("generated_at"), 0, 0, P.SOURCE_VERIFIED,
             ",".join(k for k, _m, _n in qamrov), d["_papka"]))

        for kod, m, n in qamrov:
            b.execute("insert into oraliq_qamrov values (?,?,?,?,?,?)",
                      (test_id, m["id"] if m else None, kod,
                       m["nom"] if m else None, n,
                       "DETERMINISTIK" if m else "BOGLANMADI"))

        for q in savollar:
            variantlar = [q.get(x) for x in ("A", "B", "C", "D", "E")]
            bandlar = q.get("items") or None
            m = indeks.get((bolim, int(str(q.get("topic_id")))))if str(
                q.get("topic_id") or "").isdigit() else None
            yorliq = (q.get("difficulty_label") or "").strip()
            daraja = q.get("difficulty")
            if not isinstance(daraja, int):
                daraja = DARAJA_YORLIQ.get(normalize(yorliq))
            xesh = mazmun_xeshi(q.get("question_text") or q.get("stem") or "",
                                [x for x in variantlar if x],
                                q.get("correct_answer") or "")
            if xesh in mashq_xesh:
                ustma_ust.append((q["id"], mashq_xesh[xesh]))

            b.execute(
                "insert into oraliq_savol (savol_id, fan_id, sinf, topic_id,"
                " manba_mavzu_kodi, mavzu_nomi, savol_matni, variant_a,"
                " variant_b, variant_c, variant_d, variant_e, bandlar_json,"
                " kalit, kalit_matni, izoh, savol_turi, daraja_5,"
                " daraja_5_yorlig, daraja_5_sababi, irt_difficulty, manba_fayl,"
                " manba_bet, manba_iqtibos, manba_tekshirildi,"
                " javob_tekshirildi, tasnif, tasdiq, oquvchiga, mazmun_xeshi,"
                " holat) values "
                "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (q["id"], TARIX, q.get("grade"), m["id"] if m else None,
                 str(q.get("topic_id") or ""), q.get("topic_name"),
                 q.get("question_text") or q.get("stem") or "",
                 q.get("A"), q.get("B"), q.get("C"), q.get("D"), q.get("E"),
                 json.dumps(bandlar, ensure_ascii=False) if bandlar else None,
                 q.get("correct_key") or "", q.get("correct_answer"),
                 q.get("short_explanation"), q.get("question_type"),
                 daraja, yorliq or None, q.get("difficulty_reason"),
                 None,                                   # irt_difficulty — YO'Q
                 q.get("source_file") or d.get("source_file", ""),
                 str(q.get("source_page") or ""), q.get("source_quote_or_fact"),
                 1 if q.get("source_verified") else 0,
                 1 if q.get("answer_verified") else 0,
                 P.SOURCE_VERIFIED, P.TASDIQ_YOQ, 0, xesh, q.get("status")))
            b.execute("insert into oraliq_tarkib values (?,?,?)",
                      (test_id, int(q["n"]), q["id"]))
        jami_savol += len(savollar)

        d5 = Counter(q.get("difficulty") for q in savollar)
        manifest.append({
            "test_id": test_id,
            "title": f"{d.get('subject_uz','')} — {d.get('topic_range','')}".strip(" —"),
            "subject": "tarix",
            "class": d.get("grade"),
            "book": d["_kitob"],
            "source": d.get("source_file", ""),
            "author": muallif or "",
            "author_evidence": muallif_dalili,
            "covered_topic_ids": ",".join(str(m["id"]) for _k, m, _n in qamrov if m),
            "covered_topic_names": " | ".join(
                m["nom"] for _k, m, _n in qamrov if m),
            "unmapped_source_codes": ",".join(
                k for k, m, _n in qamrov if not m),
            "question_ids": ",".join(q["id"] for q in savollar),
            "question_count": len(savollar),
            "original_order": f"1..{len(savollar)}",
            "L1": d5.get(1, 0), "L2": d5.get(2, 0), "L3": d5.get(3, 0),
            "L4": d5.get(4, 0), "L5": d5.get(5, 0),
            "difficulty_scale": "manba 5 darajali (1..5) — IRT EMAS",
            "time_minutes": d.get("time_minutes"),
            "points_per_question": d.get("points_per_question"),
            "expert_approved": "false",
            "student_visible": "false",
            "provenance_classification": P.SOURCE_VERIFIED,
            "folder": d["_papka"],
        })

    b.commit()

    yol = Path(a.manifest)
    yol.parent.mkdir(parents=True, exist_ok=True)
    with open(yol, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(manifest[0]), delimiter=";",
                           lineterminator="\n")
        w.writeheader()
        w.writerows(manifest)

    # ── Tekshiruvlar ──────────────────────────────────────────────
    def bitta(sql: str, *a) -> int:
        return b.execute(sql, a).fetchone()[0]

    bosh = ""
    print(f"blok            : {bitta('select count(*) from oraliq_test')}")
    print(f"savol           : {bitta('select count(*) from oraliq_savol')}")
    print(f"tarkib yozuvi   : {bitta('select count(*) from oraliq_tarkib')}")
    print(f"kalitsiz savol  : "
          f"{bitta('select count(*) from oraliq_savol where trim(kalit)=?', bosh)}")
    print(f"darajasiz savol : "
          f"{bitta('select count(*) from oraliq_savol where daraja_5 is null')}")
    print(f"manbasiz savol  : "
          f"{bitta('select count(*) from oraliq_savol where trim(coalesce(manba_bet,?))=?', bosh, bosh)}")
    print(f"o'quvchiga ochiq: "
          f"{bitta('select count(*) from oraliq_savol where oquvchiga=1')}")
    print(f"ko'rinadigan    : {bitta('select count(*) from oraliq_korinadigan')}")
    mavzu = bitta("select count(distinct topic_id) from oraliq_qamrov"
                  " where topic_id is not null")
    bogsiz = bitta("select count(*) from oraliq_qamrov where topic_id is null")
    print(f"qamragan mavzu  : {mavzu}")
    print(f"bog'lanmagan kod: {bogsiz}")
    print("\ndaraja taqsimi  : " + ", ".join(
        f"L{r[0]}={r[1]}" for r in b.execute(
            "select daraja_5, count(*) from oraliq_savol group by 1 order by 1")))
    print(f"\nmavzu banki bilan ustma-ust savol: {len(ustma_ust)}")
    if ustma_ust:
        for x in ustma_ust[:5]:
            print(f"   {x[0]} == tests.id {x[1]}")
    print(f"\n-> {yol}")
    print(f"-> {a.bank}: oraliq_test / oraliq_qamrov / oraliq_savol / oraliq_tarkib")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
