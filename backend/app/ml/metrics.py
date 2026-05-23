import numpy as np

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


def calculate_mae(
    y_true,
    y_pred
) -> float:

    return float(
        mean_absolute_error(
            y_true,
            y_pred
        )
    )


def calculate_mape(
    y_true,
    y_pred
) -> float:

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    mask = y_true != 0

    if mask.sum() == 0:
        return 0.0

    return float(
        np.mean(
            np.abs(
                (
                    y_true[mask]
                    - y_pred[mask]
                ) / y_true[mask]
            )
        ) * 100
    )


def calculate_rmse(
    y_true,
    y_pred
) -> float:

    return float(
        np.sqrt(
            mean_squared_error(
                y_true,
                y_pred
            )
        )
    )


def calculate_r2(
    y_true,
    y_pred
) -> float:

    return float(
        r2_score(
            y_true,
            y_pred
        )
    )