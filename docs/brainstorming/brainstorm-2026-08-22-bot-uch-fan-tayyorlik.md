# Brainstorm — Botni uch fanda to'liq tayyor holatga keltirish

**Sana:** 2026-08-22
**Turi:** Loyihaviy (deep dive)
**Talab:** «Matematika tayyor — fizika va tarixni ham xuddi shu tartibda. Tarix
test bazasi to'liq, aniq, sifat nazorati bilan. Kamchilik va xatolar
tuzatilsin. Maxfiylik va xavfsizlik tomondan to'liq nazorat. Tezlik emas —
sifat va aniqlik muhim.»

## 1. Boshlang'ich holat (o'lchandi, taxmin emas)

| Fan | Mavzu / Usul | `question_bank_v2` | qc_passed | Botga tayyor | Botda (`tests`) |
|---|---|---|---|---|---|
| Matematika | 213 / 2140 | 20 786 | 18 653 | 18 075 | **18 091** ✅ |
| Fizika | 22 / 3130 | 13 839 | 11 882 | 10 761 | **29** ❌ |
| Tarix | **0 / 0** | **0** | 0 | 0 | **0** ❌ |

### Asosiy topilma
Fizika **bankda tayyor, lekin botga chiqmagan**. `tools/qbank/bank_to_bot.py`
ko'prigi fizika uchun to'liq ishlatilmagan — foydalanuvchi fizika tanlasa
atigi 29 ta savol aylanadi. Bu «fizika tayyor» degan taxminni buzadi.

### Tarix — manba bor, pipeline yo'q
- `Tarix_Milliy_Sertifikat_RASMIY_mavzular_savol_turlari.xlsx` — rasmiy
  hujjatdan: 428 qism mavzu, 4940 usul, kognitiv daraja, ball, **45 savol
  o'rni xaritasi**.
- `mavzularboyicha/tarix/Milliy sertifikat testlari/` — 50 PDF.
- `mavzularboyicha/tarix/maktab darsliklari/` — 11 darslik (6-11 sinf).
- `tools/qbank/subject.py` da 5-fan ta'riflanmagan (izohda ochiq aytilgan).

### Xavfsizlik — dastlabki skanerlash
- ✅ WebApp `initData` HMAC-SHA256 bilan tekshiriladi (`webapp/auth.py`).
- ✅ Admin handlerlari `admin_only` / `_admin` / `_can` bilan qoplangan
  (birinchi avtomatik tekshiruvim yolg'on signal berdi — helper nomlari
  har faylda har xil; qayta tekshirilib tuzatildi).
- ✅ `.gitignore` da `.env`, `*.db`, `logs/` bor.
- ⚠️ Tekshirilmagan: `DEV_AUTH_BYPASS` prod'da o'chiqmi, `auth_date`
  eskirish muddati, rate limit, log'larda shaxsiy ma'lumot,
  `expert_admin.cb_db_file` — butun bazani Telegram orqali yuborish yo'li.

## 2. Qabul qilingan qarorlar

| Savol | Qaror |
|---|---|
| Tarix hajmi | **Ishonchli yadro** — rasmiy 45 savol o'rnining har biri to'liq qoplansin (~3-5k savol). Qolgani keyingi bosqichda. |
| 4090 ta `needs_human` (mat 2133 + fiz 1957) | **Hozircha tegilmaydi** — botga faqat `qc_passed` chiqadi. |
| Fizika `ochiq` javoblilar (1111) va variantsizlar (1121) | **Botga chiqmasin** — faqat to'liq MCQ. Bankda qoladi. |
| Ish tartibi | **Avval sifat darvozalari, keyin ma'lumot** — hech narsa tekshiruvsiz botga chiqmaydi. |
| «Tayyor» ta'rifi | Uch fan bir xil ishlaydi + avtomatik sifat darvozalari + xavfsizlik/maxfiylik auditi + yuk va barqarorlik. |

## 3. Ko'rib chiqilgan variantlar

