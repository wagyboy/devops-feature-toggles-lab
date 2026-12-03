# Final demo script — 2026-12-15

Owner: @cuhsuan (PM) · Reviewer: @Liyun0011 · Issue: #27 · Plan: [demo-plan.md](demo-plan.md)

This is the speaker outline for the term-project demo: who speaks, the key points, and how much of the time each part gets. The total time limit is not confirmed yet, so the time is given as a share; the table below converts it once the limit is known.

## Time split

| # | Part | Speaker | Share | 10 min | 15 min | 20 min |
|---|---|---|---|---|---|---|
| 1 | Goal and hypotheses | 陳昱瑄 (PM) | 20% | 2:00 | 3:00 | 4:00 |
| 2 | Live demo | 陳致安 (Developer) | 35% | 3:30 | 5:15 | 7:00 |
| 3 | Results | 劉芳瑜 (QA) | 30% | 3:00 | 4:30 | 6:00 |
| 4 | Lessons and next steps | 陳昱瑄 (PM) | 10% | 1:00 | 1:30 | 2:00 |
| | Buffer for hand-overs and questions | All | 5% | 0:30 | 0:45 | 1:00 |

If the time is tight, part 2 is cut first: the 403 check falls back to the signed-out redirect (see the demo plan), and the rest is cut as listed in the fallbacks of part 2.

At 10 minutes, part 3 has only 3:00: show both hypotheses in one combined results table instead of one slide each, and move the data-filter explanation to a backup slide.

## Part 1 — Goal and hypotheses (陳昱瑄)

**Slide 1: Title** — Desk Shop: testing two features with feature toggles. Team and roles: 陳昱瑄 PM, 陳致安 Developer, 劉芳瑜 QA.

**Slide 2: The goal**
- A Flask online shop with two new features, both hidden behind feature toggles.
- Each signed-in user gets a stable 50/50 bucket per toggle, so we can compare ON and OFF.
- We decide from data, not opinion, whether to keep each feature.

**Slide 3: Two hypotheses** (written by 劉芳瑜)

| | Change | Success metric | Guardrail |
|---|---|---|---|
| H1 `quick_buy` | "Buy now" button on the product list | Visit conversion (visits with a purchase ÷ visits) | Total purchases must not drop; product-page purchases must not drop by more than 20% |
| H2 `stock_badge` | "Only N left" badge on low-stock items | Click-through on low-stock items (clicks ÷ impressions, items with stock ≤ 5) | Visit conversion and total purchases must not drop |

Say: the decision rules and the 11/25–12/08 data window were fixed before any data came in.

**Hand-over line:** "陳致安 will now show how the toggles work on the live site."

## Part 2 — Live demo (陳致安)

