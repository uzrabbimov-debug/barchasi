# PDF'dan savol kartalari — qaysi mock qaysi vosita bilan

Uchta real mockning savol rasmlari (`data/mock_rasm/<slug>/NN.png`) ikki xil
vosita bilan tayyorlangan. **Vositani almashtirib yubormang**: matn qatlami
yo'q PDF'ni `matndan_karta` kesa olmaydi, matnli PDF'ni esa `pdf_kesish`
piksel bo'yicha kesadi va sifat pasayadi.

| Mock | Slug | PDF | Vosita |
|---|---|---|---|
| Tarix | `tarix-mock-2026-03-22` | `mocktestlar/Tarix/Tarix-MOCK-22-03-2026-javobsiz (2).pdf` | `matndan_karta` (matn qatlami bor) |
| Fizika | `ms-f-01-tayanch` | `mocktestlar/fizika/Fizika-MS-F-01-Savollar-tuzatilgan.pdf` | `pdf_kesish --usul matn` + `fizika_y2` |
| Matematika | `mat-mock-3` | `mocktestlar/matematika/Matematika-MOCK-3-30savol (1).pdf` | `pdf_kesish` (skaner, matn qatlami yo'q) |

## Qayta yig'ish buyruqlari

```bash
# Tarix — 45 karta
venv/Scripts/python.exe -m tools.mocktest.matndan_karta \
  "mocktestlar/Tarix/Tarix-MOCK-22-03-2026-javobsiz (2).pdf" \
  --slug tarix-mock-2026-03-22 --jami 45

# Matematika — 30 karta (bitta bo'lak savol emas, 27-28 ikkiga bo'lingan)
venv/Scripts/python.exe -m tools.mocktest.pdf_kesish \
  "mocktestlar/matematika/Matematika-MOCK-3-30savol (1).pdf" \
  --slug mat-mock-3 --kutilgan 30 --tashla 1 --birlashtir 27+28

# Fizika — 45 karta, so'ng 33-35 (Y-2 bloki) qayta yig'iladi
venv/Scripts/python.exe -m tools.mocktest.pdf_kesish \
  "mocktestlar/fizika/Fizika-MS-F-01-Savollar-tuzatilgan.pdf" \
  --slug ms-f-01-tayanch --usul matn --kutilgan 45
venv/Scripts/python.exe -m tools.mocktest.fizika_y2
```

`fizika_y2` alohida kerak: 33–35 topshiriqlari umumiy shart va A–F variantlar
ustunini baham ko'radi; oddiy kesuvchi har savolni faqat o'z qatori bo'yicha
kesadi va kartada na shart, na variantlar qoladi.

## Ikki sifat darvozasi

1. **Mazmun darvozasi** — `matndan_karta` kesim paytida har kartada savol
   raqami, yopiq savolda A–D, ochiq savolda a)/b) va ikkita `Javob:` borligini
   matn qatlami bo'yicha tekshiradi va yo'qolganini yozib beradi.
2. **Piksel darvozasi** — `venv/Scripts/python.exe -m scripts.check_question_images`
   chetdan kesilgan, juda past/baland va bo'sh kartalarni topadi.

Ikkalasi ham kerak: piksel darvozasi kartaning **oq hoshiyasi** tufayli
o'ngdan kesilgan matnni ko'rmaydi, mazmun darvozasi esa chizmaning kesilganini
ko'rmaydi.

## Manbadagi nuqsonlar (kesuvchi aybdor emas)

- **Tarix 6-savol**: chizmadagi rim raqamlari PDF matn qatlamida
  `I, II, II, I, V` — ya'ni III va IV o'rniga II va I. Variantlar esa I–V ga
  murojaat qiladi. Tuzatish faqat manba PDF'da bo'lishi kerak.
