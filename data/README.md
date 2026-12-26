# Data

The files are not stored in the repository. `python -m hotel_cancellation.dataset` downloads the raw data, checks that it is the expected version and creates `data/processed/bookings.csv`.

## Source

Antonio, N., de Almeida, A., & Nunes, L. (2019). Hotel booking demand datasets. *Data in Brief*, 22, 41-49. https://doi.org/10.1016/j.dib.2018.11.126

Published under CC BY 4.0. The download uses the copy kept by the [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11) project, which joins the two hotels in one file.

- 119,390 bookings: 79,330 from a city hotel (Lisbon) and 40,060 from a resort (Algarve)
- Arrivals from 1 July 2015 to 31 August 2017
- No personal identification of guests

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
