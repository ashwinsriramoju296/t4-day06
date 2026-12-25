# Skill: Sensor-deviation condition banding

Source: local skill file in this repository.
Link: https://github.com/ashwinsriramoju296/t4-day06/blob/main/skills/turboguard_condition_banding.md

## What it does
Turns a set of sensor readings into one condition band (HEALTHY, WATCH, CRITICAL)
using a reference median and median absolute deviation (MAD). No machine learning
training beyond the reference statistics. Output is a condition index, not a
remaining-useful-life prediction.

## When to use
- Rotating equipment fleets (pumps, compressors, turbofans) with 5 to 10 sensors.
- When you need a deterministic, explainable triage number per asset per cycle.
- When you cannot claim a calibrated failure probability.

## Steps
1. Collect a reference set of healthy-cycle rows.
2. Compute median and MAD per sensor.
3. For a new record, compute per-sensor deviation z = |value - median| / max(MAD, 0.1).
4. Take the mean of the two largest z values as the health score.
5. Band the score: below 2.5 HEALTHY, 2.5 to 5.0 WATCH, 5.0 and above CRITICAL.
6. List the top three deviating sensors as the explanation.

## Limits
- Not a remaining-useful-life claim.
- Reference set must represent healthy operation.
- Retrain when the asset or operating regime changes.