Owner: @wagyboy (#34). Two browser windows side by side on the projector:

- **Window A (admin):** the presenter's normal window, signed in to Desk Shop as admin, with two tabs: **Flags** (`/admin/`) and **Shop** (`/`).
- **Window B (customer):** a private window. Before the demo, sign in to github.com there with the non-admin account, but do **not** open Desk Shop yet, so the sign-in can be shown live without typing a password.

Times are for the 15-minute slot (5:15 in total). At 10 minutes (3:30), skip steps 3 and 4 (3:00 in total): before step 5, show the step 3 screenshot from the backup slide, so the audience has seen the features ON before the kill switch turns them off.

| # | Time | Do | The audience sees | Say |
|---|---|---|---|---|
| 1 | 0:45 | Window B: open `https://desk-shop.onrender.com/` (the home page, not `/admin/`: after sign-in the app returns to the page you asked for), then press **Sign in with GitHub** | Signed out, the shop sends you to the sign-in page; after GitHub sign-in the shop list appears | "Every page is behind GitHub sign-in. Each user gets a stable 50/50 bucket per toggle, so the same person always sees the same variant." |
| 2 | 0:45 | Window B: open `/admin/` again | **403 Forbidden** | "This account is a customer. Only the three admin accounts can open the console; the role comes from server config, not from anything the browser sends." |
| 3 | 1:30 | Window A, Flags tab: show the **You get** column, e.g. `off (bucket 73 >= 50)`. Set both rows to rollout **100**, press **Save** on each, switch to the Shop tab and reload | Shop: **Buy now** buttons on the list and **Only 2 left** to **Only 5 left** badges on the four low-stock items | "Changes apply on the next request, with no redeploy. Rollout 100 puts everyone in the ON group." |
| 4 | 0:45 | Flags tab: both rows rollout **0**, **Save**, reload the Shop tab | No Buy now buttons, no badges | "Rollout 0 is everyone in the control group: the same page as before the experiment." |
| 5 | 1:00 | Flags tab: `quick_buy` rollout **100** and **untick enabled**, **Save**. Reload the Shop tab in window A, then the list in window B | State `KILLED, 100% on`; **You get** `off (killed)`; no Buy now in either window | "This is the kill switch. Disabled beats every other rule, even rollout 100, so one click turns a broken feature off for every user at once." |
| 6 | 0:30 | Flags tab: press **Reset** on both rows, then scroll to the **Audit log** | State back to `enabled, 50% on`, no override; every change listed with who and when (UTC) | "Reset goes back to the reviewed defaults in `flags.json`, the setting of the data window. Every switch is in the audit log, so a result can be traced to who changed what." |

**If something goes wrong**

| Problem | Fallback |
|---|---|
| Site asleep or slow (first load about a minute) | It was opened 2 minutes before; if still down, use the backup slides with the ON/OFF screenshots |
| GitHub sign-in fails in window B | Show the signed-out redirect to `/login` (step 1 up to the sign-in page), then point to `test_customer_cannot_open_admin`, which checks the 403 on every push |
| A switch does not show on the Shop tab | Reload once (pages are sent with `Cache-Control: no-store`); check the State column says what you saved |
| Time is short | 15-minute slot: skip step 4; the kill switch (step 5) shows the same thing more clearly. 10-minute slot: skip steps 3 and 4 and show the step 3 screenshot before step 5 |

**Prepared by 12/13 (rehearsal):** the non-admin GitHub account, signed in on github.com in the private window. Its login is on the projector, so it is a team test account, never one of the pilot participants; backup screenshots of steps 2, 3, 5 and 6. Demo events after 12/08 are outside the data window, so they do not change the results.

**Hand-over line:** "劉芳瑜 will show what the pilot data says."

## Part 3 — Results (劉芳瑜)

Placeholder: @Liyun0011 fills in after the 12/09 analysis (#30): rates and 95% intervals for the data window, and what the decision rule says.

**Hand-over line:** "To finish, what we learned."

## Part 4 — Lessons and next steps (陳昱瑄)

**Slide 4: What we learned**
- **Sample size decides what an experiment can prove.** A +20% lift with non-overlapping intervals needs far more visits than a class pilot can bring, so we ran it as a pilot and report the result as observed.
- **Reviews caught real problems before they hit the data.** A smoke test that would have changed the rollout during the data window, a demo step that could not work as written, and admin events that would have been counted in the analysis.
- **Fix the rules before the data arrives.** The data window, the UTC conversion and the admin filter were written down in advance, so the analysis could not be tuned afterwards.

**Slide 5: Next steps**
- Both flags expire today (12/15). The flag owner (劉芳瑜) decides: run a larger test, or turn the flag off and remove it, so it does not become flag debt.
- The Render database expires around 12/17; the data is archived (#33).

**Closing line:** "Thank you. We are happy to take questions."

## Before the rehearsal (12/13)

- [ ] Total time limit confirmed; the minutes in the table above are filled in
- [ ] Parts 2 and 3 filled in by their speakers
- [ ] Slides built from this outline, with backup screenshots of the ON/OFF states and the metrics
- [ ] One full run with a timer; note which part runs over
