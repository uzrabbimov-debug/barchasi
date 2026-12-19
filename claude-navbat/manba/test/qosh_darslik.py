"""Faqat qo'llanmasi bor mavzularga yangi darslik PDF (kitob/yangi) dan betlarni qo'shadi.
Qo'llanma sarlavhasi: «9‐SINF ∙ O’ZBEKISTON TARIXI ∙ ... YANGI DARSLIK, 68–73‐BET»."""
import re, subprocess, pathlib, unicodedata, statistics, collections
R = pathlib.Path("/opt/claude-navbat/manba"); Y = R / "kitob/yangi"; O = R / "test/tarix_manba"
harf = lambda s: re.sub(r"[^a-z]+", "", re.sub("[‘’'ʻʼ`]", "", unicodedata.normalize("NFKC", s).lower()))
_pdf = {}
def betlar(fayl):
    if fayl not in _pdf:
        t = subprocess.run(["pdftotext", "-layout", str(Y / fayl), "-"], capture_output=True, text=True).stdout
        _pdf[fayl] = t.split("\f")
    return _pdf[fayl]
def kitob(sinf, fan):
    if sinf == 6: return "qadimgi-dunyo-tarixi-6-sinf-uz.pdf"
    return f"{'ozbekiston' if 'ZBEK' in fan.upper() else 'jahon'}-tarixi-{sinf}-sinf-uz.pdf"
navbat, siljish = [], collections.defaultdict(list)
for f in sorted(O.glob("*.txt")):
    s = f.read_text()
    if "=== DARSLIK" in s: continue
    m = re.search(r"(\d+)\W*SINF\W+(O\W*ZBEKISTON TARIXI|JAHON TARIXI|QADIMGI DUNYO TARIXI)[^\n]*?YANGI DARSLIK,\s*(\d+)\W+(\d+)", s[:600], re.I)
    if not m: continue
    sinf, fan, a, b = int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
    fayl = kitob(sinf, fan)
    if not (Y / fayl).exists() or sinf > 10: continue
    nom = harf(s.split("\n")[3])[:24]
    P = [harf(p) for p in betlar(fayl)]
    nomzod = [i for i in range(max(0, a - 15), min(len(P), a + 20)) if nom and nom in P[i]]
    if nomzod: siljish[fayl].append(nomzod[0] - (a - 1))
    navbat.append((f, fayl, a, b, nomzod[0] if nomzod else None))
sk = {k: int(statistics.median(v)) for k, v in siljish.items()}
print("siljishlar:", sk, "| mavzular:", len(navbat))
qoshildi = 0
for f, fayl, a, b, i0 in navbat:
    i = i0 if i0 is not None else (a - 1 + sk[fayl] if fayl in sk else None)
    if i is None: continue
    pg = betlar(fayl)[i: i + (b - a) + 1]
    matn = "\n".join(" ".join(l.split()) for p in pg for l in p.splitlines() if len(l.strip()) > 2)
    if len(matn) < 800: continue                     # skaner yoki bo'sh
    f.write_text(f"=== DARSLIK (yangi nashr) · {a}–{b}-betlar ===\n{matn[:26000]}\n\n" + f.read_text()); qoshildi += 1
print("darslik qo‘shildi:", qoshildi)
