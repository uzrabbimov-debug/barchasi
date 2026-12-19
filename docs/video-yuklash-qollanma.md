# Video darsni kanalga qanday yuborish kerak

> Mutaxassis uchun qo'llanma. Maqsad: **kam MB, sifat tushmasin, tez ochilsin.**
> Raqamlar o'lchab chiqarilgan (ffmpeg, CRF 27, mono ovoz), taxmin emas.

---

## Eng muhim qoida: video turiga qarab qaror qilinadi

10 daqiqalik dars necha MB bo'lishi **nima yozib olinganiga** bog'liq:

| O'lcham | Doska / ekran yozuvi | Kamera (odam, harakat) |
|---|---|---|
| 360p | 5,4 MB | 18 MB |
| 480p | 5,5 MB | 27 MB |
| **720p** | **5,8 MB** | **64 MB** |
| 1080p | 6,4 MB | 250 MB |

Diqqat qiling: **doska yozuvida 1080p ham 360p ham deyarli bir xil** — 6 MB.
Chunki kadr qimirlamaydi, siqish algoritmi takrorlanuvchi joyni saqlamaydi.

Kamerada esa farq **40 barobar**.

> Eslatma: «kamera» ustuni sinov namunasi bilan o'lchangan va u eng og'ir
> holat (butun kadr doim harakatda). Real dars — odam o'tirib gapiradi, fon
> qimirlamaydi — bundan **2-3 barobar kichik** chiqadi.

---

## Shuning uchun eng yaxshi yechim: planshet ekranini yozib olish

Agar siz planshetda **ekranga yozsangiz** (stilus bilan) va ekranni yozib
olsangiz:

- 10 daqiqalik dars ≈ **6 MB**
- 1080p sifatida — yozuv ipdek aniq
- O'quvchi 2 soniyada ochadi

Bu kamera bilan doskani suratga olishdan **10 barobar tejamkor va aniqroq**.

**Planshet ekran yozuvi sozlamalari:**

| Sozlama | Qiymat | Nega |
|---|---|---|
| O'lcham | 1080p | matn aniq, hajm baribir kichik |
| Kadr chastotasi | **30 fps** | 60 fps hajmni ikkilantiradi, foydasi yo'q |
| Mikrofon | yoqilgan | ichki mikrofon yetarli |

---

## Telegramda yuborishda: sifatni O'ZINGIZ tanlang

Telegram videoni yuborishdan oldin **sifat tanlash** imkonini beradi. Ko'pchilik
buni bilmaydi va Telegram o'zi tanlab yuboradi.

```
Kanalga kiring
  ↓
📎 (biriktirish) → videoni tanlang
  ↓
Video ustidagi SIFAT belgisini bosing
   (Android: ⚙️ yoki "HD" belgisi;  iPad: sifat yozuvi)
  ↓
Ro'yxat chiqadi:
   240p · 360p · 480p · 720p · 1080p · Original
   yonida har birining taxminiy hajmi ko'rsatiladi
  ↓
Tanlang:
   ekran yozuvi  → 1080p (baribir kichik)
   kamera        → 720p
  ↓
Yuborish
```

---

## ❌ Hech qachon «Fayl» qilib yubormang

Telegramda videoni ikki xil yuborish mumkin:

| | Video sifatida | Fayl (hujjat) sifatida |
|---|---|---|
| Hajmi | siqiladi | **asl hajmda** (300–600 MB) |
| Ochilishi | **darrov boshlanadi** | butun fayl yuklanmaguncha ochilmaydi |
| Ko'rinishi | pleyer | fayl ikonkasi |

«Fayl» qilib yuborilsa sifat saqlanadi, lekin o'quvchi **butun faylni yuklab
olishga majbur** bo'ladi. Bu aynan biz qochmoqchi bo'lgan holat.

---

## Ikki marta siqmang

Agar videoni avval kompyuterda siqib, keyin Telegramga **video sifatida**
yuborsangiz, Telegram uni **yana bir marta** siqadi — sifat ikki marta
tushadi.

To'g'ri yo'l — bittasini tanlang:

**A yo'l (oddiy, tavsiya):** yozib oling → Telegramda sifatni tanlang → yuboring.
Bitta siqish.

**B yo'l (aniq nazorat):** kompyuterda `tools/video/video_optimize.py` bilan siqing →
Telegramga yuborishda **«Original»** sifatini tanlang. Shunda Telegram qayta
siqmaydi.

```
python tools/video/video_optimize.py dars.mp4
```

---

## Yozib olishdan oldin

| Maslahat | Sabab |
|---|---|
| 30 fps, 60 fps emas | hajm ikki barobar, foydasi yo'q |
| Ekranni yozing, kamerani emas | 10 barobar kichik va aniqroq |
| Kamera kerak bo'lsa: shtativ | qimirlagan kadr siqilmaydi, hajm oshadi |
| Fon sodda va o'zgarmas bo'lsin | harakatdagi fon hajmni oshiradi |
| Bir dars — 10-15 daqiqa | uzun video ham og'ir, ham oxirigacha ko'rilmaydi |

---

## Botda nima tuzatildi

Kodda video `supports_streaming` parametrisiz yuborilardi. Bu parametrsiz
Telegram videoni oddiy fayl deb hisoblaydi va **o'quvchi butun faylni
yuklab olmaguncha ko'ra olmaydi**.

Tuzatildi: `journey.py` va `expert_flow.py`. Endi ijro darrov boshlanadi va
faqat ko'rilgan qismi yuklanadi.

---

## Qisqacha

1. **Planshet ekranini yozing** — kamera bilan doskani olmang
2. **30 fps**
3. Telegramda **sifatni o'zingiz tanlang**: ekran yozuvi → 1080p, kamera → 720p
4. **«Fayl» qilib yubormang**
5. Ikki marta siqmang
