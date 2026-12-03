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

If the time is tight, part 2 is cut first: the 403 check falls back to the signed-out redirect (see the demo plan), and the kill switch is shown on a slide instead of live.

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

Placeholder: @wagyboy fills in the steps (#34). From the demo plan: GitHub sign-in; switch both toggles ON/OFF in the admin console; the kill switch; the 403 from a non-admin account.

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
