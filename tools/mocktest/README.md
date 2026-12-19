# Mock test quvuri (pipeline)

`Mocktest-<fan>.md` metodikasining ijro qismi. Loyiha ildizidan ishga tushiriladi,
`venv/Scripts/python.exe` bilan.

| Skript | Vazifasi | Qachon |
|---|---|---|
| `seed_slots.py` | `exam_slots` ni 45 pozitsiya bilan to'ldiradi (§3) | Bir marta, fan qo'shilganda |
| `select.py` | Bazadan savol tanlaydi, `candidates.json` yozadi (§6) | Har yangi mock uchun |
| `crop.py` | Manba skrinshotidan faqat chizmani qirqadi (§7, R2) | Chizmali savol tanlangach |
| `build_mock.py` | Ikkala chiqish faylini quradi + struktura darvozasi (§12) | Har generatsiya |
| `check_md.py` | LaTeX qoldiqlari, juftlanmagan `$`, rasm havolalari, jadval ustunlari (R3–R5) | `build_mock.py` dan keyin |
| `build_pdf.py` | Rasmiy namuna ko'rinishidagi PDF (variant + yechim), xelatex | Ekspert sikli tugagach |
| `check_pdf.py` | PDF darvozasi: topshiriq bo'linishi, yo'qolgan gliflar, ball, rasmlar | `build_pdf.py` dan keyin |
| `save_mock.py` | FINAL versiyani `mock_tests` / `mock_test_items` ga yozadi, `used_count` +1 (§11.2) | Ekspert sikli tugagach |

## Tartib

```
1. seed_slots.py            (faqat birinchi marta)
2. select.py <urug'>        -> candidates.json
3.   tanlovni ko'rib chiq, build_mock.py dagi Y1/Y2/O ni to'ldir
4. crop.py                  -> rasm/NN-chizma.png
5. build_mock.py            -> variant.md + yechim.md  (struktura darvozasi)
6. check_md.py              -> markdown darvozasi
7. ekspert agenti           (§10) -> verdikt
8.   TUZATILDI -> build_mock.py dagi STEM_FIX / O ni yangila, 5-qadamga qayt
     ALMASHTIRILSIN -> Y1 ni yangila + bazada needs_human belgila
9. build_pdf.py             -> variant.pdf + yechim.pdf
10. check_pdf.py            -> PDF darvozasi
11. save_mock.py            (faqat ekspert 0 ta ALMASHTIRILSIN bergach)
```

## PDF haqida

- Dvigatel: **xelatex** (MiKTeX). Preamble `tools/qbank/render.py` dan olingan.
- **xelatex yo'q glifni JIMGINA tashlab ketadi** — xato bermaydi. Shuning uchun
  `check_pdf.py` majburiy: u PDF matnini o'qib, muhim belgilar yo'qolmaganini
  tekshiradi. Diqqat: LaTeX matematik gliflari boshqa kod nuqtasi bilan chiqadi
  (`^\circ` → `◦`, `°` emas) — tekshiruvda shu hisobga olingan.
- `\Needspace*` topshiriqni sahifa chegarasida bo'linishdan saqlaydi (rasmiy
  namunada har topshiriq butun turadi). Chizmali O topshiriqlarida rasm
  balandligi 52 mm bilan cheklanadi, aks holda a)/b) bandlari keyingi betga
  tushib ketadi.
- Y-2 ramkasi ichida `\topshiriq` ISHLATILMAYDI — `\hfill` minipage ichida
  noto'g'ri oqadi va raqamlar bir topshiriqqa siljib ketadi. `\topshiriqY`
  ishlatiladi.

## Fizika quvuri (alohida fayllar)

Fizika strukturasi boshqacha, shuning uchun **alohida skriptlar** — matematika
fayllari o'zgarmaydi.

| Skript | Matematikadagidan farqi |
|---|---|
| `seed_slots_fizika.py` | 5 bo'lim, 1,3-pozitsiyalar qat'iy (1,2,3,11,12,16,17,18,26,29) |
| `select_fizika.py` | `method_type_id` yo'q → takror `subtopic_id` bilan; O bazadan |
| `render_fig_fizika.py` | Chizma **qirqilmaydi**, `\shakl{}` manbasidan qayta renderlanadi (F1) |
| `build_fizika.py` | `\shakl{}` tozalash, `OPEN_FIX`/`OPT_FIX`/`SOL_FIX`, javob↔yechim darvozasi |
| `build_pdf_fizika.py` | To'liq yunon xaritasi, `tex_expl` (matn `^`/`_` ni math ga), xelatex xato tekshiruvi |
| `check_pdf_fizika.py` | Fizikaga xos belgilar; rasm soni config dan |
| `save_mock_fizika.py` | FINAL versiyani `mock_tests` ga (subject_id=4) |
| `config_fizika.json` | Tanlov + barcha tuzatishlar. **Faqat Write tool bilan tahrirlang** — bash heredoc `\v`, `\n` ni buzadi |

Tartib: `seed_slots_fizika.py` → `select_fizika.py` → config tuzish →
`render_fig_fizika.py` → `build_fizika.py` → ekspert → `build_pdf_fizika.py`
→ `check_pdf_fizika.py`.

## Diqqat

- `build_mock.py` — mockga xos **konfiguratsiya fayli**, umumiy kutubxona emas.
  Har yangi mock uchun nusxa oling (`build_ms_m_02.py`) va `SLUG`, `NAME`,
  `Y1`, `Y2`, `O` ni almashtiring.
- `save_mock.py` `build_mock.py` ni import qiladi — ya'ni saqlashdan oldin
  fayllar avtomatik qayta quriladi. Diskdagi va bazadagi versiya har doim bir xil.
- Bazaga yozishdan oldin zaxira oling:
  `cp data/ai_ustoz.db data/ai_ustoz_backup_YYYYMMDD_mock.db`
