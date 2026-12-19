# -*- coding: utf-8 -*-
"""PDF sifat darvozasi: topshiriq sahifa chegarasida bo'linmasin,
gliflar yo'qolmasin, ball yig'indisi 100 bo'lsin."""
import fitz, re, io, os, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
D = r"d:\soxb\testyangiloyiha\mocktestlar\matematika\ms-m-01-poydevor"
PDF = os.path.join(D, "ms-m-01-poydevor-variant.pdf")

doc = fitz.open(PDF)
pages = [p.get_text() for p in doc]
full = "\n".join(pages)
print(f"betlar: {len(pages)}")

# ── 1. Topshiriq bo'linishi ──────────────────────────────────────
def page_of(pat, start=0):
    for i in range(start, len(pages)):
        if re.search(pat, pages[i]):
            return i + 1
    return None

split = []
for n in range(1, 33):                       # Y-1: raqam va D) varianti
    a = page_of(rf"(?m)^{n}\.(\s|$)")
    if a is None:
        split.append((n, "TOPILMADI", None)); continue
    b = page_of(r"(?m)^D\)", a - 1)
    if b != a:
        split.append((n, a, b))
for n in range(36, 46):                      # O: raqam va Diqqat!
    a = page_of(rf"(?m)^{n}\.\s")
    b = page_of(r"Diqqat!", (a or 1) - 1)
    if a and b != a:
        split.append((n, a, b))

print(f"\nbo'lingan topshiriqlar: {len(split)}")
for n, a, b in split:
    print(f"  {n}: boshi {a}-bet, oxiri {b}-bet")

# ── 2. Yo'qolgan gliflar ─────────────────────────────────────────
# xelatex yo'q glifni JIMGINA tashlaydi. Manba matnda bor, PDF da yo'q
# belgilarni qidiramiz.
# DIQQAT: LaTeX matematik gliflari boshqa kod nuqtasi bilan chiqadi —
# `^\circ` -> U+25E6 `◦` (`°` EMAS), `\perp` -> `⊥`, `\angle` -> `∠`.
# Shuning uchun har belgi uchun qabul qilinadigan variantlar ro'yxati.
MUHIM = {
    **{ch: [ch] for ch in "0123456789ABCDEFxyz"},
    "π": ["π"], "gradus": ["◦", "°"], "ildiz": ["√"],
    "perpendikulyar": ["⊥"], "burchak": ["∠"], "vektor": ["⃗"],
}
yoq = [k for k, alts in MUHIM.items() if not any(a in full for a in alts)]
print(f"\nPDF da topilmagan muhim belgilar: {yoq if yoq else 'yo`q — hammasi joyida'}")

# ── 3. Ball yig'indisi ───────────────────────────────────────────
balls = re.findall(r"\[(\d),(\d) ball\]", full)
tot = sum(float(f"{a}.{b}") for a, b in balls)
n13 = sum(1 for a, b in balls if (a, b) == ("1", "3"))
n22 = sum(1 for a, b in balls if (a, b) == ("2", "2"))
n15 = sum(1 for a, b in balls if (a, b) == ("1", "5"))
n17 = sum(1 for a, b in balls if (a, b) == ("1", "7"))
print(f"\nball yorliqlari: 1,3 x{n13}  2,2 x{n22}  1,5 x{n15}  1,7 x{n17}")
print(f"jami ball (PDF matnidan): {tot:.1f}   (kerak 100.0)")

# ── 4. Topshiriq raqamlari to'liqmi ──────────────────────────────
nums = set()
for i, t in enumerate(pages):
    for m in re.finditer(r"(?m)^(\d{1,2})\.\s", t):
        v = int(m.group(1))
        if 1 <= v <= 45:
            nums.add(v)
missing = sorted(set(range(1, 46)) - nums)
print(f"PDF da topilmagan topshiriq raqamlari: {missing if missing else 'yo`q'}")

# ── 5. Rasmlar ───────────────────────────────────────────────────
imgs = sum(len(p.get_images()) for p in doc)
print(f"PDF ga joylashgan rasmlar: {imgs} ta (kerak 6)")

ok = not split and not yoq and abs(tot - 100.0) < 0.05 and not missing and imgs == 6
print("\n" + ("DARVOZA: PASS" if ok else "DARVOZA: FAIL"))
sys.exit(0 if ok else 1)
