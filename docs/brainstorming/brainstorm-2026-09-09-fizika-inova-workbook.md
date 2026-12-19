# Brainstorm: UZZEHN Fizika — INOVA asosidagi Workbook va taksonomiya

**Sana**: 2026-09-09
**Turi**: Loyihaviy
**Holat**: Qarorlar qabul qilindi, ishlash boshlanmagan

---

## Mavzu

Fizika fanining butun kontenti (taksonomiya, savol banki, workbook PDF) yagona
manba — INOVA to'plami asosida qurilsin. Manbadan tashqari hech narsa
taksonomiyaga kirmasin.

---

## Audit natijasi (2026-09-09)

### Manba fayl
- Yo'l: `fanlar/fizika/INOVA/Innova to'plam 2023.pdf` (topshiriqda `INOVA kitob`
  deyilgan — bunday papka yo'q)
- 357 bet, muallif Sardor Berdiyev, Innova o'quv markazi
- PDF ichida TOC bookmark yo'q; mundarija 1–4-betlarda matn holida

### Struktura
- 13 bo'lim (KINEMATIKA, DINAMIKA ASOSLARI, STATIKA, SUYUQLIK VA GAZLAR
  MEXANIKASI, TEBRANISH VA TO'LQINLAR, MOLEKULAR FIZIKA, TERMODINAMIKA
  ASOSLARI, ELEKTROSTATIKA, O'ZGARMAS TOK QONUNLARI, TURLI MUHITLARDA ELEKTR
  TOKI, ELEKTROMAGNIT HODISALAR, ELEKTROMAGNIT TEBRANISHLAR VA TO'LQINLAR,
  OPTIKA)
- 143 raqamlangan mavzu
- **Qismiy mavzu darajasi INOVAda YO'Q** — mundarija ikki darajali

### Eng muhim topilma: INOVA — darslik emas, test to'plami
Mavzu sarlavhasidan keyin darhol `1. ... A) B) C) D) E)` boshlanadi. Bo'lim
oxirida javob kaliti (`1b 2c 3b ...`).

INOVAda umuman yo'q: nazariya matni, formula bloklari, tushuntirish, sxema
izohi, "NIMA UCHUN?", "ADASHMANG!".

Topshiriqning 12-bandidagi 13 elementdan faqat 4 tasi manbadan chiqadi:
sarlavha, original savol, rasm/grafik, working area.

### Allaqachon mavjud ish
`fanlar/fizika/PREMIUM_INNOVA/`:
| Narsa | Holat |
|---|---|
| `00_INDEX/innova_mundarija.xlsx` | 143 mavzu + bet diapazoni |
| `00_INDEX/crosswalk.csv` | 4356 qator, eski taksonomiya ↔ INOVA |
| `uslub/premium.sty` | LaTeX dizayn |
| 143 mavzu papka strukturasi | tayyor |
| Tayyor PDF | 23/143 (`build_progress.json`) |
| Skriptlar | `mund.py`, `cross.py`, `mashq.py`, `progress.py` |

`build_progress.json` izohi: `fanlar/fizika/Bazauchun` va `fanlar/fizika/mavzular`
papkalari 2026-09-08 kuni diskdan yo'qolgan.

### Mavjud PDFda topilgan buzilishlar
Namuna: `002_Togri-chiziqli-tekis-harakat_mashq.pdf` (23 bet)

1. **Variant kesilgan** — INOVAda A–E (5 ta), PDFda A–D (4 ta). E o'chirilgan.
   → 13-band buzilgan
2. **Source o'quvchiga ko'rinadi** — savol tagida "Innova, 2-bo'lim, 1-savol"
   → 8-band buzilgan
3. **Header eski taksonomiya** — "I. Mexanika · 1. Kinematika", INOVAda esa
   "KINEMATIKA → 2. To'g'ri chiziqli tekis harakat"
   → 2 va 9-band buzilgan
4. **Raqam chalkashligi** — "2-bo'lim" deyilgan, aslida 2-**mavzu**. Bo'lim
   KINEMATIKA. (Tarix darsligidagi § siljishi bilan bir xil tuzoq.)

---

## O'rganilgan asosiy savollar

- INOVAda nazariya yo'q ekan, workbookdagi nazariya bloklari 22-bandni
  buzmaydimi?
- Mavjud 23 PDF va crosswalk qayta ishlansinmi yoki davom ettirilsinmi?
- INOVA javob kaliti qayerga boradi?
- 4000+ savolni 357 betdan qanday ko'chirish source fidelity ni saqlaydi?
- Qismiy mavzu darajasi manbada yo'q — bot taksonomiyasi qanday bo'ladi?

---

## Qabul qilingan qarorlar

### 1. Nazariya — bor, lekin belgilangan
Nazariya, formula, "NIMA UCHUN?", "ADASHMANG!" bloklari yoziladi, ammo INOVA
savollaridan **vizual ajratiladi**. Excelda `source_type` ustuni farqlaydi:
- `INNOVA` — asl savol, rasm, sarlavha (o'zgartirilmaydi)
- `UZZEHN` — nazariya, formula bloki, ADASHMANG (UZZEHN qo'shimchasi)

Mutaxassis reviewda UZZEHN qismi alohida tekshiriladi.

### 2. Mavjud ish davom ettiriladi
- `premium.sty` dizayn asos bo'lib qoladi
- `crosswalk.csv` saqlanadi (10-band: eski bog'lanishlar yo'qolmasin)
- Kontent quvuri qaytadan yoziladi (yuqoridagi 4 buzilish tufayli)
- Mavjud 23 PDF yangi standart bo'yicha qayta tekshiriladi, kerak bo'lsa
  qayta render qilinadi

### 3. Javob kaliti — bazaga, PDFga emas
INOVA javob kaliti (`1b 2c ...`) bot bazasiga savol↔to'g'ri javob ko'rinishida
kiritiladi. Hech qaysi workbook PDFda chiqmaydi (14-band).
Bu bot uchun 4000+ tayyor, kaliti bor savol degani — memory'dagi "savol
to'qilmaydi" qoidasiga to'liq mos.

### 4. Ko'chirish usuli — matn + rasm kesish
PyMuPDF: savol matni matn qatlamidan, rasm/grafik bet koordinatasidan PNG
sifatida kesiladi. Xavf: murakkab formulalar (kasr, ildiz) Unicode'da
buzilishi mumkin → QUESTION QA da har savol asl bet bilan solishtiriladi.

### 5. Namuna mavzu — 9. Tekis o'zgaruvchan harakatni grafik ravishda tasvirlash
Bet 22–28 (7 bet). Grafiklar ko'p → rasm kesish sifati va grafik uchun
katta working area bir vaqtda sinaladi.

### 6. Excel — bitta joyda
`fanlar/fizika/INOVA_mundarija.xlsx`. Eski `00_INDEX/innova_mundarija.xlsx`
shu yerga ko'chiriladi va kengaytiriladi; skriptlar yo'li yangilanadi.
Sheetlar: `Mundarija`, `Coverage`, `Source_Map`.

### 7. Qismiy mavzu — bo'sh qoladi
INOVAda bu daraja yo'q, 3-band uni to'qishni taqiqlaydi. Excelda ustun bor,
lekin 143 qatorda bo'sh. Bot taksonomiyasi ham ikki darajali bo'ladi
(FIZIKA → BO'LIM → MAVZU).

Eski Excel'dagi `qism_mavzu` qiymatlari `crosswalk.csv` da qoladi — legacy
mapping sifatida, canonical taksonomiyaga kirmaydi.

---

## Hal qilinmagan / keyingi bosqichga

- **Hajm**: 143 mavzu × ~20 bet ≈ 2800 bet PDF. Phase 2 ni qismlarga bo'lish
  kerak (bo'lim bo'yicha bosqichma-bosqich?).
- **UZZEHN nazariyasini kim yozadi** — model yozganda 143 mavzu uchun fizika
  QA yuki juda katta. Mutaxassis review quvuri kerak.
- **Botga import** — canonical taksonomiya `subject` jadvaliga qanday
  bog'lanadi, eski 22 mavzu qanday arxivlanadi (10-band).
- **Rasm sifati** — 357 betning rasm qatlami tekshirilmagan; grafiklar vektor
  yoki raster ekani noma'lum.

---

## Keyingi qadamlar

- [ ] `INOVA_mundarija.xlsx` yaratish — 3 sheet, 143 qator, bet diapazoni bilan
- [ ] Savol ko'chirish skriptini yozish (matn + rasm kesish, PyMuPDF)
- [ ] 9-mavzu (22–28 bet) uchun savollarni ko'chirish va QA qilish
- [ ] `premium.sty` ni yangi standartga moslash: INOVA header, source yashirish,
      5 variant saqlash, katta working area
- [ ] Namuna workbook PDF render qilish
- [ ] 9 bosqichli QA (27-band)
- [ ] Foydalanuvchiga: namuna PDF + Excel + audit report → **TO'XTASH**

---

## Qo'shimcha qaror (2026-09-09, ikkinchi tur): Katakli yechim maydoni

Working area chiziq emas, **katakli daftar varag'i** bo'ladi.

### Grid texnik talab
- Katak: 5 mm × 5 mm (A4 printda maktab daftariga yaqin)
- Rang: juda och ko'k yoki och kulrang, past kontrast
- Har 5 katakda biroz kuchliroq chiziq (majburiy emas)
- **Vector** (TikZ/PGF), bitmap emas — zoomda xiralashmasin, fayl hajmi nazoratda
- Millimetrli qog'ozdek zich bo'lmasin

### Maydon balandligi — savol turiga qarab
| Tur | Tavsif | Balandlik |
|---|---|---|
| A | juda sodda | 5–6 katak qator |
| B | 1 qadamli hisob | 8–10 katak qator |
| C | o'rtacha | ~1/4 sahifa |
| D | grafik + hisob | ~1/3 sahifa |
| E | murakkab | 1/2 sahifa |
| F | ko'p bosqichli | 1 to'liq sahifa |

Hamma savolga bir xil maydon berilmaydi — har savol turi Excelda belgilanadi.

### Grafik savollar
- Asl grafik yuqorida, katakli maydon pastida
- **Tayyor koordinata o'qi chizilmaydi** agar asl savolda yo'q bo'lsa — bu
  o'quvchiga hint berib qo'yadi

### Watermark
Katakli maydon o'rtasiga tushmasin. Header/footer oralig'ida yoki katak ostida
juda shaffof.

### Savol bloki yakuniy ko'rinishi
```
Savol №
Savol matni
[grafik / rasm]
A) ... B) ... C) ... D) ... E) ...
✍️ ISHLASH UCHUN JOY
[ KATAKLI MAYDON ]
```

### Katak QA (VISUAL QA ga qo'shiladi)
- Kataklar juda to'q emasmi / juda xira emasmi
- Grid savol grafikiga o'xshab qolmayaptimi
- Printda va telefonda qanday chiqadi
- Katak soni yechim uchun yetarlimi
