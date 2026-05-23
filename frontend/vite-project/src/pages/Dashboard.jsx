import { useDashboardData } from "../hooks/useDashboardData";
import { ComparisonTooltip, ForecastTooltip } from "../components/ChartTooltips";

import KPIGrid from "../components/KPIGrid";
import ModelComparison from "../components/ModelComparison";
import Filters from "../components/Filters";
import ForecastControls from "../components/ForecastControls";
import ComparisonChart from "../components/ComparisonChart";
import ForecastChart from "../components/ForecastChart";
import SalesDynamicsChart from "../components/SalesDynamicsChart";
import StoreAnalyticsChart from "../components/StoreAnalyticsChart";
import PaymentAnalyticsChart from "../components/PaymentAnalyticsChart";
import TopProductsChart from "../components/TopProductsChart";
import CrossValidationChart from "../components/CrossValidationChart";
import FeatureImportanceChart from "../components/FeatureImportanceChart";
import AIAnalysis from "../components/AIAnalysis";
import EventsManager from "../components/EventsManager";

import "./Dashboard.css";

function Dashboard() {
  const {
    summary, comparisonData, forecastData,
    mae, mape, rmse, modelMetrics,
    storeData, paymentStats, aiText, featureImportance, cvData,
    dynamicsData, dynamicsPeriod, topProducts,
    fromDate, setFromDate,
    toDate, setToDate,
    selectedModel, setSelectedModel,
    days, setDays,
    loadingForecast, loadingAI, cacheInfo,
    error, success,
    applyFilters, generateForecast, loadAI, loadModelMetrics,
    loadFeatureImportance, loadCrossValidation, changeDynamicsPeriod,
  } = useDashboardData();

  return (
    <div className="dashboard">
      <h1>📊 Fashion Sales Dashboard</h1>

      {error && <div className="error-message">{error}</div>}
      {success && <div className="success-message">{success}</div>}

      <KPIGrid summary={summary} mae={mae} mape={mape} rmse={rmse} />

      <SalesDynamicsChart
        data={dynamicsData}
        period={dynamicsPeriod}
        onPeriodChange={(p) => changeDynamicsPeriod(p, fromDate, toDate)}
      />

      <ModelComparison
        modelMetrics={modelMetrics}
        onLoad={loadModelMetrics}
      />

      <Filters
        fromDate={fromDate}
        toDate={toDate}
        setFromDate={setFromDate}
        setToDate={setToDate}
        applyFilters={applyFilters}
      />

      <EventsManager />

      <ForecastControls
        days={days}
        setDays={setDays}
        generateForecast={generateForecast}
        loading={loadingForecast}
        selectedModel={selectedModel}
        setSelectedModel={setSelectedModel}
        cacheInfo={cacheInfo}
      />

      <button onClick={loadAI} className="forecast-btn" disabled={loadingAI}>
        {loadingAI ? "Анализ..." : "🧠 AI-анализ графика"}
      </button>

      <ComparisonChart
        comparisonData={comparisonData}
        comparisonTooltip={ComparisonTooltip}
      />

      <ForecastChart
        forecastData={forecastData}
        forecastTooltip={ForecastTooltip}
        loading={loadingForecast}
      />

      <TopProductsChart topProducts={topProducts} />

      <StoreAnalyticsChart storeData={storeData} />

      <PaymentAnalyticsChart paymentStats={paymentStats} />

      <CrossValidationChart
        cvData={cvData}
        onLoad={loadCrossValidation}
      />

      <FeatureImportanceChart
        importances={featureImportance}
        onLoad={loadFeatureImportance}
      />

      <AIAnalysis aiText={aiText} />
    </div>
  );
}

export default Dashboard;
