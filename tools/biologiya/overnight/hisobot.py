# -*- coding: utf-8 -*-
"""BIOLOGY_COMPLETION_REPORT.md — metrics.json dan yig'iladi (raqam qo'lda yozilmaydi)."""
from __future__ import annotations

from tools.biologiya.overnight import manba as M


def _jadval(met: dict, kalitlar: list[str]) -> str:
    q = ["| metrika | qiymat |", "|---|---|"]
    for k in kalitlar:
        q.append(f"| `{k}` | {met.get(k, 'UNKNOWN')} |")
    return "\n".join(q)


def yoz(met: dict, tax_meta: dict, dbh: dict, vid: dict, mocks: list[dict], unres: list[dict]) -> None:
    m = met
    mock_q = "\n".join(
        f"| {x['mock_id']} | {x['questions']} | {x['keys_verified']} | {x['classification']} | {x['blockers']} |"
        for x in mocks)
    unres_q = "\n".join(f"| {u['item_id']} | {u['kind']} | {u['path_or_ref']} | {u['reason']} |" for u in unres)
    turlar = ", ".join(f"{k}={v}" for k, v in sorted(m["QUESTION_TYPES"].items()))
    matn = f"""# UZZEHN Biologiya — overnight source & theory readiness

Sana: {m['DATE']} · Branch: `content/biology-overnight-build` · LOCAL ONLY
(deploy / push / production / Telegram — yo'q).

## STATUS: **{m['FINAL_STATUS']}**

Dalil (qisqa):

* Ishlatiladigan (usable) savol: **{m['QUESTIONS_USABLE']}**. Real savollar
  {m['QUESTIONS_OFFICIAL_A']} ta (UzBMB namunaviy PDF'lari), ulardan kaliti
  manbada borlari {m['KEY_VERIFIED']} ta — hammasi mavzu mapping va ekspert
  tasdig'ini kutadi.
* Nazariya: real manba (maktab darsliklari) {m['SUBTOPICS_THEORY_EXPERT_REVIEW']}/{m['TOTAL_SUBTOPICS']}
  qismiy mavzu uchun bet darajasida topildi va mexanik tekshirildi, lekin
  `THEORY_READY = {m['THEORY_READY']}` — birortasi ekspert tasdig'idan o'tmagan.
* Video {m['VIDEO_READY']}, L1–L5 {m['L1']+m['L2']+m['L3']+m['L4']+m['L5']}, oraliq test {m['INTERMEDIATE_TESTS']},
  yaroqli mock {m['MOCK_VALID_NOW']}.
* Oldingi seanslarda AI yozgan **{m['AI_DRAFT_QUESTIONS_EXCLUDED']} savol** va
  **{m['AI_THEORY_UNITS_EXCLUDED']} nazariya birligi** bu promptning §7 qoidasi bo'yicha kanonik
  kontent emas — `AI_DRAFT_QUARANTINE.csv` da saqlandi, o'chirilmadi.

## Muhim tuzatish: eski audit xulosasi noto'g'ri edi

«`data/fanlar/biologiya/` topilmagan, kontent yo'q» — bu **joriy fakt emas**.
Material `fanlar/biologiya/` da (gitignored, shuning uchun worktree'larda
ko'rinmaydi): {m['SOURCE_FILES_ON_DISK']} fayl. `BIO_MS_TAXONOMY_V1.json` ham shu
yerda (`05_taksonomiya/`), SHA qulfi {'butun' if tax_meta['sha_lock_ok'] else 'BUZILGAN'}.
`data/fanlar/biologiya/` esa faqat skelet (README + manifest, 0 kontent).

## Umumiy metrikalar

{_jadval(m, ['TOTAL_SOURCE_FILES', 'TOTAL_SOURCE_BYTES', 'SOURCE_LEVEL_A_FILES', 'SOURCE_LEVEL_B_FILES',
             'SOURCE_LEVEL_C_FILES', 'SOURCE_LEVEL_D_FILES', 'SOURCE_FILES_ON_DISK', 'SOURCE_FILES_INVENTORIED',
             'SOURCE_LOSS'])}

`TOTAL_SOURCE_FILES` = `fanlar/biologiya` ({m['SOURCE_FILES_INVENTORIED']}) + `data/fanlar/biologiya` + `tools/biologiya/kontent` (AI generator kodi, karantin).

## Taksonomiya

{_jadval(m, ['CANONICAL_TAXONOMY_READY', 'TAXONOMY_VERSION', 'TAXONOMY_SHA_LOCK_OK',
             'TAXONOMY_NODES_VERIFIED_IN_SOURCE', 'TAXONOMY_NODES_TOTAL', 'TOTAL_SECTIONS', 'TOTAL_TOPICS',
             'TOTAL_SUBTOPICS'])}

Manba: UzBMB `spec01.pdf` (Biologiya MS spetsifikatsiyasi, 2025) — A daraja.
Har tugun nomi spec01 matnida so'z o'zagi bo'yicha qayta topildi
(`TAXONOMY_FINAL.csv`, `evidence_*` ustunlari). Yangi tugun qo'shilmadi,
nom o'zgartirilmadi. Ochiq ekspert savollari: B05.M01 (endokrin tugun yo'q),
B07.M04 (drs11a 35-§), B04.M02.Q04 (SOURCE_BLOCKED). B08.M01 va B09.M01–05
— topshiriq turi mavzulari, spec01 da qismiy tugun yo'q.

## Nazariya

{_jadval(m, ['THEORY_UNITS', 'THEORY_READY', 'THEORY_UPLOAD_PENDING', 'THEORY_MAPPING_PENDING',
             'THEORY_EXPERT_PENDING', 'THEORY_MISSING', 'SUBTOPICS_THEORY_EXPERT_REVIEW',
             'SUBTOPICS_THEORY_MAPPING_PENDING', 'SUBTOPICS_THEORY_MISSING',
             'TOPICS_WITHOUT_SUBTOPICS_THEORY_MISSING', 'AI_THEORY_UNITS_EXCLUDED'])}

Nazariya birligi = (qismiy mavzu, darslik, PDF bet oralig'i). Matn
darslikdan olinadi, AI qayta yozmaydi. Bet ko'rsatkichlari oldingi AI
draftidan olingan, shuning uchun har biri mexanik tekshirildi: termin
ko'rsatilgan betning matn qatlamida (skan kitoblarda OCR'da) bormi.
≥80% mos → `EXPERT_REVIEW`; kam yoki matn yo'q → `MAPPING_PENDING`.
`THEORY_READY` faqat ekspert `DECISION=APPROVE` dan keyin ko'tariladi.

## Savollar

{_jadval(m, ['QUESTIONS_TOTAL', 'QUESTIONS_OFFICIAL_A', 'QUESTIONS_TELEGRAM_D', 'QUESTIONS_SOURCE_VERIFIED',
             'QUESTIONS_USABLE', 'QUESTIONS_EXPERT_PENDING', 'QUESTIONS_KEY_MISSING_STATUS',
             'QUESTIONS_UNRESOLVED', 'AI_DRAFT_QUESTIONS_EXCLUDED', 'KEY_VERIFIED', 'KEY_MISSING',
             'KEY_CONFLICT', 'KEY_INVALID', 'KEY_SOURCE_AMBIGUOUS', 'DUPLICATE_EXACT', 'DUPLICATE_NEAR'])}

Turlar (manba matnidan deterministik qoida bilan): {turlar}.

* nmt01 (45) va nmt04 (30) — kalit manbada yo'q → `KEY_MISSING`.
* nmt02 (30) — kalit, izoh va darslik iqtibosi PDF'ning o'zida → `KEY_VERIFIED`,
  status `EXPERT_PENDING` (mavzu mapping faqat agent taklifi).
* Telegram poll'lari — uchinchi tomon, ovoz foizi kalit emas, huquq
  tekshirilmagan → `SOURCE_UNRESOLVED`.
* `QUESTIONS_SOURCE_VERIFIED` = matni A-darajali manbadan bet bilan olingan
  savollar. `QUESTIONS_USABLE` = manba + kalit + mavzu + rasm + ekspert = 0.

## Media

{_jadval(m, ['IMAGE_REQUIRED', 'IMAGE_REQUIRED_QUESTIONS', 'IMAGE_REQUIRED_THEORY_UNITS', 'IMAGE_READY',
             'IMAGE_SOURCE_PRESENT_EXTRACTION_PENDING', 'IMAGE_MISSING', 'VIDEO_READY', 'VIDEO_MAPPING_PENDING',
             'VIDEO_MISSING'])}

`07_rasmlar` bo'sh: rasm manbada (PDF betida) bor, lekin alohida fayl,
caption va label yo'q → `IMAGE_READY = 0`. Video: `08_video` fayl
{vid['08_video_files']}, DB biologiya darsi {vid['db_lessons_bio']}, Telegram snapshot'dagi
{vid['telegram_video_posts']} video post — uchinchi tomon, mavzusiz.

## L1–L5

{_jadval(m, ['L1', 'L2', 'L3', 'L4', 'L5', 'DIFFICULTY_UNKNOWN'])}

Manbada L1–L5 yo'q. nmt01 dagi `[2,2 ball]` — og'irlik, daraja emas.
`spec04.pdf` (Rasch statistikasi) skan, OCR qilinmagan. Daraja taxmin
qilinmadi.

## Oraliq testlar

{_jadval(m, ['INTERMEDIATE_TESTS', 'INTERMEDIATE_QUESTIONS'])}

## Mock (maqsad 50)

{_jadval(m, ['MOCK_VALID_NOW', 'MOCK_TECH_FIX', 'MOCK_EXPERT_PENDING', 'MOCK_SOURCE_MISSING', 'MOCK_INVALID',
             'MOCK_DUPLICATE', 'REAL_GAP_TO_50', 'REAL_GAP_TO_50_IF_PENDING_APPROVED'])}

| mock | savol | kalit | tasnif | to'siq |
|---|---|---|---|---|
{mock_q}

## Kontent matritsasi

{_jadval(m, ['COMPLETE_TOPICS', 'PARTIAL_TOPICS', 'CRITICAL_GAP_TOPICS'])}

PARTIAL = real nazariya manbasi topilgan (ekspert ko'rigida), ammo
ishlatiladigan savol/video yo'q. CRITICAL_GAP = nazariya manbasi ham yo'q.

## Baza va pipeline

* Lokal `data/ai_ustoz.db` (faqat o'qildi): {dbh}.
* `tools/biologiya/taksonomiya_seed.py`, `kontent_import.py` — dry-run
  default, rollback bor, `is_published=0`. `kontent_import.py`
  `06_nazariya/bloklar*.json` kutadi — hozirgi papka tuzilmasi bilan mos
  emas (ya'ni AI nazariyasini tasodifan import qila olmaydi).
* Yangi: `tools/biologiya/overnight/importer.py` — tranzaksion, idempotent,
  subject-isolated, provenance majburiy, `student_visible=0`,
  `expert_approved=0`, `subjects.is_active` ga tegmaydi; alohida staging
  SQLite'ga yozadi, `ai_ustoz.db` nomli faylni rad etadi.

## Ekspert paketlari

* `EXPERT_REVIEW_PACKAGE.csv` — {m['QUESTIONS_OFFICIAL_A']} rasmiy savol, DECISION bo'sh.
* `THEORY_EXPERT_REVIEW_PACKAGE.csv` — {m['THEORY_UNITS']} nazariya birligi, DECISION bo'sh.

## Hal qilinmagan manbalar

| id | tur | ref | sabab |
|---|---|---|---|
{unres_q}

## Qolgan to'siqlar (ustuvorlik bo'yicha)

1. Ekspert: `THEORY_EXPERT_REVIEW_PACKAGE.csv` (nazariya bet mapping) — THEORY_READY shundan keyin.
2. Ekspert: nmt02 30 savol — mavzu + DECISION.
3. nmt01 / nmt04 rasmiy javob kalitlari (UzBMB).
4. Kalitli rasmiy MS-40 mocklar — 50 tagacha real manba yo'q.
5. Rasm crop + caption + label (`07_rasmlar`), inson ko'rigi bilan.
6. L1–L5 manbasi (Rasch kalibratsiya / spec04 OCR / ekspert).
7. Video manbasi — mavjud emas.
8. DjVu darsliklar konvertatsiyasi, skan OCR (drs06a, drs08a) to'liqligi.
9. AI draft (1950 savol, 195 nazariya) taqdiri — egasining qarori.
"""
    (M.AUDIT / "BIOLOGY_COMPLETION_REPORT.md").write_text(matn, encoding="utf-8")
