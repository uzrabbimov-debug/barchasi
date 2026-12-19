# PROMT — Fizika misollar tuzilmasi (Claude uchun)

> Nusxalab Claude Code'ga yuboring. Matematikada ishlagan pipeline'ni
> fizikaga moslash uchun.
> Tayyorlangan: 2026-08-12 · Loyihaning real bazasi va kodi asosida.

---

## PROMT (nusxalanadigan qism)

Fizika fani uchun **misol (savol) tuzilmasi standartini** ishlab chiq va uni
kod bilan amalga oshir. Matematikada bu ish allaqachon bajarilgan va ishlayapti
— fizikada ham xuddi shu sifat darajasi kerak, lekin **fizikaning o'z
qonuniyatlariga moslangan holda**.

### 1. Hozirgi holat — nima bor

**Baza:** `data/ai_ustoz.db` (SQLite)

Fizika taksonomiyasi **to'liq yuklangan**:

| Qatlam | Jadval | Fizika | Matematika (taqqos) |
|---|---|---|---|
| Bo'lim | `topics.section` | 5 ta (I. Mexanika … V. Kvant) | 8 ta |
| Mavzu | `topics` (`subject_id=4`, id 267-288) | **22 ta** | 97 ta |
| Qism mavzu | `subtopics` | **134 ta** (`source_id` 10001+) | 230 ta |
| Usul turi | `method_types` | **1692 ta** (id 2141+) | 2140 ta |
| Savol | `question_bank_v2` | **29 ta** ⚠️ | 20 815 ta |

