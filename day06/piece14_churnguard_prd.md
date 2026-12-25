# Piece 14 - CHURNGUARD (Bahrain, Telecommunication)

## Product
CHURNGUARD: subscriber churn guard for a Bahrain telecom operator.

## Client brief
Client: a Bahrain telecom operator with 7,000-plus subscribers.
Today: churn is found after the customer leaves. Monthly charges and contract type are known but no risk score exists.
Measure: share of at-risk annual value saved by win-back outreach. Target 25 percent of flagged value.

## Problem
Subscribers leave without warning. Contract type, tenure, and service mix are known, but no risk score ranks who to call first. Win-back budget is spent on low-value accounts.

## User
Retention manager at a Bahrain telecom operator. Needs a ranked call list with a reason per subscriber.

## Workflow
1. Train CHURNGUARD on the Telco churn slice.
2. Score a subscriber record (contract, internet, support, security, billing, tenure, charges).
3. Get churn probability, band (HIGH/WATCH/LOW), action, annual value, and value at risk.
4. Rank the subscriber book by annual value at risk.
5. Fall back to WATCH and log if the model is unavailable. Roll back if a deployment fails.

## Success metric
Win-back outreach targets high-value at-risk subscribers first. Measured by annual value at risk covered by the top 20 percent of calls.

## Dataset
Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns. Public sample. Retrain on the operator's own subscriber data before live use.

## Pricing
BHD 2,100 setup; BHD 420 per month per 10,000 subscribers.

## GTM 3-step
1. Buyer: head of retention at a Bahrain telecom operator.
2. First channel: direct outreach to Bahrain and Gulf telecom operations leaders.
3. First proof asset: a ranked at-risk list on a 30-row sample with reasons.

## FDC creative framing
A poster showing a subscriber list, a red flag column, and a value-at-risk total. Headline: "Call the ones worth saving."

## Skill used
Smoothed naive-Bayes churn scoring. Link: https://github.com/ashwinsriramoju296/t4-day06/blob/main/skills/churnguard_churn_scoring.md

## Thinking skills
Observation, Systems, Constraint, Decision, Probabilistic.

## Key insight
A churn probability times annual value gives a clear win-back priority.

## Decision taken
Use the telco churn benchmark as a proxy and state it. Rank by annual value at risk, not by probability alone.

## Risk killed
Risk: spending win-back budget on low-value clients. How killed: ranking by annual value at risk puts high-value accounts first; tests check the sort order.

## MCPs and tools used
GitHub (repo create, commit), pytest, Python 3.12, Google Sheets, Notion, Linear, Jira, terminal.

## Licence
Code is original (MIT). Data source Kaggle Telco Customer Churn (IBM sample) is public. No third-party code reused.
