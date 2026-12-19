# 🔴 OBS bilan JONLI EFIR — YouTube va Telegram (to'liq qo'llanma)

> OBS Studio (bepul) orqali sifatli jonli efir. Telefondan ko'ra professional: ekran, kamera, slayd, formula — hammasi.

---

## 0. TAYYORGARLIK (bir marta)
- [ ] **OBS Studio** o'rnatilgan (obsproject.com — bepul)
- [ ] Kamera + mikrofon ulanган va ishlaydi
- [ ] Internet **barqaror** (yuklash/upload tezligi ≥ 5 Mbps — speedtest.net)
- [ ] Yorug'lik + toza fon

---

## 1. OBS ASOSIY SOZLASH

### Sahna (Scene) va manbalar (Sources)
1. **Sources** (pastда) → **+** bosib qo'shing:
   - **Video Capture Device** — kameraingiz (yuzingiz)
   - **Audio Input Capture** — mikrofon
   - **Display Capture** yoki **Window Capture** — ekran/doska ko'rsatish uchun (ixtiyoriy)
   - **Image** — logo/banner (ixtiyoriy)
2. Kamera va ekranni sichqoncha bilan joylashtiring (masalan kamera burchakda, ekran katta)

### Sifat sozlamalari (Settings → Output va Video)
**Settings → Output** (Mode: Simple):
- **Video Bitrate:** 2500–4000 kbps (internet sekin bo'lsa 2500)
- **Encoder:** NVENC (agar Nvidia karta bo'lsa — yaxshiroq) yoki x264
- **Audio Bitrate:** 128–160

**Settings → Video:**
- **Base (Canvas):** 1920×1080
- **Output (Scaled):** 1280×720 (sekin internet) yoki 1920×1080
- **FPS:** 30

**Settings → Audio:** mikrofon to'g'ri tanlanган bo'lsin.

---

## 2. YOUTUBE'ga jonli efir

### A yo'l — akkaunt ulash (oson)
1. OBS → **Settings → Stream**
2. **Service:** `YouTube - RTMPS`
3. **Connect Account** → YouTube'ga kirib ruxsat bering
4. OBS oynasida "Manage Broadcast" → sarlavha/tavsif yozib, efir yarating
5. **Start Streaming** bosing

### B yo'l — Stream Key bilan (qo'lда)
1. **studio.youtube.com** → **Create → Go Live**
2. **Stream** bo'limи → **Stream key**ни nusxalang
3. OBS → Settings → Stream → Service: `YouTube` → **Stream Key**ни joylang
4. **Start Streaming** → YouTube Studio'да efir ko'rinadi → **Go Live**

> ⚠️ Yangi kanalда jonli efir uchun: telefon raqам tasdiqlash + ba'zан 24 soat kutish kerak.

---

## 3. TELEGRAM kanalga jonli efir (RTMP)

Telegram **kanal**ида RTMP orqali OBS'дан efir qilsa bo'ladi:
1. Telegram → **kanalingizни** oching → kanal nomiga bosing
2. **⋮ (menyu)** → **"Start Live Stream"** (yoki "Video Chat" → "Start Streaming")
3. **"Stream with…"** / **"Stream with Other Apps"** ni tanlang
4. Telegram sizга **2 narsa** beradi:
   - **Server URL** (`rtmps://...` yoki `rtmp://...`)
   - **Stream Key**
5. OBS → **Settings → Stream**:
   - **Service:** `Custom...`
   - **Server:** Telegram bergan Server URL
   - **Stream Key:** Telegram bergan kalit
6. OBS → **Start Streaming**
7. Telegram'да efir boshlanadi → obunachilar ko'radi

> 📌 Telegram efirни to'xtatish: Telegramда **"End Live Stream"**.

---

## 4. IKKALASIGA BIR VAQTДА (YouTube + Telegram)

⚠️ **OBS o'zи faqat BITTA joyga uzatadi.** Ikkalasига birдан — 2 yo'l:

### A yo'l — obs-multi-rtmp plagin (bepul, kompда)
1. **obs-multi-rtmp** plaginини o'rnating (github'дан, OBS uchun)
2. OBS'да yangi panel chiqadi → har bir nishonni (YouTube + Telegram) alohida qo'shasiz (Server + Key)
3. Ikkalasини birga **Start** qilasiz
- ➕ Bepul · ➖ internet 2× yuklanadi (tezlik yetarli bo'lsin)

### B yo'l — Restream.io (oson, brauzер orqali)
1. **restream.io** да ro'yxatdan o'ting (bepul tarif bor)
2. YouTube + (boshqa) kanallarни ulang
3. OBS → Settings → Stream → Service: `Restream.io` → kalitни joylang
4. Restream bitta efirни bir nechta joyga tarqatadi
- ➕ Internet 1× · ➖ Telegram'ни to'g'ridan-to'g'ri qo'llamайди (asosan YouTube/IG/FB)

> 💡 **Tavsiya:** boshlash uchun — **bitta** joyga (YouTube YOKI Telegram) qiling. Ikkalasига birдан keyinroq (multi-rtmp).
> Sizning auditoriya asosан Telegramда → **Telegram**дан boshlash mantiqan to'g'ri.

---

## 5. EFIR PAYTИДА (maslahat)
- Birinchi 1-2 daqiqа odam yig'ilguncha kuting
- Izohларни ekranда ko'rsating (OBS'да yoki ikkinchi monitorда)
- Doska/ekran almashtirish — sahnani oldindan tayyorlang
- Ovoz > tasvir: mikrofon sifati eng muhim

---

## 6. ❌ XATO QILMANG
- Internet sekin → bitrate'ни **kamaytiring** (2500), 720p qiling
- Stream Key'ни **hech kimга bermang/ko'rsatманг** (boshqalar efiringизни egallaydi)
- Test qilmasdan jonli efir — avval **30 soniya test efir** qiling
- Ikkalasига birдан, lekin internet zaif → ikkalasи ham uziladi. Avval bitта.

---

## ✅ XULOSA
- **YouTube:** Settings → Stream → YouTube → Connect/Key → Start
- **Telegram:** kanal → Start Live Stream → "Stream with" → Server+Key → OBS Custom → Start
- **Ikkalasи birдан:** obs-multi-rtmp plagin (bepul) yoki Restream
- **Boshlash:** bitta joydан (Telegram tavsiya, auditoriya shu yerда), keyin kengaytirasiz
