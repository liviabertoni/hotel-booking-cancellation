"""Decide which guests are worth a contact."""

from hotel_cancellation.config import CONTACT_COST, DISCOUNT


def net_value(cancel, booking_value, success_rate, loss_share):
    """Net value, in euros, of contacting a guest.

    `cancel` is the predicted risk (to decide) or what happened (to evaluate).
    """
    # The guest would cancel: part of the loss is avoided
    gain = cancel * success_rate * (loss_share - DISCOUNT) * booking_value
    # The guest would come anyway: the discount is wasted
    waste = (1 - cancel) * DISCOUNT * booking_value
    return gain - waste - CONTACT_COST


def should_contact(risk, booking_value, success_rate, loss_share):
    """Contact only when the expected net value is positive."""
    return net_value(risk, booking_value, success_rate, loss_share) > 0


def risk_cutoff(booking_value, success_rate, loss_share):
    """Minimum risk that makes a contact worth it."""
    gain = success_rate * (loss_share - DISCOUNT)
    return (DISCOUNT + CONTACT_COST / booking_value) / (gain + DISCOUNT)


def evaluate_policy(contact, bookings, scenario):
    """Simulated result of contacting the guests marked in `contact`."""
    contacted = bookings[contact]
    value = net_value(contacted["is_canceled"], contacted["booking_value"], **scenario)
    return {
        "contacted": len(contacted),
        "contact_rate": len(contacted) / len(bookings),
        "precision": contacted["is_canceled"].mean(),
        "recall": contacted["is_canceled"].sum() / bookings["is_canceled"].sum(),
        "net_value": value.sum(),
    }
