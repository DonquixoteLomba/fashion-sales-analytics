import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
  ResponsiveContainer,
  Cell,
} from "recharts";

const COLORS = [
  "#e53935", "#1976d2", "#388e3c",
  "#f57c00", "#7b1fa2", "#00838f",
];

function formatRevenue(value) {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}М`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(0)}К`;
  return value;
}

function StoreAnalyticsChart({ storeData }) {
  if (!storeData || storeData.length === 0) {
    return (
      <div className="chart-container">
        <h2>Выручка по точкам продаж</h2>
        <p style={{ color: "#6b7280" }}>Нет данных по точкам продаж</p>
      </div>
    );
  }

  return (
    <div className="chart-container">
      <h2>Выручка по точкам продаж</h2>
      <ResponsiveContainer width="100%" height={350}>
        <BarChart data={storeData} margin={{ bottom: 40 }}>
          <CartesianGrid stroke="#eee" />
          <XAxis
            dataKey="store_name"
            angle={-30}
            textAnchor="end"
            interval={0}
            tick={{ fontSize: 12 }}
          />
          <YAxis tickFormatter={formatRevenue} width={60} />
          <Tooltip formatter={(value) => value.toLocaleString()} />
          <Legend />
          <Bar dataKey="revenue" name="Выручка">
            {storeData.map((_, index) => (
              <Cell
                key={index}
                fill={COLORS[index % COLORS.length]}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default StoreAnalyticsChart;
