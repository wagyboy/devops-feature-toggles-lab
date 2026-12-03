"""Restore a /admin/backup.json file into a new local database and check it.

    python scripts/restore_backup.py desk-shop-backup-20261209-0100.json [restored.db]

The backup also stores summary.csv as production computed it at the moment of the export. The
script recomputes it with the app's own code from the restored data and compares the two, so the
check never depends on downloading several files in the same minute (#33).
Afterwards the shop can run on the copy: DATABASE_URL=sqlite:///restored.db (admins keep their role).
"""
import csv
import json
import os
import secrets
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))

from sqlalchemy import create_engine  # noqa: E402

from shop import backup, create_app  # noqa: E402
from shop.metrics import SUMMARY_COLUMNS, summary, summary_rows  # noqa: E402


def main() -> int:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    target = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "restored.db")
    if os.path.exists(target):
        sys.exit(f"{target} already exists; choose a new file")
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    url = f"sqlite:///{target}"
    counts = backup.restore(create_engine(url), data)
    print(f"Backup from {data['exported_at']} restored into {target}")
    for name, n in counts.items():
        print(f"  {name:15} {n:6} rows")
    # a throwaway key: this app only computes the summary below and never serves a session
    app = create_app({"DATABASE_URL": url, "SECRET_KEY": secrets.token_hex(16)})
    with app.app_context():
        rows = [SUMMARY_COLUMNS] + summary_rows(summary())
    print("\nsummary.csv recomputed from the copy:")
    csv.writer(sys.stdout, lineterminator="\n").writerows(rows)
    stored = data.get("summary")
    if stored is None:
        print("\n(no summary stored in this backup: compare with a summary.csv by hand)")
        return 0
    same = [[str(v) for v in r] for r in rows] == [[str(v) for v in r] for r in stored]
    print(f"\nmatches the summary stored at export time: {'YES' if same else 'NO'}")
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
