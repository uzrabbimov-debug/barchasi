# -*- coding: utf-8 -*-
"""«Baza» — geografiya savollari (prefiks baza:geografiya:). Tafsilot: migrations/baza_test_yukla.py.

    python migrations/baza_geografiya_test_yukla.py --baza data/ai_ustoz.db [--quruq | --orqaga]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from baza_test_yukla import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main("geografiya"))
