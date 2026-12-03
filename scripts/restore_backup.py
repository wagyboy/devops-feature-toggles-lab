"""Restore a /admin/backup.json file into a new local database and print the experiment summary.

    python scripts/restore_backup.py desk-shop-backup-20261209-0100.json [restored.db]

The printed CSV is computed by the app's own code from the restored data, so it must equal the
summary.csv downloaded from production at the same time. That is how a backup is checked (#33).
Afterwards the shop can run on the copy: DATABASE_URL=sqlite:///restored.db (admins keep their role).
"""
import csv
import json
import os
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
    app = create_app({"DATABASE_URL": url, "SECRET_KEY": "restore-check-only"})
    with app.app_context():
        print("\nsummary.csv recomputed from the copy:")
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(SUMMARY_COLUMNS)
        w.writerows(summary_rows(summary()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
