# 8-sinf O‘zbekiston tarixi — qisqa vertikal video (UZZEHN Manager / Claude navbati uchun)

Manba: foydalanuvchi yo‘riqnomasi «UZZEHN video ishlab chiqarish — Claude uchun» (15.11.2026), shu serverga moslangan.
Loyiha: 8-sinf O‘zbekiston tarixi qisqa vertikal videolari (Instagram Reels / YouTube Shorts / Telegram).
Hisobotlar o‘zbekcha, qisqa. Kodni qayta yozma — mavjud modullarni chaqir. Ishlamagan narsani «ishladi» dema.

## 0. Joylashuv (shu server)
- Kod: `/opt/uzzehn-video/tarix8/` (setup.sh, build.py, uzv/, episodes/, assets/, reports/, out/, .claude/skills/).
  **build.py yo‘q bo‘lsa — hech narsa yaratma, TUGADI ga «kod o‘rnatilmagan» deb yoz va to‘xta.**
- Muhit: `/opt/uzzehn-video/tarix8/venv` (setup.sh bir marta). Boshqa venv’larga (`/opt/uzzehn-video/venv`, manim, mc) tegma.
- Faktlar manbai (faqat o‘qish): `/opt/claude-navbat/manba/kitob/tarix_08_ozbekiston.txt`,
  `/opt/claude-navbat/manba/tarix_uzzehn/qollanma/` (8-sinf mavzulari). Vazifa matnida berilgan matn bo‘lsa — u ustun.
- Natija: vazifa papkasidagi `natija/` ga nusxa — `<epizod>.mp4`, `preview.png`, 4–6 kalit kadr (jpg), QA hisobot, post matni (`post.txt`).

## 1. O‘rnatish (bir marta)
`cd /opt/uzzehn-video/tarix8 && python3 -m venv venv && . venv/bin/activate && bash setup.sh` — ffmpeg, FluidSynth, Edge TTS, MiDaS (chuqurlik), Natural Earth xarita qatlamlari.
setup.sh paketlarni `pip` bilan o‘rnatadi — **faqat venv faollashtirilgan holda** ishga tushir (tizim Python’iga torch/manim o‘rnatilmasin: bu serverdagi boshqa loyihalar buziladi).
Tekshiruv: `venv/bin/python build.py t8_04_q2 --preview` → `reports/t8_04_q2_preview.png` ni ko‘r.
Agent-proxy muhiti bo‘lsa, `uzv/tts.py` `~/.ccr/ca-bundle.crt` ni o‘zi ishlatadi (bu serverda odatda kerak emas).

## 2. Yangi video — 5 qadam
1. **Ssenariy** — `episodes/_SHABLON.py` dan nusxa: `episodes/t8_<mavzu>_q<qism>.py`.
   - `LINES` — har gap alohida qator. Faktlar FAQAT UZZEHN qo‘llanmasi / darslikdan (0-bo‘limdagi manbalar). O‘zingdan fakt qo‘shma.
   - Raqamlar oddiy yoziladi (normalizator o‘qiydi: «1221-yil», «45 minglik», «XIII asr»). Maxsus o‘qilish: `[ko‘rinadi|aytiladi]`.
   - Hissiyot: gap boshida `{sir} {xavotir} {hayrat} {qatiyat} {galaba} {iliq}`.
   - Tuzilish: hook → «Oldingi qismda» → voqea → asosiy fakt → «Esda tuting» → test (4 variant, to‘g‘ri javob ko‘rsatilmaydi, harflari aralash) → «Keyingi qismda».
2. **Rasmlar** — `assets/approved_images/` dagi ChatGPT rasmlari (nomlar `assets/image_prompts/CHATGPT_MASTER_10_VIDEO.txt` dagidek).
   Server ChatGPT rasmini o‘zi yarata olmaydi: kerakli rasm yo‘q bo‘lsa — rasm nomlari va promptlar ro‘yxatini TUGADI ga yoz va to‘xta (foydalanuvchi yuklaydi).
   - 4-mavzu 3-qism «Sind daryosi» rasmlari: `T04_q3_R10_saf.png`, `T04_q3_R11_jarlik.png`, `T04_q3_R12_keshik.png`,
     `T04_q3_R13_chingiz.png`, `T04_q3_R14_narigi.png` (promptlar — CHATGPT_MASTER_10_VIDEO.txt, «VIDEO 1» bo‘limi).
   - Eslatma: modulda `T4Q2_R7_parvon.png` va `T4Q2_R8_nizo.png` bir xil fayl (md5 teng) — 2-qism qayta yig‘ilsa, R8 uchun alohida rasm kerak.
