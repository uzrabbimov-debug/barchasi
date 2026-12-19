# Mock test generatsiyasi — FIZIKA

> Milliy Sertifikat fizika mock testini bazadan yig'ish, tekshirish va saqlash
> metodikasi. Bu hujjat **ijro qo'llanmasi** — agent shu tartibda ishlaydi.
>
> Skelet `Mocktest-matematika.md` dan olingan. **Umumiy qoidalar** (§2 invariant
> mantiqi, §6 tanlash algoritmi, §10 ekspert sikli, §11 bazaga yozish, §12 fayl
> formati, §13 pipeline, §14-a R1–R15) o'sha hujjatda ta'riflangan va shu yerda
> takrorlanmaydi — faqat **fizikaga xos farqlar** yoziladi.
>
> **Diqqat:** matematika sxemasi bu hujjat tufayli o'zgarmaydi. Ikkala fan
> alohida `build_*.py` konfiguratsiyasiga ega.

---

## 0. ⚠️ Struktura manbai — RASMIY EMAS

**Matematikadan eng katta farq shu.** Matematika uchun rasmiy spetsifikatsiya
PDF i mavjud (`Matematika-Milliy-test-tizimi-spetsifikatsiyasi`). **Fizika uchun
bunday hujjat loyihada YO'Q.**

Quyidagi struktura **11 ta amaldagi fizika mock testidan chiqarib olingan**
(`mavzularboyicha/fizika/Ruziyev Akram Fizika milliy sertifikat/Fizika Mock
testlar/`). Chiqarish ishonchli, chunki:

- Har 11 mockda **1,3-ballik pozitsiyalar aynan bir xil**: 1, 2, 3, 11, 12,
  16, 17, 18, 26, 29 — tasodif emas, qat'iy qolip.
- Ball yig'indisi **aynan 100,0** (10×1,3 + 25×2,2 + 10×3,2) — matematikaning
  rasmiy invarianti bilan **bir xil**.
- Sarlavha ham bir xil uslubda: «Fizika fanidan namunaviy test topshiriqlari».

**Shunga qaramay bu rasmiy hujjat emas.** Rasmiy fizika spetsifikatsiyasi
qo'lga kirsa, §2 va §3 shu bilan solishtirilishi va bu bo'lim yangilanishi
shart. Ayniqsa tekshirish kerak: bo'limlar bo'yicha pozitsiyalar soni
(10/5/10/3/4) va Y-2 blokining mavzusi.

---

## 1. Haqiqat manbalari

