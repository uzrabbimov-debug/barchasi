# Brainstorm: Premium sotuv sahifasi — 4 oynali landing

**Sana**: 2026-08-04
**Turi**: Loyihaga oid

---

## Mavzu

Milliy sertifikat onlayn kursini sotish uchun **bitta sahifali** premium sayt.
Tepadan pastga siljiydigan **4 ta oyna**; har oynada mutaxassis (ustoz) rasmi
fonda, lekin ko'rinish har safar boshqacha. Har oyna o'quvchida sotib olishga
undaydigan emotsiya uyg'otishi kerak. «Obuna bo'lish» bosilganda foydalanuvchi
**faqat telefon raqamini** kiritadi → raqam bazaga saqlanadi → Telegram botga
yo'naltiriladi.

**Auditoriya:** milliy sertifikatga onlayn tayyorlanmoqchi bo'lgan
**abituriyentlar va o'qituvchilar**.

---

## Kontekst — loyihada allaqachon mavjud

Bu ishning katta qismi yozilgan ekan. Faqat frontend qoladi.

| Komponent | Holati | Joyi |
|---|---|---|
| Telefon qabul qilish + bazaga yozish | ✅ tayyor | `webapp/leads.py` → `POST /api/lead` |
| Telefon validatsiyasi `+998XXXXXXXXX` | ✅ tayyor | `PHONE_RE` |
| UTM (`source/medium/campaign/content`), `variant`, `fbclid` | ✅ tayyor | `Lead` modeli |
| IP bo'yicha rate-limit (5/soat) | ✅ tayyor | `RATE_LIMIT_PER_HOUR` |
| Adminlarga darrov Telegram xabari | ✅ tayyor | `_notify_admin()` |
| Lead statusi (`new/joined/attended/paid`) va `tg_user_id` | ✅ tayyor | `Lead` modeli |
| Brend ranglari, logotip, ohang | ✅ tayyor | `brand/BRAND.md` |
| GPT rasm promtlari uslubi va o'lchamlari | ✅ namuna bor | `brand/BREND_RASM_PROMTLAR.md` |
| Mavjud landing sahifalari | ✅ bor | `landing/index.html`, `kurs.html`, `rahmat.html` |
| **4 oynali premium sahifa** | ❌ yoziladi | `landing/premium.html` (yangi) |

**Brend palitrasi:** indigo `#5145E5` · teal `#06B6D4` · oltin `#FBBF24` ·
navy `#1E1B4B` · och kulrang `#64748B`.

---

## Ko'rib chiqilgan asosiy savollar

- 4 oynaning emotsional yo'li qanday bo'lsin?
- «Rakurs o'zgaradi» g'oyasi texnik jihatdan amalga oshadimi?
- To'liq ekranli foto fon premium ko'rinadimi?
- Telefon formasi qayerda tursin?
- Reklamada qaysi raqamlarni aytish **rost** bo'ladi?

---

## ⚠️ Ikki xavf va ularning yechimi

### Xavf 1 — «rakurs o'zgaradi» aynan yuzni buzadi

`BREND_RASM_PROMTLAR.md` da har promtda **«do NOT change his identity»** deb
yozilgan. Lekin yuzni 30–45° burish uchun model yuzning **ko'rinmagan
tomonini o'ylab topishi** kerak — natijada boshqa odam chiqadi. Ya'ni
«rakursni o'zgartir» va «yuzni o'zgartirma» — bir-biriga zid buyruqlar.

**Yechim:** GPT dan **burishni so'ramaymiz**. Uning o'rniga har oynada
o'zgaradi:

| O'zgaradigan narsa | 1-oyna | 2-oyna | 3-oyna | 4-oyna |
|---|---|---|---|---|
| **Kadr** | to'liq bo'y, uzoqdan | ko'krakdan yuqori | yelka orqasidan siluet | yaqin plan, yuzga |
| **Yorug'lik** | qorong'i, bitta yon nur | yumshoq, tekis | orqadan kontur nur | iliq, to'g'ri |
| **Fon** | qorong'i sinf, chuqurlik | toza gradient | doska, xira formulalar | fokusdan chiqqan indigo |
| **Yuz holati** | **asl fotodagidek** | **asl fotodagidek** | ko'rinmaydi | **asl fotodagidek** |

Bu «har safar boshqacha ko'rinish» hissini beradi, lekin yuz bir xil qoladi.
Haqiqiy burilish kerak bo'lsa — **ustozni 4 rakursda suratga olish** kerak,
generatsiya bilan emas.

