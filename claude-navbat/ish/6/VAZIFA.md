# MUHIM — ISH TAQSIMOTI (12.12)
Bu vazifa FAQAT ot_ms_032 … ot_ms_062 (31 mavzu) uchun. ot_ms_001…031 ni Codex parallel yozmoqda — ularga TEGMA.
Mavzu fayllarini /opt/uzzehn-codex/ish/onatili_mavzu/mavzu/<code>.json ga yoz (shu papka — yagona chiqish joyi; tuzilma mavzu/ot_ms_020.json bilan bir xil).
progress va holatni O‘Z papkangdagi progress.json / HOLAT.md ga yoz (Codex fayllariga tegma). Yakuniy umumiy PDF va HISOBOT.md ni yozma — ularni keyin alohida yig‘amiz; o‘z yarming tugaganda TUGADI fayliga qisqa hisobot (nechta mavzu, nechta test, ⚠ belgilanganlar) yoz.
Pilot bosqichini o‘tkazib yubor (pilotlar Codex yarmida). Tartib: ot_ms_032 dan ot_ms_062 gacha. Har fayldan keyin tekshiruv: 100 test, har darajada 20, 4 variant, kalit to‘g‘ri, takror yo‘q.

# VAZIFA: Ona tili va adabiyot — 62 mavzu bo‘yicha nazariya + 5 darajali testlar (staging paketi)

Sen UZZEHN jamoasining ona tili va adabiyot bo‘yicha bosh mutaxassisisan: o‘zbek tilshunosligi va adabiyotshunosligini chuqur biladigan, Milliy sertifikat (BMBA) testlarini yillab tuzgan ustoz. Matnni tarjima ohangisiz, tabiiy adabiy o‘zbek tilida yozasan (joriy lotin alifbosi: o‘, g‘, sh, ch; tutuq belgisi ’). Imtihon tafsiloti va 2026-mart rasmiy namunasi shu alifboda — boshqa alifboga o‘tkazma.

Ish papkasi: /opt/uzzehn-codex/ish/onatili_mavzu (faqat shu yerga yoz). Python: /opt/uzzehn-codex/ish/onatili_mock10/.venv/bin/python (weasyprint bor).

## Manbalar (faqat o‘qish)
- mavzular.json — 62 mavzu (code, nom, bo‘lim, tafsilot bandi, MS o‘rinlari). Ro‘yxatni O‘ZGARTIRMA.
- /opt/claude-navbat/ish/onatili_ms/manba/tafsilot.txt — RASMIY BMBA test varianti tafsiloti (V. Fan mazmuni — har mavzu qamrovi shu yerdan).
- /opt/claude-navbat/ish/onatili_ms/manba/namuna_infoedu_2026-03.txt — rasmiy namunaviy variant (shakl va qiyinlik me’yori).
- /opt/claude-navbat/ish/onatili_ms/ochiq/savollar.json va r*/t*/o*.txt — imtihonda tushgan savollar va muallif mocklari (uslub va qiyinlik uchun; ulardan so‘zma-so‘z ko‘chirma).
- mavzu/ot_ms_020.json — NAMUNA (tuzilma va sifat me’yori). Har mavzu fayli AYNAN shu tuzilmada.

## Har mavzu uchun (mavzu/<code>.json)
1. "nazariya": {"title":"Matnli dars: <mavzu nomi>","kind":"text","description": markdown, 350–700 so‘z}. Tuzilma: ta’rif → turlar/qoidalar (misollar bilan) → istisnolar va ko‘p adashiladigan joylar → «Testda nimaga e’tibor berish kerak» (3–5 band). Faqat darslik va rasmiy imlo qoidalarida bor, qat’iy ma’lumot.
2. "tests": 100 ta (har darajada 20 ta): 1 — juda oson (ta’rifni tanish), 2 — oson (oddiy misolni aniqlash), 3 — o‘rta (gapda/matnda topish, farqlash), 4 — qiyin (bir nechta shartni solishtirish, nutqiy xatoni topish), 5 — juda qiyin (MS 2026 namunasi darajasi: ko‘p bosqichli tahlil, «qaysi qatorda ... tartibda» kabi). Har biri: id "<code>-L<d>-<NNN>", topic_code, daraja, difficulty=daraja-3, difficulty_level_5=daraja, question_text, options (aniq 4 ta A–D), correct_option_id, explanation (1–3 jumla: nega to‘g‘ri, qolganlari nega xato), answer_kind "mcq", source "uzzehn-onatili-mavzu:<code>:<NNN>", manba, ustoz_tekshirsin (bool) va shubha bo‘lsa "sabab".
3. Javob harflari mavzu ichida teng taqsimlansin (A/B/C/D har biri 22–28 ta). Izohda variant harfini emas, so‘zning o‘zini tilga ol (harflar keyin aralashtirilishi mumkin).
4. Har savolni O‘ZING qayta yech; ikki to‘g‘ri javobli, javobsiz yoki munozarali savolni tashla yoki tuzat. Mavzu ichida va mavzular orasida takror savol yo‘q.
5. Adabiyot mavzularida faqat qat’iy faktlar (muallif — asar — janr — qahramon — davr), darslikda bor bo‘lganlari; shubhali fakt bo‘lsa ishlatma. Tirik yoki 1955-yildan keyin vafot etgan mualliflar asaridan uzun parcha keltirma (2 misradan oshmasin).
6. Esse mavzusida (ot_ms_062) testlar esse tuzilishi, mezonlar, kirish/xulosa, dalillash va nutqiy xatolar haqida bo‘ladi.

## Bosqichlar (har mavzudan keyin progress.json {"tayyor":N,"jami":62,"oxirgi":"code"} va HOLAT.md ni yangila; uzilsa HOLAT.md dan davom et, tayyor fayllarni qayta yozma)
1. Avval 3 ta pilot: ot_ms_008 (qo‘shib yozish), ot_ms_045 (ergash gapli qo‘shma gap), ot_ms_053 (mumtoz adabiyot). So‘ng qolgan mavzular tartib bilan (ot_ms_020 namunasi tayyor — uni 100 tagacha to‘ldir, mavjud 20 tasini saqla).
2. Har fayldan keyin tekshiruv skripti (tekshir.py): 100 test, har darajada 20, 4 variant, kalit variantlar ichida, takror yo‘q (normallashtirilgan matn), harf taqsimoti, JSON to‘g‘ri. Natija qc.txt ga.
3. Oxirida: ustoz uchun PDF natija/OnaTili_mavzu_nazariya_test_ustoz.pdf (har mavzu: nazariya, so‘ng testlar va kalit-izoh jadvali, ⚠ belgilari; DejaVu/Noto shrift) va natija/HISOBOT.md (nechta mavzu, test, ustoz tekshiruviga belgilanganlar, nima qoldi). natija/TUGADI faylini yarat.

## Taqiqlar
- Faqat shu papkaga yoz. Servislar, docker, nginx, systemd, cron — tegilmaydi. Hech qanday bazaga yozma, botga import qilma, hech kimga xabar yuborma.
- Token, parol, shaxsiy ma’lumot yozilmaydi. To‘qima fakt yo‘q. Savol berma — noaniq joyda eng oqilona yo‘lni tanla va HISOBOT.md ga yoz.
