from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor


MODEL_NAME = "xgboost"


def get_xgboost_model() -> Pipeline:

    return Pipeline([
        (
            "model",
            XGBRegressor(
                # Глубокие деревья → переобучение.
                # max_depth=3 + много деревьев + малый шаг = стабильный ансамбль.
                n_estimators=1000,
                max_depth=3,
                learning_rate=0.01,
                subsample=0.8,
                colsample_bytree=0.7,
                min_child_weight=5,
                # L1 + L2 регуляризация — подавляем переобучение
                reg_alpha=0.1,
                reg_lambda=1.5,
                random_state=42,
                n_jobs=-1,
                verbosity=0,
            )
        )
    ])
