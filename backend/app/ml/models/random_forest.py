from sklearn.pipeline import Pipeline

from sklearn.ensemble import (
    RandomForestRegressor
)


MODEL_NAME = "random_forest"


def get_random_forest() -> Pipeline:
    """
    Creates Random Forest pipeline.

    Returns:
        Pipeline:
            sklearn pipeline with
            RandomForestRegressor.
    """

    return Pipeline([
        (
            "model",
            RandomForestRegressor(
                n_estimators=300,
                max_depth=8,           # было 10 — чуть ограничиваем глубину
                min_samples_split=5,
                min_samples_leaf=3,    # было 2 — немного больше сглаживание
                max_features=0.7,      # было None — случайный подбор 70% признаков
                random_state=42,
                n_jobs=-1
            )
        )
    ])