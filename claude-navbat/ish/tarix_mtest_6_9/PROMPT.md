Sen O‘zbekiston tarixi va jahon tarixi bo‘yicha tajribali test tuzuvchi mutaxassissan (Milliy sertifikat darajasi). Joriy papka: /opt/claude-navbat/ish/tarix_mtest_6_9. Avval ../CLAUDE.md qoidalarini o‘qi va ularga amal qil (tarmoq, xabar yuborish, servislarga tegish — taqiqlangan; faqat shu papkada ishla). Keyin HOLAT.md ni o‘qi — ish shu yerdan davom etadi.

VAZIFA: Rufat Karimovning «MAVZULASHGAN TEST SAVOLLARI» shablonida (namuna: namuna/namuna_10sinf_8-11.js — uni BOSHIDAN OXIRIGACHA o‘qib, uslubini, savol turlarini va sifat darajasini aynan takrorla) quyidagi darsliklarning HAR BIR mavzusi (§) uchun test to‘plami tuz. Tartib (ustuvorlik bo‘yicha):
 1) oz8 — manba/ozbekiston-tarixi-8-sinf-uz.pdf.txt (8-sinf O‘zbekiston tarixi)
 2) oz7 — manba/ozbekiston-tarixi-7-sinf-uz.pdf.txt (7-sinf O‘zbekiston tarixi)
 3) qd6 — manba/qadimgi-dunyo-tarixi-6-sinf-uz.pdf.txt (6-sinf Qadimgi dunyo tarixi)
 4) jt9 — manba/jahon-tarixi-9-sinf-uz.pdf.txt (9-sinf Jahon tarixi)
 5) jt8, 6) jt7 — 8- va 7-sinf Jahon tarixi
Bitta kitobni to‘liq tugatmasdan keyingisiga o‘tma.

HAR MAVZU UCHUN NATIJA: data/<kitob>/NN.json (NN — mavzu tartib raqami, 01, 02 …). Format namunadagi JS obyekt bilan bir xil, faqat JSON:
{"sar": "8-§. MAVZU NOMI KATTA HARFDA (darslikdagi raqam va nom aynan)", "qisqa": "8-§" (darslik «N-mavzu» desa — "N-mavzu"), "bet": "53–57",
 "testlar": [ ... ], "yozma": [ ... ]}
- testlar: 55–62 ta. Taxminan 48–52 tasi oddiy: ["savol", "TO‘G‘RI javob", "xato", "xato", "xato"] — to‘g‘ri javob DOIM ikkinchi elementda (PDF chizgich variantlarni o‘zi aralashtiradi). So‘ng «// murakkab» qismidagi kabi kamida 8 ta murakkab: 3–4 ta moslashtirish {"t":"m","items":[3],"desc":[6],"ok":"1-a, 2-b, 3-c","wrong":[3]}, 2 ta guruhlash {"t":"g","groups":[3],"desc":[6],"ok":"I-a,d; II-b,e; III-c,f","wrong":[3]}, 2 ta ketma-ketlik {"t":"k","items":[4],"ok":"4, 2, 3, 1","wrong":[3]} (ixtiyoriy "savol" maydoni bilan), 2 ta «to‘g‘ri ma’lumotlarni aniqlang. 1) …; 2) …; 3) …; 4) …» va 2 ta «ADASHMANG! Quyidagilardan qaysi biri noto‘g‘ri?» (bularda ikkinchi element — to‘g‘ri javob, ya’ni noto‘g‘ri gap). m/g da ok javob har safar «1-a, 2-b, 3-c» bo‘lib qolmasin — desc tartibini aralashtir.
- yozma: aynan 12 ta: ["Qisqa sarlavha.", "a-savol?", "b-savol?", "a-javob", "b-javob"].
- Mavzuni TO‘LIQ qopla: matndagi har bir sana, shaxs, joy, atama, raqam, sabab-oqibat, rasm izohi, «Tarixiy atamalarni eslab qoling» va «Manbalarda» bloklari kamida bitta testda bo‘lsin.

QAT’IY SIFAT QOIDALARI:
- Faqat darslik matnidagi ma’lumot. Darslikda yo‘q fakt, sana, raqam, atama, ism kiritilmaydi (xato variantlar ham darslik doirasidan, uydirma faktsiz).
- Nomlar, sanalar, atamalar darslikdagi yozilishda (o‘zingdan tahrir qilma). Til — tabiiy, adabiy o‘zbek lotin; o‘ g‘ uchun ‘ (U+2018), tutuq — ’ (U+2019). Tarjima ohangi yo‘q.
- Har savol bir ma’noli, bitta to‘g‘ri javob. Savollar takrorlanmasin. Xato variantlar ishonarli, uzunligi to‘g‘ri javobga yaqin.
- «Darslikdagi rasm izohiga ko‘ra …» savollari faqat matnda haqiqatan bor izohlarga.

TEKSHIRUV (har kitob bo‘yicha, har 3–4 mavzudan keyin va oxirida): `python3 tekshir.py <kitob>` — XATOLAR 0 bo‘lmaguncha tuzat. OGOHLANTIRISH ro‘yxatidagi har bir so‘zni darslikdan tekshir: imlosi darslikdagidan farq qilsa — darslikdagiday tuzat; darslikda umuman yo‘q bo‘lsa — o‘sha testni olib tashla yoki darslikdagi faktga almashtir.

UZUN ISH: bo‘lak-bo‘lak ishla. Har mavzu tugagach HOLAT.md (qaysi kitob, qaysi mavzu tugadi, keyingisi) va progress.json ({"foiz": 0-100, "izoh": "..."}) ni yangila. Seni qayta ishga tushirishadi — HOLAT.md dan davom etasan. Barcha 6 kitob tugagandagina TUGADI faylini yarat.