| Nima | Yo'l |
|---|---|
| Spetsifikatsiya | **YO'Q** — §0 ga qarang |
| Struktura namunasi | `mavzularboyicha/fizika/Ruziyev Akram .../Fizika Mock testlar/Milliy sertifikat 20.pdf` (jami aynan 100,0) |
| Savol bazasi | `data/ai_ustoz.db` → `question_bank_v2` (subject_id = 4) |
| Mavzular taksonomiyasi | `topics` (subject_id = 4, `section_no` 1–5) |
| Pozitsiya sxemasi | `exam_slots` (subject_id = 4 — §3 bo'yicha seed qilinadi) |

---

## 2. Qat'iy invariantlar

1. **45 ta topshiriq**, **150 daqiqa**.
2. **Jami ball = 100,0** — aynan.
3. Ball taqsimoti (matematikadagi bilan bir xil):
   - Y-1 (1–32): **aynan 10 tasi 1,3 ball**, **aynan 22 tasi 2,2 ball**
   - Y-2 (33–35): 3 × 2,2 = 6,6
   - O (36–45): 10 × (a: 1,5 + b: 1,7 = 3,2) = 32,0
4. **1,3-ballik pozitsiyalar QAT'IY:** 1, 2, 3, 11, 12, 16, 17, 18, 26, 29.
   Matematikadan farqi — u yerda bo'lim ichida o'rin almashishi mumkin edi,
   fizikada esa 11 mockda ham **aynan shu pozitsiyalar**, shuning uchun
   qotirilgan.
5. Har pozitsiya §3 dagi bo'limga tegishli bo'lishi shart.
6. Bitta mockda savol takrorlanmaydi; **`subtopic_id` darajasida ham
   takrorlanmasin** (fizikada `method_type_id` to'ldirilmagan — §5 ga qarang).

---

## 3. Pozitsiya sxemasi (`exam_slots`, subject_id = 4)

| № | Bo'lim | Tur | ball | `section_no` |
|---|---|---|---|---|
| 1–3 | Mexanika | Y-1 | **1,3** | 1 |
| 4–10 | Mexanika | Y-1 | 2,2 | 1 |
| 11–12 | Molekulyar fizika va termodinamika | Y-1 | **1,3** | 2 |
| 13–15 | Molekulyar fizika va termodinamika | Y-1 | 2,2 | 2 |
| 16–18 | Elektr va magnetizm | Y-1 | **1,3** | 3 |
| 19–25 | Elektr va magnetizm | Y-1 | 2,2 | 3 |
| 26 | Optika | Y-1 | **1,3** | 4 |
| 27–28 | Optika | Y-1 | 2,2 | 4 |
| 29 | Kvant, atom va yadro fizikasi | Y-1 | **1,3** | 5 |
| 30–32 | Kvant, atom va yadro fizikasi | Y-1 | 2,2 | 5 |
| 33–35 | Mexanik tebranish va to'lqinlar (moslashtirish) | **Y-2** | 2,2 | 1 |
| 36–38 | Mexanika | **O** | 1,5+1,7 | 1 |
| 39–40 | Molekulyar fizika va termodinamika | **O** | 1,5+1,7 | 2 |
| 41–42 | Elektr va magnetizm | **O** | 1,5+1,7 | 3 |
| 43 | Optika | **O** | 1,5+1,7 | 4 |
| 44–45 | Kvant, atom va yadro fizikasi | **O** | 1,5+1,7 | 5 |

**Bo'limlar bo'yicha jami:** Mexanika 16 · Molekulyar 7 · Elektr 12 ·
Optika 4 · Kvant 6 = **45**.

Y-2 bloki namunada mexanik tebranish/to'lqin mavzusida (manba, davr,
amplituda, to'lqin uzunligi) — `topics` da bu «5. Mexanik tebranishlar va
to'lqinlar», ya'ni `section_no = 1`.

---

## 4. Bo'lim moslashtiruvi

Matematikadan farqli, fizikada moslashtiruv **kerak emas** — ichki
`section_no` (1–5) bevosita bo'limga teng:

| `section_no` | Bo'lim | Ichidagi mavzular (`topics`) |
|---|---|---|
| 1 | Mexanika | Kinematika · Dinamika · Saqlanish qonunlari · Statika va gidro-aerostatika · Mexanik tebranish va to'lqinlar |
| 2 | Molekulyar fizika va termodinamika | MKN asoslari · Ideal gaz qonunlari · Termodinamika · Issiqlik hodisalari · Suyuqlik va qattiq jismlar |
| 3 | Elektr va magnetizm | Elektrostatika · O'zgarmas tok · Turli muhitlarda tok · Magnit maydon · Elektromagnit induksiya · Elektromagnit tebranish |
| 4 | Optika | Fotometriya va geometrik optika · To'lqin optikasi |
| 5 | Kvant, atom va yadro fizikasi | Maxsus nisbiylik · Yorug'likning kvant tabiati · Atom fizikasi · Atom yadrosi |

**Bo'lim ichidagi xilma-xillik:** 10 pozitsiyali bo'limlarda (Mexanika,
Elektr) bitta mavzudan **ikkitadan ko'p** olinmasin — aks holda mock bir
mavzuga qiyshayadi.

---

## 5. Fizikaga xos cheklov: `method_types` to'ldirilmagan

Matematikada `method_types` da `test_kind`, `ball_official`,
`cognitive_level` bor va tanlash algoritmi ularga tayanadi. **Fizikada
bu ustunlar bo'sh** (3 130 qator, hammasi `NULL`).

Oqibatlari:
- **Kognitiv daraja bo'yicha saralash ishlamaydi.** 1,3 → quyi / 2,2 → yuqori
  moslikni avtomatik tekshirib bo'lmaydi.
- **`method_type_id` bo'yicha takrorlanishni bloklash ishonchsiz.**
  Uning o'rniga **`subtopic_id`** ishlatiladi.
- Kognitiv darajani **ekspert agenti qo'lda tekshiradi** (§10.1 C) — bu
  fizikada ayniqsa muhim, chunki avtomatik darvoza yo'q.

Kelajakdagi ish: fizika `method_types` ini matematikadagidek to'ldirish.

---

## 6. Qiyinlik darajalari

Matematikadagi bilan bir xil (`Mocktest-matematika.md` §5):

| Daraja | 1,3-ballik | 2,2-ballik va Y-2 | O (36–45) |
|---|---|---|---|
| **sodda** | `oson` | `oson` (yetmasa `o'rta`) | `oson` |
| **o'rta** | `oson` | `o'rta` | `o'rta` |
| **murakkab** | `o'rta` | `qiyin` | `qiyin` |

**Baza qamrovi (`qc_passed`, kalitli):**

| Bo'lim | MCQ `oson` | (rasmli) | MCQ `o'rta` | OCHIQ `oson` | OCHIQ jami |
|---|---|---|---|---|---|
| Mexanika | 1 968 | 33 | 2 468 | 59 | 250 |
| Molekulyar/termo | 575 | 3 | 640 | 130 | 357 |
| Elektr/magnetizm | 1 119 | 9 | 1 125 | 25 | 133 |
| Optika | 336 | 1 | 394 | **7** | 52 |
| Kvant/atom/yadro | 419 | 0 | 346 | **8** | 71 |

Y-1 uchun qamrov mo'l. **Tor joylar:** Optika ochiq (7 ta, 1 kerak) va
Kvant ochiq (8 ta, 2 kerak) — `sodda` darajada zaxira deyarli yo'q, shuning
uchun bu ikki bo'limda `o'rta` ga tushishga ruxsat beriladi.

---

## 7. Chizmalar

Fizikada chizma **matematikadagidan ham kamroq**: `oson` bandda jami 46 ta
(Mexanika 33, Elektr 9, Molekulyar 3, Optika 1, Kvant 0).

Namunada chizmaga tayanadigan savollar ko'p (grafik, zanjir sxemasi, linza,
maydon yo'nalishi). Shuning uchun:

- Chizmali savol **afzal**, lekin majburiy emas.
- **R2 (Mocktest-matematika.md §14-a) fizikaga ham to'liq tegishli:** manba
  skrinshoti qirqilmasa, A–D variantlari ochiq topshiriqda javobni fosh qiladi.
- Chizmasiz yechilmaydigan savol chizmasiz olinmaydi — shart to'liq bo'lishi
  kerak (R2 tekshiruvi).

---

## 8. Y-2 (33–35) — MCQ dan yasaladi

Bazada Y-2 savollari **yo'q** (matematikadagi kabi). `Mocktest-matematika.md`
§8 qoidasi qo'llaniladi: bitta jismdan/hodisadan uchta kattalik.

Fizikada tabiiy kontekst — **mexanik tebranish yoki to'lqin** (namunadagi
kabi: manba davri, amplituda, yarim to'lqin uzunligi). Bitta tebranish
manbai berilib, undan davr / chastota / to'lqin uzunligi / amplituda kabi
uchta kattalik so'raladi.

A–F hovuzi: 3 to'g'ri javob + 3 chalg'ituvchi, **birliklar aralashmasin**
(s, Hz, cm, m — har biri o'z kattaligiga mos bo'lsin, aks holda javob
birlikdan taxmin qilinadi).

---

## 9. O (36–45) — BAZADAN OLINADI (matematikadan asosiy farq)

**Matematikada baza 100% MCQ edi va O topshiriqlari MCQ dan yasalardi.
Fizikada bunday emas** — bazada `answer_kind = 'ochiq'` bo'lgan **1 111 ta**
haqiqiy ochiq savol bor, ular allaqachon a) va b) bandlariga bo'lingan.

