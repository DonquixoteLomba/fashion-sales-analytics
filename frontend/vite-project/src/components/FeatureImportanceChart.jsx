import { useState } from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

const FEATURE_LABELS = {
  lag1:           "Выручка вчера (lag1)",
  lag7:           "Выручка 7д назад (lag7)",
  rolling_mean_7: "Скользящее среднее 7д",
  rolling_std_7:  "Скользящее откл. 7д",
  day_number:     "Номер дня",
  day_of_week:    "День недели",
  month:          "Месяц",
  week_of_year:   "Неделя года (1–52)",
  weekend:        "Выходной",
  dow_0:          "Пн",
  dow_1:          "Вт",
  dow_2:          "Ср",
  dow_3:          "Чт",
  dow_4:          "Пт",
  dow_5:          "Сб",
  dow_6:          "Вс",
};

const BAR_COLORS = [
  "#1976d2", "#1976d2", "#1976d2", "#1976d2",
  "#42a5f5", "#42a5f5", "#42a5f5", "#42a5f5",
  "#90caf9", "#90caf9", "#90caf9", "#90caf9",
  "#bbdefb", "#bbdefb", "#bbdefb",
];

function ImportanceTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const { feature, importance } = payload[0].payload;
  return (
    <div className="chart-tooltip">
      <p style={{ margin: 0, fontWeight: 600 }}>{FEATURE_LABELS[feature] || feature}</p>
      <p style={{ margin: "4px 0 0", color: "#1976d2" }}>
        Важность: {(importance * 100).toFixed(1)}%
      </p>
    </div>
  );
}

function FeatureImportanceChart({ importances, onLoad }) {
  const [loading, setLoading] = useState(false);

  const handleLoad = async () => {
    setLoading(true);
    try {
      await onLoad();
    } finally {
      setLoading(false);
    }
  };

  const data = importances
    ? importances.map((item) => ({
        ...item,
        label: FEATURE_LABELS[item.feature] || item.feature,
        pct: +(item.importance * 100).toFixed(1),
      }))
    : [];

  return (
    <div className="chart-section">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 12 }}>
        <h2 style={{ margin: 0 }}>Важность признаков (Random Forest)</h2>
        <button
          onClick={handleLoad}
          disabled={loading}
          className="forecast-btn"
          style={{ fontSize: 13, padding: "7px 14px" }}
        >
          {loading ? "Вычисление..." : "Рассчитать важность"}
        </button>
      </div>

      {!importances ? (
        <p style={{ color: "#6b7280", margin: "8px 0 0" }}>
          Нажмите «Рассчитать важность» для анализа признаков модели
        </p>
      ) : (
        <ResponsiveContainer width="100%" height={340}>
          <BarChart
            data={data}
            layout="vertical"
            margin={{ top: 4, right: 48, left: 160, bottom: 4 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} />
            <XAxis
              type="number"
              tickFormatter={(v) => `${v}%`}
              domain={[0, "auto"]}
            />
            <YAxis
              type="category"
              dataKey="label"
              width={155}
              tick={{ fontSize: 12 }}
            />
            <Tooltip content={<ImportanceTooltip />} />
            <Bar dataKey="pct" radius={[0, 4, 4, 0]}>
              {data.map((_, i) => (
                <Cell key={i} fill={BAR_COLORS[i] || "#bbdefb"} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

export default FeatureImportanceChart;
