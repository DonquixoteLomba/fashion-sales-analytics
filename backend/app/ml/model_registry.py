from app.ml.models.linear_model import (
    get_linear_model
)

from app.ml.models.ridge_model import (
    get_ridge_model
)

from app.ml.models.random_forest import (
    get_random_forest
)

from app.ml.models.xgboost_model import (
    get_xgboost_model
)

from app.ml.models.naive_model import (
    get_naive_model
)


MODELS = {

    "naive":
        get_naive_model,

    "linear_regression":
        get_linear_model,

    "ridge":
        get_ridge_model,

    "random_forest":
        get_random_forest,

    "xgboost":
        get_xgboost_model,
}

def get_model_by_name(
        model_name: str
):
    if model_name not in MODELS:

        raise ValueError(
            f"Unsupported model: {model_name}"
        )

    return MODELS[model_name]()