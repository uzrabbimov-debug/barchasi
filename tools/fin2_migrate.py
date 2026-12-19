"""Moliya 2.0 sxemasini yangilash."""
import argparse
import sys
from contextlib import closing
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bot.moliya import Moliya, connect, migrate
from bot.moliya.integrations import run_sync


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--src", type=Path)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error("Mavjud moliya bazasini ko‘rsating")
    with closing(connect(str(args.db))) as con:
        migrate(con)
        m = Moliya(con)
        m.seed_defaults()
        if args.src:
            print(run_sync(m, str(args.src), recognize=False))
        print("Debet, kredit:", m.trial_balance())


if __name__ == "__main__":
    main()
