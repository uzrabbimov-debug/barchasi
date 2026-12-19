import json, re, collections
P="/opt/claude-navbat/ish/5/ish_mat/15/"
import sys; sys.path.insert(0,P)
from eski import chiq
exec(open(P+"yangi.py").read())
xar=json.load(open(P+"xarita.json")); xa={e["id"]:e["nom"] for e in xar["elementlar"]}
T=chiq()
for (n,d,tur,ms,kog,be,bet,sv,a,b,c,dd,k,iz,dz) in Y:
    bes=[f"E15-{i:02d}" for i in be]
    T.append({"daraja":d,"tur":tur,"ms_turi":ms,"savol":sv,"A":a,"B":b,"C":c,"D":dd,"kalit":k,"izoh":iz,"distraktor_izoh":dz,
      "bilim_elementi":f"{bes[0]} — {xa[bes[0]]}","be_idlar":bes,"kognitiv":kog,"manba_bet":bet,"audit_holati":"almashtirildi",
      "asl_id":f"trd_11_015#{n:03d}"})
# daraja ichida asl tartib bo‘yicha
T.sort(key=lambda t:(t["daraja"],t["asl_id"]))
for d in range(1,6):
    q=[t for t in T if t["daraja"]==d]
    json.dump(q,open(P+f"qism_{d}.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
json.dump(T,open(P+"yakuniy_xom.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(len(T),collections.Counter(t["daraja"] for t in T))
# imlo
bad=[]
for t in T:
    s=json.dumps(t,ensure_ascii=False)
    if re.search(r"[Ѐ-ӿ]",s): bad.append((t["asl_id"],"kirill"))
    if re.search(r"[A-Za-z]['`ʻʼ]",s): bad.append((t["asl_id"],"apostrof"))
    if re.search(r"[oOgG]’",s): bad.append((t["asl_id"],"o’/g’"))
print(bad)
# qamrov va istisno
q=collections.Counter(b for t in T for b in t["be_idlar"])
bank=[]
for e in xar["elementlar"]:
    if not e["testga_yaroqli"]:
        bank.append({"element":e["id"],"tavsiya":"Testga yaroqsiz: umumiy da’vat; savol tuzilmaydi."}); continue
    if q[e["id"]]==0:
        e["istisno"]="100 talik limit — qo‘shimcha bankka"
        bank.append({"element":e["id"],"tavsiya":"Yakuniy testda qamralmagan; 2-darajada eslash/tushunish savoli tuzish mumkin."})
    else:
        e["istisno"]=None
print("qamralmagan:",[e["id"] for e in xar["elementlar"] if e["testga_yaroqli"] and q[e["id"]]==0])
bank+= [
 {"element":"E15-09","tavsiya":"Yakuniy testda bitta (2-daraja) savolda. 4-darajada: harakat tuzilmasidan uning hududiy va soha bo‘yicha qamrovi haqida xulosa chiqarish."},
 {"element":"E15-43","tavsiya":"3-darajada: Al-Xorazmiy maktabiga tanlov asosida qabul qilinishini uning maqsadi (iqtidorlarni aniqlash) bilan bog‘lash."},
 {"element":"E15-17","tavsiya":"4-darajada: Kadrlar tayyorlash milliy dasturi va ta’lim islohotlarini yoshlar siyosatining umumiy maqsadi bilan bog‘lash (darslik 92-bet)."},
 {"element":"E15-35","tavsiya":"5-darajada (kop_faktli): 2000–2016-yillar nomlari asosida davlat e’tiborining onalar va bolalar salomatligidan yoshlar barkamolligiga qadar qamrovini tahlil qilish."},
]
xar["qoshimcha_bank"]=bank
ab=[e for e in xar["elementlar"] if e["testga_yaroqli"]]
def foiz(f): s=[e for e in ab if f(e)]; return f"{sum(1 for e in s if q[e['id']])}/{len(s)}"
# dastlabki qamrov — asl savollardagi be_idlar (audit)
au=json.load(open(P+"audit.json")); q0=collections.Counter(b for a in au for b in a["be_idlar"])
q0s=sum(1 for e in ab if q0[e["id"]]); q1=sum(1 for e in ab if q[e["id"]])
xar["mavzu_xulosa"]={
 "dastlabki_muammolar":f"Asl 100 savolning 17 tasi arifmetik «Masala» (yillar ayirmasi, foiz hisobi, so‘z sanash) bo‘lib, ko‘pi tarixiy bilim talab qilmagan; bir xil faktlar (25 foiz, yoshlar ittifoqi tugatilish sababi, 2017-yil voqealari tartibi, Zulfiya–Nihol taqqoslash) 2–4 marta takrorlangan. Uchta «jadval» savolida jadvalning o‘zi berilmagan, 5-darajadagi savollarning yarmi faqat eslash yoki ikki qadamli bog‘lash edi; manba_bet ko‘p hollarda 1 betga siljigan. Dastlabki qamrov: {q0s}/{len(ab)} element ({100*q0s/len(ab):.0f}%), lekin sifatsiz savollar hisobiga.",
 "hal_etilmagan":"Darslikdan keyingi o‘zgarishlar (Yoshlar ishlari agentligi, 2023-yilgi Konstitutsiya, vazirlik nomlari, OTMga qabul tartibi) rasmiy manba bilan tekshirilmagan — savollarda faqat darslik (2018) ma’lumoti ishlatildi. «Nihol» mukofotining darslikdagi tavsifi (faqat xotin-qizlar) hozirgi nizomga to‘liq mos kelmasligi mumkin.",
 "qamrov":{"umumiy":foiz(lambda e:True),"A":foiz(lambda e:e["muhimlik"]=="A"),"B":foiz(lambda e:e["muhimlik"]=="B"),"C":foiz(lambda e:e["muhimlik"]=="C"),
   "sabab_oqibat":foiz(lambda e:e["toifa"]=="sabab-oqibat"),"xronologiya":foiz(lambda e:e["toifa"] in("sana","bosqich")),
   "manba_bilan_ishlash":"5-darajada 5 ta manba savoli (nutq, farmon nomi, qaror va qonun bahosi, YoIH maqsadlari parchalari)",
   "dastlabki":f"{q0s}/{len(ab)}"}}
json.dump(xar,open(P+"xarita.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(xar["mavzu_xulosa"]["qamrov"])
