import io
import re
import pdfplumber
import logging

logger = logging.getLogger(__name__)


def parse_money(value: str) -> float:

    value = (
        value.replace(" ", "")
        .replace("\xa0", "")
        .replace(",", ".")
    )

    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0


def parse_pdf_text(pdf_bytes: bytes):

    rows = []

    with pdfplumber.open(
        io.BytesIO(pdf_bytes)
    ) as pdf:

        for page in pdf.pages:

            text = page.extract_text()

            if not text:
                continue

            lines = text.split("\n")

            for line in lines:

                line = line.strip()

                if (
                    not line
                    or line.startswith("Итого")
                    or "№ Пров." in line
                    or "Сумма скидок" in line
                    or "Cоздал:" in line
                ):
                    continue

                try:

                    # ID
                    sale_match = re.match(
                        r"^(\d+)",
                        line
                    )

                    if not sale_match:
                        continue

                    sale_id = sale_match.group(1)

                    # DATETIME
                    dt_match = re.search(
                        r"(\d{2}\.\d{2}\.\d{4}\s+\d{2}:\d{2})",
                        line
                    )

                    if not dt_match:
                        continue

                    datetime_str = dt_match.group(1)

                    # STORE
                    # Стоп-маркеры — слова, которые идут ПОСЛЕ названия магазина
                    # в кассовом PDF (тип транзакции, вид продажи и т.д.).
                    # Всё что совпадает с этими маркерами — не часть названия.
                    _STORE_STOP = (
                        r"Розничн"          # Розничная продажа
                        r"|Нерег"           # Нерегулярная продажа
                        r"|НР\b"            # аббревиатура «НР»
                        r"|Возврат"         # возврат товара
                        r"|Продажа"         # тип «Продажа»
                        r"|Ввод\s+остатков" # ввод остатков
                        r"|Списание"        # списание
                        r"|Инвентар"        # инвентаризация
                    )

                    store_match = re.search(
                        rf"\d{{2}}:\d{{2}}\s+(.+?)\s+(?:{_STORE_STOP})",
                        line,
                        re.IGNORECASE,
                    )
                    if store_match:
                        store_name = store_match.group(1).strip()
                    else:
                        # Fallback: текст между временем и первой суммой
                        fallback = re.search(
                            r"\d{2}:\d{2}\s+(.+?)(?=\s+\d[\d\s]*,\d{2})",
                            line,
                        )
                        store_name = (
                            fallback.group(1).strip()
                            if fallback
                            else "Unknown Store"
                        )

                    # Дополнительная зачистка: убираем хвосты вида
                    # "НРеоглзн", "Нерег.прод", "Розн." и т.п.,
                    # которые могли просочиться через нестандартный формат PDF.
                    store_name = re.sub(
                        rf"\s+(?:{_STORE_STOP})\S*.*$",
                        "",
                        store_name,
                        flags=re.IGNORECASE,
                    ).strip()

                    if not store_name:
                        store_name = "Unknown Store"

                    logger.debug("PDF store parsed: %r | line: %r", store_name, line)

                    # MONEY
                    amounts = re.findall(
                        r"\d+,\d{2}",
                        line
                    )

                    amounts = [
                        parse_money(a)
                        for a in amounts
                    ]

                    if len(amounts) < 4:
                        continue

                    cash_amount = amounts[-4]
                    card_amount = amounts[-3]
                    prepayment_amount = amounts[-2]
                    advance_amount = amounts[-1]

                    total_amount = (
                        cash_amount
                        + card_amount
                        + prepayment_amount
                        + advance_amount
                    )

                    rows.append({
                        "sale_id": sale_id,
                        "datetime": datetime_str,
                        "store_name": store_name,
                        "product_name": "Retail Sale",
                        "quantity": 1,
                        "price": total_amount,
                        "cash_amount": cash_amount,
                        "card_amount": card_amount,
                        "prepayment_amount": prepayment_amount,
                        "advance_amount": advance_amount
                    })

                except Exception as e:

                    logger.warning(
                        f"PDF parse error: {line}"
                    )

                    logger.warning(str(e))

                    continue

    return rows