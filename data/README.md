# Data

The files are not stored in the repository. `python -m hotel_cancellation.dataset` downloads the raw data and creates `data/processed/bookings.csv`.

## Source

[Hotel booking demand datasets](https://doi.org/10.1016/j.dib.2018.11.126), Antonio, Almeida and Nunes (2019), CC BY 4.0.

119,390 bookings from two hotels in Portugal, from July 2015 to August 2017.

## Variables used by the model

| Variable | Meaning |
|---|---|
| `hotel` | City Hotel or Resort Hotel |
| `lead_time` | Days between booking and arrival |
| `arrival_month`, `arrival_weekday` | Created from the arrival date |
| `stays_in_weekend_nights`, `stays_in_week_nights` | Nights booked |
| `adults`, `children`, `babies` | Guests |
| `meal` | Meal plan |
| `market_segment`, `distribution_channel` | How the booking was sold (TA: travel agent, TO: tour operator) |
| `agent` | Anonymous ID of the agency; `none` when there is no agency |
| `customer_type` | Contract, group, transient or transient-party |
| `reserved_room_type` | Code of the room booked |
| `is_repeated_guest` | 1 if the guest has stayed before |
| `previous_cancellations`, `previous_bookings_not_canceled` | Guest history |
| `adr` | Average daily rate, in euros |

**Target:** `is_canceled`, 1 when the booking was canceled or the guest did not show up. Both leave the room empty.

**Used in the decision, not in the model:** `booking_value` = `adr` x nights.

The variables left out, and why, are in [docs/decisions.md](../docs/decisions.md#d4-using-only-what-is-known-at-booking).