Kalit formati: `a) 10 m/s; b) 120 m` — bitta matn maydonida, `;` bilan
ajratilgan.

**Qoida:**
1. Slot bo'limidan `answer_kind='ochiq'`, `status='qc_passed'` savol olinadi.
2. `latex_body` ichida `a)` va `b)` bandlari **allaqachon bor** — ajratib
   olinadi, yasalmaydi.
3. `answer_key` dan a) va b) javoblari `;` bo'yicha ajratiladi.
4. Ikkala band ham **sonli javob** talab qilishi tekshiriladi (R7).
5. b) band a) dan qiyinroq ekani tekshiriladi (R7).

**Agar bo'limda mos ochiq savol topilmasa** (Optika/Kvant tor) — avval
`o'rta` bandiga tushiladi; u ham yetmasa, o'sha bo'limdagi ko'p bosqichli
MCQ dan `Mocktest-matematika.md` §9 bo'yicha yasaladi va bu **hisobotda
aniq belgilanadi**.

---

## 10–13. Ekspert sikli, bazaga yozish, chiqish fayllari, pipeline

`Mocktest-matematika.md` §10–§13 bilan **bir xil**. Farqlar:

- **§10.1 C (kognitiv daraja):** fizikada avtomatik tekshiruv yo'q (§5),
  shuning uchun ekspert bu bandni **alohida diqqat bilan** ko'radi.
