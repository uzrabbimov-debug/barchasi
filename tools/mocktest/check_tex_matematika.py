# -*- coding: utf-8 -*-
"""7-shart: MS-M-01 .tex/PDF ning majburiy tekshiruvi."""
import fitz, re, io, os, sys, json, sqlite3
from collections import Counter

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"d:\soxb\testyangiloyiha"
D = os.path.join(ROOT, "mocktestlar", "matematika", "ms-m-01-poydevor")
PDF = os.path.join(D, "ms-m-01-poydevor.pdf")
TEX = os.path.join(D, "ms-m-01-poydevor.tex")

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

# 6. Belgilash izchilligi (25-topshiriq: IE / EI)
m25 = re.search(r"25\..{0,400}", full, re.S)
s25 = m25.group(0) if m25 else ""
chek("25-topshiriqda IE izchil", "EI" not in s25 or "IE" in s25,
     "IE va EI aralashmasin")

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
                                       "manba_matematika.json"), encoding="utf-8"))
nomos = []
for n, qid, kal, src, izoh in manba:
    if n > 32:
        continue
    real = c.execute("SELECT answer_key FROM question_bank_v2 WHERE id=?",
                     (qid,)).fetchone()[0]
    if real != kal:
        nomos.append((n, qid, kal, real))
chek("kalitlar baza bilan mos", not nomos, f"{nomos}")

print("\n" + ("YAKUNIY: PASS" if ok else "YAKUNIY: FAIL"))
sys.exit(0 if ok else 1)
