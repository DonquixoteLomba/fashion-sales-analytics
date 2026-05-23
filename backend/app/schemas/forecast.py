from pydantic import BaseModel
from datetime import (
    date,
    datetime
)

from typing import (
    Optional,
    List,
    Dict
)


# --- FORECAST ITEM ---

class ForecastItem(
    BaseModel
):

    date: str

    predicted_revenue: float

    lower: Optional[float] = None

    upper: Optional[float] = None


# --- FORECAST PREDICT RESPONSE ---

class ForecastPredictResponse(
    BaseModel
):

    mae: float

    mape: float

    rmse: float

    forecast: List[ForecastItem]

    cache_hit:  bool  = False

    elapsed_ms: float = 0.0


# --- FORECAST HISTORY RESPONSE ---

class ForecastHistoryResponse(
    BaseModel
):

    id: int

    forecast_date: date

    predicted_value: float

    model_name: str

    mae: Optional[float]

    mape: Optional[float]

    rmse: Optional[float]

    created_at: datetime

    class Config:

        from_attributes = True


# --- COMPARISON ITEM ---

class ComparisonItem(
    BaseModel
):

    date: str

    actual: float

    predicted: float

    absolute_error: float

    event: Optional[str] = None

    is_anomaly: bool = False


# --- FORECAST COMPARISON RESPONSE ---

class ForecastComparisonResponse(
    BaseModel
):

    mae: float

    mape: float

    rmse: float

    comparison: List[ComparisonItem]


# --- AI ANALYSIS RESPONSE ---

class AIExplainResponse(
    BaseModel
):

    analysis: str


# --- MODEL METRICS ---

class ModelMetrics(
    BaseModel
):

    mae: float

    mape: float

    rmse: float


# --- FEATURE IMPORTANCE ---

class FeatureImportanceItem(BaseModel):

    feature: str

    importance: float


class FeatureImportanceResponse(BaseModel):

    importances: List[FeatureImportanceItem]


# --- CROSS-VALIDATION ---

class CVFoldResult(BaseModel):

    fold:       int
    train_size: int
    test_size:  int
    mae:        float
    mape:       float
    rmse:       float


class CrossValidationResponse(BaseModel):

    model_name: str
    n_splits:   int
    folds:      List[CVFoldResult]
    mean_mae:   float
    std_mae:    float
    mean_mape:  float
    std_mape:   float
    mean_rmse:  float
    std_rmse:   float


# --- MODEL COMPARISON RESPONSE ---

class ModelComparisonResponse(
    BaseModel
):

    naive: ModelMetrics

    linear_regression: ModelMetrics

    ridge: ModelMetrics

    random_forest: ModelMetrics

    xgboost: ModelMetrics

    arima: ModelMetrics