# Fizika qo'llanmalari — nuqsonlar jurnali

> Bosma nusxani ko'rib chiqishda topilgan har nuqson shu yerga yoziladi.
> Maqsad — nuqsonni tuzatish emas, **takrorlanishini to'xtatish**: har
> yozuvda «qoida» ustuni bor. Qoidasi yo'q nuqson keyingi mavzuda
> qaytadan chiqadi.
>
> Tartib: eng yangisi tepada. Holat: `ochiq` / `tuzatildi`.

---

## 2026-09-05 · Barcha Innova bo'limlarini terish

140 bo'lim terildi, misol turi qamrovi **hamma joyda 100%**, nuqson
darvozasi bitta ham savolni to'xtatmadi. Lekin uchta YANGI sinf
chiqdi -- ular bank emas, **generator** nuqsonlari edi va faqat
ommaviy terishda ko'rindi.

### N-031 · Izohda matn ko'rinishidagi `\n` · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 56 savol (`answer_explanation`) |
| **Nuqson** | Qator ajratkichi ikki belgili `\n` bo'lib saqlanib qolgan: `...3 A o'tadi:\nRx = 12/3`. LaTeX uchun bu NOMA'LUM BUYRUQ -- 91-bo'lim yechimlarida 40 ta xato |
| **Tuzatish** | [izohdagi_qator_belgisi.py](../migrations/izohdagi_qator_belgisi.py) |
| **Tuzoq** | `latex_body` da ham `\n` bor, lekin u yerda TikZ O'ZGARUVCHISI: `\foreach \x/\n in {0/A, 7/C}`. Unga tegilsa chizma buziladi -- shuning uchun faqat izoh tuzatiladi |
| **Qoida** | Kichik harf ergashsa (`\nu`, `\ne`, `\node`) tegilmaydi; katta harf yoki raqam ergashsa (`\nQarshiliklar`, `\n1)`) -- aniq qator belgisi. Birinchi naqshim `\nQ` ni o'tkazib yuborgan edi |

### N-030 · `center` `\resizebox` ichida · `tuzatildi`

| | |
|---|---|
| **Qayerda** | `qollanma.py`; elektr sxemasi bo'lgan barcha bo'limlar |
| **Nuqson** | `\shakl` mazmunni `\resizebox` ga, ya'ni GORIZONTAL QUTIGA soladi. Bazadagi chizma esa o'z ichida yana `\begin{center}` olib keladi -- `center` ro'yxat (trivlist) muhiti, u qutida boshlana olmaydi |
| **Nega topish qiyin edi** | Xato chizmada emas, undan ancha keyin -- `\end{tabular}` da ko'rinadi (quti keyinroq teriladi) va matni butunlay chalg'ituvchi: «Something's wrong--perhaps a missing \item» |
| **Tuzatish** | `shakl_markazsiz()` -- `\shakl{\begin{center}...\end{center}}` → `\shakl{...}`. `\shakl` allaqachon o'zi markazlaydi |

### N-029 · `circuitikz` paketi yuklanmagan · `tuzatildi`

Elektr bo'limlari `\begin{circuitikz}` ishlatadi, preambulada esa paket
yo'q edi: «Environment circuitikz undefined» va undan keyin o'nlab
«Undefined control sequence». 91-bo'limda 67 ta xato. Paket MiKTeX da
bor edi -- shunchaki qo'shilmagan.

### N-028 · Mundarijada uchta bo'lim nomsiz qolgan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | `innova_mundarija.py`; 40, 77 va 116-bo'lim |
| **Nuqson** | Mundarija betining belgisi qatorga yopishadi: « ~2~ 40. Quvvat». Tozalash naqshi `^\s*\d+\s*~\s*` faqat KEYINGI tildani kutgan, belgi esa IKKI TOMONDA. Natijada nom «2~ 40. Quvvat» bo'lib qolgan, raqam ajralmagan va `qollanma.py` `KeyError: 40` bergan |
| **Diqqat** | Kodning IZOHIDA belgi to'g'ri yozilgan (`~2~`), naqshda esa yo'q. Izoh to'g'ri, kod xato |
| **Tuzatish** | `^\s*~?\s*\d+\s*~\s*`. Endi 143 bo'limning hammasi nomli |

---

## 2026-09-04 · Nuqson darvozasi va to'liq terish

### N-027 · Nazorat endi GENERATSIYA ichida · `tuzatildi`

`qollanma.py` hujjatga tushgan har savolni `qollanma_nazorat.py` bilan
tekshiradi va nuqson topilsa **to'xtaydi** (`nuqson_darvozasi()`).
Ilgari nazorat alohida ishlatilardi va uni ishlatishni unutish mumkin
edi -- 29-bo'lim nuqsonlarining bir qismi shu sababli bosmaga chiqib
ketgan. `--nuqsonga-ruxsat` faqat sinov uchun.

Barcha Innova bo'limlarini bir buyruq bilan terish uchun
[innova_hammasi.py](../tools/materials/innova_hammasi.py): har bo'lim
alohida jarayonda, bittasi yiqilsa qolganlari davom etadi, holat
`_holat.json` ga yozib boriladi.

### N-026 · Generator `\_` ni indeks deb o'qigan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | `qollanma.py`, `_INDEKS_MATH`; 38150-savol (26-bo'lim) |
| **Nuqson** | Naqsh asosi BO'SH bo'lishi mumkin edi (`[A-Za-z0-9]*`). `kub\_$\sqrt{2}$` da u `\` ga yopishib `kub\$_{\sqrt{2}}$` yasagan: `\$` -- qochirilgan dollar, `_` esa matn rejimida qolib xelatexni to'xtatgan |
| **Tuzatish** | `*` → `+`. Naqsh endi `\` ga yopisha olmaydi. `m_$\alpha$` kabi haqiqiy holatlar ishlashda davom etadi |
| **Qoida** | Almashtirish naqshida asos hech qachon bo'sh bo'lmasin: bo'sh asos qochirish belgisiga yopishadi va uni buzadi |

### N-025 · `$^{2}$` math ICHIGA qo'yilgan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 67 savol. **Mening xatoyim** -- N-018 migratsiyasi |
| **Nuqson** | `$8 N, 30 m/s2$` allaqachon math edi; `s$^{2}$` qo'yilgach birinchi `$` matematikani ERTA yopgan va «Missing $ inserted» chiqqan |
| **Tuzatish** | [math_ichidagi_dollarni_yigish.py](../migrations/math_ichidagi_dollarni_yigish.py) tuzatdi; `korsatkichni_tiklash.py` ning o'zi ham math-sezgir qilindi (ichkarida `^{2}`, tashqarida `$^{2}$`) |
| **Qoida** | Matnga `$` qo'shadigan har almashtirish avval MATH HOLATINI bilishi shart. Birinchi urinishimda tuzatuvchi naqsh juda keng edi (`$25$\%` ni ham buzardi) -- naqsh aynan `$^{N}$` ga toraytirildi |

### N-024 · Ip g'altakka yetib bormagan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 43806 (96-savol, mutaxassis ko'rsatgan), 43807, 31361 |
| **Nuqson** | Ip jismdan chiqib g'altakka bormasdan havoda uzilgan. 31361 da esa IP emas, G'ALTAK noto'g'ri joyda: ikkala ip uchi ham markaz 4,74 ekanini ko'rsatadi |
| **Tuzatish** | [ipni_galtakka_ulash.py](../migrations/ipni_galtakka_ulash.py) |
| **Qoida** | Ulanmagan ip kuch uzatmaydi -- o'quvchi ikkita alohida jism ko'radi va sistemani bog'lamaydi |

### N-023 · Chizma tekshiruvi scope siljishini bilmagan · `tuzatildi`

| | |
|---|---|
| **Nuqson** | 96-savolda iplar `rotate=53` scope ichida, g'altak esa tashqarisida edi. Tekshiruv har scope ni ALOHIDA qarardi, shuning uchun ularning ulanmagani ko'rinmagan |
| **Tuzatish** | Tekshiruv endi `shift`/`rotate`/`scale` ni hisoblab hamma shaklni GLOBAL koordinataga keltiradi |
| **Uch tuzoq** | Xanjar CHO'QQISI g'altak markazidan 0,18 da -- «eng yaqin nuqta» sinovini yolg'ondan qanoatlantirgan, shuning uchun aynan IP (bir uchi jismda turgan kesma) qaraladi · `\fill` bilan chizilgan mayda doira -- markaz NUQTASI, g'altak emas (29014) · osilgan YUK ham doira (35535); undan farqi -- yetishmagan bo'lak ipning o'zidan uzun |

---

## 2026-09-04 · Bank bo'ylab tozalash

> 29-bo'limda topilgan har bir nuqson **butun fizika banki bo'ylab**
> qidirildi. Sabab oddiy: mutaxassis bitta varaqda ko'rgan narsa
> yuzlab varaqda takrorlanadi. Endi ularning har biri
> `qollanma_nazorat.py` da tekshiruvga aylandi.

**Natija:** 31 149 savol, 58 → 38 nuqson. Qolgan 38 tasi fizikada
emas (matematikada `pi`, tarixda tinish belgisi) yoki eski
tekshiruvlarga tegishli.

### N-020 · `qollanma_nazorat.py` kengaytirildi · `tuzatildi`

Yettita yangi tekshiruv qo'shildi, har biri HAQIQATDA yuz bergan
nuqsondan: nazorat belgisi, `$` kesgan yunon nomi, lotincha yunon
harfi, `TJY`, ikki xil ko'rsatkich yo'qolishi, birlikdagi bo'shliq,
chizma geometriyasi.

Ikkita eski nosozlik ham tuzatildi:

- **Argumentsiz rejim hech qachon ishlamagan.** `SELECT DISTINCT
  subtopic_id` natijasi `r["id"]` deb o'qilardi -- `IndexError`.
  Ya'ni butun bank bo'ylab nazorat bir marta ham yurgizilmagan.
- **cp1251 konsolda `²` chiqarilganda skript tushib qolardi** --
  nuqsonni ko'rsatishga urinib, hisobotning o'zini yo'q qilardi.

| **Qoida** | Nazorat qoidasi migratsiya qoidasi bilan BIR XIL bo'lishi shart. Aks holda nazorat migratsiya ataylab tegmagan joyni (`alfa-zarra`) nuqson deb ko'rsatadi va ishonchini yo'qotadi. Shuning uchun `alfa/beta/gamma` uchun ikkala faylda ham bitta qaror qoidasi ishlatiladi |

### N-019 · Birlikdan `/` tushib qolgan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 32308: `(kg∙ m s)` -- impuls birligi |
| **Nuqson** | Bo'luvchi yo'qolgan. `kg·m·s` bilan `kg·m/s` butunlay boshqa kattalik |
| **Tuzatish** | [birlik_bolgichini_tiklash.py](../migrations/birlik_bolgichini_tiklash.py) |
| **Qoida** | Avtomatik tuzatib BO'LMAYDI: `/` qayerga tushishini fizika belgilaydi, naqsh emas. Nazorat topadi, tuzatish qo'lda yoziladi -- birligi nomlanib |

### N-018 · Ko'rsatkich yo'qolgan (bank bo'ylab) · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 198 savol: `m/s2`, `kg/m$3$`, `mv$2$/R`, `mω$2$R`, `kx$2$`, `PV$2$` |
| **Nuqson** | `mv²` o'rniga `mv2` -- «v karra 2» bo'lib o'qiladi. `$2$` shakli ayniqsa aldamchi: matematika rejimida turgani uchun to'g'ridek ko'rinadi, lekin `$` daraja qilmaydi |
| **Tuzatish** | [korsatkichni_tiklash.py](../migrations/korsatkichni_tiklash.py) |
| **Qoida** | Bitta naqsh -- `<harf><raqam>` -- UCHTA boshqa narsa: ko'rsatkich (`mv2`), indeks (`F1=F2`), TikZ nuqtasi (`(P2)`). Shuning uchun faqat ikki aniq holat olinadi: **birlik maxraji** (`/s2` -- maxrajda indeks bo'lmaydi) va **harfga yopishgan harf** (`mv2` -- indeksli o'zgaruvchi yolg'iz turadi). Qolganiga tegilmaydi |
| **To'rt tuzoq** | `CO2` kimyo (CO₂, pastki indeks) · `sin2t` = sin(2t), argument · `ildiz3` = kub ildiz, ildiz darajasi · `nu2` = ν₂, yunon harfi. Har biri sinovda qayd etilgan |

### N-017 · `TJY` qisqartmasi (bank bo'ylab) · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 211 savol, 422 maydon |
| **Nuqson** | N-007 ning bank bo'ylab ko'rinishi. `$TJY$` math rejimida `T·J·Y` ko'paytmasidek teriladi |
| **Tuzatish** | [qisqartma_variantni_yozish.py](../migrations/qisqartma_variantni_yozish.py). `latex_body` bilan birga `options_json` ham -- aks holda ikkalasi zid bo'lib qoladi |

### N-016 · Yunon harfi lotincha (bank bo'ylab) · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 238 savol (473 maydon) + 69 usul nomi |
| **Nuqson** | `μ` o'rniga «mu», `α` o'rniga «alfa», `ρ` o'rniga «ro». Ba'zi joyda `$` nomni kesib o'tgan: `rh$o_{2}$`, `ep$s_{0}$`, `omeg$a^{2}$` |
| **Tuzatish** | [yunon_harfini_tiklash.py](../migrations/yunon_harfini_tiklash.py) |
| **Qoida 1** | Bazaga **Unicode harf** yoziladi (`μ`), LaTeX buyrug'i emas. `qollanma.py` dagi `yunon_himoya()` math ichida/tashqarisida ekanini o'zi aniqlab `\mu` yoki `$\mu$` qiladi. Sinovdan o'tgan kod takrorlanmasin |
| **Qoida 2** | Usul nomiga esa `\alpha` yozib BO'LMAYDI: `matn_himoya()` backslashni olib tashlaydi. U yerda ham Unicode |
| **Uch tuzoq** | «alfa-zarra», «gamma kvant» -- NURLANISH nomi, so'z bo'lib qoladi · «alfa, beta, gamma radioaktiv» -- sanoq, nurlanish so'zi faqat oxirida · «ta'sir **eta** boshladi» -- o'zbekcha fe'l, η emas. Shuning uchun `alfa/beta/gamma/delta` uchun o'zgaruvchi ALOMATI talab qilinadi |
| **Qolgani** | Matematikada 6 ta `pi` bor -- migratsiya faqat fizikani (subject 4) oldi. Matematika alohida ko'rikdan o'tsin -- **ochiq** |

---

## 2026-09-04 · Innova 29-bo'lim ko'rigi

### N-015 · Osilgan yuk qiya tekislikka tegib turibdi · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 103-savol (`31366`) 2-rasm, 104-savol (`31388`) |
| **Nuqson** | G'altakdan osilgan yuk qiya tekislikning vertikal yuzasiga tegib turibdi. 104-da esa yuk devor ichiga **kirib** ketgan (`x=5,1` chizilgan, devor `x=5,2` da) |
| **Sabab** | Chizma qo'lda ko'chirilgan, koordinatalar taxminan qo'yilgan. Devor va yuk chegarasi solishtirilmagan |
| **Nega jiddiy** | Bu bezak emas, **masala shartini buzadi**: tegib turgan jismga tayanch reaksiyasi (va ishqalanish) qo'shiladi, holbuki masala uni erkin osilgan deb hisoblaydi. O'quvchi chizmaga qarab noto'g'ri kuchlar sxemasini quradi va javob chiqmaydi |
| **Tuzatish** | [innova29_blok_chizmasi.py](../migrations/innova29_blok_chizmasi.py) — g'altak, ip va yuk o'ngga surildi, ip g'altakning urinma nuqtalariga ulandi |
| **Qoida** | Ochiq: TikZ chizmasida `rectangle` ning chap chekkasi shu chizmadagi vertikal `--` kesma x-koordinatasidan kichik yoki unga teng bo'lsa — kesishish alomati. Nazorat skriptiga qo'shilsin — **ochiq** |

### N-014 · Rasmda iplar bir-biriga tutashmagan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 104-savol (`31388`), ehtimol 103-savol (`31366`) ham |
| **Nuqson** | Qiya tekislikdan kelayotgan ip g'altakka yetib bormasdan uzilib qolgan, vertikal ip esa boshqa joydan boshlangan — ikki ip tutashmagan |
| **Sabab** | Ip oxiri «ko'zga chamalab» qo'yilgan, g'altakning urinma nuqtasi hisoblanmagan |
| **Tuzatish** | N-015 bilan bir vaqtda. Endi qiya ip g'altakning **yuqori urinma** nuqtasiga (markaz + r·(-sinα, cosα)), vertikal ip esa **o'ng urinma** nuqtasiga (markaz + (r,0)) ulanadi |
| **Qoida** | G'altak `\fzblok{x}{y}{r}` bo'lsa, unga kelgan ip albatta urinma nuqtada tugashi kerak — chamalab emas, hisoblab. Burchakli ip uchun `(x - r·sinα, y + r·cosα)`, vertikal ip uchun `(x + r, y)` |

### N-013 · `\alpha` va `\tg` nazorat belgisiga aylangan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | id `37337`, `38643` (72 va 79-savol), `40512` |
| **Nuqson** | Bazada `\alpha` o'rniga ko'rinmas BELL (0x07), `\tg` o'rniga TAB. Varaqda «lpha1», «g» bo'lib chiqadi |
| **Sabab** | **Mening xatoyim.** Migratsiya fayli shell `heredoc` orqali yozilgan, u bitta qochirish darajasini yeb qo'ygan: `"\\alpha"` → `"\alpha"` → Python uni `\a` = BELL deb o'qigan |
| **Tuzatish** | [nazorat_belgisini_qaytarish.py](../migrations/nazorat_belgisini_qaytarish.py). `40512` dagi `\approx` ham shu yo'l bilan buzilgan ekan (mendan oldingi nuqson) |
| **Qoida** | **Backslash bo'lgan faylni `heredoc` bilan yozmaslik** — Write vositasi ishlatiladi. Xavfli juftliklar: `\a \b \f \n \r \t \v`. Xavfsizlari (`\c \s \m \l`) Python tanimaydi, o'zgarishsiz qoladi — shuning uchun nuqson qisman ko'rinadi va aldaydi |

### N-012 · Chizma tushib qolgan, matn bilan almashtirilgan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 4-savol, id `35749` |
| **Nuqson** | Sisternadagi suv sathi rasmi yo'qolgan, o'rniga so'z bilan tasvirlangan. Savolning mohiyati shaklni **ko'rib** xulosa chiqarishda edi — matn bilan berilsa u «o'qib tushun» mashqiga aylanadi |
| **Sabab** | Ko'chirma. `figure_kind='none'` bo'lib qolgan |
| **Tuzatish** | [innova29_sistern_chizma.py](../migrations/innova29_sistern_chizma.py) — uchta sisterna TikZ da qayta qurildi, `figure_kind='tikz'` |
| **Qoida** | `chizmasi_shart_emas()` darvozasi «rasmda / chizmada» so'zini qidiradi, lekin bu savolda u so'z YO'Q edi. Tekshiruv kengaytirilishi kerak: matn ichida «1-mashinada … 2-mashinada …» kabi sanab o'tish bo'lsa, u chizmaning o'rnini bosgan bo'lishi mumkin — **ochiq** |

### N-011 · Mavzu haddan ziyod yoritilgan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 12–15-savol, id `35674`, `35676`, `35677`, `35678` |
| **Nuqson** | Nyutonning 2-qonuni ta'rifi va kuch birligi ta'rifi — to'rtta savol. Bu «Nyutonning 2-qonuni» mavzusida tushuntiriladi, bu yerda esa uni **qo'llash** kerak |
| **Tuzatish** | [chiqarilgan.json](../materials/qoshimcha/chiqarilgan.json) ga qo'shildi |
| **Qoida** | Ochiq: «ta'rifni tanish» turidagi usullar Innova bo'limiga tushmasligi kerak. `innova_mundarija.py` MOSLIK jadvalida filtr kerak — **ochiq** |

### N-010 · Kasr chizig'i yo'qolgan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 19-savol (`31023`) `N∙s kg` → `N·s/kg`; 40-savol (`30701`) `v0 gt` → `v₀/(gt)` |
| **Nuqson** | Bo'luvchi `/` tushib qolgan. Savolning **ma'nosi o'zgaradi**: `N·s·kg` bilan `N·s/kg` butunlay boshqa kattalik |
| **Sabab** | Ko'chirma. Eng xavfli sinf: LaTeX xato bermaydi, javob esa topilmaydi |
| **Tuzatish** | [innova29_yozuv_tuzatish.py](../migrations/innova29_yozuv_tuzatish.py) |
| **Qoida** | Ochiq: birlik ifodasida ikkita birlik orasida BO'SHLIQ tursa (`N∙s kg`), bu tushib qolgan `/` alomati. Nazorat skriptiga qo'shilsin — **ochiq** |

### N-009 · Ko'rsatkich pastki indeksga aylangan · `tuzatildi`

| | |
|---|---|
| **Qayerda** | 3-savol (`31061`) `4t2`, 5-savol (`31083`) `2t2` |
| **Nuqson** | `^` tushib qolgan, `4t²` o'rniga «4t2» chiqadi |
| **Tuzatish** | [innova29_yozuv_tuzatish.py](../migrations/innova29_yozuv_tuzatish.py) |
| **Qoida** | `bank_yozuvini_tuzatish.py` `m/s$2$` naqshini tutadi, lekin `t$2$` ni tutmaydi. Naqsh kengaytirilsin: `<harf>$2$` — **ochiq** |

### N-008 · Yunon harfi lotincha qolgan · `qisman tuzatildi`

| | |
|---|---|
| **Qayerda** | 61-savol (`38293`) `mu`; 72-savol (`37337`), 79-savol (`38643`) `mu`, `alfa` |
| **Nuqson** | `μ` o'rniga «mu», `α` o'rniga «alfa». O'quvchi `mu` ni ikki o'zgaruvchining ko'paytmasi deb o'qiydi |
| **Tuzatish** | Uchala savol tuzatildi |
| **Qolgani** | Bank bo'ylab: usul nomlarida `alfa` 157, `pi` 88, `omega` 87, `ro` 85, `mu` 70, `lambda` 60, `gamma` 35, `beta` 19, `epsilon` 12. Savol matnida `mu` 97, `alfa` 118 |
| **Qoida** | Ommaviy almashtirish **xavfli**: qidiruv «ko'**pi** bilan» dagi `pi` ni ham ushlaydi. Almashtirish faqat formula ichida ishlashi kerak. Ro'yxat tayyor, tasdiq kutilyapti — **ochiq** |

### N-007 · Qisqartma variant matnida · `tuzatildi`

4-savol E varianti `TJY` → «To'g'ri javob yo'q». Variantda qisqartma
turishi kerak emas — o'quvchi uni formula deb o'qiydi.
[innova29_yozuv_tuzatish.py](../migrations/innova29_yozuv_tuzatish.py).

---

## 2026-09-04 · Generator nuqsonlari

### N-003 · Yechish uchun joy yetarli emas · `tuzatildi`

35 misoldan 29 tasi eng kichik 34 mm olgan — «Berilgan / Topish /
Formula / SI / hisob / javob» zanjiri sig'maydi. Sabab: ko'p qatorli
yechim izohi BITTA qadam deb sanalardi.
Tuzatish: `qadamlar_royxati()` qator bo'yicha ajratadi, `JOY_ENG_KAM`
34 → 45 mm. O'rtacha joy 34 → 48,5 mm. **Barcha fanlarga taalluqli.**

### N-002 · Bo'sh bosh varaq · `tuzatildi`

Hujjat sarlavha va bo'sh katakdan iborat bet bilan boshlanardi:
`\mavzu{}` dan keyin qo'yilgan 254 mm balandlikdagi infografika betga
sig'masdi. Tuzatish: infografika `\mavzu{}` dan oldinga ko'chirildi.
**Barcha mavzularga taalluqli.**

### N-001 · Mavzuga begona masala · `tuzatildi`

Innova 25-mavzu, 28-masala (`38696`): «bajarilgan A ishni aniqlang» —
yechim ish-energiya teoremasiga tayanadi, bu «Saqlanish qonunlari»
mavzusi. Manbasi ham shundan: `Mock Impuls va energiya (2)`.
Tuzatish: [chiqarilgan.json](../materials/qoshimcha/chiqarilgan.json) +
`qollanma.py: chiqarilgan_savollar()` — id bo'yicha aniq chiqarish,
sabab majburiy, qayta generatsiyada kuchda qoladi.

---

### N-032 · «Double superscript» — bo'linib ketgan ilmiy yozuv · `tuzatildi`

Rasm: 141/142-bo'lim umuman terilmagan. Bankda `10⁻¹²` ning
ko'rsatkichi bo'laklarga ajralgan: `10⁻$^{1}^{2}$`, `10$^{1}$⁹`,
`10⁻³$^{1}$`, `$^{1}$$^{4}$`. Yonma-yon ikki ko'rsatkich LaTeX uchun
xato — satr chiqmaydi, hujjat kesiladi.

Tuzatish:
[korsatkich_zanjirini_yigish.py](../migrations/korsatkich_zanjirini_yigish.py)
— «ko'rsatkich zanjiri» skaneri: uzluksiz turgan yuqori registr
raqamlari, `^{..}` guruhlari va oradagi `$` lar bitta guruhga
yig'iladi (163 savol). Zanjirdan oldingi `$` lar sanab math holati
aniqlanadi. Ikki shart yolg'on tutishni to'sadi: kamida ikkita
raqamli atom VA kamida bitta `^{..}` — shu bilan `10⁻⁶` (to'g'ri) va
yolg'iz `$^{2}$` (tegish shart emas) chetda qoladi.
Nazorat: `KORS_ZANJIR`, 5 ta sinov.

### N-033 · `daraja_tikla` bir harfga ikkita daraja qo'ygan · `tuzatildi`

Bu bankdagi emas, QUVURDAGI nuqson. Ridberg formulasi `1/n1^{2}`
xom holda to'g'ri (n₁²), lekin birlik ajratkichi qoidasi (`m/s2`)
`/n1` ni ko'rib `n^{1}^{2}` yasagan — LaTeX xatosi.

Tuzatish: `qollanma.py: _daraja_belgisi()` — raqamdan keyin `^` yoki
`_` tursa, u faqat INDEKS bo'la oladi.

### N-034 · Yunon indeksi matn rejimida qolgan · `tuzatildi`

`n_alfa` → `n_{α}` → `yunon_himoya()` `_{...}` ni math emas deb bilib
`n_{$lpha$}` yozgan: «Missing $ inserted», 142-bo'lim yiqilgan.

Tuzatish: `qollanma.py: _INDEKS_DOLLAR` — indeks qavsi ichidagi `$`
olib tashlanadi, keyin `_BARE_MATH` butun ifodani math ga o'raydi.

### N-035 · Ko'rsatkich ikki math guruhi orasida qolgan · `tuzatildi`

`4$\pi$^{2}$
u^{2}$L` (119-bo'lim). `math_himoya()` uni to'g'ri
o'rab, keyin `_QOSH_INDEKS` `$$^{2}$$` ni `$^{2}$` ga «yig'ib»
kirishning aynan o'ziga qaytargan.

Tuzatish: `_YOPIQ_INDEKS` endi BIRINCHI qo'llanadi — u ko'rsatkichni
oldingi math guruhiga qo'shadi (`4$\pi^{2}$`), `_QOSH_INDEKS` esa
faqat qolgan holatlarni oladi.

### N-036 · Yechim izohlarida yunon harflari lotincha qolgan · `tuzatildi`

Yunon migratsiyasi `answer_explanation` ni qamramagan edi — yechim
qadamlarida «lambda», «nu», «pi» matn bo'lib chiqardi. Maydon
qo'shildi; `gamma²` kabi darajali holat ham endi alomat sanaladi
(`KEYIN_BELGI` ga yuqori registr raqamlari).

### N-037 · Kimyoviy indeks quvurda buzilgan · `tuzatildi`

61-bo'lim terilmadi: `p_{H2}` -> `p_{H^{2}` — QAVS YETISHMAY qolgan,
LaTeX «File ended while scanning». Yonida ikkinchi, jimroq nuqson:
`p_N2` -> `p_N^{2}` — azot bosimi o'rniga bosimning kvadrati.

Ikki tuzatish:
* `_MOLEKULA` + `_kimyo_indeks()` — ma'lum molekulalar (`H2`, `O2`,
  `CO2`, ...) ichma-ich indeksga yoziladi: `p_{N_{2}}`. Ro'yxat
  yopiq, shuning uchun `v_x2` kabi belgilashga tegilmaydi.
* `math_himoya(): bir_math()` da `arg.strip("{}")` -> `arg[1:-1]`.
  `strip` belgilar TO'PLAMINI oladi, shuning uchun `{N_{2}}` dan
  IKKALA yopuvchi qavsni yeb, `{N_{2}` qoldirardi. Qavs
  yetishmasligining aynan sababi shu.

### N-038 · `60^{0 }` da ortiqcha qavs · `tuzatildi`

`_GRADUS_NOL` naqshi `\{?0\}?` edi: `60^{0 }` da bo'shliq tufayli
ixtiyoriy `\}?` bo'sh qolib, yopuvchi qavs matnda ortib ketardi
(`$60^{\circ} }$`). Endi qavs JUFTLIGI bilan olinadi:
`(?:\{\s*0\s*\}|0)`.

### N-039 · Quvur nazorati · `qo'shildi`

