from fastapi import HTTPException
import pandas as pd
import io


REQUIRED_COLUMNS = {
    "№ Пров.",
    "Время",
    "Точка продаж",
    "Сумма нал.",
    "Сумма безнал.",
    "Сумма предоп.",
    "Сумма из аванса"
}

_COLUMN_DISPLAY = {
    "№ Пров.":        "Номер проводки",
    "Время":          "Дата/время",
    "Точка продаж":   "Точка продаж",
    "Сумма нал.":     "Сумма наличными",
    "Сумма безнал.":  "Сумма безналичными",
    "Сумма предоп.":  "Сумма предоплаты",
    "Сумма из аванса":"Сумма из аванса",
}

_AMOUNT_COLS = [
    "Сумма нал.",
    "Сумма безнал.",
    "Сумма предоп.",
    "Сумма из аванса",
]


def read_csv_with_encoding(contents: bytes) -> pd.DataFrame:
    last_error: Exception | None = None
    for enc in ("utf-8", "cp1251", "utf-8-sig"):
        try:
            return pd.read_csv(io.BytesIO(contents), encoding=enc)
        except UnicodeDecodeError:
            # Неподходящая кодировка — пробуем следующую
            continue
        except Exception as exc:
            # Файл читается, но структура сломана — сохраняем ошибку
            last_error = exc
            break

    if last_error is not None:
        raise HTTPException(
            status_code=400,
            detail=f"Ошибка при разборе CSV-файла: {last_error}"
        )

    raise HTTPException(
        status_code=400,
        detail=(
            "Не удалось прочитать CSV-файл. "
            "Проверьте кодировку файла — ожидается UTF-8 или CP1251"
        )
    )


def validate_csv(df: pd.DataFrame):
    if df.empty:
        raise HTTPException(
            status_code=400,
            detail="CSV-файл пуст — нет ни одной строки данных"
        )

    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        names = ", ".join(
            f'"{_COLUMN_DISPLAY.get(c, c)}"'
            for c in sorted(missing)
        )
        raise HTTPException(
            status_code=400,
            detail=f"В файле отсутствуют обязательные колонки: {names}"
        )

    return True


def validate_csv_data(df: pd.DataFrame) -> list[str]:
    """Возвращает список предупреждений (не критических ошибок)."""
    warnings = []

    # Неверный формат даты
    parsed = pd.to_datetime(df["Время"], errors="coerce", dayfirst=True, format="mixed")
    bad_dates = int(parsed.isna().sum())
    if bad_dates:
        warnings.append(
            f"Строк с неверным форматом даты (будут пропущены): {bad_dates}"
        )

    # Отрицательные суммы
    present_cols = [c for c in _AMOUNT_COLS if c in df.columns]
    for col in present_cols:
        neg = int(
            (pd.to_numeric(df[col], errors="coerce").fillna(0) < 0).sum()
        )
        if neg:
            display = _COLUMN_DISPLAY.get(col, col)
            warnings.append(
                f'Строк с отрицательной суммой в колонке "{display}": {neg}'
            )

    # Строки с нулевой суммой по всем колонкам
    if present_cols:
        amounts = df[present_cols].apply(
            pd.to_numeric, errors="coerce"
        ).fillna(0)
        zero_rows = int((amounts.sum(axis=1) == 0).sum())
        if zero_rows:
            warnings.append(
                f"Строк с нулевой суммой по всем колонкам: {zero_rows}"
            )

    return warnings


def validate_file_size(file_size: int, max_size_mb: int = 50):
    if file_size > max_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Файл слишком большой. "
                f"Максимальный размер: {max_size_mb} МБ"
            )
        )
    return True


def validate_file_extension(filename: str):
    ext = filename.lower().split(".")[-1]
    if ext not in ("csv", "pdf"):
        raise HTTPException(
            status_code=400,
            detail=(
                f"Неподдерживаемый формат файла: .{ext}. "
                f"Допустимые форматы: CSV, PDF"
            )
        )
    return True