### Xavf 2 — 4 ta to'liq ekranli foto «shablon» ko'rinadi

To'liq ekranni egallagan foto ustiga matn — eng ko'p uchraydigan landing
shabloni. Premium saytlar buni teskari qiladi: foto **yarim ekranda**, matn
toza fonda. Sababi — matn o'qilishi kerak, foto esa matnni yeydi. Ustiga-ustak
4 ta katta foto mobil internetda sekin yuklanadi (foydalanuvchilarning aksari
telefonda).

**Yechim:** fotoning **roli** har oynada o'zgaradi (yuqoridagi jadval):
to'liq fon → yarim ekran → siluet → yaqin plan. Shunda ritm paydo bo'ladi va
matn ham o'qiladi.

---

## Qabul qilingan qarorlar

| Savol | Qaror |
|---|---|
| Emotsional yo'l | **Og'riq → Ishonch → Isbot → Qaror** |
| Telefon formasi | **4-oynada + pastda doim turadigan yopishgan tugma** |
| Ustoz fotosi | **Bitta yaxshi foto bor** → undan 4 variant generatsiya qilinadi |

---

## Reklamada aytiladigan raqamlar — bazadan tekshirilgan

Bu jadval **majburiy**: sotuv matni faqat shu ustundagi rost da'volardan
tuziladi.

| Da'vo | Holati | Manba |
|---|---|---|
| **20 570** savol | ✅ rost | `count(question_bank_v2)` |
| **17 ta** kitobdan yig'ilgan | ✅ rost | `count(DISTINCT source_pdf)` |
| **97 mavzu**, **1 654 yechim usuli** bo'yicha tasniflangan | ✅ rost | `DISTINCT topic_id / method_type_id` |
| Har savol **mustaqil qayta yechilgan** | ✅ rost | jarayonning o'zi shunday |
| **9 095** savol kitob javob kaliti bilan solishtirilgan | ✅ rost (44%) | key_scopes JOIN |
| **32** savolda **kitobning javob kaliti xato** ekani aniqlangan | ✅ rost | `qc_notes` |
| **469** savolda manba/bosma nuqsoni qayd etilgan | ✅ rost | `qc_notes` |
| Har savolning **tayyor rasmi** bor | ✅ rost | `image_path` — 20 570/20 570 |

### ❌ Aytib bo'lmaydigan da'volar

- «**Har biri** kalit bilan tekshirilgan» — faqat **44%**. Yolg'on bo'lardi.
- «100% xatosiz» — 2 103 savol (10%) hali `needs_human` holatida.
- Natija kafolati («X ball olasiz») — hech qanday asos yo'q.

### Eng kuchli dalil — kutilmagan joyda

Hamma «bizda 20 000 savol bor» deydi; bu hech kimni ishontirmaydi.
**«Biz kitoblardagi 32 ta xato javobni topdik»** — buni hech kim ayta olmaydi,
chunki buning uchun har savolni **haqiqatan yechib chiqish** kerak.

Bitta gapda butun sifat va'dasini isbotlaydi:

> Kitobda javob **B** deb yozilgan. Biz yechdik — **D** chiqdi. Tekshirdik:
> qo'shni ikki savol ham shu formula bilan yechiladi va ularning javobi
> to'g'ri. Demak xato kitobda. Shunday **32 ta**.

Ota-ona o'qib chiqaradigan xulosa: *bular savollarni ko'chirib olmagan,
yechib chiqqan.*

---

## 4 OYNA — to'liq loyiha

Har oyna: **matn** · **vizual** · **harakat** · **emotsional vazifa**.

### OYNA 1 — OG'RIQ

**Vazifa:** tanish qo'rquvni uyg'otish. Sotmaydi, faqat *«bu men haqimda»*
dedirtiradi.

**Vizual:** ustoz **to'liq bo'yda, uzoqdan**, qorong'i sinfda, bitta yon nur.
Foto to'liq ekran, ustidan navy → shaffof gradient (matn o'qilishi uchun).

**Matn:**
> ### Milliy sertifikatgacha sanoqli oy qoldi.
>
> Sen har kuni masala yechyapsan.
> Lekin **qaysi mavzuda qanchalik zaif ekaningni** biladigan
> birorta raqam bormi?

**Harakat:** matn pastdan sekin ko'tariladi (400 ms, `ease-out`), foto juda
sekin kattaradi (Ken Burns, 20 s). Pastda — tushishga ishora (pulsli strelka).

---

### OYNA 2 — ISHONCH

