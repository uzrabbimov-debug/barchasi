# Bot talablari — qo'lyozma rasmlardan

**Sana:** 2026-08-12 · **Manba:** uchta qo'lyozma varaq + aniqlashtiruvchi savollar
**Holat:** talablar to'liq, amalga oshirish boshlanmagan

---

## 1. Foydalanuvchi yo'li (1-rasm)

```
user → /start → fan tanlaydi → ro'yxatdan o'tadi (forma)
                    ↓
        BEPUL QISM: admin belgilagan chegaragacha
                    ↓
        3-4 kun ishlaydi, natijasi yaxshilanadi, chegaraga yetadi
                    ↓
        bot admin belgilagan SHARTLAR bo'yicha kursni taklif qiladi
                    ↓
        fan sotuv admini bilan suhbat → kelishuv
                    ↓
        BOSH ADMIN tarifni ochadi
                    ↓
        tarif yangi chegarani beradi → user davom etadi
```

### Bepul chegara

Admin **ikki o'lchovdan birini** tanlaydi:

| O'lchov | Misol |
|---|---|
| Mavzugacha | 1–3-mavzu bepul, 4-mavzudan yopiq |
| Darslik/savol soni | jami 30 ta savol bepul |

Har fan uchun alohida sozlanadi.

> **Hozir:** kuniga 3 ta (`DAILY_FREE_LIMIT = 3`, `test_engine.py:13`).
> Bu chegara turi butunlay boshqacha — qayta yoziladi.

### Sotuv taklifi qachon chiqadi

Admin **shartlarni** belgilaydi. Masalan: «20 ta savol ishlagan **va** aniqligi
60% dan past bo'lsa» yoki «chegaraga yetganda».

Bot o'zi qaror qilmaydi — shartlar admin panelidan sozlanadi.

### Ohang (1-rasmdagi o'ng ustun)

- Birdan sotib olishga undamaydi
- Xabarlar **samimiy** yozilsin
- Menyular juda sodda va tushunarli — **Telegramning o'zidek**: odam kirib
  boraverib tushunib ketsin
- Funksiyalar asta-sekin ochilib boradi (hammasi birdan emas)

---

## 2. Mock test (2-rasm)

```
Mutaxassis mock KUNINI belgilaydi
        ↓
    ┌───┴────────────────────────┐
    ↓                            ↓
Bot tayyorlaydi            Mutaxassis o'zi
(shartlar bo'yicha)        yuklaydi (PDF/rasm)
    ↓                            ↓
    └───────────┬────────────────┘
                ↓
    Mutaxassis KALIT kiritadi (maxsus oyna)
                ↓
    Belgilangan kuni o'quvchilarga chiqadi
                ↓
    O'quvchi JAVOB VARAG'INI to'ldiradi (Mini App)
                ↓
    Rasch modeli bilan baholanadi
```

### Ikki xil oyna kerak

| Oyna | Kim uchun | Nima qiladi |
|---|---|---|
| **Kalit oynasi** | mutaxassis | to'g'ri javoblarni kiritadi |
| **Javob varag'i** | o'quvchi | 1–35 uchun A–F, 36–45 uchun (a),(b) raqamli |

Javob varag'i namunasi — foydalanuvchi yuborgan @Rash_Modelchi_Bot
skrinshoti: yuqorida variant tugmalari, pastda raqamli maydonlar va
matematik klaviatura.

### Baholash

Rasch modeli. Yadro **tayyor**: `bot/services/oquv/rasch.py`, 22 test o'tgan.
Hech qayerga ulanmagan.

---

## 3. Rollar (3-rasm, 3–4–6-bandlar)

| Rol | Nima qila oladi |
|---|---|
| **Bosh admin** | Hammasi. Barcha funksiyalar, barcha fanlar, premium ochish |
| **Fan mutaxassisi** | **Faqat o'z faniga**: video darslik joylash, mavzu nomlarini tahrirlash, videoni o'chirib qayta yuklash |
| **Fan sotuv admini** | Sotib olish bo'yicha murojaat qabul qiladi (har fanga alohida odam) |

Muhim: sotuv admini **premium ocholmaydi** — u faqat gaplashadi va kelishadi.
Premiumni **faqat bosh admin** ochadi.

```
O'quvchi (matematika)
   ↓ «Kurs haqida»
@admin_matem  ← suhbat, kelishuv
   ↓ aytadi
BOSH ADMIN → /ber @user prem_3m
   ↓
Premium ochiladi
```

> **Hozir:** `role='expert'` bor (1 kishi), `/mutaxassis` buyrug'i bilan
> beriladi. Lekin **qaysi fanga tegishli ekani saqlanmaydi** — «faqat o'z
> faniga» qoidasi hozir bajarilmaydi.

