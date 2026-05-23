import { useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

const MODEL_OPTIONS = [
  { value: "ridge",             label: "Ridge Regression" },
  { value: "linear_regression", label: "Linear Regression" },
  { value: "random_forest",     label: "Random Forest" },
  { value: "xgboost",           label: "XGBoost" },
  { value: "naive",             label: "Наивный прогноз (baseline)" },
];

function CVTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="chart-tooltip">
      <p style={{ margin: 0, fontWeight: 600 }}>{label}</p>
      {payload.map((p) => (
        <p key={p.dataKey} style={{ margin: "3px 0 0", color: p.color }}>
          {p.name}: {Number(p.value).toLocaleString()}
        </p>
      ))}
    </div>
  );
}

function MetricSummary({ label, mean, std }) {
  return (
    <div style={{
      background: "#f9fafb",
      border: "1px solid #e5e7eb",
      borderRadius: 8,
      padding: "12px 16px",
      minWidth: 140,
      textAlign: "center",
    }}>
      <div style={{ fontSize: 12, color: "#6b7280", marginBottom: 4 }}>{label}</div>
      <div style={{ fontSize: 20, fontWeight: 700, color: "#1e293b" }}>
        {Number(mean).toLocaleString()}
      </div>
      <div style={{ fontSize: 12, color: "#94a3b8" }}>± {Number(std).toLocaleString()}</div>
    </div>
  );
}

function CrossValidationChart({ cvData, onLoad }) {
  const [loading, setLoading] = useState(false);
  const [selectedModel, setSelectedModel] = useState("ridge");

  const handleLoad = async () => {
    setLoading(true);
    try {
      await onLoad(selectedModel);
    } finally {
      setLoading(false);
    }
  };

  const chartData = cvData
    ? cvData.folds.map((f) => ({
        name:  `Фолд ${f.fold}`,
        MAE:   f.mae,
        RMSE:  f.rmse,
        train: f.train_size,
        test:  f.test_size,
      }))
    : [];

  return (
    <div className="chart-section">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12, flexWrap: "wrap", gap: 8 }}>
        <h2 style={{ margin: 0 }}>Кросс-валидация TimeSeriesSplit (5 фолдов)</h2>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <select
            value={selectedModel}
            onChange={(e) => setSelectedModel(e.target.value)}
            style={{
              padding: "7px 10px",
              borderRadius: 6,
              border: "1px solid #d1d5db",
              fontSize: 13,
              background: "#fff",
              cursor: "pointer",
            }}
          >
            {MODEL_OPTIONS.map((o) => (
              <option key={o.value} value={o.value}>{o.label}</option>
            ))}
          </select>
          <button
            onClick={handleLoad}
            disabled={loading}
            className="forecast-btn"
            style={{ fontSize: 13, padding: "7px 14px" }}
          >
            {loading ? "Вычисление..." : "Запустить CV"}
          </button>
        </div>
      </div>

      {!cvData ? (
        <p style={{ color: "#6b7280", margin: "8px 0 0" }}>
          Выберите модель и нажмите «Запустить CV» для оценки устойчивости
        </p>
      ) : (
        <>
          {/* Summary cards */}
          <div style={{ display: "flex", gap: 12, marginBottom: 20, flexWrap: "wrap" }}>
            <MetricSummary label="Средний MAE"  mean={cvData.mean_mae}  std={cvData.std_mae} />
            <MetricSummary label="Средний RMSE" mean={cvData.mean_rmse} std={cvData.std_rmse} />
            <MetricSummary label="Средний MAPE" mean={`${cvData.mean_mape.toFixed(1)}%`} std={`${cvData.std_mape.toFixed(1)}%`} />
          </div>

          {/* Per-fold chart */}
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={chartData} margin={{ top: 4, right: 16, left: 8, bottom: 4 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} />
              <XAxis dataKey="name" tick={{ fontSize: 13 }} />
              <YAxis tickFormatter={(v) => v.toLocaleString()} tick={{ fontSize: 12 }} />
              <Tooltip content={<CVTooltip />} />
              <Legend />
              <Bar dataKey="MAE"  name="MAE"  fill="#1976d2" radius={[4, 4, 0, 0]} />
              <Bar dataKey="RMSE" name="RMSE" fill="#ef5350" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>

          {/* Per-fold detail table */}
          <table className="comparison-table" style={{ marginTop: 16 }}>
            <thead>
              <tr>
                <th>Фолд</th>
                <th>Train</th>
                <th>Test</th>
                <th>MAE</th>
                <th>RMSE</th>
                <th>MAPE</th>
              </tr>
            </thead>
            <tbody>
              {cvData.folds.map((f) => (
                <tr key={f.fold}>
                  <td>{f.fold}</td>
                  <td>{f.train_size}</td>
                  <td>{f.test_size}</td>
                  <td>{Math.round(f.mae).toLocaleString()}</td>
                  <td>{Math.round(f.rmse).toLocaleString()}</td>
                  <td>{f.mape.toFixed(1)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}

export default CrossValidationChart;
