# Biologiya o'qitish dvigateli — audit (09.09.2026)

## 0. Eng muhim xulosa

**Dvigatel tayyor. Kontent yo'q.**

Auditda topilgani: repozitoriyada ham, bazada ham biologiya
bo'yicha **birorta ham** mavzu, savol, dars, rasm yoki qo'llanma
yo'q edi va hozir ham yo'q.

| Nima | Soni |
|---|---|
| `subjects` da biologiya | bor (`id = 7`, `is_active = 0`) |
| Biologiya mavzulari (`topics`) | **0** |
| Biologiya savollari (`tests`) | **0** |
| Biologiya darslari (`lessons`) | **0** |
| `data/fanlar/biologiya/` papkasi | mavjud emas edi |
| `fanlar/biologiya/` papkasi | mavjud emas edi |

Talab §1 va loyihaning o'z qoidasi (`matematika-savol-toqilmaydi`)
aniq: **savol va mavzu to'qilmaydi**. Shuning uchun taksonomiya,
savol banki, prerequisite grafi va rasm bazasi bu ishda
YARATILMADI — ular real, tekshirilgan manbadan kelishi kerak.

Yaratilgani: **kontentdan mustaqil o'qitish dvigateli** + material
uchun papka tuzilmasi + audit/import quvuri. Kontent tushgan
zahoti dvigatel ishga tushadi; qo'shimcha kod kerak emas.

Biologiya `is_active = 0` bo'lib **qoldirildi** — o'quvchi uni
ro'yxatda «🔜 tez orada» deb ko'radi va bo'sh ekranga tushmaydi.

---

## 1. Papka tuzilmasi

```
fanlar/biologiya/
├── README.md          ← kirish qoidalari
├── 01_pdf/            asl darslik / manba PDF
├── 02_qollanma/       tayyorlangan qo'llanmalar
├── 03_test_baza/      tekshirilgan savollar
├── 04_mock/           mock variantlar
├── 05_taksonomiya/    bo'lim → mavzu → qism → mahorat
├── 06_nazariya/       nazariya matnlari, mikro bloklar, kartochka
├── 07_rasmlar/        rasm/sxema + manba
├── 08_video/          video havolalari
├── 09_import/         ← YAGONA kirish darvozasi
└── 99_archive/
```

**Eslatma.** Talabda `data/fanlar/biologiya/` deyilgan edi.
Repozitoriyada boshqa uch fan `fanlar/<fan>/` da turadi
(`fanlar/matematika`, `fanlar/fizika`, `fanlar/tarix`) va mavjud
import vositalari shu yo'lni biladi. Biologiya ham shu yerga
qo'yildi — aks holda bitta fan boshqa joyda turib, har vositaga
ikkinchi yo'l qo'shish kerak bo'lardi. O'zgartirish kerak bo'lsa
ayting, ko'chirish bir qadam.

---

## 2. Taksonomiya

Talab §2 dagi ierarxiya **mavjud jadvallarga** tushirildi —
parallel taksonomiya YARATILMADI:

```
Fan          subjects
  ↓
Bo'lim       topics.section / section_no
  ↓
Mavzu        topics
  ↓
Qism mavzu   subtopics
  ↓
Mahorat      method_types      ← BILIM BIRLIGI
  ↓
Savol turi   method_types.competency  (17 turdan biri)
  ↓
Test item    tests.method_type_id
```

`method_types` da 11 575 qator bor (boshqa fanlar). Uning
nusxasini yasab `skills` jadvali ochish ikki taksonomiyani
bir-biriga moslashtirish muammosini tug'dirardi. Shuning uchun
`skill_id` hamma joyda `method_types.id`.

Qo'shilgan uchta ustun: `competency`, `is_calculation`,
`needs_image`. Boshqa fanlarda ular NULL/0 — hech narsa buzilmaydi.

**17 kompetensiya** (`bot/models_oquv.py::KOMPETENSIYA_NOMI`):
termin, tuzilish, funksiya, tuzilish↔funksiya, jarayon,
ketma-ketlik, sabab→oqibat, taqqoslash, klassifikatsiya, rasm
tahlili, jadval tahlili, grafik tahlili, tajriba, genetik masala,
hisoblash, integratsion, real qo'llash.

---

## 3. DB ko'chirmasi

`migrations/oquv_dvigatel_20260909.py` — **qo'llanildi**, zaxira
olindi, qator sanog'i solishtirildi: **birorta qator yo'qolmadi**.

Yangi jadvallar (9 ta):