- **§10.1 B ga qo'shimcha — fizikaga xos:**
  - [ ] **Birliklar** to'g'rimi va SI ga keltirilganmi (m/s, N, Pa, J, W, C, V, Ω, T, Hz)
  - [ ] Savolda birlik **so'ralganmi** (namunada `(m)`, `(kN)`, `(m/s)` qavsda)
  - [ ] Berilgan doimiylar yetarlimi ($g$, $c$, $h$, $k$, $N_A$, $\varepsilon_0$)
  - [ ] Son javob **fizikaviy ma'noga egami** (manfiy massa, yorug'likdan tez harakat yo'q)
  - [ ] Daraja ko'rsatkichlari buzilmaganmi (`10-27` emas, `10^{-27}`)
- **§11 bazaga yozish:** `mock_tests.subject_id = 4`.
- **§12 chiqish:** papka `mocktestlar/fizika/<slug>/`, sarlavha
  «Fizika fanidan namunaviy test topshiriqlari».

---

## 13-a. Fizikadan chiqqan qattiq qoidalar (F1–F6)

> `Mocktest-matematika.md` §14-a dagi R1–R15 fizikaga ham to'liq tegishli.
> Quyidagilar fizikaga XOS, MS-F-01 ni yig'ish paytida topilgan.

**F1. Chizmani QIRQMANG — MANBADAN QAYTA RENDERLANG.** Matematikada
«eng baland band» evristikasi ishlaydi; fizikada esa chizmalar past va keng
(strobolyar tasvir, zanjir sxemasi), javob variantlari qatori esa baland —
evristika **variantlar qatorini** tanlab qo'yadi va javobni fosh qiladi.
Yechim: `latex_body` dagi `\shakl{...}` ichini ajratib olib,
`tools/qbank/render.py` ning `render_question(..., subject_code="physics")`
funksiyasi bilan qayta renderlash. Natijada rasmda matn ham, variantlar ham
bo'lmaydi. Skript: `tools/mocktest/render_fig_fizika.py`.

**F2. `\shakl{...}` ichma-ich qavsli makro.** Oddiy regex bilan olib
tashlab bo'lmaydi — qavs hisoblagichi kerak (`strip_macro`).

**F3. Yechim matni IKKI XIL formatda.** Bir qismi LaTeX (`\dfrac{}{}`),
bir qismi oddiy matn (`m/s^2`, `F_{A}`). Matn bo'lagida `^` va `_`
matematik muhitdan tashqarida turadi va xelatex `! Missing $ inserted`
bilan yiqiladi. Ular **har doim** `$^{...}$` ga o'raladi — bo'lakda LaTeX
buyrug'i bor-yo'qligidan qat'i nazar (`^{\circ}` ikkala holda ham to'g'ri).

**F4. Bazada HAQIQIY `\n` belgilar ketma-ketligi bor.** Qator uzilishi
emas, ikkita belgi. LaTeX uni `\nQarshiliksiz` kabi noma'lum buyruq deb
o'qiydi; markdown da ham literal chiqadi. Chiqarishdan oldin almashtiriladi.

**F5. `method_types` to'ldirilmagani natijasi — kognitiv nomuvofiqlik.**
Avtomatik darvoza yo'q, shuning uchun bazadan «2,2 ballik slotga» sof
ta'rif eslash savollari tushib qoladi. MS-F-01 da ekspert 6 tasini topdi
(9, 23, 24, 25, 27, 28). **Ekspertdan bu bandni alohida so'rash shart.**

