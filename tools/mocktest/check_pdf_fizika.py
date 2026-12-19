# -*- coding: utf-8 -*-
"""Fizika PDF sifat darvozasi.

Matematikanikidan farqlar:
  - kutilgan belgilar ro'yxati fizikaga xos (yunon harflari, birliklar)
  - rasm soni config_fizika.json dan olinadi, taxmin qilinmaydi
"""
import fitz, re, io, os, sys, json

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = r"d:\soxb\testyangiloyiha"
D = os.path.join(ROOT, "mocktestlar", "fizika", "ms-f-01-tayanch")
PDF = os.path.join(D, "ms-f-01-tayanch-variant.pdf")
cfg = json.load(open(os.path.join(ROOT, "tools", "mocktest",
                                  "config_fizika.json"), encoding="utf-8"))

doc = fitz.open(PDF)
pages = [p.get_text() for p in doc]
full = "\n".join(pages)
print(f"betlar: {len(pages)}")


def page_of(pat, start=0):
    for i in range(start, len(pages)):
        if re.search(pat, pages[i]):
            return i + 1
    return None


# ── 1. Topshiriq bo'linishi ──
split = []
for n in range(1, 33):
    a = page_of(rf"(?m)^{n}\.(\s|$)")
    if a is None:
        split.append((n, "TOPILMADI", None))
        continue
    b = page_of(r"(?m)^D\)", a - 1)
    if b != a:
        split.append((n, a, b))
for n in range(36, 46):
    a = page_of(rf"(?m)^{n}\.\s")
    b = page_of(r"Diqqat!", (a or 1) - 1)
    if a and b != a:
        split.append((n, a, b))
print(f"\nbo'lingan topshiriqlar: {len(split)}")
for n, a, b in split:
    print(f"  {n}: boshi {a}-bet, oxiri {b}-bet")

# ── 2. Yo'qolgan gliflar ──
# xelatex yo'q glifni JIMGINA tashlaydi. Fizikada tekshiriladigan belgilar
# matematikanikidan boshqa: yunon harflari va birliklar ko'p, geometriya
# belgilari (⊥, ∠, √) esa umuman bo'lmasligi MUMKIN — ular tekshirilmaydi.
MUHIM = {
    **{ch: [ch] for ch in "0123456789ABCD"},
    "gradus": ["◦", "°"],
    "omega/alpha (yunon)": ["ω", "α", "ρ", "λ", "ν", "φ", "Ω", "ε", "π"],
    "ko'paytirish": ["·", "∙", "⋅"],
}
yoq = [k for k, alts in MUHIM.items() if not any(a in full for a in alts)]
print(f"\nPDF da topilmagan muhim belgilar: {yoq if yoq else 'yo`q'}")

# ── 3. Ball ──
balls = re.findall(r"\[(\d),(\d) ball\]", full)
tot = sum(float(f"{a}.{b}") for a, b in balls)
from collections import Counter
cnt = Counter(f"{a},{b}" for a, b in balls)
print(f"\nball yorliqlari: {dict(cnt)}")
print(f"jami ball (PDF matnidan): {tot:.1f}   (kerak 100.0)")

# ── 4. Raqamlar ──
nums = {int(m.group(1)) for t in pages
        for m in re.finditer(r"(?m)^(\d{1,2})\.\s", t)
        if 1 <= int(m.group(1)) <= 45}
missing = sorted(set(range(1, 46)) - nums)
print(f"topilmagan topshiriq raqamlari: {missing if missing else 'yo`q'}")

# ── 5. Rasmlar ──
kerak = len(cfg["CROPPED"])
fayl = len([f for f in os.listdir(os.path.join(D, "rasm"))
            if f.endswith((".jpg", ".png"))])
joyl = sum(len(p.get_images()) for p in doc)
print(f"\nchizma fayllari: {fayl} ta   (config: {kerak} ta)")
print(f"PDF ga joylashgan rasm obyektlari: {joyl} ta"
      f"   (>= {kerak} bo'lishi kerak)")

ok = (not split and not yoq and abs(tot - 100.0) < 0.05
      and not missing and fayl == kerak and joyl >= kerak)
print("\n" + ("DARVOZA: PASS" if ok else "DARVOZA: FAIL"))
sys.exit(0 if ok else 1)