| Jadval | Vazifasi |
|---|---|
| `user_skill_mastery` | mahorat darajasidagi ball + ishonch + holat |
| `skill_prerequisites` | asos grafi |
| `lesson_blocks` | 2-5 daqiqalik mikro bloklar |
| `learning_images` | rasm + **majburiy manba** |
| `attempt_errors` | xato toifasi va intervention |
| `flashcards` | termin kartochkalari |
| `flashcard_reviews` | kartochka takrori |
| `diagnostic_runs` | adaptiv tashxis sessiyasi |
| `study_sessions` | «bugungi dars» sessiyasi |

+ 20 indeks, + 3 ustun (`method_types`).

**Hech narsa o'chirilmadi.** DROP / TRUNCATE yo'q. `users`,
`tests` (36 616), `test_attempts` (2 739), `user_topic_progress`
(559), `mock_*`, `sales` — hammasi tegilmadi. Ko'chirma
idempotent: ikkinchi marta yugurtirilsa natija bir xil.

---

## 4. O'zgargan / yangi fayllar

**Yangi**

| Fayl | Nima |
|---|---|
| `bot/models_oquv.py` | 9 model + holat/kompetensiya/xato lug'atlari |
| `bot/services/oquv/sozlama.py` | barcha chegaralar (config, hardcode emas) |
| `bot/services/oquv/mahorat.py` | mastery hisobi + bilim xaritasi |
| `bot/services/oquv/takror.py` | spaced repetition jadvali |
| `bot/services/oquv/zanjir.py` | prerequisite graf, ildizni topish |
| `bot/services/oquv/tashxis.py` | 3 bosqichli adaptiv tashxis |
| `bot/services/oquv/reja.py` | «bugungi dars» + mockdan reja |
| `bot/services/oquv/savol_tanlash.py` | ballga asoslangan savol tanlash |
| `bot/services/oquv/xato_tasnifi.py` | 12 xato toifasi + intervention |
| `bot/services/oquv/kartochka.py` | flashcard navbati va bahosi |
| `bot/services/oquv/sessiya.py` | milestone, charchoq, yakun |
| `bot/services/oquv/darvoza.py` | pre-check va video majburiyligi |
| `bot/services/hisobot/oquv_tahlil.py` | mahorat kesimidagi analitika |
| `bot/handlers/oquv/oqish.py` | Telegram ekranlari |
| `webapp/oquv_api.py` | Mini App — **ayni hisob** |
| `migrations/oquv_dvigatel_20260909.py` | ko'chirma |
| `tools/biologiya/import_audit.py` | kirish darvozasi |
| `tools/biologiya/taksonomiya_seed.py` | taksonomiya seed |
| `tools/biologiya/zanjir_seed.py` | asos grafi seed |
| `tools/biologiya/kontent_import.py` | blok/rasm/kartochka import |
| `tests/test_oquv_dvigatel.py` | 23 sinov |
| `fanlar/biologiya/**` | papka tuzilmasi + README |

**O'zgargan**

| Fayl | Nima |
|---|---|
| `bot/database.py` | `MethodType` ga 3 ustun; `init_db` da yangi modellar |
| `bot/services/oquv/test_engine.py` | `record_attempt` ga mahorat bloki |
| `bot/main.py` | `oqish` routeri |
| `webapp/server.py` | `oquv_api` routeri |
| `bot/handlers/ekspert/mutaxassis_panel.py` | «🧠 Mahorat kesimi» |

---

## 5. Asosiy qarorlar

### Mastery — bitta foiz emas, uchta raqam

```
mastery_score  0..100   qanchalik to'g'ri ishlayapti
confidence     0..1     bu raqamga qanchalik ishonsa bo'ladi
state          zero / partial / mastered
```

Ball yuqori, ishonch past bo'lsa — **MASTERED emas**. Ikkita
to'g'ri javob dalil emas. Qo'shimcha shart: `ketma_ket_togri >= 3`.

Yechim ko'rib berilgan to'g'ri javob:
- ball vazni 0.5 ga tushadi;
- ketma-ket hisoblagichi nolga qaytadi;
- ishonch pasayadi.

Ya'ni «yechimni ochib javob ko'chirish» strategiyasi ishlamaydi.

### Video qoidasi endi universal emas

| Holat | Video |
|---|---|
| ZERO | nazariya talab qilinadi |
| PARTIAL | faqat mikro dars |
| MASTERED | majburiy emas |
| Kontent umuman yo'q | **bloklamaydi** |

Eski `main_video_watched` / `nazariya_korildi` mexanizmi
o'chirilmadi — u chaqirilmagan joyda avvalgidek ishlaydi.

### Bitta hisob, ikki kanal

`record_attempt` — yagona nuqta. Bot ham, Mini App ham shuni
chaqiradi. Natijada:
- o'quvchi rejimi himoyasi avtomatik ishlaydi (xodim sinovi
  statistikaga tushmaydi);
