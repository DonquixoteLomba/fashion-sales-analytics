from sklearn.pipeline import Pipeline

from sklearn.preprocessing import (
    StandardScaler
)

from sklearn.linear_model import (
    LinearRegression
)


MODEL_NAME = "linear_regression"


def get_linear_model() -> Pipeline:
    """
    Creates Linear Regression pipeline.

    Returns:
        Pipeline:
            sklearn pipeline with
            StandardScaler and
            LinearRegression.
    """

    return Pipeline([
        (
            "scaler",
            StandardScaler()
        ),
        (
            "model",
            LinearRegression()
        )
    ])