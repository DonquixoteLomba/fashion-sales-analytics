from sqlalchemy import (
    and_,
    case,
    CheckConstraint,
    Column,
    DateTime,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func
)

from sqlalchemy.ext.hybrid import hybrid_property

from app.db.base import Base

from datetime import datetime, timezone

from decimal import Decimal


class Sale(Base):

    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, index=True)

    sale_id = Column(
        String(100),
        index=True,
        nullable=False
    )

    sale_date = Column(
        DateTime(timezone=True),
        index=True,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    # товарные данные
    product_name = Column(
        String(255),
        nullable=True
    )

    quantity = Column(
        Integer,
        nullable=True
    )

    price = Column(
        Numeric(12, 2),
        nullable=True
    )

    # НОВОЕ
    store_name = Column(
        String(255),
        nullable=True
    )

    cash_amount = Column(
        Numeric(12, 2),
        nullable=False,
        default=0
    )

    card_amount = Column(
        Numeric(12, 2),
        nullable=False,
        default=0
    )

    prepayment_amount = Column(
        Numeric(12, 2),
        nullable=False,
        default=0
    )

    advance_amount = Column(
        Numeric(12, 2),
        nullable=False,
        default=0
    )

    __table_args__ = (

        CheckConstraint(
            'quantity >= 0'
        ),

        CheckConstraint(
            'price >= 0'
        ),

        CheckConstraint(
            'cash_amount >= 0'
        ),

        CheckConstraint(
            'card_amount >= 0'
        ),

        CheckConstraint(
            'prepayment_amount >= 0'
        ),

        CheckConstraint(
            'advance_amount >= 0'
        ),

        UniqueConstraint(
            'sale_id',
            'sale_date',
            name='unique_sale'
        ),
    )

    @hybrid_property
    def revenue(self):

        # если есть quantity и price — используем их
        if (
            self.quantity is not None
            and self.price is not None
        ):
            return self.quantity * self.price

        # retail finance fallback
        return (
            Decimal(self.cash_amount or 0)
            + Decimal(self.card_amount or 0)
            + Decimal(self.prepayment_amount or 0)
            + Decimal(self.advance_amount or 0)
        )

    @revenue.expression
    def revenue(cls):
        return case(
            (
                and_(
                    cls.quantity != None,
                    cls.price != None
                ),
                cls.quantity * cls.price
            ),
            else_=(
                func.coalesce(cls.cash_amount, 0)
                + func.coalesce(cls.card_amount, 0)
                + func.coalesce(cls.prepayment_amount, 0)
                + func.coalesce(cls.advance_amount, 0)
            )
        )
    def __repr__(self):

        return (
            f"<Sale("
            f"id={self.id}, "
            f"sale_id='{self.sale_id}', "
            f"date={self.sale_date}, "
            f"store='{self.store_name}'"
            f")>"
        )