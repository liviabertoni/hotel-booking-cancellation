"""Paths, dates, feature lists and business assumptions used across the project."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "hotels.csv"
PROCESSED_FILE = ROOT / "data" / "processed" / "bookings.csv"
MODEL_FILE = ROOT / "models" / "cancellation_model.joblib"
METRICS_FILE = ROOT / "reports" / "metrics.json"
FIGURES_DIR = ROOT / "reports" / "figures"

DATA_URL = (
    "https://raw.githubusercontent.com/rfordatascience/tidytuesday/"
    "master/data/2020/2020-02-11/hotels.csv"
)
DATA_SHA256 = "7c2ae42a7353905ea136e5c2287f17c92c5435826598bfbb8491c6f0c7b1fc06"

TARGET = "is_canceled"
RANDOM_STATE = 42

# Time-based validation (see docs/decisions.md, D5).
VALIDATION_START = "2016-11-01"
TEST_START = "2017-04-01"

# Only information a hotel has when the booking is made (D4).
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

# Excluded because they are filled in, or corrected, after the booking (D4).
LEAKY = [
    "reservation_status",
    "reservation_status_date",
    "assigned_room_type",
    "country",
    "required_car_parking_spaces",
    "booking_changes",
    "total_of_special_requests",
]