### Tarix savollarini qayerdan olish
| Variant | Ustunligi | Kamchiligi | Qaror |
|---|---|---|---|
| A. Faqat 50 test PDF | Manba ishonchli, izlanadi | 45 o'rinning hammasini qoplamasligi mumkin | **Asos** |
| B. PDF + darslikdan bo'shliqni to'ldirish | Yadro to'liq qoplanadi, har savol sahifaga bog'lanadi (`source_book`, `source_page_book` ustunlari bor) | Sekinroq | **Faqat bo'shliq uchun** |
| C. Taksonomiya shablonidan generatsiya | Tez, 4940 usulni darrov qoplaydi | Faktik asos yo'q — tarixda sana/ism xatosi halokatli | **Rad etildi** |

### Tarix uchun render yo'li — QAROR: matematika bilan bir xil (2026-08-22)
Boshlang'ich taklif «tarix sof matn, render kerak emas» edi. **Rad etildi.**
Tarix ham matematikaning aynan o'sha yo'lidan boradi:

    latex_body  ->  xelatex (90 mm, 1080 px, watermark)  ->  JPEG
                ->  qc_visual: rasm ORIGINAL bet bilan solishtiriladi

LaTeX qatlami bu yerda formula uchun emas, **sifat nazorati uchun**: render
qilingan rasm manba beti bilan yonma-yon qo'yilmasa, savol matni to'g'ri
ko'chirilganini hech narsa tasdiqlamaydi. Matematikada `qc_visual` shu
ishni bajaradi — tarixda ham xuddi shunday bo'ladi.

Amaliy natijasi:
- `tools/qbank/tarix_latex.py` — `fizika_latex.py` ning tarix ekvivalenti
  (matn qochirish, qo'shtirnoq «...», mil. avv. sanalar, rim raqamlari,
  o'/g' apostroflari), chiqish shakli mavjud korpus bilan bir xil
  (`savol matni` + `\par\medskip` + `tabular` variantlar).
- `figure_kind`: ko'pchilik `none`, xarita/rasm talab qilganlari `cropped`.
- Bot tomoni o'zgarmaydi: `bank_to_bot.py` LaTeX'dan matn va variantlarni
  allaqachon ajratadi (`savol_matni`, `variantlar_jadvaldan`).

## 4. Reja — bosqichlar

**1. Sifat darvozalari (birinchi)**
- `tools/qbank/gates.py` ga tarix qatlami: sana/ism aniqligi, variant
  takrori, kalit variantlar ichida, dublikat, anaxronizm.
- **Yangi:** botga chiqish darvozasi. Hozir `bank_to_bot.py` filtri jim
  ishlaydi — nima tushib qolganini aytmaydi. Darvoza har fan bo'yicha
  «bankda X, tayyor Y, botda Z, farq sababi» hisobotini beradi.

**2. Fizikani jonlantirish**
- Nega 1121 savolda `options_json` yo'qligini aniqlash (ko'chirishdan oldin).
- `bank_to_bot.py --yoz --fan 4` → 10 761 savol.
- Botda haqiqiy foydalanuvchi sifatida sinash: mavzu testi, mock, xatolar
  ustida ishlash, tahlil.

**3. Tarix taksonomiyasi**
- RASMIY xlsx → `topics` / `subtopics` / `method_types`.
- `tools/qbank/subject.py` ga 5-fan (LaTeX'siz).
- 45 savol o'rni xaritasi saqlanadi — «yadro qoplandimi» ni shu o'lchaydi.

**4. Tarix savol bankasi**
- 50 PDF dan partiya-partiya chiqarish, har savol o'qib tekshiriladi.
- Qoplanmagan o'rin qolsa — darslikdan, sahifa ko'rsatib.

**5. Xavfsizlik, maxfiylik, yuk auditi**
- Yuqoridagi ⚠️ ro'yxati bo'yicha tekshirish va tuzatish.
- Ko'p foydalanuvchi: DB lock, timeout, xatoni ushlash.

## 5. Qat'iy qoidalar (buzilmaydi)
- **Matematika o'zgarmaydi.** Render preambulasi, mavjud savollar, botdagi
  18 091 savol — bir bayt ham o'zgarmasin.
- Yangi fan mavjud fanni buzmasin — qoidalar uch qatlam: umumiy → fan.
- Darvoza yolg'on signal bermasin. Yolg'on pozitiv darvozaga ishonchni
  yo'qotadi va u foydasiz bo'lib qoladi.
- Botga faqat `qc_passed` + uchala QC belgisi `pass` chiqadi.
