# UZZEHN Moliya va buxgalteriya moduli

## Tarkib
| Fayl | Vazifasi |
|---|---|
| `bot/moliya/schema.sql` | Sxema: hisoblar, kassalar, kontragentlar, jurnal, sotuv/xarajat yozuvlari, qarzlar, investitsiyalar, ulush qoidalari, taqsimotlar, bank importi, cheklar, Meta statistikasi, rollar, audit. Triggerlar: debet=kredit, tasdiqlangan yozuv o‘zgarmaydi/o‘chmaydi, yopilgan oyga yozilmaydi. |
| `bot/moliya/core.py` | Ikkiyoqlama buxgalteriya yadrosi va barcha operatsiyalar. |
| `bot/moliya/integrations.py` | Bot sotuvlari sinxroni, bank PDF/XLSX/CSV importi, Telegram cheklari, Meta sarfi. |
| `bot/moliya/reports.py` | Dashboard, P&L, Cash Flow, fanlar, hamkorlar, kassalar, qarzlar, marketing; Excel/PDF. |
| `webapp/moliya_api.py` | `/api/moliya/*` API va `/moliya` sahifasi (Telegram initData bilan kirish, RBAC). |
| `webapp/static/moliya.html` | Administrator paneli (desktop + mobil). |
| `bot/handlers/admin/moliya_bot.py` | `/moliya`, `/kirim`, `/chiqim`, `#chek`, chek guruhi, 10 daqiqalik sinxron. |
| `tests/moliya/test_moliya.py` | 25 ta majburiy ssenariy + sinxron va eksport testlari. |

## Asosiy qoidalar
- Pul — butun son, tiyinda. FLOAT yo‘q.
- Har yozuv `draft → posted`; posted yozuv faqat teskari yozuv (`bekor_qilish`) bilan tuzatiladi.
- Takrorlanishdan `idempotency_key` himoya qiladi: `sale:bot_sales:<id>`, `bank:<fingerprint>`, `receipt:<chat>:<msg>`, `dist:<id>`.
- Ma’lumotlar alohida `data/moliya.db` faylida; `ai_ustoz.db` faqat **o‘qiladi**.
- Kassalararo o‘tkazma daromad ham, xarajat ham emas. Investitsiya daromad emas (kapital 3000 yoki qarz 2200).
- Hamkor shaxsiy pulidan to‘lasa: Dt Xarajat / Kt Hamkor. Qaytarilganda: Dt Hamkor / Kt Kassa — xarajat ikkinchi marta yozilmaydi.
- Kurs to‘lovi (siyosat «muddat»): Kt 2100 (oldindan olingan), kurs davomida kunlar ulushida 4000 ga o‘tadi.
- Foyda: faqat **tasdiqlangan** ulush qoidalari; yig‘indi ≤ 100%; qoldiq biznesda qoladi; zarar taqsimlanmaydi; pul to‘lovi qo‘lda qayd etiladi.
- Meta sarfi faqat statistika; xarajat bank billing to‘lovi orqali bir marta kiradi.
- TBC kirimi avtomatik sotuv emas, Uzum chiqimi avtomatik xarajat emas — har bank qatori administrator tasdig‘idan o‘tadi.

## Hisoblar rejasi
1100… kassalar · 1300… kontragentlar (+ u bizdan qarzdor, − biz qarzdormiz) · 2100 oldindan olingan to‘lovlar · 2200 investorlar oldidagi qarz · 2400 soliq majburiyati · 3000 kapital · 3100 taqsimlanmagan foyda · 3200 taqsimlangan foyda · 4000 sotuv · 4100 qaytarishlar · 4900 boshqa daromad · 5000 xarajatlar · 5900 soliq.

## Rollar
super (hammasi, ulush va taqsimotni tasdiqlash, oyni qayta ochish) · buxgalter (yozish va tasdiqlash) · admin (yozadi, yozuvlari tasdiq kutadi) · hamkor/ustoz (faqat o‘z hisobi va ruxsat berilgan fanlar) · koruvchi (faqat ko‘rish).
`ADMIN_IDS` dagi ID lar avtomatik super. Boshqalar panel → Sozlamalar → Rollar orqali.

## Sozlash (.env)
```
MOLIYA_DB=data/moliya.db
MOLIYA_SRC_DB=data/ai_ustoz.db
MOLIYA_CHEK_CHAT=-100…        # xarajatlar guruhi (bot a’zo bo‘lishi kerak), ixtiyoriy
MOLIYA_SUPER_IDS=…            # ixtiyoriy, ADMIN_IDS ga qo‘shimcha
```

## Ishga tushirish (production — faqat egasining roziligi bilan)
1. Zaxira: `cp -a /root/uzzehn /root/backups/uzzehn_pre_moliya_<sana>` (venv’siz) va `data/ai_ustoz.db` nusxasi.
2. Fayllarni nusxalash (yangi fayllar; mavjudlaridan faqat 2 ta qator qo‘shiladi):
   - `webapp/server.py` oxiriga: `from webapp.moliya_api import mount as _moliya_mount; _moliya_mount(app)`
   - `bot/main.py` da `_tez_q.qorovul` dan keyin: `dp.include_router(moliya_bot.router)` va startup’da `asyncio.create_task(moliya_bot.sinxron_loop())`.
3. Testlar: `venv/bin/python -m pytest -q tests/moliya`.
4. Restart 01:30–05:00 oralig‘ida: `systemctl restart uzzehn_web uzzehn_bot`.
5. Tekshiruv: `/moliya` sahifasi, `/moliya` bot buyrug‘i, birinchi sinxron natijasi.

## Orqaga qaytarish
- `server.py` va `main.py` dagi qo‘shilgan qatorlarni olib tashlash (yoki zaxiradagi fayllarni qaytarish) va restart.
- `data/moliya.db` alohida fayl: o‘chirish yoki nomini o‘zgartirish asosiy botga ta’sir qilmaydi.
- `ai_ustoz.db` ga modul hech narsa yozmaydi.

## Ochiq qolgan masalalar
- TBC va Uzum PDF ko‘chirmalari hali kelmadi: PDF parser umumiy «sana · izoh · summa» qolipida, haqiqiy fayllarda sozlanishi kerak. Excel/CSV import ishlaydi.
- Hamkorlar ulushlari audioyozuvlardan olinib, egasiga tasdiqlatiladi — hozircha qoidalar bo‘sh.
- Qo‘lyozma jadvallardagi tarixiy ma’lumotlar (oldi-berdi, Ilyos–Rufat, investitsiyalar) rasmlar kelgach import preview orqali kiritiladi.
- Meta Ads o‘qish uchun ulanish kerak (Composio Meta Ads ulanmagan); hozir statistika qo‘lda/fayl orqali.
- Telegram guruhining eski xabarlari: bot guruhga qo‘shilgunga qadar bo‘lgan xabarlarni ko‘ra olmaydi — Telegram Desktop eksporti (JSON) orqali import qilinadi.
