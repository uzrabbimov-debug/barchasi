"""Tarix: har mavzu uchun MANBA fayli = yangi darslik matni (tarix_darslik_matn) + UZZEHN premium qo'llanma (nazariya PDF).
Natija: /opt/claude-navbat/manba/test/tarix_manba/<kod>.txt"""
import json, re, subprocess, pathlib, collections
R = pathlib.Path("/opt/claude-navbat/manba"); S = R / "tarix_uzzehn"; O = R / "test/tarix_manba"; O.mkdir(exist_ok=True)
mv = json.loads(subprocess.run(["python3", str(R / "test/mavzular.py"), "tarix"], capture_output=True, text=True).stdout)

def toza(t):
    L = [" ".join(l.split()) for l in t.replace("\t", " ").splitlines()]
    L = [l for l in L if len(l) > 2 and not re.fullmatch(r"[\d\s.·/|-]+", l)]
    s = "\n".join(L)
    return re.sub(r"(?<=\w)[‐‑-]\n(?=\w)", "", s)          # bo'g'in ko'chirishni tiklash

dars = collections.defaultdict(list)
for f in sorted((S / "darslik").glob("*.json")):
    for e in json.load(open(f)):
        dars[e["kod"]].append(e)
q = {}
for f in (S / "qollanma").glob("mavzu-*.txt"):
    i = int(re.match(r"mavzu-(\d+)_", f.name).group(1)); t = f.read_text(errors="replace")
    if len(t) > len(q.get(i, "")):
        q[i] = t
st = collections.Counter()
for m in mv:
    k = m["mavzu_kodi"]; qism = []
    for e in dars.get(k, []):
        d = toza(e.get("matn") or "")
        if "MUNDARIJA" in d[:200] and len(d) < 4000:      # mundarija bo'lagi — foydasiz
            d = ""
        if len(d) > 300:
            qism.append(f"=== DARSLIK (yangi nashr): {e['nom']} · {e.get('bet')}–{e.get('oxiri')}-betlar ===\n{d[:26000]}")
    qt = toza(q.get(m["mavzu_id"], ""))
    if len(qt) > 300:
        qism.append(f"=== UZZEHN PREMIUM QO‘LLANMA (@karimovtarixchi) ===\n{qt[:16000]}")
    tur = ("darslik+" if any(x.startswith("=== DARSLIK") for x in qism) else "") + ("qollanma" if qt and len(qt) > 300 else "")
    st[tur or "yo‘q"] += 1
    if qism:
        (O / f"{k}.txt").write_text("\n\n".join(qism))
print(dict(st), "| fayllar:", len(list(O.glob("*.txt"))))
