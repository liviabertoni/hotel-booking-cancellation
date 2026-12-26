"""Candidate models and the metrics used to compare them."""

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from hotel_cancellation import config


def _pipeline(model, scale: bool = False, categorical=None, numeric=None) -> Pipeline:
    """One-hot encode categories (rare ones grouped) and, if needed, scale numbers."""
    numbers = (
        make_pipeline(
            FunctionTransformer(np.log1p, feature_names_out="one-to-one"), StandardScaler()
        )
        if scale
        else "passthrough"
    )
    encoder = OneHotEncoder(
        handle_unknown="infrequent_if_exist", min_frequency=100, sparse_output=False
    )
    prepare = ColumnTransformer(
        [
            ("cat", encoder, categorical or config.CATEGORICAL),
            ("num", numbers, numeric or config.NUMERIC),
        ],
        verbose_feature_names_out=False,
    ).set_output(transform="pandas")
    return Pipeline([("prepare", prepare), ("model", model)])


def baseline() -> Pipeline:
    """Same risk for every booking: the historical cancellation rate."""
    return _pipeline(DummyClassifier(strategy="prior"))


def logistic_regression() -> Pipeline:
    return _pipeline(LogisticRegression(max_iter=2000), scale=True)


def lightgbm(categorical=None, numeric=None, **params) -> Pipeline:
    defaults = {
        "n_estimators": 300,
        "learning_rate": 0.04,
        "num_leaves": 15,
        "min_child_samples": 100,
        "subsample": 0.8,
        "subsample_freq": 1,
        "colsample_bytree": 0.8,
        "random_state": config.RANDOM_STATE,
        "deterministic": True,
        "force_col_wise": True,
        "n_jobs": 2,
        "verbose": -1,
    }
    return _pipeline(
        LGBMClassifier(**(defaults | params)), categorical=categorical, numeric=numeric
    )


def predict_risk(model: Pipeline, bookings: pd.DataFrame) -> np.ndarray:
    """Probability that each booking is canceled."""
    return model.predict_proba(bookings)[:, 1]


def score(y_true, risk) -> dict[str, float]:
    """Metrics explained in docs/decisions.md, D6."""
    return {
        "average_precision": average_precision_score(y_true, risk),
        "roc_auc": roc_auc_score(y_true, risk),
        "brier": brier_score_loss(y_true, risk),
        "mean_risk": float(np.mean(risk)),
        "cancellation_rate": float(np.mean(y_true)),
    }
