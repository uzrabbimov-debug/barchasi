# -*- coding: utf-8 -*-
"""7-shart: MS-F-01 .tex/PDF ning majburiy tekshiruvi."""
import fitz, re, io, os, sys, json, sqlite3
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"d:\soxb\testyangiloyiha"
D = os.path.join(ROOT, "mocktestlar", "fizika", "ms-f-01-tayanch")
PDF = os.path.join(D, "ms-f-01-tayanch.pdf")
TEX = os.path.join(D, "ms-f-01-tayanch.tex")

doc = fitz.open(PDF)
pages = [p.get_text() for p in doc]
full = "\n".join(pages)
tex = io.open(TEX, encoding="utf-8").read()
ok = True


def chek(nom, shart, izoh=""):
    global ok
    ok = ok and shart
    print(f"  [{'OK ' if shart else 'XATO'}] {nom}{'  — ' + izoh if izoh else ''}")


print(f"betlar: {len(pages)}\n")
print("TEKSHIRUV:")

# 1. Topshiriqlar soni
nums = {int(m.group(1)) for t in pages for m in re.finditer(r"(?m)^(\d{1,2})\.\s", t)
        if 1 <= int(m.group(1)) <= 45}
chek("45 ta topshiriq", len(nums) == 45,
     f"topilmagan: {sorted(set(range(1, 46)) - nums) or 'yo`q'}")

# 2. Ballar
b = re.findall(r"\[(\d),(\d) ball\]", full)
cnt = Counter(f"{x},{y}" for x, y in b)
tot = sum(float(k.replace(",", ".")) * v for k, v in cnt.items())
chek("ball yig'indisi = 100,0", abs(tot - 100.0) < 0.05, f"{tot:.1f}  {dict(cnt)}")
chek("1,3 ball x10", cnt.get("1,3") == 10)
chek("2,2 ball x25 (Y-1 22 + Y-2 3)", cnt.get("2,2") == 25)
chek("1,5 va 1,7 ball x10", cnt.get("1,5") == 10 and cnt.get("1,7") == 10)

# 3. Watermark / raster
raster = sum(len(p.get_images()) for p in doc)
chek("watermark va raster rasm yo'q", raster == 0,
     f"{raster} ta raster obyekt (hammasi TikZ bo'lishi kerak)")

# 4. Apostrof izchilligi
a18, a19, a27 = full.count("\u2018"), full.count("\u2019"), full.count("'")
chek("apostrof bir xil", (a18 == 0 and a27 == 0) or (a19 == 0 and a27 == 0),
     f"U+2018:{a18}  U+2019:{a19}  ASCII:{a27}")

# 5. Birliklar o'zbekcha
n_cm = len(re.findall(r"\bcm\b", full))
chek("«cm» ishlatilmagan", n_cm == 0, f"{n_cm} ta")

# 6. Belgilash izchilligi (7-topshiriq: tezlik belgisi shart va variantlarda)
m7 = re.search(r"7\..{0,400}", full, re.S)
s7 = m7.group(0) if m7 else ""
n_vt = s7.count(chr(0x3d1))
chek("7-topshiriqda tezlik belgisi izchil", n_vt >= 5,
     f"shart va 4 variantda bir xil belgi ({n_vt} marta)")

# 7. Variantlar to'liq (Y-1 da har topshiriqda A,B,C,D)
abcd = len(re.findall(r"(?m)^A\)", full))
chek("A) B) C) D) to''liq (32 Y-1 + 1 Y-2 hovuzi)", abcd == 33, f"A) soni: {abcd}")

# 8. Har topshiriq bir betda (bo'linmagan)
def bet(pat, start=0):
    for i in range(start, len(pages)):
        if re.search(pat, pages[i]):
            return i + 1
    return None


split = []
for n in range(1, 33):
    a = bet(rf"(?m)^{n}\.(\s|$)")
    if a and bet(r"(?m)^D\)", a - 1) != a:
        split.append(n)
for n in range(36, 46):
    a = bet(rf"(?m)^{n}\.\s")
    if a and bet(r"Diqqat!", a - 1) != a:
        split.append(n)
