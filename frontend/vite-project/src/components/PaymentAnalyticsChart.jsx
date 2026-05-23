import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

const COLORS = ["#e53935", "#1976d2", "#388e3c", "#f57c00"];

const PAYMENT_LABELS = [
  { key: "cash",       name: "Наличные" },
  { key: "card",       name: "Безнал" },
  { key: "prepayment", name: "Предоплата" },
  { key: "advance",    name: "Аванс" },
];

function PaymentAnalyticsChart({ paymentStats }) {
  if (!paymentStats) return null;

  const data = PAYMENT_LABELS
    .map(({ key, name }) => ({
      name,
      value: paymentStats[key] || 0,
    }))
    .filter((item) => item.value > 0);

  if (data.length === 0) {
    return (
      <div className="chart-container">
        <h2>Структура оплат</h2>
        <p style={{ color: "#6b7280" }}>Нет данных об оплатах</p>
      </div>
    );
  }

  return (
    <div className="chart-container">
      <h2>Структура оплат</h2>
      <ResponsiveContainer width="100%" height={350}>
        <PieChart>
          <Pie
            data={data}
            dataKey="value"
            nameKey="name"
            outerRadius={120}
            label={({ name, percent }) =>
              `${name}: ${(percent * 100).toFixed(1)}%`
            }
          >
            {data.map((_, index) => (
              <Cell
                key={index}
                fill={COLORS[index % COLORS.length]}
              />
            ))}
          </Pie>
          <Tooltip
            formatter={(value) => value.toLocaleString()}
          />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

export default PaymentAnalyticsChart;
