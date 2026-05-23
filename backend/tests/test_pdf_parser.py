import pytest
from app.services.pdf_parser_service import parse_money


class TestParseMoney:
    def test_simple_decimal(self):
        assert parse_money("100,50") == pytest.approx(100.50)

    def test_with_space_thousands(self):
        assert parse_money("1 000,00") == pytest.approx(1000.00)

    def test_with_nbsp_thousands(self):
        # \xa0 — неразрывный пробел из PDF
        assert parse_money("2\xa0500,75") == pytest.approx(2500.75)

    def test_zero(self):
        assert parse_money("0,00") == pytest.approx(0.0)

    def test_large_amount(self):
        assert parse_money("1 234 567,89") == pytest.approx(1_234_567.89)

    def test_invalid_string_returns_zero(self):
        assert parse_money("abc") == 0.0

    def test_empty_string_returns_zero(self):
        assert parse_money("") == 0.0

    def test_none_like_value_returns_zero(self):
        assert parse_money("None") == 0.0

    def test_comma_as_decimal_separator(self):
        # Русский формат: запятая как разделитель дробной части
        assert parse_money("99,99") == pytest.approx(99.99)
