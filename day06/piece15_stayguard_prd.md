# Piece 15 - STAYGUARD (Monaco, Hotel)

## Product
STAYGUARD: booking no-show guard for a Monaco hotel group.

## Client brief
Client: a Monaco hotel group with high-value seasonal bookings.
Today: no-shows are found at arrival. Lead time and deposit type are known but no risk score exists.
Measure: value at risk recovered by repositioning backup capacity. Target 30 percent of flagged value.

## Problem
No-shows are found at arrival. Lead time, deposit type, and customer type are known, but no risk score ranks which bookings to reconfirm. Backup capacity sits unused while guests are turned away.

## User
Revenue manager at a Monaco hotel group. Needs a ranked reconfirmation list with a reason per booking.

## Workflow
1. Train STAYGUARD on the Hotel Booking Demand slice.
2. Score a booking (market segment, deposit type, customer type, lead time, special requests, prior cancellations, ADR, nights).
3. Get no-show probability, band (HIGH/WATCH/LOW), action, berth value, and value at risk.
4. Rank the booking book by value at risk.
5. Fall back to WATCH and log if the model is unavailable. Roll back if a deployment fails.

## Success metric
Value at risk recovered by repositioning backup capacity. Measured by value at risk covered by the top 20 percent of reconfirmations.

## Dataset
Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns. Public (CC BY 4.0). Used as a proxy for hotel booking no-shows. Retrain on the hotel's own booking data before live use.

## Pricing
EUR 2,300 setup; EUR 480 per month per property.

## GTM 3-step
1. Buyer: revenue manager at a Monaco hotel group.
2. First channel: direct outreach to Monaco and Riviera hospitality leaders.
3. First proof asset: a ranked no-show list on a 30-row sample with reasons.

## FDC creative framing
A poster showing a booking calendar, a risk column, and a repositioned room. Headline: "Reposition before the no-show."

## Skill used
Smoothed naive-Bayes no-show scoring. Link: https://github.com/ashwinsriramoju296/t4-day06/blob/main/skills/stayguard_no_show_scoring.md

## Thinking skills
Observation, Systems, Constraint, Decision, Probabilistic.

## Key insight
A no-show probability times booking value gives a clear repositioning priority.

## Decision taken
Use the hotel cancellation benchmark as a proxy and state it. Keep a human in the loop because a false positive loses a guest.

## Risk killed
Risk: a false positive loses a guest. How killed: HIGH band triggers reposition and reconfirm, not auto-cancel; tests check the action text.

## MCPs and tools used
GitHub (repo create, commit), pytest, Python 3.12, Google Sheets, Notion, Linear, Jira, terminal.

## Licence
Code is original (MIT). Data source Kaggle Hotel Booking Demand is CC BY 4.0 (Antonio, Almeida, Nunes). No third-party code reused.
