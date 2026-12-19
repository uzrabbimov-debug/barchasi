"""Tarixiy dalillarni moliya bazasiga yuklash."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from bot.moliya import Moliya, connect, migrate
from bot.moliya.history import import_history


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--audit", type=Path, default=ROOT / "audit")
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error("Mavjud moliya bazasini ko‘rsating")
    if args.apply and args.db.resolve() == (ROOT / "data/moliya.db").resolve():
        parser.error("Arxiv importi uchun bazaning nusxasini ko‘rsating")
    with closing(connect(":memory:" if args.dry_run else str(args.db))) as con:
        if args.dry_run:
            with closing(sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True)) as src:
                src.backup(con)
        migrate(con)
        m = Moliya(con)
        m.seed_defaults()
        stat = import_history(m, args.audit)
        dates = [dict(r) for r in con.execute("SELECT * FROM fin_coverage ORDER BY source")]
        print(json.dumps({"rejim": "dry-run" if args.dry_run else "apply", "natija": stat,
                          "qamrov": dates, "debet_kredit": m.trial_balance()}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
