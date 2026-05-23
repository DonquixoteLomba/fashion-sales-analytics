from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from datetime import date
from typing import Optional

from app.db.session import get_db

from app.schemas.forecast import (

    ForecastPredictResponse,

    ForecastComparisonResponse,

    ForecastHistoryResponse,

    AIExplainResponse,

    ModelComparisonResponse,

    FeatureImportanceResponse,

    CrossValidationResponse
)

from app.services.forecast_service import (

    generate_forecast,

    get_forecast_history,

    clear_forecast_history,

    get_forecast_comparison
)

from app.utils.cache import forecast_cache

from app.services.plot_service import (
    generate_forecast_plot
)

from app.services.model_comparison_service import (
    compare_models
)

from app.services.feature_importance_service import (
    get_feature_importance
)

from app.services.cross_validation_service import (
    run_cross_validation
)

from app.services.ai_service import (
    ask_ai,
    build_analysis_prompt
)


router = APIRouter(
    prefix="/forecast",
    tags=["Forecast"]
)


# --- PREDICT ---

@router.get(
    "/predict",
    response_model=ForecastPredictResponse
)
def predict(

    days: int = Query(
        7,
        ge=1,
        le=30
    ),

    model_name: str = Query(
        "ridge"
    ),

    from_date: Optional[date] = Query(None),

    to_date: Optional[date] = Query(None),

    db: Session = Depends(get_db),

    response: Response = None,
):

    try:

        result = generate_forecast(

            db=db,

            days=days,

            model_name=model_name,

            from_date=from_date,

            to_date=to_date
        )

        if response is not None:
            response.headers["X-Cache"]      = "HIT" if result["cache_hit"] else "MISS"
            response.headers["X-Elapsed-Ms"] = str(result["elapsed_ms"])

        return {
            "mae":        result["mae"],
            "mape":       result["mape"],
            "rmse":       result["rmse"],
            "forecast":   result["forecast"],
            "cache_hit":  result["cache_hit"],
            "elapsed_ms": result["elapsed_ms"],
        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Forecast generation failed"
        )


# --- COMPARE ---

@router.get(
    "/compare",
    response_model=ForecastComparisonResponse
)
def compare(

    model_name: str = Query("ridge"),

    from_date: Optional[date] = Query(None),

    to_date: Optional[date] = Query(None),

    db: Session = Depends(get_db)
):

    try:

        return get_forecast_comparison(

            db=db,

            model_name=model_name,

            from_date=from_date,

            to_date=to_date
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Forecast comparison failed"
        )


# --- PLOT ---

@router.get("/plot")
def plot(
    db: Session = Depends(get_db)
):

    try:

        return generate_forecast_plot(db)

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Plot generation failed"
        )


# --- AI ANALYSIS ---

@router.get(
    "/ai-explain",
    response_model=AIExplainResponse
)
def ai_explain(
    db: Session = Depends(get_db)
):

    try:

        comparison_data = (
            get_forecast_comparison(
                db=db
            )
        )

        comparison = (
            comparison_data[
                "comparison"
            ][-30:]
        )

        prompt = (
            build_analysis_prompt(
                comparison
            )
        )

        analysis = ask_ai(prompt)

        return {
            "analysis": analysis
        }

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# --- FORECAST HISTORY ---

@router.get(
    "/history",
    response_model=list[
        ForecastHistoryResponse
    ]
)
def history(

    limit: int = Query(
        100,
        ge=1,
        le=1000
    ),

    offset: int = Query(
        0,
        ge=0
    ),

    model_name: Optional[str] = Query(
        None
    ),

    db: Session = Depends(get_db)
):

    try:

        return get_forecast_history(

            db=db,

            limit=limit,

            offset=offset,

            model_name=model_name
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to load forecast history"
        )


# --- CLEAR FORECAST HISTORY ---

@router.delete("/history/clear")
def clear_history(
    db: Session = Depends(get_db)
):

    try:

        return clear_forecast_history(
            db
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to clear forecast history"
        )


# --- MODEL COMPARISON ---

@router.get(
    "/compare-models",
    response_model=ModelComparisonResponse
)
def model_comparison(
    db: Session = Depends(get_db)
):

    try:

        return compare_models(db)

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Model comparison failed"
        )


# --- FEATURE IMPORTANCE ---

@router.get(
    "/feature-importance",
    response_model=FeatureImportanceResponse
)
def feature_importance(
    db: Session = Depends(get_db)
):

    try:

        importances = get_feature_importance(db)

        return {"importances": importances}

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Feature importance failed"
        )


# --- CROSS-VALIDATION ---

_CV_MODELS = {"naive", "linear_regression", "ridge", "random_forest", "xgboost"}


@router.get(
    "/cross-validate",
    response_model=CrossValidationResponse
)
def cross_validate(
    model_name: str = Query("ridge"),
    db: Session = Depends(get_db)
):
    if model_name not in _CV_MODELS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Кросс-валидация недоступна для модели '{model_name}'. "
                f"Доступные модели: {', '.join(sorted(_CV_MODELS))}. "
                f"SARIMA использует собственный механизм оценки — "
                f"см. /forecast/compare-models."
            )
        )

    try:

        return run_cross_validation(db, model_name)

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Cross-validation failed"
        )


# --- CACHE STATS ---

@router.get("/cache-stats")
def cache_stats():
    return forecast_cache.stats()


@router.delete("/cache-clear")
def cache_clear():
    forecast_cache.clear()
    return {"message": "Forecast cache cleared"}