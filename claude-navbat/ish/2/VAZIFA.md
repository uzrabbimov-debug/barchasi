Fizika: har bo‘lim uchun 30 tadan MS+ (Milliy sertifikatdan yuqori — olimpiada va DTM murakkab darajasi) masala tuz.

1. Ko‘nikmalar: fizika-fan-doktori, test-tuzish-mutaxassisi, uzbek-til-mutaxassisi.
2. Bo‘limlar — `python3 /opt/claude-navbat/manba/test/mavzular.py fizika` dagi `bolim` qiymatlari; manba — fizika qo‘llanmasi.
3. Har masala: nostandart vaziyat yoki bir nechta mavzu kesishmasi; 4 variant (adashtiruvchilar — tipik xatolar), kalit, 3–6 jumlali yechim izohi, `tekshiruv` Python ifodasi MAJBURIY. Grafik kerak bo‘lsa `rasm` maydoni (TEST_SPEC.md).
4. JSON: natija/msplus/fizika/json/<bolim>.json — TEST_SPEC shakli, `daraja` = 6, `tur` = «MS+». tekshir.py ni ishlatma; har javobni Python bilan o‘zing hisobla.
5. Har bo‘limdan keyin: `bash /opt/claude-navbat/manba/test/chiz.sh pdf <shu vazifa papkasi>/natija/msplus/fizika`.
6. HOLAT.md va progress.json ni yangilab bor; hamma bo‘limlar tugagach TUGADI.