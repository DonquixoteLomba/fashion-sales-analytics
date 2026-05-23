import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
  ResponsiveContainer,
} from "recharts";

const COLORS = ["#1976d2", "#1e88e5", "#42a5f5", "#64b5f6", "#90caf9",
                 "#bbdefb", "#e3f2fd", "#0d47a1", "#1565c0", "#1976d2"];

function formatRevenue(value) {
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}М`;
  if (value >= 1_000)     return `${(value / 1_000).toFixed(0)}К`;
  return value;
}

function ProductTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  const { product_name, revenue, count } = payload[0].payload;
  return (
    <div className="chart-tooltip">
      <p style={{ margin: 0, fontWeight: 600 }}>{product_name}</p>
      <p style={{ margin: "3px 0 0" }}>
        Выручка: {Number(revenue).toLocaleString()} ₽
      </p>
      <p style={{ margin: "2px 0 0", color: "#6b7280", fontSize: 12 }}>
        Продаж: {count}
      </p>
    </div>
  );
}

function TopProductsChart({ topProducts }) {
  if (!topProducts || topProducts.length === 0) {
    return (
      <div className="chart-section">
        <h2>Топ-5 товаров по выручке</h2>
        <p style={{ color: "#6b7280" }}>Нет данных о товарах</p>
      </div>
    );
  }

  // Сортируем по возрастанию — recharts рисует снизу вверх,
  // так самый крупный товар окажется наверху
  const sorted = [...topProducts].sort((a, b) => a.revenue - b.revenue);

  // Обрезаем длинные названия для оси Y
  const tickFormatter = (name) =>
    name.length > 28 ? name.slice(0, 26) + "…" : name;

  return (
    <div className="chart-section">
      <h2>Топ-5 товаров по выручке</h2>
      <ResponsiveContainer width="100%" height={sorted.length * 52 + 40}>
        <BarChart
          data={sorted}
          layout="vertical"
          margin={{ top: 4, right: 64, left: 8, bottom: 4 }}
        >
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis
            type="number"
            tickFormatter={formatRevenue}
            tick={{ fontSize: 12 }}
          />
          <YAxis
            type="category"
            dataKey="product_name"
            width={200}
            tick={{ fontSize: 12 }}
            tickFormatter={tickFormatter}
          />
          <Tooltip content={<ProductTooltip />} />
          <Bar dataKey="revenue" name="Выручка" radius={[0, 4, 4, 0]}>
            {sorted.map((_, i) => (
              <Cell key={i} fill={COLORS[i % COLORS.length]} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

export default TopProductsChart;