N-033…N-038 ning hammasi BAZADA emas, QUVURDA tug'ilgan — ularni
`qollanma_nazorat.py` ko'rmaydi, faqat 40 soniyalik `xelatex`
yugurishi ochadi.
[quvur_nazorat.py](../tools/materials/quvur_nazorat.py) barcha fizika
savolini `tana_tozala()` dan o'tkazib, natijaning qavs muvozanatini,
`$` juftligini va yonma-yon indekslarini tekshiradi — butun bank bir
necha soniyada. Bazaning O'ZI buzuq bo'lgan qatorlar hisobga
olinmaydi: aybni quvurdan qidirish uchun.

Holat: 11 644 savol, 0 nuqson.

---

### N-040 · Yunon harfiga yopishgan raqam indeks emas edi · `tuzatildi`

`nu2`, `mu0`, `ro1` — ko'chirmada pastki indeks tushib qolgan, raqam
nomga yopishib qolgan. Varaqda «nu2 > nu1 > nu3» deb chiqadi:
LaTeX xato bermaydi, o'quvchi esa ν₂ ni ko'rmaydi.

Bankda 463 ta, 33 xil token. Raqam DARAJA emas, TARTIB ekani
tekshirildi: 31 tokenda bir nomning ikki xil raqamli shakli yonma-yon
turadi (`ro1` … `ro2`). Yolg'iz qolgan ikkitasi qo'lda ko'rildi —
`fi2` ikkinchi nisbiy namlik (24583), `mu12` esa 1 va 2 jism
orasidagi ishqalanish (29389) — ikkalasi ham indeks.
[yunon_harfini_tiklash.py](../migrations/yunon_harfini_tiklash.py)
dagi `INDEKSLI` ularni `$\nu_{2}$` ga aylantiradi. O'ram SHARTLI:
math muhitida turgan joyga yana `$` qo'yilsa muhit YOPILADI va
qolgan formula matn rejimiga tushadi.

