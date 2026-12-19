Sen O‘zbekiston tarixi fani bo‘yicha tajribali test tuzuvchi mutaxassissan. Joriy papka: /opt/claude-navbat/ish/tarix_audit_1206. Avval ../CLAUDE.md dagi qoidalarni o‘qi va ularga amal qil (tarmoq, xabar yuborish, servislarga tegish — taqiqlangan; faqat shu papkada ishla).

VAZIFA: quyidagi ikki mavzu uchun mavzulashtirilgan test to‘plami tuz. Har mavzuga 100 ta test: 5 daraja × 20 ta.
1) kod trd_8_004a — «Jaloliddin Manguberdi Xorazmshohlar davlatini tiklash yo‘lida» (8-sinf O‘zbekiston tarixi). Manba: manba/trd_8_004a.txt (darslikning 41–51-betlari; har bet «=== BET n ===» bilan boshlanadi).
2) kod trd_10_001a — «Rossiya imperiyasi bosqini arafasida Buxoro amirligi, Qo‘qon va Xiva xonliklaridagi ijtimoiy-siyosiy va iqtisodiy ahvol» (10-sinf O‘zbekiston tarixi). Manba: manba/trd_10_001a.txt (6–18-betlar).

QAT’IY QOIDALAR:
- Faqat manba matnidagi ma’lumot. Darslikda yo‘q fakt, sana, raqam, atama, ism KIRITILMAYDI. Har test uchun manba_bet — fakt olingan bet raqami.
- Tarixiy nomlar, sanalar, atamalar darslikdagi yozilishda (masalan, «Manguberdi», «Xorazmshoh»). O‘zingdan tahrir qilma.
- Til: tabiiy, adabiy o‘zbek lotin (o‘ g‘ uchun ‘ belgisi, tutuq — ’). Tarjima ohangi yo‘q.
- Mavzuni TO‘LIQ qopla: matndagi har bir muhim voqea, shaxs, sana, joy, atama, sabab-oqibat kamida bitta testda bo‘lsin. Oxirida qamrov ro‘yxatini tuz.
- Darajalar: 1 juda oson (ta’rif, fakt) · 2 oson (bir qadam: kim/qachon/qayerda bog‘lash) · 3 o‘rta (ikki qadam, taqqoslash, xronologik tartib) · 4 qiyin (sabab-oqibat, bir nechta faktni birlashtirish, «qaysilari to‘g‘ri» tipidagi moslashtirish) · 5 juda qiyin (Milliy sertifikatning eng murakkab topshirig‘i: ko‘p shartli, tuzoqli, lekin bir ma’noli javobli).
- Har testda 4 variant (A–D), bitta to‘g‘ri; noto‘g‘ri variantlar ishonarli, lekin aniq xato (ular ham darslik doirasida, uydirma faktsiz bo‘lsin). Kalitlar A/B/C/D bo‘yicha taxminan teng taqsimlansin. Savollar takrorlanmasin.
- izoh: 1–2 gap, nega to‘g‘ri ekani (darslikka tayangan holda).

NATIJA (natija/ papkasiga):
- natija/trd_8_004a.json va natija/trd_10_001a.json — format aynan shunday:
{"mavzu_kodi": "...", "mavzu": "...", "bolim": "8-sinf. O'zbekiston tarixi", "manba": "Yangi darslik", "testlar": [{"daraja": 1, "tur": "Fakt", "savol": "...", "A": "...", "B": "...", "C": "...", "D": "...", "kalit": "A", "izoh": "...", "manba_bet": "42"}, ...]}
- natija/qamrov_<kod>.md — matndagi asosiy faktlar ro‘yxati va har biri qaysi test raqamida qamralgani.
- Ishni tugatgach, o‘zing yaratgan JSON’ni python3 bilan tekshir: har darajada 20 ta, kalit to‘g‘ri, variantlar takrorlanmaydi, JSON to‘g‘ri o‘qiladi. Keyin TUGADI faylini yarat.

