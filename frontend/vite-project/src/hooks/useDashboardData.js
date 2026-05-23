import { useState, useEffect, useCallback } from "react";
import API from "../api";

function normalizeComparison(items) {
  return items.map((item, index) => ({
    ...item,
    index,
    dateLabel: item.date,
    timestamp: new Date(item.date).getTime() || null,
  }));
}

export function useDashboardData() {
  const [summary, setSummary] = useState(null);
  const [comparisonData, setComparisonData] = useState([]);
  const [forecastData, setForecastData] = useState([]);
  const [mae, setMae] = useState(null);
  const [mape, setMape] = useState(null);
  const [rmse, setRmse] = useState(null);
  const [modelMetrics, setModelMetrics] = useState(null);
  const [storeData, setStoreData] = useState([]);
  const [paymentStats, setPaymentStats] = useState(null);
  const [aiText, setAiText] = useState(null);
  const [featureImportance, setFeatureImportance] = useState(null);
  const [cvData, setCvData] = useState(null);
  const [dynamicsData, setDynamicsData] = useState([]);
  const [dynamicsPeriod, setDynamicsPeriod] = useState("day");
  const [topProducts, setTopProducts] = useState([]);

  const [fromDate, setFromDate] = useState("");
  const [toDate, setToDate] = useState("");
  const [selectedModel, setSelectedModel] = useState("ridge");
  const [days, setDays] = useState(7);

  const [loadingForecast, setLoadingForecast] = useState(false);
  const [loadingAI, setLoadingAI] = useState(false);
  const [cacheInfo, setCacheInfo] = useState(null);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  const showSuccess = useCallback((msg) => {
    setSuccess(msg);
    setTimeout(() => setSuccess(null), 3000);
  }, []);

  // --- LOADERS ---

  const loadSummary = useCallback(async (from, to) => {
    try {
      const res = await API.get("/analytics/summary", {
        params: {
          ...(from && { from_date: from }),
          ...(to && { to_date: to }),
        },
      });
      setSummary(res.data);
    } catch {
      setError("Не удалось загрузить сводку");
    }
  }, []);

  const loadComparison = useCallback(async (from, to, model = "ridge") => {
    try {
      const res = await API.get("/forecast/compare", {
        params: {
          model_name: model,
          ...(from && { from_date: from }),
          ...(to && { to_date: to }),
        },
      });
      if (!res.data?.comparison) throw new Error("Empty comparison response");
      setComparisonData(normalizeComparison(res.data.comparison));
      setMae(res.data.mae ?? null);
      setMape(res.data.mape ?? null);
      setRmse(res.data.rmse ?? null);
      setError(null);
    } catch (err) {
      setError(err.response?.data?.detail || err.message);
    }
  }, []);

  const loadModelMetrics = useCallback(async () => {
    try {
      const res = await API.get("/forecast/compare-models");
      setModelMetrics(res.data);
    } catch (err) {
      console.error("Model comparison error:", err);
    }
  }, []);

  const loadStoreAnalytics = useCallback(async (from, to) => {
    try {
      const res = await API.get("/analytics/by-store", {
        params: {
          ...(from && { from_date: from }),
          ...(to && { to_date: to }),
        },
      });
      setStoreData(res.data);
    } catch (err) {
      console.error("Store analytics error:", err);
    }
  }, []);

  const loadPaymentStats = useCallback(async (from, to) => {
    try {
      const res = await API.get("/analytics/payment-stats", {
        params: {
          ...(from && { from_date: from }),
          ...(to && { to_date: to }),
        },
      });
      setPaymentStats(res.data);
    } catch (err) {
      console.error("Payment stats error:", err);
    }
  }, []);

  // --- TOP PRODUCTS ---

  const loadTopProducts = useCallback(async (from, to) => {
    try {
      const res = await API.get("/analytics/top-products", {
        params: {
          limit: 5,
          ...(from && { from_date: from }),
          ...(to && { to_date: to }),
        },
      });
      setTopProducts(res.data);
    } catch (err) {
      console.error("Top products error:", err);
    }
  }, []);

  // --- DYNAMICS ---

  const loadDynamics = useCallback(async (period, from, to) => {
    try {
      const res = await API.get("/analytics/sales-dynamics", {
        params: {
          period,
          ...(from && { from_date: from }),
          ...(to && { to_date: to }),
        },
      });
      setDynamicsData(res.data);
    } catch (err) {
      console.error("Dynamics error:", err);
    }
  }, []);

  // Вызывается из компонента при переключении периода
  const changeDynamicsPeriod = useCallback(async (newPeriod, from, to) => {
    setDynamicsPeriod(newPeriod);
    await loadDynamics(newPeriod, from, to);
  }, [loadDynamics]);

  // Все фильтруемые запросы — параллельно
  const loadAll = useCallback(
    async (from = "", to = "", period = "day", model = "ridge") => {
      await Promise.all([
        loadSummary(from, to),
        loadComparison(from, to, model),
        loadStoreAnalytics(from, to),
        loadPaymentStats(from, to),
        loadDynamics(period, from, to),
        loadTopProducts(from, to),
      ]);
    },
    [loadSummary, loadComparison, loadStoreAnalytics, loadPaymentStats, loadDynamics, loadTopProducts]
  );

  const applyFilters = useCallback(async () => {
    await loadAll(fromDate, toDate, dynamicsPeriod, selectedModel);
    showSuccess("Фильтры применены");
  }, [fromDate, toDate, dynamicsPeriod, selectedModel, loadAll, showSuccess]);

  // --- FORECAST ---

  const generateForecast = useCallback(async () => {
    if (days <= 0) {
      setError("Введите число больше 0");
      return;
    }
    try {
      setLoadingForecast(true);
      setError(null);
      const res = await API.get("/forecast/predict", {
        params: {
          days,
          model_name: selectedModel,
          ...(fromDate && { from_date: fromDate }),
          ...(toDate && { to_date: toDate }),
        },
      });
      if (!res.data?.forecast) throw new Error("Empty forecast response");
      setForecastData(
        res.data.forecast.map((item, index) => ({
          ...item,
          index,
          dateLabel: item.date,
        }))
      );
      setCacheInfo({
        hit:       res.data.cache_hit,
        elapsedMs: res.data.elapsed_ms,
      });
      await loadComparison(fromDate, toDate, selectedModel);
    } catch (err) {
      setError(err.response?.data?.detail || "Ошибка прогноза");
    } finally {
      setLoadingForecast(false);
    }
  }, [days, selectedModel, fromDate, toDate, loadComparison]);

  // --- CROSS-VALIDATION ---

  const loadCrossValidation = useCallback(async (modelName) => {
    try {
      const res = await API.get("/forecast/cross-validate", {
        params: { model_name: modelName },
      });
      setCvData(res.data);
    } catch (err) {
      setError("Ошибка кросс-валидации: " + (err.response?.data?.detail || err.message));
    }
  }, []);

  // --- FEATURE IMPORTANCE ---

  const loadFeatureImportance = useCallback(async () => {
    try {
      const res = await API.get("/forecast/feature-importance");
      setFeatureImportance(res.data.importances);
    } catch (err) {
      setError("Ошибка расчёта важности признаков: " + (err.response?.data?.detail || err.message));
    }
  }, []);

  // --- AI ---

  const loadAI = useCallback(async () => {
    try {
      setLoadingAI(true);
      const res = await API.get("/forecast/ai-explain");
      setAiText(res.data.analysis);
    } catch (err) {
      setError("Ошибка AI анализа: " + (err.response?.data?.detail || err.message));
    } finally {
      setLoadingAI(false);
    }
  }, []);

  useEffect(() => {
    loadAll("", "", "day");
  }, []);

  return {
    // data
    summary, comparisonData, forecastData,
    mae, mape, rmse, modelMetrics,
    storeData, paymentStats, aiText, featureImportance, cvData,
    dynamicsData, dynamicsPeriod, topProducts,
    // filters
    fromDate, setFromDate,
    toDate, setToDate,
    selectedModel, setSelectedModel,
    days, setDays,
    // state
    loadingForecast, loadingAI, cacheInfo,
    error, setError,
    success,
    // actions
    applyFilters, generateForecast, loadAI, loadModelMetrics,
    loadFeatureImportance, loadCrossValidation, changeDynamicsPeriod,
  };
}
