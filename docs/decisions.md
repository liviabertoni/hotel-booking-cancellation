# Decision log

Each decision, the alternatives considered, the reason for the choice and its cost.

| | Decision | In one line |
|---|---|---|
| [D1](#d1-problem-who-to-contact-not-who-will-cancel) | Problem | Decide who to contact, not only who will cancel |
| [D2](#d2-dataset-hotel-bookings) | Dataset | Real bookings, with price, dates and documentation |
| [D3](#d3-scope-no-non-refundable-bookings) | Scope | Non-refundable bookings are out |
| [D4](#d4-using-only-what-is-known-at-booking) | Variables | Only what is known at booking |
| [D5](#d5-validation-by-date) | Validation | The past predicts the future |
| [D6](#d6-metrics) | Metrics | Ranking, reliable probabilities and net value |
| [D7](#d7-business-assumptions-in-the-open) | Assumptions | Declared, in scenarios |
| [D8](#d8-model-lightgbm-with-small-trees) | Model | LightGBM with small trees |
| [D9](#d9-cutoff-based-on-cost) | Cutoff | Based on cost and different for each booking |
| [D10](#d10-class-imbalance-no-resampling) | Imbalance | No resampling |
| [D11](#d11-repeated-rows-kept) | Repeated rows | Kept, with a check |

## D1. Problem: who to contact, not who will cancel

**Alternatives:** predict cancellations only; forecast the total number of cancellations per day; decide who to contact.

**Reason:** a prediction creates value only when it changes an action. Contacting a guest is an action the hotel controls, applied booking by booking, with a cost and a possible return.

**Cost:** requires assumptions about costs and results that the data does not have (D7).

## D2. Dataset: hotel bookings

**Alternatives:** Olist (e-commerce, predict bad reviews) and Scania trucks (predict failures).

| | Hotel bookings | Olist | Scania |
|---|---|---|---|
| Decision connected to the prediction | Direct: contact the guest | Less direct: the experience has often already happened | Direct: inspect the truck |
| Variables that can be explained | Yes | Yes | No, names are anonymous |
| Value of each error | Can be estimated from the booking value | Harder to estimate | Given in the data |

**Reason:** it is the only one of the three with a direct decision, explainable variables and a value in euros for each case.

**Cost:** it is a well-known dataset, with only two hotels and data from 2015 to 2017. The project's contribution is in the decision, not in the novelty of the data.

## D3. Scope: no non-refundable bookings

**Alternatives:** keep them, using the deposit type as a variable; remove them.

**Reason:**
- *Business:* the deposit covers the full stay. The revenue is protected, so there is nothing to gain from a retention contact.
- *Data:* 99.4% of them are canceled, which is hard to explain as guest behavior. 97% come from groups and offline agencies, which suggests a registration or commercial practice.

**Cost:** 14,587 bookings leave the project, and the scores get much lower, because those cases were trivially easy. Understanding why they exist would be a good question for the hotel.

Free stays, stays without nights or guests and one record with an impossible price also leave the scope.

## D4. Using only what is known at booking

**Reason:** the hotel needs to know the risk when the booking arrives. A field completed later makes the model look good in the test and fail in real use. This is called *data leakage*.

| Variable left out | Problem |
|---|---|
| `reservation_status`, `reservation_status_date` | They are the outcome itself |
| `assigned_room_type` | Often defined close to or at check-in. Only 5% of the bookings with a room change were canceled |
| `country` | Often corrected at check-in, according to the paper, so canceled bookings keep the initial value |
| `required_car_parking_spaces` | None of the 7,416 bookings with parking was canceled, which suggests it is completed when the guest is already coming |
| `booking_changes` | Accumulates until check-in or cancellation |
| `total_of_special_requests` | The data shows the value on the day before arrival, not at booking |
| `days_in_waiting_list` | Known only after the booking is confirmed |
| `deposit_type` | Almost constant after D3 |
| `company` | Empty in 94% of the rows |
| Arrival year and week number | The year does not repeat in the future; the week repeats what the month says |

**Possible extension:** update the risk between booking and arrival, using these fields with their value on each date. The dataset does not have this history.

**Cost:** the ROC AUC in a random split falls from 0.93 to 0.82. That difference was never real.

## D5. Validation by date

**Alternatives:** random split; cross-validation; split by date.

**Reason:** the cancellation rate moved between 18% and 31% per quarter. A random split trains with bookings of the same weeks used for evaluation, a comfort that does not exist in real use.

**Detail:** splitting only by arrival date is not enough. On the go-live date, the outcome of bookings already made for later dates is still unknown. They are left out of training and of the main test.

**Cost:** 15,763 bookings are not in the main test, and the ones evaluated have at most 151 days of lead time. Notebook 4 repeats the evaluation with all arrivals of the period: the ROC AUC stays the same (0.75).

**Disclosure:** the test period was seen in an early check of the feasibility of this split. Model settings were chosen on validation.

## D6. Metrics

| Metric | Why |
|---|---|
| **Average precision** | Measures whether those who will cancel are at the top of the list, which is where the team acts |
| **Brier score** | Measures whether the probability is reliable, because it is multiplied by euros |
| **Net value** | Measures what the manager wants to know: is it worth it? |
| ROC AUC | Reference only. It weighs the whole list, including the part nobody will contact |

**Rejected:**
- *Accuracy:* predicting that nobody cancels gets 78% on validation, with no use at all.
- *F1:* assumes that precision and recall have the same weight. Here, the weight comes from the costs.

## D7. Business assumptions in the open

**Alternatives:** present only technical metrics; choose one number and present the gain as a fact; use scenarios.

**Reason:** without euros there is no recommendation, but a single number would give false certainty. Three scenarios and a sensitivity table show when the campaign is worth it and when it is not.

**External evidence:** in a [real test in two hotels](https://doi.org/10.5334/dsj-2019-032), the group with the system had 0.5 to 0.6 percentage points fewer cancellations than the control group, without statistical significance. The staff estimated that less than 10% of the contacted guests replied. This makes the conservative scenario (10% success) plausible, not just a formality.

**Cost:** the results are simulated. That is why the final recommendation is a pilot that measures the success rate, the assumption with the most weight.

All values are in [`hotel_cancellation/config.py`](../hotel_cancellation/config.py) and can be changed in one place.

## D8. Model: LightGBM with small trees

| Validation | Average precision | ROC AUC | Brier |
|---|---|---|---|
| Historical rate | 0.221 | 0.500 | 0.174 |
| Logistic regression | 0.424 | 0.750 | 0.149 |
| **LightGBM** | **0.483** | **0.776** | **0.142** |

**Reason:** it ranks better and has better probabilities. Trees with 15 leaves did better than larger ones (31 and 63), which started to memorize the past.

**Cost:** it is harder to explain than the logistic regression. If the hotel needed a formula it could audit, the logistic regression would be a defensible choice.

## D9. Cutoff based on cost

**Alternatives:** 50%; the cutoff with the best F1; the break-even point of each booking.

**Reason:** contacting is worth it when the expected gain is higher than the expected cost. In the base scenario, this happens from 38% of risk for a EUR 1,000 booking and from 57% for a EUR 100 one.

**Effect:** in the base scenario, the same model goes from about EUR 18k to EUR 38k of simulated net value compared with the 50% cutoff.

**Cost:** it depends on reliable probabilities. For this reason, calibration is checked before the rule is used.

## D10. Class imbalance: no resampling

**Alternatives:** SMOTE, undersampling, class weights.

**Reason:** 29% of cancellations is a moderate imbalance. These techniques change the probabilities, and the decision depends on them. The imbalance is handled in the right place: in the cutoff.

## D11. Repeated rows: kept

**Reason:** without a booking ID, it is impossible to separate an error from a group that booked several equal rooms. In a split by date, equal rows are always on the same side, so they do not leak from training to test.

**Check:** without them, the test ROC AUC is 0.753 instead of 0.750, and the conclusion is the same.
