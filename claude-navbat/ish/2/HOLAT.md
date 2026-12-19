# HOLAT — Fizika MS+ masalalar (15 bo‘lim × 30)

## Tartib
- Generator: `gen/umumiy.py` (format, variant joylash, tekshiruv hisobi, kalit muvozanati) + `gen/bNN.py` (har bo‘lim).
- Ishga tushirish: `python3 gen/bNN.py` → `natija/msplus/fizika/json/<BOLIM>.json`, so‘ng
  `bash /opt/claude-navbat/manba/test/chiz.sh pdf /opt/claude-navbat/ish/2/natija/msplus/fizika`.
- Kitob bo‘limlari sahifalari: qo‘llanma 1.1 → 3-bet ... 22.4 → 794-bet (manba_bet shu bo‘yicha).

## Bo‘limlar
- [x] 1. KINEMATIKA — 30 ta, gen/b01.py, JSON + PDF tayyor
- [x] 2. DINAMIKA ASOSLARI — 30 ta, gen/b02.py, JSON + PDF tayyor
- [x] 3. STATIKA — 30 ta, gen/b03.py, JSON + PDF tayyor
- [x] 4. SAQLANISH QONUNLARI — 30 ta, gen/b04.py, JSON + PDF tayyor
- [x] 5. SUYUQLIK VA GAZLAR MEXANIKASI — 30 ta, gen/b05.py, JSON + PDF tayyor
- [x] 6. TEBRANISH VA TO‘LQINLAR — 30 ta, gen/b06.py, JSON + PDF tayyor (1–5 izohlari gen/korik.py bilan qayta ko‘rildi)
- [x] 7. Molekulyar kinetik nazariya — 30 ta, gen/b07.py, JSON + PDF tayyor
- [x] 8. TERMODINAMIKA ASOSLARI — 30 ta, gen/b08.py, JSON + PDF tayyor
- [x] 9. ELEKTROSTATIKA — 30 ta, gen/b09.py, JSON + PDF tayyor
- [x] 10. O‘ZGARMAS TOK QONUNLARI — 30 ta, gen/b10.py, JSON + PDF tayyor
- [x] 11. TURLI MUHITLARDA ELEKTR TOKI — 30 ta, gen/b11.py, JSON + PDF tayyor
- [x] 12. ELEKTROMAGNIT HODISALAR — 30 ta, gen/b12.py, JSON + PDF tayyor
- [x] 13. ELEKTROMAGNIT TEBRANISHLAR VA TO‘LQINLAR — 30 ta, gen/b13.py, JSON + PDF tayyor
- [x] 14. OPTIKA — 30 ta, gen/b14.py, JSON + PDF tayyor
- [x] 15. Atom va yadro fizikasi — 30 ta, gen/b15.py, JSON + PDF tayyor

## Yakuniy tekshiruv (10.11.2026)
- 15 bo‘lim × 30 = 450 masala; hammasi `daraja` = 6, `tur` = «MS+», `tekshiruv` ifodasi bor.
- Har masalada tekshiruv qiymati Python bilan qayta hisoblandi va kalit variant soni bilan solishtirildi (2 % aniqlik);
  adashtiruvchilar to‘g‘ri javobdan kamida 3 % farq qiladi; kalit harflari har bo‘limda A7/B8/C8/D7.
- Imlo (‘ ’ belgilari, kirill yo‘qligi) avtomatik tekshirildi; masalalar bir-biriga bog‘liq emas.
- Grafik/jadvalli masalalar `rasm` maydoni bilan; 15 ta PDF `natija/msplus/fizika/pdf/` da.
- tekshir.py ishlatilmadi (vazifa sharti).
