# Fizika savollari — yozuv standarti

Yangi bazaga (`data/fzikayangibaza/fizika.db`) yoziladigan har bir savol
shu qoidalarga bo'ysunadi. Qoidalar tajribadan chiqqan: har biri
ilgari PDF da ko'rilgan haqiqiy nuqsonni to'xtatadi.

## 1. Matematik yozuv

| To'g'ri | Noto'g'ri | Nega |
|---|---|---|
| `$v_{0}$`, `$h_{1}$` | `v0`, `h1` | indeks math ichida bo'lishi kerak |
| `$t^{2}$`, `$v^{2}$` | `t^2`, `t2` | daraja math ichida |
| `m/s$^{2}$` | `m/s2`, `m/s^2` | birlik darajasi |
| `$45^{\circ}$` | `45^0`, `45⁰` | gradus — ustki NOL emas |
| `$\cdot$` | `*` | ko'paytirish |
| `$\sqrt{2gh}$` | `sqrt(2gh)`, `ildiz(2gh)` | ildiz |
| `$\alpha$`, `$\mu$` | `alfa`, `mu` | grek harflari |
| `$0{,}5$` | `0.5` | o'nlik vergul (LaTeX da `{,}`) |
| `« »` | `" "`, `“ ”` | qo'shtirnoq |
| `'` (to'g'ri) | `` ` ``, `’`, `‘`, `ʻ` | apostrof |
| `tg`, `ctg` | `tan`, `cot` | o'zbek darslik standarti |

**Eng muhim qoida — TARTIB.** Matematika bo'lagi (`$...$`) yasalgandan
keyin uning yoniga yoki ichiga belgi qo'shilsa, ajratkich buziladi.
Shuning uchun ildiz, indeks va daraja bir martada yoziladi:

- `$\sqrt{v_{1}^{2} + v_{2}^{2}}$` — to'g'ri
- `$\sqrt{v$_{1}$^{2}}$` — buzuq, LaTeX kesiladi

## 2. Unicode belgilar — TAQIQ

Bu belgilar hujjat shriftida yo'q va **xato bermasdan yo'qoladi**:

    ₀ ₁ ₂ ₃ ₄ ₙ ₓ ⁰ ¹ ² ³ ⁴ ⇒ ≈ ≤ ≥ ✓ ≠ ∞ ∑ ÷ ↔

`v₀ = 30 m/s` PDF da `v = 30 m/s` bo'lib chiqadi — savol ma'nosi
buziladi. Ularning o'rniga LaTeX buyrug'i yoziladi:
`$v_{0}$`, `$\Rightarrow$`, `$\approx$`, `$\leq$`.

## 3. Savol matni

- To'liq, mantiqan tugallangan; yechish uchun yetarli ma'lumot bo'lsin.
- Manba raqami, bet kolontituli, «Javob:» kabi chiqindi qo'shilmaydi.
- Tekshiruvchining ichki qaydlari (`MANBA MUAMMOSI`, `ajratuvchi`,
  `qo'lda tiklandi`) YOZILMAYDI.
- Savol matni javob variantlarini o'z ichida sanab bermaydi.
- Mavzu chegarasidan chiqmaydi: gorizontal otish qismiga qiya otish
  masalasi yozilmaydi.

## 4. Variantlar

- To'rttadan (A, B, C, D), bittasi to'g'ri.
- Hammasi bir xil formatda va birlikda.
- Manbada 5 variant (A–E) bo'lsa — eng zaif chalg'ituvchi olib
  tashlanadi, to'g'ri javob saqlanadi, harf qayta hisoblanadi.

## 5. Yechim

Har qadam alohida qatorda, tuzilma:

    Berilgan: barcha kattaliklar indeks va birligi bilan
    Topish: ...
    Formula: mavzuga oid asosiy formula
    Qadamlar: har qadamda nega shunday qilinayotgani 1 jumla bilan
    Javob: variant harfi bilan

Yechimning natijasi variantlardan biriga **aynan** mos kelishi shart.
Manba kaliti bilan solishtiriladi; nomuvofiq bo'lsa savol
`holat='shubha'` bo'lib qoladi va odam qaroriga chiqadi.

## 6. Chizmalar

- Chizmaga tayanadigan savolning TikZ chizmasi **shart**.
- Chizma manbadagidek bo'ladi: o'lchovlar yuqori aniqlikda
  (`dtm2019_kesim.py`, 300+ dpi) o'lchab olinadi.
- Ranglar: `tzaso` (asosiy), `tzurg` (urg'u), `tzoch` (ochiq fon),
  `tzyash` (ikkinchi urg'u), `kul` (o'lchov chiziqlari).
- Chizma kompilyatsiya qilinadi VA PNG ga chiqarib ko'z bilan
  ko'riladi: yorliq strelka ustiga tushmaganmi, tayanch to'g'ri
  joydami — bular LaTeX xatosi bermaydi.

## 7. Darvoza

Savol `holat='tayyor'` bo'lishi uchun:

1. Yozuv standartiga mos (yuqoridagi jadval)
2. Taqiqlangan Unicode belgi yo'q
3. `$` muvozanatda, LaTeX xatosiz teriladi
4. Javob kalit bilan mos
5. Chizma kerak bo'lsa — bor va vizual ko'rikdan o'tgan
6. Usul turiga to'g'ri bog'langan
7. Mavzu chegarasidan chiqmagan
