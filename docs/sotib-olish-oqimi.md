# Kurs sotib olinganda nima bo'ladi

> Bu hujjat **kodda haqiqatan bor** oqimni tasvirlaydi (2026-08-11 holati).
> Manba: `bot/handlers/sotuv/premium.py`, `promocode_user.py`, `bot/services/oquv/test_engine.py`.
> Rejalashtirilgan, lekin hali yozilmagan narsalar oxirida alohida ajratilgan.

---

## Ikki xil kirish yo'li bor

Botda kursga kirishning **ikkita** mustaqil yo'li mavjud:

| Yo'l | Kim uchun | Natija |
|---|---|---|
| **To'lov** (`/premium`) | oddiy xaridor | `role='premium'`, muddat bilan |
| **Promokod** (`/code`) | test topshirib kirganlar | promokod testi ochiladi |

---

## 1-yo'l: To'lov orqali

### Qadam 1 — paket tanlash

Foydalanuvchi `/premium` bosadi va to'rt paketdan birini tanlaydi
(`premium.py: PACKAGES`):

| Kod | Paket | Narx | Muddat |
|---|---|---|---|
| `prem_1m` | Premium 1 oy | 199 000 so'm | 30 kun |
| `prem_3m` | Premium 3 oy | 499 000 so'm | 90 kun |
| `prem_6m` | Premium 6 oy | 899 000 so'm | 180 kun |
| `prem_12m` | Premium 12 oy | 1 599 000 so'm | 365 kun |

Tanlangan zahoti bazada `payments` yozuvi yaratiladi:
`status='pending_payment'`.

### Qadam 2 — pul o'tkazish

Bot karta raqamini ko'rsatadi (`.env` dagi `PAYMENT_CARD`) va to'lov ID beradi.
**To'lov bot ichida emas** — foydalanuvchi kartaga o'zi o'tkazadi.

### Qadam 3 — chek yuborish

Foydalanuvchi chek rasmini botga yuboradi. Bot:
- rasm `file_id` sini `payments.receipt_file_id` ga saqlaydi
- statusni `pending_review` ga o'tkazadi
- **barcha adminlarga** chek rasmini «Tasdiqlash / Rad etish» tugmalari bilan
  yuboradi

### Qadam 4 — admin tasdiqlaydi

Admin «Tasdiqlash» ni bosganda ketma-ketlik:

1. **Atomik qulf** — `UPDATE ... WHERE status='pending_review'`.
   Ikki admin bir vaqtda bossa yoki bitta admin ikki marta bossa, faqat
   bittasi o'tadi (`rowcount==1`). Ikki marta premium berilishi va ikkita
   kanal linki chiqishi shu bilan oldi olingan.
2. `payments.status='verified'`, `activated_at`, `expires_at` yoziladi
3. Foydalanuvchida `role='premium'`, `premium_until = hozir + paket kunlari`
4. **Yopiq kanalga bir martalik taklif linki** yaratiladi
   (`create_chat_invite_link`, `member_limit=1`)
5. Foydalanuvchiga tabrik xabari + kanal linki + birinchi qadamlar

Admin «Rad etish» ni bossa: `status='rejected'`, foydalanuvchiga sabab bilan
xabar va qayta urinish taklifi.

---

## 2-yo'l: Promokod orqali

`/code` yoki chatga promokodni yozish (`promocode_user.py`).

1. Kod tekshiriladi — mavjudmi, muddati o'tmaganmi, limiti tugamaganmi
2. Kodga biriktirilgan **test** ochiladi (`promocode_tests`)
3. Foydalanuvchi savollarga javob beradi (`promocode_attempts` da yoziladi)
4. Test yakunida natija chiqadi va urinish yopiladi
5. Qayta urinish — promokod sozlamasiga bog'liq

Bu yo'l to'lovdan mustaqil: promokod **testga** kirish beradi, avtomatik
premium bermaydi.

---

## Premium nima ochadi

Kirish nazorati bitta funksiyada (`test_engine.py: is_premium`):

```python
def is_premium(user) -> bool:
    if user.role == "admin":                       # admin doim ochiq
        return True
    if user.premium_until and user.premium_until > datetime.utcnow():
        return True
    return False
```

