# Skill: Smoothed naive-Bayes churn scoring

Source: local skill file in this repository.
Link: https://github.com/ashwinsriramoju296/t4-day06/blob/main/skills/churnguard_churn_scoring.md

## What it does
Scores a subscriber for churn risk using a smoothed naive-Bayes scorecard on
categorical drivers plus tenure. Returns a probability band (HIGH, WATCH, LOW),
a win-back action, and the annual value at risk.

## When to use
- Subscription businesses with a churn history column.
- When you need a ranking signal, not a calibrated production probability.
- When win-back budget must target annual value at risk.

## Steps
1. Train on historical rows with churn labels.
2. Compute base churn rate with smoothing.
3. For each feature bucket, compute smoothed churn rate and log-odds contribution.
4. Sum contributions plus base logit, then sigmoid.
5. Band: 0.35 and above HIGH, 0.15 to 0.35 WATCH, below 0.15 LOW.
6. Rank the client book by annual value at risk.

## Limits
- Probability is a ranking signal, not calibrated.
- Retrain on the operator's own data before live use.
