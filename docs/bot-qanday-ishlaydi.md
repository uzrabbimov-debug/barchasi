# Bot qanday ishlaydi — user · mutaxassis · admin

**Sana:** 2026-08-12 · **Manba:** kodning o'zi (`bot/handlers/`, `bot/services/`)

> **Belgilar:**
> ✅ kodda bor va ishlaydi · 🔄 qisman · ⬜ kelishilgan, hali yozilmagan
>
> Bu hujjat kodni o'qib yozilgan. «Bo'lishi kerak» degan joylar ⬜ bilan
> belgilangan — ular hali yo'q.

---

# 1. FOYDALANUVCHI (o'quvchi)

## 1.1. Birinchi kirish

```
/start
  ↓
Til tanlash (lotin / kirill)          ✅
  ↓
Ro'yxatdan o'tish (ism, yosh, hudud)  ✅
  ↓
Telefon raqami so'raladi              ⬜  «Keyinroq» tugmasi bilan
  ↓
Fan tanlash                           ✅  Matematika · Fizika · Tarix
  ↓
Bosh menyu
```

Bosh menyu (`bot/keyboards.py: main_menu`):

```
[🚀 O'rganish]
[🔄 Fan: Matematika]      ← joriy fan ko'rinib turadi
[📈 Rivojim]  [📊 Tahlil]
[⚙️ Menyu]
[📱 Mini App]
```

## 1.2. Salomlashuv

`/start` bosganda ko'rsatiladigan matn odamning holatiga qarab o'zgaradi
(`common.py: salomlashuv`):

| Holat | Nima ko'radi |
|---|---|
| Hali savol ishlamagan | Faqat iliq salom va «Boshlaymizmi?» — birorta raqam yo'q |
| 1–9 ta savol | «3 ta savol ishladingiz. Yana 7 ta ishlasangiz, qaysi mavzu qiyin kelayotganini aytaman» |
| 10+ savol | «✅ 24 ta savoldan 58% to'g'ri — hali mashq kerak» |
| 2+ kun ketma-ket | «🔥 6 kun ketma-ket shug'ullanyapsiz» qo'shiladi |

Aniqlik foizi **10 ta savoldan keyingina** ko'rsatiladi: 3 ta javobdan
«57%» chiqarish tasodifiy raqam bo'ladi va ishonchni yo'qotadi.

## 1.3. O'rganish sikli

```
🚀 O'rganish
  ↓
Bloklar (bo'limlar)                    ✅
  ↓
Mavzular ro'yxati                      ✅
  ↓
┌─ Mavzu ochiladi ──────────────────┐
│  🎬 Video dars (bo'lsa)            │  ✅ mutaxassis yuklaydi
│  🧪 Test — 10 ta savol             │  ✅
│  📊 Natija: 80% chegarasi          │  ✅
│     o'tsa → keyingi mavzu ochiladi │
│     o'tmasa → qayta ishlaydi       │
└────────────────────────────────────┘
```

## 1.4. Savol ekrani

Hozir (`journey.py:528-606`):

```
┌─ [SAVOL RASMI: matn + A/B/C/D] ─┐   savol serverda LaTeX'dan
│  📚 Algebra — savol 3/10         │   PNG ga aylantiriladi
└──────────────────────────────────┘
  [A] [B]
  [C] [D]
  [🎬 Tushunmadim]
        ↓ javob
   savol O'CHIRILADI               ⚠️ muammo
        ↓
❌ Noto'g'ri · To'g'ri javob: C
💡 Tushuntirish: ...
⏱ 24 sek
```

⬜ **Kelishilgan yangi ko'rinish** (`docs/brainstorming/brainstorm-2026-08-12-test-savoli-ekrani.md`):

- Savol **o'chirilmaydi** — izoh o'sha rasmning tagiga qo'shiladi
- Xato javobda **darrov javob aytilmaydi**: avval ishora → «Qayta urinaman»
  yoki «Javobni ko'rsat»
- Javobdan keyin **shu usuldagi yana bitta misol** taklif qilinadi
- Ko'rsatkichlar bitta qatorda: `savol 3/10 · 🔥 4 · ⏱ 24s · +15 XP`

## 1.5. Bepul chegara

| | Hozir | Kelishilgan |
|---|---|---|
| O'lchov | kuniga 3 ta savol | ⬜ mavzugacha **yoki** savol sonigacha |
| Kim belgilaydi | kodda qattiq yozilgan | ⬜ admin, har fan uchun alohida |

## 1.6. Tahlil va taklif

`📊 Tahlil` (`bot/services/hisobot/tahlil.py`) — ✅ ishlaydi:

```
📊 Sizning tahlilingiz
Ishlangan savol: 24 ta
To'g'ri javob: 58%
Mashq qilingan kun: 3

✅ Kuchli tomoningiz:
   • Geometriya — 92%

⚠️ Ballingizni shular tortyapti:
   • Algebra — 25% (12 ta savoldan)

Bu mavzularni o'zingiz mashq qilsangiz, yana shu xatoni
takrorlaysiz — chunki qayerda adashayotganingiz ko'rinmayapti.

🎯 Kursda nima bo'ladi
Sizda 1 ta zaif mavzu bor. Kursda ular ustida alohida ishlanadi:
• «Algebra» dan boshlab — video tushuntirish
• Har mavzuda 80% chegarasi
...
  [🎓 Kurs haqida — adminga yozish]
```

