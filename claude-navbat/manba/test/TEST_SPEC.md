# UZZEHN — mavzulashtirilgan 5 darajali test tuzish yo‘riqnomasi

## Maqsad
Har bir mavzu uchun **100 ta yangi test**: 5 daraja × 20 ta. Testlar o‘zbek mutaxassisi yozgandek — tabiiy
adabiy o‘zbek tilida, maktab darsligi atamalari bilan. Chet tilidan tarjima ohangi, sun’iy jumla, kalka iboralar yo‘q.

## Manba — faqat kitobdan
- Mavzu ro‘yxati: `python3 /opt/claude-navbat/manba/test/mavzular.py <fizika|tarix>` (JSON chiqaradi).
- Mavzuning mavjud testlari (takrorlamaslik uchun): `python3 /opt/claude-navbat/manba/test/mavjud.py <topic_id>`.
- Kitob matnlari: `/opt/claude-navbat/manba/kitob/` (`.txt`, sahifalar `\f` bilan ajratilgan; `ROYXAT.md` da qaysi
  fayl qaysi sinf/kitob ekani yozilgan). Faktlar, sanalar, nomlar, formulalar, atamalar — FAQAT shu matndan.
  Matnda yo‘q faktni to‘qima. Mavzuga mos matn topilmasa — mavzuni `HOLAT.md` da «manba topilmadi» deb belgilab o‘tib ket.

## Darajalar (Qiyinlik ustuni aynan shunday yoziladi)
1. **Juda oson** — bitta ta’rif, sana, nom yoki formulani tanish.
2. **Oson** — tushunchani bir qadamda qo‘llash, oddiy moslik.
3. **O‘rta** — ikki qadam: taqqoslash, sabab ↔ oqibat, xronologik tartib, formulani almashtirib hisoblash.
4. **Qiyin** — ko‘p qadamli fikr yoki masala; ikki mavzu bog‘lanishi; jadval/grafik ma’lumotini tahlil.
5. **Juda qiyin** — Milliy sertifikat darajasidagi eng murakkab topshiriq: nozik farqlar, tuzoqli variantlar,
   bir nechta shartni birga hisobga olish.

## Har bir test
- 4 ta variant (A, B, C, D), faqat bittasi to‘g‘ri. Noto‘g‘ri variantlar — o‘quvchi haqiqatan adashadigan
  javoblar (tipik xato, yaqin sana, o‘xshash atama, birlik xatosi), bema’ni yoki boshqa savoldan olingan emas.
- «Barcha javoblar to‘g‘ri», «Hech biri» kabi variantlardan qoch.
- To‘g‘ri javob harflari har darajada teng taqsimlansin (20 tadan har harf 3–7 marta).
- Savol 300 belgidan, variant 120 belgidan oshmasin. Rasm talab qiladigan savol yo‘q (matnli test).
- **Izoh**: 1–3 jumla — nega shu javob to‘g‘ri va asosiy xato nimada.
- Fizika masalasi bo‘lsa, `tekshiruv` maydoniga to‘g‘ri javobni hisoblaydigan Python ifodasi yoz
  (masalan `"(2*10*5)**0.5"`), javob soni variantdagi son bilan 2% aniqlikda mos bo‘lsin. Formulalar oddiy matnda:
  v₀, a = Δv/Δt, m/s², 10⁵ Pa kabi Unicode bilan.
- Tarix: sana, shaxs, joy — kitobdagi yozilishda. Xronologiya savollarida variantlar bir xil ko‘rinishda.
- Imlo: lotin yozuvi; o‘ g‘ — ‘ (U+2018), tutuq belgisi — ’ (U+2019). Kirill harfi ishlatilmaydi.
- Mavjud testlarni (mavjud.py) so‘zma-so‘z yoki ma’nosini takrorlama.

## Ish tartibi (har mavzu)
1. Mavzu matnini kitobdan top, o‘qi (sahifa raqamlarini yozib ol).
2. `natija/<fan>/json/<mavzu_kodi>.json` ni yoz:
```json
{"mavzu_id": 123, "mavzu_kodi": "fzi_001", "mavzu": "...", "bolim": "...", "manba": "Kitob nomi",
 "testlar": [{"daraja": 1, "tur": "Fakt", "savol": "...", "A": "...", "B": "...", "C": "...", "D": "...",
              "kalit": "B", "izoh": "...", "manba_bet": "12–13", "tekshiruv": null}]}
```
   `tur`: Fakt · Tushuncha · Sabab-oqibat · Xronologiya · Taqqoslash · Masala · Grafik/jadval · Qo‘llash.
3. `python3 /opt/claude-navbat/manba/test/tekshir.py natija/<fan>/json/<mavzu_kodi>.json` — xato chiqsa tuzat,
   toki «OK» bo‘lmaguncha.
4. `HOLAT.md` ga mavzuni «tayyor» deb yoz, `progress.json` ni yangila (foiz = tayyor mavzular / jami).
5. Har 10 mavzuda va oxirida: `/opt/claude-navbat/venv/bin/python /opt/claude-navbat/manba/test/yig.py natija/<fan>` — Excel fayllar
   (ustoz tekshiruvi uchun, Status = TEKSHIRUVDA) `natija/<fan>/excel/` ga yig‘iladi.

