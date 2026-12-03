"""Full database backup as one JSON file, and restore into any database (issue #33).

The free Render PostgreSQL database expires around 12/17. /admin/backup.json exports every table;
scripts/restore_backup.py loads that file into a local SQLite database, so the experiment can be
re-analysed (and /admin/metrics re-created) after Render is gone. No database password is needed:
the export goes through the admin console, behind GitHub sign-in.
"""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Engine, func, insert, select

from .db import metadata

FORMAT = 1
TABLES = ["products", "users", "events", "flag_overrides", "flag_audit"]


def _plain(value):
    return value.isoformat() if isinstance(value, datetime) else value


def dump(engine: Engine) -> dict:
    tables = {}
    with engine.connect() as conn:
        for name in TABLES:
            t = metadata.tables[name]
            order = list(t.primary_key.columns)
            tables[name] = [{k: _plain(v) for k, v in r.items()}
                            for r in conn.execute(select(t).order_by(*order)).mappings()]
    return {"format": FORMAT, "exported_at": datetime.now(timezone.utc).isoformat(),
            "counts": {name: len(rows) for name, rows in tables.items()}, "tables": tables}


def restore(engine: Engine, data: dict) -> dict:
    """Load a dump into an EMPTY database and return the row count of each table."""
    if data.get("format") != FORMAT:
        raise ValueError(f"unknown backup format {data.get('format')!r}")
    metadata.create_all(engine)
    with engine.begin() as conn:
        for name in TABLES:
            t = metadata.tables[name]
            if conn.execute(select(func.count()).select_from(t)).scalar_one():
                raise ValueError(f"table {name} is not empty; restore into a new database")
            dates = {c.name for c in t.columns if isinstance(c.type, DateTime)}
            rows = [{k: datetime.fromisoformat(v) if k in dates and v else v for k, v in r.items()}
                    for r in data["tables"][name]]
            if rows:
                conn.execute(insert(t), rows)
        counts = {name: conn.execute(select(func.count()).select_from(metadata.tables[name])).scalar_one()
                  for name in TABLES}
    if counts != data["counts"]:
        raise ValueError(f"row counts differ after restore: {counts} vs {data['counts']}")
    return counts
