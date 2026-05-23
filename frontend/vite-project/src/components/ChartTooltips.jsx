export function ComparisonTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const item = payload[0].payload;
  return (
    <div className="custom-tooltip">
      <div><strong>{label}</strong></div>
      {item.is_anomaly && (
        <div style={{ color: "#e53935", fontWeight: 600, fontSize: 12, marginBottom: 4 }}>
          ⚠ Аномалия (отклонение &gt; 2σ)
        </div>
      )}
      <div>Факт: {Math.round(item.actual).toLocaleString()}</div>
      <div>Прогноз: {Math.round(item.predicted).toLocaleString()}</div>
      {item.event && (
        <div style={{ marginTop: 4, color: "#ffd54f" }}>
          📌 {item.event}
        </div>
      )}
    </div>
  );
}

export function ForecastTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  const item = payload[0].payload;
  return (
    <div className="custom-tooltip">
      <div><strong>{label}</strong></div>
      <div>Прогноз: {Math.round(item.predicted_revenue).toLocaleString()}</div>
      {item.lower != null && item.upper != null && (
        <div style={{ marginTop: 4, color: "#9ca3af", fontSize: 12 }}>
          Интервал: {Math.round(item.lower).toLocaleString()} – {Math.round(item.upper).toLocaleString()}
        </div>
      )}
    </div>
  );
}
