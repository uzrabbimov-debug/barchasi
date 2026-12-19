from check import *
import re
from pathlib import Path
topics=['','Yorug‘likning qaytishi','Yorug‘likning sinishi','Yorug‘likning to‘lqin tabiati','To‘la ichki qaytish','Linzalar','Linza formulasi','Optik asboblar','Interferensiya','Difraksiya','Qutblanish','Nisbiylik nazariyasi elementlari','Massa va energiya orasidagi bog‘lanish','Nurlanish va yutilish spektrlari','Yorug‘lik kvantlari. Fotonlar','Rentgen nurlari','Fotoeffekt','Geometrik optika','To‘lqin va kvant optikasi']
def title(t):
 return ('4.'+str(t)+'. ' if t<17 else 'BOB 4.'+str(t-16)+'. ')+topics[t]
pics=json.load(open('ish/pics.json'))
options={
'126.12':'berilgan sharoitda to‘la ichki qaytish mumkin emas|sin α = n² − 1|sin α = 1/n²|sin α = 1/(n² − 1)|sin α = 1/n',
'126.21':'β = arcsin(1/n²)|β = arcsin(1/n)|β = α₀|β = α₀/2|0',
'126.26':'1 + sin²α|√(1 + sin α)|√(1 − sin²α)|√(1 + sin²α)|√(1 + 1/sin²α)',
'129.15':'(d − F)/(Fd)|dF/(d − F)|d/(d − F)|F/(d − F)|(d − F)/(d + F)',
'129.16':'F/[a(f − F)]|aF/(f − F)|a(f − F)/F|a(f + F)/F|(f − F)/(aF)',
'133.45':'dx/√(L² + x²)|dL/√(L² + x²)|dx/L|d√(L² + x²)/L|d√(L² + x²)/x',
'138.57':'√[2hc/(λm)]|hc/λ|2hc/(λm)|√[λm/(hc)]|h/λ',
'124.26':'arccos n|arcsin n|0|arcctg n|arctg n',
'126.11':'90° + α|α|2α|90° − α|0°',
'134.6':'ham ko‘ndalang, ham bo‘ylama|bo‘ylama|ko‘ndalang|to‘lqin uzunligiga bog‘liq|ikkalasiga ham kirmaydi',
'135.6':'c/4|c/2|c√21/5|c√13/8|0,1c',
'136.18':'c√3/2|c√24/5|c√8/3|c√15/4|c',
'136.21':'c/2|c√9/10|c/3|c√13/7|c/6',
'136.25':'√(1,01)·m₀c²|√(1,2)·m₀c²|√(2,16)·m₀c²|√(1,04)·m₀c²|m₀c²',
'140.4':'ν = A/h|ν > Eₖ/h|ν > (A + Eₖ)/h|ν ≥ A/h|ν ≤ A/h'}
replace={'bitan':'bilan','qo yilgan':'qo‘yilgan','absolyut':'absolut','Absolyut':'Absolut','munitga':'muhitga','chagaraviy':'chegaraviy','l,6':'1,6','l,7':'1,7','to‘g ri':'to‘g‘ri','bolsa':'bo‘lsa','Qabariq':'Qavariq','qabariq':'qavariq','lkkinchi':'ikkinchi','nsh=':'n =','2-chi':'2-','2- muhit':'2-muhit','35°16\'':'35°16′','Nurtola (svetovod) larning':'Nur tolalarining','bir-birga':'bir-biriga','Ikki yassi ko‘zgular':'Ikki yassi ko‘zgu','ikki yassi ko‘zgular':'ikki yassi ko‘zgu','OO\'':'OO′',"S'":'S′','OOʹ-':'OO′ — ','fokus masofalar yig‘indisidan':'fokus masofalari yig‘indisidan','Proeksion':'Proyeksion','proeksion':'proyeksion','Ob’ektiv':'Obyektiv','ob’ektiv':'obyektiv','koeffitsienti':'koeffitsiyenti','Fl=':'F₁=','xalqalari':'halqalari','yorug dog‘':'yorug‘ dog‘','berilagan':'berilgan','boshlang‘iyach':'boshlang‘ich','diffraksion':'difraksion','Diffraksion':'Difraksion','shtirixining':'shtrixining','Bir 2,5 mm ida':'Har 2,5 mm da','faqat. 1':'faqat 1','hususiyat':'xususiyat','postulatlandir':'postulatlaridir','kosmanavt':'kosmonavt','parallelopiped':'parallelepiped','tmonidan':'tomonidan','yo‘l-yo‘1':'yo‘l-yo‘l','rentgan':'rentgen','uzulib':'uzilib','yorug‘liknmg':'yorug‘likning','tushganda. elektron':'tushganda, elektron','6.63':'6,63','7.5':'7,5','l·10':'1·10','+l':'+1','·10–':'·10⁻','l g ortishi':'1 g ortishi','c-yorug':'c — yorug','yoruglik':'yorug‘lik','Joul':'J','Gersga':'Hz ga','Gers':'Hz','Volt':'V','ℎ':'h','μm':'µm','TJY':'to‘g‘ri javob yo‘q','Wo=':'W₀=','eV larda':'eV da','elektr energiyaga':'elektr energiyasiga',' ;':';',' ,':',','  ':' '}
def prepare(k):
 q=db[k]; stem,*opts=q['parts']
 if k in options:opts=options[k].split('|')
 if k in ['124.17','124.19','124.32']:stem=stem.replace('bir muhitdan','bir muhitdan qiya yo‘nalishda').replace('havodan suvga','havodan suvga qiya yo‘nalishda')
 if k=='124.28':stem+=' β — sinish burchagi.'
 if k=='124.29':stem=stem.replace('yorug‘lik havoga','yorug‘lik shisha va havo chegarasiga')
 if k=='124.16':stem=stem.replace('nsh= √3','n = √3')
 if k=='126.10':stem=stem.replace('Quyidagilardan qaysi shart bajarilganda to‘la ichki qaytish kuzatiladi?', 'To‘la ichki qaytish kuzatilishi uchun qaysi shart zarur?')
 if k=='126.15':stem=stem.replace('ekanligini,','ekanligini')
 if k=='128.13':stem=stem.replace('Bu qanday linza qayerda joylashgan?', 'Linza qanday va buyum unga nisbatan qayerda joylashgan?')
 if k in ('129.1','129.9','129.21'):stem=stem.replace('tasvirdan','haqiqiy tasvirdan').replace('va tasvirgacha','va haqiqiy tasvirgacha').replace('nuqtaning tasviri','nuqtaning haqiqiy tasviri')
 if k=='129.4':stem=stem.replace('kattalashgan tasvir','kattalashgan haqiqiy tasvir')
 if k=='129.24':stem=stem.replace('bilan tasvir','bilan haqiqiy tasvir')
 if k=='129.89':stem=stem.replace('nL','n₁').replace('nS','n₂').replace('l,25','1,25')
 if k in ('130.3','130.4','130.6'):stem+=' Tasvir ko‘zdan 25 cm masofada hosil bo‘ladi.'
 if k=='130.2':stem=stem.replace('Buyumni','Mavhum tasvir olish uchun buyumni')
 if k=='130.14':stem=stem.replace('Linza proeksion apparat obyektivi vazifasini bajarishi uchun,','Ekranda kattalashgan tasvir olish uchun proyeksion apparatdagi')
 if k=='132.3':stem='Bir muhitda to‘lqin uzunliklari har xil bo‘lgan yorug‘lik to‘lqinlari qanday sharoitda barqaror interferensiya manzarasini hosil qiladi?'
 if k=='132.22':stem=stem.replace('interferensiya','bir muhitda barqaror interferensiya')
 if k in ('132.4','132.5','132.6','132.9','132.14','132.15','132.16','133.5'):stem+=' Boshlang‘ich fazalar bir xil.'
 if k=='132.32':stem=stem.replace('ω₁ va ω₂','ω₁ va ω₂ (ω₁ ≠ ω₂)')
 if k=='132.18':stem=stem.replace('tezligini','tezligi')
 if k=='132.33':opts=[x.replace('-', '–') for x in opts]
 if k=='133.23':stem=stem.replace('Panjara davrini d ni','Panjara davri d ni')
 if k=='134.1':stem=stem.replace('barcha tebranish tekisligida birday','barcha tebranish tekisliklarida o‘rtacha bir xil')
 if k in ('134.10','134.11','134.12'):stem=stem.replace('suv betidagi to‘lqinlar','suv betidagi to‘lqinlarning vertikal tebranishlari').replace('suv sirtidagi to‘lqinlar','suv sirtidagi to‘lqinlarning vertikal tebranishlari')
 if k=='134.14':stem=stem.replace('Yorug‘lik to‘lqinlari tovush to‘lqinlaridan','Ko‘rinuvchi yorug‘lik to‘lqinlari havodagi eshitiladigan tovush to‘lqinlaridan')
 if k=='135.1':stem='Maxsus nisbiylik nazariyasi fizikaning qaysi hodisa yoki xususiyatlarni o‘rganadigan bo‘limidir?'
 if k in ('135.4','135.5','135.6'):stem=re.sub(r'yog‘och,? uzunligi o‘tgan to‘g‘ri chiziq (yo‘nalishda|bo‘ylab)','yog‘och sterjen o‘z uzunligi bo‘ylab',stem)
 if k=='135.7':stem=stem.replace('0,6c','o‘z uzunligi bo‘ylab 0,6c')
 if k=='135.18':opts[0]='10 soat'
 if k=='135.62':stem=stem.replace('jism qanday','jism (o‘lchamlari tinch holatda berilgan) qanday')
 if k in ['135.37','135.38','135.40','135.49','135.51','135.52','135.53','136.19','136.22']:stem=stem.rstrip('.')+(' ' if stem.endswith('?') else '. ')+'Harakatdagi massa relyativistik ma’noda olingan.'
 if k=='136.30':stem='Suv muzlash vaqtida tashqariga issiqlik bersa, uning massasi qanday o‘zgaradi?'
 if k=='136.32':stem=stem.replace('30°C isitilganda','30 °C ga isitilganda')
 if k=='137.1':stem='Qizdirilgan jism chiqaradigan elektromagnit to‘lqinlarning chastotalar bo‘yicha taqsimoti ... deyiladi.'
 if k=='137.3':stem=stem.replace('qanday holatda','odatda qanday holatda')
 if k=='137.13':stem=stem.replace('tirik organizmga qanday','inson terisiga qanday o‘ziga xos')
 if k in ('131.10','131.11','131.13','131.15'):stem+=' Normal dispersiya deb oling.'
 if k=='131.35':stem=stem.replace('v₁/v₂','ν₁/ν₂')
 if k=='131.4':stem=stem.replace('dispersiyasini','dispersiyasi')
 if k in ('138.29','138.30'):stem=stem.replace('massasi','ekvivalent massasi')
 if k in ('138.22','138.23'):stem=stem.replace('nurlanishning chastotasi','nurlanishning eng kichik chastotasi')
 if k=='139.1':stem+=' Klassik yaqinlashuvdan foydalaning.'
 if k=='139.7':stem=stem.replace('nurlarining chastotasi','nurlarining maksimal chastotasi')
 if k in ('140.30','140.35','140.58'):stem=stem.replace('fotoelektronlarning tezligi','fotoelektronlarning maksimal tezligi').replace('fotoelektronlar tezligi','fotoelektronlar maksimal tezligi').replace('fotoelektronlarning kinetik','fotoelektronlarning maksimal kinetik')
 if k in ('140.53','140.54','140.55'):stem+=' Chastota o‘zgarmaydi.'
 if k=='140.6':stem=stem.replace('chegarasini','chegarasiga mos to‘lqin uzunligini')
 def clean(x):
  for a,b in replace.items():x=x.replace(a,b)
  x=re.sub(r'(?<=\d)°C',' °C',x)
  x=re.sub(r'(?<=[a-zA-Z])\((?=cm|m\)|m/s|D\)|µm|J\))',' (',x)
  x=re.sub(r'(?<=\d)\.(?=\d)',',',x)
  x=re.sub(r'\s*=\s*',' = ',x)
  x=re.sub(r'\s+',' ',x.strip())
  if k in ('125.44','138.3','138.4','138.33','140.23'):x=re.sub(r'(?<![a-gi-uw-zA-Z])v(?![a-z])','ν',x)
  return x
 stem=stem.replace('aniqlang Boshlang‘ich','aniqlang. Boshlang‘ich').replace('to‘lqinlarning bir nuqtadagi','to‘lqinining bir nuqtadagi').replace('tezligi.).','tezligi).').replace('toping? c-','toping. c-')
 stem=clean(stem).replace(' l) ',' 1) ').replace('tushib,','tushib,').rstrip(';')
 if k=='131.16':stem='Quyosh nuri turli to‘lqin uzunliklaridagi elektromagnit to‘lqinlardan iborat. Quyosh nurining prizmada spektrga ajralishiga sabab shuki, bu to‘lqinlar prizma ichida …'
 if k=='124.29':stem+='?'
 if k=='132.33':stem=stem.replace('interferension manzara','interferensiya manzarasini')
 if k=='135.1':stem='Maxsus nisbiylik nazariyasi nimani o‘rganadi?'
 if k=='137.16':stem=stem.replace('infraqizil. 3','infraqizil, 3')
 if k=='138.3':stem=stem.rstrip(';')
 if k=='130.30':stem=stem.replace('Uzoqdan ko‘rar','Uzoqni ko‘ruvchi')
 if k=='132.19':stem=stem.replace('K ko‘zgudan','ko‘zgudan')
 if k=='132.9':stem=stem.replace('Optik yo‘llar farqi','Eng kichik musbat optik yo‘llar farqi')
 if k=='134.3':stem=stem.replace('turmalin','ideal turmalin')
 if k=='138.17':stem=stem.replace('λub','λ₁').replace('λiq','λ₂')
 if k=='138.61':stem=stem.replace('batamom yutuvchi','tik tushganda batamom yutuvchi')
 if k=='138.4' or k=='138.33':opts=[z.replace('hv','hν') for z in opts]
 if k=='139.10':stem=stem.replace('qanday (kg·m/s).','qanday (kg·m/s)?')
 if k=='125.31':opts=[z.replace('sinα','sin α').replace('tgα','tg α') for z in opts]
 if k=='134.11':stem=stem.replace('1) tovush','1) havodagi tovush')
 if k=='134.9':stem=stem.replace('1) tovush','1) havodagi tovush')
 if k=='126.19':stem=stem.replace('c–yorug','c — yorug')
 if k=='135.10':stem=stem.replace('Yerdagi kuzatuvchiga kosmonavtga ko‘ringanidan','Yerdagi kuzatuvchining o‘lchovida kosmonavt o‘lchaganidan')
 if k=='130.6':stem=stem.replace('25 cm Tasvir','25 cm. Tasvir')
 if k=='132.4':stem=stem.replace('Ushbu interferensiyalanuvchi','Rasmdagi interferensiyalanuvchi')
 if k=='136.26':stem=stem.replace('impulsini','impulsining').replace('energi­yasini','energiyasining').replace('ener­giyasini','energiyasining').replace('to‘liq energiyasini uning','to‘liq energiyasining uning')
 if k=='140.4':stem+=' A — chiqish ishi.'
 if k=='134.4':stem=stem.replace('Polarizator','Polyarizator')
 if k=='134.5':stem=stem.replace('polarizator','polyarizator').replace('Polarizator','Polyarizator')
 if stem[-1] not in '?.!…':stem+=' …' if stem.endswith(('holda','o‘tganda','o‘tganida','Bunda','o‘tayotganda','o‘tsa','o‘tilsa')) else '.'
 stem=stem.replace('Jga','J ga').replace(' C Klassik',' C. Klassik').replace('.).',').').replace(' (Tasvir haqiqiy).',' Tasvir haqiqiy.').replace('c - yorug‘lik','c — yorug‘lik').replace('...','…').replace('rasmga q.','rasmga qarang').replace('radiuslari bir-biriga','radiuslari bir-biriga')
 stem=stem.replace('ikkita kogerent to‘lqinlar orasidagi','ikkita kogerent to‘lqin orasidagi').replace('ikkita nurlar dastasi','ikkita nur dastasi').replace('ikkita qavariq linzalardan','ikkita qavariq linzadan').replace('ikkita botiq linzalardan','ikkita botiq linzadan').replace('ikkita qo‘shni tirqishlarning','ikkita qo‘shni tirqishning').replace('teng(cm)','teng (cm)').replace('2 ta fikrning','ikki fikrning').replace('Manbadan','Manbadan')
 if k=='131.34':stem+=' c = 300 000 km/s.'
 if k=='132.33':stem=stem.replace('qaysi nurlar','qaysi nur juftlari')
 if k=='135.18':stem=stem.replace('necha yil o‘tadi?', 'qancha vaqt o‘tadi (yil)?')
 if k=='138.61':stem='Yerga tushayotgan Quyosh nurlarining intensivligi 1,4·10³ W/m². Nurlar ularni batamom yutuvchi sirtga tik tushsa, yorug‘lik bosimi qanday bo‘ladi (Pa)?'
 if k=='124.1':stem=stem.replace('tushish burchagi, qaytish burchagi va sinish burchagi','tushish (α), qaytish (β) va sinish (γ) burchaklari')
 if k=='128.21':stem=stem.replace('2F masofada','2F masofada')
 if k=='135.14':stem=stem.replace('Fizik olim','Kuzatuvchi')
 if k=='135.1':stem='Maxsus nisbiylik nazariyasi nimani o‘rganadi?'
 if k=='132.27':stem=stem.replace('interferension yo‘llarning','interferensiya polosalarining')
 if k=='140.3':stem='Fotoelement qanday asbob?'
 if k=='130.16':stem=stem.replace('aniqlang(cm)','aniqlang (cm)')
 if k=='134.2':stem=stem.replace('qanday maksimal qismi','eng ko‘pi bilan qanday qismi')
 if k=='126.1':stem=stem.replace('? (n₁>n₂).',' (n₁ > n₂)?')
 if k=='138.42':stem=stem.replace('Impulsi v','Impulsi v')
 stem=stem.replace('(rasmga q)', '(rasmga qarang)').replace('ikkita ko‘zguning','ikkita ko‘zguning').replace('yo‘l-yo‘1','yo‘l-yo‘l').replace('k = 0,1,2,..)','k = 0, 1, 2, …)')
 if k=='137.3':stem='Modda qaysi agregat holatlarda odatda tutash spektrli yorug‘lik chiqaradi? Eng to‘liq javobni belgilang.'
 if k=='137.16':stem=stem.replace('infraqizil, 3','infraqizil' + chr(59) + ' 3')
 if k=='123.52':stem=stem.replace('ko‘zgularda hosil bo‘lgan tasvirlari','har bir ko‘zguda bir marta qaytishdan hosil bo‘lgan ikki tasviri')
 if k=='123.40':opts=[z.replace('ko‘zgudan','ko‘zgudan uzoqlashib').replace('ko‘zguga','ko‘zguga yaqinlashib') for z in opts]
 if k=='132.31':stem=stem.replace('tushuntiriladi:', 'tushuntiriladi?')
 if k=='134.14':stem=stem.replace('toping:', 'toping.')
 if k=='136.3':stem=stem.replace('aniqlang:', 'aniqlang.')
 if k=='137.18':stem=stem.replace('joylashtiring:', 'joylashtiring.')
 if k=='138.3':stem=stem.replace('ko‘rsating:', 'ko‘rsating.')
 if k=='130.12':stem=stem.replace('Bitta buyumni 2 marta:', 'Bitta buyum ikki marta,').replace('uzoqlikdan suratga olindi','uzoqlikdan suratga olindi')
 if k=='131.34':stem=stem.replace('qanday (km/s)', 'qanday (km/s)')
 opts=[clean(x) for x in opts]
 a=q['ans']
 if a=='E':opts[3]=opts[4];a='D'
 opts=opts[:4]
 assert len(opts)==len(set(opts))==4 and all(opts),(k,opts)
 return stem,opts,a
if __name__=='__main__':
 for t in sorted(ts):
  for k in ts[t]:
   s,o,a=prepare(k)
   print(k,s,'|'.join(o),a)
