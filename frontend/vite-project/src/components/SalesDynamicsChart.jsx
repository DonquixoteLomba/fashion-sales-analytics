import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

const PERIODS = [
  { value: "day",   label: "День" },
  { value: "week",  label: "Неделя" },
  { value: "month", label: "Месяц" },
];

function formatPeriodDate(dateStr, period) {
  const [year, month, day] = dateStr.split("-").map(Number);
  if (period === "month") {
    const d = new Date(year, month - 1, day);
    return d.toLocaleDateString("ru-RU", { month: "short", year: "2-digit" });
  }
  return `${String(day).padStart(2, "0")}.${String(month).padStart(2, "0")}`;
}

function formatRevenue(value) {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}М`;
  if (value >= 1_000)     return `${(value / 1_000).toFixed(0)}К`;
  return value;
}

function DynamicsTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const { revenue, count } = payload[0].payload;
  return (
    <div className="chart-tooltip">
      <p style={{ margin: 0, fontWeight: 600 }}>{label}</p>
      <p style={{ margin: "3px 0 0" }}>
        Выручка: {Number(revenue).toLocaleString()} ₽
      </p>
      <p style={{ margin: "2px 0 0", color: "#6b7280", fontSize: 12 }}>
        Продаж: {count}
      </p>
    </div>
  );
}

function SalesDynamicsChart({ data, period, onPeriodChange }) {
  const chartData = data.map((item) => ({
    ...item,
    label: formatPeriodDate(item.date, period),
  }));

  const tickInterval =
    chartData.length > 60 ? Math.floor(chartData.length / 12) :
    chartData.length > 30 ? Math.floor(chartData.length / 8)  : 0;

  return (
    <div className="chart-section">
      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16 }}>
        <h2 style={{ margin: 0 }}>Динамика продаж</h2>

        <div style={{ display: "flex", gap: 4 }}>
          {PERIODS.map((p) => (
            <button
              key={p.value}
              onClick={() => onPeriodChange(p.value)}
              style={{
                padding: "6px 16px",
                borderRadius: 6,
                border: "1px solid",
                fontSize: 13,
                cursor: "pointer",
                transition: "all 0.15s",
                borderColor:   period === p.value ? "#1976d2" : "#d1d5db",
                background:    period === p.value ? "#1976d2" : "#fff",
                color:         period === p.value ? "#fff"    : "#374151",
                fontWeight:    period === p.value ? 600       : 400,
              }}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {chartData.length === 0 ? (
        <p style={{ color: "#6b7280" }}>Нет данных для выбранного периода</p>
      ) : (
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={chartData} margin={{ top: 4, right: 16, left: 8, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} />
            <XAxis
              dataKey="label"
              tick={{ fontSize: 12 }}
              interval={tickInterval}
            />
            <YAxis tickFormatter={formatRevenue} width={56} tick={{ fontSize: 12 }} />
            <Tooltip content={<DynamicsTooltip />} />
            <Bar
              dataKey="revenue"
              name="Выручка"
              fill="#1976d2"
              radius={[3, 3, 0, 0]}
              maxBarSize={48}
            />
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

export default SalesDynamicsChart;
