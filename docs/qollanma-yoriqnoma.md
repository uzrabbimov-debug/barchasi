# Mavzu qo'llanmasi — ishlab chiqarish yo'riqnomasi

Har mavzu uchun ikkita PDF tayyorlanadi: **qo'llanma** (nazariya + misollar +
katakli ish maydoni) va **yechim** (o'sha misollar + o'ngdagi katakli maydonda
batafsil yechim). Namuna: 170-mavzu (`01-mavzu_natural-sonlar-va-ular-ustida-amallar`).

Bu hujjat — qolgan 96 mavzuni bir xil sifatda tayyorlash uchun qadamlar ro'yxati.
Qarorlarning sababi: [brainstorm-2026-08-11-matematika-qollanma.md](brainstorming/brainstorm-2026-08-11-matematika-qollanma.md).

---

## 1. Fayl tuzilishi

```
oquv_materiallari/matematika/
  gap_misol_turlari.xlsx                    # umumiy bo'shliq ro'yxati (716 tur)
  NN-mavzu_<qisqa-nom>/
    NN-mavzu_<qisqa-nom>.pdf/.tex           # QO'LLANMA
    NN-mavzu_yechim_<qisqa-nom>.pdf/.tex    # YECHIM
    qoidalar.tex                            # nazariya — qo'lda yoziladi
    manbalar.md                             # audit izi (avtomatik)

materials/
  tikz/asosiy.tex                           # umumiy shakl kutubxonasi
  qoidalar/topic-<id>.tex                   # nazariya arxivi (ixtiyoriy)
  qoshimcha/topic-<id>.json                 # bazada yetmagan misollar
  yechimlar/topic-<id>.json                 # bazadagi misollarga batafsil yechim

tools/materials/qollanma.py                 # generator
```

`NN` — mavzuning tartib raqami (`topics."order"` bo'yicha, faqat misol turi bor
mavzular sanaladi). Generator uni o'zi hisoblaydi.

## 2. Bir mavzuni tayyorlash tartibi

### 2.1. Bo'shliqni ko'rish

```
python - <<'EOF'
import sqlite3
db = sqlite3.connect('data/ai_ustoz.db'); db.row_factory = sqlite3.Row
S = "q.status='qc_passed' and q.qc_visual='pass' and q.qc_answer='pass'"
for s in db.execute('SELECT id,name,"order" FROM subtopics WHERE topic_id=? ORDER BY "order"', (TOPIC,)):
    for m in db.execute(f'''SELECT m.id,m.name,m.difficulty,m.canonical_template,m.sample_solved,
        (SELECT count(*) FROM question_bank_v2 q WHERE q.method_type_id=m.id AND {S}) ok
        FROM method_types m WHERE m.subtopic_id=? ORDER BY m."order"''', (s['id'],)):
        print(m['id'], m['ok'], m['name'])
EOF
```

Yoki `gap_misol_turlari.xlsx` ni mavzu bo'yicha filtrlash.

### 2.2. Nazariya — `qoidalar.tex`

**Manba tartibi:** maktab darsligi asos, Usmonov to'ldiruvchi.

| Manba | Yo'l | Matn qatlami |
|---|---|---|
| 5–11-sinf darsliklari (12 PDF) | `mavzularboyicha/matematika/kitoblar/maktab darsliklari/` | 8 matnli, 4 skan |
| Usmonov I–II qism | `.../kitoblar/usmonov/` | matnli |

Skan kitoblar (8-Algebra, 9-Algebra, 10-Matematika, 11-Matematika 1-qism)
sahifa rasmi sifatida o'qiladi.

Qoidalar:
- **Ta'rif va teoremalar aslicha** ko'chiriladi, tushuntiruvchi gaplar qisqartiriladi.
- Har qism mavzu uchun bitta `\qoidalar{<qism tartibi>}{<sarlavha>}{...}` bloki.
- Sarlavhada `§` raqamlari **yozilmaydi** (ular fayl boshidagi izohda qoladi).
- Har qoida imkon qadar **shakl bilan** izohlanadi: `\shakl{\<makros>}`.
- Kitobda yo'q mavzu bo'lsa (kombinatorika, statistika, moliyaviy masalalar) —
  izohda `⚠️ KITOBDA YO'Q` deb belgilanadi va qoida misol turlarining
  `canonical_template` maydonidan yig'iladi.
