"""Download the raw data, define the project scope and split it by time."""

import hashlib
import urllib.request

import pandas as pd

from hotel_cancellation import config


def download() -> None:
    """Download the raw file once and check that it is the expected version."""
    if not config.RAW_FILE.exists():
        config.RAW_FILE.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(config.DATA_URL, config.RAW_FILE)
    digest = hashlib.sha256(config.RAW_FILE.read_bytes()).hexdigest()
    if digest != config.DATA_SHA256:
        raise ValueError("Raw file differs from the version used in this project.")


def load_raw() -> pd.DataFrame:
    """Load the raw data and add the dates, nights and value of each booking."""
    df = pd.read_csv(config.RAW_FILE)
    df["arrival_date"] = pd.to_datetime(
        df["arrival_date_year"].astype(str)
        + "-"
        + df["arrival_date_month"]
        + "-"
        + df["arrival_date_day_of_month"].astype(str),
        format="%Y-%B-%d",
    )
    df["booking_date"] = df["arrival_date"] - pd.to_timedelta(df["lead_time"], unit="D")
    df["arrival_month"] = df["arrival_date"].dt.month_name()
    df["arrival_weekday"] = df["arrival_date"].dt.day_name()
    df["nights"] = df["stays_in_weekend_nights"] + df["stays_in_week_nights"]
    df["booking_value"] = df["adr"] * df["nights"]
    df["children"] = df["children"].fillna(0)
    # In the source, an empty agent means "no agent", not missing data.
    df["agent"] = df["agent"].map(lambda a: "none" if pd.isna(a) else str(int(a)))
    return df


def scope_rules(df: pd.DataFrame) -> dict[str, pd.Series]:
    """Business rules a booking must meet to be part of the project (D3)."""
    return {
        "Refundable or no deposit": df["deposit_type"] != "Non Refund",
        "Positive daily rate": df["adr"] > 0,
        "At least one night": df["nights"] > 0,
        "At least one guest": df[["adults", "children", "babies"]].sum(axis=1) > 0,
        "Daily rate below 1,000 (one data error)": df["adr"] < 1000,
    }


def apply_scope(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only the bookings that meet every scope rule."""
    keep = pd.concat(scope_rules(df), axis=1).all(axis=1)
    return df[keep].reset_index(drop=True)


def time_split(
    df: pd.DataFrame, start: str, end: str | None = None
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Simulate going live on `start`.

    Train: stays that should have started before `start`, so the outcome is known.
    Evaluation: bookings made from `start` on, arriving before `end`.
    Bookings made before `start` for a later arrival are in neither set.
    """
    train = df[df["arrival_date"] < start]
    evaluation = df[df["booking_date"] >= start]
    if end:
        evaluation = evaluation[evaluation["arrival_date"] < end]
    return train, evaluation


def main() -> None:
    download()
    bookings = apply_scope(load_raw())
    config.PROCESSED_FILE.parent.mkdir(parents=True, exist_ok=True)
    bookings.to_csv(config.PROCESSED_FILE, index=False)
    print(f"{len(bookings):,} bookings saved to {config.PROCESSED_FILE}")


def load_processed() -> pd.DataFrame:
    """Load the bookings in scope."""
    return pd.read_csv(
        config.PROCESSED_FILE,
        parse_dates=["arrival_date", "booking_date", "reservation_status_date"],
        dtype={"agent": str},
        keep_default_na=False,
        na_values=[""],
    )


if __name__ == "__main__":
    main()
