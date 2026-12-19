UZZEHN ARCHA — Yangi yil bilim o‘yini (Milliy sertifikat). To‘liq, ishlaydigan, chiroyli mahsulot yarating.

ISH PAPKASI: /opt/uzzehn-archa (faqat shu yerga yozing). Savollar: data/savollar.json (31 080 ta, maydonlar: fan[history|physics|geography|biology|math], topic, mavzu, id, q, o=[{id,text}], a=to‘g‘ri id, e=izoh, lv, ta=urinishlar, ca=to‘g‘ri urinishlar). Boshqa hech narsaga tegmang: nginx, systemd, boshqa servislar, /opt dagi boshqa papkalar, production botlar. Internetdan paket o‘rnatmang — kerakli paketlar /opt/uzzehn-archa/venv da bor (fastapi, uvicorn, pillow, pytest, httpx, jinja2).

G‘OYA: «Archa» o‘yini (O‘zbekistonda 6 kunda 3 mln o‘yinchi) mexanikasi — o‘yinchi havola yaratadi, do‘stlari javob beradi, eng ko‘p to‘g‘ri javob bergan archa tepasiga chiqadi. Biz uni Milliy sertifikatga moslaymiz. Maqsad — virusli tarqalish (har o‘yinchi o‘z archasini yaratib do‘stlariga yuborishi) va @uzzehn_bot ga foydali o‘tish. Reklama ohangi yo‘q.

BITTA BOSH MENYUDA 3 REJIM:
1) «Bilim archasi» — yaratuvchi ism + fan tanlaydi; tizim 10 ta savol tanlaydi (har xil mavzulardan; empirik to‘g‘ri javob ulushi ca/ta 0.40–0.85 bo‘lganlar ustun, ta<5 bo‘lsa ham ishlatsa bo‘ladi; formulali yoki juda uzun savollardan qoching). Yaratuvchi avval o‘zi javob beradi (uning natijasi ham archada). Havola: /a/<6 belgili kod>.
2) «Meni qanchalik bilasan?» — yaratuvchi 7 ta shaxsiy savolga (tayyor ro‘yxatdan, har birida 4 variant; o‘zi to‘g‘ri variantni belgilaydi) + tizim tanlagan fan bo‘yicha 3 ta savol. Shaxsiy savollar ro‘yxati (12–15 ta, yengil, xavfsiz): sevimli fan, orzudagi soha, imtihonda qaysi fan qiyin, sevimli fasl, kitob/kino janri, ertalab yoki kechqurun o‘qish, choy yoki kofe va h.k. Manzil, telefon, familiya, maktab raqami, yosh SO‘RALMAYDI.
3) «Sinf archasi» — o‘qituvchi yoki sinf sardori sinf nomi («11-B sinf») + fan tanlaydi; 10 ta savol; a’zolar havola orqali ism bilan qo‘shiladi; reyting archada; yaratuvchiga maxsus «o‘qituvchi ko‘rinishi» havolasi (/a/<kod>?k=<yashirin kalit>): sinf bo‘yicha eng ko‘p xato qilingan mavzular, har savol bo‘yicha to‘g‘ri javob foizi.

O‘YINCHI OQIMI: havola → ism (faqat ism, 2–20 belgi; Telegram WebApp ichida bo‘lsa initDataUnsafe.user.first_name bilan avtoto‘ldirish) → 10 savol birma-bir (katta tugmalar, progress 1/10) → natija: x/10, archadagi o‘rni, archa ko‘rinishi; to‘g‘ri javoblar va qisqa izohlar (faqat yuborilgandan keyin); xato qilingan mavzular ro‘yxati.
Natija ekranida 3 tugma (shu tartibda): 1) «O‘z archangni yarat» (eng katta, oltin) 2) «Bepul namuna: eng qiyin 2 mavzu» — fan bo‘yicha: history→https://t.me/karimovtarixchi/1982, physics→https://t.me/ruziyevakramfizika1/1786, geography→https://t.me/geograffurqat/884 (math/biology uchun ko‘rinmaydi) 3) «Har kuni 50 ta bepul test — @uzzehn_bot» → https://t.me/uzzehn_bot?start=archa_<kod>. Tashqi havolalar /go/<tur>?a=<kod> orqali (bosishni sanab 302).
Bir o‘yinchi bitta archada bir marta o‘ynaydi (cookie + localStorage; qayta kirsa natijasini ko‘radi).

