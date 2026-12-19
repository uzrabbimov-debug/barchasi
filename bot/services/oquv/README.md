# oquv

O'quv mantig'i: adaptiv tanlov, Rasch modeli, tavsiya,
test dvigateli, fan va mavzu ma'lumoti.

## Ikki qatlam

Bu papkada IKKI dvigatel yonma-yon yashaydi. Ular bir-birini
almashtirmaydi — yangisi eskisining USTIGA qo'shilgan.

**1. Mavzu darajasi (eski, ishlayapti)**

`adaptiv.py`, `recommender.py`, `test_engine.py`,
`UserTopicProgress` — bitta mavzu = bitta foiz. Matematika,
fizika va tarix shu qatlamda ishlaydi.

**2. Mahorat darajasi (yangi)**

Bitta mavzu ichida termin savollari yaxshi, jarayon
ketma-ketligi esa butunlay yiqilgan bo'lishi mumkin. Mavzu foizi
buni ko'rsatmaydi. Yangi qatlam `method_types` (mahorat)
darajasida o'lchaydi.

| Modul | Vazifasi |
|---|---|
| `sozlama.py` | barcha chegaralar — hardcode emas, config |
| `mahorat.py` | mastery_score / confidence / state + bilim xaritasi |
| `takror.py` | spaced repetition jadvali (fan bo'yicha sozlanadi) |
| `zanjir.py` | prerequisite graf, «asl muammo qayerda» |
| `tashxis.py` | 3 bosqichli adaptiv tashxis (bo'lim → mavzu → mahorat) |
| `reja.py` | «bugungi dars» + mockdan keyingi reja |
| `savol_tanlash.py` | ballga asoslangan savol tanlash + format almashinuvi |
| `xato_tasnifi.py` | 12 xato toifasi va har biriga intervention |
| `kartochka.py` | flashcard navbati va bahosi |
| `sessiya.py` | milestone, charchoq, xavfsiz chiqish |
| `darvoza.py` | pre-check; video/nazariya qachon MAJBURIY |

## Yagona kirish nuqtasi

Mahorat holati FAQAT `test_engine.record_attempt` ichidan
yangilanadi. Shu tufayli:

* o'quvchi rejimi himoyasi avtomatik ishlaydi (xodim sinovi
  statistikaga tushmaydi);
* Telegram bot va Mini App'da progress AYNAN bir xil.

Yangi ekran qo'shganda mahoratni qo'lda yangilash SHART EMAS —
`record_attempt` ni chaqirish yetadi.

Batafsil: `docs/BIOLOGIYA-OQITISH-DVIGATELI.md`.
