# HOLAT — 11-sinf O‘zbekiston tarixi testlari ekspertizasi

## Tayyorgarlik (15.11.2026) — bajarildi
- Manbalar: darslik `darslik/11-sinf.json` + `kitob/tarix_11_ozbekiston.txt` (N. Jo‘rayev, A. Zamonov, 1-nashr, 2018);
  qo‘llanma `qollanma/mavzu-627…649_*.txt` (bor); asl testlar `tarix_tezkor/.../trd_11_001…023.json` (23 × 100).
- Masterpromptdagi PDF `/root/test_pdf_1112/UZZEHN_Tarix_11_sinf_Ozbekiston_tarixi.pdf` — YO‘Q (papkada faqat fizika PDF lari
  va html/); asl JSON fayllar shu PDFning manbasi sifatida ishlatildi.
- Rasmiy spetsifikatsiya: uzbmb.uz → 403; gov.uz/oz/uzbmb sahifasida spetsifikatsiya topilmadi; ikkilamchi manba
  infoedu.uz (12.11.2026 yangilangan): 45 topshiriq, 90 daqiqa; 1–20 siyosiy, 21–26 ijtimoiy-iqtisodiy, 27–32 madaniy
  (yopiq), 33–35 moslashtirish, 36–45 ochiq (a/b). Rasch, 75 ball. → `tmp_web/` da saqlangan.
- Skriptlar: `skript/tayyorla.py`, `skript/yakunla.py`, `skript/tekshir_mavzu.py`, yo‘riqnoma `skript/YORIQNOMA.md`.
- Ish materiallari: `ish_mat/NN/{darslik.txt,qollanma.txt,asl.json}`.

## Mavzular
| NN | holat |
|---|---|
| 01 | TAYYOR (muallif + mustaqil nazorat, tekshir_mavzu OK) |
| 02 | TAYYOR (muallif + mustaqil nazorat, tekshir_mavzu OK) |
| 03 | TAYYOR (muallif + mustaqil nazorat, tekshir_mavzu OK) |
| 04 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 05 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 06 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 07 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 08 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 09 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 10 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 11 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 12 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 13 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 14 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 15 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 16 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 17 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 18 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 19 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 20 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 21 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 22 | TAYYOR (muallif + mustaqil nazorat, OK) |
| 23 | TAYYOR (muallif + mustaqil nazorat, OK) |

## Ish usuli
- Har mavzu: muallif agent (skript/YORIQNOMA.md) → mustaqil nazorat agenti (skript/NAZORAT.md, ish_mat/NN/nazorat.json).
- Agentlarni FOREGROUND rejimda ishga tushirish kerak (fon agentlari ishga tushish tugaganda uziladi).
- Oxirida: .venv/bin/python skript/hisobot_xlsx.py; chiz.sh pdf natija/tarix; ekspert xulosa PDF.
- 10–23 uchun darslik.txt oxiriga kitobdan oxirgi 2 bet qo‘shildi (darslik JSON oxirgi betni kesib qo‘ygan — 07, 09 da aniqlangan).

## Yakun (15.11.2026)
- Mavzular aro takror: mazmuniy takror yo‘q (46 ta umumiy shablonli o‘zak, faktlari turli).
- Hisobotlar: natija/hisobot/ (FINAL.pdf, AUDIT.xlsx, QAMROV.xlsx, EKSPERT_XULOSA.pdf, statistika.json) — tayyor, ochilishi tekshirildi.
- TUGADI yozildi.
