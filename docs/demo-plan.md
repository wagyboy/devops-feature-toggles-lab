# Final demo plan — 2026-12-15

Owner: @cuhsuan (PM) · Reviewers: @wagyboy (#16), @Liyun0011 (#26) · Issues: #16, #26

The term-project demo shows how we tested two business hypotheses on Desk Shop with feature toggles, and what the pilot data says. This page fixes the data window in advance and says who presents what.

## Timeline (fixed in advance)

| Date | Milestone | Owner |
|---|---|---|
| 11/25 – 12/08 | Pilot data collection (fixed 14-day window, no early stop) | @Liyun0011 monitors `/admin/metrics`; @cuhsuan follows up with participants; @wagyboy keeps the site and CI healthy |
| 12/01 (done 12/03) | Midpoint check: no visits since 12/01, about 3 visits per variant. Reminders to all 5 participants on 12/03–12/04, follow-up on 12/06 (#25) | @cuhsuan, @Liyun0011 |
| 12/07 trial, 12/09 final | Export the database before the Render free database expires around 12/17 (#33) | @wagyboy |
| 12/09 | Stop the experiment; filter `events.csv` to the data window and drop admin rows (see below); compute rates and 95% intervals; apply the decision rule; archive `events.csv` and `summary.csv` on the team drive | @Liyun0011 |
| 12/10 – 12/14 | Prepare slides, results and the live demo | All |
| **12/13 (Sun) evening** | **Full rehearsal**, including the live demo and the 403 check | All |
| 12/15 | Final presentation and demo; flag expiry for `quick_buy` and `stock_badge` | All; flag owner @Liyun0011 |

## Data window for the analysis

The database also holds test records from 11/16 and 11/19, and `summary.csv` adds up all records. The 12/09 analysis therefore uses `events.csv` filtered by `ts`, which is stored in UTC, and drops every row where `is_admin = true` (column added in #31). `events.csv` also exports the events of the three of us, which `summary.csv` and `/admin/metrics` already exclude, so without this filter the 12/09 numbers would not match `/admin/metrics`.

| | Taiwan time (UTC+8) | `ts` in UTC |
|---|---|---|
| Start | 2026-11-25 00:00 | 2026-11-24 16:00:00 |
| End | 2026-12-08 23:59:59 | 2026-12-08 15:59:59 |

## Who presents what

| # | Part | Presenter | What to show |
|---|---|---|---|
| 1 | Goal and hypotheses | 陳昱瑄 (PM) | Project goal, the two toggles, H1 and H2 with their success metrics and guardrails |
| 2 | Live demo | 陳致安 (Developer) | GitHub sign-in; switch `quick_buy` and `stock_badge` ON/OFF in the admin console; the kill switch; in a second (private) browser window signed in with a non-admin GitHub account, opening `/admin` returns 403. Fallback: show the signed-out redirect to `/login` and point to `test_customer_cannot_open_admin` |
| 3 | Results | 劉芳瑜 (QA) | Rates and 95% intervals for the data window (above), and what the decision rule says |
| 4 | Lessons and next steps | 陳昱瑄 (PM) | What we learned about running the experiment; what happens to each flag after its expiry |

## Participants

Pilot with non-team users: 5 invited by the PM via Instagram, plus a few friends invited by @wagyboy (each of us reminds only the people we invited). The final count is reported on 12/09. They sign in with their own GitHub account and are not given the admin role, so their visits are counted. With this sample the 95% intervals are expected to overlap; the result is reported as observed, following the Task 3 decision rule (no forced rollout decision).

## Demo-day checklist

- [ ] Open https://desk-shop.onrender.com about 2 minutes before presenting (the Render service sleeps when idle; the first load takes about a minute)
- [ ] Presenter laptop signed in as admin
- [ ] Second (private) browser window signed in with a non-admin GitHub account, for the 403 demo
- [ ] After live switching, set both toggles back to the data-window setting: `quick_buy` and `stock_badge` both enabled, rollout 50
- [ ] Backup slides with ON/OFF screenshots and the metrics, in case the site is down
- [x] Rehearsal date agreed in the team chat: 12/13 (Sun) evening

## Risks

| Risk | Mitigation |
|---|---|
| Sample too small to show a difference | Present it as a pilot; show observed numbers and intervals, not a verdict |
| Few visits after the midpoint | Reminders on 12/03–12/04 and 12/06 (#25); report the final count as it is |
| Test records outside the data window, or admin events, are counted | Analyse `events.csv` filtered to the data window with `is_admin = true` rows dropped, not the all-time `summary.csv` |
| Site is asleep or down during the demo | Warm it up beforehand; fall back to backup slides |
| Live switching leaves a toggle in the wrong state | Checklist item above; the flag owner confirms after the demo |
| A dependency upgrade during the data window changes the product mid-experiment | Merge Dependabot PRs only after 12/08; if a security fix cannot wait, note the date it went in so the analysis can account for it |
| The Render database expires around 12/17 | Database export (#33, trial 12/07, final 12/09); archive `events.csv` and `summary.csv` on 12/09 |
