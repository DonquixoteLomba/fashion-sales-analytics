from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class SaleResponse(BaseModel):

    id: int

    sale_id: str

    datetime: datetime

    store_name: Optional[str] = None

    product_name: Optional[str] = None

    quantity: Optional[int] = None

    price: float = 0

    revenue: float

    cash_amount: float = 0

    card_amount: float = 0

    prepayment_amount: float = 0

    advance_amount: float = 0

    class Config:
        from_attributes = True


class UploadResponse(BaseModel):

    files_processed: int

    inserted: int

    skipped_duplicates: int

    warnings: list[str] = []