ARCHA KO‘RINISHI (asosiy «wow»): tungi to‘q ko‘k osmon, qor yog‘ishi animatsiyasi, yarim oy, tepada porlovchi yulduz; yashil archa (SVG yoki Canvas), shariklar ustida o‘yinchilar ismlari — eng yuqori ball tepada (teng bo‘lsa — avval javob bergan); pastda «Kim tepada?» ro‘yxati (🥇🥈🥉, ball x/10). Sarlavha lentasi: «<Ism>ning archasi». Mobil 9:16 uchun ideal, kompyuterda markazda telefon kengligida. Animatsiyalar silliq, past quvvatli telefonda ham tez.

ULASHISH: «Do‘stlarga yuborish» — Telegram share (https://t.me/share/url?url=...&text=...), havolani nusxalash, «Story uchun rasm» — serverda Pillow bilan 1080×1920 PNG: archa, top-5 ism, «Meni yengib ko‘r!», havola matni; kesh (archa o‘zgarsa yangilanadi). Open Graph meta (og:title, og:image — 1200×630 archa rasmi).

BOSH MENYU: «Yangi yil archasi» sarlavhasi, qisqa izoh («Do‘stlaring seni qanchalik yaxshi biladi — fanni-chi?»), 3 rejim kartasi, «Qanday o‘ynaladi» 3 qadam, pastda haqiqiy hisoblagich «N kishi o‘ynadi» (faqat bazadagi haqiqiy son; 100 dan kam bo‘lsa ko‘rsatilmaydi). Kichik UZZEHN belgisi. To‘qilgan raqam, soxta sharh, soxta shoshiltirish yo‘q.

DIZAYN: premium, bayramona: navy #0C112F, oltin #D9962E, archa yashili, oq; fan aksentlari: tarix #D9962E, fizika #38BDF8, geografiya #2DD4BF, biologiya #84CC16, matematika #A78BFA. Shrift Inter (/usr/share/fonts/opentype/inter dan static’ga nusxalab, tashqi CDN yo‘q). O‘zbek lotin, tabiiy til, o‘/g‘ to‘g‘ri belgi.

TEXNIK: FastAPI + uvicorn, SQLite WAL (data/archa.db), savollar xotirada. Front — vanilla JS/HTML/CSS, /static, kesh sarlavhalari. To‘g‘ri javoblar javob yuborilmaguncha mijozga berilmaydi; ball serverda. IP rate-limit (yaratish ≤10/soat, javob ≤60/soat). Ism filtri (havola, @, so‘kinish yo‘q). Kod 6 belgi (0/O/1/l siz). Servis 127.0.0.1:8740 (app:app); systemd unit matnini deploy/uzzehn-archa.service ga yozing (o‘rnatmang). Admin statistika: /stats?k=<ARCHA_ADMIN_KEY> (data/.env, chmod 600, chiqarmang). BASE_URL env (standart https://archa.5-189-186-153.sslip.io). 50+ so‘rov/soniya ko‘tarsin (oddiy yuklama testi).

SIFAT: pytest (3 rejim yaratish, o‘ynash, ball, takroriy o‘yin bloki, rate-limit, story va og rasm, /go). Hammasi o‘tsin. Sinov uchun uvicorn’ni fon jarayonida 8741 portda ishga tushirib tekshiring va to‘xtating. Imlo xatosiz.

NATIJA: README.md, deploy/uzzehn-archa.service, oxirida STATUS faylga DONE va YAKUN.md (qisqa o‘zbekcha: nima qilindi, test natijalari, qolgan ishlar).
