# Brainstorm — IDC matematika workbook (master prompt bilan solishtirish)

**Sana:** 2026-09-09 · **Turi:** loyiha · **Chuqurlik:** Exploration

## 1. Maqsad

IDC matematika kitoblarining barcha qismlarini UZZEHN brendida, ishlash joyi bilan
professional PDF qo'llanmaga aylantirish. Kirish nuqtasi — foydalanuvchi bergan
40 bandli master prompt.

## 2. Hozirgi holat (audit natijasi)

Master prompt «nol'dan boshla» deb yozilgan, lekin ish ~70% qilingan.

| Manba | Holat |
|---|---|
| IDC Geometriya | **30/30 bob** — 2587 masala, `oquv_materiallari/matematika/idc-geometriya-qollanma/` |
| IDC-1 (algebra) | **20/29 mavzu** — `idc-1-qollanma/`; **10-, 22–29-mavzu qolgan** |
| IDC-2 | boshlanmagan |
| IDC-3 (4 qism) | boshlanmagan |
| IDC Stereometriya | boshlanmagan |
| Taksonomiya | `ai_ustoz.db`: `topics → subtopics → method_types` (2140 usul turi) — **mavjud** |
| Qism-mavzu qo'llanmalari (IDCsiz) | 230 PDF — `fanlar/matematika/qollanma/` |
| Quvur | `tools/materials/andoza/idc_*` — 134 skript |
| Brend | `@uzzehn_bot` suv belgisi andozada bor |

Manba fayllari: `mavzularboyicha/matematika/idc/` — 9 fayl (7 PDF + `IDC 3.zip` + 4 ta
3-qism bo'lagi). `IDC 3.zip` container, alohida workbook chiqarilmaydi.

## 3. Master prompt bilan ziddiyatlar

| # | Master prompt | Loyihadagi haqiqat |
|---|---|---|
| §15 | Har misolga katta bo'sh joy (1/2–1 bet) | Rad etilgan: 18 mavzu = 2153 bet → «umuman bo'lmaydi». Andozaga keltirilgach 541 bet |
| §10 | 12 blokli struktura (🎯🧠⚠️✅) | Andozada yo'q: nazariya → qism → usul → misol → katak |
| §17 | Solutions PDF | Yo'q — faqat javob kaliti `IDC_alg_<N>-mavzu_asl.tex` da |
| §2 | `data/fanlar/matematika/` | `oquv_materiallari/` + `tools/materials/andoza/` |
| §6 | Taksonomiya yaratilsin | Bazada allaqachon bor |
| §7 | Pilot mavzu tanlansin | Pilot bor: 69-mavzu/01-qism = tasdiqlangan andoza |

## 4. Qabul qilingan qarorlar

| Savol | Qaror |
|---|---|
| Andoza | **Boyitamiz, hajm o'zgarmaydi** — `ISH_JOYI = 34mm`, bir betda 4–6 misol saqlanadi |
| Yangi bloklar | Usul sarlavhasi ostida **«Tipik xatolar»** va **«Qisqa xulosa»** |
| «Qisqa xulosa» manbai | `method_types.canonical_template` — avtomatik, to'qish yo'q |
| «Tipik xatolar» manbai | **AI yozadi**, `method_types` ga yangi ustun, **mutaxassis tasdiqlamaguncha PDFga chiqmaydi** |
| Birinchi ish | **IDC-1 ni tugatish** — 10-, 22–29-mavzu (9 ta) |
| Ko'chirish | **Faqat IDC manba PDFlari** → `data/fanlar/matematika/01_pdf/idc/`. Chiqish papkalari joyida |
| Variant (A/B/C/D) | **Qo'shilmaydi** — IDC ochiq javobli kitob |
| Auto-publish | **false** — mutaxassis tasdig'isiz botga chiqmaydi |

## 5. Rad etilgan variantlar

- **Master promptni so'zma-so'z bajarish** — §15 bet sonini 541 → ~2000 ga chiqaradi,
  foydalanuvchi buni bir marta rad etgan.
- **Hamma fanni `data/fanlar/` ga ko'chirish** — tarix va fizika quvurlarini buzadi.
- **Solutions PDFdan boshlash** — eng qimmatli, lekin AI matematik xatosi to'g'ridan-to'g'ri
  o'quvchiga yetadi. Mutaxassis review quvuri qurilmaguncha kutadi.

## 6. Bajarish tartibi

1. **Andoza boyitish (pilot).** Bitta tayyor mavzuda (masalan IDC-1 01-mavzu) ikki yangi
   blokni qo'shib PDF yasash → foydalanuvchiga ko'rsatish → tasdiq.
2. **Migratsiya.** `method_types` ga `tipik_xato` + `tipik_xato_holati` ustunlari.
3. **IDC-1 tugatish.** 10-, 22–29-mavzu — asl ko'chirma → qo'llanma → PDF.
4. **50 tayyor PDFni qayta yig'ish** yangi andozada (IDC-1 20 ta + Geometriya 30 ta).
5. **IDC manba PDFlarini ko'chirish** `data/fanlar/matematika/01_pdf/idc/` ga.
6. Keyingi kitoblar: IDC-2 → IDC-3 (4 qism) → Stereometriya.

## 7. Ochiq savollar

- «Tipik xatolar» matnini kim tasdiqlaydi va qaysi ekranda? Mutaxassis paneli
  (`bot/handlers/ekspert/mutaxassis_panel.py`) hozir nimani ko'rsatadi?
- IDC-2 va IDC-3 uchun bet surilishi qo'lda o'lchanishi kerak (IDC-1 dagidek) —
  bu har kitobga qo'shimcha qo'l mehnati.
- Solutions PDF qachon? Mutaxassis review quvuri tayyor bo'lgach qaytamiz.

## 8. Aloqador

- [brainstorm-2026-08-11-matematika-qollanma.md](brainstorm-2026-08-11-matematika-qollanma.md)
- [../qollanma-yoriqnoma.md](../qollanma-yoriqnoma.md)
