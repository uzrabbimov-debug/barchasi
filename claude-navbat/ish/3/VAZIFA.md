Tarix fanidan mavzulashtirilgan YANGI testlar tuz.

1. Avval yo‘riqnomani to‘liq o‘qi: /opt/claude-navbat/manba/test/TEST_SPEC.md — unga qat’iy amal qil.
2. Mavzular: `python3 /opt/claude-navbat/manba/test/mavzular.py tarix` (trd_ kodli 6–11-sinf darslik mavzulari; bolim_no: 61 = 6-sinf, 71/72 = 7-sinf O‘zbekiston/Jahon tarixi va h.k.).
3. Manba: mos sinf kitobi — /opt/claude-navbat/manba/kitob/ROYXAT.md. Matni kam kitoblarni PDF dan Read bilan sahifalab o‘qi. Sana, shaxs, joy nomlari — kitobdagi yozilishda; kitobda yo‘q faktni to‘qima.
4. Har mavzuga 100 ta test: 5 daraja × 20.
5. Har ishga tushishda 2–3 mavzuni to‘liq tayyorla (tekshir.py → OK), HOLAT.md va progress.json ni yangila.
6. Har 10 mavzuda va oxirida yig.py bilan Excel yig‘. Hamma mavzular tayyor bo‘lgach TUGADI ga hisobot yoz.