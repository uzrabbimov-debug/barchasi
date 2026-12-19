# YouTube kaliti va kanalni ochish

Botdagi video quvuri tayyor, lekin **uchta maxfiy qiymat** kelmaguncha
jim turadi (`bot/services/kontent/youtube.py: sozlangan()`):

```
YOUTUBE_CLIENT_ID=
YOUTUBE_CLIENT_SECRET=
YOUTUBE_REFRESH_TOKEN=
```

Quyida shu uchtasi qayerdan olinishi va kanal qanday ochilishi yozilgan.
Hammasi bir marta qilinadi, taxminan 20–30 daqiqa.

---

## 0. Avval bir narsani aytib qo'yay

**YouTube'da «yopiq kanal» degan narsa yo'q.** Yopiqlik kanalga emas,
har bir videoga alohida beriladi. Bizda tanlangan rejim — `unlisted`:

| rejim | kim ko'radi |
|---|---|
| `public` | hamma, qidiruvda ham chiqadi |
| `unlisted` | **havolasi borlar** — qidiruvda chiqmaydi |
| `private` | faqat siz nomma-nom ruxsat bergan Google hisoblari (ko'pi 50 ta) |

`private` bizga to'g'ri kelmaydi: o'quvchilar Google bilan kirmaydi,
ya'ni videoni umuman ocholmasdi. Shuning uchun `unlisted`.

> Buning narxi bor: **unlisted havola bir marta tarqab ketsa, uni
> qaytarib bo'lmaydi.** Telegram nusxasidagi `protect_content` himoyasi
> YouTube'da yo'q. Qaror sizniki (06.09.2026), shunchaki yodda tursin.

---

## 1. Kanal ochish

Kanalni **Brand Account** (brend hisobi) qilib oching. Oddiy shaxsiy
kanal bitta Google hisobiga mixlanadi: ertaga o'sha hisobga kirish
yo'qolsa, kanal ham yo'qoladi. Brend hisobiga esa keyin boshqa
odamlarni egа/menejer qilib qo'shsa bo'ladi.

1. Loyiha uchun alohida Google hisobi oching (masalan
   `uzzehn.video@gmail.com`). Shaxsiy pochtangizni ishlatmang.
2. Shu hisob bilan <https://www.youtube.com> ga kiring.
3. O'ng yuqoridagi rasm → **Settings** → **Add or manage your
   channel(s)** → **Create a new channel** → nomini yozing
   (masalan «UZZEHN Darslar»). Bu brend kanal bo'ladi.
4. **Kanalni tasdiqlang:** <https://www.youtube.com/verify> — telefon
   raqami bilan. Tasdiqlanmagan kanal **15 daqiqadan uzun video
   ko'tarmaydi**, bizning dars videolari esa ko'pincha undan uzun.
5. Xohlasangiz Settings → Channel → Advanced'da kanalni qidiruvdan
   ancha yashirib qo'yasiz, lekin bu shart emas — videolar allaqachon
   `unlisted`.

Keyinchalik egalikni bo'lishish uchun: Settings → **Permissions** →
Invite → *Manager* / *Owner*.

---

## 2. `CLIENT_ID` va `CLIENT_SECRET`

Bularni YouTube emas, **Google Cloud Console** beradi. **Muhim: 1-bandda
ochgan o'sha kanalning Google hisobi bilan kiring**, boshqasi bilan
emas — aks holda video boshqa kanalga ketadi.

1. <https://console.cloud.google.com> → yuqoridagi loyiha ro'yxati →
   **New Project** → nomi `uzzehn-video` → **Create**.
2. Chapdagi menyu → **APIs & Services** → **Library** → qidiruvga
   `YouTube Data API v3` → ustiga bosing → **Enable**.
3. **APIs & Services** → **OAuth consent screen**:
   - User Type: **External** → Create
   - App name: `UZZEHN`, support email va developer email: o'sha hisob
   - **Scopes** → *Add or remove scopes* → qo'lda qo'shing:
     `https://www.googleapis.com/auth/youtube.upload`
   - **Test users** → o'sha Google hisobini qo'shing
   - Saqlang.
4. **Muhim qadam.** OAuth consent screen sahifasida holat
   **«Testing»** turgan bo'lsa, **Publish app** tugmasini bosib uni
   **«In production»** ga o'tkazing.

   > Nega: *Testing* rejimida Google bergan `refresh_token` **7 kundan
   > keyin o'ladi** va yuklash to'satdan to'xtaydi. Buni oldindan
   > qilmasangiz, bir hafta o'tib «nega ishlamay qoldi» degan savol
   > chiqadi. Ishlab chiqarish rejimida token muddatsiz.
   >
   > «Tekshiruvdan o'tmagan ilova» ogohlantirishi chiqishi mumkin —
   > o'zimiz uchun, bitta hisob uchun bu muammo emas: *Advanced* →
   > *Go to UZZEHN (unsafe)* deb o'tib ketasiz.

5. **APIs & Services** → **Credentials** → **Create Credentials** →
   **OAuth client ID** → Application type: **Desktop app** → nomi
   `uzzehn-bot` → **Create**.
6. Chiqqan oynada ikkita qiymat bo'ladi — o'shalar:
   - **Client ID** → `YOUTUBE_CLIENT_ID`
     (`123456789-abcdef.apps.googleusercontent.com` ko'rinishida)
   - **Client secret** → `YOUTUBE_CLIENT_SECRET`
     (`GOCSPX-...` ko'rinishida)

---

## 3. `REFRESH_TOKEN`

Bu qiymatni Google faqat **siz brauzerda ruxsat berganingizda** beradi,
shuning uchun uni serverda emas, o'z kompyuteringizda olasiz. Buning
uchun skript yozilgan:

```bash
python tools/video/youtube_token.py <CLIENT_ID> <CLIENT_SECRET>
```

Nima bo'ladi:

1. Brauzer ochiladi → **1-bandda ochgan kanalning Google hisobini**
   tanlaysiz (agar brend kanal bo'lsa, ro'yxatdan **kanal nomini**
   tanlang — bu video qaysi kanalga tushishini hal qiladi).
2. Ogohlantirish chiqsa: *Advanced* → *Go to UZZEHN (unsafe)*.
3. «Yuklash» ruxsatini berasiz.
4. Terminalda tayyor uchta qator chiqadi.

Skript hech qayerga hech narsa yubormaydi: u faqat Google bilan
gaplashadi va natijani ekranga bosadi.

Agar `refresh_token` kelmasa — sabab deyarli har doim bitta: shu hisobga
ilgari ruxsat berilgan. <https://myaccount.google.com/permissions> dan
ilovani o'chirib, qaytadan ishga tushiring.

---

## 4. Serverga qo'yish

```bash
ssh -i ~/.ssh/uzzehn_deploy root@<server>
nano /root/uzzehn/.env
```

Oxiriga uchta qatorni qo'shing (`YOUTUBE_KUNLIK` ixtiyoriy):

```
YOUTUBE_CLIENT_ID=123456789-abcdef.apps.googleusercontent.com
YOUTUBE_CLIENT_SECRET=GOCSPX-...
YOUTUBE_REFRESH_TOKEN=1//0g...
YOUTUBE_KUNLIK=6
```

Keyin:

```bash
systemctl restart uzzehn_bot
journalctl -u uzzehn_bot -n 20 | grep -i youtube
```

Log'da `Video navbati ishga tushdi (kuniga 6 ta)` chiqishi kerak.
Ilgarigi `YouTube sozlanmagan — video navbati o'chiq` yozuvi
yo'qoladi.

Botda tekshirish: **`/youtube`** — navbatda / yuklandi / bugungi hisob /
katta / xato ko'rinadi.

---

## 5. Nimalarni yodda tuting

**Kuniga ~6 ta video.** Google kunlik 10 000 birlik kvota beradi, bitta
yuklash 1600 birlik oladi. `YOUTUBE_KUNLIK=6` shundan kelib chiqqan.
Ortiqchasi **yo'qolmaydi** — navbatda qolib, ertasiga ketadi. Kvotani
oshirish so'rovi Cloud Console → *IAM & Admin* → *Quotas* orqali
yuboriladi, lekin javob haftalab kelishi mumkin.

**20 MB chegarasi.** Telegram Bot API undan kattasini botga bermaydi —
bu bizning kodimiz emas, API cheklovi. Bunday video `katta` deb
belgilanadi, Telegram'da qolaveradi va o'quvchi uchun hech narsa
o'zgarmaydi. Butunlay yechish uchun o'z Bot API serverimizni ko'tarish
kerak (aytgan edim, kerak bo'lsa qilaman).

**Telegram nusxasi hech qachon o'chirilmaydi.** YouTube tushsa yoki
kanal bloklansa bot eski yo'l bilan videoni o'zi beradi.

**Bu uch qiymat hech qachon git'ga yoki chatga tushmasin.** Ular faqat
serverdagi `.env` da yashaydi. Tasodifan tarqab ketsa: Cloud Console →
Credentials → mijozni o'chirib, yangisini yarating (eski token shu
zahoti kuchini yo'qotadi).

**Eski 74 ta video.** Ular avtomatik ko'chmaydi — hozircha faqat yangi
yuklanganlari navbatga tushadi. Eskilarini ham ko'chirishni aytsangiz,
navbatga qo'yaman: kuniga 6 tadan, taxminan 12 kun.
