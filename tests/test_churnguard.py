import contextlib
import csv
import io
import json
import os

import pytest

from t4d6 import churnguard, cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TELCO = os.path.join(ROOT, "data", "telco_slice.csv")


@pytest.fixture(scope="module")
def model():
    return churnguard.ChurnGuardModel.from_csv(TELCO)


@pytest.fixture(scope="module")
def rows():
    with open(TELCO, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def row_to_client(row):
    return {
        "Contract": row["Contract"],
        "InternetService": row["InternetService"],
        "TechSupport": row["TechSupport"],
        "OnlineSecurity": row["OnlineSecurity"],
        "PaperlessBilling": row["PaperlessBilling"],
        "tenure": float(row["tenure"]),
        "MonthlyCharges": float(row["MonthlyCharges"]),
    }


def test_trains_on_real_slice(model):
    assert model.n_rows == 30
    assert model.churn_rows >= 0
    assert 0 < model.base_rate < 1


def test_predict_returns_expected_shape(model, rows):
    client = row_to_client(rows[0])
    out = model.predict(client)
    assert out["model"] == "CHURNGUARD"
    assert out["currency"] == "BHD"
    assert 0.001 <= out["churn_probability"] <= 0.999
    assert out["band"] in {"HIGH", "WATCH", "LOW"}
    assert len(out["top_drivers"]) <= 3
    assert out["annual_value_at_risk_bhd"] >= 0


def test_high_risk_client_gets_win_back(model):
    risky = {
        "Contract": "Month-to-month",
        "InternetService": "Fiber optic",
        "TechSupport": "No",
        "OnlineSecurity": "No",
        "PaperlessBilling": "Yes",
        "tenure": 2.0,
        "MonthlyCharges": 90.0,
    }
    out = model.predict(risky)
    assert out["churn_probability"] >= 0.15
    assert out["band"] in {"HIGH", "WATCH"}
    assert "WIN_BACK" in out["action"]


def test_rank_book_orders_by_value_at_risk(model, rows):
    clients = [row_to_client(r) for r in rows[:5]]
    ranked = model.rank_book(clients)
    assert len(ranked) == 5
    values = [r["annual_value_at_risk_bhd"] for r in ranked]
    assert values == sorted(values, reverse=True)
    assert ranked[0]["priority_rank"] == 1


def test_invalid_input_is_rejected(model, rows):
    good = row_to_client(rows[0])
    with pytest.raises(ValueError):
        model.predict(dict(good, Contract="Weekly"))
    with pytest.raises(ValueError):
        model.predict(dict(good, tenure=-1))
    with pytest.raises(ValueError):
        model.predict(dict(good, MonthlyCharges=9999))
    missing = dict(good)
    missing.pop("TechSupport")
    with pytest.raises(ValueError):
        model.predict(missing)
    with pytest.raises(ValueError):
        model.rank_book([])


def test_cli_returns_json(model, rows):
    client = row_to_client(rows[0])
    import t4d6.cli as c
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = c.main(["churnguard", "--data", TELCO, "--client", json.dumps(client)])
    assert code == 0
    out = json.loads(buf.getvalue())
    assert out["model"] == "CHURNGUARD"


def test_fallback_and_rollback(model):
    fb = model.fallback("unit test")
    assert fb["status"] == "FALLBACK"
    rb = model.rollback()
    assert rb["status"] == "ROLLED_BACK"
    assert rb["to_version"] == churnguard.PREVIOUS_VERSION
    health = model.deploy_health()
    assert health["status"] == "OK"
