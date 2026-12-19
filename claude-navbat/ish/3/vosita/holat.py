import sys,json,re
# python3 holat.py <kod> <keyingi_kod> "<jadval manbasi>" "<ishlatilgan izoh>"
kod,keyingi,manba,izoh=sys.argv[1:5]
mv={m["mavzu_kodi"]:m for m in json.load(open("vosita/mavzular.json"))}
import glob; n=len(glob.glob("natija/tarix/json/*.json"))
h=open("HOLAT.md").read()
h=re.sub(r"- Navbatdagi mavzu: \*\*\w+\*\*", f"- Navbatdagi mavzu: **{keyingi}**", h, 1)
h=re.sub(r"keyingi yig‘ish — (\d+) mavzuda \(hozir \d+\)", lambda m: f"keyingi yig‘ish — {m.group(1)} mavzuda (hozir {n})", h, 1)
h=h.replace("\n- trd_", f"\n- {kod} ({mv[kod]['mavzu']}) da ishlatilgan: {izoh}\n- trd_", 1)
h=h.rstrip("\n")+f"\n| {kod} | {mv[kod]['mavzu']} | {manba} | tayyor (OK) |\n"
open("HOLAT.md","w").write(h)
json.dump({"foiz":round(n*100/341),"izoh":f"{n}/341 mavzu tayyor — oxirgi: {kod}; navbatda {keyingi}"},open("progress.json","w"),ensure_ascii=False)
print(n)
