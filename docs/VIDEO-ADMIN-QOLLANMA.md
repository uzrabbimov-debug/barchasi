# Video admin qo'llanmasi

> Kimga: mavzularga video dars joylaydigan mutaxassisga (video admin).
> Bu hujjat kodda qanday ishlashiga qarab yozilgan — ekranda ko'radigan
> tugmalar aynan shu nomlar bilan chiqadi.

---

## 0. Boshlashdan oldin — bir marta

Bosh admin sizga rol beradi va **fanni biriktiradi**:

```
/rol <sizning_telegram_id> video <fan_id>
```

`fan_id`: **1** = Matematika · **4** = Fizika · **5** = Tarix.

Fan biriktirilmasa, siz **hamma fan** mavzularini ko'rasiz va
noto'g'ri fanga video yuklab qo'yishingiz mumkin. Shuning uchun bu
qadam o'tkazib yuborilmasin.

Telegram ID ni bilish: botga `/start` yozing, admin ko'radi.

---

## 1. Panelga kirish

Botga **`/start`** yuboring. Video admin uchun oddiy o'quvchi menyusi
emas, **mutaxassis paneli** ochiladi:

```
📊 Video grafigi
📋 Mavzular holati        🎬 Video joylash
```

Panel ostida darrov **bo'limlar ro'yxati** ham chiqadi — o'z faningiz
bo'yicha.

| Tugma | Nima qiladi |
|---|---|
| **🎬 Video joylash** | Asosiy ish yo'li: bo'lim → mavzu → qism → usul turi |
| **📋 Mavzular holati** | Qaysi mavzuda video bor-yo'qligi ro'yxati |
| **📊 Video grafigi** | Umumiy qamrov: nechta usul turi yopilgan |

---

## 2. Ikki xil video bor — farqini bilib qo'ying

Bu eng muhim joyi. Ikkisi **boshqa-boshqa** joyda ko'rinadi:

| | **Mavzu videosi** (katta) | **Usul videosi** (qisqa) |
|---|---|---|
| Nima | Mavzu boshidagi asosiy dars | Bitta misol turining yechilishi |
| O'quvchi qachon ko'radi | Mavzuni **ochgan zahoti** | «Tushunmadim» bosganda yoki o'sha usul savolida |
| Qayerdan yuklanadi | Mavzu kartasidagi «🎬 Mavzu videosini yuklash» | Usul turi kartasidagi «🎬 To'g'ridan video yuklash» |
| Qancha kerak | Har mavzuga **1 ta** | Har usul turiga **1 ta** |

> ⚠️ Faqat usul videolarini yuklasangiz, o'quvchi mavzuni ochganda
> **hech qanday video ko'rmaydi** — mavzu ekrani faqat «mavzu
> videosi» ni o'qiydi. Shuning uchun har mavzuga avval **katta
> video** kerak.

---

## 3. Mavzu videosini yuklash (katta)

1. **🎬 Video joylash** → bo'limni tanlang → **mavzuni** tanlang.
2. Mavzu kartasida yuqorida ko'rinadi: `🎬 Mavzu videosi: ❌ yo'q`.
3. Pastdagi **«🎬 Mavzu videosini yuklash»** tugmasini bosing.
4. Videoni **video xabar** sifatida yuboring (fayl sifatida emas).
5. Tayyor. Eski katta video bo'lsa, u avtomatik almashtiriladi —
   ikkitasi bir vaqtda turmaydi.

---

## 4. Usul videosini yuklash (qisqa)

1. **🎬 Video joylash** → bo'lim → mavzu → **qism-mavzu** → **usul turi**.

   Har qadamda holat ko'rinadi:
   - `⚪️` — video umuman yo'q
   - `🟡` — qisman yopilgan
   - `✅` — hammasi yopilgan
   - usul ro'yxatida: `⬜` yo'q · `🟩` bor

2. Usul turi kartasida ikki yo'l bor:

   **A. «🎲 Misol ber (rasm)» — tavsiya etiladi**
   Bot shablon asosida **yangi misol** tuzadi va uni rasm qilib
   yuboradi. Siz o'sha misolni yechib, videoga olasiz. Shunda misol
   matni, javobi va ID si videoga biriktiriladi.

   **B. «🎬 To'g'ridan video yuklash»**
   O'zingiz tanlagan misol bilan. Misol matni saqlanmaydi.

3. Videoni yuboring.

4. **Qiyinlik darajasini tanlang** (1–5). Bu o'quvchiga savol tanlashda
   ishlatiladi — tasodifiy qo'ymang.

5. Natija ekrani chiqadi:

```
✅ Video saqlandi!
🆔 Misol ID: 1-2-1-3-4
🎯 <usul turi nomi>
⚙️ Qiyinlik: O'rta (3/5)
📤 Yopiq kanalga yuborildi ✅
```

Keyin darrov **«➡️ Shu qismdagi keyingisi»** bilan davom etasiz.

---

## 5. Nimalarni tahrirlash mumkin

Mavzular Excel'dan import qilingan, orasida nom xatosi bor. Har
ekranda tahrirlash tugmasi turadi:

- **✏️ Mavzu nomini tahrirlash**
- **✏️ Qism nomini tahrirlash**
- **✏️ Usul turi nomini tahrirlash**
- **✏️ Misolni tahrirlash** — video yuklangandan keyin ham
- **🗑 Videoni o'chirish**

Nomni siz tahrirlasangiz, keyingi import uni **qayta yozmaydi**.

---

## 6. Video ko'rinmay qolishining sabablari

Video yuklangani uni o'quvchi ko'radi degani emas. Uchta tuzoq bor:

**① Video boshqa bot ostida yuklangan.**
Telegram videoni `file_id` bilan saqlaydi va u **har botga alohida**
bo'ladi. Sinov boti ostida yuklangan video asosiy botda ochilmaydi.
Shuning uchun **doim `@uzzehn_bot` ga yuklang**, sinov botiga emas.

**② Faqat usul videosi yuklangan.**
Mavzu ekranida ko'rinmaydi (2-bo'limga qarang).

**③ Yopiq kanal sozlanmagan.**
Video faqat `file_id` da qoladi — zaxira nusxasi bo'lmaydi. Bosh
admin `.env` da `LESSON_VIDEO_CHANNEL_ID` ni to'ldirishi kerak.

**Tekshirish** (bosh admin serverda ishga tushiradi):

```bash
venv/bin/python -m tools.supurgi.videolar_holati
```

U har bir videoni Telegram'dan so'rab ko'radi va qaysi biri
ochilmasligini aniq aytadi.

---

## 7. Video qanday bo'lishi kerak

Texnik talab kodda yo'q, lekin amaliy tavsiyalar:

- **Vertikal yoki kvadrat** — telefonda ko'riladi
- **Qisqa**: usul videosi 2–5 daqiqa, mavzu videosi 7–15 daqiqa
- Video **xabar** sifatida yuboring, hujjat (fayl) sifatida emas —
  aks holda o'quvchi butun faylni yuklab olishga majbur bo'ladi
- Ovoz aniq bo'lsin: o'quvchilarning ko'pi telefon dinamigida ko'radi

---

## 8. Kunlik ish tartibi (tavsiya)

1. `/start` → **📊 Video grafigi** — bugun qayerda turganingizni ko'ring
2. **🎬 Video joylash** → eng ko'p `⬜` bo'lgan bo'limni oling
3. Avval o'sha bo'limdagi mavzularga **katta video**
4. Keyin usul turlariga **qisqa video**
5. Har 10 tadan keyin **📋 Mavzular holati** bilan tekshiring