**F7. Tuzatishning o'zi regressiya keltirishi mumkin.** F4 dagi
`\n` almashtirishi sodda `replace()` bilan yozilganda `\noindent`
buyrug'ini parchalab, **15 ta savol matniga yetim `oindent` so'zini**
qo'shib qo'ydi — va u PDF ga chop etildi. LaTeX shikoyat qilmaydi, sahifa
chiroyli chiqadi, faqat matn ma'nosiz.
**Qoida:** `\n` bilan boshlanadigan haqiqiy LaTeX buyruqlari
(`\noindent`, `\newline`, `\nu`, `\neq`, `\not`, `\nabla`, …) istisno
ro'yxati bilan himoyalanadi. **Har tuzatishdan keyin ekspertga qayta
yuborilishi shart** — tuzatish yangi nuqson tug'maganini tekshirish uchun.

**F8. Slot almashtirishda tuzatishlar SAVOL bilan ko'chadi, slot bilan
emas.** `STEM_FIX`/`OPT_FIX`/`SOL_FIX` slot raqamiga kalitlangan; ikki
slotni almashtirsangiz, ularning tuzatishlari ham almashishi shart —
aks holda shart bir savolniki, tuzatish boshqasiniki bo'lib qoladi.

**F6. Savol almashtirilganda YECHIM TANASI eskisi bo'lib qoladi.**
`OPEN_FIX` savol matnini va javob satrini yangilaydi, lekin yechim bazadagi
`answer_explanation` dan olinadi — savol ID si ham yangilanmasa, o'quvchi
butunlay boshqa masalaning yechimini o'qiydi. Render xatosi bermaydi, ko'z
bilan ham sezilmaydi.
**Darvoza:** har bir ochiq topshiriq javobidagi SONLAR yechim matnida ham
uchrashi dasturiy tekshiriladi (`build_fizika.py`, «javob↔yechim mos emas»).

---

**F9. Bazada BESHTA variantli (A–E) savollar bor.** Rasmiy format aniq
to'rttani talab qiladi, lekin `question_bank_v2` da `options_json` da beshta
kalit bo'lgan yozuvlar uchraydi va ular `answer_key='E'` bilan keladi
(masalan `id=33673`, MS-F-02 ning 6-sloti). Eski tekshiruv faqat A–D
mavjudligini so'rardi — beshinchisi jimgina o'tib ketardi va javoblar
jadvalida «E» paydo bo'ldi. Tanlovchida shart **`len(options) != 4` ->
rad et**, `all(k in o for k in "ABCD")` yetarli emas.

**F10. Murakkab darajada javob taqsimoti o'z-o'zidan buziladi.** `qiyin`
savollar bazaga to'plangan tartibda kalitlari bir tomonga qiyshaygan
bo'ladi. MS-F-02 da tanlovdan keyin A=9 B=5 C=8 D=10 chiqdi va 14–16
pozitsiyalarda uchta ketma-ket «A» bor edi. `muvozanat.py` ni **har bir
darajada qayta ishga tushirish** kerak — sodda daraja uchun hisoblangan
`PERM` murakkabga yaramaydi.

**F11. Savol almashtirilganda subtopik to'qnashuvi YANGIDAN tekshirilsin.**
MS-F-02 da 6-slot almashtirilgach, yangi savol (`id=23960`, subtopik 253)
36-slotdagi ochiq topshiriq bilan bir subtopikka tushib qoldi — bu
tanlovchining dedup mexanizmidan tashqarida sodir bo'ladi, chunki
almashtirish QO'LDA qilinadi. Almashtirishdan keyin butun 45 lik
ro'yxat bo'yicha subtopik takrorini qayta sanash shart.

## 14. Ma'lum cheklovlar

1. **Rasmiy spetsifikatsiya yo'q** (§0) — struktura chiqarib olingan.
2. **`method_types` to'ldirilmagan** (§5) — kognitiv darvoza yo'q.
3. **Chizmalar juda kam** (§7) — Kvant bo'limida `oson` bandda umuman yo'q.
4. **Optika va Kvant ochiq savollari tor** (7 va 8 ta) — bir necha mock
   yasalgandan keyin takrorlanish boshlanadi.