Ya'ni **muddat o'tishi bilan kirish avtomatik yopiladi** — alohida ish
talab qilinmaydi.

Bu tekshiruv 34 joyda ishlatiladi:

| Bo'lim | Nechta joyda |
|---|---|
| `journey.py` — adaptiv o'quv sikli | 8 |
| `ai_handlers.py` — AI tutor | 7 |
| `common.py` — asosiy menyu | 6 |
| `test_engine.py` — test tanlash | 5 |
| `placement.py` — daraja aniqlash | 3 |
| `tests.py`, `mock_test.py`, `karaoke.py` | 5 |

---

## Ma'lumot qayerda saqlanadi

| Jadval | Nima |
|---|---|
| `payments` | har to'lov: paket, summa, chek, status, muddat, kim tasdiqlagani |
| `users.role` | `user` / `premium` / `admin` |
| `users.premium_until` | kirish qachon yopilishi |
| `promocodes`, `promocode_attempts` | promokod va urinishlar |

---

## Oqimning kuchli joylari

- **Ikki marta tasdiqlash mumkin emas** — atomik `UPDATE` guard'i bor
- **Kanal linki bir martalik va shaxsiy** (`member_limit=1`)
- **Muddat avtomatik tugaydi** — qo'lda o'chirish shart emas
- **Admin xabari HTML-xavfsiz** — foydalanuvchi ismidagi `<`, `&` belgilari
  bildirishnomani buzmaydi (ilgari buzardi va admin xabar olmasdi)

---

## Ochiq muammolar — halol ro'yxat

### 1. To'lov qo'lda tasdiqlanadi

Hech qanday to'lov tizimi ulanmagan (Payme, Click, Stars). Admin har chekni
ko'zi bilan ko'radi. Kechasi to'lagan odam ertalabgacha kutadi.

Bot API 10.2 da **Telegram Stars** va **davriy obuna** bor — ular ulansa
tasdiqlash umuman kerak bo'lmaydi.

### 2. Muddat tugashi haqida ogohlantirish yo'q

`premium_until` o'tgan zahoti kirish yopiladi, lekin foydalanuvchi buni
oldindan bilmaydi. «3 kun qoldi» kabi eslatma yo'q va uzaytirish taklifi ham
yuborilmaydi — bu to'g'ridan-to'g'ri yo'qotilgan daromad.

### 3. Muddat tugaganda kanaldan chiqarilmaydi

Premium tugaydi, lekin odam yopiq kanalda qolaveradi. Kanaldan chiqarish
kodi yo'q.

### 4. Narx uch joyda har xil

| Manba | Narx |
|---|---|
| `premium.py` | 199 000 / 499 000 / 899 000 / 1 599 000 |
| `ISHLAR_ROYHATI.md` | «999k/1399k/1999k vs 449k — chalkash» |
| Sayt (`landing/`) | narx umuman ko'rsatilmagan |

`ISHLAR_ROYHATI.md` da bu «eng muhim, hal qilinmagan» deb belgilangan.

### 5. Sayt va bot bog'lanmagan

`landing/premium.html` telefon raqamini `/api/lead` ga yuboradi va odamni
Telegramga jo'natadi. Lekin:
- lead bilan bot foydalanuvchisi **bog'lanmaydi** — kim saytdan kelgani
  bilinmaydi
- backend hali javob bermayapti (`DEPLOY.md` ga qarang)

### 6. Fanlar bo'yicha ajratilmagan

Premium — **hamma fanga birdan**. Bugun uch fan qo'shildi (matematika,
fizika, tarix), lekin «faqat fizikaga obuna» degan imkoniyat yo'q.
Paketlar ham fanni bilmaydi.

---

## Qisqacha ketma-ketlik

```
/premium → paket tanlash → payments (pending_payment)
    ↓
kartaga pul o'tkazish (bot tashqarisida)
    ↓
chek rasmi → payments (pending_review) → adminlarga bildirishnoma
    ↓
admin «Tasdiqlash» → atomik guard → verified
    ↓
role='premium', premium_until=+N kun
    ↓
bir martalik kanal linki + tabrik xabari
    ↓
premium_until o'tgach — kirish avtomatik yopiladi
```