Yonidagi sinf: `dv1` = Δv₁ (grafik masalalarida oraliqdagi
o'zgarish), 19 ta. Kattalik ro'yxati QISQA va tekshirilgan — faqat
`dx`, `dv`, `dE`. Kengaytirish xavfli edi: birinchi urinishda qoida
`d[a-zA-Z]\d` bo'lib, `dm2`/`dm3` ni ham tutdi — u esa Δm emas,
DETSIMETR kvadrat va kub (24855, 24866, 25125, 32402 …). Birlik Δ ga
aylansa masala shartining ma'nosi buziladi. `dt` ham chetda: u
differensial, 32815 dagi `d2y/dt2` haqiqiy d²y/dt².

Nazoratda `YUNON_INDEKSSIZ` va `DELTA_INDEKSSIZ` — migratsiya bilan
BIR XIL naqsh. Shu bilan birga `FORMULA_DARAJA` ning yolg'on bayrog'i
yopildi: `$\cdot$2` ichida `t2` bor (`cdo`+`t`+`2`), qoida uni
«ko'rsatkich yo'q» deb ko'rsatardi (43777). Endi bo'lakning oldida
`\` tursa — bu LaTeX buyrug'i — o'tkazib yuboriladi.

Holat: 1–20 bo'lim, 559 savol — 0 nuqson.

---

### N-041 · Joylashuv so'z bilan aytilgan, chizma yo'q · `tuzatildi`

«Moddiy nuqta ABCD traektoriya bo'ylab A dan D ga keladi. A, C va D
bitta gorizontalda, B esa C ning ustida. AB = 5, BC = 4, CD = 3.»
Savol xelatexdan bemalol o'tadi, hech qanday nazorat uni nuqson
demaydi — lekin o'quvchi o'qib tasavvur qila olmaydi.

Avval qo'rqinchli ehtimol tekshirildi: **matn chizmaga havola qilib
turib chizmasi yo'qolgan savol bormi?** Yo'q — 1–20 bo'limda 0 ta
(`rasmda`, `chizmada`, `grafikda` deydigan har bir savolning chizmasi
joyida). Ya'ni manbadan hech narsa tushib qolmagan; muammo boshqa —
ba'zi savol joylashuvni faqat SO'Z bilan tasvirlaydi.

Shunday 22 ta savol topildi.
[savol_chizmasini_qosh.py](../migrations/savol_chizmasini_qosh.py)
ularning 20 tasiga chizma qo'shdi: siniq chiziqli traektoriyalar,
kvadrat bo'ylab yurish, o'qdagi nuqtalar, tasmali shkivlar, prujina
ulanishi, dron kuzatuvi, qiya otilish. Qolgan ikkitasiga chizma
KERAK EMAS va ataylab qo'shilmadi: 40069 — «qaysi hollarda moddiy
nuqta deb hisoblash mumkin» ro'yxati, 30626 — sof Guk hisobi.

**TO'QIMA EMAS.** Har chizma aynan matnda aytilganini chizadi:
berilgan uzunlik, yo'nalish va nuqta nomi. Bitta ham yangi son yoki
shart qo'shilmagan. `40124` uchun AC gorizontali chizmada 3 m: bu
matndagi AB = 5, BC = 4 dan Pifagor bo'yicha kelib chiqadi, yangi
ma'lumot emas.

Takrorlanmasligi uchun
[chizma_kerak.py](../tools/materials/chizma_kerak.py): savollarni uch
sinfga ajratadi — chizmaga havola bor-u chizma yo'q (bu HAQIQIY
nuqson, chiqish kodi 1), grafik so'zi bor, joylashuv so'z bilan.

Holat: 1–20 bo'lim, 559 savol — chizma 9 dan **38** taga chiqdi,
«havola bor, chizma yo'q» 0 ta.

---

## Ochiq (hali tekshirilmagan)

### N-006 · Nazorat skriptlari kengaytirilsin · `tuzatildi`

Yettitasi ham qo'shildi — lekin `testlar_nazorat.py` ga EMAS,
[qollanma_nazorat.py](../tools/materials/qollanma_nazorat.py) ga:
birinchisi `fanlar/fizika/` nashrini va boshqa bazani
(`fzikayangibaza/fizika.db`) tekshiradi, qo'llanma savollari esa
`ai_ustoz.db` dagi `question_bank_v2` da. Jurnalda avval xato manzil
yozilgan edi.

### N-021 · Matematikada yunon harfi va boshqa nuqsonlar · `ochiq`

Migratsiyalar faqat fizikani (subject 4) qamradi. Bank nazorati
matematikada 22 ta nuqson ko'rsatadi — mavzular 1, 33, 34, 35, 118,
137, 153, 173, 190. Fizikada 0. Matematika alohida ko'rikdan o'tsin;
tayyor asboblar shu yerda: `qollanma_nazorat.py` (bank) va
`quvur_nazorat.py` (quvur).

Eslatma: `qollanma_nazorat.py` endi
[chiqarilgan.json](../materials/qoshimcha/chiqarilgan.json) dagi
savollarni sanamaydi — hal qilingan nuqson ro'yxatni to'ldirib,
yangisini ko'rinmas qilmasligi uchun.

### N-022 · Ko'chirmada harflar ikkilangan · `tuzatildi`

Buzilish imzosi aniqlandi: har bir harf O'ZINING takroriga aylangan,
so'zning qolgan harflari esa yo'qolgan — `kg`→`kkkk`, `MPa`→`MMMMMM`,
`sin`→`ssssss`, `mol`→`mmmmmm`, `va`→`vvvv`, `g`→`gg`. Faqat birinchi
harf saqlangani uchun so'z TIKLANMAYDI, savol esa to'qilmaydi.

15 ta savol: 25108, 25111–25117, 25120, 25124, 25126, 25129, 25130,
25132, 25134 — bitta buzuq import to'plami. Hammasi sababi bilan
[chiqarilgan.json](../materials/qoshimcha/chiqarilgan.json) ga
yozildi. Nazorat: `KOCHIRMA_BUZUQ` (bir harf 4+ takror; rim raqami
`III` uchtadan oshmagani uchun chetda qoladi), 2 ta sinov.

### N-042 · Izohdagi «Javob X» harfi kalitga zid · `tuzatildi`

Variantlar aralashtirilganda `answer_key` yangilangan, lekin yechim
matni oxiridagi harf ESKI qolgan. Yechim PDF'i aynan shu matnni chop
etadi, ya'ni o'quvchi to'g'ri hisobni o'qib, oxirida noto'g'ri harfni
ko'rardi. Masalan 35914: izoh `m = 2·27/9 = 6 kg` deb hisoblaydi,
variantlarda `E) 6` turadi, kalit ham `E`, lekin matn «Javob C»
deydi.

Ko'lami: harf yozilgan 5 655 savoldan **4 354 tasi** nomos edi.

Yo'nalish o'lchab isbotlangan — izohdagi oxirgi `= <son>` variantlar
bilan solishtirildi, bir ma'noli 2 689 holatda:

| Natija | Soni |
|---|---|
| hisob KALITga mos, izohdagi harf xato | 2 090 |
| hisob IZOHga mos, kalit xato | 8 |
| ikkalasi ham mos emas | 29 |

Demak kalit to'g'ri, matn eskirgan — faqat matn tuzatildi
(`migrations/javob_harfini_kalitga_moslash.py`, `--qaytar` bilan
qaytariladi). Hisob kalitni tasdiqlamagan **27 savol TEGILMADI** va
qo'lda ko'rish uchun ro'yxatga olindi: 24392, 24437, 25644, 25707,
26033, 28901, 29121, 29169, 29333, 31351, 31487, 31916, 33379, 33518,
34188, 34421, 34438, 34809, 35311, 35466, 35815, 35909, 36869, 36917,
37340, 38515, 40116.

Qolgan nomoslik: **27** (aynan o'shalar).

### N-043 · Birlik qoidasi qator uzilishini bo'shliq deb ko'rardi · `tuzatildi`

`BIRLIK_BOSHLIQ` `N∙s kg` kabi tushib qolgan `/` ni qidiradi, lekin
`\s+` yozilgani uchun QATOR UZILISHINI ham bo'shliq deb ko'rardi.
37170 da `... = 5·m·L` qatori tugab, keyingi qator `m = 20 kg` bilan
boshlanadi — bu birlik emas.

Butun bazada qoida 5 marta ishlagan va **beshtasi ham** shu holat
(24743, 37170, 38855, 39181, 39821); bitta ham haqiqiy `N∙s kg`
topilmagan. Birlik bir qatorda yoziladi, shuning uchun `[^\S\n]` ga
toraytirish hech narsa yo'qotmaydi (o'lchandi). Nazoratga 2 ta sinov
qo'shildi: bir qatordagi `N·s kg` tutiladi, qator uzilishi tutilmaydi.

### N-044 · Grafik so'z bilan aytilgan, grafik yo'q · `tuzatildi`

N-041 ning grafikli ko'rinishi. Matn `F(t)` yoki `E_k(v)` bog'lanishni
so'z bilan tasvirlaydi, o'quvchi esa grafik ostidagi yuzani ko'ra
olmaydi. 21–50 bo'limda 4 ta: 36328 (`F` chiziqli, 3 s da 12 N),
38648 (5 N, keyin nolga), 38705 (`F(x)` to'rt bo'lakli), 35914
(`E_k(v)` parabolasi, 3 m/s da 27 J).

Chizmalar matndagi sonlarni aynan takrorlaydi, bitta ham yangi son
qo'shilmagan (`migrations/savol_chizmasini_qosh.py`). Shundan keyin
21–50 da `chizma_kerak.py` ning A va B sinflari **0 ta**.
