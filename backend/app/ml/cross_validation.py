import numpy as np
from sklearn.model_selection import TimeSeriesSplit

from app.ml.constants import FEATURES
from app.ml.metrics import calculate_mae, calculate_mape, calculate_rmse


def cross_validate_time_series(
    df,
    model_factory,
    n_splits: int = 5,
) -> list[dict]:
    """
    TimeSeriesSplit CV — каждый фолд обучается только на прошлом.
    Возвращает метрики по каждому фолду.
    """

    X = df[FEATURES]
    y = df["revenue"].astype(float)

    tscv = TimeSeriesSplit(n_splits=n_splits)
    folds = []

    for fold_idx, (train_idx, test_idx) in enumerate(tscv.split(X)):

        X_train = X.iloc[train_idx]
        X_test  = X.iloc[test_idx]
        y_train = y.iloc[train_idx]
        y_test  = y.iloc[test_idx]

        model = model_factory()
        model.fit(X_train, y_train)

        y_pred = np.maximum(model.predict(X_test), 0)

        folds.append({
            "fold":       fold_idx + 1,
            "train_size": int(len(train_idx)),
            "test_size":  int(len(test_idx)),
            "mae":        round(calculate_mae(y_test,  y_pred), 2),
            "mape":       round(calculate_mape(y_test, y_pred), 2),
            "rmse":       round(calculate_rmse(y_test, y_pred), 2),
        })

    return folds
