from pydantic import BaseModel
from typing import List, Optional


# --- SUMMARY RESPONSE ---

class AnalyticsSummaryResponse(
    BaseModel
):

    total_revenue: float

    total_sales: int


# --- STORE ANALYTICS ---

class StoreAnalyticsItem(
    BaseModel
):

    store_name: str

    revenue: float


# --- PAYMENT ANALYTICS ---

class PaymentStatsResponse(
    BaseModel
):

    cash: float

    card: float

    prepayment: float

    advance: float


# --- DAILY REVENUE ANALYTICS ---

class DailyRevenueItem(
    BaseModel
):

    date: str

    revenue: float


# --- SALES DYNAMICS ---

class SalesDynamicsItem(BaseModel):

    date:    str
    revenue: float
    count:   int


# --- TOP PRODUCTS ---

class TopProductItem(BaseModel):

    product_name: str
    revenue:      float
    count:        int


# --- DATA QUALITY ---

class DataQualityResponse(BaseModel):

    total_rows:          int
    date_from:           Optional[str] = None
    date_to:             Optional[str] = None
    unique_products:     int
    unique_stores:       int
    missing_product_pct: float
    missing_store_pct:   float
    zero_revenue_pct:    float