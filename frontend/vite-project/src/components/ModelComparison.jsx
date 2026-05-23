import { useState } from "react";

const MODELS = [
  { key: "naive",             label: "Наивный прогноз", baseline: true },
  { key: "linear_regression", label: "Linear Regression" },
  { key: "ridge",             label: "Ridge Regression" },
  { key: "random_forest",     label: "Random Forest" },
  { key: "xgboost",           label: "XGBoost" },
  { key: "arima",             label: "SARIMA(1,1,1)(1,0,1,7)" },
];

function delta(value, baselineValue) {
  if (baselineValue === 0) return null;
  const pct = ((value - baselineValue) / baselineValue) * 100;
  return pct;
}

function DeltaBadge({ pct }) {
  if (pct === null) return null;
  const better = pct < 0;
  return (
    <span style={{
      marginLeft: 6,
      fontSize: 11,
      padding: "1px 5px",
      borderRadius: 4,
      background: better ? "#dcfce7" : "#fee2e2",
      color:      better ? "#166534" : "#991b1b",
      fontWeight: 600,
    }}>
      {better ? "" : "+"}{pct.toFixed(1)}%
    </span>
  );
}

function ModelComparison({ modelMetrics, onLoad }) {
  const [loading, setLoading] = useState(false);

  const handleLoad = async () => {
    setLoading(true);
    try {
      await onLoad();
    } finally {
      setLoading(false);
    }
  };

  // Строим строки: baseline отдельно, остальные сортируем по MAE
  const rows = modelMetrics
    ? (() => {
        const naive = modelMetrics["naive"];
        const nonBaseline = MODELS
          .filter((m) => !m.baseline)
          .map((m) => ({ ...m, metrics: modelMetrics[m.key] }))
          .sort((a, b) => a.metrics.mae - b.metrics.mae);

        return [
          ...nonBaseline,
          { key: "naive", label: "Наивный прогноз", baseline: true, metrics: naive },
        ];
      })()
    : [];

  // Минимальные значения по каждой метрике (среди всех строк)
  const minMae  = modelMetrics ? Math.min(...rows.map((r) => r.metrics.mae))  : null;
  const minRmse = modelMetrics ? Math.min(...rows.map((r) => r.metrics.rmse)) : null;
  const minMape = modelMetrics ? Math.min(...rows.map((r) => r.metrics.mape)) : null;

  const bestKey = modelMetrics
    ? rows.filter((r) => !r.baseline).sort((a, b) => a.metrics.mae - b.metrics.mae)[0]?.key
    : null;

  return (
    <div className="model-comparison">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
        <h2 style={{ margin: 0 }}>Сравнение ML-моделей</h2>
        <button
          onClick={handleLoad}
          disabled={loading}
          className="forecast-btn"
          style={{ fontSize: 13, padding: "7px 14px" }}
        >
          {loading ? "Вычисление..." : "Сравнить модели"}
        </button>
      </div>

      {modelMetrics ? (
        <table className="comparison-table">
          <thead>
            <tr>
              <th>Модель</th>
              <th>MAE</th>
              <th>RMSE</th>
              <th>MAPE</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(({ key, label, baseline, metrics }) => {
              const naiveMetrics = modelMetrics["naive"];
              const isBest = key === bestKey;

              return (
                <tr
                  key={key}
                  style={baseline
                    ? { background: "#f9fafb", color: "#6b7280", borderTop: "2px solid #e5e7eb" }
                    : isBest
                    ? { background: "#f0fdf4" }
                    : {}
                  }
                >
                  <td>
                    {label}
                    {baseline && (
                      <span style={{
                        marginLeft: 6, fontSize: 11,
                        background: "#e5e7eb", color: "#374151",
                        padding: "1px 6px", borderRadius: 4,
                      }}>
                        baseline
                      </span>
                    )}
                    {isBest && (
                      <span style={{
                        marginLeft: 6, fontSize: 11,
                        background: "#bbf7d0", color: "#14532d",
                        padding: "1px 6px", borderRadius: 4, fontWeight: 700,
                      }}>
                        лучшая
                      </span>
                    )}
                  </td>

                  {/* MAE */}
                  <td style={metrics.mae === minMae ? { fontWeight: 700, color: "#166534" } : {}}>
                    {Math.round(metrics.mae).toLocaleString()}
                    {!baseline && (
                      <DeltaBadge pct={delta(metrics.mae, naiveMetrics.mae)} />
                    )}
                  </td>

                  {/* RMSE */}
                  <td style={metrics.rmse === minRmse ? { fontWeight: 700, color: "#166534" } : {}}>
                    {Math.round(metrics.rmse).toLocaleString()}
                    {!baseline && (
                      <DeltaBadge pct={delta(metrics.rmse, naiveMetrics.rmse)} />
                    )}
                  </td>

                  {/* MAPE */}
                  <td style={metrics.mape === minMape ? { fontWeight: 700, color: "#166534" } : {}}>
                    {metrics.mape.toFixed(1)}%
                    {!baseline && (
                      <DeltaBadge pct={delta(metrics.mape, naiveMetrics.mape)} />
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      ) : (
        <p style={{ color: "#6b7280", margin: "8px 0 0" }}>
          Нажмите «Сравнить модели» для вычисления метрик
        </p>
      )}
    </div>
  );
}

export default ModelComparison;