3. **Sahnalar** — `scenes()` ro‘yxati, har biri gap indeksiga bog‘langan (`at`):
   - `img` — rasm + 2.5D kamera: `keys=[(0..1, cx, cy, zoom), ...]`, `titles=[{text, y, at, size, col, until}]`, `bum`.
   - `map` — tarixiy xarita: `cam=[(lat, lon, zoom) bosh, oxir]`, `routes`, `pulse`, `titles` (y≈450–540), `note="Yo‘nalish taxminiy"`.
   - `esda`, `quiz`, `end` — qorong‘ilashgan rasm ustida, panelsiz.
   - Vaqt havolalari: `("s", gap)`, `("s", gap, +dt)`, `("w", gap, "so‘z_boshi")`.
4. **Oldindan ko‘rish** — `venv/bin/python build.py <epizod> --preview` → `reports/<epizod>_preview.png` ni Read bilan ko‘r: matn kesilmaganmi, yozuvlar to‘qnashmaganmi, yuz/ot kadrdan chiqmaganmi. Muammo bo‘lsa — tuzat va qayta preview.
5. **Render** — `nice -n 10 venv/bin/python build.py <epizod>` → `out/<epizod>/<OUTNAME>`; oxirida avtomatik QA — **PASS bo‘lishi shart**. 4–6 kalit kadrni Read bilan ko‘rib, `natija/` ga nusxala.

## 3. Qat’iy qoidalar
- Ovoz: `tarix_diktor` (Edge Sardor, −3%, EFFEKTSIZ) — foydalanuvchi tasdiqlagan. Pitch/vibrato/reverb qo‘shma.
- Ramka, kartochka, panel YO‘Q. Matn faqat soya bilan. Raqamlar ≤ 100 px.
- Brend: yuqorida ustoz avatari + @karimovtarixchi, Z logo + @uzzehn_bot (`assets/brand/`), oxirida kattaroq.
- Badiiy rasmlar «Badiiy tasvir» belgisi bilan; xaritada «Yo‘nalish taxminiy».
- Kamera: parallaks `par` ≤ 20, pan ≤ rasm kengligining 12% (aks holda «arvoh» izlar chiqadi).
- Inson bahosini o‘ylab topma; ovoz, musiqa va badiiy sifatni foydalanuvchi tasdiqlaydi.

## 4. UZZEHN Manager qoidalari (ustun)
- **Joylash yo‘q.** Instagram/Telegram/YouTube ga hech narsa yuborilmaydi (OUTBOUND va CHANNEL_PUBLISHING o‘chiq).
  Faqat fayl tayyorlanadi; joylash — foydalanuvchining aniq «ha»si bilan, alohida.
- Production bot serveriga (173.212.202.8) va @uzzehn_bot bazasiga tegma.
- Secretlar (.env, tokenlar, kalitlar) hech qayerga yozilmaydi. GitHub’ga push yo‘q.
- Render og‘ir: bir vaqtda bitta video; `nice -n 10`. Diskda joy kam bo‘lsa — eski `out/*/tmp` larni tozala, boshqa loyihalarga tegma.
- Rasm, ovoz yoki manba yetishmasa — taxmin qilma, nima yetishmasligini TUGADI ga aniq yoz.

## 5. Fayllar xaritasi
`uzv/normalize.py` talaffuz · `uzv/tts.py` ovoz presetlari · `uzv/music.py` musiqa (FluidR3, MIT) · `uzv/mix.py` ducking + −14 LUFS ·
`uzv/subs.py` subtitr · `uzv/parallax.py` MiDaS 2.5D · `uzv/histmap.py` tarixiy xarita · `uzv/episode_v3.py` sahna dvigateli ·
`uzv/visual_qa.py` QA · `build.py` universal yig‘uvchi · `.claude/skills/` loyiha skill’lari.

## 6. TUGADI hisoboti
Epizod nomi va davomiyligi · QA natijasi (PASS/FAIL) · natija/ dagi fayllar · ishlatilgan manba (fayl va mavzu) ·
yetishmagan narsa (rasm, fakt, ovoz) · keyingi qism uchun taklif. «Joylandi» deb yozilmaydi — joylash qilinmaydi.
