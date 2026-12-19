# -*- coding: utf-8 -*-
"""Fizika chizmalarini `\\shakl{...}` MANBASIDAN qayta renderlaydi.

Nega qirqish emas: fizika skrinshotlarida chizma past va keng, javob
variantlari qatori esa baland — `crop.py` dagi «eng baland band» evristikasi
variantlar qatorini tanlab qo'yadi va javobni fosh qiladi (R2).
Manbadan render qilinganda rasmda MATN HAM, VARIANTLAR HAM bo'lmaydi.
"""
import os, io, sys, json, sqlite3

ROOT = r"d:\soxb\testyangiloyiha"
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools", "qbank"))
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from render import render_question          # noqa: E402

T = os.path.join(ROOT, "tools", "mocktest")

# Konfiguratsiya: JSON yoki to'g'ridan-to'g'ri Python moduli
# (`build_mock_f02.py`). Modul afzal — JSON «surat» eskirib qoladi.
_arg = sys.argv[1] if len(sys.argv) > 1 else os.path.join(T, "config_fizika.json")
if _arg.endswith(".py"):
    import importlib.util
    _oz = sys.stdout
    _sp = importlib.util.spec_from_file_location("rfcfg", _arg)
    _m = importlib.util.module_from_spec(_sp)
    _sp.loader.exec_module(_m)
    _m_out = sys.stdout
    sys.stdout = _oz
    _oid = (lambda v: v if isinstance(v, int) else v[0])
    cfg = {
        "SLUG": _m.SLUG,
        "Y1": {str(k): v for k, v in _m.Y1.items()},
        "O": {str(k): _oid(v) for k, v in _m.O.items()},
        "CROPPED": sorted(getattr(_m, "CROPPED", set())),
    }
else:
    cfg = json.load(open(_arg, encoding="utf-8"))
    cfg.setdefault("SLUG", "ms-f-01-tayanch")

# Chizmali slotlar BAZADAN aniqlanadi: konfiguratsiyadagi `CROPPED`
# savol almashtirilganda eskirib qoladi.
_db = sqlite3.connect(os.path.join(ROOT, "data", "ai_ustoz.db"))
_fig = []
for _n in list(range(1, 33)) + list(range(36, 46)):
    _qid = cfg["Y1"].get(str(_n)) or cfg["O"].get(str(_n))
    if _qid is None:
        continue
    _r = _db.execute("SELECT figure_kind FROM question_bank_v2 WHERE id=?",
                     (_qid,)).fetchone()
    if _r and _r[0] and _r[0] != "none":
        _fig.append(_n)
cfg["CROPPED"] = _fig
_db.close()

OUT = os.path.join(ROOT, "mocktestlar", "fizika", cfg["SLUG"], "rasm")
os.makedirs(OUT, exist_ok=True)

c = sqlite3.connect(os.path.join(ROOT, "data", "ai_ustoz.db"))


def shakl_ichi(t):
    """\\shakl{...} ning ICHKI mazmunini qaytaradi (ichma-ich qavslar bilan)."""
    tag = "\\shakl{"
    j = t.find(tag)
    if j < 0:
        return None
    k = j + len(tag)
    depth, start = 1, k
    while k < len(t) and depth:
        if t[k] == "{":
            depth += 1
        elif t[k] == "}":
            depth -= 1
        k += 1
    return t[start:k - 1]


ok = bad = 0
for n in sorted(cfg["CROPPED"]):
    qid = cfg["Y1"].get(str(n)) or cfg["O"].get(str(n))
    body = c.execute("SELECT latex_body FROM question_bank_v2 WHERE id=?",
                     (qid,)).fetchone()[0]
    inner = shakl_ichi(body)
    if not inner:
        print(f"{n:>3}: id={qid}  \\shakl topilmadi — o'tkazib yuborildi")
        bad += 1
        continue
    dst = os.path.join(OUT, f"{n:02d}-chizma.jpg")
    try:
        r = render_question(inner, dst, subject_code="physics")
        print(f"{n:>3}: id={qid}  {r['width']}x{r['height']}"
              + ("  OVERFLOW!" if r.get("overflow") else ""))
        ok += 1
    except Exception as e:
        print(f"{n:>3}: id={qid}  RENDER XATOSI: {str(e)[:120]}")
        bad += 1

print(f"\nrenderlandi: {ok}   xato: {bad}")

# ── Eskirgan chizmalarni tozalash ─────────────────────────────────
# Savol almashtirilganda (chizmali -> chizmasiz) eski rasm fayli qolib
# ketadi va PDF darvozasi «rasm soni mos emas» deb FAIL beradi.
kerak = {f"{n:02d}-chizma.jpg" for n in cfg["CROPPED"]}
for f in sorted(os.listdir(OUT)):
    if f.endswith((".jpg", ".png")) and f not in kerak:
        os.remove(os.path.join(OUT, f))
        print("o'chirildi (eskirgan):", f)
