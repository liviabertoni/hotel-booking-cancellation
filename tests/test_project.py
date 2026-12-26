import pandas as pd
import pytest

from hotel_cancellation import config
from hotel_cancellation.dataset import apply_scope, time_split
from hotel_cancellation.decision import Scenario, net_value, risk_cutoff, should_contact

SCENARIO = Scenario(success_rate=0.2, loss_share=0.5, incentive=0.05, contact_cost=3.0)


def test_no_leaky_column_is_used_as_feature():
    assert not set(config.LEAKY + [config.TARGET, "deposit_type"]) & set(config.FEATURES)


def test_time_split_never_trains_on_the_future():
    df = pd.DataFrame(
        {
            "booking_date": pd.to_datetime(["2017-01-01", "2017-03-01", "2017-04-02"]),
            "arrival_date": pd.to_datetime(["2017-02-01", "2017-06-01", "2017-05-01"]),
        }
    )
    train, test = time_split(df, "2017-04-01")
    assert list(train.index) == [0]
    assert list(test.index) == [2]  # booking 1 straddles the cutoff and is dropped


def test_scope_removes_non_refundable_and_free_stays():
    df = pd.DataFrame(
        {
            "deposit_type": ["No Deposit", "Non Refund", "No Deposit"],
            "adr": [100.0, 100.0, 0.0],
            "nights": [2, 2, 2],
            "adults": [2, 2, 2],
            "children": [0, 0, 0],
            "babies": [0, 0, 0],
        }
    )
    assert len(apply_scope(df)) == 1


def test_net_value_by_hand():
    # Cancels: 0.2 * (0.5 - 0.05) * 400 - 3 = 33. Comes anyway: -0.05 * 400 - 3 = -23.
    assert net_value(1, 400, SCENARIO) == pytest.approx(33)
    assert net_value(0, 400, SCENARIO) == pytest.approx(-23)


def test_cutoff_is_the_break_even_risk():
    cutoff = risk_cutoff(400, SCENARIO)
    assert net_value(cutoff, 400, SCENARIO) == pytest.approx(0)
    assert should_contact(cutoff + 0.01, 400, SCENARIO)
    assert not should_contact(cutoff - 0.01, 400, SCENARIO)
