"""Variantlar TARTIBI boshqacha bo'lgan takrorlarni topadi.

Hozirgi `dedup_key` = norm(latex_body) + javob qiymati. `latex_body` ichida
variantlar jadvali ham bor, shuning uchun **variantlar tartibi** boshqacha
bo'lsa kalit ham boshqacha chiqadi va takror sezilmaydi.

Bu skript variantlar blokini olib tashlab, faqat **savol matni + javob
qiymati** bo'yicha solishtiradi. Hech narsani o'chirmaydi — ro'yxat beradi.
"""
import json
import re
import sqlite3
import sys
from collections import defaultdict

sys.path.insert(0, "tools/qbank")
from dedup import answer_value, norm  # noqa: E402

# Variantlar jadvali: `\medskip` dan keyingi tabular yoki «A) ... B) ...» qatori
OPTS = re.compile(
    r"(\\medskip.*|\\begin\{tabular\}.*?\\end\{tabular\}|^\s*[A-D]\)\s.*)",
    re.S | re.M)


# Tinish belgilari ham takrorni yashiradi: bir nashrda «...toping. (izoh)»,
# ikkinchisida «...toping (izoh).» — `norm()` bularni farqli deb ko'radi.
PUNCT = re.compile(r"[.,;:!?()\[\]{}«»\"'`]")


def body_only(latex: str) -> str:
    """Savol matni — variantlarsiz va tinish belgilarisiz."""
    return PUNCT.sub("", norm(OPTS.sub(" ", latex or "")))


conn = sqlite3.connect("data/ai_ustoz.db")
conn.row_factory = sqlite3.Row
groups: dict[str, list] = defaultdict(list)

for row in conn.execute(
        "SELECT id, source_pdf, source_page, source_number, latex_body,"
        " options_json, answer_key, method_type_id, status, figure_kind"
        " FROM question_bank_v2"):
    # Chizmasi bor savolda ayirmani AYNAN chizma tashiydi — matn bir xil
    # bo'lishi mumkin («Grafikdan foydalanib lokal maksimumni toping»), lekin
    # savollar boshqa. Ularni takror deb hisoblamaymiz.
    if (row["figure_kind"] or "none") != "none":
        continue
    stem = body_only(row["latex_body"])
    if len(stem) < 40:          # juda qisqa matn — ishonchsiz
        continue
    key = stem + "|" + (answer_value(row["options_json"], row["answer_key"]) or "")
    groups[key].append(row)


def same_ab_family(rows) -> bool:
    """`38a` va `38b` — bitta savolning bandlari, takror emas.

    Shart: raqamlar HARF bilan tugashi va harflar HAR XIL bo'lishi kerak.
    Ikki faylda ikkalasi ham `9` bo'lsa — bu band emas, haqiqiy takror.
    """
    nums = [r["source_number"] for r in rows]
    if not all(re.search(r"[a-z]$", n) for n in nums):
        return False
    bases = {re.sub(r"[a-z]$", "", n) for n in nums}
    return len(bases) == 1 and len(set(nums)) == len(nums)


dups = {k: v for k, v in groups.items()
        if len(v) > 1 and not same_ab_family(v)}
print(f"variantlar tartibi bilan yashiringan takror guruh: {len(dups)}")
total = 0
for key, rows in sorted(dups.items(), key=lambda kv: -len(kv[1])):
    total += len(rows) - 1
    print()
    for r in rows:
        print(f"  id={r['id']:6d} {r['source_pdf'][:38]:38s} b{r['source_page']:<4d}"
              f" #{r['source_number']:<5s} m={r['method_type_id']} {r['status']}")
    print("   ", key[:130])
print(f"\nortiqcha nusxa: {total}")