**Vazifa:** og'riqdan keyin odam paydo bo'ladi. Brend emas, **odam**.

**Vizual:** ustoz **ko'krakdan yuqori**, ekranning **o'ng yarmida**, yumshoq
tekis yorug'lik. Chap yarim — toza oq fon, matn shu yerda. Bu oynada foto
matnga xalaqit qilmaydi.

**Matn:**
> ### Men bu savollarni o'zim yechib chiqqanman.
>
> 17 ta kitob. Har bir masala — qo'lda emas, **mustaqil tekshiruv bilan**.
> Javobi shubhali bo'lgani chetga qo'yildi.
>
> Chunki noto'g'ri javob bilan mashq qilish —
> mashq qilmaslikdan **yomonroq**.

**Harakat:** foto o'ngdan siljib kiradi (600 ms), matn keyin bandma-band
paydo bo'ladi (har biri 120 ms kechikish bilan).

---

### OYNA 3 — ISBOT

**Vazifa:** hissiyotdan raqamga o'tish. Bu oyna **ota-ona uchun**.

**Vizual:** ustoz **yelka orqasidan siluet**, doskaga qarab turibdi; doskada
xira formulalar. Foto qorong'i va orqada — oldinda **raqamlar**.

**Matn:**
> ### Raqamlar
>
> | | |
> |---|---|
> | **20 570** | tayyor savol |
> | **97** | mavzu, **1 654** yechim usuli |
> | **9 095** | savol kitob javob kaliti bilan solishtirilgan |
> | **32** | joyda **kitobning o'zi xato** ekani aniqlandi |
>
> Oxirgi qatorni diqqat bilan o'qing.
> Kitobdagi xatoni topish uchun savolni **yechib chiqish** kerak.
> Ko'chirib olgan odam buni topa olmaydi.

**Harakat:** raqamlar 0 dan sanaladi (1,2 s), ekranga kirganda bir marta.
`32` qatori boshqalardan **keyin** va oltin rangda (`#FBBF24`) chiqadi.

---

### OYNA 4 — QAROR

**Vazifa:** qarorni **kichik** qilib ko'rsatish. «Kurs sotib ol» emas —
«bitta raqam qoldir».

**Vizual:** ustoz **yaqin plan**, to'g'ri kameraga qaraydi, iliq yorug'lik.
Foto pastki yarimda, yuqorida — forma.

**Matn:**
> ### Bugun boshlaymizmi?
>
> Raqamingizni qoldiring — Telegramda kursning ichini
> **o'zingiz ko'rasiz**. Hozircha hech narsa to'lanmaydi.
>
> `[ +998 __ ___ __ __ ]`  **[ Boshlash ]**
>
> <small>Raqamingiz faqat siz bilan bog'lanish uchun ishlatiladi.
> Uchinchi shaxsga berilmaydi.</small>

**Harakat:** forma maydoni fokusga olinganda indigo halqa; yuborilgach tugma
«✓ Qabul qilindi» ga aylanadi va **1,2 s dan keyin** Telegram botga
yo'naltiriladi (darrov emas — foydalanuvchi tasdiqni ko'rishi kerak).

---

### Yopishgan tugma (barcha oynalarda)

Ekran pastida doim: **«Obuna bo'lish»** — bosilganda 4-oynaga silliq
siljiydi va forma maydoni avtomatik fokusga olinadi.
1-oynada ko'rinmaydi (2-oynadan boshlab chiqadi) — birinchi taassurot
toza qolsin.

---

## GPT PROMTLARI — 4 ta fon rasmi

**Ishlatish:** GPT ga **ustoz fotosini + quyidagi promtni** yuboring.
Konvensiya `brand/BREND_RASM_PROMTLAR.md` dagidek.

**O'lchamlar:** GPT image faqat 1024×1024, 1024×1536 (tik), 1536×1024 (yotiq)
chiqaradi. Sayt uchun:
- **mobil** (asosiy trafik) → **1024×1536** tik
- **desktop** → **1536×1024** yotiq

Ya'ni har oyna uchun **ikki marta** generatsiya qilinadi (tik + yotiq).
Promtning oxirgi qatorida o'lchamni almashtiring.

> ⚠️ **Hammasida umumiy qoida:** yuzni burmang, yoshini, teri rangini,
> yuz tuzilishini o'zgartirmang. Kadr, yorug'lik va fon o'zgaradi — **yuz emas**.

---

### PROMT 1 — Oyna 1 (og'riq): uzoqdan, qorong'i

