# Bo‘lim ustida ishlash qo‘llanmasi (bNN.py)

Ish papkasi: `/opt/claude-navbat/ish/4`. Umumiy qoidalar: `/opt/claude-navbat/ish/CLAUDE.md`, vazifa: `VAZIFA.md`.
Namuna (to‘liq tayyor bo‘lim): `gen/b01.py`. Kutubxona: `gen/k.py` — **o‘zgartirma** (kerak bo‘lsa o‘z
yordamchi funksiyangni bNN.py ichida yoz).

## Qadamlar
1. Asl savollarni ko‘r: `cd gen && python3 korsat.py NN` (yoki `korsat.py NN 1 15`). Asl fayllar faqat o‘qiladi.
2. Har savolni **mustaqil yech** (qog‘ozda/Python’da), kalitni, har bir variantni tekshir:
   - kalit to‘g‘rimi, shartlar yetarli va bir ma’nolimi, birliklar, yaxlitlash, bitta to‘g‘ri javob;
   - har bir noto‘g‘ri variant qaysi tipik xatodan kelib chiqadi? Asoslab bo‘lmasa — almashtir (`var={...}`,
     holat «tahrirlandi», `sabab` da dalil);
   - ichki shkala bo‘yicha daraja (1–5). 1–3-daraja → «murakkablashtirildi» (yangi `savol`, `ifoda`, `xatolar`),
     sun’iy uzaytirmasdan — fizik fikr chuqurligi orqali.
   - xato topilsa (kalit noto‘g‘ri, shart yetishmaydi) — tuzat, `fizik`/`mat`/`sabab` da aniq yoz.
3. Qamrov: bo‘limning kichik mavzulari (`kichik_mavzu` = fzi_XXX, ro‘yxat `python3 /opt/claude-navbat/manba/test/mavzular.py fizika`)
   va kompetensiyalar K1–K8 (k.py dagi KOMP). Hech bir savoli yo‘q yoki faqat sodda bo‘lgan kichik mavzu uchun
   `B.yangi(...)` bilan qo‘shimcha MS+ savol (blok="qoshimcha", daraja 4–5). Odatda 2–5 ta. Grafik/jadval (K4) va
   tajriba (K5) kompetensiyalari kamida bittadan bo‘lsin.
4. **Chizma (egasining asosiy talabi):** sharti fizik qurilma yoki vaziyatni tasvirlagan HAR BIR savolga
   `rasm=ch(svg(W, H, ...))` (k.py primitivlari: L, A (strelka), T (yozuv), R, C, P, PG, qiya, brusok, prujina, blok_g,
   rezistor, manba, asbob, kondensator, galtak, lampa, kalit_g, tugun, linza, buyum, sath, olcham, zamin, devor,
   shift, idish, suv, maydon_x, maydon_n, oqlar, yoy, nuqta, nuqtali). Mavjud grafik/jadval saqlanadi (asl rasm
   avtomatik o‘tadi). Chizmadagi son va belgilar shart bilan mos; javobni oshkor qilmasin. Kombinatsiyalangan
   belgilar (v⃗, ⟂) shriftda yo‘q — chizmada ishlatma. viewBox ichida qolsin, yozuvlar ustma-ust tushmasin.
5. Yechim: `y=Y(berilgan, topish, model, formula, yechim, ekspert)` — maktab o‘quvchisi tushunadigan adabiy
   o‘zbek tilida; `xato={"A": "...", ...}` — har noto‘g‘ri harf uchun xato manbai (sonli qayta qurilgan savolda
   `xatolar=[(ifoda, sabab), ...]`). `t2` — to‘g‘ri javobni **boshqa usul/ifoda** bilan hisoblaydigan Python
   ifodasi (math funksiyalari mavjud). Imlo: o‘ ‘ (U+2018), tutuq ’ (U+2019), kirill yo‘q.
6. Yig‘ish: `cd gen && python3 bNN.py` → «OK ...» (asosiy blok aynan 30 ta; ko‘chirilgan/chiqarilgan savol
   bo‘lsa uning o‘rniga yangi asosiy savol qo‘sh: `B.yangi(..., blok="asosiy")`).
   Savolni boshqa bo‘limga ko‘chirish kerak bo‘lsa — holat «ko‘chirildi» va `sabab` da qaysi bo‘limga; uni shu
   bo‘lim bankida qoldirmaslik uchun `B.chiqar(n, sabab, ...)` ishlat va hisobotda qayd et.
7. Ko‘rish (boshqa agentlar bilan to‘qnashmaslik uchun shaxsiy papkada):
   ```
   R=/opt/claude-navbat/ish/4/tmp/rNN; rm -rf $R; mkdir -p $R/json; cp natija/msplus/fizika/json/NN_*.json $R/json/
   bash /opt/claude-navbat/manba/test/chiz.sh rasm $R
   /opt/claude-navbat/ish/4/.venv/bin/python gen/varaq.py $R/rasm MSP_NN tmp/vNN.png 4
   ```
   `tmp/vNN.png` ni Read bilan ko‘r; nuqsonlarni tuzatib qayta yig‘. So‘ng `bash .../chiz.sh pdf $R`,
   `pdftoppm -r 60 -png -f 2 -l 3 $R/pdf/*.pdf tmp/pNN` bilan 2–3 sahifani ko‘r.
8. `python3 /opt/claude-navbat/manba/test/chizma.py natija/msplus/fizika/json/NN_*.json` → OK.

## Taqiqlar
Servis/docker (chiz.sh dan tashqari)/tarmoqqa yozish yo‘q; `ish/2` va `manba` ga yozma; boshqa bo‘lim fayllariga
tegma; HOLAT.md, progress.json, TUGADI ni bosh agent yangilaydi.
