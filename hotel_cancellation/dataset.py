"""Download, clean and split the data."""

import pandas as pd

from hotel_cancellation import config


def load_raw():
    """Load the raw data. Download it the first time."""
    if not config.RAW_FILE.exists():
        config.RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
        pd.read_csv(config.DATA_URL).to_csv(config.RAW_FILE, index=False)
    return pd.read_csv(config.RAW_FILE)


def add_features(df):
    """Create dates, number of nights and booking value."""
    df = df.copy()
    date = (
        df["arrival_date_year"].astype(str)
        + "-"
        + df["arrival_date_month"]
        + "-"
        + df["arrival_date_day_of_month"].astype(str)
    )
    df["arrival_date"] = pd.to_datetime(date, format="%Y-%B-%d")
    df["booking_date"] = df["arrival_date"] - pd.to_timedelta(df["lead_time"], unit="D")
    df["arrival_month"] = df["arrival_date"].dt.month_name()
    df["arrival_weekday"] = df["arrival_date"].dt.day_name()
    df["nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["booking_value"] = df["adr"] * df["nights"]
    df["children"] = df["children"].fillna(0)
    # An empty agent means "no agent", not missing data
    df["agent"] = df["agent"].fillna(0).astype(int).astype(str).replace("0", "none")
    return df


def apply_scope(df):
    """Keep only the bookings that belong to this decision (D3)."""
    guests = df["adults"] + df["children"] + df["babies"]
    df = df[
        (df["deposit_type"] != "Non Refund")
        & (df["adr"] > 0)
        & (df["adr"] < 1000)
        & (df["nights"] > 0)
        & (guests > 0)
    ]
    return df.reset_index(drop=True)


def load_processed():
    """Load the clean data."""
    dates = ["arrival_date", "booking_date", "reservation_status_date"]
    return pd.read_csv(config.PROCESSED_FILE, parse_dates=dates)


def time_split(df, start, end="2100-01-01"):
    """Train with stays before `start`, evaluate with bookings made after it (D5)."""
    train = df[df["arrival_date"] < start]
    evaluation = df[(df["booking_date"] >= start) & (df["arrival_date"] < end)]
    return train, evaluation


if __name__ == "__main__":
    bookings = apply_scope(add_features(load_raw()))
    config.PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    bookings.to_csv(config.PROCESSED_FILE, index=False)
    print(f"{len(bookings):,} bookings saved")