- Fayl boshida manba izohi: qaysi kitob, qaysi §, qaysi bet.

Shakl kerak bo'lsa `materials/tikz/asosiy.tex` dagi makroslardan foydalaniladi;
yangi shakl kerak bo'lsa **o'sha faylga** qo'shiladi (mavzu ichida takrorlanmaydi).

Mavjud makroslar: `\xonaKatak`, `\yoyilma`, `\sonlarNuri`, `\gaussJuft`,
`\taqsimot`, `\amalTartibi`, `\sonTuzish`, `\galvir` (Eratosfen g'alviri),
`\venn` (qo'shish–ayirish qoidasi), `\oxirgi` (oxirgi raqamlarga urg'u),
`\karrali` (sonlar o'qida karralilar), `\boluvchi` (tub/murakkab farqi).

### 2.3. Bo'shliqni to'ldirish — **to'g'ridan-to'g'ri bazaga**

Tartib (2-mavzuda shu yo'l bilan bajarildi):

1. **Bazadagi `needs_human` savollarni ko'tarish.** Ular ko'pincha IDC dan
   yig'ilgan, faqat QC dan o'tmagan. Bo'sh turga mos kelsa `qc_passed` ga
   o'tkaziladi — bu eng arzon manba.
2. **Usmonov I qismdan olish.** Kitob matnli (473 bet); har bo'limdan keyin
   «Mustaqil ishlash uchun test topshiriqlari» bor (masalan 15-17-bet).
   Ular `source_book='Usmonov I'` bilan bazaga yoziladi.
3. **IDC / mock / Abituriyent** — PDF lari **skan**, matn qatlami yo'q.
   Ulardan yangi savol olish sahifani ko'rish (vision) orqali boradi.
4. Qolgan turlar uchun misol yozish — manba yorlig'i rost bo'lsin:
   `"Muallif - <kitob> asosida"`.

Hammasi `question_bank_v2` ga yoziladi, `dedup_key` bilan takrorlanmaydi.
Yechim qadamlari `materials/yechimlar/topic-<id>.json` ga yangi baza `id`
kaliti bilan qo'yiladi. Andozalar:
`tools/materials/andoza/topic171-bazaga-qosh.py`,
`topic171-bazaga-kochir.py`.

**Bazani o'zgartirishdan oldin zaxira:** `cp data/ai_ustoz.db data/ai_ustoz_backup_<sana>.db`

### 2.3b. Vaqtinchalik variant — `materials/qoshimcha/topic-<id>.json`

Bazada 2 tadan kam misoli bo'lgan har bir tur uchun misol yoziladi/topiladi.

```json
{"topic_id": 170,
 "misollar": [
   {"method_type_id": 4,
    "difficulty_ball": 1,
    "latex_body": "savol matni \\par\\medskip \\noindent\\begin{tabular}...",
    "answer_key": "A)~$3$",
    "answer_explanation": "qisqa izoh",
    "qadamlar": ["1-qadam ...", "2-qadam ...", "..."],
    "manba": "5-sinf Matematika 1-qism", "bet": "6-7"}
 ]}
```

Javob variantlari andozasi:

```
\par\medskip
\noindent\begin{tabular}{@{}p{0.45\linewidth}p{0.45\linewidth}@{}}
A) $..$ & B) $..$ \\[1.6ex]
C) $..$ & D) $..$
\end{tabular}
```

Manbalar: maktab darsliklari · Usmonov · `mock_test/` (9 PDF) ·
`1-9 Abituriyent.pdf` · `idc/` (9 PDF) · **`Matematika turk litsey to'plami.pdf`**
(248 bet, skan, bazaga umuman kirmagan — eng katta ishlatilmagan zaxira).

### 2.4. Batafsil yechimlar — `materials/yechimlar/topic-<id>.json`

Bazadagi izohlar juda qisqa. Har misol uchun qadamlar yoziladi:

```json
{"topic_id": 170, "yechimlar": {"519": ["1-qadam...", "2-qadam...", "..."]}}
```

Kalit — `question_bank_v2.id`. Qo'shimcha misollar uchun kalit kerak emas,
ularning qadamlari o'z JSON'ida (`qadamlar` maydoni).

**Yechim yozish uslubi** (majburiy):
- Nol darajadagi o'quvchiga yozilyapti — birdan javob chiqarilmaydi.
- Avval **nima qilinayotgani va nega** aytiladi, keyin hisob.
- Har qadam alohida qator, bitta fikr.
- Kerak bo'lsa kichik misol yoki tekshirish qadami qo'shiladi.
- Tipik xatoga ogohlantirish beriladi: «agar chapdan o'ngga hisoblasak … chiqardi,
  bu keng tarqalgan xato».
- Formulalar qayerdan kelib chiqqani bir qatorda izohlanadi.

### 2.5. Yig'ish

```
python tools/materials/qollanma.py <topic_id>
python tools/materials/qollanma.py <topic_id> --misol 2 --faqat-tex
```

Chiqishda `NN/NN misol turi to'liq qoplandi` yozuvi bo'lishi shart.
`KAM` satrlari qolsa — 2.3-qadamga qaytiladi.

**Qiyin misollarni ko'paytirish kerak bo'lsa:** `--misol 3` bilan har turdan
uchtadan misol olinadi (eng oson + o'rta + eng qiyin). Bunda avval bazaga
yetarlicha 4/5–5/5 daraja misol qo'shilishi kerak, aks holda uchinchi misol
ham o'rtacha bo'lib qoladi. Namuna: 7-mavzu (176) — 84 misol, 41% qiyin;
8-mavzu (177) — 84 misol, 43% qiyin.

### 2.6. Misol boshqa mavzuga tegishli bo'lsa — ko'chirish

Qo'llanma tayyorlash yoki sifat tekshiruvi paytida savolning **asosiy usuli**
boshqa mavzuga tegishli ekani aniqlansa (masalan, bo'luvchilar sonini
so'raydigan savol aslida to'la kvadratga keltirishni talab qilsa), uni
o'chirib tashlash yoki `needs_human` ga surish **noto'g'ri** — savol yo'qoladi.

To'g'ri yo'l: savolni mos misol turiga **ko'chirish**. Shunda u o'z mavzusida
ishlatiladi va baza tozalanib boradi.

```
# 1) Mos misol turini qidirish
python tools/materials/kochir.py --qidir "kvadratlar ayirmasi"

# 2) Ko'chirish (topic_id, subtopic_id, section_no avtomatik yangilanadi)
python tools/materials/kochir.py 8543 --tur 426 --sabab "asosiy usul: kvadratlar ayirmasi"
```

Vosita `classify_reason` ga o'zgarish izini yozadi va `status` ni
`qc_passed` ga qaytaradi.

**Qachon ko'chiriladi:**
- savolni yechish uchun kerak bo'lgan asosiy usul boshqa mavzuda o'tiladi;
- savol nomi/mazmuni bo'yicha boshqa misol turiga aniq mos tushadi;
- savol shu mavzuda "begona" bo'lib turadi (ekspert tekshiruvidagi
  «hali o'tilmagan mavzuga oid misol» bandi).

**Qachon ko'chirilmaydi:**
- savol qiyin, lekin mavzu qoidalari bilan yechiladi — u shu yerda qoladi;
- prerekvizit ozgina bo'lsa va nazariyaga minimal tayanch qo'shish yetarli
  bo'lsa (masalan davriy kasr ta'rifi) — ko'chirish o'rniga nazariya
  to'ldiriladi.

Ko'chirilgan savollar `tekshiruv.md` da qayd etiladi.

## 3. Maket qoidalari (generator ta'minlaydi)

| Element | Qoida |
|---|---|
| Sahifa | A4, chekkalar teng: chap 5 mm, o'ng 5 mm, tepa 13 mm, past 18 mm |
| Ustunlar | teng: savol 97 mm, 6 mm oraliq, katakli maydon 97 mm |
| Kataklar | **sahifa foni emas** — har misol uchun to'liq enda (192 mm), aynan kerakli balandlikda chiziladi; bo'sh joyda katak qolmaydi |
| Katak o'lchami | 5 mm to'r, har 25 mm da quyuqroq chiziq, xira ko'k |
| Savol matni | katak ustida, orqasida oq fon (`\oqfon`) — savol tagidagi joy ham katakli bo'ladi |
| Ish joyi balandligi | savol balandligi + qiyinlikka qarab 20–34 mm |
| Nazariya | chap ustunda (89 mm), yonidagi o'ng ustun — o'sha betning katakli maydoni (`\katakOng`) |
| Sarlavhalar | mavzu / qism mavzu / usul — 192 mm, to'liq kenglikda, ust-ostida 2,5 mm oq yo'lak |
| Misol | hech qachon ikki betga bo'linmaydi (`misolblok` = minipage) |
| Usul sarlavhasi | birinchi misoli bilan bitta blokda — yolg'iz qolmaydi |
| Nazariya | bir betga sig'masa betni to'ldirib keyingisida davom etadi (`mdframed` + `adjustwidth`) |
| Yechim fayli | chapda savol, o'ngda katak **ustida** batafsil yechim; katak yechim balandligiga moslanadi |
| Kolontitul | markazda, faqat mavzu nomi va bet raqami |
| Tire | hamma joyda oddiy `-`; `--`, `---`, `—`, `–` avtomatik almashtiriladi |
| Bo'g'inga ko'chirish | inglizcha avtomatik bo'g'inlash o'chirilgan; o'zbek imlo qoidalari bo'yicha `\-` belgilari generatorda qo'yiladi (`bogin()`) |
| Matn qutidan chiqmaydi | `\sloppy` + `\emergencystretch`; nazariya qutisida ham |
| Misol tartibi | turlar qiyinligi bo'yicha; tur ichida **eng oson va eng qiyin** majburiy olinadi (`tanla()`) |
| Qiyinlik o'qish | `difficulty_ball`, `"(n/5)"` yoki matnli `oson/o'rta/qiyin/juda qiyin` |

Asosiy LaTeX makroslari: `\misolQator{savol}{ishjoyi}` (qo'llanma),
`\juftQator{savol}{yechim}` (yechim), `\katakband{kenglik}{balandlik}`,
`\nazariyaJoy{balandlik}`, `\tolablok{fon}{mazmun}`.

## 4. Sifat nazorati — uch nuqtai nazardan majburiy tekshiruv

PDF yig'ilgandan **keyin** materialni uch xil ko'z bilan qayta ko'rib chiqish
shart. Muammo topilsa — tuzatiladi va qo'llanma bilan yechim **qayta
generatsiya qilinadi**.

### 4.1. Ekspert (metodist) nigohi

- [ ] Misollarda xato bormi? (shart, javob kaliti, yechim qadamlari)
- [ ] Mavzuga oid **barcha qoidalar** nazariyaga kiritilganmi?
- [ ] Mavzuga oid **barcha misol turlari** kiritilganmi? (`NN/NN qoplandi`)
- [ ] Juda sodda → sodda → o'rtacha → murakkab → juda murakkab tartibi
      saqlanganmi?
- [ ] Berilgan qoidalar va **oldingi mavzular bilimi** bilan barcha misollarni
      yechish mumkinmi?
- [ ] Shu misollar mavzuni **to'liq o'zlashtirishga yetarlimi**?
- [ ] **Hali o'tilmagan** mavzu/qoidaga oid misol tushib qolmaganmi?
      Topilsa — 2.6-band bo'yicha mos mavzuga **ko'chiriladi**.

### 4.2. Bilimi nol o'quvchi nigohi

- [ ] Qoidalar tushunarlimi? (atama izohlanganmi, misol berilganmi)
- [ ] Shu qoidalar va oldingi mavzu bilimlari bilan **barcha** misollarni
      ishlay oladimi?
- [ ] Shu misollar bilan mavzuni to'liq o'zlashtira oladimi?

### 4.3. Tayyorgarlikli abituriyent nigohi

- [ ] Tushuntirishlar, qoidalar, misollar xato emasmi?
- [ ] Misollar **juda soddalashtirilib**, mavzuning murakkab masalalari
      tashlab ketilmaganmi?
- [ ] Yechimni **soddaroq yoki tezroq** usul bilan bajarish mumkinmi?
      (mumkin bo'lsa, u ham yechimga qo'shiladi)

### 4.4. Texnik tekshiruv

1. `NN/NN misol turi to'liq qoplandi` — bo'shliq qolmasin.
2. `Overfull hbox` — 10 tadan ko'p bo'lsa maketni tekshirish.
3. PDF ni ko'zdan kechirish: sarlavha yolg'iz qolmaganmi, shakl chiqqanmi,
   yechim ustundan chiqib ketmaganmi.
4. `manbalar.md` — har misolning manbasi yozilganmi.

**Tekshiruv natijasi** `oquv_materiallari/matematika/NN-mavzu_*/tekshiruv.md`
fayliga yoziladi: nima topildi, nima tuzatildi.

## 5. Bajarilgan mavzular

| № | Mavzu | Misol turi | Qo'llanma | Yechim |
|---|---|---|---|---|
| 01 | Natural sonlar va ular ustida amallar (170) | 40/40 | 29 bet | 24 bet |
| 02 | Bo'linish belgilari, tub va murakkab sonlar (171) | 43/43 | 32 bet | 24 bet |
| 03 | Tub ko'paytuvchilarga ajratish, EKUB va EKUK (172) | 36/36 | 25 bet | 22 bet |
| 04 | Bo'linuvchanlik. Bo'luvchilar soni va yig'indisi (173) | 27/27 | 20 bet | 16 bet |
| 05 | Qoldiqli bo'lish. Oxirgi raqam (174) | 41/41 | 29 bet | 22 bet |
| 06 | Oddiy kasrlar va ular ustida amallar (175) | 26/26 | 20 bet | 16 bet |
| 07 | O'nli va davriy o'nli kasrlar. Haqiqiy sonlar (176) | 28/28 | 28 bet | 23 bet |
| 08 | Ratsional sonlar va modul (177) | 28/28 | 29 bet | 26 bet |

Har ikkalasida: nazariya maktab darsligidan (5-sinf / 6-sinf), barcha misol
turlari qoplangan, hamma yechim qadamma-qadam yozilgan.

Tayyor andozalar `tools/materials/andoza/` da:
`topic171-qoshimcha.py`, `topic171-yechimlar-a.py`, `topic171-yechimlar-b.py` —
yangi mavzu uchun eng qulay nusxa olinadigan namuna.

## 6. Tarqatish tartibi

Bo'shlig'i eng katta bo'limlardan boshlanadi (ular eng ko'p mehnat talab qiladi):
Stereometriya (54%) → Matnli va amaliy masalalar (45%) → To'plamlar/kombinatorika/
ehtimollar (44%) → Sonlar nazariyasi (41%) → qolganlari.

## 7. Tayyor andozalar

170-mavzu uchun yozilgan skriptlar namuna sifatida saqlangan:

| Fayl | Vazifasi |
|---|---|
| `tools/materials/andoza/qoshimcha-namuna.py` | bo'shliqni to'ldiruvchi misollar JSON'ini yasaydi |
| `tools/materials/andoza/yechimlar-namuna-a.py` | bazadagi misollarga batafsil yechim (1-2-qism) |
| `tools/materials/andoza/yechimlar-namuna-b.py` | bazadagi misollarga batafsil yechim (3-4-qism) |
| `tools/materials/andoza/qadamlar-namuna.py` | qo'shimcha misollarga `qadamlar` biriktiradi |
| `tools/materials/kochir.py` | savolni boshqa misol turiga/mavzuga ko'chiradi |

Yangi mavzu uchun shu skriptlardan nusxa olib, mazmuni almashtiriladi.
**Diqqat:** `qoshimcha-namuna.py` ni qayta ishga tushirish JSON'ni qaytadan
yozadi va `qadamlar` maydonini o'chiradi — keyin `qadamlar-namuna.py` ni ham
qayta yugurtirish kerak.

## 8. Eslatmalar

- PDF ko'ruvchida ochiq bo'lsa generator `-yangi.pdf` nomiga yozadi. Yig'ishdan
  oldin fayllarni yopish kerak.
- `qollanma.py` `qoidalar.tex` ni **o'chirmaydi** — u qo'lda yoziladigan yagona fayl.
- Eski `varaq.py` skripti saqlanib turibdi, lekin ishlatilmaydi (qamrovi tor).
