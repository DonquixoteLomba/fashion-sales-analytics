import pandas as pd

from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from datetime import date
from typing import Optional

from app.models.sale import Sale


def revenue_expression():
    # Зеркало hybrid property Sale.revenue:
    # если есть quantity и price — используем их, иначе суммируем платежи.
    return Sale.revenue


def get_summary_data(
    db: Session,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None
):

    revenue_expr = revenue_expression()

    query = db.query(
        func.sum(revenue_expr),
        func.count(Sale.id)
    )

    if from_date:
        query = query.filter(
            Sale.sale_date >= from_date
        )

    if to_date:
        query = query.filter(
            Sale.sale_date <= to_date
        )

    total_revenue, total_sales = query.one()

    return {
        "total_revenue": float(total_revenue or 0),
        "total_sales": total_sales or 0
    }


def get_store_analytics(
    db: Session,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None
):

    revenue_expr = revenue_expression()

    query = db.query(
        Sale.store_name,
        func.sum(revenue_expr).label("revenue")
    )

    if from_date:
        query = query.filter(
            Sale.sale_date >= from_date
        )

    if to_date:
        query = query.filter(
            Sale.sale_date <= to_date
        )

    results = (
        query
        .group_by(Sale.store_name)
        .all()
    )

    return [
        {
            "store_name": store,
            "revenue": float(revenue or 0)
        }
        for store, revenue in results
    ]


def get_sales_dynamics(
    db: Session,
    period: str = "day",
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
) -> list:

    if period not in ("day", "week", "month"):
        raise ValueError(f"Invalid period: {period}")

    query = db.query(
        func.date(Sale.sale_date).label("date"),
        func.sum(Sale.revenue).label("revenue"),
        func.count(Sale.id).label("count"),
    )

    if from_date:
        query = query.filter(Sale.sale_date >= from_date)

    if to_date:
        query = query.filter(Sale.sale_date <= to_date)

    rows = (
        query
        .group_by(func.date(Sale.sale_date))
        .order_by(func.date(Sale.sale_date))
        .all()
    )

    if not rows:
        return []

    df = pd.DataFrame(
        [(str(r.date), float(r.revenue or 0), int(r.count)) for r in rows],
        columns=["date", "revenue", "count"],
    )
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").sort_index()

    freq_map = {"day": None, "week": "W-MON", "month": "MS"}
    freq = freq_map[period]

    if freq is None:
        result = df.reset_index()
    else:
        result = (
            df.resample(freq)
            .agg({"revenue": "sum", "count": "sum"})
            .reset_index()
        )
        result = result[result["count"] > 0]

    return [
        {
            "date":    str(row["date"].date()),
            "revenue": round(float(row["revenue"]), 2),
            "count":   int(row["count"]),
        }
        for _, row in result.iterrows()
    ]


def get_top_products(
    db: Session,
    limit: int = 5,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None,
) -> list:

    query = db.query(
        Sale.product_name,
        func.sum(Sale.revenue).label("revenue"),
        func.count(Sale.id).label("count"),
    ).filter(
        Sale.product_name.isnot(None),
        Sale.product_name != "",
    )

    if from_date:
        query = query.filter(Sale.sale_date >= from_date)

    if to_date:
        query = query.filter(Sale.sale_date <= to_date)

    rows = (
        query
        .group_by(Sale.product_name)
        .order_by(func.sum(Sale.revenue).desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "product_name": r.product_name,
            "revenue":      round(float(r.revenue or 0), 2),
            "count":        int(r.count),
        }
        for r in rows
    ]


def get_data_quality(db: Session) -> dict:
    total = db.query(func.count(Sale.id)).scalar() or 0

    if total == 0:
        return {
            "total_rows": 0,
            "date_from": None,
            "date_to": None,
            "unique_products": 0,
            "unique_stores": 0,
            "missing_product_pct": 0.0,
            "missing_store_pct": 0.0,
            "zero_revenue_pct": 0.0,
        }

    date_min, date_max = db.query(
        func.min(Sale.sale_date),
        func.max(Sale.sale_date),
    ).one()

    unique_stores = db.query(
        func.count(func.distinct(Sale.store_name))
    ).filter(
        Sale.store_name.isnot(None),
        Sale.store_name != "",
    ).scalar() or 0

    unique_products = db.query(
        func.count(func.distinct(Sale.product_name))
    ).filter(
        Sale.product_name.isnot(None),
        Sale.product_name != "",
    ).scalar() or 0

    missing_product = db.query(func.count(Sale.id)).filter(
        or_(Sale.product_name.is_(None), Sale.product_name == "")
    ).scalar() or 0

    missing_store = db.query(func.count(Sale.id)).filter(
        or_(Sale.store_name.is_(None), Sale.store_name == "")
    ).scalar() or 0

    zero_rev = db.query(func.count(Sale.id)).filter(
        Sale.revenue == 0
    ).scalar() or 0

    def pct(n: int) -> float:
        return round(n / total * 100, 1)

    return {
        "total_rows":          total,
        "date_from":           str(date_min.date()) if date_min else None,
        "date_to":             str(date_max.date()) if date_max else None,
        "unique_products":     unique_products,
        "unique_stores":       unique_stores,
        "missing_product_pct": pct(missing_product),
        "missing_store_pct":   pct(missing_store),
        "zero_revenue_pct":    pct(zero_rev),
    }


def get_payment_stats(
    db: Session,
    from_date: Optional[date] = None,
    to_date: Optional[date] = None
):

    query = db.query(
        func.sum(Sale.cash_amount),
        func.sum(Sale.card_amount),
        func.sum(Sale.prepayment_amount),
        func.sum(Sale.advance_amount)
    )

    if from_date:
        query = query.filter(
            Sale.sale_date >= from_date
        )

    if to_date:
        query = query.filter(
            Sale.sale_date <= to_date
        )

    cash, card, prepayment, advance = query.one()

    return {
        "cash": float(cash or 0),
        "card": float(card or 0),
        "prepayment": float(prepayment or 0),
        "advance": float(advance or 0)
    }