function KPIGrid({ summary, mae, mape, rmse }) {
  if (!summary) return null;

  const cards = [
    {
      label: "Общая выручка",
      value: Number(summary.total_revenue).toLocaleString(),
      accent: true,
    },
    {
      label: "Всего продаж",
      value: summary.total_sales.toLocaleString(),
    },
    {
      label: "MAE",
      value: mae !== null ? Math.round(mae).toLocaleString() : "—",
      hint: "Средняя абсолютная ошибка",
    },
    {
      label: "RMSE",
      value: rmse !== null ? Math.round(rmse).toLocaleString() : "—",
      hint: "Среднеквадратичная ошибка",
    },
    {
      label: "MAPE",
      value: mape !== null ? `${mape.toFixed(1)}%` : "—",
      hint: "Средняя абсолютная ошибка в %",
    },
  ];

  return (
    <div className="kpi-grid">
      {cards.map(({ label, value, accent, hint }) => (
        <div className="kpi-card" key={label} title={hint || ""}>
          <h4>{label}</h4>
          <h2 className={accent ? "revenue" : ""}>{value}</h2>
        </div>
      ))}
    </div>
  );
}

export default KPIGrid;
