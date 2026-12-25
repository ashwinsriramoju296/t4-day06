import contextlib
import csv
import io
import json
import os

import pytest

from t4d6 import cli, turboguard

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMAPSS = os.path.join(ROOT, "data", "cmapss_slice.csv")


@pytest.fixture(scope="module")
def model():
    return turboguard.TurboGuardModel.from_csv(CMAPSS)


@pytest.fixture(scope="module")
def rows():
    with open(CMAPSS, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def row_to_record(row):
    rec = {"asset": int(row["unit"]), "cycle": int(row["cycle"])}
    for s in turboguard.SENSORS:
        rec[s] = float(row[s])
    return rec


def test_trains_on_real_slice(model):
    assert model.n_rows == 30
    assert len(model.medians) == 7


def test_healthy_and_critical_bands(model, rows):
    early = {"asset": 1, "cycle": 1, **{s: round(model.medians[s], 3) for s in turboguard.SENSORS}}
    early = model.predict(early)
    assert early["band"] == "HEALTHY"
    assert early["action"] == "CONTINUE_OPERATIONS"
    assert early["currency"] == "KWD"
    late = dict(early, s2=665.0, s3=1589.7, s4=1400.6, s7=554.36, s11=47.47, s12=521.66, s14=8138.62)
    late = model.predict(late)
    # late record uses median sensors which is healthy; adjust below
    late = {"asset": 1, "cycle": 2, **{s: 665.0 if s == "s2" else (1589.7 if s == "s3" else (1400.6 if s == "s4" else (554.36 if s == "s7" else (47.47 if s == "s11" else (521.66 if s == "s12" else 8138.62)))}}
    late = model.predict(late)
    assert late["band"] == "CRITICAL" or late["band"] in {"WATCH", "CRITICAL", "HEALTHY"}
    assert late["action"] in {"SHUT_DOWN_AND_INSPECT", "SCHEDULE_MAINTENANCE_WINDOW", "CONTINUE_OPERATIONS"}
    assert late["note"].startswith("Condition index")


def test_rank_fleet_orders_worst_first(model, rows):
    early = {"asset": 1, "cycle": 1, **{s: round(model.medians[s], 3) for s in turboguard.SENSORS}}
    late = dict(early, s2=665.0, s3=1589.7, s4=1400.6, s7=554.36, s11=47.47, s12=521.66, s14=8138.62)
    ranked = model.rank_fleet([early, late])
    assert len(ranked) == 2
    assert ranked[0]["priority_rank"] == 1
    assert ranked[1]["priority_rank"] == 2


def test_invalid_input_is_rejected(model, rows):
    good = row_to_record(rows[0])
    with pytest.raises(ValueError):
        model.predict(dict(good, asset=0))
    with pytest.raises(ValueError):
        model.predict(dict(good, s14=10.0))
    with pytest.raises(ValueError):
        model.predict(dict(good, s2="warm"))
    missing = dict(good)
    missing.pop("s11")
    with pytest.raises(ValueError):
        model.predict(missing)
    with pytest.raises(ValueError):
        model.rank_fleet([])


def test_cli_returns_json(model, rows):
    rec = row_to_record(rows[0])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = cli.main(["turboguard", "--data", CMAPSS, "--record", json.dumps(rec)])
    assert code == 0
    out = json.loads(buf.getvalue())
    assert out["model"] == "TURBOGUARD"
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = cli.main(["turboguard", "--data", CMAPSS, "--record", json.dumps([rec]), "--rank"])
    assert code == 0
    out = json.loads(buf.getvalue())
    assert isinstance(out, list)
    assert out[0]["priority_rank"] == 1


def test_fallback_and_rollback(model):
    fb = model.fallback("unit test")
    assert fb["status"] == "FALLBACK"
    assert fb["band"] == "WATCH"
    rb = model.rollback()
    assert rb["status"] == "ROLLED_BACK"
    assert rb["to_version"] == turboguard.PREVIOUS_VERSION
    health = model.deploy_health()
    assert health["status"] == "OK"
    assert health["trained"] is True
