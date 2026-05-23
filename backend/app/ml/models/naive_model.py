import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.pipeline import Pipeline

from app.ml.constants import FEATURES


class SeasonalNaiveRegressor(BaseEstimator, RegressorMixin):
    """
    Seasonal naive baseline: prediction[t] = actual[t-7].

    Uses the lag7 feature (same day last week) directly as the forecast.
    Requires no training — serves as a lower-bound benchmark.
    All ML models should produce lower MAE/MAPE than this baseline.
    """

    def fit(self, X, y):
        # Атрибут с суффиксом _ требуется sklearn для check_is_fitted
        self.is_fitted_ = True
        return self

    def predict(self, X):
        if isinstance(X, pd.DataFrame):
            # DataFrame (стандартный случай через Pipeline)
            values = np.array(X["lag7"], dtype=float)
        else:
            # numpy array — берём индекс lag7 из FEATURES
            lag7_idx = FEATURES.index("lag7")
            values = X[:, lag7_idx].astype(float)

        return np.maximum(values, 0.0)


MODEL_NAME = "naive"


def get_naive_model() -> Pipeline:
    return Pipeline([
        ("model", SeasonalNaiveRegressor())
    ])
