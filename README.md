# Hotel Booking Cancellation: who is worth a contact?

Hotels lose revenue when guests cancel, but contacting every guest also costs money. This project estimates the cancellation risk of each booking and uses the cost of each error to decide **which guests are worth contacting**.

![Simulated net value of each contact policy](reports/figures/policy_value.png)

## Summary

| Question | Answer |
|---|---|
| **How big is the problem?** | 27% of the bookings were canceled, representing 31% of the booked value |
| **Should the hotel contact everyone?** | No. It would lose about EUR 35k, because most discounts go to guests who would come anyway |
| **What works better?** | Contacting the 24% of guests selected by risk **and** booking value: about EUR 38k in the five-month test |
| **Recommendation** | Run a pilot with a control group before expanding. In a [real test in two hotels](https://doi.org/10.5334/dsj-2019-032), a similar system had no statistically significant effect on cancellations |

> The euros are **simulated**, in the base scenario, with assumed costs and success rates. They are not a measured gain. In the conservative scenario, the model recommends almost no contacts.

## Business logic

Missing a cancellation may leave a room empty. Contacting someone who would come gives a discount for nothing. These errors have different costs, so the minimum risk that justifies a contact depends on the booking value: 38% for a EUR 1,000 booking and 57% for a EUR 100 one. Compared with the usual 50% cutoff, this rule doubles the simulated net value **with the same model**.

## Results

LightGBM, tested on 9,023 bookings made from April 2017 on and trained only on earlier stays.

| Metric | Model | Reference | Why it matters |
|---|---|---|---|
| Average precision | **0.504** | 0.278 (random list) | The riskiest bookings are at the top of the list |
| ROC AUC | **0.750** | 0.500 (random) | General ability to separate the two groups |
| Brier score (lower is better) | **0.171** | 0.201 (always the average) | Probabilities are reliable enough to multiply by euros |

**Why not a higher score?** The same algorithm reaches 0.95 with a random split, fields completed after the booking and non-refundable bookings. None of this would work in a real hotel.

![ROC AUC by evaluation setup](reports/figures/score_inflation.png)

## What drives cancellations

![Cancellation rate by lead time and sales channel](reports/figures/risk_drivers.png)

- **Lead time:** from 9% in the same week to 36% for bookings made more than six months ahead.
- **Channel:** online agencies have more than twice the rate of direct bookings.
- **Agency:** among the largest partners, the rate goes from 14% to 40%.

## Project structure

```
├── data/                  <- Source and data dictionary
├── docs/decisions.md      <- Why each choice was made, and what it cost
├── hotel_cancellation/    <- Source code
├── notebooks/             <- The analysis, in four steps
├── reports/               <- Metrics and figures
└── tests/                 <- Automated tests
```

1. [Business and data understanding](notebooks/01_business_and_data_understanding.ipynb)
2. [Exploratory analysis](notebooks/02_exploratory_analysis.ipynb)
3. [Modeling](notebooks/03_modeling.ipynb)
4. [From risk to decision](notebooks/04_decision_and_impact.ipynb)

The reasons behind each choice are in the [decision log](docs/decisions.md).

## How to run

Python 3.13. The data is downloaded automatically.

```bash
git clone https://github.com/liviabertoni/hotel-booking-cancellation.git
cd hotel-booking-cancellation
pip install -r requirements.txt
pip install -e .

python -m hotel_cancellation.dataset    # download and prepare the data
python -m hotel_cancellation.train      # train, test and save the model
python -m hotel_cancellation.predict    # create the list of guests to contact
pytest                                  # run the tests
```

## Limitations

- Costs, room resale and contact success are assumptions, not data.
- Two hotels in Portugal, from 2015 to 2017. The method can be reused; the numbers cannot.
- The test covers only spring and summer, and the model underestimates the risk at the resort.

## Data and license

Data: [Antonio, Almeida and Nunes (2019)](https://doi.org/10.1016/j.dib.2018.11.126), CC BY 4.0. Code: [MIT](LICENSE).
