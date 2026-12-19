from content import *
from itertools import groupby
from urllib.parse import quote
notes={
1:'Tushish va qaytish burchaklari normaldan o‘lchandi. №17 da ikki qaytishdan so‘ng yo‘nalish 110° ga o‘zgaradi, ko‘zgular orasidagi burchak 55°. №29 da har bir ko‘zgudagi birinchi tasvir olindi, masofa 2√(5² + 12²) = 26 cm.',
2:'Snell qonuni n₁ sin α = n₂ sin β qo‘llandi. №11 da rasmning pastki 53° burchagi sirt bilan berilgan, shuning uchun n₂ = (4/3)·0,8/0,6 = 16/9. Qiya tushish sharti aniqlashtirildi. Yakuniy savol sinish va tezlik nisbatini bog‘laydi.',
3:'v = c/n va λ = v/ν ishlatildi. Chegaradan o‘tishda chastota saqlanadi. №29 da 480 nm dan 192 nm ayiriladi, v = 0,6c. №30 da λ₀ = 0,165·1,33/0,33 = 0,665 µm.',
4:'126-bo‘limdagi barcha 26 savol olindi. Oxirgi to‘rttasi zich muhitdan chiqish va tezlikka oid. №10 da zarur shart so‘raldi. №25 da chiqish doirasining diametri 2h/√(n² − 1) ≈ 1 m. №26 da n² ≥ 1 + sin²α.',
5:'127 va 128-bo‘limlar birlashtirildi. Chizmalarda parallel nurlar uchun fokal tekislik, optik markazdan o‘tuvchi nur va tasvirning yo‘nalishi tekshirildi. №1 da 5 nuqta yon fokus, bosh fokus esa 4 nuqta. №13 da fokus masofalari nisbati 2/3.',
6:'1/F = 1/d + 1/f, kattalashtirish |f/d| va D = 1/F ishlatildi. Mavhum tasvir uchun f manfiy. №3 va №15 da haqiqiy tasvir ekani aniqlashtirildi. №29 da 8 = (1,5 − 1)K va −1 = (1,5/n − 1)K dan n = 1,6.',
7:'Lupa uchun №3–5 da tasvir eng yaxshi ko‘rish masofasida, G = 1 + 25 cm/F. Ko‘zoynaklarda D = 1/0,25 − 1/d, masofalar metrda. №29 da 4 − 1/0,16 = −2,25 D.',
8:'Faza farqi 2πΔ/λ. Zarur savollarda boshlang‘ich fazalar tengligi ko‘rsatildi. №16 da qaytishdagi π siljish hisobga olindi. №20 da uchta oraliq 3λH/d = 3,6 cm. №25 da r = √(8λR) = 4 mm. №30 da λ = 4nd/3 = 420 nm.',
9:'d sin φ = kλ va N = 2⌊d/λ⌋ + 1 ishlatildi. №21 da simmetrik maksimumlar orasidagi burchak 2 arcsin(0,8) ≈ 106°. №28 da ekrandagi 5,4 cm oraliqning yarmi olindi. №30 da 3·780/4 = 585 nm.',
10:'134-bo‘limning 14 savoli to‘liq olindi. Keyingi savollar ko‘ndalang to‘lqinlar, qutblangan nurlar interferensiyasi, Bryuster burchagi, dispersiya va rangli filtrlarga oid. №4 da cos²α = 1/1,5625, №5 da cos²α = 2/8. Suv sirtidagi tebranishlarning vertikal tashkil etuvchisi nazarda tutildi.',
11:'Uzunlik qisqarishi, vaqt sekinlashuvi va tezliklarni relyativistik qo‘shish qo‘llandi. №19 da (0,8 − 0,5)/(1 − 0,8·0,5) = 0,5. №30 da hajm 20 m³ dan 10 m³ ga qisqaradi, v = c√3/2. Tezlikka bog‘liq massa atamasi manbadagi relyativistik ma’noda berildi.',
12:'E₀ = m₀c², Eₖ = (γ − 1)E₀, E² = E₀² + p²c². №20 da γ = 7/6, v = c√13/7. Prujina va issiqlik masalalarida Δm = ΔE/c². №28 va №30 dagi kalit farqlari yuqorida keltirilgan.',
13:'137-bo‘limdan nurlanish, yutilish va spektrlar, 131-bo‘limdan ranglar va dispersiya, 133-bo‘limdan spektrga ajratuvchi asboblar olindi. №7 da B spektridagi chiziqlar A va C spektrlariga solishtirildi. №26 da λ = c/ν bo‘yicha oraliq 400–750 nm.',
14:'E = hν = hc/λ, p = E/c, N = Pt/E. №16 da tinchlik massasi nol, №17 da energiyaning ekvivalent massasi h/(λc) = 5,5·10⁻³⁶ kg. №26 da lazer 0,3 J energiya bilan 10¹⁸ foton chiqaradi.',
15:'139-bo‘limning 11 ta savoli to‘liq olindi. Qolganlari elektromagnit spektr, foton energiyasi, ionlanish va impulsga oid. №1 da klassik yaqinlashuv ko‘rsatildi. №7 da 10,8·10¹⁸ Hz maksimal chastota deb olindi, U = hν/e ≈ 45 kV. №4 da B va D bir xil bo‘lgani uchun D o‘rniga E o‘tdi.',
16:'hν = A + Eₖ,max, λ₀ = hc/A va eU = Eₖ,max. №19 da 6,1 − 0,8 = 5,3 eV, jadvalga ko‘ra platina. №28–29 da chastota o‘zgarmaydi. №30 da kuchlanish tezlik kvadratiga mutanosib, nisbat 2,25.',
17:'4.7 dan keyin beriladi. Qaytish, muhitda yorug‘likning tarqalishi, linzalar, optik kuch va ko‘zoynaklar qamrab olindi. №7 da √(8² + 6²) = 10 m/s. №20 da 4 − 1/0,4 = 1,5 D.',
18:'4.16 dan keyin beriladi. To‘lqin uzunligi, dispersiya, interferensiya, difraksiya, nisbiylik, fotonlar va fotoeffekt qamrab olindi. №9 da 2⌊3,4/0,5⌋ + 1 = 13. №16 da 300·662·10⁻⁹/(hc) = 10²¹ foton/s.'}
reasons={
'136.30':'Muzlashda suv tashqariga issiqlik beradi. Shu suvning massasi ajralgan energiyaning c² ga nisbaticha kamayadi. Savolda issiqlik chiqishi aniq ko‘rsatildi.',
'136.32':'Q = 3·4200·30 = 378 000 J. Δm = Q/c² = +4,2·10⁻¹² kg. Isitishda massa ortadi.',
'137.10':'Berilgan nurlanishlar ichida eng qisqa to‘lqin rentgen nurlariga tegishli. B radioto‘lqinlarni bildiradi.',
'138.19':'Foton energiyasi to‘lqin uzunligiga teskari mutanosib. 760/400 = 1,9. Bosma C da 19 berilgan.',
'138.10':'15 keV = 15 000·1,6·10⁻¹⁹ J = 2,4·10⁻¹⁵ J.',
'138.43':'Tik qaytishda impuls yo‘nalishi almashadi. O‘zgarish moduli 2hν/c = 4,4·10⁻²⁵ kg·m/s. C faqat bir yo‘nalishdagi impuls.',
'140.5':'Qizil chegarani katodning chiqish ishi belgilaydi, ν₀ = A/h. Tushuvchi nurning chastotasi shu chegara bilan solishtiriladi.'}
def listing(xs):return ', '.join(map(str,xs)) or 'yo‘q'
def ref(k):return k.replace('.','/')
a=['# Optika • 4-qism bo‘yicha hisobot','',
'**16 ta mavzu va 2 ta bob nazorati tayyor.** Mavzularda 480 ta, nazoratlarda 40 ta savol bor. Barcha 520 ta savol Innova 2023 to‘plamining 123–140-bo‘limlaridan olindi. Bo‘lim va savol raqami bo‘yicha takror yo‘q. Bir xil qonunga doir turdosh savollar uchraydi.','',
'**Ustozning nazoratlari.** [14 ta fayl kaliti va bahsli savollar](KALIT_bob_testlar.md) alohida berildi. Dinamikada 25 ta, qolgan 13 ta faylda 20 tadan, jami 285 ta savol bor. Bir hujjat ichidagi bosma nusxalar takror sanalmadi. Asl fayllarning SHA-256 qiymatlari o‘zgarmagan.','',
'## Ustozga savollar','',
'1. 4.2, 4.4, 4.10, 4.13 va 4.15 mavzularini to‘ldirgan yaqin bo‘limlar quyida ko‘rsatilgan. Ayniqsa qutblanish va rentgen nurlari mavzularidagi qo‘shimcha savollar ulushi ma’qulmi?',
'2. Quyidagi yetti savolda hisobga mos kalitni tasdiqlaysizmi? 4.12 da issiqlik bilan almashilgan energiyaning massaga ta’siri hisobga olindi.',
'3. Nazoratlar kalitida Statika №15 uchun mos variant yo‘q. Dinamika №8 va №16 da minimal ishqalanish koeffitsiyenti so‘ralishini, Magnit maydon №4 da halqaning old tomonini aniqlashtirasizmi?','',
'## Bosma jadval va yechim farqlari','',
'Birinchi harf Innova jadvalidan, ikkinchisi hisob bo‘yicha asl besh variantdan, oxirgisi Word faylidagi to‘rt variantdan olingan.','',
'| Fayl va savol | Innova | Bosma → hisob → Word | Tekshiruv |','|---|---|---|---|']
for t in sorted(ts):
 for j,k in enumerate(ts[t],1):
  q=db[k]
  if q['ans']==q['key']:continue
  a.append(f"| 4.{t} №{j} | {ref(k)} | {q['key']} → {q['ans']} → {prepare(k)[2]} | {reasons[k]} |")
