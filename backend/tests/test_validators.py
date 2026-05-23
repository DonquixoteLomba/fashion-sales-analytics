import pytest
import pandas as pd
from fastapi import HTTPException

from app.utils.file_validators import (
    validate_csv,
    validate_csv_data,
    validate_file_size,
    validate_file_extension,
    read_csv_with_encoding,
)


def _valid_df():
    return pd.DataFrame({
        "№ Пров.":        ["001", "002"],
        "Время":          ["01.01.2024 10:00", "02.01.2024 11:00"],
        "Точка продаж":   ["Магазин A", "Магазин B"],
        "Сумма нал.":     [100.0, 200.0],
        "Сумма безнал.":  [0.0, 50.0],
        "Сумма предоп.":  [0.0, 0.0],
        "Сумма из аванса":[0.0, 0.0],
    })


class TestValidateCsv:
    def test_valid_df_passes(self):
        assert validate_csv(_valid_df()) is True

    def test_empty_df_raises(self):
        with pytest.raises(HTTPException) as exc:
            validate_csv(pd.DataFrame())
        assert exc.value.status_code == 400
        assert "пуст" in exc.value.detail

    def test_missing_one_column_raises(self):
        df = _valid_df().drop(columns=["Время"])
        with pytest.raises(HTTPException) as exc:
            validate_csv(df)
        assert exc.value.status_code == 400
        assert "колонки" in exc.value.detail
        assert "Дата/время" in exc.value.detail   # human-readable name

    def test_missing_several_columns_raises(self):
        df = pd.DataFrame({"random_col": [1, 2]})
        with pytest.raises(HTTPException) as exc:
            validate_csv(df)
        assert exc.value.status_code == 400


class TestValidateCsvData:
    def test_clean_data_no_warnings(self):
        assert validate_csv_data(_valid_df()) == []

    def test_bad_date_produces_warning(self):
        df = _valid_df()
        df.loc[0, "Время"] = "не-дата"
        warnings = validate_csv_data(df)
        assert any("дат" in w.lower() for w in warnings)

    def test_negative_amount_produces_warning(self):
        df = _valid_df()
        df.loc[0, "Сумма нал."] = -500.0
        warnings = validate_csv_data(df)
        assert any("отрицательной" in w for w in warnings)

    def test_all_zero_revenue_produces_warning(self):
        df = _valid_df()
        for col in ["Сумма нал.", "Сумма безнал.", "Сумма предоп.", "Сумма из аванса"]:
            df[col] = 0.0
        warnings = validate_csv_data(df)
        assert any("нулевой" in w for w in warnings)

    def test_multiple_warnings_possible(self):
        df = _valid_df()
        df.loc[0, "Время"] = "bad"
        df.loc[1, "Сумма безнал."] = -10.0
        warnings = validate_csv_data(df)
        assert len(warnings) >= 2


class TestValidateFileSize:
    def test_small_file_passes(self):
        assert validate_file_size(1024) is True

    def test_exactly_at_limit_passes(self):
        assert validate_file_size(50 * 1024 * 1024) is True

    def test_over_limit_raises(self):
        with pytest.raises(HTTPException) as exc:
            validate_file_size(50 * 1024 * 1024 + 1)
        assert exc.value.status_code == 400
        assert "большой" in exc.value.detail

    def test_custom_limit(self):
        with pytest.raises(HTTPException):
            validate_file_size(2 * 1024 * 1024, max_size_mb=1)


class TestValidateFileExtension:
    def test_csv_lowercase_passes(self):
        assert validate_file_extension("data.csv") is True

    def test_csv_uppercase_passes(self):
        assert validate_file_extension("DATA.CSV") is True

    def test_pdf_passes(self):
        assert validate_file_extension("report.pdf") is True

    def test_xlsx_raises(self):
        with pytest.raises(HTTPException) as exc:
            validate_file_extension("data.xlsx")
        assert exc.value.status_code == 400
        assert "xlsx" in exc.value.detail

    def test_txt_raises(self):
        with pytest.raises(HTTPException):
            validate_file_extension("data.txt")

    def test_no_extension_raises(self):
        with pytest.raises(HTTPException):
            validate_file_extension("no_extension")


class TestReadCsvWithEncoding:
    def test_utf8(self):
        content = "col1,col2\n1,2\n3,4".encode("utf-8")
        df = read_csv_with_encoding(content)
        assert list(df.columns) == ["col1", "col2"]
        assert len(df) == 2

    def test_cp1251_cyrillic(self):
        content = "Название,Сумма\nТовар,100".encode("cp1251")
        df = read_csv_with_encoding(content)
        assert len(df) == 1

    def test_utf8_sig_bom(self):
        content = "col1,col2\n1,2".encode("utf-8-sig")
        df = read_csv_with_encoding(content)
        assert len(df) == 1
