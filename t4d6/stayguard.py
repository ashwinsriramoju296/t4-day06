"""STAYGUARD forward-deployment proof: booking no-show guard.

Client: Monaco hotel group. Industry: Hotel. Country: Monaco.
Dataset: Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, Data in Brief 2019,
119,390 rows, 32 columns.
Model: smoothed naive-Bayes additive log-odds scorecard for no-show risk.
Output: a ranking signal, not a calibrated production probability.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass, field

DATASET_NAME = (
    "Kaggle Hotel Booking Demand, Antonio, Almeida, Nunes, "
    "Data in Brief 2019, 119,390 rows, 32 columns"
)
CURRENCY = "EUR"
VERSION = "1.0.0"
PREVIOUS_VERSION = "0.9.0"

CATEGORICAL_ALLOWED = {
    "market_segment": {
        "Online TA", "Offline TA/TO", "Groups", "Direct", "Corporate",
        "Complementary", "Aviation", "Undefined",
    },
    "deposit_type": {"No Deposit", "Non Refund", "Refundable"},
    "customer_type": {"Transient", "Transient-Party", "Contract", "Group"},
}
NUMERIC_RANGES = {
    "lead_time": (0, 1000),
    "total_of_special_requests": (0, 10),
    "previous_cancellations": (0, 50),
}
LEAD_BANDS = ((7, "0-7"), (30, "8-30"), (90, "31-90"), (180, "91-180"), (10**9, "181+"))
HIGH_BAND = 0.35
WATCH_BAND = 0.20
ALPHA = 1.0


def lead_band(days: float) -> str:
    for upper, label in LEAD_BANDS:
        if days <= upper:
            return label
    return "181+"


def _logit(p: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-x)
        return 1 / (1 + z)
    z = math.exp(x)
    return z / (1 + z)


def validate_booking(booking: dict) -> dict:
    if not isinstance(booking, dict):
        raise ValueError("booking must be a JSON object")
    required = list(CATEGORICAL_ALLOWED) + list(NUMERIC_RANGES) + [
        "berth_ref", "adr_eur", "stays_in_weekend_nights", "stays_in_week_nights",
    ]
    missing = [k for k in required if k not in booking]
    if missing:
        raise ValueError("missing required field(s): " + ", ".join(sorted(missing)))
    ref = booking["berth_ref"]
    if not isinstance(ref, str) or not ref.strip():
        raise ValueError("berth_ref must be a non-empty string")
    clean = {"berth_ref": ref.strip()}
    for name, allowed in CATEGORICAL_ALLOWED.items():
        if booking[name] not in allowed:
            raise ValueError(f"invalid {name}={booking[name]!r}; allowed: {', '.join(sorted(allowed))}")
        clean[name] = booking[name]
    for name, (low, high) in NUMERIC_RANGES.items():
        value = booking[name]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value:
            raise ValueError(f"{name} must be a number")
        if value < low or value > high:
            raise ValueError(f"{name} must be between {low} and {high}")
        clean[name] = float(value)
    adr = booking["adr_eur"]
    if isinstance(adr, bool) or not isinstance(adr, (int, float)) or adr < 0 or adr > 5000:
        raise ValueError("adr_eur must be a number between 0 and 5000")
    clean["adr_eur"] = float(adr)
    for name in ("stays_in_weekend_nights", "stays_in_week_nights"):
        value = booking[name]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0 or value > 60:
            raise ValueError(f"{name} must be an integer between 0 and 60")
        clean[name] = value
    return clean


def _buckets(clean: dict) -> dict:
    out = {name: clean[name] for name in CATEGORICAL_ALLOWED}
    out["lead_band"] = lead_band(clean["lead_time"])
    out["special_requests_band"] = "0" if clean["total_of_special_requests"] == 0 else "1+"
    out["previous_cancellations_band"] = "0" if clean["previous_cancellations"] == 0 else "1+"
    return out


@dataclass
class StayGuardModel:
    alpha: float = ALPHA
    n_rows: int = 0
    canceled_rows: int = 0
    base_rate: float = 0.0
    tables: dict = field(default_factory=dict)
    version: str = VERSION

    def train(self, rows: list[dict]) -> "StayGuardModel":
        if not rows:
            raise ValueError("cannot train on zero rows")
        required = list(CATEGORICAL_ALLOWED) + list(NUMERIC_RANGES) + ["is_canceled"]
        missing = [c for c in required if c not in rows[0]]
        if missing:
            raise ValueError("dataset missing column(s): " + ", ".join(missing))
        tables = {}
        canceled = 0
        for row in rows:
            label = str(row["is_canceled"]).strip() == "1"
            canceled += int(label)
            clean = {
                "market_segment": row["market_segment"],
                "deposit_type": row["deposit_type"],
                "customer_type": row["customer_type"],
                "lead_time": float(row["lead_time"]),
                "total_of_special_requests": float(row["total_of_special_requests"]),
                "previous_cancellations": float(row["previous_cancellations"]),
            }
            for name, bucket in _buckets(clean).items():
                cell = tables.setdefault(name, {}).setdefault(bucket, [0, 0])
                cell[0] += 1
                cell[1] += int(label)
        self.n_rows = len(rows)
        self.canceled_rows = canceled
        self.base_rate = (canceled + self.alpha) / (len(rows) + 2 * self.alpha)
        self.tables = tables
        return self

    @classmethod
    def from_csv(cls, path: str, limit: int | None = None) -> "StayGuardModel":
        with open(path, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        if limit is not None:
            rows = rows[:limit]
        return cls().train(rows)

    def predict(self, booking: dict) -> dict:
        if self.n_rows == 0:
            raise ValueError("model is not trained")
        clean = validate_booking(booking)
        base_logit = _logit(self.base_rate)
        score = base_logit
        drivers = []
        for name, bucket in _buckets(clean).items():
            cell = self.tables.get(name, {}).get(bucket)
            if cell is None:
                continue
            rate = (cell[1] + self.alpha) / (cell[0] + 2 * self.alpha)
            contribution = _logit(rate) - base_logit
            score += contribution
            drivers.append({"field": name, "bucket": bucket, "log_odds_contribution": round(contribution, 4)})
        probability = round(min(max(_sigmoid(score), 0.001), 0.999), 4)
        if probability >= HIGH_BAND:
            band = "HIGH"
            action = "REPOSITION_BACKUP_VESSEL_AND_RECONFIRM"
        elif probability >= WATCH_BAND:
            band = "WATCH"
            action = "SEND_RECONFIRMATION_WITH_DEADLINE"
        else:
            band = "LOW"
            action = "CONFIRM_AS_BOOKED"
        nights = clean["stays_in_weekend_nights"] + clean["stays_in_week_nights"]
        berth_value = round(clean["adr_eur"] * nights, 2)
        drivers.sort(key=lambda d: d["log_odds_contribution"], reverse=True)
        return {
            "model": "STAYGUARD",
            "version": self.version,
            "currency": CURRENCY,
            "berth_ref": clean["berth_ref"],
            "no_show_probability": probability,
            "band": band,
            "action": action,
            "berth_value_eur": berth_value,
            "value_at_risk_eur": round(probability * berth_value, 2),
            "top_drivers": drivers[:3],
            "dataset": DATASET_NAME,
            "rows_used": self.n_rows,
            "base_no_show_rate": round(self.canceled_rows / self.n_rows, 4),
            "note": "Ranking signal, not a calibrated production probability.",
        }

    def rank_book(self, bookings: list[dict]) -> list[dict]:
        if not bookings:
            raise ValueError("booking book is empty")
        scored = [self.predict(b) for b in bookings]
        scored.sort(key=lambda x: x["value_at_risk_eur"], reverse=True)
        for index, item in enumerate(scored, start=1):
            item["priority_rank"] = index
        return scored

    def fallback(self, reason: str = "model_unavailable") -> dict:
        return {
            "model": "STAYGUARD",
            "version": self.version,
            "status": "FALLBACK",
            "currency": CURRENCY,
            "band": "WATCH",
            "action": "DEFER_AND_LOG",
            "reason": reason,
            "note": "Conservative fallback: hold the last score and log for review.",
        }

    def rollback(self) -> dict:
        return {
            "model": "STAYGUARD",
            "from_version": self.version,
            "to_version": PREVIOUS_VERSION,
            "status": "ROLLED_BACK",
            "note": "Reverted to previous deployed version; new version retained for review.",
        }

    def deploy_health(self) -> dict:
        trained = self.n_rows > 0
        return {
            "model": "STAYGUARD",
            "version": self.version,
            "trained": trained,
            "rows_used": self.n_rows,
            "status": "OK" if trained else "NOT_TRAINED",
        }
