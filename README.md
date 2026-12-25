# t4-day06: Track 4 Day 6 (2026-12-25) (AI-First Forward Deploy Manager)

Three forward-deployment proofs for three industries and three countries.
No industry plus country combination repeats an earlier piece.

| Piece | Product | Industry | Country | Dataset | Prototype |
|---|---|---|---|---|---|
| 13 | TURBOGUARD | Aerospace | Kuwait | NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008 | `t4d6/turboguard.py` |
| 14 | CHURNGUARD | Telecommunication | Bahrain | Kaggle Telco Customer Churn (IBM sample), 7,043 rows, 21 columns | `t4d6/churnguard.py` |
| 15 | STAYGUARD | Hotel | Monaco | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019, 119,390 rows, 32 columns | `t4d6/stayguard.py` |

## What is real and what is not
- All files in `data/` are real rows from the named public datasets (see `data/MANIFEST.md`). No simulated rows are committed.
- TURBOGUARD uses C-MAPSS as a proxy for rotating aircraft equipment sensor deviation. It reports a condition index, not a remaining-useful-life prediction.
- CHURNGUARD and STAYGUARD models are smoothed naive-Bayes scorecards. Their probabilities are ranking signals, not calibrated production probabilities.
- All prices are proposed list prices for these proofs, not observed market prices.
- No client names, no client data, no invented links.

## Layout
```
t4d6/      Python package: turboguard, churnguard, stayguard, cli
tests/     pytest suite
data/      real dataset slices plus MANIFEST.md
scripts/   (none shipped; data slices are committed)
day06/     one PRD per piece
skills/    one named skill file per piece
deploy/    deployment logs
```

## Run
```
cd t4-day06
python3 -m pytest -q
python3 -m t4d6.cli turboguard --data data/cmapss_slice.csv --record '{"asset":1,"cycle":1,"s2":641.82,"s3":1589.7,"s4":1400.6,"s7":554.36,"s11":47.47,"s12":521.66,"s14":8138.62}'
python3 -m t4d6.cli churnguard --data data/telco_slice.csv --client '{"Contract":"Month-to-month","InternetService":"Fiber optic","TechSupport":"No","OnlineSecurity":"No","PaperlessBilling":"Yes","tenure":2,"MonthlyCharges":90}'
python3 -m t4d6.cli stayguard --data data/hotel_slice.csv --booking '{"berth_ref":"B-0","market_segment":"Online TA","deposit_type":"No Deposit","customer_type":"Transient","lead_time":120,"total_of_special_requests":0,"previous_cancellations":2,"adr_eur":200,"stays_in_weekend_nights":1,"stays_in_week_nights":2}'
```

Python 3.12, standard library only. pytest needed to run tests.

## Test result (real output, run 2026-12-25)
```
$ python3 -m pytest -q
20 passed in 0.10s
```

## Deployment
Live or hosted deployment was blocked in this environment. Each proof ships a simulated run with its deployment log under `deploy/`. Each log records the steps, real output, and one `BLOCKED-TOOL` line for the hosting step.

## Licence
Code is original, MIT. Data sources: NASA C-MAPSS (public domain), Kaggle Telco Customer Churn (IBM sample, public), Kaggle Hotel Booking Demand (CC BY 4.0). No third-party code reused. MIT, Apache, and BSD only; no GPL, LGPL, or AGPL code.
