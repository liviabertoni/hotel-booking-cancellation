"""Paths, dates, variables and business assumptions."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "hotels.csv"
PROCESSED_FILE = ROOT / "data" / "processed" / "bookings.csv"
RECOMMENDATIONS_FILE = ROOT / "data" / "processed" / "recommendations.csv"
MODEL_FILE = ROOT / "models" / "cancellation_model.joblib"
METRICS_FILE = ROOT / "reports" / "metrics.json"
FIGURES_DIR = ROOT / "reports" / "figures"

DATA_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/"
    "master/data/2020/2020-02-11/hotels.csv"
)

TARGET = "is_canceled"
RANDOM_STATE = 42

# Dates that separate past and future (docs/decisions.md, D5)
VALIDATION_START = "2016-11-01"
TEST_START = "2017-04-01"

# Only information known when the booking is made (D4)
CATEGORICAL = [
    "hotel",
    "meal",
    "market_segment",
    "distribution_channel",
    "agent",
    "reserved_room_type",
    "customer_type",
    "arrival_month",
    "arrival_weekday",
]
NUMERIC = [
    "lead_time",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "babies",
    "is_repeated_guest",
    "previous_cancellations",
    "previous_bookings_not_canceled",
    "adr",
]
FEATURES = CATEGORICAL + NUMERIC

# Business assumptions, not data (D7)
DISCOUNT = 0.05  # discount offered, as a share of the booking value
CONTACT_COST = 3  # cost of contacting one guest, in euros
SCENARIOS = {
    # success_rate: share of cancellations that a contact prevents
    # loss_share: share of the booking value lost in a cancellation
    "conservative": {"success_rate": 0.10, "loss_share": 0.30},
    "base": {"success_rate": 0.20, "loss_share": 0.50},
    "optimistic": {"success_rate": 0.30, "loss_share": 0.70},
}
