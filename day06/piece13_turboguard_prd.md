# Piece 13 - TURBOGUARD (Kuwait, Aerospace)

## Product
TURBOGUARD: rotating-equipment condition guard for a Kuwait aviation operator.

## Client brief
Client: a Kuwait aviation operator with a fleet of jet engines and ground power units.
Today: engines fail without warning. Sensors stream data but no single triage number per engine per cycle exists.
Measure: share of degrading engines flagged at WATCH or above before unplanned downtime. Target 80 percent.

## Problem
Rotating equipment fails without warning. Operators have sensor streams but no single triage number per asset per cycle. A fault becomes an outage before anyone acts.

## User
Maintenance engineer at a Kuwait aviation facility. Needs one screen, one number, one threshold, one action per asset.

## Workflow
1. Train TURBOGUARD on a reference set of healthy cycles (NASA C-MAPSS slice here).
2. Feed a new sensor record (asset, cycle, s2..s14).
3. Get health score, band (HEALTHY/WATCH/CRITICAL), action, and top deviating sensors.
4. Rank a fleet snapshot to set inspection priority.
5. Roll back to the previous version if a deployment fails. Fall back to WATCH and log if the model is unavailable.

## Success metric
Mean time to detect a degrading asset drops. Measured by share of CRITICAL bands caught at WATCH or above before unplanned downtime. Target 80 percent.

## Dataset
NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008. Used as a proxy for rotating aircraft equipment sensor deviation. Retrain on the asset's own telemetry before live use.

## Pricing
KWD 2,800 setup; KWD 560 per month per engine family.

## GTM 3-step
1. Buyer: maintenance director at a Kuwait aviation operator.
2. First channel: LinkedIn outreach to Kuwait oil, gas, and aviation operations leaders.
3. First proof asset: a one-page condition-band report on a sample engine.

## FDC creative framing
A poster showing one engine, three sensor lines, and one red threshold band. Headline: "One number before the outage."

## Skill used
Sensor-deviation condition banding. Link: https://github.com/ashwinsriramoju296/t4-day06/blob/main/skills/turboguard_condition_banding.md

## Thinking skills
Observation, Systems, Constraint, Decision, Probabilistic.

## Key insight
A condition band is more useful than a prediction when the data cannot support a calibrated failure probability.

## Decision taken
Report a condition band, not a remaining-useful-life number. C-MAPSS is simulation data and the output must not be presented as a forecast.

## Risk killed
Risk: presenting a simulation-based score as a real failure forecast. How killed: PRD and code state "condition index from sensor deviation only"; tests check the note is present in output.

## MCPs and tools used
GitHub (repo create, commit), pytest, Python 3.12, Google Sheets, Notion, Linear, Jira, terminal.

## Licence
Code is original (MIT). Data source NASA C-MAPSS is public domain (NASA). No third-party code reused.