---

## 4. Tarif = muddat + mavzu chegarasi

Sotib olingan tarif **ikki narsani** belgilaydi:

| Hozir | Bo'lishi kerak |
|---|---|
| faqat muddat (30/90/180/365 kun) | muddat **+ qaysi mavzugacha ochiladi** |

Ya'ni arzon tarif 1-bo'limni, qimmatrog'i hammasini ochadi.

> Bu paketlar tuzilmasini o'zgartiradi (`premium.py: PACKAGES`).
> Narxlar hali qaror qilinmagan — `ISHLAR_ROYHATI.md` da ham «chalkash»
> deb belgilangan.

---

## 5. Foydalanuvchi ma'lumotlari (3-rasm, 2-band)

Bazaga to'liq saqlanishi kerak: **telefon raqami, Telegram ID, ism-familiya**.

| Maydon | Holat |
|---|---|
| `tg_user_id` | ✅ saqlanadi |
| `first_name` | ✅ saqlanadi |
| `tg_username` | ✅ saqlanadi |
| `phone` | ❌ **11 foydalanuvchidan 0 tasida** |

Telegram raqamni o'zi bermaydi — foydalanuvchi «Raqamni ulashish» tugmasini
bosishi kerak.

**Qaror:** `/start` da so'raladi, lekin **«Keyinroq» tugmasi ham bo'ladi**.
Bermagan odamdan kurs sotib olayotganda qayta so'raladi.

---

## 6. Kontent himoyasi (3-rasm, 5-band)

✅ **Tayyor** — `bot/protect.py`, barcha xabarlarga `protect_content=True`.

| | |
|---|---|
| Forward (uzatish) | ✅ bloklanadi |
| Saqlash/yuklab olish | ✅ bloklanadi |
| Android skrinshot | ✅ bloklanadi |
| **iOS skrinshot** | ❌ **bloklab bo'lmaydi** — Telegramda bunday API yo'q |
| Boshqa telefon bilan suratga olish | ❌ hech narsa to'xtata olmaydi |

Adminlarga himoya qo'llanmaydi (video biriktirish uchun kerak).

---

## 7. Tashqi ko'rinish (3-rasm, 1-band)

«Tashqi ko'rinish butunlay tayyor bo'lsin, mini app, tugmalar ishlashida
muammo yo'q bo'lsin.»

| Qism | Holat |
|---|---|
| Bot menyulari | 🔄 bugun soddalashtirildi (XP va progress bar olib tashlandi, fan tugmasi qo'shildi) |
| Test savoli ekrani | 🔄 dizayni kelishildi, yozilmagan |
| Mini App | ❌ **fan tushunchasi umuman yo'q**, `subject` so'zi butun `webapp/` da 1 marta uchraydi |

---

## Amalga oshirish tartibi

Bog'liqliklar bo'yicha tartiblangan:

| № | Ish | Nega shu tartibda |
|---|---|---|
| 1 | **Savol bankasi ko'prigi** | Uchta ishni birdan ochadi: bot 620 → 20 786 savol, mock quriladi, o'xshash misol va ishora ishlaydi |
| 2 | Test savoli ekrani (kelishilgan dizayn) | Ko'prikdan keyin to'liq ishlaydi |
| 3 | Bepul chegara (mavzu/son) + sotuv shartlari | Mustaqil, darrov qilinadi |
| 4 | Mutaxassisni fanga bog'lash | Mustaqil |
| 5 | Fan sotuv adminlari | 4 dan keyin |
| 6 | Tarif → mavzu chegarasi | **Narx qarori kerak** |
| 7 | Mock: kun belgilash, kalit oynasi, javob varag'i | 1 ga bog'liq |
| 8 | Telefon so'rash | Mustaqil |
| 9 | Mini App qayta qurish | Eng katta, oxirida |

---

## To'sib turgan qarorlar

1. **Narx.** 6-band shusiz qilinmaydi. Kodda 199k–1599k, ro'yxatda
   «999k/1399k/1999k vs 449k — chalkash», saytda umuman yo'q.
2. **Bepul chegara qiymati.** Har fanda nechta mavzu yoki nechta savol?
3. **Sotuv sharti.** Qaysi holatda taklif chiqsin?
4. **Fan adminlari.** Kim matematikaga, kim fizikaga, kim tarixga?
5. **Fizika va tarix kontenti.** Fizikada 22 mavzu bor lekin **0 savol**,
   tarixda mavzu ham yo'q. Bot ularni ko'taradi, ko'rsatadigan narsasi yo'q.