```
Edit the attached photo of the math teacher into a cinematic full-body
environmental portrait for a premium landing page hero.

CRITICAL: Keep his face exactly as in the source photo — same identity, same
features, same age, same skin tone, same head angle and gaze direction. Do NOT
rotate, re-pose, or re-render his face. Only the framing, lighting and
background may change.

- Framing: full body, shot from a distance, subject small in frame and placed
  on the RIGHT third; large empty space on the left for text
- Setting: a dark, empty classroom at night — rows of desks fading into shadow
- Lighting: single cool side light from the left, deep shadows, moody and quiet
- Mood: solitude, the weight of an approaching exam — serious, not sad
- Color grade: deep navy (#1E1B4B) shadows, subtle indigo (#5145E5) rim light
- Background must stay dark and low-detail so white text remains readable
- Photorealistic, cinematic depth of field, film grain very subtle
- No text, no logos, no watermarks, no borders
- Output 1024x1536
```

---

### PROMT 2 — Oyna 2 (ishonch): ko'krakdan, yumshoq

```
Edit the attached photo of the math teacher into a warm, trustworthy
half-body portrait for a premium landing page.

CRITICAL: Keep his face exactly as in the source photo — same identity, same
features, same age, same skin tone, same head angle and gaze direction. Do NOT
rotate or re-pose his face. Only framing, lighting and background may change.

- Framing: chest-up, subject on the RIGHT HALF of the frame, looking toward
  the camera; the LEFT HALF must be clean and nearly empty for text
- Lighting: soft, even, flattering key light — like a bright studio or a
  window on an overcast day; no harsh shadows on the face
- Background: smooth, very softly blurred gradient from light indigo (#5145E5)
  to teal (#06B6D4), extremely low detail, no objects
- Mood: calm competence and warmth — a teacher you would trust with your child
- Photorealistic, clean professional retouch, natural skin texture kept
- No text, no logos, no watermarks, no borders
- Output 1024x1536
```

---

### PROMT 3 — Oyna 3 (isbot): siluet, orqadan

```
Edit the attached photo of the math teacher into a back-view silhouette
scene for a premium landing page — the face is NOT visible in this one.

- Framing: the teacher seen from BEHIND, over-the-shoulder, standing and
  facing a large blackboard; he occupies the lower-left of the frame
- The blackboard fills the background, covered in faint, out-of-focus
  handwritten mathematics — equations, integrals, geometry sketches
- Lighting: strong rim/contour light outlining his shoulders and head from
  the front-right, so he reads as a dark silhouette against the board
- The whole image must be DARK and LOW CONTRAST in the centre and upper area,
  because large bright numbers will be overlaid there
- Color grade: near-black navy (#1E1B4B), faint indigo glow, a hint of gold
  (#FBBF24) on the rim light only
- Photorealistic, cinematic, shallow depth of field
- No readable text on the blackboard — the writing must stay illegible and
  out of focus. No logos, no watermarks, no borders
- Output 1024x1536
```

*Izoh: bu yagona oyna, unda yuz ko'rinmaydi — shuning uchun identity xavfi ham
yo'q. Aynan shu sababli u eng erkin generatsiya qilinadigan kadr.*

---

### PROMT 4 — Oyna 4 (qaror): yaqin plan, iliq

```
Edit the attached photo of the math teacher into a warm, direct close-up
portrait for the final call-to-action panel of a premium landing page.

CRITICAL: Keep his face exactly as in the source photo — same identity, same
features, same age, same skin tone, same head angle and gaze direction. Do NOT
rotate or re-pose his face. Only framing, lighting and background may change.

- Framing: close-up, head and shoulders, subject centred but positioned in the
  LOWER HALF of the frame; the UPPER HALF must be clean and uncluttered
  because a form will be placed there
- Expression: keep his natural expression; warm and open, welcoming
- Lighting: warm, soft, frontal key light with a gentle gold (#FBBF24) tint —
  like late afternoon light; inviting rather than dramatic
- Background: heavily blurred, out-of-focus indigo (#5145E5) to teal (#06B6D4)
  bokeh; no recognisable objects
- Mood: encouragement, an open door, the moment before a decision
- Photorealistic, natural skin texture kept, no plastic retouching
- No text, no logos, no watermarks, no borders
- Output 1024x1536
```

---

### Desktop varianti

Har to'rt promtni **qayta yuboring**, faqat oxirgi ikki qatorni almashtiring:

```
- Landscape composition: keep the subject in the right third, leave the left
  two thirds open for text
- Output 1536x1024
```

---

### Generatsiyadan keyin — majburiy tekshiruv

