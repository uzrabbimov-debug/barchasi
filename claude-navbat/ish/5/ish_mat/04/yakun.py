#!/usr/bin/env python3
"""xarita.json ni yakunlaydi: qamrov, istisno, qoshimcha_bank, xulosa."""
import json, os, collections
P = os.path.dirname(os.path.abspath(__file__))
x = json.load(open(f"{P}/xarita.json", encoding="utf-8"))
au = json.load(open(f"{P}/audit.json", encoding="utf-8"))
T = json.load(open(f"{P}/yakuniy_xom.json", encoding="utf-8"))
yak = collections.Counter(b for t in T for b in t["be_idlar"])
# dastlabki qamrov: asl savollar audit be_idlar bo‘yicha (arifmetik «Masala»lar ham hisobga olingan)
dast = {b for a in au for b in a["be_idlar"]}
yar = [e for e in x["elementlar"] if e["testga_yaroqli"]]
bank = []
TAV = {
 "E04-39": "C element (rasm izohi). 2-daraja: «2016-yil 14-dekabr» sanasini Prezident saylovi bilan bog‘lash; lekin manba ziddiyati (saylov 4-dekabrda o‘tgan) tufayli savol tuzishdan oldin rasmiy manba bilan tekshirish kerak.",
 "E04-32": "Testga yaroqsiz (umumiy baho gapi) — savol tuzilmaydi.",
}
for e in x["elementlar"]:
    e["istisno"] = None
    if not yak[e["id"]]:
        if e["testga_yaroqli"]:
            e["istisno"] = "C toifa, 100 talik limit — qo‘shimcha bankka"
        else:
            e["istisno"] = "testga yaroqsiz (umumiy baho gapi)"
        bank.append({"element": e["id"], "tavsiya": TAV.get(e["id"], "Qo‘shimcha savol")})
# kam qamralgan C elementlar uchun ham tavsiya
for eid, tav in [("E04-19", "Faqat bitta 4-daraja vaziyat savolida; 1–2-darajada «qaysi organ sanalmagan» konstruksiyasida qo‘shimcha savol mumkin."),
                 ("E04-23", "Faqat 3-darajadagi 105-modda savolida yondosh; 1-darajada sxemadagi uch turni tanish savoli mumkin."),
                 ("E04-04", "Faqat MS+ kop_faktli savolda; 1-darajada «1992-yilda hokimlar tayinlangan hududlar» savoli mumkin (arifmetikasiz).")]:
    bank.append({"element": eid, "tavsiya": tav})
x["qoshimcha_bank"] = bank
x["manba_konflikt"] = [m for m in x["manba_konflikt"] if not m["masala"].startswith("Sh. M. Mirziyoyev")]
x["manba_konflikt"].append({"masala": "Sh. M. Mirziyoyev Prezident etib saylangan sana (rasm izohi, 25-bet)",
    "darslik": "«2016-yil 14-dekabrda saylangan»", "qollanma_yoki_hozirgi": "Qo‘llanma darslik izohini takrorlaydi; Prezident saylovi 2016-yil 4-dekabrda o‘tgan, 14-dekabr — qasamyod (lavozimga kirishish) sanasi",
    "holat": "rasmiy manba bilan tekshirilmagan; bu element (E04-39) bo‘yicha savol tuzilmadi"})
def foiz(s, q): return f"{len(q)}/{len(s)} ({100*len(q)/len(s):.1f}%)"
def toif(m, qam):
    s = [e for e in yar if e["muhimlik"] == m]; return foiz(s, [e for e in s if e["id"] in qam])
yq = {k for k in yak}
x["mavzu_xulosa"]["qamrov"] = {
    "dastlabki": foiz(yar, [e for e in yar if e["id"] in dast]),
    "yakuniy": foiz(yar, [e for e in yar if e["id"] in yq]),
    "A": toif("A", yq), "B": toif("B", yq), "C": toif("C", yq),
    "dastlabki_A": toif("A", dast), "dastlabki_B": toif("B", dast), "dastlabki_C": toif("C", dast),
    "sabab_oqibat_savollar": sum(1 for t in T if t["tur"] == "Sabab-oqibat"),
    "xronologiya_savollar": sum(1 for t in T if t["tur"] == "Xronologiya"),
    "manba_tahlili_savollar": sum(1 for t in T if t["tur"] == "Manba tahlili"),
}
x["mavzu_xulosa"]["hal_etilmagan"] = ("E04-39 (C, 2016-yil 14-dekabr — rasm izohi) qamralmadi: darslik sanasi rasmiy saylov sanasidan farq qiladi, tekshirilmagan. "
    "Darslikdagi 2018-yil holatidagi normalar (saylov kuni, Ekologik harakat kvotasi, Konstitutsiya modda raqamlari, deputatlar soni) keyin o‘zgargan — "
    "savollarda vaqt aniqlashtirildi, rasmiy manba bilan tekshirilmagan. 3-darajadagi bitta savol (ko‘ppartiyaviylik sababi) va 4-darajadagi bitta savol (saylov tamoyillari) bitta elementga tayanadi.")
json.dump(x, open(f"{P}/xarita.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(x["mavzu_xulosa"]["qamrov"], ensure_ascii=False))
print(len(dast), "dastlabki element")
