import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
  ResponsiveContainer,
} from "recharts";

function formatDate(dateStr) {
  if (!dateStr) return "";
  const parts = dateStr.split("-");
  if (parts.length !== 3) return dateStr;
  return `${parts[2]}.${parts[1]}`;
}

function formatRevenue(value) {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}М`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(0)}К`;
  return value;
}

// Кастомная точка: красный круг для аномалий, ничего — для обычных дней
function AnomalyDot(props) {
  const { cx, cy, payload } = props;
  if (!payload?.is_anomaly) return null;
  return (
    <circle
      cx={cx}
      cy={cy}
      r={5}
      fill="#e53935"
      stroke="#fff"
      strokeWidth={1.5}
    />
  );
}

function ComparisonChart({ comparisonData, comparisonTooltip }) {
  if (comparisonData.length === 0) {
    return (
      <div className="chart-container">
        <h2>Факт vs Прогноз</h2>
        <p style={{ color: "#6b7280" }}>Сначала сгенерируйте прогноз</p>
      </div>
    );
  }

  const anomalyCount = comparisonData.filter((d) => d.is_anomaly).length;

  return (
    <div className="chart-container">
      <div style={{ display: "flex", alignItems: "baseline", gap: 12, marginBottom: 8 }}>
        <h2 style={{ margin: 0 }}>Факт vs Прогноз</h2>
        {anomalyCount > 0 && (
          <span style={{ fontSize: 13, color: "#e53935", fontWeight: 600 }}>
            ⚠ {anomalyCount} {anomalyCount === 1 ? "аномалия" : "аномалии"} (2σ)
          </span>
        )}
      </div>
      <ResponsiveContainer width="100%" height={350}>
        <LineChart data={comparisonData}>
          <CartesianGrid stroke="#eee" />
          <XAxis
            dataKey="date"
            tickFormatter={formatDate}
            interval={Math.max(1, Math.floor(comparisonData.length / 12))}
            tick={{ fontSize: 12 }}
          />
          <YAxis tickFormatter={formatRevenue} width={60} />
          <Tooltip content={comparisonTooltip} />
          <Legend />
          <Line
            type="monotone"
            dataKey="actual"
            stroke="#111827"
            strokeWidth={2}
            dot={<AnomalyDot />}
            activeDot={{ r: 4 }}
            name="Факт"
          />
          <Line
            type="monotone"
            dataKey="predicted"
            stroke="#e53935"
            strokeWidth={2}
            dot={false}
            strokeDasharray="5 3"
            name="Прогноз"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

export default ComparisonChart;
