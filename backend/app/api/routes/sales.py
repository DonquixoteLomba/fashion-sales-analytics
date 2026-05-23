import logging

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException,
    Query
)

from sqlalchemy.orm import Session

from app.db.session import get_db

logger = logging.getLogger(__name__)

from app.models.sale import Sale

from app.schemas.sale import (
    SaleResponse,
    UploadResponse
)

from app.services.sales_service import (
    process_sales_upload
)


router = APIRouter(
    prefix="/sales",
    tags=["Sales"]
)


@router.post(
    "/upload",
    response_model=UploadResponse
)
async def upload_sales(
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db)
):

    try:

        result = await process_sales_upload(
            db=db,
            files=files
        )

        return result

    except HTTPException:

        raise

    except Exception as e:

        db.rollback()

        logger.exception("Upload error")

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get(
    "/",
    response_model=list[SaleResponse]
)
def get_sales(
    limit: int = Query(100, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):

    sales = (
        db.query(Sale)
        .order_by(Sale.sale_date.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": sale.id,
            "sale_id": sale.sale_id,
            "datetime": sale.sale_date,
            "store_name": sale.store_name,
            "product_name": sale.product_name,
            "quantity": sale.quantity,
            "price": float(sale.price or 0),
            "revenue": float(
                sale.revenue
            ),
            "cash_amount": float(
                sale.cash_amount or 0
            ),
            "card_amount": float(
                sale.card_amount or 0
            ),
            "prepayment_amount": float(
                sale.prepayment_amount or 0
            ),
            "advance_amount": float(
                sale.advance_amount or 0
            )
        }
        for sale in sales
    ]


@router.delete("/clear")
def clear_sales(
    db: Session = Depends(get_db)
):

    deleted_rows = (
        db.query(Sale)
        .delete()
    )

    db.commit()

    return {
        "message": "All sales deleted",
        "rows_deleted": deleted_rows
    }


@router.delete("/id/{id}")
def delete_sale_by_id(
    id: int,
    db: Session = Depends(get_db)
):

    sale = (
        db.query(Sale)
        .filter(Sale.id == id)
        .first()
    )

    if not sale:

        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )

    db.delete(sale)

    db.commit()

    return {
        "message": "Sale deleted"
    }