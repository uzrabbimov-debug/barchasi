#!/usr/bin/env python3
"""Matn formatidagi testlarni JSONga o'giradi: python3 vosita/qur.py natija/fizika/manba_matn/fzi_001.txt
Format: bosh qatorlar 'mavzu_kodi: ...' va h.k.; bloklar bo'sh qator bilan ajratiladi:
# <daraja> <tur> <bet>
S: savol
+ to'g'ri javob
- noto'g'ri (3 ta)
I: izoh
T: tekshiruv (ixtiyoriy)
R: rasm JSON bir qatorda (ixtiyoriy): {"tur":"grafik",...} yoki {"tur":"jadval",...}"""
import json, random, re, sys
from pathlib import Path
def tuz(s):
    s = re.sub(r"([oOgG])['`ʻ’]", "\\1‘", s)
    return s.replace("'", "’").strip()
src = Path(sys.argv[1]); txt = src.read_text(encoding="utf-8")
bosh, *bloklar = re.split(r"\n\s*\n(?=#)", txt.strip())
meta = dict(l.split(":", 1) for l in bosh.splitlines() if ":" in l)
meta = {k.strip(): tuz(v) for k, v in meta.items()}
T = []
for b in bloklar:
    L = [l.rstrip() for l in b.strip().splitlines() if l.strip()]
    _, d, tur, bet = L[0].split(None, 3)
    t = {"daraja": int(d), "tur": tuz(tur.replace("_", " ")), "savol": "", "to": None, "xato": [], "izoh": "", "tekshiruv": None, "rasm": None, "manba_bet": bet}
    for l in L[1:]:
        if l.startswith("S:"): t["savol"] += tuz(l[2:]) + " "
        elif l.startswith("+"): t["to"] = tuz(l[1:])
        elif l.startswith("-"): t["xato"].append(tuz(l[1:]))
        elif l.startswith("I:"): t["izoh"] = tuz(l[2:])
        elif l.startswith("T:"): t["tekshiruv"] = l[2:].strip()
        elif l.startswith("R:"): t["rasm"] = json.loads(tuz(l[2:]))
        else: t["savol"] += tuz(l) + " "
    assert t["to"] and len(t["xato"]) == 3, (b[:80], t)
    t["savol"] = t["savol"].strip(); T.append(t)
rnd = random.Random(meta["mavzu_kodi"])
out = []
for d in range(1, 6):
    q = [t for t in T if t["daraja"] == d]
    assert len(q) == 20, f"{d}-daraja: {len(q)} ta"
    harflar = list("ABCD" * 5)[:len(q)]; rnd.shuffle(harflar)
    for t, k in zip(q, harflar):
        v = t["xato"][:]; rnd.shuffle(v); v.insert("ABCD".index(k), t["to"])
        out.append({"daraja": d, "tur": t["tur"], "savol": t["savol"], **dict(zip("ABCD", v)), "kalit": k,
                    "izoh": t["izoh"], "manba_bet": t["manba_bet"], "tekshiruv": t["tekshiruv"], **({"rasm": t["rasm"]} if t["rasm"] else {})})
j = {"mavzu_id": int(meta["mavzu_id"]), "mavzu_kodi": meta["mavzu_kodi"], "mavzu": meta["mavzu"], "bolim": meta["bolim"],
     "manba": meta["manba"], "testlar": out}
p = src.parent.parent / "json" / (meta["mavzu_kodi"] + ".json")
json.dump(j, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
from collections import Counter
print(p, Counter(t["daraja"] for t in out))
