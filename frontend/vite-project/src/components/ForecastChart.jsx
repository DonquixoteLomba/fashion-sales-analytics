import {
  ComposedChart,
  Area,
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

function downloadCSV(forecastData) {
  const hasCI = forecastData[0]?.lower != null;
  const header = hasCI
    ? "Дата,Прогноз выручки,Нижняя граница,Верхняя граница"
    : "Дата,Прогноз выручки";
  const rows = forecastData.map((item) =>
    hasCI
      ? `${item.date},${item.predicted_revenue.toFixed(2)},${item.lower.toFixed(2)},${item.upper.toFixed(2)}`
      : `${item.date},${item.predicted_revenue.toFixed(2)}`
  );
  const blob = new Blob(["﻿" + [header, ...rows].join("\n")], {
    type: "text/csv;charset=utf-8;",
  });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `forecast_${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

function ForecastChart({ forecastData, forecastTooltip, loading }) {
  if (forecastData.length === 0) {
    return (
      <div className="chart-container">
        <h2>Будущий прогноз</h2>
        <p style={{ color: "#6b7280" }}>
          {loading
            ? "Считаем прогноз..."
            : "Нажмите «Сгенерировать прогноз» для получения данных"}
        </p>
      </div>
    );
  }

  const hasCI = forecastData[0]?.lower != null;

  // Stacked-area trick: нижняя прозрачная база + верхняя цветная полоса = лента CI
  const chartData = hasCI
    ? forecastData.map((item) => ({
        ...item,
        ci_base:  item.lower,
        ci_width: item.upper - item.lower,
      }))
    : forecastData;

  return (
    <div className="chart-container">
      {loading && (
        <div className="chart-loading-overlay">
          <div className="overlay-spinner" />
          <span>Пересчитываем прогноз...</span>
        </div>
      )}

      <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 8 }}>
        <div>
          <h2 style={{ margin: 0 }}>Будущий прогноз</h2>
          {hasCI && (
            <span style={{ fontSize: 12, color: "#6b7280" }}>
              Доверительный интервал 90% (Random Forest)
            </span>
          )}
        </div>
        <button
          onClick={() => downloadCSV(forecastData)}
          className="forecast-btn"
          style={{ fontSize: 13, padding: "7px 14px" }}
        >
          Скачать прогноз (CSV)
        </button>
      </div>

      <ResponsiveContainer width="100%" height={350}>
        <ComposedChart data={chartData}>
          <defs>
            <linearGradient id="ciGradient" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%"   stopColor="#e53935" stopOpacity={0.18} />
              <stop offset="100%" stopColor="#e53935" stopOpacity={0.05} />
            </linearGradient>
          </defs>

          <CartesianGrid stroke="#eee" />
          <XAxis dataKey="date" tickFormatter={formatDate} tick={{ fontSize: 12 }} />
          <YAxis tickFormatter={formatRevenue} width={60} />
          <Tooltip content={forecastTooltip} />
          <Legend />

          {hasCI && (
            <>
              {/* Прозрачная база — «приподнимает» цветную полосу до уровня lower */}
              <Area
                type="monotone"
                dataKey="ci_base"
                stackId="ci"
                fill="transparent"
                stroke="none"
                legendType="none"
                name=" "
                dot={false}
                activeDot={false}
                isAnimationActive={false}
              />
              {/* Цветная полоса между lower и upper */}
              <Area
                type="monotone"
                dataKey="ci_width"
                stackId="ci"
                fill="url(#ciGradient)"
                stroke="none"
                name="Доверит. интервал 90%"
                dot={false}
                activeDot={false}
                isAnimationActive={false}
              />
            </>
          )}

          <Line
            type="monotone"
            dataKey="predicted_revenue"
            stroke="#e53935"
            strokeWidth={2.5}
            dot={{ r: 4 }}
            name="Прогноз"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}

export default ForecastChart;