Qoidalar:
- **15 ta urinishdan kam** bo'lsa tahlil ko'rsatilmaydi — xulosa ishonchsiz
- Taklif **faqat zaif mavzu topilganda** chiqadi
- Premium foydalanuvchiga taklif ko'rsatilmaydi
- ⬜ Taklif qachon chiqishi admin sozlaydigan **shartlarga** bog'lanadi

## 1.7. Boshqa imkoniyatlar

| Bo'lim | Buyruq | Holat |
|---|---|---|
| Xato daftari | `/xatolar` | ✅ joriy fan bo'yicha |
| Daraja aniqlash | `/daraja` | ✅ |
| Reyting | `/leaderboard` | ✅ |
| Do'st chaqirish | `/ref` | ✅ bonus kun beradi |
| Ota-onani ulash | `/parent_link` | ✅ ota-ona progressni ko'radi |
| Promokod | `/code` | ✅ yopiq kanaldan kod → test to'plami |
| Mock test | menyudan | 🔄 10 savol, `foiz × 1.89` — MS formatiga mos emas |
| AI tutor | menyudan | ⚠️ **OpenAI krediti tugagan** — ishlamaydi |

## 1.8. Kontent himoyasi

✅ `bot/protect.py` — botdan chiqadigan **har bir xabar** himoyalangan:

| | |
|---|---|
| Boshqaga uzatish (forward) | ✅ bloklanadi |
| Saqlash / yuklab olish | ✅ bloklanadi |
| Android'da skrinshot | ✅ bloklanadi |
| **iOS'da skrinshot** | ❌ Telegram bunday API bermaydi |
| Boshqa telefon bilan suratga olish | ❌ imkonsiz |

---

# 2. MUTAXASSIS (fan o'qituvchisi)

Rol: `users.role = 'expert'`. Bosh admin `/mutaxassis` bilan beradi.

## 2.1. Video dars yuklash — ✅ ishlaydi

Video **mavzuga emas, aniq usul turiga** biriktiriladi. Shuning uchun
o'quvchi xato qilganda aynan o'sha usul bo'yicha video chiqadi.

```
🎬 Video joylash
  ↓
Bo'lim tanlash        (video qoplami ko'rinadi: 12/40)
  ↓
Mavzu tanlash
  ↓
Qism mavzu tanlash
  ↓
Usul turi tanlash     ← video aynan shu yerga biriktiriladi
  ↓
Videoni yuborish
  ↓
Bot qiyinlik darajasini so'raydi va saqlaydi
```

Har bosqichda **qoplama** ko'rinadi: qaysi usulda video bor, qaysida yo'q.

## 2.2. Nomlarni tahrirlash — ✅ ishlaydi

`✏️` tugmasi orqali:
- Mavzu nomi
- Qism mavzu nomi
- Usul turi nomi

## 2.3. Holat ko'rish — ✅ ishlaydi

| Buyruq | Nima ko'rsatadi |
|---|---|
| `/mavzular_holati` | Blok/mavzu/usul kesimida video qoplami |
| `/grafik` | Matritsa ko'rinishi |
| `/kanal` | Video joylash oqimi |
| `exp:xlsx` | Jadvalni Excel'ga yuklab olish |

## 2.4. Nima ishlamaydi

| ⬜ Kerak | Holat |
|---|---|
| **Fanga bog'lanish** | Mutaxassis **hamma fanni** ko'radi. «Faqat o'z faniga» qoidasi yo'q — bazada mutaxassis qaysi fanga tegishli ekani saqlanmaydi |
| **Savol bazasini yangilash** | Bank → bot ko'chirish hozir faqat kompyuterdan (`tools/qbank/bank_to_bot.py`). Bot ichidan mutaxassis ishga tushira olmaydi |
| **Videoni o'chirib qayta yuklash** | Yuklash bor, o'chirish yo'q |
| **Mock kunini belgilash** | Umuman yo'q |

---

# 3. ADMIN

Rol: `users.role = 'admin'` yoki `.env` dagi `ADMIN_IDS` ro'yxatida.

## 3.1. Panellar — ✅ ishlaydi

| Buyruq | Nima |
|---|---|
| `/panel` | Asosiy panel: sotuv, a'zolar, odamlar, kontent |
| `/admin_pro` | Kengaytirilgan: dashboard, voronka, moliya, retention, qidiruv |
| `/admin` | Oddiy admin buyruqlari |
| `/diagnostika` | Tizim holati |

## 3.2. Foydalanuvchi bilan ishlash — ✅ ishlaydi

```
/admin_pro → 🔍 Qidiruv
  ↓
Telegram ID / @username / ism / telefon bo'yicha topish
  ↓
┌─ User kartasi ─────────────────┐
│ Ism, ID, rol, premium muddati  │
│ XP, streak, testlar soni       │
│                                │
│ [💎 Premium berish]            │
│ [🚫 Premium olib qo'yish]      │
│ [✉️ Xabar yozish]              │
│ [🎓 Sertifikat ruxsati]        │
└────────────────────────────────┘
```

