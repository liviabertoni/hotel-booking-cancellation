import pandas as pd
import pytest

from hotel_cancellation.config import FEATURES
from hotel_cancellation.dataset import time_split
from hotel_cancellation.decision import net_value, risk_cutoff

BASE = {"success_rate": 0.2, "loss_share": 0.5}


def test_model_does_not_use_information_from_the_future():
    unavailable = {"is_canceled", "reservation_status", "assigned_room_type", "country"}
    assert not unavailable & set(FEATURES)


def test_time_split_separates_past_and_future():
    df = pd.DataFrame(
        {
            "booking_date": pd.to_datetime(["2017-01-01", "2017-03-01", "2017-04-02"]),
            "arrival_date": pd.to_datetime(["2017-02-01", "2017-06-01", "2017-05-01"]),
        }
    )
    train, test = time_split(df, "2017-04-01")
    assert list(train.index) == [0]
    assert list(test.index) == [2]  # the outcome of booking 1 is still unknown


def test_net_value():
    # Would cancel: 0.2 * (0.5 - 0.05) * 400 - 3 = 33
    assert net_value(1, 400, **BASE) == pytest.approx(33)
    # Would come anyway: -0.05 * 400 - 3 = -23
    assert net_value(0, 400, **BASE) == pytest.approx(-23)


def test_cutoff_is_the_break_even_point():
    cutoff = risk_cutoff(400, **BASE)
    assert net_value(cutoff, 400, **BASE) == pytest.approx(0)
