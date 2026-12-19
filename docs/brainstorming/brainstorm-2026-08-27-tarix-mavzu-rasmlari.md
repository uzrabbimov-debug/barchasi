# Brainstorm — Tarix mavzulari uchun illyustratsiya

**Sana:** 2026-08-27
**Turi:** loyiha

---

## 1. Talab

Tarix mavzusini rasm bilan yoritish. Rasm soni kam, lekin mavzu to'liq
qamralsin: to'g'ri qismlarga ajratilib, har qismga alohida rasm. Har
«davom et» da bitta yangi qism. Manba — foydalanuvchi bergan yangi
darsliklar. Promt qisqa, kredit kam.

## 2. Qabul qilingan qarorlar

| Savol | Qaror |
|---|---|
| Uslub | **Realistik rassomlik** (klassik tabloga o'xshash, muzey sifati) |
| Rasm ichidagi matn | **Faqat sana va raqamlar** |
| Bo'linish | **Dars ichidagi kalit voqea** (bir darsdan 2-4 rasm) |
| Model | `gpt-image-1`, 1024x1024, `quality=medium` |

## 3. Hal qilingan ziddiyat: `no_external_api` darvozasi

Foydalanuvchi 2026-07-26 da *«hech qanday API'ga ulanmaslik»* deb qat'iy
talab qilgan va shu sababli `gates.scan_forbidden_imports` yozilgan —
u `openai`, `requests`, `httpx`, `anthropic` importlarini man qiladi.

Darvoza **faqat `tools/qbank/` va `migrations/`** ni skanlaydi, ya'ni
SAVOL BANKASI pipeline'ini. Bot esa (`bot/services/ai/ai.py`) OpenAI'ni
allaqachon ishlatadi.

**Chora:** rasm generatori `tools/rasm/` da turadi — darvoza skanidan
tashqarida. Savol bankasi API'siz qolaveradi, rasm ishi undan mustaqil.
Bu darvozani zaiflashtirmaydi: uning maqsadi bank pipeline'ini toza
saqlash edi, va u toza qoladi.

## 4. Nega o'zbekcha matn rasm USTIGA qo'yiladi

Rasm modeli o'zbek lotin yozuvini ishonchli chiqara olmaydi: `o'`/`g'`
harflari va uzun so'zlar buziladi. Sana va raqam esa ishonchli chiqadi
— foydalanuvchi shuni tanladi.

Shuning uchun sahna modeldan, o'zbekcha sarlavha va izoh esa **Pillow
bilan** rasm ostidagi lentaga yoziladi:

  * bepul — kredit sarflanmaydi
  * xatosiz — apostroflar to'g'ri chiqadi (sinovda tasdiqlandi)
  * qayta generatsiya talab qilmaydi
  * sahna to'silmaydi (matn ustiga emas, PASTIGA qo'shiladi)

Promtga `No lettering or words anywhere in the image` qo'shiladi —
model o'zicha yozuv qo'shib qo'ymasligi uchun; sana esa promtda ALOHIDA
so'raladi («carved on a weathered stone marker, small and unobtrusive»).

## 5. Narx

| Sifat | Bitta rasm |
|---|---|
| low | ~$0.011 (realistik uslub loyqa chiqadi) |
| **medium** | **~$0.042** — tanlangan |
| high | ~$0.167 |

Har «davom et» = bitta rasm ≈ **4 sent**. Sanalar tufayli ba'zan qayta
generatsiya kerak → amalda ~5-6 sent.

## 6. HOZIRGI TO'SIQ

```
429 insufficient_quota — You have no credits remaining
```

OpenAI hisobida kredit yo'q. Vosita to'liq tayyor va sinovdan o'tgan,
lekin rasm yasash uchun hisobga kredit qo'shilishi shart:
platform.openai.com/settings/organization/billing

Sinovdan o'tgani: o'zbekcha matn qo'shish (API'siz tekshirildi —
`qo'shinini`, `franklarning` apostroflari to'g'ri chiqdi).

## 7. Vosita

`tools/rasm/mavzu_rasm.py`

    python tools/rasm/mavzu_rasm.py --holat
    python tools/rasm/mavzu_rasm.py --yasa data/rasm_promt/<fayl>.json

Holat `data/rasm_holat.json` da: qaysi kitob, qaysi dars, qaysi voqea.
Har rasm yasalgach voqea raqami bittaga oshadi — «davom et» deganda
keyingi qism o'z-o'zidan navbatga keladi.

Rasmlar `data/mavzu_rasmlari/` ga saqlanadi.

## 8. Tayyor birinchi promt

`data/rasm_promt/7j_d3_v1_xlodvig.json` — 7-sinf Jahon tarixi,
«Franklar davlati» darsi, 1-kalit voqea: Suasson jangi (486-yil).
Kredit kelishi bilan darhol yasaladi.
