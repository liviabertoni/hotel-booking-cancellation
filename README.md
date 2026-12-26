# Hotel Booking Cancellation: who is worth a contact?

**A classification project that ends in a business decision, not in a score.**

Hotels lose revenue when guests cancel, but contacting every guest also costs money. This project estimates the cancellation risk of each booking and uses the cost of each error to decide **which guests are worth contacting**.

![Simulated net value of each contact policy](reports/figures/policy_value.png)

## Summary for decision makers

| Question | Answer |
|---|---|
| **How big is the problem?** | 27% of the bookings were canceled, representing 31% of the booked value (arrivals before April 2017) |
| **Can we know it in advance?** | Partly. The model ranks the risk well above chance at the moment of booking, using only what the hotel knows then |
| **Should the hotel contact everyone?** | No. In the base scenario, this loses about EUR 35k, because most discounts go to guests who would come anyway |
| **What works better?** | Contacting the 24% of guests selected by risk **and** booking value: about EUR 38k of simulated net value in the five-month test |
| **What is the main uncertainty?** | How many guests change their minds after a contact. The data cannot answer this |
| **Recommendation** | Run a pilot with a control group before expanding the campaign |

> **About the euros:** they come from a simulation on real bookings with *assumed* costs and success rates. They are not a measured gain. In the conservative scenario, the model recommends almost no contacts, which is also a useful answer.

## The business logic

There are two ways to be wrong, and they do not cost the same:

- **Missing a cancellation:** the room may stay empty.
- **Contacting someone who would come:** the discount is given for nothing.

So the minimum risk that justifies a contact depends on the **value of the booking**. In the base scenario, it is 38% for a EUR 1,000 booking and 57% for a EUR 100 one. Using this rule instead of the usual 50% cutoff doubles the simulated net value **with the same model**.

## Results

Test: 9,023 bookings made from 1 April 2017 on, predicted by a model trained only on earlier stays.

| Metric | Model | Reference | What it says |
|---|---|---|---|
| Average precision | **0.504** | 0.278 (random list) | The riskiest bookings are concentrated at the top |
| ROC AUC | **0.750** | 0.500 (random) | General ability to separate the two groups |
| Brier score | **0.171** | 0.201 (always predicting the average) | The probabilities are reliable enough to multiply by euros |

Among the guests selected in the base scenario, 53% would really cancel, and they represent 45% of all cancellations.

### Why not a higher score?

Because a higher score would not be real. The same algorithm reaches **0.95** when the split is random, fields completed after the booking are used and non-refundable bookings are included. None of this would work in a real hotel.

![The same model with different evaluation shortcuts](reports/figures/score_inflation.png)

### How it compares with other projects

The same algorithm, evaluated as other projects with this dataset usually do:

| Evaluation | ROC AUC | Accuracy |
|---|---|---|
| Random split, all fields (the usual setup) | **0.96** | 0.89 |
| Random split, only fields known at booking, plus deposit type | 0.89 | 0.82 |
| Split by arrival date, only fields known at booking | 0.80 | 0.72 |
| **This project's test:** also without non-refundable bookings, and only bookings made after go-live | **0.75** | 0.73 |

Public projects usually report between 0.86 and 0.96, so the model is at the same level. What changes is how strict the evaluation is. A [recent study](https://www.researchsquare.com/article/rs-11585608/v1) (preprint) that also splits by date and removes the fields that change after the booking found 0.78 to 0.79.

## What drives cancellations

![Cancellation rate by lead time and sales channel](reports/figures/risk_drivers.png)

- **Lead time:** from 9% for bookings made in the same week to 36% for those made more than six months ahead.
- **Channel:** online agencies have more than twice the rate of direct bookings (34% against 15%).
- **Agency:** among the largest partners, the rate goes from 14% to 40%, useful information for negotiations.

These are associations, not proof of cause.

## Evidence from real hotels

The authors of the dataset [tested a similar system in two hotels](https://doi.org/10.5334/dsj-2019-032) in 2017, with a control group. Overall cancellations fell by about half a percentage point, a difference that was **not statistically significant**, with only about 5% of the bookings contacted.

This is why the recommendation is a pilot with random contacts, and not a full launch: predicting a cancellation is the easier part, changing the guest's mind is the uncertain one.

## How to read this project

| Step | Question |
|---|---|
| [1. Business and data understanding](notebooks/01_business_and_data_understanding.ipynb) | What decision are we improving, and can the data support it? |
| [2. Exploratory analysis](notebooks/02_exploratory_analysis.ipynb) | Where is the risk, and what does it cost? |
| [3. Modeling](notebooks/03_modeling.ipynb) | Which model estimates the risk best in realistic conditions? |
| [4. From risk to decision](notebooks/04_decision_and_impact.ipynb) | Who should be contacted, and is it worth it? |
| [Decision log](docs/decisions.md) | Why each choice was made, and what it cost |

## Project structure

```
├── README.md
├── data/README.md          <- Source, license and data dictionary
├── docs/decisions.md       <- Decision log: alternatives, reasons and costs
├── notebooks/              <- The analysis, in four steps
├── hotel_cancellation/     <- Source code
│   ├── config.py           <- Paths, dates and variables
│   ├── dataset.py          <- Download, scope and time split
│   ├── modeling.py         <- Candidate models and metrics
│   ├── decision.py         <- Business assumptions and decision rule
│   ├── train.py            <- Compares, tests and saves the model
│   ├── predict.py          <- Recommends who to contact
│   └── plots.py            <- Chart style
├── reports/                <- Metrics and figures
└── tests/                  <- Tests of the split, the scope and the decision rule
```

Based on [Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/), with only the folders this project needs.

## How to run

Requires Python 3.13 for the exact versions in `requirements.txt`.

```bash
git clone https://github.com/liviabertoni/hotel-booking-cancellation.git
cd hotel-booking-cancellation
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .

python -m hotel_cancellation.dataset    # download and prepare the data
python -m hotel_cancellation.train      # compare, test and save the model
pytest                                  # run the tests
```

To get the list of guests to contact:

```bash
python -m hotel_cancellation.predict data/processed/bookings.csv recommendations.csv --scenario base
```

This example scores the project's own data, only to show the output format. The results above come from the separate test period.

## Limitations

- Costs, resale of rooms and success of the contacts are assumptions, not data.
- Two hotels in Portugal, from 2015 to 2017. The method can be reused; the numbers cannot.
- The model underestimates the risk at the resort (20% predicted, 26% observed) and would need monitoring there.
- The test covers only spring and summer.

## Next steps

1. Pilot with a control group, to measure how many cancellations a contact prevents.
2. Replace the assumptions with the hotel's real costs and resale rate.
3. Update the risk between booking and arrival, as new information appears.

## Data and license

Data: [Antonio, Almeida and Nunes (2019)](https://doi.org/10.1016/j.dib.2018.11.126), CC BY 4.0. Code: [MIT](LICENSE).
