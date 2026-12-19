# Baholash shkalasi — θ → T-ball → daraja → OTM balli

Mock natijasi rasmiy Milliy Sertifikat mantig'i bo'yicha hisoblanadi.
Kod: [`bot/services/mock/mock_engine.py`](../../bot/services/mock/mock_engine.py),
θ hisobi: [`bot/services/oquv/rasch.py`](../../bot/services/oquv/rasch.py),
guruh statistikasi: `mock_store.guruh_statistikasi`.

## 1. Rasch (1PL IRT) — qobiliyat θ

Savolga oldindan qat'iy ball yozilmaydi. Avval savolning qiyinligi `b`
aniqlanadi (savolni ishlagan talabgorlarning necha foizi to'g'ri yechgani),
so'ng talabgorning qobiliyati θ topiladi:

```
P(to'g'ri) = 1 / (1 + e^(b − θ))
```

θ maksimal ishonchlilik usuli bilan (Newton–Raphson) yechiladi.

**Cheklov.** 1PL modelda θ faqat to'g'ri javoblar *soniga* bog'liq —
«qiyinini yechgan ko'proq oladi» degan xulosa 2PL/3PL ga tegishli.
Qiyinlik `b` hozircha MS ball og'irligidan taxmin qilinadi
(`rasch.qiyinlik_ballan`); javoblar to'plangach `tools/rasch_calibrate.py`
bilan qayta hisoblanadi.

## 2. T-ball — guruh ichida standartlashtirish

```
Z = (θ − μ) / σ
T = 50 + 10 × Z
```

μ va σ — shu mockni **yakunlagan** barcha o'quvchilarning θ statistikasi.
O'rtacha natija ≈ 50 T-ball, bir standart og'ish yuqorisi ≈ 60.

**Guruh kichik bo'lsa.** `GURUH_MIN = 15` tadan kam yakunlangan urinish
bo'lsa (yoki σ = 0 chiqsa) T ishonchsiz. Bunda `t_ball_taxminiy(percent)`
ishlatiladi — foizda o'rtacha 50, og'ish 15 deb qabul qilinadi — va
natijada **«taxminiy»** deb ochiq yoziladi. Guruh to'lgach har yangi
yakunlashda T qaytadan, haqiqiy μ va σ bilan hisoblanadi.

## 3. Sertifikat darajasi (T-balldan)

| T-ball | Daraja |
|---|---|
| ≥ 70 | A+ |
| 65 – 69,9 | A |
| 60 – 64,9 | B+ |
| 55 – 59,9 | B |
| 50 – 54,9 | C+ |
| 46 – 49,9 | C |
| < 46 | sertifikat berilmaydi |

## 4. OTM kirish balli

A+ va A — fan bo'yicha maksimal ball. Qolganlari proporsional:

```
OTM = min(maks, T × maks / 65)
```

1-fan maksimali **93**, 2-fan maksimali **63**. Tekshirilgan qiymatlar
(`tests/test_mock_engine.py::test_otm_balli_rasmiy_jadvalga_mos`):

| T-ball | Daraja | 1-fan | 2-fan |
|---|---|---|---|
| 65+ | A+, A | 93 | 63 |
| 64,9 | B+ | 92,86 | 62,90 |
| 60 | B+ | 85,85 | 58,15 |
| 55 | B | 78,69 | 53,31 |
| 50 | C+ | 71,54 | 48,46 |
| 46 | C | 65,82 | 44,58 |

## 5. Til va adabiyot fanlari (yozma ish)

Yozma ish 24 ballik mezonda baholanadi va 75 ballik shkalaga o'tkaziladi:

```
yozma75 = 27 + 2 × yozma24      (yozma24 > 0 bo'lsa), aks holda 0
```

24 → 75; har 0,5 ball kamayganda 75-ballik 1 ga kamayadi (23,5 → 74 …
0,5 → 28). Yakuniy ball — test va yozma ishning o'rta arifmetigi:
`me.til_yakuniy(test_t, yozma24)`.

Bu funksiyalar tayyor va sinovdan o'tgan, lekin hozircha botda til fani
mocki yo'q — til fani qo'shilganda ulanadi.

## 6. Nima rasmiy, nima taxminiy

| Qism | Holat |
|---|---|
| Daraja chegaralari, OTM formulasi, yozma ish jadvali | Rasmiy hujjatdan |
| θ hisobi (1PL) | Standart model, kodda |
| Savol qiyinligi `b` | **Taxminiy** — MS ball og'irligidan; kalibratsiya kerak |
| μ va σ | Bizning guruhdan (DTM ning umumiy statistikasi emas) |

Shuning uchun botdagi T-ball DTM chiqaradigan ball bilan aynan bir xil
bo'lishi shart emas — shkala va daraja mantig'i bir xil, statistika bazasi
boshqa. Foydalanuvchiga shu ochiq aytiladi («Ball qanday hisoblanadi?»
tugmasi, `SHKALA_IZOHI`).
