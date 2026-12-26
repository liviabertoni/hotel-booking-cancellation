"""Turn a cancellation risk into a decision: is this booking worth a contact?"""

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Scenario:
    """Business assumptions. None of them comes from the data (D7)."""

    success_rate: float  # share of future cancellations that the contact prevents
    loss_share: float  # share of the booking value lost when it is canceled
    incentive: float = 0.05  # discount offered, as a share of the booking value
    contact_cost: float = 3.0  # cost of contacting one guest, in euros


SCENARIOS = {
    "conservative": Scenario(success_rate=0.10, loss_share=0.30),
    "base": Scenario(success_rate=0.20, loss_share=0.50),
    "optimistic": Scenario(success_rate=0.30, loss_share=0.70),
}


def net_value(cancel, booking_value, s: Scenario):
    """Net value, in euros, of contacting a guest.

    `cancel` is the predicted risk (expected value, used to decide) or the actual
    outcome (used to evaluate the decision afterwards).
    - Would cancel: with `success_rate`, the hotel keeps the loss minus the discount.
    - Would come anyway: the discount is given away for nothing.
    """
    gain = cancel * s.success_rate * (s.loss_share - s.incentive) * booking_value
    waste = (1 - cancel) * s.incentive * booking_value
    return gain - waste - s.contact_cost


def risk_cutoff(booking_value, s: Scenario):
    """Risk above which a contact is expected to pay off, for a given booking value."""
    gain = s.success_rate * (s.loss_share - s.incentive)
    return (s.incentive + s.contact_cost / booking_value) / (gain + s.incentive)


def should_contact(risk, booking_value, s: Scenario):
    """Contact only when the expected net value is positive."""
    return net_value(risk, booking_value, s) > 0


def policy_summary(contact, canceled, booking_value, s: Scenario) -> dict[str, float]:
    """Simulated result of a contact policy on bookings with known outcomes."""
    contact = np.asarray(contact, dtype=bool)
    canceled = np.asarray(canceled)
    value = np.where(contact, net_value(canceled, np.asarray(booking_value), s), 0.0)
    return {
        "contacted": int(contact.sum()),
        "contact_rate": float(contact.mean()),
        "precision": float(canceled[contact].mean()) if contact.any() else float("nan"),
        "recall": float(canceled[contact].sum() / canceled.sum()),
        "net_value": float(value.sum()),
    }


def bootstrap_net_value(
    contact, bookings: pd.DataFrame, s: Scenario, n: int = 1000, seed: int = 42
) -> tuple[float, float]:
    """95% interval of the net value, resampling whole arrival days.

    Bookings of the same day are often related (groups), so days are resampled together.
    """
    value = np.where(contact, net_value(bookings["is_canceled"], bookings["booking_value"], s), 0.0)
    by_day = pd.Series(value).groupby(bookings["arrival_date"].to_numpy()).sum().to_numpy()
    rng = np.random.default_rng(seed)
    totals = rng.choice(by_day, size=(n, len(by_day))).sum(axis=1)
    low, high = np.percentile(totals, [2.5, 97.5])
    return float(low), float(high)
