# Fizika bo'limi — so'rovnoma natijasi va qaror varaqasi

Sana: 06.09.2026. Egasi bilan 12 savollik so'rovnoma o'tkazildi.
Bu hujjat — **kelishilgan qaror**. Ish shu yerdan boshlanadi.

---

## 1. Hozirgi holat (o'lchangan, taxmin emas)

| Nima | Qiymat |
|---|---|
| Fan raqami | `subject_id = 4` |
| Botdagi mavzu | **22 ta** (`topics`, `section_no` 1–5 bo'yicha guruhlangan) |
| Botdagi qism | **134 ta** (`subtopics`) — Innova 140 bo'limiga to'g'ri keladi |
| Ishlatiladigan savol | **11 662** (`qc_passed`) |
| Kutayotgan savol | 1 985 (`needs_human`) |
| Chiqarilgan | 1 702 (`toqima`) + 50 takror + 9 shubha + 5 chala |
| Egasiz savol | **0** — hammasi mavzuga bog'langan |
| Chizmasi bor savol | 276 (`tikzpicture`) |
| Formulasi bor savol | 10 864 |
| Nazariya manbasi | `topics.description` — ya'ni **22 ta katta mavzu uchun**, qism darajasida YO'Q |
| Qo'lda yozilgan nazariya | 276 fayl (`materials/qoidalar/`) — hozir faqat PDF ga ketadi |
| Infografika | 19 bo'lim (1–20) + 25, 29 — qolgan 120 bo'limda yo'q |
| Mini app | `webapp/static/index.html` (journey), `mock.html` (mock) |

**Yangi topilgan nuqson.** 238 ta savol matnida «rasmda / chizmada /
grafikda» deb yozilgan, ulardan **74 tasida chizma umuman yo'q**.
Ya'ni o'quvchi bu savollarni yechа olmaydi. 1–20 bo'limda bu tuzatilgan
edi; qolgan 120 bo'limda ochiq turibdi.

---

## 2. Kelishilgan qarorlar

### Q1 — Qamrov: uch fan qoladi, fizika sayqallanadi
Matematika va tarix o'chirilmaydi. Tarixga to'lagan o'quvchilar zarar
ko'rmaydi. Butun ish fizika oqimi ichida bo'ladi.

### Q2 — Baza: needs_human tekshirilib, yaroqlisi ochiladi
Usul (Q7 bilan birga): **avtomatik nazorat + egasi namunani ko'radi**.
```
1 985 ta needs_human
   → mavjud nazorat quvuri (qollanma_nazorat, quvur_nazorat,
     bolim_nazorat, chizma_kerak)
   → toza o'tgani  → qc_passed
   → nuqsonlisi    → tuzatiladi yoki toqima
   → HAR TURDAN namuna egaga ko'rsatiladi, ha/yo'q so'raladi
```
«Savol to'qilmaydi» qoidasi kuchda: manbasiz savol ochilmaydi.

### Q3 — Oqim: mavzu bo'yicha o'rganish birinchi
Mock, xatolar, PDF keyingi navbatda.

### Q4 — Mini app: hammasi (mock, xarita, nazariya, statistika)

### Q5 — Daraja: **134 qism bo'yicha, Innova tartibida**
Bot va PDF bir xil mundarijada yuradi. Bu eng katta o'zgarish: hozir
journey 22 ta mavzu ustida ishlaydi, 134 qismga o'tkazilishi kerak.
1 683 savolli «Kinematika» ichida o'quvchi qayerdaligini bilmasligi
shu bilan tugaydi.

### Q6 — Nazariya: tayyor infografika RASM bo'lib botda
PDF yuklatilmaydi. Infografika sahifasi PNG ga aylantirilib yuboriladi.
1–20 tayyor; qolgan 120 bo'lim uchun infografika yozilishi kerak
(bu — eng uzun ish, alohida navbat).

### Q8 — Tugmalar: to'rt shikoyatning hammasi tasdiqlandi
ko'p/chalkash · eski tugma uzadi · chizma o'qilmaydi · qayerdaligi ko'rinmaydi

### Q9 — Savol ko'rinishi: **hamma savol rasm bo'lsin**
Serverda `xelatex` bilan chiziladi va keshlanadi — PDF dagi bilan bir xil
ko'rinish. Hozirgi Unicode + `latex.codecogs.com` yo'li fizikada
ishlatilmaydi (u TikZ ni umuman chiza olmaydi).

### Q10 — Eski tugma: **eski xabar tugmalari o'chiriladi**
Yangi savol chiqqanda oldingi xabarning tugmalari olib tashlanadi.

### Q11 — Test asosan **mini appda**, chat qo'shimcha
Chatda eslatma va natija; ishlash mini app ichida.

### Q12 — Bepul chegara: hozirgidek, kuniga 10 ta test

---

## 3. Q9 + Q11 birga — bitta ochiq nuqta

«Hamma savol rasm» va «test mini appda» birga qo'yilganda ikki xil
yechim bor. Men **quyidagi taxmin bilan** ishlayman, noto'g'ri bo'lsa
ayting:

> Mini appda formula **KaTeX bilan brauzerda** chiziladi (tanlanadi,
> kattalashadi, telefonda tez), chizma esa oldindan tayyorlangan
> **SVG** bo'lib qo'yiladi. Chatga esa tayyor **PNG** yuboriladi.

Sabab: mini appda savolni rasm qilib qo'yish matnni o'lik qiladi —
kattalashtirib bo'lmaydi, izlab bo'lmaydi, ekran o'lchamiga
moslashmaydi. Chatda esa boshqa yo'l yo'q, u yerda rasm to'g'ri.

Hajm: 11 662 savol × (PNG + SVG). Bir marta tayyorlanadi, keyin
faqat o'zgargani qayta chiziladi.

---

## 4. Ish tartibi

Har bosqich alohida tugaydi va ko'rsatiladi — oxirida bir yo'la
emas.

**1-bosqich. Ko'rinish (eng tez seziladigan foyda)**
1. `xelatex` → PNG/SVG chizuvchi + kesh (`bot/services/savol_rasm.py`)
2. 11 662 savolni oldindan chizib qo'yish (fon vazifasi)
3. Eski xabar tugmalarini o'chirish — bitta umumiy joyda
4. 74 ta chizmasiz savolga chizma qo'shish (1–20 dagi usul bilan)

**2-bosqich. Mundarija (134 qism)**
5. Journey ni `subtopics` ustida yurishga o'tkazish
6. Ekranda joy ko'rsatkichi: «7/134 · Kinematika · 62%»
7. Menyuni siyraltirish — bir ekranda 3–4 tugma

**3-bosqich. Nazariya**
8. Infografikani PNG ga chiqarish + botda ko'rsatish (1–20 darhol ishlaydi)
9. Qolgan 120 bo'limga infografika yozish — uzoq, bo'lib-bo'lib

**4-bosqich. Baza**
10. 1 985 needs_human ni nazoratdan o'tkazish
11. Har turdan namuna → egaga ko'rsatish → qaror

**5-bosqich. Mini app**
12. Test ekrani mini appda (KaTeX + SVG, taymer, natija)
13. Xarita, statistika, nazariya bo'limlari

---

## 5. Keyingi qadam

1-bosqichning 1-ishidan boshlanadi: savolni rasm qiladigan quvur.
Undan oldin bitta narsa aniqlanishi kerak — 3-bo'limdagi taxmin
(mini appda KaTeX, chatda PNG) to'g'rimi.