1. **To'rt rasmni yonma-yon qo'ying.** Bir odam ko'rinyaptimi? Agar birortasida
   yuz «boshqacha» tuyulsa — o'sha rasm **qayta generatsiya qilinadi**.
   Bu eng ko'p uchraydigan nuqson.
2. Har rasmga **oq matn qo'yib ko'ring**. O'qilmasa — fon juda yorug' yoki
   juda tirband, promtga `darker`, `lower detail` qo'shing.
3. **Fayl hajmi**: har rasm WebP da **200 KB dan oshmasin** (mobil trafik).
   `cwebp -q 80` yetarli.

---

## Texnik reja

### Fayllar

```
landing/premium.html          ← yangi, bitta fayl (HTML+CSS+JS ichida)
landing/img/ustoz-1-tik.webp  ← 1024×1536
landing/img/ustoz-1-yotiq.webp← 1536×1024
… 2, 3, 4 …
```

Mavjud `landing/index.html` **tegilmaydi** — yangi sahifa alohida turadi,
A/B test qilish mumkin bo'ladi (`variant` maydoni allaqachon `Lead` da bor).

### Backend — o'zgarish YO'Q

Forma to'g'ridan-to'g'ri mavjud endpointga yuboradi:

```js
await fetch('/api/lead', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    phone,                      // +998XXXXXXXXX
    page: 'premium',
    variant: 'p',               // A/B uchun
    utm_source, utm_medium, utm_campaign, utm_content, fbclid,  // URL dan
  }),
});
```

Muvaffaqiyatdan keyin → `window.location = 'https://t.me/<bot>?start=lead'`.

### Ishlash tezligi (mobil uchun hal qiluvchi)

- Rasmlar **WebP**, `<picture>` bilan tik/yotiq almashtirish
- 1-oyna rasmi `preload`, qolgan uchtasi `loading="lazy"`
- Shrift — tizim shriftlari (tashqi shrift yuklanmaydi)
- Tashqi kutubxona **yo'q** (GSAP ham emas) — animatsiya CSS va
  `IntersectionObserver` bilan
- Maqsad: **birinchi ekran 1,5 s dan tez** 4G da

### Kirish imkoniyati va nozik joylar

- Yopishgan tugma iPhone «safe area» ni hisobga olsin
  (`padding-bottom: env(safe-area-inset-bottom)`)
- Telefon maydoni: `inputmode="tel"`, avtomatik `+998` prefiksi
- Xato holati: rate-limit (5/soat) ishlaganda tushunarli xabar ko'rsatilsin
- `prefers-reduced-motion` — animatsiyalar o'chirilsin

---

## Xulosalar

1. **Backend yozilmaydi** — `POST /api/lead` allaqachon aynan kerakli ishni
   qiladi (telefon, UTM, rate-limit, admin xabari).
2. **«Rakursni o'zgartirish» generatsiya bilan qilinmaydi** — u yuzni buzadi.
   Uning o'rniga kadr, yorug'lik va fon o'zgaradi; yuz asl fotodagicha qoladi.
3. **4 ta to'liq ekranli foto shablon ko'rinadi** — fotoning roli har oynada
   o'zgaradi (to'liq fon → yarim ekran → siluet → yaqin plan).
4. **Eng kuchli sotuv dalili — 32 ta topilgan kitob xatosi**, «20 000 savol»
   emas. Buni raqobatchi takrorlay olmaydi.
5. **«Har biri kalit bilan tekshirilgan» deb bo'lmaydi** — faqat 44%.
   Rost da'volar jadvali yuqorida.

---

## Keyingi qadamlar

- [ ] Ustoz fotosini GPT ga 4 promt bilan yuborish (tik + yotiq = 8 rasm)
- [ ] To'rt rasmni yonma-yon qo'yib **identity tekshiruvi**
- [ ] Rasmlarni WebP ga o'tkazish (≤200 KB)
- [ ] `landing/premium.html` yozish
- [ ] `/api/lead` ga ulash va `variant='p'` bilan test lead yuborish
- [ ] Mobil tezlik testi (4G, birinchi ekran <1,5 s)
- [ ] Mavjud `index.html` bilan A/B test qo'yish

---

## Bog'liq manbalar

- `webapp/leads.py` — lead endpoint va `Lead` modeli
- `brand/BRAND.md` — palitra, logotip, ohang
- `brand/BREND_RASM_PROMTLAR.md` — GPT promtlari konvensiyasi
- `landing/index.html` — mavjud landing (A/B uchun asos)
</content>
</invoke>
