"""`claim.py keys audit` farqlarini saralaydi.

Audit **satrlarni** solishtiradi, shuning uchun `\\tfrac32` va `1,5`, yoki
`+\\infty` va `\\infty` ham «FARQ» bo'lib chiqadi. Katta kitobda shunday
kosmetik farqlar yuzlab bo'ladi va haqiqiy xatoni ko'mib yuboradi.

Bu skript farqlarni uchga ajratadi:

  TENG      normallashtirilganda yoki sonli qiymati bir xil — e'tiborsiz
  SHUBHALI  ikkala tomon ham son, lekin qiymatlari boshqa — **darrov ko'r**
  QO'LDA    avtomatik hal bo'lmadi (oraliqlar, matn, moslashtirish harflari)

Ishlatish:

    venv/Scripts/python.exe tools/qbank/claim.py keys audit "IDC 2.pdf" > audit.txt
    venv/Scripts/python.exe tools/qbank/audit_triage.py audit.txt

`keys audit` ni to'g'ridan-to'g'ri chaqirmaymiz: uning chiqishi katta va uni
faylga yozib qo'yish qayta-qayta saralashga imkon beradi.
"""
import re
import sys

from sympy import Rational, nsimplify
from sympy.parsing.latex import parse_latex

ROW = re.compile(r"id=\s*(\d+)\s+b(\d+)\s+#\s*(\S+)\s+bizda=(.*?)\s{2,}kalitda=(.*?)\s*$")
# `keys audit` ustunlarni kesib ko'rsatadi — kesilgan qiymatni «teng» deb
# hisoblash uchun faqat prefiks mosligiga tayanamiz.
CUT = 30


def norm(s):
    s = s.strip().strip("$")
    s = s.replace("{,}", ",").replace("\\left", "").replace("\\right", "")
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    s = s.replace("+\\infty", "\\infty").replace("\\varnothing", "\\emptyset")
    s = s.replace("\\cdot", "*").replace("\\ ", " ")
    return re.sub(r"\s+", "", s)


def as_number(s):
    """`1,5`, `5\\frac15`, `\\frac{3}{2}`, `-2` -> Rational; aks holda None."""
    t = norm(s)
    m = re.fullmatch(r"(-?)(\d+),(\d+)", t)
    if m:
        v = Rational(f"{m.group(2)}.{m.group(3)}")
        return -v if m.group(1) else v
    m = re.fullmatch(r"(-?)(\d+)\\frac\{?(\d+)\}?\{?(\d+)\}?", t)  # aralash son
    if m:
        v = int(m.group(2)) + Rational(int(m.group(3)), int(m.group(4)))
        return -v if m.group(1) else v
    m = re.fullmatch(r"(-?)\\frac\{?(-?\d+)\}?\{?(-?\d+)\}?", t)
    if m:
        v = Rational(int(m.group(2)), int(m.group(3)))
        return -v if m.group(1) else v
    if re.fullmatch(r"-?\d+", t):
        return Rational(t)
    try:
        return nsimplify(parse_latex(s.strip("$")), rational=True)
    except Exception:
        return None


def main(path):
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    equal, suspect, manual = [], [], []
    for line in lines:
        m = ROW.match(line.strip())
        if not m:
            continue
        row = m.groups()
        ours, key = row[3], row[4]
        cut = len(key) >= CUT
        if norm(ours) == norm(key) or (cut and norm(ours).startswith(norm(key))):
            equal.append(row)
            continue
        a, b = as_number(ours), as_number(key)
        if a is not None and b is not None:
            (equal if a == b else suspect).append(row)
        else:
            manual.append(row)

    print(f"TENG (kosmetik): {len(equal)}")
    print(f"SHUBHALI (sonli qiymat boshqa): {len(suspect)}")
    print(f"QO'LDA ko'riladi: {len(manual)}")
    for title, rows in (("SHUBHALI", suspect), ("QO'LDA", manual)):
        print(f"\n=== {title} ===")
        for qid, page, num, ours, key in rows:
            print(f"  id={qid} b{page} #{num}  bizda={ours!r}  kalitda={key!r}")


if __name__ == "__main__":
    main(sys.argv[1])
