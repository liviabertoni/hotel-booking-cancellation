"""Train, test and save the model."""

import json

import joblib

from hotel_cancellation import config
from hotel_cancellation.dataset import load_processed, time_split
from hotel_cancellation.decision import evaluate_policy, should_contact
from hotel_cancellation.modeling import lightgbm, predict_risk, score

if __name__ == "__main__":
    train, test = time_split(load_processed(), config.TEST_START)
    model = lightgbm().fit(train, train[config.TARGET])
    risk = predict_risk(model, test)

    results = {"model": score(test[config.TARGET], risk), "decision": {}}
    for name, scenario in config.SCENARIOS.items():
        contact = should_contact(risk, test["booking_value"], **scenario)
        results["decision"][name] = evaluate_policy(contact, test, scenario)

    config.MODEL_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.METRICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, config.MODEL_FILE)
    config.METRICS_FILE.write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps(results, indent=2))
