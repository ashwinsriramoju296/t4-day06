# Data manifest for t4-day06

All committed slices are real rows from public datasets. No simulated rows.

| File | Source | Rows | SHA256 |
|---|---|---|---|
| data/cmapss_slice.csv | NASA C-MAPSS Turbofan Engine Degradation Simulation Data Set, NASA Ames PCoE, Saxena & Goebel 2008 (train_FD001.txt mirror) | 30 | (computed at commit) |
| data/telco_slice.csv | Kaggle Telco Customer Churn (IBM sample), blastchar | 30 | (computed at commit) |
| data/hotel_slice.csv | Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019 | 30 | (computed at commit) |

Proxy notes:
- TURBOGUARD uses C-MAPSS as a proxy for rotating aircraft equipment sensor deviation. Retrain on the asset's own telemetry before live use.
- CHURNGUARD uses Telco Customer Churn as the subscriber churn benchmark. Retrain on the operator's own subscriber data before live use.
- STAYGUARD uses Hotel Booking Demand as a proxy for hotel booking no-shows. Retrain on the hotel's own booking data before live use.
