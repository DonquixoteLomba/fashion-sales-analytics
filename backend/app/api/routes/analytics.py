from fastapi import (
    APIRouter,
    Depends,
    Query,
    HTTPException
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from datetime import date
from typing import Optional, List

from app.db.session import get_db

from app.schemas.analytics import (
    AnalyticsSummaryResponse,
    StoreAnalyticsItem,
    PaymentStatsResponse,
    DailyRevenueItem,
    SalesDynamicsItem,
    TopProductItem,
    DataQualityResponse,
)

from app.services.analytics_service import (
    get_summary_data,
    get_store_analytics,
    get_payment_stats,
    get_sales_dynamics,
    get_top_products,
    get_data_quality,
)


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


# --- SUMMARY ANALYTICS ---

@router.get(
    "/summary",
    response_model=AnalyticsSummaryResponse
)
def analytics_summary(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):

    try:

        return get_summary_data(
            db=db,
            from_date=from_date,
            to_date=to_date
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to calculate summary analytics"
        )


# --- STORE ANALYTICS ---

@router.get(
    "/by-store",
    response_model=List[StoreAnalyticsItem]
)
def analytics_by_store(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):

    try:

        return get_store_analytics(
            db=db,
            from_date=from_date,
            to_date=to_date
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to calculate store analytics"
        )


# --- PAYMENT ANALYTICS ---

@router.get(
    "/payment-stats",
    response_model=PaymentStatsResponse
)
def payment_analytics(
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):

    try:

        return get_payment_stats(
            db=db,
            from_date=from_date,
            to_date=to_date
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to calculate payment analytics"
        )


# --- SALES DYNAMICS ---

@router.get(
    "/sales-dynamics",
    response_model=List[SalesDynamicsItem]
)
def sales_dynamics(
    period: str = Query("day", pattern="^(day|week|month)$"),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):

    try:

        return get_sales_dynamics(
            db=db,
            period=period,
            from_date=from_date,
            to_date=to_date,
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to calculate sales dynamics"
        )


# --- TOP PRODUCTS ---

@router.get(
    "/top-products",
    response_model=List[TopProductItem]
)
def top_products(
    limit: int = Query(5, ge=1, le=20),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    db: Session = Depends(get_db)
):

    try:

        return get_top_products(
            db=db,
            limit=limit,
            from_date=from_date,
            to_date=to_date,
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to calculate top products"
        )


# --- DATA QUALITY ---

@router.get(
    "/data-quality",
    response_model=DataQualityResponse
)
def data_quality(
    db: Session = Depends(get_db)
):

    try:

        return get_data_quality(db)

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Failed to calculate data quality metrics"
        )