## 3.3. Premium ochish — ✅ ishlaydi

Ikki yo'l:

```
/ber @username              → tarif tugmalari chiqadi
/ber 8309493312             → Telegram ID bilan
/ber @username prem_3m      → darrov ochadi
```

yoki user kartasidagi «💎 Premium berish» tugmasi.

Ochilganda:
1. **Atomik qulf** — ikki admin bir vaqtda bersa, faqat bittasi o'tadi
2. Muddat **mavjud premium ustiga qo'shiladi** — qolgan kunlar yonmaydi
3. `payments` ga yozuv qoladi (`usul=admin`) — moliya hisoboti buzilmaydi
4. O'quvchiga tabrik + tugmalar yuboriladi:

```
🎉 Premium ochildi!
📦 Premium 3 oy
📅 09.11.2026 gacha

[🚀 Darsni boshlash] [🎯 Mock test] [🔄 Fan tanlash]
```

## 3.4. Kontent boshqaruvi — ✅ ishlaydi

| Buyruq | Nima |
|---|---|
| `/videos` | Videolarni ko'rish/boshqarish |
| `/add_test` | Qo'lda savol qo'shish |
| `/bulk` | PDF/hujjatdan ommaviy import |
| `/find_test`, `/tests` | Savollarni qidirish |
| `/create_promocode` | Promokod yaratish |
| `/kurs`, `/kurs_kim` | Kurs a'zolarini boshqarish |
| `/grant`, `/revoke` | Sertifikat ruxsati |

## 3.5. Savol bazasini yangilash — 🔄 kompyuterdan

```
python tools/qbank/bank_to_bot.py           # ko'rsatadi
python tools/qbank/bank_to_bot.py --yoz     # ko'chiradi
python tools/qbank/bank_to_bot.py --yoz --fan 4    # faqat fizika
```

Takroriy ishlatish xavfsiz: faqat yangi savollar qo'shiladi.
Nuqsonli savollar filtrdan o'tmaydi (`qc_classify` va mavzu/usul mosligi).

## 3.6. Nima yo'q

| ⬜ Kerak | Izoh |
|---|---|
| **Har fanga alohida sotuv admini** | Hozir admin bitta ro'yxat. Matematikaga @admin_matem, fizikaga @admin_fizika kerak |
| **Bepul chegarani sozlash** | Kodda qattiq yozilgan (`DAILY_FREE_LIMIT = 3`) |
| **Sotuv sharti sozlash** | Taklif qachon chiqishi kodda |
| **Tarif → mavzu chegarasi** | Tarif faqat muddat beradi |
| **Muddat tugashi ogohlantirishi** | «3 kun qoldi» xabari yo'q |
| **Muddat tugagach kanaldan chiqarish** | Odam yopiq kanalda qolaveradi |

---

# 4. Rollar jadvali

| Imkoniyat | User | Mutaxassis | Admin |
|---|:---:|:---:|:---:|
| Test ishlash | ✅ | ✅ | ✅ |
| Video ko'rish | 🔒 premium | ✅ | ✅ |
| Video yuklash | — | ✅ | ✅ |
| Mavzu nomini tahrirlash | — | ✅ | ✅ |
| Video qoplamasini ko'rish | — | ✅ | ✅ |
| Boshqa foydalanuvchini ko'rish | — | — | ✅ |
| Premium ochish | — | — | ✅ |
| Promokod yaratish | — | — | ✅ |
| Moliya hisoboti | — | — | ✅ |
| Kontent himoyasi qo'llanadi | ✅ | ✅ | ❌ erkin |

⚠️ Hozir mutaxassis **barcha fanlarni** ko'radi — fanga bog'lanish yo'q.

---

# 5. Kontent holati (2026-08-12)

| Fan | Mavzu | Bot beradigan savol | Video |
|---|---|---|---|
| Matematika | 213 | **18 732** | usul turlariga biriktirilgan |
| Fizika | 22 | **29** | — |
| Tarix | 0 | 0 | — |

Bugun savol bankasi botga ulandi: bot 620 emas, **18 740** savol beradi.

---

# 6. Umumiy oqim

```
   O'QUVCHI                MUTAXASSIS              ADMIN
      │                        │                     │
   /start                      │                     │
   fan tanlash                 │                  /panel
      │                   🎬 video joylash           │
   bepul ishlaydi         (usul turiga)          kuzatadi
      │                        │                     │
   chegaraga yetadi            │                     │
      │                   ✏️ nomlarni tahrir         │
   📊 tahlil ko'radi           │                     │
   zaif mavzular               │                     │
      │                        │                     │
   «Kurs haqida»               │                     │
      ├────────────────────────┼──────────────→ suhbat, kelishuv
      │                        │                     │
      │                        │              /ber @user prem_3m
      │←───────────────────────┼─────────────────────┤
   🎉 Premium ochildi          │                     │
      │                        │                     │
   video + cheksiz test        │                     │
```
