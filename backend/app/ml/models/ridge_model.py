from sklearn.pipeline import Pipeline

from sklearn.preprocessing import (
    StandardScaler
)

from sklearn.linear_model import (
    RidgeCV
)


MODEL_NAME = "ridge"


def get_ridge_model() -> Pipeline:
    """
    Creates Ridge Regression pipeline.

    Returns:
        Pipeline:
            sklearn pipeline with
            StandardScaler and
            Ridge regression.
    """

    return Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            # RidgeCV автоматически выбирает лучший alpha через leave-one-out CV.
            # Фиксированный alpha=1.0 часто недооптимален — особенно с новыми признаками.
            RidgeCV(
                alphas=[0.01, 0.1, 1.0, 10.0, 100.0, 1000.0],
            )
        )
    ])