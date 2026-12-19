# 🎤 AI USTOZ — VEBINAR STRATEGIYASI

**Sana:** 2026-06-13
**Maqsad:** Bepul vebinar → ishonch → bot → premium sotuv (lead magnet + sotuv kanali)
**Bog'liq:** Sotuv funnel (BUSINESS_PLAN), kontent plan (LAUNCH_PLAN), o'qituvchi nomi (topshiriq #9)

---

## 0. NEGA VEBINAR? (strategik o'rni)

Reels qisqa — ishonch ulgurmaydi. To'lov esa ishonchga bog'liq.
**Vebinar — Reels bilan to'lov o'rtasidagi "issiq" bosqich:**

```
Reels (sovuq, 30 sek)  →  VEBINAR (issiq, 60 daqiqa)  →  PREMIUM (to'lov)
        jalb                  ishonch + qiymat              konversiya
```

- Odam 60 daqiqa o'qituvchini **yuzini ko'rib**, ovozini eshitib, real foyda olsa — to'lov to'siq emas.
- Vebinar = **eng yuqori konversiyali** lead magnet (oddiy Reels ~1-2%, vebinardan keyin ~10-20%).
- O'qituvchi nomi/yuzi (topshiriq #4, #9) shu yerda "ishlaydi".

---

## 1. VEBINAR FORMATI

| Parametr | Tavsiya |
|---|---|
| Davomiyligi | **60–75 daqiqa** (45 daqiqa qiymat + 15 daqiqa sotuv + savol-javob) |
| Platforma | **Telegram (live yoki guruh+video)** yoki YouTube Live. Boshda Telegram — auditoriya shu yerda |
| Chastota | Haftada **1 marta** (masalan, har payshanba 20:00) — doimiy oqim |
| Olib boruvchi | **O'qituvchi (mutaxassis)** — yuzi ko'rinadi, nomi brend (topshiriq #9) |
| Til | O'zbek, sodda, "do'st gapirgandek" |
| Narx | **Bepul** (lead magnet) — ro'yxatdan o'tish bot orqali |

---

## 2. VEBINAR ↔ BOT INTEGRATSIYASI (eng muhim — funnel)

Vebinar botdan ajralmaydi. Har bosqich botga olib keladi:

```
1. Reels/post: "BEPUL vebinar: DTM matematikadan 2500 ball sirlari"
        ↓ link: t.me/<bot>?start=webinar
2. Bot ro'yxatga oladi → eslatma yuboradi (1 kun oldin, 1 soat oldin)
        ↓
3. Vebinar bo'lib o'tadi (jonli) — oxirida MAXSUS TAKLIF + PROMOKOD
        ↓
4. "Hozir botda WEBINAR20 kodini kirit → 20% chegirma (faqat 24 soat)"
        ↓
5. Bot: promokod → premium chegirma → to'lov (chek) → admin tasdiq
```

> **Texnik eslatma:** Bot ro'yxat/eslatma uchun yangi deep-link (`?start=webinar`) va
> bir martalik chegirma promokodi kerak. Hozir promokod tizimi kodda bor (`promocode_user.py`),
> lekin "vebinar ro'yxati + eslatma" uchun kichik handler qo'shilishi kerak (1 kunlik ish).

---

## 3. VEBINAR AGENDASI (60 daqiqa skript)

| Vaqt | Bo'lim | Maqsad |
|---|---|---|
| 0–5 daq | **Ochilish + va'da** | "Bugun siz X ni o'rganasiz" — qolish sababini bering |
| 5–10 daq | **Muammo (og'riq)** | "DTM'da 90% shu xatoni qiladi..." — tinglovchini taniydi |
| 10–40 daq | **QIYMAT (asosiy)** | 2–3 real misol yeching, sir/metod bering — **haqiqiy foyda** |
| 40–50 daq | **Natija + ishonch** | Talaba natijasi, "shu metod bilan X ball oldi", sharh |
| 50–60 daq | **TAKLIF (sotuv)** | Premium paket + **bugungi maxsus chegirma** + kafolat + promokod |
| 60–75 daq | **Savol-javob** | E'tirozlarni yoping, jonli ishonch |

**Oltin qoida:** 80% qiymat, 20% sotuv. Odam "bepul shuncha bersa, pulli qanaqa?" deb o'ylashi kerak.

---

## 4. SOTUV MEXANIKASI (vebinar oxiri — konversiya shu yerda)

Vebinarning oxirgi 15 daqiqasi — eng muhim. Foydalaning:

1. **Cheklangan taklif:** "Bu chegirma faqat bugun 24 soat ichida" (sun'iy shoshilinch).
2. **Bonus stacking:** Premium + bepul qo'shimcha (masalan "30 ta DTM testi sovg'a").
3. **Kafolat:** "Sertifikat olmasangiz — pul qaytadi" (eng kuchli argument — BUSINESS_PLAN).
4. **Promokod ekranda:** `WEBINAR20` → botga kirit → avto-chegirma.
5. **Tezkor javob:** vebinar tugagach admin (siz — sotuv menejeri, topshiriq #18) DM'da javob beradi.

---

## 5. PROMOTSIYA (vebinarga odam yig'ish)

| Kanal | Nima | Qachon |
|---|---|---|
| Instagram Reels | "Bepul vebinar — link bio'da" | 5–7 kun oldin |
| Telegram kanal | Post + eslatma | 5 kun + 1 kun + 1 soat oldin |
| Bot (mavjud userlar) | Broadcast (`admin.py`'da bor) | 2 kun + 1 kun oldin |
| Stories | "Ertaga vebinar! Ro'yxatdan o't" | Har kuni |

**Ro'yxatdan o'tganlarga eslatma** (no-show'ni kamaytiradi): 1 kun oldin + 1 soat oldin + boshlanganda.

---

## 6. TEXNIK SOZLASH (kerakli instrument — topshiriq #21)

- 🎥 Kamera (telefon yetadi) + **petlichka mikrofon** (~150–300k so'm) — toza ovoz
- 💡 Yorug'lik (deraza yoki halqa-chiroq)
- 🖥 Ekran ulashish (doska/planshet yozuvi) — misol yechish uchun
- 📱 Telegram video yoki **OBS Studio** (bepul) + YouTube/Telegram live
- 🤖 Bot: vebinar ro'yxati deep-link + eslatma + chegirma promokodi

---

## 7. KUZATILADIGAN METRIKALAR

| Metrika | Maqsad |
|---|---|
| Ro'yxatdan o'tganlar | Promotsiya ishladimi |
| Kelganlar (show-up rate) | ~30–40% normal (bepul) |
| Oxirigacha qolganlar | Kontent qiziqmi |
| Promokod kiritganlar | Taklif ishladimi |
| To'lov qilganlar | **Asosiy konversiya** (~10–20% kelganlardan) |

---

## 8. ZAPUSK REJASI (mid-iyun start)

```
1-HAFTA:  Vebinar mavzusi + skript (o'qituvchi bilan) + bot deep-link/promokod
2-HAFTA:  Promotsiya (Reels + post + ro'yxat yig'ish)
          → Birinchi vebinar (jonli)
          → Sotuv + iteratsiya
3-HAFTA+: Har hafta 1 vebinar — doimiy oqim, har safar yaxshilab borish
```

**Birinchi vebinar maqsadi:** mukammal emas — **boshlash**. Har vebinardan o'rganib, keyingisini yaxshilang.

---

## 9. 3 TA OLTIN QOIDA

1. 🎁 **Qiymat birinchi.** Sotuvdan oldin real foyda bering — ishonch shundan keladi.
2. ⏰ **Shoshilinch + kafolat.** "Faqat bugun" + "pul qaytadi" = konversiya 2x.
3. 🔁 **Doimiylik.** 1 ta zo'r vebinar emas — har hafta 1 ta = doimiy lead va sotuv oqimi.

> **Xulosa:** Vebinar — Reels (jalb) va premium (to'lov) o'rtasidagi "ishonch ko'prigi".
> Botga to'liq ulangani uchun har tinglovchi avtomatik lead bo'ladi.
> Boshda 1 vebinardan boshlang, ishlasa — har hafta doimiy qiling.
