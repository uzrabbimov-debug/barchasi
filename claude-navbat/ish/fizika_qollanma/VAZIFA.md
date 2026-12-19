# VAZIFA — Fizika qo'llanmasi: OPTIKA (4-qism) va bob testlariga kalit

Papka: /opt/claude-navbat/ish/fizika_qollanma (faqat shu papkada ishla). Python: ./venv/bin/python (python-docx, pymupdf o'rnatilgan).

## Manbalar
- `TUZATILGAN/` — tayyor qo'llanma: 79 ta mavzu fayli (1.x, 2.x, 3.x), har birida 30 test, A–D variant, oxirida kalit (`1-A` ...). SHU FAYLLAR — FORMAT NAMUNASI (shrift, sarlavha, savol/variant joylashuvi, rasm, kalit). Ayniqsa `3.34. Radioaloqa. Radiolokatsiya.docx` ni namuna qil. `HISOBOT.md`, `TAHLIL.md` — oldingi ish qoidalari, o'qib chiq.
- `Innova_2023.pdf` (+ `innova.txt`) — Innova to'plam 2023. OPTIKA bo'limlari: 123–140 (305–345-betlar), har bo'lim oxirida kalit jadvali.
- `bob_testlar/` — ustoz Akram Ruziyev yuborgan 14 ta bob nazorat testi (.docx, har birida 20 savol, KALITSIZ).

## 1-ish: OPTIKA mavzu fayllari (4-qism)
Mavzular (botdagi tartib):
4.1 Yorug‘likning qaytishi · 4.2 Yorug‘likning sinishi · 4.3 Yorug‘likning to‘lqin tabiati · 4.4 To‘la ichki qaytish · 4.5 Linzalar · 4.6 Linza formulasi · 4.7 Optik asboblar · 4.8 Interferensiya · 4.9 Difraksiya · 4.10 Qutblanish · 4.11 Nisbiylik nazariyasi elementlari · 4.12 Massa va energiya orasidagi bog‘lanish · 4.13 Nurlanish va yutilish spektrlari · 4.14 Yorug‘lik kvantlari. Fotonlar · 4.15 Rentgen nurlari · 4.16 Fotoeffekt
Qoidalar (TUZATILGAN bilan bir xil):
- Har mavzuda 30 test, faqat Innova masalalaridan (mos bo'limdan; yetmasa yaqin optika bo'limlaridan). Test O'YLAB TOPILMAYDI.
- 4 variant A–D. E varianti olib tashlanadi; agar to'g'ri javob E bo'lsa, E matnini noto'g'ri variantlardan biri o'rniga qo'y, kalitni moslab yoz.
- Kalit Innova jadvalidan olinadi VA har bir test o'zing yechib tekshiriladi. Mos kelmasa — testni almashtir yoki HISOBOTga yoz.
- Rasmli masalalarda rasmni PDFdan ≥300 dpi kesib, savol ostiga qo'y.
- Imlo: o‘zbek lotin (o‘, g‘ — ‘ belgisi), fizik birliklar to'g'ri.
- Fayl: `natija/OPTIKA/4.N. Nom.docx`.

## 2-ish: OPTIKA bob nazorat testlari
Ustoz fayllari kabi 20 savollik 2 ta bob testi: «4.1. Geometrik optika» (4.7 dan keyin) va «4.2. To‘lqin va kvant optikasi» (4.16 dan keyin). Mavzu testlarida ishlatilmagan Innova masalalaridan. Kalit bilan. Fayl: `natija/OPTIKA/BOB 4.1 ...docx`, `natija/OPTIKA/BOB 4.2 ...docx`.

## 3-ish: Ustozning 14 ta bob testiga kalit
Har bir `bob_testlar/*.docx` dagi 20 savolni yech. Natija: `natija/KALIT_bob_testlar.md` — har fayl bo'yicha `1-B 2-D ...` qatori + ishonchsiz/xato savollar ro'yxati (sababi bilan: variantlarda to'g'ri javob yo'q, ma'lumot yetmaydi va h.k.). Asl fayllarni O'ZGARTIRMA.

## Yakun
`natija/HISOBOT_OPTIKA.md`: har mavzu — testlar soni, Innova manbasi (bo'lim/savol raqami), almashtirilganlar, ustozga savollar. Skript bilan tekshir: har faylda 30 test, 4 variant, to'liq kalit. Oxirida `natija/TUGADI` faylini yarat.
