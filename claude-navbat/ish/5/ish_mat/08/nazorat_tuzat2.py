import json
P = "/opt/claude-navbat/ish/5/ish_mat/08"
X = json.load(open(f"{P}/yakuniy_xom.json", encoding="utf-8"))
AU = json.load(open(f"{P}/audit.json", encoding="utf-8"))
au = {a["asl_id"]: a for a in AU}
for t in X:
    n = t["asl_id"][-3:]
    if n in ("008", "032", "040"):   # faqat distraktor uzunligi tenglandi — mazmun o‘zgarmagan
        t["audit_holati"] = "saqlandi"; au[t["asl_id"]]["yakuniy_holat"] = "saqlandi"
au["trd_11_008#048"]["qaror"] = "TAHRIRLASH"
au["trd_11_008#048"]["buzilgan_mezonlar"] = [5]
au["trd_11_008#048"]["muammo"] = "To‘g‘ri javob bilimsiz (arifmetik jihatdan) topiladi; bir distraktor bema’ni"
for n in ("038", "056"):
    au[f"trd_11_008#{n}"]["qaror"] = "DARAJANI O‘ZGARTIRISH"
    au[f"trd_11_008#{n}"]["muammo"] = "Daraja kognitiv talabga mos emas (nazorat)"
json.dump(X, open(f"{P}/yakuniy_xom.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(AU, open(f"{P}/audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
nz = json.load(open(f"{P}/nazorat.json", encoding="utf-8"))
for x in nz["tuzatishlar"]:
    if x["asl_id"][-3:] in ("008", "032", "040"):
        x["tuzatish"] += " Mazmun o‘zgarmagani uchun holat «saqlandi»."
json.dump(nz, open(f"{P}/nazorat.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