- Telegram va Mini App'da progress **aynan bir xil**
  (`tests/test_oquv_dvigatel.py::test_telegram_va_miniapp_bir_xil`).

Yangi blok butunlay `try/except` ichida: dvigateldagi xato javob
yozishni buzmasin.

### Chegaralar configda

`bot/services/oquv/sozlama.py` + `app_settings.oquv_sozlama`:

```json
{"7": {"takror_kunlar": [1, 3, 7, 14, 30, 90], "sessiya_daqiqa": 15}}
```

Kod sukuti → fan sukuti → baza. Noma'lum kalit jim tashlanadi.

---

## 6. Testlar

`tests/test_oquv_dvigatel.py` — **25/25 o'tdi**. Talabdagi 15 ta
kafolat qoplangan:

1. ZERO noldan boshlaydi ✅
2. MASTERED skip ✅
3. PARTIAL faqat bo'shliq ✅
4. prerequisite bo'shlig'i (+ sikl qotirmasligi) ✅
5. video yo'q → bloklanmaydi (+ MASTERED ga majburiy emas) ✅
6. yechim masteryga to'liq qo'shilmaydi ✅
7. kartochka takrori ✅
8. spaced repetition ✅
9. rasm manbasi (manbasiz — `IntegrityError`) ✅
10. genetika alohida kuzatiladi ✅
11. mockdan reja ✅
12. eski progress yo'qolmaydi ✅
13. o'quvchi rejimi analitikaga kirmaydi ✅
14. mutaxassis tekshiruvi (+ AI savol real oqimga kirmasligi) ✅
15. Telegram = Mini App ✅

Qo'shimcha: format almashinuvi, charchoq, «Bilmayman», sessiya
yakuni, adaptiv tashxis (kuchli bo'limda chuqurlashmaslik va
kontentsiz fanda osilib qolmaslik).

### Regressiya

To'liq to'plam (1318 test) o'zgarishlar BILAN va O'ZGARISHLARSIZ
yugurtirilib solishtirildi.

* Mendan kelgan yagona regressiya:
  `tests/materials/test_seed_physics.py` — `tests/materials/conftest.py`
  sxemaning QO'L NUSXASINI saqlaydi va unga yangi uchta ustun
  qo'shilmagan edi (ilgari `name_locked` va `subtopics.description`
  bilan ham xuddi shunday bo'lgan). **Tuzatildi** — `tests/materials`
  184/184 o'tadi.
* Qolgan 11 yiqilish (`tests/qbank/*`, `tests/e2e/test_oquvchi_yoli.py`,
  `tests/e2e/test_uch_bosqich.py`, `tests/test_qism_oqimi.py`)
  **o'zgarishlarsiz ham aynan shunday yiqiladi** — ular bu ishga
  aloqador emas.

---

## 7. Qoplama (kontent yo'qligi sababli 0)

| O'lchov | Hozir |
|---|---|
| Mahorat soni | 0 |
| Prerequisite bog'lanish | 0 |
| Dars bloki | 0 |
| Savol | 0 |
| Rasm | 0 |
| Kartochka | 0 |
| Formula/hisoblash mahorati | 0 |

Bularning hammasi **kontent kutmoqda**, kod emas.

---

## 8. Keyingi qadam (kontent kelganda)

```bash
# 1. Materialni 09_import/ ga qo'yish, keyin:
venv/Scripts/python.exe tools/biologiya/import_audit.py
venv/Scripts/python.exe tools/biologiya/import_audit.py --qabul

# 2. Taksonomiya (bo'lim → mavzu → qism → mahorat + competency)
venv/Scripts/python.exe tools/biologiya/taksonomiya_seed.py --yoz

# 3. Asos grafi
venv/Scripts/python.exe tools/biologiya/zanjir_seed.py --yoz

# 4. Bloklar, rasmlar, kartochkalar
venv/Scripts/python.exe tools/biologiya/kontent_import.py --yoz

# 5. Savollar — mavjud qbank quvuri orqali (method_type_id majburiy)

# 6. Mutaxassis tasdiqlagach fanni yoqish
sqlite3 data/ai_ustoz.db "update subjects set is_active=1 where code='biology'"
```

**Kerakli qaror:** biologiya taksonomiyasi va savol banki qaysi
real manbadan olinadi? Shusiz dvigatel bo'sh ishlaydi.

---

## 9. Zaxira

Ko'chirma har yugurishda `data/ai_ustoz.db.bak_<sana>_<vaqt>`
yasaydi (`migrations/_zaxira.py`, `sqlite3.backup()` — WAL bilan).
Bu ishdagi zaxira 09.09.2026 da olindi.