Har bir `method_types` yozuvida allaqachon bor: `name`, `canonical_template`
(masalan `S = v·t`), `sample_solved` (namunaviy ishlangan misol),
`difficulty` (1/5…5/5), `frequency` (chastota + mock savol o'rni).

**Ya'ni: nima yozish kerakligi ma'lum. Yetishmayotgani — savollarning o'zi.**

**Kod:**
- `tools/materials/qollanma.py` — mavzu → `qollanma.pdf` + `yechim.pdf`
  generatori (LaTeX → xelatex). `--qism <subtopic_id>` va `--misol N`
  argumentlari bor.
- `tools/materials/andoza/*.py` — bazaga misol yozadigan skriptlar.
  Fizika uchun bittasi bor: `fizika_qism1_bazaga_qosh.py` (topic 267,
  subtopic 10001, 14 usul).
- `materials/tikz/asosiy.tex` — **matematika** shakllari kutubxonasi
  (~30 makros: sonlar o'qi, bo'luvchilar jadvali, kasr sxemasi…).
  Fizika shakllari **yo'q**.
- `materials/qoidalar/topic-N.tex` — nazariya; fizikada faqat
  `topic-267-qism-1.tex` bor.
- `materials/yechimlar/topic-N.json` — batafsil qadamli yechimlar.
- `docs/qollanma-yoriqnoma.md` — matematika ish tartibi (etalon).

**Qarorlar allaqachon qabul qilingan** (`docs/brainstorming/brainstorm-2026-08-11-fizika-qollanma.md`):
- `g = 10` m/s² (mock uslubi); manbada boshqacha bo'lsa — o'sha misolda ko'rsatiladi
- O'lchov birligi **yakuniy javob va variantlarda majburiy**, oraliq qadamlarda
  odatdagi fizika yozuvi bo'yicha
- Bir mavzu qism mavzular bo'yicha alohida fayllarga bo'linadi
- Chiqish: `oquv_materiallari/fizika/<NN>-mavzu_<slug>/`

**Hal qilinmagan** (aynan shularni sen hal qilasan):
muhim raqamlar va yaxlitlash · TikZ fizika kutubxonasi · matematik
prerekvizitlar · sifat (raqamsiz) savollar · ochiq savollar (mock 36-savol) ·
konstantalar jadvali.

### 2. Matematikada misol tuzilmasi qanday (etalon)

Har misol `question_bank_v2` ga shu maydonlar bilan yoziladi:
`stem_text`, `options_json` (A/B/C/D), `latex_body` (savol + variantlar
jadvali), `answer_key`, `answer_explanation`, `figure_kind`, `topic_id`,
`subtopic_id`, `method_type_id`, `difficulty_ball` (1-5),
`difficulty_level` ("Qiyin (4/5)"), `source_book`, `dedup_key`,
uch qatlamli QC (`qc_visual` / `qc_answer` / `qc_classify`), `status`.

Batafsil yechim alohida: `materials/yechimlar/topic-N.json` →
`{"<question_id>": ["1-qadam", "2-qadam", …]}`. Yechim **bilimi nol
o'quvchi** uchun yoziladi — hech qanday sakrash yo'q.

Andoza skriptdagi yozuv shakli:
```python
(usul_id, ball, savol, A, B, C, D, javob, [qadamlar])
```

### 3. Vazifang — fizika misol standarti

Fizikada matematikadan **tubdan farq qiladigan** narsalar bor. Har biri
bo'yicha aniq qoida yoz, asosla va kodga sing:

**A. Berilgan → Topish → Yechim → Javob**
Fizika masalasi matematik misol emas. Standart yoz:
- Savol matni qanday tuziladi (shart + so'ralayotgan kattalik)
- "Berilgan" bloki alohida ko'rsatiladimi yoki matn ichidami? Ikkalasining
  o'quvchiga ta'sirini solishtir, bittasini tanla
- Yechim qadamlarining majburiy ketma-ketligi: formula → SI ga o'tkazish →
  qo'yish → hisoblash → **birlikni tekshirish** → javob

**B. O'lchov birliklari**
- Qaysi qadamda birlik yoziladi, qaysida yozilmaydi (qoida aniq bo'lsin)
- SI ga o'tkazish alohida qadam bo'ladimi (km/soat → m/s, g/sm³ → kg/m³,
  MPa → Pa, mA → A)
- Javob variantlarida birlik **doim** bo'lishi shart
- LaTeX'da birlik qanday teriladi: `\text{м/с}` emas, o'zbekcha `m/s`;
  `\,` bilan ajratish; `10^{3}` yozuvi

**C. Konstantalar**
- Qaysi konstantalar ishlatiladi va qanday qiymatda:
  `g`, `π`, `k` (Kulon), `ε₀`, `G`, `R` (universal gaz), `N_A`, `c`, `h`, `e`
- Konstanta savol matnida beriladimi yoki "ma'lum" deb olinadimi
- Har mavzuda konstantalar jadvali bo'ladimi (qo'llanmaning boshida)

**D. Yaxlitlash va muhim raqamlar**
- Necha xonagacha yaxlitlanadi
- `≈` qachon ishlatiladi
- Variantlar bir-biridan qanchalik farq qilishi kerak (yaxlitlash xatosi
  ikkita variantni mos qilib qo'ymasin)

**E. Chalg'ituvchi variantlar (distraktorlar) — fizikaga xos**
Matematikada distraktor "hisob xatosi" edi. Fizikada u **tipik fizik xato**
bo'lishi kerak. Har xato turi uchun qoida yoz:
- SI ga o'tkazmaslik (km/soat ni to'g'ridan-to'g'ri qo'yish)
- Ishora xatosi (tezlanish yo'nalishi, potensial energiya nol sathi)
- Vektorni skalyar sifatida qo'shish (yo'l ↔ ko'chish)
- Formulani teskari ishlatish (`v = S/t` o'rniga `t/S`)
- `g = 9,8` bilan hisoblash
- Kvadrat/ildizni unutish (`v²` ↔ `v`)
- Radius ↔ diametr almashtirish

**F. Shakllar — fizikada 100% majburiy**
Matematikada shakl ba'zan bezak edi; fizikada u **masalaning sharti**.
`materials/tikz/fizika.tex` kutubxonasini loyihalashtir. Kamida:

| Bo'lim | Kerakli shakllar |
|---|---|
| Mexanika | vektor diagrammasi, qiya tekislik, blok-arqon, x-t / v-t / a-t grafiklari, aylanma harakat, otilgan jism traektoriyasi, kuchlar sxemasi |
| MKN va termodinamika | idish-porshen, p-V / p-T / V-T diagrammalari, agregat holat grafigi (t-Q) |
| Elektr | elektr zanjiri (rezistor, manba, ampermetr, voltmetr, kalit, kondensator), maydon chiziqlari, zaryadlar joylashuvi |
| Magnetizm | magnit maydon (nuqta/xoch belgilari), o'tkazgich va kuch yo'nalishi, chap qo'l qoidasi |
| Optika | linza (yig'uvchi/sochuvchi) va nur yo'li, sinish, ko'zgu, difraksiya panjarasi |
| Kvant/yadro | energiya sathlari, yadro reaksiyasi sxemasi, yemirilish grafigi |

Har makros: chaqiruv shakli, parametrlari, qaysi mavzuda ishlatilishi.
`circuitikz` paketini ishlatishmi yoki o'z makroslaringmi — qaror qabul qil
va asosla (deploy soddaligi hisobga olinsin).

**G. Sifat (raqamsiz) savollar**
Fizikada "hisobla" emas, "qanday o'zgaradi / nima uchun" savollari ko'p.
Ular alohida turmi? `figure_kind` yoki yangi maydon kerakmi? Yechim
formati boshqacha bo'ladimi (formula yo'q, mulohaza bor)?

**H. Ochiq savollar**
Mock testda 36-savoldan keyin ochiq javobli savollar bor (variant yo'q).
Ular `options_json` siz saqlanadimi? Qo'llanmada qanday ko'rinadi?

**I. Matematik prerekvizit**
Fizika 1-mavzuda Pifagor teoremasi, aylana uzunligi, keyinroq trigonometriya,
vektor proyeksiyasi, logarifm kerak bo'ladi. Qoida yoz: prerekvizit
yetishmasa — (a) misolni chiqarib tashlash, (b) mavzu ichida qisqa eslatma
berish, (c) boshqa mavzuga ko'chirish. Qaysi holda qaysi biri?

### 4. Aniq natijalar (deliverable)

1. **`docs/fizika-misol-standarti.md`** — yuqoridagi A-I bandlarning
   hammasi bo'yicha yakuniy qoidalar, misollar bilan. Bu hujjat keyingi
   barcha 22 mavzu uchun qonun bo'ladi.
2. **`materials/tikz/fizika.tex`** — fizika shakllari kutubxonasi,
   har makros izohi bilan. Kamida mexanika bo'limi to'liq
   (qolgan bo'limlar uchun ro'yxat va skelet).
3. **`tools/materials/andoza/fizika-andoza.py`** — universal andoza skript
   (hozirgi `fizika_qism1_bazaga_qosh.py` ni umumlashtirib): usul turi,
   qiyinlik, savol, variantlar, javob, qadamlar → `question_bank_v2` +
   `materials/yechimlar/topic-N.json`.
4. **Bitta qism mavzu to'liq** — namuna sifatida. Tavsiyam: **topic 267,
   subtopic 10005** ("Tekis o'zgaruvchan harakat. Tezlanish. Tezlik va yo'l
   formulalari") — chunki u SI o'tkazish, ishora, grafik va shakl —
   to'rttala qiyinchilikni bir vaqtda sinaydi. Har usuldan **3 ta** misol,
   soddadan qiyiniga.
5. **`qollanma.pdf` + `yechim.pdf`** shu qism mavzu uchun.
6. **`tekshiruv.md`** — uch nuqtai nazardan audit (quyida).
7. **`docs/qollanma-yoriqnoma.md` ga fizika bo'limi** — matematika
   yo'riqnomasiga fizikaga xos farqlar qo'shilsin.

### 5. Sifat mezoni — uch nuqtai nazardan tekshiruv

Har generatsiyadan keyin uch rakursdan ko'rib chiq, muammo topilsa tuzat
va qayta generatsiya qil:

**Ekspert (metodist):** javoblarda xato bormi · barcha usul turlari
qoplanganmi · soddadan qiyingacha ketma-ketlik bormi · misol shu mavzuning
qoidalari + oldingi mavzular bilan yechiladimi · o'lchov birliklari
to'g'rimi · konstantalar kelishuvga mosmi.

**Bilimi nol o'quvchi:** qoidalar tushunarlimi · har qadamda nima
qilinayotgani yozilganmi · formula qayerdan kelgani ko'rsatilganmi ·
birlik o'tkazish tushuntirilganmi · shakl masalani tushunishga yordam
beradimi.

**Tayyorgarlikli abituriyent:** xato bormi · yetarlicha murakkab masala
bormi · tezroq yechish usuli ko'rsatilganmi · mock formatiga mosmi.

### 6. Qat'iy talablar

- **Hech qanday tashqi API ishlatilmaydi.** Faqat mahalliy vositalar:
  `xelatex`, `pypdf`/`fitz`, `PIL`, `sqlite3`. Bu loyihaning qat'iy qoidasi.
- **O'zbek tili**, lotin yozuvi. Chiziqcha sifatida oddiy `-` (uzun tire
  emas). Satr ko'chirishda o'zbek imlosi bo'yicha bo'g'inlash.
- **LaTeX** — mavjud `qollanma.py` konventsiyalari saqlanadi: ikki ustun,
  o'ng ustunda katakli ish joyi, sarlavhalar to'liq enlikda, misol ikki
  betga bo'linmaydi.
- Har misol **manbasi** yozilsin (`source_book`, `source_page_book`) —
  qaysi kitob/mock, qaysi bet. Muallif misoli bo'lsa ochiq yozilsin.
- `dedup_key` bilan takrorlanish oldi olinsin — skript qayta ishga
  tushirilsa dublikat yaratmasin.
- Manba savolida xato topsang — uni **jimgina to'g'irlab** qo'yma:
  `tekshiruv.md` da nima va nega o'zgartirilgani yozilsin.
- Misol boshqa mavzuga tegishli ekani aniqlansa — o'sha mavzuning usul
  turiga ko'chir va bazada `update` qil (matematikada
  `tools/materials/kochir.py` shu ishni qiladi).

### 7. Ishni qanday boshlaysan

1. Avval **savol ber** — yuqoridagi A-I bandlarda menda aniq fikr bor
   bo'lishi mumkin. Taxmin qilma, so'ra. Ayniqsa: yaxlitlash qoidasi,
   "Berilgan" bloki, sifat savollar, `circuitikz` masalasi.
2. Keyin `docs/fizika-misol-standarti.md` ni yoz va tasdiqlatib ol.
3. Shundan keyingina kod yoz va misol generatsiya qil.

Har qaror uchun **"nega aynan shunday"** degan javob bo'lsin. Matematikada
nima ishlagani ma'lum — fizikada nima boshqacha bo'lishi kerakligini
asoslab ber.