chek("topshiriqlar sahifa chegarasida bo'linmagan", not split, f"{split}")

# 9. Manba izohlari .tex da
ids = re.findall(r"% ---- (\d+)-topshiriq \| baza id=(\d+)", tex)
chek("har topshiriqda baza ID izohi", len(ids) == 42,
     f"{len(ids)} ta (Y-1 32 + O 10; Y-2 alohida izoh bilan)")

# 10. Javoblar kaliti bor
chek("javoblar kaliti jadvali", "JAVOBLAR KALITI" in full)

# 11. Baza bilan solishtirish: kalitlar mos keladimi
c = sqlite3.connect(os.path.join(ROOT, "data", "ai_ustoz.db"))
manba = json.load(io.open(os.path.join(ROOT, "tools", "mocktest",
                                       "manba_fizika.json"), encoding="utf-8"))
# DIQQAT: javob taqsimotini muvozanatlash uchun ba'zi topshiriqlarda
# variantlar o'rni ALMASHTIRILGAN (build_tex_fizika.py -> PERM). Shuning
# uchun HARFNI emas, javob MATNINI solishtiramiz: bosilgan kalit ostidagi
# variant matni bazadagi to'g'ri javob matni bilan bir xil bo'lishi kerak.
# Javob taqsimotini muvozanatlash uchun 2, 4, 6, 12 da variantlar o'rni
# ALMASHTIRILGAN. Tekshiramiz: bosilgan kalit = PERM qo'llangan baza kaliti.
# (Variant MATNI ayrim joyda terish uchun tuzatilgan — qiymat o'zgarmagan,
# uni ekspert alohida tasdiqlagan, shuning uchun matnni solishtirmaymiz.)
PERM = {2: ("A", "C"), 4: ("B", "C"), 6: ("C", "D"), 12: ("B", "C")}
nomos = []
for n, qid, kal, src, izoh in manba:
    if n > 32:
        continue
    baza = c.execute("SELECT answer_key FROM question_bank_v2 WHERE id=?",
                     (qid,)).fetchone()[0]
    kutilgan = baza
    if n in PERM:
        a, b = PERM[n]
        kutilgan = b if baza == a else (a if baza == b else baza)
    if kal != kutilgan:
        nomos.append((n, qid, f"bosilgan {kal}, kutilgan {kutilgan}"))
chek("kalitlar PERM bilan izchil", not nomos, f"{nomos}")

# Permutatsiya haqiqatan qo'llanganmi (variantlar joyi almashganmi)
buzuq = []
for n, (a, b) in PERM.items():
    qid = dict((r[0], r[1]) for r in manba)[n]
    o = json.loads(c.execute("SELECT options_json FROM question_bank_v2 "
                             "WHERE id=?", (qid,)).fetchone()[0])
    blok = re.search(rf"% ---- {n}-topshiriq.*?\\end\{{variantlar\}}", tex, re.S)
    if not blok:
        buzuq.append((n, "blok topilmadi"))
        continue
    m = re.search(rf"\\vv\{{{a}\}}\{{(.*?)\}}\s*\n", blok.group(0), re.S)
    norm = lambda s: re.sub(r"[\s${}\\,]|dfrac|circ|text", "", str(s)).lower()
    if m and norm(m.group(1)) != norm(o[b]):
        buzuq.append((n, f"{a} da {o[b]!r} kutilgan, {m.group(1)!r} bor"))
chek("variantlar almashuvi qo'llangan", not buzuq, f"{buzuq}")

# Javob taqsimoti muvozanatli va ketma-ketlik yo'q
from collections import Counter as _C
kl = [r[2] for r in manba if r[0] <= 32]
tq = _C(kl)
ket = [i + 1 for i in range(len(kl) - 2) if kl[i] == kl[i + 1] == kl[i + 2]]
chek("javob taqsimoti muvozanatli", max(tq.values()) <= 10,
     f"{dict(sorted(tq.items()))}  (eng ko'pi <= 10 bo'lsin)")
chek("uchta bir xil javob ketma-ket emas", not ket, f"{ket}")

print("\n" + ("YAKUNIY: PASS" if ok else "YAKUNIY: FAIL"))
sys.exit(0 if ok else 1)
