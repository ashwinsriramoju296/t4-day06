# Skill: Smoothed naive-Bayes no-show scoring

Source: local skill file in this repository.
Link: https://github.com/ashwinsriramoju296/t4-day06/blob/main/skills/stayguard_no_show_scoring.md

## What it does
Scores a booking for no-show risk using a smoothed naive-Bayes scorecard on
market segment, deposit type, customer type, lead time, special requests, and
prior cancellations. Returns a probability band (HIGH, WATCH, LOW), an action,
and the value at risk.

## When to use
- Hotels or berths with a no-show history.
- When you need a ranking signal for repositioning backup capacity.
- When a false positive loses a guest, so keep a human in the loop.

## Steps
1. Train on historical bookings with a cancellation flag.
2. Compute base no-show rate with smoothing.
3. For each feature bucket, compute smoothed rate and log-odds contribution.
4. Sum contributions plus base logit, then sigmoid.
5. Band: 0.35 and above HIGH, 0.20 to 0.35 WATCH, below 0.20 LOW.
6. Rank the booking book by value at risk.

## Limits
- Probability is a ranking signal, not calibrated.
- Retrain on the operator's own data before live use.
