"""Compare the candidates on validation, then test and save the chosen model."""

import json

import joblib
import numpy as np
import pandas as pd

from hotel_cancellation import config
from hotel_cancellation.dataset import load_processed, time_split
from hotel_cancellation.decision import (
    SCENARIOS,
    bootstrap_net_value,
    policy_summary,
    should_contact,
)
from hotel_cancellation.modeling import (
    baseline,
    lightgbm,
    logistic_regression,
    predict_risk,
    score,
)

CANDIDATES = {
    "Historical rate": baseline,
    "Logistic regression": logistic_regression,
    "LightGBM": lightgbm,
}


def compare_candidates(train: pd.DataFrame, validation: pd.DataFrame) -> pd.DataFrame:
    """Fit every candidate on the past and score it on the validation period."""
    rows = {}
    for name, build in CANDIDATES.items():
        model = build().fit(train, train[config.TARGET])
        rows[name] = score(validation[config.TARGET], predict_risk(model, validation))
    return pd.DataFrame(rows).T


def compare_policies(bookings: pd.DataFrame, risk: np.ndarray) -> pd.DataFrame:
    """Simulated net value of each contact policy, in each scenario."""
    rows = []
    for name, scenario in SCENARIOS.items():
        policies = {
            "Contact everyone": np.ones(len(bookings), dtype=bool),
            "Model, 50% cutoff": risk > 0.5,
            "Model, cost-based cutoff": should_contact(risk, bookings["booking_value"], scenario),
        }
        for policy, contact in policies.items():
            contact = np.asarray(contact)
            summary = policy_summary(
                contact, bookings[config.TARGET], bookings["booking_value"], scenario
            )
            low, high = bootstrap_net_value(contact, bookings, scenario)
            rows.append({"scenario": name, "policy": policy, **summary, "low": low, "high": high})
    return pd.DataFrame(rows)


def main() -> None:
    bookings = load_processed()
    results = {}

    train, validation = time_split(bookings, config.VALIDATION_START, config.TEST_START)
    results["validation"] = {
        "train_size": len(train),
        "size": len(validation),
        "models": compare_candidates(train, validation).to_dict("index"),
    }

    train, test = time_split(bookings, config.TEST_START)
    model = lightgbm().fit(train, train[config.TARGET])
    risk = predict_risk(model, test)
    results["test"] = {
        "train_size": len(train),
        "size": len(test),
        "model": score(test[config.TARGET], risk),
        "policies": compare_policies(test, risk).to_dict("records"),
    }

    config.MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, config.MODEL_FILE)
    config.METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.METRICS_FILE.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    print(json.dumps(results["test"]["model"], indent=2))


if __name__ == "__main__":
    main()
