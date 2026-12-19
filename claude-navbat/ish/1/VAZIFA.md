Fizika fanidan mavzulashtirilgan YANGI testlar tuz.

1. Avval yo‘riqnomani to‘liq o‘qi: /opt/claude-navbat/manba/test/TEST_SPEC.md — unga qat’iy amal qil.
2. Mavzular: `python3 /opt/claude-navbat/manba/test/mavzular.py fizika` (fzi_ kodli 143 mavzu, berilgan tartibda).
3. Manba: /opt/claude-navbat/manba/kitob/fizika_premium_qollanma.txt (ROYXAT.md ga qara). Atama, formula, birliklar — shu qo‘llanmadagidek.
4. Har mavzuga 100 ta test: 5 daraja × 20. Masala turidagi savollarda `tekshiruv` ifodasi majburiy, javobni Python bilan hisoblab tekshir.
5. Har ishga tushishda 2–3 mavzuni to‘liq tayyorla (tekshir.py → OK), HOLAT.md va progress.json ni yangila.
6. Har 10 mavzuda va oxirida yig.py bilan Excel yig‘. Hamma 143 mavzu tayyor bo‘lgach TUGADI ga hisobot yoz.