import numpy as np

from sklearn.metrics import (
    mean_absolute_error,
    mean_absolute_percentage_error,
    mean_squared_error,
)


def evaluate_model(
    model,
    X_train,
    X_test,
    y_train,
    y_test
) -> dict:
    """
    Evaluates forecasting model.

    Returns:
        dict:
            mae and mape metrics.
    """

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    predictions = np.maximum(
        predictions,
        0
    )

    mae = mean_absolute_error(y_test, predictions)

    rmse = float(np.sqrt(mean_squared_error(y_test, predictions)))

    non_zero_mask = y_test != 0

    mape = (
        mean_absolute_percentage_error(
            y_test[non_zero_mask],
            predictions[non_zero_mask],
        ) * 100
        if non_zero_mask.sum() > 0
        else 0.0
    )

    return {
        "mae":  round(float(mae),  2),
        "mape": round(float(mape), 2),
        "rmse": round(rmse,        2),
    }