## Ko‘nikmalar (skills) — avval yukla
`uzbek-til-mutaxassisi`, `test-tuzish-mutaxassisi` va fan ko‘nikmasi (`fizika-fan-doktori` yoki `tarix-fan-doktori`).
Fan doktori va tajribali metodist kabi fikrla: har topshiriqni o‘quvchi ko‘zi bilan yechib ko‘r.

## Grafik va jadval (10.11.2026 dan)
- Fizikada, mavzuga mos bo‘lsa, har mavzuda 5–10 ta savol grafik yoki jadvalga tayansin. Rasm `rasm` maydonida
  ma’lumot sifatida beriladi (chizishni vosita qiladi):
  `{"tur":"grafik","x":"t, s","y":"v, m/s","x_min":0,"x_max":6,"y_min":0,"y_max":12,"qadam_x":1,"qadam_y":2,
    "chiziqlar":[{"nuqtalar":[[0,0],[2,10],[6,10]],"nom":"1"}]}`
  `{"tur":"jadval","ustunlar":["t, s","x, m"],"qatorlar":[[0,0],[1,5],[2,20]]}`
- Grafikdagi qiymatlar javob bilan mos bo‘lsin; `tekshiruv` ifodasi shu qiymatlardan hisoblansin.
- O‘quvchi ko‘rmaydigan rasmga tayanma: «qo‘llanmadagi grafikda», «rasmda ko‘rsatilgan» kabi gaplar `rasm`
  maydonisiz TAQIQLANADI (tekshir.py ushlaydi).

## Chizma — sxema va rasm (15.11.2026 dan)
- Masala sharti fizik qurilma yoki vaziyatni tasvirlasa (elektr zanjiri, qiya tekislik, blok va ip, prujina, richag,
  idish va porshen, linza/ko‘zgu va nur yo‘li, kondensator, magnit maydon va o‘tkazgich, kuchlar sxemasi, to‘lqin,
  energetik sathlar va h.k.), savolga `rasm` maydonida chizma ber:
  `{"tur":"chizma","nom":"1-rasm","svg":"<svg viewBox='0 0 480 250'>…</svg>"}`
- SVG ni o‘zing yoz. Ruxsat: svg (faqat ildiz), g, defs, marker, path, line, polyline, polygon, rect, circle, ellipse,
  text, tspan, title, desc, pattern, clipPath, use. Taqiq: script, image, foreignObject, style tegi, tashqi havola,
  on… atributlar, kirill harfi. viewBox majburiy; hajmi ≤ 40 000 belgi; kamida bitta yozuv bo‘lsin.
- RANGLI USLUB (egasi tanlagan, 15.11): oq fon; jism, sim, sirt konturlari #1C1F3A (qalinligi 2), jism ichi #E8ECF8, suyuqlik #CFE6FA; kuchlar (F, N, mg, Fishq, T) — qizil #D64545 strelka; tezlik v va ko‘chish — ko‘k #1F6FD1; tezlanish a — yashil #1E9E5A; tok I yo‘nalishi — #D99B1F; magnit maydon B — binafsha #7A4DD8; elektr maydon E — #0E8C8C; yorug‘lik nurlari — #E8590C. Har strelka yonida belgisi (F, v, I ...) o‘sha rangda. Gradient, soya, neon yo‘q; rang faqat ma’no tashiydi.
- Shrift 14–16 (Inter); belgilar lotincha
  (R₁, ε, r, α, m, F, v₀). Elektr sxemasida darslikdagi shartli belgilar: rezistor — to‘g‘ri to‘rtburchak, manba —
  uzun va qisqa chiziq, ampermetr/voltmetr — doira ichida A/V, tugun — to‘ldirilgan nuqta.
- Chizmadagi har bir son va belgi savol matni, yechim va `tekshiruv` bilan mos bo‘lsin; chizma javobni oshkor qilmasin.
- «Rasmda», «chizmada», «sxemada» deyish faqat `rasm` maydoni bo‘lganda mumkin.
- Tekshirish: `python3 /opt/claude-navbat/manba/test/chizma.py <json...>` (tekshir.py ham chizmani tekshiradi).
  Namuna: `/opt/claude-navbat/manba/test/namuna_chizma.json`. Ko‘rish: `chiz.sh pdf …` va `chiz.sh rasm …`.

## Qayta tekshiruv
- Har ishga tushishda avval `natija/<fan>/json` dagi BARCHA fayllarni tekshir.py bilan tekshir. Yangi qoida
  bo‘yicha xato chiqsa — o‘sha faylni tuzat, keyin yangi mavzuga o‘t.

## Vizuallar (faqat egasi so‘raganda)
- Brendli PDF: `bash /opt/claude-navbat/manba/test/chiz.sh pdf <natija/fan>`; grafik rasmlari: `... rasm <natija/fan>`;
  kanal kartochkasi (kalitsiz): `... karta <json> <raqam...>`.