5. 1 985 ta fizika savoli `needs_human` holatida — tanlanmaydi.

---

**F12. PERM IKKI joyda emas, BITTA manbada turishi kerak.** Javob
taqsimotini muvozanatlovchi almashtirish `.tex` quruvchisida qo'llanib,
variant/yechim generatorida qo'llanmasa, ikkala fayl bir-biriga ZID
kalit beradi. MS-F-01 da aynan shu bo'lgan: PDF javoblar jadvali
1, 2, 4, 6, 12-topshiriqlar uchun A/B/D/B derdi, `-yechim.md` esa
to'rttasida C. Ikkala fayl ham xatosiz render bo'ladi, log toza,
sahifalar joyida — nuqsonni faqat `tools/mocktest/kalit_mosligi.py`
darvozasi ushlaydi. Qoida: PERM konfiguratsiyada saqlansin va HAR IKKI
generator o'shandan o'qisin; har build dan keyin `kalit_mosligi.py`
ishga tushirilsin.

**F13. PERM ni IKKI marta qo'llash — jimgina yiqiluvchi xato.**
`build_tex_*.py` variantlarni `bm.opts_of()` dan oladi va so'ng o'zining
`perm_apply()` sini yuritadi. Agar `opts_of` ning O'ZI ham PERM ni
qo'llasa, variantlar joyiga QAYTIB keladi, kalit esa bir marta
almashgan bo'lib qoladi — PDF noto'g'ri javobga ishora qiladi.
Qoida: PERM ni faqat BITTA bosqichda qo'llang. Markdown chiqishi uchun
alohida `opts_perm()` bo'lsin, `opts_of()` esa PERM'siz qolsin.

**F14. Harflar mos kelishi YETARLI EMAS — MATNNI solishtiring.**
PERM kalit harfiga qo'llanib, variantlar ro'yxatiga qo'llanmasa,
`.tex` va `.md` da harflar BIR XIL qoladi (darvoza «0 ZID» beradi),
lekin shu harf ostidagi JAVOB har xil bo'ladi. MS-M-02 da bu 9 ta
topshiriqda sodir bo'lgan: PDF «29) B = 2√3», variant fayli
«29) B = √3». `kalit_mosligi.py` endi kalit ostidagi variant MATNINI
ham solishtiradi.

**F15. Yechim PROZASIDAGI javob harfi ham tekshirilsin.**
Sarlavha to'g'ri permutatsiya qilinib, yechim tanasi bazadagi ESKI
harfni aytishda davom etishi mumkin («… = 80 sm. Javob A.» — sarlavha
esa B). O'quvchi hisobni to'g'ri qilib, harfni noto'g'ri belgilaydi.
Darvoza: `tools/mocktest/yechim_harfi.py`. Naqshlar TOR bo'lsin —
«diagonal K -> C» zanjir tuguni javob harfi emas.

**F16. Bir tuzatish uchta faylni yangilashi kerak.** Shart yoki javob
o'zgarganda `.tex`, `-variant.md` va `-yechim.md` — uchalasi ham qayta
quriladi. 45-topshiriqning javobi sonli qilinganda arifmetika xatosi
uchala faylga bir vaqtda tarqaldi; ekspert uni faqat MUSTAQIL qayta
yechish orqali topdi, hech qanday darvoza ushlamadi.

**F17. `OPT_TEXT` kabi «faqat .tex uchun» qatlamlar yaratmang.**
MS-F-01 da variantlardan ortiqcha birlikni olib tashlovchi `OPT_TEXT`
faqat `build_tex_fizika.py` da yashardi. Natijada PDF da «$\pi/2$»,
yechim faylida «$\pi/2$ rad/s» — bir xil qiymat, ikki xil yozuv.
Har qanday matn tuzatishi KONFIGURATSIYADA tursin.

