import pytest
import numpy as np
from app.ml.metrics import calculate_mae, calculate_mape, calculate_rmse


class TestCalculateMae:
    def test_perfect_prediction_is_zero(self):
        assert calculate_mae([100, 200, 300], [100, 200, 300]) == pytest.approx(0.0)

    def test_known_symmetric_error(self):
        # ошибки: +10 и -10 → MAE = 10
        assert calculate_mae([100, 200], [110, 190]) == pytest.approx(10.0)

    def test_single_point(self):
        assert calculate_mae([500], [450]) == pytest.approx(50.0)

    def test_numpy_arrays(self):
        y_true = np.array([1.0, 2.0, 3.0])
        y_pred = np.array([1.5, 2.5, 3.5])
        assert calculate_mae(y_true, y_pred) == pytest.approx(0.5)

    def test_returns_float(self):
        result = calculate_mae([100], [90])
        assert isinstance(result, float)


class TestCalculateMape:
    def test_perfect_prediction_is_zero(self):
        assert calculate_mape([100, 200], [100, 200]) == pytest.approx(0.0)

    def test_known_percentage(self):
        # 10% ошибка на 100 и 0% на 200 → MAPE = 5%
        assert calculate_mape([100, 200], [110, 200]) == pytest.approx(5.0, rel=0.01)

    def test_zeros_in_actual_are_skipped(self):
        # нулевые y_true пропускаются — не должно быть деления на ноль
        result = calculate_mape([0, 100], [10, 110])
        assert isinstance(result, float)
        assert result >= 0

    def test_all_zeros_returns_zero(self):
        assert calculate_mape([0, 0], [5, 5]) == pytest.approx(0.0)

    def test_result_in_percent(self):
        # 50% ошибка
        assert calculate_mape([100], [150]) == pytest.approx(50.0, rel=0.01)


class TestCalculateRmse:
    def test_perfect_prediction_is_zero(self):
        assert calculate_rmse([1, 2, 3], [1, 2, 3]) == pytest.approx(0.0)

    def test_known_value(self):
        # ошибки: [1, 1] → MSE = 1 → RMSE = 1
        assert calculate_rmse([0, 0], [1, 1]) == pytest.approx(1.0)

    def test_rmse_geq_mae(self):
        # RMSE всегда >= MAE (из неравенства RMS)
        y_true = [100, 200, 300, 150]
        y_pred = [110, 180, 320, 140]
        assert calculate_rmse(y_true, y_pred) >= calculate_mae(y_true, y_pred)

    def test_sensitive_to_outliers(self):
        # RMSE чувствителен к выбросам
        normal  = calculate_rmse([100, 100], [110, 110])
        outlier = calculate_rmse([100, 100], [110, 200])
        assert outlier > normal

    def test_returns_float(self):
        assert isinstance(calculate_rmse([1, 2], [2, 3]), float)
