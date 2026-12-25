import contextlib
import csv
import io
import json
import os

import pytest

from t4d6 import cli, stayguard

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOTEL = os.path.join(ROOT, "data", "hotel_slice.csv")


@pytest.fixture(scope="module")
def model():
    return stayguard.StayGuardModel.from_csv(HOTEL)


@pytest.fixture(scope="module")
def rows():
    with open(HOTEL, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def row_to_booking(row, idx=0):
    return {
        "berth_ref": f"B-{idx}",
        "market_segment": row["market_segment"],
        "deposit_type": row["deposit_type"],
        "customer_type": row["customer_type"],
        "lead_time": float(row["lead_time"]),
        "total_of_special_requests": float(row["total_of_special_requests"]),
        "previous_cancellations": float(row["previous_cancellations"]),
        "adr_eur": float(row["adr"]),
        "stays_in_weekend_nights": int(float(row["stays_in_weekend_nights"])),
        "stays_in_week_nights": int(float(row["stays_in_week_nights"])),
    }


def test_trains_on_real_slice(model):
    assert model.n_rows == 30
    assert model.canceled_rows >= 0
    assert 0 < model.base_rate < 1


def test_predict_returns_expected_shape(model, rows):
    booking = row_to_booking(rows[0], 0)
    out = model.predict(booking)
    assert out["model"] == "STAYGUARD"
    assert out["currency"] == "EUR"
    assert 0.001 <= out["no_show_probability"] <= 0.999
    assert out["band"] in {"HIGH", "WATCH", "LOW"}
    assert len(out["top_drivers"]) <= 3
    assert out["value_at_risk_eur"] >= 0


def test_high_risk_booking_gets_reposition(model):
    risky = {
        "berth_ref": "B-RISK",
        "market_segment": "Online TA",
        "deposit_type": "No Deposit",
        "customer_type": "Transient",
        "lead_time": 120.0,
        "total_of_special_requests": 0.0,
        "previous_cancellations": 2.0,
        "adr_eur": 200.0,
        "stays_in_weekend_nights": 1,
        "stays_in_week_nights": 2,
    }
    out = model.predict(risky)
    assert out["no_show_probability"] >= 0.20
    assert out["band"] in {"HIGH", "WATCH"}
    assert "RECONFIRM" in out["action"] or "REPOSITION" in out["action"]


def test_rank_book_orders_by_value_at_risk(model, rows):
    bookings = [row_to_booking(r, i) for i, r in enumerate(rows[:5])]
    ranked = model.rank_book(bookings)
    assert len(ranked) == 5
    values = [r["value_at_risk_eur"] for r in ranked]
    assert values == sorted(values, reverse=True)
    assert ranked[0]["priority_rank"] == 1


def test_invalid_input_is_rejected(model, rows):
    good = row_to_booking(rows[0], 0)
    with pytest.raises(ValueError):
        model.predict(dict(good, deposit_type="Cash"))
    with pytest.raises(ValueError):
        model.predict(dict(good, lead_time=9999))
    with pytest.raises(ValueError):
        model.predict(dict(good, adr_eur=-5))
    missing = dict(good)
    missing.pop("market_segment")
    with pytest.raises(ValueError):
        model.predict(missing)
    with pytest.raises(ValueError):
        model.rank_book([])


def test_cli_returns_json(model, rows):
    booking = row_to_booking(rows[0], 0)
    import t4d6.cli as c
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = c.main(["stayguard", "--data", HOTEL, "--booking", json.dumps(booking)])
    assert code == 0
    out = json.loads(buf.getvalue())
    assert out["model"] == "STAYGUARD"


def test_fallback_and_rollback(model):
    fb = model.fallback("unit test")
    assert fb["status"] == "FALLBACK"
    rb = model.rollback()
    assert rb["status"] == "ROLLED_BACK"
    assert rb["to_version"] == stayguard.PREVIOUS_VERSION
    health = model.deploy_health()
    assert health["status"] == "OK"
