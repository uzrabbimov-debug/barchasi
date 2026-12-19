# 🔢 BOT MURAKKAB TESTLARNI QANDAY KO'RINISHDA CHIQARADI

**Fayl:** `bot/services/kontent/latex_render.py` (28 KB — render yadrosi)
**Bog'liq:** `bot/handlers/oquv/tests.py` (`_send_question`), `bot/keyboards.py` (`test_options_kb`)
**Holat:** Bazada 501 test — quyidagi turlarda

---

## 1. MUAMMO

Telegram chat **LaTeX'ni o'zi render qilmaydi**. Ammo testlar matematik:
`x²`, `√12`, `∫ x dx`, `$\frac{a+b}{2}$`, `sin²(x)`, `log₂(8)`, `(a+b)²` ...

Shuning uchun bot har bir savolni yuborishdan oldin **3 bosqichli transformatsiya** qiladi.

---

## 2. BAZADAGI TESTLAR — REAL TAQSIMOT (501 ta)

| Tur | Soni | Misol | Qanday chiqadi |
|---|---|---|---|
| **plain** (oddiy matn) | 292 | "To'g'ri javobni toping" | To'g'ridan-to'g'ri HTML matn |
| **unicode-math** | 134 | `x² - 5x + 6 = 0`, `√12`, `∫ x dx`, `log₂(8)` | Unicode belgilar (matn ko'rinishida) |
| **dollar-latex** (`$...$`) | 62 | `$\frac{x+1}{2}$`, `$\sqrt{a^2+b^2}$` | Unicode YOKI PNG rasm |
| **math-italic** | 13 | `2sin(7𝜋/6)` | Unicode (maxsus harflar saqlanadi) |

> Ya'ni testlarning **~85%** toza matn/Unicode bilan chiqadi (tez, rasm shart emas),
> **~15%** murakkab formula — PNG rasm sifatida render qilinadi.

---

## 3. SAVOL QANDAY KO'RINADI (real namuna)

### Oddiy / Unicode-math (ID 1 — bazadan)
```
📐 Algebra — savol 1

❓ Tenglamani yeching: x² - 5x + 6 = 0

⏱ Vaqt cheklanmagan

  [ A) x = 1, 2 ]
  [ B) x = 2, 3 ]
  [ C) x = 3, 4 ]
  [ D) x = -2, -3 ]
```
- Savol matni — HTML matn (`x²` Unicode superscript)
- Variantlar — **inline tugmalar** (`test_options_kb`), har biri bosiladi
- Vaqt cheklanmagan (bepul rejimda)

### Murakkab LaTeX (`$...$` bo'lsa — ID misol)
```
📐 Algebra — savol 2

❓ Ifodani soddalashtiring: [📷 formula 1]

  [📷 Formula 1 — rasm] ← latex.codecogs.com render
                          ostida variant tugmalari
  [ A) ... ] [ B) ... ] [ C) ... ] [ D) ... ]
```
- `$\frac{x+1}{2}$` matn ichida **`[📷 formula 1]`** belgisi bilan almashtiriladi
- Keyin alohida **PNG rasm** yuboriladi (oq fon, dpi 220)
- Variant tugmalari **oxirgi rasmga** biriktiriladi

---

## 4. RENDER PIPELINE — 3 BOSQICHLI FALLBACK

`send_rich_text()` / `prepare_text_for_telegram()` quyidagicha ishlaydi:

```
        ┌─────────────────────────────────────────┐
        │  KIRISH: test.question_text (xom matn)   │
        └────────────────────┬─────────────────────┘
                             ↓
        1️⃣ normalize_math_unicode()  — strelka/overline takrorini tuzatish
        2️⃣ detect_math_subscripts()  — A1B1C1D1 → A₁B₁C₁D₁
                             ↓
        ┌─────────────────────────────────────────┐
        │  $...$ / \(...\) / \[...\] bloklarini    │
        │  ajratish (LATEX_BLOCK_RE)                │
        └────────────────────┬─────────────────────┘
                             ↓ har blok uchun:
              ┌──────────────┴───────────────┐
              ↓                               ↓
   ✅ simple_to_unicode()            ❌ residual LaTeX qoldi
   muvaffaqiyatli                    (murakkab frac, matritsa...)
   (x², √a, π, ≤, ∫)                        ↓
        ↓                            render_codecogs() → PNG
   <code>x²</code>                   latex.codecogs.com
   inline matn                       (\dpi{220}\bg_white)
        ↓                                    ↓
        └──────────────┬───────────────────┘
                       ↓
        ┌─────────────────────────────────────────┐
        │  Matn yuboriladi + PNG'lar ketma-ket     │
        │  (variant tugmalari oxirgi xabarga)      │
        └─────────────────────────────────────────┘
```

### Bosqichlar batafsil

| # | Bosqich | Funksiya | Natija |
|---|---|---|---|
| 1 | **Unicode'ga aylantirish** | `simple_to_unicode()` | `\sqrt{x}` → `√(x)`, `x^2` → `x²`, `\pi` → `π`, `\leq` → `≤`, `\frac{a}{b}` → `(a)/(b)` |
| 2 | **Inline `<code>`** | `prepare_text_for_telegram()` | Oddiy formulalar matn ichida `<code>` bilan |
| 3 | **PNG rasm (fallback)** | `render_codecogs()` | Murakkab formulalar rasm sifatida (oq fon, yuqori sifat) |

### Unicode konvertatsiya qamrovi (latex_render.py'da yozilgan)
- **Yunon harflari:** α β γ π θ λ ... (GREEK lug'ati — 50+)
- **Simvollar:** ≤ ≥ ≠ ≈ ∞ ∫ ∑ ∏ √ ∂ ∈ ⊂ ∪ ∩ → ⇒ ... (SYMBOLS — 80+)
- **Daraja/indeks:** x² x³ xⁿ, a₁ a₂ aₙ (SUP_MAP / SUB_MAP)
- **Funksiyalar:** sin cos tan log ln lim ... (backslash olib tashlanadi)
- **Kasr/ildiz:** `\frac{a}{b}` → `(a)/(b)`, `\sqrt{x}` → `√(x)`
- **To'plamlar:** ℝ ℕ ℤ ℚ ℂ (`\mathbb{R}` → ℝ)

Maktab matematikasining **~80%** Unicode'da chiqadi (rasm shart emas) →
qolgani PNG'ga tushadi.

---

## 5. PNG RENDER (codecogs)

```python
prefix = r"\dpi{220}\bg_white\large "          # yuqori sifat, oq fon
url = "https://latex.codecogs.com/png.image?" + quote(prefix + formula)
```
- **Bepul**, API kalit shart emas
- ~300–800 ms javob
- Oq fon → Telegram dark mode'da ham ko'rinadi
- Bir nechta formula bo'lsa — **parallel** render (`asyncio.gather`)
- Render bo'lmasa → "⚠️ Formula N render qilinmadi" + xom matn (bot crash bo'lmaydi)

---

## 6. VARIANTLAR (javob tugmalari)

`bot/keyboards.py` → `test_options_kb()`:
```python
text = f"{opt['id']}) {opt['text'][:60]}"          # masalan "B) x = 2, 3"
callback_data = f"ans:{test_id}:{opt['id']}:{attempt_id}"
```
- Har variant — **alohida inline tugma** (vertikal)
- Matni **60 belgigacha** kesiladi (uzun bo'lsa)
- Variant matni ham Unicode (`a² + 2ab + b²`)

> ⚠️ **Cheklov:** Variant ichida murakkab `$...$` LaTeX bo'lsa, tugmada PNG ko'rsatib bo'lmaydi
> (Telegram tugmada faqat matn). Shu sababli variantlar Unicode'da bo'lishi muhim —
> import paytida `clean_math_text()` shu uchun ishlatiladi.

---

## 7. JAVOBDAN KEYIN (tushuntirish)

`tests.py` → `handle_answer()`:
```
✅ To'g'ri! +15 XP            (yoki)   ❌ Noto'g'ri. +3 XP urinish uchun
                                       Sizning javob: C) ...
                                       To'g'ri javob: B) x = 2, 3

💡 Tushuntirish:
[explanation — xuddi savol kabi render: Unicode + kerak bo'lsa PNG]

⏱ Sizning vaqt: 12 sek

  [ ➡️ Keyingi savol ]
  [ 🏁 Tugatish ]
```
- Tushuntirish matni ham **bir xil pipeline** orqali (`send_rich_text`)
- Demak tushuntirishdagi formulalar ham Unicode/PNG bilan chiroyli chiqadi

---

## 8. CHAQIRISH NUQTALARI (qayerda ishlatiladi)

| Joy | Funksiya | auto_png | Izoh |
|---|---|---|---|
| Bepul test savoli | `tests.py:_send_question` | `False` | Variantlar bilan, har `$...$` PNG'ga |
| Test tushuntirishi | `tests.py:handle_answer` | `False` | Unicode + formula PNG |
| AI test savoli | `latex_render.send_ai_question` | — | AI matnini render |
| AI tutor javobi | `latex_render.send_ai_text` | — | Suhbat matni |
| Mock / promokod testlar | `send_rich_text` | turlicha | Bir xil pipeline |

> Butun bot **bitta render qatlamidan** foydalanadi (`latex_render`) — shuning uchun
> bepul, AI, mock, promokod testlari **bir xil ko'rinishda** chiqadi.

---

## 9. XULOSA — bir qarashda

```
Savol matni
  ├─ Oddiy matn ───────────────→ HTML matn (tez)
  ├─ Unicode-math (x², √, ∫) ──→ Unicode matn (rasm shart emas)
  ├─ $...$ — sodda ────────────→ <code>...</code> inline
  └─ $...$ — murakkab ─────────→ 📷 PNG rasm (codecogs)

Variantlar ──────────────────→ Inline tugmalar (A/B/C/D), Unicode, 60 belgi
Tushuntirish ────────────────→ Savol bilan bir xil pipeline
```

**Kuchli tomonlari:**
- ✅ 3 bosqichli fallback — hech qachon "siniq LaTeX" ko'rinmaydi
- ✅ ~85% test rasmsiz (tez, arzon)
- ✅ Murakkab formula ham aniq (PNG, oq fon, dark mode'da ham)
- ✅ Render xato bo'lsa ham bot ishlaydi (graceful fallback)
- ✅ Butun bot bitta render qatlamidan foydalanadi

**E'tibor beriladigan joy:**
- ⚠️ Variant tugmalarida PNG yo'q → murakkab variantlar Unicode bo'lishi shart
- ⚠️ PNG codecogs'ga bog'liq (tashqi xizmat) — o'chsa, formulalar matn sifatida tushadi
- 💡 Tavsiya: import paytida `clean_math_text()` har doim ishlatilsin (variantlar toza bo'lsin)
```
