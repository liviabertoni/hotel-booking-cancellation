"""Models and metrics."""

import numpy as np
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from hotel_cancellation import config


def one_hot():
    """One column per category. Categories with fewer than 100 bookings are grouped."""
    return OneHotEncoder(
        handle_unknown="infrequent_if_exist", min_frequency=100, sparse_output=False
    )


def logistic_regression():
    scale = make_pipeline(FunctionTransformer(np.log1p), StandardScaler())
    prepare = ColumnTransformer(
        [("categories", one_hot(), config.CATEGORICAL), ("numbers", scale, config.NUMERIC)]
    )
    return make_pipeline(prepare, LogisticRegression(max_iter=2000))


def lightgbm(categorical=config.CATEGORICAL, numeric=config.NUMERIC, num_leaves=15):
    prepare = ColumnTransformer(
        [("categories", one_hot(), categorical), ("numbers", "passthrough", numeric)]
    ).set_output(transform="pandas")
    model = LGBMClassifier(
        n_estimators=300,
        learning_rate=0.04,
        num_leaves=num_leaves,
        min_child_samples=100,
        subsample=0.8,
        subsample_freq=1,
        colsample_bytree=0.8,
        random_state=config.RANDOM_STATE,
        verbose=-1,
    )
    return make_pipeline(prepare, model)


def predict_risk(model, bookings):
    """Probability of cancellation."""
    return model.predict_proba(bookings)[:, 1]


def score(canceled, risk):
    """Metrics explained in docs/decisions.md, D6."""
    return {
        "average_precision": average_precision_score(canceled, risk),
        "roc_auc": roc_auc_score(canceled, risk),
        "brier": brier_score_loss(canceled, risk),
    }
