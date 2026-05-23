import io
import logging
from datetime import datetime

import pandas as pd

from fastapi import UploadFile, HTTPException
from sqlalchemy.orm import Session

from app.models.sale import Sale

from app.services.pdf_parser_service import (
    parse_pdf_text
)

from app.utils.file_validators import (
    validate_csv,
    validate_csv_data,
    validate_file_size,
    validate_file_extension,
    read_csv_with_encoding,
)


logger = logging.getLogger(__name__)


async def process_sales_upload(
    db: Session,
    files: list[UploadFile]
):

    all_sales = []
    all_warnings: list[str] = []
    total_files = 0

    for file in files:

        contents = await file.read()

        validate_file_size(len(contents))

        validate_file_extension(file.filename)

        filename = file.filename.lower()

        total_files += 1

        # =========================
        # CSV
        # =========================
        if filename.endswith(".csv"):

            df = read_csv_with_encoding(contents)

            validate_csv(df)

            file_warnings = validate_csv_data(df)

            csv_sales, row_errors = process_csv_sales(df)

            if row_errors:
                file_warnings.append(
                    f"Строк пропущено из-за ошибок разбора: {row_errors}"
                )

            if file_warnings:
                prefixed = [
                    f"[{file.filename}] {w}"
                    for w in file_warnings
                ]
                all_warnings.extend(prefixed)

            all_sales.extend(csv_sales)

        # =========================
        # PDF
        # =========================
        elif filename.endswith(".pdf"):

            parsed_rows = parse_pdf_text(
                contents
            )

            pdf_sales = process_pdf_sales(
                parsed_rows
            )

            all_sales.extend(pdf_sales)

    if not all_sales:

        raise HTTPException(
            status_code=400,
            detail="No valid sales data found"
        )

    inserted, skipped = save_sales(
        db=db,
        sales=all_sales
    )

    return {
        "files_processed": total_files,
        "inserted": inserted,
        "skipped_duplicates": skipped,
        "warnings": all_warnings,
    }


def _parse_amount(value) -> float:
    """
    Парсит денежную сумму из российских кассовых выгрузок.

    Поддерживаемые форматы:
      "1 234,56"  → 1234.56  (пробел-разделитель тысяч, запятая-десятичная)
      "1234,56"   → 1234.56  (запятая-десятичная)
      "1234.56"   → 1234.56  (точка-десятичная)
      "0,00"      → 0.0
      ""  / None  → 0.0

    float("1 234,56") → ValueError — стандартный float не понимает
    российский формат, поэтому нужен этот хелпер.
    """
    if value is None:
        return 0.0
    s = str(value).strip()
    if not s or s.lower() == "nan":
        return 0.0
    # Убираем разделители тысяч: пробел, неразрывный пробел, тонкий пробел
    s = s.replace("\xa0", "").replace(" ", "").replace(" ", "")
    # Заменяем запятую-десятичную на точку
    s = s.replace(",", ".")
    try:
        return float(s)
    except (ValueError, TypeError):
        return 0.0


def process_csv_sales(df: pd.DataFrame) -> tuple[list, int]:

    sales = []
    error_count = 0

    for _, row in df.iterrows():

        try:

            sale_date = pd.to_datetime(
                row["Время"],
                errors="coerce",
                dayfirst=True
            )

            if pd.isna(sale_date):
                continue

            cash_amount        = _parse_amount(row["Сумма нал."])
            card_amount        = _parse_amount(row["Сумма безнал."])
            prepayment_amount  = _parse_amount(row["Сумма предоп."])
            advance_amount     = _parse_amount(row["Сумма из аванса"])

            total_amount = (
                cash_amount
                + card_amount
                + prepayment_amount
                + advance_amount
            )

            sales.append(
                Sale(
                    sale_id=str(row["№ Пров."]),
                    sale_date=sale_date,
                    store_name=str(
                        row["Точка продаж"]
                    ),
                    product_name="Retail Sale",
                    quantity=1,
                    price=total_amount,
                    cash_amount=cash_amount,
                    card_amount=card_amount,
                    prepayment_amount=prepayment_amount,
                    advance_amount=advance_amount
                )
            )

        except Exception:

            logger.warning("CSV row processing error", exc_info=True)
            error_count += 1
            continue

    return sales, error_count


def process_pdf_sales(parsed_rows: list):

    sales = []

    for row in parsed_rows:

        try:

            sale_date = pd.to_datetime(
                row["datetime"],
                errors="coerce",
                dayfirst=True
            )

            if pd.isna(sale_date):
                continue

            sales.append(
                Sale(
                    sale_id=row["sale_id"],
                    sale_date=sale_date,
                    store_name=row["store_name"],
                    product_name=row["product_name"],
                    quantity=row["quantity"],
                    price=row["price"],
                    cash_amount=row["cash_amount"],
                    card_amount=row["card_amount"],
                    prepayment_amount=row[
                        "prepayment_amount"
                    ],
                    advance_amount=row[
                        "advance_amount"
                    ]
                )
            )

        except Exception:

            logger.exception(
                "PDF row processing error"
            )

            continue

    return sales


def _strip_tz(dt) -> datetime:
    """
    Нормализует datetime к naive (без timezone) для надёжного сравнения.

    SQLite хранит даты без временной зоны и возвращает naive datetime.
    pandas Timestamp из CSV тоже naive, но при наличии UTC-суффикса в
    данных может стать aware. Приводим оба к одному формату, чтобы
    избежать TypeError при сравнении naive == aware.
    """
    if isinstance(dt, pd.Timestamp):
        dt = dt.to_pydatetime()
    if isinstance(dt, datetime) and dt.tzinfo is not None:
        return dt.replace(tzinfo=None)
    return dt


def save_sales(
    db: Session,
    sales: list[Sale]
):

    existing_keys = {
        (sale_id, _strip_tz(sale_date))
        for sale_id, sale_date in db.query(
            Sale.sale_id,
            Sale.sale_date
        ).all()
    }

    new_sales = []

    skipped = 0

    # уже существующие + уже встреченные
    seen_keys = set(existing_keys)

    for sale in sales:

        key = (
            sale.sale_id,
            _strip_tz(sale.sale_date),
        )

        # duplicate
        if key in seen_keys:

            skipped += 1

            continue

        # помечаем как уже встреченный
        seen_keys.add(key)

        new_sales.append(sale)

    if new_sales:

        db.add_all(new_sales)

        db.commit()

    return len(new_sales), skipped