**F18. Bitta tuzatish — TO'RT artefakt.** Har bir mock to'rt faylda
yashaydi: `.tex`, `.pdf`, `-variant.md`, `-yechim.md` (ustiga rasmlar).
Yetti tekshiruv aylanishining beshtasida asosiy nuqson bir xil bo'ldi:
tuzatish bittasiga tegib, qolganiga tarqalmadi. Sabablari navbat bilan:
markdown quruvchisi JSON «suratdan» o'qirdi va surat eskirgan edi;
PERM ikki faylda nusxalangan edi; `OPT_TEXT` faqat `.tex` quruvchisida
yashardi; rasm quvuri boshqa mockka qattiq bog'langan edi.

Qoida: har qanday tuzatish KONFIGURATSIYA MODULIDA tursin, barcha
quruvchi o'shandan o'qisin, va har tuzatishdan keyin TO'RTALA artefakt
qayta qurilib, `kalit_mosligi.py` + `yechim_harfi.py` + `baza_kaliti.py`
darvozalari yuritilsin.

**F19. Bazaga saqlangan kalit ham tekshirilsin.** `mock_test_items`
ga PERM'GACHA bo'lgan manba kaliti yozilishi mumkin. Baza «haqiqat
manbai» sifatida ishlatilgani uchun bu eng xavfli nuqson: bosilgan
varaqada javob «A», bazada esa «C». MS-F-01 da 4 pozitsiyada aynan
shunday bo'lgan (mock PERM joriy qilinishidan oldin saqlangan).
Darvoza: `tools/mocktest/baza_kaliti.py`.

**F20. Rasm topilmasa, manba skrinshotiga QAYTMANG.** Manba
skrinshotida savol matni ham, A-D variantlari ham ko'rinadi. Ochiq
topshiriqda bu to'g'ri javobni talabaga OCHIQ ko'rsatadi — MS-M-02
ning 39, 41, 42, 43, 45-topshiriqlarida javob rasm ichida turgan edi.
Endi quruvchi rasm yo'q bo'lsa TO'XTAYDI. Chizmalar `.tex` dagi TikZ
manbasidan, FIG_PATCH tuzatishlari bilan renderlanadi — shunda
markdown dagi rasm PDF dagi chizma bilan aynan bir xil bo'ladi
(`render_fig_matematika.py`, `render_fig_fizika.py`).

## 15. O'zgarishlar

| Sana | O'zgarish |
|---|---|
| 2026-08-26 | Birinchi versiya. Struktura 11 ta amaldagi mockdan chiqarildi (1,3-ballik pozitsiyalar 11 tasida ham aynan bir xil). Baza qamrovi tekshirildi: bazada 1 111 ta haqiqiy ochiq savol bor — matematikadan farqli, O topshiriqlari yasalmaydi. |
| 2026-08-26 | **MS-F-01 «Tayanch» TUGADI** (`mock_id=2`). `exam_slots` (subject_id=4) seed qilindi. Ekspert sikli **4 aylanish**: 19/24/2 → 29/16/0 → 28/17/0 → **45 OK / 0 / 0**. Jami 10 ta savol almashtirildi, 57 ta tuzatish. §13-a (F1–F8) qo'shildi. To'rtta darvoza xatosi tuzatildi: «takroriy subtopik» Y-2 manbasini hisobga olmasdi; PDF quruvchisi xelatex to'xtaganda ham «OK» berardi; javob↔yechim mosligi tekshirilmasdi (keyin Y-1 ga ham kengaytirildi); darvoza Unicode yuqori indeksni soxta ijobiy deb bayroq qilardi. |
| 2026-08-27 | **MS-F-02 «Zirva»** (murakkab). Tanlovchi `select_fizika.py` daraja parametri bilan ishlaydi. Uchta nuqson tuzatildi: beshta variantli savol (F9), yo'qolgan `‟` glifi, javob taqsimoti 9/5/8/10 -> 8/8/8/8 (F10). 6- va 36-slotlar subtopik to'qnashuvi uchun almashtirildi (F11). §13-a ga F9–F11 qo'shildi. |
| 2026-08-27 | **MS-F-02 «Zirva» TUGADI**. Ekspert sikli **7 aylanish**. Uchta yangi darvoza yozildi: `kalit_mosligi.py` (kalit ostidagi javob MATNI), `yechim_harfi.py` (yechim prozasidagi harf), `baza_kaliti.py` (bazadagi kalit). Uchalasi ham render xatosi BERMAYDIGAN nuqsonlarni ushlaydi. Qoidalar: F18–F20. |
