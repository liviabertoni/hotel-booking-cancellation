"""Create the list of guests to contact, using the test bookings as an example."""

import joblib

from hotel_cancellation import config
from hotel_cancellation.dataset import load_processed, time_split
from hotel_cancellation.decision import net_value
from hotel_cancellation.modeling import predict_risk

if __name__ == "__main__":
    model = joblib.load(config.MODEL_FILE)
    _, bookings = time_split(load_processed(), config.TEST_START)

    result = bookings[["hotel", "booking_date", "arrival_date", "booking_value"]].copy()
    result["risk"] = predict_risk(model, bookings)
    result["expected_value"] = net_value(
        result["risk"], result["booking_value"], **config.SCENARIOS["base"]
    )
    result = result[result["expected_value"] > 0].sort_values("expected_value", ascending=False)

    result.to_csv(config.RECOMMENDATIONS_FILE, index=False)
    print(f"{len(result):,} of {len(bookings):,} guests to contact")
