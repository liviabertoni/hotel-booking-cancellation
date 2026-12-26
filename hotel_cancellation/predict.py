"""Score bookings and recommend which guests to contact.

Usage: python -m hotel_cancellation.predict input.csv output.csv --scenario base
The input needs the columns in config.FEATURES plus `booking_value`.
"""

import argparse

import joblib
import pandas as pd

from hotel_cancellation import config
from hotel_cancellation.decision import SCENARIOS, net_value, risk_cutoff
from hotel_cancellation.modeling import predict_risk


def recommend(model, bookings: pd.DataFrame, scenario_name: str = "base") -> pd.DataFrame:
    """Add risk, cutoff, expected net value and recommendation to each booking."""
    scenario = SCENARIOS[scenario_name]
    result = bookings.copy()
    result["cancellation_risk"] = predict_risk(model, bookings)
    result["risk_cutoff"] = risk_cutoff(bookings["booking_value"], scenario)
    result["expected_net_value"] = net_value(
        result["cancellation_risk"], bookings["booking_value"], scenario
    )
    result["contact"] = result["expected_net_value"] > 0
    return result.sort_values("expected_net_value", ascending=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recommend which guests to contact.")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--scenario", choices=SCENARIOS, default="base")
    args = parser.parse_args()

    bookings = pd.read_csv(args.input, dtype={"agent": str})
    result = recommend(joblib.load(config.MODEL_FILE), bookings, args.scenario)
    result.to_csv(args.output, index=False)
    print(f"{result['contact'].sum():,} of {len(result):,} guests to contact")


if __name__ == "__main__":
    main()
