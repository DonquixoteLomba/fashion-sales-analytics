function CacheBadge({ cacheInfo }) {
  if (!cacheInfo) return null;
  const { hit, elapsedMs } = cacheInfo;
  return (
    <span style={{
      fontSize: 12,
      padding: "3px 8px",
      borderRadius: 4,
      fontWeight: 600,
      background: hit ? "#dcfce7" : "#f1f5f9",
      color:      hit ? "#166534" : "#475569",
    }}>
      {hit ? `⚡ Кэш` : `⏱ ${Math.round(elapsedMs)} мс`}
    </span>
  );
}

function ForecastControls({
  days,
  setDays,
  generateForecast,
  loading,
  selectedModel,
  setSelectedModel,
  cacheInfo,
}) {

  return (

    <div className="controls">

      <label>Горизонт прогноза:</label>

      <select
        value={days}
        onChange={(e) => setDays(Number(e.target.value))}
        className="model-select"
      >
        <option value={7}>7 дней</option>
        <option value={14}>14 дней</option>
        <option value={30}>30 дней</option>
      </select>

      <select
        value={selectedModel}
        onChange={(e) =>
          setSelectedModel(e.target.value)
        }
        className="model-select"
      >

        <option value="naive">
          Наивный прогноз (baseline)
        </option>

        <option value="linear_regression">
          Linear Regression
        </option>

        <option value="ridge">
          Ridge Regression
        </option>

        <option value="random_forest">
          Random Forest
        </option>

        <option value="xgboost">
          XGBoost
        </option>

        <option value="arima">
          SARIMA(1,1,1)(1,0,1,7)
        </option>

      </select>

      <button
        onClick={generateForecast}
        disabled={loading}
        className="forecast-btn"
        style={{ display: "inline-flex", alignItems: "center" }}
      >
        {loading && <span className="spinner" />}
        {loading ? "Генерация..." : "Сгенерировать прогноз"}
      </button>

      <CacheBadge cacheInfo={cacheInfo} />

    </div>
  );
}

export default ForecastControls;
