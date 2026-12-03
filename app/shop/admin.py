"""Admin console: change a flag at runtime (rollout, kill switch), read the experiment metrics."""
import csv
import io
import json

from flask import Blueprint, Response, abort, flash, g, redirect, render_template, request, url_for
from sqlalchemy import delete, insert, select

from . import backup
from .auth import check_csrf, role_required
from .db import engine, events, flag_audit, flag_overrides, users
from .flags import all_flags, explain
from .metrics import SUMMARY_COLUMNS, daily_counts, summary, summary_rows

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.get("/")
@role_required("admin")
def console():
    with engine().connect() as conn:
        audit = conn.execute(select(flag_audit).order_by(flag_audit.c.id.desc()).limit(15)).mappings().all()
    return render_template("admin.html", flags=all_flags(), audit=audit, mine={
        name: explain(name, g.user) for name in all_flags()})


@bp.post("/flags/<name>")
@role_required("admin")
def set_flag(name):
    check_csrf()
    flags = all_flags()
    if name not in flags:
        abort(404)
    old = flags[name]
    actor = g.user["login"]
    with engine().begin() as conn:
        if request.form.get("action") == "reset":
            conn.execute(delete(flag_overrides).where(flag_overrides.c.flag == name))
            change = "reset to flags.json defaults"
        else:
            enabled = request.form.get("enabled") == "on"
            try:
                rollout = max(0, min(100, int(request.form.get("rollout", old.rollout))))
            except ValueError:
                abort(400, "rollout must be a number from 0 to 100")
            conn.execute(delete(flag_overrides).where(flag_overrides.c.flag == name))
            conn.execute(insert(flag_overrides).values(flag=name, enabled=enabled, rollout=rollout, updated_by=actor))
            change = f"enabled {old.enabled}->{enabled}, rollout {old.rollout}->{rollout}"
        conn.execute(insert(flag_audit).values(actor=actor, flag=name, change=change))
    flash(f"{name}: {change}")
    return redirect(url_for("admin.console"))


@bp.get("/metrics")
@role_required("admin")
def metrics():
    return render_template("metrics.html", s=summary(), days=daily_counts())


@bp.get("/events.csv")
@role_required("admin")
def events_csv():
    # pseudonymous export: internal user ids, no GitHub logins. is_admin uses the same rule as
    # /admin/metrics and summary.csv, so filtering is_admin == True reproduces their numbers.
    buf = io.StringIO()
    w = csv.writer(buf)
    cols = ["ts", "user_id", "visit_id", "event", "sku", "low_stock", "source", "quick_buy", "stock_badge"]
    w.writerow(cols + ["is_admin"])
    with engine().connect() as conn:
        admins = {r.id for r in conn.execute(select(users.c.id).where(users.c.role == "admin"))}
        for r in conn.execute(select(*[events.c[c] for c in cols]).order_by(events.c.id)):
            w.writerow([*r, r.user_id in admins])
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=events.csv"})


@bp.get("/summary.csv")
@role_required("admin")
def summary_csv():
    # aggregated per variant, admins excluded: the numbers the final demo reports
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(SUMMARY_COLUMNS)
    w.writerows(summary_rows(summary()))
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=summary.csv"})


@bp.get("/backup.json")
@role_required("admin")
def backup_json():
    # every table, for the copy we keep before the free database expires (#33). It includes
    # GitHub logins, so the file stays with the team and is never committed.
    data = backup.dump(engine())
    # production's own summary.csv, taken in the same request, so a restore can be checked
    # against it without downloading several files in the same minute
    data["summary"] = [SUMMARY_COLUMNS] + summary_rows(summary())
    stamp = data["exported_at"][:16].replace("-", "").replace(":", "").replace("T", "-")
    return Response(json.dumps(data, ensure_ascii=False, indent=1), mimetype="application/json",
                    headers={"Content-Disposition": f"attachment; filename=desk-shop-backup-{stamp}.json"})
