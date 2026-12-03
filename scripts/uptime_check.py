"""Check that the live shop is up: the app answers, the database answers, and GitHub sign-in is on.

Used by .github/workflows/uptime.yml every 30 minutes. Exits 1 if any check fails, so the
workflow can open an issue. Render's free plan sleeps after 15 idle minutes and the first
request can take about a minute to wake it, so each check waits up to 90 s and is retried.

    python scripts/uptime_check.py [https://desk-shop.onrender.com]
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

ATTEMPTS = 3
TIMEOUT = 90       # seconds per request; covers a cold start on Render's free plan
PAUSE = 20         # seconds between attempts


def fetch(url: str) -> tuple[int, str, float]:
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT) as resp:  # noqa: S310 (https only, checked in main)
            body = resp.read().decode("utf-8", "replace")
            status = resp.status
    except urllib.error.HTTPError as err:
        body, status = "", err.code
    return status, body, time.monotonic() - start


def health_ok(status: int, body: str) -> bool:
    # /health runs SELECT 1, so a 200 here means the app AND the database are up
    try:
        return status == 200 and json.loads(body) == {"status": "ok"}
    except ValueError:
        return False


def login_ok(status: int, body: str) -> bool:
    # the sign-in page renders and the GitHub OAuth app is configured
    return status == 200 and "Sign in with GitHub" in body


CHECKS = [("/health", "app and database", health_ok), ("/login", "GitHub sign-in page", login_ok)]


def run_check(base: str, path: str, ok) -> tuple[bool, str]:
    detail = ""
    for attempt in range(1, ATTEMPTS + 1):
        try:
            status, body, secs = fetch(base + path)
            detail = f"HTTP {status} in {secs:.1f} s"
            if ok(status, body):
                return True, detail + (f" (attempt {attempt})" if attempt > 1 else "")
        except OSError as err:  # URLError and timeouts are OSErrors
            detail = f"no answer: {err}"
        if attempt < ATTEMPTS:
            time.sleep(PAUSE)
    return False, detail + f" after {ATTEMPTS} attempts"


def main() -> int:
    base = (sys.argv[1] if len(sys.argv) > 1 else "https://desk-shop.onrender.com").rstrip("/")
    if not base.startswith("https://"):
        sys.exit("URL must start with https://")
    rows, all_ok = [], True
    for path, what, ok in CHECKS:
        passed, detail = run_check(base, path, ok)
        all_ok &= passed
        rows.append(f"| `{path}` | {what} | {'up' if passed else '**DOWN**'} | {detail} |")
        print(f"{'UP  ' if passed else 'DOWN'} {path:8} {detail}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as f:
            f.write(f"### {base}: {'up' if all_ok else 'DOWN'}\n\n| Check | What | Result | Detail |\n"
                    "| --- | --- | --- | --- |\n" + "\n".join(rows) + "\n")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