a+=['','## Tanlash va format','',
'518 ta savolda beshta variant berilgan. Shulardan 90 tasida hisob bo‘yicha to‘g‘ri E javobi D o‘rniga qo‘yildi. Qolgan 428 tasida E chiqarildi. 134/1 va 138/1 da aslida ham to‘rtta variant bor. Javoblar har bir hujjat oxirida besh ustunli jadvalda berildi.','',
'Asosiy namuna 3.34 fayli bo‘ldi. A4, ikki ustun, Times New Roman 12 pt va savol ostidagi chizmalar saqlandi. Rasmlar PDFdan 480 dpi da kesildi. Worddagi o‘lcham bo‘yicha eng past samarali aniqlik 338 dpi. Asl bosma chizmaning ravshanligi manbaga bog‘liq. Daraja va indekslar Word matnida, murakkab kasrlar qavs va bo‘lish chizig‘i bilan berildi.','',
'**Tanlovda chiqarilgan savollar.** 124/9 da √2 va 2/√2 teng, 124/31 da nol burchak uchun bir nechta tenglik to‘g‘ri. 129/22 da tasvir turi aytilmasa 10 va 30 cm mumkin. 132/26 matnida 0,1 m, rasmida 0,1 mm yozilgan, o‘rniga 132/25 olindi. 135/23 da kemadagi kuzatuvchi uchun 100 s varianti yo‘q. 137/8 dagi gaz spektrida ortiqcha chiziq borligi uchun 137/7 tanlandi.','',
'## Fayllar va manba raqamlari','',
'Har bir qatorda chapda hujjatdagi raqamlar, o‘ngda Innova bo‘limi va o‘sha bo‘limdagi savollar xuddi shu tartibda berilgan. Betlar savol boshlangan sahifani bildiradi. E → D ro‘yxatidagi raqamlar hujjatga tegishli.','']
for t in sorted(ts):
 keys=ts[t];nm=title(t)
 a+=[f'### [{nm}](OPTIKA/{quote(nm+".docx")})','',f'**{len(keys)} ta test** · {sum(k in pics for k in keys)} ta rasm yoki jadval.','']
 s=1
 for sect,g in groupby(keys,lambda k:k.split('.')[0]):
  v=list(g);end=s+len(v)-1;pp=[db[k]['p'] for k in v]
  ran=str(s) if s==end else f'{s}–{end}'
  pr=str(pp[0])+'-bet' if len(set(pp))==1 else f'{min(pp)}–{max(pp)}-betlar'
  a.append(f'- №{ran} ← **{sect}-bo‘lim**, {pr} — '+listing(k.split('.')[1] for k in v)+'.')
  s=end+1
 a+=['- E → D — '+listing(i for i,k in enumerate(keys,1) if db[k]['ans']=='E')+'.','',notes[t],'']
a+=['## Yakuniy tekshiruv','',
'Python skripti 18 ta DOCX paketini qayta ochdi. 16 × 30 va 2 × 20 savol, tartib raqamlari, 2080 ta bo‘sh bo‘lmagan A–D varianti, 520 ta kalit, 66 ta rasmning joyi va aniqligi tekshirildi. Hujjatdagi matn, variant va kalitlar tanlov ro‘yxatiga solishtirildi. Bob nazoratlari mavzu savollari bilan kesishmaydi.','',
'LibreOffice orqali barcha hujjatlar sinov uchun PDFga chiqarildi. Har birida kalit jadvali bir sahifaga sig‘di. Nazorat kalitidagi 14 qator, 285 ta raqam va asl fayllarning nazorat yig‘indilari ham tekshirildi.','']
out=Path('ish/HISOBOT_OPTIKA.md');out.write_text('\n'.join(a))
