# 🎯 AI USTOZ — 2 HAFTALIK MASTER REJA (tez launch)

**Tuzildi:** 2026-06-14 · **Soft launch:** ~28-iyun
**Tanlovlar:** Narx = A/B test · Video = jarayonda (1-2 ta) · Byudjet = 5-10 mln/oy · Tezlik = agressiv (2 hafta)

> **Eng katta risk:** 2 haftada sotuvga chiqish uchun kamida **5-7 video** kerak, hozir 1-2 ta.
> Byudjet borligi uchun montaj/jihozga sarflab **video sprintini** tezlashtiramiz. Video — №1 prioritet.

---

## 0. MAQSAD (2 hafta oxirida)
- ✅ Bot + Mini App doimiy serverda, 24/7
- ✅ 1 to'liq modul (5-7 video) yopiq kanalda + promokodlar
- ✅ IG + Telegram profillari tayyor, kontent ketyapti
- ✅ Reklama yoqilgan (organik test → paid)
- ✅ **Birinchi 5-15 pulli user** (A/B narx bilan)

---

## 1. JAMOA va MAS'ULIYAT (RACI)

| Yo'nalish | Mas'ul | Yordam |
|-----------|--------|--------|
| 🤖 Texnik (server, bot, Humo) | **Egasi** | — |
| 🎬 Video produksiya | **Akam (mutaxassis)** | Egasi (montaj/byudjet) |
| 🎨 Brending + profil yuritish | **Javohir** | Egasi |
| 📣 Reklama / target | **Ilyos** | Egasi |
| 💰 Sotuv + narx + vebinar | **Egasi** | — |

---

## 2. HAFTA 1 (14–20 iyun) — QURISH

