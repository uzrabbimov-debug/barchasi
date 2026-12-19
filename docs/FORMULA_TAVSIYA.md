# 🧮 FORMULALARNI TO'G'RI YUBORISH — TAVSIYALAR

> Maqsad: testlar userga 100% tushunarli bo'lsin — formula hech qachon buzilmasin.
> Hozirgi tizim: Unicode (oddiy math) + codecogs PNG (murakkab). Kuchli, lekin bo'shliqlar bor.

---

## 🔴 ENG KATTA MUAMMO — variant tugmalaridagi formula
**Hozir:** [keyboards.py:64](bot/keyboards.py#L64) — variantlar **inline tugma**, tugmaга faqat matn sig'adi, **60 belgiга kesiladi**, rasm qo'yib bo'lmaydi.
Murakkab variant: `(x²+2x+1)/(x-3)` → tugmaда `(x²+2x+1)/(x-3` (kesilgan, chalkash).

**Yechim (eng tushunarli):** murakkab math bo'lган testни **butun savol + 4 variant bitta RASM** qilib yuborish, tugmaда faqat **A · B · C · D**.
```
[ RASM: savol matni
  A) (x²+2x+1)/(x-3)
  B) ...
  C) ...
  D) ... ]
[ A ][ B ][ C ][ D ]   ← tugmalar
```
→ Formula doim mukammal ko'rinadi, tugma toza.

---

## 1. Savolда auto-PNG o'chirilgan
**Hozir:** [tests.py:94](bot/handlers/oquv/tests.py#L94) — `auto_png=False`. Murakkab savol faqat Unicode bilan ketadi (fraksiya `(a)/(b)` ko'rinishida — xunuk).
**Tavsiya:** murakkab math (`has_complex_math`) bo'lganда savolни **PNG** qilib ber. Oddiy savol (x², √2) — Unicode (tez). Aralash rejim.

---

## 2. Qaror qoidasi: qachon rasm, qachon Unicode
| Holat | Usul | Sabab |
|-------|------|-------|
| `x²`, `√2`, `π`, `≤`, oddiy | **Unicode** | Tez, toza, rasm shart emas |
| Fraksiya, ildiz ichi murakkab, integral, matritsa, daraja ko'p qavatли | **PNG rasm** | Unicode buzadi |
| Variant formulali | **Savol+variant bitta rasm** + A/B/C/D | Tugmaда formula ko'rinmaydi |
> `has_complex_math()` allaqachon shu farqni aniqlaydi — undan foydalanish kerak.

---

## 3. PNG keshlash (tezlik + ishonchlilik)
**Hozir:** [latex_render.py:234](bot/services/kontent/latex_render.py#L234) — har ko'rsatishда codecogs'ga **internet so'rov** (~300-800ms, ba'zan tushadi).
**Tavsiya:**
- Render qilинган PNG'ni **Telegram `file_id`** bilan saqlash (DB'да test yoniga)
- Keyingi safar — qayta render emas, tayyor `file_id` (darhol, internetsiz)
- Bir marta render → cheksiz tez qayta ishlatish
**Ta'sir:** test 2-3 barobar tez ochiladi, codecogs tushса ham eski rasm ishlaydi.

---

## 4. Lokal render (codecogs'ga bog'liqlikni kamaytirish)
**Hozir:** tashqi xizmat (codecogs) — tushса formula ko'rinmaydi.
**Tavsiya:** `matplotlib` (mathtext) bilan **lokal** render — offline, tez, ishonchli. codecogs faqat zaxira.
> matplotlib o'rnatилган bo'lsa — eng barqaror yechim.

---

## 5. AI ekstraktsiyada toza LaTeX (manbada to'g'ri saqlash)
**Hozir:** [document_extractor.py](bot/services/kontent/document_extractor.py) promti formulani `$...$` LaTeX'да so'raydi — yaxshi.
**Tavsiya (mustahkamlash):**
- AI'ga: "har formula ALBATTA `$...$` ichida, oddiy matn aralashmasin"
- Saqlашdан oldin **validatsiya**: `$` juft yopilganmi, `\frac` to'liqmi — buzuq bo'lsa belgilab qo'y
**Ta'sir:** garbage-in oldini oladi — manba toza bo'lsa, render doim to'g'ri.

---

## 6. Variantларни tartibli ko'rsatish (kichik, lekin muhim)
- Har variant **yangi qatorдан**, `A)` `B)` aniq ajratилган
- Uzun variant — `…` o'rniga rasmда to'liq
- Bir xil uzunlikда tekislash (o'qish oson)

---

## 🎯 PRIORITET
| Tavsiya | Effekt | Mehnat | Tartib |
|---------|--------|--------|--------|
| Variant formulali → savol+variant RASM + A/B/C/D | 🔥🔥🔥 | O'rta | **1** |
| Savolда murakkab math → auto-PNG yoqish | 🔥🔥 | Past | 2 |
| PNG keshlash (file_id) | 🔥🔥 | O'rta | 3 |
| Lokal matplotlib render | 🔥🔥 | O'rta | 4 |
| AI LaTeX validatsiya | 🔥 | Past | 5 |

---

## ✅ XULOSA
Eng katta yutuq: **murakkab math testни butun savol+variant RASM qilib, tugmaда A/B/C/D** — formula hech qachon buzilmaydi, tugma toza. Keyin **keshlash** (tezlik) va **lokal render** (ishonchlilik).
Oddiy testlar Unicode'да qoladi (tez) — faqat murakkablari rasmga o'tadi.
