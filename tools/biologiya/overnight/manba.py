# -*- coding: utf-8 -*-
"""Manba papkasi, matn normallashtirish va PDF o'qish (faqat o'qish).

Biologiya materiallari `fanlar/biologiya/` da turadi va u `.gitignore`
da. Worktree'da bu papka bo'lmaydi, shuning uchun manba ildizi:

  1. `BIO_SRC` muhit o'zgaruvchisi, bo'lmasa
  2. joriy daraxtdagi `fanlar/biologiya`, bo'lmasa
  3. asosiy checkout'dagi `fanlar/biologiya` (git common dir orqali).

Manba fayllari HECH QACHON yozish rejimida ochilmaydi.
"""
from __future__ import annotations

import hashlib
import os
import re
import subprocess
import unicodedata
from functools import lru_cache
from pathlib import Path

ILDIZ = Path(__file__).resolve().parents[3]
AUDIT = ILDIZ / "audit" / "biologiya"


def _asosiy_checkout() -> Path | None:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=ILDIZ, capture_output=True, text=True, timeout=20,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    return Path(out).parent if out else None


def manba_ildizi() -> Path | None:
    """`fanlar/biologiya` ning haqiqiy joyi; topilmasa None."""
    env = os.environ.get("BIO_SRC")
    if env:
        p = Path(env)
        return p if p.is_dir() else None
    for nomzod in (ILDIZ / "fanlar" / "biologiya",):
        if nomzod.is_dir():
            return nomzod
    asosiy = _asosiy_checkout()
    if asosiy and (asosiy / "fanlar" / "biologiya").is_dir():
        return asosiy / "fanlar" / "biologiya"
    return None


def repo_ildizi() -> Path:
    """Manba turgan checkout ildizi (data/, tools/biologiya/kontent uchun)."""
    src = manba_ildizi()
    return src.parents[1] if src else ILDIZ


def sha256(yol: Path) -> str:
    h = hashlib.sha256()
    with open(yol, "rb") as f:          # faqat o'qish
        for bolak in iter(lambda: f.read(1 << 20), b""):
            h.update(bolak)
    return h.hexdigest()


# ---------------------------------------------------------------- matn
_APOS = "‘’'`´ʻʼ′‵‛"


def norm(s: str | None) -> str:
    """Taqqoslash uchun: kichik harf, tutuq belgisiz, bo'shliq bitta."""
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", s)
    s = s.replace("-\n", "").lower()
    for x in _APOS:
        s = s.replace(x, "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def sozlar(s: str, min_len: int = 4) -> list[str]:
    return [w for w in re.findall(r"[a-zа-яёқғўҳ]+", norm(s)) if len(w) >= min_len]


# ---------------------------------------------------------------- PDF
@lru_cache(maxsize=32)
def pdf_betlar(yol: str) -> tuple[str, ...]:
    """PDF betlarining matni (0-indeks). Skan betda bo'sh satr."""
    import fitz
    d = fitz.open(yol)
    try:
        return tuple(d[i].get_text() for i in range(d.page_count))
    finally:
        d.close()


@lru_cache(maxsize=32)
def pdf_rasm_soni(yol: str) -> tuple[int, ...]:
    import fitz
    d = fitz.open(yol)
    try:
        return tuple(len(d[i].get_images()) for i in range(d.page_count))
    finally:
        d.close()


@lru_cache(maxsize=32)
def pdf_chizma_soni(yol: str) -> tuple[int, ...]:
    """Vektor chizma yo'llari soni (rasm PNG emas, PDF grafikasi)."""
    import fitz
    d = fitz.open(yol)
    try:
        return tuple(len(d[i].get_drawings()) for i in range(d.page_count))
    finally:
        d.close()


def pdf_bet_soni(yol: Path) -> int | None:
    try:
        import fitz
        d = fitz.open(str(yol))
        n = d.page_count
        d.close()
        return n
    except Exception:
        return None