### 🔴 Texnik (Egasi) — 1-3 kun
- [ ] Doimiy server (Hetzner/DO ~€5-15/oy) + domen + HTTPS (`WEBAPP_URL`)
- [ ] Bot 24/7 (systemd/pm2 — crash bo'lsa qayta ishga tushsin)
- [ ] **Humo karta** real raqamini `.env` `PAYMENT_CARD` ga (#19)
- [ ] Kunlik DB backup + Sentry (xato monitoring)
- [ ] Yopiq kanal sozlash (forward/download o'chirilgan), bot admin

### 🎬 Video sprint (Akam + Egasi) — butun hafta, ENG MUHIM
- [ ] 1-modul skriptlari (5-7 mavzu) — akam yozadi
- [ ] Yozib olish: kuniga 1-2 video (yuz ko'rinsin — ishonch #4)
- [ ] Montaj (byudjetdan montajchi yollash mumkin — tez bo'ladi)
- [ ] Har video oxirida **promokod** + "botda kodni kirit"
- [ ] Yopiq kanalga yuklash + botda promokod yaratish (admin panel bor)

### 🎨 Brending/profil (Javohir) — 1-4 kun
- [ ] Logo PNG (brand/ tayyor) → IG + Telegram avatar (bir xil)
- [ ] Bio (brand/BRAND.md tayyor) → IG + Telegram
- [ ] **Kontent plan** (#8) — LAUNCH_PLAN jadvali bo'yicha
- [ ] Birinchi 9 post + 15 Reels skriptlari (hook→qiymat→CTA)
- [ ] Kanal mutaxassis nomidan (#9)

### 📣 Reklama tayyorgarlik (Ilyos + Egasi) — 3-7 kun
- [ ] 5-7 Reels kreativ (eng kuchli hooklar)
- [ ] Target sozlash: 16-22 yosh + ota-onalar (35-50) alohida
- [ ] Reklama kabineti (IG/FB Business) + to'lov usuli
- [ ] **Raqobatchi tahlili** (#22) — 3 raqobatchi narx/kontentini ko'rish

### 💰 Sotuv tayyorgarlik (Egasi) — 4-7 kun
- [ ] **A/B narx**: 2 variant (masalan 549k ↔ 1,290k) — pastda mexanizm
- [ ] Sotuv skripti (DM) + tez javob shabloni
- [ ] Vebinar (#16) sana belgilash (VEBINAR_STRATEGIYA tayyor)
- [ ] Biznes nomer olish (#17)

---

## 3. HAFTA 2 (21–28 iyun) — CHIQISH

### Kun 8-10: Organik test
- [ ] IG + Telegram'da kontent boshlanadi (har kuni 1 Reels + story)
- [ ] Beta: 10-20 tanish user botga → bug/UX yig'ish
- [ ] To'lov oqimini real chek bilan sinash (1 test to'lov)
- [ ] Qaysi Reels yaxshi ishlasa — belgilash

### Kun 11-12: Reklama yoqish
- [ ] **Ishlagan** Reels'ni boost (byudjetdan ~3-5 mln/oy)
- [ ] Bot /start oqimini kuzatish (admin statistika)
- [ ] CPL (1 user narxi) hisoblash

### Kun 13-14: Vebinar + birinchi sotuv
- [ ] Bepul vebinar (lead magnet) → oxirida A/B narx taklifi + promokod
- [ ] Birinchi pulli userlar — **har biri bilan shaxsan suhbat**
- [ ] Sharh/natija yig'ish (keyingi reklama uchun)

---

## 4. A/B NARX MEXANIZMI

2 variantni parallel sinash:
- **Variant A (arzon):** ~549,000 so'm
- **Variant B (premium):** ~1,290,000 so'm + kuchli kafolat

**Qanday sinash:**
- 2 ta reklama kampaniyasi / 2 ta landing yoki bot promokodi
- Yoki: bir hafta A narx, keyin B narx (vaqt bo'yicha)
- O'lchov: qaysi biri ko'proq **umumiy daromad** beradi (konversiya × narx)
- 30-50 ta lead'dan keyin qaror

> Bot'da `premium.py` paketlar bor — A/B uchun 2 paket narxini sozlaymiz.

---

## 5. BYUDJET TAQSIMOTI (5-10 mln/oy)

| Element | Summa (so'm) | Izoh |
|---------|-------------|------|
| Server + domen | 300,000–500,000 | Hetzner/DO |
| OpenAI API | 300,000–500,000 | kunlik limit bilan |
| Video montaj/jihoz | 1,000,000–2,000,000 | sprintni tezlashtirish |
| **Reklama (IG/TG/FB)** | 3,000,000–5,000,000 | asosiy — ishlagan kreativga |
| Zaxira | 1,000,000 | kutilmagan |
| **JAMI** | **~5.6–9 mln** | byudjetga mos |

---

## 6. KPI (2 hafta maqsadi, ~4 mln reklama bilan)

| Metrika | Maqsad |
|---------|--------|
| Bot /start | 150–300 |
| Onboarding tugatgan | 100–200 |
| Bepul test ishlagan | 80–150 |
| Vebinar ro'yxati | 50–100 |
| **Pulli user** | **5–15** (agressiv) |
| CPL (1 user) | ~100-150k kuzatish |

---

## 7. RISK va YECHIM

| Risk | Yechim |
|------|--------|
| 🔴 Video 2 haftada ulgurmaydi | Byudjetdan montajchi + kuniga 1-2 video sprint; minimal 5 video bilan chiqish |
| Reklama ishlamaydi | Avval organik test (kun 8-10), faqat ishlaganini boost |
| Narx noaniq | A/B test 30-50 lead'da qaror |
| Server o'chadi | systemd auto-restart + backup |
| Konversiya past | Kafolat + bepul sinov + tez javob + vebinar |

---

## 8. ENG MUHIM 3 QOIDA
1. 🎬 **Video — №1.** Busiz sotuvga chiqmaymiz. Hafta 1 da sprint.
2. 💰 **Reklamani avval sinab, keyin quy.** Organik test → ishlaganini boost.
3. 👥 **Birinchi userlar — qo'lda.** Har biri bilan suhbat = sodiq mijoz + sharh.

---

## 9. HOZIROQ BOSHLANADIGAN 5 ISH (bugun, 14-iyun)
1. **Egasi:** server + domen buyurtma + Humo karta `.env` ga
2. **Akam:** 1-modul 5-7 mavzu skriptini boshlash
3. **Javohir:** IG+Telegram profil (logo+bio) + kontent plan
4. **Ilyos:** reklama kabineti + raqobatchi tahlili
5. **Egasi:** A/B narx variantlarini bot'da sozlash + vebinar sanasi

> **Holat:** Texnik tomon (bot) ✅ tayyor va test qilingan. Brending ✅ tayyor.
> Endi: **video + server + reklama** — shu 3 tasi 2 haftada launch'ni belgilaydi.
